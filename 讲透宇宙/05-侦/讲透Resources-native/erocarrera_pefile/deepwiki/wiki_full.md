# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to the pefile library, a Python module for parsing and analyzing Windows Portable Executable (PE) files. This overview covers the library's core purpose, key features, and architectural components. For installation instructions and basic usage examples, see [Installation and Getting Started](#1.1). For detailed technical documentation of specific components, see [Core Library Components](#2) and [API Reference](#3).

Sources: [README.md:13-17](), [setup.py:57-81]()

## What is pefile

pefile is a multi-platform Python module designed to parse and work with Portable Executable (PE) files - the standard executable file format used by Windows operating systems. The library provides comprehensive access to PE file headers, section details, and embedded data, making it possible to explore nearly every feature of the PE file format.

The library exposes PE file structures as Python attributes, adhering to the naming conventions used in Windows header files. This design allows developers with basic understanding of PE file layout to programmatically inspect and analyze executable files, DLLs, and other PE-format binaries.

Key characteristics of pefile include:
- **Self-contained**: No external dependencies required
- **Cross-platform**: Works on OS X, Windows, and Linux  
- **Endianness independent**: Handles different byte orders automatically
- **Production stable**: Used in high-volume scanning pipelines processing hundreds of thousands of PE files daily

Sources: [README.md:13-18](), [README.md:52-54](), [setup.py:64-72]()

## Core Capabilities

### PE File Analysis Features

| Feature Category | Capabilities |
|------------------|-------------|
| **Header Inspection** | Access to DOS, NT, and Optional headers with all standard fields |
| **Section Analysis** | Detailed examination of code and data sections including characteristics and content |
| **Embedded Data Retrieval** | Extraction of resources, certificates, and other embedded content |
| **Import/Export Analysis** | Function import/export tables with ordinal resolution |
| **Security Analysis** | Warnings for suspicious and malformed values, packer detection |
| **File Modification** | Basic PE field modification capabilities (use with caution) |

### Analysis and Detection Tools

The library includes specialized utilities for:
- **Packer Detection**: Using PEiD signature database for identifying packed executables
- **Entropy Analysis**: Statistical analysis for detecting compressed or encrypted sections  
- **Signature Generation**: Creating PEiD-compatible signatures for new packers
- **Hash Generation**: Computing import hashes (imphash) and export hashes for file identification

Sources: [README.md:27-38](), [setup.py:64]()

## Library Architecture Overview

```mermaid
graph TB
    subgraph "pefile_library" ["pefile Library"]
        subgraph "core_modules" ["Core Modules"]
            pefile_py["pefile.py<br/>Main PE Parser"]
            peutils_py["peutils.py<br/>Analysis Utilities"]
        end
        
        subgraph "ordinal_system" ["Ordinal Resolution System"]
            ordlookup_pkg["ordlookup/<br/>DLL Function Tables"]
        end
        
        subgraph "key_classes" ["Key Classes & Functions"]
            PE_class["PE<br/>Main Parser Class"]
            SignatureDatabase["SignatureDatabase<br/>Packer Detection"]
            dump_info["dump_info()<br/>Human Readable Output"]
            get_imphash["get_imphash()<br/>Import Hash"]
        end
    end
    
    subgraph "pe_files" ["Input Files"]
        exe_files["Windows Executables<br/>.exe files"]
        dll_files["Dynamic Link Libraries<br/>.dll files"] 
        sys_files["System Files<br/>.sys drivers"]
    end
    
    subgraph "output_formats" ["Analysis Output"]
        structured_data["Structured Data<br/>Python Objects"]
        text_dumps["Text Dumps<br/>Human Readable"]
        hash_signatures["Hashes & Signatures<br/>File Identification"]
    end
    
    pe_files --> pefile_py
    pefile_py --> PE_class
    peutils_py --> SignatureDatabase
    ordlookup_pkg --> PE_class
    
    PE_class --> structured_data
    dump_info --> text_dumps
    get_imphash --> hash_signatures
    SignatureDatabase --> hash_signatures
```

Sources: [setup.py:76-78](), [README.md:27-38]()

## Core Component Relationships

```mermaid
graph LR
    subgraph "pe_parsing_engine" ["PE Parsing Engine"]
        PE["PE<br/>Main Class"]
        Structure["Structure<br/>Binary Parser Base"]
        SectionStructure["SectionStructure<br/>Section Parser"]
        DataContainer["DataContainer<br/>Data Holder"]
    end
    
    subgraph "analysis_tools" ["Analysis Tools"]
        SignatureDatabase_class["SignatureDatabase<br/>Packer Detection"]
        is_suspicious["is_suspicious()<br/>Malware Detection"]
        SuspiciousImportHint["SuspiciousImportHint<br/>Import Analysis"]
    end
    
    subgraph "ordinal_resolution" ["Ordinal Resolution"]
        ws2_32_py["ws2_32.py<br/>Winsock Functions"]
        oleaut32_py["oleaut32.py<br/>OLE Automation"]
        wsock32_py["wsock32.py<br/>Legacy Sockets"]
    end
    
    subgraph "output_methods" ["Output Methods"]
        dump_info_method["dump_info()<br/>Text Output"]
        dump_dict_method["dump_dict()<br/>Dictionary Output"]
        verify_checksum_method["verify_checksum()<br/>Integrity Check"]
    end
    
    PE --> Structure
    PE --> SectionStructure
    PE --> DataContainer
    PE --> dump_info_method
    PE --> dump_dict_method
    PE --> verify_checksum_method
    
    SignatureDatabase_class --> is_suspicious
    SignatureDatabase_class --> SuspiciousImportHint
    
    PE -.-> ws2_32_py
    PE -.-> oleaut32_py
    PE -.-> wsock32_py
```

Sources: [setup.py:76-78](), [README.md:37-38]()

## Usage Ecosystem

The pefile library serves as a foundational component in various security and analysis tools. Major projects and products using pefile include:

### Security and Analysis Platforms
- **VirusTotal**: Malware analysis and detection platform
- **Cuckoo Sandbox**: Automated malware analysis system  
- **MAEC**: Standardized malware encoding and communication language

### Development and Research Tools  
- **Immunity Debugger**: Reverse engineering and exploit development
- **MultiScanner**: Modular file analysis framework
- **Qiew**: Hex/file format viewer
- **pecheck**: Enhanced PE file information display tool

### Specialized Applications
- **bbfreeze**: Python application freezing tool
- **pyemu**: x86 emulation framework for malware analysis

The library's production stability is demonstrated through its deployment in high-volume scanning pipelines that process hundreds of thousands of new PE files daily across various security vendors and research institutions.

Sources: [README.md:50](), [README.md:60-70]()

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document covers the installation process for the pefile library and demonstrates basic usage patterns to get you started with PE file analysis. It provides step-by-step installation instructions, verification procedures, and fundamental examples of parsing PE files.

