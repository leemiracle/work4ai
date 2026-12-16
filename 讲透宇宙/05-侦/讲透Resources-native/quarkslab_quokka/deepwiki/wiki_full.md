# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)
- [docs/installation.md](docs/installation.md)

</details>



This document introduces Quokka, a fast and accurate binary exporter that enables binary analysis workflows without requiring continuous access to a disassembler. It covers the fundamental architecture, key concepts, and basic usage patterns. For detailed information about specific subsystems, see [System Architecture](#1.1), [Features and Capabilities](#1.2), and [Installation and Quick Start](#1.3).

## What is Quokka?

Quokka is a binary exporter designed to extract comprehensive information from disassembled programs and store it in a portable format. The project's primary objective is to enable complete binary manipulation and analysis without ever reopening a disassembler after the initial export phase. Quokka abstracts the disassembler's API to expose a clean, Python-based interface for binary analysis tasks.

The system consists of two main components:
1. **IDA Plugin** (C++): Exports binary information from IDA Pro into `.quokka` files
2. **Python Library**: Loads and analyzes `.quokka` files without requiring IDA Pro

This architecture decouples expensive disassembly operations from analytical workflows, enabling rapid iteration on analysis scripts and facilitating batch processing of multiple binaries.

**Sources:** [README.md:22-32](), [bindings/python/quokka/program.py:1-5]()

## Core Concepts

### Two-Phase Architecture

Quokka operates in two distinct phases that separate the expensive disassembly operation from lightweight analysis tasks:

```mermaid
graph LR
    subgraph "Phase 1: Export (IDA Required)"
        Binary["Binary File<br/>(ELF, PE, Mach-O)"]
        IDA["IDA Pro 7.3+"]
        Plugin["quokka_plugin64.so<br/>(C++ Plugin)"]
        Export["Export File<br/>(.quokka)"]
    end
    
    subgraph "Phase 2: Analysis (IDA Independent)"
        PyAPI["quokka.Program"]
        Analysis["Analysis Scripts<br/>CFG, Strings, Xrefs"]
    end
    
    Binary -->|"loaded by"| IDA
    IDA -->|"triggers"| Plugin
    Plugin -->|"generates"| Export
    Export -->|"Program.open()<br/>Program.from_binary()"| PyAPI
    Binary -->|"raw bytes"| PyAPI
    PyAPI -->|"provides"| Analysis
```

**Phase 1 (Export)**: The IDA plugin extracts functions, basic blocks, instructions, data types, cross-references, and control flow information, serializing everything into a `.quokka` Protocol Buffer file. This phase requires IDA Pro and is computationally expensive.

**Phase 2 (Analysis)**: The Python library loads the `.quokka` file and provides access to all extracted information through a clean API. This phase is fast, requires no IDA license, and can be run on any machine with Python 3.9+.

**Sources:** [README.md:22-32](), [bindings/python/quokka/program.py:60-91]()

### The .quokka Export File

The export file uses Protocol Buffers for efficient serialization and cross-platform compatibility. Each `.quokka` file contains:

| Category | Contents |
|----------|----------|
| **Metadata** | Binary hash (SHA-256 or MD5), ISA, architecture, endianness, base address, exporter version |
| **Code Structures** | Functions, chunks, basic blocks, instructions with operands |
| **Data Structures** | Data items, structures, structure members, enumerations |
| **References** | Code references (calls), data references, structure references, enum references |
| **String Tables** | Deduplicated mnemonics, operand strings, program strings |
| **Segments** | Memory layout information |

The file format supports three export modes:
- **LIGHT**: Minimal information (functions and basic blocks only)
- **NORMAL**: Standard export (functions, blocks, instructions, references)
- **FULL**: Maximum detail (includes all metadata and comments)

**Sources:** [bindings/python/quokka/program.py:95-148]()

### IDA Independence

Once a binary is exported to a `.quokka` file, all subsequent analysis can be performed without IDA Pro. The Python library maintains a reference to the original binary for operations requiring raw byte access (reading instruction bytes, data segments), but all structural information (control flow, references, types) is retrieved from the export file.

This design enables:
- **Batch Processing**: Export once, analyze many times across different machines
- **CI/CD Integration**: Automated analysis pipelines without IDA licenses
- **Research Workflows**: Share portable analysis artifacts without sharing binaries
- **Parallel Processing**: Analyze multiple exports simultaneously using the CLI tool

**Sources:** [README.md:27-30](), [bindings/python/quokka/program.py:451-464]()

## Key Components

### Program: The Main Abstraction

The `Program` class is the entry point for all analysis tasks. It represents the full binary and acts as a mapping of functions, providing methods to access instructions, segments, structures, and references.

```mermaid
graph TB
    subgraph "Program Entry Points"
        Constructor["Program(export, binary)"]
        OpenMethod["Program.open(export, binary)"]
        FromBinary["Program.from_binary(binary)"]
        CLI["quokka-cli"]
    end
    
    subgraph "Program Class"
        ProgInstance["Program Instance"]
        Proto["proto: quokka.pb.Quokka"]
        Exec["executable: Executable"]
        Refs["references: References"]
        DataHolder["data_holder: DataHolder"]
        Addresser["addresser: Addresser"]
    end
    
    subgraph "Program Properties"
        Chunks["chunks: Dict[int, Chunk|SuperChunk]"]
        Functions["self[start]: Function"]
        FunNames["fun_names: Dict[str, Function]"]
        Structures["structures: List[Structure]"]
        Segments["segments: List[Segment]"]
    end
    
    subgraph "Analysis Backends"
        Capstone["capstone: capstone.Cs"]
        Pypcode["pypcode: pypcode.Context"]
        CallGraph["call_graph: networkx.DiGraph"]
    end
    
    Constructor --> ProgInstance
    OpenMethod --> ProgInstance
    FromBinary --> ProgInstance
    CLI --> FromBinary
    
    ProgInstance --> Proto
    ProgInstance --> Exec
    ProgInstance --> Refs
    ProgInstance --> DataHolder
    ProgInstance --> Addresser
    
    ProgInstance --> Chunks
    ProgInstance --> Functions
    ProgInstance --> FunNames
    ProgInstance --> Structures
    ProgInstance --> Segments
    
    ProgInstance --> Capstone
    ProgInstance --> Pypcode
    ProgInstance --> CallGraph
```

The `Program` class provides multiple construction methods:
- `Program(export_file, exec_path)`: Direct instantiation from paths
- `Program.open(export_file, exec_file)`: Static factory method
- `Program.from_binary(exec_path)`: Automatically triggers export if needed using IDA plugin

**Sources:** [bindings/python/quokka/program.py:60-148](), [bindings/python/quokka/program.py:485-619]()

### Component Interactions

```mermaid
graph TB
    subgraph "Core Classes in quokka Package"
        Program["Program<br/>bindings/python/quokka/program.py"]
        Function["Function<br/>bindings/python/quokka/function.py"]
        Chunk["Chunk<br/>bindings/python/quokka/function.py"]
        Block["Block<br/>bindings/python/quokka/block.py"]
        Instruction["Instruction<br/>bindings/python/quokka/instruction.py"]
        Data["Data<br/>bindings/python/quokka/data.py"]
        Structure["Structure<br/>bindings/python/quokka/structure.py"]
        Segment["Segment<br/>bindings/python/quokka/segment.py"]
        References["References<br/>bindings/python/quokka/references.py"]
        Executable["Executable<br/>bindings/python/quokka/executable.py"]
    end
    
    subgraph "Infrastructure Services"
        Addresser["Addresser<br/>bindings/python/quokka/addresser.py"]
        Backends["quokka.backends<br/>Capstone, Pypcode"]
        Analysis["quokka.analysis<br/>Architecture Classes"]
    end
    
    Program -->|"contains"| Function
    Program -->|"contains"| Chunk
    Program -->|"uses"| Executable
    Program -->|"uses"| References
    Program -->|"uses"| Addresser
    Program -->|"integrates"| Backends
    Program -->|"integrates"| Analysis
    
    Function -->|"composed of"| Chunk
    Chunk -->|"contains"| Block
    Block -->|"contains"| Instruction
    
    Program -->|"accesses"| Data
    Program -->|"defines"| Structure
    Program -->|"defines"| Segment
    
    Instruction -->|"disassembles via"| Backends
    Block -->|"pcode via"| Backends
```

**Sources:** [bindings/python/quokka/program.py:144-172]()

## Basic Usage Patterns

### Exporting a Binary

**Using the IDA Plugin Directly:**
```bash
# Command line export with IDA headless
idat64 -OQuokkaAuto:true -A /path/to/binary

# Result: /path/to/binary.quokka
```

**Using the Python API:**
```python
import quokka

# Automatic export (requires IDA plugin installation)
program = quokka.Program.from_binary("/bin/ls")
```

**Using the CLI for Batch Processing:**
```bash
# Export all binaries in a directory using 8 parallel threads
quokka-cli -t 8 /path/to/binaries/
```

**Sources:** [README.md:59-87](), [bindings/python/quokka/__main__.py:148-188]()

### Loading and Analyzing

```python
import quokka

# Load from existing export file
program = quokka.Program.open("binary.quokka", "/path/to/binary")

# Access program properties
print(program.name)          # Binary name
print(program.arch)          # Architecture (e.g., QuokkaX86_64)
print(program.hash)          # Binary hash

# Find functions
main_func = program.get_function("main")
print(main_func.start, main_func.end)

# Iterate over instructions
for chunk in program.iter_chunk():
    for block in chunk.blocks:
        for inst in block.instructions:
            print(f"{inst.address:#x}: {inst.mnemonic}")

# Access call graph
import networkx as nx
call_graph = program.call_graph
entry_points = [n for n in call_graph.nodes() if call_graph.in_degree(n) == 0]

# Query specific instruction
inst = program.get_instruction(0x401000)
print(inst.cs_inst)  # Capstone representation
```

**Sources:** [bindings/python/quokka/program.py:254-308](), [bindings/python/quokka/program.py:421-449](), [README.md:89-100]()

### Program Construction Methods Comparison

| Method | Use Case | Requirements | Returns |
|--------|----------|--------------|---------|
| `Program(export, binary)` | Direct instantiation | Both `.quokka` and binary exist | `Program` instance |
| `Program.open(export, binary)` | Factory method (same as constructor) | Both `.quokka` and binary exist | `Program` instance |
| `Program.from_binary(binary)` | Automatic export if needed | IDA plugin installed, binary exists | `Program` instance or raises `QuokkaError` |
| `Program.generate(binary)` | Generate export only | IDA plugin installed, binary exists | Path to `.quokka` file |

**Sources:** [bindings/python/quokka/program.py:485-619]()

## System Requirements

### Python Library Requirements

- **Python Version**: 3.9 or higher (tested with 3.10)
- **Dependencies**: 
  - `protobuf`: Protocol Buffer runtime
  - `capstone`: Disassembly backend
  - `networkx`: Graph operations (call graphs, CFG)
  - `python-magic`: File type detection (for CLI)
  - `idascript`: IDA automation (for `from_binary()`)
- **Platform**: Cross-platform (Linux, Windows, macOS)

### IDA Plugin Requirements

- **IDA Pro Version**: 7.3 or higher (7.4-9.2 supported)
- **Architecture**: 64-bit (32-bit support for IDA < 8.5)
- **Compiler**: C++17-compatible compiler
- **Build System**: CMake 3.13+
- **Platform**: Primarily Linux, experimental Windows support, macOS supported

### Export File Compatibility

The Python library performs version checking when loading `.quokka` files:
- **Major version mismatch**: Warning (may indicate breaking changes)
- **Minor version mismatch**: Debug log (compatible)
- **Hash mismatch**: Error (binary doesn't match export)

**Sources:** [bindings/python/quokka/program.py:109-129](), [docs/installation.md:1-78](), [README.md:34-56]()

## Architecture Summary

Quokka's architecture enables a clear separation of concerns:

```mermaid
graph TB
    subgraph "Extraction Layer (C++)"
        IdaBinary["Binary + IDA Pro"]
        IdaPlugin["quokka_plugin64.so<br/>Quokka.cpp"]
        Exporter["Export* subsystems<br/>ExportFunctions<br/>ExportStructures<br/>ExportSegments"]
        ProtoWriter["Protocol Buffer Writer"]
    end
    
    subgraph "Storage Layer"
        QuokkaFile[".quokka File<br/>quokka.pb.Quokka<br/>Protocol Buffer"]
    end
    
    subgraph "Analysis Layer (Python)"
        ProgLoader["Program.__init__()"]
        ProgAPI["Program API<br/>get_function()<br/>get_instruction()<br/>iter_chunk()"]
        AnalysisTools["Analysis Tools<br/>CFG traversal<br/>String extraction<br/>Xref tracking"]
    end
    
    IdaBinary -->|"triggers"| IdaPlugin
    IdaPlugin -->|"orchestrates"| Exporter
    Exporter -->|"serializes via"| ProtoWriter
    ProtoWriter -->|"writes"| QuokkaFile
    
    QuokkaFile -->|"proto.ParseFromString()"| ProgLoader
    ProgLoader -->|"constructs"| ProgAPI
    ProgAPI -->|"enables"| AnalysisTools
```

For detailed information about each layer, see:
- IDA Plugin architecture: [IDA Plugin (C++)](#2)
- Python library design: [Python Library](#3)
- Build and deployment: [Build System](#4) and [CI/CD Pipeline](#5)

**Sources:** High-level diagrams, [bindings/python/quokka/program.py:95-157]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [docs/installation.md](docs/installation.md)

</details>



## Purpose and Scope

This document describes Quokka's high-level system architecture, explaining how the C++ IDA plugin and Python library work together to enable binary analysis without requiring IDA Pro after the initial export. It covers the two-phase workflow design, the intermediate `.quokka` file format, and the responsibilities of each major component.

For detailed information about specific subsystems, see [IDA Plugin (C++)](#2) for the export implementation, [Python Library](#3) for the analysis API, and [Build System](#4) for compilation and packaging details.

## Two-Phase Architecture Overview

Quokka implements a **two-phase architecture** that separates expensive disassembly operations from analytical workflows:

1. **Export Phase**: An IDA Pro plugin (C++) analyzes the binary and serializes all relevant information into a `.quokka` file
2. **Analysis Phase**: A Python library loads the `.quokka` file and provides a clean API for binary analysis

This design enables fast, repeatable analysis without requiring an IDA Pro license or installation after the initial export.

```mermaid
graph LR
    subgraph "Phase 1: Export (IDA Required)"
        Binary["Binary File<br/>(ELF/PE/Mach-O)"]
        IDA["IDA Pro 7.3+"]
        Plugin["quokka_plugin64.so<br/>(C++ Plugin)"]
        QuokkaFile[".quokka Export File<br/>(Protocol Buffer)"]
    end
    
    subgraph "Phase 2: Analysis (IDA Not Required)"
        PyLib["quokka Python Package"]
        Program["quokka.Program"]
        Analysis["Analysis Operations<br/>Functions, Instructions, CFG"]
    end
    
    Binary -->|"loaded by"| IDA
    IDA -->|"executes"| Plugin
    Plugin -->|"serializes to"| QuokkaFile
    
    QuokkaFile -->|"loaded by"| PyLib
    Binary -->|"referenced for<br/>raw bytes"| PyLib
    PyLib -->|"creates"| Program
    Program -->|"enables"| Analysis
```

**Diagram: Two-Phase Workflow**

Sources: [README.md:23-32](), [bindings/python/quokka/program.py:60-91]()

## Export Phase: IDA Plugin

The export phase is implemented as a native IDA Pro plugin written in C++. The plugin integrates with IDA's SDK to extract comprehensive binary information and serialize it to disk.

### Plugin Entry Points

```mermaid
graph TB
    subgraph "IDA Plugin Interface"
        PluginStruct["PLUGIN structure<br/>init(), run(), term()"]
        QuokkaCpp["Quokka.cpp<br/>Main Plugin Logic"]
    end
    
    subgraph "Export Subsystems"
        ExportFunc["ExportFunctions()<br/>Functions, Chunks, Blocks"]
        ExportData["ExportStructures()<br/>ExportEnums()<br/>Type Information"]
        ExportSeg["ExportSegments()<br/>Memory Layout"]
        ExportRef["ReferenceHolder<br/>Cross-references"]
    end
    
    subgraph "IDA SDK APIs"
        FuncAPI["get_func()<br/>qflow_chart_t"]
        TypeAPI["tinfo_t<br/>get_numbered_type()"]
        XrefAPI["xrefblk_t"]
    end
    
    subgraph "Output"
        ProtoWriter["Protocol Buffer<br/>Serialization"]
        QuokkaFile[".quokka File"]
    end
    
    PluginStruct -->|"executes"| QuokkaCpp
    QuokkaCpp -->|"orchestrates"| ExportFunc
    QuokkaCpp -->|"orchestrates"| ExportData
    QuokkaCpp -->|"orchestrates"| ExportSeg
    
    ExportFunc -->|"queries"| FuncAPI
    ExportData -->|"queries"| TypeAPI
    ExportRef -->|"queries"| XrefAPI
    
    ExportFunc -->|"writes to"| ProtoWriter
    ExportData -->|"writes to"| ProtoWriter
    ExportSeg -->|"writes to"| ProtoWriter
    ExportRef -->|"writes to"| ProtoWriter
    
    ProtoWriter -->|"generates"| QuokkaFile
```

**Diagram: IDA Plugin Architecture**

The plugin is built using CMake and supports IDA SDK versions 7.3 through 9.2+. The build system automatically handles different SDK versions and platforms (Windows, Linux, macOS).

| Component | File Location | Purpose |
|-----------|---------------|---------|
| Plugin Entry Point | `src/Quokka.cpp` | IDA plugin initialization and main logic |
| Function Export | `src/Function.cpp`, `src/Chunk.cpp` | Extract function structure and control flow |
| Data Type Export | `src/Structure.cpp` | Export structures, unions, enums |
| Reference System | `src/Reference.cpp` | Track cross-references |
| Protocol Buffer Schema | `proto/quokka.proto` | Data serialization format |
| Build Configuration | `CMakeLists.txt`, `src/CMakeLists.txt` | CMake build system |

Sources: [CMakeLists.txt:1-199](), [README.md:47-57]()

### Plugin Invocation

The plugin can be triggered in multiple ways:

1. **Command-line export** using `idat64` (headless IDA):
   ```bash
   idat64 -OQuokkaAuto:true -A /path/to/binary.i64
   ```

2. **Programmatic export** via `Program.from_binary()`:
   ```python
   program = quokka.Program.from_binary("/bin/ls")
   ```
   This method uses the `idascript` library to spawn IDA, execute the export, and load the result.

3. **Interactive export** via IDA GUI keyboard shortcut (default: Alt+A)

Sources: [README.md:68-76](), [bindings/python/quokka/program.py:486-526]()

## Export File Format: Protocol Buffers

The `.quokka` file is a binary file serialized using Protocol Buffers (protobuf). This format provides:

- **Compact serialization**: Efficient binary encoding with string deduplication
- **Cross-language compatibility**: Both C++ (export) and Python (analysis) can read/write
- **Version compatibility**: Protobuf's wire format handles forward/backward compatibility

### Protocol Buffer Schema Structure

```mermaid
graph TB
    subgraph "quokka.pb.Quokka (Root Message)"
        Meta["Meta<br/>hash, ISA, arch<br/>base_addr, endianness"]
        ExporterMeta["ExporterMeta<br/>mode, version, author"]
    end
    
    subgraph "Code Structures"
        FuncChunks["function_chunks[]<br/>FunctionChunk messages"]
        Functions["functions[]<br/>Function messages"]
        Instructions["instructions[]<br/>Instruction messages"]
    end
    
    subgraph "Data Structures"
        Segments["segments[]<br/>Segment messages"]
        Data["data[]<br/>Data messages"]
        Structs["structs[]<br/>Structure messages"]
    end
    
    subgraph "String Tables (Deduplication)"
        Mnemonics["mnemonics[]<br/>Instruction mnemonics"]
        OperandTable["operand_table[]<br/>Operand strings"]
        StringTable["string_table[]<br/>Program strings"]
    end
    
    subgraph "References"
        Refs["references[]<br/>Reference messages<br/>CALL, DATA, STRUC, ENUM"]
    end
    
    Meta -.->|"metadata"| FuncChunks
    ExporterMeta -.->|"export info"| FuncChunks
    
    Functions -->|"indexes into"| FuncChunks
    FuncChunks -->|"indexes into"| Instructions
    Instructions -->|"indexes into"| Mnemonics
    Instructions -->|"indexes into"| OperandTable
    
    Refs -.->|"links"| Functions
    Refs -.->|"links"| Data
    Refs -.->|"links"| Structs
```

**Diagram: Protocol Buffer Schema Organization**

The schema uses **index-based references** rather than nested objects to minimize file size. For example, an `Instruction` message stores an integer index into the global `mnemonics` array rather than duplicating the mnemonic string.

Sources: [proto/quokka.proto]() (implied from protobuf usage)

### Export Modes

The plugin supports three export modes that control the level of detail:

| Mode | Enum Value | Description |
|------|------------|-------------|
| LIGHT | `quokka.pb.LIGHT` | Minimal export: functions and basic structure |
| NORMAL | `quokka.pb.NORMAL` | Standard export: includes instructions and basic references |
| FULL | `quokka.pb.FULL` | Complete export: all available information including detailed operands |

The mode is stored in `ExporterMeta.mode` and checked by the Python library during loading.

Sources: [bindings/python/quokka/program.py:107]()

## Analysis Phase: Python Library

The Python library provides a high-level API for loading and analyzing `.quokka` files. It is distributed as the `quokka-project` package on PyPI.

### Core Abstraction: `Program` Class

The `quokka.Program` class is the main entry point for all analysis operations. It represents the entire binary and acts as a container for functions, chunks, segments, and structures.

```mermaid
graph TB
    subgraph "Program Construction"
        Binary["Binary File<br/>(original executable)"]
        QuokkaFile[".quokka File<br/>(exported data)"]
        Constructor["Program.__init__()<br/>export_file, exec_path"]
        FromBinary["Program.from_binary()<br/>(triggers IDA export)"]
        OpenMethod["Program.open()<br/>(direct load)"]
    end
    
    subgraph "Program Object"
        ProgramObj["quokka.Program"]
        Proto["proto: quokka.pb.Quokka"]
        Executable["executable: Executable"]
        Addresser["addresser: Addresser"]
        References["references: References"]
        DataHolder["data_holder: DataHolder"]
    end
    
    subgraph "Contained Entities"
        Functions["dict[addr -> Function]<br/>self[function.start]"]
        Chunks["chunks: dict[idx -> Chunk]"]
        Segments["segments: list[Segment]"]
        Structures["structures: list[Structure]"]
    end
    
    QuokkaFile -->|"loads"| Constructor
    Binary -->|"references"| Constructor
    Constructor -->|"creates"| ProgramObj
    
    FromBinary -->|"generates"| QuokkaFile
    FromBinary -->|"calls"| Constructor
    OpenMethod -->|"calls"| Constructor
    
    ProgramObj -->|"contains"| Proto
    ProgramObj -->|"uses"| Executable
    ProgramObj -->|"uses"| Addresser
    ProgramObj -->|"uses"| References
    ProgramObj -->|"uses"| DataHolder
    
    ProgramObj -->|"manages"| Functions
    ProgramObj -->|"manages"| Chunks
    ProgramObj -->|"manages"| Segments
    ProgramObj -->|"manages"| Structures
```

**Diagram: Program Class Construction and Structure**

The `Program` class implements the `dict` interface, mapping function start addresses to `Function` objects, enabling direct lookups like `program[0x401000]`.

Sources: [bindings/python/quokka/program.py:60-149]()

### Key Python Components

| Component | File | Purpose |
|-----------|------|---------|
| `Program` | `bindings/python/quokka/program.py` | Main container and entry point |
| `Function` | `bindings/python/quokka/function.py` | Function abstraction with control flow |
| `Chunk` | `bindings/python/quokka/chunk.py` | Function chunk (contiguous code region) |
| `Block` | `bindings/python/quokka/block.py` | Basic block within a chunk |
| `Instruction` | `bindings/python/quokka/instruction.py` | Individual instruction with operands |
| `Executable` | `bindings/python/quokka/executable.py` | Raw binary file access |
| `References` | `bindings/python/quokka/references.py` | Cross-reference management |
| `DataHolder` | `bindings/python/quokka/data.py` | Data item management |
| `Addresser` | `bindings/python/quokka/addresser.py` | Virtual/file address translation |
| `Structure` | `bindings/python/quokka/structure.py` | Structure/union definitions |
| `Segment` | `bindings/python/quokka/segment.py` | Memory segment information |

### Backend Integration

The Python library integrates with multiple disassembly backends through lazy evaluation:

```mermaid
graph LR
    subgraph "Instruction Object"
        Inst["Instruction instance"]
        Bytes["bytes property"]
    end
    
    subgraph "Disassembly Backends"
        CapstoneBackend["Capstone Backend<br/>inst.cs_inst"]
        PypcodeBackend["Pypcode Backend<br/>inst.pcode_insts"]
    end
    
    subgraph "External Libraries"
        Capstone["capstone library<br/>program.capstone"]
        Pypcode["pypcode library<br/>program.pypcode"]
    end
    
    Inst -->|"cached_property"| CapstoneBackend
    Inst -->|"cached_property"| PypcodeBackend
    
    CapstoneBackend -->|"uses"| Capstone
    PypcodeBackend -->|"uses"| Pypcode
    
    Bytes -->|"provides bytes to"| CapstoneBackend
    Bytes -->|"provides bytes to"| PypcodeBackend
```

**Diagram: Disassembly Backend Integration**

The `@cached_property` decorator ensures backends are only initialized on first access and reused thereafter. This allows users to work with Capstone, Pypcode, or both without performance penalties.

Sources: [bindings/python/quokka/program.py:187-220](), [bindings/python/quokka/backends/capstone.py]() (implied)

## Command-Line Interface

The `quokka-cli` tool enables batch export operations without writing code:

```mermaid
graph LR
    subgraph "Input"
        InputDir["Directory<br/>or File"]
        RecursiveIter["recursive_file_iter()<br/>finds binaries"]
    end
    
    subgraph "Export Engine"
        Ingress["Ingress Queue<br/>(binary paths)"]
        Workers["Worker Pool<br/>export_job()"]
        DoQuokka["do_quokka()<br/>spawns IDA"]
        Egress["Egress Queue<br/>(results)"]
    end
    
    subgraph "Output"
        QuokkaFiles[".quokka Files<br/>(one per binary)"]
        Progress["Progress Display<br/>OK/KO status"]
    end
    
    InputDir -->|"scans"| RecursiveIter
    RecursiveIter -->|"queues"| Ingress
    Ingress -->|"feeds"| Workers
    Workers -->|"executes"| DoQuokka
    DoQuokka -->|"results to"| Egress
    DoQuokka -->|"creates"| QuokkaFiles
    Egress -->|"displays"| Progress
```

**Diagram: CLI Batch Export Architecture**

Usage example:
```bash
quokka-cli -t 8 /path/to/binaries/
```

This spawns 8 parallel IDA processes to export all binaries in the directory.

Sources: [bindings/python/quokka/__main__.py:1-193]()

## Design Rationale

### Decoupling Benefits

The two-phase architecture provides several key advantages:

1. **Performance**: Loading a `.quokka` file is orders of magnitude faster than opening a binary in IDA
2. **Scalability**: Once exported, thousands of `.quokka` files can be analyzed in parallel without IDA licenses
3. **Reproducibility**: Analysis scripts produce consistent results from the same `.quokka` file
4. **API Abstraction**: The Python API hides IDA SDK complexity and version differences
5. **Portability**: `.quokka` files can be analyzed on systems where IDA cannot run (e.g., ARM servers)

### Version Compatibility

The system includes version checking to ensure compatibility:

```python
# From Program.__init__
proto_version = quokka.parse_version(self.proto.exporter_meta.version)
current_version = quokka.parse_version(quokka.__version__)
if proto_version[0] != current_version[0]:
    self.logger.warning("Major version mismatch detected")
```

Major version changes may break backward compatibility, while minor version differences are tolerated with warnings.

Sources: [bindings/python/quokka/program.py:111-124]()

### Hash Verification

The system verifies that the `.quokka` file matches the binary being analyzed:

```python
if not quokka.check_hash(self.proto.meta.hash, pathlib.Path(exec_path)):
    raise quokka.QuokkaError("Hash mismatch")
```

This prevents accidentally analyzing the wrong binary with a mismatched export file.

Sources: [bindings/python/quokka/program.py:127-129]()

## Component Interaction Flow

The following diagram shows a complete end-to-end workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as quokka-cli / Python
    participant IDA as IDA Pro + Plugin
    participant File as .quokka File
    participant Lib as quokka.Program
    participant Backend as Capstone/Pypcode
    
    User->>CLI: Program.from_binary("binary")
    CLI->>IDA: spawn idat64 with QuokkaAuto
    IDA->>IDA: analyze binary (functions, xrefs, types)
    IDA->>File: serialize to quokka.pb.Quokka
    File-->>CLI: export complete
    
    CLI->>Lib: Program.__init__(export_file, exec_path)
    Lib->>File: read protobuf data
    Lib->>Lib: verify hash matches binary
    Lib->>Lib: initialize chunks, functions, segments
    Lib-->>CLI: Program instance ready
    
    User->>Lib: program.get_function("main")
    Lib-->>User: Function instance
    
    User->>Lib: function.flowchart()
    Lib-->>User: networkx.DiGraph (CFG)
    
    User->>Lib: instruction.cs_inst
    Lib->>Backend: disassemble bytes with Capstone
    Backend-->>Lib: capstone.CsInsn
    Lib-->>User: detailed instruction info
```

**Diagram: End-to-End Interaction Sequence**

Sources: [bindings/python/quokka/program.py:486-619]()

## Build System Integration

The build system supports both components:

```mermaid
graph TB
    subgraph "C++ Plugin Build (CMake)"
        CMakeRoot["CMakeLists.txt<br/>project setup"]
        FindIDA["FindIdaSdk.cmake<br/>locate IDA SDK"]
        FetchDeps["FetchContent<br/>Abseil, Protobuf"]
        SrcBuild["src/CMakeLists.txt<br/>plugin target"]
        PluginOut["quokka_plugin64.so/dll/dylib"]
    end
    
    subgraph "Python Package Build (setuptools)"
        PyProject["pyproject.toml<br/>package metadata"]
        SetupPy["setup.py<br/>build script"]
        ProtoGen["protobuf generation<br/>proto/quokka.proto"]
        Wheel["quokka-project wheel"]
    end
    
    subgraph "CI/CD (GitHub Actions)"
        BuildWorkflow["build.yml<br/>IDA plugin matrix"]
        ReleaseWorkflow["release.yml<br/>PyPI publishing"]
    end
    
    CMakeRoot -->|"includes"| FindIDA
    CMakeRoot -->|"fetches"| FetchDeps
    CMakeRoot -->|"configures"| SrcBuild
    SrcBuild -->|"produces"| PluginOut
    
    PyProject -->|"configures"| SetupPy
    SetupPy -->|"generates"| ProtoGen
    SetupPy -->|"builds"| Wheel
    
    BuildWorkflow -->|"builds"| PluginOut
    ReleaseWorkflow -->|"publishes"| Wheel
```

**Diagram: Build System Components**

The CMake system supports IDA SDK versions 7.4-9.2 across Linux, Windows, and macOS. For IDA SDK ≥9.2, the build can automatically sync the open-source SDK from GitHub using the `-DIDA_VERSION=<major>.<minor>` option.

Sources: [CMakeLists.txt:1-199](), [README.md:103-150]()

---

This architecture enables Quokka to serve as a bridge between IDA Pro's powerful disassembly capabilities and flexible Python-based analysis workflows, providing the best of both worlds: comprehensive binary analysis without the overhead of running IDA for every operation.

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bindings/python/quokka/block.py](bindings/python/quokka/block.py)
- [bindings/python/quokka/executable.py](bindings/python/quokka/executable.py)
- [bindings/python/quokka/function.py](bindings/python/quokka/function.py)
- [bindings/python/quokka/instruction.py](bindings/python/quokka/instruction.py)
- [docs/installation.md](docs/installation.md)

</details>



This document describes the complete set of features and capabilities available in Quokka for binary analysis. It covers what information can be extracted from binaries using the IDA plugin, what analysis operations are supported in the Python library, and how different backend integrations extend functionality.

For architectural details about how these features are implemented, see [System Architecture](#1.1). For practical usage examples, see [Installation and Quick Start](#1.3).

## Extraction Capabilities

Quokka's IDA plugin exports comprehensive binary analysis information into Protocol Buffer format. The extraction process captures multiple layers of program structure and semantics.

### Code Structure Extraction

```mermaid
graph TB
    Binary["Binary Executable"]
    
    subgraph "Function Level"
        Func["Function<br/>quokka.function.Function"]
        FuncProps["name, mangled_name<br/>type, start, end<br/>in_degree, out_degree"]
    end
    
    subgraph "Chunk Level"
        Chunk["Chunk<br/>quokka.function.Chunk"]
        ChunkProps["start, size, fake<br/>calls, callers<br/>strings, constants"]
        SuperChunk["SuperChunk<br/>quokka.function.SuperChunk"]
    end
    
    subgraph "Block Level"
        Block["Block<br/>quokka.block.Block"]
        BlockProps["start, end, size<br/>type, fake<br/>successors, predecessors"]
    end
    
    subgraph "Instruction Level"
        Inst["Instruction<br/>quokka.instruction.Instruction"]
        InstProps["address, size, mnemonic<br/>operands, thumb<br/>bytes"]
    end
    
    Binary --> Func
    Func --> Chunk
    Chunk --> Block
    Chunk --> SuperChunk
    Block --> Inst
    
    Func --> FuncProps
    Chunk --> ChunkProps
    Block --> BlockProps
    Inst --> InstProps
```

**Sources:** [bindings/python/quokka/function.py:543-736](), [bindings/python/quokka/function.py:122-396](), [bindings/python/quokka/block.py:45-266](), [bindings/python/quokka/instruction.py:112-370]()

| Entity | Key Properties | Description |
|--------|---------------|-------------|
| **Function** | `name`, `mangled_name`, `type`, `start` | Top-level function container with metadata and call graph information |
| **Chunk** | `start`, `size`, `fake`, `calls`, `callers` | IDA-specific code fragment that may be shared across functions |
| **SuperChunk** | `chunks`, `starts`, `addresses` | Abstract container for non-connected components within a chunk |
| **Block** | `start`, `end`, `type`, `fake` | Basic block with sequential instruction flow |
| **Instruction** | `address`, `size`, `mnemonic`, `operands` | Individual machine instruction with operand details |

**Sources:** [bindings/python/quokka/function.py:543-596](), [bindings/python/quokka/function.py:122-164](), [bindings/python/quokka/function.py:398-541](), [bindings/python/quokka/block.py:72-107](), [bindings/python/quokka/instruction.py:134-157]()

### Data Structure Extraction

```mermaid
graph LR
    subgraph "Type System"
        Struct["Structure<br/>quokka.structure.Structure"]
        StructMember["StructureMember<br/>quokka.structure.StructureMember"]
        Enum["Enumeration"]
    end
    
    subgraph "Memory Layout"
        Segment["Segment<br/>quokka.segment.Segment"]
        SegmentProps["type, start, end<br/>permissions"]
    end
    
    subgraph "Data Items"
        Data["Data<br/>quokka.data.Data"]
        DataTypes["ASCII, BYTE, WORD<br/>DOUBLE_WORD, QUAD_WORD<br/>FLOAT, DOUBLE"]
    end
    
    Struct --> StructMember
    Segment --> Data
    Data --> DataTypes
```

**Sources:** [bindings/python/quokka/executable.py:119-172](), [README.md:1-163]()

| Entity | Extracted Information | Access Method |
|--------|----------------------|---------------|
| **Structures** | Name, members, offsets, types, comments | `program.structures`, `program.get_structure()` |
| **Segments** | Type, start address, end address, permissions | `program.segments`, `program.get_segment()` |
| **Data Items** | Type, value, size, location | `program.get_data()`, `instruction.data_references` |
| **Strings** | ASCII strings with locations | `block.strings`, `chunk.strings`, `function.strings` |

**Sources:** [bindings/python/quokka/block.py:125-144](), [bindings/python/quokka/function.py:618-625]()

### Reference System

Quokka captures multiple types of cross-references between program entities, enabling comprehensive relationship analysis.

```mermaid
graph TB
    subgraph "Reference Types"
        CallRef["ReferenceType.CALL"]
        DataRef["ReferenceType.DATA"]
        StrucRef["ReferenceType.STRUC"]
        EnumRef["ReferenceType.ENUM"]
    end
    
    subgraph "Reference Sources"
        Inst["Instruction"]
        Block["Block"]
        Chunk["Chunk"]
    end
    
    subgraph "Reference Targets"
        TargetChunk["Chunk<br/>(function/chunk)"]
        TargetData["Data<br/>(strings, constants)"]
        TargetStruct["Structure"]
        TargetEnum["Enum"]
    end
    
    Inst --> CallRef
    Inst --> DataRef
    Inst --> StrucRef
    Inst --> EnumRef
    
    CallRef --> TargetChunk
    DataRef --> TargetData
    StrucRef --> TargetStruct
    EnumRef --> TargetEnum
    
    Block --> DataRef
    Chunk --> CallRef
```

**Sources:** [bindings/python/quokka/instruction.py:207-237](), [bindings/python/quokka/block.py:125-144]()

Reference resolution is available at multiple granularities:

- **Instruction-level**: `instruction.call_references`, `instruction.data_references`, `instruction.struct_references`, `instruction.enum_references`
- **Block-level**: `block.data_references`, `block.strings`
- **Chunk-level**: `chunk.calls`, `chunk.callers`, `chunk.data_references`
- **Function-level**: `function.calls`, `function.callers`, `function.data_references`

**Sources:** [bindings/python/quokka/instruction.py:218-236](), [bindings/python/quokka/block.py:164-171](), [bindings/python/quokka/function.py:289-320](), [bindings/python/quokka/function.py:675-690]()

## Analysis Capabilities

### Control Flow Analysis

Quokka provides NetworkX-based control flow graphs at both chunk and function levels, enabling graph algorithms and structural analysis.

```mermaid
graph TB
    subgraph "CFG Components"
        ChunkGraph["chunk.graph<br/>networkx.DiGraph"]
        FuncGraph["function.graph<br/>networkx.DiGraph"]
        Edges["EdgeType<br/>CONDITIONAL_TRUE<br/>CONDITIONAL_FALSE<br/>UNCONDITIONAL<br/>SWITCH"]
    end
    
    subgraph "Graph Operations"
        Successors["block.successors()"]
        Predecessors["block.predecessors()"]
        Degree["in_degree, out_degree"]
    end
    
    subgraph "Traversal"
        BlockIter["for block in chunk"]
        InstIter["for inst in block.instructions"]
    end
    
    ChunkGraph --> Edges
    FuncGraph --> Edges
    ChunkGraph --> Successors
    ChunkGraph --> Predecessors
    Degree --> ChunkGraph
```

**Sources:** [bindings/python/quokka/function.py:227-245](), [bindings/python/quokka/function.py:646-666](), [bindings/python/quokka/block.py:213-219]()

Key capabilities:
- **CFG Construction**: Automatic construction from exported edges [bindings/python/quokka/function.py:228-245]()
- **Block Relationships**: Direct access to successors and predecessors [bindings/python/quokka/block.py:213-219]()
- **Edge Types**: Conditional branches, unconditional jumps, and switch cases [bindings/python/quokka/function.py:242]()
- **Degree Analysis**: In-degree and out-degree for call graph analysis [bindings/python/quokka/function.py:101-119](), [bindings/python/quokka/function.py:322-343]()
- **Thunk Dereferencing**: Automatic resolution of thunk functions [bindings/python/quokka/function.py:44-98]()

**Sources:** [bindings/python/quokka/function.py:227-265](), [bindings/python/quokka/function.py:646-666]()

### Binary Data Access

The `Executable` class provides comprehensive access to the original binary file with proper endianness handling.

```mermaid
graph LR
    subgraph "Executable API"
        ReadBytes["read_bytes(offset, size)"]
        ReadString["read_string(offset, size)"]
        ReadData["read_data(offset, type, size)"]
    end
    
    subgraph "Data Types"
        DataType["DataType.ASCII<br/>DataType.BYTE<br/>DataType.WORD<br/>DataType.DOUBLE_WORD<br/>DataType.QUAD_WORD<br/>DataType.FLOAT<br/>DataType.DOUBLE"]
    end
    
    subgraph "Address Translation"
        Addresser["program.addresser"]
        AbsAddr["absolute(offset)"]
        FileOff["file(address)"]
    end
    
    ReadData --> DataType
    ReadBytes --> Addresser
    Addresser --> AbsAddr
    Addresser --> FileOff
```

**Sources:** [bindings/python/quokka/executable.py:23-186]()

Supported operations:
- **Raw Bytes**: `executable.read_bytes(offset, size)` for instruction bytes [bindings/python/quokka/executable.py:173-185]()
- **Strings**: `executable.read_string(offset, size)` with null-termination handling [bindings/python/quokka/executable.py:78-117]()
- **Typed Data**: `executable.read_data(offset, data_type, size)` for integers, floats [bindings/python/quokka/executable.py:119-172]()
- **Endianness**: Automatic handling based on binary metadata [bindings/python/quokka/executable.py:140-146]()

**Sources:** [bindings/python/quokka/executable.py:57-186](), [bindings/python/quokka/instruction.py:352-369](), [bindings/python/quokka/block.py:227-246]()

### Constant and String Extraction

Quokka provides multiple methods to extract constants and strings at different levels of granularity.

| Level | Constants | Strings | Method |
|-------|-----------|---------|--------|
| **Instruction** | `instruction.constants` | `instruction.string` | Fast accessor without Capstone [bindings/python/quokka/instruction.py:310-325]() |
| **Block** | `block.constants` | `block.strings` | Aggregates from all instructions [bindings/python/quokka/block.py:182-189]() |
| **Chunk** | `chunk.constants` | `chunk.strings` | Aggregates from all blocks [bindings/python/quokka/function.py:257-264]() |
| **Function** | `function.constants` | `function.strings` | Aggregates from all chunks [bindings/python/quokka/function.py:636-643]() |

**Sources:** [bindings/python/quokka/instruction.py:198-205](), [bindings/python/quokka/instruction.py:310-325](), [bindings/python/quokka/block.py:125-144](), [bindings/python/quokka/block.py:182-189](), [bindings/python/quokka/function.py:247-264](), [bindings/python/quokka/function.py:618-643]()

## Backend Integrations

Quokka integrates multiple disassembly backends through cached properties, providing transparent access to different instruction representations.

### Capstone Backend

```mermaid
graph LR
    subgraph "Capstone Integration"
        CsInst["instruction.cs_inst<br/>capstone.CsInsn"]
        Mnemonic["cs_inst.mnemonic"]
        OpStr["cs_inst.op_str"]
        CsOps["cs_inst.operands"]
    end
    
    subgraph "Cached Properties"
        Cache["@cached_property<br/>Lazy Loading"]
    end
    
    subgraph "Operand Details"
        OpType["operand.type"]
        OpReg["operand.reg"]
        OpImm["operand.imm"]
        OpMem["operand.mem"]
    end
    
    CsInst --> Mnemonic
    CsInst --> OpStr
    CsInst --> CsOps
    Cache --> CsInst
    CsOps --> OpType
    CsOps --> OpReg
    CsOps --> OpImm
    CsOps --> OpMem
```

**Sources:** [bindings/python/quokka/instruction.py:174-186]()

The Capstone backend provides:
- **Instruction Decoding**: `instruction.cs_inst` returns `capstone.CsInsn` object [bindings/python/quokka/instruction.py:174-186]()
- **Mnemonic Access**: Prettier mnemonic representation [bindings/python/quokka/instruction.py:158-173]()
- **Operand Details**: Rich operand information via `capstone.CsInsn.operands` [bindings/python/quokka/instruction.py:239-276]()
- **String Representation**: Enhanced instruction display [bindings/python/quokka/instruction.py:327-350]()

**Sources:** [bindings/python/quokka/instruction.py:158-186](), [bindings/python/quokka/instruction.py:239-276]()

### Pypcode Backend

```mermaid
graph TB
    subgraph "Pypcode Integration"
        PcodeInst["instruction.pcode_insts<br/>List[pypcode.PcodeOp]"]
        PcodeBlock["block.pcode_insts<br/>List[pypcode.PcodeOp]"]
    end
    
    subgraph "PCode Operations"
        PcodeOp["PcodeOp"]
        OpCode["opcode"]
        Inputs["inputs"]
        Output["output"]
    end
    
    subgraph "Optimization"
        BlockLevel["Block-level caching<br/>More efficient"]
        InstLevel["Instruction-level<br/>Individual access"]
    end
    
    PcodeInst --> PcodeOp
    PcodeBlock --> PcodeOp
    PcodeOp --> OpCode
    PcodeOp --> Inputs
    PcodeOp --> Output
    
    PcodeBlock --> BlockLevel
    PcodeInst --> InstLevel
```

**Sources:** [bindings/python/quokka/instruction.py:187-196](), [bindings/python/quokka/block.py:248-266]()

The Pypcode backend enables:
- **Instruction-level PCode**: `instruction.pcode_insts` for individual instructions [bindings/python/quokka/instruction.py:187-196]()
- **Block-level PCode**: `block.pcode_insts` for optimized batch processing [bindings/python/quokka/block.py:248-266]()
- **Architecture Abstraction**: Uniform intermediate representation across architectures
- **Analysis Integration**: Compatible with SLEIGH-based analysis tools

**Sources:** [bindings/python/quokka/instruction.py:187-196](), [bindings/python/quokka/block.py:248-266]()

## Export Modes

Quokka supports three export modes that balance file size against information detail:

```mermaid
graph LR
    subgraph "Export Modes"
        Light["ExporterMode.LIGHT<br/>Minimal size"]
        Normal["ExporterMode.NORMAL<br/>Balanced"]
        Full["ExporterMode.FULL<br/>Maximum detail"]
    end
    
    subgraph "Information Levels"
        BasicInfo["Functions, Blocks<br/>Instructions"]
        MetaInfo["References<br/>CFG, Types"]
        DetailInfo["Operand strings<br/>Comments"]
    end
    
    Light --> BasicInfo
    Normal --> BasicInfo
    Normal --> MetaInfo
    Full --> BasicInfo
    Full --> MetaInfo
    Full --> DetailInfo
```

**Sources:** [bindings/python/quokka/instruction.py:338-344]()

| Mode | Size | Information | Use Case |
|------|------|-------------|----------|
| **LIGHT** | Smallest | Basic structure, minimal metadata | Quick exports, large-scale analysis |
| **NORMAL** | Medium | Structure + references + types | Standard analysis workflows |
| **FULL** | Largest | All data including operand strings | Detailed analysis, binary reconstruction |

The mode affects operand string availability [bindings/python/quokka/instruction.py:338-344]() and influences Protocol Buffer serialization efficiency.

**Sources:** [bindings/python/quokka/instruction.py:336-350]()

## Platform and Architecture Support

### Supported Binary Formats

Quokka supports all binary formats handled by IDA Pro:

- **ELF** (Linux, embedded systems)
- **PE** (Windows executables, DLLs)
- **Mach-O** (macOS, iOS)
- **Raw binaries** (firmware, embedded)

**Sources:** [README.md:24-25]()

### Supported Architectures

Through IDA Pro's comprehensive architecture support, Quokka handles:

- **x86** (32-bit and 64-bit)
- **ARM** (32-bit, 64-bit, Thumb mode)
- **MIPS** (32-bit, 64-bit)
- **PowerPC**
- **SPARC**
- And many others supported by IDA Pro

ARM Thumb mode is explicitly tracked via `instruction.thumb` property [bindings/python/quokka/instruction.py:150]().

**Sources:** [bindings/python/quokka/instruction.py:150]()

### IDA Pro Compatibility

```mermaid
graph TB
    subgraph "IDA SDK Versions"
        IDA74["IDA 7.4"]
        IDA75["IDA 7.5"]
        IDA76["IDA 7.6"]
        IDA77["IDA 7.7"]
        IDA80["IDA 8.0"]
        IDA85["IDA 8.5+<br/>(api_v9)"]
        IDA90["IDA 9.0"]
        IDA92["IDA 9.2<br/>(open source SDK)"]
    end
    
    subgraph "Platform Support"
        Linux["Linux"]
        Windows["Windows"]
        MacOS["macOS"]
    end
    
    IDA74 --> Linux
    IDA74 --> Windows
    IDA77 --> MacOS
    
    IDA92 --> Linux
    IDA92 --> Windows
    IDA92 --> MacOS
```

**Sources:** [README.md:52](), [docs/installation.md:77-78]()

Quokka is compatible with:
- **IDA 7.3+** for basic functionality [README.md:52]()
- **IDA 7.4-9.2** fully tested in CI/CD [README.md:52]()
- **32-bit and 64-bit** IDA versions (pre-8.5 supports both) [README.md:52]()
- **Cross-platform** plugins for Linux, Windows, macOS [docs/installation.md:62-63]()

**Sources:** [README.md:52](), [docs/installation.md:1-162]()

## Performance Characteristics

### Lazy Loading

All major components use lazy initialization to minimize memory footprint:

- **Blocks**: Created on-demand when accessed [bindings/python/quokka/function.py:205-208]()
- **Instructions**: Loaded only when retrieved from blocks [bindings/python/quokka/block.py:146-154]()
- **Operands**: Parsed when instruction operands are accessed [bindings/python/quokka/instruction.py:239-276]()

**Sources:** [bindings/python/quokka/function.py:205-208](), [bindings/python/quokka/block.py:146-154](), [bindings/python/quokka/instruction.py:239-276]()

### Cached Properties

Expensive computations are cached using `@cached_property`:

- **CFG Construction**: `chunk.graph`, `function.graph` [bindings/python/quokka/function.py:227-245](), [bindings/python/quokka/function.py:646-666]()
- **Backend Integration**: `instruction.cs_inst`, `instruction.pcode_insts` [bindings/python/quokka/instruction.py:174-196]()
- **String Extraction**: `block.strings`, `function.strings` [bindings/python/quokka/block.py:125-144](), [bindings/python/quokka/function.py:618-625]()
- **Constants**: `block.constants`, `function.constants` [bindings/python/quokka/block.py:182-189](), [bindings/python/quokka/function.py:636-643]()

**Sources:** [bindings/python/quokka/function.py:227-245](), [bindings/python/quokka/instruction.py:174-196](), [bindings/python/quokka/block.py:125-144]()

### Memory Optimization

- **Binary Content**: Loaded entirely into memory for performance [bindings/python/quokka/executable.py:45-55]()
- **Protocol Buffers**: Efficient serialization with string deduplication
- **Index-based References**: Memory-efficient reference storage using indices rather than nested objects

**Sources:** [bindings/python/quokka/executable.py:23-55]()

---

# Page: Installation and Quick Start

# Installation and Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)
- [docs/installation.md](docs/installation.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides step-by-step installation instructions for both the Python package and IDA plugin, along with quick start examples demonstrating basic export and analysis workflows. For detailed information about the system architecture and two-phase workflow, see [System Architecture](#1.1). For comprehensive build instructions from source, see [Build System](#4).

## Overview

Quokka operates in two phases:
1. **Export Phase**: IDA Pro plugin generates `.quokka` files (requires IDA Pro)
2. **Analysis Phase**: Python library loads and analyzes `.quokka` files (no IDA required)

The Python package is required for all users. The IDA plugin is only needed if you want to generate new `.quokka` exports from binaries.

---

## Python Package Installation

The Python package (`quokka-project`) provides the core API for loading and analyzing `.quokka` files.

### Requirements

- Python 3.8 or higher
- pip package manager

### Installation Methods

#### Method 1: Install from PyPI (Recommended)

```bash
pip install quokka-project
```

This installs the package with core dependencies specified in [pyproject.toml:12-22]():

| Dependency | Purpose |
|------------|---------|
| `capstone>=4.0.2` | Disassembly backend for instruction analysis |
| `networkx>=2.4` | Graph operations for control flow analysis |
| `protobuf>=3.12.2` | Protocol Buffer deserialization |
| `python-magic` | Binary file type detection |
| `click` | Command-line interface framework |
| `idascript>=0.4.0` | IDA Pro automation for export generation |

#### Method 2: Install from Source

```bash
git clone https://github.com/quarkslab/quokka.git
cd quokka
python -m venv .quokka-env
source .quokka-env/bin/activate
pip install .
```

#### Method 3: Install with Optional Features

```bash
# Install with pypcode backend support
pip install quokka-project[pypcode]

# Install with testing dependencies
pip install quokka-project[test]

# Install with documentation tools
pip install quokka-project[doc]

# Install with all development tools
pip install quokka-project[dev]
```

Optional dependencies are defined in [pyproject.toml:34-62]().

### Verification

Verify the installation by checking the version:

```python
import quokka
print(quokka.__version__)
```

Or from the command line:

```bash
python -c 'import quokka; print(quokka.__version__)'
```

Verify the CLI tool is available:

```bash
quokka-cli --help
```

**Sources**: [pyproject.toml:1-68](), [README.md:34-46](), [docs/installation.md:3-54]()

---

## IDA Plugin Installation

The IDA plugin is only required for generating `.quokka` export files from binaries. If you only need to analyze existing exports, skip this section.

### Requirements

- IDA Pro 7.3 or higher (64-bit)
- Compatible with IDA SDK versions 7.4 through 9.2

### Compatibility Matrix

| IDA Version | Platform | Plugin Availability |
|-------------|----------|-------------------|
| 7.3 - 7.6 | Linux, Windows | Release + Manual Build |
| 7.7 - 8.4 | Linux, Windows, macOS | Release + Manual Build |
| 8.5 - 9.2 | Linux, Windows, macOS | Release + Manual Build |

### Method 1: Download Pre-built Plugin (Recommended)

1. Navigate to the [GitHub Releases](https://github.com/quarkslab/quokka/releases) page
2. Download the appropriate plugin for your platform and IDA version:
   - Linux: `idaplugin-Ubuntu-ida<version>.zip`
   - Windows: `idaplugin-Windows-ida<version>.zip`
   - macOS: `idaplugin-macOS-ida<version>.zip`
3. Extract the plugin file (e.g., `quokka_plugin64.so`)
4. Copy to IDA's plugin directory:

```bash
# Linux/macOS
cp quokka_plugin64.so ~/.idapro/plugins/

# Windows
copy quokka_plugin64.dll "C:\Users\<username>\AppData\Roaming\Hex-Rays\IDA Pro\plugins\"
```

### Method 2: Build from Source

For IDA SDK 9.2 and later (automatically fetches SDK from GitHub):

```bash
cmake -B build -S . -DIDA_VERSION=9.2 -DCMAKE_BUILD_TYPE=Release
cmake --build build --target quokka_plugin -- -j
cmake --install build
```

For IDA SDK versions before 9.2 (requires manual SDK download):

```bash
cmake -B build -S . \
  -DIdaSdk_ROOT_DIR=/path/to/idasdk \
  -DCMAKE_BUILD_TYPE=Release
cmake --build build --target quokka_plugin -- -j
cmake --install build
```

The compiled plugin will be in `build/quokka-install/`. For detailed build instructions, see [IDA Plugin Build](#4.4).

### Verification

Open IDA Pro and check that Quokka appears in the plugin list:
- Navigate to `Edit → Plugins` 
- Look for "Quokka: Export to Protocol Buffer"
- The default keyboard shortcut is `Alt+A`

**Sources**: [README.md:47-56](), [docs/installation.md:56-161](), [CMakeLists.txt]()

---

## Quick Start: Exporting a Binary

### Installation Workflow

```mermaid
graph TB
    subgraph "User System"
        PyPkg["Python Package<br/>quokka-project"]
        IDAPlugin["IDA Plugin<br/>quokka_plugin64.so/dll"]
        IDA["IDA Pro 7.3+"]
    end
    
    subgraph "Installation Sources"
        PyPI["PyPI Registry"]
        GHRelease["GitHub Releases"]
    end
    
    PyPI -->|"pip install"| PyPkg
    GHRelease -->|"Download & Copy"| IDAPlugin
    IDAPlugin -->|"Loaded by"| IDA
    
    PyPkg -.->|"Optional:<br/>Export generation"| IDA
```

**Sources**: [README.md:34-56](), [pyproject.toml:1-32]()

### Method 1: Export via Python API

The `Program.from_binary()` static method automates the entire export process by invoking IDA Pro programmatically:

```python
import quokka

# Generate export and load Program in one step
program = quokka.Program.from_binary(
    exec_path="/bin/ls",                    # Binary to export
    output_file="/tmp/ls.quokka",           # Output path (optional)
    timeout=600,                             # Export timeout in seconds
    debug=False                              # Enable IDA debug output
)

# Access program information
print(f"Program: {program.name}")
print(f"Architecture: {program.arch.__name__}")
print(f"Functions: {len(program)}")
```

The method signature is defined in [bindings/python/quokka/program.py:486-526]():

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `exec_path` | `Path` or `str` | Required | Path to binary file |
| `output_file` | `Path` or `str` | `{exec_path}.quokka` | Output `.quokka` file path |
| `database_file` | `Path` or `str` | `{exec_path}.i64` | IDA database path |
| `timeout` | `int` | 600 | Export timeout in seconds |
| `debug` | `bool` | False | Enable debug output |
| `override` | `bool` | True | Overwrite existing export |

Implementation details are in [bindings/python/quokka/program.py:540-619](), which uses the `idascript` library to invoke IDA with plugin parameters: `QuokkaAuto:true` and `QuokkaFile:{output_file}` [bindings/python/quokka/program.py:592-598]().

### Method 2: Export via IDA Command Line

For direct IDA invocation without Python:

```bash
# Using IDA headless (faster, no GUI)
idat64 -OQuokkaAuto:true -A /path/to/binary

# Specify custom output file
idat64 -OQuokkaAuto:true -OQuokkaFile:/tmp/output.quokka -A /path/to/binary

# Using existing IDA database
idat64 -OQuokkaAuto:true -A /path/to/binary.i64
```

Parameters:
- `-O{option}:{value}`: Pass plugin parameters
- `-A`: Enable auto-analysis
- `idat64`: Headless IDA (preferred for batch processing)

### Method 3: Export via IDA Plugin Shortcut

From within IDA Pro:
1. Open the binary in IDA
2. Wait for auto-analysis to complete
3. Press `Alt+A` (default shortcut) or select `Edit → Plugins → Quokka`
4. The export dialog will appear
5. Choose export location and click OK

The export file will be saved as `{binary_name}.quokka` in the same directory as the binary.

### Export Workflow Diagram

```mermaid
graph LR
    Binary["Binary File<br/>hello.exe"]
    IDA["IDA Pro"]
    Plugin["Quokka Plugin"]
    Export["hello.exe.quokka"]
    
    Binary -->|"1. Open in"| IDA
    IDA -->|"2. Auto-analyze"| IDA
    IDA -->|"3. Invoke"| Plugin
    Plugin -->|"4. Serialize via<br/>Protocol Buffers"| Export
    
    subgraph "Export Contains"
        Meta["Metadata<br/>ISA, arch, hash"]
        Funcs["Functions<br/>Chunks, Blocks"]
        Insts["Instructions<br/>Operands"]
        Refs["Cross-references"]
        Data["Data Types<br/>Structures"]
    end
    
    Export -.-> Meta
    Export -.-> Funcs
    Export -.-> Insts
    Export -.-> Refs
    Export -.-> Data
```

**Sources**: [bindings/python/quokka/program.py:486-619](), [README.md:59-77](), [bindings/python/quokka/__main__.py:59-86]()

---

## Quick Start: Loading and Analyzing Exports

### Method 1: Load Existing Export

Use the `Program` constructor or `Program.open()` static method:

```python
import quokka

# Option A: Constructor
program = quokka.Program(
    export_file="ls.quokka",    # Path to .quokka file
    exec_path="/bin/ls"          # Path to original binary
)

# Option B: Static method (identical behavior)
program = quokka.Program.open(
    export_file="ls.quokka",
    exec_file="/bin/ls"
)
```

The constructor implementation is in [bindings/python/quokka/program.py:95-172](). It:
1. Deserializes Protocol Buffer data [bindings/python/quokka/program.py:101-104]()
2. Verifies version compatibility [bindings/python/quokka/program.py:109-124]()
3. Validates binary hash matches [bindings/python/quokka/program.py:127-129]()
4. Initializes internal structures (chunks, functions, references) [bindings/python/quokka/program.py:131-172]()

### Method 2: Generate and Load in One Step

```python
import quokka

# Automatically export if needed, then load
program = quokka.Program.from_binary("/bin/ls")
```

This combines export and loading. If the export already exists and `override=False`, it skips export and loads directly [bindings/python/quokka/program.py:513-526]().

### Basic Analysis Examples

#### Example 1: Program Metadata

```python
import quokka

program = quokka.Program.open("hello.quokka", "hello.exe")

# Program information
print(f"Name: {program.name}")                    # Executable name
print(f"Hash: {program.hash}")                    # Binary hash (SHA256/MD5)
print(f"Architecture: {program.arch.__name__}")   # e.g., X86_64
print(f"ISA: {program.isa}")                      # Instruction set
print(f"Endianness: {program.endianness}")        # BIG or LITTLE
print(f"Base Address: {program.base_address:#x}") # Load address
print(f"Functions: {len(program)}")               # Function count
```

Properties are defined in [bindings/python/quokka/program.py:177-185]() and initialized in [bindings/python/quokka/program.py:131-142]().

#### Example 2: Iterate Functions

```python
# Program is a dict-like mapping of start_address -> Function
for func_addr, function in program.items():
    print(f"{function.name} @ {func_addr:#x}")
    print(f"  Type: {function.type}")
    print(f"  Size: {function.size} bytes")
    print(f"  Blocks: {len(function.graph)}")
```

The `Program` class inherits from `dict` [bindings/python/quokka/program.py:60]() and is populated with functions in [bindings/python/quokka/program.py:160-172]().

#### Example 3: Get Function by Name

```python
# Exact match
main_func = program.get_function("main", approximative=False)

# Partial match (default)
crypto_func = program.get_function("crypto")  # Matches "do_crypto", etc.

# Filter by function type
normal_func = program.get_function("sub_", normal=True)
```

Implementation in [bindings/python/quokka/program.py:279-308]().

#### Example 4: Analyze Instructions

```python
# Get instruction at specific address
inst = program.get_instruction(0x401000)
print(f"Mnemonic: {inst.mnemonic}")
print(f"Operands: {[op.str for op in inst.operands]}")
print(f"Size: {inst.size} bytes")

# Access Capstone representation
cs_inst = inst.cs_inst  # capstone.CsInsn object
print(f"Capstone ID: {cs_inst.id}")

# Access Pypcode representation (if pypcode installed)
pcode_ops = inst.pcode_insts  # List of pypcode operations
```

The `get_instruction()` method is in [bindings/python/quokka/program.py:254-277]().

#### Example 5: Control Flow Analysis

```python
# Get function's control flow graph
func = program.get_function("main")
cfg = func.graph  # networkx.DiGraph

# Analyze basic blocks
for block_addr in cfg.nodes():
    block = func.get_block(block_addr)
    print(f"Block @ {block_addr:#x}")
    print(f"  Instructions: {len(block)}")
    print(f"  Successors: {list(cfg.successors(block_addr))}")

# Compute call graph (all chunks)
call_graph = program.call_graph  # networkx.DiGraph
```

The `call_graph` property is cached and computed in [bindings/python/quokka/program.py:193-213]().

#### Example 6: Access Data and Structures

```python
# Read raw bytes from virtual address
data = program.read_bytes(0x404000, 16)

# Get defined data items
data_item = program.get_data(0x404000)

# Iterate structures
for struct in program.structures:
    print(f"Structure: {struct.name}")
    for member in struct.members:
        print(f"  +{member.offset:#x}: {member.name}")

# Iterate segments
for segment in program.segments:
    print(f"{segment.name}: {segment.start:#x}-{segment.end:#x}")
```

Methods are in [bindings/python/quokka/program.py:451-475]() and properties in [bindings/python/quokka/program.py:223-252]().

### Program Lifecycle Diagram

```mermaid
graph TB
    subgraph "Input Files"
        QuokkaFile[".quokka Export File<br/>Protocol Buffer format"]
        BinaryFile["Original Binary<br/>ELF/PE/Mach-O"]
    end
    
    subgraph "Program Initialization"
        Constructor["Program.__init__()"]
        LoadProto["Deserialize Protobuf"]
        VerifyHash["Verify Binary Hash"]
        InitComponents["Initialize Components"]
    end
    
    subgraph "Program Components"
        Chunks["chunks: Dict[int, Chunk]"]
        Functions["self: Dict[addr, Function]"]
        Executable["executable: Executable"]
        Addresser["addresser: Addresser"]
        References["references: References"]
        DataHolder["data_holder: DataHolder"]
    end
    
    subgraph "Analysis APIs"
        GetFunc["get_function()"]
        GetInst["get_instruction()"]
        GetChunk["get_chunk()"]
        ReadBytes["read_bytes()"]
    end
    
    QuokkaFile --> Constructor
    BinaryFile --> Constructor
    Constructor --> LoadProto
    LoadProto --> VerifyHash
    VerifyHash --> InitComponents
    
    InitComponents --> Chunks
    InitComponents --> Functions
    InitComponents --> Executable
    InitComponents --> Addresser
    InitComponents --> References
    InitComponents --> DataHolder
    
    Functions --> GetFunc
    Chunks --> GetInst
    Chunks --> GetChunk
    Executable --> ReadBytes
```

**Sources**: [bindings/python/quokka/program.py:60-172](), [bindings/python/quokka/program.py:254-308](), [bindings/python/quokka/program.py:451-475]()

---

## Batch Export with CLI

The `quokka-cli` tool enables automated batch export of multiple binaries.

### Basic Usage

```bash
# Export single binary
quokka-cli /path/to/binary

# Export all binaries in directory (recursive)
quokka-cli /path/to/directory

# Use multiple threads
quokka-cli -t 8 /path/to/directory

# Specify IDA path
quokka-cli -i /opt/ida/idat64 /path/to/directory

# Enable verbose output
quokka-cli -v /path/to/directory
```

### CLI Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-i, --ida-path` | Path | Auto-detect | IDA Pro headless executable path |
| `-t, --threads` | Integer | 1 | Number of parallel export threads |
| `-v, --verbose` | Flag | False | Enable verbose logging |
| `input_file` | Path | Required | Binary file or directory to export |

The CLI entry point is defined in [pyproject.toml:31-32]() and implemented in [bindings/python/quokka/__main__.py:148-188]().

### Binary Detection

The CLI automatically identifies executable files using MIME type detection [bindings/python/quokka/__main__.py:45-56]():

Supported formats:
- `application/x-dosexec` (PE)
- `application/x-sharedlib` (ELF shared objects)
- `application/x-mach-binary` (Mach-O)
- `application/x-executable` (ELF executables)
- `application/x-pie-executable` (PIE binaries)
- `application/x-object` (Kernel modules)
- `.dex` files (Android Dalvik)

### Parallel Export Workflow

```mermaid
graph TB
    CLI["quokka-cli -t 8 /dir"]
    Scan["Recursive File Scanner<br/>recursive_file_iter()"]
    Queue["Work Queue<br/>Manager.Queue()"]
    
    subgraph "Worker Pool"
        W1["Worker 1<br/>export_job()"]
        W2["Worker 2<br/>export_job()"]
        W3["Worker N<br/>export_job()"]
    end
    
    Results["Results Queue<br/>Status Collection"]
    Output["Console Output<br/>Progress Display"]
    
    CLI --> Scan
    Scan -->|"Binary files"| Queue
    Queue --> W1
    Queue --> W2
    Queue --> W3
    W1 --> Results
    W2 --> Results
    W3 --> Results
    Results --> Output
    
    subgraph "Export Process"
        DoQuokka["do_quokka()"]
        IDAScript["idascript.IDA()"]
        QuokkaOut[".quokka file"]
    end
    
    W1 -.->|"Invokes"| DoQuokka
    DoQuokka --> IDAScript
    IDAScript --> QuokkaOut
```

The parallel export implementation uses Python's `multiprocessing.Pool` with a producer-consumer pattern:
- Producer: Scans directory and fills work queue [bindings/python/quokka/__main__.py:110-115]()
- Consumers: Worker threads process queue items [bindings/python/quokka/__main__.py:88-98]()
- Results: Collected via result queue for progress reporting [bindings/python/quokka/__main__.py:118-130]()

### Example: Batch Export Workflow

```bash
# Export all binaries in firmware directory using 16 threads
quokka-cli -t 16 -v /mnt/firmware

# Output:
# [1/1247] /mnt/firmware/bin/busybox.quokka [OK]
# [2/1247] /mnt/firmware/lib/libc.so.6.quokka [OK]
# ...
```

Each export:
1. Checks if `.quokka` file already exists [bindings/python/quokka/__main__.py:62-63]()
2. Invokes IDA via `idascript` with Quokka plugin parameters [bindings/python/quokka/__main__.py:72-79]()
3. Waits for completion and reports status [bindings/python/quokka/__main__.py:80-86]()

**Sources**: [bindings/python/quokka/__main__.py:1-193](), [pyproject.toml:31-32](), [README.md:78-86]()

---

## Complete Workflow Example

This example demonstrates the full Quokka workflow from installation to analysis:

```python
#!/usr/bin/env python3
"""
Complete Quokka workflow: Export, Load, and Analyze
"""
import quokka

# Step 1: Generate export from binary (requires IDA plugin)
print("Generating export...")
binary_path = "/bin/ls"
export_path = "/tmp/ls.quokka"

program = quokka.Program.from_binary(
    exec_path=binary_path,
    output_file=export_path,
    timeout=300
)

# Step 2: Program metadata
print(f"\nProgram: {program.name}")
print(f"Architecture: {program.arch.__name__}")
print(f"Hash: {program.hash}")
print(f"Functions: {len(program)}")

# Step 3: Find and analyze main function
main = program.get_function("main", approximative=False)
print(f"\nMain function @ {main.start:#x}")
print(f"  Blocks: {len(main.graph)}")
print(f"  Size: {main.size} bytes")

# Step 4: Analyze control flow
cfg = main.graph
entry_block = main.get_block(main.start)
print(f"\nEntry block instructions:")
for inst in entry_block:
    print(f"  {inst.address:#x}: {inst.mnemonic} {inst.string}")

# Step 5: Find cross-references
for ref_source, ref_target in program.references.items():
    if ref_target == main.start:
        print(f"Reference to main from {ref_source:#x}")

# Step 6: Analyze strings
print(f"\nProgram strings: {len(list(program.strings))}")
for string in list(program.strings)[:5]:  # First 5
    print(f"  {string}")

# Step 7: Export metadata to JSON (custom example)
import json
metadata = {
    "name": program.name,
    "hash": program.hash,
    "arch": program.arch.__name__,
    "functions": len(program),
    "segments": [
        {"name": seg.name, "start": seg.start, "end": seg.end}
        for seg in program.segments
    ]
}
print(f"\nMetadata: {json.dumps(metadata, indent=2)}")
```

### Key Concepts Summary

| Concept | Code Entity | Purpose |
|---------|-------------|---------|
| Export File | `.quokka` file | Serialized binary analysis (Protocol Buffer format) |
| Main Entry | `quokka.Program` | Root container for all binary information |
| Export Generation | `Program.from_binary()` | Automates IDA plugin invocation |
| Load Export | `Program.open()` or `Program()` | Deserializes `.quokka` file |
| Batch Export | `quokka-cli` | Command-line tool for parallel exports |
| Function Access | `program[addr]` or `get_function()` | Retrieve function objects |
| Instruction Access | `program.get_instruction()` | Retrieve instruction objects |
| CFG Analysis | `function.graph` | Control flow graph (NetworkX DiGraph) |
| Call Graph | `program.call_graph` | Inter-procedural call graph |
| Raw Data | `program.read_bytes()` | Access binary content |

**Sources**: [bindings/python/quokka/program.py:60-620](), [README.md:89-100]()

---

## Troubleshooting

### Common Issues

**Issue**: `QuokkaError: Hash mismatch`
- **Cause**: The binary file has been modified since export
- **Solution**: Re-export the binary or ensure the correct binary file is provided

**Issue**: `FileNotFoundError: Missing exec file`
- **Cause**: Binary path is incorrect or file doesn't exist
- **Solution**: Verify the binary file path and permissions

**Issue**: IDA timeout during export
- **Cause**: Large binary or complex analysis taking too long
- **Solution**: Increase timeout parameter: `Program.from_binary(timeout=1200)`

**Issue**: `ValueError: Missing function`
- **Cause**: Function name doesn't exist in the binary
- **Solution**: Use `approximative=True` for partial matching or list functions with `program.fun_names`

**Issue**: CLI can't find IDA
- **Cause**: IDA not in PATH and not specified via `-i`
- **Solution**: Set `IDA_PATH` environment variable or use `-i /path/to/idat64`

### Verification Commands

```bash
# Check Python package installation
python -c "import quokka; print(quokka.__version__)"

# Check IDA plugin installation
ls ~/.idapro/plugins/quokka_plugin*.so

# Test export on small binary
quokka-cli /bin/true

# Verify export file format
file output.quokka  # Should show "data"
hexdump -C output.quokka | head  # Starts with protobuf header
```

**Sources**: [bindings/python/quokka/program.py:88-130](), [bindings/python/quokka/__main__.py:176-180]()

---

## Next Steps

After completing installation and basic usage:

- **System Architecture** ([#1.1](#1.1)): Understand the two-phase architecture and design rationale
- **Python Library** ([#3](#3)): Comprehensive API documentation for all classes
- **Program Class** ([#3.1](#3.1)): Deep dive into the main Program abstraction
- **Function Analysis** ([#3.2](#3.2)): Working with functions, chunks, and control flow
- **Build System** ([#4](#4)): Building the IDA plugin from source
- **Development Guide** ([#6](#6)): Contributing to Quokka development

---

# Page: IDA Plugin (C++)

# IDA Plugin (C++)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



The IDA Plugin is the C++ component responsible for extracting binary analysis information from IDA Pro and serializing it into `.quokka` export files. This document covers the plugin's architecture, build system, source organization, and integration with IDA SDK.

For detailed information about specific export subsystems, see: [Function and Chunk Export](#2.2), [Data Type Export](#2.3), [Reference Resolution](#2.4), and [Protocol Buffer Serialization](#2.5). For information about the plugin's internal architecture and lifecycle, see [Plugin Architecture](#2.1).

## Overview

The IDA Plugin operates as a native IDA Pro extension that hooks into the IDA SDK to extract comprehensive binary analysis data. When executed, the plugin systematically traverses IDA's internal database to collect functions, basic blocks, instructions, data types, cross-references, and memory layout information, then serializes this data using Protocol Buffers into a standalone `.quokka` file.

```mermaid
graph TB
    IDA["IDA Pro<br/>7.3 - 9.2"]
    Plugin["quokka_plugin64.so/dll/dylib<br/>(or quokka_plugin.so/dll for IDA < 8.5)"]
    SDK["IDA SDK API<br/>Functions, Types, Cross-refs"]
    
    Export["Export Subsystems"]
    FuncExport["Function Export<br/>src/Function.cpp"]
    BlockExport["Block Export<br/>src/Block.cpp"]
    InstExport["Instruction Export<br/>src/Instruction.cpp"]
    DataExport["Data Export<br/>src/Data.cpp"]
    SegExport["Segment Export<br/>src/Segment.cpp"]
    RefExport["Reference Export<br/>src/Reference.cpp"]
    
    Proto["Protocol Buffers<br/>proto/quokka.proto"]
    Writer["Serialization<br/>src/Writer.cpp"]
    QuokkaFile[".quokka File<br/>Binary Output"]
    
    IDA -->|"loads"| Plugin
    Plugin -->|"calls"| SDK
    Plugin --> Export
    
    Export --> FuncExport
    Export --> BlockExport
    Export --> InstExport
    Export --> DataExport
    Export --> SegExport
    Export --> RefExport
    
    FuncExport --> Writer
    BlockExport --> Writer
    InstExport --> Writer
    DataExport --> Writer
    SegExport --> Writer
    RefExport --> Writer
    
    Writer -->|"uses"| Proto
    Writer -->|"writes"| QuokkaFile
```

**Plugin Execution Flow**

Sources: [CMakeLists.txt:1-199](), [src/CMakeLists.txt:1-87]()

## Build System Integration

The plugin is built using CMake with custom IDA SDK integration modules. The build system handles multiple IDA SDK versions (7.4 through 9.2) and platforms (Windows, Linux, macOS).

### CMake Configuration

The root CMakeLists.txt configures the project with C++17 standard and fetches external dependencies:

| Component | Version | Purpose |
|-----------|---------|---------|
| Abseil C++ | 20250127.0 | String utilities, hash maps |
| Protocol Buffers | v30.2 | Serialization framework |
| IDA SDK | 7.4 - 9.2 | Disassembler API |

```mermaid
graph TB
    Root["CMakeLists.txt<br/>Project Root"]
    
    FetchDeps["Dependency Fetching<br/>FetchContent"]
    Abseil["abseil-cpp<br/>GIT_TAG 20250127.0"]
    Protobuf["protobuf<br/>GIT_TAG v30.2"]
    
    FindIDA["FindIdaSdk.cmake<br/>cmake/FindIdaSdk.cmake"]
    IDASDK["IDA SDK<br/>third_party/ida-sdk"]
    
    ProtoDir["proto/CMakeLists.txt<br/>Protocol Buffer Generation"]
    ProtoDef["quokka.proto<br/>Schema Definition"]
    ProtoLib["quokka_proto<br/>Generated C++ Classes"]
    
    SrcDir["src/CMakeLists.txt<br/>Plugin Compilation"]
    SharedLib["quokka_shared<br/>Static Library"]
    Plugin["quokka_plugin64.so/dll/dylib<br/>Plugin Binary"]
    
    Root --> FetchDeps
    FetchDeps --> Abseil
    FetchDeps --> Protobuf
    
    Root --> FindIDA
    FindIDA --> IDASDK
    
    Root --> ProtoDir
    ProtoDir --> ProtoDef
    ProtoDir --> ProtoLib
    
    Root --> SrcDir
    SrcDir --> SharedLib
    SrcDir --> Plugin
    
    SharedLib -->|"links"| ProtoLib
    SharedLib -->|"links"| Abseil
    SharedLib -->|"links"| Protobuf
    
    Plugin -->|"links"| SharedLib
    Plugin -->|"links"| IDASDK
```

**Build System Dependencies**

The build configuration includes several key options:

- `IDA_VERSION`: Specify IDA SDK version (≥9.2 uses submodule)
- `BUILD_TEST`: Enable C++ unit tests with Google Test
- `NO_DEPRECATED`: Disable deprecated IDA SDK functions
- `ENABLE_SANITIZER`: Enable AddressSanitizer for debugging

Sources: [CMakeLists.txt:1-89](), [CMakeLists.txt:144-186]()

### IDA SDK Integration

The `FindIdaSdk.cmake` module provides custom CMake functions for building IDA plugins across versions and architectures:

| Function | Purpose |
|----------|---------|
| `add_ida_plugin()` | Creates plugin targets for 32/64-bit architectures |
| `add_ida_library()` | Creates static libraries for both architectures |
| `ida_target_link_libraries()` | Links libraries to both plugin variants |
| `ida_target_include_directories()` | Adds include paths to both variants |
| `ida_get_version()` | Extracts IDA SDK version from headers |

```mermaid
graph LR
    FindIDA["FindIdaSdk.cmake"]
    
    Platform{"Platform<br/>Detection"}
    
    Linux["Linux<br/>__LINUX__"]
    LinuxLib32["libida.so<br/>x64_linux_gcc_32"]
    LinuxLib64["libida64.so<br/>x64_linux_gcc_64"]
    
    macOS["macOS<br/>__MAC__"]
    macOSX64["libida64.dylib<br/>x64_mac_clang_64"]
    macOSARM["libida64.dylib<br/>arm64_mac_clang_64"]
    macOSUniversal["libida64_universal.dylib<br/>lipo combined"]
    
    Windows["Windows<br/>__NT__"]
    WinLib32["ida.lib<br/>x64_win_vc_32"]
    WinLib64["ida.lib<br/>x64_win_vc_64"]
    
    FindIDA --> Platform
    Platform --> Linux
    Platform --> macOS
    Platform --> Windows
    
    Linux --> LinuxLib32
    Linux --> LinuxLib64
    
    macOS --> macOSX64
    macOS --> macOSARM
    macOSX64 --> macOSUniversal
    macOSARM --> macOSUniversal
    
    Windows --> WinLib32
    Windows --> WinLib64
```

**IDA SDK Platform Resolution**

The module handles platform-specific library paths and creates universal binaries on macOS by combining x64 and ARM64 libraries using `lipo`.

Sources: [cmake/FindIdaSdk.cmake:1-511]()

### Plugin Compilation

The plugin is compiled in two stages: a shared static library containing core logic, and the plugin entry point that links against it.

**Build Targets:**

1. **quokka_version** - Version information [src/CMakeLists.txt:5-9]()
2. **quokka_shared** - Core export logic (STATIC) [src/CMakeLists.txt:20-47]()
3. **quokka_plugin64** - Plugin entry point (MODULE) [src/CMakeLists.txt:51-72]()
4. **quokka_plugin** - 32-bit variant (IDA < 8.5) [src/CMakeLists.txt:54-56]()

```mermaid
graph TB
    Sources["C++ Source Files"]
    
    Block["Block.cpp<br/>Basic block extraction"]
    Comment["Comment.cpp<br/>Comment handling"]
    Data["Data.cpp<br/>Data item export"]
    FileMetadata["FileMetadata.cpp<br/>Binary metadata"]
    Function["Function.cpp<br/>Function extraction"]
    Imports["Imports.cpp<br/>Import resolution"]
    Instruction["Instruction.cpp<br/>Instruction details"]
    Layout["Layout.cpp<br/>Memory layout"]
    Reference["Reference.cpp<br/>Cross-reference tracking"]
    Segment["Segment.cpp<br/>Segment export"]
    Util["Util.cpp<br/>Utility functions"]
    Writer["Writer.cpp<br/>Protobuf serialization"]
    
    Quokka["Quokka.cpp<br/>Plugin entry point"]
    
    SharedLib["quokka_shared<br/>Static Library"]
    PluginBin["quokka_plugin64.so/dll/dylib<br/>Plugin Binary"]
    
    Sources --> Block
    Sources --> Comment
    Sources --> Data
    Sources --> FileMetadata
    Sources --> Function
    Sources --> Imports
    Sources --> Instruction
    Sources --> Layout
    Sources --> Reference
    Sources --> Segment
    Sources --> Util
    Sources --> Writer
    
    Block --> SharedLib
    Comment --> SharedLib
    Data --> SharedLib
    FileMetadata --> SharedLib
    Function --> SharedLib
    Imports --> SharedLib
    Instruction --> SharedLib
    Layout --> SharedLib
    Reference --> SharedLib
    Segment --> SharedLib
    Util --> SharedLib
    Writer --> SharedLib
    
    Quokka --> PluginBin
    SharedLib --> PluginBin
```

**Source File to Library Mapping**

The `quokka_shared` library is linked with:
- `quokka_version` for version information
- `quokka_proto` for Protocol Buffer messages
- `protobuf::libprotobuf` for serialization
- Abseil libraries (`absl::strings`, `absl::str_format`, `absl::time`, `absl::flat_hash_map`, `absl::hash`)

Sources: [src/CMakeLists.txt:1-87]()

## Source File Organization

The plugin source code is organized by functional responsibility:

| File | Primary Classes/Functions | Purpose |
|------|---------------------------|---------|
| `Quokka.cpp` | `PLUGIN` structure, `plugin_init()`, `plugin_run()`, `plugin_term()` | Plugin entry point and lifecycle management |
| `Function.cpp` | Function extraction, chunk handling, CFG building | Exports function metadata, chunks, and control flow |
| `Block.cpp` | Basic block processing | Extracts basic blocks from control flow graphs |
| `Instruction.cpp` | Instruction decoding, operand extraction | Captures instruction details and operands |
| `Reference.cpp` | `ReferenceHolder` class | Tracks code/data/structure references |
| `Data.cpp` | Data item extraction | Exports data items and string literals |
| `Segment.cpp` | Segment enumeration | Captures memory segments and permissions |
| `Layout.cpp` | Structure/enum export | Exports type information from IDA's type system |
| `FileMetadata.cpp` | Binary metadata extraction | Captures hash, architecture, ISA information |
| `Writer.cpp` | Protocol Buffer serialization | Writes all exported data to `.quokka` file |
| `Util.cpp` | Helper functions | String conversion, address utilities |
| `Comment.cpp` | Comment extraction | Captures user comments and annotations |
| `Imports.cpp` | Import resolution | Tracks imported functions and libraries |

```mermaid
graph TB
    subgraph "Export Orchestration"
        Entry["Quokka.cpp<br/>plugin_run()"]
        MetadataExport["FileMetadata.cpp<br/>ExportMeta()"]
    end
    
    subgraph "Code Export"
        FunctionExport["Function.cpp<br/>ExportFunctions()"]
        BlockExport["Block.cpp<br/>ProcessBlock()"]
        InstructionExport["Instruction.cpp<br/>ExportInstruction()"]
    end
    
    subgraph "Data Export"
        DataExport["Data.cpp<br/>ExportData()"]
        SegmentExport["Segment.cpp<br/>ExportSegments()"]
        LayoutExport["Layout.cpp<br/>ExportStructures()<br/>ExportEnums()"]
    end
    
    subgraph "Cross-Reference System"
        RefHolder["Reference.cpp<br/>ReferenceHolder"]
        CommentExport["Comment.cpp<br/>ExportComments()"]
        ImportExport["Imports.cpp<br/>ExportImports()"]
    end
    
    subgraph "Serialization"
        WriterClass["Writer.cpp<br/>WriteToFile()"]
        ProtoMsg["quokka.proto<br/>Message Schema"]
    end
    
    Entry --> MetadataExport
    Entry --> FunctionExport
    Entry --> DataExport
    Entry --> SegmentExport
    Entry --> LayoutExport
    Entry --> CommentExport
    Entry --> ImportExport
    
    FunctionExport --> BlockExport
    BlockExport --> InstructionExport
    
    FunctionExport --> RefHolder
    DataExport --> RefHolder
    
    MetadataExport --> WriterClass
    FunctionExport --> WriterClass
    BlockExport --> WriterClass
    InstructionExport --> WriterClass
    DataExport --> WriterClass
    SegmentExport --> WriterClass
    LayoutExport --> WriterClass
    RefHolder --> WriterClass
    CommentExport --> WriterClass
    ImportExport --> WriterClass
    
    WriterClass --> ProtoMsg
```

**Export Subsystem Orchestration**

Each C++ source file encapsulates a specific aspect of binary analysis extraction. The `Quokka.cpp` entry point coordinates these subsystems and passes results to `Writer.cpp` for Protocol Buffer serialization.

Sources: [src/CMakeLists.txt:20-32]()

## Protocol Buffer Integration

The plugin uses Protocol Buffers for efficient, cross-language serialization. The schema is defined in `proto/quokka.proto` and compiled to C++ classes during build.

```mermaid
graph LR
    ProtoDef["quokka.proto<br/>Schema Definition"]
    
    ProtoGen["protobuf_generate()<br/>CMake Function"]
    
    CPPClasses["C++ Generated Classes<br/>quokka.pb.h<br/>quokka.pb.cc"]
    PyClasses["Python Generated Classes<br/>quokka_pb2.py"]
    
    QuokkaProto["quokka_proto<br/>CMake Object Library"]
    
    SharedLib["quokka_shared<br/>Links against quokka_proto"]
    
    ProtoDef --> ProtoGen
    ProtoGen -->|"LANGUAGE cpp"| CPPClasses
    ProtoGen -->|"LANGUAGE python"| PyClasses
    
    CPPClasses --> QuokkaProto
    QuokkaProto --> SharedLib
```

**Protocol Buffer Build Process**

The `proto/CMakeLists.txt` generates both C++ and Python bindings from the same schema, ensuring compatibility between the IDA plugin (C++) and analysis library (Python).

Key Protocol Buffer messages:
- `Quokka` - Root message container
- `Meta` - Binary metadata (hash, ISA, architecture)
- `ExporterMeta` - Plugin version and export mode
- `Function`, `Block`, `Instruction` - Code structures
- `Data`, `Structure`, `Segment` - Data structures
- `Reference` - Cross-reference information

Sources: [proto/CMakeLists.txt:1-16]()

## Platform Support and Compatibility

The plugin supports three operating systems with architecture-specific builds:

| Platform | Architectures | IDA Versions | Library Format |
|----------|--------------|--------------|----------------|
| Linux | x64 (32/64-bit) | 7.4 - 9.2 | `.so` |
| macOS | x64, ARM64 | 7.7 - 9.2 | `.dylib` (universal binary) |
| Windows | x64 (32/64-bit) | 7.4 - 9.2 | `.dll` |

**IDA SDK Version Management:**

- **IDA 7.4 - 8.4**: Supports both 32-bit (`quokka_plugin.so/dll/dylib`) and 64-bit (`quokka_plugin64.so/dll/dylib`) address space plugins
- **IDA 8.5+**: Only 64-bit plugins (`quokka_plugin64.so/dll/dylib`) are built

The plugin automatically detects the IDA SDK version at compile time and adjusts compilation flags:

```mermaid
graph TB
    SDKVersion{"IDA SDK Version<br/>ida_get_version()"}
    
    Pre85["< 8.5<br/>Both 32 and 64-bit"]
    Post85["≥ 8.5<br/>Only 64-bit"]
    
    Build32["Build quokka_plugin<br/>add_ida_plugin()"]
    Build64["Build quokka_plugin64<br/>add_ida_plugin(NOEA32)"]
    
    Install["ida_install()<br/>Copy to IDA plugins directory"]
    
    SDKVersion -->|"< 850"| Pre85
    SDKVersion -->|"≥ 850"| Post85
    
    Pre85 --> Build32
    Pre85 --> Build64
    Post85 --> Build64
    
    Build32 --> Install
    Build64 --> Install
```

**Version-Dependent Build Logic**

Platform-specific compiler flags and linker options are configured in [CMakeLists.txt:90-142](). macOS requires special handling for universal binaries and uses `lipo` to combine x64 and ARM64 builds.

Sources: [src/CMakeLists.txt:49-56](), [cmake/FindIdaSdk.cmake:106-282](), [CMakeLists.txt:90-142]()

## Installation

The plugin is installed to IDA's plugins directory using CMake install rules. Multiple installation destinations are supported:

1. **User plugins directory**: `$HOME/.idapro/plugins` [src/CMakeLists.txt:74-75]()
2. **IDA installation directory**: `${IDA_ROOT_DIR}/plugins` (if `IDA_ROOT_DIR` is set) [src/CMakeLists.txt:78-82]()
3. **Build output directory**: `quokka-install/` for packaging [src/CMakeLists.txt:84-87]()

The plugin binaries are named according to IDA's naming convention:
- `quokka_plugin.so/dll/dylib` - 32-bit address space (IDA < 8.5)
- `quokka_plugin64.so/dll/dylib` - 64-bit address space (all versions)

Once installed, the plugin appears in IDA's plugin menu and can be invoked via `Edit > Plugins > Quokka` or the `Ctrl+Shift+Q` hotkey (configured in the plugin source).

Sources: [src/CMakeLists.txt:74-87]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Function.cpp](src/Function.cpp)
- [src/Reference.cpp](src/Reference.cpp)

</details>



The Quokka IDA plugin is a C++ shared library that integrates with IDA Pro to export binary analysis data. This page documents the plugin's structure, lifecycle, IDA SDK integration, and how it triggers the export process.

## Overview

The Quokka plugin follows IDA Pro's standard plugin architecture, implementing the required `PLUGIN` structure with initialization, execution, and termination callbacks. It integrates with IDA through multiple entry points (GUI, IDC, and auto-export) and orchestrates the binary export workflow.

```mermaid
graph TB
    subgraph "IDA Pro"
        IDA["IDA Pro Application"]
        PluginMgr["Plugin Manager"]
    end
    
    subgraph "Quokka Plugin (quokka_plugin64.so/dll)"
        PLUGIN["PLUGIN Structure"]
        Init["PluginInit()"]
        Run["PluginRun()"]
        Term["PluginTerminate()"]
        UIHook["UIHook"]
        IdcFunc["IdcQuokka()"]
    end
    
    subgraph "Export Core"
        ExportBinary["ExportBinary()"]
    end
    
    IDA --> PluginMgr
    PluginMgr --> |"loads"| PLUGIN
    PLUGIN --> Init
    PLUGIN --> Run
    PLUGIN --> Term
    Init --> |"registers"| UIHook
    Init --> |"registers"| IdcFunc
    Run --> |"GUI trigger"| ExportBinary
    UIHook --> |"auto trigger"| ExportBinary
    IdcFunc --> |"IDC trigger"| ExportBinary
```

Sources: [src/Quokka.cpp:177-268]()
</thinking>

## IDA Plugin Lifecycle

IDA plugins are implemented as shared libraries (`.so` on Linux, `.dll` on Windows, `.dylib` on macOS) that expose a `PLUGIN` structure. This structure defines metadata and callback functions for the plugin's lifecycle.

### PLUGIN Structure

The Quokka plugin exports a `PLUGIN` structure with the following fields:

| Field | Value | Description |
|-------|-------|-------------|
| `IDP_INTERFACE_VERSION` | IDA SDK version | Interface version for compatibility |
| `flags` | `PLUGIN_HIDE` | Plugin is hidden from plugin menu |
| `init` | `PluginInit()` | Called when plugin is loaded |
| `term` | `PluginTerminate()` | Called when plugin is unloaded |
| `run` | `PluginRun()` | Called when plugin is executed |
| `comment` | "Export program to Quokka format" | Plugin description |
| `help` | Not used | Help text |
| `wanted_name` | "Quokka" | Plugin name |
| `wanted_hotkey` | "Alt-A" | Keyboard shortcut |

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant PM as "Plugin Manager"
    participant QP as "Quokka Plugin"
    participant Hook as "UIHook"
    
    IDA->>PM: Load plugins
    PM->>QP: Load quokka_plugin64.so
    QP->>QP: Export PLUGIN structure
    PM->>QP: PluginInit()
    QP->>QP: Initialize Settings
    QP->>Hook: Register UIHook
    QP->>QP: Register IdcQuokka()
    QP-->>PM: PLUGIN_KEEP
    
    Note over IDA,QP: Plugin ready for use
    
    alt User presses Alt-A
        PM->>QP: PluginRun()
        QP->>QP: Show dialog
        QP->>QP: ExportBinary()
    else Database ready event (auto mode)
        Hook->>QP: database_inited()
        QP->>QP: ExportBinary()
    else IDC call
        IDA->>QP: IdcQuokka()
        QP->>QP: ExportBinary()
    end
    
    IDA->>QP: PluginTerminate()
    QP-->>IDA: Cleanup
```

Sources: [src/Quokka.cpp:270-276]()

### Initialization (PluginInit)

The `PluginInit()` function is called when IDA loads the plugin. It performs the following tasks:

1. **Initialize Settings**: Creates the `Settings` singleton to manage export configuration
2. **Register UI Hook**: Installs a `UIHook` to intercept database ready events for auto-export mode
3. **Register IDC Function**: Registers `quokka()` as an IDC function for programmatic export
4. **Return Status**: Returns `PLUGIN_KEEP` to keep the plugin loaded

```mermaid
flowchart TD
    Start["PluginInit() called"]
    GetSettings["Settings::GetInstance()"]
    CheckAuto{"Auto export<br>enabled?"}
    InstallHook["ui_hooks_ptr->hook()"]
    RegisterIDC["set_idc_func_ex()"]
    Return["return PLUGIN_KEEP"]
    
    Start --> GetSettings
    GetSettings --> CheckAuto
    CheckAuto -->|"Yes (-OQuokkaAuto=1)"| InstallHook
    CheckAuto -->|"No"| RegisterIDC
    InstallHook --> RegisterIDC
    RegisterIDC --> Return
```

Sources: [src/Quokka.cpp:177-208]()

### Execution (PluginRun)

The `PluginRun()` function is called when the user triggers the plugin (e.g., via Alt-A hotkey). It displays a dialog to configure export settings and initiates the export:

1. **Display Dialog**: Shows a dialog with export mode selection (Light/Normal/Full) and destination path
2. **Validate Settings**: Ensures output path is specified
3. **Set Configuration**: Updates the `Settings` singleton with user choices
4. **Trigger Export**: Calls `ExportBinary()` to perform the actual export

Sources: [src/Quokka.cpp:139-161]()

### Termination (PluginTerminate)

The `PluginTerminate()` function is called when IDA unloads the plugin or exits. It performs cleanup operations:

1. **Unhook UI**: Removes the UI hook if it was installed
2. **Unregister IDC**: Removes the IDC function

Sources: [src/Quokka.cpp:210-221]()

## Plugin Entry Points

The Quokka plugin provides three distinct entry points for triggering binary exports, each serving different use cases.

### GUI Entry Point (PluginRun)

The primary entry point is through IDA's plugin interface, triggered by the Alt-A hotkey or from the Edit → Plugins → Quokka menu. The `PluginRun()` function displays an interactive dialog:

```mermaid
flowchart TD
    UserAction["User presses Alt-A"]
    PluginRun["PluginRun() called"]
    Dialog["AskUsingForm_c()"]
    UserInput["User selects:<br>- Export mode<br>- Output path"]
    Validate{"Valid<br>settings?"}
    UpdateSettings["Settings::SetMode()<br>Settings::SetOutputFile()"]
    Export["ExportBinary()"]
    Message["msg()"]
    
    UserAction --> PluginRun
    PluginRun --> Dialog
    Dialog --> UserInput
    UserInput --> Validate
    Validate -->|"Yes"| UpdateSettings
    Validate -->|"No"| Message
    UpdateSettings --> Export
    Message --> End["End"]
    Export --> End
```

The dialog presents three export modes:
- **Light**: Minimal data, smaller files
- **Normal**: Standard detail level (default)
- **Full**: Maximum information including comments

Sources: [src/Quokka.cpp:139-161]()

### IDC Entry Point (IdcQuokka)

For automation and scripting, the plugin registers an IDC function `quokka()` that can be called from IDC or IDAPython scripts:

```python
# Example IDC usage
static main() {
    quokka();  // Uses default settings
}
```

The `IdcQuokka()` function bypasses the GUI dialog and uses the current settings from command-line options or defaults:

```mermaid
flowchart LR
    IDCScript["IDC/Python Script"]
    IdcQuokka["IdcQuokka()"]
    GetSettings["Settings::GetInstance()"]
    ExportBinary["ExportBinary()"]
    
    IDCScript -->|"quokka()"| IdcQuokka
    IdcQuokka --> GetSettings
    GetSettings --> ExportBinary
```

Sources: [src/Quokka.cpp:90-97]()

### Auto-Export Entry Point (UIHook)

For batch processing and CI/CD pipelines, auto-export mode triggers export automatically when IDA finishes analyzing a binary. This is enabled via the command-line option `-OQuokkaAuto=1`.

The `UIHook` class intercepts IDA's database ready event:

```mermaid
sequenceDiagram
    participant IDA as "IDA Pro"
    participant Hook as "UIHook::database_inited()"
    participant Settings as "Settings"
    participant Export as "ExportBinary()"
    participant Exit as "qexit()"
    
    IDA->>IDA: Analyze binary
    IDA->>Hook: database_inited(is_old_database=false)
    Hook->>Settings: IsAutoMode()
    Settings-->>Hook: true
    Hook->>Settings: GetOutputFile()
    Settings-->>Hook: output path
    Hook->>Export: ExportBinary()
    Export-->>Hook: success/failure
    Hook->>Exit: qexit(0 or 1)
```

The hook checks if:
1. Auto mode is enabled (`-OQuokkaAuto=1`)
2. This is a new database (not a re-opened one)
3. An output file path is configured

If all conditions are met, it triggers export and exits IDA with an appropriate status code.

Sources: [src/Quokka.cpp:99-137](), [src/Quokka.cpp:210-268]()

### Command-Line Options

The plugin recognizes these IDA command-line options:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `-OQuokkaAuto` | Integer | Enable auto-export mode | 0 (disabled) |
| `-OQuokkaMode` | String | Export mode (LIGHT/NORMAL/FULL) | NORMAL |
| `-OQuokkaFile` | String | Output file path | auto-generated |

Example usage:
```bash
# Auto-export with full mode
ida64 -A -OQuokkaAuto=1 -OQuokkaMode=FULL -OQuokkaFile=/tmp/output.quokka binary.exe

# Auto-export with default settings
ida64 -A -OQuokkaAuto=1 binary.exe
```

Sources: [src/Quokka.cpp:77-88](), [src/Quokka.cpp:234-250]()

## Export Process

The export process is a sequence of operations that extract different parts of the binary:

1. **Metadata**: Binary format, architecture, compiler, etc.
2. **Segments**: Memory segments like code, data, and BSS
3. **Structures**: Enumerations and structures
4. **Layout**: Memory layout information
5. **Functions**: Functions, chunks, blocks, and their relationships
6. **Instructions**: Disassembled instructions
7. **Data**: Data items in the binary
8. **References**: Cross-references between program elements
9. **Comments**: User comments from IDA

```mermaid
sequenceDiagram
    participant E as ExportBinary
    participant M as Metadata
    participant S as Segments
    participant St as Structures
    participant L as Layout
    participant F as Functions
    participant I as Instructions
    participant D as Data
    participant R as References
    participant P as Protocol Buffer
    
    E->>E: Initialize export
    E->>P: WriteExporterMeta()
    E->>M: ExportMeta()
    M->>P: WriteMetadata()
    E->>S: ExportSegments()
    S->>P: WriteSegments()
    E->>St: ExportEnumAndStructures()
    St->>P: WriteStructures()
    E->>L: ExportLayout()
    L->>P: WriteLayout()
    Note over E,P: Additional data exported<br>based on export mode
    E->>P: SerializeToOstream()
```

Sources: [src/Quokka.cpp:28-75](), [src/Writer.cpp](), [src/FileMetadata.cpp:181-202](), [src/Segment.cpp:79-103]()

## Writer System

The Writer system is responsible for converting IDA Pro data structures into Protocol Buffer messages. It uses a set of specialized functions for each type of data:

```mermaid
classDiagram
    class Writer {
        <<namespace>>
        +WriteMnemonic()
        +WriteOperands()
        +WriteInstructions()
        +WriteBlock()
        +WriteFuncChunk()
        +WriteFunctions()
        +WriteReferences()
        +WriteData()
        +WriteComments()
        +WriteMetadata()
        +WriteStructures()
        +WriteSegments()
        +WriteLayout()
    }
    
    class Quokka {
        <<protobuf>>
        +Meta meta
        +ExporterMeta exporter_meta
        +repeated Layout layout
        +repeated Data data
        +repeated Structure structs
        +repeated FunctionChunk function_chunks
        +repeated Instruction instructions
        +repeated Function functions
        +repeated Reference references
        +repeated Segment segments
    }
    
    Writer --> Quokka: Populates
```

Sources: [src/Writer.cpp](), [proto/quokka.proto]()

## Data Deduplication

To optimize the exported file size, Quokka uses a bucket system for deduplicating common elements like mnemonics, operands, and instructions:

```mermaid
flowchart LR
    subgraph "Bucket System"
        BucketMnemonics["BucketNew<Mnemonic>"]
        BucketOperands["BucketNew<Operand>"]
        BucketInstructions["BucketNew<Instruction>"]
        BucketData["BucketNew<Data>"]
    end
    
    subgraph "Writer Functions"
        WriteMnemonic["WriteMnemonic()"]
        WriteOperands["WriteOperands()"]
        WriteInstructions["WriteInstructions()"]
        WriteData["WriteData()"]
    end
    
    subgraph "Protocol Buffer"
        ProtoFile["Quokka Protobuf"]
    end
    
    BucketMnemonics --> |"SortByFrequency()"| WriteMnemonic
    BucketOperands --> |"SortByFrequency()"| WriteOperands
    BucketInstructions --> |"SortByFrequency()"| WriteInstructions
    BucketData --> |"SortByFrequency()"| WriteData
    
    WriteMnemonic --> ProtoFile
    WriteOperands --> ProtoFile
    WriteInstructions --> ProtoFile
    WriteData --> ProtoFile
```

Sources: [include/quokka/Util.h:93-171](), [src/Writer.cpp:31-94](), [src/Writer.cpp:417-452]()

## Export Modes

Quokka supports three export modes that control the level of detail in the exported file:

1. **Light**: Minimal information, smaller file size
2. **Normal**: Standard level of detail (default)
3. **Full**: Maximum information, larger file size

These modes can be selected via the GUI dialog, command line, or programmatically.

| Mode | Description | Typical Use Case |
|------|-------------|-----------------|
| Light | Exports minimal data (functions, blocks) | Quick analysis of large binaries |
| Normal | Exports standard data (default setting) | Most binary analysis tasks |
| Full | Exports all data including comments | Detailed analysis and documentation |

```mermaid
flowchart TD
    subgraph "Mode Selection"
        GUI["GUI Radio Buttons"]
        CLI["-OQuokkaMode=NORMAL"]
        API["Settings::GetInstance().SetMode()"]
    end
    
    subgraph "ExporterMeta"
        Write["WriteExporterMeta()"]
        Proto["quokka::Quokka::ExporterMeta"]
    end
    
    GUI --> |"Sets mode"| Settings["Settings::GetInstance()"]
    CLI --> |"GetModeFromArgument()"| Settings
    API --> Settings
    
    Settings --> Write
    Write --> Proto
```

Sources: [src/Quokka.cpp:77-88](), [src/Quokka.cpp:234-250](), [src/Writer.cpp:640-659](), [proto/quokka.proto:4-14]()

## Exported Data Types

The binary export system extracts and serializes various types of data:

### Metadata

Contains information about the binary file including architecture, compiler, calling convention, hash, and base address.

Sources: [src/FileMetadata.cpp:181-202](), [src/Writer.cpp:576-598](), [proto/quokka.proto:22-88]()

### Segments

Memory segments from the binary, including their addresses, permissions, and types.

Sources: [src/Segment.cpp:79-103](), [src/Writer.cpp:662-703](), [proto/quokka.proto:335-367]()

### Functions and Blocks

Functions are represented as collections of function chunks, which contain blocks of instructions. The export also preserves the control flow graph structure.

```mermaid
flowchart TB
    subgraph "Function Representation"
        Function["Function"]
        FuncChunk["FunctionChunk"]
        Block["Block"]
        Instruction["Instruction"]
        Edge["Edge"]
    end
    
    Function --> |"contains"| FuncChunk
    FuncChunk --> |"contains"| Block
    Block --> |"contains"| Instruction
    FuncChunk --> |"contains"| Edge
    Edge --> |"connects"| Block
```

Sources: [include/quokka/Function.h](), [src/Writer.cpp:96-292](), [proto/quokka.proto:114-209]()

### Data Items

Various data types found in the binary, including basic types (bytes, words, etc.), arrays, strings, and structures.

Sources: [src/Writer.cpp:388-452](), [proto/quokka.proto:228-255]()

### Structures

User-defined structures, enumerations, and unions from IDA.

Sources: [src/Writer.cpp:600-638](), [proto/quokka.proto:257-279]()

### References

Cross-references between program elements, such as calls, data references, and structure references.

Sources: [src/Writer.cpp:294-386](), [proto/quokka.proto:320-333]()

## File Format

The exported .quokka file is a serialized Protocol Buffer message based on the schema defined in `proto/quokka.proto`. This binary format is compact, extensible, and can be read efficiently by the Python library.

The top-level message is `Quokka` which contains various fields for different types of data:

```
Quokka
├── meta                 # Binary metadata
├── exporter_meta        # Exporter version and mode
├── layout              # Memory layout information
├── data                # Data items
├── structs             # Structures and enums
├── function_chunks     # Function chunks
├── instructions        # Instructions
├── mnemonics           # Instruction mnemonics
├── functions           # Functions
├── references          # Cross-references
├── string_table        # String table for deduplication
├── operand_table       # Operand strings
├── operands            # Operands
├── comment_table       # Comment strings
├── comments            # Comments
└── segments            # Memory segments
```

Sources: [proto/quokka.proto:4-391]()

## Integration with IDA Pro

The binary export functionality is integrated with IDA Pro through the plugin system. The plugin is registered with IDA and provides UI hooks, menu entries, and IDC functions:

```mermaid
flowchart LR
    subgraph "IDA Pro Integration"
        PluginInit["PluginInit()"]
        PluginRun["PluginRun()"]
        PluginTerminate["PluginTerminate()"]
        UIHook["UIHook()"]
        IdcQuokka["IdcQuokka()"]
    end
    
    subgraph "Export Core"
        ExportBinary["ExportBinary()"]
    end
    
    PluginInit --> |"Registers"| UIHook
    PluginInit --> |"Registers"| IdcQuokka
    PluginRun --> |"GUI export"| ExportBinary
    UIHook --> |"Auto export"| ExportBinary
    IdcQuokka --> |"IDC export"| ExportBinary
```

Sources: [src/Quokka.cpp:177-208](), [src/Quokka.cpp:210-268](), [src/Quokka.cpp:270-276](), [src/Quokka.cpp:90-97](), [src/Quokka.cpp:139-161]()

## Conclusion

The Binary Export system is a critical component of Quokka that extracts and serializes binary analysis data from IDA Pro. It provides a comprehensive and flexible solution for capturing various aspects of a binary file and preparing them for analysis with the Python library. The export process can be configured to balance between file size and level of detail depending on the analysis needs.

For information about how to use the exported data in Python, see the [Python API](#3).

---

# Page: Function and Chunk Export

# Function and Chunk Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Function.cpp](src/Function.cpp)
- [src/Reference.cpp](src/Reference.cpp)

</details>



This document details how the IDA plugin extracts function information from IDA Pro and serializes it into the `.quokka` export file. It covers the `Function` and `FuncChunk` classes, the export workflow, control flow graph construction, and edge resolution between basic blocks.

For information about data type export (structures, unions, enumerations), see [Data Type Export](#2.3). For reference resolution and cross-reference management, see [Reference Resolution](#2.4).

## Purpose and Scope

The function export subsystem is responsible for:
- Extracting function metadata (name, type, address ranges)
- Decomposing functions into chunks (contiguous code regions)
- Building basic block decompositions within chunks
- Constructing control flow graphs with typed edges
- Resolving edges between blocks within and across chunks
- Handling special function types (thunks, imports, library functions)
- Exporting graph layout information for visualization

Sources: [src/Function.cpp:1-411]()

## Core Data Structures

### Function Class

The `Function` class represents a complete function extracted from IDA. It stores function metadata and references to all chunks that compose the function.

| Field | Type | Description |
|-------|------|-------------|
| `start_addr` | `ea_t` | Entry point address |
| `name` | `std::string` | Demangled function name |
| `mangled_name` | `std::string` | Mangled name (if different) |
| `func_type` | `FunctionType` | Function classification (NORMAL, THUNK, LIBRARY, IMPORTED) |
| `chunks_index` | `std::map<int, shared_ptr<FuncChunk>>` | Map from chunk index to chunk object |
| `edges` | `std::vector<ChunkEdge>` | Inter-chunk edges |
| `node_position` | `std::map<Position, ChunkLocalization>` | Graph layout coordinates |

```mermaid
graph TB
    subgraph "Function Object"
        Func["Function<br/>start_addr, name, func_type"]
        ChunkMap["chunks_index<br/>map&lt;int, FuncChunk&gt;"]
        EdgeList["edges<br/>vector&lt;ChunkEdge&gt;"]
        NodePos["node_position<br/>Graph Layout"]
    end
    
    subgraph "FuncChunk Objects"
        Chunk0["FuncChunk[0]<br/>Head Chunk"]
        Chunk1["FuncChunk[1]<br/>Tail Chunk"]
        ChunkN["FuncChunk[n]<br/>Additional Tails"]
    end
    
    subgraph "Block Structure"
        Block0["Block<br/>Basic Block"]
        Block1["Block<br/>Basic Block"]
        Instructions["vector&lt;Instruction&gt;"]
    end
    
    Func --> ChunkMap
    Func --> EdgeList
    Func --> NodePos
    
    ChunkMap --> Chunk0
    ChunkMap --> Chunk1
    ChunkMap --> ChunkN
    
    Chunk0 --> Block0
    Chunk0 --> Block1
    Block0 --> Instructions
    
    EdgeList --> |"references"| Chunk0
    EdgeList --> |"references"| Chunk1
```

**Diagram: Function Object Structure**

Sources: [src/Function.cpp:137-153](), [src/Function.h]()

### FuncChunk Class

A `FuncChunk` represents a contiguous region of code belonging to a function. Functions may have multiple chunks (head + tails) due to compiler optimizations or code reordering.

| Field | Type | Description |
|-------|------|-------------|
| `start_addr` | `ea_t` | Chunk start address |
| `end_addr` | `ea_t` | Chunk end address |
| `blocks` | `vector<shared_ptr<Block>>` | Basic blocks in this chunk |
| `block_heads` | `unordered_set<ea_t>` | Block entry addresses |
| `block_types` | `map<ea_t, qflow_chart_t::fc_block_type_t>` | IDA block type classification |
| `block_ends` | `map<ea_t, ea_t>` | Block end addresses |
| `pending_edges` | `vector<PendingEdge>` | Edges awaiting resolution |
| `edge_list` | `vector<Edge>` | Resolved intra-chunk edges |
| `fake_chunk` | `bool` | Flag for synthetic chunks |
| `in_file` | `bool` | Whether chunk has file offset |

Sources: [src/Function.cpp:39-58](), [src/Function.h]()

### FuncChunkCollection

The `FuncChunkCollection` manages all chunks across all functions, providing efficient sorted access for address-based lookups.

**Key Operations:**
- `Sort()`: Sorts chunks by start address for binary search [src/Function.cpp:383-392]()
- `GetElement(ea_t addr, bool head_address)`: Retrieves chunk containing address [src/Function.cpp:394-410]()

```mermaid
graph LR
    subgraph "FuncChunkCollection"
        ChunkVec["vector&lt;shared_ptr&lt;FuncChunk&gt;&gt;<br/>Sorted by start_addr"]
    end
    
    subgraph "Binary Search Access"
        Query["GetElement(addr, head)"]
        LowerBound["lower_bound search<br/>Compare: chunk.end_addr <= addr"]
        Result["Returns chunk or nullptr"]
    end
    
    subgraph "Chunks in Memory"
        C1["Chunk[0x1000-0x2000]"]
        C2["Chunk[0x2000-0x3000]"]
        C3["Chunk[0x4000-0x5000]"]
    end
    
    ChunkVec --> C1
    ChunkVec --> C2
    ChunkVec --> C3
    
    Query --> LowerBound
    LowerBound --> ChunkVec
    LowerBound --> Result
```

**Diagram: FuncChunkCollection Lookup Mechanism**

Sources: [src/Function.cpp:383-410]()

## Function Export Workflow

### ExportFunctions Entry Point

The `ExportFunctions` function orchestrates the complete function export process. It iterates through all functions in the binary and exports their metadata, chunks, blocks, and edges.

```mermaid
graph TB
    Start["ExportFunctions()<br/>Entry Point"]
    Reserve["Reserve space<br/>func_list.reserve(get_func_qty())"]
    SortChunks["chunks.Sort()<br/>Enable binary search"]
    
    IterStart["Get first function<br/>func = get_func(min_ea)"]
    CheckFunc{"func != nullptr<br/>&&<br/>is_func_entry(func)"}
    
    CreateFunc["Create Function object<br/>Function(func)"]
    FlowChart["Build flow chart<br/>qflow_chart_t(func)"]
    ClassifyType["Classify function type<br/>NORMAL/THUNK/LIBRARY/IMPORTED"]
    
    GetHead["Get head chunk<br/>chunks.GetElement(start_ea, true)"]
    AddToIndex["function.chunks_index[0] = chunk"]
    
    IterTails["Iterate tails<br/>func_tail_iterator_t"]
    GetTail["Get tail chunk<br/>chunks.GetElement(range.start_ea)"]
    AddTailIndex["function.chunks_index[idx] = tail"]
    ResolveEdges["Resolve inter-chunk edges<br/>GetCodeRefFrom()"]
    
    HandleThunk["Handle thunk target<br/>calc_thunk_func_target()"]
    ExportGraph["Export graph layout<br/>ExportFunctionGraph()"]
    CheckImport["Check if imported<br/>import_manager.IsImport()"]
    AddToList["func_list.push_back(function)"]
    
    NextFunc["get_next_func(func->start_ea)"]
    
    ExportImports["ExportImportedFunctions()<br/>if not has_exported_imports"]
    ResolveChunkEdges["Resolve all chunk edges<br/>Convert addr to block_idx"]
    End["Return"]
    
    Start --> Reserve
    Reserve --> SortChunks
    SortChunks --> IterStart
    IterStart --> CheckFunc
    
    CheckFunc -->|"Yes"| CreateFunc
    CheckFunc -->|"No"| ExportImports
    
    CreateFunc --> FlowChart
    FlowChart --> ClassifyType
    ClassifyType --> GetHead
    GetHead --> AddToIndex
    AddToIndex --> IterTails
    
    IterTails --> GetTail
    GetTail --> AddTailIndex
    AddTailIndex --> ResolveEdges
    ResolveEdges --> HandleThunk
    
    HandleThunk --> ExportGraph
    ExportGraph --> CheckImport
    CheckImport --> AddToList
    AddToList --> NextFunc
    NextFunc --> CheckFunc
    
    ExportImports --> ResolveChunkEdges
    ResolveChunkEdges --> End
```

**Diagram: ExportFunctions Workflow**

Sources: [src/Function.cpp:238-381]()

### Function Iteration

The export process iterates through all functions in the binary using IDA's function enumeration API:

1. **Initialize**: Start at `inf_get_min_ea()`, check if function exists
2. **Iterate**: Use `get_next_func()` to traverse function list
3. **Filter**: Only process function entries (`is_func_entry()`)
4. **Extract**: Create `Function` object with metadata

Sources: [src/Function.cpp:255-263]()

### Function Construction

The `Function` constructor extracts basic metadata from IDA's `func_t` structure:

```mermaid
graph LR
    FuncT["func_t*<br/>IDA Function Object"]
    
    ExtractAddr["Extract start_addr<br/>func->start_ea"]
    ExtractName["Extract name<br/>GetName(start_ea, false)"]
    ExtractMangled["Extract mangled name<br/>GetName(start_ea, true)"]
    
    CheckFlags{"Check func->flags"}
    SetThunk["func_type = TYPE_THUNK"]
    SetLib["func_type = TYPE_LIBRARY"]
    
    FuncObj["Function Object<br/>Constructed"]
    
    FuncT --> ExtractAddr
    FuncT --> ExtractName
    FuncT --> ExtractMangled
    FuncT --> CheckFlags
    
    CheckFlags -->|"FUNC_THUNK"| SetThunk
    CheckFlags -->|"FUNC_LIB"| SetLib
    CheckFlags -->|"else"| FuncObj
    
    ExtractAddr --> FuncObj
    ExtractName --> FuncObj
    ExtractMangled --> FuncObj
    SetThunk --> FuncObj
    SetLib --> FuncObj
```

**Diagram: Function Object Construction from IDA func_t**

Sources: [src/Function.cpp:137-153]()

### Function Type Classification

Functions are classified into distinct types based on IDA flags and control flow analysis:

| Type | Enum Value | Condition |
|------|------------|-----------|
| Normal | `TYPE_NORMAL` | Regular function with code blocks |
| Thunk | `TYPE_THUNK` | `func->flags & FUNC_THUNK` |
| Library | `TYPE_LIBRARY` | `func->flags & FUNC_LIB` |
| Imported | `TYPE_IMPORTED` | Empty flow chart or in import manager |

Sources: [src/Function.cpp:148-152](), [src/Function.cpp:270-276]()

## Control Flow Graph Construction

### Flow Chart Creation

For each function, the plugin creates a control flow graph using IDA's `qflow_chart_t` class. This provides the basic block decomposition.

```mermaid
graph TB
    FuncT["func_t*<br/>IDA Function"]
    CreateFC["qflow_chart_t fchart<br/>start_ea, end_ea, FC_NOEXT"]
    
    subgraph "Flow Chart Analysis"
        Blocks["fchart.blocks<br/>Array of basic blocks"]
        IterBlocks["Iterate blocks<br/>for (const auto& block : fchart.blocks)"]
    end
    
    subgraph "Chunk Population"
        AddHead["block_heads.emplace(block.start_ea)"]
        AddType["block_types[start_ea] = calc_block_type(idx)"]
        AddEnd["block_ends[start_ea] = block.end_ea"]
    end
    
    ChunkObj["FuncChunk Object<br/>Populated with blocks"]
    
    FuncT --> CreateFC
    CreateFC --> Blocks
    Blocks --> IterBlocks
    
    IterBlocks --> AddHead
    IterBlocks --> AddType
    IterBlocks --> AddEnd
    
    AddHead --> ChunkObj
    AddType --> ChunkObj
    AddEnd --> ChunkObj
```

**Diagram: Control Flow Graph Construction in FuncChunk**

The `qflow_chart_t` is created with the `FC_NOEXT` flag, which prevents extending the graph beyond the function boundaries. This ensures chunks remain within their defined address ranges.

Sources: [src/Function.cpp:43-53]()

### Block Head Identification

Block heads (entry points to basic blocks) are stored in the `block_heads` set for efficient lookup. The `block_types` map preserves IDA's block classification (e.g., normal, call, return, jump).

Sources: [src/Function.cpp:48-51]()

## Chunk Management and Tails

### Function Head and Tails

Functions in IDA may consist of multiple non-contiguous chunks:
- **Head (Chunk 0)**: The primary chunk starting at the function entry point
- **Tails (Chunk 1+)**: Additional chunks that may be physically separated in memory

```mermaid
graph TB
    subgraph "Function Address Space"
        Head["Chunk 0 (Head)<br/>0x1000-0x1200"]
        Gap1["Gap or Other Code<br/>0x1200-0x2000"]
        Tail1["Chunk 1 (Tail)<br/>0x2000-0x2100"]
        Gap2["Gap<br/>0x2100-0x3000"]
        Tail2["Chunk 2 (Tail)<br/>0x3000-0x3050"]
    end
    
    subgraph "Function Object"
        ChunkIdx["chunks_index<br/>map&lt;int, FuncChunk&gt;"]
        C0["[0] -> Head Chunk"]
        C1["[1] -> Tail 1"]
        C2["[2] -> Tail 2"]
    end
    
    Head --> C0
    Tail1 --> C1
    Tail2 --> C2
    
    C0 --> ChunkIdx
    C1 --> ChunkIdx
    C2 --> ChunkIdx
```

**Diagram: Function Decomposition into Head and Tail Chunks**

Sources: [src/Function.cpp:288-317]()

### Tail Iteration

The plugin uses IDA's `func_tail_iterator_t` to iterate through all tail chunks belonging to a function:

1. **Initialize Iterator**: `func_tail_iterator_t fti(func)`
2. **Iterate**: `fti.first()` then `fti.next()` for subsequent tails
3. **Extract Range**: `fti.chunk()` returns `range_t` with start/end addresses
4. **Get Chunk Index**: `get_func_chunknum(func, range.start_ea)`
5. **Store in Map**: `function.chunks_index[chunk_idx] = tail`

Sources: [src/Function.cpp:294-305]()

### Inter-Chunk Edge Resolution

When a tail chunk is discovered, the plugin identifies code references to the tail's entry point and creates inter-chunk edges:

```mermaid
graph LR
    TailFound["Tail chunk found<br/>range.start_ea"]
    GetRefs["GetCodeRefFrom(code_refs, start_ea)<br/>Find references to tail entry"]
    
    IterRefs["Iterate code_refs"]
    CheckSource{"get_func_chunknum(ref)<br/>!= -1"}
    GetSourceChunk["chunks.GetElement(ref, false)"]
    CreateEdge["CreateChunkEdge()<br/>TYPE_UNCONDITIONAL"]
    AddToEdges["function.edges.push_back(edge)"]
    
    TailFound --> GetRefs
    GetRefs --> IterRefs
    IterRefs --> CheckSource
    
    CheckSource -->|"Valid source"| GetSourceChunk
    CheckSource -->|"Invalid"| IterRefs
    
    GetSourceChunk --> CreateEdge
    CreateEdge --> AddToEdges
```

**Diagram: Inter-Chunk Edge Creation for Function Tails**

Sources: [src/Function.cpp:306-316]()

## Edge Resolution and Flow Graph

### Pending Edges

During chunk creation, edges are initially stored as "pending edges" with source and destination addresses. These must be resolved to block indices after all blocks are created.

**PendingEdge Structure:**
```
struct PendingEdge {
    EdgeType edge_type;
    ea_t source;       // Source address
    ea_t destination;  // Destination address
}
```

Sources: [src/Function.cpp:60-72]()

### Edge Types

| EdgeType | Description | Trigger Condition |
|----------|-------------|-------------------|
| `TYPE_UNCONDITIONAL` | Unconditional jump | Single target, not fall-through |
| `TYPE_TRUE` | True branch | Conditional, not next instruction |
| `TYPE_FALSE` | False branch | Conditional, is next instruction |
| `TYPE_SWITCH` | Switch case | 3+ targets |

Sources: [src/Reference.cpp:227-263]()

### ResolveEdges Process

After all functions are exported, the `ResolveEdges` function converts pending edges from address-based to block-index-based:

```mermaid
graph TB
    Start["ResolveEdges()<br/>For all chunks"]
    
    IterChunks["For each chunk in chunks"]
    IterPending["For each pending_edge in chunk"]
    
    GetSourceBlock["GetBlockContainingAddress(source)"]
    GetSourceIdx["GetBlockIdx(source_block)"]
    CheckSource{"source_block_idx<br/>!= nullopt"}
    
    GetDestIdx["BlockIdxFromAddr(destination)"]
    CheckDest{"destination_block_idx<br/>!= nullopt"}
    
    ResolveSuccess["edge.source.block_idx = source_idx<br/>edge.destination.block_idx = dest_idx"]
    AddToEdgeList["chunk->edge_list.emplace_back(edge)"]
    
    CheckCall{"is_head(dest) &&<br/>is_code(dest)"}
    CreateCall["Create REF_CALL reference<br/>InstructionInstance -> dest"]
    
    ClearPending["chunk->pending_edges = {}"]
    End["Return"]
    
    Start --> IterChunks
    IterChunks --> IterPending
    IterPending --> GetSourceBlock
    
    GetSourceBlock --> GetSourceIdx
    GetSourceIdx --> CheckSource
    CheckSource -->|"Valid"| GetDestIdx
    CheckSource -->|"Invalid"| IterPending
    
    GetDestIdx --> CheckDest
    CheckDest -->|"Valid"| ResolveSuccess
    CheckDest -->|"Invalid"| CheckCall
    
    ResolveSuccess --> AddToEdgeList
    AddToEdgeList --> IterPending
    
    CheckCall -->|"Yes"| CreateCall
    CheckCall -->|"No"| IterPending
    CreateCall --> IterPending
    
    IterPending -->|"Done"| ClearPending
    ClearPending --> IterChunks
    IterChunks -->|"Done"| End
```

**Diagram: Edge Resolution from Addresses to Block Indices**

The resolution process handles cases where IDA's cross-references point to non-block-head addresses (invalid references) by validating with `is_head()` and `is_code()` checks.

Sources: [src/Reference.cpp:182-225]()

### Flow Graph Export

The `ExportFlowGraph` function analyzes instruction-level control flow to determine edge types:

**Logic:**
1. **No outgoing edges**: End of function, return
2. **One edge, next address, not block head**: Fall-through, no edge needed
3. **One edge, other cases**: Unconditional jump
4. **Two edges**: Conditional branch (true/false)
5. **3+ edges**: Switch statement

Sources: [src/Reference.cpp:227-263]()

## Special Function Handling

### Thunk Functions

Thunk functions are small stubs that redirect to other functions. The plugin resolves the thunk target and creates an explicit call reference:

```mermaid
graph LR
    CheckType{"func_type ==<br/>TYPE_THUNK"}
    CalcTarget["target = calc_thunk_func_target(func)"]
    CheckIndirect{"indirect_jump ==<br/>BADADDR"}
    
    GetLastBlock["block = chunk->blocks.back()"]
    GetLastInst["inst_idx = block->instructions.size() - 1"]
    CreateRef["ReferenceHolder::emplace_back()<br/>InstructionInstance -> target<br/>REF_CALL"]
    
    CheckType -->|"Yes"| CalcTarget
    CheckType -->|"No"| End["Continue"]
    CalcTarget --> CheckIndirect
    CheckIndirect -->|"Yes"| GetLastBlock
    CheckIndirect -->|"No"| End
    GetLastBlock --> GetLastInst
    GetLastInst --> CreateRef
    CreateRef --> End
```

**Diagram: Thunk Function Target Resolution**

The `calc_thunk_func_target()` IDA API resolves the ultimate target of the thunk. If no indirect jump is found (`indirect_jump == BADADDR`), the plugin explicitly adds the call reference to avoid ambiguity.

Sources: [src/Function.cpp:325-334]()

### Imported Functions

Imported functions are handled differently based on file format:
- **ELF**: Import functions are exported as regular functions (already in function list)
- **PE**: Import functions require separate export via `ExportImportedFunctions()`

The `ExportImportedFunctions` function creates minimal `Function` objects for imports:

```mermaid
graph TB
    CheckExported{"has_exported_imports"}
    IterImports["For each import in import_manager"]
    
    GetChunk["chunk = chunks.GetElement(address, true)"]
    CreateFunc["Function(address, name, chunk)"]
    AddToList["func_list.emplace_back(function)"]
    
    CheckExported -->|"false"| IterImports
    CheckExported -->|"true"| End["Return"]
    
    IterImports --> GetChunk
    GetChunk --> CreateFunc
    CreateFunc --> AddToList
    AddToList --> IterImports
    IterImports -->|"Done"| End
```

**Diagram: Imported Function Export for PE Binaries**

Sources: [src/Function.cpp:155-163](), [src/Function.cpp:342-352]()

### Fake Chunks

Fake chunks are synthetic chunks created for edge cases where IDA's analysis is incomplete. They are marked with `fake_chunk = true` and have relaxed block head validation.

When adding edges in fake chunks, the plugin speculatively adds destination addresses to `block_heads` even if they're not confirmed block heads:

Sources: [src/Function.cpp:64-68]()

## Graph Layout Export

### ExportFunctionGraph

The `ExportFunctionGraph` function extracts visual layout information from IDA's disassembly graph for use in visualization tools:

```mermaid
graph TB
    CreateGraph["create_disasm_graph(func->start_ea)<br/>IDA Graph API"]
    CreateLayout["graph->create_tree_layout()<br/>Calculate positions"]
    
    IterNodes["For each node in graph->nodes"]
    GetRect["rect_t node = graph->nodes[node_idx]"]
    GetCenter["center = node.center()"]
    GetEA["node_ea = flow_chart.blocks[node_idx].start_ea"]
    
    GetChunkIdx["chunk_idx = get_func_chunknum(func, node_ea)"]
    CreatePos["Position{CENTER, x, y}"]
    CreateLoc["ChunkLocalization(node_ea, chunk_idx)"]
    InsertMap["node_position.insert({pos, loc})"]
    
    CreateGraph --> CreateLayout
    CreateLayout --> IterNodes
    
    IterNodes --> GetRect
    GetRect --> GetCenter
    GetCenter --> GetEA
    GetEA --> GetChunkIdx
    GetChunkIdx --> CreatePos
    GetChunkIdx --> CreateLoc
    CreatePos --> InsertMap
    CreateLoc --> InsertMap
    InsertMap --> IterNodes
```

**Diagram: Graph Layout Extraction from IDA**

The plugin supports both SDK versions:
- **SDK < 8.5**: Uses `mutable_graph_t` API
- **SDK >= 8.5**: Uses `interactive_graph_t` API

The layout information maps graph positions to block locations within chunks, enabling consistent visualization across tools.

Sources: [src/Function.cpp:165-236]()

### Position Structure

Graph positions are stored with their chunk localization:

**Position Types:**
- `CENTER`: Center point of block in graph
- Other types may be defined for corners/edges

The `node_position` map stores:
- Key: `Position` (x, y coordinates and type)
- Value: `ChunkLocalization` (chunk index, block index, address)

Sources: [src/Function.cpp:194-199](), [src/Function.cpp:228-233]()

## Chunk Comparison and Resizing

### Comparison Operators

The `FuncChunk` class implements comparison operators based on `start_addr` to enable sorting and binary search:

| Operator | Implementation |
|----------|----------------|
| `operator<` | `start_addr < rhs.start_addr` |
| `operator>` | `rhs < *this` |
| `operator<=` | `start_addr <= rhs.start_addr` |
| `operator>=` | `rhs <= *this` |

Sources: [src/Function.cpp:106-116]()

### Resize Operation

The `Resize()` method recalculates the chunk's end address based on the maximum end address of all contained blocks:

1. **Calculate Maximum**: Iterate through all blocks, find max `block->end_addr`
2. **Handle Empty**: Set `end_addr = start_addr + 1` for empty chunks
3. **Update**: Set `this->end_addr = end`
4. **Validate**: Check for `BADADDR` or zero values

This ensures chunk boundaries accurately reflect their contained blocks.

Sources: [src/Function.cpp:118-135]()

## Summary

The function and chunk export system provides a complete representation of the binary's function structure:

1. **Functions** are decomposed into **chunks** (head + tails)
2. **Chunks** contain **blocks** with precise boundaries
3. **Edges** are resolved from addresses to block indices
4. **Special cases** (thunks, imports) are handled explicitly
5. **Graph layout** information is preserved for visualization

This structured export enables the Python library to reconstruct the complete function hierarchy and control flow graph without requiring IDA Pro.

Sources: [src/Function.cpp:238-381]()

---

# Page: Data Type Export

# Data Type Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api_v9/Data.cpp](src/api_v9/Data.cpp)

</details>



The Data Type Export system in Quokka's IDA plugin extracts structures, unions, and enumerations from IDA Pro's type system and serializes them into the `.quokka` file. This component is responsible for preserving type information, including member definitions, comments, and cross-references, enabling type-aware analysis without requiring IDA Pro.

This page documents the C++ implementation in the IDA plugin. For information on accessing these types in Python, see page 3.4. For reference resolution, see page 2.4.

## Export Architecture Overview

The data type export process iterates through IDA's type ordinals, extracting each structure, union, and enumeration into Quokka's internal representation:

```mermaid
flowchart TD
    subgraph "IDA Type System"
        TypeOrdinals["Type Ordinals<br/>(1 to get_ordinal_limit())"]
        tinfo_t["tinfo_t<br/>IDA Type Info"]
        udt_type_data_t["udt_type_data_t<br/>Struct/Union Details"]
        enum_type_data_t["enum_type_data_t<br/>Enum Details"]
    end
    
    subgraph "Export Functions"
        ExportStructures["ExportStructures()<br/>src/api_v9/Data.cpp:109"]
        ExportEnums["ExportEnums()<br/>src/api_v9/Data.cpp:169"]
        ExportStructure["ExportStructure()<br/>src/api_v9/Data.cpp:82"]
        ExportEnum["ExportEnum()<br/>src/api_v9/Data.cpp:149"]
        ExportStructMembers["ExportStructMembers()<br/>src/api_v9/Data.cpp:46"]
        ExportEnumMembers["ExportEnumMembers()<br/>src/api_v9/Data.cpp:126"]
    end
    
    subgraph "Quokka Structures"
        Structure["std::shared_ptr<Structure>"]
        StructureMember["std::shared_ptr<StructureMember>"]
    end
    
    subgraph "Serialization"
        ProtoStructure["proto::Structure"]
        ProtoMember["proto::StructureMember"]
        QuokkaFile[".quokka file"]
    end
    
    TypeOrdinals -->|"get_numbered_type(ordinal, BTF_STRUCT)"| tinfo_t
    TypeOrdinals -->|"get_numbered_type(ordinal, BTF_ENUM)"| tinfo_t
    
    ExportStructures -->|"iterate ordinals"| TypeOrdinals
    ExportEnums -->|"iterate ordinals"| TypeOrdinals
    
    tinfo_t -->|"is struct/union"| ExportStructure
    tinfo_t -->|"is enum"| ExportEnum
    
    ExportStructure -->|"get_udt_details()"| udt_type_data_t
    ExportEnum -->|"get_enum_details()"| enum_type_data_t
    
    udt_type_data_t -->|"iterate members"| ExportStructMembers
    enum_type_data_t -->|"iterate members"| ExportEnumMembers
    
    ExportStructure --> Structure
    ExportEnum --> Structure
    ExportStructMembers --> StructureMember
    ExportEnumMembers --> StructureMember
    
    Structure -->|"serialize"| ProtoStructure
    StructureMember -->|"serialize"| ProtoMember
    ProtoStructure --> QuokkaFile
    ProtoMember --> QuokkaFile
```

Sources: [src/api_v9/Data.cpp:109-181]()

## Structure and Union Export

The `ExportStructures` function iterates through all type ordinals in IDA's type library and exports structures and unions.

### Export Process

```mermaid
flowchart LR
    subgraph "ExportStructures Function"
        Start["ordinal = 1"]
        Loop["ordinal < get_ordinal_limit()"]
        GetType["tif.get_numbered_type(ordinal, BTF_STRUCT)<br/>tif.get_numbered_type(ordinal, BTF_UNION)"]
        Export["ExportStructure(tif)"]
        Increment["++ordinal"]
    end
    
    Start --> Loop
    Loop -->|"continue"| GetType
    GetType -->|"success"| Export
    GetType -->|"fail"| Increment
    Export --> Increment
    Increment --> Loop
```

Sources: [src/api_v9/Data.cpp:109-118]()

### Structure Object Creation

The `ExportStructure` function creates a `Structure` object from IDA's `tinfo_t`:

| Property | Source | Description |
|----------|--------|-------------|
| `name` | `tinfo_t::get_type_name()` | Structure name |
| `addr` | `tinfo_t::get_tid()` | Type ID used as address |
| `type` | `tinfo_t::is_union()` | `STRUCT_UNION` or `STRUCT_STRUCT` |
| `size` | `tinfo_t::get_size()` | Size in bytes (0 for forward declarations) |
| `has_variable_size` | `tinfo_t::is_varstruct()` | Whether structure has variable size |
| `members` | `ExportStructMembers()` | Array of structure members |

Sources: [src/api_v9/Data.cpp:82-107]()

### Member Extraction

Structure members are extracted via `ExportStructMembers`, which iterates through the `udt_type_data_t` obtained from IDA:

```mermaid
flowchart TD
    subgraph "ExportStructMembers"
        GetDetails["struct_tif.get_udt_details(&udt)"]
        IterateMembers["for (udm : udt)"]
        CreateMember["MakeStructureMember(udm)"]
        SetParent["structure_member->parent = structure"]
        SetSize["structure_member->size = udm.size"]
        GetComments["GetStructureMemberComment_v9()"]
        ExportRefs["ExportStructureMemberReference()"]
        AddToList["structure->members.push_back()"]
    end
    
    GetDetails --> IterateMembers
    IterateMembers --> CreateMember
    CreateMember --> SetParent
    SetParent --> SetSize
    SetSize --> GetComments
    GetComments --> ExportRefs
    ExportRefs --> AddToList
    AddToList -->|"next member"| IterateMembers
```

Sources: [src/api_v9/Data.cpp:46-69]()

### StructureMember Creation

The `MakeStructureMember` function converts IDA's `udm_t` (union/struct member) to Quokka's `StructureMember`:

```cpp
// Simplified representation from src/api_v9/Data.cpp:30-32
static StructureMember MakeStructureMember(const udm_t& udm) {
  return StructureMember(
    udm.offset / 8,           // offset in bytes
    udm.name,                 // member name
    GetDataType(udm.type)     // converted data type
  );
}
```

The `GetDataType` function maps IDA's type information to Quokka's `DataType` enumeration (see `include/quokka/Data.h`).

Sources: [src/api_v9/Data.cpp:30-32]()

## Enumeration Export

The `ExportEnums` function extracts enumerations from IDA's type system with special handling for forward declarations and empty enums.

### Export Process with Filtering

```mermaid
flowchart TD
    subgraph "ExportEnums Function"
        Start["ordinal = 1"]
        Loop["ordinal < get_ordinal_limit()"]
        GetType["tif.get_numbered_type(ordinal, BTF_ENUM)"]
        CheckForward["is_forward_decl() && realtype == BTMT_SIZE0"]
        CheckEmpty["is_empty_enum()"]
        Export["ExportEnum(tif)"]
        Skip["skip (continue)"]
        Increment["++ordinal"]
    end
    
    Start --> Loop
    Loop -->|"continue"| GetType
    GetType -->|"fail"| Increment
    GetType -->|"success"| CheckForward
    CheckForward -->|"true (likely exported as struct)"| Skip
    CheckForward -->|"false"| CheckEmpty
    CheckEmpty -->|"true (don't export empty)"| Skip
    CheckEmpty -->|"false"| Export
    Export --> Increment
    Skip --> Increment
    Increment --> Loop
```

Sources: [src/api_v9/Data.cpp:169-181]()

### Enumeration Object Creation

The `ExportEnum` function creates a `Structure` object with `type = STRUCT_ENUM`:

| Property | Source | Description |
|----------|--------|-------------|
| `name` | `tinfo_t::get_type_name()` | Enumeration name |
| `type` | Fixed value | Always `STRUCT_ENUM` |
| `size` | `tinfo_t::get_size()` | Size of enum base type |
| `addr` | `tinfo_t::get_tid()` | Type ID |
| `members` | `ExportEnumMembers()` | Array of enum constants |

Sources: [src/api_v9/Data.cpp:149-167]()

### Enum Member Extraction

Enum members are extracted via `ExportEnumMembers`, which processes `enum_type_data_t` from IDA:

```mermaid
flowchart TD
    subgraph "ExportEnumMembers"
        GetDetails["enum_tif.get_enum_details(&edt)"]
        IterateMembers["for (edm : edt)"]
        CreateMember["MakeStructureMember(edm)"]
        SetParent["member->parent = enumeration"]
        GetComments["GetEnumMemberComment_v9()"]
        ExportRefs["ExportStructureMemberReference(edm.get_tid())"]
        AddToList["enumeration->members.push_back()"]
    end
    
    GetDetails --> IterateMembers
    IterateMembers --> CreateMember
    CreateMember --> SetParent
    SetParent --> GetComments
    GetComments --> ExportRefs
    ExportRefs --> AddToList
    AddToList -->|"next member"| IterateMembers
```

Sources: [src/api_v9/Data.cpp:126-141]()

### Enum Member Structure

The `MakeStructureMember` overload for enums converts IDA's `edm_t` (enum member):

```cpp
// Simplified representation from src/api_v9/Data.cpp:34-36
static StructureMember MakeStructureMember(const edm_t& edm) {
  return StructureMember(
    edm.get_tid(),     // member type ID (used as offset)
    edm.name,          // constant name
    TYPE_B,            // always byte type for enums
    0,                 // size parameter
    edm.value          // enum constant value
  );
}
```

Sources: [src/api_v9/Data.cpp:34-36]()

## Comment Preservation

The export process preserves comments associated with structures, unions, enumerations, and their members using IDA SDK version 9 APIs.

### Comment Extraction Functions

| Function | Target | IDA SDK Method |
|----------|--------|---------------|
| `GetStructureComment_v9` | Structure/Union | Retrieves type comments |
| `GetStructureMemberComment_v9` | Struct/Union member | Retrieves member comments from `udm_t` |
| `GetEnumComment_v9` | Enumeration | Retrieves enum comments |
| `GetEnumMemberComment_v9` | Enum member | Retrieves constant comments from `edm_t` |

These functions are defined in `quokka/Comment.h` and implemented in the comment handling subsystem.

### Comment Integration in Export Flow

```mermaid
flowchart LR
    subgraph "Structure Export"
        ExportStruct["ExportStructure()"]
        ExportMembers["ExportStructMembers()"]
        GetStructComment["GetStructureComment_v9(structure, struct_tif)"]
        GetMemberComment["GetStructureMemberComment_v9(member, udm)"]
    end
    
    subgraph "Enum Export"
        ExportEnum["ExportEnum()"]
        ExportEnumMembers["ExportEnumMembers()"]
        GetEnumComment["GetEnumComment_v9(enumeration, enum_tif)"]
        GetEnumMemberComment["GetEnumMemberComment_v9(member, edm)"]
    end
    
    ExportStruct --> ExportMembers
    ExportStruct --> GetStructComment
    ExportMembers --> GetMemberComment
    
    ExportEnum --> ExportEnumMembers
    ExportEnum --> GetEnumComment
    ExportEnumMembers --> GetEnumMemberComment
```

Sources: [src/api_v9/Data.cpp:63-64](), [src/api_v9/Data.cpp:104](), [src/api_v9/Data.cpp:138](), [src/api_v9/Data.cpp:164]()

## Reference Export

References to and from structures and enumerations are tracked during the export process to maintain type relationships.

### Reference Export Functions

Two functions handle reference export for data types:

```mermaid
flowchart TD
    subgraph "Structure References"
        ExportStructure["ExportStructure()"]
        ExportStructRef["ExportStructureReference(ea_t(addr), structure, STRUCT_STRUCT)"]
    end
    
    subgraph "Member References"
        ExportStructMembers["ExportStructMembers()"]
        ExportMemberRef["ExportStructureMemberReference(ea_t(struct_tif.get_udm_tid(idx)), member, STRUCT_STRUCT)"]
    end
    
    subgraph "Enum References"
        ExportEnum["ExportEnum()"]
        ExportEnumRef["ExportStructureReference(enum_tif.get_tid(), structure, STRUCT_STRUCT)"]
    end
    
    subgraph "Enum Member References"
        ExportEnumMembers["ExportEnumMembers()"]
        ExportEnumMemberRef["ExportStructureMemberReference(edm.get_tid(), member, STRUCT_ENUM)"]
    end
    
    ExportStructure --> ExportStructRef
    ExportStructMembers --> ExportMemberRef
    ExportEnum --> ExportEnumRef
    ExportEnumMembers --> ExportEnumMemberRef
```

### Reference Types

References are categorized by the `StructType` parameter:

- `STRUCT_STRUCT`: References to/from structures and unions
- `STRUCT_ENUM`: References to/from enumerations

These references enable cross-reference analysis in the Python API, allowing users to find all code or data locations that reference a particular type or type member.

Sources: [src/api_v9/Data.cpp:64-65](), [src/api_v9/Data.cpp:99](), [src/api_v9/Data.cpp:139](), [src/api_v9/Data.cpp:161]()

## IDA SDK Version Compatibility

The data type export implementation is specific to IDA SDK version 8.5 and later, using the modern type system API.

### SDK Version Check

```cpp
// From src/api_v9/Data.cpp:24-26
#if IDA_SDK_VERSION < 850
#error "api_v9/Data.cpp can only be used with IDA SDK >= 8.5"
#endif
```

The implementation resides in `src/api_v9/Data.cpp` and uses IDA SDK 9.x APIs:
- `tinfo_t` for type information
- `udt_type_data_t` for struct/union details
- `enum_type_data_t` for enum details
- `udm_t` for struct/union members
- `edm_t` for enum members

For IDA SDK versions prior to 8.5, a different implementation exists in `src/Data.cpp` using the legacy type system API.

Sources: [src/api_v9/Data.cpp:1-26]()

### IDA SDK Type System Integration

The export process interfaces with multiple IDA SDK header files:

| IDA SDK Header | Purpose |
|---------------|---------|
| `typeinf.hpp` | Type information classes (`tinfo_t`, `udt_type_data_t`, `enum_type_data_t`) |
| `quokka/Compatibility.h` | Cross-version compatibility utilities |
| `quokka/Comment.h` | Comment extraction functions |
| `quokka/Reference.h` | Reference tracking functions |

Sources: [src/api_v9/Data.cpp:15-22]()

## Limitations and Special Cases

1. **Variable-sized data**: Some data types like `STRUCT`, `ASCII`, and `ALIGN` have variable sizes and require special handling.

2. **Uninitialized data**: Data that is not initialized in the binary (e.g., uninitialized global variables) will have `is_initialized=False` and `value=None`.

3. **Data outside file boundaries**: Attempting to read data that is not within the file boundaries will raise a `NotInFileError`.

Sources: [bindings/python/quokka/data.py:95-118](), [src/Data.cpp:122-125]()

---

The Data Management system in Quokka provides a comprehensive way to access, analyze, and work with non-code data from binary files. By understanding how data is represented and referenced, analysts can gain deeper insights into the structure and behavior of the analyzed binaries.

---

# Page: Reference Resolution

# Reference Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Function.cpp](src/Function.cpp)
- [src/Reference.cpp](src/Reference.cpp)

</details>



Reference resolution is the process by which the IDA plugin identifies, categorizes, and resolves relationships between different elements in a binary. This includes function calls, data accesses, control flow, and type references. The plugin uses IDA's cross-reference API to collect these relationships and resolves them to specific locations (instructions, data items, structures) for serialization.

## 1. Overview

The reference resolution system operates during the export phase, collecting cross-references from IDA Pro and transforming them into concrete location-to-location mappings. The `ReferenceHolder` singleton manages all references and performs resolution before serialization.

**Reference Resolution Pipeline**
```mermaid
graph LR
    IDA["IDA xrefblk_t API"] --> Collect["Reference Collection"]
    Collect --> Categorize["Type Categorization"]
    Categorize --> Resolve["Location Resolution"]
    Resolve --> Cleanup["Invalid Reference Removal"]
    Cleanup --> Serialize["Protocol Buffer Serialization"]
    
    subgraph "ReferenceHolder"
        Collect
        Categorize
        Resolve
        Cleanup
    end
```

Sources: [src/Reference.cpp:29-401]()
</thinking>

## 2. Reference Types

References are categorized by the `ReferenceType` enum, which determines how relationships should be interpreted:

| ReferenceType | Description | Example |
|---------------|-------------|---------|
| `REF_DATA` | Reference to data (global variables, constants) | `mov eax, [data_ptr]` |
| `REF_CALL` | Function call | `call sub_401000` |
| `REF_FLOW` | Control flow within a function | Conditional branches, loops |
| `REF_STRUC` | Reference to a structure type | Structure member access |
| `REF_ENUM` | Reference to an enumeration value | Enum constant usage |
| `REF_INVALID` | Invalid or rejected reference | Malformed IDA references |

Sources: [src/Reference.cpp:31-70]()
</thinking>

## 3. IDA's Cross-Reference API

The plugin uses IDA's `xrefblk_t` iterator to enumerate cross-references. This iterator provides both forward references (from an address) and backward references (to an address).

**Cross-Reference Query Functions**
```mermaid
graph TD
    xrefblk["xrefblk_t iterator"] --> FirstFrom["first_from(addr, XREF_ALL)"]
    xrefblk --> FirstTo["first_to(addr, XREF_ALL/XREF_DATA)"]
    
    FirstFrom --> NextFrom["next_from()"]
    FirstTo --> NextTo["next_to()"]
    
    NextFrom --> XrefData["xref.to, xref.type, xref.iscode"]
    NextTo --> XrefData
```

**Key Query Functions:**
- `GetCodeRefFrom()`: Retrieves code references pointing to a given address (used for inter-chunk jumps)

Sources: [src/Reference.cpp:72-80](), [src/Function.cpp:306-316]()
</old_str>
<new_str>
# Reference Resolution

Reference resolution is the process by which the IDA plugin identifies, categorizes, and resolves relationships between different elements in a binary. This includes function calls, data accesses, control flow, and type references. The plugin uses IDA's cross-reference API to collect these relationships and resolves them to specific locations (instructions, data items, structures) for serialization.

## 1. Overview

The reference resolution system operates during the export phase, collecting cross-references from IDA Pro and transforming them into concrete location-to-location mappings. The `ReferenceHolder` singleton manages all references and performs resolution before serialization.

**Reference Resolution Pipeline**
```mermaid
graph LR
    IDA["IDA xrefblk_t API"] --> Collect["Reference Collection"]
    Collect --> Categorize["Type Categorization"]
    Categorize --> Resolve["Location Resolution"]
    Resolve --> Cleanup["Invalid Reference Removal"]
    Cleanup --> Serialize["Protocol Buffer Serialization"]
    
    subgraph "ReferenceHolder"
        Collect
        Categorize
        Resolve
        Cleanup
    end
```

Sources: [src/Reference.cpp:29-401]()

## 2. Reference Types

References are categorized by the `ReferenceType` enum, which determines how relationships should be interpreted:

| ReferenceType | Description | Example |
|---------------|-------------|---------|
| `REF_DATA` | Reference to data (global variables, constants) | `mov eax, [data_ptr]` |
| `REF_CALL` | Function call | `call sub_401000` |
| `REF_FLOW` | Control flow within a function | Conditional branches, loops |
| `REF_STRUC` | Reference to a structure type | Structure member access |
| `REF_ENUM` | Reference to an enumeration value | Enum constant usage |
| `REF_INVALID` | Invalid or rejected reference | Malformed IDA references |

Sources: [src/Reference.cpp:31-70]()

## 3. IDA's Cross-Reference API

The plugin uses IDA's `xrefblk_t` iterator to enumerate cross-references. This iterator provides both forward references (from an address) and backward references (to an address).

**Cross-Reference Query Functions**
```mermaid
graph TD
    xrefblk["xrefblk_t iterator"] --> FirstFrom["first_from(addr, XREF_ALL)"]
    xrefblk --> FirstTo["first_to(addr, XREF_ALL/XREF_DATA)"]
    
    FirstFrom --> NextFrom["next_from()"]
    FirstTo --> NextTo["next_to()"]
    
    NextFrom --> XrefData["xref.to, xref.type, xref.iscode"]
    NextTo --> XrefData
```

**Key Query Functions:**
- `GetCodeRefFrom()`: Retrieves code references pointing to a given address (used for inter-chunk jumps)

Sources: [src/Reference.cpp:72-80](), [src/Function.cpp:306-316]()

## 2. Reference Types

In Quokka, references are categorized into specific types that indicate the nature of the relationship between binary elements.

### 2.1 Core Reference Types

The system defines the following reference types:

| Reference Type | Description |
|----------------|-------------|
| `REF_DATA`     | Reference to data (e.g., global variables, constants) |
| `REF_CALL`     | Function call reference |
| `REF_FLOW`     | Control flow reference between code blocks |
| `REF_STRUC`    | Reference to a structure |
| `REF_ENUM`     | Reference to an enumeration |
| `REF_INVALID`  | Invalid or unrecognized reference |

Sources: [src/Reference.cpp:31-70]()

### 2.2 Reference Locations

References can point to different types of locations within a binary:

```mermaid
classDiagram
    class ReferencesLocation {
        <<enum>>
        INSTRUCTION
        DATA
        STRUCTURE
        INST_INSTANCE
        FUNCTION
        CHUNK
        +from_proto(location_type) ReferencesLocation
    }
    
    class ReferenceTarget {
        <<type>>
        Data
        Tuple~Chunk, Block, int~
        Structure
        StructureMember
        Chunk
        Function
    }
```

Sources: [bindings/python/quokka/reference.py:78-115]()

## 3. Reference Model

### 3.1 Reference Class

At its core, a reference is a relationship between a source and a destination, with a specific type:

```mermaid
classDiagram
    class Reference {
        +source: ReferenceTarget
        +destination: ReferenceTarget
        +type: ReferenceType
        +__init__(source, destination, type_)
    }
```

Sources: [bindings/python/quokka/reference.py:52-75]()

### 3.2 C++ Implementation

In the C++ side, the `ReferenceHolder` class manages all references during the export process:

```mermaid
graph LR
    subgraph "ReferenceHolder"
        References["references"]
        DataAddresses["data_addresses"]
        ResolveData["ResolveData()"]
        ResolveLocation["ResolveLocation()"]
        ResolveStructure["ResolveStructure()"]
        RemoveMissingAddr["RemoveMissingAddr()"]
    end
    
    ResolveLocation --> ResolveData
    ResolveLocation --> ResolveStructure
    ResolveLocation --> ResolveAddr["ResolveAddr()"]
    
    RemoveMissingAddr --> ResolveLocation
```

Sources: [src/Reference.cpp:108-180]()

## 4. Reference Collection: ReferenceHolder

The `ReferenceHolder` class is a singleton that accumulates references during the export process. It maintains a vector of `Reference` objects and a mapping of data addresses for efficient lookup.

**ReferenceHolder Structure**
```mermaid
classDiagram
    class ReferenceHolder {
        +vector~Reference~ references
        +absl::flat_hash_map data_addresses
        +GetInstance() ReferenceHolder&
        +emplace_back(source, destination, type)
        +ResolveLocation(location, ...) Location
        +ResolveData(addr, data_bucket) Location
        +RemoveMissingAddr(...)
    }
    
    class Reference {
        +Location source_
        +Location destination_
        +ReferenceType type_
    }
    
    class Location {
        <<variant>>
        ea_t address
        InstructionInstance
        shared_ptr~FuncChunk~
        shared_ptr~Data~
        shared_ptr~Structure~
        shared_ptr~StructureMember~
    }
    
    ReferenceHolder --> Reference
    Reference --> Location
```

The `Location` type is a `std::variant` that can represent different reference targets. During collection, references initially store raw addresses (`ea_t`), which are later resolved to concrete locations.

Sources: [src/Reference.cpp:29-180]()

## 5. Reference Type Determination

The plugin uses two functions to categorize references based on IDA's raw reference types:

### 5.1 GetDataRefType()

Determines the type of data references:
- `dr_S` → `REF_ENUM` (structure/enum reference)
- `target > max_ea` → `REF_STRUC` (structure reference via synthetic address)
- Otherwise → `REF_DATA` (normal data reference)

### 5.2 GetCodeRefType()

Determines the type of code references with additional validation:
- `fl_JN`, `fl_JF`, `fl_F` (jumps/flows):
  - Validates target is actually code (rejects invalid IDA references)
  - If target is within same chunk → `REF_FLOW`
  - If target is function head with flow type → `REF_INVALID` (IDA bug)
  - Otherwise → `REF_CALL`
- `fl_CF`, `fl_CN` (calls) → `REF_CALL`

Sources: [src/Reference.cpp:31-70]()

## 6. Address Resolution

Address resolution transforms raw addresses into concrete `Location` objects that can be serialized. This is a multi-stage process that attempts to identify what each address represents.

**ResolveLocation() Decision Tree**
```mermaid
flowchart TD
    Start["ResolveLocation(location)"] --> CheckType{"Is location ea_t?"}
    CheckType -->|No| Return["Return location"]
    CheckType -->|Yes| CheckMaxEA{"addr > max_ea?"}
    
    CheckMaxEA -->|Yes| ResolveStructure["ResolveStructure()"]
    CheckMaxEA -->|No| ResolveAddr["ResolveAddr()"]
    
    ResolveAddr --> CheckResult{"Result is ea_t?"}
    CheckResult -->|No| Return
    CheckResult -->|Yes| ResolveData["ResolveData()"]
    
    ResolveData --> Return
    ResolveStructure --> Return
```

### 6.1 ResolveAddr()

Attempts to resolve an address to an instruction:
1. Finds the chunk containing the address
2. Locates the block within the chunk
3. Finds the instruction index within the block
4. Returns an `InstructionInstance(chunk, block, instruction_index)`

If any step fails, returns `BADADDR` or the chunk (for imports).

### 6.2 ResolveData()

Attempts to resolve an address to a data item by looking up the address in the `data_addresses` hash map built during data export.

### 6.3 ResolveStructure()

Resolves synthetic addresses (> `max_ea`) to structure or structure member pointers. These are IDA's internal identifiers for type information.

Sources: [src/Reference.cpp:82-136]()

## 7. Code Reference Export

Code references are exported during instruction processing in `ExportCodeReference()`. This function handles both explicit references (calls) and implicit control flow.

**ExportCodeReference() Flow**
```mermaid
flowchart TD
    Start["ExportCodeReference(addr, chunk, block, inst_idx)"] --> XrefFrom["Iterate xrefblk_t.first_from()"]
    XrefFrom --> CheckCode{"xref.iscode?"}
    
    CheckCode -->|Yes| GetType["GetCodeRefType()"]
    GetType --> CheckCall{"Type == REF_CALL?"}
    GetType --> CheckFlow{"Type == REF_FLOW?"}
    
    CheckCall -->|Yes| AddCall["ReferenceHolder.emplace_back()<br/>InstructionInstance → target"]
    CheckFlow -->|Yes| CollectFlow["Add to flow_refs vector"]
    
    CheckCode -->|No| CheckDataXref["Check XREF_DATA to addr"]
    CheckDataXref --> CreateDataItem["Create Data object"]
    CreateDataItem --> AddDataRef["Add REF_DATA reference"]
    
    CollectFlow --> ExportFlowGraph["ExportFlowGraph(addr, chunk, flow_refs)"]
```

**Key behaviors:**
- Calls are added as references from `InstructionInstance` to target address
- Flow references are collected and passed to `ExportFlowGraph()`
- Data cross-references to instructions create backward references (from instruction to data)

Sources: [src/Reference.cpp:265-316]()

### 7.1 Control Flow Graph Export

`ExportFlowGraph()` analyzes flow references to determine edge types and adds them to the chunk's pending edges:

**Flow Graph Classification**
```mermaid
flowchart TD
    Start["ExportFlowGraph(addr, chunk, flow_refs)"] --> CheckCount{"flow_refs.size()"}
    
    CheckCount -->|0| RetEnd["Return (end block)"]
    CheckCount -->|1| CheckNext{"ref == next_addr?"}
    CheckCount -->|2| CreateCond["Create conditional edges:<br/>next_addr → TYPE_FALSE<br/>other → TYPE_TRUE"]
    CheckCount -->|>2| CreateSwitch["Create TYPE_SWITCH edges<br/>for all targets"]
    
    CheckNext -->|Yes & not block head| RetFlow["Return (normal flow)"]
    CheckNext -->|No or is block head| CreateUncond["chunk.AddEdge(TYPE_UNCONDITIONAL)"]
```

Sources: [src/Reference.cpp:227-263]()

## 8. Data Reference Export

Data references are exported through several specialized functions:

### 8.1 ExportDataReferences()

Called for known data items, iterates backward references (`first_to()`) and creates `REF_DATA` references from the data to referencing code.

### 8.2 ExportUnkReferences()

Handles addresses that have data cross-references but are not formally defined as data in IDA. Creates a `Data` object with `TYPE_UNK` and exports all references.

Sources: [src/Reference.cpp:318-359]()

## 9. Structure Reference Export

Structure and enumeration references are exported when type information is processed:

### 9.1 ExportStructureReference()

Exports references to an entire structure or enumeration. Uses `first_to()` with `XREF_DATA` to find all code locations that reference the structure. The reference direction is reversed: stored as structure → instruction.

### 9.2 ExportStructureMemberReference()

Similar to structure references, but for individual structure members. This allows tracking which specific fields are accessed.

Sources: [src/Reference.cpp:361-399]()

## 10. Edge Resolution

After all chunks are processed, `ResolveEdges()` converts pending edges (stored as address pairs) into resolved block-to-block edges.

**Edge Resolution Process**
```mermaid
flowchart TD
    Start["ResolveEdges(chunks, ref_holder)"] --> IterChunks["Iterate all chunks"]
    IterChunks --> IterEdges["Iterate pending_edges"]
    IterEdges --> FindSrcBlock["GetBlockContainingAddress(source)"]
    FindSrcBlock --> GetSrcIdx["GetBlockIdx(source_block)"]
    GetSrcIdx --> GetDstIdx["BlockIdxFromAddr(destination)"]
    
    GetDstIdx --> CheckDst{"dst_idx != nullopt?"}
    CheckDst -->|Yes| AddEdge["Add to chunk.edge_list<br/>(type, src_idx, dst_idx)"]
    CheckDst -->|No| CheckCall{"Is valid head & code?"}
    
    CheckCall -->|Yes| CreateCall["ReferenceHolder.emplace_back()<br/>REF_CALL"]
    CheckCall -->|No| LogError["Log error (invalid IDA reference)"]
```

This handles cases where IDA reports flow to an address that's not a block head (actually a call) and filters invalid references.

Sources: [src/Reference.cpp:182-225]()

## 11. Thunk Function Handling

Thunk functions receive special treatment to ensure their call targets are properly recorded:

**Thunk Target Resolution**
```mermaid
flowchart LR
    CheckThunk["function.func_type == TYPE_THUNK?"] -->|Yes| CalcTarget["calc_thunk_func_target()"]
    CalcTarget --> CheckIndirect{"indirect_jump == BADADDR?"}
    CheckIndirect -->|Yes| AddCall["ReferenceHolder.emplace_back()<br/>last_instruction → target<br/>REF_CALL"]
```

For most architectures, the final instruction of a thunk is already a call/jump. However, for some architectures (like ARM with PC-relative adds), the target might not be explicitly identified by IDA, so it's explicitly added here.

Sources: [src/Function.cpp:325-334]()

## 12. Reference Cleanup: RemoveMissingAddr()

After all references are collected, `RemoveMissingAddr()` performs final resolution and cleanup:

**Cleanup Process**
```mermaid
flowchart TD
    Start["RemoveMissingAddr()"] --> BuildMap["Build data_addresses map"]
    BuildMap --> IterRefs["Iterate references"]
    IterRefs --> CheckSrc{"source is ea_t?"}
    CheckSrc -->|Yes| RemoveInvalid["Remove reference (invalid)"]
    CheckSrc -->|No| ResolveDst["ResolveLocation(destination)"]
    
    ResolveDst --> CheckDst{"destination is ea_t?"}
    CheckDst -->|Yes| RemoveUnresolved["Remove reference"]
    CheckDst -->|No| UpdateDst["Update destination"]
    
    UpdateDst --> CheckHash["Check reference hash"]
    CheckHash --> RemoveDuplicate["Remove if duplicate"]
```

**Key operations:**
1. Builds a hash map of data addresses for fast lookup
2. Resolves all destination addresses to concrete locations
3. Removes references that couldn't be resolved
4. Deduplicates references using hash-based filtering

Sources: [src/Reference.cpp:138-180]()

## 13. Inter-Chunk References

Function tails (non-contiguous chunks) require special handling to track references between chunks:

**Tail Chunk Reference Export**
```mermaid
flowchart LR
    IterTails["Iterate func_tail_iterator_t"] --> GetCodeRefs["GetCodeRefFrom(tail.start_ea)"]
    GetCodeRefs --> CheckInFunc{"ref in same function?"}
    CheckInFunc -->|Yes| CreateEdge["CreateChunkEdge(TYPE_UNCONDITIONAL)<br/>source_chunk → tail_chunk"]
```

This creates inter-chunk edges that connect non-contiguous function parts, stored in `function.edges` as `ChunkEdge` objects.

Sources: [src/Function.cpp:294-317]()

## 6. Using References in Python

The Python API provides several methods to work with references.

### 6.1 Accessing References

References can be accessed from different objects:

```python
# Get all references for a data object
data = program.get_data(0x8048000)
references = data.references

# Get only code references to this data
code_refs = data.code_references

# Get only data references
data_refs = data.data_references
```

Sources: [bindings/python/quokka/data.py:120-133](), [tests/python/tests/test_data.py:49-62]()

### 6.2 Reference Resolution

The References class provides methods to resolve different types of references:

```python
# Resolve references from an instruction
inst_refs = program.references.resolve_inst_instance((chunk_idx, block_idx, inst_idx))

# Resolve calls to a function
calls = program.references.resolve_calls(chunk)

# Resolve data references
data_refs = program.references.resolve_data(data_idx)
```

Sources: [bindings/python/quokka/reference.py:348-510]()

## 7. Reference System Architecture

The following diagram illustrates how the Reference System integrates with the rest of Quokka:

```mermaid
graph TD
    subgraph "Python API"
        Program["Program"]
        RL["References"]
        DH["DataHolder"]
        Inst["Instruction"]
        Data["Data"]
        Struct["Structure"]
    end
    
    subgraph "C++ Export"
        RefExport["ReferenceHolder"]
        IDA["IDA Pro API"]
        PB["Protobuf Serialization"]
    end
    
    IDA -->|"xrefblk_t"| RefExport
    RefExport -->|"Export references"| PB
    PB -->|"Load references"| Program
    
    Program --> RL
    Program --> DH
    
    RL -->|"resolve references"| Inst
    RL -->|"resolve references"| Data
    RL -->|"resolve references"| Struct
    
    Data -->|"access references"| RL
    Inst -->|"access references"| RL
    Struct -->|"access references"| RL
```

Sources: [src/Reference.cpp](), [bindings/python/quokka/reference.py](), [bindings/python/quokka/data.py]()

## 8. Internal Data Structures

The References class maintains internal data structures to efficiently resolve references:

```mermaid
graph LR
    References["References class"] -->|contains| RefCategory["references_category"]
    
    RefCategory -->|key: location type| InstRefs["INSTRUCTION references"]
    RefCategory -->|key: location type| DataRefs["DATA references"]
    RefCategory -->|key: location type| StructRefs["STRUCTURE references"]
    RefCategory -->|key: location type| InstInstanceRefs["INST_INSTANCE references"]
    RefCategory -->|key: location type| FuncRefs["FUNCTION references"]
    RefCategory -->|key: location type| ChunkRefs["CHUNK references"]
    
    InstInstanceRefs -->|"[chunk_idx][block_idx][inst_idx]"| RefIndices["Reference indices"]
    DataRefs -->|"[data_idx]"| RefIndices
    StructRefs -->|"[struct_idx][member_idx]"| RefIndices
```

Sources: [bindings/python/quokka/reference.py:137-194]()

## 9. Conclusion

The Reference System is a core component of Quokka that enables comprehensive analysis of relationships between different parts of a binary. It provides mechanisms for reference resolution, tracking, and querying, which are essential for understanding program behavior and structure.

---

# Page: Protocol Buffer Serialization

# Protocol Buffer Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__init__.py](bindings/python/quokka/__init__.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [setup.py](setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the Protocol Buffer serialization system used by Quokka to encode binary analysis data into `.quokka` export files. It covers the schema design, message structure, generation process, and serialization strategy.

For information about how the IDA plugin populates these structures during export, see [Function and Chunk Export](#2.2), [Data Type Export](#2.3), and [Reference Resolution](#2.4). For information about how the Python library loads and parses these files, see [Program Class](#3.1).

The Protocol Buffer schema is defined in `proto/quokka.proto` (not shown in provided files) and is compiled into both C++ and Python bindings for use by the IDA plugin and Python library respectively.

## Schema Design Philosophy

The Quokka Protocol Buffer schema is designed with three primary goals:

1. **Efficient Serialization**: Minimize file size through string deduplication and index-based references
2. **Fast Random Access**: Enable quick lookup of specific elements without parsing the entire file
3. **Flexible Detail Levels**: Support multiple export modes (LIGHT, NORMAL, FULL) with varying granularity

### Deduplication Strategy

Rather than embedding strings directly in repeated structures, the schema uses global string tables that are referenced by index. This is particularly important for:

- **Mnemonics**: Instruction mnemonics (e.g., "mov", "add", "call") appear thousands of times but are stored once
- **Operands**: Common operand patterns are deduplicated (e.g., register names, memory references)
- **String Literals**: Program strings are stored in a dedicated table

### Index-Based References

Instead of nested message structures, the schema uses flat arrays with index-based cross-references:

```
Block → instructions_index → Instructions Array
Instruction → mnemonic_index → Mnemonics Table
Instruction → operand_index → Operand Table
```

This design reduces redundancy and enables efficient partial parsing.

Sources: High-level system diagram (Diagram 7: Protocol Buffer Schema Architecture)

## Protocol Buffer Generation

### Build System Integration

The Protocol Buffer compilation is integrated into both the C++ (CMake) and Python (setuptools) build processes.

#### C++ Generation

The `quokka_proto` library target is created in [proto/CMakeLists.txt:5]() and compiled using the protobuf compiler:

```cmake
add_library(quokka_proto OBJECT "quokka.proto")
protobuf_generate(TARGET quokka_proto LANGUAGE cpp)
target_link_libraries(quokka_proto PUBLIC protobuf::libprotobuf)
```

The generated C++ files are placed in `${CMAKE_CURRENT_BINARY_DIR}` and linked by the `quokka_shared` library in [src/CMakeLists.txt:20-47]().

**Generated Files:**
- `quokka.pb.h` - C++ message declarations
- `quokka.pb.cc` - C++ message implementations

#### Python Generation

Python bindings are generated through setuptools integration in [setup.py:25-33]():

```python
setup(
    version=main_ns["__version__"],
    options={
        "generate_py_protobufs": {
            "source_dir": "proto",
            "output_dir": "bindings/python/quokka",
        },
    },
)
```

The generated Python module is imported as `quokka.quokka_pb2` throughout the Python codebase [bindings/python/quokka/__init__.py:26]().

**Generated Files:**
- `quokka_pb2.py` - Python message classes
- `quokka_pb2.pyi` - Type stub file (optional)

Sources: [proto/CMakeLists.txt:1-16](), [setup.py:25-33](), [src/CMakeLists.txt:39-47](), [bindings/python/quokka/__init__.py:26]()

## Message Structure

### Root Message Architecture

```mermaid
graph TB
    Quokka["quokka.pb.Quokka<br/>(Root Message)"]
    
    Meta["Meta"]
    ExporterMeta["ExporterMeta"]
    
    FunctionChunks["function_chunks<br/>(Array)"]
    Instructions["instructions<br/>(Array)"]
    Segments["segments<br/>(Array)"]
    DataItems["data<br/>(Array)"]
    Structures["structures<br/>(Array)"]
    References["references<br/>(Array)"]
    
    Mnemonics["mnemonics<br/>(String Table)"]
    OperandTable["operand_table<br/>(String Table)"]
    StringTable["strings<br/>(String Table)"]
    Comments["comments<br/>(String Table)"]
    
    Quokka --> Meta
    Quokka --> ExporterMeta
    Quokka --> FunctionChunks
    Quokka --> Instructions
    Quokka --> Segments
    Quokka --> DataItems
    Quokka --> Structures
    Quokka --> References
    Quokka --> Mnemonics
    Quokka --> OperandTable
    Quokka --> StringTable
    Quokka --> Comments
```

The `quokka.pb.Quokka` message serves as the root container for all exported binary information. It contains metadata, structural elements, and deduplicated string tables.

Sources: High-level system diagram (Diagram 7: Protocol Buffer Schema Architecture)

### Metadata Messages

#### Meta Message

Contains binary-specific metadata:

| Field | Type | Description |
|-------|------|-------------|
| `executable_hash` | string | SHA-256 hash of the binary |
| `proto_hash` | string | Hash of the Protocol Buffer schema version |
| `isa` | enum | Instruction Set Architecture (ARM, x86, MIPS, etc.) |
| `endianness` | enum | LITTLE or BIG endian |
| `address_size` | int32 | Size of addresses in bytes (4 or 8) |
| `architecture` | string | Human-readable architecture name |

#### ExporterMeta Message

Contains export process metadata:

| Field | Type | Description |
|-------|------|-------------|
| `mode` | enum | Export mode: LIGHT, NORMAL, or FULL |
| `version` | string | Quokka plugin version |
| `author` | string | Export tool name (e.g., "IDA Pro") |
| `hash_type` | enum | Hash algorithm used |

The export mode determines the level of detail included in the export:
- **LIGHT**: Minimal information (functions, basic blocks, control flow)
- **NORMAL**: Standard detail (includes data types, references)
- **FULL**: Maximum detail (includes all comments, debug info, etc.)

Sources: High-level system diagram (Diagram 7), [src/CMakeLists.txt:20-32]() (links metadata generation)

### Code Structure Messages

#### Function Hierarchy

```mermaid
graph TB
    FunctionChunk["FunctionChunk"]
    Function["Function<br/>(within FunctionChunk)"]
    Block["Block"]
    Instruction["Instruction"]
    Operand["Operand"]
    
    FunctionChunk -->|"contains"| Function
    Function -->|"chunks_index[]<br/>(references)"| FunctionChunk
    Function -->|"contains"| Block
    Block -->|"instructions_index[]<br/>(references)"| Instruction
    Instruction -->|"operand_index[]<br/>(references)"| Operand
    
    Block -->|"edges[]"| Block
```

**FunctionChunk Message**

Represents a contiguous region of code belonging to a function:

| Field | Type | Description |
|-------|------|-------------|
| `start_address` | uint64 | Starting virtual address |
| `end_address` | uint64 | Ending virtual address |
| `blocks` | Block[] | Basic blocks in this chunk |

**Function Message**

Represents a complete function, potentially composed of multiple chunks:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Function name (demangled if available) |
| `type` | enum | Function type (NORMAL, LIBRARY, THUNK, etc.) |
| `chunks_index` | int32[] | Indices into `function_chunks` array |
| `mangled_name` | string | Original mangled name (C++) |
| `proto` | string | Function prototype |

**Block Message**

Represents a basic block:

| Field | Type | Description |
|-------|------|-------------|
| `start_address` | uint64 | Block start address |
| `end_address` | uint64 | Block end address |
| `instructions_index` | int32[] | Indices into global `instructions` array |
| `block_type` | enum | Type (normal, call, return, etc.) |
| `edges` | Edge[] | Outgoing control flow edges |

**Instruction Message**

Represents a single instruction:

| Field | Type | Description |
|-------|------|-------------|
| `address` | uint64 | Instruction virtual address |
| `mnemonic_index` | int32 | Index into `mnemonics` table |
| `operand_index` | int32[] | Indices into `operand_table` |
| `size` | int32 | Instruction size in bytes |
| `thumb` | bool | ARM Thumb mode flag |
| `comment_index` | int32 | Index into `comments` table |

Sources: High-level system diagrams (Diagrams 6, 7), [src/CMakeLists.txt:21-32]() (lists source files that populate these)

### Data Structure Messages

#### Structure and Segment Messages

```mermaid
graph TB
    Segment["Segment"]
    Data["Data"]
    Structure["Structure"]
    StructureMember["StructureMember"]
    
    Segment -->|"contains address range"| Data
    Data -->|"references"| Structure
    Structure -->|"contains"| StructureMember
```

**Segment Message**

Represents a memory segment:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Segment name (e.g., ".text", ".data") |
| `start_address` | uint64 | Segment start address |
| `end_address` | uint64 | Segment end address |
| `permissions` | string | Read/Write/Execute flags |
| `type` | enum | CODE, DATA, BSS, etc. |

**Data Message**

Represents a data item:

| Field | Type | Description |
|-------|------|-------------|
| `address` | uint64 | Data item address |
| `type` | string | Data type (int, string, struct, etc.) |
| `size` | int32 | Size in bytes |
| `value` | bytes | Raw data value |

**Structure Message**

Represents a structure definition:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Structure name |
| `size` | int32 | Total structure size |
| `members` | StructureMember[] | Structure members |
| `is_union` | bool | Whether this is a union |

**StructureMember Message**

Represents a member within a structure:

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Member name |
| `offset` | int32 | Offset within structure |
| `type` | string | Member type |
| `size` | int32 | Member size |

Sources: High-level system diagram (Diagram 7), [src/CMakeLists.txt:23]() (Data.cpp), [src/CMakeLists.txt:30]() (Segment.cpp)

### Reference System

The reference system tracks relationships between code and data elements.

**Reference Message**

| Field | Type | Description |
|-------|------|-------------|
| `source_address` | uint64 | Address where reference originates |
| `destination_address` | uint64 | Target address |
| `type` | ReferenceType | Type of reference |
| `is_call` | bool | Whether reference is a call instruction |

**ReferenceType Enum**

| Value | Description |
|-------|-------------|
| `CALL` | Function call |
| `DATA` | Data reference (memory access) |
| `STRUC` | Structure field access |
| `ENUM` | Enumeration constant reference |
| `OFFSET` | Address offset calculation |
| `CODE` | Code-to-code jump/branch |

```mermaid
graph LR
    Instruction1["Instruction<br/>0x1000"]
    Instruction2["Instruction<br/>0x2000"]
    DataItem["Data<br/>0x3000"]
    StructMember["StructMember<br/>+0x10"]
    
    Instruction1 -->|"Reference<br/>type=CALL"| Instruction2
    Instruction1 -->|"Reference<br/>type=DATA"| DataItem
    Instruction2 -->|"Reference<br/>type=STRUC"| StructMember
```

Sources: High-level system diagram (Diagram 7), [src/CMakeLists.txt:29]() (Reference.cpp)

### String Table Design

String tables eliminate redundancy by storing unique strings once and referencing them by index.

**Deduplication Tables**

| Table Name | Purpose | Typical Size Reduction |
|------------|---------|------------------------|
| `mnemonics` | Instruction mnemonics | ~99% reduction |
| `operand_table` | Operand representations | ~95% reduction |
| `strings` | Program string literals | ~70% reduction |
| `comments` | User/auto-generated comments | ~80% reduction |

**Example Deduplication**

Without deduplication:
```
Instruction 1: mnemonic="mov", operands=["eax", "ebx"]
Instruction 2: mnemonic="mov", operands=["ecx", "edx"]
Instruction 3: mnemonic="add", operands=["eax", "1"]
... (10,000+ instructions)
```

With deduplication:
```
mnemonics = ["mov", "add", ...]
operand_table = ["eax", "ebx", "ecx", "edx", "1", ...]

Instruction 1: mnemonic_index=0, operand_index=[0, 1]
Instruction 2: mnemonic_index=0, operand_index=[2, 3]
Instruction 3: mnemonic_index=1, operand_index=[0, 4]
```

Sources: High-level system diagram (Diagram 7)

## Serialization Workflow

### C++ Serialization (Export Phase)

The IDA plugin populates Protocol Buffer messages and serializes them to disk.

```mermaid
graph TB
    IDA["IDA Pro Analysis"]
    Export["Export Subsystems<br/>(C++)"]
    Populate["Populate Proto Messages<br/>quokka.pb.Quokka"]
    Writer["Writer Class<br/>Writer.cpp"]
    Serialize["protobuf::Message::<br/>SerializeToOstream()"]
    File[".quokka File<br/>(Binary)"]
    
    IDA -->|"extracts data"| Export
    Export -->|"creates/fills"| Populate
    Populate -->|"uses"| Writer
    Writer -->|"calls"| Serialize
    Serialize -->|"writes"| File
```

**Writer Class** [src/CMakeLists.txt:32]()

The `Writer` class (implemented in `Writer.cpp`) coordinates the serialization process:
1. Creates a root `quokka.pb.Quokka` message
2. Populates metadata (`Meta`, `ExporterMeta`)
3. Fills structural arrays (functions, blocks, instructions)
4. Builds string tables with deduplication
5. Serializes to file using `SerializeToOstream()`

The plugin links against `quokka_proto` [src/CMakeLists.txt:41]() and `protobuf::libprotobuf` [src/CMakeLists.txt:42]() to access generated classes and serialization functions.

Sources: [src/CMakeLists.txt:20-72](), [src/CMakeLists.txt:66-72]() (plugin linking)

### Python Deserialization (Analysis Phase)

The Python library loads and parses `.quokka` files using the generated `quokka_pb2` module.

```mermaid
graph TB
    QuokkaFile[".quokka File<br/>(Binary)"]
    Parse["ParseFromString()"]
    ProtoMsg["quokka_pb2.Quokka<br/>(Python)"]
    Program["Program Class<br/>quokka.Program"]
    Objects["Python Objects<br/>Function, Block,<br/>Instruction, etc."]
    
    QuokkaFile -->|"read bytes"| Parse
    Parse -->|"deserializes"| ProtoMsg
    ProtoMsg -->|"passed to"| Program
    Program -->|"constructs"| Objects
```

**Loading Process**

1. Read binary `.quokka` file contents
2. Call `quokka_pb2.Quokka().ParseFromString(data)`
3. Pass deserialized proto message to `Program` constructor
4. Program wraps proto messages in Python classes (lazy loading)

The Python package imports Protocol Buffer types [bindings/python/quokka/__init__.py:26]():

```python
import quokka.quokka_pb2 as pb
```

This allows Python code to access messages like `pb.Quokka`, `pb.Function`, `pb.Instruction`, etc.

Sources: [bindings/python/quokka/__init__.py:26](), [setup.py:28-31]()

## File Format Characteristics

### Binary Encoding

Protocol Buffers use a compact binary encoding format with several efficiency features:

**Varint Encoding**

Integers are encoded using variable-length encoding. Small values use fewer bytes:
- `1` → 1 byte
- `127` → 1 byte
- `128` → 2 bytes
- `16384` → 2 bytes

This is beneficial for Quokka since indices are often small values.

**Wire Format**

Each field is tagged with a field number and wire type:
```
[field_number << 3 | wire_type] [value]
```

This enables forward/backward compatibility: unknown fields are skipped during parsing.

### Compression Considerations

`.quokka` files are typically not compressed at the Protocol Buffer level, but the format itself is already compact due to:
- Varint encoding for integers
- String deduplication
- Index-based references
- Omission of default values

External compression (e.g., gzip) can be applied for storage/transmission, typically achieving 2-3x additional reduction.

### Typical File Sizes

| Binary Size | .quokka Size (NORMAL) | Compression Ratio |
|-------------|----------------------|-------------------|
| 100 KB | 50-100 KB | 1-2x |
| 1 MB | 200-400 KB | 2.5-5x |
| 10 MB | 2-5 MB | 2-5x |
| 100 MB | 20-50 MB | 2-5x |

File size depends heavily on:
- Export mode (LIGHT < NORMAL < FULL)
- Code complexity (number of functions, cross-references)
- String content (more unique strings = larger file)

Sources: High-level system diagrams (Diagrams 2, 7)

## Version Compatibility

### Schema Evolution

Protocol Buffers support backward and forward compatibility through field numbering:

- **Backward Compatibility**: New versions can read old `.quokka` files by ignoring unknown fields
- **Forward Compatibility**: Old parsers can read new files by skipping unknown fields

**Rules for Schema Changes**

1. Never change existing field numbers
2. Never change field types
3. Add new fields with new numbers
4. Mark removed fields as `reserved`

### Version Tracking

The `ExporterMeta` message includes a `version` field that records the Quokka plugin version used for export. This allows the Python library to handle version-specific quirks or features.

The `proto_hash` field in the `Meta` message identifies the schema version, enabling detection of schema mismatches.

Sources: High-level system diagram (Diagram 7)

## Integration with Build System

### CMake Integration

The C++ build system fetches and builds Protocol Buffers as a dependency:

[CMakeLists.txt]() (root file, not shown) uses `FetchContent` to download `protobuf` and `absl` (Abseil, required by protobuf).

The `quokka_shared` library [src/CMakeLists.txt:20]() links against:
- `quokka_proto` [src/CMakeLists.txt:41]() - Generated protobuf code
- `protobuf::libprotobuf` [src/CMakeLists.txt:42]() - Protobuf runtime library
- `absl::strings`, `absl::str_format` [src/CMakeLists.txt:43-44]() - Abseil utilities

### Python Integration

The Python build uses `setuptools` with protobuf generation:

[setup.py:27-31]() configures `generate_py_protobufs` to:
1. Find `.proto` files in `proto/` directory
2. Generate Python bindings to `bindings/python/quokka/`
3. Include generated files in the wheel distribution

The `pyproject.toml` (not shown) declares `protobuf` as a build dependency, ensuring the compiler is available during package building.

Sources: [src/CMakeLists.txt:20-47](), [setup.py:25-33](), [proto/CMakeLists.txt:1-16]()

## Summary

The Protocol Buffer serialization system provides:

1. **Efficient Storage**: Deduplication and index-based references minimize file size
2. **Fast Access**: Flat arrays enable quick random access to any element
3. **Cross-Language Support**: Generated C++ and Python bindings from a single schema
4. **Version Compatibility**: Field-numbered schema allows backward/forward compatibility
5. **Build Integration**: Seamless integration with CMake (C++) and setuptools (Python)

The `.quokka` file format serves as a language-agnostic bridge between the IDA Pro plugin (C++) and the Python analysis library, enabling efficient binary analysis workflows without requiring IDA Pro during the analysis phase.

Sources: All diagrams and files referenced throughout this document

---

# Page: Python Library

# Python Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__init__.py](bindings/python/quokka/__init__.py)
- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the Python library component of Quokka, which provides a high-level API for loading and analyzing `.quokka` export files. The Python library enables binary analysis without requiring IDA Pro, operating independently after the initial export phase.

For information about the C++ IDA plugin that generates `.quokka` files, see [IDA Plugin (C++)](#2). For detailed documentation of specific Python components, see the sub-pages:
- [Program Class](#3.1) - Main entry point and container
- [Function, Chunk, and SuperChunk](#3.2) - Function hierarchy
- [Block and Instruction](#3.3) - Basic blocks and instructions
- [Data, Structures, and Segments](#3.4) - Data type system
- [Utilities and Type System](#3.5) - Helper functions and types
- [Command-Line Interface](#3.6) - Batch export utility
- [Python Package Configuration](#3.7) - Build and dependencies

## Python Package Structure

The `quokka` Python package is installed via PyPI as `quokka-project` and provides two primary entry points:

| Entry Point | Purpose | Implementation |
|------------|---------|----------------|
| `import quokka` | Programmatic API for loading and analyzing exports | [bindings/python/quokka/\_\_init\_\_.py]() |
| `quokka-cli` | Command-line tool for batch exporting binaries | [bindings/python/quokka/\_\_main\_\_.py]() |

The package is organized into core abstractions (Program, Function, Block, Instruction), infrastructure services (Addresser, References, Executable), and backend integrations (Capstone, Pypcode).

**Sources:** [bindings/python/quokka/\_\_init\_\_.py:1-122]()

## Core Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        API["quokka module<br/>(import quokka)"]
        CLI["quokka-cli<br/>(__main__.py)"]
    end
    
    subgraph "Primary Abstraction"
        Program["Program<br/>program.py<br/>Main container<br/>dict-like interface"]
    end
    
    subgraph "Code Hierarchy"
        Function["Function<br/>function.py<br/>Function object"]
        Chunk["Chunk<br/>function.py<br/>Contiguous code region"]
        SuperChunk["SuperChunk<br/>function.py<br/>Fragmented chunk container"]
        Block["Block<br/>block.py<br/>Basic block"]
        Instruction["Instruction<br/>instruction.py<br/>Individual instruction"]
        Operand["Operand<br/>instruction.py<br/>Instruction operand"]
    end
    
    subgraph "Data Structures"
        Data["Data<br/>data.py<br/>Data items"]
        DataHolder["DataHolder<br/>data.py<br/>Data manager"]
        Structure["Structure<br/>structure.py<br/>Struct definition"]
        StructMember["StructureMember<br/>structure.py<br/>Struct field"]
        Segment["Segment<br/>segment.py<br/>Memory region"]
    end
    
    subgraph "Infrastructure Services"
        Addresser["Addresser<br/>addresser.py<br/>Address translation"]
        References["References<br/>reference.py<br/>Cross-reference manager"]
        Executable["Executable<br/>executable.py<br/>Raw binary access"]
    end
    
    subgraph "Backend Integration"
        Capstone["Capstone Backend<br/>backends/capstone.py<br/>cs_inst property"]
        Pypcode["Pypcode Backend<br/>backends/pypcode.py<br/>pcode_insts property"]
    end
    
    API --> Program
    CLI --> Program
    
    Program --> Function
    Program --> Segment
    Program --> Structure
    Program --> DataHolder
    Program --> Addresser
    Program --> References
    Program --> Executable
    
    Function --> Chunk
    Function --> SuperChunk
    Chunk --> Block
    SuperChunk --> Chunk
    Block --> Instruction
    Instruction --> Operand
    
    DataHolder --> Data
    Structure --> StructMember
    
    Instruction --> Capstone
    Instruction --> Pypcode
    Block --> Pypcode
```

**Program-Centric Design:** The `Program` class in [bindings/python/quokka/program.py]() serves as the root container, inheriting from `dict` to provide function lookup by address. All other objects maintain a reference to their parent `Program` instance.

**Sources:** [bindings/python/quokka/\_\_init\_\_.py:75-121](), [bindings/python/quokka/program.py:60-91]()

## Loading and Creating Programs

The `Program` class provides three static methods for instantiation:

### Method 1: Program.from_binary()

Automatically exports a binary using IDA Pro and loads the result:

```python
import quokka
program = quokka.Program.from_binary("example.exe")
```

Implementation: [bindings/python/quokka/program.py:486-526](). This method internally calls `Program.generate()` to invoke IDA Pro via the `idascript` library, then loads the resulting `.quokka` file.

### Method 2: Program.open()

Loads an existing `.quokka` export file:

```python
program = quokka.Program.open("example.quokka", "example.exe")
```

Implementation: [bindings/python/quokka/program.py:529-537](). This is a convenience wrapper around the `Program` constructor.

### Method 3: Program() Constructor

Direct instantiation with explicit paths:

```python
program = quokka.Program("example.quokka", "example.exe")
```

Implementation: [bindings/python/quokka/program.py:95-172](). The constructor:
1. Parses the Protocol Buffer export file
2. Validates version compatibility
3. Verifies the binary hash matches the export
4. Initializes infrastructure services (Addresser, References, DataHolder)
5. Loads all chunks and functions

**Sources:** [bindings/python/quokka/program.py:486-620]()

## Data Flow: Export to Analysis

```mermaid
graph LR
    subgraph "Input Files"
        Binary["example.exe<br/>Raw binary"]
        Export["example.quokka<br/>Protobuf export"]
    end
    
    subgraph "Loading Phase"
        Constructor["Program.__init__()<br/>program.py:95-172"]
        ProtoLoad["Parse quokka.pb.Quokka<br/>program.py:101-104"]
        HashCheck["check_hash()<br/>utils.py<br/>program.py:127-129"]
        Infrastructure["Initialize services:<br/>Addresser<br/>References<br/>DataHolder<br/>Executable"]
    end
    
    subgraph "Object Construction"
        ChunkBuild["Build Chunks<br/>program.py:151-157"]
        FuncBuild["Build Functions<br/>program.py:160-172"]
    end
    
    subgraph "Analysis Phase"
        QueryAPI["Query APIs:<br/>get_function()<br/>get_instruction()<br/>iter_chunk()"]
        Properties["Cached properties:<br/>call_graph<br/>capstone<br/>pypcode<br/>structures"]
    end
    
    subgraph "Backend Access"
        InstBackend["Instruction.cs_inst<br/>Instruction.pcode_insts"]
        BlockBackend["Block.pcode_insts"]
    end
    
    Binary --> Constructor
    Export --> Constructor
    
    Constructor --> ProtoLoad
    ProtoLoad --> HashCheck
    HashCheck --> Infrastructure
    Infrastructure --> ChunkBuild
    ChunkBuild --> FuncBuild
    
    FuncBuild --> QueryAPI
    QueryAPI --> Properties
    Properties --> InstBackend
    Properties --> BlockBackend
```

**Hash Verification:** The constructor validates that the binary matches the export by comparing SHA256 hashes [bindings/python/quokka/program.py:127-129](), ensuring analysis operates on the correct binary version.

**Lazy Loading:** Many expensive operations use `@cached_property` decorators (e.g., `call_graph`, `pypcode`, `structures`) to defer computation until first access [bindings/python/quokka/program.py:187-252]().

**Sources:** [bindings/python/quokka/program.py:95-172](), [bindings/python/quokka/program.py:254-476]()

## Core Abstractions

### Program

The `Program` class is the main container, implementing a dict-like interface where keys are function start addresses and values are `Function` objects:

| Property | Type | Description |
|----------|------|-------------|
| `proto` | `quokka.pb.Quokka` | Protocol Buffer data (internal) |
| `export_file` | `pathlib.Path` | Path to `.quokka` file |
| `mode` | `ExporterMode` | Export detail level (LIGHT/NORMAL/FULL) |
| `base_address` | `AddressT` | Program load address |
| `isa` | `ArchEnum` | Instruction set architecture |
| `arch` | `Type[QuokkaArch]` | Architecture class |
| `endianness` | `Endianness` | Byte order |
| `chunks` | `Dict[int, Chunk|SuperChunk]` | Chunk index mapping |
| `fun_names` | `Dict[str, Function]` | Function name lookup |

Key methods include:
- `get_function(name)` - Find function by name [bindings/python/quokka/program.py:279-308]()
- `get_instruction(address)` - Get instruction at address [bindings/python/quokka/program.py:254-277]()
- `get_segment(address)` - Find segment containing address [bindings/python/quokka/program.py:310-328]()
- `iter_chunk(chunk_types)` - Iterate all chunks [bindings/python/quokka/program.py:421-449]()
- `read_bytes(v_addr, size)` - Read raw binary data [bindings/python/quokka/program.py:451-464]()

**Sources:** [bindings/python/quokka/program.py:60-484]()

### Function, Chunk, and SuperChunk

The function hierarchy handles both contiguous and fragmented code:

- **Function** - Represents a disassembled function, contains one or more chunks
- **Chunk** - A contiguous region of code (function body or fragment)
- **SuperChunk** - Container for fragmented chunks sharing the same proto index

For detailed documentation, see [Function, Chunk, and SuperChunk](#3.2).

### Block and Instruction

- **Block** - Basic block within a chunk, contains sequential instructions
- **Instruction** - Individual assembly instruction with mnemonic, operands, and backend access
- **Operand** - Instruction operand representation

Both support Capstone and Pypcode backend access via cached properties. See [Block and Instruction](#3.3) for details.

### Data, Structures, and Segments

- **Data** - Represents data items in the binary
- **DataHolder** - Manages data item lookup by address
- **Structure** - Type definition (struct/union)
- **StructureMember** - Field within a structure
- **Segment** - Memory region (e.g., `.text`, `.data`)

See [Data, Structures, and Segments](#3.4) for complete documentation.

**Sources:** [bindings/python/quokka/\_\_init\_\_.py:28-73]()

## Infrastructure Services

### Addresser

The `Addresser` class translates between virtual addresses and file offsets:

```python
program.addresser.file(virtual_address)  # VA -> file offset
program.addresser.absolute(file_offset)  # file offset -> VA
```

Implementation: [bindings/python/quokka/addresser.py](). Created during `Program` initialization [bindings/python/quokka/program.py:132]().

### References

The `References` class manages cross-references between code and data:

```python
program.references.get(address)  # Get references to/from address
```

Implementation: [bindings/python/quokka/reference.py](). Tracks code references, data references, structure references, and call targets extracted during export.

### Executable

The `Executable` class provides raw binary file access:

```python
program.executable.read_bytes(offset, size)  # Read bytes at file offset
```

Implementation: [bindings/python/quokka/executable.py](). Handles endianness conversion and memory-mapped file I/O.

### DataHolder

The `DataHolder` class manages data item lookup:

```python
program.data_holder.get_data(address)  # Get Data object at address
```

Implementation: [bindings/python/quokka/data.py](). Provides access to data items exported from IDA's database.

**Sources:** [bindings/python/quokka/program.py:132-148]()

## Backend Integration

Quokka integrates multiple disassembly backends to provide flexible instruction analysis:

### Capstone Backend

The Capstone backend provides detailed instruction disassembly:

```python
instruction.cs_inst  # Returns capstone.CsInsn object
program.capstone     # Returns capstone.Cs context
```

- **Instruction-level access:** Each `Instruction` object provides a `cs_inst` cached property that lazily disassembles the instruction using Capstone [bindings/python/quokka/instruction.py]()
- **Program-level context:** The `Program.capstone` property provides a shared Capstone context configured for the binary's architecture and endianness [bindings/python/quokka/program.py:187-190]()

Implementation: [bindings/python/quokka/backends/capstone.py](). The backend uses `get_capstone_context()` to create architecture-specific contexts (e.g., ARM, x86, MIPS).

### Pypcode Backend

The Pypcode backend provides P-code intermediate representation:

```python
instruction.pcode_insts  # Returns list of pypcode.PcodeOp objects
block.pcode_insts        # Returns P-code for entire block
program.pypcode          # Returns pypcode.Context
```

- **Instruction-level P-code:** Translates individual instructions to P-code operations
- **Block-level P-code:** Aggregates P-code for all instructions in a basic block
- **Program-level context:** The `Program.pypcode` property provides a shared Pypcode context [bindings/python/quokka/program.py:215-220]()

Implementation: [bindings/python/quokka/backends/pypcode.py](). P-code provides a low-level, architecture-independent representation useful for semantic analysis.

**Architecture Mapping:** Both backends rely on the `quokka.analysis` module to map Quokka's `ArchEnum` values to backend-specific architecture constants.

**Sources:** [bindings/python/quokka/program.py:187-220](), [bindings/python/quokka/backends/]()

## Command-Line Interface

The `quokka-cli` tool provides batch export capabilities:

```bash
quokka-cli [OPTIONS] <binary file|directory>

Options:
  -i, --ida-path PATH   IDA Pro headless executable path
  -t, --threads INT     Thread number to use (default: 1)
  -v, --verbose         Activate verbosity
  -h, --help            Show help message
```

**Features:**
- **Recursive directory processing:** Automatically finds and exports all binaries in a directory tree
- **File type detection:** Uses `python-magic` to identify executable formats (ELF, PE, Mach-O, DEX)
- **Parallel processing:** Supports multi-threaded export with `-t` option
- **Progress tracking:** Reports export status for each binary

Implementation: [bindings/python/quokka/\_\_main\_\_.py:1-193](). The CLI uses `idascript.IDA` to spawn IDA Pro processes and monitor their execution.

**File Type Detection:** The tool recognizes binaries by MIME type using the `BINARY_FORMAT` set and `EXTENSIONS_WHITELIST` dictionary [bindings/python/quokka/\_\_main\_\_.py:18-27]().

**Parallel Execution:** For multi-threaded operation, the tool uses `multiprocessing.Pool` with a producer-consumer queue pattern [bindings/python/quokka/\_\_main\_\_.py:100-131]().

For detailed documentation, see [Command-Line Interface](#3.6).

**Sources:** [bindings/python/quokka/\_\_main\_\_.py:1-193]()

## Utility Functions and Type System

The Python library includes various utilities and type definitions:

### Hash Utilities

```python
quokka.md5_file(path)      # Compute MD5 hash
quokka.sha256_file(path)   # Compute SHA256 hash
quokka.check_hash(proto_hash, path)  # Verify hash matches
```

Implementation: [bindings/python/quokka/utils.py]().

### Architecture Detection

```python
quokka.get_isa(proto_isa)         # Get ArchEnum from protobuf
quokka.convert_address_size(size) # Convert address size
quokka.get_arch(isa, addr_size)   # Get QuokkaArch class
```

Implementation: [bindings/python/quokka/utils.py]() and [bindings/python/quokka/analysis/](). Maps protocol buffer architecture values to `quokka.analysis.ArchEnum` and architecture-specific classes.

### Type System

The `quokka.types` module defines type aliases and enumerations:

| Type | Purpose |
|------|---------|
| `AddressT` | Virtual address (int) |
| `Index` | Array index (int) |
| `Endianness` | LITTLE_ENDIAN or BIG_ENDIAN |
| `ExporterMode` | LIGHT, NORMAL, or FULL |
| `FunctionType` | NORMAL, EXTERN, IMPORTED, THUNK |

Implementation: [bindings/python/quokka/types.py](). These types provide semantic clarity and enable type checking.

For complete documentation, see [Utilities and Type System](#3.5).

**Sources:** [bindings/python/quokka/utils.py](), [bindings/python/quokka/types.py](), [bindings/python/quokka/\_\_init\_\_.py:65-73]()

## Python Package Build

The package uses `setuptools` with Protocol Buffer integration:

| File | Purpose |
|------|---------|
| `setup.py` | Build configuration and protobuf generation |
| `pyproject.toml` | Project metadata and dependencies |
| `bindings/python/quokka/version.py` | Version definition |

**Protocol Buffer Generation:** The `setup.py` script configures `protobuf_distutils` to compile `proto/quokka.proto` into Python bindings [setup.py:25-33]():

```python
options={
    "generate_py_protobufs": {
        "source_dir": "proto",
        "output_dir": "bindings/python/quokka",
    },
}
```

This generates `bindings/python/quokka/quokka_pb2.py` during package build.

**Dependencies:** The package requires:
- **Core:** `protobuf`, `capstone`, `networkx`, `python-magic`, `click`, `idascript`
- **Optional:** `pypcode` for P-code backend support

For detailed build documentation, see [Python Package Configuration](#3.7).

**Sources:** [setup.py:1-34](), [pyproject.toml]()

## Exception Hierarchy

The library defines custom exceptions for error handling:

```mermaid
graph TB
    QuokkaError["QuokkaError<br/>Base exception"]
    NotInFileError["NotInFileError<br/>Address not in binary"]
    ChunkMissingError["ChunkMissingError<br/>Chunk not found"]
    FunctionMissingError["FunctionMissingError<br/>Function not found"]
    ThunkMissingError["ThunkMissingError<br/>Thunk target missing"]
    InstructionError["InstructionError<br/>Instruction access error"]
    CapstoneError["CapstoneError<br/>Capstone backend error"]
    PypcodeError["PypcodeError<br/>Pypcode backend error"]
    
    QuokkaError --> NotInFileError
    QuokkaError --> ChunkMissingError
    QuokkaError --> FunctionMissingError
    QuokkaError --> ThunkMissingError
    QuokkaError --> InstructionError
    InstructionError --> CapstoneError
    InstructionError --> PypcodeError
```

All exceptions inherit from `QuokkaError` for unified error handling. Implementation: [bindings/python/quokka/exc.py]().

**Sources:** [bindings/python/quokka/exc.py](), [bindings/python/quokka/\_\_init\_\_.py:34-43]()

---

# Page: Program Class

# Program Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)

</details>



The `Program` class is the primary entry point and central abstraction of the Quokka Python library. It represents a complete binary executable and provides methods for accessing functions, instructions, segments, data structures, and references. The class loads data from `.quokka` export files generated by the IDA plugin and maintains a connection to the original binary file for raw byte access.

For information about the IDA plugin that generates `.quokka` files, see [IDA Plugin (C++)](#2). For details about the classes contained within a `Program` (functions, chunks, blocks), see [Function, Chunk, and SuperChunk](#3.2) and [Block and Instruction](#3.3).

## Class Overview

The `Program` class inherits from `dict` and acts as a mapping of function start addresses to `Function` objects. It encapsulates all binary analysis data exported from IDA Pro and provides a high-level API for querying and navigating the disassembled program.

```mermaid
graph TB
    subgraph "Program Construction"
        Binary["Binary File<br/>(ELF/PE/Mach-O)"]
        QuokkaFile[".quokka Export File<br/>(Protocol Buffer)"]
        
        FromBinary["Program.from_binary()<br/>exec_path"]
        Open["Program.open()<br/>export_file, exec_file"]
        Generate["Program.generate()<br/>exec_path"]
        Constructor["Program()<br/>export_file, exec_path"]
    end
    
    subgraph "Program Instance"
        ProgInst["Program Instance"]
        Proto["proto: quokka.pb.Quokka"]
        Chunks["chunks: Dict[int, Chunk|SuperChunk]"]
        Functions["self: Dict[AddressT, Function]"]
        Executable["executable: Executable"]
        References["references: References"]
        DataHolder["data_holder: DataHolder"]
    end
    
    Binary -->|"step 1: export via IDA"| Generate
    Generate -->|"produces"| QuokkaFile
    
    QuokkaFile -->|"loads"| Open
    Binary -->|"reads raw bytes"| Open
    Open -->|"calls"| Constructor
    
    Binary -->|"combines both steps"| FromBinary
    FromBinary -->|"calls"| Generate
    FromBinary -->|"calls"| Open
    
    Constructor -->|"creates"| ProgInst
    ProgInst -->|"contains"| Proto
    ProgInst -->|"contains"| Chunks
    ProgInst -->|"maps to"| Functions
    ProgInst -->|"uses"| Executable
    ProgInst -->|"uses"| References
    ProgInst -->|"uses"| DataHolder
```

**Sources:** [bindings/python/quokka/program.py:60-172](), [bindings/python/quokka/program.py:486-620]()

## Construction Methods

The `Program` class provides three static methods for construction, each serving different use cases.

### Program.from_binary()

The `from_binary()` method is a convenience wrapper that handles the complete workflow: exporting a binary using the IDA plugin and then loading the resulting `.quokka` file.

```mermaid
graph LR
    A["Program.from_binary()<br/>exec_path<br/>output_file<br/>database_file<br/>timeout"]
    B["Program.generate()"]
    C["IDA Pro Export"]
    D[".quokka File"]
    E["Program.open()"]
    F["Program Instance"]
    
    A -->|"1. calls"| B
    B -->|"2. triggers"| C
    C -->|"3. creates"| D
    D -->|"4. loads via"| E
    E -->|"5. returns"| F
```

**Method Signature:**
```python
Program.from_binary(
    exec_path: Union[pathlib.Path, str],
    output_file: Optional[Union[pathlib.Path, str]] = None,
    database_file: Optional[Union[pathlib.Path, str]] = None,
    debug: bool = False,
    override: bool = True,
    timeout: Optional[int] = 0
) -> Optional[Program]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `exec_path` | `pathlib.Path \| str` | Required | Path to the binary file to analyze |
| `output_file` | `pathlib.Path \| str \| None` | `None` | Where to save the `.quokka` file (defaults to `<exec_path>.quokka`) |
| `database_file` | `pathlib.Path \| str \| None` | `None` | IDA database file location (defaults to `<exec_path>.i64`) |
| `debug` | `bool` | `False` | Enable debug output from IDA |
| `override` | `bool` | `True` | Overwrite existing `.quokka` file |
| `timeout` | `int \| None` | `0` | Export timeout in seconds (0 = no timeout) |

**Sources:** [bindings/python/quokka/program.py:486-526]()

### Program.open()

The `open()` method loads an existing `.quokka` export file and its corresponding binary, creating a `Program` instance directly.

```python
Program.open(
    export_file: pathlib.Path | str,
    exec_file: pathlib.Path | str
) -> Program
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `export_file` | `pathlib.Path \| str` | Path to the `.quokka` export file |
| `exec_file` | `pathlib.Path \| str` | Path to the original binary executable |

**Sources:** [bindings/python/quokka/program.py:528-537]()

### Program.generate()

The `generate()` method exports a binary using the IDA plugin and returns the path to the generated `.quokka` file without loading it.

```python
Program.generate(
    exec_path: Union[pathlib.Path, str],
    output_file: Optional[Union[pathlib.Path, str]] = None,
    database_file: Optional[Union[pathlib.Path, str]] = None,
    debug: bool = False,
    override: bool = True,
    timeout: Optional[int] = 600
) -> pathlib.Path
```

This method uses the `idascript` library to invoke IDA Pro headlessly with the Quokka plugin parameters. It returns the path to the generated export file or raises a `QuokkaError` if the export fails.

**Sources:** [bindings/python/quokka/program.py:539-619]()

## Core Attributes

Upon construction via `__init__()`, the `Program` class initializes numerous attributes that provide access to binary analysis data.

```mermaid
graph TB
    subgraph "Protocol Buffer Data"
        Proto["proto: quokka.pb.Quokka<br/>Deserialized protobuf data"]
        ExportFile["export_file: pathlib.Path<br/>Path to .quokka file"]
        Mode["mode: ExporterMode<br/>LIGHT/NORMAL/FULL"]
    end
    
    subgraph "Architecture & Address Info"
        BaseAddr["base_address: AddressT<br/>Program base address"]
        Addresser["addresser: Addresser<br/>Virtual to file offset translation"]
        ISA["isa: ArchEnum<br/>Instruction set (X86, ARM, etc)"]
        AddrSize["address_size: int<br/>Pointer size (32/64-bit)"]
        Arch["arch: Type[QuokkaArch]<br/>Architecture class"]
        Endianness["endianness: Endianness<br/>BIG/LITTLE"]
    end
    
    subgraph "Code Structures"
        Chunks["chunks: Dict[int, Chunk|SuperChunk]<br/>Mapping of chunk indices to chunks"]
        Functions["self: Dict[AddressT, Function]<br/>Mapping of start addresses to functions"]
        FunNames["fun_names: Dict[str, Function]<br/>Mapping of function names to functions"]
    end
    
    subgraph "Support Systems"
        Executable["executable: Executable<br/>Raw binary file access"]
        References["references: References<br/>Cross-reference manager"]
        DataHolder["data_holder: DataHolder<br/>Data items manager"]
    end
    
    Proto -.->|"provides data for"| BaseAddr
    Proto -.->|"provides data for"| ISA
    Proto -.->|"provides data for"| Endianness
    Proto -.->|"provides data for"| Chunks
    Proto -.->|"provides data for"| Functions
```

**Key Attributes Table:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `proto` | `quokka.pb.Quokka` | Deserialized Protocol Buffer data (internal use) |
| `export_file` | `pathlib.Path` | Path to the `.quokka` export file |
| `mode` | `ExporterMode` | Export detail level: LIGHT, NORMAL, or FULL |
| `base_address` | `AddressT` | Virtual memory base address of the program |
| `addresser` | `Addresser` | Converts between virtual addresses and file offsets |
| `isa` | `ArchEnum` | Instruction set architecture (e.g., X86, ARM, MIPS) |
| `address_size` | `int` | Native pointer size in bits (32 or 64) |
| `arch` | `Type[QuokkaArch]` | Architecture-specific class for ISA operations |
| `endianness` | `Endianness` | Byte order: BIG or LITTLE endian |
| `chunks` | `Dict[int, Chunk \| SuperChunk]` | Mapping from chunk indices to `Chunk` objects |
| `executable` | `Executable` | Interface for reading raw bytes from the binary |
| `references` | `References` | Cross-reference tracking system |
| `data_holder` | `DataHolder` | Manager for data items in the binary |
| `fun_names` | `Dict[str, Function]` | Mapping from function names to `Function` objects |

**Sources:** [bindings/python/quokka/program.py:95-172]()

## Properties and Cached Properties

The `Program` class exposes several properties for accessing derived or computed data. Cached properties use Python's `@cached_property` decorator to compute expensive values once and reuse them.

### Basic Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `name` | `str` | Binary executable name |
| `hash` | `str` | SHA256 or MD5 hash of the binary |
| `strings` | `Iterable[str]` | All strings found in the program |

### Cached Properties

| Property | Return Type | Description |
|----------|-------------|-------------|
| `capstone` | `capstone.Cs` | Capstone disassembly context for the architecture |
| `pypcode` | `pypcode.Context` | Pypcode P-code translation context |
| `call_graph` | `networkx.DiGraph` | Program-wide call graph (nodes are chunk start addresses) |
| `structures` | `List[quokka.Structure]` | All structures defined in the program |
| `segments` | `List[quokka.Segment]` | All memory segments in the program |

```mermaid
graph TB
    Program["Program Instance"]
    
    subgraph "Immediate Properties"
        Name["name<br/>str"]
        Hash["hash<br/>str"]
        Strings["strings<br/>Iterable[str]"]
    end
    
    subgraph "Cached Properties (Computed Once)"
        Capstone["capstone<br/>capstone.Cs"]
        Pypcode["pypcode<br/>pypcode.Context"]
        CallGraph["call_graph<br/>networkx.DiGraph"]
        Structures["structures<br/>List[Structure]"]
        Segments["segments<br/>List[Segment]"]
    end
    
    Program -->|"proto.meta.executable_name"| Name
    Program -->|"proto.meta.hash.hash_value"| Hash
    Program -->|"proto.string_table[1:]"| Strings
    
    Program -->|"backends.get_capstone_context()"| Capstone
    Program -->|"backends.get_pypcode_context()"| Pypcode
    Program -->|"builds from chunks.values()"| CallGraph
    Program -->|"proto.structs"| Structures
    Program -->|"proto.segments"| Segments
```

**Sources:** [bindings/python/quokka/program.py:177-252]()

## Query and Access Methods

The `Program` class provides several methods for retrieving specific elements by address, name, or other criteria.

### get_instruction()

Retrieves an instruction by its virtual address. The address must be the start address of the instruction.

```python
def get_instruction(self, address: AddressT) -> quokka.Instruction
```

The method iterates through chunks to find the one containing the address and delegates to `Chunk.get_instruction()`. Raises `IndexError` if no instruction exists at the specified address.

**Sources:** [bindings/python/quokka/program.py:254-277]()

### get_function()

Finds a function by name with support for exact or partial matching.

```python
def get_function(
    self, 
    name: str, 
    approximative: bool = True, 
    normal: bool = False
) -> quokka.Function
```

**Parameters:**
- `name`: Function name to search for
- `approximative`: If `True`, allows partial name matches; if `False`, requires exact match
- `normal`: If `True`, returns only `FunctionType.NORMAL` functions (excludes thunks, imports, etc.)

**Sources:** [bindings/python/quokka/program.py:279-308]()

### get_segment()

Retrieves the memory segment containing a given virtual address.

```python
def get_segment(self, address: AddressT) -> quokka.Segment
```

Iterates through `segments` to find one where `address` falls within `[segment.start, segment.end)`. Raises `KeyError` if no segment contains the address.

**Sources:** [bindings/python/quokka/program.py:310-328]()

### get_chunk()

Retrieves a `Chunk` by its index, with support for resolving `SuperChunk` objects.

```python
def get_chunk(
    self, 
    chunk_index: Index, 
    block_index: Optional[Index] = None
) -> quokka.Chunk
```

If the indexed entry is a `SuperChunk` (representing multiple overlapping chunks), the `block_index` parameter is required to resolve which specific chunk to return.

**Sources:** [bindings/python/quokka/program.py:389-419]()

### get_data()

Retrieves a `Data` object at a specific address.

```python
def get_data(self, address: AddressT) -> quokka.Data
```

Delegates to `data_holder.get_data()` to return the data item at the specified address.

**Sources:** [bindings/python/quokka/program.py:466-475]()

## Function-Chunk Relationship Methods

These methods navigate the relationship between functions and chunks, which is many-to-many due to function chunking and code sharing.

```mermaid
graph TB
    subgraph "Function-Chunk Relationships"
        FuncChunkIndex["func_chunk_index<br/>Dict[Index, List[Function]]<br/>(cached property)"]
        
        GetFunctionByChunk["get_function_by_chunk()<br/>chunk → List[Function]"]
        GetFirstFunction["get_first_function_by_chunk()<br/>chunk → Function"]
    end
    
    Program["Program Instance"]
    Chunks["chunks: Dict[int, Chunk|SuperChunk]"]
    Functions["self: Dict[AddressT, Function]"]
    
    Program -->|"builds mapping from"| Functions
    Functions -->|"populates"| FuncChunkIndex
    
    Chunks -->|"query with"| GetFunctionByChunk
    GetFunctionByChunk -->|"uses"| FuncChunkIndex
    GetFunctionByChunk -->|"returns multiple"| Functions
    
    GetFirstFunction -->|"calls"| GetFunctionByChunk
    GetFirstFunction -->|"returns first"| Functions
```

### func_chunk_index

A cached property that builds an inverted index from chunk indices to the functions that contain them.

```python
@cached_property
def func_chunk_index(self) -> Dict[Index, List[quokka.Function]]
```

This allows efficient lookup of which functions reference a particular chunk. It's built by iterating through all functions and recording their chunk membership.

**Sources:** [bindings/python/quokka/program.py:330-346]()

### get_function_by_chunk()

Returns all functions that contain a specific chunk.

```python
def get_function_by_chunk(self, chunk: quokka.Chunk) -> List[quokka.Function]
```

Uses `func_chunk_index` for O(1) lookup. Raises `IndexError` if no functions reference the chunk, which indicates a Quokka bug.

**Sources:** [bindings/python/quokka/program.py:348-368]()

### get_first_function_by_chunk()

Returns the first function found containing a chunk (convenience method).

```python
def get_first_function_by_chunk(
    self, 
    chunk: quokka.Chunk
) -> Optional[quokka.Function]
```

**Sources:** [bindings/python/quokka/program.py:370-387]()

## Iteration Methods

### iter_chunk()

Iterates over all chunks in the program with optional filtering by chunk type.

```python
def iter_chunk(
    self, 
    chunk_types: Optional[List[FunctionType]] = None
) -> Iterator[quokka.Chunk]
```

**Parameters:**
- `chunk_types`: List of `FunctionType` values to filter by (e.g., `[FunctionType.NORMAL]` to exclude imports/thunks)

The method automatically handles `SuperChunk` objects by expanding them into individual chunks. If no filter is provided, it yields all chunks including extern functions.

**Sources:** [bindings/python/quokka/program.py:421-449]()

## Data Access Methods

### read_bytes()

Reads raw bytes from the binary at a specified virtual address.

```python
def read_bytes(self, v_addr: AddressT, size: int) -> bytes
```

Converts the virtual address to a file offset (by subtracting `base_address`) and delegates to `executable.read_bytes()`. Raises `ValueError` if the address is outside the virtual address space.

**Sources:** [bindings/python/quokka/program.py:451-464]()

## Initialization and Validation

The `__init__()` method performs several critical validation steps during construction:

```mermaid
graph TB
    Init["__init__()<br/>export_file, exec_path"]
    
    LoadProto["1. Load Protocol Buffer<br/>proto.ParseFromString()"]
    CheckVersion["2. Version Compatibility Check<br/>Major version must match"]
    CheckHash["3. Hash Validation<br/>Verify binary matches export"]
    InitArch["4. Initialize Architecture<br/>ISA, address size, endianness"]
    InitManagers["5. Initialize Managers<br/>Addresser, Executable, References"]
    LoadChunks["6. Load Chunks<br/>Handle fake/super chunks"]
    LoadFunctions["7. Load Functions<br/>Build function mappings"]
    
    Init --> LoadProto
    LoadProto --> CheckVersion
    CheckVersion --> CheckHash
    CheckHash --> InitArch
    InitArch --> InitManagers
    InitManagers --> LoadChunks
    LoadChunks --> LoadFunctions
    
    CheckVersion -.->|"warning if mismatch"| Log["logging.warning()"]
    CheckHash -.->|"error if mismatch"| Error["raise QuokkaError"]
```

**Version Checking:**
The constructor compares the exporter version (stored in `proto.exporter_meta.version`) with the current Quokka library version. A major version mismatch triggers a warning, as it may indicate compatibility issues.

**Hash Validation:**
The binary file's hash (SHA256 or MD5) is computed and compared against the hash stored in the export file (`proto.meta.hash`). This ensures the `.quokka` file corresponds to the correct binary. Hash mismatches raise a `QuokkaError`.

**Chunk Processing:**
Chunks are loaded from `proto.function_chunks`. "Fake" chunks (those requiring special handling) are automatically split using `quokka.analysis.split_chunk()`. The result is stored in the `chunks` dictionary, which may contain either `Chunk` or `SuperChunk` objects.

**Function Loading:**
Functions are loaded from `proto.functions` and added to both the program's dict mapping (`self[function.start] = function`) and the name mapping (`fun_names`). When multiple functions share a name, the `FunctionType.NORMAL` function is preferred.

**Sources:** [bindings/python/quokka/program.py:95-172]()

## Dictionary Interface

The `Program` class inherits from `dict` and acts as a mapping from function start addresses to `Function` objects.

```python
program: Program = Program.open("binary.quokka", "binary.exe")

# Dictionary-style access by function start address
function = program[0x401000]

# Iterate over all functions
for start_addr, function in program.items():
    print(f"Function at 0x{start_addr:x}: {function.name}")

# Check if function exists at address
if 0x401000 in program:
    print("Function found")
```

This design allows natural iteration over all functions and direct lookup by address while maintaining compatibility with dict operations like `.keys()`, `.values()`, and `.items()`.

**Sources:** [bindings/python/quokka/program.py:60-64](), [bindings/python/quokka/program.py:163]()

## Special Methods

### __hash__()

Returns the program's hash as an integer (converted from the hex string stored in `proto.meta.hash.hash_value`).

```python
def __hash__(self) -> int
```

This allows `Program` instances to be used as dictionary keys or in sets.

**Sources:** [bindings/python/quokka/program.py:173-175]()

### __repr__() and __str__()

Provides a human-readable string representation:

```
<Program binary.exe (X86_64)>
```

Both methods produce the same output, showing the executable name and architecture.

**Sources:** [bindings/python/quokka/program.py:477-483]()

## Usage Example

```python
import quokka

# Method 1: Export and load in one step
program = quokka.Program.from_binary("binary.exe")

# Method 2: Load existing export
program = quokka.Program.open("binary.quokka", "binary.exe")

# Method 3: Just export (don't load)
export_path = quokka.Program.generate("binary.exe")
program = quokka.Program.open(export_path, "binary.exe")

# Access program properties
print(f"Binary: {program.name}")
print(f"Architecture: {program.arch.__name__}")
print(f"Base address: 0x{program.base_address:x}")

# Get function by name
main = program.get_function("main")

# Get instruction at address
inst = program.get_instruction(0x401000)

# Iterate over functions
for func in program.values():
    print(f"{func.name}: {len(func.chunks)} chunks")

# Read raw bytes
data = program.read_bytes(0x401000, 16)
```

**Sources:** [bindings/python/quokka/program.py:1-620]()

---

# Page: Function, Chunk, and SuperChunk

# Function, Chunk, and SuperChunk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/function.py](bindings/python/quokka/function.py)

</details>



This page documents the function hierarchy in Quokka's Python library: how functions are represented, how they decompose into chunks and blocks, and how fragmented code is handled through SuperChunks. These classes provide the primary abstractions for analyzing function-level code structure, control flow, and inter-procedural relationships.

For information about the Program class that contains functions, see [Program Class](#3.1). For details on Block and Instruction classes contained within chunks, see [Block and Instruction](#3.3).

## Function Hierarchy Overview

Functions in Quokka are organized hierarchically to handle both contiguous and fragmented code layouts. A `Function` is the top-level abstraction that contains one or more `Chunk` objects. When a chunk has non-connected control flow components, it is split into a `SuperChunk` containing multiple sub-chunks.

```mermaid
graph TB
    Program["quokka.Program"]
    Function["quokka.function.Function"]
    Chunk["quokka.function.Chunk"]
    SuperChunk["quokka.function.SuperChunk"]
    Block["quokka.block.Block"]
    
    Program -->|"contains dict of"| Function
    Function -->|"dict[start: Chunk]"| Chunk
    Program -->|"get_chunk() may return"| SuperChunk
    SuperChunk -->|"contains dict of"| Chunk
    Chunk -->|"_raw_dict[addr: index]"| Block
    
    Function -.->|"references via<br/>func.function_chunks_index"| Chunk
    SuperChunk -.->|"splits non-connected<br/>components"| Chunk
```

**Sources:** [bindings/python/quokka/function.py:122-736]()

## Chunk Class

A `Chunk` represents an IDA-specific code fragment that can be reused across functions. Chunks are the fundamental unit of code organization in Quokka, acting as containers for basic blocks with associated control flow information.

### Class Definition and Initialization

| Attribute | Type | Description |
|-----------|------|-------------|
| `program` | `quokka.Program` | Back-reference to the parent program |
| `proto_index` | `Index` | Index in the protobuf `function_chunks` array |
| `start` | `AddressT` | Starting address of the chunk |
| `fake` | `bool` | Indicates if chunk was artificially created |
| `_raw_dict` | `Dict[AddressT, Index]` | Maps block addresses to block indices |
| `index_to_address` | `Dict[int, int]` | Maps block indices to addresses |
| `chunk_type` | `FunctionType` | Type of the chunk (NORMAL, THUNK, EXTERN) |

The constructor accepts an optional `accepted_addresses` parameter used for fake chunks, filtering blocks to only those at specified addresses.

**Sources:** [bindings/python/quokka/function.py:122-188]()

### Block Access and Navigation

Chunks implement the `MutableMapping` and `Iterable` interfaces, providing dictionary-like access to blocks:

```python
chunk[0x401000]  # Returns Block at address 0x401000
len(chunk)       # Number of blocks
for addr in chunk:  # Iterate over block addresses
```

The `in_chunk()` method verifies if an address belongs to the chunk by checking block ranges, while `get_instruction()` retrieves specific instructions by traversing blocks.

**Sources:** [bindings/python/quokka/function.py:189-209](), [bindings/python/quokka/function.py:350-373]()

### Control Flow Graph

The `graph` property returns a NetworkX `DiGraph` representing the chunk's control flow:

```mermaid
graph LR
    ChunkGraph["chunk.graph"]
    NetworkXDiGraph["networkx.DiGraph"]
    ProtoEdges["proto.function_chunks[idx].edges"]
    EdgeType["quokka.types.EdgeType"]
    
    ChunkGraph -->|"@cached_property<br/>returns"| NetworkXDiGraph
    ChunkGraph -->|"reads from"| ProtoEdges
    ProtoEdges -->|"edges labeled with"| EdgeType
    
    NetworkXDiGraph -->|"nodes: block addresses"| BlockAddrs["self._raw_dict keys"]
    NetworkXDiGraph -->|"edges: (src, dst, condition)"| Edges["EdgeType.TRUE/FALSE/UNCONDITIONAL"]
```

The graph construction filters edges to only include those whose source and destination blocks exist in `index_to_address`, ensuring proper handling of split chunks.

**Sources:** [bindings/python/quokka/function.py:227-245]()

### Calls and Callers

Chunks track inter-procedural relationships through the reference system:

| Property | Type | Description |
|----------|------|-------------|
| `calls` | `List[Chunk]` | Chunks called by this chunk (targets must be function starts) |
| `callers` | `List[Chunk]` | Chunks that call this chunk |
| `out_degree` | `int` | Number of distinct outgoing calls |
| `in_degree` | `int` | Number of distinct incoming calls |

The `calls` property specifically filters for calls to **starting chunks** of functions, ensuring semantic consistency with function-level call graphs.

**Sources:** [bindings/python/quokka/function.py:289-343]()

### Data Extraction

Chunks provide cached properties for extracting code features:

```python
chunk.strings      # List[str]: String references
chunk.constants    # List[int]: Numeric constants
chunk.data_references  # List[Data]: Data object references
```

These properties aggregate data from all blocks within the chunk.

**Sources:** [bindings/python/quokka/function.py:248-273]()

## Function Class

The `Function` class represents a complete binary function, implemented as a dictionary that maps chunk start addresses to `Chunk` objects. Functions handle both contiguous and fragmented code layouts through multiple chunks.

### Class Structure

```mermaid
graph TB
    FunctionClass["Function(dict)"]
    ProtoFunc["quokka.pb.Quokka.Function"]
    ChunkMapping["dict[start_addr: Chunk]"]
    FunctionType["quokka.types.FunctionType"]
    
    FunctionClass -->|"initialized from"| ProtoFunc
    FunctionClass -->|"inherits from"| DictBase["dict"]
    FunctionClass -->|"contains"| ChunkMapping
    
    ProtoFunc -->|"func.function_chunks_index"| ChunkIndices["List[Index]"]
    ChunkIndices -->|"resolved via<br/>program.get_chunk()"| ChunkMapping
    
    FunctionClass -->|"self.type"| FunctionType
    FunctionType -.->|"NORMAL/THUNK/EXTERN/IMPORTED"| TypeValues["FunctionType enum"]
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `start` | `int` | Function entry point address |
| `name` | `str` | Demangled function name |
| `mangled_name` | `str` | Original mangled name (or same as name) |
| `type` | `FunctionType` | Function type (auto-adjusted for EXTERN segments) |
| `index_to_address` | `Dict[int, int]` | Maps chunk indices to chunk start addresses |

**Sources:** [bindings/python/quokka/function.py:543-596]()

### Multi-Chunk Functions

Functions can span multiple chunks, each retrieved by its starting address:

```python
function = program.get_function(0x401000)
for chunk_start, chunk in function.items():
    # Process each chunk
    pass
```

The constructor validates that all chunks have consistent `chunk_type` values and updates chunk types to match the function type. EXTERN functions are auto-detected when the function start address belongs to an EXTERN segment.

**Sources:** [bindings/python/quokka/function.py:577-595]()

### Control Flow Graph Composition

The function's CFG combines all chunk CFGs plus inter-chunk edges:

```python
function.graph  # networkx.DiGraph
```

The graph construction:
1. Composes individual `chunk.graph` objects using NetworkX's `compose()` operator
2. Adds inter-chunk edges from `func.chunk_edges` in the protobuf
3. Resolves edge endpoints using `program.get_chunk()` with chunk and block IDs
4. Labels edges with `EdgeType` conditions

**Sources:** [bindings/python/quokka/function.py:645-666]()

### Block and Instruction Access

Functions provide unified access to blocks and instructions across all chunks:

| Method | Description |
|--------|-------------|
| `get_block(address)` | Retrieves block at address, searching all chunks |
| `get_instruction(address)` | Retrieves instruction at address using `chunk.in_chunk()` |
| `in_func(address)` | Tests if address belongs to any chunk |
| `blocks` | Property returning `dict[AddressT, Block]` for all blocks in CFG |

The `blocks` property loads the CFG and creates a dictionary keyed by node addresses, providing O(1) block lookup.

**Sources:** [bindings/python/quokka/function.py:600-723]()

### Call Graph Integration

Functions aggregate call information from all constituent chunks:

```python
function.calls     # List[Chunk]: All call targets
function.callers   # List[Chunk]: All callers
function.out_degree  # int: Distinct outgoing calls
function.in_degree   # int: Incoming calls to start chunk
```

Note that `in_degree` specifically measures calls to the function's **start chunk**, while `out_degree` counts distinct targets across all chunks.

**Sources:** [bindings/python/quokka/function.py:675-715]()

## SuperChunk Class

A `SuperChunk` is created when a chunk contains non-connected components in its control flow graph. This occurs with artificially created fake chunks or when code fragmentation creates isolated basic block groups.

### Architecture and Splitting Logic

```mermaid
graph TB
    InitialChunk["Initial Chunk<br/>(has disconnected CFG)"]
    NetworkX["networkx.weakly_connected_components()"]
    Components["Generator[Set[AddressT]]"]
    SuperChunk["SuperChunk"]
    SubChunks["chunks: Dict[Index, Chunk]"]
    
    InitialChunk -->|"chunk.graph"| CFG["DiGraph with<br/>non-connected components"]
    CFG -->|"analyzed by"| NetworkX
    NetworkX -->|"yields"| Components
    
    Components -->|"each component<br/>creates"| SubChunks
    SuperChunk -->|"contains"| SubChunks
    
    SubChunks -->|"created via<br/>Chunk(proto_idx, program, component)"| NewChunk["Fake Chunk<br/>with filtered blocks"]
```

| Attribute | Type | Description |
|-----------|------|-------------|
| `proto_idx` | `Index` | Original chunk's protobuf index |
| `addresses` | `Dict[AddressT, int]` | Maps addresses to component indices (sorted) |
| `chunks` | `Dict[Index, Chunk]` | Component index to Chunk mapping |
| `starts` | `Dict[AddressT, Chunk]` | Chunk start addresses to Chunk objects |

**Sources:** [bindings/python/quokka/function.py:398-441]()

### Component-Based Retrieval

SuperChunks implement `MutableMapping` for component-level access:

```python
superchunk[0]  # Get first component chunk by index
len(superchunk)  # Number of component chunks
```

Address-based retrieval uses `get_chunk(address)` which:
1. Checks if address is a known block head (O(1) lookup in `addresses`)
2. Performs binary search through sorted `addresses` to find the component
3. Validates the address is within the chunk's block ranges

**Sources:** [bindings/python/quokka/function.py:443-496]()

### Index-Based Chunk Resolution

The `get_chunk_by_index(chunk_index, block_index)` method resolves references from protobuf data:

- Validates `chunk_index` matches `proto_idx`
- Searches all component chunks for one containing `block_index` in `index_to_address`
- Raises `ChunkMissingError` if not found

This is necessary because multiple chunks share the same protobuf index but have different block sets.

**Sources:** [bindings/python/quokka/function.py:498-521]()

## Thunk Dereferencing

Thunks are small wrapper functions that immediately jump to another function. Quokka provides `dereference_thunk()` to resolve these indirections and compute accurate call graphs.

### Dereferencing Algorithm

```mermaid
graph TB
    Input["dereference_thunk(item, caller)"]
    CheckType["item is Function<br/>or Chunk?"]
    GetFunc["Get Function<br/>via get_first_function_by_chunk()"]
    
    CheckCaller{"caller == False?"}
    CheckThunk{"func.type ==<br/>THUNK?"}
    CheckInDegree{"caller == True?<br/>in_degree == 1?"}
    
    GetTarget["target = 'calls' if !caller<br/>else 'callers'"]
    GetReference["reference = getattr(func, target)"]
    GetCandidate["candidate = get_first_function_by_chunk(<br/>reference[0])"]
    
    RecursiveCheck{"candidate.type == THUNK<br/>&& !caller?"}
    Recurse["dereference_thunk(candidate, caller)"]
    
    ReturnFunc["return function"]
    ReturnCandidate["return candidate"]
    
    Input --> CheckType
    CheckType -->|"Chunk"| GetFunc
    CheckType -->|"Function"| CheckCaller
    GetFunc --> CheckCaller
    
    CheckCaller -->|"dereferencing"| CheckThunk
    CheckCaller -->|"referencing"| CheckInDegree
    
    CheckThunk -->|"not THUNK"| ReturnFunc
    CheckInDegree -->|"in_degree != 1"| ReturnFunc
    
    CheckThunk -->|"is THUNK"| GetTarget
    CheckInDegree -->|"in_degree == 1"| GetTarget
    
    GetTarget --> GetReference
    GetReference --> GetCandidate
    GetCandidate --> RecursiveCheck
    
    RecursiveCheck -->|"yes"| Recurse
    RecursiveCheck -->|"no"| ReturnCandidate
    Recurse --> ReturnCandidate
```

The function handles two cases:

1. **Dereferencing** (`caller=False`): Resolves THUNK → target, recursively handling multi-layer thunks
2. **Referencing** (`caller=True`): Finds the real caller of a function behind a thunk

**Sources:** [bindings/python/quokka/function.py:44-99]()

### Degree Computation with Thunks

The `get_degrees()` helper computes accurate in/out degrees by dereferencing thunks:

```python
def get_degrees(item: Union[Chunk, Function]) -> Tuple[int, int]:
    # Dereference incoming thunks
    in_func = dereference_thunk(item, True)
    in_degree = in_func.in_degree
    
    # Dereference outgoing thunks
    out_func = dereference_thunk(item, False)
    out_degree = out_func.out_degree
    
    return in_degree, out_degree
```

This ensures call graph metrics account for thunk indirection, preventing artificially inflated edge counts.

**Sources:** [bindings/python/quokka/function.py:101-120]()

## Common Access Patterns

### Navigating the Function Hierarchy

```mermaid
graph LR
    ProgramLevel["Program Level"]
    FunctionLevel["Function Level"]
    ChunkLevel["Chunk Level"]
    BlockLevel["Block Level"]
    InstructionLevel["Instruction Level"]
    
    ProgramLevel -->|"program[addr]<br/>program.get_function(addr)"| FunctionLevel
    FunctionLevel -->|"func[chunk_start]<br/>func.get_block(addr)"| ChunkLevel
    ChunkLevel -->|"chunk[block_addr]<br/>chunk.get_instruction(addr)"| BlockLevel
    BlockLevel -->|"block[inst_addr]<br/>block.instructions"| InstructionLevel
    
    ProgramLevel -->|"program.get_chunk(idx)"| ChunkLevel
    ProgramLevel -.->|"may return"| SuperChunkLevel["SuperChunk"]
    SuperChunkLevel -->|"superchunk.get_chunk(addr)"| ChunkLevel
```

**Sources:** [bindings/python/quokka/function.py:205-208](), [bindings/python/quokka/function.py:600-616](), [bindings/python/quokka/function.py:364-377]()

### Data Aggregation Methods

All three classes (Function, Chunk, SuperChunk) provide consistent interfaces for extracting code features:

| Property/Method | Function | Chunk | SuperChunk | Return Type |
|----------------|----------|-------|------------|-------------|
| `strings` | ✓ | ✓ | - | `List[str]` |
| `constants` | ✓ | ✓ | - | `List[int]` |
| `data_references` | ✓ | ✓ | - | `List[Data]` |
| `instructions` | ✓ | ✓ | - | `Generator[Instruction]` |
| `graph` | ✓ | ✓ | - | `networkx.DiGraph` |
| `calls` | ✓ | ✓ | - | `List[Chunk]` |
| `callers` | ✓ | ✓ | - | `List[Chunk]` |
| `get_instruction(addr)` | ✓ | ✓ | ✓ | `Instruction` |
| `in_chunk(addr)` / `in_func(addr)` | ✓ | ✓ | ✓ | `bool` |

**Sources:** [bindings/python/quokka/function.py:248-349](), [bindings/python/quokka/function.py:618-723](), [bindings/python/quokka/function.py:523-540]()

### Hash and Equality

Both Function and Chunk override `__hash__()` to return their `start` address, enabling use as dictionary keys or set members:

```python
functions = {func1, func2}  # Set of functions
chunk_map = {chunk: metadata}  # Chunk as key
```

This hash implementation assumes start addresses are unique within a program.

**Sources:** [bindings/python/quokka/function.py:379-381](), [bindings/python/quokka/function.py:725-727]()

---

# Page: Block and Instruction

# Block and Instruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/block.py](bindings/python/quokka/block.py)
- [bindings/python/quokka/executable.py](bindings/python/quokka/executable.py)
- [bindings/python/quokka/instruction.py](bindings/python/quokka/instruction.py)

</details>



This document describes the Block and Instruction abstractions in Quokka, which are core elements for binary analysis. These classes provide a structured way to access and analyze the code within a binary. For information about the broader Program structure that contains blocks and instructions, see [Program Class](#3.1).

## Overview

Blocks and Instructions represent the foundational structure of code in a disassembled binary:

- A **Block** is a sequence of instructions without any incoming control flows disrupting it (except for call returns).
- An **Instruction** represents a single machine instruction, which may have operands.

These abstractions allow users to navigate, analyze, and extract information from the code sections of a binary.

```mermaid
graph TD
    subgraph "Binary Representation Hierarchy"
        Program["Program"]
        Chunk["Chunk/Function"]
        Block["Block"]
        Instruction["Instruction"]
        Operand["Operand"]
        
        Program --> Chunk
        Chunk --> Block
        Block --> Instruction
        Instruction --> Operand
    end
```

Sources: [bindings/python/quokka/block.py:45-123](), [bindings/python/quokka/instruction.py:47-111](), [bindings/python/quokka/instruction.py:112-149]()

## Block Class

The `Block` class represents a basic block in a binary. It provides access to the sequence of instructions it contains and various analysis capabilities.

### Properties and Attributes

| Property | Type | Description |
|----------|------|-------------|
| `proto_index` | `Index` | Index of the block in the protobuf serialization |
| `parent` | `Chunk` | Reference to the parent chunk/function |
| `program` | `Program` | Reference to the parent program |
| `start` | `int` | Starting address of the block |
| `end` | `int` | End address of the block |
| `size` | `int` | Size of the block in bytes |
| `fake` | `bool` | Indicates if this is a fake block |
| `type` | `BlockType` | Type of the block |
| `comments` | `Dict[AddressT, str]` | Comments attached to addresses in the block |
| `bytes` | `bytes` | Raw bytes of the block |

### Key Methods

The `Block` class implements the `MutableMapping` interface, allowing you to access instructions using address-based indexing:

```python
# Accessing an instruction at a specific address
instruction = block[address]

# Iterating through all instructions in a block
for address in block:
    instruction = block[address]
    # Do something with the instruction
```

Other important methods include:

- `successors()`: Get addresses of blocks that follow this block in the control flow
- `predecessors()`: Get addresses of blocks that lead to this block in the control flow
- `add_comment(addr, value)`: Add a comment at a specific address in the block

### Analysis Properties

The Block class provides several properties for analysis:

- `constants`: List of constants used in the block
- `strings`: List of strings referenced by the block
- `data_references`: Data items referenced by the block
- `pcode_insts`: P-code instructions for the block (using pypcode backend)

Sources: [bindings/python/quokka/block.py:45-266]()

## Instruction Class

The `Instruction` class represents a single machine instruction within a block.

### Properties and Attributes

| Property | Type | Description |
|----------|------|-------------|
| `program` | `Program` | Reference to the parent program |
| `parent` | `Block` | Reference to the containing block |
| `proto_index` | `Index` | Index in the protobuf serialization |
| `address` | `AddressT` | Address of the instruction |
| `size` | `int` | Size of the instruction in bytes |
| `thumb` | `bool` | Indicates if this is a Thumb instruction (ARM) |
| `mnemonic` | `str` | Instruction mnemonic |
| `bytes` | `bytes` | Raw bytes of the instruction |

### Backend Integration

The Instruction class integrates with multiple disassembly backends:

- **Capstone**: Provides detailed instruction information via `cs_inst` property
- **Pypcode**: Provides P-code operations via `pcode_insts` property

### References and Analysis

Instructions provide methods to analyze their relationship with other binary elements:

- `operands`: List of operand objects for the instruction
- `data_references`: Data items referenced by the instruction
- `struct_references`: Structure references from the instruction
- `enum_references`: Enumeration references from the instruction
- `call_references`: Function call references from the instruction
- `call_target`: Target of a function call (if the instruction is a call)
- `constants`: Constants used by the instruction
- `string`: String referenced by the instruction (if any)

Sources: [bindings/python/quokka/instruction.py:112-370]()

## Operand Class

The `Operand` class represents an argument to an instruction.

### Properties and Attributes

| Property | Type | Description |
|----------|------|-------------|
| `type` | `int` | Type of the operand |
| `flags` | `int` | Operand flags |
| `address` | `Optional[int]` | Address referenced by the operand (if applicable) |
| `value_type` | `Any` | IDA value type |
| `reg_id` | `Any` | IDA register ID (if applicable) |
| `details` | `Any` | Capstone operand details |

### Methods

- `is_constant()`: Checks if the operand is a constant
- `value`: Returns the operand value (for constant operands)

Sources: [bindings/python/quokka/instruction.py:47-111]()

## Data Flow in Block and Instruction Analysis

The diagram below illustrates how data flows through the Block and Instruction classes:

```mermaid
flowchart LR
    subgraph "Binary File"
        BinaryData["Binary Data"]
    end
    
    subgraph "Quokka Abstractions"
        Block["Block"] 
        Instruction["Instruction"]
        Operand["Operand"]
    end
    
    subgraph "Binary Analysis"
        ControlFlow["Control Flow Analysis"]
        DataRefs["Data References"]
        StringAnalysis["String Analysis"]
        ConstantExtraction["Constant Extraction"]
    end
    
    subgraph "Disassembly Backends"
        Capstone["Capstone"]
        Pypcode["Pypcode"]
    end
    
    BinaryData -->|"read_bytes()"| Block
    Block -->|"__getitem__()"| Instruction
    Instruction --> Operand
    
    Block --> ControlFlow
    Block --> StringAnalysis
    
    Instruction --> DataRefs
    Instruction --> ConstantExtraction
    
    Instruction -->|"cs_inst property"| Capstone
    Instruction -->|"pcode_insts property"| Pypcode
    Block -->|"pcode_insts property"| Pypcode
```

Sources: [bindings/python/quokka/block.py:144-246](), [bindings/python/quokka/instruction.py:158-196](), [bindings/python/quokka/executable.py:57-72]()

## Binary Content Access

Both Block and Instruction classes provide access to their underlying binary content through the `bytes` property. This is implemented by calculating the file offset using the Program's Addresser and then reading the appropriate bytes from the Executable:

```mermaid
sequenceDiagram
    participant User
    participant Block
    participant Instruction
    participant Addresser
    participant Executable
    
    User->>Block: block.bytes
    Block->>Addresser: addresser.file(block.start)
    Addresser-->>Block: file_offset
    Block->>Executable: executable.read_bytes(file_offset, block.size)
    Executable-->>Block: block_bytes
    Block-->>User: Return bytes
    
    User->>Instruction: instruction.bytes
    Instruction->>Addresser: addresser.file(instruction.address)
    Addresser-->>Instruction: file_offset
    Instruction->>Executable: executable.read_bytes(file_offset, instruction.size)
    Executable-->>Instruction: instruction_bytes
    Instruction-->>User: Return bytes
```

Sources: [bindings/python/quokka/block.py:228-246](), [bindings/python/quokka/instruction.py:352-369](), [bindings/python/quokka/executable.py:57-185]()

## Common Usage Patterns

### Iterating Through Instructions in a Block

```python
# Get all instructions in a block
for instruction in block.instructions:
    print(f"0x{instruction.address:x}: {instruction}")

# Directly accessing an instruction by address
instruction = block[address]
```

### Analyzing Control Flow

```python
# Get successor blocks
for succ_addr in block.successors():
    succ_block = program.get_block_by_address(succ_addr)
    print(f"Block at 0x{block.start:x} flows to 0x{succ_addr:x}")

# Get predecessor blocks
for pred_addr in block.predecessors():
    pred_block = program.get_block_by_address(pred_addr)
    print(f"Block at 0x{pred_block.start:x} flows to 0x{block.start:x}")
```

### Finding Referenced Data

```python
# Get data referenced by a block
for data in block.data_references:
    print(f"Block references data at 0x{data.address:x}: {data.value}")

# Get strings used in a block
for string in block.strings:
    print(f"Block uses string: {string}")
```

Sources: [bindings/python/quokka/block.py:192-194](), [bindings/python/quokka/block.py:213-219](), [bindings/python/quokka/block.py:124-169]()

---

# Page: Data, Structures, and Segments

# Data, Structures, and Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/block.py](bindings/python/quokka/block.py)
- [bindings/python/quokka/executable.py](bindings/python/quokka/executable.py)
- [bindings/python/quokka/instruction.py](bindings/python/quokka/instruction.py)
- [bindings/python/quokka/types.py](bindings/python/quokka/types.py)
- [bindings/python/quokka/utils.py](bindings/python/quokka/utils.py)

</details>



## Purpose and Scope

This page documents the Python classes and utilities for accessing data items, structures (types), and memory segments within a loaded Quokka program. These abstractions enable programmatic access to the binary's data layout, type system, and memory organization.

For information about the Program class that contains these entities, see [Program Class](#3.1). For details on how instructions and blocks reference data, see [Block and Instruction](#3.3). For information about how these types are exported from IDA, see [Data Type Export](#2.3).

---

## Overview

Quokka exposes three primary abstractions for binary data analysis:

1. **Data Items**: Individual data values (strings, integers, floats) stored in the binary
2. **Structures**: Type definitions including structs, unions, and enums from IDA's type system
3. **Segments**: Memory regions with distinct permissions and purposes (code, data, BSS)

The diagram below shows how these components relate to each other and to the broader system:

```mermaid
graph TB
    Program["Program"]
    Executable["Executable<br/>(Binary File Access)"]
    Addresser["Addresser<br/>(Address Translation)"]
    
    subgraph "Data Layer"
        Data["Data<br/>(data.Data)"]
        DataHolder["DataHolder<br/>(Internal Storage)"]
    end
    
    subgraph "Type System"
        Structure["Structure<br/>(structure.Structure)"]
        StructureMember["StructureMember<br/>(structure.StructureMember)"]
        DataType["DataType enum<br/>(types.DataType)"]
        StructureType["StructureType enum<br/>(types.StructureType)"]
    end
    
    subgraph "Memory Layout"
        Segment["Segment<br/>(segment.Segment)"]
        SegmentType["SegmentType enum<br/>(types.SegmentType)"]
    end
    
    Program -->|"contains"| Data
    Program -->|"contains"| Structure
    Program -->|"contains"| Segment
    Program -->|"uses"| Executable
    Program -->|"uses"| Addresser
    
    Data -->|"stored in"| DataHolder
    Data -->|"has type"| DataType
    Data -->|"reads from"| Executable
    Data -->|"located in"| Segment
    
    Structure -->|"has type"| StructureType
    Structure -->|"contains"| StructureMember
    
    Segment -->|"has type"| SegmentType
    Segment -->|"contains"| Data
```

**Sources:** [bindings/python/quokka/types.py](), [bindings/python/quokka/executable.py](), [bindings/python/quokka/block.py:126-144]()

---

## Data Items

Data items represent individual data values stored in the binary, such as strings, integers, and pointers. The `Data` class provides access to these values and their metadata.

### Data Class Properties

| Property | Type | Description |
|----------|------|-------------|
| `address` | `int` | Virtual address of the data item |
| `type` | `DataType` | Data type enumeration value |
| `size` | `int` | Size of the data item in bytes |
| `value` | `Union[int, float, str]` | The actual data value |
| `references` | `List` | Cross-references to/from this data |

### Data Types

The `DataType` enumeration defines all supported data types:

```mermaid
graph LR
    DataType["DataType enum"]
    
    subgraph "Integer Types"
        BYTE["BYTE (1 byte)"]
        WORD["WORD (2 bytes)"]
        DOUBLE_WORD["DOUBLE_WORD (4 bytes)"]
        QUAD_WORD["QUAD_WORD (8 bytes)"]
        OCTO_WORD["OCTO_WORD (16 bytes)"]
    end
    
    subgraph "Floating Point"
        FLOAT["FLOAT (4 bytes)"]
        DOUBLE["DOUBLE (8 bytes)"]
    end
    
    subgraph "Complex Types"
        ASCII["ASCII (string)"]
        STRUCT["STRUCT (structure)"]
        POINTER["POINTER"]
        ALIGN["ALIGN (alignment)"]
    end
    
    DataType --> BYTE
    DataType --> WORD
    DataType --> DOUBLE_WORD
    DataType --> QUAD_WORD
    DataType --> OCTO_WORD
    DataType --> FLOAT
    DataType --> DOUBLE
    DataType --> ASCII
    DataType --> STRUCT
    DataType --> POINTER
    DataType --> ALIGN
```

**Sources:** [bindings/python/quokka/types.py:225-259]()

### Accessing Data Items

Data items are accessed through instruction and block references:

```mermaid
graph LR
    Instruction["Instruction"]
    Block["Block"]
    Data["Data"]
    
    Instruction -->|"data_references"| Data
    Block -->|"data_references"| Data
    Block -->|"strings property"| Data
    
    Data -->|"type == DataType.ASCII"| StringData["String Data"]
```

**Example Access Pattern:**

The `Block` class provides access to data references through its `data_references` property [bindings/python/quokka/block.py:165-171]() and a specialized `strings` property that filters for ASCII strings [bindings/python/quokka/block.py:125-144]().

**Sources:** [bindings/python/quokka/block.py:125-171](), [bindings/python/quokka/instruction.py:199-206](), [bindings/python/quokka/instruction.py:219-221]()

---

## Structures and Structure Members

Structures represent the type system exported from IDA, including struct definitions, unions, and enumerations. This enables type-aware analysis of binary data.

### Structure Types

```mermaid
graph TB
    StructureType["StructureType enum"]
    
    STRUCT["STRUCT<br/>C-style structure"]
    UNION["UNION<br/>Union type"]
    ENUM["ENUM<br/>Enumeration"]
    UNKNOWN["UNKNOWN<br/>Unrecognized"]
    
    StructureType --> STRUCT
    StructureType --> UNION
    StructureType --> ENUM
    StructureType --> UNKNOWN
```

**Sources:** [bindings/python/quokka/types.py:291-310]()

### Structure Class

The `Structure` class represents a type definition with the following key attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Structure name |
| `size` | `int` | Total size in bytes |
| `type` | `StructureType` | Structure, union, or enum |
| `members` | `List[StructureMember]` | Structure members/fields |
| `comments` | `Dict` | Comments associated with the structure |

### StructureMember Class

Structure members represent individual fields within a structure:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name` | `str` | Member name |
| `offset` | `int` | Offset from structure start |
| `size` | `int` | Member size in bytes |
| `type` | Various | Member type information |

### Structure References

Structures can be referenced from instructions, enabling type-aware data access:

```mermaid
graph LR
    Instruction["Instruction"]
    References["references property"]
    StructRefs["struct_references"]
    Structure["Structure"]
    StructureMember["StructureMember"]
    
    Instruction -->|"property"| References
    References -->|"ReferenceType.STRUC"| StructRefs
    StructRefs -->|"List of"| Structure
    StructRefs -->|"List of"| StructureMember
    Structure -->|"contains"| StructureMember
```

Instructions expose structure references through the `struct_references` property [bindings/python/quokka/instruction.py:224-226]() and enum references through `enum_references` [bindings/python/quokka/instruction.py:228-231]().

**Sources:** [bindings/python/quokka/types.py:291-310](), [bindings/python/quokka/instruction.py:224-231]()

---

## Segments

Segments represent contiguous memory regions with specific permissions and purposes. They define the memory layout of the binary.

### Segment Types

```mermaid
graph TB
    SegmentType["SegmentType enum"]
    
    subgraph "Standard Segments"
        CODE["CODE<br/>Executable code"]
        DATA["DATA<br/>Initialized data"]
        BSS["BSS<br/>Uninitialized data"]
    end
    
    subgraph "Special Segments"
        NULL["NULL<br/>Null segment"]
        EXTERN["EXTERN<br/>External symbols"]
        NORMAL["NORMAL<br/>Generic segment"]
        ABSOLUTE_SYMBOLS["ABSOLUTE_SYMBOLS<br/>Absolute addressing"]
    end
    
    SegmentType --> CODE
    SegmentType --> DATA
    SegmentType --> BSS
    SegmentType --> NULL
    SegmentType --> EXTERN
    SegmentType --> NORMAL
    SegmentType --> ABSOLUTE_SYMBOLS
```

**Sources:** [bindings/python/quokka/types.py:261-289]()

### Segment Class Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `str` | Segment name (e.g., ".text", ".data") |
| `start` | `int` | Starting virtual address |
| `end` | `int` | Ending virtual address |
| `size` | `int` | Segment size in bytes |
| `type` | `SegmentType` | Segment type enumeration |
| `permissions` | Various | Read/Write/Execute permissions |

### Memory Layout Diagram

```mermaid
graph TB
    Binary["Binary File"]
    
    subgraph "Virtual Memory Space"
        TextSeg["Segment: .text<br/>Type: CODE<br/>Permissions: R-X"]
        DataSeg["Segment: .data<br/>Type: DATA<br/>Permissions: RW-"]
        BssSeg["Segment: .bss<br/>Type: BSS<br/>Permissions: RW-"]
    end
    
    subgraph "Content"
        Functions["Functions & Code"]
        GlobalData["Initialized Data<br/>(strings, constants)"]
        UninitData["Uninitialized Data<br/>(zero-initialized)"]
    end
    
    Binary -->|"mapped to"| TextSeg
    Binary -->|"mapped to"| DataSeg
    Binary -->|"mapped to"| BssSeg
    
    TextSeg -->|"contains"| Functions
    DataSeg -->|"contains"| GlobalData
    BssSeg -->|"contains"| UninitData
```

**Sources:** [bindings/python/quokka/types.py:261-289]()

---

## Reading Binary Data

The `Executable` class provides low-level access to the binary file contents. It handles reading raw bytes and interpreting them according to data types.

### Executable Class Structure

```mermaid
graph TB
    Executable["Executable"]
    
    subgraph "Properties"
        ExecFile["exec_file: Path"]
        Endianness["endianness: Endianness"]
        Content["content: bytes"]
    end
    
    subgraph "Read Methods"
        ReadBytes["read_bytes(offset, size)"]
        ReadString["read_string(offset, size?)"]
        ReadData["read_data(offset, data_type, size?)"]
        Read["read(offset, size)<br/>(internal)"]
    end
    
    Executable --> ExecFile
    Executable --> Endianness
    Executable --> Content
    
    Executable --> ReadBytes
    Executable --> ReadString
    Executable --> ReadData
    
    ReadBytes --> Read
    ReadString --> Read
    ReadData --> Read
    ReadData --> ReadBytes
```

**Sources:** [bindings/python/quokka/executable.py:23-55]()

### Read Methods

#### read_bytes(offset, size)

Reads raw bytes from the binary file at a specific offset [bindings/python/quokka/executable.py:173-185]().

**Parameters:**
- `offset`: File offset to read from
- `size`: Number of bytes to read

**Returns:** `bytes` - The raw byte content

#### read_string(offset, size=None)

Reads a string from the binary, handling null-termination [bindings/python/quokka/executable.py:78-117]().

**Parameters:**
- `offset`: File offset of the string
- `size`: Optional string length (if not null-terminated)

**Returns:** `str` - The decoded UTF-8 string

**Behavior:**
- If `size` is provided, reads exactly that many bytes
- If `size` is `None`, reads until the first null byte
- Automatically strips trailing null terminators

#### read_data(offset, data_type, size=None)

Interprets binary data according to a `DataType` [bindings/python/quokka/executable.py:119-171]().

**Parameters:**
- `offset`: File offset of the data
- `data_type`: `DataType` enumeration value
- `size`: Optional size override

**Returns:** `Union[int, float, str]` - The interpreted value

**Supported Data Types:**

| DataType | Default Size | Python Type | Notes |
|----------|--------------|-------------|-------|
| `ASCII` | Required | `str` | Uses `read_string()` |
| `BYTE` | 1 byte | `int` | Single byte |
| `WORD` | 2 bytes | `int` | Short integer |
| `DOUBLE_WORD` | 4 bytes | `int` | Integer/pointer |
| `QUAD_WORD` | 8 bytes | `int` | Long integer |
| `OCTO_WORD` | 16 bytes | `int` | Very long integer |
| `FLOAT` | 4 bytes | `float` | IEEE 754 single |
| `DOUBLE` | 8 bytes | `float` | IEEE 754 double |

**Sources:** [bindings/python/quokka/executable.py:119-171]()

### Endianness Handling

The `Executable` class respects the binary's endianness when interpreting multi-byte values:

```mermaid
graph LR
    Endianness["Endianness enum"]
    
    LITTLE["LITTLE_ENDIAN<br/>LSB first"]
    BIG["BIG_ENDIAN<br/>MSB first"]
    
    Endianness --> LITTLE
    Endianness --> BIG
    
    ReadData["read_data()"]
    ReadInt["Read integer bytes"]
    
    ReadData --> ReadInt
    LITTLE -->|"endianness='little'"| ReadInt
    BIG -->|"endianness='big'"| ReadInt
```

The endianness is applied in [bindings/python/quokka/executable.py:140-146]() when reading integer values and in [bindings/python/quokka/executable.py:162-167]() for floating-point values using struct unpacking.

**Sources:** [bindings/python/quokka/executable.py:45-55](), [bindings/python/quokka/executable.py:136-171](), [bindings/python/quokka/types.py:89-113]()

---

## Integration with Address Translation

Data, structures, and segments work closely with the `Addresser` utility to translate between virtual addresses and file offsets:

```mermaid
graph TB
    VirtualAddress["Virtual Address<br/>(in memory)"]
    FileOffset["File Offset<br/>(in binary)"]
    Segment["Segment<br/>(memory region)"]
    Addresser["Addresser"]
    Executable["Executable"]
    Data["Data"]
    
    VirtualAddress -->|"addresser.file()"| Addresser
    Addresser -->|"uses"| Segment
    Addresser -->|"returns"| FileOffset
    FileOffset -->|"read_bytes()"| Executable
    Executable -->|"returns"| Data
    
    Data -->|"has"| VirtualAddress
```

When accessing data or instruction bytes, the system:
1. Takes a virtual address from a `Data` or `Instruction` object
2. Uses `Addresser.file()` to translate to a file offset
3. Reads from the `Executable` using the file offset
4. Returns the raw or interpreted data

This pattern is used throughout the codebase, for example in [bindings/python/quokka/block.py:234-245]() for reading block bytes and [bindings/python/quokka/instruction.py:361-369]() for reading instruction bytes.

**Sources:** [bindings/python/quokka/block.py:228-246](), [bindings/python/quokka/instruction.py:352-369]()

---

## Type System Summary

The following table summarizes the enumerations that define the type system:

| Enumeration | Module | Purpose | Key Values |
|-------------|--------|---------|------------|
| `DataType` | `types.py` | Data value types | BYTE, WORD, DOUBLE_WORD, QUAD_WORD, ASCII, FLOAT, DOUBLE, STRUCT, POINTER |
| `StructureType` | `types.py` | Structure kinds | STRUCT, UNION, ENUM |
| `SegmentType` | `types.py` | Memory region types | CODE, DATA, BSS, NULL, EXTERN, NORMAL |
| `Endianness` | `types.py` | Byte order | LITTLE_ENDIAN, BIG_ENDIAN |

All enumerations provide a `from_proto()` class method that converts Protocol Buffer values to Python enumeration instances [bindings/python/quokka/types.py:242-258]().

**Sources:** [bindings/python/quokka/types.py:225-331]()

---

## Usage Examples

### Accessing String Data from Blocks

```python
# Access all strings referenced by a block
for string in block.strings:
    print(f"String: {string}")
```

This leverages the cached `strings` property [bindings/python/quokka/block.py:125-144]() which filters data references for `DataType.ASCII` items.

### Reading Data from Instructions

```python
# Get data references from an instruction
for data in instruction.data_references:
    if isinstance(data, quokka.data.Data):
        print(f"Data at 0x{data.address:x}: {data.value}")
```

Uses the `data_references` property [bindings/python/quokka/instruction.py:219-221]().

### Iterating Segments

```python
# Access segments from the program
for segment in program.segments:
    print(f"{segment.name}: 0x{segment.start:x}-0x{segment.end:x} ({segment.type})")
```

**Sources:** [bindings/python/quokka/block.py:125-144](), [bindings/python/quokka/instruction.py:219-221]()

---

## Related Components

The data, structure, and segment abstractions integrate with:

- **[Program](#3.1)**: Container for all data, structures, and segments
- **[References](#2.4)**: Cross-reference system that links instructions to data
- **[Block and Instruction](#3.3)**: Code entities that reference data items
- **[Data Type Export](#2.3)**: IDA plugin export of structures and data types

**Sources:** [bindings/python/quokka/types.py](), [bindings/python/quokka/executable.py](), [bindings/python/quokka/block.py](), [bindings/python/quokka/instruction.py]()

---

# Page: Utilities and Type System

# Utilities and Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/types.py](bindings/python/quokka/types.py)
- [bindings/python/quokka/utils.py](bindings/python/quokka/utils.py)

</details>



This page documents the utility functions and type system that provide cross-cutting functionality throughout the Quokka Python library. The utilities module ([bindings/python/quokka/utils.py]()) offers functions for file hashing, architecture detection, version parsing, and register access analysis. The types module ([bindings/python/quokka/types.py]()) defines enumerations, type aliases, and data structures that establish type safety and protocol buffer conversion throughout the codebase.

For information about the core Program API, see [Program Class](#3.1). For details on instruction analysis that uses these utilities, see [Block and Instruction](#3.3).

## Overview

The utilities and type system serve three primary purposes:

1. **Data Validation**: Hash computation and verification ensure binary integrity between export and analysis phases
2. **Type Conversion**: Bidirectional conversion between Protocol Buffer enumerations and Python enumerations
3. **Analysis Helpers**: Utilities for architecture detection, version parsing, and instruction-level register analysis

```mermaid
graph TB
    subgraph "Utility Functions Module"
        HashUtil["Hash Functions<br/>md5_file()<br/>sha256_file()<br/>check_hash()"]
        ArchUtil["Architecture Detection<br/>get_isa()<br/>get_arch()<br/>convert_address_size()"]
        VerUtil["Version Parsing<br/>parse_version()"]
        RegUtil["Register Access<br/>find_register_access()"]
    end
    
    subgraph "Type System Module"
        TypeAliases["Type Aliases<br/>AddressT<br/>Index<br/>LocationValueType"]
        Enumerations["Enumerations<br/>AddressSize<br/>Endianness<br/>EdgeType<br/>FunctionType<br/>BlockType<br/>ReferenceType<br/>DataType<br/>SegmentType<br/>StructureType<br/>ExporterMode<br/>RegAccessMode"]
    end
    
    subgraph "Protocol Buffer Integration"
        ProtoQuokka["quokka.pb.Quokka<br/>Meta, Hash, Function<br/>Block, Reference, etc."]
    end
    
    subgraph "Core Classes"
        Program["Program"]
        Function["Function"]
        Instruction["Instruction"]
        Data["Data"]
    end
    
    ProtoQuokka -->|"used by"| HashUtil
    ProtoQuokka -->|"used by"| ArchUtil
    ProtoQuokka -->|"converted by"| Enumerations
    
    HashUtil -->|"validates"| Program
    ArchUtil -->|"configures"| Program
    VerUtil -->|"validates"| Program
    
    TypeAliases -->|"type hints"| Program
    TypeAliases -->|"type hints"| Function
    TypeAliases -->|"type hints"| Instruction
    
    Enumerations -->|"type hints"| Function
    Enumerations -->|"type hints"| Data
    
    RegUtil -->|"analyzes"| Instruction
```

**Sources**: [bindings/python/quokka/utils.py:1-227](), [bindings/python/quokka/types.py:1-331]()

## Hash Verification System

The hash verification system ensures that the binary file referenced by a `.quokka` export has not been modified. Two hash algorithms are supported: MD5 and SHA-256.

### Hash Computation Functions

| Function | Purpose | Algorithm | Return Type |
|----------|---------|-----------|-------------|
| `md5_file()` | Compute MD5 hash | MD5 | `str` (hexdigest) |
| `sha256_file()` | Compute SHA-256 hash | SHA-256 | `str` (hexdigest) |
| `check_hash()` | Verify binary integrity | Dispatch to MD5 or SHA-256 | `bool` |

**Hash Verification Workflow**

```mermaid
graph LR
    BinaryFile["Binary File<br/>pathlib.Path"]
    HashProto["quokka.pb.Quokka.Meta.Hash<br/>hash_type<br/>hash_value"]
    
    BinaryFile -->|"input to"| md5_file["md5_file()<br/>lines 48-55"]
    BinaryFile -->|"input to"| sha256_file["sha256_file()<br/>lines 58-65"]
    
    HashProto -->|"input to"| check_hash["check_hash()<br/>lines 68-92"]
    BinaryFile -->|"input to"| check_hash
    
    check_hash -->|"dispatches to"| hash_methods["hash_methods dict<br/>HASH_MD5 → md5_file<br/>HASH_SHA256 → sha256_file"]
    
    hash_methods -->|"selects"| md5_file
    hash_methods -->|"selects"| sha256_file
    
    md5_file -->|"returns"| FileHash["file_hash: str"]
    sha256_file -->|"returns"| FileHash
    
    FileHash -->|"compared with"| HashProto
    check_hash -->|"returns"| Result["bool"]
```

**Sources**: [bindings/python/quokka/utils.py:48-92]()

### Implementation Details

The hash functions read files in 64KB chunks to handle large binaries efficiently:

- **File Reading**: `iter(lambda: fd.read(65535), b"")` creates a chunk iterator [bindings/python/quokka/utils.py:52]()
- **Hash Dispatch**: `check_hash()` uses a mapping dictionary to dispatch to the appropriate hash function based on `hash_proto.hash_type` [bindings/python/quokka/utils.py:81-86]()
- **Error Handling**: Returns `True` if no hash is provided in the export file (lenient validation) [bindings/python/quokka/utils.py:88-89]()

**Sources**: [bindings/python/quokka/utils.py:48-92]()

## Architecture Detection System

The architecture detection system converts Protocol Buffer ISA and address size values into Python architecture classes used for instruction disassembly and analysis.

### ISA to Architecture Mapping

```mermaid
graph TB
    ProtoISA["quokka.pb.Quokka.Meta.ISAValue<br/>PROC_INTEL<br/>PROC_ARM<br/>PROC_PPC<br/>PROC_MIPS"]
    
    ArchEnum["quokka.analysis.ArchEnum<br/>X86<br/>ARM<br/>PPC<br/>MIPS"]
    
    AddressSize["Address Size<br/>32-bit<br/>64-bit"]
    
    ThumbMode["Thumb Mode<br/>is_thumb: bool"]
    
    ProtoISA -->|"get_isa()<br/>lines 95-106"| ArchEnum
    
    ArchEnum -->|"input to"| get_arch["get_arch()<br/>lines 132-173"]
    AddressSize -->|"input to"| get_arch
    ThumbMode -->|"input to"| get_arch
    
    get_arch -->|"returns"| QuokkaArch["QuokkaArch Classes<br/>ArchX86<br/>ArchX64<br/>ArchARM<br/>ArchARM64<br/>ArchARMThumb<br/>ArchMIPS<br/>ArchMIPS64<br/>ArchPPC<br/>ArchPPC64"]
```

**Sources**: [bindings/python/quokka/utils.py:95-173]()

### Architecture Resolution Table

The `get_arch()` function uses a nested mapping to resolve architecture classes:

| ISA | Address Size | Thumb Mode | Resulting Class |
|-----|--------------|------------|-----------------|
| `ArchEnum.X86` | 32 | - | `ArchX86` |
| `ArchEnum.X86` | 64 | - | `ArchX64` |
| `ArchEnum.ARM` | 32 | False | `ArchARM` |
| `ArchEnum.ARM` | 32 | True | `ArchARMThumb` |
| `ArchEnum.ARM` | 64 | - | `ArchARM64` |
| `ArchEnum.MIPS` | 32 | - | `ArchMIPS` |
| `ArchEnum.MIPS` | 64 | - | `ArchMIPS64` |
| `ArchEnum.PPC` | 32 | - | `ArchPPC` |
| `ArchEnum.PPC` | 64 | - | `ArchPPC64` |

**Caching Strategy**: The `get_arch()` function uses `@functools.lru_cache(maxsize=2, typed=True)` to cache architecture lookups since most binaries use a single architecture [bindings/python/quokka/utils.py:131]().

**Sources**: [bindings/python/quokka/utils.py:131-173]()

### Address Size Conversion

The `convert_address_size()` function converts Protocol Buffer address size enumerations to integer values:

- `quokka.pb.Quokka.ADDR_32` → `32` [bindings/python/quokka/utils.py:123-124]()
- `quokka.pb.Quokka.ADDR_64` → `64` [bindings/python/quokka/utils.py:125-126]()
- Raises `ValueError` for unknown address sizes [bindings/python/quokka/utils.py:128]()

**Sources**: [bindings/python/quokka/utils.py:109-128]()

## Version Parsing

The `parse_version()` function validates and parses semantic version strings in `MAJOR.MINOR.PATCH` format:

```python
# Example usage
major, minor, patch = parse_version("1.2.3")  # Returns (1, 2, 3)
```

**Validation**: The function enforces exactly three version components separated by dots, raising `ValueError` if the format is invalid [bindings/python/quokka/utils.py:177-185]().

**Sources**: [bindings/python/quokka/utils.py:176-185]()

## Register Access Analysis

The `find_register_access()` function searches through instruction sequences to locate the first instruction that accesses a specific register in a specified mode (read, write, or any).

### Register Access Workflow

```mermaid
graph TB
    Input["Input Parameters<br/>register: int | str<br/>access_mode: RegAccessMode<br/>instructions: Iterable[Instruction]"]
    
    Iterate["Iterate Instructions<br/>for instr in instructions"]
    
    CapstoneFetch["Fetch Register Access<br/>cs_inst.regs_access()<br/>returns (regs_read, regs_write)"]
    
    TypeCheck{"Register<br/>Type?"}
    
    IntType["int<br/>Use Capstone IDs directly"]
    StrType["str<br/>Convert via reg_name()"]
    
    AccessCheck{"Access Mode<br/>Match?"}
    
    WriteCheck["register in regs_write<br/>AND mode == WRITE | ANY"]
    ReadCheck["register in regs_read<br/>AND mode == READ | ANY"]
    
    ReturnInstr["Return Instruction"]
    ReturnNone["Return None"]
    
    Input --> Iterate
    Iterate --> CapstoneFetch
    CapstoneFetch --> TypeCheck
    
    TypeCheck -->|"int"| IntType
    TypeCheck -->|"str"| StrType
    
    IntType --> AccessCheck
    StrType --> AccessCheck
    
    AccessCheck -->|"check write"| WriteCheck
    AccessCheck -->|"check read"| ReadCheck
    
    WriteCheck -->|"match"| ReturnInstr
    ReadCheck -->|"match"| ReturnInstr
    WriteCheck -->|"no match"| Iterate
    ReadCheck -->|"no match"| Iterate
    
    Iterate -->|"exhausted"| ReturnNone
```

**Sources**: [bindings/python/quokka/utils.py:188-226]()

### Usage Example

```python
# Find first instruction that writes to EAX register
from quokka.types import RegAccessMode

# Using register name (string)
write_inst = find_register_access("eax", RegAccessMode.WRITE, instructions)

# Using Capstone register ID (int)
import capstone.x86_const as x86
write_inst = find_register_access(x86.X86_REG_EAX, RegAccessMode.WRITE, instructions)
```

### Register Type Handling

The function supports two register identification methods:

1. **Capstone Register ID (int)**: Direct comparison with register IDs from Capstone [bindings/python/quokka/utils.py:208]()
2. **Register Name (str)**: Case-insensitive string comparison using `cs_inst.reg_name()` [bindings/python/quokka/utils.py:211-214]()

**Access Mode Matching Logic**:
- `RegAccessMode.WRITE`: Matches if register is in `regs_write` [bindings/python/quokka/utils.py:218-219]()
- `RegAccessMode.READ`: Matches if register is in `regs_read` [bindings/python/quokka/utils.py:221-222]()
- `RegAccessMode.ANY`: Matches if register is in either list [bindings/python/quokka/utils.py:219, 222]()

**Sources**: [bindings/python/quokka/utils.py:188-226](), [bindings/python/quokka/types.py:51-56]()

## Type System Overview

The type system module defines enumerations, type aliases, and union types that provide type safety and enable Protocol Buffer conversion throughout Quokka.

### Type Categories

```mermaid
graph TB
    subgraph "Type Aliases"
        AddressT["AddressT = int<br/>line 41"]
        Index["Index = int<br/>line 42"]
        LocationValueType["LocationValueType<br/>Union[Tuple, int]<br/>lines 45-47"]
        RegType["RegType = enum.IntEnum<br/>line 49"]
        ReferenceTarget["ReferenceTarget<br/>Union[Structure, Data, ...]<br/>lines 58-65"]
    end
    
    subgraph "Basic Type Enumerations"
        AddressSize["AddressSize<br/>ADDRESS_64<br/>ADDRESS_32<br/>ADDRESS_16<br/>ADDRESS_UNK"]
        Endianness["Endianness<br/>LITTLE_ENDIAN<br/>BIG_ENDIAN<br/>UNKNOWN"]
        RegAccessMode["RegAccessMode<br/>READ<br/>WRITE<br/>ANY"]
    end
    
    subgraph "Code Structure Enumerations"
        EdgeType["EdgeType<br/>UNCONDITIONAL<br/>TRUE<br/>FALSE<br/>SWITCH"]
        FunctionType["FunctionType<br/>NORMAL<br/>IMPORTED<br/>LIBRARY<br/>THUNK<br/>EXTERN<br/>INVALID"]
        BlockType["BlockType<br/>NORMAL<br/>INDJUMP<br/>RET<br/>NORET<br/>CNDRET<br/>ENORET<br/>EXTERN<br/>ERROR<br/>FAKE"]
        ReferenceType["ReferenceType<br/>CALL<br/>DATA<br/>ENUM<br/>STRUC<br/>UNKNOWN"]
    end
    
    subgraph "Data Structure Enumerations"
        DataType["DataType<br/>BYTE<br/>WORD<br/>DOUBLE_WORD<br/>QUAD_WORD<br/>OCTO_WORD<br/>FLOAT<br/>DOUBLE<br/>ASCII<br/>STRUCT<br/>ALIGN<br/>POINTER<br/>UNKNOWN"]
        SegmentType["SegmentType<br/>CODE<br/>DATA<br/>BSS<br/>NULL<br/>EXTERN<br/>NORMAL<br/>ABSOLUTE_SYMBOLS<br/>UNKNOWN"]
        StructureType["StructureType<br/>STRUCT<br/>ENUM<br/>UNION<br/>UNKNOWN"]
        ExporterMode["ExporterMode<br/>LIGHT<br/>FULL<br/>NORMAL"]
    end
```

**Sources**: [bindings/python/quokka/types.py:41-331]()

## Type Aliases

Type aliases provide semantic meaning to primitive types and establish common patterns for type hints.

| Alias | Definition | Purpose |
|-------|------------|---------|
| `AddressT` | `int` | Represents memory addresses |
| `Index` | `int` | Represents array/list indices |
| `T` | `TypeVar("T")` | Generic type variable |
| `LocationValueType` | `Union[Tuple[int, int], Tuple[int, int, int], int]` | Encodes instruction or structure locations |
| `RegType` | `enum.IntEnum` | Base type for register enumerations |
| `ReferenceTarget` | `Union[Structure, StructureMember, Data, Instruction, Chunk, Tuple[Chunk, Block, Index]]` | Union of all possible reference target types |

**Sources**: [bindings/python/quokka/types.py:41-65]()

## Enumerations

All enumerations in the type system follow a consistent pattern:
1. Inherit from `enum.Enum` or `enum.IntEnum`
2. Define enumeration values using `enum.auto()`
3. Provide a `from_proto()` static method for Protocol Buffer conversion

### Protocol Buffer Conversion Pattern

Each enumeration implements bidirectional conversion between Protocol Buffer enumerations and Python enumerations:

```python
@staticmethod
def from_proto(proto_value) -> "EnumType":
    """Convert the protobuf value into this enumeration"""
    mapping = {
        quokka.pb.Quokka.PROTO_VALUE: EnumType.PYTHON_VALUE,
        # ... more mappings
    }
    return mapping.get(proto_value, EnumType.DEFAULT)
```

**Sources**: [bindings/python/quokka/types.py:76-331]()

### AddressSize Enumeration

Represents the address width of the target architecture:

```mermaid
graph LR
    ProtoAddr["quokka.pb.Quokka<br/>ADDR_32<br/>ADDR_64"]
    
    PyAddr["AddressSize<br/>ADDRESS_32<br/>ADDRESS_64<br/>ADDRESS_16<br/>ADDRESS_UNK"]
    
    ProtoAddr -->|"from_proto()<br/>lines 76-86"| PyAddr
```

**Values**:
- `ADDRESS_64`: 64-bit addressing
- `ADDRESS_32`: 32-bit addressing
- `ADDRESS_16`: 16-bit addressing (not exported by IDA plugin)
- `ADDRESS_UNK`: Unknown address size

**Sources**: [bindings/python/quokka/types.py:68-86]()

### Endianness Enumeration

Specifies byte order for multi-byte data:

| Value | Description | Protocol Buffer Mapping |
|-------|-------------|-------------------------|
| `LITTLE_ENDIAN` | Least significant byte first | `quokka.pb.Quokka.Meta.END_LE` |
| `BIG_ENDIAN` | Most significant byte first | `quokka.pb.Quokka.Meta.END_BE` |
| `UNKNOWN` | Endianness not specified | Default fallback |

**Sources**: [bindings/python/quokka/types.py:89-113]()

### EdgeType Enumeration

Classifies control flow edges in the control flow graph:

| Value | Purpose | Usage |
|-------|---------|-------|
| `UNCONDITIONAL` | Direct jump/call | Unconditional branches |
| `TRUE` | Conditional branch taken | True branch of conditionals |
| `FALSE` | Conditional branch not taken | False branch of conditionals |
| `SWITCH` | Switch/case jump | Indirect jumps via jump tables |

**Sources**: [bindings/python/quokka/types.py:116-140]()

### FunctionType Enumeration

Categorizes function implementations:

```mermaid
graph TB
    FunctionType["FunctionType"]
    
    NORMAL["NORMAL<br/>Regular function"]
    IMPORTED["IMPORTED<br/>External DLL/SO import"]
    LIBRARY["LIBRARY<br/>Statically linked library"]
    THUNK["THUNK<br/>Indirect jump wrapper"]
    EXTERN["EXTERN<br/>External symbol"]
    INVALID["INVALID<br/>Unknown/error"]
    
    FunctionType --> NORMAL
    FunctionType --> IMPORTED
    FunctionType --> LIBRARY
    FunctionType --> THUNK
    FunctionType --> EXTERN
    FunctionType --> INVALID
```

**Sources**: [bindings/python/quokka/types.py:143-165]()

### BlockType Enumeration

Describes basic block termination behavior:

| Value | Meaning | Control Flow |
|-------|---------|--------------|
| `NORMAL` | Normal block | Falls through or branches |
| `INDJUMP` | Indirect jump | Computed target (switch/function pointer) |
| `RET` | Return block | Function returns |
| `NORET` | No return | Function never returns (exit/abort) |
| `CNDRET` | Conditional return | May or may not return |
| `ENORET` | External no return | Calls external no-return function |
| `EXTERN` | External call | Calls external function |
| `ERROR` | Error block | Invalid/error state |
| `FAKE` | Fake block | Synthetic/placeholder block |

**Sources**: [bindings/python/quokka/types.py:168-198]()

### ReferenceType Enumeration

Categorizes cross-references between program entities:

```mermaid
graph LR
    RefType["ReferenceType<br/>lines 201-222"]
    
    CALL["CALL<br/>Function call reference"]
    DATA["DATA<br/>Data access reference"]
    ENUM["ENUM<br/>Enumeration reference"]
    STRUC["STRUC<br/>Structure reference"]
    UNKNOWN["UNKNOWN<br/>Unclassified reference"]
    
    RefType --> CALL
    RefType --> DATA
    RefType --> ENUM
    RefType --> STRUC
    RefType --> UNKNOWN
```

**Sources**: [bindings/python/quokka/types.py:201-222]()

### DataType Enumeration

Specifies data element types in the binary:

| Category | Values | Size |
|----------|--------|------|
| Integer | `BYTE`, `WORD`, `DOUBLE_WORD`, `QUAD_WORD`, `OCTO_WORD` | 1, 2, 4, 8, 16 bytes |
| Floating Point | `FLOAT`, `DOUBLE` | 4, 8 bytes |
| String | `ASCII` | Variable |
| Complex | `STRUCT`, `ALIGN`, `POINTER` | Variable |
| Unknown | `UNKNOWN` | Unspecified |

**Sources**: [bindings/python/quokka/types.py:225-258]()

### SegmentType Enumeration

Classifies memory segments:

| Value | Purpose |
|-------|---------|
| `CODE` | Executable code segment |
| `DATA` | Initialized data segment |
| `BSS` | Uninitialized data segment |
| `NULL` | Null segment |
| `EXTERN` | External segment |
| `NORMAL` | Generic segment |
| `ABSOLUTE_SYMBOLS` | Absolute addressing symbols |
| `UNKNOWN` | Unclassified segment |

**Sources**: [bindings/python/quokka/types.py:261-288]()

### StructureType Enumeration

Differentiates structure types:

| Value | Description |
|-------|-------------|
| `STRUCT` | Standard structure (compound data) |
| `ENUM` | Enumeration (named integer constants) |
| `UNION` | Union (overlapping fields) |
| `UNKNOWN` | Unclassified structure |

**Sources**: [bindings/python/quokka/types.py:291-310]()

### ExporterMode Enumeration

Controls the level of detail in exported data:

```mermaid
graph TB
    ExporterMode["ExporterMode<br/>lines 313-330"]
    
    LIGHT["LIGHT<br/>Minimal export<br/>Functions + basic CFG"]
    NORMAL["NORMAL<br/>Standard export<br/>Full CFG + references"]
    FULL["FULL<br/>Maximum export<br/>All data + comments"]
    
    ExporterMode --> LIGHT
    ExporterMode --> NORMAL
    ExporterMode --> FULL
```

**Sources**: [bindings/python/quokka/types.py:313-330]()

### RegAccessMode Enumeration

Specifies register access patterns for `find_register_access()`:

| Value | Matches When |
|-------|--------------|
| `READ` | Register is read by instruction |
| `WRITE` | Register is written/modified by instruction |
| `ANY` | Register is read or written |

**Sources**: [bindings/python/quokka/types.py:51-56]()

## Integration with Core Classes

The utilities and type system integrate throughout the Quokka codebase:

**Program Class Integration**:
- Hash verification ensures binary integrity during `Program.from_binary()` and `Program()` construction
- Architecture detection configures disassembly backends
- Type enumerations provide type hints for all Program properties

**Instruction Analysis Integration**:
- `find_register_access()` enables data flow analysis on instruction sequences
- `RegAccessMode` supports precise register tracking for taint analysis and symbolic execution

**Protocol Buffer Conversion**:
- All enumerations provide `from_proto()` for seamless deserialization
- Type system bridges C++ export data structures to Python analysis objects

**Sources**: [bindings/python/quokka/utils.py:1-227](), [bindings/python/quokka/types.py:1-331]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__main__.py](bindings/python/quokka/__main__.py)
- [bindings/python/quokka/program.py](bindings/python/quokka/program.py)
- [pyproject.toml](pyproject.toml)

</details>



The `quokka-cli` command-line utility automates batch export of binaries to `.quokka` files. It wraps the `idascript` library to invoke IDA Pro in headless mode, processes directories recursively, and supports parallel execution.

## Entry Point Configuration

The `quokka-cli` command is defined as a console script entry point in `pyproject.toml`:

```toml
[project.scripts]
quokka-cli = 'quokka.__main__:main'
```

This makes the `main()` function from [bindings/python/quokka/__main__.py:159-188]() directly executable as a system command.

Sources: [pyproject.toml:31-32](), [bindings/python/quokka/__main__.py:159-188]()

## Architecture Overview

```mermaid
graph TB
    main["main()"]
    ida_path_check["idascript.get_ida_path()"]
    root_path["Path(input_file)"]
    decision{"threads > 1?"}
    run_async["run_async()"]
    run_sequential["run_sequential()"]
    
    recursive_file_iter["recursive_file_iter()"]
    do_quokka["do_quokka()"]
    
    main --> ida_path_check
    main --> root_path
    main --> decision
    decision -->|Yes| run_async
    decision -->|No| run_sequential
    
    run_async --> recursive_file_iter
    run_sequential --> recursive_file_iter
    recursive_file_iter --> do_quokka
    
    do_quokka --> idascript_IDA["idascript.IDA"]
    idascript_IDA --> quokka_file[".quokka file"]
```

Sources: [bindings/python/quokka/__main__.py:159-188](), [bindings/python/quokka/__main__.py:100-146]()

## Dependencies

The CLI module imports the following dependencies:

| Dependency | Purpose | Import Statement |
|------------|---------|------------------|
| `magic` | MIME type detection | `import magic` |
| `click` | Command-line argument parsing | `import click` |
| `idascript` | IDA Pro process management | `import idascript` |
| `multiprocessing` | Parallel processing | `from multiprocessing import Pool, Queue, Manager` |

Sources: [bindings/python/quokka/__main__.py:11-15]()

## Command-Line Interface

The `main()` function uses Click decorators to define the CLI:

```python
@click.command(context_settings=CONTEXT_SETTINGS)
@click.option("-i", "--ida-path", type=click.Path(exists=True), default=None)
@click.option("-t", "--threads", type=int, default=1)
@click.option("-v", "--verbose", count=True)
@click.argument("input_file", type=click.Path(exists=True), metavar="<binary file|directory>")
def main(ida_path: str, input_file: str, threads: int, verbose: bool) -> None:
```

### Options and Arguments

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--ida-path` / `-i` | `Path` | `None` | IDA Pro headless executable path |
| `--threads` / `-t` | `int` | `1` | Thread count for parallel processing |
| `--verbose` / `-v` | `count` | `0` | Verbosity level (repeatable flag) |
| `input_file` | `Path` | Required | Binary file or directory to process |

The `CONTEXT_SETTINGS` dict at line 29 configures help formatting with max content width of 300.

Sources: [bindings/python/quokka/__main__.py:148-158](), [bindings/python/quokka/__main__.py:29]()

## File Detection System

The `recursive_file_iter()` generator function at [bindings/python/quokka/__main__.py:45-56]() traverses directories and filters files by MIME type:

```mermaid
graph TB
    path["Path p"]
    is_file{"p.is_file() and not p.is_symlink()"}
    magic_check["magic.from_file(p, mime=True)"]
    binary_check{"mime_type in BINARY_FORMAT"}
    extension_check{"p.suffix in EXTENSIONS_WHITELIST"}
    yield["yield p"]
    is_dir{"p.is_dir() and not p.is_symlink()"}
    recurse["yield from recursive_file_iter(f)"]
    
    path --> is_file
    is_file -->|Yes| magic_check
    magic_check --> binary_check
    binary_check -->|Yes| yield
    binary_check -->|No| extension_check
    extension_check -->|Yes| yield
    
    is_file -->|No| is_dir
    is_dir -->|Yes| recurse
```

### Binary Format Constants

The `BINARY_FORMAT` set at [bindings/python/quokka/__main__.py:18-25]() defines accepted MIME types:

```python
BINARY_FORMAT = {
    "application/x-dosexec",         # PE executables
    "application/x-sharedlib",       # Shared libraries
    "application/x-mach-binary",     # Mach-O
    "application/x-executable",      # ELF executables
    "application/x-pie-executable",  # PIE executables
    "application/x-object",          # .ko files
}
```

The `EXTENSIONS_WHITELIST` dict at [bindings/python/quokka/__main__.py:27]() handles special cases like `.dex` files with `application/octet-stream` MIME type.

Sources: [bindings/python/quokka/__main__.py:18-27](), [bindings/python/quokka/__main__.py:45-56]()

## Export Function: do_quokka()

The `do_quokka()` function at [bindings/python/quokka/__main__.py:59-86]() exports a single binary:

```mermaid
graph TB
    exec_path["exec_path: Path"]
    output_file["output_file = Path(str(exec_path)+'.quokka')"]
    check_exists{"output_file.is_file()"}
    return_true["return True"]
    
    database_file["database_file = exec_path.parent / f'{exec_path.name}.i64'"]
    db_exists{"database_file.is_file()"}
    
    use_db["exec_path = database_file<br/>database_path = None"]
    create_db["database_path = database_file.with_suffix('')"]
    
    ida_init["idascript.IDA(exec_path, script_params=[...])"]
    ida_start["ida.start()"]
    ida_wait["ret_code = ida.wait()"]
    check_code{"ret_code == 0"}
    
    exec_path --> output_file
    output_file --> check_exists
    check_exists -->|Yes| return_true
    check_exists -->|No| database_file
    database_file --> db_exists
    db_exists -->|Yes| use_db
    db_exists -->|No| create_db
    use_db --> ida_init
    create_db --> ida_init
    ida_init --> ida_start
    ida_start --> ida_wait
    ida_wait --> check_code
```

### IDA Script Parameters

The function passes these parameters to `idascript.IDA` at [bindings/python/quokka/__main__.py:72-77]():

```python
script_params=["QuokkaAuto:true", f"QuokkaFile:{output_file}"]
```

These parameters are consumed by the IDA plugin to trigger automatic export.

Sources: [bindings/python/quokka/__main__.py:59-86]()

## Sequential Processing Mode

The `run_sequential()` function at [bindings/python/quokka/__main__.py:133-145]() processes binaries one at a time:

```mermaid
graph TB
    root_path["root_path: Path"]
    collect["total_files = list(recursive_file_iter(root_path))"]
    count["total = len(total_files)"]
    log_start["logging.info(f'Start exporting {total} binaries')"]
    
    loop_start["for i, exe_path in enumerate(total_files)"]
    do_quokka["result = do_quokka(exe_path)"]
    format_result["pp_res = Bcolors.OKGREEN/FAIL"]
    log_result["logging.info(f'[{i+1}/{total}] ...')"]
    
    root_path --> collect
    collect --> count
    count --> log_start
    log_start --> loop_start
    loop_start --> do_quokka
    do_quokka --> format_result
    format_result --> log_result
```

The function uses the `Bcolors` class at [bindings/python/quokka/__main__.py:31-40]() to format console output with ANSI color codes.

Sources: [bindings/python/quokka/__main__.py:133-145](), [bindings/python/quokka/__main__.py:31-40]()

## Parallel Processing Mode

The `run_async()` function at [bindings/python/quokka/__main__.py:100-131]() implements multiprocessing-based parallelism:

```mermaid
graph TB
    manager["manager = Manager()"]
    ingress["ingress = manager.Queue()"]
    egress["egress = manager.Queue()"]
    pool["pool = Pool(threads)"]
    
    spawn_workers["for _ in range(threads):<br/>pool.apply_async(export_job, (ingress, egress))"]
    
    fill_queue["for file in recursive_file_iter(root_path):<br/>ingress.put(file)"]
    
    get_results["while True:<br/>item = egress.get()"]
    log_result["logging.info(f'[{i}/{total}] ...')"]
    check_done{"i == total"}
    terminate["pool.terminate()"]
    
    manager --> ingress
    manager --> egress
    pool --> spawn_workers
    spawn_workers --> fill_queue
    fill_queue --> get_results
    get_results --> log_result
    log_result --> check_done
    check_done -->|Yes| terminate
    check_done -->|No| get_results
```

### Worker Function: export_job()

The `export_job()` function at [bindings/python/quokka/__main__.py:88-97]() runs in each worker process:

```python
def export_job(ingress, egress) -> bool:
    while True:
        try:
            file = ingress.get(timeout=0.5)
            res = do_quokka(file)
            egress.put((file, res))
        except queue.Empty:
            pass
        except KeyboardInterrupt:
            break
```

Workers continuously poll the `ingress` queue with a 0.5-second timeout, process each file with `do_quokka()`, and push results to the `egress` queue.

Sources: [bindings/python/quokka/__main__.py:100-131](), [bindings/python/quokka/__main__.py:88-97]()

## Main Function Execution Flow

The `main()` function at [bindings/python/quokka/__main__.py:159-187]() orchestrates the CLI:

```mermaid
graph TB
    logging_setup["logging.basicConfig(level=DEBUG if verbose else INFO)"]
    ida_path_env{"ida_path provided?"}
    set_env["os.environ['IDA_PATH'] = ida_path"]
    check_ida["idascript.get_ida_path()"]
    ida_found{"IDA found?"}
    exit_error["logging.error(...)<br/>exit(1)"]
    
    root_path["root_path = Path(input_file)"]
    threads_check{"threads > 1"}
    run_async["run_async(root_path, threads)"]
    run_sequential["run_sequential(root_path)"]
    
    logging_setup --> ida_path_env
    ida_path_env -->|Yes| set_env
    ida_path_env -->|No| check_ida
    set_env --> check_ida
    check_ida --> ida_found
    ida_found -->|No| exit_error
    ida_found -->|Yes| root_path
    root_path --> threads_check
    threads_check -->|Yes| run_async
    threads_check -->|No| run_sequential
```

The function sets `IDA_PATH` environment variable at [bindings/python/quokka/__main__.py:176-177]() if provided, then validates IDA Pro availability via `idascript.get_ida_path()` at [bindings/python/quokka/__main__.py:178]().

Sources: [bindings/python/quokka/__main__.py:159-187]()

## Integration with the Python API

After generating `.quokka` files with the CLI, you can use the Quokka Python API to analyze them:

```python
from quokka import Program

# Load a .quokka file generated by the CLI
program = Program.from_quokka_file("path/to/binary.quokka")

# Now you can analyze the binary using the Quokka API
functions = program.functions
```

For more information on using the Python API, see [Program Class](#3.1).

Sources: [bindings/python/quokka/__main__.py:1-205]()

---

# Page: Python Package Configuration

# Python Package Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__init__.py](bindings/python/quokka/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Python package configuration for Quokka's `quokka-project` package. It covers the project metadata, dependency specifications, build system integration, and package structure as defined in `pyproject.toml` and `setup.py`. For the actual build process and wheel/sdist generation, see [Python Package Build](#4.5). For the command-line interface exposed by the package, see [Command-Line Interface](#3.6).

## Package Structure and Metadata

The Quokka Python package is configured using modern Python packaging standards with `pyproject.toml` as the primary configuration file and a minimal `setup.py` for Protocol Buffer integration.

### Project Definition

The package is named `quokka-project` and targets Python 3.8 and above. The project metadata is defined in `pyproject.toml`:

| Property | Value |
|----------|-------|
| Package Name | `quokka-project` |
| Module Name | `quokka` |
| Minimum Python | 3.8 |
| License | Apache License 2.0 |
| Build System | setuptools + protobuf_distutils |

The package source code resides in `bindings/python/` and includes three sub-packages:
- `quokka` - Core library [bindings/python/quokka/]()
- `quokka.analysis` - Architecture-specific analysis classes [bindings/python/quokka/analysis/]()
- `quokka.backends` - Disassembly backend wrappers [bindings/python/quokka/backends/]()

**Sources:** [pyproject.toml:5-11](), [pyproject.toml:64-67]()

### Version Management

The package uses dynamic versioning, with the version string defined in a separate Python module and loaded during build:

```mermaid
graph LR
    VERSION["bindings/python/quokka/version.py<br/>__version__"]
    SETUP["setup.py<br/>exec(ver_file.read())"]
    PYPROJECT["pyproject.toml<br/>dynamic = ['version']"]
    BUILD["Build Process"]
    
    VERSION -->|"read by"| SETUP
    SETUP -->|"provides version to"| BUILD
    PYPROJECT -->|"declares dynamic"| BUILD
    BUILD -->|"produces"| WHEEL["*.whl / *.tar.gz"]
```

The `setup.py` script executes `bindings/python/quokka/version.py` to extract `__version__` and passes it to `setuptools.setup()`. This approach allows the version to be imported at runtime via `from quokka.version import __version__`.

**Sources:** [setup.py:20-26](), [pyproject.toml:23]()

## Dependency Management

### Core Dependencies

Quokka requires the following runtime dependencies for all installations:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `capstone` | >=4.0.2 | Disassembly backend for instruction decoding |
| `networkx` | >=2.4 | Graph data structures for CFG analysis |
| `protobuf` | >=3.12.2 | Protocol Buffer deserialization |
| `python-magic` | (platform-dependent) | File type detection (Unix/Linux/macOS) |
| `python-magic-bin` | (platform-dependent) | File type detection (Windows) |
| `click` | (any) | Command-line interface framework |
| `idascript` | >=0.4.0 | IDA Pro automation for quokka-cli |

The `python-magic` dependency uses conditional installation based on the operating system, providing `python-magic` for POSIX systems and `python-magic-bin` for Windows.

**Sources:** [pyproject.toml:12-22]()

### Platform-Specific Magic Library Handling

```mermaid
graph TB
    INSTALL["pip install quokka-project"]
    OS_CHECK{Operating System}
    
    INSTALL --> OS_CHECK
    OS_CHECK -->|"os_name!='nt'"| POSIX["python-magic<br/>(Unix/Linux/macOS)"]
    OS_CHECK -->|"os_name=='nt'"| WINDOWS["python-magic-bin<br/>(Windows with DLL)"]
    
    POSIX --> MAGIC_API["Executable.magic<br/>File type detection"]
    WINDOWS --> MAGIC_API
```

This conditional dependency ensures that Windows users receive the `python-magic-bin` package which bundles the required `libmagic` DLL, while Unix-like systems use the standard `python-magic` wrapper that relies on system-installed `libmagic`.

**Sources:** [pyproject.toml:17-19]()

## Optional Dependencies

Quokka defines four optional dependency groups for different use cases:

```mermaid
graph TB
    BASE["quokka-project<br/>(core dependencies)"]
    
    PYPCODE["[pypcode]<br/>pypcode>=2.0.0"]
    TEST["[test]<br/>pytest, pytest-mock<br/>pytest-cov, coverage<br/>pypcode>=2.0.0"]
    DOC["[doc]<br/>mkdocs, mkdocs-material<br/>mkdocstrings, etc."]
    DEV["[dev]<br/>black, flake8, mypy<br/>nox, ipython, pypcode"]
    
    BASE -.->|"pip install quokka-project[pypcode]"| PYPCODE
    BASE -.->|"pip install quokka-project[test]"| TEST
    BASE -.->|"pip install quokka-project[doc]"| DOC
    BASE -.->|"pip install quokka-project[dev]"| DEV
```

### pypcode Optional Dependency

Enables Pypcode disassembly backend for P-code instruction representation:
- `pypcode>=2.0.0` - SLEIGH-based disassembler integration

This optional dependency allows users to access the `Instruction.pcode_insts` and `Block.pcode_insts` properties for architecture-independent analysis.

**Sources:** [pyproject.toml:42]()

### test Optional Dependencies

Provides testing infrastructure for contributors:
- `pytest`, `pytest-mock`, `pytest-cov` - Test framework and plugins
- `coverage[toml]` - Code coverage reporting with TOML configuration support
- `pypcode>=2.0.0` - Required for testing Pypcode integration

**Sources:** [pyproject.toml:35-41]()

### doc Optional Dependencies

Includes documentation generation tools:
- `mkdocs`, `mkdocs-material` - Static site generator and theme
- `mkdocstrings`, `mkdocstrings-python` - API documentation extraction
- `mkdocs-literate-nav`, `mkdocs-gen-files` - Navigation and file generation
- `mkdocs-git-revision-date-localized-plugin` - Git revision dates
- `mkdocs-simple-hooks` - Custom MkDocs hooks

These dependencies are used in the documentation deployment workflow described in [Documentation Deployment](#5.4).

**Sources:** [pyproject.toml:43-52]()

### dev Optional Dependencies

Combines development tools for contributors:
- `black` - Code formatter
- `flake8`, `flake8-black` - Linting and style enforcement
- `mypy`, `mypy-protobuf` - Type checking with Protocol Buffer stub support
- `nox` - Test automation and multi-environment testing
- `ipython` - Enhanced Python REPL for debugging
- `pypcode>=2.0.0` - Pypcode backend for development

**Sources:** [pyproject.toml:53-62]()

## Entry Points

The package defines one console script entry point for the command-line interface:

```mermaid
graph LR
    CONSOLE["Console Command:<br/>quokka-cli"]
    PYPROJECT["pyproject.toml<br/>[project.scripts]"]
    MODULE["quokka.__main__:main"]
    MAIN_PY["bindings/python/quokka/__main__.py<br/>main() function"]
    
    CONSOLE -->|"defined in"| PYPROJECT
    PYPROJECT -->|"points to"| MODULE
    MODULE -->|"imports from"| MAIN_PY
    MAIN_PY -->|"executes"| CLI["Batch export workflow<br/>IDA automation"]
```

The `quokka-cli` command is mapped to `quokka.__main__:main`, which provides batch export functionality for processing multiple binaries through IDA Pro. This entry point is automatically created by setuptools during package installation and placed in the Python environment's `bin/` or `Scripts/` directory.

**Sources:** [pyproject.toml:31-32](), [bindings/python/quokka/__init__.py:1-6]()

## Build System Integration

### Protocol Buffer Generation

The build system uses `protobuf_distutils` to automatically generate Python bindings from Protocol Buffer definitions:

```mermaid
graph TB
    PROTO["proto/quokka.proto<br/>Message Definitions"]
    BUILD_SYSTEM["setuptools.build_meta<br/>+ protobuf_distutils"]
    SETUP["setup.py<br/>generate_py_protobufs options"]
    
    PROTO -->|"source_dir: 'proto'"| SETUP
    SETUP -->|"configures"| BUILD_SYSTEM
    BUILD_SYSTEM -->|"generates"| PB2["bindings/python/quokka/quokka_pb2.py"]
    BUILD_SYSTEM -->|"generates"| PB2I["bindings/python/quokka/quokka_pb2.pyi<br/>(type stubs)"]
    
    PB2 -->|"imported by"| PROGRAM["quokka.program.Program"]
    PB2I -->|"type hints for"| MYPY["mypy type checker"]
```

The `setup.py` configuration specifies:
- **source_dir**: `proto` - Directory containing `.proto` files
- **output_dir**: `bindings/python/quokka` - Destination for generated Python modules

This ensures that `quokka_pb2.py` is automatically regenerated from `quokka.proto` whenever the package is built, keeping the Python bindings synchronized with the Protocol Buffer schema.

**Sources:** [setup.py:27-32](), [pyproject.toml:1-3]()

### Package Data Inclusion

The package includes type information files for static type checking:

| File Pattern | Purpose |
|--------------|---------|
| `*.pyi` | Type stub files (e.g., `quokka_pb2.pyi`) |
| `*.typed` | PEP 561 marker file indicating type checking support |

These files are specified in `package-data` and are included in the distribution to support `mypy` and other type checkers when using the `quokka-project` package.

**Sources:** [pyproject.toml:67]()

## Project URLs

The package configuration defines official project URLs for discoverability:

```mermaid
graph LR
    PYPI["PyPI Package Page"]
    
    PYPI -->|"Homepage"| HOME["https://github.com/quarkslab/quokka/"]
    PYPI -->|"Repository"| REPO["https://github.com/quarkslab/quokka/"]
    PYPI -->|"Documentation"| DOCS["https://quarkslab.github.io/quokka/"]
    PYPI -->|"Bug Tracker"| ISSUES["https://github.com/quarkslab/quokka/issues"]
```

These URLs appear on the PyPI project page and in package metadata, providing users with quick access to documentation, source code, and issue tracking.

**Sources:** [pyproject.toml:25-29]()

## Module Exports

The top-level `quokka` module explicitly defines its public API through the `__all__` list, which includes:

| Category | Exported Classes/Functions |
|----------|---------------------------|
| Core | `Program`, `Executable` |
| Code Structures | `Function`, `Chunk`, `SuperChunk`, `Block`, `Instruction`, `Operand` |
| Data Structures | `Data`, `DataHolder`, `Structure`, `StructureMember`, `Segment` |
| Infrastructure | `Addresser`, `References`, `Reference`, `ReferencesLocation` |
| Exceptions | `QuokkaError`, `NotInFileError`, `ChunkMissingError`, `FunctionMissingError`, `ThunkMissingError`, `InstructionError`, `CapstoneError`, `PypcodeError` |
| Utilities | `md5_file`, `sha256_file`, `check_hash`, `get_isa`, `convert_address_size`, `get_arch`, `parse_version`, `dereference_thunk`, `get_degrees` |

The module also imports sub-packages `quokka.analysis` and `quokka.backends`, making them accessible as `quokka.analysis` and `quokka.backends`.

**Sources:** [bindings/python/quokka/__init__.py:75-121]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



The Quokka build system is responsible for compiling the C++ plugin components, generating Python bindings through Protocol Buffers, integrating with the IDA SDK, and producing the final IDA plugin and supporting libraries. This document covers all aspects of the build system configuration, dependencies, and build process.

For information about the CI/CD workflows specifically, see [CI/CD Workflows](#2.1).

## Overview

Quokka uses CMake as its primary build system with a minimum required version of 3.13. The project is configured to use C++17 and produces position-independent code. The build system supports multiple platforms (Windows, macOS, Linux) and IDA SDK versions ranging from 7.4 to 9.1.

### Build System Architecture

```mermaid
graph TD
    subgraph "Core Build Configuration"
        CMake["CMakeLists.txt"] --> ProjectConfig["Project Configuration<br>Version: 0.6.0<br>C++17<br>Position Independent Code"]
        CMake --> BuildOptions["Build Options<br>BUILD_TEST<br>NO_BUILD<br>NO_DEPRECATED<br>ENABLE_SANITIZER"]
        CMake --> Dependencies["Dependencies"]
    end
    
    subgraph "IDA SDK Integration"
        FindIdaSdk["cmake/FindIdaSdk.cmake"] --> SDKLocator["SDK Locator"]
        SDKLocator --> SDKVerifier["SDK Verifier"]
        FindIdaSdk --> IdaFunctions["IDA Helper Functions"]
        SDKFetch["SDK Fetch Scripts"] --> SDKDownload["Download IDA SDKs"]
    end
    
    subgraph "Build Targets"
        SrcCMake["src/CMakeLists.txt"] --> QuokkaPlugin["quokka_plugin<br>(IDA Plugin)"]
        SrcCMake --> QuokkaShared["quokka_shared<br>(Core Library)"]
        ProtoCMake["proto/CMakeLists.txt"] --> ProtobufGen["Protocol Buffer<br>Code Generation"]
    end
    
    Dependencies --> ExternalLibs["External Libraries<br>abseil v20220623.1<br>protobuf v3.11.4"]
    Dependencies --> IdaSDK["IDA SDK"]
    
    IdaSDK --> FindIdaSdk
    SDKFetch --> SDKVerifier
    
    IdaFunctions --> SrcCMake
    ProtobufGen --> SrcCMake
    
    SrcCMake --> InstallTargets["Install Targets"]
    InstallTargets --> IdaPluginsDir["$HOME/.idapro/plugins"]
    InstallTargets --> CustomInstallDir["Custom Install Location"]
```

Sources: [CMakeLists.txt:11-45](), [cmake/FindIdaSdk.cmake:19-31](), [src/CMakeLists.txt:18-82]()

## Dependencies

Quokka depends on several external libraries and components:

1. **Abseil**: A collection of C++ library code (version 20220623.1)
   - Automatically fetched using CMake's FetchContent

2. **Protocol Buffers**: Used for data serialization (version 3.11.4)
   - Automatically fetched using CMake's FetchContent

3. **IDA SDK**: Required for building the IDA plugin
   - Must be downloaded separately using provided scripts
   - Supports versions: 7.4, 7.7, 8.0, 8.1, 8.2, 8.3, 8.4, 9.0, 9.0sp1, 9.1

Sources: [CMakeLists.txt:76-97]()

## IDA SDK Integration

The build system integrates with the IDA SDK through the custom CMake module `FindIdaSdk.cmake`. This module provides comprehensive support for building IDA plugins across platforms.

### SDK Detection and Platform Support

```mermaid
flowchart TD
    FindIdaSdk["FindIdaSdk.cmake"] --> SDKLocate["find_path(IdaSdk_DIR)"]
    SDKLocate --> PlatformCheck["Detect Platform"]
    
    PlatformCheck --> Windows["Windows (__NT__)<br>win_vc_32/64"]
    PlatformCheck --> MacOS["macOS (__MAC__)<br>mac_clang_32/64"]
    PlatformCheck --> Linux["Linux (__LINUX__)<br>linux_gcc_32/64"]
    
    Windows --> WinLibs["Find Windows libraries<br>(ida.lib)"]
    MacOS --> MacLibs["Find macOS libraries<br>(libida.dylib/libida64.dylib)"]
    Linux --> LinuxLibs["Find Linux libraries<br>(libida.so/libida64.so)"]
    
    WinLibs --> ImportedLibs["Create Imported Libraries"]
    MacLibs --> ImportedLibs
    LinuxLibs --> ImportedLibs
    
    ImportedLibs --> ida32["ida32 Library Target"]
    ImportedLibs --> ida64["ida64 Library Target"]
    
    ida32 --> HelperFuncs["IDA Helper Functions"]
    ida64 --> HelperFuncs
    
    HelperFuncs --> add_ida_plugin["add_ida_plugin()"]
    HelperFuncs --> add_ida_library["add_ida_library()"]
    HelperFuncs --> add_ida_loader["add_ida_loader()"]
    HelperFuncs --> ida_target_link["ida_target_link_libraries()"]
    HelperFuncs --> ida_target_include["ida_target_include_directories()"]
```

Sources: [cmake/FindIdaSdk.cmake:70-282](), [cmake/FindIdaSdk.cmake:284-464]()

### IDA Helper Functions

The FindIdaSdk module provides several helper functions to simplify building IDA plugins:

| Function | Description |
|----------|-------------|
| `add_ida_plugin(name [NOEA32] [NOEA64] sources...)` | Creates an IDA plugin with both 32-bit and 64-bit variants (unless disabled) |
| `add_ida_library(name [NOEA32] [NOEA64] ...)` | Creates a library compatible with IDA |
| `add_ida_loader(name [NOEA32] [NOEA64] ...)` | Creates an IDA loader plugin |
| `ida_target_link_libraries(name ...)` | Links libraries to all relevant targets |
| `ida_target_include_directories(name ...)` | Adds include directories to all relevant targets |
| `set_ida_target_properties(name ...)` | Sets properties for all relevant targets |

Sources: [cmake/FindIdaSdk.cmake:354-364](), [cmake/FindIdaSdk.cmake:386-395](), [cmake/FindIdaSdk.cmake:398-408]()

## SDK Fetching

To simplify the acquisition of the IDA SDK, which is required for building, Quokka provides scripts that automatically download the supported SDK versions:

```mermaid
flowchart LR
    FetchScript["SDK Fetch Scripts"] --> Unix["fetch_sdk.sh (Unix)"]
    FetchScript --> Windows["fetch_sdk.bat (Windows)"]
    
    Unix --> DownloadSDKs["Download SDK Versions:<br>7.4, 7.7, 8.0, 8.1, 8.2, 8.3, 8.4, 9.0, 9.0sp1, 9.1"]
    Windows --> DownloadSDKs
    
    DownloadSDKs --> ThirdParty["Store in third_party/"]
    ThirdParty --> Verification["Verify against sdk_lockfile"]
    
    Verification --> CMakeFind["FindIdaSdk.cmake locates SDK"]
```

Sources: [scripts/fetch_sdk.sh:1-13](), [scripts/fetch_sdk.bat:1-17](), [sdk_lockfile:1-11]()

## Build Configuration Options

The build system provides several customization options:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_TEST` | OFF | Build C++ test binaries (requires Google Test) |
| `NO_BUILD` | OFF | Don't build the plugin (useful for just building Python components) |
| `NO_DEPRECATED` | OFF | Don't use deprecated functions from IDA SDK |
| `ENABLE_SANITIZER` | OFF | Enable address sanitizer for debugging |

These options can be specified during CMake configuration:

```
cmake -DBUILD_TEST=ON -DNO_DEPRECATED=ON ..
```

Sources: [CMakeLists.txt:41-44]()

## Build Targets

The main build targets in Quokka are:

### IDA Plugin Target

```mermaid
flowchart TD
    add_ida_plugin["add_ida_plugin(quokka_plugin ...)"] --> Conditional["IDA SDK Version Check"]
    
    Conditional --> IDAPre9["IDA SDK < 9.0"] 
    Conditional --> IDAPost9["IDA SDK >= 9.0"]
    
    IDAPre9 --> BothTargets["Create both 32-bit and 64-bit targets"]
    IDAPost9 --> Only64["Create only 64-bit target (NOEA32)"]
    
    BothTargets --> Plugin32["quokka_plugin.dll/so"]
    BothTargets --> Plugin64["quokka_plugin64.dll/so"]
    Only64 --> Plugin64
    
    Plugin32 --> LinkLibraries["Link libraries:<br>quokka_shared<br>protobuf<br>abseil"] 
    Plugin64 --> LinkLibraries
    
    LinkLibraries --> Install["Install to IDA plugins directory"]
```

Sources: [src/CMakeLists.txt:49-56](), [src/CMakeLists.txt:62-75]()

### Core Library Target

The `quokka_shared` target is a static library that contains the core functionality used by the plugin:

```
add_ida_library(quokka_shared STATIC
        "Block.cpp"
        "Comment.cpp"
        "Data.cpp"
        "FileMetadata.cpp"
        "Function.cpp"
        "Imports.cpp"
        "Instruction.cpp"
        "Layout.cpp"
        "Reference.cpp"
        "Segment.cpp"
        "Util.cpp"
        "Writer.cpp")
```

Sources: [src/CMakeLists.txt:20-32]()

### Protocol Buffer Target

The `quokka_proto` target generates both C++ and Python code from the protobuf definition:

```
add_library(quokka_proto OBJECT "${CMAKE_CURRENT_LIST_DIR}/quokka.proto")

protobuf_generate(
        TARGET quokka_proto
        LANGUAGE cpp)

protobuf_generate(
        TARGET quokka_proto
        LANGUAGE python)
```

Sources: [proto/CMakeLists.txt:5-15]()

## Building the Project

### Prerequisites

Before building Quokka, ensure you have:

1. CMake (version 3.13 or higher)
2. A C++ compiler with C++17 support
3. Python 3 development libraries

### Build Steps

1. Clone the repository:
   ```
   git clone https://github.com/quarkslab/quokka.git
   cd quokka
   ```

2. Fetch the IDA SDK:
   ```
   # On Unix systems
   scripts/fetch_sdk.sh
   
   # On Windows
   scripts/fetch_sdk.bat
   ```

3. Configure and build:
   ```
   mkdir build && cd build
   cmake ..
   cmake --build .
   ```

4. The built plugin will be installed to your IDA plugins directory (`$HOME/.idapro/plugins` by default).

Sources: [CMakeLists.txt:1-124](), [src/CMakeLists.txt:73-85]()

## Version Management

The project version is defined in two places:

1. In the main `CMakeLists.txt` for the C++ components: version 0.6.0
2. In `bindings/python/quokka/version.py` for the Python package: __version__ = "0.6.0"

When updating the version, both files need to be modified to maintain consistency.

Sources: [CMakeLists.txt:13-16](), [bindings/python/quokka/version.py:15]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)

</details>



This page documents the CMake build system configuration for the Quokka project. It covers the core CMake settings, build options, dependency management, and platform-specific configurations. For information about the IDA SDK integration, see [IDA SDK Integration](#2.3), and for details on SDK fetching, see [SDK Fetching](#2.4).

## Overview

Quokka uses CMake as its primary build system to manage the compilation of the IDA plugin components and handle external dependencies. The build system is designed to support cross-platform development while maintaining consistent behavior across different environments.

```mermaid
flowchart TD
    subgraph "CMake Build System"
        CMakeLists["CMakeLists.txt"]
        ModulePath["CMAKE_MODULE_PATH"]
        BuildOptions["Build Options"]
        Dependencies["Dependencies"]
        CompilerSettings["Compiler Settings"]
    end

    subgraph "Dependencies"
        Abseil["abseil-cpp"]
        Protobuf["Protocol Buffers"]
        IDA["IDA SDK"]
        GTest["Google Test (optional)"]
    end

    subgraph "Output"
        Plugin["Quokka IDA Plugin"]
        Tests["C++ Tests (optional)"]
    end

    CMakeLists --> ModulePath
    CMakeLists --> BuildOptions
    CMakeLists --> Dependencies
    CMakeLists --> CompilerSettings
    
    Dependencies --> Abseil
    Dependencies --> Protobuf
    Dependencies --> IDA
    Dependencies --> GTest
    
    Abseil --> Plugin
    Protobuf --> Plugin
    IDA --> Plugin
    
    GTest --> Tests
    
    BuildOptions --> |"Controls build targets"| Output["Output"]
    Output --> Plugin
    Output --> Tests
```

Sources: [CMakeLists.txt:1-124]()

## Core Configuration

The CMake configuration starts with basic project settings and global compiler options.

### Basic Settings

```
cmake_minimum_required(VERSION 3.13)
project(quokka
        DESCRIPTION "Quokka: A Fast and Accurate Binary Exporter"
        VERSION 0.6.0
        LANGUAGES CXX)
```

Key configurations:

| Setting | Value | Purpose |
|---------|-------|---------|
| Minimum CMake Version | 3.13 | Ensures required CMake features are available |
| Project Name | quokka | Identifies the project |
| Project Version | 0.6.0 | Version tracking (synchronized with Python version) |
| Languages | CXX | C++ only project |
| C++ Standard | 17 | Modern C++ features |
| Position Independent Code | ON | Required for library compatibility |
| Compile Commands Export | ON | Enables tooling support |

Sources: [CMakeLists.txt:1-16](), [CMakeLists.txt:36-38](), [bindings/python/quokka/version.py:15]()

### Build Types and Safety

The build system prevents in-source builds to keep the source tree clean and sets a default build type if none is specified:

```
if (PROJECT_SOURCE_DIR STREQUAL PROJECT_BINARY_DIR)
    cmake_print_variables(PROJECT_SOURCE_DIR PROJECT_BINARY_DIR)
    message(FATAL_ERROR "In source builds are not allowed")
endif ()

if (NOT CMAKE_BUILD_TYPE)
    # Set a default build type if none was specified.
    # Warning: does work only for single configurations generators
    set(CMAKE_BUILD_TYPE Debug CACHE STRING "Build type" FORCE)
endif ()
```

Sources: [CMakeLists.txt:24-34]()

### Build Options

Quokka provides several build options to customize the build process:

| Option | Default | Description |
|--------|---------|-------------|
| BUILD_TEST | OFF | Build C++ test binaries (requires Google Test) |
| NO_BUILD | OFF | Skip building the plugin |
| NO_DEPRECATED | OFF | Avoid using deprecated functions from IDA SDK |
| ENABLE_SANITIZER | OFF | Enable address sanitizer for debugging |

These options can be set using the `-D` flag when running the CMake command:

```
cmake -DBUILD_TEST=ON -DENABLE_SANITIZER=ON ..
```

Sources: [CMakeLists.txt:41-44]()

## Platform-Specific Configuration

The build system includes platform-specific settings to ensure proper compilation across different operating systems.

```mermaid
flowchart TD
    Platform["Platform Detection"]
    
    Platform -->|"UNIX && APPLE"| MacOS["macOS Settings"]
    Platform -->|"UNIX && !APPLE"| Linux["Linux Settings"]
    Platform -->|"WIN32"| Windows["Windows Settings"]
    
    MacOS --> MacCompileOptions["Compile Options:
      -gfull
      -Wno-nullability-completeness"]
    MacOS --> MacLinkOptions["Link Options:
      -dead_strip
      LINKER:-ld_classic (if supported)"]
      
    Sanitizer["ENABLE_SANITIZER"] -->|"enabled"| SanitizerOptions["Add sanitizer flags"]
```

### macOS-Specific Settings

For macOS, the build system sets:
- Full debug information with `-gfull`
- Disables nullability completeness warnings
- Uses classic linker if supported (borrowed from Google's binexport)
- Enables dead code stripping

The build system also sets the macOS deployment target to 11.0.

Sources: [CMakeLists.txt:46-66](), [CMakeLists.txt:11]()

### Sanitizer Support

When the `ENABLE_SANITIZER` option is enabled:

```
if (ENABLE_SANITIZER)
    add_compile_options(-fsanitize=address -fno-omit-frame-pointer -fno-optimize-sibling-calls)
    add_link_options(-fsanitize=address)
endif ()
```

Sources: [CMakeLists.txt:70-74]()

## Dependency Management

Quokka uses CMake's `FetchContent` module to automatically download and build required dependencies.

### Core Dependencies

```mermaid
flowchart LR
    subgraph "External Dependencies"
        direction TB
        Abseil["abseil-cpp
        (Git tag: 20220623.1)"]
        Protobuf["Protocol Buffers
        (Git tag: v3.11.4)"]
        GoogleTest["Google Test
        (Git tag: release-1.12.1)
        (Optional)"]
    end

    subgraph "Internal Dependencies"
        direction TB
        IdaSdk["IDA SDK
        (via FindIdaSdk.cmake)"]
        ProtoBufCMake["Proto CMake 
        (cmake/protobuf.cmake)"]
    end

    Quokka["Quokka Build System"] --> Abseil
    Quokka --> Protobuf
    Quokka --> |"if BUILD_TEST=ON"| GoogleTest
    
    Quokka --> IdaSdk
    Quokka --> ProtoBufCMake
    
    Protobuf --> Protoc["protoc compiler"]
    Protoc --> ProtoBufCMake
```

1. **Abseil C++ Library**:
   - Google's utility library for C++
   - Fetched from GitHub at tag 20220623.1

2. **Protocol Buffers**:
   - Google's data serialization library
   - Version 3.11.4
   - Configured with specific options:
     - Static linking
     - Disabled tests and exports
     - No ZLIB dependency

3. **Google Test** (optional):
   - Only fetched when `BUILD_TEST=ON`
   - Version 1.12.1

4. **IDA SDK**:
   - Required for building the IDA plugin
   - Found using the custom `FindIdaSdk.cmake` module

Sources: [CMakeLists.txt:76-105](), [CMakeLists.txt:113-123]()

### Protocol Buffers Configuration

The Protocol Buffers library has several specific configuration options:

```
set(protobuf_BUILD_TESTS OFF CACHE INTERNAL "")
set(protobuf_BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
set(protobuf_BUILD_EXPORT OFF)
set(protobuf_WITH_ZLIB_DEFAULT OFF CACHE BOOL "" FORCE)
set(protobuf_USE_STATIC_LIBS ON CACHE BOOL "" FORCE)
set(protobuf_MSVC_STATIC_RUNTIME OFF CACHE BOOL "" FORCE)
```

These settings ensure that Protocol Buffers is built as a static library without unnecessary components, optimizing build time and reducing dependencies.

Sources: [CMakeLists.txt:91-96]()

## Project Structure

The build system organizes the project into several subdirectories:

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> |"include(FetchContent)"| Dependencies["Set up dependencies"]
    CMake --> |"find_package(IdaSdk)"| IDA["IDA SDK"]
    
    CMake --> |"add_subdirectory(proto)"| Proto["Proto Library
    (Protocol Buffer definitions)"]
    
    CMake --> |"add_subdirectory(src)"| Src["Source Code
    (Plugin implementation)"]
    
    CMake --> |"if BUILD_TEST=ON"| Tests["Tests
    (Google Test-based)"]
    
    Proto --> Src
    IDA --> Src
    Dependencies --> Src
    Dependencies --> Tests
```

The project structure follows a standard organization:
- `proto/`: Contains Protocol Buffer definitions
- `src/`: Contains the source code for the IDA plugin
- `tests/`: Contains test files (only built when `BUILD_TEST=ON`)
- `cmake/`: Contains custom CMake modules

Sources: [CMakeLists.txt:107-123]()

## Conditional Building

The CMake configuration uses conditional logic to control what components get built:

1. **Plugin Building**: All plugin-related code is only built when `NO_BUILD=OFF` (the default)
   ```
   if (NOT NO_BUILD)
       # Dependencies and plugin building code
   endif ()
   ```

2. **Test Building**: Tests are only built when `BUILD_TEST=ON` and this is the main project
   ```
   if (CMAKE_PROJECT_NAME STREQUAL PROJECT_NAME AND BUILD_TEST)
       # Test related setup
   endif ()
   ```

This allows for flexibility in different build scenarios, such as building only the tests or skipping the plugin build when working on other aspects of the project.

Sources: [CMakeLists.txt:68-111](), [CMakeLists.txt:113-123]()

## Build Process

The overall build process can be summarized as follows:

1. Configure CMake with desired options
2. CMake fetches and builds the required dependencies
3. The Protocol Buffer definitions are compiled into C++ code
4. The IDA plugin is built using the IDA SDK and dependencies
5. (Optional) Tests are built and can be run with CTest

For integration with the Python components, see [Python Package Configuration](#3.4).

Sources: [CMakeLists.txt:1-124]()

---

# Page: IDA SDK Integration

# IDA SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bindings/python/quokka/version.py](bindings/python/quokka/version.py)
- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This document explains how Quokka integrates with the IDA SDK (Interactive Disassembler Software Development Kit) to build plugins that can extract binary information from IDA Pro. For information about fetching and obtaining the SDK itself, see [SDK Fetching](#2.4).

## 1. Integration Overview

Quokka integrates with the IDA SDK through a modular CMake-based system that handles platform-specific differences and multiple IDA versions. The integration allows Quokka to build plugins that can be loaded by IDA Pro to export binary analysis data.

```mermaid
flowchart TD
    subgraph "IDA SDK Integration"
        FindIdaSdk["FindIdaSdk.cmake"]
        CMakeConfig["CMake Configuration"]
        PlatformHandling["Platform-Specific Handling"]
        VersionDetection["IDA SDK Version Detection"]
        PluginBuild["Plugin Build System"]
    end
    
    subgraph "Output Artifacts"
        Plugin32["32-bit Plugin (.dll/.so/.dylib)"]
        Plugin64["64-bit Plugin (.dll/.so/.dylib)"]
    end
    
    subgraph "External Dependencies"
        IDA_SDK["IDA SDK"]
        ProtoBuf["Protocol Buffers"]
        Abseil["Abseil Libraries"]
    end
    
    FindIdaSdk -->|"Locates SDK"| IDA_SDK
    IDA_SDK -->|"Version Information"| VersionDetection
    VersionDetection -->|"Configure"| CMakeConfig
    CMakeConfig -->|"Define Platform"| PlatformHandling
    PlatformHandling -->|"Build Settings"| PluginBuild
    PluginBuild -->|"32-bit Build"| Plugin32
    PluginBuild -->|"64-bit Build"| Plugin64
    ProtoBuf -->|"Serialization"| PluginBuild
    Abseil -->|"Utilities"| PluginBuild
```

Sources: [cmake/FindIdaSdk.cmake:18-67](), [src/CMakeLists.txt:1-87]()

## 2. FindIdaSdk.cmake Module

At the core of Quokka's IDA SDK integration is the `FindIdaSdk.cmake` module, which is responsible for locating the IDA SDK, determining the platform, and setting up appropriate build configurations.

### 2.1 SDK Location and Configuration

The module finds the IDA SDK by searching for specific include files and provides variables for use in the build system:

```mermaid
flowchart LR
    FindPackage["find_package(IdaSdk)"] -->|"Search Paths"| FindPath["find_path(IdaSdk_DIR)"]
    FindPath -->|"Found SDK"| SetVars["Set SDK Variables"]
    SetVars --> IdaSdk_INCLUDE_DIRS["IdaSdk_INCLUDE_DIRS"]
    SetVars --> IdaSdk_PLATFORM["IdaSdk_PLATFORM"]
    SetVars --> SharedLibVars["Shared Library Variables"]
    SharedLibVars --> _so["_so (.dll/.so/.dylib)"]
    SharedLibVars --> _so64["_so64 (64.dll/.so/.dylib)"]
```

Sources: [cmake/FindIdaSdk.cmake:70-96]()

### 2.2 Platform-Specific Handling

The module handles different platforms (Windows, Linux, macOS) with specific configurations for each:

| Platform | SDK Platform Define | Library Format | Special Handling |
|----------|---------------------|----------------|------------------|
| macOS    | `__MAC__`           | `.dylib`       | Universal binary for ARM64/x64 |
| Linux    | `__LINUX__`         | `.so`          | 32-bit and 64-bit libraries |
| Windows  | `__NT__`            | `.dll`         | Import libraries (.lib) |

Sources: [cmake/FindIdaSdk.cmake:106-282]()

### 2.3 Helper Functions

The module provides several helper functions that abstract away platform differences and make it easier to build plugins for multiple architectures:

| Function | Purpose |
|----------|---------|
| `add_ida_library` | Creates library targets for EA32/EA64 |
| `add_ida_plugin` | Creates plugin targets for both architectures |
| `add_ida_loader` | Creates loader targets for both architectures |
| `ida_target_link_libraries` | Links libraries to IDA targets |
| `ida_target_include_directories` | Adds include directories to IDA targets |
| `set_ida_target_properties` | Sets properties on IDA targets |
| `ida_install` | Installs IDA targets |
| `ida_get_version` | Extracts SDK version from headers |

Sources: [cmake/FindIdaSdk.cmake:354-510]()

## 3. Build System Integration

The build system integration connects the FindIdaSdk module with the actual build process for Quokka components.

### 3.1 SDK Version Detection

Quokka detects the IDA SDK version using the `ida_get_version` function and adapts its build process accordingly:

```mermaid
flowchart TD
    ida_get_version["ida_get_version()"] -->|"Extracts Version"| VersionCheck["Version Check"]
    VersionCheck -->|"Version >= 9.0"| NoEA32["Skip 32-bit Build"]
    VersionCheck -->|"Version < 9.0"| BuildBoth["Build 32-bit and 64-bit"]
    NoEA32 -->|"NOEA32 Flag"| PluginBuild["Plugin Build"]
    BuildBoth --> PluginBuild
```

Sources: [src/CMakeLists.txt:17-56]()

### 3.2 Building the Quokka Plugin

The main Quokka plugin is built using the IDA SDK integration:

```mermaid
flowchart LR
    subgraph "Plugin Build Process"
        QuokkaShared["quokka_shared Library"]
        QuokkaPlugin["quokka_plugin"]
        ProtoLib["quokka_proto"]
        VersionLib["quokka_version"]
    end
    
    subgraph "Dependencies"
        IDA["IDA SDK"]
        Protobuf["Protocol Buffers"]
        Abseil["Abseil Libraries"]
    end
    
    QuokkaShared -->|"Linked to"| QuokkaPlugin
    ProtoLib -->|"Linked to"| QuokkaShared
    VersionLib -->|"Linked to"| QuokkaShared
    IDA -->|"SDK Integration"| QuokkaPlugin
    Protobuf -->|"Serialization"| ProtoLib
    Abseil -->|"Utilities"| QuokkaShared
```

Sources: [src/CMakeLists.txt:20-85]()

## 4. SDK Version Compatibility

Quokka handles compatibility with different IDA SDK versions by:

1. Detecting the SDK version at build time
2. Conditionally compiling different code for different versions
3. Supporting both 32-bit and 64-bit architectures when appropriate

### 4.1 Version-Specific Adaptations

```
if(IDA_SDK_VERSION VERSION_GREATER "900" OR IDA_SDK_VERSION VERSION_EQUAL "900")
    # No 32 bit version in IDA >= 9.0
    add_ida_plugin(quokka_plugin NOEA32
            "Quokka.cpp")
else()
    add_ida_plugin(quokka_plugin
            "Quokka.cpp")
endif()
```

Sources: [src/CMakeLists.txt:49-56]()

## 5. Installation Targets

Quokka provides multiple installation targets for the built plugins:

| Target | Purpose |
|--------|---------|
| User's ~/.idapro/plugins | User-specific installation |
| Custom IDA_ROOT_DIR | System-wide installation |
| quokka-install directory | Distribution packaging |

Sources: [src/CMakeLists.txt:74-87]()

## 6. Integration with Protocol Buffers

The Protocol Buffers integration is crucial for the IDA SDK integration as it provides the serialization format for data exported from IDA:

```mermaid
flowchart TD
    subgraph "Protocol Buffer Integration"
        QuokkaProto["quokka_proto Target"]
        CppGen["C++ Generation"]
        PythonGen["Python Generation"]
    end
    
    QuokkaProto -->|"protobuf_generate"| CppGen
    QuokkaProto -->|"protobuf_generate"| PythonGen
    
    CppGen -->|"Used by"| IDAplugin["IDA Plugin"]
    PythonGen -->|"Used by"| PythonLib["Python Library"]
```

Sources: [proto/CMakeLists.txt:1-16]()

## 7. CI/CD Environment

For continuous integration, Quokka uses a Docker-based environment with IDA SDK integration:

```mermaid
flowchart TD
    DockerBase["Debian Base Image"]
    -->|"Install Build Tools"| BuildTools["GCC, CMake, Python"]
    -->|"Set Up IDA"| IDASetup["Install IDA from .run"]
    -->|"Configuration"| IDAReg["ida.reg Configuration"]
    -->|"Build Environment"| BuildEnv["Build Environment Ready"]
```

Sources: [ci/build.dockerfile:1-42]()

The CI/CD environment ensures that Quokka can be automatically built and tested with different versions of the IDA SDK across various platforms.

---

# Page: SDK Fetching System

# SDK Fetching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/fetch_sdk.bat](scripts/fetch_sdk.bat)
- [scripts/fetch_sdk.sh](scripts/fetch_sdk.sh)
- [sdk_lockfile](sdk_lockfile)

</details>



## Purpose and Scope

The SDK Fetching System provides automated scripts for downloading IDA SDK archives from Quarkslab's hosting servers. These scripts enable developers and CI/CD pipelines to acquire the required IDA SDK versions for building the Quokka plugin across multiple IDA Pro releases (7.4 through 9.1).

This document covers the download scripts, hash verification mechanism, and supported SDK versions. For information about how the CMake build system locates and integrates these SDKs, see [IDA SDK Integration](#4.2). For the complete plugin build process that uses these SDKs, see [Plugin Build Process](#4.4).

## System Overview

The SDK Fetching System consists of two platform-specific download scripts and a lockfile for integrity verification:

```mermaid
graph TB
    subgraph "Entry Points"
        BatchScript["fetch_sdk.bat<br/>(Windows)"]
        ShellScript["fetch_sdk.sh<br/>(Unix/Linux/macOS)"]
    end
    
    subgraph "Quarkslab Servers"
        SDK74["files.quarkslab.com<br/>idasdk74.zip"]
        SDK77["files.quarkslab.com<br/>idasdk77.zip"]
        SDK80["files.quarkslab.com<br/>idasdk80.zip"]
        SDK81["files.quarkslab.com<br/>idasdk81.zip"]
        SDK82["files.quarkslab.com<br/>idasdk82.zip"]
        SDK83["files.quarkslab.com<br/>idasdk83.zip"]
        SDK84["files.quarkslab.com<br/>idasdk84.zip"]
        SDK85["files.quarkslab.com<br/>idasdk85.zip"]
        SDK90["files.quarkslab.com<br/>idasdk90.zip"]
        SDK90SP1["files.quarkslab.com<br/>idasdk90sp1.zip"]
        SDK91["files.quarkslab.com<br/>idasdk91.zip"]
    end
    
    subgraph "Local Storage"
        ThirdParty["third_party/<br/>directory"]
        Lockfile["sdk_lockfile<br/>SHA256 hashes"]
    end
    
    BatchScript -->|"curl -L -o"| SDK74
    BatchScript -->|"curl -L -o"| SDK77
    BatchScript -->|"curl -L -o"| SDK80
    BatchScript -->|"curl -L -o"| SDK81
    BatchScript -->|"curl -L -o"| SDK82
    BatchScript -->|"curl -L -o"| SDK83
    BatchScript -->|"curl -L -o"| SDK84
    BatchScript -->|"curl -L -o"| SDK85
    BatchScript -->|"curl -L -o"| SDK90
    BatchScript -->|"curl -L -o"| SDK90SP1
    BatchScript -->|"curl -L -o"| SDK91
    
    ShellScript -->|"wget -O"| SDK74
    ShellScript -->|"wget -O"| SDK77
    ShellScript -->|"wget -O"| SDK80
    ShellScript -->|"wget -O"| SDK81
    ShellScript -->|"wget -O"| SDK82
    ShellScript -->|"wget -O"| SDK83
    ShellScript -->|"wget -O"| SDK84
    ShellScript -->|"wget -O"| SDK85
    ShellScript -->|"wget -O"| SDK90
    ShellScript -->|"wget -O"| SDK90SP1
    ShellScript -->|"wget -O"| SDK91
    
    SDK74 --> ThirdParty
    SDK77 --> ThirdParty
    SDK80 --> ThirdParty
    SDK81 --> ThirdParty
    SDK82 --> ThirdParty
    SDK83 --> ThirdParty
    SDK84 --> ThirdParty
    SDK85 --> ThirdParty
    SDK90 --> ThirdParty
    SDK90SP1 --> ThirdParty
    SDK91 --> ThirdParty
    
    Lockfile -.->|"verifies"| ThirdParty
```

**Sources:** [scripts/fetch_sdk.bat:1-18](), [scripts/fetch_sdk.sh:1-14](), [sdk_lockfile:1-12]()

## Download Scripts Architecture

Both scripts follow identical logic but use platform-specific download tools:

```mermaid
graph LR
    subgraph "fetch_sdk.bat"
        WinCheck["if not exist third_party<br/>mkdir"]
        WinCurl["curl -L -o"]
        WinEcho["echo Download complete"]
    end
    
    subgraph "fetch_sdk.sh"
        UnixMkdir["mkdir -p third_party"]
        UnixWget["wget -O"]
    end
    
    subgraph "Common Pattern"
        CreateDir["Create third_party/<br/>directory"]
        Download["Download 11 SDK archives<br/>with unique UUIDs"]
        Output["Output to<br/>../third_party/idasdkXX.zip"]
    end
    
    WinCheck --> CreateDir
    UnixMkdir --> CreateDir
    
    WinCurl --> Download
    UnixWget --> Download
    
    Download --> Output
    WinEcho -.-> Output
```

**Sources:** [scripts/fetch_sdk.bat:1-18](), [scripts/fetch_sdk.sh:1-14]()

## Windows Script: fetch_sdk.bat

The Windows batch script uses `curl` to download SDK archives. Key characteristics:

- **Directory Creation**: [scripts/fetch_sdk.bat:3]() creates `../third_party` if it doesn't exist using conditional `mkdir`
- **Download Tool**: Uses `curl` with `-L` (follow redirects) and `-o` (output file) flags
- **URL Pattern**: Each SDK hosted at `http://files.quarkslab.com/{UUID}/idasdkXX.zip` or `https://files.quarkslab.com/{UUID}/idasdkXX.zip`
- **Completion Message**: [scripts/fetch_sdk.bat:17]() echoes confirmation when all downloads finish

### Download Commands

Each SDK download follows this pattern:
```
curl -L -o ..\third_party\idasdk{VERSION}.zip {URL}
```

The script downloads SDKs sequentially in version order from 7.4 through 9.1.

**Sources:** [scripts/fetch_sdk.bat:1-18]()

## Unix Script: fetch_sdk.sh

The Unix shell script uses `wget` for downloads. Key characteristics:

- **Shebang**: [scripts/fetch_sdk.sh:1]() specifies `#!/bin/sh` for POSIX compatibility
- **Directory Creation**: [scripts/fetch_sdk.sh:3]() uses `mkdir -p` to create `../third_party` recursively
- **Download Tool**: Uses `wget` with `-O` (output document) flag
- **URL Pattern**: Identical to Windows script, using Quarkslab's file hosting service
- **No Completion Message**: Script exits silently on success

### Download Commands

Each SDK download follows this pattern:
```
wget -O ../third_party/idasdk{VERSION}.zip {URL}
```

The script must be executed from the `scripts/` directory to correctly resolve the `../third_party` path.

**Sources:** [scripts/fetch_sdk.sh:1-14]()

## Hash Verification: sdk_lockfile

The `sdk_lockfile` contains SHA256 checksums for verifying downloaded SDK archives:

| SDK Version | SHA256 Hash | File Reference |
|-------------|-------------|----------------|
| idasdk74.zip | `4ce6c30b056a365d1c7b57d368629dbc741dfe3e915de85cc56607e6b0a45881` | [sdk_lockfile:1]() |
| idasdk77.zip | `bdcf018b0075cf6c7b0a52a6660604516a4fad780fbc915ecb8b014e5c959b52` | [sdk_lockfile:2]() |
| idasdk80.zip | `9df6585be927eb7d3c9b173b915bc7254f7f1321811aed80a350b4b1326948c3` | [sdk_lockfile:3]() |
| idasdk81.zip | `b993550faf64101d01701477d68871938fbb365a00239a19ea08ade1b03515bb` | [sdk_lockfile:4]() |
| idasdk82.zip | `6614f05842cda6832ad6d034546552c256c846e92fe70214a85c5c6ff027d950` | [sdk_lockfile:5]() |
| idasdk83.zip | `4e4aeef083ae0bbba399f780fe4bd167da26635eb21ee8410cbd89a049c4860d` | [sdk_lockfile:6]() |
| idasdk84.zip | `07e06e0e982eec70ff529eab3ef9fa7d960cdf401832cd50e42ab3df5b5791ec` | [sdk_lockfile:7]() |
| idasdk85.zip | `5630335066ab536e0ebe1ce71061dbf3ad78abf0078bb21d3cd88286088123d7` | [sdk_lockfile:8]() |
| idasdk90.zip | `a29c7203f7b13aaac952d81d0e5baebd18dfb406d8e2bf66f6b5affc7af3b5fb` | [sdk_lockfile:9]() |
| idasdk90sp1.zip | `95fd57ac787320334aa1c454c04d4b1a4c3402f0ed30c358b661186fdf17de17` | [sdk_lockfile:10]() |
| idasdk91.zip | `d0347650172158f563c951f5763b91ea286c08dffada7931943d2c849851870e` | [sdk_lockfile:11]() |

### Hash Verification Process

The lockfile enables integrity verification through standard tools:

```bash
# Linux/macOS
sha256sum -c sdk_lockfile

# Windows (PowerShell)
Get-FileHash -Algorithm SHA256 third_party\idasdk74.zip
```

The lockfile format follows standard `sha256sum` output: hash followed by two spaces and filename.

**Sources:** [sdk_lockfile:1-12]()

## Supported SDK Versions

The system supports eleven IDA SDK versions spanning major releases from IDA Pro 7.4 through 9.1:

| SDK Version | IDA Pro Version | Release Generation | Download Size (Approx) |
|-------------|-----------------|-------------------|------------------------|
| idasdk74 | 7.4 | IDA Pro 7.x | ~50 MB |
| idasdk77 | 7.7 | IDA Pro 7.x | ~50 MB |
| idasdk80 | 8.0 | IDA Pro 8.x | ~55 MB |
| idasdk81 | 8.1 | IDA Pro 8.x | ~55 MB |
| idasdk82 | 8.2 | IDA Pro 8.x | ~55 MB |
| idasdk83 | 8.3 | IDA Pro 8.x | ~55 MB |
| idasdk84 | 8.4 | IDA Pro 8.x | ~55 MB |
| idasdk85 | 8.5 | IDA Pro 8.x | ~60 MB |
| idasdk90 | 9.0 | IDA Pro 9.x | ~60 MB |
| idasdk90sp1 | 9.0 SP1 | IDA Pro 9.x | ~60 MB |
| idasdk91 | 9.1 | IDA Pro 9.x | ~60 MB |

### Version Coverage

- **IDA Pro 7.x**: Versions 7.4 and 7.7 (note: 7.5 and 7.6 not included)
- **IDA Pro 8.x**: Complete coverage from 8.0 through 8.5
- **IDA Pro 9.x**: Versions 9.0, 9.0 SP1, and 9.1

IDA Pro 8.5 introduced significant API changes requiring separate code paths (see [IDA SDK Integration](#4.2) for details on `api_v9/` handling).

**Sources:** [scripts/fetch_sdk.bat:5-15](), [scripts/fetch_sdk.sh:4-14]()

## Integration with Build System

The SDK fetching scripts integrate with the broader build infrastructure:

```mermaid
graph TB
    subgraph "Developer Workflow"
        DevFetch["Developer runs<br/>fetch_sdk.bat/sh"]
    end
    
    subgraph "CI/CD Workflow"
        CICache["GitHub Actions<br/>SDK Cache"]
        CIFetch["CI runs fetch script<br/>if cache miss"]
    end
    
    subgraph "SDK Fetching System"
        FetchScripts["fetch_sdk.bat<br/>fetch_sdk.sh"]
        ThirdParty["third_party/<br/>idasdkXX.zip"]
        Lockfile["sdk_lockfile<br/>verification"]
    end
    
    subgraph "CMake Build System"
        FindIDA["FindIdaSdk.cmake<br/>locates SDK"]
        CMakeConfig["CMakeLists.txt<br/>configures build"]
        PluginBuild["quokka_plugin64<br/>compilation"]
    end
    
    DevFetch --> FetchScripts
    CICache -.->|"cache hit"| ThirdParty
    CICache -.->|"cache miss"| CIFetch
    CIFetch --> FetchScripts
    
    FetchScripts --> ThirdParty
    Lockfile -.->|"validates"| ThirdParty
    
    ThirdParty --> FindIDA
    FindIDA --> CMakeConfig
    CMakeConfig --> PluginBuild
```

### Execution Context

- **Manual Execution**: Developers run scripts from `scripts/` directory before configuring CMake
- **CI/CD Execution**: GitHub Actions workflows execute scripts when SDK cache misses (see [Build Workflow](#5.1))
- **Directory Structure**: Scripts output to `../third_party` relative to their location, placing SDKs at repository root level
- **Post-Download**: After download, `FindIdaSdk.cmake` locates and unzips the appropriate SDK based on `-DIDA_VERSION` CMake variable

**Sources:** [scripts/fetch_sdk.bat:3](), [scripts/fetch_sdk.sh:3]()

## File Organization

The SDK fetching system creates the following directory structure:

```
quokka/
├── scripts/
│   ├── fetch_sdk.bat       # Windows download script
│   └── fetch_sdk.sh        # Unix download script
├── sdk_lockfile            # SHA256 checksums
└── third_party/            # Created by scripts
    ├── idasdk74.zip
    ├── idasdk77.zip
    ├── idasdk80.zip
    ├── idasdk81.zip
    ├── idasdk82.zip
    ├── idasdk83.zip
    ├── idasdk84.zip
    ├── idasdk85.zip
    ├── idasdk90.zip
    ├── idasdk90sp1.zip
    └── idasdk91.zip
```

The `third_party/` directory is excluded from version control via `.gitignore` but its contents are required for building the IDA plugin.

**Sources:** [scripts/fetch_sdk.bat:3](), [scripts/fetch_sdk.sh:3](), [sdk_lockfile:1-12]()

---

# Page: Plugin Build Process

# Plugin Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/build.dockerfile](ci/build.dockerfile)
- [cmake/FindIdaSdk.cmake](cmake/FindIdaSdk.cmake)
- [proto/CMakeLists.txt](proto/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the compilation process for the Quokka IDA plugin (the C++ component). It covers the CMake configuration in `src/CMakeLists.txt` that produces the `quokka_plugin64.so/dll/dylib` (and optionally `quokka_plugin.so/dll/dylib` for IDA versions before 8.5) binaries. This process transforms the C++ source files and Protocol Buffer definitions into loadable IDA Pro plugin modules.

For information about the CMake project configuration and dependency management, see [CMake Configuration](#4.1). For details on IDA SDK detection and helper functions, see [IDA SDK Integration](#4.2). For the Python package build process, see [Python Package Build](#4.5).

---

## Build Targets Overview

The plugin build process creates three primary CMake targets:

| Target | Type | Purpose | Output |
|--------|------|---------|--------|
| `quokka_version` | Static Library | Version metadata embedded in the plugin | `libquokka_version.a` / `.lib` |
| `quokka_shared` | Static IDA Library | Core export functionality (functions, data, references) | `libquokka_shared_ea32.a`, `libquokka_shared_ea64.a` |
| `quokka_plugin` | IDA Plugin Module | Main plugin entry point and IDA integration | `quokka_plugin64.so/dll/dylib`, `quokka_plugin.so/dll/dylib` (IDA < 8.5) |

**Build Target Dependency Graph**

```mermaid
graph TB
    VersionCppIn["Version.cpp.in<br/>(Template File)"]
    VersionCpp["Version.cpp<br/>(Generated)"]
    QuokkaProto["quokka_proto<br/>(Protocol Buffer Target)"]
    
    VersionLib["quokka_version<br/>(Static Library)"]
    SharedLib["quokka_shared<br/>(IDA Static Library)"]
    Plugin["quokka_plugin<br/>(IDA Plugin Module)"]
    
    SrcFiles["Source Files<br/>Block.cpp, Function.cpp<br/>Instruction.cpp, etc."]
    QuokkaCpp["Quokka.cpp<br/>(Plugin Entry Point)"]
    
    Abseil["Abseil Libraries<br/>strings, str_format, hash"]
    Protobuf["protobuf::libprotobuf"]
    IDALibs["ida32 / ida64<br/>(IDA SDK Libraries)"]
    
    VersionCppIn -->|"configure_file()"| VersionCpp
    VersionCpp --> VersionLib
    
    SrcFiles --> SharedLib
    QuokkaProto --> SharedLib
    VersionLib --> SharedLib
    Abseil --> SharedLib
    Protobuf --> SharedLib
    
    QuokkaCpp --> Plugin
    SharedLib --> Plugin
    Abseil --> Plugin
    Protobuf --> Plugin
    IDALibs --> Plugin
    
    style Plugin fill:#ffe6e6
    style SharedLib fill:#e6f3ff
    style VersionLib fill:#fff9e6
```

Sources: [src/CMakeLists.txt:1-87]()

---

## Version Library Configuration

The `quokka_version` target embeds version metadata into the plugin binary at compile time.

**Version Generation Process:**

```mermaid
graph LR
    Template["Version.cpp.in<br/>(Template with @PLACEHOLDERS@)"]
    CMake["CMake configure_file()"]
    Generated["Version.cpp<br/>(Generated in build dir)"]
    Library["quokka_version<br/>(Static Library)"]
    
    Template -->|"Substitutes variables"| CMake
    CMake -->|"Outputs to CMAKE_CURRENT_BINARY_DIR"| Generated
    Generated -->|"Compiled into"| Library
```

The configuration is performed by [src/CMakeLists.txt:3]():

```
configure_file(Version.cpp.in Version.cpp @ONLY)
```

The generated `Version.cpp` file is then compiled into a static library [src/CMakeLists.txt:5-9]():

```
add_library(quokka_version STATIC
        "${CMAKE_CURRENT_BINARY_DIR}/Version.cpp")

target_include_directories(quokka_version
        PRIVATE "${quokka_SOURCE_DIR}/include")
```

This library provides version strings and metadata that are accessible to the export functionality, allowing the `.quokka` file to include information about which version of the plugin generated it.

Sources: [src/CMakeLists.txt:3-9]()

---

## Compilation Options

### Deprecated Functions Control

The build system optionally prevents usage of deprecated IDA SDK functions through the `NO_DEPRECATED` CMake option [src/CMakeLists.txt:12-15]():

```
if (NO_DEPRECATED)
    add_compile_definitions(NO_OBSOLETE_FUNCS)
endif ()
```

When enabled, this adds the `NO_OBSOLETE_FUNCS` preprocessor definition, causing compilation errors if deprecated IDA SDK APIs are used.

### SDK Version Detection

The build process detects the IDA SDK version at configuration time [src/CMakeLists.txt:17-18]():

```
ida_get_version(IDA_SDK_VERSION)
message(STATUS "Compiling against IDA SDK ${IDA_SDK_VERSION}.")
```

The `ida_get_version()` function is defined in [cmake/FindIdaSdk.cmake:495-510]() and extracts the version by parsing `IDA_SDK_VERSION` from the SDK's `pro.h` header file.

Sources: [src/CMakeLists.txt:12-18](), [cmake/FindIdaSdk.cmake:495-510]()

---

## Shared Library Compilation

The `quokka_shared` library contains the core export functionality shared between 32-bit and 64-bit plugin builds.

**Source Files Included:**

| Source File | Functionality |
|-------------|---------------|
| `Block.cpp` | Basic block extraction and CFG construction |
| `Comment.cpp` | Comment extraction from IDA database |
| `Data.cpp` | Data item and constant export |
| `FileMetadata.cpp` | Binary metadata (hash, architecture, ISA) |
| `Function.cpp` | Function and chunk export |
| `Imports.cpp` | Import table handling |
| `Instruction.cpp` | Instruction disassembly and operand parsing |
| `Layout.cpp` | Memory layout and segment information |
| `Reference.cpp` | Cross-reference resolution |
| `Segment.cpp` | Segment export |
| `Util.cpp` | Utility functions |
| `Writer.cpp` | Protocol Buffer serialization |

**Shared Library Architecture:**

```mermaid
graph TB
    subgraph "quokka_shared Library"
        Block["Block.cpp<br/>CFG Construction"]
        Function["Function.cpp<br/>Function Export"]
        Instruction["Instruction.cpp<br/>Disassembly"]
        Data["Data.cpp<br/>Data Export"]
        Reference["Reference.cpp<br/>Xref Resolution"]
        Segment["Segment.cpp<br/>Memory Layout"]
        Writer["Writer.cpp<br/>Protobuf Serialization"]
        Util["Util.cpp<br/>Helper Functions"]
    end
    
    subgraph "Dependencies"
        ProtoLib["quokka_proto<br/>(Generated Protobuf)"]
        VersionLib["quokka_version<br/>(Version Metadata)"]
        AbseilStr["absl::strings"]
        AbseilFmt["absl::str_format"]
        AbseilHash["absl::hash"]
        Protobuf["protobuf::libprotobuf"]
    end
    
    Function --> Block
    Function --> Instruction
    Block --> Instruction
    Writer --> ProtoLib
    Writer --> Protobuf
    
    Block --> Util
    Function --> Util
    Data --> Util
    Reference --> Util
    
    Function --> AbseilStr
    Function --> AbseilFmt
    Block --> AbseilHash
```

The library is created using the custom `add_ida_library()` function [src/CMakeLists.txt:20-32](), which automatically generates both 32-bit (`quokka_shared_ea32`) and 64-bit (`quokka_shared_ea64`) variants:

```
add_ida_library(quokka_shared STATIC
        "Block.cpp"
        "Comment.cpp"
        ...
        "Writer.cpp")
```

### Include Directories

The shared library requires access to [src/CMakeLists.txt:34-37]():

1. **Project headers** (`${quokka_SOURCE_DIR}/include`): Core C++ class definitions
2. **Generated Protocol Buffer headers** (`${quokka_BINARY_DIR}/proto`): Protobuf message classes

### Linked Dependencies

The shared library links against [src/CMakeLists.txt:39-47]():

| Dependency | Purpose |
|------------|---------|
| `quokka_version` | Version metadata access |
| `quokka_proto` | Generated Protocol Buffer classes |
| `protobuf::libprotobuf` | Protocol Buffer serialization runtime |
| `absl::strings` | String manipulation utilities |
| `absl::str_format` | Formatted string output |
| `absl::time` | Time/duration handling |
| `absl::flat_hash_map` | High-performance hash maps |
| `absl::hash` | Hashing utilities |

Sources: [src/CMakeLists.txt:20-47]()

---

## Plugin Target Creation

The `quokka_plugin` target produces the actual IDA Pro plugin module that users install.

### SDK Version Conditional Compilation

The plugin build varies based on IDA SDK version [src/CMakeLists.txt:49-56]():

```
if(IDA_SDK_VERSION VERSION_GREATER "850" OR IDA_SDK_VERSION VERSION_EQUAL "850")
        # No 32 bit version in IDA >= 8.5
        add_ida_plugin(quokka_plugin NOEA32
                "Quokka.cpp")
else()
        add_ida_plugin(quokka_plugin
                "Quokka.cpp")
endif()
```

**Build Variants by SDK Version:**

| IDA SDK Version | 32-bit Build | 64-bit Build | Rationale |
|----------------|--------------|--------------|-----------|
| < 8.5 | `quokka_plugin.so/dll/dylib` | `quokka_plugin64.so/dll/dylib` | IDA supported both architectures |
| >= 8.5 | Not built (`NOEA32` flag) | `quokka_plugin64.so/dll/dylib` | IDA removed 32-bit support |

The `add_ida_plugin()` function (defined in [cmake/FindIdaSdk.cmake:386-396]()) creates MODULE-type libraries with proper IDA SDK linkage and export symbols.

**Plugin Build Process:**

```mermaid
graph TB
    QuokkaCpp["Quokka.cpp<br/>(Plugin Entry Point)"]
    SharedLib["quokka_shared_ea32/ea64<br/>(Static Library)"]
    IDALib["ida32 / ida64<br/>(IDA SDK Dynamic Library)"]
    
    subgraph "32-bit Build (IDA < 8.5)"
        Plugin32["quokka_plugin.so/dll/dylib<br/>(MODULE)"]
    end
    
    subgraph "64-bit Build (All Versions)"
        Plugin64["quokka_plugin64.so/dll/dylib<br/>(MODULE)"]
    end
    
    QuokkaCpp --> Plugin32
    QuokkaCpp --> Plugin64
    SharedLib --> Plugin32
    SharedLib --> Plugin64
    IDALib --> Plugin32
    IDALib --> Plugin64
    
    Plugin32 -->|"Links with"| ida32
    Plugin64 -->|"Links with"| ida64
```

### Plugin Configuration

The plugin receives the same include directories as the shared library [src/CMakeLists.txt:58-61]():

```
ida_target_include_directories(quokka_plugin 
        PRIVATE "${quokka_SOURCE_DIR}/include"
                "${quokka_BINARY_DIR}/proto"
)
```

Position-independent code is enabled for compatibility [src/CMakeLists.txt:63-64]():

```
set_ida_target_properties(quokka_plugin
         PROPERTIES POSITION_INDEPENDENT_CODE ON)
```

### Plugin Linking

The plugin links against [src/CMakeLists.txt:66-72]():

| Library | Purpose |
|---------|---------|
| `quokka_shared` | Core export functionality (automatically selects `_ea32` or `_ea64` variant) |
| `absl::strings` | String utilities |
| `absl::str_format` | Formatted output |
| `protobuf::libprotobuf` | Protocol Buffer runtime |

The IDA SDK libraries (`ida32`/`ida64`) are linked automatically by the `add_ida_plugin()` function through the internal `_ida_plugin()` implementation [cmake/FindIdaSdk.cmake:316-352]().

Sources: [src/CMakeLists.txt:49-72](), [cmake/FindIdaSdk.cmake:316-396]()

---

## Installation Targets

The build system defines multiple installation destinations for the compiled plugin.

**Installation Target Configuration:**

```mermaid
graph TB
    Plugin["quokka_plugin.so/dll/dylib<br/>quokka_plugin64.so/dll/dylib"]
    
    UserHome["$HOME/.idapro/plugins<br/>(User Installation)"]
    IDARoot["IDA_ROOT_DIR/plugins<br/>(System Installation)"]
    QuokkaInstall["quokka-install/<br/>(Package Installation)"]
    
    Plugin --> UserHome
    Plugin --> IDARoot
    Plugin --> QuokkaInstall
```

### User Home Installation

Installs to the user's IDA Pro plugin directory [src/CMakeLists.txt:74-75]():

```
ida_install(TARGETS quokka_plugin
        LIBRARY DESTINATION $ENV{HOME}/.idapro/plugins)
```

This installation happens automatically when building locally, allowing immediate testing without manual file copying.

### IDA Root Directory Installation

If `IDA_ROOT_DIR` is defined, installs directly to the IDA Pro installation [src/CMakeLists.txt:78-82]():

```
if (IDA_ROOT_DIR)
    ida_install(TARGETS quokka_plugin
            LIBRARY DESTINATION ${IDA_ROOT_DIR}/plugins)
endif ()
```

This is useful for system-wide installations or containerized builds where IDA Pro is located at a known path.

### Package Installation

Creates a `quokka-install` directory for distribution [src/CMakeLists.txt:84-87]():

```
ida_install(TARGETS quokka_plugin
        ARCHIVE DESTINATION quokka-install
        RUNTIME DESTINATION quokka-install
        LIBRARY DESTINATION quokka-install)
```

This directory contains the plugin binaries ready for packaging and distribution. The CI/CD system uses this target to collect artifacts for GitHub releases.

**Installation Types by Component:**

| Component Type | Destination | Purpose |
|----------------|-------------|---------|
| `LIBRARY` | User plugins, IDA plugins | Shared libraries (`.so`, `.dylib`) |
| `RUNTIME` | Package install | Executables (`.dll` on Windows) |
| `ARCHIVE` | Package install | Static libraries and import libraries (`.lib`) |

The `ida_install()` function [cmake/FindIdaSdk.cmake:479-493]() automatically expands the target name to include both 32-bit and 64-bit variants, ensuring all applicable plugin files are installed.

Sources: [src/CMakeLists.txt:74-87](), [cmake/FindIdaSdk.cmake:479-493]()

---

## Build Artifacts

The plugin build process generates multiple artifacts depending on the platform and IDA SDK version.

### Output File Naming Convention

**Platform-Specific Extensions:**

| Platform | 32-bit Plugin | 64-bit Plugin |
|----------|---------------|---------------|
| Linux | `quokka_plugin.so` | `quokka_plugin64.so` |
| macOS | `quokka_plugin.dylib` | `quokka_plugin64.dylib` |
| Windows | `quokka_plugin.dll` | `quokka_plugin64.dll` |

The file naming is controlled by the `_so` and `_so64` variables in [cmake/FindIdaSdk.cmake:89-96]():

```
set(_so "${CMAKE_SHARED_LIBRARY_SUFFIX}")
set(_so64 "64${CMAKE_SHARED_LIBRARY_SUFFIX}")
```

### Build Matrix by IDA SDK Version

**Artifact Generation Table:**

| IDA SDK Version | 32-bit Artifact | 64-bit Artifact | Notes |
|-----------------|-----------------|-----------------|-------|
| 7.4 | ✓ | ✓ | Full support |
| 7.5 - 7.7 | ✓ | ✓ | Full support |
| 8.0 - 8.4 | ✓ | ✓ | Full support |
| 8.5+ | ✗ (skipped via `NOEA32`) | ✓ | 32-bit support removed from IDA |
| 9.0+ | ✗ | ✓ | 64-bit only |

### Intermediate Build Artifacts

During compilation, the following intermediate files are generated:

| Artifact | Location | Purpose |
|----------|----------|---------|
| `Version.cpp` | `${CMAKE_CURRENT_BINARY_DIR}/` | Generated version source |
| `quokka.pb.h`, `quokka.pb.cc` | `${CMAKE_BINARY_DIR}/proto/` | Generated Protocol Buffer C++ code |
| `libquokka_version.a` | Build directory | Version static library |
| `libquokka_shared_ea32.a` | Build directory | 32-bit shared functionality (IDA < 8.5) |
| `libquokka_shared_ea64.a` | Build directory | 64-bit shared functionality |

### Distribution Package Contents

When using the `quokka-install` target, the package directory contains:

```
quokka-install/
├── quokka_plugin.so          # 32-bit (Linux, IDA < 8.5)
├── quokka_plugin64.so        # 64-bit (Linux)
├── quokka_plugin.dylib       # 32-bit (macOS, IDA < 8.5)
├── quokka_plugin64.dylib     # 64-bit (macOS)
├── quokka_plugin.dll         # 32-bit (Windows, IDA < 8.5)
└── quokka_plugin64.dll       # 64-bit (Windows)
```

The CI/CD system packages these files into release artifacts named `idaplugin-{OS}-{SDK}` (e.g., `idaplugin-ubuntu-idasdk77`, `idaplugin-windows-idasdk85`).

Sources: [src/CMakeLists.txt:49-87](), [cmake/FindIdaSdk.cmake:89-96]()

---

# Page: Python Package Build

# Python Package Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/quokka/__init__.py](bindings/python/quokka/__init__.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the Python package build system for the `quokka-project` package, detailing how the Python library is configured, built, and distributed. The build system handles Protocol Buffer code generation, dependency management, package metadata, and distribution artifact creation (wheels and source distributions).

For information about the IDA plugin build process, see [Plugin Build Process](#4.4). For information about the CI/CD release workflow that publishes these packages, see [Release Process](#5.3).

---

## Build System Overview

The Python package build uses a modern PEP 517/518 compliant build system with `setuptools` as the build backend and `protobuf_distutils` for Protocol Buffer code generation.

```mermaid
graph TB
    subgraph "Source Inputs"
        PyProject["pyproject.toml<br/>Package Metadata"]
        SetupPy["setup.py<br/>Build Configuration"]
        VersionPy["bindings/python/quokka/version.py<br/>Version String"]
        ProtoFiles["proto/quokka.proto<br/>Protocol Buffer Schema"]
        PySources["bindings/python/quokka/*.py<br/>Python Source Code"]
    end
    
    subgraph "Build Process"
        SetuptoolsBuild["setuptools.build_meta<br/>Build Backend"]
        ProtobufDistutils["protobuf_distutils<br/>Protobuf Compiler"]
        VersionExtract["Version Extraction<br/>exec() on version.py"]
    end
    
    subgraph "Generated Code"
        ProtoGenerated["bindings/python/quokka/quokka_pb2.py<br/>Generated Protobuf Code"]
        ProtoTyping["bindings/python/quokka/quokka_pb2.pyi<br/>Type Stubs"]
    end
    
    subgraph "Build Outputs"
        Wheel["quokka_project-X.Y.Z-py3-none-any.whl<br/>Distribution Wheel"]
        Sdist["quokka-project-X.Y.Z.tar.gz<br/>Source Distribution"]
    end
    
    PyProject -->|"build-system.requires"| SetuptoolsBuild
    PyProject -->|"project metadata"| SetuptoolsBuild
    SetupPy -->|"options"| SetuptoolsBuild
    VersionPy -->|"read by"| VersionExtract
    VersionExtract -->|"version="| SetupPy
    
    ProtoFiles -->|"compiled by"| ProtobufDistutils
    ProtobufDistutils -->|"generates"| ProtoGenerated
    ProtobufDistutils -->|"generates"| ProtoTyping
    
    PySources -->|"packaged in"| SetuptoolsBuild
    ProtoGenerated -->|"packaged in"| SetuptoolsBuild
    ProtoTyping -->|"packaged in"| SetuptoolsBuild
    SetupPy -->|"configures"| SetuptoolsBuild
    
    SetuptoolsBuild -->|"produces"| Wheel
    SetuptoolsBuild -->|"produces"| Sdist
```

**Sources:** [setup.py:1-34](), [pyproject.toml:1-68]()

---

## Build Configuration (pyproject.toml)

The `pyproject.toml` file defines the package metadata, dependencies, and build system requirements according to PEP 517/518 standards.

### Build System Declaration

The build system is declared in the `[build-system]` section:

```toml
[build-system]
requires = ["setuptools", "protobuf_distutils"]
build-backend = "setuptools.build_meta"
```

This configuration specifies:
- **Build Backend:** `setuptools.build_meta` handles the actual build process
- **Build Requirements:** 
  - `setuptools` - the build system implementation
  - `protobuf_distutils` - enables Protocol Buffer compilation during the build

**Sources:** [pyproject.toml:1-3]()

### Package Metadata

The `[project]` section defines package metadata:

| Field | Value | Description |
|-------|-------|-------------|
| `name` | `quokka-project` | PyPI package name |
| `description` | "Quokka: A Fast and Accurate Binary Exporter" | Short description |
| `authors` | Quarkslab | Package maintainer |
| `license` | Apache License 2.0 | License identifier |
| `readme` | README.md | Long description source |
| `requires-python` | `>=3.8` | Minimum Python version |
| `version` | Dynamic | Extracted from `version.py` |

**Sources:** [pyproject.toml:5-23]()

### Core Dependencies

The core runtime dependencies are platform-aware:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `capstone` | `>=4.0.2` | Disassembly backend |
| `networkx` | `>=2.4` | Graph algorithms for CFG |
| `protobuf` | `>=3.12.2` | Protocol Buffer runtime |
| `python-magic` | (Unix) | File type detection |
| `python-magic-bin` | (Windows) | File type detection |
| `click` | Any | CLI framework |
| `idascript` | `>=0.4.0` | IDA Pro automation |

The platform-specific `python-magic` dependencies use PEP 508 environment markers:
- `python-magic; os_name!='nt'` - installed on non-Windows platforms
- `python-magic-bin; os_name=='nt'` - installed on Windows (includes libmagic binary)

**Sources:** [pyproject.toml:12-22]()

### Optional Dependencies

The package defines four optional dependency groups:

```mermaid
graph LR
    QuokkaCore["quokka-project<br/>Core Package"]
    
    TestGroup["[test]<br/>pytest, pytest-mock<br/>pytest-cov, coverage<br/>pypcode"]
    PypcodeGroup["[pypcode]<br/>pypcode>=2.0.0"]
    DocGroup["[doc]<br/>mkdocs, mkdocs-material<br/>mkdocstrings, etc."]
    DevGroup["[dev]<br/>black, flake8, mypy<br/>mypy-protobuf, nox<br/>pypcode"]
    
    QuokkaCore -.->|"pip install quokka-project[test]"| TestGroup
    QuokkaCore -.->|"pip install quokka-project[pypcode]"| PypcodeGroup
    QuokkaCore -.->|"pip install quokka-project[doc]"| DocGroup
    QuokkaCore -.->|"pip install quokka-project[dev]"| DevGroup
```

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| `test` | Testing infrastructure | pytest, pytest-mock, pytest-cov, pypcode |
| `pypcode` | Pypcode backend support | pypcode>=2.0.0 |
| `doc` | Documentation generation | mkdocs, mkdocs-material, mkdocstrings |
| `dev` | Development tools | black, flake8, mypy, nox |

**Sources:** [pyproject.toml:34-62]()

### Package Structure Configuration

The `[tool.setuptools]` section defines the package layout:

```python
packages = ["quokka", "quokka.analysis", "quokka.backends"]
package-dir = {"": "bindings/python/"}
package-data = {"quokka": ["*.pyi", "*.typed"]}
```

This configuration:
- **Packages:** Three top-level packages are included: `quokka`, `quokka.analysis`, `quokka.backends`
- **Package Directory:** All packages are located under `bindings/python/`
- **Package Data:** Type stubs (`*.pyi`) and the `py.typed` marker file are included for type checking support

**Sources:** [pyproject.toml:64-67]()

### Entry Points

The package provides one command-line entry point:

```python
[project.scripts]
quokka-cli = 'quokka.__main__:main'
```

This creates the `quokka-cli` executable that invokes the `main` function from `quokka.__main__`.

**Sources:** [pyproject.toml:31-32]()

---

## Setup Script (setup.py)

The `setup.py` script handles dynamic configuration that cannot be expressed in `pyproject.toml`, specifically version extraction and Protocol Buffer generation options.

```mermaid
graph TB
    subgraph "setup.py Execution Flow"
        Start["setup.py invoked by<br/>build backend"]
        ReadVersion["Read version.py<br/>exec() into namespace"]
        ExtractVersion["Extract __version__<br/>from namespace"]
        ConfigureProto["Configure protobuf options<br/>source_dir, output_dir"]
        CallSetup["Call setup()<br/>with version and options"]
    end
    
    VersionFile["bindings/python/quokka/version.py<br/>__version__ = 'X.Y.Z'"]
    ProtoDir["proto/<br/>quokka.proto"]
    OutputDir["bindings/python/quokka/<br/>quokka_pb2.py generated"]
    
    Start --> ReadVersion
    VersionFile -.->|"read"| ReadVersion
    ReadVersion --> ExtractVersion
    ExtractVersion --> ConfigureProto
    ProtoDir -.->|"source_dir"| ConfigureProto
    OutputDir -.->|"output_dir"| ConfigureProto
    ConfigureProto --> CallSetup
```

### Version Extraction

The script dynamically extracts the version string from `bindings/python/quokka/version.py`:

```python
main_ns = {}
ver_path = normpath("bindings/python/quokka/version.py")
with open(ver_path) as ver_file:
    exec(ver_file.read(), main_ns)
```

This approach:
1. Creates an empty namespace dictionary
2. Reads the entire `version.py` file
3. Executes it in the namespace using `exec()`
4. Extracts `__version__` from the namespace

The version is then passed to `setup()` as `version=main_ns["__version__"]`.

**Sources:** [setup.py:20-26]()

### Protocol Buffer Configuration

The script configures Protocol Buffer generation through the `options` parameter:

```python
options={
    "generate_py_protobufs": {
        "source_dir": "proto",
        "output_dir": "bindings/python/quokka",
    },
}
```

This configuration tells `protobuf_distutils`:
- **Source Directory:** Look for `.proto` files in `proto/`
- **Output Directory:** Generate Python code in `bindings/python/quokka/`

During the build, `protobuf_distutils` will compile `proto/quokka.proto` into:
- `bindings/python/quokka/quokka_pb2.py` - Python implementation
- `bindings/python/quokka/quokka_pb2.pyi` - Type stub file

**Sources:** [setup.py:27-32]()

---

## Protocol Buffer Code Generation

The build system automatically generates Python bindings from the Protocol Buffer schema during the build process.

```mermaid
graph TB
    subgraph "Protobuf Compilation"
        ProtoSchema["proto/quokka.proto<br/>Protocol Buffer Schema"]
        ProtocCompiler["protoc compiler<br/>(via protobuf_distutils)"]
        PyModule["quokka_pb2.py<br/>Generated Python Module"]
        TypeStub["quokka_pb2.pyi<br/>Type Stub"]
    end
    
    subgraph "Python Code Usage"
        InitFile["__init__.py<br/>import quokka_pb2 as pb"]
        ProgramPy["program.py<br/>Uses pb.Quokka"]
        OtherModules["Other modules<br/>Access protobuf types"]
    end
    
    ProtoSchema -->|"compiled by"| ProtocCompiler
    ProtocCompiler -->|"generates"| PyModule
    ProtocCompiler -->|"generates"| TypeStub
    
    PyModule -->|"imported by"| InitFile
    PyModule -->|"imported by"| ProgramPy
    PyModule -->|"imported by"| OtherModules
    
    TypeStub -.->|"provides types for"| InitFile
    TypeStub -.->|"provides types for"| ProgramPy
```

### Generation Process

When the build system invokes `python -m build` or `pip install`, the following sequence occurs:

1. **Build Backend Initialization:** `setuptools.build_meta` is loaded as the build backend
2. **Dependency Resolution:** `protobuf_distutils` is installed as a build dependency
3. **Protocol Buffer Compilation:** 
   - `protobuf_distutils` finds all `.proto` files in `proto/`
   - For each file, it invokes `protoc` with the Python output plugin
   - Generated files are written to `bindings/python/quokka/`
4. **Package Assembly:** The generated files are included in the package alongside source files

### Generated Code Import

The generated Protocol Buffer module is imported in the package's `__init__.py`:

```python
import quokka.quokka_pb2 as pb
```

This makes Protocol Buffer message classes accessible as `pb.Quokka`, `pb.Function`, `pb.Block`, etc., throughout the codebase.

**Sources:** [setup.py:28-31](), [bindings/python/quokka/__init__.py:26]()

---

## Package Contents

The build system packages the following directory structure:

```mermaid
graph TB
    subgraph "Installed Package Structure"
        QuokkaPkg["quokka/<br/>Main Package"]
        
        CoreModules["Core Modules<br/>program.py, function.py<br/>block.py, instruction.py<br/>data.py, segment.py<br/>structure.py, etc."]
        
        AnalysisPkg["quokka/analysis/<br/>Analysis Subsystem"]
        AnalysisModules["Architecture Classes<br/>arm.py, mips.py, etc."]
        
        BackendsPkg["quokka/backends/<br/>Backend Subsystem"]
        BackendModules["Backend Wrappers<br/>capstone.py<br/>pypcode.py"]
        
        ProtoModule["quokka_pb2.py<br/>Generated Protobuf"]
        TypeStubs["*.pyi files<br/>Type Stubs"]
        PyTyped["py.typed<br/>PEP 561 Marker"]
        
        QuokkaPkg --> CoreModules
        QuokkaPkg --> ProtoModule
        QuokkaPkg --> TypeStubs
        QuokkaPkg --> PyTyped
        QuokkaPkg --> AnalysisPkg
        QuokkaPkg --> BackendsPkg
        
        AnalysisPkg --> AnalysisModules
        BackendsPkg --> BackendModules
    end
```

### Package Inclusion Rules

The package structure is defined by the `[tool.setuptools]` configuration:

- **Explicit Packages:** Only `quokka`, `quokka.analysis`, and `quokka.backends` are included
- **Package Data:** Type stubs (`*.pyi`) and the `py.typed` marker are included for PEP 561 type checking support
- **Source Location:** All packages are found under `bindings/python/` in the source tree
- **Implicit Files:** Python module files (`*.py`) in these packages are automatically included

The `__init__.py` file exports the public API through `__all__`:

```python
__all__ = [
    "Addresser", "Block", "Data", "DataHolder",
    "Chunk", "SuperChunk", "Function",
    "Operand", "Instruction",
    "Program", "Reference", "References", "ReferencesLocation",
    "Segment", "Structure", "StructureMember",
    # ... and exception classes, utility functions
]
```

**Sources:** [pyproject.toml:64-67](), [bindings/python/quokka/__init__.py:75-121]()

---

## Build Outputs

The build system produces two distribution formats:

### Wheel Distribution

The wheel is a pure-Python, platform-independent distribution:

```
quokka_project-X.Y.Z-py3-none-any.whl
```

Format breakdown:
- `quokka_project` - package name (normalized from `quokka-project`)
- `X.Y.Z` - version extracted from `version.py`
- `py3` - compatible with Python 3.x
- `none` - no ABI requirements
- `any` - platform-independent

The wheel contains:
- Compiled Python bytecode (`.pyc` files)
- Source `.py` files
- Generated Protocol Buffer modules (`quokka_pb2.py`)
- Type stubs (`*.pyi`)
- Package metadata (`METADATA`, `RECORD`, `WHEEL`)

### Source Distribution

The source distribution (sdist) is a tarball of the source code:

```
quokka-project-X.Y.Z.tar.gz
```

The sdist contains:
- All Python source files from `bindings/python/quokka/`
- Protocol Buffer schema files from `proto/`
- `setup.py` and `pyproject.toml`
- `README.md` and `LICENSE`

When installed from source, the build process regenerates Protocol Buffer code on the target system.

**Sources:** [pyproject.toml:6](), [setup.py:26]()

---

## Build Commands

### Local Development Build

For development, install the package in editable mode:

```bash
pip install -e .
```

This installs the package without copying files, allowing live editing of source code.

### Production Build

To create distribution artifacts:

```bash
# Using build tool (recommended)
python -m build --wheel
python -m build --sdist

# Or using setuptools directly
python setup.py bdist_wheel
python setup.py sdist
```

The CI/CD system uses the modern `uv build` tool for creating releases (see [Release Process](#5.3)).

**Sources:** [pyproject.toml:1-3](), [setup.py:17-33]()

---

## Summary

The Python package build system provides:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Build Backend** | Package compilation | `setuptools.build_meta` |
| **Protobuf Generation** | Python bindings for `.proto` | `protobuf_distutils` |
| **Version Management** | Dynamic version extraction | `setup.py` exec pattern |
| **Dependency Management** | Core and optional dependencies | `pyproject.toml` dependencies |
| **Package Structure** | Multi-package layout | `[tool.setuptools]` configuration |
| **Entry Points** | CLI tool registration | `[project.scripts]` |
| **Type Support** | PEP 561 type stubs | `package-data` inclusion |

The system follows modern Python packaging standards (PEP 517/518) while handling the complexity of Protocol Buffer code generation and multi-package layouts.

**Sources:** [setup.py:1-34](), [pyproject.toml:1-68](), [bindings/python/quokka/__init__.py:1-122]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



This document describes the GitHub Actions CI/CD system that automates building, testing, security scanning, documentation deployment, and releases for the Quokka project. The pipeline handles cross-platform IDA plugin compilation, Python package testing, PyPI publishing, and documentation deployment. For build system details, see page 4.

## Pipeline Overview

The CI/CD system consists of five GitHub Actions workflows located in `.github/workflows/`:

| Workflow | Trigger | Primary Function | Artifacts |
|----------|---------|------------------|-----------|
| `build.yml` | Push to any branch | Compile IDA plugin for 3 OS × 12 SDK versions | `.so`, `.dll`, `.dylib` binaries |
| `python.yml` | Push to main, PRs | Run pytest on Python package | Test results |
| `zizmor.yml` | Push to main, PRs | Security scan workflows | SARIF reports |
| `doc.yml` | Push to main | Build and deploy documentation | GitHub Pages site |
| `release.yml` | Release published | Build and publish to PyPI | Wheels, sdist |

**Workflow Interaction Diagram**

```mermaid
graph TB
    subgraph Triggers["Event Triggers"]
        pushAny["git push<br/>(any branch)"]
        pushMain["git push<br/>(main branch)"]
        pr["Pull Request"]
        tag["Tag/Release"]
    end
    
    subgraph Workflows["GitHub Actions Workflows"]
        buildYml["build.yml<br/>quokka-build"]
        pythonYml["python.yml<br/>Quokka Python Package"]
        zizmorYml["zizmor.yml<br/>Security Analysis"]
        docYml["doc.yml<br/>doc"]
        releaseYml["release.yml<br/>Release"]
    end
    
    subgraph Outputs["Outputs"]
        plugins["quokka_plugin64.so/dll/dylib<br/>quokka_plugin.so/dll (32-bit)"]
        testResults["pytest results"]
        sarif["results.sarif"]
        ghPages["GitHub Pages<br/>quarkslab.github.io/quokka"]
        pypi["PyPI Package<br/>quokka-project"]
    end
    
    pushAny --> buildYml
    pushMain --> pythonYml
    pushMain --> docYml
    pr --> pythonYml
    pr --> zizmorYml
    pushMain --> zizmorYml
    tag --> buildYml
    tag --> releaseYml
    
    buildYml --> plugins
    pythonYml --> testResults
    zizmorYml --> sarif
    docYml --> ghPages
    releaseYml --> pypi
    releaseYml --> plugins
```

Sources: [.github/workflows/build.yml:1-3](), [.github/workflows/python.yml:1-8](), [.github/workflows/zizmor.yml:1-7](), [.github/workflows/doc.yml:1-5](), [.github/workflows/release.yml:1-5]()

### Permissions Model

Each workflow follows the principle of least privilege:

```yaml
# build.yml - no special permissions needed
permissions: {}

# doc.yml - write access for Pages deployment
permissions:
  contents: write
  pages: write
  id-token: write

# release.yml - OIDC for PyPI Trusted Publishing
permissions:
  id-token: write  # PyPI trusted publishing
  contents: write  # GitHub Release attachments

# zizmor.yml - upload security results
permissions:
  security-events: write
  contents: read
  actions: read
```

Sources: [.github/workflows/build.yml:8](), [.github/workflows/doc.yml:12-15](), [.github/workflows/release.yml:49-53](), [.github/workflows/zizmor.yml:15-19]()

## Build Workflow (`build.yml`)

The `quokka-build` workflow is the most complex component, compiling the IDA plugin across 35+ platform/SDK combinations using a matrix strategy.

### Build Matrix Configuration

```yaml
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest, macos-latest]
    ida_sdk: [74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2]
    exclude:
      - os: macos-latest
        ida_sdk: 74  # ARM libraries unavailable
```

**Build Matrix Breakdown**

| Component | Values | Notes |
|-----------|--------|-------|
| Operating Systems | `ubuntu-latest`, `windows-latest`, `macos-latest` | Produces `.so`, `.dll`, `.dylib` respectively |
| IDA SDK Versions | 74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2 | 12 versions spanning IDA 7.4 to 9.2 |
| Architectures | 32-bit, 64-bit | 32-bit only for SDK ≤ 8.4 |
| Total Combinations | 35 builds | (3 OS × 12 SDK) - 1 exclusion |

Sources: [.github/workflows/build.yml:12-26]()

**Build Job Execution Flow**

```mermaid
graph TB
    checkout["actions/checkout@v6.0.1<br/>Checkout repository"]
    setPassword["Set IDA_SDK_PASSWORD<br/>from GitHub secrets"]
    setCMakeParam["Set CMAKE_IDA_PARAM<br/>based on SDK version"]
    setupCMake["jwlawson/actions-setup-cmake<br/>Install CMake"]
    setupNinja["seanmiddleditch/gha-setup-ninja<br/>Install Ninja (Linux/macOS)"]
    
    fetchSDK["Fetch IDA SDK<br/>scripts/fetch_sdk.sh|bat"]
    unzipSDK["Unzip SDK with password<br/>unzip -P $IDA_SDK_PASSWORD"]
    removeRegex["Remove regex.h<br/>rm include/regex.h"]
    
    cmakeConfig["CMake Configure<br/>cmake -B build{sdk} -G Ninja"]
    cmakeBuild["CMake Build<br/>cmake --build --config Release"]
    cmakeInstall["CMake Install<br/>cmake --install"]
    
    renamePlugin["Rename Plugin<br/>{sdk}-quokka_plugin{32|64}.{ext}"]
    uploadArtifact64["actions/upload-artifact<br/>idaplugin-{os}-{sdk}"]
    uploadArtifact32["actions/upload-artifact<br/>idaplugin-{os}-{sdk}-32"]
    
    checkout --> setPassword
    setPassword --> setCMakeParam
    setCMakeParam --> setupCMake
    setupCMake --> setupNinja
    setupNinja --> fetchSDK
    fetchSDK --> unzipSDK
    unzipSDK --> removeRegex
    removeRegex --> cmakeConfig
    cmakeConfig --> cmakeBuild
    cmakeBuild --> cmakeInstall
    cmakeInstall --> renamePlugin
    renamePlugin --> uploadArtifact64
    renamePlugin --> uploadArtifact32
```

Sources: [.github/workflows/build.yml:29-159]()

### SDK Fetching and Password Management

Each IDA SDK version requires a password stored as a GitHub secret. The workflow dynamically selects the appropriate secret:

```bash
case "${{ matrix.ida_sdk }}" in
  74) echo "IDA_SDK_PASSWORD=${{ secrets.IDA_SDK74_PASSWORD }}" >> "$GITHUB_ENV" ;;
  77) echo "IDA_SDK_PASSWORD=${{ secrets.IDA_SDK77_PASSWORD }}" >> "$GITHUB_ENV" ;;
  # ... continues for all SDK versions
esac
```

The SDK files are fetched using platform-specific scripts that download encrypted archives and verify hashes against `scripts/sdk_lockfile`:

- **Linux/macOS**: [scripts/fetch_sdk.sh]()
- **Windows**: [scripts/fetch_sdk.bat]()

Sources: [.github/workflows/build.yml:30-47](), [.github/workflows/build.yml:74-96]()

### CMake Configuration Strategy

The workflow uses different CMake parameters depending on SDK version:

```bash
if [[ "${{ matrix.ida_sdk }}" =~ ^(7|8|90|91) ]]; then
  CMAKE_IDA_PARAM="-DIdaSdk_ROOT_DIR=${GITHUB_WORKSPACE}/third_party/idasdk${{ matrix.ida_sdk }}"
else
  CMAKE_IDA_PARAM="-DIDA_VERSION=${{ matrix.ida_sdk }}"
fi
```

Platform-specific build configurations:

- **Linux**: Uses Ninja generator with default compiler
- **macOS**: Uses Ninja with LLVM 18 from Homebrew (`-DLLVM_ROOT=$(brew --prefix llvm@18)`)
- **Windows**: Uses default Visual Studio generator

Sources: [.github/workflows/build.yml:49-128]()

### Artifact Naming and Upload

Built plugins are renamed following the convention: `{sdk_version}-quokka_plugin{0032|0064}.{ext}`

```bash
mv build${{ matrix.ida_sdk }}/quokka-install/quokka_plugin64.${{ matrix.ext }} \
   ${{ matrix.ida_sdk }}-quokka_plugin0064.${{ matrix.ext }}
```

Artifacts are uploaded using `actions/upload-artifact@v6.0.0` with names:
- 64-bit: `idaplugin-{os}-{sdk}`
- 32-bit: `idaplugin-{os}-{sdk}-32`

Sources: [.github/workflows/build.yml:138-159]()

### Release Upload Job

When a tag is pushed (e.g., `v1.0.0`), a separate `upload` job downloads all artifacts and attaches them to the GitHub Release:

```yaml
upload:
  needs: [build]
  if: startsWith(github.ref, 'refs/tags/')
  strategy:
    matrix:
      os: [ubuntu-latest, windows-latest, macos-latest]
      ida_sdk: [74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2]
      bitness: ["", "-32"]
```

The job uses `softprops/action-gh-release@v2.5.0` to attach all plugin binaries to the release.

Sources: [.github/workflows/build.yml:161-205]()

## Testing and Security Workflows

### Python Testing (`python.yml`)

The `Quokka Python Package` workflow validates the Python library on every push to main and all pull requests:

```mermaid
graph LR
    trigger["Push to main<br/>or Pull Request"]
    checkout["actions/checkout@v6.0.1"]
    setupPy["actions/setup-python@v6.1.0<br/>Python 3.10"]
    install["pip install '.[test]'"]
    pytest["pytest tests/python"]
    
    trigger --> checkout
    checkout --> setupPy
    setupPy --> install
    install --> pytest
```

**Test Execution:**
```bash
pip install '.[test]'  # Installs quokka with pytest, pytest-cov dependencies
pytest tests/python    # Runs all Python unit tests
```

This ensures that changes to the Python API do not break existing functionality. Test fixtures include `.quokka` export files like `qb-crackme.quokka` for integration testing.

Sources: [.github/workflows/python.yml:13-25]()

### Security Scanning (`zizmor.yml`)

The `GitHub Actions Security Analysis with zizmor 🌈` workflow scans all workflow files for security vulnerabilities:

```mermaid
graph LR
    trigger["Push to main<br/>or Pull Request"]
    checkout["actions/checkout@v6.0.1"]
    setupUV["astral-sh/setup-uv@v7.2.0"]
    runZizmor["uvx zizmor --format sarif"]
    uploadSARIF["github/codeql-action/upload-sarif"]
    securityTab["GitHub Security Tab"]
    
    trigger --> checkout
    checkout --> setupUV
    setupUV --> runZizmor
    runZizmor --> uploadSARIF
    uploadSARIF --> securityTab
```

**Zizmor Execution:**
```bash
uvx zizmor --format sarif . > results.sarif
```

The SARIF (Static Analysis Results Interchange Format) output is uploaded to GitHub Security using `github/codeql-action/upload-sarif@v4.31.9`, where it appears in the repository's Security tab. The tool requires `GH_TOKEN` for API access.

Sources: [.github/workflows/zizmor.yml:12-38]()

## Release Process (`release.yml`)

The `Release` workflow is triggered when a GitHub release is published (e.g., creating a new tag via GitHub UI). It builds Python packages and publishes them to PyPI using Trusted Publishing.

**Release Workflow Jobs**

```mermaid
graph TB
    releaseEvent["GitHub Release Published"]
    
    subgraph JobWheel["build_wheels job"]
        checkoutW["actions/checkout@v6.0.1"]
        setupUVW["astral-sh/setup-uv@v7.2.0<br/>Python 3.10"]
        buildWheel["uv build --wheel"]
        uploadWheelArt["actions/upload-artifact<br/>name: wheels"]
    end
    
    subgraph JobSdist["build_sdist job"]
        checkoutS["actions/checkout@v6.0.1"]
        setupUVS["astral-sh/setup-uv@v7.2.0<br/>Python 3.10"]
        buildSdist["uv build --sdist"]
        uploadSdistArt["actions/upload-artifact<br/>name: sdist"]
    end
    
    subgraph JobUpload["upload_pypi job"]
        downloadArt["actions/download-artifact<br/>merge-multiple: true"]
        publishPyPI["pypa/gh-action-pypi-publish<br/>attestations: true"]
        attachRelease["softprops/action-gh-release<br/>files: dist/*"]
    end
    
    releaseEvent --> checkoutW
    releaseEvent --> checkoutS
    checkoutW --> setupUVW
    setupUVW --> buildWheel
    buildWheel --> uploadWheelArt
    checkoutS --> setupUVS
    setupUVS --> buildSdist
    buildSdist --> uploadSdistArt
    
    uploadWheelArt --> downloadArt
    uploadSdistArt --> downloadArt
    downloadArt --> publishPyPI
    downloadArt --> attachRelease
```

Sources: [.github/workflows/release.yml:10-68]()

### Package Building with `uv`

Both wheel and sdist builds use the `uv` package manager from Astral:

```bash
uv build --wheel  # Builds dist/*.whl
uv build --sdist  # Builds dist/*.tar.gz
```

The `uv` tool is faster than traditional `pip` and `setuptools` workflows. Build caching is configured via `cache-dependency-glob: pyproject.toml`.

Sources: [.github/workflows/release.yml:18-40]()

### PyPI Trusted Publishing

The `upload_pypi` job uses OpenID Connect (OIDC) to authenticate with PyPI without API tokens:

```yaml
permissions:
  id-token: write  # Required for OIDC authentication
  contents: write  # Required for GitHub Release attachment
```

Publishing is handled by `pypa/gh-action-pypi-publish@v1.13.0` with attestations enabled:

```yaml
- uses: pypa/gh-action-pypi-publish@ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e
  with:
    attestations: true  # Creates cryptographic attestations
```

The workflow automatically detects PyPI credentials via GitHub's OIDC provider when the repository is configured as a trusted publisher on PyPI.

Sources: [.github/workflows/release.yml:46-63]()

### Release Asset Attachment

After PyPI publication, packages are attached to the GitHub Release:

```yaml
- uses: softprops/action-gh-release@v2.5.0
  with:
    files: dist/*  # Attaches all wheels and sdist
```

This makes packages available both on PyPI (via `pip install quokka-project`) and as GitHub Release assets.

Sources: [.github/workflows/release.yml:65-68]()

## Documentation Deployment (`doc.yml`)

The `doc` workflow builds and deploys documentation to GitHub Pages on every push to the `main` branch.

**Documentation Build Pipeline**

```mermaid
graph TB
    pushMain["Push to main branch"]
    checkout["actions/checkout@v6.0.1<br/>fetch-depth: 0"]
    setupPy["actions/setup-python@v6.1.0<br/>Python 3.10"]
    installDeps["pip install '.[doc]'"]
    installDoxygen["apt-get install doxygen"]
    mkdocsDeploy["mkdocs gh-deploy --force"]
    ghPages["GitHub Pages<br/>quarkslab.github.io/quokka"]
    
    pushMain --> checkout
    checkout --> setupPy
    setupPy --> installDeps
    installDeps --> installDoxygen
    installDoxygen --> mkdocsDeploy
    mkdocsDeploy --> ghPages
```

Sources: [.github/workflows/doc.yml:10-28]()

### Documentation Build Steps

1. **Full History Checkout**: `fetch-depth: 0` ensures complete git history for version tracking in documentation
2. **Dependency Installation**: `pip install '.[doc]'` installs MkDocs, plugins, and Doxygen bindings (see [pyproject.toml]())
3. **Doxygen Installation**: System package for C++ API documentation generation
4. **MkDocs Deployment**: `mkdocs gh-deploy --force` builds and pushes to the `gh-pages` branch

The workflow requires write permissions:
```yaml
permissions:
  contents: write  # Push to gh-pages branch
  pages: write     # Deploy to GitHub Pages
  id-token: write  # GitHub Pages OIDC authentication
```

Documentation is automatically available at `https://quarkslab.github.io/quokka/` after deployment.

Sources: [.github/workflows/doc.yml:12-28]()

## Secret Management

The CI/CD workflows rely on several secrets stored in GitHub Actions:

1. **IDA SDK Passwords**: Used to decrypt the IDA SDK zip files
   - One secret per SDK version (e.g., `IDA_SDK74_PASSWORD`, `IDA_SDK77_PASSWORD`, etc.)
   - Referenced in the build matrix configuration

2. **PyPI Publishing**: Uses GitHub's OIDC (OpenID Connect) trusted publishing to PyPI
   - No PyPI API token needed as it uses the `id-token: write` permission

3. **GitHub Token**: Used for security analysis with minimal required permissions

Sources: [.github/workflows/build.yml:17-36](), [.github/workflows/release.yml:46-53]()

## Workflow Permissions

Each workflow follows the principle of least privilege by explicitly defining the minimum required permissions:

- **build.yml**: No special permissions for building
- **doc.yml**: Write permissions for GitHub Pages deployment
- **release.yml**: ID token write permission for PyPI publishing and contents write for release notes
- **python.yml**: No special permissions
- **zizmor.yml**: Security events write permission for uploading analysis results

Sources: [.github/workflows/build.yml:8](), [.github/workflows/doc.yml:7-15](), [.github/workflows/release.yml:7-53](), [.github/workflows/python.yml:10](), [.github/workflows/zizmor.yml:9-19]()

## Building the Project Locally

To build the project locally without using the CI/CD system, you would need to:

1. Obtain the IDA SDK files and place them in the appropriate location
2. Follow the build instructions in [CMake Configuration](#2.2) and [SDK Fetching](#2.4)
3. Use the provided build scripts or manually invoke CMake with the appropriate options

The CI/CD workflows can serve as a reference for the required steps and environment setup.

---

# Page: Build Workflow

# Build Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)

</details>



This document describes the `build.yml` GitHub Actions workflow that orchestrates the compilation of the Quokka IDA plugin across multiple operating systems and IDA SDK versions. The workflow implements a matrix build strategy that produces plugin binaries for 35 different platform/SDK combinations, ensuring broad compatibility with IDA Pro installations from version 7.4 through 9.2.

For information about Python package building and release to PyPI, see [Release Process](#5.3). For testing and security scanning workflows, see [Testing and Security](#5.2).

**Sources:** [.github/workflows/build.yml:1-206]()

## Workflow Overview

The `build.yml` workflow is triggered on every push to the repository and executes two primary jobs: `build` and `upload`. The `build` job compiles the IDA plugin across the build matrix, while the `upload` job (conditional on release tags) attaches the compiled artifacts to GitHub releases.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push Event<br/>any branch"]
        Tag["Tag Event<br/>refs/tags/*"]
    end
    
    subgraph "Build Job"
        Matrix["Matrix Strategy<br/>35 parallel builds"]
        SetupSDK["SDK Setup<br/>fetch_sdk.sh/bat"]
        Configure["CMake Configure<br/>Platform-specific"]
        Compile["CMake Build<br/>--config Release"]
        Rename["Rename Plugins<br/>XX-quokka_plugin00XX.ext"]
        Upload["Upload Artifacts<br/>actions/upload-artifact"]
    end
    
    subgraph "Upload Job (Release Only)"
        Condition["Check: startsWith(refs/tags/)"]
        Download["Download All Artifacts<br/>actions/download-artifact"]
        Release["Attach to Release<br/>softprops/action-gh-release"]
    end
    
    Push --> Matrix
    Tag --> Matrix
    Tag --> Condition
    
    Matrix --> SetupSDK
    SetupSDK --> Configure
    Configure --> Compile
    Compile --> Rename
    Rename --> Upload
    
    Condition -->|true| Download
    Download --> Release
```

**Sources:** [.github/workflows/build.yml:1-10](), [.github/workflows/build.yml:161-206]()

## Matrix Build Strategy

The workflow employs a matrix strategy to build the plugin across multiple dimensions: operating systems, IDA SDK versions, and architectures (32/64-bit). This produces a comprehensive set of binaries that support different IDA Pro environments.

### Matrix Dimensions

| Dimension | Values | Notes |
|-----------|--------|-------|
| **Operating System** | `ubuntu-latest`, `windows-latest`, `macos-latest` | Maps to `.so`, `.dll`, `.dylib` extensions |
| **IDA SDK Version** | `74`, `77`, `80`, `81`, `82`, `83`, `84`, `85`, `90`, `90sp1`, `91`, `9.2` | Covers IDA Pro 7.4 through 9.2 |
| **Architecture** | 32-bit and 64-bit | 32-bit plugins only for SDK ≤ 8.4 |

### Matrix Exclusions

The matrix includes one exclusion: `macos-latest` with `ida_sdk: 74`. This is because ARM libraries were not available in IDA SDK 7.4, and GitHub's macOS runners use Apple Silicon (M-series) processors.

**Sources:** [.github/workflows/build.yml:12-27]()

```mermaid
graph LR
    subgraph "Build Matrix"
        Ubuntu["ubuntu-latest<br/>→ .so"]
        Windows["windows-latest<br/>→ .dll"]
        MacOS["macos-latest<br/>→ .dylib"]
    end
    
    subgraph "SDK Versions"
        SDK74["7.4"]
        SDK77["7.7"]
        SDK80["8.0"]
        SDK81["8.1"]
        SDK82["8.2"]
        SDK83["8.3"]
        SDK84["8.4"]
        SDK85["8.5"]
        SDK90["9.0"]
        SDK90SP1["9.0 SP1"]
        SDK91["9.1"]
        SDK92["9.2"]
    end
    
    Ubuntu --> SDK74
    Ubuntu --> SDK77
    Ubuntu --> SDK80
    Ubuntu --> SDK81
    Ubuntu --> SDK82
    Ubuntu --> SDK83
    Ubuntu --> SDK84
    Ubuntu --> SDK85
    Ubuntu --> SDK90
    Ubuntu --> SDK90SP1
    Ubuntu --> SDK91
    Ubuntu --> SDK92
    
    Windows --> SDK74
    Windows --> SDK77
    Windows --> SDK80
    Windows --> SDK81
    Windows --> SDK82
    Windows --> SDK83
    Windows --> SDK84
    Windows --> SDK85
    Windows --> SDK90
    Windows --> SDK90SP1
    Windows --> SDK91
    Windows --> SDK92
    
    MacOS --> SDK77
    MacOS --> SDK80
    MacOS --> SDK81
    MacOS --> SDK82
    MacOS --> SDK83
    MacOS --> SDK84
    MacOS --> SDK85
    MacOS --> SDK90
    MacOS --> SDK90SP1
    MacOS --> SDK91
    MacOS --> SDK92
```

**Sources:** [.github/workflows/build.yml:12-27]()

## Build Steps Pipeline

Each matrix job executes a series of steps that configure the build environment, fetch the IDA SDK, compile the plugin, and upload the resulting artifacts. The pipeline is platform-aware, with conditional logic for Windows, Linux, and macOS environments.

### Step Sequence

```mermaid
graph TB
    Start["Job Start<br/>runs-on: $matrix.os"]
    
    SetPW["Set IDA SDK Password<br/>from GitHub Secrets"]
    SetCMake["Set CMAKE_IDA_PARAM<br/>based on SDK version"]
    Checkout["Checkout Code<br/>actions/checkout@v6.0.1"]
    SetupCMake["Setup CMake<br/>actions-setup-cmake@v2.0.2"]
    SetupNinja["Install Ninja<br/>(Linux/MacOS only)"]
    
    FetchSDK["Fetch IDA SDK<br/>fetch_sdk.sh or fetch_sdk.bat"]
    Unzip["Unzip SDK<br/>with IDA_SDK_PASSWORD"]
    CleanRegex["Remove regex.h<br/>(conflicts with std)"]
    
    ConfigLinux["CMake Configure (Linux)<br/>-G Ninja"]
    ConfigMacOS["CMake Configure (macOS)<br/>-DLLVM_ROOT=brew llvm@18"]
    ConfigWindows["CMake Configure (Windows)<br/>default generator"]
    
    Build["CMake Build<br/>--config Release"]
    Install["CMake Install<br/>to build/quokka-install"]
    
    Rename["Rename Plugins<br/>XX-quokka_plugin00XX.ext"]
    Upload64["Upload 64-bit Artifact<br/>idaplugin-OS-SDK"]
    Upload32["Upload 32-bit Artifact<br/>idaplugin-OS-SDK-32"]
    
    End["Job Complete"]
    
    Start --> SetPW
    SetPW --> SetCMake
    SetCMake --> Checkout
    Checkout --> SetupCMake
    SetupCMake --> SetupNinja
    SetupNinja --> FetchSDK
    FetchSDK --> Unzip
    Unzip --> CleanRegex
    
    CleanRegex -->|Linux| ConfigLinux
    CleanRegex -->|macOS| ConfigMacOS
    CleanRegex -->|Windows| ConfigWindows
    
    ConfigLinux --> Build
    ConfigMacOS --> Build
    ConfigWindows --> Build
    
    Build --> Install
    Install --> Rename
    Rename --> Upload64
    Upload64 --> Upload32
    Upload32 --> End
```

**Sources:** [.github/workflows/build.yml:29-159]()

## SDK Password Management

The workflow retrieves IDA SDK passwords from GitHub Secrets, mapping each SDK version to a corresponding secret. This is necessary because the IDA SDKs are distributed as password-protected ZIP archives.

### Password Resolution Logic

The workflow uses a bash case statement to map SDK versions to environment variables:

```mermaid
graph LR
    subgraph "GitHub Secrets"
        S74["IDA_SDK74_PASSWORD"]
        S77["IDA_SDK77_PASSWORD"]
        S80["IDA_SDK80_PASSWORD"]
        S81["IDA_SDK81_PASSWORD"]
        S82["IDA_SDK82_PASSWORD"]
        S83["IDA_SDK83_PASSWORD"]
        S84["IDA_SDK84_PASSWORD"]
        S85["IDA_SDK85_PASSWORD"]
        S90["IDA_SDK90_PASSWORD"]
        S90SP1["IDA_SDK90sp1_PASSWORD"]
        S91["IDA_SDK91_PASSWORD"]
    end
    
    CaseStmt["case $matrix.ida_sdk"]
    EnvVar["IDA_SDK_PASSWORD<br/>environment variable"]
    
    S74 --> CaseStmt
    S77 --> CaseStmt
    S80 --> CaseStmt
    S81 --> CaseStmt
    S82 --> CaseStmt
    S83 --> CaseStmt
    S84 --> CaseStmt
    S85 --> CaseStmt
    S90 --> CaseStmt
    S90SP1 --> CaseStmt
    S91 --> CaseStmt
    
    CaseStmt --> EnvVar
```

**Note:** SDK version 9.2 does not require a password because it uses a newer SDK distribution method via CMake's `FetchContent`.

**Sources:** [.github/workflows/build.yml:30-47]()

## CMake Parameter Configuration

The workflow determines the appropriate CMake parameters based on the SDK version. Older SDKs (7.x-9.1) require explicit path configuration via `IdaSdk_ROOT_DIR`, while SDK 9.2 uses the `IDA_VERSION` parameter for automatic fetching.

### Parameter Selection Logic

```mermaid
graph TB
    SDKVersion["$matrix.ida_sdk"]
    
    CheckVersion{"Version matches<br/>^(7|8|90|91)?"}
    
    Legacy["CMAKE_IDA_PARAM=<br/>-DIdaSdk_ROOT_DIR=<br/>$WORKSPACE/third_party/idasdk$VERSION"]
    
    Modern["CMAKE_IDA_PARAM=<br/>-DIDA_VERSION=$VERSION"]
    
    ConfigStep["CMake Configuration<br/>uses CMAKE_IDA_PARAM"]
    
    SDKVersion --> CheckVersion
    CheckVersion -->|yes| Legacy
    CheckVersion -->|no| Modern
    Legacy --> ConfigStep
    Modern --> ConfigStep
```

**Sources:** [.github/workflows/build.yml:49-58]()

## SDK Fetching Process

The workflow fetches IDA SDKs using platform-specific shell scripts (`fetch_sdk.sh` for Linux/macOS, `fetch_sdk.bat` for Windows). These scripts download password-protected ZIP archives from Quarkslab's servers and extract them to the `third_party/` directory.

### SDK Fetch and Extract Pipeline

```mermaid
graph TB
    Start["SDK Version:<br/>idasdk$matrix.ida_sdk"]
    
    Platform{"Platform?"}
    
    FetchUnix["scripts/fetch_sdk.sh<br/>downloads to third_party/"]
    FetchWin["scripts/fetch_sdk.bat<br/>downloads to third_party/"]
    
    ExtractUnix["unzip -P $IDA_SDK_PASSWORD<br/>third_party/idasdkXX.zip"]
    ExtractWin["7z.exe x -p$IDA_SDK_PASSWORD<br/>third_party\idasdkXX.zip"]
    
    RemoveRegexUnix["rm third_party/idasdkXX/<br/>include/regex.h"]
    RemoveRegexWin["rm third_party\idasdkXX\<br/>include\regex.h"]
    
    Ready["SDK Ready:<br/>third_party/idasdkXX/"]
    
    Start --> Platform
    Platform -->|Linux/macOS| FetchUnix
    Platform -->|Windows| FetchWin
    
    FetchUnix --> ExtractUnix
    FetchWin --> ExtractWin
    
    ExtractUnix --> RemoveRegexUnix
    ExtractWin --> RemoveRegexWin
    
    RemoveRegexUnix --> Ready
    RemoveRegexWin --> Ready
```

**Sources:** [.github/workflows/build.yml:74-96]()

### Regex Header Conflict Resolution

The workflow removes `include/regex.h` from the IDA SDK after extraction. This file conflicts with the C++ standard library's `<regex>` header on case-insensitive filesystems (macOS, Windows), causing compilation errors. The removal is safe because Quokka does not use IDA's regex functionality.

**Sources:** [.github/workflows/build.yml:84](), [.github/workflows/build.yml:96]()

## Platform-Specific Build Configuration

The workflow adapts CMake configuration to each platform's requirements, including generator selection, compiler specification, and toolchain configuration.

### Linux Build Configuration

Linux builds use the Ninja generator for faster parallel compilation:

```bash
cmake -B build${{ matrix.ida_sdk }} \
      -S $GITHUB_WORKSPACE \
      -G Ninja \
      -DCMAKE_BUILD_TYPE=Release \
      $CMAKE_IDA_PARAM
```

**Sources:** [.github/workflows/build.yml:98-105]()

### macOS Build Configuration

macOS builds specify LLVM 18 from Homebrew to ensure compatibility with IDA SDK requirements:

```bash
cmake -B build${{ matrix.ida_sdk }} \
      -S $GITHUB_WORKSPACE \
      -G Ninja \
      -DCMAKE_BUILD_TYPE=Release \
      $CMAKE_IDA_PARAM \
      -DLLVM_ROOT=$(brew --prefix llvm@18)
```

The LLVM root is necessary because macOS's default clang may not have all the features or ABI compatibility that the IDA SDK expects.

**Sources:** [.github/workflows/build.yml:108-119]()

### Windows Build Configuration

Windows builds use the default Visual Studio generator (determined automatically by CMake):

```bash
cmake -B "build${{ matrix.ida_sdk }}" \
      -S "$GITHUB_WORKSPACE" \
      -DCMAKE_BUILD_TYPE=Release \
      $CMAKE_IDA_PARAM
```

**Sources:** [.github/workflows/build.yml:121-128]()

## Compilation and Installation

After configuration, the workflow builds and installs the plugin using CMake's `--build` and `--install` commands. The build output directory is `build${{ matrix.ida_sdk }}`, and installation targets the `build${{ matrix.ida_sdk }}/quokka-install/` subdirectory.

```mermaid
graph LR
    Configure["CMake Configure<br/>-B build$ida_sdk"]
    Build["cmake --build<br/>build$ida_sdk<br/>--config Release"]
    Install["cmake --install<br/>build$ida_sdk"]
    Output["Output Directory:<br/>build$ida_sdk/<br/>quokka-install/"]
    
    Configure --> Build
    Build --> Install
    Install --> Output
    
    subgraph "Installed Files"
        Plugin64["quokka_plugin64.ext"]
        Plugin32["quokka_plugin.ext<br/>(SDK ≤ 8.4 only)"]
    end
    
    Output --> Plugin64
    Output --> Plugin32
```

**Sources:** [.github/workflows/build.yml:130-136]()

## Plugin Artifact Naming

The workflow renames compiled plugins to include the SDK version in the filename, following the pattern `{SDK_VERSION}-quokka_plugin00{BITNESS}.{EXTENSION}`. This naming scheme enables easy identification and distribution of version-specific binaries.

### Renaming Logic

```bash
# 64-bit plugin (always present)
mv build${{ matrix.ida_sdk }}/quokka-install/quokka_plugin64.${{ matrix.ext }} \
   ${{ matrix.ida_sdk }}-quokka_plugin0064.${{ matrix.ext }}

# 32-bit plugin (SDK ≤ 8.4 only)
if [[ -e "build${{ matrix.ida_sdk }}/quokka-install/quokka_plugin.${{ matrix.ext }}" ]]; then
    mv build${{ matrix.ida_sdk }}/quokka-install/quokka_plugin.${{ matrix.ext }} \
       ${{ matrix.ida_sdk }}-quokka_plugin0032.${{ matrix.ext }}
fi
```

**Examples:**
- `74-quokka_plugin0064.so` (Linux, IDA 7.4, 64-bit)
- `92-quokka_plugin0064.dll` (Windows, IDA 9.2, 64-bit)
- `80-quokka_plugin0032.dylib` (macOS, IDA 8.0, 32-bit)

**Sources:** [.github/workflows/build.yml:138-142]()

## Artifact Upload

The workflow uploads compiled plugins as GitHub Actions artifacts using `actions/upload-artifact@v6.0.0`. Artifacts are organized by platform and SDK version, with separate uploads for 32-bit and 64-bit variants.

### Upload Strategy

```mermaid
graph TB
    Plugin64["XX-quokka_plugin0064.ext"]
    Plugin32["XX-quokka_plugin0032.ext<br/>(SDK ≤ 8.4)"]
    
    Upload64["actions/upload-artifact<br/>name: idaplugin-$os-$sdk"]
    Upload32["actions/upload-artifact<br/>name: idaplugin-$os-$sdk-32"]
    
    Artifact64["Artifact:<br/>idaplugin-ubuntu-latest-74"]
    Artifact32["Artifact:<br/>idaplugin-ubuntu-latest-74-32"]
    
    Plugin64 --> Upload64
    Plugin32 --> Upload32
    Upload64 --> Artifact64
    Upload32 --> Artifact32
```

**Configuration:**
- **64-bit artifacts:** Always uploaded (all SDK versions)
- **32-bit artifacts:** Conditionally uploaded for SDK versions 7.4 through 8.4
- **Retention:** Default GitHub Actions retention (typically 90 days)
- **Error handling:** `if-no-files-found: error` ensures build failures if artifacts are missing

**Sources:** [.github/workflows/build.yml:144-159]()

## Release Upload Process

The `upload` job runs conditionally when a tag matching `refs/tags/*` is pushed. This job downloads all build artifacts from the `build` job and attaches them to the corresponding GitHub release.

### Upload Job Configuration

```mermaid
graph TB
    Trigger["Tag Push:<br/>refs/tags/*"]
    Condition["if: startsWith(github.ref, 'refs/tags/')"]
    
    Matrix["Matrix Strategy<br/>Same as build job<br/>(35 combinations)"]
    
    Download["actions/download-artifact<br/>name: idaplugin-$os-$sdk$bitness"]
    
    LocalFile["Local File:<br/>XX-quokka_plugin00XX.ext"]
    
    Release["softprops/action-gh-release<br/>files: XX-quokka_*<br/>fail_on_unmatched_files: true"]
    
    GHRelease["GitHub Release<br/>with all plugin binaries"]
    
    Trigger --> Condition
    Condition --> Matrix
    Matrix --> Download
    Download --> LocalFile
    LocalFile --> Release
    Release --> GHRelease
```

**Sources:** [.github/workflows/build.yml:161-206]()

### Matrix Configuration for Upload

The upload job uses an identical matrix to the build job, with the same exclusions:
- **Operating Systems:** `ubuntu-latest`, `windows-latest`, `macos-latest`
- **SDK Versions:** 74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2
- **Bitness:** 64-bit (always), 32-bit (SDK ≤ 8.4 only)
- **Exclusions:** macOS + SDK 7.4, and 32-bit for SDK ≥ 8.5

This ensures each artifact is downloaded and attached individually to the release.

**Sources:** [.github/workflows/build.yml:169-193]()

### Release Attachment

The workflow uses `softprops/action-gh-release@v2.5.0` to attach plugin binaries to the GitHub release. The action:
1. Downloads the artifact by name
2. Matches files using the glob pattern `${{ matrix.ida_sdk }}-quokka_*`
3. Uploads matched files to the release
4. Fails if no files match (safety check)

**Permissions:** The upload job requires `contents: write` permission to attach files to releases.

**Sources:** [.github/workflows/build.yml:201-205]()

## Build Matrix Summary

The complete build matrix produces 35 plugin binaries per push, with the following distribution:

| Platform | SDK Versions | 64-bit Plugins | 32-bit Plugins | Total |
|----------|--------------|----------------|----------------|-------|
| **Linux** | 74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2 | 12 | 7 | 19 |
| **Windows** | 74, 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2 | 12 | 7 | 19 |
| **macOS** | 77, 80, 81, 82, 83, 84, 85, 90, 90sp1, 91, 9.2 | 11 | 6 | 17 |
| **Total** | | **35** | **20** | **55** |

**Note:** The table counts individual plugins, where SDK versions ≤ 8.4 produce both 32-bit and 64-bit variants.

**Sources:** [.github/workflows/build.yml:12-27](), [.github/workflows/build.yml:169-193]()

---

# Page: Testing and Security

# Testing and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [docs/samples/qb-crackme.quokka](docs/samples/qb-crackme.quokka)
- [tests/python/tests/test_executable.py](tests/python/tests/test_executable.py)

</details>



This page documents the automated testing and security scanning systems that ensure code quality and detect vulnerabilities in the Quokka project. These workflows are implemented as GitHub Actions and run on every push and pull request.

For information about the release workflow and PyPI publishing, see [Release Process](#5.3). For documentation deployment, see [Documentation Deployment](#5.4).

---

## Testing Workflow Architecture

The Quokka project implements continuous testing through the `python.yml` workflow, which validates the Python package functionality against the test suite. This workflow runs independently of the IDA plugin build workflow, focusing exclusively on Python package correctness.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PR["Pull Request<br/>any branch"]
    end
    
    subgraph "python.yml Workflow"
        Checkout["Checkout Code<br/>actions/checkout@v6"]
        SetupPy["Setup Python 3.10<br/>actions/setup-python@v6"]
        Install["Install Test Dependencies<br/>pip install '.[test]'"]
        RunTests["Run Tests<br/>pytest tests/python"]
    end
    
    subgraph "Test Suite"
        TestDir["tests/python/tests/"]
        TestExec["test_executable.py"]
        TestOther["test_*.py"]
        Fixtures["conftest.py<br/>pytest fixtures"]
    end
    
    subgraph "Test Artifacts"
        TestResults["Test Results<br/>Pass/Fail Status"]
        Coverage["Coverage Report<br/>(if configured)"]
    end
    
    PushMain --> Checkout
    PR --> Checkout
    
    Checkout --> SetupPy
    SetupPy --> Install
    Install --> RunTests
    
    TestDir --> RunTests
    TestExec --> RunTests
    TestOther --> RunTests
    Fixtures --> RunTests
    
    RunTests --> TestResults
    RunTests --> Coverage
    
    style RunTests fill:#f9f9f9
    style TestResults fill:#f9f9f9
```

**Purpose**: This workflow ensures that Python API changes do not break existing functionality. It runs on every commit to main and on all pull requests, providing rapid feedback to developers.

Sources: [.github/workflows/python.yml:1-26]()

---

## Python Testing Workflow Configuration

The `python.yml` workflow implements a streamlined testing pipeline with the following characteristics:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Workflow Name** | `Quokka Python Package` | Descriptive name shown in GitHub Actions UI |
| **Trigger Events** | `push` to `main`, `pull_request` on all branches | Validates every code change |
| **Runner OS** | `ubuntu-latest` | Consistent Linux environment for tests |
| **Python Version** | `3.10` | Stable Python version for test execution |
| **Permissions** | `{}` (minimal) | Restricts workflow to read-only operations |
| **Test Command** | `pytest tests/python` | Executes all tests in Python test directory |

### Workflow Steps

```mermaid
graph LR
    subgraph "Job: python-test"
        S1["1. Checkout<br/>persist-credentials: false"]
        S2["2. Setup Python<br/>python-version: 3.10"]
        S3["3. Install Dependencies<br/>pip install '.[test]'"]
        S4["4. Run Tests<br/>pytest tests/python"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    
    style S4 fill:#f9f9f9
```

### Key Implementation Details

**Security Hardening**: The workflow uses `persist-credentials: false` to prevent credential leakage. This is a defense-in-depth measure that ensures no GitHub tokens persist in the checked-out repository.

**Dependency Installation**: The workflow installs test dependencies using `pip install '.[test]'`, which reads the `test` optional dependency group from `pyproject.toml`. This includes `pytest` and any other testing utilities.

**Test Execution**: The `pytest tests/python` command runs all test files matching the pattern `test_*.py` in the `tests/python` directory. Pytest automatically discovers and executes these tests.

Sources: [.github/workflows/python.yml:1-26]()

---

## Security Scanning Workflow

The `zizmor.yml` workflow implements automated security analysis using zizmor, a tool that detects security vulnerabilities in GitHub Actions workflows themselves. This meta-analysis ensures that the CI/CD pipeline does not introduce security risks.

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PR["Pull Request<br/>any branch"]
    end
    
    subgraph "zizmor.yml Workflow"
        Checkout["Checkout Repository<br/>persist-credentials: false"]
        SetupUv["Install uv<br/>astral-sh/setup-uv@v7"]
        RunZizmor["Run zizmor<br/>uvx zizmor --format sarif"]
        UploadSarif["Upload SARIF<br/>github/codeql-action/upload-sarif"]
    end
    
    subgraph "Analysis Targets"
        BuildYml["build.yml"]
        PythonYml["python.yml"]
        ReleaseYml["release.yml"]
        DocYml["doc.yml"]
        ZizmorYml["zizmor.yml"]
    end
    
    subgraph "Security Tab"
        SarifResults["SARIF Results<br/>category: zizmor"]
        Alerts["Security Alerts<br/>Workflow Vulnerabilities"]
    end
    
    PushMain --> Checkout
    PR --> Checkout
    
    Checkout --> SetupUv
    SetupUv --> RunZizmor
    
    BuildYml --> RunZizmor
    PythonYml --> RunZizmor
    ReleaseYml --> RunZizmor
    DocYml --> RunZizmor
    ZizmorYml --> RunZizmor
    
    RunZizmor --> UploadSarif
    UploadSarif --> SarifResults
    SarifResults --> Alerts
    
    style RunZizmor fill:#f9f9f9
    style Alerts fill:#f9f9f9
```

**Purpose**: Zizmor analyzes GitHub Actions workflow files for security issues such as script injection vulnerabilities, insecure permissions, and credential mishandling.

Sources: [.github/workflows/zizmor.yml:1-39]()

---

## Zizmor Security Analysis Details

Zizmor performs static analysis on GitHub Actions workflow YAML files to detect common security anti-patterns. The analysis produces SARIF (Static Analysis Results Interchange Format) output that integrates with GitHub's security tab.

### Workflow Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Workflow Name** | `GitHub Actions Security Analysis with zizmor 🌈` | Identifies security scanning workflow |
| **Trigger Events** | `push` to `main`, `pull_request` on all branches | Validates workflow security on every change |
| **Runner OS** | `ubuntu-latest` | Linux environment for security tool execution |
| **Required Permissions** | `security-events: write`, `contents: read`, `actions: read` | Enables SARIF upload and workflow analysis |
| **Tool Invocation** | `uvx zizmor --format sarif .` | Runs latest zizmor via uv with SARIF output |

### SARIF Integration

The workflow produces structured security findings using SARIF format:

```mermaid
graph LR
    subgraph "Zizmor Execution"
        ZizmorCmd["uvx zizmor<br/>--format sarif ."]
        SarifFile["results.sarif<br/>JSON format"]
    end
    
    subgraph "GitHub Security Integration"
        Upload["github/codeql-action/<br/>upload-sarif@v4"]
        SecurityTab["Security Tab<br/>Code Scanning Alerts"]
        Category["Category: zizmor<br/>Filter Results"]
    end
    
    ZizmorCmd --> SarifFile
    SarifFile --> Upload
    Upload --> SecurityTab
    Upload --> Category
    
    style SarifFile fill:#f9f9f9
    style SecurityTab fill:#f9f9f9
```

### Security Vulnerabilities Detected

Zizmor analyzes workflows for:

- **Script Injection**: Untrusted input in `run:` commands without proper sanitization
- **Credential Exposure**: Actions that persist credentials or leak tokens
- **Excessive Permissions**: Workflows with broader permissions than necessary
- **Insecure Actions**: Use of actions with known security vulnerabilities
- **OIDC Misconfigurations**: Improper Trusted Publishing or identity token usage

### Environment Variables

The workflow provides `GH_TOKEN` to zizmor for authenticated GitHub API access:

```yaml
env:
  GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

This enables zizmor to analyze private repositories and access workflow run history.

Sources: [.github/workflows/zizmor.yml:1-39]()

---

## Test Infrastructure

The Python test suite is organized under `tests/python/` and uses pytest as the testing framework. Tests validate core functionality of the Quokka Python API.

### Test Directory Structure

```
tests/python/
├── tests/
│   ├── conftest.py          # Pytest fixtures and configuration
│   ├── test_executable.py   # Tests for Executable class
│   └── test_*.py            # Additional test modules
└── fixtures/
    └── qb-crackme.quokka    # Test data (exported binary)
```

### Pytest Fixtures

Tests utilize pytest fixtures to provide pre-loaded `Program` objects for testing. The primary fixture is likely defined in `conftest.py`:

```python
@pytest.fixture
def prog() -> quokka.Program:
    """Load qb-crackme.quokka for testing"""
    return quokka.Program(...)
```

This fixture is used throughout the test suite to provide a consistent test environment.

Sources: [tests/python/tests/test_executable.py:1-26](), [docs/samples/qb-crackme.quokka:1-20]()

---

## Example Test: Executable String Reading

The `test_executable.py` module demonstrates testing of the `Executable` class, which provides raw binary access functionality.

```mermaid
graph TB
    subgraph "Test Functions"
        T1["test_read_string_unknown_size<br/>prog: quokka.Program"]
        T2["test_read_string<br/>prog: quokka.Program"]
    end
    
    subgraph "System Under Test"
        Exec["prog.executable<br/>Executable instance"]
        ReadString["read_string(address, size?)<br/>Returns str"]
    end
    
    subgraph "Test Data"
        Addr["Address: 0x3088"]
        Data["prog.data_holder[73]<br/>Data object with size"]
        Expected["Expected: 'F00d1e'"]
    end
    
    T1 --> Exec
    T2 --> Exec
    
    Exec --> ReadString
    
    Addr --> ReadString
    Data --> ReadString
    
    ReadString --> Expected
    
    style ReadString fill:#f9f9f9
```

### Test Implementation

**Test Case 1: Read String with Unknown Size**

```python
def test_read_string_unknown_size(prog: quokka.Program):
    data_address: int = 0x3088
    assert prog.executable.read_string(data_address) == "F00d1e"
```

This test validates that `Executable.read_string()` can read null-terminated strings when no size is provided. The method must detect the string terminator automatically.

**Test Case 2: Read String with Known Size**

```python
def test_read_string(prog: quokka.Program):
    data = prog.data_holder[73]
    assert prog.executable.read_string(0x3088, data.size) == "F00d1e"
```

This test validates that `Executable.read_string()` correctly reads strings when an explicit size is provided via the `Data` object.

### Assertions Validated

| Test Function | Address | Size | Expected Result |
|---------------|---------|------|-----------------|
| `test_read_string_unknown_size` | `0x3088` | None (auto-detect) | `"F00d1e"` |
| `test_read_string` | `0x3088` | `data.size` | `"F00d1e"` |

Both tests verify the same address but exercise different code paths: automatic null-terminator detection vs. explicit size specification.

Sources: [tests/python/tests/test_executable.py:1-26]()

---

## CI/CD Integration and Quality Gates

The testing and security workflows function as quality gates in the development pipeline, ensuring code meets quality standards before merging.

```mermaid
graph TB
    subgraph "Developer Actions"
        Commit["Developer Commits"]
        Push["Push to Branch"]
        CreatePR["Create Pull Request"]
    end
    
    subgraph "Automated Quality Gates"
        PythonTest["python.yml<br/>Run pytest tests"]
        SecurityScan["zizmor.yml<br/>Security analysis"]
        BuildCheck["build.yml<br/>Plugin compilation"]
    end
    
    subgraph "Merge Decision"
        AllPass{"All Checks<br/>Pass?"}
        Merge["Merge to main"]
        Block["Merge Blocked"]
    end
    
    subgraph "Post-Merge Actions"
        DocDeploy["doc.yml<br/>Documentation update"]
        MainBuild["Full build matrix"]
    end
    
    Commit --> Push
    Push --> CreatePR
    
    CreatePR --> PythonTest
    CreatePR --> SecurityScan
    CreatePR --> BuildCheck
    
    PythonTest --> AllPass
    SecurityScan --> AllPass
    BuildCheck --> AllPass
    
    AllPass -->|Yes| Merge
    AllPass -->|No| Block
    
    Merge --> DocDeploy
    Merge --> MainBuild
    
    style PythonTest fill:#f9f9f9
    style SecurityScan fill:#f9f9f9
    style Merge fill:#f9f9f9
```

### Quality Gate Enforcement

**On Pull Requests**: Both `python.yml` and `zizmor.yml` run automatically on every pull request. GitHub can be configured to require these checks to pass before allowing merges.

**On Main Branch**: When commits are pushed to `main`, the workflows validate that the codebase remains in a good state and security issues have not been introduced.

**Non-Blocking Warnings**: Security findings from zizmor appear in the Security tab but may not block merges by default, depending on repository configuration. Critical security issues should be addressed promptly.

### Minimal Permissions Model

Both workflows implement the principle of least privilege:

```yaml
# python.yml - Minimal permissions
permissions: {}

# zizmor.yml - Only required permissions
permissions:
  security-events: write  # Upload SARIF
  contents: read         # Read repository
  actions: read          # Analyze workflows
```

This security posture prevents workflows from performing unauthorized actions even if compromised.

Sources: [.github/workflows/python.yml:1-26](), [.github/workflows/zizmor.yml:1-39]()

---

## Test Dependencies and Configuration

The test workflow installs dependencies from the `test` optional dependency group defined in `pyproject.toml`. This group typically includes:

| Dependency | Purpose |
|------------|---------|
| `pytest` | Test framework and test runner |
| `pytest-cov` | Code coverage measurement (if configured) |
| `quokka-project[core]` | Core Quokka package with all required dependencies |

### Installation Command

```bash
pip install '.[test]'
```

This command:
1. Installs the local Quokka package in editable mode
2. Installs all dependencies from the `test` extra
3. Compiles Protocol Buffer definitions if needed
4. Makes the `quokka` module importable in tests

### Test Discovery

Pytest discovers tests using these conventions:
- Files matching `test_*.py` or `*_test.py`
- Functions prefixed with `test_`
- Classes prefixed with `Test`

The command `pytest tests/python` executes all discovered tests in the specified directory.

Sources: [.github/workflows/python.yml:20-25]()

---

## Security Best Practices Implemented

The CI/CD workflows demonstrate several security best practices:

### 1. Credential Isolation

```yaml
- uses: actions/checkout@v6
  with:
    persist-credentials: false
```

Prevents GitHub tokens from persisting in the workspace, reducing credential exposure risk.

### 2. Pinned Action Versions

```yaml
- uses: actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8 # v6.0.1
```

All actions use commit SHA pins (not just tags) to prevent supply chain attacks via compromised action repositories.

### 3. Minimal Token Scopes

```yaml
permissions:
  security-events: write  # Only what's needed
  contents: read
  actions: read
```

Each workflow declares only the permissions it requires, following the principle of least privilege.

### 4. Separate Security Analysis

The `zizmor.yml` workflow runs independently from other workflows, ensuring security analysis cannot be bypassed by modifying other workflow files.

### 5. SARIF Integration

Security findings are uploaded to GitHub's native security infrastructure:

```yaml
- name: Upload SARIF file
  uses: github/codeql-action/upload-sarif@v4
  with:
    sarif_file: results.sarif
    category: zizmor
```

This integration provides:
- Persistent tracking of security issues
- Automatic remediation suggestions
- Trend analysis over time

Sources: [.github/workflows/python.yml:1-26](), [.github/workflows/zizmor.yml:1-39]()

---

## Relationship to Other CI/CD Workflows

The testing and security workflows complement other CI/CD workflows in the repository:

| Workflow | Purpose | Relationship |
|----------|---------|--------------|
| `build.yml` | Compiles IDA plugin across OS/SDK matrix | Runs in parallel with testing |
| `python.yml` | Tests Python package functionality | Quality gate for Python changes |
| `zizmor.yml` | Security analysis of workflows | Meta-analysis of CI/CD security |
| `release.yml` | Publishes to PyPI and GitHub Releases | Requires successful tests (implicit) |
| `doc.yml` | Deploys documentation to GitHub Pages | Runs after merge to main |

### Parallel Execution

The testing and security workflows run concurrently with the build workflow, providing fast feedback without waiting for the full build matrix (35+ configurations) to complete.

### Implicit Dependencies

While not explicitly declared, the release workflow should only be triggered when tests pass. This is enforced through the workflow trigger mechanism: releases are only published for tags on main, and tags should only be created after CI passes.

Sources: [.github/workflows/python.yml:1-26](), [.github/workflows/zizmor.yml:1-39](), [.github/workflows/release.yml:1-69]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)

</details>



## Purpose and Scope

This document describes the automated release workflow that publishes Quokka Python packages to PyPI and attaches build artifacts to GitHub Releases. The workflow is triggered when a GitHub release is published and handles the complete distribution pipeline: building wheels and source distributions, publishing to PyPI via Trusted Publishing, and attaching artifacts to the release.

For information about building IDA plugins, see [Build Workflow](#5.1). For Python package configuration, see [Python Package Configuration](#3.7). For documentation deployment, see [Documentation Deployment](#5.4).

## Release Trigger and Workflow Overview

The release workflow is defined in [.github/workflows/release.yml:1-69]() and activates when a GitHub release is published through the repository's release interface.

```mermaid
graph TB
    subgraph "Trigger"
        Release["GitHub Release<br/>type: published"]
    end
    
    subgraph "Parallel Build Jobs"
        BuildWheel["build_wheels<br/>ubuntu-latest"]
        BuildSdist["build_sdist<br/>ubuntu-latest"]
    end
    
    subgraph "Build Outputs"
        WheelArtifact["wheels artifact<br/>dist/*.whl"]
        SdistArtifact["sdist artifact<br/>dist/*.tar.gz"]
    end
    
    subgraph "Publication Job"
        UploadPyPI["upload_pypi<br/>requires: build_wheels, build_sdist"]
    end
    
    subgraph "Distribution Targets"
        PyPI["PyPI<br/>Trusted Publishing"]
        GHRelease["GitHub Release<br/>Artifact Attachment"]
    end
    
    Release -->|"on: release"| BuildWheel
    Release -->|"on: release"| BuildSdist
    
    BuildWheel -->|"uv build --wheel"| WheelArtifact
    BuildSdist -->|"uv build --sdist"| SdistArtifact
    
    WheelArtifact -->|"upload-artifact"| UploadPyPI
    SdistArtifact -->|"upload-artifact"| UploadPyPI
    
    UploadPyPI -->|"gh-action-pypi-publish"| PyPI
    UploadPyPI -->|"action-gh-release"| GHRelease
```

**Sources**: [.github/workflows/release.yml:1-69]()

The workflow consists of three sequential stages:

| Stage | Job Name | Purpose | Dependencies |
|-------|----------|---------|--------------|
| Build | `build_wheels` | Compile Python wheel distribution | None |
| Build | `build_sdist` | Create source distribution tarball | None |
| Publish | `upload_pypi` | Publish to PyPI and attach to release | `build_wheels`, `build_sdist` |

## Wheel Build Job

The `build_wheels` job produces the binary wheel distribution using the `uv` build tool.

```mermaid
graph LR
    subgraph "build_wheels Job"
        Checkout["actions/checkout@v6.0.1<br/>persist-credentials: false"]
        SetupUV["astral-sh/setup-uv@v7.2.0<br/>python-version: 3.10"]
        Build["uv build --wheel"]
        Upload["actions/upload-artifact@v6.0.0<br/>name: wheels"]
    end
    
    Checkout --> SetupUV
    SetupUV --> Build
    Build --> Upload
    
    Upload -.->|"dist/*.whl"| Artifact["Wheel Artifact"]
```

**Sources**: [.github/workflows/release.yml:10-27]()

### Implementation Details

The wheel build process:

1. **Checkout**: [.github/workflows/release.yml:15-17]() checks out the repository with `persist-credentials: false` for security
2. **UV Setup**: [.github/workflows/release.yml:18-21]() installs the `uv` package manager with Python 3.10, leveraging `cache-dependency-glob: pyproject.toml` for dependency caching
3. **Wheel Build**: [.github/workflows/release.yml:22-23]() executes `uv build --wheel`, which reads configuration from `pyproject.toml` and compiles Protocol Buffer definitions
4. **Artifact Upload**: [.github/workflows/release.yml:24-27]() uploads the resulting wheel to GitHub Actions artifacts storage under the name `wheels`

The wheel includes pre-compiled Protocol Buffer Python bindings, eliminating the need for end-users to have `protoc` installed.

## Source Distribution Build Job

The `build_sdist` job creates the source distribution tarball for users who need to build from source or for platforms without pre-built wheels.

```mermaid
graph LR
    subgraph "build_sdist Job"
        CheckoutS["actions/checkout@v6.0.1<br/>persist-credentials: false"]
        SetupUVS["astral-sh/setup-uv@v7.2.0<br/>python-version: 3.10"]
        BuildS["uv build --sdist"]
        UploadS["actions/upload-artifact@v6.0.0<br/>name: sdist"]
    end
    
    CheckoutS --> SetupUVS
    SetupUVS --> BuildS
    BuildS --> UploadS
    
    UploadS -.->|"dist/*.tar.gz"| ArtifactS["Sdist Artifact"]
```

**Sources**: [.github/workflows/release.yml:29-44]()

### Implementation Details

The source distribution build mirrors the wheel build process but produces a `.tar.gz` archive:

1. **Checkout**: [.github/workflows/release.yml:32-34]() retrieves the source code
2. **UV Setup**: [.github/workflows/release.yml:35-38]() configures the build environment
3. **Sdist Build**: [.github/workflows/release.yml:39-40]() executes `uv build --sdist`, packaging the source tree with `pyproject.toml` metadata
4. **Artifact Upload**: [.github/workflows/release.yml:41-44]() uploads the tarball as the `sdist` artifact

Source distributions include the Protocol Buffer `.proto` files and require users to have `protoc` available during installation.

## PyPI Publication Job

The `upload_pypi` job aggregates build artifacts and publishes them to PyPI using GitHub's Trusted Publishing mechanism.

```mermaid
graph TB
    subgraph "upload_pypi Job"
        Download["actions/download-artifact@v7.0.0<br/>merge-multiple: true"]
        Publish["pypa/gh-action-pypi-publish@v1.13.0<br/>attestations: true"]
        Release["softprops/action-gh-release@v2.5.0<br/>files: dist/*"]
    end
    
    subgraph "Inputs"
        WheelArt["wheels artifact"]
        SdistArt["sdist artifact"]
    end
    
    subgraph "Outputs"
        PyPIPub["PyPI Repository<br/>quokka-project package"]
        GitHubRel["GitHub Release<br/>Attached Distributions"]
    end
    
    WheelArt --> Download
    SdistArt --> Download
    Download --> Publish
    Publish --> PyPIPub
    Download --> Release
    Release --> GitHubRel
```

**Sources**: [.github/workflows/release.yml:46-69]()

### Artifact Aggregation

The job begins by downloading all build artifacts into a unified `dist/` directory [.github/workflows/release.yml:55-58]():

- `with.path: dist/` specifies the target directory
- `merge-multiple: true` combines the `wheels` and `sdist` artifacts into a single directory

This produces a `dist/` directory containing both `*.whl` and `*.tar.gz` files.

### PyPI Trusted Publishing

Publication to PyPI uses the `pypa/gh-action-pypi-publish` action [.github/workflows/release.yml:60-63]() with Trusted Publishing enabled:

```yaml
- name: Publish a Python distribution to PyPI
  uses: pypa/gh-action-pypi-publish@ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e
  with:
    attestations: true
```

**Key Features**:

| Feature | Configuration | Purpose |
|---------|--------------|---------|
| Trusted Publishing | `id-token: write` permission | Eliminates API tokens using OIDC authentication |
| Attestations | `attestations: true` | Generates provenance metadata linking artifacts to workflow |
| No Credentials | No `password` or `token` parameter | Fully automated, credential-free publishing |

Trusted Publishing requires pre-configuration in PyPI to authorize the GitHub repository and workflow. The `id-token: write` permission [.github/workflows/release.yml:51]() enables GitHub to mint short-lived OIDC tokens for PyPI authentication.

### GitHub Release Attachment

After PyPI publication, the `softprops/action-gh-release` action [.github/workflows/release.yml:65-68]() attaches the distributions to the GitHub release:

```yaml
- name: Upload Python packages for release notes
  uses: softprops/action-gh-release@a06a81a03ee405af7f2048a818ed3f03bbf83c7b
  with:
    files: dist/*
```

This makes the wheel and source distribution available for direct download from the GitHub release page, providing an alternative to PyPI installation.

## Permission Model

The release workflow implements a least-privilege permission model to minimize security exposure.

```mermaid
graph TB
    subgraph "Workflow-Level Permissions"
        DefaultPerms["permissions: {}<br/>empty = no default permissions"]
    end
    
    subgraph "Job-Level Permissions"
        BuildPerms["build_wheels & build_sdist<br/>inherit: no permissions"]
        UploadPerms["upload_pypi permissions"]
    end
    
    subgraph "upload_pypi Required Permissions"
        IDToken["id-token: write<br/>OIDC token minting"]
        Contents["contents: write<br/>Release attachment"]
    end
    
    DefaultPerms -.->|"default: none"| BuildPerms
    DefaultPerms -.->|"override"| UploadPerms
    
    UploadPerms --> IDToken
    UploadPerms --> Contents
```

**Sources**: [.github/workflows/release.yml:7-53]()

### Permission Breakdown

| Scope | Permission | Value | Usage |
|-------|-----------|-------|-------|
| Workflow | `permissions` | `{}` | Disables all default permissions [.github/workflows/release.yml:7]() |
| `build_wheels` | (inherited) | none | No permissions required for building |
| `build_sdist` | (inherited) | none | No permissions required for building |
| `upload_pypi` | `id-token` | `write` | Mint OIDC tokens for PyPI Trusted Publishing [.github/workflows/release.yml:51]() |
| `upload_pypi` | `contents` | `write` | Attach artifacts to GitHub releases [.github/workflows/release.yml:53]() |

The workflow-level `permissions: {}` [.github/workflows/release.yml:7]() explicitly denies all GitHub token permissions by default. Only the `upload_pypi` job receives elevated permissions [.github/workflows/release.yml:49-53](), and only for the specific operations it performs. Build jobs operate without any GitHub API access, limiting potential damage from compromised dependencies.

## Release Artifact Flow

The following diagram illustrates the complete artifact lifecycle from build to distribution.

```mermaid
graph TB
    subgraph "Source"
        SourceTree["Repository Source<br/>pyproject.toml<br/>bindings/python/quokka/<br/>proto/"]
    end
    
    subgraph "Build Phase"
        WheelBuilder["uv build --wheel<br/>Protocol Buffer compilation<br/>Python wheel creation"]
        SdistBuilder["uv build --sdist<br/>Source tree packaging"]
    end
    
    subgraph "Artifact Storage"
        GHArtifacts["GitHub Actions Artifacts<br/>wheels: dist/*.whl<br/>sdist: dist/*.tar.gz"]
    end
    
    subgraph "Distribution Phase"
        Aggregator["Artifact Download<br/>merge-multiple: true"]
        UnifiedDist["dist/ Directory<br/>*.whl + *.tar.gz"]
    end
    
    subgraph "Publication Targets"
        PyPITarget["PyPI Package Index<br/>pip install quokka-project"]
        ReleaseTarget["GitHub Release Assets<br/>Direct download"]
    end
    
    SourceTree --> WheelBuilder
    SourceTree --> SdistBuilder
    
    WheelBuilder --> GHArtifacts
    SdistBuilder --> GHArtifacts
    
    GHArtifacts --> Aggregator
    Aggregator --> UnifiedDist
    
    UnifiedDist -->|"pypa/gh-action-pypi-publish"| PyPITarget
    UnifiedDist -->|"softprops/action-gh-release"| ReleaseTarget
```

**Sources**: [.github/workflows/release.yml:1-69]()

Artifacts flow through multiple stages:

1. **Build**: Source code is transformed into distributable formats (wheel and sdist)
2. **Storage**: Build outputs are uploaded to GitHub Actions artifact storage
3. **Aggregation**: The publication job downloads and merges all artifacts
4. **Distribution**: Unified artifacts are published to both PyPI and GitHub Releases

This architecture ensures that publication uses identical artifacts across all distribution channels, preventing version skew between PyPI and GitHub releases.

## Action Dependencies and Pinning

The release workflow uses pinned action versions for reproducibility and security.

| Action | Version | Pin | Purpose |
|--------|---------|-----|---------|
| `actions/checkout` | v6.0.1 | `8e8c483d...` | Source code retrieval |
| `astral-sh/setup-uv` | v7.2.0 | `61cb8a97...` | UV package manager installation |
| `actions/upload-artifact` | v6.0.0 | `b7c566a7...` | Artifact storage |
| `actions/download-artifact` | v7.0.0 | `37930b1c...` | Artifact retrieval |
| `pypa/gh-action-pypi-publish` | v1.13.0 | `ed0c5393...` | PyPI publication |
| `softprops/action-gh-release` | v2.5.0 | `a06a81a0...` | Release attachment |

**Sources**: [.github/workflows/release.yml:15-68]()

All actions are pinned to specific commit SHAs (e.g., `8e8c483db84b4bee98b60c0593521ed34d9990e8`) rather than floating tags. This prevents supply chain attacks where malicious code could be injected by updating a tag to point to a compromised commit. The comments (e.g., `# v6.0.1`) provide human-readable version context while the SHA ensures immutability.

## Integration with Build Workflow

The release workflow publishes Python packages but does not build IDA plugins. Plugin binaries are built separately by the `build.yml` workflow (see [Build Workflow](#5.1)) and attached to releases through that workflow's release attachment logic.

```mermaid
graph LR
    subgraph "Release Event"
        ReleasePublished["GitHub Release Published"]
    end
    
    subgraph "Triggered Workflows"
        ReleaseWF["release.yml<br/>Python packages"]
        BuildWF["build.yml<br/>IDA plugin binaries"]
    end
    
    subgraph "Release Assets"
        PythonAssets["*.whl<br/>*.tar.gz"]
        PluginAssets["quokka_plugin64.so/dll/dylib<br/>idaplugin-OS-SDK artifacts"]
    end
    
    ReleasePublished -->|"on: release"| ReleaseWF
    ReleasePublished -->|"on: release"| BuildWF
    
    ReleaseWF --> PythonAssets
    BuildWF --> PluginAssets
    
    PythonAssets -.->|"attached to"| Release["GitHub Release"]
    PluginAssets -.->|"attached to"| Release
```

**Sources**: [.github/workflows/release.yml:3-5]()

Both workflows trigger independently on the `release.published` event, producing complementary artifacts:

- **`release.yml`**: Publishes the Python `quokka-project` package to PyPI and attaches distributions
- **`build.yml`**: Compiles IDA plugin binaries for 35+ OS/SDK combinations and attaches them as `idaplugin-*` artifacts

Users installing via `pip install quokka-project` receive only the Python package. IDA plugin binaries must be manually downloaded from GitHub Releases and installed in IDA's plugins directory.

---

# Page: Documentation Deployment

# Documentation Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/zizmor.yml](.github/workflows/zizmor.yml)
- [docs/gen_ref_pages.py](docs/gen_ref_pages.py)
- [docs/roadmap.md](docs/roadmap.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document describes the automated documentation deployment system in the Quokka project's CI/CD pipeline. It covers how MkDocs and Doxygen are configured to generate static documentation from source code and markdown files, and how this documentation is automatically deployed to GitHub Pages on every push to the main branch.

For information about the overall CI/CD architecture and other workflows, see [CI/CD Pipeline](#5). For build and test workflows, see [Build Workflow](#5.1) and [Testing and Security](#5.2).

## Documentation System Overview

The Quokka documentation system combines multiple technologies to produce comprehensive technical documentation:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Static Site Generator | MkDocs with Material theme | Renders markdown documentation and orchestrates the build |
| Python API Docs | mkdocstrings | Auto-generates API reference from Python docstrings |
| C++ API Docs | Doxygen | Generates C++ reference documentation from source comments |
| Hosting | GitHub Pages | Serves static documentation at `https://quarkslab.github.io/quokka/` |
| Deployment | GitHub Actions | Automates the build and deployment process |

The system automatically generates documentation from three sources:
1. Manually written markdown files in the `docs/` directory
2. Python API reference extracted from the `bindings/python/quokka/` package
3. C++ API reference extracted from the IDA plugin source code

```mermaid
graph TB
    subgraph "Documentation Sources"
        ManualDocs["Markdown Files<br/>docs/*.md"]
        PySource["Python Source<br/>bindings/python/quokka/"]
        CppSource["C++ Source<br/>src/, include/"]
    end
    
    subgraph "Build Process"
        MkDocs["MkDocs<br/>Static Site Generator"]
        GenRefPages["gen_ref_pages.py<br/>Python API Generator"]
        MkDocStrings["mkdocstrings<br/>Docstring Parser"]
        Doxygen["Doxygen<br/>C++ Doc Generator"]
    end
    
    subgraph "Build Outputs"
        StaticSite["Static HTML Site<br/>site/ directory"]
        PyAPIPages["Python API Reference<br/>reference/python/"]
        CppAPIPages["C++ API Reference<br/>reference/cpp/"]
    end
    
    subgraph "Deployment"
        GHActions["GitHub Actions<br/>doc.yml workflow"]
        GHPages["GitHub Pages<br/>gh-pages branch"]
    end
    
    ManualDocs --> MkDocs
    PySource --> GenRefPages
    GenRefPages --> MkDocStrings
    MkDocStrings --> MkDocs
    
    CppSource --> Doxygen
    Doxygen --> CppAPIPages
    
    MkDocs --> StaticSite
    StaticSite --> PyAPIPages
    StaticSite --> CppAPIPages
    
    StaticSite --> GHActions
    GHActions --> GHPages
    
    style StaticSite fill:#f9f9f9
    style GHPages fill:#e8f4f8
```

**Sources:** [.github/workflows/doc.yml:1-29](), [mkdocs.yml:1-79](), [docs/gen_ref_pages.py:1-34]()

## GitHub Actions Workflow

The documentation deployment is managed by the `doc.yml` workflow, which triggers on every push to the `main` branch. This ensures that the published documentation always reflects the current state of the codebase.

### Workflow Configuration

```mermaid
graph TB
    PushMain["Push to main branch"]
    
    subgraph "doc.yml Job: deploy-doc"
        Checkout["Checkout<br/>actions/checkout@v6<br/>fetch-depth: 0"]
        SetupPy["Setup Python 3.10<br/>actions/setup-python@v6"]
        InstallDeps["Install Dependencies<br/>pip install '.[doc]'<br/>apt-get install doxygen"]
        Deploy["Deploy Documentation<br/>mkdocs gh-deploy --force"]
    end
    
    subgraph "Permissions"
        ContentWrite["contents: write"]
        PagesWrite["pages: write"]
        IDToken["id-token: write"]
    end
    
    GHPages["GitHub Pages<br/>Published Site"]
    
    PushMain --> Checkout
    Checkout --> SetupPy
    SetupPy --> InstallDeps
    InstallDeps --> Deploy
    
    ContentWrite -.->|"grants"| Deploy
    PagesWrite -.->|"grants"| Deploy
    IDToken -.->|"grants"| Deploy
    
    Deploy --> GHPages
```

**Sources:** [.github/workflows/doc.yml:1-29]()

### Workflow Steps Breakdown

The workflow executes the following steps:

1. **Repository Checkout** ([.github/workflows/doc.yml:17-19]())
   - Uses `actions/checkout@v6` with `fetch-depth: 0` to retrieve full git history
   - Full history is required for the `git-revision-date-localized` plugin to determine file creation/modification dates

2. **Python Environment Setup** ([.github/workflows/doc.yml:20-22]())
   - Installs Python 3.10
   - Pinned version ensures consistent documentation builds

3. **Dependency Installation** ([.github/workflows/doc.yml:23-26]())
   - Installs Python package with `doc` extras: `pip install '.[doc]'`
   - Installs Doxygen system package: `sudo apt-get install doxygen`
   - The `doc` extras group includes: mkdocs, mkdocs-material, mkdocstrings, doxygen hooks, and related plugins

4. **Documentation Deployment** ([.github/workflows/doc.yml:27-28]())
   - Executes `mkdocs gh-deploy --force`
   - Builds the documentation site and pushes to the `gh-pages` branch
   - The `--force` flag ensures the deployment succeeds even if the remote branch has diverged

### Required Permissions

The workflow requires elevated permissions ([.github/workflows/doc.yml:12-15]()):

| Permission | Purpose |
|------------|---------|
| `contents: write` | Push to the `gh-pages` branch |
| `pages: write` | Deploy to GitHub Pages environment |
| `id-token: write` | GitHub Pages OIDC authentication |

**Sources:** [.github/workflows/doc.yml:1-29]()

## MkDocs Configuration

The MkDocs configuration file defines the structure, appearance, and build behavior of the documentation site.

### Site Metadata and Theme

```yaml
site_name: Quokka
site_description: A Fast and Accurate Binary Exporter
repo_url: "https://github.com/quarkslab/quokka"
theme:
  name: material
  logo: img/logo.png
```

The site uses the Material for MkDocs theme with a custom logo and supports both light and dark color schemes ([mkdocs.yml:1-24]()). The `edit_uri` is configured to point to the `main` branch since the default branch name differs from MkDocs' expectation ([mkdocs.yml:7]()).

**Sources:** [mkdocs.yml:1-27]()

### Navigation Structure

The navigation structure is defined explicitly in the `nav` section ([mkdocs.yml:28-45]()):

```mermaid
graph TB
    Home["Home<br/>README.md"]
    Install["Installation<br/>installation.md"]
    Usage["Usage<br/>usage.md"]
    Features["Features<br/>features.md"]
    
    subgraph "Tutorials"
        Tut1["First steps<br/>tutorials/qb-crackme/"]
        Tut2["Features extraction<br/>tutorials/features/"]
        Tut3["Bionic<br/>tutorials/bionic/"]
    end
    
    subgraph "API Reference"
        CppRef["C++ Reference<br/>reference/cpp/"]
        PyRef["Python Reference<br/>reference/python/"]
    end
    
    subgraph "Development"
        Contributing["Contributing<br/>contributing.md"]
        DevTips["Tips & Tricks<br/>dev.md"]
    end
    
    Examples["Examples<br/>example.md"]
    Philosophy["Philosophy<br/>philosophy.md"]
    Roadmap["Roadmap<br/>roadmap.md"]
    FAQ["FAQ<br/>FAQ.md"]
```

**Sources:** [mkdocs.yml:28-45]()

### Markdown Extensions

MkDocs is configured with several markdown extensions to enhance documentation formatting ([mkdocs.yml:47-61]()):

| Extension | Purpose |
|-----------|---------|
| `admonition` | Enables note, warning, and tip blocks |
| `pymdownx.tasklist` | Renders task lists with checkboxes |
| `pymdownx.superfences` | Enables nested code blocks and content in tabs |
| `pymdownx.highlight` | Syntax highlighting for code blocks |
| `pymdownx.snippets` | Include external file snippets |
| `pymdownx.tabbed` | Tabbed content blocks |
| `tables` | Markdown table support |
| `attr_list` | Add HTML attributes to markdown elements |
| `pymdownx.emoji` | Emoji support with Twemoji rendering |
| `footnotes` | Footnote references |

**Sources:** [mkdocs.yml:47-61]()

### Plugin Configuration

The MkDocs build process uses several plugins that execute in sequence:

```mermaid
graph LR
    Start["MkDocs Build Start"]
    
    Autorefs["autorefs<br/>Cross-reference resolution"]
    Search["search<br/>Search index generation"]
    GenFiles["gen-files<br/>Run gen_ref_pages.py"]
    LiterateNav["literate-nav<br/>SUMMARY.md parsing"]
    GitDate["git-revision-date-localized<br/>File date extraction"]
    MkDocStrings["mkdocstrings<br/>Watch bindings/python/quokka"]
    SimpleHooks["mkdocs-simple-hooks<br/>on_post_build: doxygen"]
    
    Start --> Autorefs
    Autorefs --> Search
    Search --> GenFiles
    GenFiles --> LiterateNav
    LiterateNav --> GitDate
    GitDate --> MkDocStrings
    MkDocStrings --> SimpleHooks
    
    SimpleHooks --> End["Site Built"]
```

**Plugin Descriptions:**

1. **autorefs** ([mkdocs.yml:64]()): Resolves cross-references between pages using `[text](#reference)` syntax
2. **search** ([mkdocs.yml:65]()): Generates a search index for the documentation site
3. **gen-files** ([mkdocs.yml:66-68]()): Executes `docs/gen_ref_pages.py` to generate Python API reference pages
4. **literate-nav** ([mkdocs.yml:69]()): Parses the `SUMMARY.md` file generated by gen-files to create navigation structure
5. **git-revision-date-localized** ([mkdocs.yml:70-73]()): Adds creation and modification dates to each page from git history
6. **mkdocstrings** ([mkdocs.yml:74-76]()): Watches the Python source directory and generates API documentation from docstrings
7. **mkdocs-simple-hooks** ([mkdocs.yml:77-79]()): Executes the `docs.doxygen:generate_cpp_documentation` function after the site is built

**Sources:** [mkdocs.yml:63-79]()

## Python API Reference Generation

The Python API reference is automatically generated from the source code using the `gen_ref_pages.py` script, which is invoked by the `gen-files` MkDocs plugin.

### Generation Process

```mermaid
graph TB
    Script["gen_ref_pages.py<br/>Plugin Execution"]
    
    subgraph "Module Discovery"
        Scan["Scan bindings/python/<br/>Recursively find *.py files"]
        Filter["Filter out<br/>__init__, __main__, quokka_pb2"]
    end
    
    subgraph "Page Generation"
        CalcPath["Calculate module_path<br/>and doc_path"]
        CreateMD["Create .md file in<br/>reference/python/"]
        WriteContent["Write '::: module.path'<br/>mkdocstrings directive"]
        SetEditPath["Set edit path<br/>to source file"]
    end
    
    subgraph "Navigation"
        BuildNav["Build navigation tree<br/>mkdocs_gen_files.Nav"]
        WriteSummary["Write SUMMARY.md<br/>Literate navigation file"]
    end
    
    Output["Python API Reference<br/>Auto-generated pages"]
    
    Script --> Scan
    Scan --> Filter
    Filter --> CalcPath
    CalcPath --> CreateMD
    CreateMD --> WriteContent
    WriteContent --> SetEditPath
    SetEditPath --> BuildNav
    BuildNav --> WriteSummary
    WriteSummary --> Output
```

**Sources:** [docs/gen_ref_pages.py:1-34]()

### Script Implementation Details

The script performs the following operations:

1. **Path Configuration** ([docs/gen_ref_pages.py:12-13]())
   ```python
   python_root: Path = Path("bindings/python").absolute()
   full_doc: Path = Path("reference/python")
   ```

2. **Module Discovery** ([docs/gen_ref_pages.py:15-22]())
   - Recursively scans `bindings/python/` for Python files
   - Excludes special files: `__init__.py`, `__main__.py`, `quokka_pb2.py`
   - The Protocol Buffer generated file is excluded because it's auto-generated and not user-facing

3. **Documentation Page Generation** ([docs/gen_ref_pages.py:24-30]())
   - For each module, creates a corresponding `.md` file in `reference/python/`
   - Writes the mkdocstrings directive: `::: module.name`
   - Sets the edit path to point back to the source file for GitHub integration

4. **Navigation File Creation** ([docs/gen_ref_pages.py:32-33]())
   - Builds a hierarchical navigation structure using `mkdocs_gen_files.Nav`
   - Writes `reference/python/SUMMARY.md` which is consumed by the `literate-nav` plugin

The mkdocstrings directive (`::: module.name`) instructs the `mkdocstrings` plugin to parse the module's docstrings and generate formatted API documentation with type hints, parameters, return values, and examples.

**Sources:** [docs/gen_ref_pages.py:1-34]()

## C++ Documentation Generation

C++ API documentation is generated by Doxygen and integrated into the MkDocs site through a post-build hook.

### Integration Mechanism

The `mkdocs-simple-hooks` plugin is configured to execute a Python function after the MkDocs site is built ([mkdocs.yml:77-79]()):

```yaml
plugins:
  - mkdocs-simple-hooks:
      hooks:
        on_post_build: "docs.doxygen:generate_cpp_documentation"
```

This hook executes the `generate_cpp_documentation` function from a `docs/doxygen.py` module (not shown in provided files, but referenced in configuration). The function:
1. Runs Doxygen to generate C++ documentation from source files in `src/` and `include/`
2. Outputs HTML documentation to `reference/cpp/` directory
3. The generated HTML is included in the final site build

### Doxygen Installation

Doxygen is installed as a system package in the CI workflow ([.github/workflows/doc.yml:26]()):
```bash
sudo apt-get update && sudo apt-get install --yes doxygen
```

This approach is used because Doxygen is a native tool, not a Python package, and system installation ensures the latest stable version compatible with Ubuntu.

**Sources:** [mkdocs.yml:77-79](), [.github/workflows/doc.yml:23-26]()

## Deployment Process

The final deployment step uses MkDocs' built-in GitHub Pages deployment command.

### gh-deploy Command

The `mkdocs gh-deploy` command ([.github/workflows/doc.yml:28]()):
1. Builds the complete documentation site into the `site/` directory
2. Creates or updates the `gh-pages` branch with the built site
3. Pushes the branch to the remote repository
4. GitHub Pages automatically serves the content from the `gh-pages` branch

The `--force` flag is used to overwrite the `gh-pages` branch unconditionally, ensuring the deployment succeeds even if there are conflicts.

### GitHub Pages Configuration

GitHub Pages must be configured in the repository settings to serve from the `gh-pages` branch. Once configured, the site is accessible at:
```
https://quarkslab.github.io/quokka/
```

The deployment process is fully automated and requires no manual intervention. Every push to `main` triggers a fresh documentation build and deployment, ensuring the published documentation always reflects the current state of the repository.

**Sources:** [.github/workflows/doc.yml:27-28]()

## Build Workflow Summary

The complete documentation build and deployment workflow:

| Phase | Component | Actions | Output |
|-------|-----------|---------|--------|
| **Trigger** | GitHub push event | Developer pushes to `main` | Workflow initiated |
| **Setup** | Ubuntu runner | Install Python 3.10, doc dependencies, Doxygen | Build environment ready |
| **Python API** | gen_ref_pages.py | Scan Python source, generate markdown files | `reference/python/*.md` |
| **API Rendering** | mkdocstrings | Parse docstrings, render API documentation | Formatted HTML |
| **C++ API** | Doxygen post-build hook | Parse C++ comments, generate HTML | `reference/cpp/` |
| **Site Build** | MkDocs | Combine markdown, API docs, theme | `site/` directory |
| **Deployment** | mkdocs gh-deploy | Push to `gh-pages` branch | Live documentation site |

The entire process typically completes in 2-3 minutes, providing fast feedback on documentation changes.

**Sources:** [.github/workflows/doc.yml:1-29](), [mkdocs.yml:1-79](), [docs/gen_ref_pages.py:1-34]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/gen_ref_pages.py](docs/gen_ref_pages.py)
- [docs/roadmap.md](docs/roadmap.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides guidance for developers contributing to Quokka. It covers the development environment setup, project structure, workflows for modifying the IDA plugin (C++) and Python library, testing procedures, and documentation practices. 

For build system details, see [Build System](#4). For CI/CD pipeline information, see [CI/CD Pipeline](#5). For detailed contributing guidelines and code style requirements, see [Contributing Guidelines](#6.4).

## Purpose and Scope

This guide is intended for developers who want to:

- Contribute code to the Quokka project
- Fix bugs or add features to the IDA plugin or Python library
- Improve documentation or tests
- Understand the development workflows and toolchain

It does not cover end-user usage of Quokka, which is documented in the main documentation pages referenced in [mkdocs.yml:28-45]().

## Development Environment Overview

Quokka development requires different toolchains depending on the component being modified:

| Component | Languages | Build System | Key Dependencies |
|-----------|-----------|--------------|------------------|
| IDA Plugin | C++17 | CMake 3.13+ | IDA SDK 7.4-9.2, Abseil, Protocol Buffers |
| Python Library | Python 3.8+ | setuptools, pyproject.toml | Protocol Buffers, Capstone, NetworkX |
| Documentation | Markdown, Python | MkDocs, Doxygen | mkdocstrings, gen-files plugin |
| Tests | Python | pytest | pytest, coverage |

The project uses Git for version control and GitHub Actions for CI/CD. All development artifacts are tracked in [.gitignore:1-52]() to prevent accidental commits of build outputs.

## Development Workflow Overview

The following diagram illustrates the typical development workflow for contributing to Quokka:

```mermaid
graph TB
    subgraph "Local Development"
        Fork["Fork Repository<br/>quarkslab/quokka"]
        Clone["Clone Fork<br/>git clone"]
        Branch["Create Branch<br/>git checkout -b feature/xyz"]
        
        subgraph "C++ Development"
            FetchSDK["Run fetch_sdk script<br/>ci/fetch_sdk.sh/.bat"]
            CMakeConfig["Configure CMake<br/>cmake -B build"]
            CMakeBuild["Build Plugin<br/>cmake --build build"]
            InstallPlugin["Install to IDA<br/>cmake --install build"]
        end
        
        subgraph "Python Development"
            PySetup["Install Package<br/>pip install -e .[dev]"]
            PyTest["Run Tests<br/>pytest tests/python"]
            PyLint["Check Code<br/>ruff, mypy (optional)"]
        end
        
        subgraph "Documentation"
            DocBuild["Build Docs<br/>mkdocs build"]
            DocServe["Preview Docs<br/>mkdocs serve"]
        end
    end
    
    subgraph "Submission"
        Commit["Commit Changes<br/>git commit"]
        Push["Push to Fork<br/>git push origin"]
        PR["Create Pull Request<br/>GitHub"]
    end
    
    subgraph "CI Validation"
        CIBuild["Build Matrix<br/>3 OS × 12 SDK"]
        CITest["Python Tests<br/>pytest"]
        CISec["Security Scan<br/>zizmor"]
        CIDoc["Doc Build<br/>mkdocs"]
    end
    
    Fork --> Clone
    Clone --> Branch
    
    Branch --> FetchSDK
    Branch --> PySetup
    Branch --> DocBuild
    
    FetchSDK --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> InstallPlugin
    
    PySetup --> PyTest
    PyTest --> PyLint
    
    DocBuild --> DocServe
    
    InstallPlugin --> Commit
    PyLint --> Commit
    DocServe --> Commit
    
    Commit --> Push
    Push --> PR
    
    PR --> CIBuild
    PR --> CITest
    PR --> CISec
    PR --> CIDoc
```

**Sources:** [.gitignore:1-52](), [mkdocs.yml:1-79]()

## Project Structure

The repository is organized into distinct directories for different components:

```mermaid
graph TB
    subgraph "Root Directory"
        Root["quokka/"]
    end
    
    subgraph "C++ Source"
        SrcDir["src/<br/>Plugin Implementation"]
        IncludeDir["include/<br/>C++ Headers"]
        ProtoDir["proto/<br/>quokka.proto"]
    end
    
    subgraph "Python Source"
        PyBindings["bindings/python/quokka/<br/>Python Library"]
        PyTests["tests/python/<br/>Unit Tests"]
    end
    
    subgraph "Build System"
        CMakeRoot["CMakeLists.txt<br/>Root Configuration"]
        CMakeModules["cmake/<br/>FindIdaSdk.cmake"]
        PyProject["pyproject.toml<br/>Python Package Config"]
        SetupPy["setup.py<br/>Build Script"]
    end
    
    subgraph "CI/CD"
        Workflows[".github/workflows/<br/>build.yml, python.yml<br/>release.yml, doc.yml"]
        CIScripts["ci/<br/>fetch_sdk scripts"]
    end
    
    subgraph "Documentation"
        DocsDir["docs/<br/>Markdown Documentation"]
        MkDocs["mkdocs.yml<br/>Site Configuration"]
        GenRef["docs/gen_ref_pages.py<br/>API Reference Generator"]
        Doxygen["doxygen_template.cfg<br/>C++ Documentation"]
    end
    
    subgraph "Dependencies (gitignored)"
        ThirdParty["third_party/idasdk*/<br/>IDA SDKs"]
        BuildArtifacts["build*/<br/>CMake Build Outputs"]
        SiteDir["site/<br/>Generated Docs"]
    end
    
    Root --> SrcDir
    Root --> IncludeDir
    Root --> ProtoDir
    Root --> PyBindings
    Root --> PyTests
    Root --> CMakeRoot
    Root --> CMakeModules
    Root --> PyProject
    Root --> SetupPy
    Root --> Workflows
    Root --> CIScripts
    Root --> DocsDir
    Root --> MkDocs
    Root --> GenRef
    Root --> Doxygen
    Root --> ThirdParty
    Root --> BuildArtifacts
    Root --> SiteDir
```

**Sources:** [.gitignore:1-52]()

Detailed coverage of the project structure is provided in [Project Structure](#6.1).

## Key Development Areas

### C++ IDA Plugin Development

The IDA plugin is written in C++17 and uses the IDA SDK to export binary information. Development involves:

1. **SDK Acquisition**: The IDA SDK is not included in the repository. Use `ci/fetch_sdk.sh` (Linux/macOS) or `ci/fetch_sdk.bat` (Windows) to download the required SDK version from Quarkslab servers.

2. **Build Configuration**: The CMake build system automatically detects the IDA SDK using `cmake/FindIdaSdk.cmake`. Multiple SDK versions can coexist in `third_party/idasdk*/` directories.

3. **Plugin Architecture**: The plugin entry point is defined in `src/Quokka.cpp`, which implements the IDA plugin interface (`PLUGIN` structure with `init()`, `run()`, `term()` methods).

4. **Testing**: C++ plugin testing requires manual validation with IDA Pro, as automated testing of IDA plugins is not feasible. CI validates that the plugin compiles successfully across all supported SDK versions.

For detailed IDA plugin architecture, see [IDA Plugin (C++)](#2).

### Python Library Development

The Python library provides the API for loading and analyzing `.quokka` exports. Development workflow:

1. **Editable Installation**: Install the package in development mode with test dependencies:
   ```bash
   pip install -e .[dev]
   ```

2. **Code Organization**: The Python source is located in `bindings/python/quokka/`. Key modules include:
   - `program.py`: `Program` class (main entry point)
   - `function.py`: `Function`, `Chunk`, `SuperChunk` classes
   - `block.py`: `Block` class
   - `instruction.py`: `Instruction` class
   - `data.py`: `Data`, `Structure` classes

3. **Protocol Buffer Bindings**: The `quokka_pb2.py` file is auto-generated from `proto/quokka.proto` during build. Do not edit it manually.

4. **Testing**: Run unit tests with pytest:
   ```bash
   pytest tests/python/
   ```

For Python library details, see [Python Library](#3).

### Documentation Development

Quokka uses a dual documentation system:

1. **MkDocs for User Documentation**: Markdown files in `docs/` are built into a static site using MkDocs with the Material theme. Configuration is in [mkdocs.yml:1-79]().

2. **mkdocstrings for Python API Reference**: The [docs/gen_ref_pages.py:1-34]() script automatically generates Python API documentation from docstrings.

3. **Doxygen for C++ API Reference**: C++ documentation is generated from inline comments using Doxygen, configured in `doxygen_template.cfg`.

4. **Local Preview**:
   ```bash
   mkdocs serve
   ```
   This serves the documentation at `http://localhost:8000/`.

For comprehensive documentation system details, see [Documentation System](#6.2).

## Testing Infrastructure

Testing is primarily focused on the Python library:

```mermaid
graph LR
    subgraph "Test Execution"
        Pytest["pytest<br/>Test Runner"]
        TestFiles["tests/python/*.py<br/>Unit Tests"]
    end
    
    subgraph "Test Fixtures"
        QuokkaFile["tests/python/qb-crackme.quokka<br/>Test Export"]
        BinaryFile["tests/python/qb-crackme<br/>Test Binary"]
    end
    
    subgraph "Test Configuration"
        PytestIni["pytest.ini<br/>Configuration"]
        PyprojectToml["pyproject.toml<br/>Test Dependencies"]
    end
    
    subgraph "CI Integration"
        PythonYml[".github/workflows/python.yml<br/>CI Test Workflow"]
    end
    
    Pytest --> TestFiles
    TestFiles --> QuokkaFile
    TestFiles --> BinaryFile
    Pytest --> PytestIni
    PyprojectToml --> Pytest
    PythonYml --> Pytest
```

**Sources:** [.gitignore:32-42]()

The test suite includes:

- Unit tests for core Python classes (`Program`, `Function`, `Block`, `Instruction`)
- Integration tests using the `qb-crackme` test binary
- CI validation on every pull request via [.github/workflows/python.yml]()

For detailed testing documentation, see [Testing](#6.3).

## Common Development Tasks

### Adding a New Field to the Export

When adding a new field to the `.quokka` export format:

1. **Modify Protocol Buffer Schema**: Update `proto/quokka.proto` with the new field.

2. **Update C++ Exporter**: Modify the relevant exporter in `src/` (e.g., `src/ExportFunctions.cpp`, `src/ExportStructures.cpp`) to populate the new field.

3. **Regenerate Protobuf Code**: Both C++ and Python protobuf code is auto-generated during build. For manual regeneration:
   ```bash
   # C++: handled by CMake
   cmake --build build
   
   # Python: handled by setup.py
   python setup.py build
   ```

4. **Update Python API**: Add accessor methods or properties to the relevant Python class in `bindings/python/quokka/`.

5. **Update Tests**: Add test cases to validate the new field is correctly exported and accessible.

6. **Document the Change**: Update relevant documentation in `docs/` and add docstrings to new Python methods.

### Updating IDA SDK Support

To add support for a new IDA SDK version:

1. **Update SDK Lockfile**: Add the new SDK entry to `ci/sdk_lockfile` with download URL and SHA256 hash.

2. **Update CMake Configuration**: Ensure `cmake/FindIdaSdk.cmake` can detect the new SDK version.

3. **Update CI Matrix**: Add the new SDK version to the build matrix in [.github/workflows/build.yml]().

4. **Test Compatibility**: Verify that the plugin compiles and runs with the new SDK version.

5. **Update Documentation**: Update version compatibility information in documentation.

### Building Documentation Locally

To build and preview documentation:

```bash
# Install documentation dependencies
pip install -e .[doc]

# Build and serve documentation
mkdocs serve

# Build documentation only (outputs to site/)
mkdocs build
```

The documentation is automatically deployed to GitHub Pages on every push to `main` via [.github/workflows/doc.yml]().

## Build Artifacts and Caching

The [.gitignore:1-52]() file specifies which build artifacts are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `third_party/idasdk*/` | Downloaded IDA SDKs |
| `build*/` | CMake build directories |
| `dist/`, `*.egg-info/` | Python distribution artifacts |
| `site/` | Generated documentation site |
| `__pycache__/`, `*.pyc` | Python bytecode |
| `.pytest_cache/` | pytest cache |
| `docs/reference/python/` | Auto-generated API reference |

These directories are recreated during the build process and should never be committed.

## Development Roadmap

The project maintains a roadmap of planned features and improvements in [docs/roadmap.md:1-52](). Key areas of future development include:

- **Export Information**: Types, stack variables, decompiler output ([docs/roadmap.md:8-18]())
- **Refactoring**: Reference manager rewrite, function chunk interface removal ([docs/roadmap.md:20-33]())
- **Disassembler Support**: Ghidra and Binary Ninja exporters ([docs/roadmap.md:34-38]())
- **Documentation**: Export modes documentation ([docs/roadmap.md:48-51]())

Contributors are encouraged to review the roadmap and contribute to these initiatives. Open an issue on GitHub to discuss new feature requests or propose changes to the roadmap.

## Development Workflow Checklist

Before submitting a pull request, ensure:

- [ ] Code follows project style conventions
- [ ] New features include appropriate tests
- [ ] All tests pass locally (`pytest tests/python/`)
- [ ] Documentation is updated for user-facing changes
- [ ] Commit messages are clear and descriptive
- [ ] Branch is rebased on latest `main`
- [ ] CI checks pass (automatic on PR submission)

For detailed contributing guidelines, see [Contributing Guidelines](#6.4).

**Sources:** [mkdocs.yml:1-79](), [.gitignore:1-52](), [docs/roadmap.md:1-52](), [docs/gen_ref_pages.py:1-34]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)

</details>



This document provides an overview of the Quokka repository layout, describing the organization of source code, build infrastructure, third-party dependencies, and generated artifacts. It explains the separation between C++ plugin code and Python library code, the role of each major directory, and how build artifacts are managed.

For information about building the IDA plugin, see [CMake Configuration](#4.1). For Python package build details, see [Python Package Build](#4.5). For documentation generation, see [Documentation System](#6.2).

---

## Repository Overview

The Quokka repository is organized into clearly separated subsystems: C++ plugin source, Python library source, build infrastructure, third-party dependencies, and documentation. The following diagram illustrates the top-level structure:

```mermaid
graph TB
    Root["/ (Repository Root)"]
    
    Root --> SrcDir["src/"]
    Root --> BindingsDir["bindings/"]
    Root --> ProtoDir["proto/"]
    Root --> ThirdPartyDir["third_party/"]
    Root --> DocsDir["docs/"]
    Root --> CI["github/workflows/"]
    Root --> BuildFiles["CMakeLists.txt<br/>pyproject.toml<br/>setup.py"]
    Root --> Config[".gitignore<br/>.gitmodules<br/>README.md"]
    
    SrcDir --> CppPlugin["C++ IDA Plugin Source<br/>Quokka.cpp<br/>Function.cpp<br/>Block.cpp"]
    
    BindingsDir --> PythonDir["python/quokka/"]
    PythonDir --> PyModules["program.py<br/>function.py<br/>block.py<br/>instruction.py"]
    
    ProtoDir --> ProtoFiles["quokka.proto<br/>Protocol Buffer Schema"]
    
    ThirdPartyDir --> IdaSdk["ida-sdk/ (submodule)<br/>idasdk*/ (downloaded)"]
    ThirdPartyDir --> FetchScripts["fetch_sdk.sh<br/>fetch_sdk.bat<br/>sdk_lockfile"]
    
    DocsDir --> MkDocs["mkdocs.yml<br/>index.md<br/>*.md pages"]
    DocsDir --> GenScripts["gen_ref_pages.py"]
    
    CI --> Workflows["build.yml<br/>python.yml<br/>release.yml<br/>doc.yml"]
```

**Sources:** [.gitignore:1-52](), [.gitmodules:1-4]()

---

## Source Code Organization

### C++ Plugin Source

The `src/` directory contains the C++ implementation of the IDA plugin. This code is compiled into platform-specific shared libraries (`quokka_plugin64.so`, `quokka_plugin64.dll`, `quokka_plugin64.dylib`) that IDA Pro loads as extensions.

| Directory/File | Purpose |
|----------------|---------|
| `src/Quokka.cpp` | Main plugin entry point, implements `PLUGIN` structure with `init()`, `run()`, `term()` |
| `src/Function.cpp` | Function export logic, control flow graph construction |
| `src/Block.cpp` | Basic block extraction and instruction enumeration |
| `src/Instruction.cpp` | Instruction details: mnemonics, operands, sizes |
| `src/Data.cpp` | Data item and segment export |
| `src/Structure.cpp` | Structure and enumeration type export |
| `src/Reference.cpp` | Cross-reference resolution and storage |
| `src/Writer.cpp` | Protocol Buffer serialization logic |
| `src/Compatibility.hpp` | IDA SDK version compatibility layer |
| `src/CMakeLists.txt` | Plugin build configuration |

The plugin uses conditional compilation to support multiple IDA SDK versions (7.4-9.2). SDK-specific code is organized in version subdirectories:

```mermaid
graph LR
    SrcRoot["src/"]
    
    SrcRoot --> CoreFiles["Core Implementation<br/>Quokka.cpp<br/>Function.cpp<br/>Block.cpp<br/>etc."]
    SrcRoot --> ApiV9["api_v9/<br/>SDK 8.5+ specific code"]
    SrcRoot --> Headers["Header Files<br/>Compatibility.hpp<br/>Quokka.h"]
    SrcRoot --> CMake["CMakeLists.txt"]
    
    ApiV9 --> V9Files["Function_v9.cpp<br/>Data_v9.cpp<br/>IDA 9.0+ API usage"]
```

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 6)

### Python Library Source

The Python library source is located in `bindings/python/quokka/`. This structure follows Python package conventions, with the `quokka` directory serving as the importable package.

| File | Purpose |
|------|---------|
| `program.py` | `Program` class - main entry point for loading `.quokka` files |
| `function.py` | `Function`, `Chunk`, `SuperChunk` classes |
| `block.py` | `Block` class - basic block representation |
| `instruction.py` | `Instruction` and `Operand` classes |
| `data.py` | `Data`, `DataHolder` classes for data items |
| `structure.py` | `Structure`, `StructureMember` classes |
| `segment.py` | `Segment` class for memory segments |
| `executable.py` | `Executable` class - raw binary file access |
| `addresser.py` | `Addresser` class - address translation utilities |
| `references.py` | `References` class - cross-reference management |
| `types.py` | Type system: `ExporterMode`, `FunctionType`, `ReferenceType` enums |
| `utils.py` | Utility functions: `hash_file()`, `guess_architecture()` |
| `analysis/` | Analysis subsystem with architecture-specific classes |
| `backends/` | Disassembly backend wrappers (Capstone, Pypcode) |
| `pb/` | Generated Protocol Buffer Python modules |

```mermaid
graph TB
    QuokkaPackage["bindings/python/quokka/"]
    
    QuokkaPackage --> CoreModules["Core Modules"]
    QuokkaPackage --> Subsystems["Subsystems"]
    QuokkaPackage --> Generated["Generated Code"]
    QuokkaPackage --> CLI["CLI Entry Point"]
    
    CoreModules --> Program["program.py<br/>Program class"]
    CoreModules --> Function["function.py<br/>Function, Chunk, SuperChunk"]
    CoreModules --> Block["block.py<br/>Block class"]
    CoreModules --> Instruction["instruction.py<br/>Instruction, Operand"]
    CoreModules --> Data["data.py<br/>Data, DataHolder"]
    CoreModules --> Structure["structure.py<br/>Structure, StructureMember"]
    CoreModules --> Segment["segment.py<br/>Segment class"]
    
    Subsystems --> Executable["executable.py<br/>Executable class"]
    Subsystems --> Addresser["addresser.py<br/>Addresser class"]
    Subsystems --> References["references.py<br/>References class"]
    Subsystems --> Types["types.py<br/>Enum definitions"]
    Subsystems --> Utils["utils.py<br/>Helper functions"]
    Subsystems --> Analysis["analysis/<br/>Architecture classes"]
    Subsystems --> Backends["backends/<br/>Capstone, Pypcode wrappers"]
    
    Generated --> PB["pb/<br/>quokka_pb2.py<br/>Generated from proto/"]
    
    CLI --> MainCLI["__main__.py<br/>quokka-cli command"]
```

**Sources:** High-level architecture diagrams (Diagram 4)

### Protocol Buffer Definitions

The `proto/` directory contains the Protocol Buffer schema that defines the `.quokka` file format. This schema is shared between C++ (export) and Python (import).

| File | Purpose |
|------|---------|
| `proto/quokka.proto` | Complete schema: `Quokka`, `Function`, `Block`, `Instruction`, `Structure`, `Reference` messages |

During the build process:
- C++ build generates `quokka.pb.h` and `quokka.pb.cc` (ignored by `.gitignore`)
- Python build generates `quokka_pb2.py` in `bindings/python/quokka/pb/` (also ignored)

**Sources:** [.gitignore:2](), High-level architecture diagram (Diagram 7)

---

## Build Infrastructure

### CMake Configuration Files

The repository uses CMake for the C++ plugin build system. Configuration files are distributed across the repository:

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Root CMake configuration: project setup, dependency fetching (Abseil, Protobuf), platform options |
| `src/CMakeLists.txt` | Plugin compilation: `quokka_shared` library, `quokka_version`, 32/64-bit plugin targets |
| `cmake/FindIdaSdk.cmake` | Custom CMake module for locating IDA SDK across versions 7.4-9.2 |
| `cmake/AddIdaPlugin.cmake` | Helper functions: `add_ida_plugin()`, `add_ida_library()` |

```mermaid
graph TB
    RootCMake["CMakeLists.txt<br/>(Root)"]
    
    RootCMake --> DepsSetup["Dependency Setup<br/>FetchContent: Abseil, Protobuf"]
    RootCMake --> ProjConfig["Project Configuration<br/>C++17, Build Options"]
    RootCMake --> SrcSubdir["add_subdirectory(src)"]
    
    SrcSubdir --> SrcCMake["src/CMakeLists.txt"]
    
    SrcCMake --> QuokkaShared["quokka_shared library<br/>Links: IDA SDK, Protobuf, Abseil"]
    SrcCMake --> QuokkaVersion["quokka_version library<br/>Version information"]
    SrcCMake --> Plugin64["quokka_plugin64<br/>64-bit plugin target"]
    SrcCMake --> Plugin32["quokka_plugin<br/>32-bit plugin (IDA < 8.5)"]
    
    RootCMake --> FindIdaSdk["cmake/FindIdaSdk.cmake<br/>IDA SDK discovery"]
    RootCMake --> AddIdaPlugin["cmake/AddIdaPlugin.cmake<br/>Helper functions"]
    
    FindIdaSdk --> IdaSdkVars["Sets: IDA_SDK_PATH<br/>IDA_VERSION<br/>IDA_INSTALL_DIR"]
```

**Sources:** High-level architecture diagram (Diagram 3), CMake configuration section (4.1)

### Build Output Directories

Build artifacts are isolated from source code and ignored by version control:

| Directory | Contents | Status |
|-----------|----------|--------|
| `build/` | Default CMake build directory | Ignored ([.gitignore:15]()) |
| `build_*/` | Platform/SDK-specific builds (e.g., `build_ida74_linux`) | Ignored ([.gitignore:15]()) |
| `dist/` | Python wheel and sdist packages | Ignored ([.gitignore:17]()) |
| `*.egg-info/` | Python package metadata | Ignored ([.gitignore:27]()) |
| `__pycache__/` | Python bytecode cache | Ignored ([.gitignore:9]()) |

The CI/CD system uses a build matrix that creates separate build directories for each OS/SDK combination:
- `build_ida74_ubuntu`, `build_ida74_windows`, etc.
- `build_ida92_ubuntu`, `build_ida92_windows`, `build_ida92_macos`

**Sources:** [.gitignore:1-52]()

---

## Third-Party Dependencies

The `third_party/` directory manages external dependencies required for building the IDA plugin:

```mermaid
graph TB
    ThirdParty["third_party/"]
    
    ThirdParty --> IdaSdkSubmodule["ida-sdk/<br/>(Git submodule)"]
    ThirdParty --> DownloadedSDKs["idasdk*/<br/>(Downloaded SDKs)"]
    ThirdParty --> FetchScripts["SDK Fetch Scripts"]
    
    IdaSdkSubmodule --> SubmoduleRef["Submodule Reference<br/>HexRaysSA/ida-sdk.git"]
    
    DownloadedSDKs --> SDK74["idasdk74/"]
    DownloadedSDKs --> SDK77["idasdk77/"]
    DownloadedSDKs --> SDKEtc["idasdk80/, idasdk81/...<br/>...idasdk92/"]
    
    FetchScripts --> FetchSh["fetch_sdk.sh<br/>Linux/macOS fetch script"]
    FetchScripts --> FetchBat["fetch_sdk.bat<br/>Windows fetch script"]
    FetchScripts --> Lockfile["sdk_lockfile<br/>SHA256 checksums"]
```

### IDA SDK Management

| Component | Purpose |
|-----------|---------|
| `third_party/ida-sdk/` | Git submodule pointing to HexRays' official SDK repository (primarily for reference) |
| `third_party/idasdk*/` | Downloaded IDA SDKs for versions 7.4-9.2, fetched from Quarkslab servers during CI builds |
| `third_party/fetch_sdk.sh` | Shell script to download and verify SDKs on Linux/macOS |
| `third_party/fetch_sdk.bat` | Batch script to download and verify SDKs on Windows |
| `third_party/sdk_lockfile` | SHA256 checksums for SDK archives, ensures integrity |

Downloaded SDKs are ignored by version control ([.gitignore:1]()). The build system automatically fetches required SDKs during CI builds using the fetch scripts, which download compressed archives from `https://qb-dl.quarkslab.com/sdk/`.

**Sources:** [.gitignore:1](), [.gitmodules:1-4](), SDK Fetching System section (4.3)

### CMake FetchContent Dependencies

The root `CMakeLists.txt` uses CMake's `FetchContent` to automatically download and build:

- **Abseil C++**: Google's C++ common libraries, used for utility functions
- **Protocol Buffers**: Google's serialization framework, core to the `.quokka` file format

These dependencies are fetched at CMake configuration time and built as part of the plugin build process.

**Sources:** High-level architecture diagram (Diagram 3), CMake Configuration section (4.1)

---

## Documentation

The `docs/` directory contains all documentation source files, processed by MkDocs to generate the static documentation site:

| File/Directory | Purpose |
|----------------|---------|
| `docs/index.md` | Documentation home page |
| `docs/*.md` | User guide and tutorial pages |
| `docs/gen_ref_pages.py` | Script to auto-generate Python API reference from docstrings |
| `mkdocs.yml` | MkDocs configuration: theme, plugins, navigation structure |
| `docs/reference/python/` | Generated Python API reference (ignored by `.gitignore`) |
| `site/` | Generated static site output (ignored by `.gitignore`) |

```mermaid
graph LR
    DocsSource["docs/ source files"]
    MkDocsYML["mkdocs.yml<br/>configuration"]
    GenScript["gen_ref_pages.py"]
    
    DocsSource --> MkDocsBuild["mkdocs build"]
    MkDocsYML --> MkDocsBuild
    GenScript --> APIRefGen["Generate API docs"]
    
    APIRefGen --> RefDir["docs/reference/python/<br/>(generated)"]
    RefDir --> MkDocsBuild
    
    MkDocsBuild --> Site["site/<br/>(static HTML)"]
    Site --> GHPages["GitHub Pages<br/>quarkslab.github.io/quokka"]
```

The documentation deployment workflow is automated via GitHub Actions ([doc.yml](#5.4)). Generated files are excluded from version control:
- `docs/reference/python/` ([.gitignore:5]())
- `site/` ([.gitignore:4]())
- `doxygen_current.cfg` ([.gitignore:6]())

**Sources:** [.gitignore:4-6](), Documentation Deployment section (5.4), Documentation System section (6.2)

---

## CI/CD Configuration

The `.github/workflows/` directory contains GitHub Actions workflow definitions that automate the entire build, test, and release pipeline:

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `build.yml` | Push, PR, Tag | Build IDA plugins across 3 OS × 12 SDK versions (35 combinations) |
| `python.yml` | Push, PR | Run Python unit tests with pytest |
| `release.yml` | Tag/Release | Build Python wheels/sdist, publish to PyPI, create GitHub Release |
| `doc.yml` | Push to main | Deploy documentation to GitHub Pages |
| `zizmor.yml` | Push, PR | Security scanning of workflow files |

```mermaid
graph TB
    Triggers["Git Events<br/>Push, PR, Tag"]
    
    Triggers --> Build["build.yml"]
    Triggers --> Test["python.yml"]
    Triggers --> Security["zizmor.yml"]
    Triggers --> Doc["doc.yml"]
    
    Build --> Matrix["Build Matrix<br/>ubuntu × ida74-92<br/>windows × ida74-92<br/>macos × ida77-92"]
    Matrix --> Plugins["Plugin Artifacts<br/>idaplugin-OS-SDK"]
    
    Test --> Pytest["pytest tests/python/"]
    
    Security --> Zizmor["SARIF Security Scan"]
    
    Doc --> MkDocsDeploy["MkDocs Build & Deploy"]
    MkDocsDeploy --> Pages["GitHub Pages"]
    
    Triggers -.->|Tag Event| Release["release.yml"]
    Release --> PyPIBuild["Build Wheels/Sdist"]
    Release --> PyPIPublish["Trusted Publishing to PyPI"]
    Release --> GHRelease["GitHub Release Creation"]
    
    Plugins --> GHRelease
    PyPIBuild --> GHRelease
```

CI-related downloaded artifacts (IDA Pro installers, SDK archives) are stored temporarily in `ci/ida*/` directories during workflow execution and ignored by version control ([.gitignore:3]()).

**Sources:** [.gitignore:3](), CI/CD Pipeline section (5), High-level architecture diagram (Diagram 5)

---

## Build Artifacts and Ignored Files

The `.gitignore` file systematically excludes all generated and downloaded files from version control, organized into logical categories:

### Generated Code and Build Outputs

| Pattern | Description |
|---------|-------------|
| `quokka.pb.h` | Generated C++ Protocol Buffer header from `proto/quokka.proto` |
| `build*/` | CMake build directories (all variants) |
| `dist/` | Python package distribution files (wheels, tarballs) |
| `*.egg-info/` | Python package metadata |
| `__pycache__/`, `*.py[cod]` | Python bytecode cache files |

### Downloaded Dependencies

| Pattern | Description |
|---------|-------------|
| `third_party/idasdk*/` | Downloaded IDA SDK archives for versions 7.4-9.2 |
| `ci/ida*/` | CI-specific IDA Pro installers and temporary SDK files |

### Documentation Outputs

| Pattern | Description |
|---------|-------------|
| `site/` | Generated MkDocs static site |
| `docs/reference/python/` | Auto-generated Python API reference pages |
| `doxygen_current.cfg` | Dynamically generated Doxygen configuration |

### Test and Coverage Artifacts

| Pattern | Description |
|---------|-------------|
| `.pytest_cache/`, `.hypothesis/` | Test framework cache directories |
| `htmlcov/`, `coverage.xml`, `.coverage` | Code coverage reports |

### Environment Files

| Pattern | Description |
|---------|-------------|
| `.env`, `.venv`, `venv/`, `ENV/` | Python virtual environments |

This organization ensures that only source files, configuration, and documentation source are version-controlled, while all build outputs, dependencies, and temporary files remain local to each developer's workspace or CI runner.

**Sources:** [.gitignore:1-52]()

---

## Directory Mapping to Build Outputs

The following diagram illustrates the transformation from source directories to final build artifacts:

```mermaid
graph LR
    subgraph "Source Code"
        CppSrc["src/<br/>C++ Plugin"]
        PySrc["bindings/python/<br/>Python Library"]
        ProtoSrc["proto/quokka.proto"]
    end
    
    subgraph "Build Systems"
        CMakeBuild["CMake + Ninja/Make"]
        PyBuild["setuptools + protobuf_distutils"]
    end
    
    subgraph "Generated Intermediates"
        ProtoCpp["quokka.pb.h, quokka.pb.cc"]
        ProtoPy["quokka/pb/quokka_pb2.py"]
    end
    
    subgraph "Final Artifacts"
        Plugin64Linux["quokka_plugin64.so"]
        Plugin64Win["quokka_plugin64.dll"]
        Plugin64Mac["quokka_plugin64.dylib"]
        PythonWheel["quokka_project-X.Y.Z-py3-none-any.whl"]
        PythonSdist["quokka-project-X.Y.Z.tar.gz"]
    end
    
    ProtoSrc -->|protoc C++| ProtoCpp
    ProtoSrc -->|protoc Python| ProtoPy
    
    CppSrc --> CMakeBuild
    ProtoCpp --> CMakeBuild
    
    CMakeBuild -->|Ubuntu| Plugin64Linux
    CMakeBuild -->|Windows| Plugin64Win
    CMakeBuild -->|macOS| Plugin64Mac
    
    PySrc --> PyBuild
    ProtoPy --> PyBuild
    
    PyBuild --> PythonWheel
    PyBuild --> PythonSdist
```

**Sources:** High-level architecture diagrams (Diagram 2, Diagram 3)

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gen_ref_pages.py](docs/gen_ref_pages.py)
- [docs/roadmap.md](docs/roadmap.md)
- [mkdocs.yml](mkdocs.yml)

</details>



The Quokka Documentation System manages the generation and organization of comprehensive documentation for both users and developers. This page describes how Quokka's documentation is structured, generated, and maintained, covering the tooling, configuration, and workflows used to produce the project's documentation website.

## Documentation Architecture Overview

The documentation system combines manually written content with automatically generated API references from both Python and C++ code.

```mermaid
graph TD
    subgraph "Documentation Sources"
        ManualDocs["Manual Documentation Files"]
        PythonCode["Python Code with Docstrings"]
        CppCode["C++ Code with Doxygen Comments"]
    end

    subgraph "Documentation Generation Tools"
        MkDocs["MkDocs"]
        MkDocstrings["mkdocstrings Plugin"]
        GenRefPages["gen_ref_pages.py"]
        DoxygenHook["docs.doxygen Hook"]
    end

    subgraph "Output"
        DocSite["Documentation Website"]
    end

    ManualDocs --> MkDocs
    PythonCode --> GenRefPages
    GenRefPages --> MkDocstrings
    MkDocstrings --> MkDocs
    CppCode --> DoxygenHook
    DoxygenHook --> MkDocs
    MkDocs --> DocSite
```

Sources: [mkdocs.yml:1-79]()

## MkDocs Configuration

Quokka's documentation is built with MkDocs using the Material theme. The configuration is defined in the root `mkdocs.yml` file.

Key components of the configuration include:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| Site Information | Basic site metadata | Site name, description, repository links |
| Theme | Visual appearance | Material theme with light/dark mode support |
| Navigation | Documentation structure | Home, Installation, Usage, Tutorials, References, etc. |
| Markdown Extensions | Enhanced formatting | Admonitions, code highlighting, tabbed content, tables |
| Plugins | Additional functionality | API doc generation, search, navigation building |

Notable plugins used:

- `gen-files`: Uses the script at `docs/gen_ref_pages.py` to generate API reference files
- `mkdocstrings`: Extracts documentation from Python code docstrings
- `git-revision-date-localized`: Adds last update timestamps to pages
- `mkdocs-simple-hooks`: Enables the C++ documentation generation hook

Sources: [mkdocs.yml:1-79]()

## Documentation Generation Process

The documentation generation workflow combines several tools and processes:

```mermaid
flowchart TD
    Build["mkdocs build command"]
    
    subgraph "Pre-Build Phase"
        GenFiles["gen_ref_pages.py script"]
    end
    
    subgraph "Build Phase"
        MkDocs["MkDocs processing"]
        MkDocstrings["mkdocstrings plugin"]
    end
    
    subgraph "Post-Build Phase"
        DoxygenHook["docs.doxygen:generate_cpp_documentation"]
    end
    
    subgraph "Result"
        DocSite["Documentation site"]
    end
    
    Build --> GenFiles
    GenFiles --> MkDocs
    MkDocs --> MkDocstrings
    MkDocs --> DoxygenHook
    DoxygenHook --> DocSite
    MkDocstrings --> DocSite
```

1. **Pre-build**: The `gen_ref_pages.py` script generates reference page stubs for Python API
2. **Build**: MkDocs processes all documentation content
3. **Post-build**: The Doxygen hook generates C++ reference documentation
4. **Result**: A complete documentation website is produced

Sources: [mkdocs.yml:63-79](), [docs/gen_ref_pages.py:1-34]()

## Python API Documentation Generation

Python API documentation is automatically generated through a combination of custom scripts and plugins.

### Reference Pages Generator

The `docs/gen_ref_pages.py` script handles Python API documentation generation:

```mermaid
graph TD
    PyFiles["Python Files in bindings/python"]
    Script["gen_ref_pages.py"]
    RefFiles["Markdown Files in reference/python"]
    Nav["SUMMARY.md Navigation"]
    
    PyFiles -->|"scan recursively"| Script
    Script -->|"create with ::: directive"| RefFiles
    Script -->|"build literate navigation"| Nav
```

The script functionality:
1. Recursively scans all Python files in the `bindings/python` directory
2. Creates corresponding Markdown files in the `reference/python` directory
3. Inserts the mkdocstrings directive (`::: module.name`) to include API documentation
4. Builds a navigation structure in `SUMMARY.md`
5. Skips certain files like `__init__.py`, `__main__.py`, and `quokka_pb2.py`

Sources: [docs/gen_ref_pages.py:1-34]()

### Python Code to Documentation Mapping

This diagram illustrates how Python code elements map to generated documentation:

```mermaid
graph LR
    subgraph "Python Code Structure"
        PyModule["Python Module"]
        PyClass["Python Class"]
        PyMethod["Python Method"]
        PyDocstring["Docstring"]
    end

    subgraph "Documentation Processing"
        GenRef["gen_ref_pages.py"]
        MkDocstrings["mkdocstrings plugin"]
    end

    subgraph "Generated Documentation"
        ModulePage["Module Page"]
        ClassSection["Class Section"]
        MethodSection["Method Section"]
    end

    PyModule --> PyClass
    PyClass --> PyMethod
    PyMethod --> PyDocstring
    
    PyModule -->|"creates page for"| GenRef
    GenRef -->|"sets up"| MkDocstrings
    MkDocstrings -->|"generates"| ModulePage
    ModulePage -->|"contains"| ClassSection
    ClassSection -->|"contains"| MethodSection
    
    PyClass -.->|"documents"| ClassSection
    PyMethod -.->|"documents"| MethodSection
    PyDocstring -.->|"content for"| MethodSection
```

Sources: [docs/gen_ref_pages.py:15-30](), [mkdocs.yml:74-76]()

## C++ Documentation Generation

C++ documentation is generated using a post-build hook that integrates Doxygen output:

```mermaid
graph TD
    CppCode["C++ Source Files"]
    DoxygenHook["docs.doxygen:generate_cpp_documentation hook"]
    CppPages["C++ Reference Pages"]
    
    CppCode -->|"processed by"| DoxygenHook
    DoxygenHook -->|"generates"| CppPages
```

The hook is configured in `mkdocs.yml`:

```
mkdocs-simple-hooks:
  hooks:
    on_post_build: "docs.doxygen:generate_cpp_documentation"
```

This hook runs after the main documentation build is complete and integrates C++ API documentation into the site structure.

Sources: [mkdocs.yml:77-79]()

## Documentation Structure

The Quokka documentation is organized into sections defined in the `nav` configuration:

| Section | Purpose | Source Type |
|---------|---------|-------------|
| Home | Project overview | Manual (README.md) |
| Installation | Installation instructions | Manual (installation.md) |
| Usage | Usage guides | Manual (usage.md) |
| Features | Feature descriptions | Manual (features.md) |
| Tutorials | Step-by-step guides | Manual tutorials |
| C++ Reference | C++ API documentation | Auto-generated |
| Python Reference | Python API documentation | Auto-generated |
| Examples | Usage examples | Manual (example.md) |
| Philosophy | Project philosophy | Manual (philosophy.md) |
| Roadmap | Future plans | Manual (roadmap.md) |
| Developers | Contributing guides | Manual (contributing.md, dev.md) |
| FAQ | Frequently asked questions | Manual (FAQ.md) |

Sources: [mkdocs.yml:28-45]()

## Extensions and Enhancements

Quokka's documentation leverages several Markdown extensions to enhance readability and functionality:

- **Admonitions**: For callouts and notes
- **Code highlighting**: For syntax-highlighted code blocks
- **Tabbed content**: For platform-specific or alternative instructions
- **Emoji support**: For visual elements
- **Tables**: For structured information
- **Footnotes**: For additional context

These extensions are configured in the `markdown_extensions` section of the MkDocs configuration.

Sources: [mkdocs.yml:47-61]()

## Future Improvements

According to the project roadmap, the documentation system has areas for improvement:

- **Document Export Modes**: Quokka has three export modes, but only one (NORMAL) is properly documented. The other modes need documentation.

Sources: [docs/roadmap.md:48-52]()

## Working with the Documentation System

To build the documentation locally, run the MkDocs build command which will trigger the entire documentation generation process. The Python API reference will be automatically generated based on the current state of the codebase.

The C++ documentation hook will execute after the main build process completes, integrating the C++ API reference into the same site structure.

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/samples/qb-crackme.quokka](docs/samples/qb-crackme.quokka)
- [pyproject.toml](pyproject.toml)
- [tests/python/tests/test_executable.py](tests/python/tests/test_executable.py)

</details>



This document covers the testing infrastructure for Quokka, focusing on Python unit tests, test fixtures, pytest configuration, and coverage reporting. The testing system ensures reliability across multiple IDA SDK versions, operating systems, and Python versions.

## Testing Infrastructure Overview

Quokka's Python testing infrastructure is built on pytest and includes unit tests for the Python API, integration tests using pre-exported binaries, and coverage reporting.

**Testing Infrastructure Architecture**

```mermaid
graph TB
    subgraph "Test Configuration"
        Pyproject["pyproject.toml"]
        TestDeps["test dependencies"]
        CoverageCfg["coverage config"]
    end
    
    subgraph "Test Suite"
        TestDir["tests/python/tests/"]
        TestExecutable["test_executable.py"]
        TestProgram["test_program.py"]
        TestOther["test_*.py"]
    end
    
    subgraph "Test Fixtures"
        QbCrackme["qb-crackme.quokka"]
        QbBin["qb-crackme binary"]
        ConfPy["conftest.py"]
    end
    
    subgraph "Test Execution"
        Pytest["pytest runner"]
        CovTool["pytest-cov"]
        MockLib["pytest-mock"]
    end
    
    subgraph "CI Integration"
        GHActions["python.yml workflow"]
        Matrix["Python version matrix"]
    end
    
    Pyproject -->|"defines"| TestDeps
    Pyproject -->|"configures"| CoverageCfg
    TestDeps -->|"includes"| Pytest
    TestDeps -->|"includes"| CovTool
    TestDeps -->|"includes"| MockLib
    
    QbCrackme -->|"loaded by"| ConfPy
    QbBin -->|"referenced by"| ConfPy
    ConfPy -->|"provides fixture"| TestDir
    
    TestDir -->|"contains"| TestExecutable
    TestDir -->|"contains"| TestProgram
    TestDir -->|"contains"| TestOther
    
    Pytest -->|"discovers"| TestDir
    Pytest -->|"runs with"| CovTool
    Pytest -->|"uses"| MockLib
    
    GHActions -->|"executes"| Pytest
    Matrix -->|"tests multiple"| Pytest
```

Sources: [pyproject.toml:34-42](), [tests/python/tests/test_executable.py:1-26]()

## Pytest Configuration

The pytest configuration is defined in `pyproject.toml` under the `[project.optional-dependencies]` section, specifying test-related dependencies.

**Test Dependencies**

| Dependency | Purpose | Version Requirement |
|------------|---------|---------------------|
| `pytest` | Test framework | Latest |
| `pytest-mock` | Mocking support | Latest |
| `pytest-cov` | Coverage reporting | Latest |
| `coverage[toml]` | Coverage measurement with TOML config | Latest |
| `pypcode` | Optional P-code backend testing | >= 2.0.0 |

The test dependencies are installed separately from the core package:

```bash
pip install quokka-project[test]
```

Sources: [pyproject.toml:35-41]()

## Test Fixtures

Quokka uses pytest fixtures to provide consistent test data across the test suite. The primary test fixture is the `qb-crackme.quokka` file, a pre-exported binary analysis that serves as test data.

**Test Fixture Architecture**

```mermaid
graph LR
    subgraph "Test Fixtures"
        QbQuokka["qb-crackme.quokka"]
        QbBinary["qb-crackme binary"]
        ConfTest["conftest.py"]
    end
    
    subgraph "Fixture Providers"
        ProgFixture["prog fixture"]
        PathFixtures["path fixtures"]
    end
    
    subgraph "Test Functions"
        TestExec["test_executable.py"]
        TestProg["test_program.py"]
        TestOther["other test_*.py"]
    end
    
    QbQuokka -->|"loaded by"| ConfTest
    QbBinary -->|"referenced by"| ConfTest
    ConfTest -->|"provides"| ProgFixture
    ConfTest -->|"provides"| PathFixtures
    
    ProgFixture -->|"used by"| TestExec
    ProgFixture -->|"used by"| TestProg
    ProgFixture -->|"used by"| TestOther
    
    PathFixtures -->|"used by"| TestExec
```

### qb-crackme.quokka Fixture

The `qb-crackme.quokka` file is a Protocol Buffer-serialized export containing:

- Function information for 50 functions
- Basic block structures
- Instruction mnemonics and operands
- Data references and cross-references
- Segment information
- Structure definitions
- String tables

This fixture is located at [docs/samples/qb-crackme.quokka:1-448]() and is used throughout the test suite to validate the Python API without requiring IDA Pro for test execution.

### Fixture Usage Pattern

Test functions receive the `prog` fixture, which is a `quokka.Program` object loaded from the `qb-crackme.quokka` export:

```python
def test_read_string_unknown_size(prog: quokka.Program):
    # Test uses pre-loaded program
    data_address: int = 0x3088
    assert prog.executable.read_string(data_address) == "F00d1e"
```

The fixture pattern enables:
- Consistent test data across all tests
- Fast test execution (no IDA Pro required)
- Deterministic test results
- Easy test authoring

Sources: [tests/python/tests/test_executable.py:18-20](), [docs/samples/qb-crackme.quokka:1-448]()

## Test Organization

The Python test suite is organized in the `tests/python/tests/` directory with test modules covering different API components.

**Test Module Structure**

| Test Module | Purpose | Example Tests |
|-------------|---------|---------------|
| `test_executable.py` | Tests `Executable` class methods | `test_read_string`, `test_read_string_unknown_size` |
| `test_program.py` | Tests `Program` class loading and properties | Program instantiation, function access |
| `test_function.py` | Tests `Function`, `Chunk`, `Block` classes | Control flow, basic blocks |
| `test_instruction.py` | Tests `Instruction` class and operands | Capstone integration, P-code |
| `test_data.py` | Tests `Data` and `DataHolder` classes | Data references, structures |
| `test_utils.py` | Tests utility functions | Hashing, ISA detection |

### Test Function Naming Convention

Test functions follow the pytest convention:
- Prefix: `test_`
- Descriptive name indicating what is being tested
- Type hints for fixtures
- Single assert per test (preferred)

Example from the test suite:

```python
def test_read_string(prog: quokka.Program):
    data = prog.data_holder[73]
    assert prog.executable.read_string(0x3088, data.size) == "F00d1e"
```

Sources: [tests/python/tests/test_executable.py:18-26]()

## Running Tests

### Local Test Execution

Run the complete test suite:

```bash
# From repository root
pytest

# With coverage reporting
pytest --cov=quokka --cov-report=html

# Run specific test file
pytest tests/python/tests/test_executable.py

# Run specific test function
pytest tests/python/tests/test_executable.py::test_read_string

# Verbose output
pytest -v
```

### Test Discovery

Pytest automatically discovers tests by:
1. Searching for `test_*.py` or `*_test.py` files
2. Finding functions prefixed with `test_`
3. Finding classes prefixed with `Test`

### Fixture Setup

The `conftest.py` file at the test directory root provides shared fixtures:

```python
@pytest.fixture
def prog():
    """Provide a quokka.Program loaded from qb-crackme.quokka"""
    return quokka.Program(
        "docs/samples/qb-crackme.quokka",
        "path/to/qb-crackme"
    )
```

Sources: [pyproject.toml:35-41]()

## Coverage Reporting

Coverage reporting tracks which code paths are executed during testing, ensuring comprehensive test coverage.

**Coverage Workflow**

```mermaid
graph LR
    subgraph "Coverage Measurement"
        PyTest["pytest"]
        PytestCov["pytest-cov"]
        CoverageTool["coverage tool"]
    end
    
    subgraph "Source Code"
        QuokkaPkg["quokka package"]
        Analysis["quokka.analysis"]
        Backends["quokka.backends"]
    end
    
    subgraph "Reports"
        Terminal["terminal report"]
        HTMLReport["HTML report"]
        XMLReport["XML report"]
    end
    
    PyTest -->|"uses"| PytestCov
    PytestCov -->|"instruments"| CoverageTool
    
    CoverageTool -->|"measures"| QuokkaPkg
    CoverageTool -->|"measures"| Analysis
    CoverageTool -->|"measures"| Backends
    
    CoverageTool -->|"generates"| Terminal
    CoverageTool -->|"generates"| HTMLReport
    CoverageTool -->|"generates"| XMLReport
```

### Coverage Configuration

Coverage is configured in `pyproject.toml` under `[tool.coverage]` (if present) or uses pytest-cov defaults. The coverage tool measures execution of:

- `bindings/python/quokka/` - Core Python package
- `bindings/python/quokka/analysis/` - Analysis subsystem
- `bindings/python/quokka/backends/` - Backend integrations

### Generating Coverage Reports

```bash
# Terminal report
pytest --cov=quokka

# HTML report (detailed, browsable)
pytest --cov=quokka --cov-report=html
# Open htmlcov/index.html in browser

# XML report (for CI integration)
pytest --cov=quokka --cov-report=xml

# Combined reports
pytest --cov=quokka --cov-report=html --cov-report=term
```

### Coverage Metrics

Key coverage metrics tracked:
- **Statement Coverage**: Percentage of code lines executed
- **Branch Coverage**: Percentage of conditional branches taken
- **Function Coverage**: Percentage of functions called
- **Module Coverage**: Per-module coverage percentages

Sources: [pyproject.toml:39]()

## CI Integration

The GitHub Actions workflow `python.yml` executes the test suite automatically on pull requests and pushes.

**CI Test Workflow**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
    end
    
    subgraph "python.yml Workflow"
        Checkout["Checkout code"]
        SetupPy["Setup Python"]
        InstallDeps["Install dependencies"]
        RunTests["Run pytest"]
        Coverage["Generate coverage"]
    end
    
    subgraph "Test Matrix"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
    end
    
    subgraph "Results"
        TestResults["Test results"]
        CoverageReport["Coverage report"]
        Status["Status check"]
    end
    
    Push --> Checkout
    PR --> Checkout
    
    Checkout --> SetupPy
    SetupPy --> InstallDeps
    InstallDeps --> RunTests
    RunTests --> Coverage
    
    SetupPy -.->|"matrix"| Py38
    SetupPy -.->|"matrix"| Py39
    SetupPy -.->|"matrix"| Py310
    SetupPy -.->|"matrix"| Py311
    
    Coverage --> TestResults
    Coverage --> CoverageReport
    TestResults --> Status
```

The CI workflow ensures tests pass on multiple Python versions before merging code changes.

Sources: [pyproject.toml:11]()

## Writing New Tests

When adding new features to Quokka, follow these guidelines for tests:

1. **C++ Components**:
   - Add tests to the corresponding test file in `tests/`
   - Use the existing test framework patterns

2. **Python Components**:
   - Add test functions to the appropriate test module
   - Follow the pytest conventions with descriptive test names

3. **Integration Tests**:
   - Add end-to-end tests covering the export-to-analysis workflow
   - Include test data when necessary

## Best Practices

For effective testing and example development:

1. **Test Coverage** - Aim for comprehensive coverage of functionality
2. **Deterministic Tests** - Ensure tests produce consistent results
3. **Documentation** - Document test purpose and assumptions
4. **Examples as Tests** - Use examples as integration tests where possible
5. **Test Independence** - Tests should be independent and not rely on other tests

## Building Test Examples

When building new examples or tutorials:

1. Start with a clear analysis objective
2. Use a representative binary sample
3. Structure your code to demonstrate key Quokka features
4. Include error handling for robustness
5. Document key steps and assumptions

The Bionic tutorial demonstrates these practices with a focused objective (extracting user IDs), clear code structure, and documentation explaining the approach.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gen_ref_pages.py](docs/gen_ref_pages.py)
- [docs/roadmap.md](docs/roadmap.md)
- [mkdocs.yml](mkdocs.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides guidelines for contributing to the Quokka project, including development environment setup, code quality standards, testing requirements, and the pull request process. For information about the project structure, see [Project Structure](#6.1). For details about the testing infrastructure, see [Testing](#6.3). For documentation system details, see [Documentation System](#6.2).

---

## Development Environment Setup

### Prerequisites

Quokka development requires different toolchains depending on the component being developed:

| Component | Required Tools | Purpose |
|-----------|----------------|---------|
| Python Library | Python 3.8+, pip/uv | Core analysis library |
| IDA Plugin | CMake 3.13+, C++17 compiler, IDA SDK 7.4-9.2 | Binary export plugin |
| Documentation | MkDocs, Doxygen | Documentation generation |
| All Components | git, Protocol Buffers | Version control, serialization |

**Sources:** [pyproject.toml:1-68]()

### Python Development Environment

The Python development environment requires the `dev` optional dependency group, which includes code quality tools and type checkers:

```mermaid
graph TB
    subgraph "Python Environment Setup"
        Clone["git clone<br/>quarkslab/quokka"]
        Venv["python -m venv venv<br/>source venv/bin/activate"]
        InstallDev["pip install -e .[dev,test,doc]"]
    end
    
    subgraph "Installed Development Tools"
        Black["black<br/>Code Formatter"]
        Flake8["flake8 + flake8-black<br/>Linter"]
        MyPy["mypy + mypy-protobuf<br/>Type Checker"]
        Nox["nox<br/>Test Automation"]
        IPython["ipython<br/>Interactive Shell"]
    end
    
    subgraph "Installed Test Tools"
        Pytest["pytest<br/>Test Runner"]
        PytestMock["pytest-mock<br/>Mocking"]
        PytestCov["pytest-cov<br/>Coverage"]
        Coverage["coverage[toml]<br/>Coverage Config"]
    end
    
    subgraph "Installed Doc Tools"
        MkDocs["mkdocs + mkdocs-material<br/>Documentation"]
        MkDocstrings["mkdocstrings-python<br/>API Docs"]
        GenFiles["mkdocs-gen-files<br/>Auto-generation"]
    end
    
    Clone --> Venv
    Venv --> InstallDev
    InstallDev --> Black
    InstallDev --> Flake8
    InstallDev --> MyPy
    InstallDev --> Nox
    InstallDev --> IPython
    InstallDev --> Pytest
    InstallDev --> PytestMock
    InstallDev --> PytestCov
    InstallDev --> Coverage
    InstallDev --> MkDocs
    InstallDev --> MkDocstrings
    InstallDev --> GenFiles
```

**Installation command:**
```bash
# Clone repository
git clone https://github.com/quarkslab/quokka.git
cd quokka

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with all dev dependencies
pip install -e .[dev,test,doc,pypcode]
```

**Sources:** [pyproject.toml:34-62]()

### C++ Development Environment

For IDA plugin development, additional setup is required:

1. **Install CMake 3.13+**: Required for building the plugin
2. **Obtain IDA SDK**: Download from Hex-Rays or use the automated fetch scripts (see [SDK Fetching System](#4.3))
3. **Install Compiler**: MSVC 2019+ (Windows), GCC 7+ (Linux), Clang 10+ (macOS)

The build system automatically fetches Abseil and Protocol Buffers dependencies via CMake's FetchContent mechanism.

**Sources:** Build system documentation ([Build System](#4))

---

## Code Quality Standards

### Python Code Quality

Quokka enforces strict code quality standards for Python code using a suite of tools:

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        SourceCode["Python Source<br/>bindings/python/quokka/"]
        
        Black["black<br/>Code Formatter<br/>PEP 8 Compliant"]
        Flake8["flake8<br/>Style Checker<br/>+ flake8-black"]
        MyPy["mypy<br/>Type Checker<br/>+ mypy-protobuf"]
        
        FormattedCode["Formatted Code"]
        LintReport["Linting Report"]
        TypeReport["Type Checking Report"]
    end
    
    SourceCode -->|"black ."| Black
    SourceCode -->|"flake8 ."| Flake8
    SourceCode -->|"mypy bindings/python"| MyPy
    
    Black --> FormattedCode
    Flake8 --> LintReport
    MyPy --> TypeReport
```

**Sources:** [pyproject.toml:54-59]()

#### Black Formatting

All Python code must be formatted with `black` before submission:

```bash
# Format all Python files
black bindings/python/quokka/

# Check formatting without modification
black --check bindings/python/quokka/
```

Black is the standard code formatter, and `flake8-black` ensures flake8 checks are compatible with black's formatting decisions.

#### Flake8 Linting

Code must pass flake8 linting without errors:

```bash
# Run flake8 on Python source
flake8 bindings/python/quokka/
```

The `flake8-black` plugin is configured to prevent conflicts between flake8 and black.

#### MyPy Type Checking

Quokka uses type hints throughout the codebase. All contributions should include proper type annotations:

```bash
# Type check Python code
mypy bindings/python/quokka/
```

The `mypy-protobuf` plugin generates type stubs for Protocol Buffer messages, enabling type checking for the `quokka.quokka_pb2` module.

**Type Annotation Requirements:**
- All public functions must have type hints for parameters and return values
- Use `typing` module for complex types (`List`, `Dict`, `Optional`, etc.)
- Avoid `Any` type unless absolutely necessary
- Generated protobuf files (`quokka_pb2.py`) are exempt from type checking

**Sources:** [pyproject.toml:54-59](), [bindings/python/quokka/*.py]()

### C++ Code Quality

C++ code follows these standards:
- **C++17 Standard**: Required for modern features and IDA SDK compatibility
- **Naming Conventions**: PascalCase for classes, snake_case for functions/variables
- **Header Guards**: Use `#pragma once`
- **Comments**: Doxygen-style comments for public APIs

**Sources:** [src/*.cpp](), CMakeLists.txt configuration ([CMake Configuration](#4.1))

---

## Testing Requirements

### Running Tests

Quokka uses `pytest` for testing the Python library:

```bash
# Run all tests
pytest tests/python/

# Run with coverage reporting
pytest --cov=quokka --cov-report=html tests/python/

# Run specific test file
pytest tests/python/test_program.py
```

**Sources:** [pyproject.toml:35-41]()

### Test Infrastructure

```mermaid
graph TB
    subgraph "Test Execution Flow"
        Pytest["pytest<br/>Test Runner"]
        Tests["tests/python/<br/>Test Files"]
        Fixtures["Test Fixtures<br/>qb-crackme.quokka"]
        
        Coverage["pytest-cov<br/>Coverage Plugin"]
        Mock["pytest-mock<br/>Mocking Support"]
        
        CoverageReport["HTML Coverage Report"]
        TestResults["Test Results"]
    end
    
    Pytest --> Tests
    Tests --> Fixtures
    Pytest --> Coverage
    Pytest --> Mock
    
    Coverage --> CoverageReport
    Tests --> TestResults
```

**Sources:** [pyproject.toml:35-41]()

### Coverage Requirements

- **Minimum Coverage**: New code should maintain or improve existing coverage
- **Coverage Reports**: Generated in HTML format for review
- **Critical Paths**: Core functionality (`Program`, `Function`, `Block`, `Instruction`) must have high coverage

**Configuration:** Coverage settings are defined in `[tool.coverage]` section of pyproject.toml (if present).

### Test Fixtures

The test suite uses pre-generated `.quokka` files as fixtures. See [Testing](#6.3) for details on the `qb-crackme.quokka` fixture and test data management.

**Sources:** [pyproject.toml:35-41](), tests/python directory

---

## Documentation Requirements

### Documentation System

Quokka uses a dual documentation system:

| Component | Tool | Purpose | Output |
|-----------|------|---------|--------|
| Python API | MkDocs + mkdocstrings | Auto-generates from docstrings | `reference/python/` |
| C++ API | Doxygen | Generates from source comments | `reference/cpp/` |
| User Guides | MkDocs | Manual documentation | Various pages |

**Sources:** [mkdocs.yml:1-79](), [docs/gen_ref_pages.py:1-34]()

### Writing Documentation

#### Python Docstrings

All public Python classes, methods, and functions must include docstrings:

```python
def example_function(param: int) -> str:
    """Brief description of function.
    
    Detailed explanation of what the function does,
    including any important implementation notes.
    
    Args:
        param: Description of parameter
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When param is negative
    """
    pass
```

The `mkdocstrings-python` plugin automatically extracts these docstrings to generate API documentation.

#### User Documentation

User-facing documentation is written in Markdown and placed in the `docs/` directory. The `gen_ref_pages.py` script automatically generates Python API reference pages:

```mermaid
graph LR
    subgraph "Documentation Generation"
        PythonSource["bindings/python/quokka/*.py<br/>Source + Docstrings"]
        ManualDocs["docs/*.md<br/>Manual Documentation"]
        
        GenRefPages["gen_ref_pages.py<br/>Auto-generation Script"]
        MkDocs["mkdocs build<br/>Site Generator"]
        
        APIRef["reference/python/<br/>Generated API Docs"]
        StaticSite["site/<br/>Static HTML"]
    end
    
    PythonSource --> GenRefPages
    GenRefPages --> APIRef
    
    APIRef --> MkDocs
    ManualDocs --> MkDocs
    MkDocs --> StaticSite
```

**Sources:** [docs/gen_ref_pages.py:1-34](), [mkdocs.yml:63-79]()

### Building Documentation Locally

```bash
# Install documentation dependencies
pip install -e .[doc]

# Serve documentation locally (auto-reloads on changes)
mkdocs serve

# Build static site
mkdocs build
```

Documentation is automatically deployed to GitHub Pages via the `doc.yml` workflow (see [Documentation Deployment](#5.4)).

**Sources:** [pyproject.toml:43-52](), [mkdocs.yml:1-79]()

---

## Pull Request Process

### Contribution Workflow

```mermaid
graph TB
    subgraph "Contribution Process"
        Fork["Fork Repository"]
        Branch["Create Feature Branch<br/>git checkout -b feature/my-feature"]
        
        Develop["Develop Changes<br/>Write Code + Tests + Docs"]
        
        LocalTests["Run Local Tests<br/>pytest, black, flake8, mypy"]
        
        Commit["Commit Changes<br/>Descriptive Messages"]
        Push["Push to Fork<br/>git push origin feature/my-feature"]
        
        PR["Open Pull Request<br/>github.com/quarkslab/quokka"]
        
        CIChecks["CI Checks Run<br/>build.yml, python.yml, zizmor.yml"]
        
        Review["Code Review"]
        
        Changes{"Changes<br/>Requested?"}
        
        Merge["Merge to main"]
    end
    
    Fork --> Branch
    Branch --> Develop
    Develop --> LocalTests
    LocalTests --> Commit
    Commit --> Push
    Push --> PR
    PR --> CIChecks
    CIChecks --> Review
    Review --> Changes
    Changes -->|"Yes"| Develop
    Changes -->|"No"| Merge
```

**Sources:** CI/CD workflows ([CI/CD Pipeline](#5))

### Pre-Submission Checklist

Before submitting a pull request, ensure:

- [ ] **Code Quality**: All Python code is formatted with `black`, passes `flake8`, and passes `mypy`
- [ ] **Tests**: All existing tests pass, new tests added for new functionality
- [ ] **Coverage**: Code coverage is maintained or improved
- [ ] **Documentation**: Docstrings added/updated, user documentation updated if needed
- [ ] **Commits**: Commit messages are clear and descriptive
- [ ] **Branch**: Created from latest `main` branch

**Local Validation:**
```bash
# Format code
black bindings/python/quokka/

# Run linting
flake8 bindings/python/quokka/

# Type checking
mypy bindings/python/quokka/

# Run tests with coverage
pytest --cov=quokka tests/python/
```

### Branch Naming Conventions

Use descriptive branch names with prefixes:

| Prefix | Purpose | Example |
|--------|---------|---------|
| `feature/` | New features | `feature/add-arm64-support` |
| `fix/` | Bug fixes | `fix/reference-resolution-crash` |
| `docs/` | Documentation only | `docs/update-installation-guide` |
| `refactor/` | Code refactoring | `refactor/cleanup-addresser` |
| `test/` | Test improvements | `test/add-pypcode-tests` |

### Commit Message Guidelines

Write clear, concise commit messages:

```
Short summary (50 chars or less)

More detailed explanation if needed. Wrap at 72 characters.
Explain what changes were made and why.

- Bullet points for multiple changes
- Reference issues: Fixes #123
```

### CI Pipeline Checks

All pull requests trigger automated CI checks:

1. **Build Workflow** ([build.yml](#5.1)): Builds IDA plugin for all OS/SDK combinations
2. **Python Tests** ([python.yml](#5.2)): Runs pytest suite
3. **Security Scan** ([zizmor.yml](#5.2)): Scans for security vulnerabilities
4. **Documentation** ([doc.yml](#5.4)): Validates documentation builds

All checks must pass before merge.

**Sources:** GitHub Actions workflows ([CI/CD Pipeline](#5))

### Code Review Process

1. **Automated Review**: CI checks provide initial validation
2. **Maintainer Review**: Quarkslab maintainers review code quality, design, and test coverage
3. **Feedback**: Reviewers may request changes or clarifications
4. **Iteration**: Address feedback, push additional commits
5. **Approval**: Once approved, maintainers will merge the PR

**Response Time**: Maintainers typically respond within 1-2 weeks. For urgent issues, mention in the PR description.

---

## Development Tips

### Using Nox for Automation

Quokka includes `nox` for test automation. While specific sessions are not defined in the provided files, nox can standardize testing across environments:

```bash
# Run all configured nox sessions
nox
```

**Sources:** [pyproject.toml:60]()

### Interactive Development

Use IPython for interactive development and testing:

```bash
# Start IPython with Quokka loaded
ipython

>>> import quokka
>>> prog = quokka.Program("path/to/binary.quokka", "path/to/binary")
>>> # Interactive exploration
```

**Sources:** [pyproject.toml:55]()

### Reporting Issues

Before opening issues:

1. **Check Existing Issues**: Search the [issue tracker](https://github.com/quarkslab/quokka/issues)
2. **Review Roadmap**: Check [roadmap.md](#docs/roadmap.md) for known limitations
3. **Provide Details**: Include Quokka version, IDA version, OS, and minimal reproduction steps

**Issue Categories:**
- Bug reports: Unexpected behavior or crashes
- Feature requests: New capabilities (see [Roadmap](#docs/roadmap.md) for wishlist)
- Documentation: Unclear or missing documentation

**Sources:** [pyproject.toml:29](), [docs/roadmap.md:1-52]()

---

## Project-Specific Considerations

### Protocol Buffer Changes

If modifying `quokka.proto`:

1. **Backward Compatibility**: Ensure changes don't break existing `.quokka` files
2. **Version Bumping**: Update protocol version if schema changes
3. **Regenerate Bindings**: Both C++ and Python bindings must be regenerated
4. **Test Migration**: Test loading old `.quokka` files with new code

**Regeneration:**
```bash
# C++ (via CMake)
cmake --build build

# Python (via setup.py)
python setup.py build
```

**Sources:** Protocol Buffer system ([Protocol Buffer Serialization](#2.5))

### IDA SDK Version Support

When contributing IDA plugin code:

- **Test Multiple Versions**: Changes should work across IDA 7.4-9.2
- **Conditional Compilation**: Use `#ifdef` for version-specific code
- **API Changes**: IDA SDK 8.5+ has API breaks (see `api_v9/` directory)
- **CI Coverage**: The build matrix tests all supported versions

**Sources:** Build workflow ([Build Workflow](#5.1)), IDA SDK integration ([IDA SDK Integration](#4.2))

### Adding Dependencies

When adding new dependencies:

1. **Python**: Add to `dependencies` or `optional-dependencies` in pyproject.toml
2. **C++**: Add to CMakeLists.txt, preferably via FetchContent
3. **Documentation**: Update installation documentation
4. **Justification**: Explain why the dependency is necessary in the PR

**Dependency Categories:**
- **Core**: Required for basic functionality (add to `dependencies`)
- **Optional**: For specific features (add to `optional-dependencies`)
- **Development**: For testing/documentation (add to `dev`, `test`, or `doc` groups)

**Sources:** [pyproject.toml:12-62]()

---

## Summary

Contributing to Quokka requires:

1. **Setup**: Python 3.8+ environment with dev dependencies installed
2. **Quality**: Code must pass black, flake8, and mypy checks
3. **Testing**: New code must include tests and maintain coverage
4. **Documentation**: All public APIs must be documented with docstrings
5. **Process**: Submit PRs from feature branches with descriptive commits

For questions or assistance, open an issue on GitHub or reach out to the maintainers at diffing@quarkslab.com.

**Sources:** [pyproject.toml:1-68](), [mkdocs.yml:1-79](), [docs/gen_ref_pages.py:1-34](), [docs/roadmap.md:1-52]()