<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 1 Overview · fetched 2026-11-16 -->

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