For comprehensive API documentation, see [PE Class Interface](#3.1). For advanced analysis techniques, see [Analysis Utilities](#2.2).

## Installation Methods

### Installing from PyPI

The pefile library is distributed via the Python Package Index (PyPI) and can be installed using pip. The library has no external dependencies and supports Python 3.6 and later versions.

```bash
pip3 install pefile
```

This installs the complete pefile package including all core modules and lookup tables.

**Installation Flow**

```mermaid
flowchart TD
    PyPI["PyPI Repository"]
    PIP["pip install pefile"]
    MODULES["Installed Modules"]
    
    PEFILE_PY["pefile.py<br/>Main PE parsing module"]
    PEUTILS_PY["peutils.py<br/>Analysis utilities module"] 
    ORDLOOKUP_PKG["ordlookup/<br/>DLL ordinal lookup package"]
    
    PyPI --> PIP
    PIP --> MODULES
    MODULES --> PEFILE_PY
    MODULES --> PEUTILS_PY
    MODULES --> ORDLOOKUP_PKG
```

Sources: [setup.py:21-23](), [setup.py:76-78](), [README.md:21-23]()

### Installing from Source

For development or to access the latest features, you can install directly from the GitHub repository:

```bash
git clone https://github.com/erocarrera/pefile.git
cd pefile
python setup.py install
```

The setup script automatically discovers and packages all necessary components without requiring external dependencies.

Sources: [setup.py:56-81](), [setup.py:79]()

## Package Components

The pefile installation includes three main components that work together to provide comprehensive PE file analysis capabilities.

**Package Architecture**

```mermaid
graph TB
    PEFILE_MODULE["pefile.py<br/>PE class and core parsing"]
    PEUTILS_MODULE["peutils.py<br/>SignatureDatabase and analysis tools"]
    ORDLOOKUP_PACKAGE["ordlookup/<br/>DLL function name resolution"]
    
    subgraph "Core Functionality"
        PE_CLASS["PE class"]
        STRUCTURE_PARSING["Structure parsing methods"]
        HEADER_ACCESS["Header access methods"]
    end
    
    subgraph "Analysis Tools"
        SIG_DATABASE["SignatureDatabase class"]
        ENTROPY_ANALYSIS["Entropy calculation methods"]
        SUSPICIOUS_DETECTION["Suspicious file detection"]
    end
    
    subgraph "Ordinal Resolution"
        WS2_32_PY["ws2_32.py"]
        OLEAUT32_PY["oleaut32.py"] 
        WSOCK32_PY["wsock32.py"]
    end
    
    PEFILE_MODULE --> PE_CLASS
    PEFILE_MODULE --> STRUCTURE_PARSING
    PEFILE_MODULE --> HEADER_ACCESS
    
    PEUTILS_MODULE --> SIG_DATABASE
    PEUTILS_MODULE --> ENTROPY_ANALYSIS
    PEUTILS_MODULE --> SUSPICIOUS_DETECTION
    
    ORDLOOKUP_PACKAGE --> WS2_32_PY
    ORDLOOKUP_PACKAGE --> OLEAUT32_PY
    ORDLOOKUP_PACKAGE --> WSOCK32_PY
    
    PE_CLASS -.-> SIG_DATABASE
    PE_CLASS -.-> ORDLOOKUP_PACKAGE
```

Sources: [setup.py:76-78]()

## Verification

To verify the installation was successful, test importing the main modules:

```python
import pefile
import peutils
from ordlookup import ws2_32

# Check version information
print(pefile.__version__)
print(pefile.__author__)
```

The library should import without errors and display version information when accessed.

Sources: [setup.py:58](), [setup.py:60]()

## Basic Usage Examples

### Loading a PE File

The fundamental operation is creating a `PE` object from a file:

```python
import pefile

# Load PE file for analysis
pe = pefile.PE('example.exe')

# Access basic information
print(f"Machine type: {pe.FILE_HEADER.Machine}")
print(f"Number of sections: {pe.FILE_HEADER.NumberOfSections}")
print(f"Entry point: 0x{pe.OPTIONAL_HEADER.AddressOfEntryPoint:x}")
```

**Basic PE File Processing Flow**

```mermaid
sequenceDiagram
    participant USER as "User Code"
    participant PE as "pefile.PE"
    participant PARSER as "Internal Parsers"
    participant STRUCTURES as "PE Structures"
    
    USER->>PE: PE('filename.exe')
    PE->>PARSER: __init__()
    PARSER->>STRUCTURES: parse_dos_header()
    PARSER->>STRUCTURES: parse_nt_headers() 
    PARSER->>STRUCTURES: parse_sections()
    STRUCTURES-->>PE: Parsed data structures
    PE-->>USER: PE object instance
    
    USER->>PE: pe.FILE_HEADER.Machine
    PE-->>USER: Machine type value
    
    USER->>PE: pe.OPTIONAL_HEADER.AddressOfEntryPoint
    PE-->>USER: Entry point address
```

Sources: [setup.py:76]()

### Analyzing File Characteristics

Use the built-in analysis methods to examine PE file properties:

```python
# Display comprehensive file information
print(pe.dump_info())

# Get import hash for malware analysis
imphash = pe.get_imphash()
print(f"Import hash: {imphash}")

# Verify file integrity
if pe.verify_checksum():
    print("Checksum verification passed")
else:
    print("Checksum verification failed")
```

### Using Analysis Utilities

The `peutils` module provides additional analysis capabilities:

```python
import peutils

# Create signature database for packer detection
signatures = peutils.SignatureDatabase('peid_signatures.txt')

# Detect packers
matches = signatures.match(pe, ep_only=True)
if matches:
    print(f"Detected packer: {matches[0]}")

# Calculate section entropy for packed file detection
for section in pe.sections:
    entropy = peutils.get_entropy(section.get_data())
    print(f"Section {section.Name.decode()}: entropy = {entropy:.2f}")
```

Sources: [setup.py:76]()

## Python Version Compatibility

The pefile library requires Python 3.6.0 or later and is designed to be platform-independent. It runs on Windows, macOS, and Linux without requiring any external dependencies.

**Compatibility Matrix**

| Python Version | Support Status |
|---------------|----------------|
| 3.6.x         | Minimum required |
| 3.7.x - 3.12.x | Fully supported |
| 2.x           | Not supported |

Sources: [setup.py:77](), [README.md:54]()

## Next Steps

After successful installation and basic usage verification:

1. Explore the comprehensive [PE Class Interface](#3.1) for detailed API documentation
2. Learn about advanced analysis techniques in [Analysis Utilities](#2.2)
3. Review [Data Structures and File Format Details](#3.3) for PE format specifics
4. Check the [Testing Framework](#4.1) if you plan to contribute to development

The library is self-contained and ready for immediate use in PE file analysis projects, malware research, and reverse engineering workflows.

Sources: [README.md:13-17](), [README.md:27-39]()

---

# Page: Core Library Components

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

# Page: PE Parser Engine (pefile.py)

# PE Parser Engine (pefile.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pefile.py](pefile.py)

</details>



This document covers the core PE (Portable Executable) parsing engine implemented in `pefile.py`, which provides comprehensive functionality for analyzing Windows executable files. This engine serves as the foundation for all PE file operations in the pefile library, including structure parsing, section analysis, and data directory processing.

For information about analysis utilities and helper functions built on top of this engine, see [Analysis Utilities (peutils.py)](#2.2). For details about DLL function name resolution, see [Ordinal Lookup System](#2.3).

## Core Architecture

The PE parser engine is built around a layered architecture that transforms raw binary data into structured Python objects representing PE file components.

### PE Parser Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        FILE["PE File Data"]
        MMAP["Memory Mapped File"]
        BYTES["Raw Bytes"]
    end
    
    subgraph "Core Parser Engine"
        PE_CLASS["PE Class"]
        PARSE_METHOD["__parse__()"]
        UNPACK["__unpack_data__()"]
    end
    
    subgraph "Structure Framework"
        STRUCTURE["Structure"]
        SECTION_STRUCT["SectionStructure"] 
        BITFIELD_STRUCT["StructureWithBitfields"]
        FORMAT_CACHE["set_format() @lru_cache"]
    end
    
    subgraph "Format Definitions"
        DOS_FORMAT["__IMAGE_DOS_HEADER_format__"]
        NT_FORMAT["__IMAGE_NT_HEADERS_format__"]
        SECTION_FORMAT["__IMAGE_SECTION_HEADER_format__"]
        IMPORT_FORMAT["__IMAGE_IMPORT_DESCRIPTOR_format__"]
    end
    
    subgraph "Data Containers"
        IMPORT_DATA["ImportDescData"]
        EXPORT_DATA["ExportDirData"]
        RESOURCE_DATA["ResourceDirData"]
        SECTION_DATA["SectionStructure instances"]
    end
    
    FILE --> PE_CLASS
    MMAP --> PE_CLASS
    BYTES --> PE_CLASS
    
    PE_CLASS --> PARSE_METHOD
    PARSE_METHOD --> UNPACK
    UNPACK --> STRUCTURE
    UNPACK --> SECTION_STRUCT
    UNPACK --> BITFIELD_STRUCT
    
    STRUCTURE --> FORMAT_CACHE
    FORMAT_CACHE --> DOS_FORMAT
    FORMAT_CACHE --> NT_FORMAT
    FORMAT_CACHE --> SECTION_FORMAT
    FORMAT_CACHE --> IMPORT_FORMAT
    
    STRUCTURE --> IMPORT_DATA
    STRUCTURE --> EXPORT_DATA
    STRUCTURE --> RESOURCE_DATA
    SECTION_STRUCT --> SECTION_DATA
```

Sources: [pefile.py:2329-2396](), [pefile.py:943-1137](), [pefile.py:889-941]()

### PE Class Initialization and Data Flow

```mermaid
graph TD
    INIT["PE.__init__()"]
    PARSE["PE.__parse__()"]
    DOS["parse DOS_HEADER"]
    NT["parse NT_HEADERS"]  
    OPT["parse OPTIONAL_HEADER"]
    SECTIONS["parse_sections()"]
    DATA_DIRS["parse_data_directories()"]
    
    subgraph "Header Parsing"
        DOS_HDR["DOS_HEADER"]
        NT_HDR["NT_HEADERS"]
        FILE_HDR["FILE_HEADER"] 
        OPT_HDR["OPTIONAL_HEADER"]
    end
    
    subgraph "Section Processing"
        SECT_LIST["sections[]"]
        SECT_STRUCT["SectionStructure"]
        SECT_FLAGS["section flags processing"]
    end
    
    subgraph "Directory Processing"
        IMPORT_DIR["DIRECTORY_ENTRY_IMPORT"]
        EXPORT_DIR["DIRECTORY_ENTRY_EXPORT"]
        RESOURCE_DIR["DIRECTORY_ENTRY_RESOURCE"]
        DEBUG_DIR["DIRECTORY_ENTRY_DEBUG"]
    end
    
    INIT --> PARSE
    PARSE --> DOS
    DOS --> DOS_HDR
    PARSE --> NT
    NT --> NT_HDR
    NT --> FILE_HDR
    PARSE --> OPT
    OPT --> OPT_HDR
    PARSE --> SECTIONS
    SECTIONS --> SECT_LIST
    SECTIONS --> SECT_STRUCT
    SECTIONS --> SECT_FLAGS
    PARSE --> DATA_DIRS
    DATA_DIRS --> IMPORT_DIR
    DATA_DIRS --> EXPORT_DIR
    DATA_DIRS --> RESOURCE_DIR
    DATA_DIRS --> DEBUG_DIR
```

Sources: [pefile.py:2893-2945](), [pefile.py:3013-3362](), [pefile.py:3547-3686](), [pefile.py:3688-3782]()

## Main PE Class Interface

The `PE` class serves as the primary interface for parsing and accessing PE file data. It handles file loading, memory management, and provides access to all parsed PE components.

### PE Class Core Methods

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `__init__()` | Initialize PE parser with file or data | [pefile.py:2893-2945]() |
| `__parse__()` | Main parsing orchestrator | [pefile.py:3013-3362]() |
| `parse_sections()` | Parse PE sections | [pefile.py:3547-3686]() |
| `parse_data_directories()` | Parse data directories | [pefile.py:3688-3782]() |
| `get_data()` | Extract data at RVA/offset | [pefile.py:6618-6700]() |
| `get_section_by_rva()` | Find section containing RVA | [pefile.py:6988-7018]() |
| `write()` | Write modified PE to file | [pefile.py:3495-3545]() |

### PE Class Attributes

The `PE` class exposes parsed PE components as attributes:

```python
pe.DOS_HEADER          # IMAGE_DOS_HEADER structure
pe.NT_HEADERS          # IMAGE_NT_HEADERS structure  
pe.FILE_HEADER         # IMAGE_FILE_HEADER structure
pe.OPTIONAL_HEADER     # IMAGE_OPTIONAL_HEADER structure
pe.sections            # List of SectionStructure objects
pe.DIRECTORY_ENTRY_IMPORT    # Import table data
pe.DIRECTORY_ENTRY_EXPORT    # Export table data
pe.DIRECTORY_ENTRY_RESOURCE  # Resource directory data
```

Sources: [pefile.py:2329-2396](), [pefile.py:2353-2380]()

## Structure Parsing Framework

The parser uses a sophisticated structure framework to handle the complex binary formats found in PE files. This framework supports unions, bitfields, and automatic caching for performance.

### Structure Class Hierarchy

```mermaid
graph TB
    STRUCTURE["Structure"]
    SECTION_STRUCTURE["SectionStructure"]
    BITFIELD_STRUCTURE["StructureWithBitfields"]
    
    subgraph "Core Methods"
        UNPACK["__unpack__()"]
        PACK["__pack__()"]
        DUMP["dump()"]
        SIZEOF["sizeof()"]
    end
    
    subgraph "Format Processing"
        SET_FORMAT["set_format()"]
        FORMAT_CACHE["@lru_cache(maxsize=2048)"]
        FORMAT_STR["__format_str__"]
        FIELD_OFFSETS["__field_offsets__"]
    end
    
    subgraph "Specialized Features"
        SECTION_METHODS["get_data(), contains_rva()"]
        BITFIELD_UNPACK["_unpack_bitfield_attributes()"]
        SECTION_FLAGS["section characteristics processing"]
    end
    
    STRUCTURE --> SECTION_STRUCTURE
    STRUCTURE --> BITFIELD_STRUCTURE
    
    STRUCTURE --> UNPACK
    STRUCTURE --> PACK
    STRUCTURE --> DUMP
    STRUCTURE --> SIZEOF
    
    STRUCTURE --> SET_FORMAT
    SET_FORMAT --> FORMAT_CACHE
    SET_FORMAT --> FORMAT_STR
    SET_FORMAT --> FIELD_OFFSETS
    
    SECTION_STRUCTURE --> SECTION_METHODS
    SECTION_STRUCTURE --> SECTION_FLAGS
    BITFIELD_STRUCTURE --> BITFIELD_UNPACK
```

Sources: [pefile.py:943-1137](), [pefile.py:1139-1341](), [pefile.py:1425-1531]()

### Format Definition System

PE structures are defined using format tuples that specify field types and names:

```python
__IMAGE_DOS_HEADER_format__ = (
    "IMAGE_DOS_HEADER",
    (
        "H,e_magic",
        "H,e_cblp", 
        "H,e_cp",
        # ... more fields
        "I,e_lfanew",
    ),
)
```

The `set_format()` function processes these definitions and creates optimized parsing instructions with LRU caching for performance.

Sources: [pefile.py:2402-2425](), [pefile.py:900-941]()

## Data Directory Parsing

PE files contain up to 16 data directories that point to various tables and structures. The parser handles each directory type with specialized parsing logic.

### Data Directory Processing Flow

```mermaid
graph LR
    PARSE_DATA_DIRS["parse_data_directories()"]
    
    subgraph "Directory Types"
        IMPORT["IMAGE_DIRECTORY_ENTRY_IMPORT"]
        EXPORT["IMAGE_DIRECTORY_ENTRY_EXPORT"] 
        RESOURCE["IMAGE_DIRECTORY_ENTRY_RESOURCE"]
        DEBUG["IMAGE_DIRECTORY_ENTRY_DEBUG"]
        BASERELOC["IMAGE_DIRECTORY_ENTRY_BASERELOC"]
        TLS["IMAGE_DIRECTORY_ENTRY_TLS"]
        LOAD_CONFIG["IMAGE_DIRECTORY_ENTRY_LOAD_CONFIG"]
        BOUND_IMPORT["IMAGE_DIRECTORY_ENTRY_BOUND_IMPORT"]
        DELAY_IMPORT["IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT"]
        EXCEPTION["IMAGE_DIRECTORY_ENTRY_EXCEPTION"]
    end
    
    subgraph "Parser Methods"
        PARSE_IMPORT["parse_import_directory()"]
        PARSE_EXPORT["parse_export_directory()"]
        PARSE_RESOURCE["parse_resources_directory()"]
        PARSE_DEBUG["parse_debug_directory()"]
        PARSE_RELOC["parse_relocations_directory()"]
    end
    
    PARSE_DATA_DIRS --> IMPORT
    PARSE_DATA_DIRS --> EXPORT
    PARSE_DATA_DIRS --> RESOURCE
    PARSE_DATA_DIRS --> DEBUG
    PARSE_DATA_DIRS --> BASERELOC
    PARSE_DATA_DIRS --> TLS
    PARSE_DATA_DIRS --> LOAD_CONFIG
    PARSE_DATA_DIRS --> BOUND_IMPORT
    PARSE_DATA_DIRS --> DELAY_IMPORT
    PARSE_DATA_DIRS --> EXCEPTION
    
    IMPORT --> PARSE_IMPORT
    EXPORT --> PARSE_EXPORT
    RESOURCE --> PARSE_RESOURCE
    DEBUG --> PARSE_DEBUG
    BASERELOC --> PARSE_RELOC
```

Sources: [pefile.py:3688-3782](), [pefile.py:7267-7589](), [pefile.py:7591-7843]()

### Import Directory Structure

```mermaid
graph TB
    IMPORT_DESC["ImportDescData"]
    IMPORT_STRUCT["IMAGE_IMPORT_DESCRIPTOR"]
    IMPORT_SYMBOLS["imports[]"]
    IMPORT_DATA["ImportData"]
    
    subgraph "Import Descriptor Fields"
        DLL_NAME["dll (name)"]
        ORIGINAL_THUNK["OriginalFirstThunk"]
        FIRST_THUNK["FirstThunk"]
        TIME_STAMP["TimeDateStamp"]
    end
    
    subgraph "Import Symbol Fields"
        ORDINAL["ordinal"]
        NAME["name"]
        BOUND["bound"]
        HINT["hint"]
    end
    
    IMPORT_DESC --> IMPORT_STRUCT
    IMPORT_DESC --> DLL_NAME
    IMPORT_DESC --> IMPORT_SYMBOLS
    IMPORT_SYMBOLS --> IMPORT_DATA
    
    IMPORT_STRUCT --> ORIGINAL_THUNK
    IMPORT_STRUCT --> FIRST_THUNK
    IMPORT_STRUCT --> TIME_STAMP
    
    IMPORT_DATA --> ORDINAL
    IMPORT_DATA --> NAME
    IMPORT_DATA --> BOUND
    IMPORT_DATA --> HINT
```

Sources: [pefile.py:1542-1549](), [pefile.py:1551-1611](), [pefile.py:7267-7589]()

## Section Handling

PE sections are handled by the specialized `SectionStructure` class, which extends the base `Structure` class with section-specific functionality for data access and address calculations.

### Section Structure Features

| Feature | Method/Attribute | Purpose |
|---------|------------------|---------|
| Data Access | `get_data()` | Extract section data with optional padding handling |
| Address Translation | `get_rva_from_offset()` | Convert file offset to RVA |
| Address Translation | `get_offset_from_rva()` | Convert RVA to file offset |
| Range Checking | `contains_rva()` | Check if RVA falls within section |
| Range Checking | `contains_offset()` | Check if file offset falls within section |
| Entropy Calculation | `get_entropy()` | Calculate section entropy for analysis |
| Hash Generation | `get_hash_md5()`, `get_hash_sha256()` | Generate section hashes |

### Section Address Adjustment

The parser handles various PE alignment requirements and edge cases:

```python
def get_PointerToRawData_adj(self):
    # Handle special case where SectionAlignment < page size
    if self.pe.OPTIONAL_HEADER.SectionAlignment < 0x1000:
        if self.PointerToRawData == self.VirtualAddress:
            return self.VirtualAddress
    return self.pe.adjust_PointerToRawData(self.PointerToRawData)
```

Sources: [pefile.py:1139-1341](), [pefile.py:1157-1179](), [pefile.py:1180-1222]()

## Error Handling and Validation

The parser includes comprehensive error handling and validation to gracefully handle malformed or corrupted PE files commonly found in malware samples.

### Error Handling Framework

```mermaid
graph TB
    PE_FORMAT_ERROR["PEFormatError"]
    WARNINGS["__warnings[]"]
    
    subgraph "Validation Points"
        DOS_MAGIC["DOS header magic check"]
        NT_SIG["NT headers signature check"] 
        SECTION_BOUNDS["Section boundary validation"]
        RVA_BOUNDS["RVA bounds checking"]
        SIZE_LIMITS["Size limit enforcement"]
    end
    
    subgraph "Safety Limits"
        MAX_SECTIONS["MAX_SECTIONS = 0x800"]
        MAX_IMPORTS["MAX_IMPORT_SYMBOLS = 0x2000"]
        MAX_RESOURCES["MAX_RESOURCE_ENTRIES = 0x8000"]
        MAX_STRING["MAX_STRING_LENGTH = 0x100000"]
    end
    
    DOS_MAGIC --> PE_FORMAT_ERROR
    NT_SIG --> PE_FORMAT_ERROR
    SECTION_BOUNDS --> WARNINGS
    RVA_BOUNDS --> WARNINGS
    SIZE_LIMITS --> WARNINGS
    
    MAX_SECTIONS --> SIZE_LIMITS
    MAX_IMPORTS --> SIZE_LIMITS  
    MAX_RESOURCES --> SIZE_LIMITS
    MAX_STRING --> SIZE_LIMITS
```

### Common Validation Checks

The parser performs numerous validation checks throughout the parsing process:

- **Magic number validation**: DOS and NT signature verification
- **Bounds checking**: RVAs and offsets within file boundaries  
- **Size limits**: Prevents excessive memory allocation from malformed files
- **Structural integrity**: Section overlap detection, directory consistency
- **Character set validation**: Function and DLL name character validation

Sources: [pefile.py:819-827](), [pefile.py:3079-3112](), [pefile.py:87-112](), [pefile.py:2315-2327]()

The PE parser engine provides a robust foundation for analyzing Windows executable files, with comprehensive error handling and support for the full range of PE file formats and extensions.

---

# Page: Analysis Utilities (peutils.py)

# Analysis Utilities (peutils.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [peutils.py](peutils.py)

</details>



The Analysis Utilities module provides advanced analysis capabilities for PE files beyond basic parsing. This module implements signature-based packer detection, entropy analysis for compressed data identification, and heuristic detection of suspicious file characteristics. The utilities work in conjunction with the core PE parsing engine to provide comprehensive malware analysis and file characterization capabilities.

For basic PE file parsing and structure access, see [PE Parser Engine (pefile.py)](#2.1). For comprehensive API documentation of these utilities, see [Utility Functions and Analysis Tools](#3.2).

## Overview

The `peutils` module extends the core pefile library with three primary analysis capabilities:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `SignatureDatabase` | PEiD signature-based packer detection | `match()`, `match_all()`, `load()` |
| `is_probably_packed()` | Entropy-based packed file detection | Analyzes section entropy |
| `is_suspicious()` | Heuristic malware detection | Checks relocations, warnings |

### Architecture Overview

```mermaid
graph TD
    PE_FILE["PE File Input"] --> PEFILE["pefile.PE"]
    PEFILE --> SIG_DB["SignatureDatabase"]
    PEFILE --> ENTROPY["is_probably_packed()"]
    PEFILE --> SUSPICIOUS["is_suspicious()"]
    
    SIG_DB --> PEID_SIGS["PEiD Signature Files"]
    SIG_DB --> EP_MATCH["Entry Point Matching"]
    SIG_DB --> SECTION_MATCH["Section Matching"]
    SIG_DB --> FULL_SCAN["Full File Scanning"]
    
    ENTROPY --> SECTION_ENTROPY["Section Entropy Analysis"]
    ENTROPY --> COMPRESSION_RATIO["Compression Ratio Check"]
    
    SUSPICIOUS --> RELOC_CHECK["Relocation Analysis"]
    SUSPICIOUS --> WARNING_CHECK["Parse Warning Analysis"]
    
    EP_MATCH --> PACKER_ID["Identified Packer"]
    SECTION_MATCH --> PACKER_ID
    FULL_SCAN --> PACKER_ID
    SECTION_ENTROPY --> PACKED_VERDICT["Packed File Detection"]
    COMPRESSION_RATIO --> PACKED_VERDICT
    RELOC_CHECK --> SUSPICIOUS_VERDICT["Suspicious File Detection"]
    WARNING_CHECK --> SUSPICIOUS_VERDICT
```

Sources: [peutils.py:1-589]()

## SignatureDatabase Class

The `SignatureDatabase` class implements PEiD signature-based packer detection using a tree-based matching algorithm. It supports loading signature databases from local files or URLs and can combine multiple signature databases.

### Core Architecture

```mermaid
graph TD
    subgraph "Signature Storage"
        TREE_EP_TRUE["signature_tree_eponly_true<br/>Entry Point Signatures"]
        TREE_EP_FALSE["signature_tree_eponly_false<br/>Full File Signatures"] 
        TREE_SECTION["signature_tree_section_start<br/>Section Start Signatures"]
    end
    
    subgraph "Signature Loading"
        SIG_FILE["Signature File/URL"]
        PARSE_REGEX["parse_sig RegEx"]
        SIG_PARSER["Signature Parser"]
    end
    
    subgraph "Matching Engine"
        MATCH_TREE["__match_signature_tree()"]
        WILDCARD["Wildcard Handling (??)"]
        DEPTH_TRACKING["Depth Tracking"]
    end
    
    SIG_FILE --> PARSE_REGEX
    PARSE_REGEX --> SIG_PARSER
    SIG_PARSER --> TREE_EP_TRUE
    SIG_PARSER --> TREE_EP_FALSE
    SIG_PARSER --> TREE_SECTION
    
    TREE_EP_TRUE --> MATCH_TREE
    TREE_EP_FALSE --> MATCH_TREE
    TREE_SECTION --> MATCH_TREE
    
    MATCH_TREE --> WILDCARD
    MATCH_TREE --> DEPTH_TRACKING
```

Sources: [peutils.py:23-494]()

### Signature Loading and Parsing

The class uses a regular expression to parse PEiD signature format files:

```mermaid
graph LR
    SIG_INPUT["[PackerName]<br/>signature = XX XX ?? XX<br/>ep_only = true<br/>section_start_only = false"]
    REGEX["parse_sig RegEx"]
    PARSED["Parsed Components:<br/>- packer_name<br/>- signature_bytes<br/>- ep_only flag<br/>- section_start_only flag"]
    TREE_BUILD["Tree Construction"]
    
    SIG_INPUT --> REGEX
    REGEX --> PARSED
    PARSED --> TREE_BUILD
```

The signature parsing regex at [peutils.py:45-48]() captures:
- Packer name from square brackets
- Signature bytes (with wildcard support)
- `ep_only` flag for entry point matching
- `section_start_only` flag for section boundary matching

Sources: [peutils.py:45-48](), [peutils.py:434-494]()

### Matching Algorithm

The signature matching uses a recursive tree traversal with support for wildcards:

| Matching Mode | Data Source | Starting Points | Use Case |
|---------------|-------------|-----------------|----------|
| `ep_only=True` | Memory-mapped image | Entry point RVA | Fast packer detection |
| `ep_only=False` | Raw file data | All file offsets | Comprehensive scanning |
| `section_start_only=True` | Raw file data | Section start offsets | Section-specific packers |

Sources: [peutils.py:194-383]()

## Entropy-Based Packer Detection

The `is_probably_packed()` function analyzes section entropy to detect compressed or packed data:

```mermaid
graph TD
    PE_SECTIONS["PE File Sections"]
    ENTROPY_CALC["section.get_entropy()"]
    THRESHOLD["Entropy > 7.4"]
    SIZE_CALC["Section Size Analysis"]
    RATIO_CHECK["Compressed Data > 20% of File"]
    VERDICT["Packed File Verdict"]
    
    PE_SECTIONS --> ENTROPY_CALC
    ENTROPY_CALC --> THRESHOLD
    THRESHOLD --> SIZE_CALC
    SIZE_CALC --> RATIO_CHECK
    RATIO_CHECK --> VERDICT
```

The algorithm:
1. Calculates entropy for each section using `section.get_entropy()`
2. Identifies sections with entropy > 7.4 as compressed
3. Sums compressed section sizes
4. Returns `True` if compressed data exceeds 20% of total file size

Sources: [peutils.py:555-588]()

## Suspicious File Detection

The `is_suspicious()` function implements heuristic detection of malicious characteristics:

### Relocation Analysis
```mermaid
graph TD
    BASERELOC["DIRECTORY_ENTRY_BASERELOC"]
    RELOC_ENTRIES["Base Relocation Entries"]
    EP_CHECK["Check if reloc.rva overlaps AddressOfEntryPoint"]
    SEQ_CHECK["Check for sequential relocations"]
    OVERLAP_FLAG["relocations_overlap_entry_point"]
    SEQ_COUNT["sequential_relocs counter"]
    
    BASERELOC --> RELOC_ENTRIES
    RELOC_ENTRIES --> EP_CHECK
    RELOC_ENTRIES --> SEQ_CHECK
    EP_CHECK --> OVERLAP_FLAG
    SEQ_CHECK --> SEQ_COUNT
```

The function checks for:
- Relocations overlapping the entry point ([peutils.py:519-520]())
- Sequential relocations indicating potential obfuscation ([peutils.py:522-527]())
- Parser warnings from the main pefile module ([peutils.py:542-543]())

Sources: [peutils.py:501-552]()

## Signature Generation

The `SignatureDatabase` class can generate signatures for analysis and database building:

### Generation Methods

| Method | Purpose | Target | Parameters |
|--------|---------|---------|------------|
| `generate_ep_signature()` | Entry point signature | AddressOfEntryPoint | `sig_length` (default: 512) |
| `generate_section_signatures()` | All section signatures | Each section start | `sig_length` (default: 512) |

### Signature Format

Generated signatures follow PEiD format:
```
[SignatureName]
signature = XX XX XX XX ...
ep_only = true/false
section_start_only = true/false
```

Sources: [peutils.py:75-151]()

## Implementation Details

### Tree Structure for Signatures

The signature trees use nested dictionaries where:
- Keys are byte values (0-255) or wildcard strings ("??")
- Values are either sub-dictionaries for deeper matching or `None` for signature endpoints
- Packer names are stored as keys with `None` values at signature endpoints

### Wildcard Support

The matching algorithm handles PEiD wildcard bytes ("??") by:
1. Detecting wildcard entries in the signature tree
2. Recursively matching remaining data against wildcard branches
3. Combining results from multiple matching paths

Sources: [peutils.py:357-368]()

### URL Support

The signature database loader supports both local files and URLs through `urllib.request.urlopen()`, enabling dynamic signature updates from remote sources.

Sources: [peutils.py:396-405]()

---

# Page: Ordinal Lookup System

# Ordinal Lookup System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ordlookup/__init__.py](ordlookup/__init__.py)
- [ordlookup/oleaut32.py](ordlookup/oleaut32.py)
- [ordlookup/ws2_32.py](ordlookup/ws2_32.py)
- [ordlookup/wsock32.py](ordlookup/wsock32.py)

</details>



The Ordinal Lookup System provides a database of ordinal-to-function-name mappings for Windows DLLs that are commonly imported by ordinal number rather than symbolic name. This system enables the pefile library to resolve meaningful function names during PE file analysis when encountering ordinal-based imports.

For information about the core PE parsing functionality, see [PE Parser Engine (pefile.py)](#2.1). For broader analysis utilities, see [Analysis Utilities (peutils.py)](#2.2).

## System Overview

The ordinal lookup system addresses a specific challenge in PE file analysis: many Windows executables import DLL functions using ordinal numbers instead of function names. This makes static analysis more difficult since ordinals are just numbers without semantic meaning. The system maintains curated mappings between ordinal numbers and their corresponding function names for commonly used system DLLs.

```mermaid
graph TD
    subgraph "PE Import Analysis"
        IMPORT_ENTRY["Import Entry"] 
        ORD_CHECK{"Import by Ordinal?"}
        NAME_IMPORT["Direct Name Import"]
        ORD_IMPORT["Ordinal Import"]
    end
    
    subgraph "Ordinal Lookup System"
        ORD_LOOKUP["ordLookup()"]
        ORDS_DICT["ords dictionary"]
        WS2_32_TABLE["ws2_32.ord_names"]
        OLEAUT32_TABLE["oleaut32.ord_names"] 
        WSOCK32_TABLE["wsock32.ord_names"]
        FORMAT_ORD["formatOrdString()"]
    end
    
    subgraph "Output Resolution"
        RESOLVED_NAME["Resolved Function Name"]
        GENERIC_ORD["Generic ord{N} String"]
        UNKNOWN["None (Unknown)"]
    end
    
    IMPORT_ENTRY --> ORD_CHECK
    ORD_CHECK -->|"No"| NAME_IMPORT
    ORD_CHECK -->|"Yes"| ORD_IMPORT
    ORD_IMPORT --> ORD_LOOKUP
    
    ORD_LOOKUP --> ORDS_DICT
    ORDS_DICT --> WS2_32_TABLE
    ORDS_DICT --> OLEAUT32_TABLE
    ORDS_DICT --> WSOCK32_TABLE
    
    ORD_LOOKUP -->|"Found"| RESOLVED_NAME
    ORD_LOOKUP -->|"make_name=True"| FORMAT_ORD
    FORMAT_ORD --> GENERIC_ORD
    ORD_LOOKUP -->|"make_name=False, Not Found"| UNKNOWN
    
    NAME_IMPORT --> RESOLVED_NAME
```

Sources: [ordlookup/__init__.py:1-33]()

## Core Components

The system consists of a main interface module and individual DLL mapping modules:

### Main Interface Module

The `ordlookup/__init__.py` file provides the primary interface through the `ordLookup` function and manages the central ordinal dictionary.

```mermaid
graph LR
    subgraph "ordlookup/__init__.py"
        ORDS_DICT["ords = {...}"]
        ORD_LOOKUP_FUNC["ordLookup(libname, ord_val, make_name)"]
        FORMAT_ORD_FUNC["formatOrdString(ord_val)"]
    end
    
    subgraph "DLL Tables"
        OLEAUT32_MODULE["oleaut32.ord_names"]
        WS2_32_MODULE["ws2_32.ord_names"]
        WSOCK32_MODULE["wsock32.ord_names"]
    end
    
    ORDS_DICT --> OLEAUT32_MODULE
    ORDS_DICT --> WS2_32_MODULE
    ORDS_DICT --> WSOCK32_MODULE
    
    ORD_LOOKUP_FUNC --> ORDS_DICT
    ORD_LOOKUP_FUNC --> FORMAT_ORD_FUNC
```

Sources: [ordlookup/__init__.py:8-12](), [ordlookup/__init__.py:15-32]()

### DLL-Specific Mapping Modules

Each supported DLL has its own module containing ordinal-to-name mappings:

| Module | DLL | Function Count | Primary Purpose |
|--------|-----|----------------|-----------------|
| `ws2_32.py` | ws2_32.dll | ~198 functions | Winsock 2.0 networking functions |
| `oleaut32.py` | oleaut32.dll | ~427 functions | OLE Automation and VARIANT operations |
| `wsock32.py` | wsock32.dll | ~77 functions | Legacy Winsock 1.1 networking functions |

Sources: [ordlookup/ws2_32.py:1-198](), [ordlookup/oleaut32.py:1-427](), [ordlookup/wsock32.py:1-77]()

## API Interface

### Primary Lookup Function

The `ordLookup` function serves as the main entry point for ordinal resolution:

```python
def ordLookup(libname, ord_val, make_name=False):
    """
    Lookup a name for the given ordinal if it's in our
    database.
    """
```

**Parameters:**
- `libname`: DLL name (bytes) - case-insensitive lookup
- `ord_val`: Ordinal number (integer) to resolve
- `make_name`: Boolean flag to generate generic ordinal string if not found

**Return Values:**
- Resolved function name (bytes) if found in database
- Generic `ord{N}` string (bytes) if `make_name=True` and not found
- `None` if `make_name=False` and not found

Sources: [ordlookup/__init__.py:19-32]()

### Utility Functions

The `formatOrdString` function generates standardized ordinal representations:

```python
def formatOrdString(ord_val):
    return "ord{}".format(ord_val).encode()
```

This creates byte strings in the format `b"ord123"` for unknown ordinals.

Sources: [ordlookup/__init__.py:15-16]()

## Ordinal Tables Structure

Each DLL module contains an `ord_names` dictionary mapping ordinal numbers to function names:

```mermaid
graph TD
    subgraph "ws2_32.py Structure"
        WS2_ORD_NAMES["ord_names = {...}"]
        WS2_EXAMPLES["1: b'accept'<br/>2: b'bind'<br/>23: b'socket'<br/>115: b'WSAStartup'"]
    end
    
    subgraph "oleaut32.py Structure"
        OLE_ORD_NAMES["ord_names = {...}"]
        OLE_EXAMPLES["2: b'SysAllocString'<br/>8: b'VariantInit'<br/>160: b'CreateTypeLib'<br/>401: b'OleLoadPictureEx'"]
    end
    
    subgraph "wsock32.py Structure"
        WSOCK_ORD_NAMES["ord_names = {...}"]
        WSOCK_EXAMPLES["1: b'accept'<br/>24: b'MigrateWinsockConfiguration'<br/>115: b'WSAStartup'<br/>1140: b'TransmitFile'"]
    end
    
    WS2_ORD_NAMES --> WS2_EXAMPLES
    OLE_ORD_NAMES --> OLE_EXAMPLES
    WSOCK_ORD_NAMES --> WSOCK_EXAMPLES
```

Sources: [ordlookup/ws2_32.py:1-2](), [ordlookup/oleaut32.py:1-2](), [ordlookup/wsock32.py:1-2]()

### Notable Ordinal Ranges

The supported DLLs use different ordinal numbering schemes:

**ws2_32.dll:**
- Standard socket functions: 1-23 (accept, bind, socket, etc.)
- WSA extended functions: 42-126 (WSAAccept, WSAConnect, etc.)
- Helper functions: 151-195 (inet_ntop, inet_pton, etc.)

**oleaut32.dll:**
- System string functions: 2-7 (SysAllocString, SysFreeString, etc.)
- Variant operations: 8-13, 141-177 (VariantInit, VarAdd, etc.)
- SafeArray functions: 15-45 (SafeArrayCreate, SafeArrayDestroy, etc.)
- OLE picture functions: 401-397 (OleLoadPictureEx, OleCreatePictureIndirect, etc.)

**wsock32.dll:**
- Legacy socket functions: 1-23 (accept through socket)
- Windows-specific extensions: 1000-1142 (TransmitFile, AcceptEx, etc.)

Sources: [ordlookup/ws2_32.py:1-198](), [ordlookup/oleaut32.py:1-427](), [ordlookup/wsock32.py:1-77]()

## Integration with PE Analysis

The ordinal lookup system integrates with the main PE analysis workflow during import table processing:

```mermaid
graph TD
    subgraph "PE Parser Integration"
        PARSE_IMPORTS["Parse Import Table"]
        CHECK_IMPORT_TYPE{"Import Type?"}
        PROCESS_NAME["Process Named Import"]
        PROCESS_ORD["Process Ordinal Import"]
    end
    
    subgraph "Ordinal Resolution Flow"
        EXTRACT_DLL["Extract DLL Name"]
        EXTRACT_ORD["Extract Ordinal Value"]
        CALL_LOOKUP["Call ordLookup()"]
        STORE_RESULT["Store Resolved Name"]
    end
    
    PARSE_IMPORTS --> CHECK_IMPORT_TYPE
    CHECK_IMPORT_TYPE -->|"By Name"| PROCESS_NAME
    CHECK_IMPORT_TYPE -->|"By Ordinal"| PROCESS_ORD
    
    PROCESS_ORD --> EXTRACT_DLL
    EXTRACT_DLL --> EXTRACT_ORD
    EXTRACT_ORD --> CALL_LOOKUP
    CALL_LOOKUP --> STORE_RESULT
    
    PROCESS_NAME --> STORE_RESULT
```

The system enables analysts to understand what functionality an executable imports even when the original symbolic information has been stripped or was never present in the import table.

Sources: [ordlookup/__init__.py:8-12](), [ordlookup/__init__.py:19-32]()

---

# Page: API Reference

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

# Page: PE Class Interface

# PE Class Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pefile.py](pefile.py)

</details>



This document provides comprehensive documentation of the main `PE` class interface in the pefile library. The `PE` class serves as the primary entry point for parsing and analyzing Windows Portable Executable files, providing access to headers, sections, data directories, and various PE structures.

For information about analysis utilities and helper functions, see [Utility Functions and Analysis Tools](#3.2). For details about the underlying data structures and file format specifications, see [Data Structures and File Format Details](#3.3).

## PE Class Overview

The `PE` class is the central component of the pefile library, designed to parse and provide programmatic access to all aspects of a PE file. It handles both 32-bit (PE32) and 64-bit (PE32+) executables, DLLs, and other PE format files.

### Class Architecture

```mermaid
graph TB
    subgraph "PE Class Core"
        PE["PE"]
        INIT["__init__()"]
        PARSE["__parse__()"]
        DATA["__data__"]
    end
    
    subgraph "Header Structures"
        DOS["DOS_HEADER"]
        NT["NT_HEADERS"]
        FILE["FILE_HEADER"]
        OPT["OPTIONAL_HEADER"]
    end
    
    subgraph "Data Processing"
        SECTIONS["sections[]"]
        DIRECTORIES["DATA_DIRECTORY[]"]
        STRUCTURES["__structures__[]"]
    end
    
    subgraph "Parsing Methods"
        PARSE_SECTIONS["parse_sections()"]
        PARSE_DATA_DIRS["parse_data_directories()"]
        PARSE_IMPORTS["parse_import_directory()"]
        PARSE_EXPORTS["parse_export_directory()"]
    end
    
    PE --> INIT
    INIT --> PARSE
    PARSE --> DOS
    PARSE --> NT
    PARSE --> FILE
    PARSE --> OPT
    PARSE --> PARSE_SECTIONS
    PARSE --> PARSE_DATA_DIRS
    PARSE_SECTIONS --> SECTIONS
    PARSE_DATA_DIRS --> DIRECTORIES
    PARSE_DATA_DIRS --> PARSE_IMPORTS
    PARSE_DATA_DIRS --> PARSE_EXPORTS
```

Sources: [pefile.py:2329-2396](), [pefile.py:2893-2944](), [pefile.py:3013-3362]()

## Initialization and Loading

### Constructor Parameters

The `PE` class constructor accepts several parameters to control how files are loaded and parsed:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | str | None | Path to PE file to load |
| `data` | bytes | None | Raw PE data to parse |
| `fast_load` | bool | None | Skip data directories if True |
| `max_symbol_exports` | int | 0x2000 | Limit exported symbols parsed |
| `max_repeated_symbol` | int | 120 | Limit repeated symbol processing |

### Loading Methods

```mermaid
graph LR
    subgraph "Input Sources"
        FILE["File Path"]
        BYTES["Raw Bytes"]
    end
    
    subgraph "Loading Process"
        MMAP["Memory Mapping"]
        PARSE["Parse Headers"]
        FAST["fast_load=True"]
        FULL["full_load()"]
    end
    
    subgraph "Validation"
        DOS_CHECK["DOS Header Check"]
        NT_CHECK["NT Headers Check"]
        PE_TYPE["PE Type Detection"]
    end
    
    FILE --> MMAP
    BYTES --> PARSE
    MMAP --> PARSE
    PARSE --> DOS_CHECK
    DOS_CHECK --> NT_CHECK
    NT_CHECK --> PE_TYPE
    PARSE --> FAST
    FAST --> FULL
```

Sources: [pefile.py:2893-2944](), [pefile.py:3020-3047](), [pefile.py:3470-3493]()

### Usage Examples

Basic initialization patterns:

```python
# Load from file
pe = pefile.PE('example.exe')

# Load from bytes
with open('example.exe', 'rb') as f:
    pe = pefile.PE(data=f.read())

# Fast loading (skip data directories)
pe = pefile.PE('example.exe', fast_load=True)
pe.full_load()  # Parse data directories later
```

## Core Properties and Attributes

### Primary Header Structures

The `PE` class exposes the following primary header structures as attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `DOS_HEADER` | Structure | IMAGE_DOS_HEADER fields |
| `NT_HEADERS` | Structure | IMAGE_NT_HEADERS container |
| `FILE_HEADER` | Structure | IMAGE_FILE_HEADER fields |
| `OPTIONAL_HEADER` | Structure | IMAGE_OPTIONAL_HEADER fields |

### File Metadata

| Attribute | Type | Description |
|-----------|------|-------------|
| `PE_TYPE` | int | OPTIONAL_HEADER_MAGIC_PE or OPTIONAL_HEADER_MAGIC_PE_PLUS |
| `sections` | list | List of SectionStructure objects |
| `header` | bytes | Raw header data up to first section |
| `__data__` | bytes/mmap | Complete file data |

### Structure Relationship Diagram

```mermaid
graph TB
    subgraph "PE File Layout"
        DOS_H["DOS_HEADER<br/>e_magic, e_lfanew"]
        NT_H["NT_HEADERS<br/>Signature"]
        FILE_H["FILE_HEADER<br/>Machine, NumberOfSections"]
        OPT_H["OPTIONAL_HEADER<br/>Magic, AddressOfEntryPoint"]
        DATA_DIRS["DATA_DIRECTORY[]<br/>VirtualAddress, Size"]
        SECTIONS["Section Headers"]
    end
    
    subgraph "PE Object Attributes"
        PE_DOS["pe.DOS_HEADER"]
        PE_NT["pe.NT_HEADERS"]
        PE_FILE["pe.FILE_HEADER"]
        PE_OPT["pe.OPTIONAL_HEADER"]
        PE_DIRS["pe.OPTIONAL_HEADER.DATA_DIRECTORY"]
        PE_SECTS["pe.sections"]
    end
    
    DOS_H --> PE_DOS
    NT_H --> PE_NT
    FILE_H --> PE_FILE
    OPT_H --> PE_OPT
    DATA_DIRS --> PE_DIRS
    SECTIONS --> PE_SECTS
    
    PE_NT --> PE_FILE
    PE_NT --> PE_OPT
```

Sources: [pefile.py:3075-3118](), [pefile.py:3245-3297](), [pefile.py:2402-2516]()

## Data Directory Processing

### Available Data Directories

The `PE` class can parse and expose the following data directories as attributes when present:

| Directory | Attribute | Description |
|-----------|-----------|-------------|
| Export | `DIRECTORY_ENTRY_EXPORT` | Exported functions and symbols |
| Import | `DIRECTORY_ENTRY_IMPORT` | Imported DLLs and functions |
| Resource | `DIRECTORY_ENTRY_RESOURCE` | Embedded resources |
| Exception | `DIRECTORY_ENTRY_EXCEPTION` | Exception handling data |
| Security | `DIRECTORY_ENTRY_SECURITY` | Digital certificates |
| Base Relocation | `DIRECTORY_ENTRY_BASERELOC` | Relocation information |
| Debug | `DIRECTORY_ENTRY_DEBUG` | Debug information |
| TLS | `DIRECTORY_ENTRY_TLS` | Thread Local Storage |
| Load Config | `DIRECTORY_ENTRY_LOAD_CONFIG` | Load configuration |
| Bound Import | `DIRECTORY_ENTRY_BOUND_IMPORT` | Bound import data |
| Delay Import | `DIRECTORY_ENTRY_DELAY_IMPORT` | Delay-loaded imports |

### Data Directory Processing Flow

```mermaid
graph TB
    subgraph "Directory Processing"
        PARSE_DIRS["parse_data_directories()"]
        DIR_ARRAY["DATA_DIRECTORY array"]
        
        subgraph "Parsing Methods"
            PARSE_IMP["parse_import_directory()"]
            PARSE_EXP["parse_export_directory()"]
            PARSE_RES["parse_resources_directory()"]
            PARSE_REL["parse_relocations_directory()"]
            PARSE_DBG["parse_debug_directory()"]
            PARSE_TLS["parse_directory_tls()"]
        end
        
        subgraph "Data Containers"
            IMP_DATA["ImportDescData"]
            EXP_DATA["ExportDirData"]
            RES_DATA["ResourceDirData"]
            REL_DATA["BaseRelocationData"]
            DBG_DATA["DebugData"]
            TLS_DATA["TlsData"]
        end
    end
    
    PARSE_DIRS --> DIR_ARRAY
    DIR_ARRAY --> PARSE_IMP
    DIR_ARRAY --> PARSE_EXP
    DIR_ARRAY --> PARSE_RES
    DIR_ARRAY --> PARSE_REL
    DIR_ARRAY --> PARSE_DBG
    DIR_ARRAY --> PARSE_TLS
    
    PARSE_IMP --> IMP_DATA
    PARSE_EXP --> EXP_DATA
    PARSE_RES --> RES_DATA
    PARSE_REL --> REL_DATA
    PARSE_DBG --> DBG_DATA
    PARSE_TLS --> TLS_DATA
```

Sources: [pefile.py:3688-3782](), [pefile.py:133-151](), [pefile.py:1542-1832]()

### Selective Directory Parsing

The `parse_data_directories()` method supports selective parsing:

```python
# Parse only import and export directories
pe.parse_data_directories(directories=[0, 1])  # Export, Import

# Parse with special options
pe.parse_data_directories(forwarded_exports_only=True)
pe.parse_data_directories(import_dllnames_only=True)
```

## Section Management

### Section Structure Access

Each section is represented by a `SectionStructure` object with the following key attributes:

| Attribute | Description |
|-----------|-------------|
| `Name` | Section name (8 bytes) |
| `Misc_VirtualSize` | Size in memory |
| `VirtualAddress` | RVA where section is loaded |
| `SizeOfRawData` | Size in file |
| `PointerToRawData` | File offset to section data |
| `Characteristics` | Section flags |

### Section Processing Methods

```mermaid
graph LR
    subgraph "Section Operations"
        PARSE_SECTS["parse_sections()"]
        GET_SECT_RVA["get_section_by_rva()"]
        GET_SECT_OFF["get_section_by_offset()"]
        CONTAINS_RVA["section.contains_rva()"]
        GET_DATA["section.get_data()"]
    end
    
    subgraph "Address Translation"
        RVA_TO_OFF["get_offset_from_rva()"]
        OFF_TO_RVA["get_rva_from_offset()"]
        ADJUST_PTR["adjust_PointerToRawData()"]
        ADJUST_SEC["adjust_SectionAlignment()"]
    end
    
    PARSE_SECTS --> GET_SECT_RVA
    GET_SECT_RVA --> CONTAINS_RVA
    CONTAINS_RVA --> GET_DATA
    GET_SECT_RVA --> RVA_TO_OFF
    GET_SECT_OFF --> OFF_TO_RVA
```

Sources: [pefile.py:3547-3686](), [pefile.py:1139-1342](), [pefile.py:6066-6090]()

## Memory and Data Access Methods

### Core Data Retrieval Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_data(rva, length)` | Get raw bytes at RVA | bytes |
| `get_string_at_rva(rva)` | Get null-terminated string | str |
| `get_string_u_at_rva(rva)` | Get Unicode string | str |
| `get_dword_at_rva(rva)` | Get 32-bit integer | int |
| `get_word_at_rva(rva)` | Get 16-bit integer | int |

### Address Translation Methods

```mermaid
graph TB
    subgraph "Address Spaces"
        FILE_OFF["File Offset"]
        RVA["Relative Virtual Address"]
        VA["Virtual Address"]
    end
    
    subgraph "Translation Methods"
        OFF_TO_RVA["get_rva_from_offset()"]
        RVA_TO_OFF["get_offset_from_rva()"]
        RVA_TO_VA["RVA + ImageBase"]
        VA_TO_RVA["VA - ImageBase"]
    end
    
    FILE_OFF --> OFF_TO_RVA
    OFF_TO_RVA --> RVA
    RVA --> RVA_TO_OFF
    RVA_TO_OFF --> FILE_OFF
    RVA --> RVA_TO_VA
    RVA_TO_VA --> VA
    VA --> VA_TO_RVA
    VA_TO_RVA --> RVA
```

Sources: [pefile.py:6066-6137](), [pefile.py:6139-6200](), [pefile.py:6266-6340]()

## Analysis and Utility Methods

### File Analysis Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `get_imphash()` | Calculate import hash | str |
| `get_exphash()` | Calculate export hash | str |
| `verify_checksum()` | Verify PE checksum | bool |
| `generate_checksum()` | Calculate PE checksum | int |
| `is_dll()` | Check if file is DLL | bool |
| `is_exe()` | Check if file is executable | bool |
| `is_driver()` | Check if file is driver | bool |

### Information Extraction Methods

```mermaid
graph LR
    subgraph "Output Methods"
        DUMP_INFO["dump_info()"]
        DUMP_DICT["dump_dict()"]
        GET_WARNINGS["get_warnings()"]
        SHOW_WARNINGS["show_warnings()"]
    end
    
    subgraph "Hash Methods"
        IMP_HASH["get_imphash()"]
        EXP_HASH["get_exphash()"]
        RICH_HASH["get_rich_header_hash()"]
    end
    
    subgraph "Validation"
        VERIFY_CHECKSUM["verify_checksum()"]
        GEN_CHECKSUM["generate_checksum()"]
    end
    
    DUMP_INFO --> "Human Readable Text"
    DUMP_DICT --> "Structured Data"
    GET_WARNINGS --> "Warning List"
    IMP_HASH --> "MD5 Hash"
    EXP_HASH --> "MD5 Hash"
```

Sources: [pefile.py:6779-6822](), [pefile.py:6824-6896](), [pefile.py:7253-7292]()

## File Modification and Output

### Structure Modification

The `PE` class supports modifying parsed structures and writing changes back to file:

```python
# Modify section characteristics
pe.sections[0].Characteristics = 0x60000020

# Modify optional header
pe.OPTIONAL_HEADER.AddressOfEntryPoint = 0x1000

# Write changes to new file
pe.write('modified.exe')

# Get modified data as bytes
modified_data = pe.write()
```

### Resource Handling

The `PE` class provides comprehensive resource parsing with support for:

- String resources with `RT_STRING` type
- Version information with `RT_VERSION` type  
- Icon and bitmap resources
- Manifest resources
- Custom resource types

Sources: [pefile.py:3495-3546](), [pefile.py:4609-4912](), [pefile.py:4969-5067]()

## Error Handling and Validation

### Warning System

The `PE` class maintains a list of non-critical warnings encountered during parsing:

```python
# Check for warnings after parsing
warnings = pe.get_warnings()
for warning in warnings:
    print(f"Warning: {warning}")

# Display all warnings
pe.show_warnings()
```

### Exception Types

The primary exception type is `PEFormatError`, raised for critical parsing failures:

```python
try:
    pe = pefile.PE('malformed.exe')
except pefile.PEFormatError as e:
    print(f"Invalid PE file: {e}")
```

Sources: [pefile.py:3449-3468](), [pefile.py:819-827](), [pefile.py:2976-2989]()

## Context Manager Support

The `PE` class supports context manager protocol for automatic resource cleanup:

```python
with pefile.PE('example.exe') as pe:
    # Process PE file
    print(pe.OPTIONAL_HEADER.AddressOfEntryPoint)
# File automatically closed
```

Sources: [pefile.py:2946-2950](), [pefile.py:2952-2967]()

---

# Page: Utility Functions and Analysis Tools

# Utility Functions and Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ordlookup/__init__.py](ordlookup/__init__.py)
- [ordlookup/wsock32.py](ordlookup/wsock32.py)
- [peutils.py](peutils.py)

</details>



This page documents the helper functions, analysis utilities, and supporting tools provided by the pefile library for advanced PE file analysis. These utilities extend the core parsing functionality with specialized analysis capabilities including packer detection, suspicious behavior identification, and DLL function name resolution.

For core PE parsing functionality, see [PE Class Interface](#3.1). For detailed information about PE file structures and data containers, see [Data Structures and File Format Details](#3.3).

## Overview of Utility Components

The pefile library provides several categories of utility functions organized across multiple modules:

```mermaid
graph TB
    subgraph "peutils.py"
        SigDB["SignatureDatabase"]
        IsSuspicious["is_suspicious()"]
        IsPacked["is_probably_packed()"]
        IsValid["is_valid()"]
    end
    
    subgraph "ordlookup/"
        OrdLookup["ordLookup()"]
        FormatOrd["formatOrdString()"]
        OrdMappings["DLL Ordinal Mappings"]
    end
    
    subgraph "Core PE Analysis"
        PEClass["PE Class"]
        Sections["PE Sections"]
        Headers["PE Headers"]
    end
    
    SigDB -->|"analyzes"| PEClass
    IsSuspicious -->|"examines"| PEClass
    IsPacked -->|"analyzes"| Sections
    OrdLookup -->|"resolves imports"| PEClass
    
    SigDB -->|"uses"| Headers
    SigDB -->|"scans"| Sections
```

Sources: [peutils.py:1-589](), [ordlookup/__init__.py:1-33]()

## Signature-based Packer Detection

The `SignatureDatabase` class provides comprehensive packer and crypter detection using PEiD signature databases. This system enables identification of known packers, protectors, and compilers by matching binary signatures against PE file content.

### SignatureDatabase Class

The `SignatureDatabase` class loads and manages signature databases for identifying packers and tools used to create or modify PE files:

```mermaid
graph TB
    subgraph "Signature Loading"
        LoadSig["__load()"]
        ParseSig["parse_sig regex"]
        SigFile["Signature File/URL"]
    end
    
    subgraph "Signature Trees"
        EPTrue["signature_tree_eponly_true"]
        EPFalse["signature_tree_eponly_false"] 
        SecStart["signature_tree_section_start"]
    end
    
    subgraph "Matching Process"
        Match["match()"]
        MatchAll["match_all()"]
        MatchTree["__match_signature_tree()"]
    end
    
    subgraph "PE File Analysis"
        EPScan["Entry Point Scanning"]
        FullScan["Full File Scanning"]
        SectionScan["Section Start Scanning"]
    end
    
    SigFile --> LoadSig
    LoadSig --> ParseSig
    ParseSig --> EPTrue
    ParseSig --> EPFalse
    ParseSig --> SecStart
    
    Match --> MatchTree
    MatchAll --> MatchTree
    MatchTree --> EPScan
    MatchTree --> FullScan
    MatchTree --> SectionScan
```

Sources: [peutils.py:23-494]()

### Signature Database Format

Signatures are stored in a hierarchical tree structure optimized for efficient pattern matching. The system supports three types of signature matching:

| Signature Type | Tree Variable | Purpose |
|----------------|---------------|---------|
| Entry Point Only | `signature_tree_eponly_true` | Match at PE entry point |
| Full File Scan | `signature_tree_eponly_false` | Match anywhere in file |
| Section Start | `signature_tree_section_start` | Match at section boundaries |

The signature format follows the PEiD standard with wildcard support using `??` for variable bytes.

Sources: [peutils.py:62-67](), [peutils.py:425-494]()

### Key Methods

#### Loading Signatures

- `__init__(filename=None, data=None)` - Initialize database and optionally load signatures
- `load(filename=None, data=None)` - Load additional signatures from file or URL
- `__load(filename=None, data=None)` - Internal loading implementation supporting file paths and URLs

#### Matching Operations

- `match(pe, ep_only=True, section_start_only=False)` - Returns most precise match
- `match_all(pe, ep_only=True, section_start_only=False)` - Returns all possible matches
- `match_data(code_data, ep_only=True, section_start_only=False)` - Match against raw data

#### Signature Generation

- `generate_ep_signature(pe, name, sig_length=512)` - Generate entry point signature
- `generate_section_signatures(pe, name, sig_length=512)` - Generate signatures for all sections

Sources: [peutils.py:75-151](), [peutils.py:153-267](), [peutils.py:269-383]()

## File Analysis Functions

The peutils module provides several analysis functions for detecting suspicious characteristics and packed content in PE files.

### Packed File Detection

The `is_probably_packed()` function analyzes sections for high entropy content indicative of compression or packing:

```mermaid
graph LR
    PEFile["PE File"] --> Sections["PE Sections"]
    Sections --> Entropy["section.get_entropy()"]
    Entropy --> Threshold["entropy > 7.4"]
    Threshold --> CompressedData["total_compressed_data"]
    CompressedData --> Percentage["compressed / total > 0.2"]
    Percentage --> Result["Packed Detection Result"]
```

The function calculates entropy for each section and considers a file likely packed if sections with entropy > 7.4 constitute more than 20% of the total file size.

Sources: [peutils.py:555-588]()

### Suspicious Behavior Detection

The `is_suspicious()` function examines various PE characteristics that may indicate malicious intent or obfuscation techniques:

#### Detection Criteria

| Category | Detection Method | Implementation |
|----------|------------------|----------------|
| Relocation Overlap | Entry point within relocation range | [peutils.py:515-528]() |
| Sequential Relocations | Consecutive relocation entries | [peutils.py:522-527]() |
| Parser Warnings | Unusual header values | [peutils.py:535-544]() |

The function analyzes base relocations to detect potential obfuscation where relocations overlap the entry point or show suspicious sequential patterns.

Sources: [peutils.py:501-552]()

### Validation Functions

The `is_valid()` function is currently a stub intended for comprehensive PE file validation:

```python
def is_valid(pe):
    """"""
    pass
```

Sources: [peutils.py:496-498]()

## DLL Ordinal Resolution

The ordlookup module provides function name resolution for DLL imports that use ordinal values instead of symbolic names. This is essential for analyzing older executables and certain system libraries.

### Ordinal Lookup System

```mermaid
graph TB
    subgraph "Ordinal Database"
        OrdDict["ords dictionary"]
        WS2_32["ws2_32.dll mappings"]
        OLEAUT32["oleaut32.dll mappings"] 
        WSOCK32["wsock32.dll mappings"]
    end
    
    subgraph "Lookup Process"
        OrdLookup["ordLookup()"]
        LibName["DLL Library Name"]
        OrdVal["Ordinal Value"]
        MakeName["make_name flag"]
    end
    
    subgraph "Output"
        FuncName["Function Name"]
        OrdString["ordN string"]
        NoneResult["None"]
    end
    
    LibName --> OrdLookup
    OrdVal --> OrdLookup
    MakeName --> OrdLookup
    
    OrdDict --> OrdLookup
    WS2_32 --> OrdDict
    OLEAUT32 --> OrdDict
    WSOCK32 --> OrdDict
    
    OrdLookup --> FuncName
    OrdLookup --> OrdString
    OrdLookup --> NoneResult
```

Sources: [ordlookup/__init__.py:8-32]()

### Core Functions

#### ordLookup Function

The primary lookup function resolves ordinal values to function names:

```python
def ordLookup(libname, ord_val, make_name=False):
    """
    Lookup a name for the given ordinal if it's in our
    database.
    """
```

**Parameters:**
- `libname` - DLL name (case-insensitive)
- `ord_val` - Ordinal number to resolve
- `make_name` - If True, generate `ordN` string when no mapping exists

**Return Values:**
- Function name (bytes) if mapping exists
- `ordN` formatted string if `make_name=True` and no mapping
- `None` if no mapping and `make_name=False`

#### formatOrdString Function

Utility function for generating standardized ordinal strings:

```python
def formatOrdString(ord_val):
    return "ord{}".format(ord_val).encode()
```

Sources: [ordlookup/__init__.py:15-32]()

### Supported DLL Mappings

The ordlookup module includes comprehensive ordinal mappings for commonly used system DLLs:

| DLL | Ordinal Count | Key Functions |
|-----|---------------|---------------|
| `ws2_32.dll` | Winsock 2 API | Socket operations, network functions |
| `oleaut32.dll` | OLE Automation | COM/OLE automation functions |
| `wsock32.dll` | Legacy Winsock | Original Winsock API functions |

#### Example Ordinal Mappings

From `wsock32.dll`:
- Ordinal 1: `accept`
- Ordinal 23: `socket`
- Ordinal 115: `WSAStartup`
- Ordinal 1109: `GetAddressByNameA`

Sources: [ordlookup/wsock32.py:1-78]()

## Integration with Core Library

These utility functions integrate seamlessly with the main PE parsing functionality:

```mermaid
graph LR
    subgraph "PE Object"
        PEInstance["pe = pefile.PE()"]
        Imports["DIRECTORY_ENTRY_IMPORT"]
        Sections["sections"]
    end
    
    subgraph "Utility Analysis"
        SigMatch["sig_db.match(pe)"]
        PackedCheck["is_probably_packed(pe)"]
        SuspiciousCheck["is_suspicious(pe)"]
        OrdResolve["ordLookup(dll, ord)"]
    end
    
    subgraph "Results"
        PackerName["Packer Identification"]
        PackedStatus["Packed/Compressed Status"]
        SuspiciousFlags["Suspicious Indicators"]
        FunctionNames["Resolved Function Names"]
    end
    
    PEInstance --> SigMatch
    PEInstance --> PackedCheck
    PEInstance --> SuspiciousCheck
    Imports --> OrdResolve
    
    SigMatch --> PackerName
    PackedCheck --> PackedStatus
    SuspiciousCheck --> SuspiciousFlags
    OrdResolve --> FunctionNames
```

Sources: [peutils.py:1-589](), [ordlookup/__init__.py:1-33]()

## Usage Examples

### Basic Packer Detection

```python
import pefile
import peutils

# Load PE file and signature database
pe = pefile.PE('sample.exe')
sig_db = peutils.SignatureDatabase('userdb.txt')

# Check for packer
packer = sig_db.match(pe, ep_only=True)
if packer:
    print(f"Detected packer: {packer}")
```

### Comprehensive Analysis

```python
# Analyze file characteristics
is_packed = peutils.is_probably_packed(pe)
is_suspicious = peutils.is_suspicious(pe)

print(f"Packed: {is_packed}")
print(f"Suspicious: {is_suspicious}")
```

### Ordinal Resolution

```python
from ordlookup import ordLookup

# Resolve Winsock function
func_name = ordLookup(b'ws2_32.dll', 23)
print(f"Ordinal 23: {func_name}")  # Output: socket
```

Sources: [peutils.py:23-589](), [ordlookup/__init__.py:19-32]()

---

# Page: Data Structures and File Format Details

# Data Structures and File Format Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pefile.py](pefile.py)

</details>



This page documents the core data structures, file format definitions, and binary parsing mechanisms used by the pefile library to represent and process PE (Portable Executable) file components. This covers the foundational classes that handle binary data parsing, the specific PE format structure definitions, and the data container classes that hold parsed information.

For information about the main PE parsing interface and high-level methods, see [PE Class Interface](#3.1). For utility functions that work with these data structures, see [Utility Functions and Analysis Tools](#3.2).

## Core Structure Classes

The pefile library uses a hierarchy of structure classes to parse binary data from PE files into accessible Python objects.

### Structure Class Hierarchy

```mermaid
classDiagram
    class Structure {
        +__format_str__: str
        +__keys__: list
        +__field_offsets__: dict
        +__unpack__(data)
        +__pack__()
        +dump()
        +sizeof()
    }
    
    class StructureWithBitfields {
        +__keys_ext__: list
        +__compound_fields__: dict
        +_unpack_bitfield_attributes()
        +_pack_bitfield_attributes()
    }
    
    class SectionStructure {
        +pe: PE
        +get_data(start, length)
        +contains_rva(rva)
        +get_entropy()
        +get_hash_*()
    }
    
    class UnwindInfo {
        +UnwindCodes: list
        +unpack_in_stages(data)
        +sizeof()
    }
    
    Structure <|-- StructureWithBitfields
    Structure <|-- SectionStructure
    StructureWithBitfields <|-- UnwindInfo
```

### Structure Base Class

The `Structure` class provides the foundation for parsing binary data using format specifications.

**Key Methods:**
- `__unpack__(data)` - Parses binary data according to format specification
- `__pack__()` - Converts structure back to binary data  
- `dump()` - Returns human-readable representation
- `sizeof()` - Returns structure size in bytes

**Format Specification:**
Format definitions use tuples with structure name and field definitions:
```python
("STRUCTURE_NAME", ("field_type,field_name", "field_type,field_name", ...))
```

**Field Types:**
- `H` = unsigned short (2 bytes)
- `I` = unsigned int (4 bytes) 
- `Q` = unsigned long long (8 bytes)
- `B` = unsigned char (1 byte)
- `s` = string/bytes

Sources: [pefile.py:943-1137]()

### StructureWithBitfields Class

Extends `Structure` to handle bitfield parsing for structures with bit-level field definitions.

**Bitfield Format:**
Fields can specify bit counts using colon notation:
```python
("B:4,LowerHalf", "B:4,UpperHalf")  # 4-bit fields within a byte
```

**Key Features:**
- Maintains separate `__keys__` (compound fields) and `__keys_ext__` (individual bitfields)
- Automatically packs/unpacks bitfield values using masks
- Preserves `Structure` interface while adding bitfield support

Sources: [pefile.py:1425-1531]()

### SectionStructure Class

Specialized structure class for PE file sections with additional functionality.

**Section-Specific Methods:**
- `get_data(start, length)` - Extracts data from section
- `contains_rva(rva)` - Checks if RVA falls within section
- `get_entropy()` - Calculates section entropy
- `get_hash_*()` - Computes various hash functions

**Address Translation:**
- `get_PointerToRawData_adj()` - Adjusted file offset
- `get_VirtualAddress_adj()` - Adjusted virtual address
- `get_rva_from_offset(offset)` - Convert file offset to RVA
- `get_offset_from_rva(rva)` - Convert RVA to file offset

Sources: [pefile.py:1139-1341]()

## PE File Format Structure Definitions

The PE file format is defined through a comprehensive set of structure format specifications that map directly to the Microsoft PE/COFF specification.

### Core PE Headers

```mermaid
graph TD
    DOS_HEADER["IMAGE_DOS_HEADER<br/>e_magic, e_lfanew"]
    NT_HEADERS["IMAGE_NT_HEADERS<br/>Signature"]
    FILE_HEADER["IMAGE_FILE_HEADER<br/>Machine, NumberOfSections"]
    OPT_HEADER["IMAGE_OPTIONAL_HEADER<br/>Magic, AddressOfEntryPoint"]
    DATA_DIRS["DATA_DIRECTORY[]<br/>VirtualAddress, Size"]
    SECTIONS["SECTION_HEADER[]<br/>Name, VirtualAddress"]
    
    DOS_HEADER --> NT_HEADERS
    NT_HEADERS --> FILE_HEADER
    FILE_HEADER --> OPT_HEADER
    OPT_HEADER --> DATA_DIRS
    DATA_DIRS --> SECTIONS
```

### Header Format Definitions

**DOS Header:**
```python
__IMAGE_DOS_HEADER_format__ = (
    "IMAGE_DOS_HEADER",
    ("H,e_magic", "H,e_cblp", ..., "I,e_lfanew")
)
```

**File Header:**
```python
__IMAGE_FILE_HEADER_format__ = (
    "IMAGE_FILE_HEADER", 
    ("H,Machine", "H,NumberOfSections", "I,TimeDateStamp", ...)
)
```

**Optional Header (32-bit vs 64-bit):**
- `__IMAGE_OPTIONAL_HEADER_format__` - PE32 format
- `__IMAGE_OPTIONAL_HEADER64_format__` - PE32+ format

Key differences include `ImageBase` field size (4 vs 8 bytes) and stack/heap sizes.

Sources: [pefile.py:2402-2514]()

### Data Directory Structures

Data directories point to various PE sections and use consistent format:

```python
__IMAGE_DATA_DIRECTORY_format__ = (
    "IMAGE_DATA_DIRECTORY",
    ("I,VirtualAddress", "I,Size")
)
```

**Directory Types:**
- Import Table (`IMAGE_IMPORT_DESCRIPTOR`)
- Export Table (`IMAGE_EXPORT_DIRECTORY`) 
- Resource Table (`IMAGE_RESOURCE_DIRECTORY`)
- Exception Table (`RUNTIME_FUNCTION`)
- Relocation Table (`IMAGE_BASE_RELOCATION`)
- Debug Directory (`IMAGE_DEBUG_DIRECTORY`)
- TLS Directory (`IMAGE_TLS_DIRECTORY`)
- Load Config (`IMAGE_LOAD_CONFIG_DIRECTORY`)

Sources: [pefile.py:2440-2892]()

## Data Container Classes

Data container classes provide structured access to parsed PE file sections and their contents.

### Container Class Hierarchy

```mermaid
classDiagram
    class DataContainer {
        +__init__(**kwargs)
    }
    
    class ImportDescData {
        +dll: str
        +imports: list
        +struct: Structure
    }
    
    class ImportData {
        +ordinal: int
        +name: str
        +bound: int
        +struct_table: Structure
    }
    
    class ExportDirData {
        +struct: Structure
        +symbols: list
    }
    
    class ExportData {
        +ordinal: int
        +address: int
        +name: str
        +forwarder: str
    }
    
    class ResourceDirData {
        +struct: Structure
        +entries: list
    }
    
    class BaseRelocationData {
        +struct: Structure
        +entries: list
    }
    
    DataContainer <|-- ImportDescData
    DataContainer <|-- ImportData
    DataContainer <|-- ExportDirData
    DataContainer <|-- ExportData
    DataContainer <|-- ResourceDirData
    DataContainer <|-- BaseRelocationData
```

### Import/Export Data Containers

**ImportDescData** - Represents a DLL import descriptor:
- `dll` - DLL name string
- `imports` - List of `ImportData` instances
- `struct` - Raw `IMAGE_IMPORT_DESCRIPTOR` structure

**ImportData** - Individual imported symbol:
- `ordinal` - Import ordinal number
- `name` - Symbol name string  
- `bound` - Bound import address
- `struct_table` - Import table structure
- `struct_iat` - Import Address Table structure

**ExportData** - Exported symbol information:
- `ordinal` - Export ordinal
- `address` - Symbol RVA
- `name` - Symbol name (or None for ordinal-only)
- `forwarder` - Forwarder string (or None)

Sources: [pefile.py:1542-1665]()

### Resource Data Containers

**ResourceDirData** - Resource directory:
- `struct` - `IMAGE_RESOURCE_DIRECTORY` structure
- `entries` - List of `ResourceDirEntryData`

**ResourceDirEntryData** - Resource directory entry:
- `struct` - `IMAGE_RESOURCE_DIRECTORY_ENTRY` structure  
- `name` - Resource name (if named)
- `id` - Resource ID (if numbered)
- `directory` - Subdirectory (`ResourceDirData`)
- `data` - Resource data (`ResourceDataEntryData`)

**ResourceDataEntryData** - Actual resource data:
- `struct` - `IMAGE_RESOURCE_DATA_ENTRY` structure
- `lang` - Primary language ID
- `sublang` - Sublanguage ID

Sources: [pefile.py:1667-1703]()

## Constants and Enumerations

The library defines extensive constants and enumerations that correspond to PE file format specifications.

### PE File Constants

```mermaid
graph LR
    subgraph "File Signatures"
        DOS_SIG["IMAGE_DOS_SIGNATURE<br/>0x5A4D (MZ)"]
        NT_SIG["IMAGE_NT_SIGNATURE<br/>0x00004550 (PE)"]
    end
    
    subgraph "PE Types"
        PE32["OPTIONAL_HEADER_MAGIC_PE<br/>0x10B"]
        PE32PLUS["OPTIONAL_HEADER_MAGIC_PE_PLUS<br/>0x20B"]
    end
    
    subgraph "Directory Entries"
        DIR_IMPORT["IMAGE_DIRECTORY_ENTRY_IMPORT<br/>1"]
        DIR_EXPORT["IMAGE_DIRECTORY_ENTRY_EXPORT<br/>0"]
        DIR_RESOURCE["IMAGE_DIRECTORY_ENTRY_RESOURCE<br/>2"]
    end
```

### Key Constant Groups

**Directory Entry Types** (`DIRECTORY_ENTRY`):
- Export Table (0), Import Table (1), Resource Table (2)
- Exception Table (3), Security Table (4), Base Relocation (5)
- Debug (6), TLS (9), Load Config (10), Bound Import (11)

**Image Characteristics** (`IMAGE_CHARACTERISTICS`):
- `IMAGE_FILE_EXECUTABLE_IMAGE`, `IMAGE_FILE_DLL`
- `IMAGE_FILE_32BIT_MACHINE`, `IMAGE_FILE_LARGE_ADDRESS_AWARE`

**Section Characteristics** (`SECTION_CHARACTERISTICS`):
- `IMAGE_SCN_CNT_CODE`, `IMAGE_SCN_CNT_INITIALIZED_DATA`
- `IMAGE_SCN_MEM_READ`, `IMAGE_SCN_MEM_WRITE`, `IMAGE_SCN_MEM_EXECUTE`

**Machine Types** (`MACHINE_TYPE`):
- `IMAGE_FILE_MACHINE_I386`, `IMAGE_FILE_MACHINE_AMD64`
- `IMAGE_FILE_MACHINE_ARM`, `IMAGE_FILE_MACHINE_ARM64`

Sources: [pefile.py:114-648]()

### Two-Way Dictionary Pattern

Many constants use the `two_way_dict()` function to create bidirectional lookup dictionaries:

```python
def two_way_dict(pairs):
    return dict([(e[1], e[0]) for e in pairs] + pairs)
```

This allows lookup by both numeric value and string name:
- `MACHINE_TYPE[0x014C]` → `"IMAGE_FILE_MACHINE_I386"`
- `MACHINE_TYPE["IMAGE_FILE_MACHINE_I386"]` → `0x014C`

Sources: [pefile.py:129-131]()

## Specialized Structures

### Exception Handling Structures

For x64 PE files, the library includes sophisticated support for structured exception handling (SEH) data.

```mermaid
graph TD
    RUNTIME_FUNC["RUNTIME_FUNCTION<br/>BeginAddress<br/>EndAddress<br/>UnwindData"]
    UNWIND_INFO["UNWIND_INFO<br/>Version, Flags<br/>SizeOfProlog<br/>CountOfCodes"]
    UNWIND_CODES["UNWIND_CODE[]<br/>CodeOffset<br/>UnwindOp<br/>OpInfo"]
    
    RUNTIME_FUNC --> UNWIND_INFO
    UNWIND_INFO --> UNWIND_CODES
```

**UnwindInfo Class Features:**
- Variable-length structure with optional fields
- Two-stage unpacking process (`unpack_in_stages()`)
- Support for chained unwind information
- Parsing of unwind operation codes

**Unwind Operation Types:**
- `UWOP_PUSH_NONVOL` - Push register
- `UWOP_ALLOC_LARGE/SMALL` - Stack allocation
- `UWOP_SAVE_NONVOL` - Save register to stack
- `UWOP_SET_FPREG` - Set frame pointer

Sources: [pefile.py:1843-2277]()

### String Handling

**UnicodeStringWrapperPostProcessor** handles Unicode string parsing with post-processing capabilities:

- `render_pascal_16()` - Parse Pascal-style Unicode strings
- `render_unicode_16()` - Parse null-terminated Unicode strings  
- `ask_unicode_16()` - Determine string type based on context

Sources: [pefile.py:744-817]()

## Binary Data Parsing Flow

```mermaid
flowchart TD
    BINARY["Binary PE Data<br/>Raw bytes"]
    FORMAT["Format Definition<br/>Tuple specification"]
    STRUCT_CLASS["Structure Class<br/>Structure/StructureWithBitfields"]
    UNPACK["__unpack__ Method<br/>struct.unpack()"]
    ATTRIBUTES["Object Attributes<br/>Accessible fields"]
    CONTAINER["Data Container<br/>High-level representation"]
    
    BINARY --> STRUCT_CLASS
    FORMAT --> STRUCT_CLASS
    STRUCT_CLASS --> UNPACK
    UNPACK --> ATTRIBUTES
    ATTRIBUTES --> CONTAINER
    
    style BINARY fill:#f9f9f9
    style CONTAINER fill:#f9f9f9
```

The parsing flow transforms raw binary data through format definitions into accessible Python objects:

1. **Binary Data** - Raw PE file bytes
2. **Format Definition** - Structure specification tuples
3. **Structure Class** - `Structure` or specialized subclass
4. **Unpacking** - `struct.unpack()` with format string
5. **Attributes** - Direct field access on structure objects
6. **Data Containers** - High-level semantic representation

This architecture provides both low-level binary access and high-level semantic interfaces for PE file analysis.

Sources: [pefile.py:943-1137](), [pefile.py:1005-1024](), [pefile.py:2969-3011]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [tests/pefile_test.py](tests/pefile_test.py)
- [tox.ini](tox.ini)

</details>



This document provides an overview of the development and testing infrastructure for the pefile library. It covers the testing framework, continuous integration pipeline, and development workflows used to maintain code quality and ensure reliable functionality across multiple Python versions and operating systems.

For detailed information about specific testing components, see [Testing Framework](#4.1). For CI/CD pipeline details, see [CI/CD Pipeline and Automation](#4.2). For development environment setup instructions, see [Development Environment Setup](#4.3).

## Testing Architecture Overview

The pefile library employs a comprehensive testing strategy that combines unit testing, regression testing, and continuous integration to ensure code quality and compatibility across different environments.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        TOX["tox.ini<br/>Test Environment Manager"]
        PYTEST["pytest<br/>Test Runner"]
        COVERAGE["coverage<br/>Code Coverage Tool"]
    end
    
    subgraph "Test Suites"
        MAIN_TESTS["tests/pefile_test.py<br/>Test_pefile class"]
        EXPORT_TESTS["tests/export_test.py<br/>Export functionality tests"]
        TEST_DATA["tests/test_files/<br/>Regression test data"]
        CONTROL_DATA["*.dmp files<br/>Expected output control data"]
    end
    
    subgraph "CI Pipeline"
        GH_WORKFLOW[".github/workflows/tests.yaml<br/>GitHub Actions workflow"]
        TEST_MATRIX["Python 3.8-3.12 × OS Matrix<br/>ubuntu/macos/windows"]
        EXTERNAL_TESTS["pefile-tests repository<br/>Additional test data"]
    end
    
    subgraph "Code Quality"
        FLAKE8["flake8<br/>Style and syntax checking"]
        SECURITY["Security hardening<br/>step-security/harden-runner"]
    end
    
    TOX --> PYTEST
    PYTEST --> MAIN_TESTS
    PYTEST --> EXPORT_TESTS
    MAIN_TESTS --> TEST_DATA
    MAIN_TESTS --> CONTROL_DATA
    PYTEST --> COVERAGE
    
    GH_WORKFLOW --> TEST_MATRIX
    GH_WORKFLOW --> TOX
    GH_WORKFLOW --> FLAKE8
    GH_WORKFLOW --> EXTERNAL_TESTS
    GH_WORKFLOW --> SECURITY
```

Sources: [.github/workflows/tests.yaml:1-115](), [tests/pefile_test.py:1-661](), [tox.ini:1-24]()

## Test Execution Workflow

The testing workflow integrates multiple tools and processes to ensure comprehensive validation of the pefile library functionality.

```mermaid
flowchart TD
    PUSH["git push trigger"]
    
    subgraph "GitHub Actions Workflow"
        CHECKOUT["actions/checkout"]
        PYTHON_SETUP["actions/setup-python"]
        DEPS["Install dependencies<br/>pip install flake8 tox tox-gh-actions"]
        LINT["flake8 syntax checking"]
        CLONE_TESTS["Clone pefile-tests repository"]
        TOX_RUN["python -m tox execution"]
    end
    
    subgraph "Tox Environment"
        ENV_MATRIX["Python environments<br/>py38, py39, py310, py311, py312"]
        PYTEST_EXEC["pytest test execution"]
        COV_RUN["coverage run -p -m pytest"]
    end
    
    subgraph "Test Suite Execution"
        REGRESSION["test_pe_image_regression_test()<br/>Regression validation"]
        IMPHASH["test_imphash()<br/>Import hash validation"]
        EXPHASH["test_exphash()<br/>Export hash validation"]
        CHECKSUM["test_checksum()<br/>PE checksum validation"]
        EDGE_CASES["Error condition tests<br/>Empty files, corrupted data"]
    end
    
    subgraph "Coverage Analysis"
        COV_COMBINE["coverage combine"]
        COV_REPORT["coverage report -m"]
        COV_JSON["coverage json"]
        BADGE["Dynamic coverage badge"]
    end
    
    PUSH --> CHECKOUT
    CHECKOUT --> PYTHON_SETUP
    PYTHON_SETUP --> DEPS
    DEPS --> LINT
    LINT --> CLONE_TESTS
    CLONE_TESTS --> TOX_RUN
    
    TOX_RUN --> ENV_MATRIX
    ENV_MATRIX --> PYTEST_EXEC
    PYTEST_EXEC --> COV_RUN
    
    COV_RUN --> REGRESSION
    COV_RUN --> IMPHASH
    COV_RUN --> EXPHASH
    COV_RUN --> CHECKSUM
    COV_RUN --> EDGE_CASES
    
    COV_RUN --> COV_COMBINE
    COV_COMBINE --> COV_REPORT
    COV_REPORT --> COV_JSON
    COV_JSON --> BADGE
```

Sources: [.github/workflows/tests.yaml:29-115](), [tox.ini:4-16]()

## Core Testing Components

### Test_pefile Class Structure

The main test suite is implemented in the `Test_pefile` class, which provides comprehensive regression testing and functionality validation.

| Test Method | Purpose | Test Files Used |
|-------------|---------|-----------------|
| `test_pe_image_regression_test()` | Validates PE parsing output against control data | All files in `tests/test_files/` |
| `test_get_rich_header_hash()` | Verifies RICH header hash calculations | `kernel32.dll` |
| `test_selective_loading_integrity()` | Tests fast_load vs full parsing consistency | `MSVBVM60.DLL` |
| `test_imphash()` | Validates import hash generation | `mfc40.dll`, `kernel32.dll`, others |
| `test_exphash()` | Validates export hash generation | Same as imphash tests |
| `test_write_header_fields()` | Tests PE modification capabilities | `MSVBVM60.DLL` |
| `test_checksum()` | Verifies PE checksum calculation | Various checksum test files |

Sources: [tests/pefile_test.py:12-661]()

### Regression Testing Methodology

The regression testing system uses a control file approach to ensure consistent output across different versions:

1. **Test File Loading**: `_load_test_files()` scans `tests/test_files/` directory for PE files [tests/pefile_test.py:18-27]()
2. **Output Generation**: Each PE file is processed using `pe.dump_info()` and `pe.dump_dict()` [tests/pefile_test.py:40-42]()
3. **Control File Comparison**: Output is compared against corresponding `.dmp` control files [tests/pefile_test.py:52-68]()
4. **Difference Analysis**: Hash comparison and line-by-line diff analysis to identify changes [tests/pefile_test.py:70-149]()

Sources: [tests/pefile_test.py:29-154]()

### Tox Configuration Matrix

The `tox.ini` configuration defines test environments and execution parameters:

```
[testenv]
deps = pytest, coverage
commands = python -m coverage run -p -m pytest --ignore=./tests/pefile_test.py

[testenv:coverage]
basepython = python3.10
commands = coverage combine, coverage report -m, coverage json
```

Sources: [tox.ini:4-16]()

## CI/CD Pipeline Integration

The GitHub Actions workflow provides automated testing across multiple environments:

### Environment Matrix

| Python Version | Operating Systems | Special Configuration |
|----------------|-------------------|----------------------|
| 3.8, 3.9, 3.10, 3.11, 3.12 | ubuntu-latest, macos-latest, windows-latest | Standard testing |
| pypy3.9 | All OS variants | PyPy compatibility |
| 3.10 | ubuntu-latest | Coverage reporting enabled |

Sources: [.github/workflows/tests.yaml:10-27]()

### Security and Quality Gates

The pipeline implements security hardening and code quality checks:

- **Security Hardening**: `step-security/harden-runner` with egress policy auditing [.github/workflows/tests.yaml:30-33]()
- **Syntax Validation**: `flake8` checks for Python syntax errors and undefined names [.github/workflows/tests.yaml:44-49]()
- **External Test Data**: Integration with `erocarrera/pefile-tests` repository for additional test coverage [.github/workflows/tests.yaml:51-55]()

Sources: [.github/workflows/tests.yaml:30-55]()

### Coverage Reporting

Coverage analysis generates detailed reports and dynamic badges:

1. **Data Collection**: Coverage data collected during test execution using `coverage run -p` [.github/workflows/tests.yaml:61-66]()
2. **Report Generation**: Combined coverage report with JSON output for badge generation [.github/workflows/tests.yaml:96-101]()
3. **Badge Creation**: Dynamic coverage badge using `schneegans/dynamic-badges-action` [.github/workflows/tests.yaml:103-114]()

Sources: [.github/workflows/tests.yaml:68-115]()

## Development Workflow Integration

The testing infrastructure integrates with development workflows through:

- **Automated Triggering**: Tests execute on every push to the repository [.github/workflows/tests.yaml:3]()
- **Multi-Environment Validation**: Ensures compatibility across Python versions and operating systems
- **Regression Protection**: Comprehensive regression testing prevents functionality breaks
- **Quality Gates**: Code style and security checks maintain code quality standards

For detailed development environment setup procedures, see [Development Environment Setup](#4.3). For comprehensive CI/CD pipeline documentation, see [CI/CD Pipeline and Automation](#4.2).

Sources: [.github/workflows/tests.yaml:1-115](), [tests/pefile_test.py:1-661](), [tox.ini:1-24]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/export_test.py](tests/export_test.py)
- [tests/pefile_test.py](tests/pefile_test.py)
- [tests/test_data.tar.bz2.enc](tests/test_data.tar.bz2.enc)
- [tox.ini](tox.ini)

</details>



This document covers the comprehensive testing infrastructure of the pefile library, including regression testing, unit tests, coverage analysis, and multi-environment validation. For information about the CI/CD pipeline and automated testing workflows, see [CI/CD Pipeline and Automation](#4.2).

## Test Suite Architecture

The pefile testing framework is built around a multi-layered architecture that combines regression testing with targeted unit tests to ensure comprehensive validation of PE file parsing functionality.

```mermaid
graph TB
    subgraph "Test Entry Points"
        UNITTEST["unittest framework"]
        PYTEST["pytest runner"]
        TOX["tox environments"]
    end
    
    subgraph "Core Test Modules"
        PEFILE_TEST["Test_pefile class<br/>tests/pefile_test.py"]
        EXPORT_TEST["Test_exports class<br/>tests/export_test.py"]
    end
    
    subgraph "Test Data Sources"
        TEST_FILES["REGRESSION_TESTS_DIR<br/>tests/test_files/"]
        ENCRYPTED_DATA["test_data.tar.bz2.enc<br/>Encrypted test archive"]
        EMBEDDED_DATA["PE_32, PE_64<br/>Inline test data"]
    end
    
    subgraph "Test Execution"
        REGRESSION["test_pe_image_regression_test()"]
        HASH_TESTS["test_imphash(), test_exphash()"]
        SPECIFIC_TESTS["test_checksum(), test_driver_check()"]
        EDGE_CASES["test_nt_headers_exception()"]
    end
    
    UNITTEST --> PEFILE_TEST
    PYTEST --> PEFILE_TEST
    PYTEST --> EXPORT_TEST
    TOX --> PYTEST
    
    PEFILE_TEST --> REGRESSION
    PEFILE_TEST --> HASH_TESTS
    PEFILE_TEST --> SPECIFIC_TESTS
    PEFILE_TEST --> EDGE_CASES
    
    EXPORT_TEST --> EMBEDDED_DATA
    
    REGRESSION --> TEST_FILES
    HASH_TESTS --> TEST_FILES
    SPECIFIC_TESTS --> TEST_FILES
    
    TEST_FILES --> ENCRYPTED_DATA
```

Sources: [tests/pefile_test.py:1-661](), [tests/export_test.py:1-161](), [tox.ini:1-24]()

## Regression Testing System

The core of the testing framework is the regression testing system implemented in the `Test_pefile` class. This system validates pefile's parsing consistency across a comprehensive collection of real-world PE files.

```mermaid
graph TD
    subgraph "Regression Test Flow"
        START["test_pe_image_regression_test()"]
        LOAD["_load_test_files()"]
        ITERATE["for pe_filename in test_files"]
        PARSE["pefile.PE(pe_filename)"]
        DUMP["pe.dump_info(), pe.dump_dict()"]
        CONTROL["Load control_data_filename.dmp"]
        COMPARE["SHA256 hash comparison"]
        DIFF["difflib.ndiff analysis"]
        IGNORE["Filter TimeDateStamp differences"]
        RESULT["Pass/Fail determination"]
    end
    
    subgraph "Test Data Management"
        WALK["os.walk(REGRESSION_TESTS_DIR)"]
        FILTER["Skip .dmp files"]
        EXCLUDE["Skip no_read_permissions, empty_file"]
    end
    
    subgraph "Error Handling"
        EXCEPTION["Catch parsing exceptions"]
        DIFF_FILE["error_diff.txt output"]
        DETAILED_DIFF["unified_diff for analysis"]
    end
    
    START --> LOAD
    LOAD --> WALK
    WALK --> FILTER
    FILTER --> EXCLUDE
    EXCLUDE --> ITERATE
    ITERATE --> PARSE
    PARSE --> DUMP
    DUMP --> CONTROL
    CONTROL --> COMPARE
    COMPARE --> DIFF
    DIFF --> IGNORE
    IGNORE --> RESULT
    
    PARSE --> EXCEPTION
    COMPARE --> DIFF_FILE
    DIFF --> DETAILED_DIFF
```

The regression system works by:

1. **Test File Discovery**: The `_load_test_files()` method recursively scans the `REGRESSION_TESTS_DIR` directory [tests/pefile_test.py:18-27]()
2. **Baseline Generation**: For each PE file, it generates a `.dmp` control file containing the expected `dump_info()` output [tests/pefile_test.py:52-64]()
3. **Hash-based Validation**: Uses SHA256 hashing to quickly detect changes in parsing output [tests/pefile_test.py:70-73]()
4. **Intelligent Diffing**: When differences are detected, uses `difflib.ndiff` to identify specific changes [tests/pefile_test.py:87-149]()
5. **Platform Variance Handling**: Automatically ignores `TimeDateStamp` formatting differences between platforms [tests/pefile_test.py:94-112]()

Sources: [tests/pefile_test.py:29-154]()

## Specialized Test Modules

### Hash Function Validation

The framework includes comprehensive testing for cryptographic hash functions used in malware analysis:

| Test Method | Purpose | Validation Files |
|-------------|---------|------------------|
| `test_imphash()` | Import hash calculation | `mfc40.dll`, `kernel32.dll`, `cmd.exe` |
| `test_exphash()` | Export hash calculation | `mfc40.dll`, `kernel32.dll`, `cmd.exe` |
| `test_get_rich_header_hash()` | RICH header hashing | `kernel32.dll` with multiple algorithms |

Sources: [tests/pefile_test.py:200-258]()

### PE Structure Validation

```mermaid
graph LR
    subgraph "Structure Tests"
        INTEGRITY["test_selective_loading_integrity()"]
        CHECKSUM["test_checksum()"]
        HEADERS["test_nt_headers_exception()"]
        DOS_LARGE["test_dos_header_exception_large_data()"]
        DOS_SMALL["test_dos_header_exception_small_data()"]
    end
    
    subgraph "Data Validation"
        FAST_LOAD["fast_load=True"]
        FULL_LOAD["fast_load=False"]
        COMPARE["dump_info() comparison"]
        VERIFY["verify_checksum()"]
        GENERATE["generate_checksum()"]
    end
    
    subgraph "Error Conditions"
        CORRUPTED["Corrupted PE data"]
        MISSING_DOS["Missing DOS header"]
        MISSING_NT["Missing NT headers"]
        EMPTY_FILE["Empty files"]
    end
    
    INTEGRITY --> FAST_LOAD
    INTEGRITY --> FULL_LOAD
    FAST_LOAD --> COMPARE
    FULL_LOAD --> COMPARE
    
    CHECKSUM --> VERIFY
    CHECKSUM --> GENERATE
    
    HEADERS --> CORRUPTED
    DOS_LARGE --> MISSING_DOS
    DOS_SMALL --> MISSING_DOS
```

Sources: [tests/pefile_test.py:181-343]()

### Export Symbol Testing

The `Test_exports` class validates export directory parsing using synthetic PE binaries with challenging symbol names:

```mermaid
graph TB
    subgraph "Export Test Data"
        PE32["PE_32 binary<br/>Embedded 32-bit test PE"]
        PE64["PE_64 binary<br/>Embedded 64-bit test PE"]
        SYMBOLS["EXPECT_NAMES<br/>29 special character symbols"]
    end
    
    subgraph "Symbol Validation"
        SPECIAL_CHARS["Special characters:<br/>!, \", #, $, %, &, ', (, ), *, +, ,, -, ., /, :, <, >, ?, [, \\, ], ^, _, `, {, |, }, ~"]
        ORDINALS["Ordinal numbers 1-29"]
        ENCODING["UTF-8 decoding validation"]
    end
    
    subgraph "Test Methods"
        TEST32["test_exports32()"]
        TEST64["test_exports64()"]
        ITERATE["DIRECTORY_ENTRY_EXPORT.symbols"]
        VALIDATE["ordinal, name tuple comparison"]
    end
    
    PE32 --> TEST32
    PE64 --> TEST64
    SYMBOLS --> SPECIAL_CHARS
    SPECIAL_CHARS --> ORDINALS
    
    TEST32 --> ITERATE
    TEST64 --> ITERATE
    ITERATE --> ENCODING
    ENCODING --> VALIDATE
```

Sources: [tests/export_test.py:60-120]()

## Test Environment Management

The testing framework uses `tox` for multi-environment validation across Python versions and testing tools:

```mermaid
graph TB
    subgraph "Tox Configuration"
        ENVLIST["envlist = py38,py39,py310,py311,py312,coverage"]
        TESTENV["[testenv] configuration"]
        COVERAGE_ENV["[testenv:coverage] configuration"]
    end
    
    subgraph "Test Dependencies"
        PYTEST_DEP["pytest"]
        COVERAGE_DEP["coverage"]
    end
    
    subgraph "Execution Commands"
        COV_RUN["coverage run -p -m pytest"]
        COV_COMBINE["coverage combine"]
        COV_REPORT["coverage report -m --skip-covered"]
        COV_JSON["coverage json"]
    end
    
    subgraph "GitHub Actions Integration"
        GH_ACTIONS["[gh-actions] mapping"]
        PYTHON_VERSIONS["3.8: py38, 3.9: py39, 3.10: py310, 3.11: py311, 3.12: py312"]
    end
    
    ENVLIST --> TESTENV
    ENVLIST --> COVERAGE_ENV
    TESTENV --> PYTEST_DEP
    TESTENV --> COVERAGE_DEP
    TESTENV --> COV_RUN
    
    COVERAGE_ENV --> COV_COMBINE
    COVERAGE_ENV --> COV_REPORT
    COVERAGE_ENV --> COV_JSON
    
    GH_ACTIONS --> PYTHON_VERSIONS
```

Key configuration details:
- **Python Support**: Tests run on Python 3.8 through 3.12 [tox.ini:2]()
- **Coverage Collection**: Uses parallel coverage collection (`-p` flag) to avoid conflicts [tox.ini:9]()
- **Selective Testing**: Excludes the main regression test (`pefile_test.py`) from pytest runs to avoid duplication [tox.ini:9]()
- **Coverage Reporting**: Generates both human-readable and JSON coverage reports [tox.ini:14-16]()

Sources: [tox.ini:1-24]()

## Test Data Management

The framework manages test data through multiple mechanisms to balance comprehensiveness with repository size:

```mermaid
graph TB
    subgraph "Test Data Storage"
        ENCRYPTED["test_data.tar.bz2.enc<br/>Encrypted archive"]
        INLINE["Embedded test data<br/>PE_32, PE_64 bytearrays"]
        GENERATED["Generated control files<br/>*.dmp baselines"]
    end
    
    subgraph "Data Loading Strategy"
        DISCOVERY["File discovery via os.walk()"]
        FILTERING["Extension-based filtering"]
        EXCEPTION_HANDLING["Skip problematic files"]
    end
    
    subgraph "Security Considerations"
        ENCRYPTION["Encrypted malware samples"]
        ISOLATION["Test environment isolation"]
        CONTROLLED_ACCESS["Limited file permissions"]
    end
    
    ENCRYPTED --> DISCOVERY
    INLINE --> EXCEPTION_HANDLING
    DISCOVERY --> FILTERING
    FILTERING --> GENERATED
    
    ENCRYPTED --> ENCRYPTION
    ENCRYPTION --> ISOLATION
    ISOLATION --> CONTROLLED_ACCESS
```

The test data strategy includes:
- **Encrypted Archives**: Real-world PE samples stored encrypted to prevent accidental execution [tests/test_data.tar.bz2.enc:1]()
- **Embedded Test Cases**: Small synthetic PE binaries embedded directly in test code [tests/export_test.py:7-57]()
- **Dynamic Baselines**: Control files generated on first run and used for subsequent comparisons [tests/pefile_test.py:54-64]()
- **Exception Handling**: Automatic skipping of files that cannot be accessed or are intentionally corrupted [tests/pefile_test.py:34-37]()

Sources: [tests/pefile_test.py:9](), [tests/export_test.py:7-57](), [tests/test_data.tar.bz2.enc:1]()

---

# Page: CI/CD Pipeline and Automation

# CI/CD Pipeline and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)

</details>



This document covers the continuous integration and deployment pipeline for the pefile library, including automated testing, security scanning, and quality assurance workflows. The CI/CD system is built using GitHub Actions and provides comprehensive validation across multiple Python versions and operating systems.

For information about the testing framework itself, see [Testing Framework](#4.1). For development environment setup including local testing tools, see [Development Environment Setup](#4.3).

## Pipeline Overview

The pefile library uses a multi-stage CI/CD pipeline that validates code quality, runs comprehensive tests, and performs security analysis on every push and pull request. The pipeline is designed to ensure code reliability and security before any changes are merged.

```mermaid
flowchart TD
    PUSH["Push/PR Event"] --> TRIGGER["Workflow Triggers"]
    
    TRIGGER --> TESTS_WF["tests.yaml<br/>Main Testing Pipeline"]
    TRIGGER --> SCORECARD_WF["scorecards.yml<br/>Security Analysis"]
    TRIGGER --> CODEQL_WF["codeql.yml<br/>Code Analysis"]
    TRIGGER --> DEPENDENCY_WF["dependency-review.yml<br/>Dependency Review"]
    
    TESTS_WF --> MATRIX["Test Matrix<br/>OS × Python Versions"]
    TESTS_WF --> LINT["flake8 Linting"]
    TESTS_WF --> TOX_RUN["tox Execution"]
    TESTS_WF --> COVERAGE_JOB["Coverage Analysis"]
    
    MATRIX --> UBUNTU["ubuntu-latest"]
    MATRIX --> MACOS["macos-latest"] 
    MATRIX --> WINDOWS["windows-latest"]
    
    TOX_RUN --> PYTEST["pytest Test Runner"]
    PYTEST --> PEFILE_TESTS["pefile-tests Repository"]
    
    COVERAGE_JOB --> BADGE["Coverage Badge Generation"]
    COVERAGE_JOB --> ARTIFACTS["Coverage Artifacts"]
    
    SCORECARD_WF --> OSSF["OpenSSF Scorecard"]
    CODEQL_WF --> SARIF["SARIF Results"]
    DEPENDENCY_WF --> VULN_SCAN["Vulnerability Scanning"]
    
    OSSF --> SECURITY_DASH["Security Dashboard"]
    SARIF --> SECURITY_DASH
    VULN_SCAN --> SECURITY_DASH
```

**Sources:** [.github/workflows/tests.yaml:1-115](), [.github/workflows/scorecards.yml:1-77](), [.github/workflows/codeql.yml:1-79](), [.github/workflows/dependency-review.yml:1-28]()

## Main Testing Pipeline

The primary testing workflow is defined in `tests.yaml` and orchestrates comprehensive testing across multiple environments and platforms.

### Test Matrix Configuration

The testing pipeline uses a strategic matrix to validate compatibility across different environments:

| Component | Values |
|-----------|--------|
| **Operating Systems** | `ubuntu-latest`, `macos-latest`, `windows-latest` |
| **Python Versions** | `3.8`, `3.9`, `3.10`, `3.11`, `3.12`, `pypy3.9` |
| **Coverage Analysis** | Enabled for `ubuntu-latest` + `python 3.10` |

```mermaid
flowchart LR
    subgraph "Test Matrix Execution"
        STRATEGY["strategy.matrix"] --> OS_MATRIX["OS Matrix"]
        STRATEGY --> PY_MATRIX["Python Version Matrix"]
        
        OS_MATRIX --> UBUNTU["ubuntu-latest"]
        OS_MATRIX --> MACOS["macos-latest"]
        OS_MATRIX --> WINDOWS["windows-latest"]
        
        PY_MATRIX --> PY38["3.8"]
        PY_MATRIX --> PY39["3.9"]
        PY_MATRIX --> PY310["3.10"]
        PY_MATRIX --> PY311["3.11"]
        PY_MATRIX --> PY312["3.12"]
        PY_MATRIX --> PYPY["pypy3.9"]
        
        UBUNTU --> JOBS["18 Total Jobs"]
        MACOS --> JOBS
        WINDOWS --> JOBS
        
        PY310 --> COVERAGE["Coverage Analysis<br/>include.coverage: 1"]
    end
```

**Sources:** [.github/workflows/tests.yaml:10-28]()

### Workflow Steps and Tools

The testing workflow implements a comprehensive validation pipeline with the following key steps:

```mermaid
flowchart TD
    START["Workflow Start"] --> HARDEN["step-security/harden-runner<br/>Security Hardening"]
    HARDEN --> CHECKOUT["actions/checkout<br/>Code Checkout"]
    CHECKOUT --> PYTHON_SETUP["actions/setup-python<br/>Python Environment"]
    
    PYTHON_SETUP --> DEPS["Install Dependencies<br/>pip, flake8, tox, tox-gh-actions"]
    DEPS --> LINT_STEP["Lint with flake8"]
    LINT_STEP --> CLONE_TESTS["Clone pefile-tests<br/>External Test Repository"]
    
    LINT_STEP --> SYNTAX_CHECK["flake8 Syntax Check<br/>E9,F63,F7,F82"]
    LINT_STEP --> STYLE_CHECK["flake8 Style Check<br/>max-complexity=10<br/>max-line-length=127"]
    
    CLONE_TESTS --> TOX_EXEC["python -m tox<br/>Test Execution"]
    TOX_EXEC --> COVERAGE_UPLOAD["Upload Coverage Artifacts<br/>.coverage.*"]
    
    COVERAGE_UPLOAD --> COVERAGE_JOB["Coverage Job<br/>Process Results"]
    COVERAGE_JOB --> COMBINE["tox -e coverage<br/>Combine Coverage Data"]
    COMBINE --> BADGE_GEN["Generate Coverage Badge<br/>schneegans/dynamic-badges-action"]
```

**Sources:** [.github/workflows/tests.yaml:29-67](), [.github/workflows/tests.yaml:68-115]()

### External Test Data Integration

The pipeline integrates with an external test repository to access comprehensive test datasets:

- **Repository**: `erocarrera/pefile-tests`
- **Clone Location**: `./pefile-tests`
- **Integration Point**: [.github/workflows/tests.yaml:51-55]()

This separation allows the main repository to remain lightweight while providing access to extensive test data during CI execution.

## Security and Quality Workflows

The pefile library implements multiple security scanning and quality assurance workflows to maintain high security standards.

### OpenSSF Scorecard Analysis

The `scorecards.yml` workflow provides comprehensive security posture analysis:

```mermaid
flowchart TD
    SCORECARD_TRIGGER["Scorecard Triggers"] --> BRANCH_PROTECTION["branch_protection_rule"]
    SCORECARD_TRIGGER --> SCHEDULE["Cron Schedule<br/>20 7 * * 2"]
    SCORECARD_TRIGGER --> PUSH_MASTER["Push to master"]
    
    BRANCH_PROTECTION --> SCORECARD_JOB["Scorecard Analysis Job"]
    SCHEDULE --> SCORECARD_JOB
    PUSH_MASTER --> SCORECARD_JOB
    
    SCORECARD_JOB --> HARDEN_SEC["step-security/harden-runner"]
    HARDEN_SEC --> CHECKOUT_SEC["actions/checkout"]
    CHECKOUT_SEC --> OSSF_ACTION["ossf/scorecard-action"]
    
    OSSF_ACTION --> SARIF_OUTPUT["results.sarif<br/>SARIF Format Results"]
    SARIF_OUTPUT --> UPLOAD_ARTIFACT["Upload SARIF Artifact"]
    SARIF_OUTPUT --> CODE_SCANNING["Upload to Code Scanning<br/>github/codeql-action/upload-sarif"]
    
    OSSF_ACTION --> PUBLISH["publish_results: true<br/>OpenSSF REST API"]
```

**Sources:** [.github/workflows/scorecards.yml:6-16](), [.github/workflows/scorecards.yml:32-77]()

### CodeQL Security Analysis

The `codeql.yml` workflow performs static analysis for security vulnerabilities:

- **Trigger Events**: Push to master, pull requests, weekly schedule
- **Analysis Language**: Python
- **Schedule**: `0 0 * * 1` (Weekly on Monday)
- **Output Format**: SARIF results for security dashboard integration

**Sources:** [.github/workflows/codeql.yml:14-22](), [.github/workflows/codeql.yml:37-38]()

### Dependency Vulnerability Review

The `dependency-review.yml` workflow scans for vulnerable dependencies in pull requests:

- **Trigger**: Pull request events only
- **Action**: `actions/dependency-review-action`
- **Purpose**: Block PRs with known vulnerable packages

**Sources:** [.github/workflows/dependency-review.yml:10](), [.github/workflows/dependency-review.yml:27]()

## Coverage Reporting and Badges

The pipeline includes sophisticated coverage tracking and badge generation:

### Coverage Collection Process

```mermaid
flowchart LR
    TEST_EXECUTION["tox Test Execution<br/>Python 3.10 + ubuntu-latest"] --> COVERAGE_FILES[".coverage.* Files"]
    COVERAGE_FILES --> UPLOAD_ARTIFACT["Upload Coverage Artifacts<br/>name: covdata"]
    
    UPLOAD_ARTIFACT --> COVERAGE_JOB["Coverage Job<br/>Separate Workflow"]
    COVERAGE_JOB --> DOWNLOAD["Download Coverage Data"]
    DOWNLOAD --> COMBINE_TOX["tox -e coverage<br/>Combine Coverage Data"]
    
    COMBINE_TOX --> JSON_OUTPUT["coverage.json<br/>Coverage Report"]
    JSON_OUTPUT --> EXTRACT_TOTAL["Extract percent_covered_display"]
    EXTRACT_TOTAL --> ENV_VAR["GITHUB_ENV total variable"]
    ENV_VAR --> BADGE_API["schneegans/dynamic-badges-action"]
    
    BADGE_API --> GIST["Update Coverage Badge<br/>gistID: 2150adbc4ea8c61e381fdb9da0943723"]
```

**Sources:** [.github/workflows/tests.yaml:61-67](), [.github/workflows/tests.yaml:91-115]()

### Badge Configuration

The coverage badge uses the following configuration:
- **Color Range**: 50% (min) to 90% (max)
- **Storage**: GitHub Gist (`gistID: 2150adbc4ea8c61e381fdb9da0943723`)
- **Authentication**: `GIST_TOKEN` secret
- **Filename**: `covbadge.json`

## Security Hardening

All workflows implement security hardening measures through the `step-security/harden-runner` action:

- **Version**: `v2.7.0` (commit hash: `63c24ba6bd7ba022e95695ff85de572c04a18142`)
- **Policy**: `egress-policy: audit`
- **Purpose**: Monitor and audit network traffic during workflow execution

This hardening is consistently applied across all four workflows to maintain security standards.

**Sources:** [.github/workflows/tests.yaml:30-33](), [.github/workflows/scorecards.yml:33-36](), [.github/workflows/codeql.yml:43-46](), [.github/workflows/dependency-review.yml:19-22]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [tox.ini](tox.ini)

</details>



This document provides a comprehensive guide for setting up a development environment for the pefile library. It covers the required tools, configuration files, and best practices for contributing to the project.

For information about running the test suite, see [Testing Framework](#4.1). For details about the automated CI/CD pipeline, see [CI/CD Pipeline and Automation](#4.2). Security practices and vulnerability scanning are covered in [Security and Quality Assurance](#5).

## Prerequisites

The pefile library supports multiple Python versions and requires specific development tools for maintaining code quality and consistency.

### Python Version Support

The project supports the following Python versions as defined in the tox configuration:

| Python Version | Environment Name | Status |
|----------------|------------------|--------|
| Python 3.8     | `py38`          | Supported |
| Python 3.9     | `py39`          | Supported |
| Python 3.10    | `py310`         | Supported |
| Python 3.11    | `py311`         | Supported |
| Python 3.12    | `py312`         | Supported |

**Development Environment Tool Chain**
```mermaid
graph TD
    subgraph "Python Environment"
        PYTHON["Python 3.8-3.12"]
        VENV["Virtual Environment"]
    end
    
    subgraph "Testing Tools"
        TOX["tox"]
        PYTEST["pytest"]
        COVERAGE["coverage"]
    end
    
    subgraph "Code Quality Tools"
        PRECOMMIT["pre-commit"]
        GITLEAKS["gitleaks"]
        PYLINT["pylint"]
        HOOKS["pre-commit-hooks"]
    end
    
    subgraph "Configuration Files"
        TOX_INI["tox.ini"]
        PRECOMMIT_YAML[".pre-commit-config.yaml"]
        GITIGNORE[".gitignore"]
    end
    
    PYTHON --> VENV
    VENV --> TOX
    TOX --> PYTEST
    TOX --> COVERAGE
    TOX_INI -.-> TOX
    
    PRECOMMIT --> GITLEAKS
    PRECOMMIT --> PYLINT  
    PRECOMMIT --> HOOKS
    PRECOMMIT_YAML -.-> PRECOMMIT
    
    GITIGNORE -.-> VENV
```

Sources: [tox.ini:1-24](), [.pre-commit-config.yaml:1-15](), [.gitignore:1-28]()

## Environment Setup Process

### 1. Repository Setup

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/erocarrera/pefile.git
cd pefile
```

### 2. Virtual Environment Creation

Create and activate a Python virtual environment. The `.gitignore` configuration excludes common virtual environment directory patterns:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Development Dependencies Installation

Install the core development tools:

```bash
pip install tox pre-commit
```

## Testing Configuration

The testing environment is managed through `tox`, which provides isolated testing across multiple Python versions.

### Tox Environment Configuration

The `tox` configuration defines several testing environments:

| Environment | Purpose | Base Python | Dependencies |
|-------------|---------|-------------|--------------|
| `py38-py312` | Unit testing | Respective version | `pytest`, `coverage` |
| `coverage` | Coverage reporting | Python 3.10 | `coverage` |

**Tox Testing Workflow**
```mermaid
graph LR
    subgraph "Tox Environments"
        PY38["py38"]
        PY39["py39"] 
        PY310["py310"]
        PY311["py311"]
        PY312["py312"]
        COV["coverage"]
    end
    
    subgraph "Test Execution"
        PYTEST_CMD["pytest --ignore=./tests/pefile_test.py"]
        COV_RUN["coverage run -p -m pytest"]
        COV_COMBINE["coverage combine"]
        COV_REPORT["coverage report -m --skip-covered"]
        COV_JSON["coverage json"]
    end
    
    PY38 --> COV_RUN
    PY39 --> COV_RUN
    PY310 --> COV_RUN
    PY311 --> COV_RUN
    PY312 --> COV_RUN
    
    COV_RUN --> PYTEST_CMD
    COV --> COV_COMBINE
    COV_COMBINE --> COV_REPORT
    COV_REPORT --> COV_JSON
```

Sources: [tox.ini:4-16]()

### Running Tests

Execute tests across all environments:
```bash
tox
```

Run tests for a specific Python version:
```bash
tox -e py310
```

Generate coverage reports:
```bash
tox -e coverage
```

Sources: [tox.ini:8-9](), [tox.ini:11-16]()

## Code Quality Tools

### Pre-commit Hook Configuration

The project uses `pre-commit` to enforce code quality standards before commits. The configuration includes multiple validation tools:

| Tool | Repository | Version | Purpose |
|------|------------|---------|---------|
| `gitleaks` | `gitleaks/gitleaks` | `v8.16.3` | Secret detection |
| `pre-commit-hooks` | `pre-commit/pre-commit-hooks` | `v4.4.0` | File formatting |
| `pylint` | `pylint-dev/pylint` | `v2.17.2` | Static analysis |

**Pre-commit Hook Chain**
```mermaid
graph TD
    subgraph "Pre-commit Hooks"
        GITLEAKS["gitleaks"]
        EOF["end-of-file-fixer"]
        TRAILING["trailing-whitespace"]
        PYLINT["pylint"]
    end
    
    subgraph "Code Changes"
        COMMIT["git commit"]
        FILES["Modified Files"]
    end
    
    subgraph "Validation Results"
        PASS["✓ Commit Allowed"]
        FAIL["✗ Commit Blocked"]
    end
    
    COMMIT --> FILES
    FILES --> GITLEAKS
    FILES --> EOF
    FILES --> TRAILING
    FILES --> PYLINT
    
    GITLEAKS --> PASS
    GITLEAKS --> FAIL
    EOF --> PASS
    EOF --> FAIL
    TRAILING --> PASS
    TRAILING --> FAIL
    PYLINT --> PASS
    PYLINT --> FAIL
```

Sources: [.pre-commit-config.yaml:1-15]()

### Installing Pre-commit Hooks

Install the pre-commit hooks:
```bash
pre-commit install
```

Run hooks manually on all files:
```bash
pre-commit run --all-files
```

Sources: [.pre-commit-config.yaml:4-5](), [.pre-commit-config.yaml:8-14]()

## Development File Exclusions

The `.gitignore` configuration excludes development artifacts and temporary files:

### Build and Distribution Artifacts
- `*.pyc`, `*.pyo` - Compiled Python files
- `__pycache__/` - Python cache directories  
- `/build`, `/dist` - Distribution directories
- `/pefile.egg-info` - Package metadata
- `/.tox` - Tox environments

### Development Environment Files
- `venv*` - Virtual environment directories
- `.vscode/*` - VS Code settings
- `pefile.code-workspace` - VS Code workspace
- `.DS_Store` - macOS system files

### Testing and Coverage
- `.coverage` - Coverage data files
- `tests/test_files/*` - Test file artifacts

Sources: [.gitignore:3-27]()

## IDE and Editor Configuration

### Recommended IDE Settings

The project excludes common IDE configuration directories but maintains consistency through code quality tools:

- **VS Code**: Configuration excluded via `.vscode/*` pattern
- **General**: Workspace files like `pefile.code-workspace` are ignored
- **Jupyter**: Notebook files and checkpoints are excluded

### Code Style Enforcement

Code style is enforced through the pre-commit hooks rather than IDE-specific configuration:
- `pylint` for static analysis and code style
- `trailing-whitespace` hook for consistent line endings
- `end-of-file-fixer` for proper file termination

Sources: [.gitignore:24-27](), [.pre-commit-config.yaml:9-14]()

## Best Practices

### Development Workflow

1. **Environment Isolation**: Always use virtual environments to avoid dependency conflicts
2. **Pre-commit Validation**: Install and use pre-commit hooks to catch issues early  
3. **Multi-version Testing**: Use `tox` to test across all supported Python versions
4. **Coverage Monitoring**: Run coverage reports to ensure adequate test coverage

### GitHub Actions Integration

The `tox` configuration includes GitHub Actions mapping for automated testing:
```
[gh-actions]
python =
    3.8: py38
    3.9: py39
    3.10: py310
    3.11: py311
    3.12: py312
```

This ensures that the same environments used locally are replicated in the CI/CD pipeline.

Sources: [tox.ini:18-24]()

---

# Page: Security and Quality Assurance

# Security and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



This page documents the security practices, vulnerability scanning systems, and code quality measures implemented in the pefile library. The security infrastructure encompasses automated scanning workflows, dependency monitoring, static analysis, and pre-commit quality gates.

For information about the broader testing framework, see [Testing Framework](#4.1). For details about the CI/CD pipeline implementation, see [CI/CD Pipeline and Automation](#4.2).

## Security Scanning Infrastructure

The pefile library implements a comprehensive security scanning infrastructure through GitHub Actions workflows that provide continuous monitoring for vulnerabilities, supply chain security, and code quality issues.

### OpenSSF Scorecard Analysis

The repository uses OpenSSF Scorecard to assess supply chain security posture through automated analysis of security practices and configurations.

```mermaid
graph TB
    subgraph "Scorecard Workflow"
        SCORECARD_TRIGGER["scorecards.yml:12-15<br/>Triggers"]
        HARDEN_RUNNER["step-security/harden-runner@63c24ba6bd7ba022e95695ff85de572c04a18142<br/>Runtime Hardening"]
        CHECKOUT["actions/checkout@b4ffde65f46336ab88eb53be808477a3936bae11<br/>Code Checkout"]
        SCORECARD_ACTION["ossf/scorecard-action@0864cf19026789058feabb7e87baa5f140aac736<br/>Security Analysis"]
        UPLOAD_ARTIFACT["actions/upload-artifact@1746f4ab65b179e0ea60a494b83293b640dd5bba<br/>SARIF Upload"]
        UPLOAD_SARIF["github/codeql-action/upload-sarif@e949a1676c32f4c215780f7429eb9f00ff18b225<br/>Code Scanning Dashboard"]
    end
    
    subgraph "Trigger Events"
        SCHEDULE["Cron: '20 7 * * 2'<br/>Weekly Tuesday"]
        PUSH_MASTER["Push to master branch"]
        BRANCH_PROTECTION["Branch protection rule changes"]
    end
    
    subgraph "Output Artifacts"
        SARIF_FILE["results.sarif<br/>Security Analysis Results"]
        BADGE["OpenSSF Scorecard Badge"]
        DASHBOARD["GitHub Security Dashboard"]
    end
    
    SCHEDULE --> SCORECARD_TRIGGER
    PUSH_MASTER --> SCORECARD_TRIGGER
    BRANCH_PROTECTION --> SCORECARD_TRIGGER
    
    SCORECARD_TRIGGER --> HARDEN_RUNNER
    HARDEN_RUNNER --> CHECKOUT
    CHECKOUT --> SCORECARD_ACTION
    SCORECARD_ACTION --> UPLOAD_ARTIFACT
    SCORECARD_ACTION --> UPLOAD_SARIF
    
    SCORECARD_ACTION --> SARIF_FILE
    SCORECARD_ACTION --> BADGE
    UPLOAD_SARIF --> DASHBOARD
```

The workflow configuration uses pinned action versions with SHA hashes for supply chain security and implements egress policy auditing through the `step-security/harden-runner` action.

Sources: [.github/workflows/scorecards.yml:1-77]()

### CodeQL Static Analysis

CodeQL provides automated vulnerability detection through semantic code analysis, scanning the Python codebase for security issues and code quality problems.

```mermaid
graph TB
    subgraph "CodeQL Workflow"
        CODEQL_TRIGGER["codeql.yml:14-21<br/>Trigger Events"]
        CODEQL_HARDEN["step-security/harden-runner<br/>Runtime Hardening"]
        CODEQL_CHECKOUT["actions/checkout@f43a0e5ff2bd294095638e18286ca9a3d1956744<br/>Repository Checkout"]
        CODEQL_INIT["github/codeql-action/init@e949a1676c32f4c215780f7429eb9f00ff18b225<br/>CodeQL Initialization"]
        CODEQL_AUTOBUILD["github/codeql-action/autobuild<br/>Automatic Build"]
        CODEQL_ANALYZE["github/codeql-action/analyze<br/>Security Analysis"]
    end
    
    subgraph "Analysis Configuration"
        PYTHON_MATRIX["Language Matrix: python"]
        ANALYSIS_CATEGORY["Category: /language:python"]
    end
    
    subgraph "Security Outputs"
        SECURITY_EVENTS["Security Events"]
        CODE_SCANNING["Code Scanning Dashboard"]
        VULNERABILITY_ALERTS["Vulnerability Alerts"]
    end
    
    CODEQL_TRIGGER --> CODEQL_HARDEN
    CODEQL_HARDEN --> CODEQL_CHECKOUT
    CODEQL_CHECKOUT --> CODEQL_INIT
    CODEQL_INIT --> CODEQL_AUTOBUILD
    CODEQL_AUTOBUILD --> CODEQL_ANALYZE
    
    PYTHON_MATRIX --> CODEQL_INIT
    ANALYSIS_CATEGORY --> CODEQL_ANALYZE
    
    CODEQL_ANALYZE --> SECURITY_EVENTS
    CODEQL_ANALYZE --> CODE_SCANNING
    CODEQL_ANALYZE --> VULNERABILITY_ALERTS
```

The CodeQL workflow runs on push to master, pull requests, and weekly scheduled scans, providing continuous monitoring for security vulnerabilities in the codebase.

Sources: [.github/workflows/codeql.yml:1-79]()

### Dependency Vulnerability Scanning

The dependency review system automatically scans package dependencies for known vulnerabilities during pull request reviews, preventing the introduction of vulnerable packages.

| Component | Action | Version | Purpose |
|-----------|--------|---------|---------|
| Dependency Review | `actions/dependency-review-action` | `@0efb1d1d84fc9633afcdaad14c485cbbc90ef46c` | Vulnerability scanning |
| Runner Hardening | `step-security/harden-runner` | `@63c24ba6bd7ba022e95695ff85de572c04a18142` | Runtime security |
| Repository Checkout | `actions/checkout` | `@f43a0e5ff2bd294095638e18286ca9a3d1956744` | Code access |

Sources: [.github/workflows/dependency-review.yml:1-28]()

## Code Quality Assurance

The repository implements multi-layered code quality assurance through pre-commit hooks and automated analysis tools that enforce coding standards and detect potential security issues.

### Pre-commit Hook Configuration

```mermaid
graph TB
    subgraph "Pre-commit Hooks System"
        PRECOMMIT_CONFIG[".pre-commit-config.yaml<br/>Hook Configuration"]
        GITLEAKS_REPO["gitleaks/gitleaks@v8.16.3<br/>Secret Detection Repository"]
        PRECOMMIT_REPO["pre-commit/pre-commit-hooks@v4.4.0<br/>Standard Hooks Repository"]
        PYLINT_REPO["pylint-dev/pylint@v2.17.2<br/>Code Analysis Repository"]
    end
    
    subgraph "Security Hooks"
        GITLEAKS_HOOK["gitleaks hook<br/>Secret Detection"]
    end
    
    subgraph "Code Quality Hooks"
        EOF_FIXER["end-of-file-fixer<br/>File Format Consistency"]
        WHITESPACE["trailing-whitespace<br/>Whitespace Cleanup"]
        PYLINT_HOOK["pylint hook<br/>Static Code Analysis"]
    end
    
    subgraph "Development Workflow"
        GIT_COMMIT["git commit"]
        HOOK_EXECUTION["Pre-commit Hook Execution"]
        COMMIT_BLOCKED["Commit Blocked on Failure"]
        COMMIT_SUCCESS["Commit Successful"]
    end
    
    PRECOMMIT_CONFIG --> GITLEAKS_REPO
    PRECOMMIT_CONFIG --> PRECOMMIT_REPO
    PRECOMMIT_CONFIG --> PYLINT_REPO
    
    GITLEAKS_REPO --> GITLEAKS_HOOK
    PRECOMMIT_REPO --> EOF_FIXER
    PRECOMMIT_REPO --> WHITESPACE
    PYLINT_REPO --> PYLINT_HOOK
    
    GIT_COMMIT --> HOOK_EXECUTION
    HOOK_EXECUTION --> GITLEAKS_HOOK
    HOOK_EXECUTION --> EOF_FIXER
    HOOK_EXECUTION --> WHITESPACE
    HOOK_EXECUTION --> PYLINT_HOOK
    
    GITLEAKS_HOOK --> COMMIT_BLOCKED
    PYLINT_HOOK --> COMMIT_BLOCKED
    HOOK_EXECUTION --> COMMIT_SUCCESS
```

The pre-commit configuration implements three categories of quality gates:

**Security Scanning:**
- `gitleaks` hook from `gitleaks/gitleaks@v8.16.3` prevents commit of secrets and sensitive data

**Code Formatting:**
- `end-of-file-fixer` ensures consistent file endings
- `trailing-whitespace` removes unnecessary whitespace

**Static Analysis:**
- `pylint` hook from `pylint-dev/pylint@v2.17.2` performs comprehensive code quality analysis

Sources: [.pre-commit-config.yaml:1-15]()

## Security Hardening Practices

The project implements security hardening through consistent use of hardened runners and pinned action versions across all workflows.

### Runner Hardening Implementation

All GitHub Actions workflows use the `step-security/harden-runner` action to implement runtime security controls:

```yaml
# Configuration pattern used across workflows
- name: Harden Runner
  uses: step-security/harden-runner@63c24ba6bd7ba022e95695ff85de572c04a18142
  with:
    egress-policy: audit
```

This configuration enables:
- **Egress Policy Auditing**: Monitors and logs all outbound network connections
- **Runtime Attack Detection**: Identifies suspicious activity during workflow execution
- **Supply Chain Monitoring**: Tracks dependencies and external resource access

### Action Version Pinning

All external GitHub Actions are pinned to specific SHA hashes rather than tags to prevent supply chain attacks:

| Workflow | Action | Pinned SHA |
|----------|--------|------------|
| Scorecard | `actions/checkout` | `@b4ffde65f46336ab88eb53be808477a3936bae11` |
| Scorecard | `ossf/scorecard-action` | `@0864cf19026789058feabb7e87baa5f140aac736` |
| CodeQL | `github/codeql-action/init` | `@e949a1676c32f4c215780f7429eb9f00ff18b225` |
| Dependency Review | `actions/dependency-review-action` | `@0efb1d1d84fc9633afcdaad14c485cbbc90ef46c` |

### Permission Management

Workflows implement the principle of least privilege through minimal permission grants:

```yaml
# Default restrictive permissions
permissions: read-all

# Job-specific elevated permissions only where required
permissions:
  security-events: write    # For uploading security scan results
  id-token: write          # For badge publishing
  contents: read           # For repository access
  actions: read            # For workflow access
```

Sources: [.github/workflows/scorecards.yml:17-30](), [.github/workflows/codeql.yml:23-33](), [.github/workflows/dependency-review.yml:12-13]()

## Integration with Development Workflow

The security and quality assurance systems integrate seamlessly into the development workflow through automated triggers and blocking mechanisms that ensure code quality without hindering productivity.

### Automated Trigger Matrix

| Security Check | Push to Master | Pull Request | Schedule | Branch Protection |
|----------------|----------------|--------------|----------|-------------------|
| OpenSSF Scorecard | ✓ | ✗ | ✓ (Weekly Tuesday) | ✓ |
| CodeQL Analysis | ✓ | ✓ | ✓ (Weekly Monday) | ✗ |
| Dependency Review | ✗ | ✓ | ✗ | ✗ |
| Pre-commit Hooks | ✓ (Local) | ✓ (Local) | ✗ | ✗ |

### Quality Gate Enforcement

The security and quality systems enforce gates at multiple points in the development lifecycle:

1. **Pre-commit Level**: Local hooks prevent commits containing secrets or quality issues
2. **Pull Request Level**: Dependency scanning blocks merges with vulnerable dependencies
3. **Main Branch Level**: Continuous monitoring through scheduled scans and push triggers
4. **Release Level**: Comprehensive security posture assessment through OpenSSF Scorecard

Sources: [.github/workflows/scorecards.yml:6-15](), [.github/workflows/codeql.yml:14-21](), [.github/workflows/dependency-review.yml:10]()

---

# Page: Package Distribution and Maintenance

# Package Distribution and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [setup.py](setup.py)

</details>



This document covers the package distribution configuration, licensing, and maintenance processes for the pefile library. It explains how the package is structured for distribution, how version management works, and the various metadata files that support proper attribution and citation.

For information about the testing and CI/CD infrastructure that supports package quality, see [CI/CD Pipeline and Automation](#4.2). For development environment setup, see [Development Environment Setup](#4.3).

## Package Configuration

The pefile library uses setuptools for package distribution, configured through [setup.py:1-81](). The configuration dynamically extracts metadata from the main module to avoid circular imports and ensure consistency.

### Dynamic Metadata Extraction

The package configuration uses AST parsing to extract metadata from the main `pefile.py` module without importing it:

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `_read_doc()` | Extracts docstring for long description | [setup.py:16-23]() |
| `_read_attr()` | Extracts version, author, contact info | [setup.py:26-37]() |

This approach prevents import-time dependencies and ensures the setup process remains lightweight.

**Package Structure Diagram**
```mermaid
graph TB
    subgraph "Package Distribution"
        SETUP["setup.py"]
        MANIFEST["MANIFEST.in"]
        LICENSE["LICENSE"]
        CITATION["CITATION.cff"]
    end
    
    subgraph "Core Modules"
        PEFILE["pefile.py"]
        PEUTILS["peutils.py"]
    end
    
    subgraph "Ordinal Lookup Package"
        ORDLOOKUP_PKG["ordlookup/"]
        WS2_32["ordlookup/ws2_32.py"]
        OLEAUT32["ordlookup/oleaut32.py"]
        WSOCK32["ordlookup/wsock32.py"]
    end
    
    subgraph "Excluded from Distribution"
        TESTS["tests/"]
        README["README.md"]
        REQUIREMENTS["requirements.txt"]
        RUN_TESTS["run_tests.py"]
    end
    
    SETUP -->|"reads metadata"| PEFILE
    SETUP -->|"includes py_modules"| PEFILE
    SETUP -->|"includes py_modules"| PEUTILS
    SETUP -->|"includes packages"| ORDLOOKUP_PKG
    MANIFEST -->|"recursive-include"| ORDLOOKUP_PKG
    MANIFEST -->|"exclude"| README
    MANIFEST -->|"exclude"| REQUIREMENTS
    MANIFEST -->|"exclude"| RUN_TESTS
    MANIFEST -->|"prune"| TESTS
```

Sources: [setup.py:1-81](), [MANIFEST.in:1-8]()

### Setup Configuration Details

The setuptools configuration specifies the following key parameters:

| Parameter | Value/Source | Description |
|-----------|--------------|-------------|
| `name` | "pefile" | Package name on PyPI |
| `version` | `_read_attr("__version__")` | Extracted from pefile.py |
| `author` | `_read_attr("__author__")` | Extracted from pefile.py |
| `author_email` | `_read_attr("__contact__")` | Extracted from pefile.py |
| `py_modules` | ["pefile", "peutils"] | Top-level modules |
| `packages` | ["ordlookup"] | Sub-packages |
| `python_requires` | ">=3.6.0" | Minimum Python version |
| `install_requires` | [] | No external dependencies |

Sources: [setup.py:56-81]()

### Custom Test Command

The package includes a custom test command class that integrates with setuptools:

```python
class TestCommand(Command):
    def run(self):
        test_suite = TestLoader().discover("./tests", pattern="*_test.py")
        test_results = TextTestRunner(verbosity=2).run(test_suite)
```

This allows running tests via `python setup.py test`, discovering all test files matching the pattern `*_test.py` in the tests directory.

Sources: [setup.py:40-54]()

## File Distribution Rules

The [MANIFEST.in:1-8]() file controls which files are included or excluded from the source distribution:

**Distribution Rules Diagram**
```mermaid
graph LR
    subgraph "Include Rules"
        INCLUDE_PY["include *.py"]
        INCLUDE_LICENSE["include LICENSE"]
        RECURSIVE_ORDLOOKUP["recursive-include ordlookup *.py"]
    end
    
    subgraph "Exclude Rules"
        EXCLUDE_RUN_TESTS["exclude run_tests.py"]
        EXCLUDE_REQUIREMENTS["exclude requirements.txt"]
        EXCLUDE_README["exclude README.md"]
        PRUNE_TESTS["prune tests"]
    end
    
    subgraph "Result: Distribution Contents"
        DIST_PEFILE["pefile.py"]
        DIST_PEUTILS["peutils.py"]
        DIST_LICENSE["LICENSE"]
        DIST_ORDLOOKUP["ordlookup/*.py"]
    end
    
    INCLUDE_PY --> DIST_PEFILE
    INCLUDE_PY --> DIST_PEUTILS
    INCLUDE_LICENSE --> DIST_LICENSE
    RECURSIVE_ORDLOOKUP --> DIST_ORDLOOKUP
```

Sources: [MANIFEST.in:1-8]()

The manifest ensures that:
- All Python files in the root directory are included
- The LICENSE file is included for legal compliance
- All ordinal lookup modules are recursively included
- Development and testing files are excluded from distribution
- Documentation files are excluded (assumed to be available online)

## Licensing

The pefile library is distributed under the MIT License, as specified in [LICENSE:1-22](). The license provides:

| Permission | Restriction | Condition |
|------------|-------------|-----------|
| Commercial use | None | Include copyright notice |
| Modification | None | Include license text |
| Distribution | None | No warranty provided |
| Private use | None | |

The MIT license is also referenced in the setup configuration [setup.py:80]() and citation metadata [CITATION.cff:8]().

Sources: [LICENSE:1-22](), [setup.py:80](), [CITATION.cff:8]()

## Citation and Academic Metadata

The [CITATION.cff:1-13]() file provides structured citation metadata in Citation File Format (CFF) for academic use:

**Citation Metadata Structure**
```mermaid
graph TB
    subgraph "Citation File Format Metadata"
        CFF_VERSION["cff-version: 1.2.0"]
        TITLE["title: pefile"]
        VERSION["version: 2024.8.26"]
        RELEASE_DATE["date-released: 2024-08-26"]
    end
    
    subgraph "Author Information"
        FAMILY_NAME["family-names: Carrera Ventura"]
        GIVEN_NAME["given-names: Ero"]
        ORCID["orcid: https://orcid.org/0000-0002-9549-9291"]
    end
    
    subgraph "Repository and License"
        REPO_CODE["repository-code: github.com/erocarrera/pefile"]
        LICENSE_CFF["license: MIT"]
        ABSTRACT["abstract: Python module to read and work with PE files"]
    end
    
    CFF_VERSION --> TITLE
    TITLE --> VERSION
    VERSION --> RELEASE_DATE
    FAMILY_NAME --> GIVEN_NAME
    GIVEN_NAME --> ORCID
    REPO_CODE --> LICENSE_CFF
    LICENSE_CFF --> ABSTRACT
```

Sources: [CITATION.cff:1-13]()

The CFF file enables automatic citation generation in academic tools and provides structured metadata for research attribution.

## Version Management

Version information is managed centrally in the main `pefile.py` module and extracted during package build:

1. **Version Definition**: The version is defined as `__version__` in [pefile.py]()
2. **Version Extraction**: [setup.py:26-37]() uses regex parsing to extract the version
3. **Citation Sync**: [CITATION.cff:12]() must be manually synchronized with releases
4. **Download URL**: [setup.py:63]() includes a versioned download URL for GitHub releases

**Version Management Workflow**
```mermaid
graph TD
    PEFILE_VERSION["__version__ in pefile.py"]
    SETUP_EXTRACT["_read_attr() in setup.py"]
    CITATION_MANUAL["Manual update in CITATION.cff"]
    DOWNLOAD_URL["download_url in setup.py"]
    GITHUB_RELEASE["GitHub Release Tag"]
    
    PEFILE_VERSION -->|"extracted by"| SETUP_EXTRACT
    PEFILE_VERSION -.->|"manually sync"| CITATION_MANUAL
    PEFILE_VERSION -.->|"manually sync"| DOWNLOAD_URL
    GITHUB_RELEASE -->|"must match"| DOWNLOAD_URL
    GITHUB_RELEASE -.->|"should match"| CITATION_MANUAL
```

Sources: [setup.py:58](), [setup.py:63](), [CITATION.cff:12]()

## Distribution Workflow

The package distribution process involves several coordinated steps:

1. **Development**: Code changes in core modules
2. **Version Update**: Update `__version__` in pefile.py
3. **Metadata Sync**: Update CITATION.cff and setup.py download URL
4. **Package Build**: setuptools reads configuration and creates distribution
5. **Upload**: Distribution uploaded to PyPI
6. **GitHub Release**: Tagged release created with matching version

Sources: [setup.py:1-81](), [CITATION.cff:1-13](), [MANIFEST.in:1-8]()