<!-- source: DeepWiki mcp.deepwiki.com · repo erocarrera/pefile · page 3 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pefile.py](pefile.py)
- [peutils.py](peutils.py)

</details>



This document provides comprehensive API documentation for the pefile library, covering all public classes, methods, and functions available to developers. The API is organized into three main categories: the core PE parsing interface, utility functions for analysis, and data structures representing PE file components.

For information about the underlying PE file format details, see [Data Structures and File Format Details](#3.3). For usage examples and getting started guides, see [Installation and Getting Started](#1.1).

## Core Library Architecture

The pefile library is structured around several key components that work together to parse and analyze PE files:

### Main API Components Overview

```mermaid
graph TB
    subgraph "Core API Classes"
        PE_CLASS["PE"]
        STRUCTURE["Structure"]
        SECTION_STRUCT["SectionStructure"]
        BITFIELD_STRUCT["StructureWithBitfields"]
    end
    
    subgraph "Analysis Utilities"
        SIG_DB["SignatureDatabase"]
        ANALYSIS_FUNCS["is_probably_packed()<br/>is_suspicious()<br/>is_valid_function_name()"]
    end
    
    subgraph "Data Container Classes"
        IMPORT_DESC["ImportDescData"]
        EXPORT_DIR["ExportDirData"]
        RESOURCE_DIR["ResourceDirData"]
        DEBUG_DATA["DebugData"]
        RELOC_DATA["BaseRelocationData"]
    end
    
    subgraph "Error Handling"
        PE_FORMAT_ERROR["PEFormatError"]
    end
    
    PE_CLASS --> STRUCTURE
    PE_CLASS --> SECTION_STRUCT
    PE_CLASS --> IMPORT_DESC
    PE_CLASS --> EXPORT_DIR
    PE_CLASS --> RESOURCE_DIR
    PE_CLASS --> DEBUG_DATA
    PE_CLASS --> RELOC_DATA
    
    SECTION_STRUCT --> STRUCTURE
    BITFIELD_STRUCT --> STRUCTURE
    
    SIG_DB -.-> PE_CLASS
    ANALYSIS_FUNCS -.-> PE_CLASS
    
    PE_CLASS --> PE_FORMAT_ERROR
```

Sources: [pefile.py:2329-2396](), [pefile.py:1542-1665](), [peutils.py:23-39]()

### PE Class Method Categories

```mermaid
graph LR
    subgraph "PE Class Methods"
        PARSING["parse_import_directory()<br/>parse_export_directory()<br/>parse_resource_directory()<br/>parse_debug_directory()"]
        
        ANALYSIS["get_imphash()<br/>get_exphash()<br/>verify_checksum()<br/>get_entropy()"]
        
        OUTPUT["dump_info()<br/>dump_dict()<br/>print_info()"]
        
        DATA_ACCESS["get_data()<br/>get_string_at_rva()<br/>get_memory_mapped_image()"]
        
        MODIFICATION["set_bytes_at_offset()<br/>set_dword_at_offset()<br/>relocate_image()"]
    end
    
    PARSING --> DATA_ACCESS
    ANALYSIS --> DATA_ACCESS
    OUTPUT --> PARSING
    MODIFICATION --> DATA_ACCESS
```

Sources: [pefile.py:2329-2396](), [pefile.py:4089-4126](), [pefile.py:6234-6269]()

## PE Class Interface

The `PE` class is the primary interface for parsing and analyzing PE files. It provides access to all PE file structures and directory entries.

### Constructor and Initialization

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Path to PE file to load |
| `data` | bytes | Raw PE file data |
| `fast_load` | bool | Skip parsing directory entries for faster loading |

The constructor accepts either a file path via `name` parameter or raw binary data via `data` parameter.

```python
# File-based loading
pe = pefile.PE('example.exe')

# Data-based loading  
pe = pefile.PE(data=binary_data)

# Fast loading (headers only)
pe = pefile.PE('example.exe', fast_load=True)
```

Sources: [pefile.py:2329-2396]()

### Core Analysis Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `dump_info()` | str | Human-readable PE file information |
| `dump_dict()` | dict | Structured dictionary representation |
| `get_imphash()` | str | Import hash (MD5 of normalized imports) |
| `get_exphash()` | str | Export hash (MD5 of normalized exports) |
| `verify_checksum()` | bool | Validates PE file checksum |
| `is_exe()` | bool | True if file is executable |
| `is_dll()` | bool | True if file is DLL |
| `is_driver()` | bool | True if file is driver |

Sources: [pefile.py:6234-6269](), [pefile.py:6302-6321](), [pefile.py:6486-6502]()

### Data Access Methods

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `get_data(rva, length)` | int, int | bytes | Raw data at RVA |
| `get_string_at_rva(rva)` | int | str | ASCII string at RVA |
| `get_string_u_at_rva(rva)` | int | str | Unicode string at RVA |
| `get_memory_mapped_image()` | - | bytes | File as loaded in memory |
| `get_offset_from_rva(rva)` | int | int | Convert RVA to file offset |
| `get_rva_from_offset(offset)` | int | int | Convert file offset to RVA |

Sources: [pefile.py:4089-4126](), [pefile.py:4159-4194](), [pefile.py:4244-4279]()

## Data Container Classes

The library provides specialized data container classes to represent different PE file components:

### Import/Export Data Structures

```mermaid
graph TB
    subgraph "Import Structure Hierarchy"
        IMPORT_DESC["ImportDescData<br/>{dll, imports, struct}"]
        IMPORT_DATA["ImportData<br/>{ordinal, name, bound}"]
        IMPORT_DESC --> IMPORT_DATA
    end
    
    subgraph "Export Structure Hierarchy"  
        EXPORT_DIR["ExportDirData<br/>{struct, symbols}"]
        EXPORT_DATA["ExportData<br/>{ordinal, address, name, forwarder}"]
        EXPORT_DIR --> EXPORT_DATA
    end
    
    subgraph "Base Structures"
        DATA_CONTAINER["DataContainer<br/>{generic kwargs container}"]
        STRUCTURE["Structure<br/>{binary format parser}"]
    end
    
    IMPORT_DESC --> DATA_CONTAINER
    IMPORT_DATA --> DATA_CONTAINER
    EXPORT_DIR --> DATA_CONTAINER
    EXPORT_DATA --> DATA_CONTAINER
```

Sources: [pefile.py:1542-1611](), [pefile.py:1613-1665](), [pefile.py:1533-1540]()

### Resource and Debug Data

| Class | Key Attributes | Purpose |
|-------|---------------|---------|
| `ResourceDirData` | `struct`, `entries` | Resource directory tree nodes |
| `ResourceDirEntryData` | `name`, `id`, `directory`, `data` | Individual resource entries |
| `ResourceDataEntryData` | `struct`, `lang`, `sublang` | Leaf resource data |
| `DebugData` | `struct`, `entries` | Debug directory information |
| `BaseRelocationData` | `struct`, `entries` | Base relocation blocks |
| `RelocationData` | `type`, `rva` | Individual relocations |

Sources: [pefile.py:1667-1702](), [pefile.py:1705-1710](), [pefile.py:1749-1787]()

## Structure Classes

The library uses a hierarchy of structure classes to parse binary PE data:

### Structure Class Hierarchy

```mermaid
graph TB
    subgraph "Structure Base Classes"
        STRUCTURE["Structure<br/>{format, unpack, pack, dump}"]
        SECTION_STRUCTURE["SectionStructure<br/>{PE section handling}"]
        BITFIELD_STRUCTURE["StructureWithBitfields<br/>{bitfield support}"]
    end
    
    subgraph "Format Definitions"
        FORMATS["__IMAGE_DOS_HEADER_format__<br/>__IMAGE_FILE_HEADER_format__<br/>__IMAGE_OPTIONAL_HEADER_format__<br/>__IMAGE_SECTION_HEADER_format__"]
    end
    
    subgraph "Instance Attributes"
        OFFSETS["__field_offsets__<br/>__file_offset__<br/>__format_length__"]
        DATA["__unpacked_data_elms__<br/>__keys__<br/>name"]
    end
    
    STRUCTURE --> FORMATS
    SECTION_STRUCTURE --> STRUCTURE
    BITFIELD_STRUCTURE --> STRUCTURE
    
    STRUCTURE --> OFFSETS
    STRUCTURE --> DATA
```

Sources: [pefile.py:943-1137](), [pefile.py:1139-1341](), [pefile.py:1425-1531]()

### Structure Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `sizeof()` | Get structure size in bytes | int |
| `dump()` | Human-readable representation | list[str] |
| `dump_dict()` | Dictionary representation | dict |
| `get_field_absolute_offset(field)` | File offset of field | int |
| `get_field_relative_offset(field)` | Structure offset of field | int |
| `__pack__()` | Serialize to binary | bytes |

Sources: [pefile.py:1000-1136]()

## Analysis Utilities (peutils)

The `peutils` module provides additional analysis capabilities:

### SignatureDatabase Class

```mermaid
graph LR
    subgraph "SignatureDatabase Methods"
        LOAD["load(filename)<br/>__load(filename, data)"]
        MATCH["match(pe, ep_only)<br/>match_all(pe, ep_only)<br/>match_data(code_data)"]
        GENERATE["generate_ep_signature(pe, name)<br/>generate_section_signatures(pe, name)"]
    end
    
    subgraph "Signature Storage"
        TREES["signature_tree_eponly_true<br/>signature_tree_eponly_false<br/>signature_tree_section_start"]
        COUNTERS["signature_count_eponly_true<br/>signature_count_eponly_false<br/>max_depth"]
    end
    
    LOAD --> TREES
    MATCH --> TREES
    GENERATE --> TREES
    TREES --> COUNTERS
```

Sources: [peutils.py:23-39](), [peutils.py:153-193](), [peutils.py:385-494]()

### Analysis Functions

| Function | Parameters | Return Type | Description |
|----------|------------|-------------|-------------|
| `is_probably_packed(pe)` | PE | bool | Detects packed/compressed files |
| `is_suspicious(pe)` | PE | bool | Identifies suspicious characteristics |
| `is_valid_function_name(s)` | str/bytes | bool | Validates function name format |
| `is_valid_dos_filename(s)` | str/bytes | bool | Validates DOS filename format |

The `is_probably_packed()` function analyzes section entropy to determine if a file contains compressed data. Files with sections having entropy > 7.4 that comprise > 20% of the file are considered likely packed.

Sources: [peutils.py:555-589](), [peutils.py:501-553](), [pefile.py:2315-2327](), [pefile.py:2296-2302]()

## Error Handling

The library defines custom exceptions for error handling:

### PEFormatError

```python
class PEFormatError(Exception):
    """Generic PE format error exception."""
```

This exception is raised when encountering malformed PE data, invalid offsets, or other parsing errors. Common scenarios include:

- Truncated files or insufficient data
- Invalid magic signatures
- Corrupted directory entries
- Out-of-bounds memory access attempts

Sources: [pefile.py:819-827]()

## Constants and Enumerations

The library provides extensive constants for PE file format values:

| Constant Group | Purpose | Example Values |
|----------------|---------|----------------|
| `DIRECTORY_ENTRY` | Directory entry types | `IMAGE_DIRECTORY_ENTRY_IMPORT` |
| `IMAGE_CHARACTERISTICS` | File characteristics | `IMAGE_FILE_EXECUTABLE_IMAGE` |
| `SECTION_CHARACTERISTICS` | Section flags | `IMAGE_SCN_CNT_CODE` |
| `MACHINE_TYPE` | Target architectures | `IMAGE_FILE_MACHINE_AMD64` |
| `SUBSYSTEM_TYPE` | Subsystem types | `IMAGE_SUBSYSTEM_WINDOWS_GUI` |
| `RESOURCE_TYPE` | Resource types | `RT_VERSION`, `RT_ICON` |

These constants support both name-to-value and value-to-name lookups through dictionary interfaces.

Sources: [pefile.py:133-438](), [pefile.py:253-312](), [pefile.py:413-538]()

---

