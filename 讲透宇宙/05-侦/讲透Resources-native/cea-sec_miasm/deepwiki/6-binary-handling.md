<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 6 Binary Handling · fetched 2026-11-16 -->

# Binary Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/core/bin_stream.py](miasm/core/bin_stream.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)

</details>



## Overview

The Binary Handling system in Miasm provides functionality for loading, parsing, and manipulating binary files such as PE (Portable Executable) and ELF (Executable and Linkable Format). This system is responsible for reading binary data, understanding different binary formats, resolving imports/exports, and managing memory for loaded binaries. 

For emulation and execution of loaded binaries, see [Emulation System](#4); for analysis of binary code, see [Binary Analysis](#3.5).

## Binary Stream System

The binary stream system is the foundation of Miasm's binary handling capabilities, providing abstractions for reading binary data from various sources. It offers a unified interface for accessing bytes regardless of whether they come from a file, memory, or other sources.

### Binary Stream Class Hierarchy

```mermaid
classDiagram
    class bin_stream {
        +endianness
        +getbytes(start, l)
        +getbits(start, n)
        +get_u8(addr)
        +get_u16(addr)
        +get_u32(addr)
        +get_u64(addr)
    }
    
    class bin_stream_str {
        +bin: bytes
        +offset: int
        +base_address: int
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class bin_stream_file {
        +bin: file
        +offset: int
        +base_address: int
        +readbs(l)
        +setoffset(val)
        +getlen()
    }
    
    class bin_stream_container {
        +bin: Container
        +offset: int
        +readbs(l)
        +_getbytes(start, l)
        +setoffset(val)
    }
    
    class bin_stream_pe {
        +endianness: PE_endianness
    }
    
    class bin_stream_elf {
        +endianness: ELF_endianness
    }
    
    class bin_stream_vm {
        +vm: VmMngr
        +offset: int
        +base_offset: int
        +readbs(l)
        +_getbytes(start, l)
        +setoffset(val)
    }
    
    bin_stream <|-- bin_stream_str
    bin_stream <|-- bin_stream_file
    bin_stream <|-- bin_stream_container
    bin_stream_container <|-- bin_stream_pe
    bin_stream_container <|-- bin_stream_elf
    bin_stream <|-- bin_stream_vm
```

The `bin_stream` class provides methods for reading bytes and bits from a binary source with different endianness. Key capabilities include:

- **Atomic Mode**: Optimizes repeated reads by caching data
- **Endianness Handling**: Supports both little and big endian formats
- **Multi-sized Reads**: Read 8, 16, 32, or 64-bit values efficiently

Specialized subclasses adapt the base functionality for different sources:
- `bin_stream_str`: Reads from strings/bytes in memory
- `bin_stream_file`: Reads from file objects
- `bin_stream_container`: Reads from container objects (PE/ELF)
- `bin_stream_vm`: Reads from the Jitter's virtual memory

Sources: [miasm/core/bin_stream.py:27-320]()

## Binary Format Support

Miasm provides support for loading and manipulating different binary formats, particularly PE and ELF. The focus below is on PE format since it has the most extensive support.

### PE Loading Process

```mermaid
flowchart TD
    A["File Data"] --> B["vm_load_pe()"]
    B --> C{"Are all sections\naligned?"}
    C -->|Yes| D["Load header\nand sections"]
    C -->|No| E["Create single\nlarge section"]
    D --> F["PE Object"]
    E --> F
    F --> G["preload_pe()"]
    G --> H["Fix Imports"]
    H --> I["Executable in Memory"]
```

The PE loader handles various aspects of the PE format:

- **Section Alignment**: Handles both aligned and non-aligned sections
- **Memory Mapping**: Maps sections with appropriate permissions (read/write/execute)
- **Import Directory**: Processes the PE import directory and resolves imports
- **Export Directory**: Processes the PE export directory and handles forwarded exports

Sources: [miasm/jitter/loader/pe.py:172-292]()

### Dependencies and Libraries

The PE loader can also load a binary's dependencies:

```mermaid
flowchart TD
    A["Original Binary"] --> B["get_pe_dependencies()"]
    B --> C["Dependencies List"]
    C --> D["vm_load_pe_and_dependencies()"]
    D --> E["Load Main PE"]
    D --> F["Load Dependencies"]
    F --> G["Handle Forwarded Exports"]
    E --> H["Resolve Imports"]
    G --> H
    H --> I["Ready for Execution"]
```

When loading a binary with dependencies, Miasm:
1. Extracts the list of dependencies from the import directory
2. Loads each dependent library recursively
3. Handles forwarded exports between libraries
4. Resolves all imports to their actual addresses

Sources: [miasm/jitter/loader/pe.py:24-59](), [miasm/jitter/loader/pe.py:585-684]()

## Import and Export Resolution

Import and export resolution is a critical part of binary loading, allowing the program to correctly call external functions.

### Import Resolution

```mermaid
flowchart TD
    A["PE Object"] --> B["get_import_address_pe()"]
    B --> C["Import Table Entries"]
    C --> D["preload_pe()"]
    D --> E["Map DLL to Functions"]
    E --> F["Patch Import Addresses"]
    F --> G["Binary Ready for Execution"]
```

The import resolution system:
1. Extracts import information from the PE file using `get_import_address_pe()`
2. Creates a mapping between DLL names, function names, and virtual addresses
3. Patches the import addresses in the binary's virtual memory

Sources: [miasm/jitter/loader/pe.py:62-90](), [miasm/jitter/loader/pe.py:93-108]()

### Export Resolution and Forwarding

```mermaid
flowchart TD
    A["PE Object"] --> B["get_export_name_addr_list()"]
    B --> C["Export Entries"]
    C --> D["Check Each Export"]
    D --> E{"Is Export\nForwarded?"}
    E -->|Yes| F["Resolve Forwarded Export"]
    E -->|No| G["Use Export Directly"]
    F --> H["Load Target DLL"]
    H --> I["Get Actual Address"]
    G --> J["Final Export Table"]
    I --> J
```

The export resolution system:
1. Extracts export information from the PE file using `get_export_name_addr_list()`
2. Identifies forwarded exports using `is_redirected_export()`
3. For forwarded exports, loads the target DLL and resolves to the actual function
4. Creates a final export table with all functions properly resolved

Sources: [miasm/jitter/loader/pe.py:111-136](), [miasm/jitter/loader/pe.py:139-169]()

## Memory Management for Binaries

When loading a binary, Miasm manages memory allocation and permissions based on the binary format.

### PE Memory Mapping

```mermaid
flowchart TD
    A["PE File Data"] --> B["vm_load_pe()"]
    B --> C{"Section Alignment Check"}
    C -->|Aligned| D["Load PE Header"]
    D --> E["Align Sections"]
    E --> F["Map Each Section"]
    F --> G["Set Permissions"]
    C -->|Not Aligned| H["Create Single Large Page"]
    H --> I["Copy Section Data"]
    G --> J["Loaded PE in Memory"]
    I --> J
```

For PE files, the memory mapping process involves:
1. Checking if sections are aligned
2. For aligned sections:
   - Loading the PE header at the ImageBase
   - Aligning section sizes if needed
   - Mapping each section with appropriate permissions
3. For non-aligned sections:
   - Creating a single large memory page
   - Copying section data to appropriate offsets
4. Setting memory permissions based on section flags (read/write/execute)

Sources: [miasm/jitter/loader/pe.py:172-292]()

## Sandbox Integration

Miasm provides a sandbox system that utilizes the binary handling components to create an environment for executing and analyzing binaries.

### Windows Binary Loading in Sandbox

```mermaid
sequenceDiagram
    participant App as Application
    participant SB as Sandbox_Win_x86_32
    participant PE as PE Loader
    participant Libs as Import Libraries
    participant VM as Virtual Memory
    
    App->>SB: Create(filename)
    SB->>PE: vm_load_pe(filename)
    PE->>VM: Allocate memory pages
    PE->>VM: Load PE header and sections
    PE-->>SB: Return PE object
    SB->>Libs: Create libraries manager
    SB->>PE: preload_pe(pe_obj, libs)
    PE->>Libs: Extract imports
    Libs->>VM: Patch import addresses
    SB->>App: Ready for execution
```

The Sandbox_Win_x86_32 class:
1. Loads the PE file into memory
2. Sets up necessary Windows structures (optional)
3. Loads required DLLs (optional)
4. Resolves imports and exports
5. Prepares the binary for execution

Sources: [miasm/analysis/sandbox.py:185-283]()

## Import Reconstruction

For analyzing obfuscated or packed binaries, Miasm provides import reconstruction capabilities that can recover import information from memory.

### Import Recovery

```mermaid
flowchart TD
    A["Memory Snapshot"] --> B["ImpRecStrategy"]
    B --> C["Search for Import Patterns"]
    C --> D["Identify Import Tables"]
    D --> E["Map to Known Libraries"]
    E --> F["Update Virtual Memory"]
    F --> G["Dump Recovered Binary"]
```

The `ImpRecStrategy` class:
1. Scans memory for patterns that match import tables
2. Identifies sequences of function pointers ending with NULL
3. Maps these to known library functions
4. Updates the libimp_pe object with recovered information
5. Can be used to dump a reconstructed binary via `vm2pe()`

Sources: [miasm/jitter/loader/pe.py:700-834](), [example/jitter/unpack_generic.py:1-53]()

## Practical Applications

The binary handling system supports several key use cases:

1. **Loading and executing binaries** - For emulation and dynamic analysis
2. **Static analysis of binary structure** - Examining the PE/ELF structure without execution
3. **Binary unpacking** - Extracting packed or obfuscated binaries
4. **Binary instrumentation** - Modifying binaries by altering imports, sections, etc.
5. **Memory dumping** - Creating PE/ELF files from memory snapshots

### Binary Unpacking Example

```mermaid
sequenceDiagram
    participant Script as Unpacker
    participant SB as Sandbox
    participant Jit as Jitter
    participant ImRec as ImpRecStrategy
    participant Dumper as vm2pe
    
    Script->>SB: Create sandbox
    SB->>Jit: Load and execute binary
    Note over Jit: Execution until exception
    Script->>ImRec: Create(jitter, libs)
    ImRec->>Jit: Scan memory for imports
    ImRec->>SB: Update libs with recovered imports
    Script->>Dumper: Dump memory to PE file
    Dumper->>Script: Unpacked binary file
```

The `unpack_generic.py` example demonstrates:
1. Loading a potentially packed binary
2. Executing until an error or breakpoint (usually after unpacking)
3. Recovering imports from memory
4. Dumping the unpacked binary to a new PE file

Sources: [example/jitter/unpack_generic.py:1-53]()

## Summary

Miasm's binary handling system provides a comprehensive framework for working with binary files:

- **Binary Streams** - For efficient reading of binary data
- **Binary Format Support** - For understanding PE and ELF structures
- **Import/Export Resolution** - For handling external function calls
- **Memory Management** - For properly mapping binaries in virtual memory
- **Integration with Analysis** - For using loaded binaries in analysis and emulation
- **Import Reconstruction** - For recovering obfuscated import tables

These components work together to provide a foundation for Miasm's analysis and emulation capabilities, allowing for both static and dynamic analysis of binary files.

---

