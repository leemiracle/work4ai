<!-- source: DeepWiki mcp.deepwiki.com · repo erocarrera/pefile · page 2 Core Library Components · fetched 2026-11-16 -->

# Core Library Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ordlookup/__init__.py](ordlookup/__init__.py)
- [ordlookup/wsock32.py](ordlookup/wsock32.py)
- [pefile.py](pefile.py)
- [peutils.py](peutils.py)

</details>



This document provides an overview of the main components that comprise the pefile library for parsing and analyzing Windows PE (Portable Executable) files. The core library consists of three primary components that work together to provide comprehensive PE file analysis capabilities.

For detailed documentation of individual components, see:
- [PE Parser Engine (pefile.py)](#2.1)
- [Analysis Utilities (peutils.py)](#2.2) 
- [Ordinal Lookup System](#2.3)

For API reference and usage examples, see [API Reference](#3).

## Component Overview

The pefile library is built around three core components:

| Component | File | Primary Purpose | Key Classes/Functions |
|-----------|------|----------------|----------------------|
| **PE Parser Engine** | `pefile.py` | Core PE file parsing and structure representation | `PE`, `Structure`, `SectionStructure` |
| **Analysis Utilities** | `peutils.py` | Packer detection, entropy analysis, and malware indicators | `SignatureDatabase`, `is_probably_packed()` |
| **Ordinal Lookup System** | `ordlookup/` | DLL function name resolution from ordinals | `ordLookup()`, ordinal mapping tables |

## Component Architecture

```mermaid
graph TB
    subgraph "Core Parser Engine"
        PE["PE Class<br/>(pefile.py)"]
        Structure["Structure Classes<br/>(pefile.py)"]
        SectionStructure["SectionStructure<br/>(pefile.py)"]
    end
    
    subgraph "Analysis Layer"
        SignatureDatabase["SignatureDatabase<br/>(peutils.py)"]
        PackerDetection["is_probably_packed()<br/>(peutils.py)"]
        SuspiciousAnalysis["is_suspicious()<br/>(peutils.py)"]
    end
    
    subgraph "Ordinal Resolution"
        ordLookup["ordLookup()<br/>(ordlookup/__init__.py)"]
        oleaut32["oleaut32.ord_names<br/>(ordlookup/oleaut32.py)"]
        ws2_32["ws2_32.ord_names<br/>(ordlookup/ws2_32.py)"]
        wsock32["wsock32.ord_names<br/>(ordlookup/wsock32.py)"]
    end
    
    PE --> Structure
    PE --> SectionStructure
    
    SignatureDatabase -.->|"analyzes"| PE
    PackerDetection -.->|"analyzes"| PE
    SuspiciousAnalysis -.->|"analyzes"| PE
    
    PE -.->|"resolves imports"| ordLookup
    ordLookup --> oleaut32
    ordLookup --> ws2_32
    ordLookup --> wsock32
    
    style PE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SignatureDatabase fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ordLookup fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [pefile.py:1-50](), [peutils.py:1-30](), [ordlookup/__init__.py:1-33]()

## Core Data Structures and Processing Flow

```mermaid
graph TD
    PEFile["PE File Input<br/>(Binary Data)"]
    
    subgraph "pefile.py Core Classes"
        PEClass["PE Class<br/>Main Parser"]
        StructureClass["Structure Class<br/>Binary Data Parser"]
        SectionClass["SectionStructure Class<br/>Section Handler"]
        
        subgraph "PE File Components"
            DOS_HEADER["IMAGE_DOS_HEADER"]
            NT_HEADERS["IMAGE_NT_HEADERS"]
            SECTIONS["Section Headers"]
            DIRECTORIES["Data Directories"]
        end
    end
    
    subgraph "peutils.py Analysis"
        SigDB["SignatureDatabase"]
        EntropyAnalysis["Entropy Calculation"]
        PackerCheck["Packer Detection"]
    end
    
    subgraph "ordlookup Resolution"
        OrdinalDB["ords Dictionary"]
        DLLMappings["DLL Name Mappings"]
    end
    
    PEFile --> PEClass
    PEClass --> StructureClass
    StructureClass --> DOS_HEADER
    StructureClass --> NT_HEADERS
    StructureClass --> SECTIONS
    StructureClass --> DIRECTORIES
    
    SECTIONS --> SectionClass
    
    PEClass --> SigDB
    SectionClass --> EntropyAnalysis
    EntropyAnalysis --> PackerCheck
    
    DIRECTORIES --> OrdinalDB
    OrdinalDB --> DLLMappings
    
    style PEClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SigDB fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OrdinalDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [pefile.py:943-1137](), [pefile.py:1139-1341](), [peutils.py:23-74](), [ordlookup/__init__.py:8-33]()

## Integration Points

The three core components integrate at several key points:

### PE Parser to Analysis Utilities
The `peutils` module operates directly on `PE` class instances:
- `SignatureDatabase.match(pe)` - analyzes PE objects for packer signatures
- `is_probably_packed(pe)` - uses `section.get_entropy()` from `SectionStructure` 
- `is_suspicious(pe)` - examines PE warnings and relocation data

### PE Parser to Ordinal Lookup
The PE parser integrates ordinal resolution during import processing:
- Import parsing calls `ordlookup.ordLookup()` for ordinal-only imports
- DLL names are matched against the `ords` dictionary in `ordlookup/__init__.py`
- Function ordinals are resolved to symbolic names when available

### Key Constants and Enums
All components share common PE format constants defined in `pefile.py`:

| Constant Group | Usage | Examples |
|---------------|-------|----------|
| `DIRECTORY_ENTRY` | Data directory types | `IMAGE_DIRECTORY_ENTRY_IMPORT` |
| `SECTION_CHARACTERISTICS` | Section flags | `IMAGE_SCN_MEM_EXECUTE` |
| `MACHINE_TYPE` | CPU architectures | `IMAGE_FILE_MACHINE_AMD64` |

**Sources:** [pefile.py:133-153](), [pefile.py:177-226](), [pefile.py:273-312](), [peutils.py:153-177](), [ordlookup/__init__.py:19-32]()

## Error Handling and Robustness

The library implements comprehensive error handling across components:

- **`PEFormatError`** - Custom exception for malformed PE files [pefile.py:819-827]()
- **Graceful degradation** - Analysis continues even with parsing warnings
- **Bounds checking** - Maximum limits prevent excessive memory usage:
  - `MAX_IMPORT_SYMBOLS = 0x2000` [pefile.py:95]()
  - `MAX_SECTIONS = 0x800` [pefile.py:103]()
  - `MAX_RESOURCE_ENTRIES = 0x8000` [pefile.py:106]()

**Sources:** [pefile.py:87-113](), [pefile.py:819-827](), [peutils.py:501-553]()

---

