<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 3 Python Library · fetched 2026-11-16 -->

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

