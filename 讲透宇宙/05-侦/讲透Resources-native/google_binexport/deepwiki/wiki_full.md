# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [basic_block.cc](basic_block.cc)
- [binexport.cc](binexport.cc)
- [binexport2_writer.cc](binexport2_writer.cc)
- [call_graph.cc](call_graph.cc)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [comment.cc](comment.cc)
- [entry_point.cc](entry_point.cc)
- [entry_point.h](entry_point.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [library_manager.cc](library_manager.cc)

</details>



This document provides a high-level overview of BinExport's architecture, explaining how its components work together to enable binary analysis data export from multiple disassemblers into a standardized format. For information about building BinExport, see [Build System](#2).

## Core Architecture

BinExport is designed as a cross-platform system that exports binary analysis data from different disassemblers (IDA Pro, Binary Ninja, and Ghidra) into a unified format, primarily for use with binary diffing tools like BinDiff.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Disassemblers"
        IDA["IDA Pro"]
        BN["Binary Ninja"]
        Ghidra["Ghidra"]
    end
    
    subgraph "Plugins"
        IDAPlugin["IDA Plugin\nida/main_plugin.cc"]
        BNPlugin["Binary Ninja Plugin\nbinaryninja/main_plugin.cc"]
        GhidraPlugin["Ghidra Plugin\njava/BinExport.java"]
    end
    
    subgraph "Core Libraries"
        Core["binexport_core"]
        Reader["binexport_reader"]
        Shared["binexport_shared"]
    end
    
    subgraph "Data Format"
        Proto["BinExport2 Protocol Buffer"]
    end
    
    subgraph "Tools"
        Dump["binexport2dump"]
    end
    
    IDA --> IDAPlugin
    BN --> BNPlugin
    Ghidra --> GhidraPlugin
    
    IDAPlugin --> Core
    BNPlugin --> Core
    GhidraPlugin --> Core
    
    Core --> Proto
    Proto --> Dump
    Reader --> Dump
    
    Core --> Shared
    Reader --> Shared
```

Sources: [CMakeLists.txt:35-38](), [CMakeLists.txt:220-287]()

### Component Structure

BinExport consists of the following major components:

1. **Core Libraries**:
   - `binexport_core`: The main library containing data structures and algorithms for binary analysis
   - `binexport_reader`: Provides functionality for reading BinExport files
   - `binexport_shared`: Utility code shared between BinExport and BinDiff

2. **Disassembler Plugins**:
   - IDA Pro plugin: Integrates with IDA Pro's SDK
   - Binary Ninja plugin: Connects to Binary Ninja's API
   - Ghidra plugin: Java implementation for Ghidra

3. **File Format**:
   - BinExport2: Protocol Buffer-based binary analysis data format

4. **Tools**:
   - binexport2dump: Command-line tool for examining BinExport files

Sources: [CMakeLists.txt:222-263](), [CMakeLists.txt:280-287](), [CMakeLists.txt:290-305]()

## Data Model

BinExport uses a hierarchical data model to represent binary code, which forms the foundation of the entire system.

### Data Model Hierarchy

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
    
    class Expression {
        symbol: string
        parent_index: uint32
        immediate: uint64
        type: ExpressionType
    }
    
    class Operand {
        expression_index: uint32[]
    }
    
    class Instruction {
        address: uint64
        raw_bytes: bytes
        mnemonic_index: uint32
        operand_index: uint32[]
        call_target: uint64[]
    }
    
    class BasicBlock {
        instruction_index: IndexRange[]
    }
    
    class FlowGraph {
        basic_block_index: uint32[]
        edge: Edge[]
        entry_basic_block_index: uint32
    }
    
    class CallGraph {
        vertex: Vertex[]
        edge: Edge[]
    }
    
    BinExport2 -- Expression
    BinExport2 -- Operand
    BinExport2 -- Instruction
    BinExport2 -- BasicBlock
    BinExport2 -- FlowGraph
    BinExport2 -- CallGraph
```

Sources: [binexport2_writer.cc:79-218](), [binexport2_writer.cc:219-284](), [binexport2_writer.cc:285-351]()

### Core Data Entities

- **Instructions**: Represent machine instructions with address, mnemonic, and operands
- **Expressions**: Form complex operand expressions with various types (register, immediate, etc.)
- **Basic Blocks**: Sequences of instructions with a single entry and exit point
- **Functions**: Collections of basic blocks that form a function
- **Flow Graphs**: Represent control flow within functions
- **Call Graphs**: Capture relationships between functions in the binary

Sources: [basic_block.cc:27-57](), [flow_graph.cc:38-209](), [call_graph.cc:15-133]()

## Entry Points and Flow Analysis

BinExport constructs its data model by identifying entry points and following code flow to build a complete representation of the program.

### Entry Point Sources

The `EntryPoint` class identifies code locations that should be analyzed, with multiple possible sources:

```mermaid
graph TD
    EP["EntryPointManager"]
    
    subgraph "Function Entry Sources"
        F1["FUNCTION_PROLOGUE"]
        F2["FUNCTION_SIGNATURE"]
        F3["FUNCTION_PROLOGUE_MODEL"]
        F4["ENTRY_POINT_IMAGE"]
        F5["ENTRY_POINT_FILE"]
    end
    
    subgraph "Control Flow Sources"
        C1["CALL_TARGET"]
        C2["JUMP_DIRECT"]
        C3["JUMP_INDIRECT"]
        C4["JUMP_TABLE"]
        C5["CODE_FLOW"]
    end
    
    EP --> F1
    EP --> F2
    EP --> F3
    EP --> F4
    EP --> F5
    EP --> C1
    EP --> C2
    EP --> C3
    EP --> C4
    EP --> C5
```

Sources: [entry_point.h:29-49](), [entry_point.cc:16-87]()

### Flow Analysis Process

```mermaid
flowchart TD
    start["Start with Entry Points"] --> basic["CreateBasicBlocks()"]
    basic --> merge["MergeBasicBlocks()"]
    merge --> finalize["FinalizeFunctions()"]
    
    subgraph "CreateBasicBlocks"
        find["FindBasicBlockBreaks()"] --> create["Create Basic Blocks"]
    end
    
    subgraph "MergeBasicBlocks"
        check1["Check unconditional edges"] --> check2["Check in-degree = 1"] --> merge_blocks["Merge blocks if possible"]
    end
    
    subgraph "FinalizeFunctions"
        func_flow["Follow flow from entry points"] --> collect["Collect basic blocks"] --> add_edges["Add edges"] --> link_call["Link Call Graph"]
    end
```

Sources: [flow_graph.cc:94-545](), [flow_graph.h:76-111]()

The flow analysis process consists of several key steps:

1. **Finding Basic Block Breaks**: Identifies where basic blocks should start, including branch targets, function entry points, and resynchronization points
2. **Creating Basic Blocks**: Creates basic blocks by following code flow from entry points
3. **Merging Basic Blocks**: Combines consecutive basic blocks when possible to simplify the graph
4. **Finalizing Functions**: Groups basic blocks into functions and links them in the call graph

The flow analysis has built-in limits to manage complexity:
- Maximum 10,000 basic blocks per function
- Maximum 10,000 edges per function
- Maximum 40,000 instructions per function

Sources: [flow_graph.h:39-46](), [flow_graph.cc:94-209](), [flow_graph.cc:210-431](), [flow_graph.cc:432-545]()

## Call Graph Construction

The call graph represents the relationships between functions in the binary. It's built by analyzing function calls and tracking their source and target addresses.

```mermaid
classDiagram
    class CallGraph {
        FunctionEntryPoints functions
        Edges edges
        Comments comments
        CommitEdges()
        ScheduleEdgeAdd()
        AddFunction()
        AddEdge()
    }
    
    class EdgeInfo {
        Function* function_
        Address source_
        Address target_
    }
    
    class Comment {
        Address address
        size_t operand_num
        string* comment
        Type type
        bool repeatable
    }
    
    CallGraph -- EdgeInfo : contains
    CallGraph -- Comment : contains
```

Sources: [call_graph.cc:41-260]()

The call graph construction process includes:
1. Identifying function entry points
2. Adding edges between functions based on call instructions
3. Scheduling and committing edges to finalize the graph
4. Post-processing comments and references

Sources: [call_graph.cc:110-133](), [call_graph.cc:173-198]()

## Export Process

The export process transforms the constructed data model into the BinExport2 Protocol Buffer format.

```mermaid
flowchart TD
    disasm["Disassembly"] --> flow["Flow Analysis"]
    flow --> callgraph["Call Graph Construction"]
    callgraph --> serial["BinExport2Writer"]
    
    subgraph "Serialization"
        meta["WriteMeta"] --> expr["WriteExpressions"]
        expr --> op["WriteOperands"]
        op --> mnem["WriteMnemonics"]
        mnem --> instr["WriteInstructions"]
        instr --> bb["WriteBasicBlocks"]
        bb --> fg["WriteFlowGraphs"]
        fg --> cg["WriteCallGraph"]
        cg --> refs["WriteReferences"]
    end
    
    serial --> Serialization
```

Sources: [binexport2_writer.cc:787-1516]()

The serialization process follows these steps:
1. Writing meta information (architecture, timestamp, etc.)
2. Serializing expressions and operands
3. Writing mnemonics and instructions
4. Serializing basic blocks and flow graphs
5. Writing the call graph and references

The BinExport2 format is more compact than the original BinExport format, while containing more information:
```
Example comparison:
1.2M - Original BinExport format
500K - BinExport2 format (uncompressed)
107K - BinExport2 format (compressed)
```

Sources: [binexport2_writer.cc:15-28](), [binexport2_writer.cc:776-823]()

## Disassembler Integration

BinExport integrates with different disassemblers through specialized plugins, each designed to extract the necessary information from the respective disassembler's API.

```mermaid
graph TB
    subgraph "Disassembler-Specific"
        IDA["IDA Pro Plugin"]
        BN["Binary Ninja Plugin"]
        Ghidra["Ghidra Plugin"]
    end
    
    subgraph "Common Core"
        binexport_core["binexport_core"]
        flow_graph["FlowGraph"]
        call_graph["CallGraph"]
        binexport2_writer["BinExport2Writer"]
    end
    
    subgraph "Output"
        binexport2["BinExport2 File"]
    end
    
    IDA --> binexport_core
    BN --> binexport_core
    Ghidra --> binexport_core
    
    binexport_core --> flow_graph
    binexport_core --> call_graph
    
    flow_graph --> binexport2_writer
    call_graph --> binexport2_writer
    
    binexport2_writer --> binexport2
```

Sources: [ida/CMakeLists.txt:36-52](), [CMakeLists.txt:280-287]()

### IDA Pro Plugin

The IDA Pro plugin includes specific components for different architectures:
- MetaPc (x86/x64)
- ARM
- MIPS
- PowerPC
- Dalvik (Android bytecode)

It leverages IDA's SDK to extract disassembly, function information, and references.

Sources: [ida/CMakeLists.txt:36-52]()

### Binary Ninja and Ghidra Plugins

These plugins follow a similar pattern, but adapt to their respective APIs:
- Binary Ninja plugin uses C++ with the Binary Ninja API
- Ghidra plugin is implemented in Java and runs as a Ghidra script

Each plugin converts the disassembler-specific representation to the common BinExport format.

## Conclusion

BinExport's architecture is designed around modular components that work together to export binary analysis data from multiple disassemblers into a standardized format. The system's core strengths are:

1. **Disassembler Independence**: Support for multiple disassemblers through specialized plugins
2. **Unified Data Model**: Consistent representation of binary code across different platforms
3. **Efficient Format**: Compact, extensible Protocol Buffer format for storing analysis data
4. **Modular Design**: Separation of concerns between core functionality and disassembler integration

This architecture enables BinExport to serve as a critical bridge between different binary analysis tools, facilitating interoperability and advanced analyses such as binary diffing with BinDiff.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [java/ghidra_scripts/BinExport.java](java/ghidra_scripts/BinExport.java)

</details>



This page provides detailed instructions for installing BinExport plugins across the three supported disassemblers: IDA Pro, Binary Ninja, and Ghidra. For information about building these plugins from source, see [Build System](#2).

BinExport plugins enable the export of disassembly data from your preferred disassembler into the Protocol Buffer format required by BinDiff for binary diffing and other analysis tasks.

## Installation Overview

```mermaid
flowchart TD
    subgraph "Installation Process"
        download["Download BinExport Plugin\nfrom GitHub Releases"]
        install["Install Plugin"]
        verify["Verify Installation"]
    end
    
    subgraph "Disassemblers"
        ida["IDA Pro"]
        bn["Binary Ninja"]
        ghidra["Ghidra"]
    end
    
    download --> install
    install --> verify
    
    install --> ida
    install --> bn
    install --> ghidra
    
    ida -->|"Copy .dll/.so/.dylib\nto plugins directory"| ida_verify["Verify via Help > About > Addons"]
    bn -->|"Copy .dll/.so/.dylib\nto plugins directory"| bn_verify["Verify via Log messages"]
    ghidra -->|"Install Extension via\nFile > Install Extensions"| ghidra_verify["Verify via File > Install Extensions"]
    
    ida_verify --> verify
    bn_verify --> verify
    ghidra_verify --> verify
```

Sources: [README.md:38-107]()

## IDA Pro Installation

To install BinExport for IDA Pro:

1. Download the BinExport plugin binaries from the [GitHub releases page](https://github.com/google/binexport/releases)
2. Copy the plugin files to the appropriate IDA Pro plugins directory

### Installation Paths

The plugin files should be copied to one of the following locations based on your operating system:

#### System-wide Installation

| OS      | Plugin path                                |
|---------|-------------------------------------------|
| Linux   | `/opt/idapro-8.2/plugins`                  |
| macOS   | `/Applications/IDA Pro 8.2/idabin/plugins` |
| Windows | `%ProgramFiles%\IDA 8.2\plugins`           |

#### User-specific Installation

| OS          | Plugin path                          |
|-------------|--------------------------------------|
| Linux/macOS | `~/.idapro/plugins`                  |
| Windows     | `%AppData%\Hex-Rays\IDA Pro\plugins` |

### Verifying Installation

To verify that BinExport is correctly installed in IDA Pro:

1. Launch IDA Pro
2. Select `Help` > `About program...`
3. Click `Addons...`
4. If installed correctly, you should see BinExport listed in the addons dialog

Sources: [README.md:40-68]()

## Binary Ninja Installation

To install BinExport for Binary Ninja:

1. Download the BinExport plugin binaries from the [GitHub releases page](https://github.com/google/binexport/releases)
2. Copy the plugin files to the Binary Ninja plugins directory

### Installation Paths

The plugin files should be copied to one of the following locations based on your operating system:

| OS      | Plugin path                                           |
|---------|-------------------------------------------------------|
| Linux   | `~/.binaryninja/plugins`                              |
| macOS   | `~/Library/Application Support/Binary Ninja/plugins/` |
| Windows | `%AppData%\Binary Ninja\plugins`                      |

### Verifying Installation

To verify that BinExport is correctly installed in Binary Ninja:

1. Launch Binary Ninja
2. Open the `Log` native dock (if not visible, enable it via `View` > `Native Docks` > `Show Log`)
3. If installed correctly, you should see a message similar to:
   ```
   BinExport 12 (@internal, Jan 3 2023), (c)2004-2011 zynamics GmbH, (c)2011-2024 Google LLC.
   ```

Sources: [README.md:69-90]()

## Ghidra Installation

To install BinExport for Ghidra:

1. Download the BinExport extension file (`ghidra_BinExport.zip`) from the [GitHub releases page](https://github.com/google/binexport/releases)
2. Launch Ghidra
3. Select `File` > `Install Extensions...`
4. Click the plus icon in the upper right to "Add extension"
5. Browse to the downloaded `ghidra_BinExport.zip` file and select it
6. Click `OK` twice to close both dialogs
7. Restart Ghidra to complete the installation

### Verifying Installation

To verify that BinExport is correctly installed in Ghidra:

1. Launch Ghidra
2. Select `File` > `Install Extensions...`
3. If installed correctly, you should see "BinExport" listed with a selected checkbox

Sources: [README.md:92-107]()

## Installation Components and File Structure

```mermaid
graph TD
    subgraph "Plugin Files"
        ida_files["IDA Pro Files:
        - binexport12_ida.dll/.so/.dylib
        - binexport12_ida64.dll/.so/.dylib"]
        
        bn_files["Binary Ninja Files:
        - binexport12_binaryninja.dll/.so/.dylib"]
        
        ghidra_files["Ghidra Files:
        - ghidra_BinExport.zip
        containing BinExport Java implementation"]
    end
    
    subgraph "Filesystem Integration"
        ida_dir["IDA Pro Plugins Directory"]
        bn_dir["Binary Ninja Plugins Directory"]
        ghidra_dir["Ghidra Extensions Directory"]
    end
    
    ida_files --> ida_dir
    bn_files --> bn_dir
    ghidra_files --> ghidra_dir
    
    ida_dir --> ida_integration["IDA UI Integration:\n- Edit > Plugins > BinExport 12
    - IDC/IDAPython scripting
    - Command-line options"]
    
    bn_dir --> bn_integration["Binary Ninja UI Integration:\n- Tools > Plugins > BinExport"]
    
    ghidra_dir --> ghidra_integration["Ghidra UI Integration:\n- File > Export...
    - Script Manager
    - Headless scripting"]
```

Sources: [README.md:38-107](), [java/ghidra_scripts/BinExport.java:15-116]()

## Ghidra Export Options

When using the BinExport plugin in Ghidra, the following export options are available:

| Option | Description |
|--------|-------------|
| Subtract Imagebase | Subtracts the program image base from addresses in the export file |
| Remap mnemonics | Maps Ghidra's instruction mnemonics to IDA Pro-style mnemonics |
| Prepend Namespace to Function Names | Adds namespace prefix to function names (e.g., "namespace::function") |

These options can be configured through the export dialog or provided as parameters when using the script via the Script Manager or in headless mode.

Sources: [java/ghidra_scripts/BinExport.java:49-58](), [README.md:201-227]()

## Command-line Usage in Headless Mode

BinExport can be used in headless mode with Ghidra, which is useful for batch processing or integration into automated workflows:

### Ghidra Headless Export

To export from Ghidra in headless mode:

1. Create a project and import a binary:
   ```
   ./analyzeHeadless <project_location> <project_name> -import <file>
   ```

2. Run the BinExport script to generate a .BinExport file:
   ```
   ./analyzeHeadless <project_location> <project_name> -process <file> -preScript BinExport.java export_file.BinExport "Prepend Namespace to Function Names" -noanalysis
   ```

Alternatively, you can create a `BinExport.properties` file with export options and reference it using `-propertiesPath`.

Sources: [README.md:201-227]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/decrypt_secret.sh](.github/scripts/decrypt_secret.sh)
- [.github/workflows/cmake.yml](.github/workflows/cmake.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [ida/idasdk/README.md](ida/idasdk/README.md)
- [java/build.gradle](java/build.gradle)

</details>



The BinExport build system is designed to compile the project across multiple platforms (Windows, macOS, Linux) and produce plugins for different disassemblers (IDA Pro, Binary Ninja, Ghidra), as well as standalone tools. This page explains how the build system is structured and how to build BinExport from source. For information about building specific components, see [C++ Components](#2.1) and [Java/Ghidra Components](#2.2).

## Build System Architecture

BinExport uses a multi-component build system that supports both C++ and Java codebases:

```mermaid
graph TB
    subgraph "Core Build Systems"
        cmake["CMake Build System"]
        gradle["Gradle Build System"]
    end
    
    subgraph "Configuration Files"
        cmakeRoot["Root CMakeLists.txt"]
        cmakeDeps["BinExportDeps.cmake"]
        cmakeIda["FindIdaSdk.cmake"]
        cmakeOpts["CompileOptions.cmake"]
        cmakeBinOpts["BinExportOptions.cmake"]
        gradleBuild["build.gradle"]
    end
    
    subgraph "CI/CD Pipelines"
        githubCmake[".github/workflows/cmake.yml"]
        githubGradle[".github/workflows/gradle.yml"]
    end
    
    subgraph "Build Outputs"
        idaPlugin["IDA Pro Plugin\n(binexport12_ida)"]
        bnPlugin["Binary Ninja Plugin\n(binexport12_binaryninja)"]
        ghidraPlugin["Ghidra Plugin\n(BinExport.java)"]
        binexport2dump["binexport2dump\n(Command-line Tool)"]
    end
    
    cmake --- cmakeRoot
    cmakeRoot --> cmakeDeps
    cmakeRoot --> cmakeIda
    cmakeRoot --> cmakeOpts
    cmakeRoot --> cmakeBinOpts
    
    gradle --- gradleBuild
    
    githubCmake --> cmake
    githubGradle --> gradle
    
    cmake --> idaPlugin
    cmake --> bnPlugin
    cmake --> binexport2dump
    
    gradle --> ghidraPlugin
```

Sources: [CMakeLists.txt:1-323](), [.github/workflows/cmake.yml:1-70](), [.github/workflows/gradle.yml:1-53](), [ida/CMakeLists.txt:1-88](), [java/build.gradle:1-118]()

## CMake Build System

The CMake build system is the primary mechanism for building BinExport's C++ components. It's configured through a hierarchy of CMake files:

```mermaid
graph TD
    subgraph "Main CMake Configuration"
        rootCMake["CMakeLists.txt\nProject configuration"]
    end
    
    subgraph "CMake Modules"
        compileOpts["CompileOptions.cmake\nCompiler flags"]
        util["Util.cmake\nUtility functions"]
        binExportOpts["BinExportOptions.cmake\nBuild options"]
        deps["BinExportDeps.cmake\nDependency management"]
    end
    
    subgraph "Component-Specific CMake"
        idaCMake["ida/CMakeLists.txt\nIDA plugin build"]
        toolsCMake["tools/CMakeLists.txt\nTools build"]
        bnCMake["binaryninja/CMakeLists.txt\nBinary Ninja plugin"]
    end
    
    rootCMake --> compileOpts
    rootCMake --> util
    rootCMake --> binExportOpts
    rootCMake --> deps
    
    rootCMake --> idaCMake
    rootCMake --> toolsCMake
    rootCMake --> bnCMake
```

The root `CMakeLists.txt` defines:

- Project version and minimum CMake version (3.20)
- Main libraries (`binexport_base`, `binexport_shared`, `binexport_core`, `binexport_reader`)
- Protocol buffer generation for the BinExport format
- Plugin configurations

Important CMake variables include:
- `BINEXPORT_ENABLE_IDAPRO`: Controls building the IDA Pro plugin
- `BINEXPORT_ENABLE_BINARYNINJA`: Controls building the Binary Ninja plugin
- `BINEXPORT_BUILD_TESTING`: Controls building test suites

Sources: [CMakeLists.txt:15-29](), [CMakeLists.txt:35-48](), [CMakeLists.txt:87-160]()

## Dependency Management

BinExport uses CMake's FetchContent module to handle most dependencies automatically. Dependencies are defined in `cmake/BinExportDeps.cmake`:

```mermaid
flowchart TD
    subgraph "External Dependencies"
        abseil["Abseil C++ Libraries\n(Core C++ utilities)"]
        protobuf["Protocol Buffers\n(Data serialization)"]
        googletest["Google Test\n(Testing framework)"]
        benchmark["Google Benchmark\n(Performance testing)"]
        boost["Boost Libraries\n(C++ utilities)"]
        idaSdk["IDA SDK\n(For IDA Pro plugin)"]
        bnApi["Binary Ninja API\n(For BN plugin)"]
    end
    
    subgraph "Dependency Management"
        fetchContent["CMake FetchContent\n(Automated downloads)"]
        findPackage["CMake Find_Package\n(System libraries)"]
        secretDecrypt["Secret Decryption\n(IDA SDK)"]
    end
    
    fetchContent --> abseil
    fetchContent --> protobuf
    fetchContent --> googletest
    fetchContent --> benchmark
    fetchContent --> bnApi
    
    findPackage --> boost
    findPackage --> idaSdk
    
    secretDecrypt --> idaSdk
    
    abseil --> |"Used by"| binexportCore["binexport_core"]
    protobuf --> |"Used by"| binexportShared["binexport_shared"]
    boost --> |"Used by"| binexportBase["binexport_base"]
    
    idaSdk --> |"Used by"| idaPlugin["IDA Plugin"]
    bnApi --> |"Used by"| bnPlugin["Binary Ninja Plugin"]
```

Key dependencies include:
- **Abseil**: Modern C++ utility libraries
- **Protocol Buffers**: For serialization of the BinExport format
- **Google Test**: For unit testing (when testing is enabled)
- **Boost**: Additional C++ utilities
- **IDA SDK**: Required for building the IDA Pro plugin
- **Binary Ninja API**: Required for building the Binary Ninja plugin

The IDA SDK is handled specially because it's proprietary. For CI/CD, an encrypted version is stored in the repository and decrypted during build.

Sources: [cmake/BinExportDeps.cmake:15-156](), [.github/scripts/decrypt_secret.sh:1-13](), [ida/idasdk/README.md:1-5]()

## Build Targets

BinExport defines several libraries and targets in the build system:

| Target | Type | Description | Defined in |
|--------|------|-------------|------------|
| `binexport_base` | Interface library | Provides include paths and common dependencies | CMakeLists.txt |
| `binexport_shared` | Static library | Utility code shared with BinDiff | CMakeLists.txt |
| `binexport_core` | Static library | Core export functionality | CMakeLists.txt |
| `binexport_reader` | Static library | For reading BinExport files | CMakeLists.txt |
| `binexport12_ida` | Plugin | IDA Pro plugin | ida/CMakeLists.txt |
| `binexport12_binaryninja` | Plugin | Binary Ninja plugin | binaryninja/CMakeLists.txt |
| `binexport2dump` | Executable | Command-line tool for inspecting BinExport files | tools/CMakeLists.txt |

Sources: [CMakeLists.txt:94-305](), [ida/CMakeLists.txt:16-87]()

## Gradle Build for Ghidra Plugin

The Ghidra plugin is built using Gradle, with its configuration in `java/build.gradle`:

```mermaid
flowchart TD
    subgraph "Gradle Build System"
        buildGradle["java/build.gradle\nMain build file"]
        protobufPlugin["Protobuf Gradle Plugin\nProto generation"]
    end
    
    subgraph "Dependencies"
        protobufJava["com.google.protobuf:protobuf-java\nProtocol buffer library"]
        protoc["com.google.protobuf:protoc\nProtocol buffer compiler"]
        ghidraExt["Ghidra Extension API\nFrom GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Build Process"
        javac["Java Compilation"]
        protoGen["Proto Generation"]
        jarCreation["JAR Creation"]
        extensionPkg["Extension Packaging"]
    end
    
    buildGradle --> protobufPlugin
    buildGradle --> |"dependencies"| protobufJava
    protobufPlugin --> |"configures"| protoc
    
    buildGradle --> |"references"| ghidraExt
    
    buildGradle --> javac
    buildGradle --> protoGen
    javac --> jarCreation
    protoGen --> jarCreation
    jarCreation --> extensionPkg
    
    extensionPkg --> binexportGhidra["BinExport.jar\nGhidra extension"]
```

Key aspects of the Gradle build:
- Requires Java 21
- Uses the Protobuf Gradle plugin for generating Java classes from `.proto` files
- Embeds Protocol Buffer libraries in the final JAR
- Integrates with Ghidra's extension build system
- Uses the `GHIDRA_INSTALL_DIR` environment variable or Gradle property

Sources: [java/build.gradle:15-118]()

## Continuous Integration

BinExport uses GitHub Actions for CI/CD to automatically build and test all components:

1. **C++ Components** (.github/workflows/cmake.yml):
   - Runs on Ubuntu, macOS, and Windows
   - Decrypts the IDA SDK using a repository secret
   - Configures and builds with CMake
   - Runs tests
   - Uploads artifacts (plugins and tools)

2. **Java Components** (.github/workflows/gradle.yml):
   - Runs on Ubuntu
   - Builds for multiple Ghidra versions (including latest)
   - Uploads the Ghidra extension as an artifact

Sources: [.github/workflows/cmake.yml:1-70](), [.github/workflows/gradle.yml:1-53]()

## Building from Source

### Prerequisites

- CMake 3.20 or newer
- C++17 compatible compiler
- Java 21 JDK (for Ghidra plugin)
- IDA SDK (for IDA Pro plugin)
- Binary Ninja API (for Binary Ninja plugin)
- Ghidra installation (for Ghidra plugin)

### Building C++ Components

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build .
```

Additional CMake options:
- `-DBINEXPORT_ENABLE_IDAPRO=ON|OFF`: Enable/disable IDA Pro plugin (default: ON if SDK found)
- `-DBINEXPORT_ENABLE_BINARYNINJA=ON|OFF`: Enable/disable Binary Ninja plugin (default: ON)
- `-DBINEXPORT_BUILD_TESTING=ON|OFF`: Enable/disable tests (default: ON if BUILD_TESTING is ON)
- `-DIdaSdk_ROOT_DIR=/path/to/idasdk`: Path to IDA SDK

### Building Ghidra Plugin

```bash
cd java
gradle buildExtension -PGHIDRA_INSTALL_DIR=/path/to/ghidra
```

The Ghidra extension will be created in the `java/dist` directory.

Sources: [CMakeLists.txt:15-48](), [java/build.gradle:93-107]()

## Cross-Platform Support

BinExport's build system supports building on:

- **Windows**: Using MSVC compiler
- **macOS**: Using Clang compiler
- **Linux**: Using GCC or Clang compiler

Platform-specific configurations are handled automatically by CMake, with certain adjustments made for different operating systems (like linking with platform-specific libraries).

Sources: [CMakeLists.txt:160-164](), [.github/workflows/cmake.yml:10-17]()

---

# Page: C++ Components

# C++ Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [cmake/BinExportOptions.cmake](cmake/BinExportOptions.cmake)
- [cmake/CompileOptions.cmake](cmake/CompileOptions.cmake)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [cmake/Util.cmake](cmake/Util.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [kokoro/docker/debian9-clang/Dockerfile](kokoro/docker/debian9-clang/Dockerfile)
- [kokoro/docker/debian9-clang/llvm-snapshot.asc](kokoro/docker/debian9-clang/llvm-snapshot.asc)
- [kokoro/java/build.sh](kokoro/java/build.sh)
- [kokoro/java/dockerized_build.sh](kokoro/java/dockerized_build.sh)
- [kokoro/macos/build.sh](kokoro/macos/build.sh)
- [kokoro/ubuntu/build.sh](kokoro/ubuntu/build.sh)
- [kokoro/ubuntu/dockerized_build.sh](kokoro/ubuntu/dockerized_build.sh)
- [kokoro/windows/build.bat](kokoro/windows/build.bat)
- [util/idb_export_test.cc](util/idb_export_test.cc)
- [util/process_test.cc](util/process_test.cc)
- [util/status_macros.h](util/status_macros.h)
- [util/status_macros_test.cc](util/status_macros_test.cc)

</details>



This page documents the C++ components of BinExport and explains how to build them from source. It covers the core libraries and C++ plugins for disassemblers (IDA Pro and Binary Ninja). For building the Java components for Ghidra integration, see [Java/Ghidra Components](#2.2).

## Component Architecture

BinExport's C++ codebase is organized into several modular libraries that form the foundation of the system. These components are designed to be reusable and maintainable across different platforms and disassembler integrations.

```mermaid
graph TD
    subgraph "Core Libraries"
        binexport_shared["binexport_shared
        - Shared utilities
        - Protocol buffer definitions"]
        
        binexport_core["binexport_core
        - Instruction/flow analysis
        - Call graph generation
        - BinExport2 writing"]
        
        binexport_reader["binexport_reader
        - Parse .BinExport files
        - Access flow/call graphs"]
    end
    
    subgraph "Disassembler Plugins"
        ida_plugin["IDA Pro Plugin
        (binexportN_ida)"]
        
        bn_plugin["Binary Ninja Plugin
        (binexportN_binaryninja)"]
        
        binexport_plugin_shared["binexport_plugin_shared
        - IDA-specific utilities"]
    end
    
    subgraph "Tools"
        binexport2dump["binexport2dump
        - Command-line tool
        - Inspects .BinExport files"]
    end
    
    binexport_shared --> binexport_core
    binexport_shared --> binexport_reader
    
    binexport_core --> ida_plugin
    binexport_core --> bn_plugin
    binexport_core --> binexport_plugin_shared
    
    binexport_plugin_shared --> ida_plugin
    
    binexport_reader --> binexport2dump
```

Sources: [CMakeLists.txt:121-159](), [CMakeLists.txt:222-277](), [CMakeLists.txt:290-305](), [ida/CMakeLists.txt:16-34]()

## Build Requirements

Before building the C++ components of BinExport, ensure you have the following dependencies installed:

| Dependency | Minimum Version | Purpose |
|------------|-----------------|---------|
| CMake | 3.20 | Build system |
| C++ Compiler | C++17 support | GCC, Clang, or MSVC |
| Boost | 1.83 | Core utilities |
| Protocol Buffers | 3.14 | Data serialization |
| Abseil | Recent | Google core libraries |
| IDA SDK | 7.0+ | For IDA Pro plugin (optional) |
| Binary Ninja API | Recent | For Binary Ninja plugin (optional) |

Sources: [CMakeLists.txt:15-18](), [cmake/CompileOptions.cmake:18-20](), [cmake/BinExportDeps.cmake:52-92]()

## Building C++ Components

BinExport uses CMake as its build system, which provides cross-platform support for building on Windows, macOS, and Linux. The build process is configurable to enable or disable specific components based on availability of dependencies.

### Basic Build Process

```mermaid
flowchart LR
    subgraph "Configuration"
        CMake["cmake .."]
    end
    
    subgraph "Building"
        Build["cmake --build ."]
    end
    
    subgraph "Installation"
        Install["cmake --install ."]
    end
    
    Configuration --> Building --> Installation
```

Here's a basic sequence to build BinExport from source:

1. Clone the repository
2. Create a build directory
3. Configure with CMake
4. Build
5. Install

```
mkdir build
cd build
cmake ..
cmake --build .
cmake --install .
```

Sources: [CMakeLists.txt:15-29](), [kokoro/windows/build.bat:26-40](), [kokoro/macos/build.sh:40-55]()

### Build Options

BinExport provides several CMake options to customize the build:

| Option | Default | Description |
|--------|---------|-------------|
| BINEXPORT_ENABLE_IDAPRO | ON | Build the IDA Pro plugin |
| BINEXPORT_ENABLE_BINARYNINJA | ON | Build the Binary Ninja plugin |
| BINEXPORT_BUILD_TESTING | OFF* | Build tests |
| BINEXPORT_BUILD_BENCHMARK | OFF | Build benchmarks |

*ON when built as the top-level project

Sources: [cmake/BinExportOptions.cmake:24-33]()

### Platform-Specific Considerations

#### Windows

On Windows, BinExport can be built using Visual Studio or Ninja generators. The build scripts configure static linking of the MSVC runtime to ensure portability of the resulting plugins.

```
cmake -G "Ninja" ^
  -DCMAKE_BUILD_TYPE=Release ^
  "-DIdaSdk_ROOT_DIR=C:/path/to/idasdk" ^
  "-DBOOST_ROOT=C:/path/to/boost" ^
  ..
```

Sources: [kokoro/windows/build.bat:26-38](), [cmake/CompileOptions.cmake:34-42]()

#### macOS

On macOS, BinExport can be built as a universal binary supporting both Intel and Apple Silicon:

```
cmake \
  -DCMAKE_BUILD_TYPE=Release \
  "-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64" \
  "-DIdaSdk_ROOT_DIR=/path/to/idasdk" \
  "-DBOOST_ROOT=/path/to/boost" \
  ..
```

Sources: [kokoro/macos/build.sh:41-52](), [cmake/CompileOptions.cmake:48-69]()

#### Linux

On Linux, the build process is similar:

```
cmake \
  -G "Ninja" \
  -DCMAKE_BUILD_TYPE=Release \
  "-DIdaSdk_ROOT_DIR=/path/to/idasdk" \
  "-DBOOST_ROOT=/path/to/boost" \
  ..
```

Sources: [kokoro/ubuntu/dockerized_build.sh:13-22](), [cmake/CompileOptions.cmake:71-76]()

## Core Libraries

BinExport consists of three main library components that provide the core functionality:

### binexport_shared

This is a utility library containing code shared with BinDiff. Its functionality includes:

- Protocol buffer definitions for the BinExport2 format
- Filesystem utilities
- Logging infrastructure
- Utility functions for hash computation
- String formatting

```mermaid
classDiagram
    class binexport_shared {
        +binexport2.proto
        +architectures.h
        +binexport.cc/h
        +util/filesystem
        +util/format
        +util/hash
        +util/logging
        +util/process
    }
```

Sources: [CMakeLists.txt:121-159]()

### binexport_core

This library contains the core logic for BinExport, including:

- Instruction and expression representation
- Basic block and function analysis
- Flow graph construction
- Call graph generation
- BinExport2 format writing

```mermaid
classDiagram
    class binexport_core {
        +address_references
        +base_types
        +basic_block
        +binexport2_writer
        +call_graph
        +comment
        +edge
        +entry_point
        +expression
        +flow_analysis
        +flow_graph
        +function
        +instruction
        +operand
    }
```

Sources: [CMakeLists.txt:222-277]()

### binexport_reader

This library provides functionality to read and parse BinExport files:

- Parsing BinExport protocol buffer format
- Reading call graphs
- Reading flow graphs
- Accessing instruction data

```mermaid
classDiagram
    class binexport_reader {
        +reader/call_graph
        +reader/flow_graph
        +reader/graph_utility
        +reader/instruction
    }
```

Sources: [CMakeLists.txt:290-305]()

## Disassembler Plugins

BinExport supports exporting binary analysis data from different disassemblers through dedicated plugins.

### IDA Pro Plugin

The IDA Pro plugin consists of:

- `binexport_plugin_shared`: IDA-specific utilities
- `binexportN_ida`: The main plugin (where N is the version number)

The plugin is built for both 32-bit and 64-bit address spaces using functions provided by the `FindIdaSdk.cmake` module.

```mermaid
graph TD
    subgraph "IDA Plugin Structure"
        main_plugin["main_plugin.cc
        - Plugin registration
        - UI integration"]
        
        arch_specific{{"Architecture Handlers"}}
        
        metapc["metapc.cc
        - x86/x64 support"]
        
        arm["arm.cc
        - ARM support"]
        
        mips["mips.cc
        - MIPS support"]
        
        ppc["ppc.cc
        - PowerPC support"]
        
        dalvik["dalvik.cc
        - Dalvik/Android support"]
        
        generic["generic.cc
        - Generic architecture support"]
    end
    
    main_plugin --> arch_specific
    arch_specific --> metapc
    arch_specific --> arm
    arch_specific --> mips
    arch_specific --> ppc
    arch_specific --> dalvik
    arch_specific --> generic
```

Sources: [ida/CMakeLists.txt:36-67](), [cmake/FindIdaSdk.cmake:369-381]()

### Binary Ninja Plugin

Similar to the IDA Pro plugin, the Binary Ninja plugin is built using the `binaryninjaapi` dependency:

- `binexportN_binaryninja`: The main plugin for Binary Ninja

The plugin integrates with Binary Ninja's API to export binary analysis data.

Sources: [CMakeLists.txt:284-287](), [cmake/BinExportDeps.cmake:104-144]()

## Testing the C++ Components

BinExport includes a testing framework that uses GoogleTest. Tests can be enabled with the `BINEXPORT_BUILD_TESTING` option:

```
cmake -DBINEXPORT_BUILD_TESTING=ON ..
```

After building, run the tests with:

```
ctest --output-on-failure
```

The tests verify the functionality of the various components, including:

- Utility functions
- File I/O
- Protocol buffer serialization/deserialization
- Graph algorithms

Sources: [CMakeLists.txt:45-48](), [CMakeLists.txt:166-202](), [CMakeLists.txt:306-322]()

## Conclusion

BinExport's C++ components form a modular and extensible system for exporting binary analysis data from different disassemblers. By following the build instructions outlined in this document, you can compile and use these components across different platforms.

The core libraries provide the fundamental functionality for representing and processing binary analysis data, while the disassembler plugins integrate with specific tools to enable the export process.

---

# Page: Java/Ghidra Components

# Java/Ghidra Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [java/build.gradle](java/build.gradle)
- [java/src/main/java/com/google/security/binexport/BinExport2Builder.java](java/src/main/java/com/google/security/binexport/BinExport2Builder.java)
- [java/src/main/java/com/google/security/binexport/BinExportExporter.java](java/src/main/java/com/google/security/binexport/BinExportExporter.java)
- [java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java](java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java)
- [java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java](java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java)
- [java/src/main/java/com/google/security/binexport/MnemonicMapper.java](java/src/main/java/com/google/security/binexport/MnemonicMapper.java)

</details>



This document describes the Java components of BinExport that integrate with the Ghidra disassembler, their architecture, and how to build them. For information about the C++ components used with IDA Pro and Binary Ninja, see [C++ Components](#2.1).

## Overview

The Java components of BinExport provide integration with the Ghidra disassembler platform. Unlike the C++ components used for IDA Pro and Binary Ninja, the Ghidra integration is implemented entirely in Java and uses Gradle as its build system. These components allow users to export binary analysis data from Ghidra into the BinExport2 protobuf format, which can then be used by tools like BinDiff.

**Key BinExport Ghidra Components:**

1. A Ghidra extension that implements the Exporter interface
2. A BinExport2 builder that transforms Ghidra's program representation
3. Support classes for mapping Ghidra concepts to BinExport format

### Component Architecture

```mermaid
graph TD
    subgraph "Ghidra Platform"
        GhidraProgram["Ghidra Program"]
        ExporterFramework["Exporter Framework"]
    end
    
    subgraph "BinExport Java Components"
        BinExportExporter["BinExportExporter\nImplements Ghidra's Exporter"]
        BinExport2Builder["BinExport2Builder\nTransforms Ghidra data to BinExport format"]
        MnemonicMappers["MnemonicMapper Implementations"]
    end
    
    subgraph "Output"
        BinExportFile[".BinExport File"]
    end
    
    GhidraProgram --> ExporterFramework
    ExporterFramework --> BinExportExporter
    BinExportExporter --> BinExport2Builder
    MnemonicMappers --> BinExport2Builder
    BinExport2Builder --> BinExportFile
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:1-1984](), [java/src/main/java/com/google/security/binexport/BinExportExporter.java:1-140]()

## Build System

BinExport's Ghidra components use Gradle as the build system. The build process is configured to handle Java source compilation, protobuf generation, and packaging the extension for Ghidra.

### Gradle Configuration

The build configuration is defined in `build.gradle` and includes:

- Java language version 21
- Protobuf plugin for generating Java code from .proto files
- Dependencies on protobuf-java library
- Integration with Ghidra's extension build system

```mermaid
flowchart TD
    subgraph "Build Process"
        gradle["gradle buildExtension"]
        protoc["Protobuf Code Generation"]
        compile["Java Compilation"]
        package["Package Extension"]
    end
    
    subgraph "Dependencies"
        protobufJava["protobuf-java 3.25.1"]
        ghidraAPI["Ghidra API"]
    end
    
    subgraph "Outputs"
        extension["BinExport Ghidra Extension (.zip)"]
    end
    
    gradle --> protoc
    protoc --> compile
    compile --> package
    package --> extension
    
    protobufJava --> compile
    ghidraAPI --> compile
```

Sources: [java/build.gradle:1-118](), [.github/workflows/gradle.yml:1-53]()

### GitHub Actions Workflow

A GitHub Actions workflow automates the build process for multiple Ghidra versions. This ensures compatibility with different Ghidra releases. The workflow:

1. Sets up Java 21
2. Installs the specified Ghidra version
3. Runs Gradle to build the extension
4. Uploads the build artifacts

The CI process builds against multiple Ghidra versions: latest, 11.1.2, 11.1.1, 11.1, 11.0.3, 11.0.2, 11.0.1, and 11.0.

Sources: [.github/workflows/gradle.yml:1-53]()

## Core Components

### BinExport2Builder

The `BinExport2Builder` is the central component responsible for transforming Ghidra's program representation into the BinExport2 format. It follows a builder pattern, allowing for configuration options to be set before building.

Key responsibilities include:

| Component | Responsibility |
|-----------|----------------|
| Meta Information | Export program metadata (architecture, timestamps, etc.) |
| Mnemonics | Map and export instruction mnemonics |
| Instructions | Export instruction data, bytes, and operands |
| Basic Blocks | Construct basic blocks from instructions |
| Flow Graphs | Generate control flow graphs from basic blocks |
| Call Graph | Build the program-wide call graph |
| Data References | Export data reference information |
| Strings | Export string information |
| Comments | Export code comments |

The builder's internal data flow is shown below:

```mermaid
flowchart TD
    subgraph "Input"
        program["Ghidra Program"]
        addrSet["Address Set View"]
    end
    
    subgraph "BinExport2Builder Steps"
        meta["buildMetaInformation()"]
        mnemonics["buildMnemonics()"]
        instructions["buildInstructions()"]
        basicBlocks["buildBasicBlocks()"]
        flowGraphs["buildFlowGraphs()"]
        callGraph["buildCallGraphAndModuleList()"]
        dataRefs["buildDataReferences()"]
        strings["buildStrings()"]
        comments["buildComments()"]
    end
    
    subgraph "Output"
        proto["BinExport2 Protocol Buffer"]
    end
    
    program --> meta
    addrSet --> meta
    meta --> mnemonics
    mnemonics --> instructions
    instructions --> basicBlocks
    basicBlocks --> flowGraphs
    flowGraphs --> callGraph
    callGraph --> dataRefs
    dataRefs --> strings
    strings --> comments
    comments --> proto
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:80-940]()

### BinExportExporter

`BinExportExporter` implements Ghidra's `Exporter` interface, allowing it to be used from Ghidra's file export menu. It serves as the entry point for the user interaction and configures the BinExport2Builder with the appropriate options.

The exporter provides several configuration options:

| Option | Description |
|--------|-------------|
| Subtract Imagebase | Whether to subtract the program image base from addresses |
| Remap mnemonics | Whether to convert Ghidra mnemonics to IDA Pro style |
| Prepend Namespace | Whether to include namespace prefix in function names |

Sources: [java/src/main/java/com/google/security/binexport/BinExportExporter.java:1-140]()

### Mnemonic Mappers

BinExport provides a pluggable mnemonic mapping system that can transform instruction mnemonics during the export process. This is particularly useful for compatibility with different disassemblers.

The system includes:

- `MnemonicMapper` interface - Defines the mapping contract
- `IdentityMnemonicMapper` - Default implementation that performs no transformation
- `IdaProMnemonicMapper` - Maps Ghidra mnemonics to IDA Pro style (e.g., lowercase for x86)

```mermaid
classDiagram
    class MnemonicMapper {
        <<interface>>
        +getInstructionMnemonic(Instruction) String
    }
    
    class IdentityMnemonicMapper {
        +getInstructionMnemonic(Instruction) String
    }
    
    class IdaProMnemonicMapper {
        -IdaProArchitecture idaArch
        -Map~String, String~ mapCache
        +IdaProMnemonicMapper(Language)
        +getInstructionMnemonic(Instruction) String
    }
    
    MnemonicMapper <|.. IdentityMnemonicMapper
    MnemonicMapper <|.. IdaProMnemonicMapper
```

Sources: [java/src/main/java/com/google/security/binexport/MnemonicMapper.java:1-31](), [java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java:1-19](), [java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java:1-60]()

## Expression and Operand Handling

A significant part of the BinExport2Builder deals with translating Ghidra's instruction operand representation into BinExport's expression model.

### Expression Model

BinExport uses a tree-like structure for representing instruction operands. The `buildOperandExpressions` method is responsible for parsing Ghidra's operand representation and constructing this tree.

The expression model handles various operand types:

- Registers
- Immediate values
- Memory references
- Operator expressions
- Size prefixes

The builder optimizes storage by deduplicating identical expressions and operands using the `expressionIndices` and `operandIndices` maps.

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:268-542]()

## Building the Ghidra Extension

### Requirements

- JDK 21 or later
- Gradle 8.7 or compatible
- Ghidra installation (supports versions 11.0 through 11.1.2 and latest)

### Build Steps

To build the BinExport Ghidra extension:

1. Set the Ghidra installation directory:
   ```
   export GHIDRA_INSTALL_DIR=/path/to/ghidra
   ```
   or pass it as a Gradle property:
   ```
   gradle -PGHIDRA_INSTALL_DIR=/path/to/ghidra buildExtension
   ```

2. Navigate to the Java directory and run the build:
   ```
   cd java
   gradle buildExtension
   ```

3. The built extension will be available in the `java/dist` directory

Sources: [java/build.gradle:15-107](), [.github/workflows/gradle.yml:23-46]()

### Installation

To install the extension in Ghidra:

1. Start Ghidra
2. Select File → Install Extensions
3. Click the "+" button
4. Navigate to and select the BinExport zip file from the `java/dist` directory
5. Restart Ghidra when prompted

After installation, the BinExport exporter will be available in Ghidra's File → Export menu.

## Data Flow During Export

```mermaid
flowchart TD
    subgraph "Ghidra Data Structures"
        Program["Ghidra Program"]
        Listing["Program Listing"]
        Memory["Program Memory"]
        Functions["Function Manager"]
        BBModel["Basic Block Model"]
    end
    
    subgraph "BinExport Processing"
        BE2Builder["BinExport2Builder"]
        Expressions["Expression Collection"]
        Operands["Operand Construction"]
        Instructions["Instruction Export"]
        BasicBlocks["Basic Block Construction"]
        FlowGraphs["Flow Graph Building"]
        CallGraph["Call Graph Creation"]
    end
    
    subgraph "Output Format"
        BinExport2Proto["BinExport2 Protobuf"]
        FileOutput[".BinExport File"]
    end
    
    Program --> BE2Builder
    Listing --> BE2Builder
    Memory --> BE2Builder
    Functions --> BE2Builder
    BBModel --> BE2Builder
    
    BE2Builder --> Expressions
    Expressions --> Operands
    Operands --> Instructions
    Instructions --> BasicBlocks
    BasicBlocks --> FlowGraphs
    FlowGraphs --> CallGraph
    CallGraph --> BinExport2Proto
    BinExport2Proto --> FileOutput
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:80-1984](), [java/src/main/java/com/google/security/binexport/BinExportExporter.java:75-113]()

## Summary

The Java/Ghidra components of BinExport provide a complete integration with the Ghidra disassembler platform. They enable users to export disassembly data in a format compatible with BinDiff and other analysis tools. The components follow Ghidra's extension architecture and are built using Gradle, with support for multiple Ghidra versions.

The core of the implementation is the `BinExport2Builder` class, which handles the complex transformation from Ghidra's internal representation to the BinExport2 protobuf format.

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_block.h](basic_block.h)
- [binexport.cc](binexport.cc)
- [call_graph.h](call_graph.h)
- [comment.cc](comment.cc)
- [dump_writer.cc](dump_writer.cc)
- [entry_point.cc](entry_point.cc)
- [entry_point.h](entry_point.h)
- [expression.cc](expression.cc)
- [expression.h](expression.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [function.cc](function.cc)
- [function.h](function.h)
- [instruction.cc](instruction.cc)
- [instruction.h](instruction.h)
- [library_manager.cc](library_manager.cc)
- [statistics_writer.cc](statistics_writer.cc)

</details>



This page documents the core data model used throughout BinExport to represent binary analysis data. The data model provides a uniform representation of disassembled binaries regardless of the source disassembler (IDA Pro, Binary Ninja, or Ghidra). For information about the serialization format of this data model, see [BinExport Format](#3.3).

## Overview of the Data Model

BinExport's data model is a hierarchical structure representing different levels of abstraction in binary code, from individual instruction components up to entire call graphs. This multi-level representation enables accurate binary diffing and analysis.

```mermaid
classDiagram
    direction TB
    class CallGraph {
        +FunctionEntryPoints functions
        +Edges edges
        +Comments comments
    }
    
    class FlowGraph {
        +Functions functions
        +Edges edges
        +ReconstructFunctions()
    }
    
    class Function {
        +Address entry_point
        +BasicBlocks basic_blocks
        +Edges edges
        +string name
        +FunctionType type
    }
    
    class BasicBlock {
        +Instructions instructions
        +Address entry_point
        +Address GetLastAddress()
    }
    
    class Instruction {
        +Address address
        +string mnemonic
        +Operands operands
        +int size
        +GetNextInstruction()
    }
    
    class Operand {
        +Expressions expressions
    }
    
    class Expression {
        +Type type
        +string symbol
        +int64_t immediate
        +Expression* parent
    }
    
    class EntryPoint {
        +Address address
        +Source source
        +IsFunctionPrologue()
        +IsCallTarget()
    }
    
    CallGraph o-- FlowGraph
    CallGraph o-- "0..*" Function
    FlowGraph o-- "0..*" Function
    Function o-- "0..*" BasicBlock
    Function *-- "0..*" FlowGraphEdge : edges
    BasicBlock o-- "0..*" Instruction
    Instruction o-- "0..*" Operand
    Operand o-- "0..*" Expression
    CallGraph o-- "0..*" EntryPoint
```

Sources: [instruction.h](), [function.h](), [flow_graph.h](), [call_graph.h](), [expression.h](), [entry_point.h]()

## Core Components

### Expressions

Expressions are the most fundamental building blocks in the BinExport data model. They represent atomic or compound elements of assembly instructions, such as registers, immediate values, operators, and memory references.

```mermaid
classDiagram
    class Expression {
        +static ExpressionCache expression_cache_
        +static StringCache string_cache_
        +Type type
        +string symbol
        +int64_t immediate
        +Expression* parent
        +uint16_t position
        +bool relocatable
        +int id
        +IsSymbol()
        +IsRegister()
        +IsImmediate()
        +IsOperator()
        +IsDereferenceOperator()
        +IsRelocation()
    }
    
    class Type {
        <<enumeration>>
        TYPE_MNEMONIC
        TYPE_SYMBOL
        TYPE_IMMEDIATE_INT
        TYPE_IMMEDIATE_FLOAT
        TYPE_OPERATOR
        TYPE_REGISTER
        TYPE_SIZEPREFIX
        TYPE_DEREFERENCE
        TYPE_NEWOPERAND
        TYPE_STACKVARIABLE
        TYPE_GLOBALVARIABLE
        TYPE_JUMPLABEL
        TYPE_FUNCTION
    }
    
    Expression o-- Type
```

Expression objects are immutable and uniquely identified by their properties using a flyweight pattern. The `Expression::Create()` method ensures that identical expressions share the same instance.

Expressions can be combined hierarchically to form expression trees representing complex operands. For example, a memory dereference like `[eax+4*ebx+8]` would be represented as a tree of expressions.

Sources: [expression.h:30-168](), [expression.cc:15-194]()

### Operands

Operands contain a collection of expressions that together form a complete operand of an instruction. Each operand can have multiple expressions in a hierarchical structure.

For example, the operand `[eax+4]` would consist of:
1. A dereference expression `[]`
2. An operator expression `+`
3. A register expression `eax`
4. An immediate expression `4`

Operands are organized as vectors of pointers to Expression objects, allowing for efficient storage and access.

Sources: [instruction.h:25](), [expression.h:170]()

### Instructions

Instructions represent assembly instructions with their address, mnemonic, operands, size, and flags. They maintain a reference to their operands and provide methods for retrieving and manipulating instruction properties.

```mermaid
classDiagram
    class Instruction {
        +Address address
        +string mnemonic
        +uint32_t operand_index
        +uint8_t operand_count
        +uint16_t in_degree
        +uint8_t size
        +GetAddress()
        +GetMnemonic()
        +GetOperandCount()
        +GetBytes()
        +IsFlow()
        +HasFlag()
        +SetFlag()
        +Render()
    }
    
    class Flags {
        <<enumeration>>
        FLAG_NONE
        FLAG_VISITED
        FLAG_FLOW
        FLAG_EXPORTED
        FLAG_BRANCH
        FLAG_LIB
        FLAG_INVALID
        FLAG_CALL
        FLAG_TABLE_START
        FLAG_NOP
        FLAG_ENTRY_POINT
    }
    
    Instruction o-- Flags
```

Instructions use a memory-efficient design pattern to minimize memory footprint:

1. Shared string cache for mnemonics
2. Thread-local storage for static data
3. Packed data structure to reduce memory overhead

Sources: [instruction.h:76-142](), [instruction.cc:15-476]()

### Basic Blocks

A basic block is a sequence of instructions with a single entry point (the first instruction) and potentially multiple exit points. The defining property is that if any instruction in the block is executed, all instructions in the block will be executed in sequence (unless an exception occurs).

```mermaid
classDiagram
    class BasicBlock {
        +static Cache cache_
        +InstructionRanges ranges_
        +int id_
        +Address GetEntryPoint()
        +Address GetLastAddress()
        +GetInstructionCount()
        +GetInstruction(Address)
        +AppendBlock(BasicBlock)
        +static Find(Address)
        +static FindContaining(Address)
    }
    
    class BasicBlockInstructions {
        +InstructionRanges ranges_
        +AddInstruction()
    }
    
    BasicBlock --> BasicBlockInstructions : created from
```

Basic blocks use a sophisticated caching mechanism that allows looking up blocks by address efficiently. They store instructions in "instruction ranges" to handle special cases like overlapping instructions and appended blocks.

Basic blocks are owned by Function objects and serve as nodes in the flow graph.

Sources: [basic_block.h:15-192](), [function.h:26]()

### Functions

Functions represent disassembled code functions with their entry point, basic blocks, edges between blocks, and metadata like name and type. They are the primary organizational units within the binary analysis.

```mermaid
classDiagram
    class Function {
        +Address entry_point_
        +BasicBlocks basic_blocks_
        +Edges edges_
        +string name_
        +string demangled_name_
        +FunctionType type_
        +int library_index_
        +AddBasicBlock()
        +AddEdge()
        +SortGraph()
        +GetTypeHeuristic()
        +GetEntryPoint()
        +GetName()
        +HasRealName()
        +GetBasicBlockForAddress()
    }
    
    class FunctionType {
        <<enumeration>>
        TYPE_NONE
        TYPE_STANDARD
        TYPE_LIBRARY
        TYPE_IMPORTED
        TYPE_THUNK
        TYPE_INVALID
    }
    
    Function o-- FunctionType
```

Functions maintain their own copy of the edges connecting their basic blocks and provide methods for navigating and analyzing the function structure, including identifying loop back edges through dominator tree analysis.

Sources: [function.h:15-128](), [function.cc:15-307]()

### Flow Graph

The flow graph represents the control flow between basic blocks across all functions in a binary. It handles the reconstruction of functions from instruction sequences, manages function boundaries, and provides methods for analyzing control flow.

```mermaid
flowchart TB
    subgraph "Flow Graph"
        direction TB
        FlowGraph["FlowGraph"]
        Functions["Functions Map"]
        Edges["Flow Graph Edges"]
        
        FlowGraph --- Functions
        FlowGraph --- Edges
    end
    
    subgraph "Function Reconstruction"
        direction TB
        CreateBasicBlocks["CreateBasicBlocks()"]
        MergeBasicBlocks["MergeBasicBlocks()"]
        FinalizeFunctions["FinalizeFunctions()"]
        
        CreateBasicBlocks --> MergeBasicBlocks
        MergeBasicBlocks --> FinalizeFunctions
    end
    
    FlowGraph --> CreateBasicBlocks
```

The flow graph implements sophisticated algorithms for reconstructing functions from disassembled instructions, including:

1. Identifying basic block boundaries
2. Merging consecutive basic blocks when appropriate
3. Building function structures from connected basic blocks
4. Handling edge cases like large functions, overlapping instructions, and non-returning calls

Sources: [flow_graph.h:15-128](), [flow_graph.cc:15-553]()

### Call Graph

The call graph represents the relationships between functions through function calls. It stores function entry points, call edges between functions, and associated metadata like comments.

```mermaid
classDiagram
    class CallGraph {
        +FunctionEntryPoints functions_
        +Edges edges_
        +Comments comments_
        +StringReferences string_references_
        +LibraryManager library_manager_
        +AddFunction()
        +AddEdge()
        +ScheduleEdgeAdd()
        +SortEdges()
        +CommitEdges()
        +AddComment()
        +GetComments()
    }
    
    class EdgeInfo {
        +Function* function_
        +Address source_
        +Address target_
        +int source_basic_block_id_
    }
    
    class Comment {
        +Address address
        +size_t operand_num
        +string* comment
        +Type type
        +bool repeatable
    }
    
    CallGraph *-- "*" EdgeInfo : edges
    CallGraph *-- "*" Comment : comments
```

The call graph maintains the relationships between functions in a binary and serves as the top-level structure in the BinExport data model.

Sources: [call_graph.h:15-107](), [comment.cc:15-46]()

### Entry Points

Entry points identify locations in the binary where code execution may begin, such as function entry points, call targets, or jump targets. They provide source information that indicates how they were identified.

```mermaid
classDiagram
    class EntryPoint {
        +Address address_
        +Source source_
        +int flags_
        +IsFunctionPrologue()
        +IsCallTarget()
        +IsExternal()
    }
    
    class Source {
        <<enumeration>>
        CODE_FLOW
        CALL_TARGET
        JUMP_ANY
        JUMP_DIRECT
        JUMP_INDIRECT
        JUMP_TABLE
        FUNCTION_SIGNATURE
        FUNCTION_PROLOGUE
        FUNCTION_PROLOGUE_MODEL
        FUNCTION_CHUNK
        ENTRY_POINT_IMAGE
        ENTRY_POINT_FILE
    }
    
    EntryPoint o-- Source
```

Entry points are critical for accurately identifying function boundaries during disassembly and analysis.

Sources: [entry_point.h:15-134](), [entry_point.cc:15-95]()

## Data Transformation and Flow

The BinExport data model supports the transformation of disassembler-specific data into a common format that can be serialized to the BinExport2 Protocol Buffer format. This enables interoperability between different disassemblers and analysis tools.

```mermaid
flowchart TD
    subgraph "Disassemblers"
        IDA["IDA Pro"]
        BN["Binary Ninja"]
        Ghidra["Ghidra"]
    end
    
    subgraph "BinExport Data Model"
        Instructions["Instructions"]
        BasicBlocks["Basic Blocks"]
        Functions["Functions"]
        FlowGraph["Flow Graph"]
        CallGraph["Call Graph"]
    end
    
    subgraph "Serialization"
        Proto["BinExport2 Protocol Buffer"]
    end
    
    IDA --> Instructions
    BN --> Instructions
    Ghidra --> Instructions
    
    Instructions --> BasicBlocks
    BasicBlocks --> Functions
    Functions --> FlowGraph
    Functions --> CallGraph
    
    FlowGraph --> Proto
    CallGraph --> Proto
    Instructions --> Proto
    BasicBlocks --> Proto
    Functions --> Proto
```

The transformation process typically involves these steps:

1. **Instruction Collection**: Gathering instructions from the disassembler
2. **Basic Block Identification**: Finding block boundaries
3. **Function Reconstruction**: Building functions from connected basic blocks
4. **Call Graph Construction**: Identifying relationships between functions
5. **Serialization**: Converting the in-memory data model to the BinExport2 format

Sources: [flow_graph.cc:86-207](), [flow_graph.cc:538-546](), [binexport.cc:15-67]()

## Memory Management and Optimization

The BinExport data model employs several optimization techniques to minimize memory usage while handling large binaries:

### Object Flyweight Pattern

The Expression class uses a flyweight pattern to ensure that identical expressions are stored only once, significantly reducing memory usage.

### Custom Memory Management

Most data model components use specialized data structures and memory management techniques:

1. **String Caching**: Strings like mnemonics and symbols are cached to avoid duplication
2. **Thread-local Storage**: Static data is stored in thread-local variables for thread safety
3. **Packed Structures**: Data structures use the `#pragma pack` directive to minimize padding
4. **Lazy Evaluation**: Some properties are computed on demand rather than stored

### Size Limitations

The FlowGraph implements size limitations to handle extremely large functions:

```
kMaxFunctionBasicBlocks = 10000
kMaxFunctionEdges = 10000
kMaxFunctionInstructions = 40000
```

These limits prevent excessive resource consumption when analyzing binaries with unusually large functions or when disassembly produces incorrect results.

Sources: [flow_graph.h:41-46](), [expression.cc:50-55](), [instruction.h:75](), [function.h:109-114]()

## Conclusion

BinExport's data model provides a comprehensive representation of binary code that supports accurate disassembly, analysis, and diffing. Its hierarchical structure from expressions to call graphs, combined with efficient memory management, enables the analysis of complex binaries across different disassemblers and platforms.

For details on how this data model is serialized, see [BinExport Format](#3.3), and for information about how it's used by specific disassembler plugins, see [Disassembler Integration](#4).

---

# Page: Instruction and Expression Model

# Instruction and Expression Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_block.h](basic_block.h)
- [call_graph.h](call_graph.h)
- [expression.cc](expression.cc)
- [expression.h](expression.h)
- [ida/arm.cc](ida/arm.cc)
- [ida/dalvik.cc](ida/dalvik.cc)
- [ida/flow_analysis.h](ida/flow_analysis.h)
- [ida/metapc.cc](ida/metapc.cc)
- [ida/mips.cc](ida/mips.cc)
- [ida/names.h](ida/names.h)
- [ida/ppc.cc](ida/ppc.cc)
- [instruction.cc](instruction.cc)
- [instruction.h](instruction.h)

</details>



This page documents the core data model for representing disassembled instructions and their operands in BinExport. The Instruction and Expression Model forms the foundation of how BinExport represents machine code, allowing for consistent representation across different disassemblers and architectures. For information about how control flow is represented on top of this model, see [Control Flow Representation](#3.2).

## Overview

BinExport's instruction and expression model uses a hierarchical representation:

1. **Instructions** contain a mnemonic and a set of operands
2. **Operands** are composed of expression trees
3. **Expressions** form hierarchical trees that represent complex operand structures

This representation allows for precise modeling of complex instruction operands across different CPU architectures while maintaining a consistent format for export.

```mermaid
classDiagram
    class Instruction {
        Address address
        string mnemonic
        uint16_t size
        Address next_instruction
        uint8_t flags
        Operands operands
    }
    class Operand {
        Expressions expressions
        CreateOperand()
    }
    class Expression {
        Type type
        string symbol
        int64_t immediate
        Expression* parent
        uint16_t position
        bool relocatable
        CreateSignature()
    }
    Instruction *-- "0..*" Operand : contains
    Operand *-- "1..*" Expression : contains
    Expression --> Expression : parent-child
```

Sources: [instruction.h:75-142](), [expression.h:30-168]()

## Instruction Class

The `Instruction` class is the top-level container representing a single machine instruction. It stores:

- Address: Memory location of the instruction
- Mnemonic: The instruction's operation code (e.g., "mov", "add")
- Size: Length of the instruction in bytes
- Next instruction: Address of the next instruction (for flow control)
- Flags: Bitfield indicating properties like whether it's a branch, call, etc.
- Operands: Collection of operand objects

Instructions are created by architecture-specific parsers like `ParseInstructionIdaMetaPc` for x86 architecture, which transform the disassembler's internal representation into BinExport's model.

```mermaid
flowchart TD
    subgraph "Instruction Creation"
        A["Disassembler-specific instruction\n(insn_t in IDA Pro)"] -->|"Architecture-specific parser\n(e.g., ParseInstructionIdaMetaPc)"| B["BinExport Instruction"]
        B --> C["Address: 0x1000"]
        B --> D["Mnemonic: 'mov'"]
        B --> E["Size: 5 bytes"]
        B --> F["Operands: [dst, src]"]
    end
```

Sources: [instruction.h:81-86](), [ida/metapc.cc:483-543]()

### Instruction Flags

Instructions have various flags stored in an 8-bit field representing their properties:

| Flag | Value | Description |
|------|-------|-------------|
| FLAG_NONE | 0 | No flags set |
| FLAG_VISITED | 1 << 0 | Instruction already visited during traversal |
| FLAG_FLOW | 1 << 1 | Execution flows to the next instruction |
| FLAG_EXPORTED | 1 << 2 | Instruction has been exported |
| FLAG_BRANCH | 1 << 2 | Instruction is a branch (same bit as EXPORTED) |
| FLAG_LIB | 1 << 3 | Matched by library signatures |
| FLAG_INVALID | 1 << 4 | Invalid instruction |
| FLAG_CALL | 1 << 5 | Instruction is a call |
| FLAG_TABLE_START | 1 << 6 | Switch/vtable starts at this address |
| FLAG_NOP | 1 << 7 | Instruction is a NOP |
| FLAG_ENTRY_POINT | 1 << 8 | Instruction is an entry point |

Sources: [instruction.h:32-73]()

## Expression Model

The `Expression` class represents atomic components within operands. Expressions can be:

- Registers (e.g., "eax", "r0")
- Immediate values (e.g., 0x1234)
- Operators (e.g., +, -, *)
- Memory dereferences (i.e., [ ])
- Size prefixes (e.g., "b4" for 4 bytes)
- Symbols (variable names, function names)

Expressions form trees through parent-child relationships, allowing for complex representation of operands. For efficiency, expressions are stored in a global cache to avoid duplication.

```mermaid
flowchart TD
    subgraph "Expression Types"
        TYPE_MNEMONIC["TYPE_MNEMONIC (0)"]
        TYPE_SYMBOL["TYPE_SYMBOL (1)"]
        TYPE_IMMEDIATE_INT["TYPE_IMMEDIATE_INT (2)"]
        TYPE_IMMEDIATE_FLOAT["TYPE_IMMEDIATE_FLOAT (3)"]
        TYPE_OPERATOR["TYPE_OPERATOR (4)"]
        TYPE_REGISTER["TYPE_REGISTER (5)"]
        TYPE_SIZEPREFIX["TYPE_SIZEPREFIX (6)"]
        TYPE_DEREFERENCE["TYPE_DEREFERENCE (7)"]
        TYPE_STACKVARIABLE["TYPE_STACKVARIABLE (9)"]
        TYPE_GLOBALVARIABLE["TYPE_GLOBALVARIABLE (10)"]
        TYPE_JUMPLABEL["TYPE_JUMPLABEL (11)"]
        TYPE_FUNCTION["TYPE_FUNCTION (12)"]
    end
```

Sources: [expression.h:35-52](), [expression.cc:30-66]()

### Expression Creation and Caching

Expressions are created using the static `Expression::Create()` method rather than direct construction. This method:

1. Creates a temporary expression instance
2. Computes a signature based on its properties
3. Checks if an expression with this signature already exists in the cache
4. Returns the cached expression if found, otherwise adds the new expression to the cache

This approach significantly reduces memory usage by ensuring expression objects are never duplicated.

```mermaid
flowchart LR
    A["Expression::Create()"] --> B{"Exists in\ncache?"}
    B -->|"Yes"| C["Return cached\nexpression"]
    B -->|"No"| D["Create new\nexpression"]
    D --> E["Add to cache"]
    E --> F["Return new\nexpression"]
```

Sources: [expression.cc:42-55](), [expression.h:70-75]()

## Expression Trees

Expressions form hierarchical trees to represent complex operands. Each expression can have a parent and multiple children, creating a structure that accurately captures the relationships between operand components.

For example, consider the x86 memory operand `[ebp + 8]`:

```mermaid
flowchart TD
    A["[ (TYPE_DEREFERENCE)"] --> B["+ (TYPE_OPERATOR)"]
    B --> C["ebp (TYPE_REGISTER)"]
    B --> D["8 (TYPE_IMMEDIATE_INT)"]
```

Here's a more complex example showing the tree for `dword ptr [eax + ecx*4 + 8]`:

```mermaid
flowchart TD
    SIZE["b4 (TYPE_SIZEPREFIX)"] --> DEREF["[ (TYPE_DEREFERENCE)"]
    DEREF --> PLUS1["+ (TYPE_OPERATOR)"]
    PLUS1 --> EAX["eax (TYPE_REGISTER)"]
    PLUS1 --> PLUS2["+ (TYPE_OPERATOR)"]
    PLUS2 --> MUL["* (TYPE_OPERATOR)"]
    PLUS2 --> IMM["8 (TYPE_IMMEDIATE_INT)"]
    MUL --> ECX["ecx (TYPE_REGISTER)"]
    MUL --> FOUR["4 (TYPE_IMMEDIATE_INT)"]
```

Sources: [ida/metapc.cc:133-217](), [ida/metapc.cc:220-283]()

## Architecture-Specific Parsing

BinExport includes parsers for various CPU architectures, including:

- x86/x64 (`ParseInstructionIdaMetaPc`)
- ARM (`ParseInstructionIdaArm`)
- MIPS (`ParseInstructionIdaMips`)
- PowerPC (`ParseInstructionIdaPpc`)
- Dalvik (`ParseInstructionIdaDalvik`)

Each architecture-specific parser understands the peculiarities of its instruction set and creates the appropriate expression trees.

```mermaid
flowchart TD
    subgraph "Architecture-Specific Parsing"
        RAW["Raw Disassembler Data"] --> PARSE["Architecture Parser"]
        PARSE -->|"x86/x64"| METAPC["ParseInstructionIdaMetaPc()"]
        PARSE -->|"ARM"| ARM["ParseInstructionIdaArm()"]
        PARSE -->|"MIPS"| MIPS["ParseInstructionIdaMips()"]
        PARSE -->|"PowerPC"| PPC["ParseInstructionIdaPpc()"]
        PARSE -->|"Dalvik"| DALVIK["ParseInstructionIdaDalvik()"]
        
        METAPC --> INSTRUCTION["BinExport Instruction"]
        ARM --> INSTRUCTION
        MIPS --> INSTRUCTION
        PPC --> INSTRUCTION
        DALVIK --> INSTRUCTION
    end
```

Sources: [ida/metapc.cc:483-543](), [ida/arm.cc:461-484](), [ida/mips.cc:286-309](), [ida/ppc.cc:607-631](), [ida/dalvik.cc:338-369]()

### Common Parsing Pattern

While each architecture has unique aspects, they all follow a similar pattern:

1. Check if the address is valid code
2. Extract the mnemonic
3. Determine the next instruction address (for flow control)
4. Parse the operands into expression trees
5. Return a new Instruction object

## Operand Handling

Operands are parsed according to their type. Common operand types include:

- Registers
- Immediate values
- Memory references
- Displacement expressions (e.g., `[base + index*scale + displacement]`)
- Phrase expressions (e.g., `[base + index]`)

BinExport includes specialized handler functions for each operand type:

```mermaid
flowchart TD
    PARSE["ParseOperandsIdaMetaPc()"] --> CHECK{"Operand\nType?"}
    CHECK -->|"o_reg"| REG["Register\nOperand"]
    CHECK -->|"o_imm"| IMM["HandleImmediate()"]
    CHECK -->|"o_mem"| MEM["HandleMemoryExpression()"]
    CHECK -->|"o_phrase"| PHRASE["HandlePhraseExpression()"]
    CHECK -->|"o_displ"| DISPL["HandleDisplacementExpression()"]
    
    REG --> EXPR["Create Expression\nTree"]
    IMM --> EXPR
    MEM --> EXPR
    PHRASE --> EXPR
    DISPL --> EXPR
```

Sources: [ida/metapc.cc:368-479]()

## Example: Parsing an x86 Instruction

Let's walk through how BinExport parses a simple x86 instruction like `mov eax, [ebx+4]`:

1. `ParseInstructionIdaMetaPc` is called with the raw instruction data
2. The function extracts the mnemonic "mov"
3. It then calls `ParseOperandsIdaMetaPc` to process the operands
4. For the first operand "eax", it creates a register expression
5. For the second operand "[ebx+4]":
   - Creates a dereference expression "["
   - Creates an operator expression "+"
   - Creates a register expression "ebx"
   - Creates an immediate expression "4"
   - Links them in the proper parent-child relationships
6. Returns a new Instruction object with the mnemonic and operands

This parsing logic is implemented in functions like `HandleDisplacementExpression` and `HandlePhraseExpression`.

## Rendering Instructions

BinExport can render instructions back to text format using the `Instruction::Render` method, which outputs the mnemonic followed by the rendered operands. The `RenderOperands` function traverses the expression trees and converts them back to a human-readable string.

```mermaid
flowchart TD
    INSTR["Instruction"] -->|"Render()"| TEXT["Human-readable text"]
    INSTR --> MNEMO["Get mnemonic"]
    INSTR --> OPS["Get operands"]
    OPS -->|"For each operand"| EXPR_TREE["Build expression tree"]
    EXPR_TREE --> RENDER["RenderExpression()"]
    RENDER --> FORMAT["Format according to\nexpression type"]
    MNEMO --> COMBINE["Combine mnemonic\nand operand strings"]
    FORMAT --> COMBINE
    COMBINE --> TEXT
```

Sources: [instruction.cc:358-362](), [instruction.cc:186-231](), [instruction.cc:49-161]()

## Integration with the Flow Graph

The Instruction and Expression Model integrates with the Flow Graph by allowing for expression substitutions. This enables the flow graph to replace certain expressions with more informative representations, such as replacing stack offsets with variable names.

For example, when BinExport identifies a stack variable, it can add an expression substitution to show the variable name instead of just the stack offset:

```
[ebp+8] → [ebp+arg_0]
```

These substitutions are stored in the flow graph and applied during rendering.

Sources: [ida/metapc.cc:198-201](), [ida/metapc.cc:306-309]()

## Summary

BinExport's Instruction and Expression Model provides a powerful and flexible representation of machine code instructions. By modeling operands as expression trees, it can accurately capture the structure of complex instructions across different architectures. This representation forms the foundation for BinExport's ability to export disassembled code in a consistent format that can be used for binary diffing and other analysis tasks.

---

# Page: Control Flow Representation

# Control Flow Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binexport.cc](binexport.cc)
- [comment.cc](comment.cc)
- [dump_writer.cc](dump_writer.cc)
- [entry_point.cc](entry_point.cc)
- [entry_point.h](entry_point.h)
- [flow_graph.cc](flow_graph.cc)
- [flow_graph.h](flow_graph.h)
- [function.cc](function.cc)
- [function.h](function.h)
- [ida/util.cc](ida/util.cc)
- [ida/util.h](ida/util.h)
- [library_manager.cc](library_manager.cc)
- [reader/flow_graph.cc](reader/flow_graph.cc)
- [reader/flow_graph.h](reader/flow_graph.h)
- [reader/graph_utility.h](reader/graph_utility.h)
- [reader/instruction.h](reader/instruction.h)
- [statistics_writer.cc](statistics_writer.cc)

</details>



This page documents how BinExport represents control flow structures of disassembled binaries. It covers the key data structures and algorithms for modeling basic blocks, edges between them, and how these are organized into functions. For information about how instructions and expressions are represented, see [Instruction and Expression Model](#3.1).

## Overview

BinExport's control flow representation enables accurate disassembly and analysis of binary code by organizing instructions into logical structures. The core components of this representation are:

1. **Entry Points** - Locations where code execution can begin
2. **Basic Blocks** - Sequences of instructions with a single entry and exit point
3. **Control Flow Edges** - Connections between basic blocks showing possible execution paths
4. **Functions** - Collections of basic blocks that form a callable unit of code

```mermaid
graph TD
    subgraph "Control Flow Elements"
        EP["Entry Points"] -->|identify| FN["Functions"]
        FN -->|contain| BB["Basic Blocks"]
        BB -->|contain| IN["Instructions"]
        BB -->|connected by| ED["Flow Graph Edges"]
        ED -->|form| CFG["Control Flow Graph"]
    end
```

Sources: [entry_point.h:27-78](), [function.h:36-125](), [flow_graph.h:33-125]()

## Entry Points

Entry points identify where execution can begin within a binary. BinExport uses these to locate function starts and other significant code locations. Entry points are managed by the `EntryPoint` class and can come from various sources.

### Entry Point Sources

Entry points are classified by their source, which indicates how they were discovered:

```mermaid
classDiagram
    class EntryPoint {
        +Address address_
        +Source source_
        +int flags_
        +IsFunctionPrologue()
        +IsCallTarget()
        +IsExternal()
    }
    
    class Source {
        <<enumeration>>
        CODE_FLOW
        CALL_TARGET
        JUMP_ANY
        JUMP_DIRECT
        JUMP_INDIRECT
        JUMP_TABLE
        JUMP_TABLE_BACKWARDS
        ADDRESS_TABLE
        RUNTIME_CALL_TARGET
        FUNCTION_SIGNATURE
        FUNCTION_PROLOGUE
        FUNCTION_PROLOGUE_MODEL
        FUNCTION_CHUNK
        ENTRY_POINT_IMAGE
        ENTRY_POINT_FILE
        PE64_EXCEPTION_INFO
        MSIL_EXCEPTION_RECORD
        GOLANG_TYPE_INFO
    }
    
    EntryPoint -- Source
```

Key entry point sources include:
- **Function prologues** - Identified by signature pattern matching
- **Call targets** - Locations that are called from elsewhere in the code
- **Jump targets** - Destinations of jump instructions
- **External sources** - Entry points defined in the binary's metadata

The `EntryPointManager` class tracks all entry points and provides methods to add new ones and query their status.

Sources: [entry_point.h:30-48](), [entry_point.h:61-73](), [entry_point.cc:15-95]()

## Basic Blocks

A basic block is a sequence of instructions with a single entry point (the first instruction) and a single exit point (the last instruction). Within a basic block, execution flows linearly with no branches in or out except at the entry and exit points.

```mermaid
graph TD
    subgraph "Basic Block Structure"
        I1["First Instruction (Entry Point)"]
        I2["Instruction"]
        I3["Last Instruction (Exit Point)"]
        
        I1 --> I2 --> I3
    end
    
    E1["Incoming Edge"] --> I1
    I3 --> E2["Outgoing Edge (Conditional)"]
    I3 --> E3["Outgoing Edge (Unconditional)"]
```

BinExport identifies basic block boundaries at:
- Function entry points
- Branch targets
- Instructions following conditional or unconditional branches
- Call targets
- Resynchronization points where overlapping instruction sequences merge

Sources: [flow_graph.cc:94-208](), [flow_graph.h:99-104]()

## Control Flow Edges

Flow graph edges connect basic blocks, representing possible execution paths through the program. Each edge has a source address (the last instruction of a basic block) and a target address (the first instruction of another basic block).

### Edge Types

BinExport represents several types of control flow edges:

```mermaid
classDiagram
    class FlowGraphEdge {
        +Address source
        +Address target
        +Type type
        +GetTypeName()
    }
    
    class EdgeType {
        <<enumeration>>
        TYPE_TRUE
        TYPE_FALSE
        TYPE_UNCONDITIONAL
        TYPE_SWITCH
    }
    
    FlowGraphEdge -- EdgeType
```

In the reader library, edge types are represented by flags:

```mermaid
classDiagram
    class EdgeType {
        <<enumeration>>
        kEdgeUnconditional
        kEdgeTrue
        kEdgeFalse
        kEdgeSwitch
        kEdgeLoop
    }
```

- **Unconditional edges** - Always taken (e.g., from a jump instruction)
- **Conditional edges** - True/False paths from a conditional branch
- **Switch edges** - Multiple possible targets from a switch/jump table
- **Loop edges** - Back edges that form cycles in the control flow graph

Sources: [reader/flow_graph.h:56-62](), [edge.h:19-37](), [flow_graph.cc:66-80]()

## Functions

Functions are collections of basic blocks that represent a logical unit of code. Each function has an entry point, basic blocks, and edges connecting them.

```mermaid
classDiagram
    class Function {
        +Address entry_point_
        +BasicBlocks basic_blocks_
        +Edges edges_
        +FunctionType type_
        +GetEntryPoint()
        +AddBasicBlock()
        +AddEdge()
        +GetBackEdges()
        +GetTypeHeuristic()
        +IsImported()
    }
    
    class FunctionType {
        <<enumeration>>
        TYPE_NONE
        TYPE_STANDARD
        TYPE_LIBRARY
        TYPE_IMPORTED
        TYPE_THUNK
        TYPE_INVALID
    }
    
    Function -- FunctionType
    Function -- "n" BasicBlock
    Function -- "m" FlowGraphEdge
```

### Function Types

Functions are categorized into several types:

- **Standard** - Normal user-defined functions
- **Library** - Functions from standard libraries
- **Imported** - Functions imported from external libraries
- **Thunk** - Small functions that redirect to other functions
- **Invalid** - Functions that were recognized but exceed size limits or have other issues

Sources: [function.h:40-47](), [function.h:36-125](), [function.cc:94-107]()

## Flow Graph Construction

BinExport constructs the control flow graph through a multi-stage process:

```mermaid
flowchart TD
    A["Find Entry Points"] --> B["Create Basic Blocks"]
    B --> C["Find Basic Block Breaks"]
    C --> D["Merge Basic Blocks"]
    D --> E["Finalize Functions"]

    subgraph "Find Basic Block Breaks"
        C1["Identify non-returning calls"]
        C2["Find resynchronization points"]
        C3["Identify branch targets"]
        C4["Identify call targets"]
    end
    
    subgraph "Finalize Functions"
        E1["Create Function objects"]
        E2["Collect basic blocks per function"]
        E3["Collect edges per function"]
        E4["Link with call graph"]
        E5["Apply size limits"]
    end
```

### 1. Finding Basic Block Breaks

BinExport identifies points where basic blocks should be divided:
- Non-returning calls (followed by invalid instructions or multi-byte nops)
- Resynchronization points where overlapping instruction sequences merge
- Branch targets
- Call targets (function entry points)

### 2. Creating Basic Blocks

Once break points are identified, BinExport:
- Follows code flow from entry points
- Groups instructions into basic blocks
- Creates edges between basic blocks
- Handles synthetic edges for basic block breaks

### 3. Merging Basic Blocks

Basic blocks are merged when:
- Source block has exactly one outgoing edge
- Target block has exactly one incoming edge
- Target block is not a function entry point
- Source block ≠ target block

### 4. Finalizing Functions

For each function entry point:
- A `Function` object is created
- Basic blocks reachable from the entry point are added
- Edges between those basic blocks are added
- The function is linked into the call graph
- Functions exceeding size limits are truncated or marked invalid

Sources: [flow_graph.cc:210-553](), [flow_graph.h:80-104]()

## Size Limitations

To prevent excessive memory usage and processing time, BinExport applies size limits to functions:

| Limit | Value | Description |
|-------|-------|-------------|
| `kMaxFunctionBasicBlocks` | 10,000 | Maximum basic blocks per function |
| `kMaxFunctionEarlyBasicBlocks` | 12,000 | Maximum basic blocks before merging |
| `kMaxFunctionEdges` | 10,000 | Maximum edges per function |
| `kMaxFunctionInstructions` | 40,000 | Maximum instructions per function |

Functions exceeding these limits are either truncated or marked as invalid to prevent analysis problems.

Sources: [flow_graph.h:41-46](), [flow_graph.cc:496-508]()

## Protocol Buffer Representation

In the BinExport2 protocol buffer format, control flow is represented through several message types:

```mermaid
classDiagram
    class BinExport2 {
        +Meta meta_information
        +FlowGraph[] flow_graph
        +BasicBlock[] basic_block
        +Instruction[] instruction
    }
    
    class FlowGraph {
        +int32 entry_basic_block_index
        +int32[] basic_block_index
        +Edge[] edge
    }
    
    class Edge {
        +int32 source_basic_block_index
        +int32 target_basic_block_index
        +Type type
        +bool is_back_edge
    }
    
    class BasicBlock {
        +InstructionIndex[] instruction_index
    }
    
    BinExport2 -- FlowGraph
    BinExport2 -- BasicBlock
    FlowGraph -- Edge
    BasicBlock -- InstructionIndex
```

The reader library provides classes to parse this representation and construct an in-memory graph using the Boost Graph Library. The `FlowGraph::FromBinExport2Proto` method converts from protocol buffer to the in-memory representation.

Sources: [reader/flow_graph.cc:162-258](), [reader/flow_graph.h:90-98]()

## Reader Library Control Flow Representation

The reader library (used for analyzing BinExport files) represents control flow using a slightly different model:

```mermaid
classDiagram
    class FlowGraph {
        -Graph graph_
        -Address entry_point_address_
        -Instructions instructions_
        +GetAddress()
        +GetInstructions()
        +GetVertex()
        +IsExitNode()
    }
    
    class VertexProperty {
        +uint32_t instruction_start
    }
    
    class EdgeProperty {
        +uint32_t flags
    }
    
    class Graph {
        <<boost::compressed_sparse_row_graph>>
    }
    
    FlowGraph -- Graph
    Graph -- VertexProperty
    Graph -- EdgeProperty
```

The reader library uses Boost's compressed sparse row graph for efficient representation and traversal of large control flow graphs.

Sources: [reader/flow_graph.h:40-65](), [reader/flow_graph.cc:156-296]()

## Back Edge Detection for Loop Analysis

BinExport can identify loops in functions using the Lengauer-Tarjan dominator tree algorithm:

```mermaid
flowchart TD
    A["Function::GetBackEdges()"] --> B["Create local Boost graph"]
    B --> C["Build dominator tree"]
    C --> D["For each edge"]
    D --> E["Check if target dominates source"]
    E -->|"Yes"| F["Mark as back edge (loop)"]
    E -->|"No"| G["Not a loop edge"]
```

Back edges are edges whose target dominates the source, indicating a loop in the control flow. This information is used for more advanced analyses and helps with binary diffing in BinDiff.

Sources: [function.cc:229-307]()

## Exit Node Identification

BinExport can identify exit nodes in a function's control flow:

```mermaid
flowchart TD
    A["IsExitNode()"] --> B["Check for outgoing edges"]
    B -->|"Has outgoing edges"| C["Not an exit node"]
    B -->|"No outgoing edges"| D["Check if basic block has instructions"]
    D -->|"No instructions"| E["Is exit node"]
    D -->|"Has instructions"| F["Check last instruction"]
    F -->|"Is jump to unknown"| G["Not an exit node"]
    F -->|"Not a jump"| H["Is exit node"]
```

Exit nodes are basic blocks without outgoing flow edges, unless the last instruction is a jump to an unknown location (which might be an unrecognized switch pattern).

Sources: [reader/flow_graph.cc:276-296]()

## Integration with Disassemblers

Each supported disassembler (IDA Pro, Binary Ninja, Ghidra) implements control flow analysis by:
1. Identifying entry points using disassembler-specific methods
2. Collecting instructions and basic blocks
3. Creating edges between basic blocks
4. Organizing basic blocks into functions
5. Serializing the control flow representation to the BinExport2 format

This standardized representation allows for consistent binary analysis across different disassemblers.

Sources: [flow_graph.cc:210-553]()

---

# Page: BinExport Format

# BinExport Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basic_block.cc](basic_block.cc)
- [binexport2.proto](binexport2.proto)
- [binexport2_writer.cc](binexport2_writer.cc)
- [call_graph.cc](call_graph.cc)
- [comment.h](comment.h)
- [tools/binexport2dump.cc](tools/binexport2dump.cc)

</details>



The BinExport format is a binary serialization format used to represent disassembled executables. It serves as the primary interchange format in the BinExport ecosystem, enabling the storage and transfer of disassembly data from various disassemblers (IDA Pro, Binary Ninja, Ghidra) to analysis tools such as BinDiff. This document describes the format structure, encoding, and organization of data within BinExport files.

For information about the instruction and expression model that forms the basis of this format, see [Instruction and Expression Model](#3.1). For details on control flow representation, see [Control Flow Representation](#3.2).

## 1. Format Overview

The BinExport format uses Google's Protocol Buffers (protobuf) for efficient binary serialization. The format is designed to be compact, deduplicating common elements to save space, while still maintaining all the information needed for binary analysis. Files using this format typically have a `.BinExport` or `.BinExport2` extension.

```mermaid
graph TD
    BE["BinExport2 Format (.BinExport)"] --> PROTO["Protocol Buffer Serialization"]
    PROTO --> DISK["Disk File"]
    
    IDA["IDA Pro"] -->|Export| BE
    BN["Binary Ninja"] -->|Export| BE
    GHIDRA["Ghidra"] -->|Export| BE
    
    BE -->|Import| BD["BinDiff"]
    BE -->|Read| BE2DUMP["binexport2dump"]
```

Sources: [binexport2.proto:15-48](), [binexport2_writer.cc:15-28]()

## 2. Protocol Buffer Schema

The BinExport format is defined by a Protocol Buffer schema in `binexport2.proto`. The root message is `BinExport2`, which contains all elements of the disassembled binary.

```mermaid
classDiagram
    class BinExport2 {
        Meta meta_information
        Expression[] expression
        Operand[] operand
        Mnemonic[] mnemonic
        Instruction[] instruction
        BasicBlock[] basic_block
        FlowGraph[] flow_graph
        CallGraph call_graph
        string[] string_table
        Comment[] comment
        Section[] section
        Library[] library
        Module[] module
    }
    
    BinExport2 *-- Meta
    BinExport2 *-- Expression
    BinExport2 *-- Operand
    BinExport2 *-- Instruction
    BinExport2 *-- BasicBlock
    BinExport2 *-- FlowGraph
    BinExport2 *-- CallGraph
    
    class Meta {
        string executable_name
        string executable_id
        string architecture_name
        int64 timestamp
    }
    
    class CallGraph {
        Vertex[] vertex
        Edge[] edge
    }
    
    class FlowGraph {
        int32[] basic_block_index
        int32 entry_basic_block_index
        Edge[] edge
    }
    
    class Instruction {
        uint64 address
        uint64[] call_target
        int32 mnemonic_index
        int32[] operand_index
        bytes raw_bytes
        int32[] comment_index
    }
```

Sources: [binexport2.proto:65-413]()

## 3. Key Components

### 3.1 Meta Information

The `Meta` message contains identifying information about the disassembled binary:

| Field | Description |
|-------|-------------|
| `executable_name` | Input binary filename (e.g., "insider_gcc.exe") |
| `executable_id` | Unique identifier (often SHA256 hash) |
| `architecture_name` | Architecture (e.g., "x86-32", "x86-64") |
| `timestamp` | Unix timestamp when the file was created |

Sources: [binexport2.proto:66-83](), [binexport2_writer.cc:801-805]()

### 3.2 Expression System

Expressions are the building blocks of operands. They represent atomic units like registers, immediates, or operators that make up complex operand trees.

```mermaid
graph TD
    OP["Operand: [ebx + 12]"] --> EXPR1["Expression: '['"]
    EXPR1 --> EXPR2["Expression: '+'"]
    EXPR2 --> EXPR3["Expression: 'ebx'"]
    EXPR2 --> EXPR4["Expression: '12'"]
```

Expression types include:
- `SYMBOL`: Named elements like labels
- `IMMEDIATE_INT`: Integer constants
- `IMMEDIATE_FLOAT`: Floating-point constants
- `OPERATOR`: Arithmetic or logical operators
- `REGISTER`: CPU registers
- `SIZE_PREFIX`: Size specifiers (e.g., "byte ptr")
- `DEREFERENCE`: Memory dereference operators

Sources: [binexport2.proto:144-175](), [binexport2_writer.cc:107-135]()

### 3.3 Instructions and Operands

Instructions represent machine code instructions with their operands:

| Field | Description |
|-------|-------------|
| `address` | Instruction address (stored only when needed) |
| `call_target` | Target addresses for call instructions |
| `mnemonic_index` | Index into mnemonic array |
| `operand_index` | Indices into operand array |
| `raw_bytes` | Machine code bytes of the instruction |
| `comment_index` | Associated comments |

Operands reference expressions that form operand trees.

Sources: [binexport2.proto:195-223](), [binexport2_writer.cc:238-284]()

### 3.4 Control Flow Structures

The format represents control flow through:

1. **Basic Blocks**: Groups of sequential instructions with no branches
2. **Flow Graphs**: Collections of basic blocks forming functions
3. **Call Graph**: Relationships between functions

```mermaid
graph TD
    subgraph "Control Flow Hierarchy"
        CG["Call Graph"] --> FG["Flow Graphs"]
        FG --> BB["Basic Blocks"]
        BB --> INST["Instructions"]
    end
```

Sources: [binexport2.proto:225-271](), [binexport2_writer.cc:286-429]()

### 3.5 Auxiliary Data

Additional data elements include:

- **Comments**: Text annotations for code
- **String References**: References to strings in the binary
- **Data References**: References to data in memory
- **Sections**: Memory sections from the binary
- **Libraries**: Referenced library information

Sources: [binexport2.proto:273-384](), [binexport2_writer.cc:565-682](), [call_graph.cc:183-205]()

## 4. Optimization Techniques

The BinExport format employs several optimization techniques to reduce file size:

### 4.1 Deduplication

Common elements (mnemonics, expressions, etc.) are stored once and referenced via indices:

```mermaid
graph LR
    subgraph "Deduplication Example"
        I1["Instruction 1"] -->|references| M1["mov"]
        I2["Instruction 2"] -->|references| M1
        I3["Instruction 3"] -->|references| M1
    end
```

Sources: [binexport2.proto:25-35](), [binexport2_writer.cc:77-103]()

### 4.2 Default Value Omission

Fields set to their default values are omitted during serialization to save space.

Sources: [binexport2.proto:49-55](), [binexport2_writer.cc:268-273]()

### 4.3 Instruction Address Encoding

Only instruction addresses that cannot be derived from the previous instruction are stored explicitly:

- Flow breaks (jumps, calls)
- Function entry points
- Overlapping instructions

Sources: [binexport2.proto:196-200](), [binexport2_writer.cc:256-266]()

### 4.4 Basic Block Instruction Ranges

Instead of storing individual instruction indices for basic blocks, the format uses instruction index ranges to reduce space:

```
BasicBlock {
  instruction_index { begin_index: 10, end_index: 15 }  // Instructions 10-14
}
```

Sources: [binexport2.proto:225-240](), [binexport2_writer.cc:286-351]()

## 5. File Format Comparison

BinExport2 offers significant improvements over its predecessor:

| Feature | BinExport (v1) | BinExport2 |
|---------|---------------|------------|
| Size | ~1.2MB | ~500KB |
| Compressed Size | ~199KB | ~107KB |
| Operands | Incomplete | Complete |
| Comment Types | Limited | Rich types |
| Serialization | Custom | Protocol Buffers |

Sources: [binexport2_writer.cc:15-28]()

## 6. Reading and Writing

### 6.1 Writing BinExport Files

The `BinExport2Writer` class handles the creation of BinExport files by serializing disassembly data into the Protocol Buffer format:

```mermaid
graph TD
    subgraph "BinExport2Writer Process"
        INIT["Initialize Writer"] --> META["Write Meta Info"]
        META --> EXPR["Write Expressions"]
        EXPR --> OP["Write Operands"]
        OP --> MNEM["Write Mnemonics"]
        MNEM --> INST["Write Instructions"]
        INST --> BB["Write Basic Blocks"]
        BB --> FG["Write Flow Graphs"]
        FG --> CG["Write Call Graph"]
        CG --> REFS["Write References"]
        REFS --> PROTO["Write Proto to File"]
    end
```

Sources: [binexport2_writer.cc:787-841]()

### 6.2 Reading BinExport Files

BinExport files can be read and parsed using Protocol Buffer libraries. The `binexport2dump` tool demonstrates how to read and display the contents of a BinExport file:

```mermaid
graph TD
    subgraph "binexport2dump Process"
        READ["Read File"] --> PARSE["Parse Proto"]
        PARSE --> META["Display Meta Info"]
        META --> FUNC["Display Functions"]
        FUNC --> DISASM["Display Disassembly"]
    end
```

Sources: [tools/binexport2dump.cc:148-284](), [tools/binexport2dump.cc:286-310]()

## 7. Use Cases

The primary use cases for the BinExport format include:

1. **Binary Diffing**: BinDiff uses BinExport files to compare and analyze differences between binaries
2. **Cross-Disassembler Analysis**: Enables analysis across different disassemblers (IDA, Binary Ninja, Ghidra)
3. **Disassembly Storage**: Compact representation for storing disassembled binaries
4. **External Analysis**: Allows third-party tools to work with disassembly data

Sources: [binexport2.proto:15-21]()

## 8. Limitations and Design Considerations

The format has some design limitations to be aware of:

1. **Comment Type Compatibility**: Not 100% backward compatible with all IDA comment types
2. **Default Value Dependency**: Changing default values in the schema could change how files are read
3. **Addressing vs. Indexing**: Uses indices rather than addresses for efficiency, requiring lookups

Sources: [binexport2.proto:35-55]()

---

# Page: Disassembler Integration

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

# Page: IDA Pro Plugin

# IDA Pro Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ida/digest.cc](ida/digest.cc)
- [ida/flow_analysis.cc](ida/flow_analysis.cc)
- [ida/main_plugin.cc](ida/main_plugin.cc)
- [ida/main_plugin.h](ida/main_plugin.h)
- [ida/names.cc](ida/names.cc)
- [ida/plugin.h](ida/plugin.h)
- [ida/ui.cc](ida/ui.cc)
- [ida/ui.h](ida/ui.h)
- [util/idb_export.cc](util/idb_export.cc)
- [util/idb_export.h](util/idb_export.h)

</details>



This document provides a comprehensive overview of the IDA Pro Plugin component within the BinExport system. The plugin enables exporting disassembly information from IDA Pro databases to BinExport's binary format, which can be used for binary diffing tools like BinDiff, as well as to text and statistics formats. For information on the Binary Ninja or Ghidra plugins, see [Binary Ninja Plugin](#4.2) or [Ghidra Plugin](#4.3) respectively.

## Overview

The IDA Pro Plugin integrates with IDA Pro's plugin infrastructure to provide export functionality for disassembled binaries. It supports three export formats:
1. **BinExport v2 Binary Format** - The primary export format used by BinDiff for binary diffing
2. **Text Dump** - A human-readable text representation of disassembly
3. **Statistics** - A format containing statistical information about the binary

The plugin can be used interactively through IDA's GUI or via command-line for batch processing.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        GUI["IDA Pro GUI"]
        CLI["Command Line Interface"]
    end
    
    subgraph "IDA Pro Plugin"
        Plugin["Plugin Class"]
        ExportIdb["ExportIdb Function"]
        
        subgraph "Export Modes"
            BinExport["BinExport Binary Format"]
            TextDump["Text Dump"]
            Statistics["Statistics"]
        end
        
        subgraph "Analysis Engines"
            FlowAnalysis["Flow Analysis"]
            CallGraph["Call Graph Construction"]
        end
    end
    
    subgraph "BinExport Core"
        Writer["BinExport2Writer / DumpWriter / StatisticsWriter"]
        Serialization["Protocol Buffer Serialization"]
    end
    
    GUI --> Plugin
    CLI --> Plugin
    Plugin --> ExportIdb
    ExportIdb --> FlowAnalysis
    ExportIdb --> CallGraph
    FlowAnalysis --> BinExport
    FlowAnalysis --> TextDump
    FlowAnalysis --> Statistics
    CallGraph --> BinExport
    CallGraph --> TextDump
    CallGraph --> Statistics
    BinExport --> Writer
    TextDump --> Writer
    Statistics --> Writer
    Writer --> Serialization
```

Sources: [ida/main_plugin.cc:91-132](), [ida/main_plugin.cc:133-145](), [ida/main_plugin.cc:156-166](), [ida/main_plugin.cc:176-186]()

## Plugin Architecture

The IDA Pro Plugin is implemented using a CRTP (Curiously Recurring Template Pattern) design to maintain plugin state without global variables. It uses IDA Pro's plugin API to register itself with the IDA environment.

### Plugin Registration and Lifecycle

The plugin has three main lifecycle phases:

1. **Initialization** (`Init`): Registers with IDA, sets up logging, and registers IDC functions
2. **Execution** (`Run`): Handles user interface or command-line actions to perform exports
3. **Termination** (`Terminate`): Cleans up resources when the plugin is unloaded

```mermaid
classDiagram
    class IdaPlugin {
        <<template>>
        +static T* instance()
        +static plugmod_t* Register()
        +virtual bool Init()
        +virtual bool Run(size_t)
        +virtual void Terminate()
    }
    
    class Plugin {
        +static constexpr char kComment[]
        +static constexpr char kHotKey[]
        +bool Init()
        +bool Run(size_t)
        +void Terminate()
        +bool x86_noreturn_heuristic()
        -bool alsologtostderr_
        -string log_filename_
        -bool x86_noreturn_heuristic_
    }
    
    class PluginContext {
        +bool idaapi run(size_t)
    }
    
    IdaPlugin <|-- Plugin
    IdaPlugin *-- PluginContext
```

Sources: [ida/plugin.h:33-75](), [ida/main_plugin.h:24-46](), [ida/main_plugin.cc:300-353](), [ida/main_plugin.cc:354-358](), [ida/main_plugin.cc:360-376]()

### Plugin Integration Points

The plugin integrates with IDA Pro through several mechanisms:

1. **UI Hook**: For handling IDA UI events, especially the `ui_ready_to_run` event for automated exports
2. **IDC Functions**: Registered to allow scripting from IDA's scripting language
3. **Plugin Menu**: Adds export options to IDA's interface

| Integration Point | Purpose | Implementation |
|-------------------|---------|----------------|
| UI Hook | Handles automated exports via command line | `UiHook` function |
| IDC Functions | Allows scripting exports | `IdcBinExportBinary`, `IdcBinExportText`, `IdcBinExportStatistics` |
| Plugin Menu | Provides GUI export options | Dialog box with export buttons |

Sources: [ida/main_plugin.cc:264-298](), [ida/main_plugin.cc:236-262](), [ida/main_plugin.cc:196-211]()

## Export Process

The export process is the core functionality of the plugin. It follows a structured sequence to transform IDA Pro's internal representation into the BinExport format.

### Export Workflow

```mermaid
sequenceDiagram
    participant User
    participant Plugin as "IDA Pro Plugin"
    participant IDB as "IDA Database"
    participant Analysis as "Flow Analysis"
    participant Writer as "Export Writer"
    
    User->>Plugin: Initiate Export
    Plugin->>IDB: Collect Entry Points
    Plugin->>IDB: Initialize Module Map
    Plugin->>Analysis: Invoke AnalyzeFlowIda
    activate Analysis
    Analysis->>IDB: Analyze Instructions
    Analysis->>Analysis: Build Flow Graph
    Analysis->>Analysis: Build Call Graph
    Analysis->>Analysis: Reconstruct Functions
    Analysis->>Writer: Write Export Data
    deactivate Analysis
    Writer-->>User: Output File
```

Sources: [ida/main_plugin.cc:91-132](), [ida/flow_analysis.cc:283-450]()

### Key Components of the Export Process

1. **Entry Point Collection**: Collects function starts and call targets as entry points for analysis
2. **Module Map Initialization**: Identifies imported functions
3. **Flow Analysis**: Analyzes control flow through instructions
4. **Call Graph Construction**: Builds a graph of function calls
5. **Flow Graph Reconstruction**: Reconstructs control flow graphs of functions
6. **Writing**: Serializes the collected data to the chosen output format

The central export function is `ExportIdb`:

```
ExportIdb
├── EntryPoints Collection
│   ├── Function Entry Points
│   └── Imported Functions
├── Flow Analysis (AnalyzeFlowIda)
│   ├── Instruction Parsing
│   ├── Flow Analysis
│   ├── Call Graph Construction
│   ├── Flow Graph Reconstruction
│   └── Function Reconstruction
└── Writer.Write (Binary/Text/Statistics)
```

Sources: [ida/main_plugin.cc:91-132](), [ida/flow_analysis.cc:283-450]()

## Export Formats

The plugin supports three different export formats, each with its own use case:

| Format | File Extension | Purpose | Implementation |
|--------|----------------|---------|----------------|
| BinExport Binary | .BinExport | Main format for binary diffing | `ExportBinary` |
| Text Dump | .txt | Human-readable representation | `ExportText` |
| Statistics | .statistics | Statistical analysis of binary | `ExportStatistics` |

### BinExport Binary Format

The BinExport binary format is the primary output format, used by tools like BinDiff. It uses Protocol Buffers for efficient serialization.

```mermaid
flowchart LR
    subgraph "Input"
        IDA["IDA Database"]
    end
    
    subgraph "Processing"
        EntryPoints["Entry Points"]
        Instructions["Instructions"]
        FlowGraph["Flow Graph"]
        CallGraph["Call Graph"]
    end
    
    subgraph "Output"
        BinExport2Writer["BinExport2Writer"]
        BinExportFile[".BinExport File"]
    end
    
    IDA --> EntryPoints
    EntryPoints --> Instructions
    Instructions --> FlowGraph
    Instructions --> CallGraph
    FlowGraph --> BinExport2Writer
    CallGraph --> BinExport2Writer
    BinExport2Writer --> BinExportFile
```

Sources: [ida/main_plugin.cc:133-145](), [binexport2_writer.h]()

## User Interface

The plugin provides a user interface through IDA Pro's dialog system, offering a straightforward way to choose between the different export formats.

### Export Dialog

The main dialog presents three options:
- BinExport v2 Binary Export
- Text Dump Export
- Statistics Export

When clicked, each button opens a file save dialog to specify the output location.

```mermaid
flowchart TD
    Start["Plugin Executed"]
    Dialog["Export Dialog"]
    BinaryButton["BinExport v2 Binary Export"]
    TextButton["Text Dump Export"]
    StatsButton["Statistics Export"]
    FileDialog["File Save Dialog"]
    Export["Perform Export"]
    
    Start --> Dialog
    Dialog --> BinaryButton
    Dialog --> TextButton
    Dialog --> StatsButton
    BinaryButton --> FileDialog
    TextButton --> FileDialog
    StatsButton --> FileDialog
    FileDialog --> Export
```

Sources: [ida/main_plugin.cc:147-154](), [ida/main_plugin.cc:167-174](), [ida/main_plugin.cc:187-194](), [ida/main_plugin.cc:196-211](), [ida/ui.cc:115-129]()

## Command-line Usage

For batch processing, the plugin supports command-line operation through IDA Pro's automation interface. This is particularly useful for processing multiple databases without user interaction.

### Command-line Parameters

The plugin accepts several command-line parameters to control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| BinExportAutoAction | Action to perform automatically | None |
| BinExportModule | Output directory or file | Temp directory |
| BinExportAlsoLogToStdErr | Log to stderr | FALSE |
| BinExportLogFile | Log file path | None |
| BinExportX86NoReturnHeuristic | Use X86 no-return heuristic | FALSE |

### Example Command-line Usage

To automate export from the command line:

```
ida.exe -A -OBinExportAutoAction:BinExportBinary -OBinExportModule:/path/to/output input.idb
```

This command will launch IDA Pro, load the database, automatically export it in binary format, and then exit.

Sources: [ida/main_plugin.cc:264-298](), [util/idb_export.cc:54-100]()

## Integration with BinExport Core

The IDA Pro Plugin integrates with the core BinExport functionality to transform IDA Pro's internal representation into the BinExport format.

```mermaid
flowchart TD
    subgraph "IDA Pro Plugin Components"
        Plugin["Plugin Class"]
        ExportIdb["ExportIdb"]
        AnalyzeFlowIda["AnalyzeFlowIda"]
    end
    
    subgraph "IDA Pro SDK"
        IDATypes["IDA Types (insn_t, op_t)"]
        IDAFunctions["IDA Functions (get_func, etc.)"]
    end
    
    subgraph "BinExport Core Components"
        Instruction["Instruction"]
        Expression["Expression"]
        FlowGraph["FlowGraph"]
        CallGraph["CallGraph"]
        Writer["Writer (BinExport2Writer/DumpWriter/StatisticsWriter)"]
    end
    
    Plugin --> ExportIdb
    ExportIdb --> AnalyzeFlowIda
    AnalyzeFlowIda --> Instruction
    AnalyzeFlowIda --> FlowGraph
    AnalyzeFlowIda --> CallGraph
    AnalyzeFlowIda --> Writer
    IDATypes --> AnalyzeFlowIda
    IDAFunctions --> AnalyzeFlowIda
    Instruction --> Writer
    Expression --> Writer
    FlowGraph --> Writer
    CallGraph --> Writer
```

Sources: [ida/main_plugin.cc:91-132](), [ida/flow_analysis.cc:283-450]()

### Name Resolution

A critical part of the integration is name resolution - translating from IDA Pro's internal names to BinExport's representation. This includes function names, variable names, and other named entities.

```mermaid
flowchart LR
    subgraph "IDA Pro Names"
        IDANames["IDA Names"]
        FuncNames["Function Names"]
        VarNames["Variable Names"]
        StrucNames["Structure Names"]
    end
    
    subgraph "BinExport Names"
        Names["Names in BinExport"]
        Comments["Comments"]
        References["References"]
    end
    
    IDANames --> Names
    FuncNames --> Names
    VarNames --> Names
    StrucNames --> Names
    Names --> Comments
    Names --> References
```

Sources: [ida/names.cc:476-516](), [ida/names.cc:518-656](), [ida/names.cc:658-797]()

## Troubleshooting and Diagnostics

The plugin includes comprehensive logging capabilities to assist with troubleshooting. Logs can be directed to IDA's output window, standard error, or a file.

### Common Issues and Solutions

| Issue | Potential Cause | Solution |
|-------|----------------|----------|
| Plugin not loading | Incompatible IDA version | Check version compatibility |
| Export fails | Corrupted IDB | Try reanalyzing the binary |
| Missing functions in export | Functions not recognized by IDA | Add function definitions manually in IDA |
| High memory usage | Very large binary | Use 64-bit version of IDA |

The plugin registers itself with IDA's addon system, allowing it to be listed in the About box:

```
addon_info_t addon_info;
addon_info.id = "com.google.binexport";
addon_info.name = kBinExportName;
addon_info.producer = "Google";
addon_info.version = kBinExportDetailedVersion;
addon_info.url = "https://github.com/google/binexport";
addon_info.freeform = kBinExportCopyright;
register_addon(&addon_info);
```

Sources: [ida/main_plugin.cc:300-353](), [ida/main_plugin.cc:331-338]()

## Conclusion

The IDA Pro Plugin is a critical component of the BinExport system, providing a bridge between IDA Pro's disassembly capabilities and BinExport's powerful binary analysis format. It offers several export formats, a user-friendly interface, and command-line capabilities for automation. The plugin is designed to handle complex binary analysis tasks while maintaining a simple user experience.

For details about the core data model used by this plugin, see [Data Model](#3), and for information about the BinExport file format itself, see [BinExport Format](#3.3).

---

# Page: Binary Ninja Plugin

# Binary Ninja Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binaryninja/CMakeLists.txt](binaryninja/CMakeLists.txt)
- [binaryninja/log_sink.cc](binaryninja/log_sink.cc)
- [binaryninja/log_sink.h](binaryninja/log_sink.h)
- [binaryninja/main_plugin.cc](binaryninja/main_plugin.cc)
- [binaryninja/main_plugin.h](binaryninja/main_plugin.h)
- [edge.cc](edge.cc)

</details>



This document describes the Binary Ninja plugin component of BinExport, which enables exporting binary analysis data from Binary Ninja to the BinExport format. This exported data can then be used by tools like BinDiff for binary diffing and analysis. For information about other disassembler integrations, see [IDA Pro Plugin](#4.1) and [Ghidra Plugin](#4.3).

## Overview

The Binary Ninja plugin provides a seamless way to export analysis data from Binary Ninja to the standard BinExport format. It implements a robust analysis pipeline that extracts instructions, basic blocks, functions, flow graphs, and call graphs from Binary Ninja's analysis engine and serializes them into the BinExport protobuf format.

The plugin appears as a command in Binary Ninja's UI and exports the currently analyzed binary to a `.BinExport` file in the same directory as the original binary.

Sources: [binaryninja/main_plugin.cc:540-546](), [binaryninja/main_plugin.h:29-51]()

## Architecture

### Plugin Integration Architecture

```mermaid
flowchart TD
    subgraph "Binary Ninja"
        BN_UI["Binary Ninja UI"]
        BinaryView["BinaryView"]
        Function["Function"]
        BasicBlock["BasicBlock"]
        Instruction["InstructionInfo/Tokens"]
    end

    subgraph "BinExport Binary Ninja Plugin"
        Plugin["Plugin Class"]
        ExportBinary["ExportBinary"]
        ExportBinaryView["ExportBinaryView"]
        AnalyzeFlow["AnalyzeFlowBinaryNinja"]
        ParseInstruction["ParseInstructionBinaryNinja"]
    end

    subgraph "BinExport Core"
        BinExport2Writer["BinExport2Writer"]
        FlowGraph["FlowGraph"]
        CallGraph["CallGraph"]
        Instructions["Instructions"]
    end

    BinExportFile[".BinExport File"]

    BN_UI --> Plugin
    Plugin -- "Run()" --> ExportBinary
    ExportBinary --> ExportBinaryView
    ExportBinaryView --> AnalyzeFlow
    
    BinaryView --> ExportBinaryView
    Function --> AnalyzeFlow
    BasicBlock --> AnalyzeFlow
    Instruction --> ParseInstruction
    
    AnalyzeFlow --> ParseInstruction
    ParseInstruction --> Instructions
    AnalyzeFlow --> FlowGraph
    AnalyzeFlow --> CallGraph
    
    Instructions --> BinExport2Writer
    FlowGraph --> BinExport2Writer
    CallGraph --> BinExport2Writer
    
    BinExport2Writer --> BinExportFile
```

Sources: [binaryninja/main_plugin.cc:488-538](), [binaryninja/main_plugin.cc:329-486]()

## Installation

The Binary Ninja plugin is compiled as a shared library using CMake. To install the plugin:

1. Build BinExport from source following the instructions in [Build System](#2).
2. The resulting plugin will be a shared library named according to your platform:
   - Windows: `binexport_binary_ninja.dll`
   - macOS: `binexport_binary_ninja.dylib`
   - Linux: `binexport_binary_ninja.so`
3. Copy this file to your Binary Ninja plugins directory:
   - User plugins directory: `~/.binaryninja/plugins/`
   - Or the system-wide plugins directory in your Binary Ninja installation

Sources: [binaryninja/CMakeLists.txt:15-36]()

## Export Process

### Export Workflow

```mermaid
flowchart TD
    Start["Plugin Run() called"]
    GetFilename["Get output filename with .BinExport extension"]
    ExportBinary["Call ExportBinary"]
    GetHash["Compute SHA256 hash of input file"]
    CreateWriter["Create BinExport2Writer"]
    ExportView["Call ExportBinaryView"]
    CollectEntryPoints["Collect entry points from functions"]
    AnalyzeFlow["Call AnalyzeFlowBinaryNinja"]
    ExportComplete["Export Complete"]
    
    Start --> GetFilename
    GetFilename --> ExportBinary
    ExportBinary --> GetHash
    GetHash --> CreateWriter
    CreateWriter --> ExportView
    ExportView --> CollectEntryPoints
    CollectEntryPoints --> AnalyzeFlow
    AnalyzeFlow --> ExportComplete
```

Sources: [binaryninja/main_plugin.cc:488-528](), [binaryninja/main_plugin.cc:530-538](), [binaryninja/main_plugin.cc:540-546]()

### Flow Analysis Process

```mermaid
flowchart TD
    subgraph "AnalyzeFlowBinaryNinja"
        Start["Start Analysis"]
        InitializeData["Initialize data structures"]
        ProcessEntryPoints["Process entry points"]
        GetBasicBlocks["Get basic blocks for address"]
        ParseInstruction["Parse instruction"]
        AnalyzeFlow["Analyze instruction flow"]
        AddToInstructions["Add to instructions list"]
        SortInstructions["Sort instructions"]
        ReconstructFlowGraph["Reconstruct flow graph"]
        ReconstructFunctions["Reconstruct functions"]
        FunctionPostProcess["Post-process functions"]
        WriteExport["Write export data"]
    end

    Start --> InitializeData
    InitializeData --> ProcessEntryPoints
    ProcessEntryPoints --> GetBasicBlocks
    GetBasicBlocks --> ParseInstruction
    ParseInstruction --> AnalyzeFlow
    AnalyzeFlow --> AddToInstructions
    AddToInstructions --"More entry points"--> ProcessEntryPoints
    AddToInstructions --"All entry points processed"--> SortInstructions
    SortInstructions --> ReconstructFlowGraph
    ReconstructFlowGraph --> ReconstructFunctions
    ReconstructFunctions --> FunctionPostProcess
    FunctionPostProcess --> WriteExport
```

Sources: [binaryninja/main_plugin.cc:329-486]()

## Core Components

### Instruction Parsing

The Binary Ninja plugin extracts instruction information using Binary Ninja's API and converts it to BinExport's instruction model:

| Binary Ninja Source | BinExport Component |
|---------------------|---------------------|
| `InstructionInfo` | Base instruction data |
| `InstructionTextToken` | Mnemonic and operand text |
| Branch information | Flow graph edges |
| Cross-references | Address references |

The `ParseInstructionBinaryNinja` function ([binaryninja/main_plugin.cc:165-197]()) is responsible for converting Binary Ninja's instruction representation to BinExport's `Instruction` class.

Sources: [binaryninja/main_plugin.cc:151-159](), [binaryninja/main_plugin.cc:165-197]()

### Flow Analysis

Flow analysis is a critical part of the export process. The plugin:

1. Extracts branch information from instructions
2. Determines instruction flow types (conditional, unconditional, call)
3. Adds appropriate edges to the flow graph
4. Records address references for cross-references
5. Identifies function boundaries

The `AnalyzeFlow` function ([binaryninja/main_plugin.cc:199-327]()) handles the analysis of instruction flow.

Sources: [binaryninja/main_plugin.cc:199-327]()

### Architecture Detection

The plugin detects the architecture of the analyzed binary and maps it to BinExport's architecture naming scheme:

| Binary Ninja Architecture | BinExport Architecture |
|---------------------------|------------------------|
| x86, x86_64 | x86-32, x86-64 |
| arm, aarch64, thumb | ARM-32, ARM-64 |
| mips | MIPS-32, MIPS-64 |
| ppc | PowerPC-32, PowerPC-64 |
| Other | GENERIC |

Sources: [binaryninja/main_plugin.cc:66-106]()

## Usage

The plugin adds a command to Binary Ninja's UI labeled "Export to BinDiff binary or text dump". To use the plugin:

1. Open a binary file in Binary Ninja
2. Wait for analysis to complete
3. Select the plugin command from the menu or context menu
4. The plugin will export the binary to a file with the same name as the input file but with a `.BinExport` extension

Sources: [binaryninja/main_plugin.cc:540-546](), [binaryninja/main_plugin.cc:561-563](), [binaryninja/main_plugin.h:31-32]()

## Binary Ninja Integration

### Plugin Registration

The plugin is registered with Binary Ninja through the `CorePluginInit` function, which is called by Binary Ninja when loading the plugin:

```mermaid
sequenceDiagram
    participant "Binary Ninja" as BN
    participant "Plugin" as P
    
    BN->>P: CorePluginInit()
    P->>P: Plugin::instance()->Init()
    P->>BN: InitLogging()
    P->>BN: PluginCommand::Register()
    BN-->>P: return true
    
    Note over BN,P: Later, when command is executed
    
    BN->>P: Plugin::Run(BinaryView*)
    P->>P: ExportBinary()
    P-->>BN: Complete
```

Sources: [binaryninja/main_plugin.cc:548-566](), [binaryninja/main_plugin.cc:570-584]()

### ABI Compatibility

The plugin implements Binary Ninja's plugin ABI through the `CorePluginABIVersion` function, which returns `BN_MINIMUM_CORE_ABI_VERSION` to ensure compatibility with Binary Ninja's API.

Sources: [binaryninja/main_plugin.cc:570-580]()

## Logging

The plugin integrates with BinExport's logging system through a custom `BinaryNinjaLogSink` class that redirects log messages to Binary Ninja's logging system:

| BinExport Log Severity | Binary Ninja Log Level |
|------------------------|------------------------|
| `kInfo` | `InfoLog` |
| `kWarning` | `WarningLog` |
| `kError`, `kFatal` | `ErrorLog` |

Sources: [binaryninja/log_sink.cc:15-47](), [binaryninja/log_sink.h:15-31]()

---

# Page: Ghidra Plugin

# Ghidra Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [java/ghidra_scripts/BinExport.java](java/ghidra_scripts/BinExport.java)
- [java/src/main/java/com/google/security/binexport/BinExport2Builder.java](java/src/main/java/com/google/security/binexport/BinExport2Builder.java)
- [java/src/main/java/com/google/security/binexport/BinExportExporter.java](java/src/main/java/com/google/security/binexport/BinExportExporter.java)
- [java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java](java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java)
- [java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java](java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java)
- [java/src/main/java/com/google/security/binexport/MnemonicMapper.java](java/src/main/java/com/google/security/binexport/MnemonicMapper.java)

</details>



The Ghidra Plugin is a Java-based component of BinExport that exports Ghidra disassembly data into the BinExport v2 format. This allows Ghidra users to export their analysis results for use with tools like BinDiff for binary diffing. For information about other disassembler plugins, see [IDA Pro Plugin](#4.1) and [Binary Ninja Plugin](#4.2).

## Integration with Ghidra

The Ghidra plugin integrates with Ghidra's user interface as an export option and can also be run as a script in both GUI and headless modes.

### UI Integration

The plugin is integrated into Ghidra's export system, appearing as "Binary BinExport (v2) for BinDiff" in the export dialog. This integration is implemented through the `BinExportExporter` class which extends Ghidra's `Exporter` class.

```mermaid
flowchart TD
    subgraph "Ghidra UI Integration"
        GhidraUI["Ghidra UI"]
        ExportMenu["Export Menu"]
        ExportDialog["Export Dialog"]
        BinExportExporterUI["BinExportExporter\n(UI Component)"]
        OptionsDialog["Export Options Dialog"]
    end

    subgraph "Export Process"
        BinExportExporter["BinExportExporter"]
        BinExport2Builder["BinExport2Builder"]
        ProtoBuf["Protocol Buffer Serialization"]
        BinExportFile[".BinExport File"]
    end
    
    GhidraUI --> ExportMenu
    ExportMenu --> ExportDialog
    ExportDialog --> BinExportExporterUI
    BinExportExporterUI --> OptionsDialog
    OptionsDialog --> BinExportExporter
    
    BinExportExporter --> BinExport2Builder
    BinExport2Builder --> ProtoBuf
    ProtoBuf --> BinExportFile
```

Sources: [java/src/main/java/com/google/security/binexport/BinExportExporter.java:38-140]()

### Headless Operation

The plugin can also be used in headless mode through the `BinExport.java` script, which is useful for batch processing or integration with automated workflows.

```mermaid
flowchart LR
    subgraph "Headless Mode"
        GhidraScript["analyzeHeadless Command"]
        BinExportScript["BinExport.java Script"]
        BinExportProps["BinExport.properties"]
    end

    subgraph "Export Process"
        BinExport2Builder["BinExport2Builder"]
        ProtoBuf["Protocol Buffer Serialization"]
        BinExportFile[".BinExport File"]
    end
    
    GhidraScript --> BinExportScript
    BinExportProps -- "configuration options" --> BinExportScript
    BinExportScript --> BinExport2Builder
    BinExport2Builder --> ProtoBuf
    ProtoBuf --> BinExportFile
```

Sources: [java/ghidra_scripts/BinExport.java:16-117](), [README.md:192-227]()

## Core Components

The Ghidra plugin consists of several key components that work together to transform Ghidra's program representation into the BinExport format.

### BinExport2Builder

The `BinExport2Builder` class is the core component responsible for exporting Ghidra's disassembly data to the BinExport format. It processes Ghidra's program model and builds the corresponding Protocol Buffer representations.

```mermaid
classDiagram
    class BinExport2Builder {
        -builder: Builder
        -program: Program
        -addrSet: AddressSetView
        -listing: Listing
        -bbModel: BasicBlockModel
        -mnemonicMapper: MnemonicMapper
        -addressOffset: long
        -prependNamespace: boolean
        +setMnemonicMapper(mapper: MnemonicMapper)
        +setAddressOffset(offset: long)
        +setPrependNamespace(isPrepended: boolean)
        +build(monitor: TaskMonitor): BinExport2
    }
    
    class MnemonicMapper {
        <<interface>>
        +getInstructionMnemonic(instr: Instruction): String
    }
    
    class IdentityMnemonicMapper {
        +getInstructionMnemonic(instr: Instruction): String
    }
    
    class IdaProMnemonicMapper {
        -idaArch: IdaProArchitecture
        -mapCache: Map<String, String>
        +getInstructionMnemonic(instr: Instruction): String
    }
    
    MnemonicMapper <|.. IdentityMnemonicMapper
    MnemonicMapper <|.. IdaProMnemonicMapper
    BinExport2Builder --> MnemonicMapper
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:76-80](), [java/src/main/java/com/google/security/binexport/MnemonicMapper.java:19-30](), [java/src/main/java/com/google/security/binexport/IdentityMnemonicMapper.java:17-18](), [java/src/main/java/com/google/security/binexport/IdaProMnemonicMapper.java:28-59]()

### BinExportExporter

The `BinExportExporter` class integrates the exporter into Ghidra's user interface, providing options for exporting and handling the actual export process.

```mermaid
classDiagram
    class Exporter {
        <<abstract>>
        +export(file: File, domainObj: DomainObject, addrSet: AddressSetView, monitor: TaskMonitor): boolean
        +getOptions(domainObjectService: DomainObjectService): List~Option~
        +setOptions(options: List~Option~): void
    }
    
    class BinExportExporter {
        -subtractImagebase: boolean
        -remapMnemonics: boolean
        -prependNamespace: boolean
        +export(file: File, domainObj: DomainObject, addrSet: AddressSetView, monitor: TaskMonitor): boolean
        +getOptions(domainObjectService: DomainObjectService): List~Option~
        +setOptions(options: List~Option~): void
    }
    
    Exporter <|-- BinExportExporter
    BinExportExporter --> "1" BinExport2Builder : creates
```

Sources: [java/src/main/java/com/google/security/binexport/BinExportExporter.java:38-140]()

## Export Process

The BinExport2Builder is responsible for the actual export process, which involves several steps:

1. Collecting and processing meta information
2. Building expression and operand representations
3. Processing instructions and basic blocks
4. Constructing flow graphs and call graphs
5. Handling data references and strings
6. Serializing to the BinExport2 Protocol Buffer format

```mermaid
flowchart TD
    subgraph "Export Process Flow"
        MetaInfo["Build Meta Information"]
        Mnemonics["Build Mnemonics"]
        Instructions["Build Instructions"]
        BasicBlocks["Build Basic Blocks"]
        FlowGraphs["Build Flow Graphs"]
        CallGraphs["Build Call Graph and Module List"]
        DataRefs["Build Data References"]
        Strings["Build Strings"]
        Comments["Build Comments"]
        Serialize["Serialize to Protocol Buffer"]
    end
    
    MetaInfo --> Mnemonics
    Mnemonics --> Instructions
    Instructions --> BasicBlocks
    BasicBlocks --> FlowGraphs
    FlowGraphs --> CallGraphs
    CallGraphs --> DataRefs
    DataRefs --> Strings
    Strings --> Comments
    Comments --> Serialize
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:145-161](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:608-625](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:627-704](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:706-744](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:746-816]()

### Instruction and Operand Processing

The BinExport2Builder processes Ghidra's instruction and operand representations, building expression trees that represent the semantics of each instruction.

```mermaid
flowchart LR
    subgraph "Instruction Processing"
        Instruction["Ghidra Instruction"]
        Operands["Instruction Operands"]
        ExpressionBuilder["Build Expression Trees"]
        OperandBuilder["Build Operands"]
    end
    
    subgraph "BinExport Representation"
        Expressions["BinExport2 Expressions"]
        BinExportOperands["BinExport2 Operands"]
        BinExportInstructions["BinExport2 Instructions"]
    end
    
    Instruction --> Operands
    Operands --> ExpressionBuilder
    ExpressionBuilder --> Expressions
    Expressions --> OperandBuilder
    OperandBuilder --> BinExportOperands
    BinExportOperands --> BinExportInstructions
    Instruction --> BinExportInstructions
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:185-267](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:269-542](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:544-606]()

### Control Flow and Call Graph Construction

BinExport2Builder constructs flow graphs and call graphs from Ghidra's program model, mapping basic blocks and functions to their BinExport2 representations.

```mermaid
flowchart TD
    subgraph "Ghidra Program Model"
        GhidraFunctions["Functions"]
        GhidraBasicBlocks["Basic Blocks"]
        GhidraInstructions["Instructions"]
        GhidraFlows["Flow References"]
        GhidraCalls["Call References"]
    end
    
    subgraph "BinExport2 Representation"
        BinExportFlowGraphs["Flow Graphs"]
        BinExportBasicBlocks["Basic Blocks"]
        BinExportInstructions["Instructions"]
        BinExportEdges["Flow Graph Edges"]
        BinExportCallGraph["Call Graph"]
        BinExportVertices["Call Graph Vertices"]
    end
    
    GhidraFunctions --> GhidraBasicBlocks
    GhidraBasicBlocks --> GhidraInstructions
    GhidraBasicBlocks --> GhidraFlows
    GhidraFunctions --> GhidraCalls
    
    GhidraFunctions --> BinExportFlowGraphs
    GhidraBasicBlocks --> BinExportBasicBlocks
    GhidraInstructions --> BinExportInstructions
    GhidraFlows --> BinExportEdges
    GhidraCalls --> BinExportCallGraph
    GhidraFunctions --> BinExportVertices
    
    BinExportFlowGraphs --> BinExportBasicBlocks
    BinExportFlowGraphs --> BinExportEdges
    BinExportCallGraph --> BinExportVertices
```

Sources: [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:706-744](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:746-816](), [java/src/main/java/com/google/security/binexport/BinExport2Builder.java:819-916]()

## Plugin Options

The Ghidra plugin provides several configuration options to control the export process, primarily focused on improving compatibility with IDA Pro.

### IDA Pro Compatibility Options

Three main options are available to improve compatibility with IDA Pro exports:

1. **Subtract Imagebase**: Subtracts the program's image base from addresses for export, which can help with matching functions between different disassemblers.
2. **Remap Mnemonics**: Remaps Ghidra's instruction mnemonics to match IDA Pro's style (e.g., converting to lowercase for x86).
3. **Prepend Namespace to Function Names**: Adds namespace prefixes to function names for better matching with IDA Pro's naming conventions.

```mermaid
flowchart TD
    subgraph "Export Options"
        SubtractImagebase["Subtract Imagebase\n(addressOffset)"]
        RemapMnemonics["Remap Mnemonics\n(MnemonicMapper)"]
        PrependNamespace["Prepend Namespace\n(prependNamespace)"]
    end
    
    subgraph "BinExport2Builder Configuration"
        Builder["BinExport2Builder"]
        SetOffset["setAddressOffset()"]
        SetMapper["setMnemonicMapper()"]
        SetNamespace["setPrependNamespace()"]
    end
    
    SubtractImagebase --> SetOffset
    RemapMnemonics --> SetMapper
    PrependNamespace --> SetNamespace
    
    SetOffset --> Builder
    SetMapper --> Builder
    SetNamespace --> Builder
```

Sources: [java/src/main/java/com/google/security/binexport/BinExportExporter.java:52-59](), [java/src/main/java/com/google/security/binexport/BinExportExporter.java:117-122](), [java/src/main/java/com/google/security/binexport/BinExportExporter.java:125-139]()

## Usage

The Ghidra plugin can be used in several ways, depending on the user's workflow.

### GUI Usage

1. Open or create a Ghidra project
2. Right-click a file in the project list and select "Export..."
3. Choose "Binary Export (v2) for BinDiff" as the format
4. Specify the output file path (`.BinExport` extension recommended)
5. Click "Options..." to set export options if needed
6. Click "OK" to export

### Headless Usage

For headless operation, the plugin can be used with Ghidra's `analyzeHeadless` command-line tool:

```
$ ./analyzeHeadless <project_location> <project_name> -process <file> -preScript BinExport.java <output_file.BinExport> "<options>" -noanalysis
```

Alternatively, a properties file can be used to specify the options:

```
$ ./analyzeHeadless <project_location> <project_name> -process <file> -propertiesPath <path_to_properties> -preScript BinExport.java -noanalysis
```

Example properties file content:
```
Choose export file Export = output.BinExport
Choose options IDA Pro Compatibility = "Subtract Imagebase;Remap mnemonics;Prepend Namespace to Function Names"
```

Sources: [README.md:192-227](), [java/ghidra_scripts/BinExport.java:60-83]()

## Installation

To install the Ghidra plugin:

1. Download the binaries from the [releases](https://github.com/google/binexport/releases) page
2. Start Ghidra, select "File" > "Install Extensions..."
3. Click the plus icon to "Add extension"
4. Select the downloaded `ghidra_BinExport.zip` file
5. Click "OK" and restart Ghidra

You can verify the installation by checking the "Install Extensions" dialog, which should list the "BinExport" extension with a selected checkbox.

Sources: [README.md:92-107]()

## Building from Source

For instructions on building the Java-based extension for Ghidra from source, please refer to the documentation in the `/java` directory of the repository.

Sources: [README.md:232-233]()

---

# Page: Tools

# Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binexport2.proto](binexport2.proto)
- [comment.h](comment.h)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/binexport2dump.cc](tools/binexport2dump.cc)
- [tools/bxp_dummy.cc](tools/bxp_dummy.cc)
- [tools/bxp_main.cc](tools/bxp_main.cc)
- [tools/command_util.cc](tools/command_util.cc)
- [tools/command_util.h](tools/command_util.h)
- [util/process.cc](util/process.cc)
- [util/process.h](util/process.h)

</details>



This page documents the command-line tools included with BinExport. These utilities allow users to work with BinExport files from the command line, primarily for examining and analyzing the exported disassembly data.

BinExport provides a small set of specialized command-line tools, with `binexport2dump` being the primary utility for examining BinExport files. For information about the BinExport format itself, see [BinExport Format](#3.3).

## Tool Architecture

BinExport implements a command-line framework similar to Git, with a main `bxp` launcher that can invoke subcommands. This modular architecture makes it easy to add new tools over time.

```mermaid
flowchart TD
    subgraph "Command Structure"
        user(["User"])
        bxp["bxp launcher\n(main entry point)"]
        subcommands["Subcommands\n(e.g., 'bxp-dump')"]
        output["Command Output"]
    end

    user -- "invokes" --> bxp
    bxp -- "finds and executes" --> subcommands
    subcommands -- "produces" --> output
```

Sources: [tools/bxp_main.cc](), [tools/command_util.cc]()

### Command Utilities

The BinExport command tools are built on a shared utility library that handles common tasks such as argument parsing, error reporting, and version information.

```mermaid
classDiagram
    class CommandUtility {
        +InstallFlagsUsageConfig()
        +ParseSubCommandLine()
        +InvokeMainAndReportErrors()
        +ProgramLaunchCommand()
    }

    class BxpMain {
        +FindSubCommand()
        +ValidateCommand()
    }

    class Tool {
        +ProcessFiles()
        +DisplayResults()
    }

    CommandUtility <-- BxpMain : uses
    CommandUtility <-- Tool : uses
```

Sources: [tools/command_util.h:15-55](), [tools/command_util.cc:15-87]()

## binexport2dump

The main tool in BinExport is `binexport2dump`, which loads and displays the contents of BinExport files in a human-readable format. This is particularly useful for debugging, verification, and understanding the structure of exported disassembly.

### Purpose and Usage

`binexport2dump` reads a BinExport protocol buffer file and displays:
- Meta information about the binary (name, architecture, timestamp)
- Functions and their entry points
- Basic blocks
- Disassembled instructions with their operands

Basic usage:
```
binexport2dump PATH/TO/FILE.BinExport
```

Or using the bxp launcher (if configured):
```
bxp dump PATH/TO/FILE.BinExport
```

Sources: [tools/binexport2dump.cc:15-16]()

### Internal Operation

When `binexport2dump` processes a BinExport file, it performs several steps to transform the compact protocol buffer representation into human-readable disassembly:

```mermaid
flowchart TD
    input[".BinExport File"] --> load["Load Protocol Buffer"]
    load --> meta["Display Meta Information\n(executable name, architecture, etc.)"]
    load --> functions["Process Call Graph\n(functions, names, types)"]
    load --> flowgraph["Process Flow Graphs\n(basic blocks, instructions)"]
    
    functions --> render["Render Disassembly"]
    flowgraph --> render
    
    subgraph "Expression Rendering"
        expr["RenderExpression()\nRecursively renders operand expressions"]
    end
    
    render --> expr
    expr --> output["Human-readable Disassembly"]
```

The key operation is the `DumpBinExport2` function which walks the loaded protocol buffer and reconstructs the disassembly, including:

1. Displaying meta information
2. Reconstructing function names and entry points
3. Processing basic blocks
4. Rendering instructions with their operands

Sources: [tools/binexport2dump.cc:148-284]()

### Expression Rendering

One of the most complex aspects of `binexport2dump` is the rendering of instruction operands. The BinExport format stores operands as expression trees to handle complex addressing modes. The `RenderExpression` function recursively traverses these trees to produce readable assembly syntax.

```mermaid
flowchart TD
    operand["Instruction Operand"] --> root["Root Expression"]
    
    root --> |"Type?"| op["OPERATOR"]
    root --> |"Type?"| reg["REGISTER"]
    root --> |"Type?"| imm["IMMEDIATE_INT"]
    root --> |"Type?"| deref["DEREFERENCE"]
    root --> |"Type?"| size["SIZE_PREFIX"]
    
    op --> |"Has children"| children["Process Children"]
    children --> layout["Apply Operator Syntax"]
    
    deref --> |"Render as"| brackets["[...]"]
    
    imm --> |"Render as"| number["Decimal/Hex Number"]
    
    reg --> |"Render as"| regname["Register Name"]
    
    size --> |"Render as"| prefix["Size Prefix + Child"]
```

Sources: [tools/binexport2dump.cc:42-146]()

## The BXP Command Launcher

The `bxp` command is the main entry point for BinExport command-line tools. It follows a pattern similar to Git where subcommands are implemented as separate executables with a common prefix.

### Subcommand Discovery

The `bxp` launcher searches for executables with the prefix `bxp-` in the same directory as the launcher itself. When a user invokes `bxp subcommand`, the launcher looks for an executable named `bxp-subcommand` and runs it with the provided arguments.

```mermaid
flowchart TD
    user["User Input"] --> bxp["bxp Main"]
    bxp --> find["Find Subcommand"]
    find --> validate["Validate Command"]
    validate --> |"Found"| execute["Execute Subcommand"]
    validate --> |"Not Found"| error["Error: Not a binexport command"]
    execute --> subcommand["bxp-{command} Process"]
```

Sources: [tools/bxp_main.cc:66-83]()

### Launcher Implementation

The launcher uses a simple process:

1. Parse command line to find the subcommand name
2. Validate that the subcommand exists
3. Set up environment to inform the subcommand about how it was invoked
4. Spawn the subcommand process and wait for completion

This design allows for a clean separation between the launcher and the individual tools.

Sources: [tools/bxp_main.cc:84-112]()

## Tool Command-line Processing

All BinExport tools use a consistent approach to command-line processing:

1. Initialize logging
2. Install flags usage configuration
3. Parse command-line arguments
4. Validate required arguments
5. Process the input file(s)
6. Return a status to indicate success or failure

The `InvokeMainAndReportErrors` function handles standard error reporting across all tools.

Sources: [tools/binexport2dump.cc:286-311](), [tools/command_util.cc:77-85]()

## BinExport Protocol Buffer Interaction

All tools in BinExport interact with the BinExport protocol buffer format defined in `binexport2.proto`. This format stores disassembled instructions, basic blocks, flow graphs, and other binary analysis data in a compact, cross-platform representation.

The following table summarizes the key protocol buffer message types that tools interact with:

| Message Type | Description | Key Fields |
|--------------|-------------|------------|
| `BinExport2` | Top-level container | meta_information, expression, operand, instruction, basic_block, flow_graph, call_graph |
| `BinExport2::Meta` | Binary metadata | executable_name, architecture_name, timestamp |
| `BinExport2::CallGraph` | Function call graph | vertex, edge |
| `BinExport2::Expression` | Instruction operand expressions | type, symbol, immediate, parent_index |
| `BinExport2::Instruction` | Disassembled instruction | address, mnemonic_index, operand_index, raw_bytes |
| `BinExport2::FlowGraph` | Control flow graphs | basic_block_index, edge |

Sources: [binexport2.proto:60-413]()

## Future Extensions

The BinExport tools architecture is designed to be extensible. New tools can be added as subcommands by:

1. Creating a new executable with the `bxp-` prefix
2. Implementing command-line processing using the command utility library
3. Using the BinExport protocol buffer libraries to interact with BinExport files

The modular design allows for the addition of specialized tools for specific analysis tasks without modifying the core codebase.

Sources: [tools/CMakeLists.txt:15-66]()

---

# Page: binexport2dump

# binexport2dump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binexport2.proto](binexport2.proto)
- [comment.h](comment.h)
- [ida/util.cc](ida/util.cc)
- [ida/util.h](ida/util.h)
- [reader/flow_graph.cc](reader/flow_graph.cc)
- [reader/flow_graph.h](reader/flow_graph.h)
- [reader/graph_utility.h](reader/graph_utility.h)
- [reader/instruction.h](reader/instruction.h)
- [tools/binexport2dump.cc](tools/binexport2dump.cc)

</details>



`binexport2dump` is a command-line utility for examining and displaying the contents of BinExport files in a human-readable format. It extracts and visualizes the disassembly, function information, and metadata from BinExport2 protocol buffer files, which are typically generated by the BinExport plugins for various disassemblers like IDA Pro, Binary Ninja, and Ghidra.

This tool provides a convenient way to verify export results and inspect BinExport files without requiring access to the original disassembler. For information about creating BinExport files, see [Disassembler Integration](#4).

Sources: [tools/binexport2dump.cc:15-15]()

## Overview

```mermaid
flowchart LR
    subgraph "Input"
        binexport_file[".BinExport File"]
    end
    
    subgraph "binexport2dump Tool"
        parser["Parse BinExport2 Proto"]
        renderer["Render Expressions/Instructions"]
        formatter["Format Output"]
    end
    
    subgraph "Output"
        meta["Meta Information"]
        functions["Function List"]
        disassembly["Disassembled Code"]
    end
    
    binexport_file --> parser
    parser --> renderer
    renderer --> formatter
    formatter --> meta
    formatter --> functions
    formatter --> disassembly
```

The tool works by parsing a BinExport2 protocol buffer file and rendering its contents, including:
- Metadata about the original executable
- List of functions with their addresses and types
- Full disassembly of all code including instructions, operands, and comments

Sources: [tools/binexport2dump.cc:148-284]()

## Usage

`binexport2dump` is used from the command line with the path to a BinExport file as its only argument:

```
binexport2dump <path-to-binexport-file>
```

The tool reads the specified BinExport file and prints its contents to standard output.

Sources: [tools/binexport2dump.cc:286-311]()

## Implementation

`binexport2dump` is implemented as a standalone application that uses BinExport's reader library components to process BinExport2 protocol buffer files.

```mermaid
classDiagram
    class BinExport2DumpMain {
        +absl::Status Main(int argc, char* argv[])
    }
    
    class DumpBinExport2 {
        +void DumpBinExport2(const BinExport2& proto)
    }
    
    class RenderExpression {
        +void RenderExpression(const BinExport2& proto, const BinExport2::Operand& operand, int index, ...)
    }
    
    class FlowGraph {
        +Address GetAddress(Vertex vertex)
        +GetInstructions(Vertex vertex)
    }
    
    class BinExport2 {
        +Meta meta_information
        +repeated Expression expression
        +repeated Instruction instruction
        +FlowGraph[] flow_graph
    }
    
    BinExport2DumpMain --> DumpBinExport2: calls
    DumpBinExport2 --> RenderExpression: calls
    DumpBinExport2 --> FlowGraph: creates from proto
    BinExport2 <-- DumpBinExport2: reads
```

### Key Components

1. **Main Function**: The entry point is `BinExport2DumpMain` which parses command-line arguments and reads the BinExport file.

2. **DumpBinExport2 Function**: This is the core function that processes a BinExport2 protocol buffer and prints its contents in a structured format.

3. **RenderExpression Function**: Handles the rendering of instruction operand expressions, which can be complex nested trees.

Sources: [tools/binexport2dump.cc:42-146](), [tools/binexport2dump.cc:286-311]()

## Output Format

The output of `binexport2dump` is divided into several sections:

### 1. Meta Information

This section displays general information about the exported binary:

```
Original executable name: example.exe
Executable Id:            f3a9d92c7ad52831ad008636c7c35fa5
Architecture:             x86-64
Creation time (local):    2023-11-15 14:30:45
```

Sources: [tools/binexport2dump.cc:150-156]()

### 2. Functions List

Lists all functions in the binary with their addresses and types:

```
Functions:
00401000 n sub_401000
00401050 l main
00401100 n printf
```

The second character indicates the function type:
- `n`: Normal function
- `l`: Library function
- `i`: Imported function
- `t`: Thunk function
- `!`: Invalid function

Sources: [tools/binexport2dump.cc:166-186]()

### 3. Disassembly

The disassembly section provides a detailed view of each function's code:

```
00401050 ; main
00401050 ; ----------------------------------------
00401050                push rbp
00401051                mov rbp, rsp
00401054                sub rsp, 0x10
00401058                mov [rbp-0x4], edi
0040105B                mov [rbp-0x10], rsi
```

Each basic block is marked with a separator line, and each instruction shows its address followed by the mnemonic and operands. Comments are displayed after semicolons.

Sources: [tools/binexport2dump.cc:188-284]()

## Expression Rendering

One of the more complex aspects of `binexport2dump` is the rendering of instruction operand expressions. BinExport stores operands as expression trees that need to be traversed recursively to generate the correct representation.

The `RenderExpression` function handles different expression types:
- Registers
- Immediate values (integers and floats)
- Memory dereferences
- Size prefixes
- Symbolic names
- Operators (like addition or multiplication)

The function traverses the expression tree and properly formats each component based on its type and relationship to other components.

Sources: [tools/binexport2dump.cc:42-146]()

## Data Structures

`binexport2dump` relies on the BinExport2 protocol buffer definition which organizes disassembly data in a hierarchical structure:

```mermaid
flowchart TD
    subgraph "BinExport2 Structure"
        meta["Meta Information"]
        expressions["Expressions"]
        operands["Operands"]
        mnemonics["Mnemonics"]
        instructions["Instructions"]
        basic_blocks["Basic Blocks"]
        flow_graphs["Flow Graphs"]
        call_graph["Call Graph"]
        string_table["String Table"]
        comments["Comments"]
    end
    
    flow_graphs -->|contains| basic_blocks
    basic_blocks -->|contain| instructions
    instructions -->|reference| mnemonics
    instructions -->|reference| operands
    operands -->|reference| expressions
    instructions -->|reference| comments
    comments -->|reference| string_table
    call_graph -->|contains| functions["Functions"]
```

The tool traverses this structure to reconstruct the complete disassembly.

Sources: [binexport2.proto:60-413](), [reader/flow_graph.h:40-154]()

## Example Usage

To examine a BinExport file named `example.BinExport`:

```
$ binexport2dump example.BinExport
```

This will produce output showing:
1. The metadata of the binary
2. A list of all functions
3. The complete disassembly of each function

The output can be redirected to a file for further processing:

```
$ binexport2dump example.BinExport > example_disassembly.txt
```

## Limitations

- `binexport2dump` only supports the BinExport2 format, not older BinExport formats
- The output format is designed for human readability and is not suited for automated parsing
- Very large binaries may produce substantial output, potentially consuming significant memory during processing

## Implementation Details

The tool leverages several key components from the BinExport codebase:

| Component | Purpose |
|-----------|---------|
| BinExport2 Protocol Buffer | Defines the structure of BinExport files |
| FlowGraph Class | Represents function control flow graphs |
| Instruction Class | Represents disassembled instructions |
| Expression Rendering | Formats operands in a readable way |

The main processing logic in `DumpBinExport2` function follows these steps:
1. Output the meta information
2. Process all address comments
3. Display functions from the call graph
4. For each flow graph (function):
   - Display function header
   - Process basic blocks
   - Process instructions within basic blocks
   - Format and display each instruction with its operands and comments

Sources: [tools/binexport2dump.cc:148-284](), [reader/flow_graph.cc:156-296]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/BinExportDeps.cmake](cmake/BinExportDeps.cmake)
- [ida/CMakeLists.txt](ida/CMakeLists.txt)
- [version.cc.in](version.cc.in)
- [version.h](version.h)

</details>



This guide provides detailed information for developers who want to extend or modify the BinExport codebase. It covers setting up a development environment, understanding the project structure, building the system, and contributing to the project. For information about using BinExport tools, see [Overview](#1).

## Development Environment Setup

### Required Tools

To develop for BinExport, you'll need the following tools:

- **CMake** (version 3.20 or later)
- **C++ Compiler** with C++17 support (GCC, Clang, MSVC)
- **Git** for version control
- **Protocol Buffers** compiler (automatically fetched by the build system)
- **Disassembler SDKs** (optional, based on which plugins you're developing):
  - IDA Pro SDK (for IDA plugin development)
  - Binary Ninja API (for Binary Ninja plugin development)
  - Java Development Kit & Gradle (for Ghidra plugin development)

### Directory Structure

```mermaid
graph TD
    Root["Project Root"]
    CMakeFiles["cmake/ (CMake modules)"]
    IDA["ida/ (IDA Pro Plugin)"]
    BN["binaryninja/ (Binary Ninja Plugin)"]
    Java["java/ (Ghidra Plugin)"]
    Tools["tools/ (Command-line tools)"]
    Reader["reader/ (BinExport file reader)"]
    Util["util/ (Common utilities)"]
    
    Root --> CMakeFiles
    Root --> IDA
    Root --> BN
    Root --> Java
    Root --> Tools
    Root --> Reader
    Root --> Util
    Root --> CoreFiles["Core files (*.cc, *.h)"]
```

Sources: [CMakeLists.txt](), [.gitignore]()

## Build System

BinExport uses CMake as its build system. The project is structured around several key libraries and targets.

### Main Components and Dependencies

```mermaid
graph TD
    subgraph "External Dependencies"
        AbseilLib["Abseil Library"]
        ProtobufLib["Protocol Buffers"]
        GTestLib["GoogleTest (optional)"]
        IDA["IDA SDK (optional)"]
        BN["Binary Ninja API (optional)"]
    end
    
    subgraph "Core Libraries"
        Base["binexport_base (interface)"]
        Shared["binexport_shared (static)"]
        Core["binexport_core (static)"]
        Reader["binexport_reader (static)"]
    end
    
    subgraph "Plugins"
        IDAPlugin["IDA Plugin"]
        BNPlugin["Binary Ninja Plugin"]
        GhidraPlugin["Ghidra Plugin (Java)"]
    end
    
    subgraph "Tools"
        DumpTool["binexport2dump"]
    end
    
    subgraph "Tests"
        CoreTests["Core Tests"]
        ReaderTests["Reader Tests"]
        SharedTests["Shared Library Tests"]
    end
    
    AbseilLib --> Base
    ProtobufLib --> Base
    
    Base --> Shared
    Shared --> Core
    Shared --> Reader
    
    Core --> IDAPlugin
    Core --> BNPlugin
    
    Reader --> DumpTool
    
    IDA --> IDAPlugin
    BN --> BNPlugin
    
    GTestLib --> CoreTests
    GTestLib --> ReaderTests
    GTestLib --> SharedTests
    
    Core --> CoreTests
    Reader --> ReaderTests
    Shared --> SharedTests
```

Sources: [CMakeLists.txt:15-164](), [cmake/BinExportDeps.cmake:15-49]()

### Building BinExport

Common build workflow:

1. **Clone the repository**
   ```bash
   git clone https://github.com/google/binexport.git
   cd binexport
   ```

2. **Create and configure a build directory**
   ```bash
   mkdir build && cd build
   cmake -DCMAKE_BUILD_TYPE=Release ..
   ```

3. **Build the project**
   ```bash
   cmake --build . --config Release
   ```

### CMake Build Options

| Option | Description | Default |
|--------|-------------|---------|
| `BINEXPORT_ENABLE_IDAPRO` | Build the IDA Pro plugin | ON (if IDA SDK found) |
| `BINEXPORT_ENABLE_BINARYNINJA` | Build the Binary Ninja plugin | ON |
| `BINEXPORT_BUILD_TESTING` | Build tests | ON (if BUILD_TESTING is ON) |
| `BINEXPORT_BINARYNINJA_CHANNEL` | Binary Ninja channel to use | "dev" |

Example usage:
```bash
cmake -DBINEXPORT_ENABLE_IDAPRO=OFF -DBINEXPORT_BUILD_TESTING=ON ..
```

Sources: [CMakeLists.txt:30-48](), [CMakeLists.txt:87-92]()

## Core Components

BinExport's architecture is organized into several key libraries:

### Library Structure

```mermaid
classDiagram
    class binexport_base {
        <<interface>>
        Project include paths
        External library links
    }
    
    class binexport_shared {
        binexport2.proto
        util/filesystem
        util/format
        util/hash
        util/logging
        util/process
    }
    
    class binexport_core {
        address_references
        basic_block
        binexport2_writer
        call_graph
        expression
        flow_analysis
        flow_graph
        function
        instruction
        operand
    }
    
    class binexport_reader {
        reader/call_graph
        reader/flow_graph
        reader/instruction
    }
    
    binexport_base <|-- binexport_shared
    binexport_shared <|-- binexport_core
    binexport_shared <|-- binexport_reader
```

Sources: [CMakeLists.txt:94-157](), [CMakeLists.txt:220-277](), [CMakeLists.txt:290-306]()

### Key Data Structures

The system revolves around these key data structures, which are used across all disassembler plugins:

```mermaid
classDiagram
    class Instruction {
        Address address
        string mnemonic
        vector~Expression*~ operands
    }
    
    class Expression {
        Type type
        string symbol
        vector~Expression*~ children
    }
    
    class BasicBlock {
        Address entry_point
        vector~Instruction*~ instructions
    }
    
    class Function {
        Address entry_point
        string name
        vector~BasicBlock*~ basic_blocks
    }
    
    class FlowGraph {
        vector~Function*~ functions
        vector~Edge*~ edges
    }
    
    class CallGraph {
        vector~Edge*~ edges
        map~Address,Function*~ functions
    }
    
    class BinExport2Writer {
        WriteProtoBuf()
        WriteDumpFile()
        WriteStatistics()
    }
    
    BasicBlock "1" --> "*" Instruction : contains
    Function "1" --> "*" BasicBlock : contains
    FlowGraph "1" --> "*" Function : contains
    FlowGraph "1" --> "*" Edge : contains
    CallGraph "1" --> "*" Function : contains
    BinExport2Writer --> FlowGraph : writes
    BinExport2Writer --> CallGraph : writes
    Instruction --> Expression : uses
```

Sources: [CMakeLists.txt:220-263]()

## Plugin Development

BinExport supports plugins for multiple disassemblers. Each plugin implementation follows the same general pattern but interfaces with disassembler-specific APIs.

### Plugin Architecture

```mermaid
graph TD
    subgraph "Common Core"
        Core["binexport_core"]
        Shared["binexport_shared"]
        Writer["BinExport2Writer"]
    end
    
    subgraph "IDA Plugin"
        IDAPlugin["binexport_ida_plugin_name<br>(Plugin Entry Point)"]
        IDAPluginShared["binexport_plugin_shared"]
        Architectures["Architecture-specific Handlers<br>(metapc.h, arm.h, etc.)"]
    end
    
    subgraph "Binary Ninja Plugin"
        BNPlugin["binexport_bn_plugin_name<br>(Plugin Entry Point)"]
    end
    
    subgraph "Ghidra Plugin"
        GhidraPlugin["BinExport.java<br>(Ghidra Script)"]
    end
    
    Core --> Writer
    Shared --> Core
    
    Core --> IDAPluginShared
    IDAPluginShared --> IDAPlugin
    IDAPlugin --> Architectures
    
    Core --> BNPlugin
    
    Writer --> BinExportFile["BinExport File Format<br>(Protocol Buffer)"]
```

Sources: [ida/CMakeLists.txt:16-80](), [CMakeLists.txt:87-92]()

### Adding Support for a New Architecture

To add support for a new processor architecture:

1. Create a new architecture-specific handler file (similar to `ida/metapc.cc` or `ida/arm.cc`)
2. Implement the architecture-specific instruction parsing logic
3. Register the new architecture handler in the main plugin file

### Adding Support for a New Disassembler

To add support for a new disassembler:

1. Create a new directory for the disassembler-specific code
2. Implement the essential functions to:
   - Parse instructions and operands
   - Extract basic blocks and function boundaries
   - Translate disassembler-specific data structures to BinExport data structures
3. Add the new disassembler to the build system (CMakeLists.txt)

## Testing

BinExport uses GoogleTest for unit testing. The test files follow the naming pattern `*_test.cc` and are located next to the implementation files they test.

### Running Tests

```bash
cd build
ctest
# or
cmake --build . --target test
```

### Writing Tests

When adding new functionality, create matching test files. Example:

```cpp
// my_feature_test.cc
#include "third_party/zynamics/binexport/my_feature.h"
#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace security::binexport {
namespace {

TEST(MyFeatureTest, BasicFunctionality) {
  // Test code here
  EXPECT_TRUE(MyFeature().SomeMethod());
}

}  // namespace
}  // namespace security::binexport
```

Tests are automatically discovered and added to the test suite using `gtest_discover_tests()` in the CMake configuration.

Sources: [CMakeLists.txt:108-115](), [CMakeLists.txt:165-191]()

## Version Management

BinExport uses a versioning scheme where only the major version is tracked. Version information is generated at build time from templates.

```mermaid
graph LR
    VersionH["version.h<br>(Declares version variables)"]
    VersionCCIn["version.cc.in<br>(Template with placeholders)"]
    CMake["CMake<br>(Determines version values)"]
    VersionCC["version.cc<br>(Generated file with actual values)"]
    
    VersionH --> Application["Application Code<br>(Uses version constants)"]
    VersionCCIn --> CMake
    CMake --> VersionCC
    VersionCC --> Application
```

Key version constants:
- `kBinExportName`: The product name ("BinExport")
- `kBinExportRelease`: Major version number 
- `kBinExportDetailedVersion`: Detailed version with git revision and date
- `kBinExportCopyright`: Copyright string

Sources: [version.h:15-35](), [version.cc.in:15-36](), [CMakeLists.txt:68-84]()

## Contribution Workflow

When contributing to BinExport:

1. **Set up your development environment** as described above
2. **Create a branch** for your feature or bug fix
3. **Make your changes**, following the code style and patterns in the existing codebase
4. **Add tests** for any new functionality
5. **Ensure all tests pass** by running the test suite
6. **Submit a pull request** with a clear description of your changes

The project follows the Google C++ Style Guide for code formatting and style conventions.

Sources: [.gitignore:1-33](), [CMakeLists.txt:1-13]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/bxp_dummy.cc](tools/bxp_dummy.cc)
- [tools/bxp_main.cc](tools/bxp_main.cc)
- [tools/command_util.cc](tools/command_util.cc)
- [tools/command_util.h](tools/command_util.h)
- [util/filesystem.cc](util/filesystem.cc)
- [util/filesystem.h](util/filesystem.h)
- [util/filesystem_test.cc](util/filesystem_test.cc)
- [util/process.cc](util/process.cc)
- [util/process.h](util/process.h)

</details>



This page documents the utility libraries that support BinExport's functionality. These utilities provide cross-platform abstractions for file system operations, process management, and command-line interfaces, enabling BinExport to operate consistently across Windows, macOS, and Linux environments.

For information about command-line tools built using these utilities, see [Tools](#5).

## File System Utilities

The file system utilities provide a platform-independent API for common file and directory operations. These are implemented in the `filesystem.h`/`filesystem.cc` files and handle the platform-specific differences between Windows and POSIX-based systems.

### Path Manipulation Functions

| Function | Description |
|----------|-------------|
| `JoinPath` | Joins multiple path components with platform-specific separators |
| `Basename` | Extracts the filename portion from a path |
| `Dirname` | Extracts the directory portion from a path |
| `GetFileExtension` | Retrieves the extension of a file |
| `ReplaceFileExtension` | Changes the extension of a file |
| `GetCurrentDirectory` | Gets the current working directory |
| `GetFullPathName` | Converts a relative path to an absolute path |

Sources: [util/filesystem.h:50-88](), [util/filesystem.cc:66-111]()

### File Operations

| Function | Description |
|----------|-------------|
| `FileExists` | Checks if a file exists |
| `GetFileSize` | Gets the size of a file in bytes |
| `CopyFile` | Copies a file from one location to another |
| `CreateOrUpdateLinkWithFallback` | Creates symbolic or hard links with fallback to file copy |

Sources: [util/filesystem.h:93-115](), [util/filesystem.cc:241-439]()

### Directory Operations

| Function | Description |
|----------|-------------|
| `IsDirectory` | Checks if a path is a directory |
| `CreateDirectories` | Creates directories recursively |
| `GetDirectoryEntries` | Lists entries in a directory |
| `RemoveAll` | Recursively removes directories and their contents |
| `GetTempDirectory` | Gets a temporary directory path |
| `GetOrCreateTempDirectory` | Gets or creates a temporary directory |

Sources: [util/filesystem.h:58-102](), [util/filesystem.cc:113-312]()

### File System Architecture

```mermaid
graph TD
    subgraph "Platform-Independent API"
        fs_api["Filesystem API"]
    end
    
    subgraph "Path Operations"
        join["JoinPath()"]
        basename["Basename()"]
        dirname["Dirname()"]
        extension["GetFileExtension()"]
        replace_ext["ReplaceFileExtension()"]
    end
    
    subgraph "File Operations"
        file_exists["FileExists()"]
        file_size["GetFileSize()"]
        copy_file["CopyFile()"]
        create_link["CreateOrUpdateLinkWithFallback()"]
    end
    
    subgraph "Directory Operations"
        is_dir["IsDirectory()"]
        create_dirs["CreateDirectories()"]
        dir_entries["GetDirectoryEntries()"]
        remove_all["RemoveAll()"]
        temp_dir["GetTempDirectory()"]
    end
    
    subgraph "Platform-Specific Implementations"
        win["Windows Implementation"]
        posix["POSIX Implementation"]
    end
    
    fs_api --> join
    fs_api --> basename
    fs_api --> dirname
    fs_api --> extension
    fs_api --> replace_ext
    fs_api --> file_exists
    fs_api --> file_size
    fs_api --> copy_file
    fs_api --> create_link
    fs_api --> is_dir
    fs_api --> create_dirs
    fs_api --> dir_entries
    fs_api --> remove_all
    fs_api --> temp_dir
    
    join --> win
    join --> posix
    basename --> win
    basename --> posix
    dirname --> win
    dirname --> posix
    extension --> win
    extension --> posix
    replace_ext --> win
    replace_ext --> posix
    
    file_exists --> win
    file_exists --> posix
    file_size --> win
    file_size --> posix
    copy_file --> win
    copy_file --> posix
    create_link --> win
    create_link --> posix
    
    is_dir --> win
    is_dir --> posix
    create_dirs --> win
    create_dirs --> posix
    dir_entries --> win
    dir_entries --> posix
    remove_all --> win
    remove_all --> posix
    temp_dir --> win
    temp_dir --> posix
```

Sources: [util/filesystem.h:15-117](), [util/filesystem.cc:15-440]()

## Process Utilities

Process utilities provide cross-platform abstractions for process management, environment variables, and platform-specific directories. These are implemented in the `process.h`/`process.cc` files.

### Process Management

| Function | Description |
|----------|-------------|
| `SpawnProcess` | Launches a process without waiting for completion |
| `SpawnProcessAndWait` | Launches a process and waits for completion |
| `GetLastOsError` | Gets the last OS error as a string |

Sources: [util/process.h:28-43](), [util/process.cc:56-193]()

### Environment and System Operations

| Function | Description |
|----------|-------------|
| `SetEnvironmentVariable` | Sets or unsets an environment variable |
| `GetModuleFilename` | Gets the path of the current executable |
| `GetOrCreateAppDataDirectory` | Gets or creates an app data directory for the current user |
| `GetCommonAppDataDirectory` | Gets the system-wide application data directory |
| `GetProgramFilesDirectory` | Gets the programs installation directory |

Sources: [util/process.h:46-81](), [util/process.cc:75-304]()

### Process Utilities Architecture

```mermaid
graph TD
    subgraph "Process Management"
        spawn["SpawnProcess()"]
        spawn_wait["SpawnProcessAndWait()"]
        last_error["GetLastOsError()"]
    end
    
    subgraph "Environment Operations"
        set_env["SetEnvironmentVariable()"]
        module_path["GetModuleFilename()"]
    end
    
    subgraph "Application Directories"
        app_data["GetOrCreateAppDataDirectory()"]
        common_app_data["GetCommonAppDataDirectory()"]
        program_files["GetProgramFilesDirectory()"]
    end
    
    subgraph "Internal Implementation"
        do_spawn["DoSpawnProcess()"]
    end
    
    subgraph "Platform-Specific Implementations"
        win_impl["Windows Implementation"]
        posix_impl["POSIX Implementation"]
        apple_impl["macOS Specific"]
    end
    
    spawn --> do_spawn
    spawn_wait --> do_spawn
    do_spawn --> win_impl
    do_spawn --> posix_impl
    
    last_error --> win_impl
    last_error --> posix_impl
    
    set_env --> win_impl
    set_env --> posix_impl
    
    module_path --> win_impl
    module_path --> posix_impl
    module_path --> apple_impl
    
    app_data --> win_impl
    app_data --> posix_impl
    app_data --> apple_impl
    
    common_app_data --> win_impl
    common_app_data --> posix_impl
    common_app_data --> apple_impl
    
    program_files --> win_impl
    program_files --> posix_impl
    program_files --> apple_impl
```

Sources: [util/process.h:15-85](), [util/process.cc:15-306]()

## Command-Line Utilities

The command-line utilities provide abstractions for handling command-line arguments, managing subcommands, and handling errors. These utilities are implemented in `command_util.h`/`command_util.cc` and used by the BinExport command-line tools.

### Command-Line Parsing and Error Handling

| Function | Description |
|----------|-------------|
| `InstallFlagsUsageConfig` | Configures command-line usage and help messages |
| `ParseSubCommandLine` | Parses command-line arguments for subcommands |
| `InvokeMainAndReportErrors` | Executes a function and reports any errors |
| `ProgramLaunchCommand` | Gets the full command used to launch the program |

Sources: [tools/command_util.h:26-51](), [tools/command_util.cc:34-85]()

### BXP Command-Line Launcher

The BXP (`bxp`) binary serves as a launcher for various BinExport command-line utilities, similar to how Git's subcommands work. It locates and executes tools with the `bxp-` prefix.

```mermaid
flowchart TD
    subgraph "BXP Launcher"
        bxp_main["bxp_main.cc\nMain entry point"]
        find_cmd["FindSubCommand()\nIdentifies subcommand"]
        validate["ValidateCommand()\nVerifies subcommand exists"]
    end
    
    subgraph "Utilities"
        cmd_util["command_util.h/.cc\nCommand utilities"]
        process["process.h/.cc\nProcess utilities"]
        fs["filesystem.h/.cc\nFilesystem utilities"]
    end
    
    subgraph "BXP Commands"
        bxp_dump["bxp-dump\n(binexport2dump)"]
        bxp_other["Other bxp- commands"]
    end
    
    bxp_main --> find_cmd
    bxp_main --> validate
    validate --> fs
    
    bxp_main --> cmd_util
    cmd_util --> process
    cmd_util --> fs
    
    bxp_main --> bxp_dump
    bxp_main --> bxp_other
    
    bxp_dump --> cmd_util
    bxp_other --> cmd_util
```

Sources: [tools/bxp_main.cc:15-121](), [tools/command_util.h:15-55](), [tools/command_util.cc:15-87]()

### Utility Integration in Command-Line Tools

```mermaid
graph TD
    subgraph "User Commands"
        bxp["bxp\nCommand launcher"]
        binexport2dump["binexport2dump\nDump tool"]
    end
    
    subgraph "Command Utilities"
        invoke["InvokeMainAndReportErrors()"]
        parse_subcmd["ParseSubCommandLine()"]
        flags_config["InstallFlagsUsageConfig()"]
    end
    
    subgraph "Core Utilities"
        fs["Filesystem Utilities"]
        proc["Process Utilities"]
    end
    
    bxp --> invoke
    bxp --> parse_subcmd
    bxp --> flags_config
    bxp --> proc
    bxp --> fs
    
    binexport2dump --> invoke
    binexport2dump --> parse_subcmd
    binexport2dump --> flags_config
    binexport2dump --> fs
    
    invoke --> proc
    parse_subcmd --> fs
```

Sources: [tools/CMakeLists.txt:15-66](), [tools/bxp_main.cc:15-121](), [tools/command_util.cc:15-87]()

## Cross-Platform Implementation Details

The utility libraries handle platform-specific differences in a consistent way, with conditional compilation depending on the target platform.

### Platform Detection Macros

The code uses several platform detection macros to determine the current platform:

- `_WIN32` - Defined on Windows platforms
- `__APPLE__` - Defined on macOS platforms
- POSIX APIs are used for both Linux and macOS where applicable

### Windows-specific Implementations

On Windows, the code:
- Uses Windows API functions for file and process operations
- Handles Windows-specific paths with backslashes (`\`)
- Provides fallbacks for operations like symbolic links that may not be supported in all Windows versions

### POSIX-specific Implementations

On Linux and macOS:
- Uses POSIX APIs for file and process operations
- Works with forward slashes (`/`) in paths
- Handles differences between Linux and macOS where needed

### Cross-Platform Abstractions

Through these abstractions, the code can:
- Work with paths in a consistent way across platforms
- Create directories, copy files, and manage processes
- Access platform-specific directories in a unified way
- Handle errors consistently

Sources: [util/filesystem.cc:17-45](), [util/process.cc:17-35]()

## Integration with BinExport Core

The utility libraries are fundamental building blocks used throughout the BinExport codebase. They provide essential functionality for the core BinExport libraries and the disassembler plugins.

```mermaid
graph TD
    subgraph "Utility Libraries"
        fs["Filesystem Utilities"]
        proc["Process Utilities"]
        cmd["Command-line Utilities"]
    end
    
    subgraph "Core Libraries"
        binexport_core["binexport_core"]
        binexport_reader["binexport_reader"]
        binexport_shared["binexport_shared"]
    end
    
    subgraph "Tools"
        binexport2dump["binexport2dump"]
        bxp["bxp command launcher"]
    end
    
    fs --> binexport_shared
    proc --> binexport_shared
    
    binexport_shared --> binexport_core
    binexport_shared --> binexport_reader
    
    fs --> binexport_core
    proc --> binexport_core
    
    fs --> binexport_reader
    
    cmd --> bxp
    cmd --> binexport2dump
    
    fs --> bxp
    proc --> bxp
    
    binexport_reader --> binexport2dump
```

Sources: [util/filesystem.h:15-117](), [util/process.h:15-85](), [tools/command_util.h:15-55]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/BinExportOptions.cmake](cmake/BinExportOptions.cmake)
- [reader/flow_graph_test.cc](reader/flow_graph_test.cc)
- [reader/graph_utility_test.cc](reader/graph_utility_test.cc)
- [reader/instruction_test.cc](reader/instruction_test.cc)
- [util/idb_export_test.cc](util/idb_export_test.cc)
- [util/process_test.cc](util/process_test.cc)
- [util/status_macros.h](util/status_macros.h)
- [util/status_macros_test.cc](util/status_macros_test.cc)

</details>



This page documents the testing framework and practices used in the BinExport codebase. It explains how to build and run tests, the structure of the test suite, and guidelines for writing new tests.

## Overview

BinExport uses the Google Test and Google Mock frameworks for unit testing. The testing framework provides comprehensive coverage of the core functionality, ensuring reliability across different components of the system.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        gtest["Google Test\nUnit Testing Framework"]
        gmock["Google Mock\nMocking Framework"]
    end
    
    subgraph "Test Types"
        unit["Unit Tests\n*_test.cc files"]
        benchmark["Benchmark Tests\nOnly built if BINEXPORT_BUILD_BENCHMARK=ON"]
    end
    
    subgraph "Test Utilities"
        testingFunctions["testing.h\nTest Helper Functions"]
        statusMacros["status_macros.h\nError Handling Macros"]
    end
    
    gtest --> unit
    gmock --> unit
    gtest --> benchmark
    testingFunctions --> unit
    statusMacros --> unit
```

Sources: [reader/flow_graph_test.cc:17-22](), [util/status_macros_test.cc:19-25]()

## Building and Running Tests

Tests in BinExport are controlled through CMake options. By default, tests are only built when BinExport is the top-level project.

### CMake Configuration Options

To build tests, you need to configure CMake with the following options:

```
cmake -DBINEXPORT_BUILD_TESTING=ON ..
```

For benchmark tests, add the additional option:

```
cmake -DBINEXPORT_BUILD_TESTING=ON -DBINEXPORT_BUILD_BENCHMARK=ON ..
```

```mermaid
flowchart TD
    cmake["CMake Configuration"]
    buildTesting["BINEXPORT_BUILD_TESTING\nDefaults to BINEXPORT_TOP_LEVEL value"]
    buildBenchmark["BINEXPORT_BUILD_BENCHMARK\nDefaults to OFF"]
    
    buildSystem["Build System"]
    unitTests["Unit Tests"]
    benchmarkTests["Benchmark Tests"]
    
    cmake --> buildTesting
    cmake --> buildBenchmark
    
    buildTesting -- "ON" --> unitTests
    buildTesting -- "OFF" --> |"No Tests"| buildSystem
    buildTesting -- "ON" --> buildBenchmark
    buildBenchmark -- "ON" --> benchmarkTests
    buildBenchmark -- "OFF" --> |"No Benchmarks"| buildSystem
```

Sources: [cmake/BinExportOptions.cmake:15-27]()

### Running Tests

After building, tests can be run using CTest or by directly executing the test binaries.

```
# Run all tests
ctest

# Run a specific test
./build/reader/flow_graph_test
```

## Test Organization

BinExport tests are organized by component, with test files named according to the pattern `*_test.cc`.

### Test File Structure

```mermaid
classDiagram
    class TestFile {
        Includes headers
        namespace security::binexport
        Test fixtures
        TEST/TEST_F macros
    }
    
    class TestFixture {
        protected: SetUp()
        protected: member variables
        TEST_F definitions
    }
    
    class StandaloneTest {
        TEST macro
        Test body
    }
    
    TestFile --> TestFixture
    TestFile --> StandaloneTest
```

Sources: [reader/flow_graph_test.cc:34-44](), [util/process_test.cc:34-72]()

### Test Types

BinExport includes the following types of tests:

1. **Unit Tests**: Tests for individual components and functions
   - `reader/flow_graph_test.cc` - Tests for flow graph functionality
   - `reader/graph_utility_test.cc` - Tests for graph utility functions
   - `reader/instruction_test.cc` - Tests for instruction functionality
   - `util/process_test.cc` - Tests for process execution utilities
   - `util/idb_export_test.cc` - Tests for IDB export functionality
   - `util/status_macros_test.cc` - Tests for status handling macros

2. **Benchmark Tests**: Performance tests that are only built when `BINEXPORT_BUILD_BENCHMARK` is enabled

## Writing Tests

### Test Fixtures

For tests that require setup and shared state, test fixtures are used. Here's the pattern for creating a test fixture:

```cpp
class FlowGraphTest : public testing::Test {
 protected:
  void SetUp() override {
    // Setup code here
    proto_ = GetBinExportForTesting(kBinExport2Item);
    flow_graph_ = FlowGraph::FromBinExport2Proto(
        proto_, proto_.flow_graph(0), GetAllInstructionAddresses(proto_));
  }

  std::unique_ptr<FlowGraph> flow_graph_;
  BinExport2 proto_;
};

TEST_F(FlowGraphTest, ReadValidData) {
  // Test code using flow_graph_ and proto_
  EXPECT_EQ(proto_.flow_graph(0).edge_size(), flow_graph_->GetEdgeCount());
}
```

Sources: [reader/flow_graph_test.cc:34-73]()

### Standalone Tests

For simpler tests that don't need shared state:

```cpp
TEST(UtilityTest, SpawnProcessWait) {
  NA_ASSERT_OK_AND_ASSIGN(int exit_code,
                          SpawnProcessAndWait(GetSpawnProcessArgs()));
  EXPECT_THAT(exit_code, Eq(kExitCode));
}
```

Sources: [util/process_test.cc:64-68]()

### Testing Patterns

The following table summarizes common testing patterns in BinExport:

| Pattern | Description | Example |
|---------|-------------|---------|
| Test Fixture | Used for tests that share setup and state | `class FlowGraphTest : public testing::Test {...}` |
| Standalone Tests | Used for simpler tests | `TEST(InstructionTest, FindInstructionValid) {...}` |
| Status Testing | Tests error handling with status | `EXPECT_THAT(exit_code_or, Not(IsOk()))` |
| Equality Assertions | Tests expected values | `EXPECT_EQ(proto_instruction_count, flow_graph_->GetInstructionCount())` |
| Custom Matchers | Tests with specialized matchers | `EXPECT_THAT(call_targets.size(), Eq(9))` |

Sources: [reader/flow_graph_test.cc:46-107](), [util/process_test.cc:34-72](), [reader/instruction_test.cc:26-65]()

## Testing Utilities

BinExport provides several utilities to help with testing.

### Status Macros

The `status_macros.h` file defines macros for handling `absl::Status` and `absl::StatusOr` in tests:

```mermaid
flowchart LR
    subgraph "Status Testing Macros"
        NA_RETURN_IF_ERROR["NA_RETURN_IF_ERROR\nReturns if status is error"]
        NA_ASSIGN_OR_RETURN["NA_ASSIGN_OR_RETURN\nAssigns value or returns error"]
        NA_ASSERT_OK_AND_ASSIGN["NA_ASSERT_OK_AND_ASSIGN\nAsserts status is OK then assigns"]
    end
    
    subgraph "Test Code"
        statusTest["Status-returning\ntest functions"]
        statusOrTest["StatusOr-returning\ntest functions"]
    end
    
    NA_RETURN_IF_ERROR --> statusTest
    NA_ASSIGN_OR_RETURN --> statusOrTest
    NA_ASSERT_OK_AND_ASSIGN --> statusOrTest
```

Sources: [util/status_macros.h:29-55](), [util/status_macros_test.cc:33-125]()

### Test Data Access

BinExport uses the `GetBinExportForTesting` function to load test data:

```cpp
void SetUp() override {
  proto_ = GetBinExportForTesting(kBinExport2Item);
  flow_graph_ = FlowGraph::FromBinExport2Proto(
      proto_, proto_.flow_graph(0), GetAllInstructionAddresses(proto_));
}
```

Sources: [reader/flow_graph_test.cc:36-40]()

## Test Case Examples

The following examples illustrate typical test cases in BinExport:

### Flow Graph Tests

These tests verify that the flow graph correctly represents the data from a BinExport2 protocol buffer:

```cpp
TEST_F(FlowGraphTest, ReadValidData) {
  EXPECT_EQ(proto_.flow_graph(0).edge_size(), flow_graph_->GetEdgeCount());
  EXPECT_EQ(proto_.flow_graph(0).basic_block_index_size(),
            flow_graph_->GetVertexCount());
  // More assertions...
}
```

Sources: [reader/flow_graph_test.cc:50-73]()

### Instruction Tests

These tests verify instruction lookup and address calculation:

```cpp
TEST(InstructionTest, FindInstructionValid) {
  const std::vector<Instruction> instructions{{10000000, "mnemonic0"},
                                             {10001000, "mnemonic1"},
                                             {10002000, "mnemonic2"},
                                             {10003000, "mnemonic3"},
                                             {10004000, "mnemonic4"}};
  EXPECT_EQ(&instructions[2], GetInstruction(instructions, 10002000));
}
```

Sources: [reader/instruction_test.cc:26-33]()

### Process Utility Tests

These tests verify the process execution utilities:

```cpp
TEST(UtilityTest, SpawnProcessWait) {
  NA_ASSERT_OK_AND_ASSIGN(int exit_code,
                         SpawnProcessAndWait(GetSpawnProcessArgs()));
  EXPECT_THAT(exit_code, Eq(kExitCode));
}
```

Sources: [util/process_test.cc:64-68]()

## Conclusion

BinExport's testing framework provides comprehensive coverage of the codebase, with a focus on component-level unit tests. The Google Test and Mock frameworks, combined with custom utilities, make it straightforward to write robust tests.

When adding new functionality to BinExport, follow the established patterns for test organization and implementation to maintain the quality and reliability of the codebase.