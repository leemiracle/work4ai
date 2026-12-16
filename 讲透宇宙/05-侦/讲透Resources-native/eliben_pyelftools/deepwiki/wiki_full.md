# Page: pyelftools Overview

# pyelftools Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGES](CHANGES)
- [MANIFEST.in](MANIFEST.in)
- [README.rst](README.rst)
- [TODO](TODO)
- [doc/hacking-guide.rst](doc/hacking-guide.rst)
- [doc/user-guide.rst](doc/user-guide.rst)
- [elftools/__init__.py](elftools/__init__.py)
- [elftools/py.typed](elftools/py.typed)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of pyelftools, a pure-Python library for parsing and analyzing ELF (Executable and Linkable Format) files and DWARF debugging information. It covers the library's purpose, architecture, installation methods, and main components.

For detailed information about specific subsystems, see [Core Architecture](#2), [Command Line Tools](#3), [ELF Processing Details](#4), [DWARF Processing Details](#5), and [Usage Examples](#6).

## Purpose and Scope

pyelftools is designed to provide comprehensive ELF and DWARF parsing capabilities without requiring any external dependencies beyond Python itself. The library serves multiple audiences: developers needing programmatic access to binary file internals, researchers analyzing executable formats, and users requiring alternatives to GNU binutils tools.

**Sources:** [README.rst:9-12](), [pyproject.toml:23]()

## Installation and Requirements

### Python Version Requirements

pyelftools requires Python 3.9 or newer, with official support following the Python version lifecycle. Python 2 support was officially dropped in version 0.30.

**Sources:** [pyproject.toml:16](), [CHANGES:10]()

### Installation Methods

| Method | Command | Use Case |
|--------|---------|----------|
| PyPI | `pip install pyelftools` | Standard installation |
| Source | `python setup.py install` | Development or custom builds |
| Direct Usage | Adjust `PYTHONPATH` | No installation required |

The library has no external dependencies, making it suitable for environments where installing additional packages is restricted.

**Sources:** [README.rst:25-42]()

## Overall Architecture

The following diagram shows the high-level system architecture and component relationships:

**pyelftools System Architecture**

```mermaid
graph TB
    subgraph UserInterfaces["User Interfaces"]
        CLI["scripts/readelf.py<br/>Command Line Interface"]
        Examples["examples/<br/>Usage Examples"]
        DirectAPI["Direct Python API<br/>import elftools"]
    end
    
    subgraph CoreLibrary["Core Library - elftools"]
        ELFCore["elftools.elf<br/>ELF Processing Core<br/>elffile.ELFFile"]
        DWARFCore["elftools.dwarf<br/>DWARF Processing Core<br/>dwarfinfo.DWARFInfo"]
        CommonUtils["elftools.common<br/>Shared Utilities"]
        ConstructLib["elftools.construct<br/>Binary Parsing Framework"]
    end
    
    subgraph TestingInfra["Testing Infrastructure"]
        ReadElfTests["test/run_readelf_tests.py<br/>GNU readelf Comparison"]
        DwarfTests["test/run_dwarfdump_tests.py<br/>llvm-dwarfdump Comparison"]
        UnitTests["test/run_all_unittests.py<br/>Unit Test Suite"]
        ExampleTests["test/run_examples_test.py<br/>Example Validation"]
    end
    
    CLI --> ELFCore
    CLI --> DWARFCore
    Examples --> ELFCore
    Examples --> DWARFCore
    DirectAPI --> ELFCore
    DirectAPI --> DWARFCore
    
    ELFCore --> CommonUtils
    DWARFCore --> CommonUtils
    ELFCore --> ConstructLib
    DWARFCore --> ConstructLib
    
    ReadElfTests --> CLI
    UnitTests --> ELFCore
    UnitTests --> DWARFCore
    ExampleTests --> Examples
```

**Sources:** [pyproject.toml:49-57](), [README.rst:47-49](), [doc/user-guide.rst:26-32]()

## Main Entry Points

### ELFFile Class

The primary entry point for ELF analysis is the `ELFFile` class, which accepts any stream-like Python object and performs initial ELF validation and parsing.

```python
from elftools.elf.elffile import ELFFile

with open('binary.elf', 'rb') as f:
    elffile = ELFFile(f)
```

**Sources:** [doc/user-guide.rst:84](), [elftools/elf/elffile.py]()

### DWARFInfo Context

DWARF debugging information is accessed through the `DWARFInfo` class, typically obtained via the `ELFFile.get_dwarf_info()` method.

```python
if elffile.has_dwarf_info():
    dwarfinfo = elffile.get_dwarf_info()
```

**Sources:** [doc/user-guide.rst:110-112](), [elftools/dwarf/dwarfinfo.py]()

## Package Structure

**pyelftools Package Organization**

```mermaid
graph TB
    subgraph RootPackage["elftools"]
        Init["__init__.py<br/>Version: 0.32"]
    end
    
    subgraph ELFProcessing["elftools.elf"]
        ELFFile["elffile.py<br/>ELFFile class"]
        ELFStructs["structs.py<br/>Binary structures"]
        ELFEnums["enums.py<br/>Constants"]
        Sections["sections.py<br/>Section classes"]
        Segments["segments.py<br/>Segment classes"]
        Dynamic["dynamic.py<br/>Dynamic linking"]
        Relocations["relocation.py<br/>Relocations"]
        Notes["notes.py<br/>Note sections"]
    end
    
    subgraph DWARFProcessing["elftools.dwarf"]
        DWARFInfo["dwarfinfo.py<br/>DWARFInfo class"]
        DWARFStructs["structs.py<br/>DWARF structures"]
        CompileUnit["compileunit.py<br/>Compilation units"]
        DIE["die.py<br/>Debug info entries"]
        LineProgram["lineprogram.py<br/>Line programs"]
        CallFrame["callframe.py<br/>Call frame info"]
        LocationLists["locationlists.py<br/>Location lists"]
        Expressions["dwarf_expr.py<br/>Expression parser"]
    end
    
    subgraph SharedComponents["Shared Components"]
        Common["elftools.common<br/>Utilities"]
        Construct["elftools.construct<br/>Binary parsing"]
        EHABI["elftools.ehabi<br/>ARM unwind info"]
    end
    
    RootPackage --> ELFProcessing
    RootPackage --> DWARFProcessing
    RootPackage --> SharedComponents
    
    ELFFile --> ELFStructs
    ELFFile --> Sections
    ELFFile --> Segments
    DWARFInfo --> CompileUnit
    DWARFInfo --> DIE
    CompileUnit --> DIE
```

**Sources:** [pyproject.toml:49-57](), [doc/user-guide.rst:28-32](), [elftools/__init__.py:7]()

## Command Line Interface

pyelftools includes a comprehensive command-line interface that mimics GNU binutils functionality:

| Script | Purpose | GNU Equivalent |
|--------|---------|----------------|
| `scripts/readelf.py` | ELF file analysis | `readelf` |
| `scripts/dwarfdump.py` | DWARF debug info dumping | `llvm-dwarfdump` |

These tools serve as both functional utilities and demonstration of the library's capabilities.

**Sources:** [pyproject.toml:58-60](), [doc/user-guide.rst:58-64]()

## API Levels

pyelftools provides two complementary API approaches:

### High-Level API
- Object-oriented classes with methods and attributes
- Automatic parsing and interpretation of structures
- Pythonic interfaces for complex operations

### Low-Level API  
- Direct access to parsed binary structures
- Container objects with dictionary-like access
- Fine-grained control over parsing details

Most users should start with the high-level API and only use low-level interfaces when specific control is needed.

**Sources:** [doc/user-guide.rst:76-79](), [doc/user-guide.rst:100-106]()

## Testing and Quality Assurance

pyelftools maintains high reliability through comprehensive testing:

**Testing Architecture Overview**

```mermaid
graph TB
    subgraph ComparisonTesting["Comparison Testing"]
        ReadElfComp["run_readelf_tests.py<br/>vs GNU readelf"]
        DwarfComp["run_dwarfdump_tests.py<br/>vs llvm-dwarfdump"]
    end
    
    subgraph UnitTesting["Unit Testing"]
        AllUnits["run_all_unittests.py<br/>Test runner"]
        SpecificUnits["test_*.py<br/>Component tests"]
    end
    
    subgraph ValidationTesting["Validation Testing"]
        ExampleValidation["run_examples_test.py<br/>Example output verification"]
        ReferenceOutputs["Reference outputs<br/>Expected results"]
    end
    
    subgraph ContinuousIntegration["CI/CD"]
        GitHubActions[".github/workflows/ci.yml<br/>Automated testing"]
        MultiVersion["Python 3.9+<br/>Cross-version testing"]
    end
    
    ReadElfComp --> AllUnits
    DwarfComp --> AllUnits
    ExampleValidation --> ReferenceOutputs
    GitHubActions --> ReadElfComp
    GitHubActions --> UnitTesting
    GitHubActions --> ExampleValidation
```

**Sources:** [doc/hacking-guide.rst:25-48](), [pyproject.toml:16]()

## Version and Development Status

pyelftools is actively maintained with regular releases. Current version is 0.32, with a mature codebase in production use. The project follows semantic versioning and maintains backward compatibility within major versions.

Major recent improvements include:
- DWARFv5 support
- Python 2 deprecation (v0.30)
- Enhanced architecture support (ARM, RISC-V, LoongArch)
- Performance optimizations

**Sources:** [elftools/__init__.py:7](), [CHANGES:8-18](), [pyproject.toml:28-38]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/construct/__init__.py](elftools/construct/__init__.py)
- [elftools/construct/core.py](elftools/construct/core.py)
- [elftools/construct/debug.py](elftools/construct/debug.py)
- [elftools/construct/lib/binary.py](elftools/construct/lib/binary.py)
- [elftools/construct/lib/bitstream.py](elftools/construct/lib/bitstream.py)
- [elftools/construct/lib/container.py](elftools/construct/lib/container.py)
- [elftools/construct/lib/hex.py](elftools/construct/lib/hex.py)
- [elftools/dwarf/dwarfinfo.py](elftools/dwarf/dwarfinfo.py)
- [elftools/dwarf/structs.py](elftools/dwarf/structs.py)
- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [test/test_refaddr_bitness.py](test/test_refaddr_bitness.py)

</details>



This document provides an overview of pyelftools' main architectural components and how they interact to parse ELF files and DWARF debug information. It covers the three primary subsystems: ELF file processing, DWARF debug information handling, and the underlying binary data parsing framework.

For detailed information about specific ELF processing functionality, see [ELF File Processing](#2.1). For DWARF-specific details, see [DWARF Debug Information](#2.2). For information about the binary parsing framework, see [Binary Data Framework](#2.3).

## Architectural Overview

The pyelftools library is built around three main architectural layers that work together to provide comprehensive ELF and DWARF parsing capabilities:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["Command Line Tools<br/>scripts/readelf.py<br/>scripts/dwarfdump.py"]
        UserCode["User Applications"]
    end
    
    subgraph "Core Processing Layer"
        ELFCore["ELF Processing<br/>elftools.elf"]
        DWARFCore["DWARF Processing<br/>elftools.dwarf"]
        CommonUtils["Common Utilities<br/>elftools.common"]
    end
    
    subgraph "Binary Parsing Framework"
        ConstructLib["Construct Library<br/>elftools.construct"]
        Containers["Container Classes<br/>Container, ListContainer"]
        Adapters["Type Adapters<br/>Endianness, Field Types"]
    end
    
    CLI --> ELFCore
    CLI --> DWARFCore
    UserCode --> ELFCore
    UserCode --> DWARFCore
    
    ELFCore --> CommonUtils
    DWARFCore --> CommonUtils
    ELFCore --> ConstructLib
    DWARFCore --> ConstructLib
    
    ConstructLib --> Containers
    ConstructLib --> Adapters
```

**Core Architecture Components**

Sources: [elftools/elf/elffile.py:1-100](), [elftools/dwarf/dwarfinfo.py:1-100](), [elftools/construct/core.py:1-100]()

## Main Components

### ELF Processing Core

The ELF processing core is centered around the `ELFFile` class which serves as the main entry point for all ELF file operations:

```mermaid
graph TB
    subgraph "ELF File Structure"
        ELFFile["ELFFile<br/>elftools.elf.elffile.ELFFile"]
        ELFStructs["ELFStructs<br/>elftools.elf.structs.ELFStructs"]
        ELFEnums["ELF Constants<br/>elftools.elf.enums"]
    end
    
    subgraph "Section Processing"
        Section["Section<br/>elftools.elf.sections.Section"]
        StringTableSection["StringTableSection"]
        SymbolTableSection["SymbolTableSection"]
        DynamicSection["DynamicSection"]
        NoteSection["NoteSection"]
    end
    
    subgraph "Segment Processing"
        Segment["Segment<br/>elftools.elf.segments.Segment"]
        InterpSegment["InterpSegment"]
        DynamicSegment["DynamicSegment"]
    end
    
    ELFFile --> ELFStructs
    ELFFile --> ELFEnums
    ELFFile --> Section
    ELFFile --> Segment
    
    Section --> StringTableSection
    Section --> SymbolTableSection
    Section --> DynamicSection
    Section --> NoteSection
    
    Segment --> InterpSegment
    Segment --> DynamicSegment
```

**ELF Processing Architecture**

The `ELFFile` class provides the primary interface for parsing ELF files. It handles file format detection, creates appropriate data structures, and manages access to sections and segments. The class uses lazy loading for sections and caches parsed data for performance.

Sources: [elftools/elf/elffile.py:35-91](), [elftools/elf/sections.py:18-127]()

### DWARF Processing Core

The DWARF processing system is built around the `DWARFInfo` class which acts as a context manager for all DWARF-related operations:

```mermaid
graph TB
    subgraph "DWARF Context"
        DWARFInfo["DWARFInfo<br/>elftools.dwarf.dwarfinfo.DWARFInfo"]
        DwarfConfig["DwarfConfig<br/>Configuration Object"]
        DebugSectionDescriptor["DebugSectionDescriptor<br/>Section Metadata"]
    end
    
    subgraph "Compilation Units"
        CompileUnit["CompileUnit<br/>elftools.dwarf.compileunit.CompileUnit"]
        TypeUnit["TypeUnit<br/>elftools.dwarf.typeunit.TypeUnit"]
        DIE["DIE<br/>Debug Information Entry"]
    end
    
    subgraph "DWARF Structures"
        DWARFStructs["DWARFStructs<br/>elftools.dwarf.structs.DWARFStructs"]
        AbbrevTable["AbbrevTable<br/>Abbreviation Tables"]
        LineProgram["LineProgram<br/>Line Number Programs"]
    end
    
    DWARFInfo --> DwarfConfig
    DWARFInfo --> DebugSectionDescriptor
    DWARFInfo --> CompileUnit
    DWARFInfo --> TypeUnit
    DWARFInfo --> DWARFStructs
    
    CompileUnit --> DIE
    DWARFStructs --> AbbrevTable
    DWARFStructs --> LineProgram
```

**DWARF Processing Architecture**

The `DWARFInfo` class manages multiple debug sections and provides methods to iterate through compilation units, resolve references, and access various DWARF data structures. It maintains caches for performance and handles different DWARF versions.

Sources: [elftools/dwarf/dwarfinfo.py:61-128](), [elftools/dwarf/structs.py:21-114]()

### Binary Data Framework

The construct library provides the low-level binary parsing infrastructure used by both ELF and DWARF processors:

```mermaid
graph TB
    subgraph "Core Constructs"
        Construct["Construct<br/>elftools.construct.core.Construct"]
        Struct["Struct<br/>Structure Parser"]
        Adapter["Adapter<br/>Type Conversion"]
        FormatField["FormatField<br/>Binary Field Types"]
    end
    
    subgraph "Container System"
        Container["Container<br/>elftools.construct.lib.container.Container"]
        ListContainer["ListContainer<br/>Array Container"]
        FlagsContainer["FlagsContainer<br/>Bitfield Container"]
    end
    
    subgraph "Field Types"
        StaticField["StaticField<br/>Fixed Size Fields"]
        MetaField["MetaField<br/>Variable Size Fields"]
        ULEB128["ULEB128<br/>LEB128 Encoding"]
        SLEB128["SLEB128<br/>Signed LEB128"]
    end
    
    Construct --> Struct
    Construct --> Adapter
    Struct --> FormatField
    Adapter --> Container
    
    Container --> ListContainer
    Container --> FlagsContainer
    
    FormatField --> StaticField
    FormatField --> MetaField
    StaticField --> ULEB128
    StaticField --> SLEB128
```

**Binary Parsing Framework Architecture**

The construct library provides a declarative way to define binary data structures. It handles endianness, different field types, and automatic parsing/building of complex nested structures. Both ELF and DWARF processors build their specific data structures on top of these primitives.

Sources: [elftools/construct/core.py:55-124](), [elftools/construct/lib/container.py:50-116]()

## Data Flow and Processing Pipeline

The following diagram shows how data flows through the system when processing an ELF file with DWARF information:

```mermaid
flowchart TD
    BinaryFile["ELF Binary File"] --> ELFFile
    ELFFile["ELFFile.__init__<br/>elftools.elf.elffile.ELFFile"] --> FileIdentify["_identify_file()<br/>Detect format/endianness"]
    FileIdentify --> CreateStructs["Create ELFStructs<br/>Based on file format"]
    CreateStructs --> ParseHeader["Parse ELF header<br/>_parse_elf_header()"]
    
    ParseHeader --> SectionAccess["Section Access<br/>get_section(), iter_sections()"]
    ParseHeader --> SegmentAccess["Segment Access<br/>get_segment(), iter_segments()"]
    
    SectionAccess --> DWARFCheck["has_dwarf_info()<br/>Check for debug sections"]
    DWARFCheck --> CreateDWARFInfo["get_dwarf_info()<br/>Create DWARFInfo object"]
    
    CreateDWARFInfo --> DWARFSections["Collect debug sections<br/>.debug_info, .debug_abbrev, etc."]
    DWARFSections --> DWARFStructs["Create DWARFStructs<br/>Version-specific parsers"]
    DWARFStructs --> CompileUnits["Parse Compilation Units<br/>iter_CUs()"]
    CompileUnits --> DIEs["Parse DIEs<br/>get_DIE_from_refaddr()"]
```

**ELF to DWARF Processing Pipeline**

This pipeline shows the typical flow from opening an ELF file to accessing DWARF debug information. Each step involves specific method calls and data transformations managed by the construct framework.

Sources: [elftools/elf/elffile.py:68-91](), [elftools/elf/elffile.py:264-362](), [elftools/dwarf/dwarfinfo.py:65-128]()

## Integration Points

### ELF-DWARF Integration

The `ELFFile` class integrates with DWARF processing through several key methods:

```mermaid
graph LR
    subgraph "ELFFile Methods"
        has_dwarf_info["has_dwarf_info()<br/>Check for debug sections"]
        get_dwarf_info["get_dwarf_info()<br/>Create DWARFInfo context"]
        get_machine_arch["get_machine_arch()<br/>Architecture detection"]
    end
    
    subgraph "DWARFInfo Creation"
        DwarfConfig["DwarfConfig<br/>endianness, address_size, machine_arch"]
        DebugSections["Debug Section Collection<br/>_read_dwarf_section()"]
        DWARFInfoObject["DWARFInfo Instance<br/>Complete DWARF context"]
    end
    
    has_dwarf_info --> get_dwarf_info
    get_dwarf_info --> get_machine_arch
    get_machine_arch --> DwarfConfig
    get_dwarf_info --> DebugSections
    DwarfConfig --> DWARFInfoObject
    DebugSections --> DWARFInfoObject
```

**ELF-DWARF Integration Points**

The integration between ELF and DWARF processing happens primarily in the `get_dwarf_info()` method, which collects all relevant debug sections and creates a properly configured `DWARFInfo` object.

Sources: [elftools/elf/elffile.py:264-362](), [elftools/elf/elffile.py:410-602]()

### Construct Framework Integration

Both ELF and DWARF processing rely heavily on the construct framework for binary parsing:

```mermaid
graph TB
    subgraph "Structure Definitions"
        ELFStructs["ELFStructs<br/>elftools.elf.structs.ELFStructs"]
        DWARFStructs["DWARFStructs<br/>elftools.dwarf.structs.DWARFStructs"]
    end
    
    subgraph "Construct Primitives"
        UBInt32["UBInt32/ULInt32<br/>32-bit integers"]
        UBInt64["UBInt64/ULInt64<br/>64-bit integers"]
        CString["CString<br/>C-style strings"]
        Struct["Struct<br/>Composite structures"]
        Enum["Enum<br/>Enumerated values"]
    end
    
    subgraph "Parsing Results"
        Container["Container<br/>Parsed data objects"]
        StructParse["struct_parse()<br/>Parse with offset"]
    end
    
    ELFStructs --> UBInt32
    ELFStructs --> UBInt64
    ELFStructs --> CString
    DWARFStructs --> Struct
    DWARFStructs --> Enum
    
    UBInt32 --> Container
    Struct --> StructParse
    StructParse --> Container
```

**Construct Framework Usage**

Both ELF and DWARF structures are defined using construct primitives, with specific configurations for endianness, field sizes, and data types. The `struct_parse()` utility function is used throughout the codebase for parsing binary data at specific offsets.

Sources: [elftools/elf/structs.py:1-50](), [elftools/dwarf/structs.py:21-178](), [elftools/common/utils.py]()

This architecture provides a clean separation of concerns while enabling efficient parsing of complex binary formats. The construct framework abstracts away low-level binary handling, allowing the ELF and DWARF processors to focus on format-specific logic and data relationships.

---

# Page: ELF File Processing

# ELF File Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/constants.py](elftools/elf/constants.py)
- [elftools/elf/descriptions.py](elftools/elf/descriptions.py)
- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/enums.py](elftools/elf/enums.py)
- [elftools/elf/relocation.py](elftools/elf/relocation.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [elftools/elf/structs.py](elftools/elf/structs.py)

</details>



This document covers the core ELF (Executable and Linkable Format) file processing capabilities in pyelftools. It explains how ELF files are parsed, their binary structures are decoded, and how different ELF components like sections, segments, and symbols are represented as Python objects.

For DWARF debug information processing, see [DWARF Debug Information](#2.2). For the underlying binary data parsing framework used by ELF processing, see [Binary Data Framework](#2.3). For detailed coverage of specific ELF components like dynamic linking and relocations, see [ELF Processing Details](#4).

## Core ELF Processing Architecture

The ELF processing system in pyelftools is built around several key components that work together to parse and represent ELF files:

```mermaid
graph TB
    subgraph "Input Layer"
        ELFBinary["ELF Binary File<br/>(.elf, .o, .so, executables)"]
    end
    
    subgraph "Core Processing Engine"
        ELFFile["ELFFile<br/>(elftools.elf.elffile)"]
        ELFStructs["ELFStructs<br/>(elftools.elf.structs)"]
        ELFEnums["ELF Constants<br/>(elftools.elf.enums)"]
    end
    
    subgraph "Component Processors"
        SectionFactory["Section Factory<br/>(_make_section)"]
        SegmentFactory["Segment Factory<br/>(_make_segment)"]
        SymbolHandler["Symbol Processing<br/>(SymbolTableSection)"]
        RelocationHandler["Relocation Processing<br/>(RelocationSection)"]
    end
    
    subgraph "Output Layer"
        ParsedData["Parsed ELF Objects<br/>(Section, Segment, Symbol)"]
        DWARFLink["DWARF Information<br/>(get_dwarf_info)"]
    end
    
    ELFBinary --> ELFFile
    ELFFile --> ELFStructs
    ELFFile --> ELFEnums
    ELFFile --> SectionFactory
    ELFFile --> SegmentFactory
    ELFFile --> SymbolHandler
    ELFFile --> RelocationHandler
    
    SectionFactory --> ParsedData
    SegmentFactory --> ParsedData
    SymbolHandler --> ParsedData
    RelocationHandler --> ParsedData
    ELFFile --> DWARFLink
    
    style ELFFile fill:#e1f5fe
    style ELFStructs fill:#f3e5f5
    style ELFEnums fill:#e8f5e8
```

**ELF Processing Architecture Overview**

Sources: [elftools/elf/elffile.py:35-91](), [elftools/elf/structs.py:22-58](), [elftools/elf/enums.py:1-19]()

## ELFFile Class - Central Processing Unit

The `ELFFile` class serves as the primary interface for ELF file processing. It handles file identification, header parsing, and provides access to all ELF components:

```mermaid
graph LR
    subgraph "ELFFile Initialization"
        FileStream["Binary Stream<br/>(file-like object)"]
        IdentifyFile["_identify_file()<br/>(detect class & endianness)"]
        CreateStructs["ELFStructs Creation<br/>(basic + advanced)"]
        ParseHeader["_parse_elf_header()<br/>(ELF header parsing)"]
    end
    
    subgraph "Section Management"
        GetSection["get_section(n)<br/>get_section_by_name()"]
        IterSections["iter_sections()<br/>(type filtering)"]
        SectionNameMap["_make_section_name_map()<br/>(name-to-index mapping)"]
    end
    
    subgraph "Segment Management"
        GetSegment["get_segment(n)"]
        IterSegments["iter_segments()<br/>(type filtering)"]
        AddressOffsets["address_offsets()<br/>(memory-to-file mapping)"]
    end
    
    FileStream --> IdentifyFile
    IdentifyFile --> CreateStructs
    CreateStructs --> ParseHeader
    
    ParseHeader --> GetSection
    ParseHeader --> GetSegment
    GetSection --> IterSections
    GetSection --> SectionNameMap
    GetSegment --> IterSegments
    GetSegment --> AddressOffsets
```

**ELFFile Processing Flow**

Sources: [elftools/elf/elffile.py:68-91](), [elftools/elf/elffile.py:134-174](), [elftools/elf/elffile.py:220-250]()

The `ELFFile` constructor performs several critical initialization steps:

1. **File Identification**: [elftools/elf/elffile.py:624-649]() - Reads the ELF magic number and determines word size (32/64-bit) and endianness
2. **Structure Creation**: [elftools/elf/elffile.py:74-83]() - Creates `ELFStructs` for binary parsing with correct architecture parameters
3. **Header Parsing**: [elftools/elf/elffile.py:79]() - Parses the complete ELF header using structured binary parsing

## Binary Structure Framework Integration

ELF processing relies heavily on the `ELFStructs` class to define the binary layout of ELF components. This class creates architecture-specific structure definitions:

| Structure Type | Purpose | Key Fields |
|---------------|---------|------------|
| `Elf_Ehdr` | ELF File Header | `e_type`, `e_machine`, `e_entry`, `e_phoff`, `e_shoff` |
| `Elf_Shdr` | Section Header | `sh_name`, `sh_type`, `sh_flags`, `sh_addr`, `sh_size` |
| `Elf_Phdr` | Program Header | `p_type`, `p_flags`, `p_offset`, `p_vaddr`, `p_filesz` |
| `Elf_Sym` | Symbol Entry | `st_name`, `st_value`, `st_size`, `st_info`, `st_shndx` |
| `Elf_Rel`/`Elf_Rela` | Relocation Entry | `r_offset`, `r_info`, `r_addend` (RELA only) |

Sources: [elftools/elf/structs.py:119-143](), [elftools/elf/structs.py:185-213](), [elftools/elf/structs.py:301-332]()

## Section Processing Pipeline

Section processing involves creating appropriate section objects based on section type and providing specialized functionality:

```mermaid
graph TD
    subgraph "Section Detection"
        SectionHeader["Section Header<br/>(sh_type field)"]
        SectionFactory["_make_section()<br/>(type-based factory)"]
    end
    
    subgraph "Section Types"
        StringTable["StringTableSection<br/>(SHT_STRTAB)"]
        SymbolTable["SymbolTableSection<br/>(SHT_SYMTAB/DYNSYM)"]
        RelocationSec["RelocationSection<br/>(SHT_REL/RELA)"]
        DynamicSec["DynamicSection<br/>(SHT_DYNAMIC)"]
        NoteSec["NoteSection<br/>(SHT_NOTE)"]
        GenericSec["Section<br/>(generic/unknown types)"]
    end
    
    subgraph "Section Services"
        StringLookup["get_string()<br/>(string table lookup)"]
        SymbolIter["iter_symbols()<br/>(symbol iteration)"]
        RelocIter["iter_relocations()<br/>(relocation processing)"]
        DynIter["iter_tags()<br/>(dynamic entries)"]
        NoteIter["iter_notes()<br/>(note parsing)"]
    end
    
    SectionHeader --> SectionFactory
    
    SectionFactory --> StringTable
    SectionFactory --> SymbolTable
    SectionFactory --> RelocationSec
    SectionFactory --> DynamicSec
    SectionFactory --> NoteSec
    SectionFactory --> GenericSec
    
    StringTable --> StringLookup
    SymbolTable --> SymbolIter
    RelocationSec --> RelocIter
    DynamicSec --> DynIter
    NoteSec --> NoteIter
```

**Section Processing and Type-Specific Services**

Sources: [elftools/elf/elffile.py:702-743](), [elftools/elf/sections.py:136-145](), [elftools/elf/sections.py:167-217]()

The section factory method `_make_section()` examines the `sh_type` field and creates specialized section objects:

- **String Tables**: [elftools/elf/sections.py:136-145]() - Provide `get_string()` method for offset-based string lookup
- **Symbol Tables**: [elftools/elf/sections.py:167-217]() - Support symbol iteration and name-based lookup with linked string tables
- **Relocation Sections**: [elftools/elf/relocation.py:96-109]() - Handle both REL and RELA relocations with architecture-specific processing
- **Dynamic Sections**: Referenced in factory but defined in separate dynamic module
- **Note Sections**: [elftools/elf/sections.py:271-280]() - Parse structured note entries

## ELF Constants and Enumerations

The ELF processing system uses extensive enumeration mappings to convert binary values to human-readable names:

| Enumeration Category | Key Enums | Usage |
|---------------------|-----------|-------|
| Header Fields | `ENUM_E_TYPE`, `ENUM_E_MACHINE` | File type and architecture identification |
| Section Types | `ENUM_SH_TYPE_*` | Section type classification (machine-specific) |
| Program Types | `ENUM_P_TYPE_*` | Segment type classification |
| Symbol Info | `ENUM_ST_INFO_BIND`, `ENUM_ST_INFO_TYPE` | Symbol binding and type |
| Relocation Types | `ENUM_RELOC_TYPE_*` | Architecture-specific relocation types |
| Dynamic Tags | `ENUM_D_TAG_*` | Dynamic linking information |

Sources: [elftools/elf/enums.py:61-72](), [elftools/elf/enums.py:275-379](), [elftools/elf/enums.py:494-648]()

Machine-specific enumerations are created by merging base enumerations with architecture extensions. For example, ARM sections use `ENUM_SH_TYPE_ARM` which combines `ENUM_SH_TYPE_BASE` with ARM-specific section types like `SHT_ARM_EXIDX`.

## Memory and File Address Translation

ELF files contain both file offsets and memory addresses. The `ELFFile` class provides address translation services:

- **`address_offsets(start, size)`**: [elftools/elf/elffile.py:238-249]() - Maps memory addresses to file offsets using `PT_LOAD` segments
- **Segment-based mapping**: Uses program headers to determine which file regions correspond to memory regions
- **Multiple mappings**: A single memory address may map to multiple file locations in cases of overlapping segments

Sources: [elftools/elf/elffile.py:238-249](), [elftools/elf/segments.py]()

## Integration with DWARF Processing

The ELF processor provides seamless integration with DWARF debug information:

- **`has_dwarf_info()`**: [elftools/elf/elffile.py:251-262]() - Detects presence of debug sections (`.debug_info`, `.zdebug_info`, `.eh_frame`)
- **`get_dwarf_info()`**: [elftools/elf/elffile.py:264-362]() - Creates `DWARFInfo` objects with all debug sections
- **Compressed sections**: Automatic handling of zlib-compressed debug sections
- **External debug files**: Support for `.gnu_debuglink` and supplementary debug files

The method handles section name mapping, decompression, and relocation application before passing debug sections to the DWARF processing subsystem.

Sources: [elftools/elf/elffile.py:251-388]()

---

# Page: DWARF Debug Information

# DWARF Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/compileunit.py](elftools/dwarf/compileunit.py)
- [elftools/dwarf/die.py](elftools/dwarf/die.py)
- [elftools/dwarf/dwarfinfo.py](elftools/dwarf/dwarfinfo.py)
- [elftools/dwarf/structs.py](elftools/dwarf/structs.py)
- [test/test_refaddr_bitness.py](test/test_refaddr_bitness.py)

</details>



This document covers the DWARF debug information processing architecture in pyelftools, including the main context manager, compilation units, and debug information entries. For ELF file processing details, see [ELF File Processing](#2.1). For specific DWARF components like line programs and location lists, see [DWARF Processing Details](#5).

## Architecture Overview

The DWARF processing system in pyelftools is built around a hierarchical architecture where `DWARFInfo` serves as the main context manager, coordinating access to multiple DWARF sections and managing the parsing of compilation units and debug information entries.

### DWARF Processing Pipeline

```mermaid
graph TB
    subgraph "DWARF Entry Point"
        DWARFInfo["DWARFInfo<br/>Main Context Manager<br/>elftools.dwarf.dwarfinfo"]
        DwarfConfig["DwarfConfig<br/>Configuration<br/>little_endian, machine_arch, address_size"]
        DebugSections["DebugSectionDescriptor<br/>Section Metadata<br/>stream, name, global_offset, size"]
    end
    
    subgraph "Binary Structure Parsing"
        DWARFStructs["DWARFStructs<br/>elftools.dwarf.structs<br/>Binary Format Definitions"]
        Forms["Dwarf_dw_form<br/>Form Parsers<br/>DW_FORM_* handling"]
    end
    
    subgraph "Compilation Units"
        CompileUnit["CompileUnit<br/>elftools.dwarf.compileunit<br/>CU Context & DIE Container"]
        CUHeader["Dwarf_CU_header<br/>unit_length, version, debug_abbrev_offset"]
        AbbrevTable["AbbrevTable<br/>Abbreviation Definitions"]
    end
    
    subgraph "Debug Information Entries"
        DIE["DIE<br/>elftools.dwarf.die<br/>Debug Information Entry"]
        AttributeValue["AttributeValue<br/>name, form, value, raw_value, offset"]
    end
    
    DwarfConfig --> DWARFInfo
    DebugSections --> DWARFInfo
    DWARFInfo --> DWARFStructs
    DWARFInfo --> CompileUnit
    DWARFStructs --> Forms
    CompileUnit --> CUHeader
    CompileUnit --> AbbrevTable
    CompileUnit --> DIE
    DIE --> AttributeValue
    
    DWARFStructs --> CompileUnit
    DWARFStructs --> DIE
```

Sources: [elftools/dwarf/dwarfinfo.py:61-127](), [elftools/dwarf/structs.py:21-79](), [elftools/dwarf/compileunit.py:14-52](), [elftools/dwarf/die.py:47-98]()

## DWARFInfo Context Manager

The `DWARFInfo` class serves as the central coordination point for all DWARF processing operations. It maintains references to all relevant DWARF sections and provides methods for accessing compilation units, debug information entries, and specialized DWARF components.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| **Section Management** | Manages all DWARF debug sections | `debug_info_sec`, `debug_abbrev_sec`, `debug_str_sec` |
| **CU Access** | Provides access to compilation units | `iter_CUs()`, `get_CU_containing()`, `get_CU_at()` |
| **DIE Resolution** | Resolves DIE references | `get_DIE_from_refaddr()`, `get_DIE_by_sig8()` |
| **Caching** | Caches parsed structures | `_abbrevtable_cache`, `_cu_cache` |

The `DWARFInfo` constructor accepts a `DwarfConfig` object and multiple `DebugSectionDescriptor` objects representing different DWARF sections:

```python
DwarfConfig = namedtuple('DwarfConfig', 'little_endian machine_arch default_address_size')
DebugSectionDescriptor = namedtuple('DebugSectionDescriptor', 'stream name global_offset size address')
```

Sources: [elftools/dwarf/dwarfinfo.py:41-58](), [elftools/dwarf/dwarfinfo.py:65-127]()

### Section Access Pattern

```mermaid
graph LR
    subgraph "DWARF Sections"
        debug_info["debug_info_sec<br/>Main debug information"]
        debug_abbrev["debug_abbrev_sec<br/>Abbreviation tables"] 
        debug_str["debug_str_sec<br/>String table"]
        debug_line["debug_line_sec<br/>Line number information"]
        debug_loc["debug_loc_sec<br/>Location lists"]
        debug_ranges["debug_ranges_sec<br/>Address ranges"]
    end
    
    subgraph "Access Methods"
        iter_CUs["iter_CUs()<br/>Iterate compilation units"]
        get_abbrev["get_abbrev_table()<br/>Get abbreviation table"]
        get_string["get_string_from_table()<br/>Resolve string references"]
        line_program["line_program_for_CU()<br/>Get line program"]
        location_lists["location_lists()<br/>Get location lists"]
        range_lists["range_lists()<br/>Get range lists"]
    end
    
    debug_info --> iter_CUs
    debug_abbrev --> get_abbrev
    debug_str --> get_string
    debug_line --> line_program
    debug_loc --> location_lists
    debug_ranges --> range_lists
```

Sources: [elftools/dwarf/dwarfinfo.py:276-444]()

## DWARF Structures and Binary Parsing

The `DWARFStructs` class provides binary parsing structures adapted for different DWARF formats, address sizes, and endianness. It uses a caching mechanism to avoid recreating identical structure instances.

### Structure Creation Process

The `DWARFStructs` class determines the appropriate binary structures based on configuration parameters:

- **DWARF Format**: 32-bit or 64-bit format affects offset and length field sizes
- **Address Size**: 4 or 8 bytes for target addresses
- **Endianness**: Little-endian or big-endian byte order
- **DWARF Version**: Version-specific structure variations

Key structure categories include:

| Structure Type | Examples | Purpose |
|----------------|----------|---------|
| **Basic Types** | `Dwarf_uint32`, `Dwarf_target_addr` | Fundamental data types |
| **Headers** | `Dwarf_CU_header`, `Dwarf_TU_header` | Unit headers |
| **Forms** | `Dwarf_dw_form` | Attribute value parsers |
| **Line Programs** | `Dwarf_lineprog_header` | Line number table structures |

Sources: [elftools/dwarf/structs.py:86-119](), [elftools/dwarf/structs.py:121-178]()

## Compilation Units and DIEs

The relationship between compilation units and debug information entries forms the core hierarchical structure of DWARF data. Each compilation unit contains a tree of DIEs describing the debugging information for that unit.

### CompileUnit and DIE Relationship

```mermaid
graph TB
    subgraph "CompileUnit Structure"
        CU["CompileUnit<br/>cu_offset, cu_die_offset<br/>header, structs, dwarfinfo"]
        CUHeader["CU Header<br/>unit_length, version<br/>address_size, debug_abbrev_offset"]
        AbbrevTable["AbbrevTable<br/>Cached abbreviation definitions<br/>get_abbrev_table()"]
    end
    
    subgraph "DIE Hierarchy"
        TopDIE["Top DIE<br/>DW_TAG_compile_unit<br/>get_top_DIE()"]
        ChildDIE1["Child DIE<br/>Functions, Variables<br/>iter_DIE_children()"]
        ChildDIE2["Child DIE<br/>Types, Scopes"]
        GrandChild["Grandchild DIE<br/>Parameters, Members"]
        NullDIE["Null DIE<br/>List Terminator<br/>abbrev_code = 0"]
    end
    
    subgraph "DIE Components"
        Attributes["AttributeValue<br/>name, form, value<br/>raw_value, offset"]
        Tag["DIE Tag<br/>DW_TAG_*"]
        HasChildren["has_children<br/>Boolean flag"]
    end
    
    CU --> CUHeader
    CU --> AbbrevTable
    CU --> TopDIE
    TopDIE --> ChildDIE1
    TopDIE --> ChildDIE2
    ChildDIE1 --> GrandChild
    ChildDIE2 --> NullDIE
    
    TopDIE --> Attributes
    ChildDIE1 --> Tag
    ChildDIE1 --> HasChildren
    
    AbbrevTable -.-> TopDIE
    AbbrevTable -.-> ChildDIE1
```

Sources: [elftools/dwarf/compileunit.py:32-52](), [elftools/dwarf/die.py:76-98](), [elftools/dwarf/die.py:43-44]()

### DIE Parsing and Caching

The `CompileUnit` class implements an efficient caching strategy for DIEs:

1. **Lazy Parsing**: DIEs are parsed on-demand when first accessed
2. **Bisect Lookup**: Uses `bisect_right` for efficient DIE location by offset
3. **Parallel Arrays**: Maintains `_dielist` and `_diemap` for fast access

Key methods for DIE access:

| Method | Purpose | Usage |
|--------|---------|--------|
| `get_top_DIE()` | Get the root DIE of the compilation unit | Entry point for DIE tree traversal |
| `iter_DIEs()` | Iterate all DIEs in the unit | Complete traversal including null DIEs |
| `iter_DIE_children()` | Iterate immediate children of a DIE | Tree navigation |
| `get_DIE_from_refaddr()` | Resolve DIE reference by offset | Following DW_FORM_ref_* attributes |

Sources: [elftools/dwarf/compileunit.py:82-189](), [elftools/dwarf/compileunit.py:211-244]()

### Attribute Value Resolution

The `DIE` class handles complex attribute value resolution, including indirect forms and specialized DWARF v5 formats:

```python
# From die.py - AttributeValue structure
AttributeValue = namedtuple('AttributeValue', 'name form value raw_value offset indirection_length')
```

Attribute resolution handles multiple form types:
- **String Forms**: `DW_FORM_strp`, `DW_FORM_string`, `DW_FORM_line_strp`
- **Reference Forms**: `DW_FORM_ref1`, `DW_FORM_ref_addr`, `DW_FORM_ref_sig8`
- **Address Forms**: `DW_FORM_addr`, `DW_FORM_addrx*`
- **Indirect Forms**: `DW_FORM_indirect` with arbitrary nesting depth

Sources: [elftools/dwarf/die.py:301-332](), [elftools/dwarf/die.py:278-300]()

## Integration with DWARF Components

The DWARF processing system integrates with specialized components for handling specific DWARF sections:

### Component Access Methods

| Component | Access Method | Purpose |
|-----------|---------------|---------|
| **Line Programs** | `line_program_for_CU()` | Source line mapping |
| **Location Lists** | `location_lists()` | Variable location tracking |
| **Range Lists** | `range_lists()` | Address range specifications |
| **Call Frame Info** | `CFI_entries()`, `EH_CFI_entries()` | Stack unwinding |
| **Name Lookup** | `get_pubnames()`, `get_pubtypes()` | Accelerated symbol access |

The `DWARFInfo` class coordinates access to these components while maintaining proper context and caching for efficient operation.

Sources: [elftools/dwarf/dwarfinfo.py:320-444]()

---

# Page: Binary Data Framework

# Binary Data Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/common/utils.py](elftools/common/utils.py)
- [elftools/construct/__init__.py](elftools/construct/__init__.py)
- [elftools/construct/core.py](elftools/construct/core.py)
- [elftools/construct/debug.py](elftools/construct/debug.py)
- [elftools/construct/lib/binary.py](elftools/construct/lib/binary.py)
- [elftools/construct/lib/bitstream.py](elftools/construct/lib/bitstream.py)
- [elftools/construct/lib/container.py](elftools/construct/lib/container.py)
- [elftools/construct/lib/hex.py](elftools/construct/lib/hex.py)

</details>



The Binary Data Framework provides the foundational binary parsing infrastructure for pyelftools. This framework is built on a modified version of the construct library and provides declarative, structured parsing of binary data formats. It serves as the underlying parsing engine for both ELF file processing ([2.1](#2.1)) and DWARF debug information processing ([2.2](#2.2)).

## Core Framework Components

The binary parsing framework is centered around the `Construct` class hierarchy, which provides a declarative approach to defining binary data structures. The framework uses composition to build complex parsers from simpler field types.

### Construct Class Hierarchy

```mermaid
classDiagram
    class Construct {
        +name: str
        +conflags: int
        +parse(data: bytes)
        +parse_stream(stream)
        +build(obj)
        +_parse(stream, context)
        +_build(obj, stream, context)
        +_sizeof(context)
    }
    
    class Subconstruct {
        +subcon: Construct
    }
    
    class Adapter {
        +_decode(obj, context)
        +_encode(obj, context)
    }
    
    class StaticField {
        +length: int
    }
    
    class FormatField {
        +packer: Packer
        +endianity: str
        +format: str
    }
    
    class Struct {
        +subcons: tuple
        +nested: bool
    }
    
    class MetaField {
        +lengthfunc: callable
    }
    
    Construct <|-- Subconstruct
    Subconstruct <|-- Adapter
    Construct <|-- StaticField
    StaticField <|-- FormatField
    Construct <|-- Struct
    Construct <|-- MetaField
```

Sources: [elftools/construct/core.py:55-270](), [elftools/construct/core.py:271-289](), [elftools/construct/core.py:290-306]()

### Field Types and Parsing Primitives

The framework provides various field types for parsing different data formats:

| Field Type | Purpose | Example Usage |
|------------|---------|---------------|
| `StaticField` | Fixed-size byte fields | Raw binary data |
| `FormatField` | Struct-based integer/float fields | `UBInt32`, `SLInt16` |
| `MetaField` | Variable-length fields | Length-prefixed data |
| `MetaArray` | Arrays with dynamic count | Variable-size arrays |
| `Struct` | Named field sequences | ELF headers, DWARF entries |

Sources: [elftools/construct/core.py:326-343](), [elftools/construct/core.py:345-383](), [elftools/construct/core.py:385-415]()

## Container Classes and Data Representation

Parsed binary data is represented using specialized container classes that provide both dictionary-like and attribute-like access to parsed fields.

### Container Class Architecture

```mermaid
graph TB
    subgraph "Container Classes"
        Container["Container<br/>MutableMapping[str, Any]<br/>__dict__ based storage"]
        FlagsContainer["FlagsContainer<br/>Pretty-printing for flags<br/>Only shows set flags"]
        ListContainer["ListContainer<br/>list[Any]<br/>For arrays and sequences"]
        LazyContainer["LazyContainer<br/>Deferred parsing<br/>On-demand evaluation"]
    end
    
    subgraph "Usage Contexts"
        ELFHeaders["ELF Headers<br/>elftools.elf.structs"]
        DWARFStructs["DWARF Structures<br/>elftools.dwarf.structs"]
        ParsedData["Parsed Binary Data<br/>Returned to users"]
    end
    
    Container --> ELFHeaders
    Container --> DWARFStructs
    FlagsContainer --> ELFHeaders
    ListContainer --> DWARFStructs
    LazyContainer --> ParsedData
```

Sources: [elftools/construct/lib/container.py:50-116](), [elftools/construct/lib/container.py:117-128](), [elftools/construct/lib/container.py:130-140](), [elftools/construct/lib/container.py:141-191]()

### Container Features

The `Container` class provides the primary data structure for parsed binary data:

- **Dictionary Interface**: Supports `__getitem__`, `__setitem__`, `__delitem__`
- **Attribute Access**: Fields accessible as `container.field_name`
- **Copy Operations**: Full container copying with `copy()` method
- **Type Hints**: Specialized overloads for common ELF/DWARF fields

Sources: [elftools/construct/lib/container.py:62-92](), [elftools/construct/lib/container.py:96-99]()

## Parsing Process Flow

The binary parsing process follows a consistent pattern across all construct types, using stream-based parsing with contextual information.

### Parsing Pipeline

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Construct as "Construct.parse()"
    participant Stream as "BytesIO Stream"
    participant Context as "Container Context"
    participant Result as "Parsed Container"
    
    User->>Construct: parse(binary_data)
    Construct->>Stream: BytesIO(data)
    Construct->>Context: Container()
    Construct->>Construct: _parse(stream, context)
    
    loop For each field
        Construct->>Stream: read field data
        Construct->>Context: update with parsed field
        Construct->>Result: store in container
    end
    
    Construct->>User: return Container
```

Sources: [elftools/construct/core.py:195-213](), [elftools/construct/core.py:215-220]()

### Stream Position Management

The framework provides utilities for managing stream positions during parsing:

```mermaid
graph LR
    subgraph "Stream Utilities"
        preserve_stream_pos["preserve_stream_pos()<br/>Context manager<br/>Restores position"]
        struct_parse["struct_parse()<br/>Parse with error handling<br/>Optional position seeking"]
        parse_cstring["parse_cstring_from_stream()<br/>C-string parsing<br/>Null-terminated strings"]
    end
    
    subgraph "Error Handling"
        ELFParseError["ELFParseError<br/>Wraps ConstructError"]
        ConstructError["ConstructError<br/>Base parsing error"]
    end
    
    struct_parse --> ELFParseError
    ConstructError --> ELFParseError
```

Sources: [elftools/common/utils.py:82-92](), [elftools/common/utils.py:26-38](), [elftools/common/utils.py:41-67]()

## Common Utilities

The framework includes utility functions that bridge the construct library with pyelftools-specific requirements.

### Utility Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `struct_parse()` | Parse with error wrapping | [elftools/common/utils.py:26-38]() |
| `parse_cstring_from_stream()` | C-string parsing | [elftools/common/utils.py:41-67]() |
| `preserve_stream_pos()` | Stream position context manager | [elftools/common/utils.py:82-92]() |
| `bytes2str()` | Bytes to string conversion | [elftools/common/utils.py:22-24]() |
| `read_blob()` | Read byte array as integers | [elftools/common/utils.py:101-104]() |

### Error Handling Framework

The framework provides specialized error types for different parsing contexts:

- `ELFParseError`: ELF-specific parsing errors
- `DWARFError`: DWARF-specific parsing errors  
- `ConstructError`: Base construct parsing error

Sources: [elftools/common/utils.py:70-79](), [elftools/common/utils.py:10-11]()

## Debug and Development Support

The framework includes debugging utilities for development and troubleshooting binary parsing issues.

### Debug Utilities

```mermaid
graph TB
    subgraph "Debug Classes"
        Probe["Probe<br/>Stream/context inspection<br/>Non-intrusive debugging"]
        Debugger["Debugger<br/>PDB integration<br/>Interactive debugging"]
    end
    
    subgraph "Debug Features"
        StreamDump["Stream Content Dumping<br/>HexString representation"]
        ContextDump["Context State Inspection<br/>Variable values"]
        StackTrace["Stack Frame Analysis<br/>Call hierarchy"]
    end
    
    Probe --> StreamDump
    Probe --> ContextDump  
    Probe --> StackTrace
    Debugger --> StreamDump
```

Sources: [elftools/construct/debug.py:16-93](), [elftools/construct/debug.py:94-136]()

## Integration Points

The Binary Data Framework integrates with the higher-level ELF and DWARF processing systems through structure definitions and parsing contexts.

### Framework Integration

```mermaid
graph TB
    subgraph "Structure Definitions"
        ELFStructs["elftools.elf.structs.ELFStructs<br/>ELF binary format definitions"]
        DWARFStructs["elftools.dwarf.structs.DWARFStructs<br/>DWARF format definitions"]
    end
    
    subgraph "Binary Data Framework"
        ConstructCore["elftools.construct.core<br/>Parsing framework"]
        ContainerLib["elftools.construct.lib.container<br/>Data containers"]
        CommonUtils["elftools.common.utils<br/>Utility functions"]
    end
    
    subgraph "Parsed Results"
        ELFContainers["ELF Data Containers<br/>Headers, sections, symbols"]
        DWARFContainers["DWARF Data Containers<br/>DIEs, line programs, expressions"]
    end
    
    ELFStructs --> ConstructCore
    DWARFStructs --> ConstructCore
    ConstructCore --> ContainerLib
    ConstructCore --> CommonUtils
    ContainerLib --> ELFContainers
    ContainerLib --> DWARFContainers
```

Sources: [elftools/construct/__init__.py:32-36](), [elftools/common/utils.py:11](), [elftools/construct/core.py:1-27]()

The Binary Data Framework serves as the foundation for all binary parsing operations in pyelftools, providing a consistent, declarative interface for defining and parsing complex binary formats while maintaining type safety and error handling capabilities.

---

# Page: Command Line Tools

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/datatype_cpp.py](elftools/dwarf/datatype_cpp.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [elftools/dwarf/typeunit.py](elftools/dwarf/typeunit.py)
- [scripts/dwarfdump.py](scripts/dwarfdump.py)
- [scripts/readelf.py](scripts/readelf.py)
- [test/all_tests.py](test/all_tests.py)
- [test/run_dwarfdump_tests.py](test/run_dwarfdump_tests.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)
- [test/utils.py](test/utils.py)

</details>



This page covers the command line utilities provided with pyelftools for ELF and DWARF file inspection. These tools offer GNU `readelf` and LLVM `llvm-dwarfdump` compatible interfaces built on top of the pyelftools library.

For details about the underlying ELF processing architecture, see [ELF File Processing](#2.1). For DWARF processing details, see [DWARF Debug Information](#2.2).

## Overview

pyelftools provides two main command line utilities that serve as practical tools for binary analysis and debugging:

| Tool | Purpose | Compatibility Target |
|------|---------|---------------------|
| `scripts/readelf.py` | ELF file inspection and analysis | GNU `readelf` |
| `scripts/dwarfdump.py` | DWARF debug information dumping | LLVM `llvm-dwarfdump` |

Both tools are designed to produce output that closely matches their respective reference implementations, enabling them to serve as drop-in replacements in many scenarios.

## Command Line Tool Architecture

The command line tools are built as thin wrappers around the core pyelftools library, providing user-friendly interfaces for common inspection tasks.

```mermaid
graph TB
    subgraph "Command Line Interface Layer"
        readelf_script["`scripts/readelf.py`<br/>ReadElf class<br/>CLI argument parsing"]
        dwarfdump_script["`scripts/dwarfdump.py`<br/>ReadElf class<br/>CLI argument parsing"]
    end
    
    subgraph "Core Library Integration"
        elffile["`ELFFile`<br/>Main ELF parser"]
        dwarfinfo["`DWARFInfo`<br/>DWARF context"]
        descriptions["`elftools.elf.descriptions`<br/>Human-readable output"]
        dwarf_descriptions["`elftools.dwarf.descriptions`<br/>DWARF formatting"]
    end
    
    subgraph "Output Formatting"
        elf_display["ELF Display Methods<br/>`display_file_header()`<br/>`display_program_headers()`<br/>`display_sections()`"]
        dwarf_display["DWARF Display Methods<br/>`dump_info()`<br/>`dump_loc()`<br/>`dump_ranges()`"]
    end
    
    readelf_script --> elffile
    readelf_script --> dwarfinfo
    readelf_script --> descriptions
    readelf_script --> elf_display
    
    dwarfdump_script --> dwarfinfo
    dwarfdump_script --> dwarf_descriptions
    dwarfdump_script --> dwarf_display
    
    elffile --> elf_display
    dwarfinfo --> dwarf_display
```

**Sources:** [scripts/readelf.py:98-117](), [scripts/dwarfdump.py:341-359](), [scripts/readelf.py:22-61](), [scripts/dwarfdump.py:25-36]()

## readelf.py Implementation

The `scripts/readelf.py` tool provides comprehensive ELF file analysis capabilities through the `ReadElf` class.

### Core Architecture

```mermaid
graph LR
    subgraph "ReadElf Class Methods"
        init["`__init__()`<br/>Initialize ELFFile<br/>Setup output stream"]
        file_header["`display_file_header()`<br/>ELF header information"]
        program_headers["`display_program_headers()`<br/>Program header table"]
        section_headers["`display_section_headers()`<br/>Section header table"]
        symbols["`display_symbol_tables()`<br/>Symbol table entries"]
        dynamic["`display_dynamic_tags()`<br/>Dynamic linking info"]
        relocations["`display_relocations()`<br/>Relocation entries"]
        notes["`display_notes()`<br/>Note sections"]
        version_info["`display_version_info()`<br/>Version information"]
        dwarf_debug["`display_debug_dump()`<br/>DWARF debug sections"]
    end
    
    subgraph "Supporting Infrastructure"
        format_hex["`_format_hex()`<br/>Hex formatting"]
        emit_methods["`_emit()` / `_emitline()`<br/>Output handling"]
        version_handling["`_init_versioninfo()`<br/>Version processing"]
    end
    
    init --> file_header
    init --> program_headers
    init --> section_headers
    file_header --> format_hex
    program_headers --> emit_methods
    symbols --> version_handling
```

**Sources:** [scripts/readelf.py:98-117](), [scripts/readelf.py:118-175](), [scripts/readelf.py:276-364](), [scripts/readelf.py:365-427]()

### Key Features

The `ReadElf` class supports all major `readelf` functionality:

- **ELF Header Analysis**: Machine type, entry point, program/section header information
- **Program Header Inspection**: Segment types, virtual addresses, file mappings  
- **Section Analysis**: Section types, flags, addresses, and contents
- **Symbol Table Processing**: Symbol names, values, types, and version information
- **Dynamic Linking Information**: Dynamic tags, shared library dependencies
- **Relocation Processing**: Relocation entries and symbol resolution
- **DWARF Debug Information**: Integration with DWARF processing for debug dumps

**Sources:** [scripts/readelf.py:118-175](), [scripts/readelf.py:428-501](), [scripts/readelf.py:502-558](), [scripts/readelf.py:573-658]()

## dwarfdump.py Implementation

The `scripts/dwarfdump.py` tool focuses specifically on DWARF debug information, providing `llvm-dwarfdump` compatible output.

### DWARF Processing Pipeline

```mermaid
graph TB
    subgraph "dwarfdump.py ReadElf Class"
        init_dwarf["`__init__()`<br/>Initialize DWARFInfo<br/>Set architecture context"]
        dump_info["`dump_info()`<br/>Debug info sections<br/>DIE tree traversal"]
        dump_loc["`dump_loc()`<br/>Location lists"]
        dump_ranges["`dump_ranges()`<br/>Address ranges"]
        dump_rnglists["`dump_rnglists()`<br/>DWARFv5 range lists"]
    end
    
    subgraph "Attribute Formatting"
        attr_descriptions["`ATTR_DESCRIPTIONS`<br/>Attribute-specific formatters"]
        form_descriptions["`FORM_DESCRIPTIONS`<br/>Form-specific formatters"]
        desc_expression["`_desc_expression()`<br/>DWARF expression parsing"]
        desc_locations["`_desc_locations()`<br/>Location list formatting"]
    end
    
    subgraph "DWARF Core Integration"
        dwarfinfo_iter["`DWARFInfo.iter_CUs()`<br/>Compilation unit iteration"]
        die_iteration["`CompileUnit.iter_DIEs()`<br/>DIE tree traversal"]
        expr_parser["`DWARFExprParser`<br/>Expression parsing"]
        location_parser["`LocationParser`<br/>Location list parsing"]
    end
    
    dump_info --> dwarfinfo_iter
    dump_info --> die_iteration
    attr_descriptions --> desc_expression
    desc_expression --> expr_parser
    desc_locations --> location_parser
```

**Sources:** [scripts/dwarfdump.py:345-359](), [scripts/dwarfdump.py:370-410](), [scripts/dwarfdump.py:108-132](), [scripts/dwarfdump.py:320-339]()

### Specialized DWARF Formatting

The tool includes extensive formatting logic for DWARF-specific constructs:

- **DIE Attribute Formatting**: Type-aware display of attribute values
- **DWARF Expression Decoding**: Human-readable DWARF expression interpretation  
- **Location List Processing**: Address range and location expression formatting
- **Cross-Reference Resolution**: DIE reference resolution with offset display

**Sources:** [scripts/dwarfdump.py:411-421](), [scripts/dwarfdump.py:279-294](), [scripts/dwarfdump.py:165-187](), [scripts/dwarfdump.py:188-216]()

## Integration with Core Library

Both command line tools serve as practical demonstrations of the pyelftools library capabilities while providing essential debugging utilities.

### Library Usage Patterns

```mermaid
graph TB
    subgraph "scripts/readelf.py Integration"
        readelf_elffile["`ELFFile(file)`<br/>Core ELF parsing"]
        readelf_sections["`elffile.iter_sections()`<br/>Section iteration"]
        readelf_segments["`elffile.iter_segments()`<br/>Segment iteration"]
        readelf_dwarf["`elffile.get_dwarf_info()`<br/>DWARF context"]
    end
    
    subgraph "scripts/dwarfdump.py Integration"
        dwarfdump_dwarf["`DWARFInfo`<br/>DWARF processing context"]
        dwarfdump_cu["`dwarfinfo.iter_CUs()`<br/>Compilation units"]
        dwarfdump_dies["`cu.iter_DIEs()`<br/>Debug information entries"]
        dwarfdump_expr["`DWARFExprParser`<br/>Expression evaluation"]
    end
    
    subgraph "Shared Components"
        descriptions_elf["`elftools.elf.descriptions`<br/>ELF formatting utilities"]
        descriptions_dwarf["`elftools.dwarf.descriptions`<br/>DWARF formatting utilities"]
        utils["`elftools.common.utils`<br/>Common utilities"]
    end
    
    readelf_elffile --> descriptions_elf
    readelf_dwarf --> descriptions_dwarf
    dwarfdump_dwarf --> descriptions_dwarf
    dwarfdump_expr --> utils
```

**Sources:** [scripts/readelf.py:25-61](), [scripts/dwarfdump.py:25-36](), [scripts/readelf.py:108-117](), [scripts/dwarfdump.py:352-359]()

## Testing Infrastructure

The command line tools are validated through comprehensive comparison testing against reference implementations.

### Testing Architecture

| Test Component | Reference Tool | Test Files | Validation Method |
|----------------|----------------|------------|-------------------|
| `test/run_readelf_tests.py` | GNU `readelf` | `test/testfiles_for_readelf/` | Output comparison |
| `test/run_dwarfdump_tests.py` | LLVM `llvm-dwarfdump` | `test/testfiles_for_dwarfdump/` | Output comparison |

Both test suites use parallel execution and comprehensive option coverage to ensure compatibility with their respective reference tools.

**Testing Options Coverage:**
- **readelf**: `-e`, `-d`, `-s`, `-n`, `-r`, `-x`, `-p`, `-V`, various `--debug-dump` options
- **dwarfdump**: `--debug-info`, `--verbose` with comprehensive DWARF section coverage

**Sources:** [test/run_readelf_tests.py:53-84](), [test/run_dwarfdump_tests.py:48-63](), [test/run_readelf_tests.py:145-257](), [test/run_dwarfdump_tests.py:98-133]()

---

# Page: readelf.py Script

# readelf.py Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [scripts/readelf.py](scripts/readelf.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)

</details>



The `readelf.py` script is a Python-based implementation of the GNU `readelf` utility, providing comprehensive ELF file analysis capabilities. This script serves as the primary command-line interface for pyelftools, offering detailed inspection of ELF file headers, sections, segments, symbols, relocations, and DWARF debugging information.

For information about the broader pyelftools architecture, see [Core Architecture](#2). For details about the underlying DWARF processing capabilities, see [DWARF Debug Information](#2.2).

## Command Line Interface

The script accepts various command-line options that mirror GNU `readelf` functionality, allowing users to display specific aspects of ELF files through a familiar interface.

### Argument Processing Flow

```mermaid
graph TD
    CLI["`readelf.py <options> <file>`"] --> ArgParse["argparse.ArgumentParser"]
    ArgParse --> MainFunc["main()"]
    MainFunc --> ReadElfInit["ReadElf(file, output)"]
    ReadElfInit --> ELFFile["ELFFile(file)"]
    
    MainFunc --> HeaderOpt{"`-h --file-header`"}
    MainFunc --> ProgOpt{"`-l --program-headers`"}
    MainFunc --> SectOpt{"`-S --section-headers`"}
    MainFunc --> SymOpt{"`-s --syms`"}
    MainFunc --> RelocOpt{"`-r --relocs`"}
    MainFunc --> DynOpt{"`-d --dynamic`"}
    MainFunc --> NotesOpt{"`-n --notes`"}
    MainFunc --> VersionOpt{"`-V --version-info`"}
    MainFunc --> ArchOpt{"`-A --arch-specific`"}
    MainFunc --> HexOpt{"`-x --hex-dump`"}
    MainFunc --> StrOpt{"`-p --string-dump`"}
    MainFunc --> DebugOpt{"`--debug-dump`"}
    
    HeaderOpt -->|Yes| DisplayFileHeader["display_file_header()"]
    ProgOpt -->|Yes| DisplayProgHeaders["display_program_headers()"]
    SectOpt -->|Yes| DisplaySectHeaders["display_section_headers()"]
    SymOpt -->|Yes| DisplaySymTables["display_symbol_tables()"]
    RelocOpt -->|Yes| DisplayRelocs["display_relocations()"]
    DynOpt -->|Yes| DisplayDynamic["display_dynamic_tags()"]
    NotesOpt -->|Yes| DisplayNotes["display_notes()"]
    VersionOpt -->|Yes| DisplayVersion["display_version_info()"]
    ArchOpt -->|Yes| DisplayArch["display_arch_specific()"]
    HexOpt -->|Yes| DisplayHex["display_hex_dump()"]
    StrOpt -->|Yes| DisplayStr["display_string_dump()"]
    DebugOpt -->|Yes| DisplayDebug["display_debug_dump()"]
```

Sources: [scripts/readelf.py:1743-1845]()

## Core Architecture

The `ReadElf` class forms the heart of the script, encapsulating all display functionality and managing the underlying `ELFFile` object from the pyelftools library.

### ReadElf Class Structure

```mermaid
graph TB
    subgraph "ReadElf Class"
        Constructor["__init__(file, output)"]
        ELFFileObj["self.elffile: ELFFile"]
        OutputObj["self.output: TextIOWrapper"]
        DwarfInfo["self._dwarfinfo: DWARFInfo"]
        VersionInfo["self._versioninfo: dict"]
        ShndxSections["self._shndx_sections: list"]
        
        Constructor --> ELFFileObj
        Constructor --> OutputObj
        
        subgraph "ELF Display Methods"
            FileHeader["display_file_header()"]
            ProgHeaders["display_program_headers()"]
            SectHeaders["display_section_headers()"]
            SymTables["display_symbol_tables()"]
            DynamicTags["display_dynamic_tags()"]
            Notes["display_notes()"]
            Relocations["display_relocations()"]
            VersionInfoDisp["display_version_info()"]
            ArchSpecific["display_arch_specific()"]
        end
        
        subgraph "DWARF Display Methods"
            InfoDump["display_debug_info_dump()"]
            LineProgram["display_debug_line_dump()"]
            FrameDump["display_debug_frames_dump()"]
            ArangesDump["display_debug_aranges_dump()"]
            PubNames["display_debug_pubnames_dump()"]
            LocDump["display_debug_loc_dump()"]
            RangesDump["display_debug_ranges_dump()"]
        end
        
        subgraph "Utility Display Methods"
            HexDump["display_hex_dump()"]
            StringDump["display_string_dump()"]
            ArmUnwind["display_arm_unwind()"]
        end
    end
```

Sources: [scripts/readelf.py:98-117]()

### Integration with pyelftools Library

The script leverages core pyelftools components to provide its functionality:

```mermaid
graph LR
    subgraph "readelf.py Dependencies"
        ReadElfScript["readelf.py"]
        ELFFile["ELFFile"]
        DWARFInfo["DWARFInfo"]
        Descriptions["descriptions module"]
        Constants["constants module"]
    end
    
    subgraph "elftools.elf"
        ELFFileClass["elftools.elf.elffile.ELFFile"]
        DynamicSection["elftools.elf.dynamic.DynamicSection"]
        Segments["elftools.elf.segments"]
        Sections["elftools.elf.sections"]
        Relocations["elftools.elf.relocation.RelocationSection"]
        GNUVersions["elftools.elf.gnuversions"]
    end
    
    subgraph "elftools.dwarf"
        DWARFInfoClass["elftools.dwarf.dwarfinfo.DWARFInfo"]
        DWARFDescriptions["elftools.dwarf.descriptions"]
        DWARFConstants["elftools.dwarf.constants"]
        CallFrame["elftools.dwarf.callframe"]
        LocationLists["elftools.dwarf.locationlists"]
        Ranges["elftools.dwarf.ranges"]
    end
    
    ReadElfScript --> ELFFileClass
    ReadElfScript --> DWARFInfoClass
    ReadElfScript --> DWARFDescriptions
    ReadElfScript --> DWARFConstants
    ReadElfScript --> DynamicSection
    ReadElfScript --> Sections
    ReadElfScript --> Relocations
    ReadElfScript --> GNUVersions
    ReadElfScript --> CallFrame
    ReadElfScript --> LocationLists
    ReadElfScript --> Ranges
```

Sources: [scripts/readelf.py:22-62]()

## ELF Information Display

The script provides comprehensive ELF file analysis through specialized display methods that format and present different aspects of ELF structure.

### ELF Header Display

The `display_file_header()` method presents the ELF file header information, including magic numbers, class, data encoding, version, machine architecture, and entry points.

| Display Component | Method | Key Information |
|------------------|---------|-----------------|
| File Header | `display_file_header()` | Magic, Class, Data, Version, OS/ABI, Type, Machine, Entry Point |
| Program Headers | `display_program_headers()` | Segment types, offsets, addresses, sizes, flags |
| Section Headers | `display_section_headers()` | Section names, types, addresses, offsets, sizes, flags |
| Symbol Tables | `display_symbol_tables()` | Symbol names, values, sizes, types, bindings |
| Dynamic Section | `display_dynamic_tags()` | Dynamic tags, shared libraries, rpath information |
| Relocations | `display_relocations()` | Relocation types, symbols, addends |
| Notes | `display_notes()` | Note sections, owners, descriptions |
| Version Info | `display_version_info()` | Version symbols, definitions, requirements |

### Architecture-Specific Processing

The script includes specialized handling for different processor architectures:

```mermaid
graph TD
    ArchSpecific["display_arch_specific()"] --> MachineCheck{"`self.elffile['e_machine']`"}
    MachineCheck -->|"EM_ARM"| ARMSpecific["_display_arch_specific_arm()"]
    MachineCheck -->|"EM_RISCV"| RISCVSpecific["_display_arch_specific_riscv()"]
    
    ARMSpecific --> ARMAttributes["ARM Attributes Display"]
    ARMSpecific --> ARMUnwind["ARM Unwind Display"]
    
    RISCVSpecific --> RISCVAttributes["RISC-V Attributes Display"]
```

Sources: [scripts/readelf.py:797-804](), [scripts/readelf.py:176-274]()

## DWARF Debug Information Display

The script provides extensive DWARF debugging information analysis through multiple specialized display methods.

### DWARF Display Methods

```mermaid
graph TB
    subgraph "DWARF Display Methods"
        DebugDump["display_debug_dump()"] --> DumpType{"`dump_type`"}
        
        DumpType -->|"info"| InfoDump["display_debug_info_dump()"]
        DumpType -->|"decodedline"| LineDump["display_debug_line_dump()"]
        DumpType -->|"frames"| FramesDump["display_debug_frames_dump()"]
        DumpType -->|"frames-interp"| FramesInterp["display_debug_frames_interp()"]
        DumpType -->|"aranges"| ArangesDump["display_debug_aranges_dump()"]
        DumpType -->|"pubnames"| PubNamesDump["display_debug_pubnames_dump()"]
        DumpType -->|"pubtypes"| PubTypesDump["display_debug_pubtypes_dump()"]
        DumpType -->|"loc"| LocDump["display_debug_loc_dump()"]
        DumpType -->|"ranges"| RangesDump["display_debug_ranges_dump()"]
        
        subgraph "DWARF Info Processing"
            InfoDump --> CompileUnits["Compilation Units"]
            InfoDump --> DIETraversal["DIE Traversal"]
            InfoDump --> AttributeDisplay["Attribute Display"]
        end
        
        subgraph "Line Program Processing"
            LineDump --> LineTableHeader["Line Table Header"]
            LineDump --> DirectoryTable["Directory Table"]
            LineDump --> FileTable["File Name Table"]
            LineDump --> LineMatrix["Line Number Matrix"]
        end
        
        subgraph "Call Frame Processing"
            FramesDump --> CIEProcessing["CIE Processing"]
            FramesDump --> FDEProcessing["FDE Processing"]
            FramesInterp --> CFIDecoding["CFI Instruction Decoding"]
        end
    end
```

### DWARF Information Extraction

The script uses helper functions to extract and format DWARF information:

| Function | Purpose | Location |
|----------|---------|----------|
| `_get_cu_base()` | Extract compilation unit base address | [scripts/readelf.py:63-89]() |
| `describe_attr_value()` | Format DWARF attribute values | [elftools/dwarf/descriptions.py:23-38]() |
| `describe_CFI_instructions()` | Format call frame instructions | [elftools/dwarf/descriptions.py:41-117]() |
| `describe_DWARF_expr()` | Format DWARF expressions | [elftools/dwarf/descriptions.py:136-149]() |

Sources: [scripts/readelf.py:1403-1742]()

## Utility and Helper Functions

The script includes numerous utility functions for formatting output and handling special cases:

### Output Formatting

```mermaid
graph LR
    subgraph "Formatting Functions"
        FormatHex["_format_hex()"] --> HexOutput["Hexadecimal Display"]
        FormatSymbol["_format_symbol_name()"] --> SymbolClean["Control Character Cleanup"]
        EmitLine["_emitline()"] --> OutputWrite["Write to Output Stream"]
        Emit["_emit()"] --> OutputWrite
    end
    
    subgraph "Helper Functions"
        GetSymbolShndx["_get_symbol_shndx()"] --> SectionIndex["Section Index Resolution"]
        SymbolVersion["_symbol_version()"] --> VersionInfo["Version Information Lookup"]
        InitVersionInfo["_init_versioninfo()"] --> VersionData["Version Data Initialization"]
    end
```

Sources: [scripts/readelf.py:1883-1978]()

## Testing and Compatibility

The script is extensively tested against GNU `readelf` to ensure output compatibility and correctness.

### Test Infrastructure Integration

```mermaid
graph TD
    subgraph "Testing Framework"
        RunReadElfTests["test/run_readelf_tests.py"]
        TestOptions["Test Options Array"]
        CompareOutput["compare_output()"]
        
        RunReadElfTests --> TestFiles["Test File Discovery"]
        TestFiles --> TestExecution["Test Execution Loop"]
        TestExecution --> GNUReadElf["GNU readelf Execution"]
        TestExecution --> PyReadElf["scripts/readelf.py Execution"]
        GNUReadElf --> CompareOutput
        PyReadElf --> CompareOutput
        CompareOutput --> ResultValidation["Result Validation"]
    end
    
    subgraph "Test Options Coverage"
        BasicOptions["`-e, -d, -s, -n, -r`"]
        HexDumpOptions["`-x.text, -p.shstrtab`"]
        VersionOptions["`-V`"]
        DebugOptions["`--debug-dump=*`"]
        ArchOptions["`--arch-specific`"]
    end
```

The testing framework validates output compatibility across multiple readelf options:

| Option Category | Options | Purpose |
|----------------|---------|---------|
| Basic ELF Info | `-e`, `-d`, `-s`, `-n`, `-r` | File header, dynamic, symbols, notes, relocations |
| Section Dumps | `-x.text`, `-p.shstrtab` | Hex dumps and string dumps |
| Version Info | `-V` | Symbol versioning information |
| DWARF Debug | `--debug-dump=info`, `--debug-dump=decodedline` | Debug information dumps |
| Architecture | `--arch-specific` | Architecture-specific information |

Sources: [test/run_readelf_tests.py:53-84]()

## Error Handling and Robustness

The script implements comprehensive error handling for malformed ELF files and unsupported features:

```mermaid
graph TD
    subgraph "Error Handling"
        ELFError["ELFError Exception"] --> ErrorDisplay["Error Message Display"]
        CorruptEntry["CorruptEHABIEntry"] --> CorruptMessage["Corrupt Entry Message"]
        CannotUnwind["CannotUnwindEHABIEntry"] --> UnwindMessage["Cannot Unwind Message"]
        
        subgraph "Validation Checks"
            ZeroEntSize["Zero sh_entsize Check"] --> EntSizeError["Entry Size Error Message"]
            InvalidSection["Invalid Section Check"] --> SectionError["Section Error Handling"]
            MissingCU["Missing CU Check"] --> CUError["CU Error Handling"]
        end
    end
```

Sources: [scripts/readelf.py:445-448](), [scripts/readelf.py:675-692]()

The `readelf.py` script serves as a comprehensive, GNU-compatible ELF analysis tool that leverages the full power of the pyelftools library while providing familiar command-line interface and output formatting for users migrating from or comparing with GNU binutils.

---

# Page: dwarfdump.py Script

# dwarfdump.py Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/datatype_cpp.py](elftools/dwarf/datatype_cpp.py)
- [elftools/dwarf/typeunit.py](elftools/dwarf/typeunit.py)
- [scripts/dwarfdump.py](scripts/dwarfdump.py)
- [test/all_tests.py](test/all_tests.py)
- [test/run_dwarfdump_tests.py](test/run_dwarfdump_tests.py)
- [test/utils.py](test/utils.py)

</details>



This document covers the `dwarfdump.py` command-line script, which provides DWARF debugging information inspection capabilities compatible with `llvm-dwarfdump`. The script serves as a Python-based alternative to the LLVM tool, built on top of the pyelftools library architecture.

For general ELF inspection capabilities, see [readelf.py Script](#3.1). For detailed DWARF processing internals, see [DWARF Debug Information](#2.2) and [DWARF Processing Details](#5).

## Purpose and Scope

The `dwarfdump.py` script is designed to extract and display DWARF debugging information from ELF files in a format that closely matches `llvm-dwarfdump` version 15. It provides command-line access to pyelftools' DWARF processing capabilities, making it suitable for debugging, reverse engineering, and toolchain development workflows.

**Key Limitations:**
- Incompatible with 64-bit DWARF format
- Incompatible with DWARFv2 targeting 64-bit machines  
- Incompatible with architectures using selector/segment addressing

Sources: [scripts/dwarfdump.py:1-15]()

## Script Architecture

### Overall System Design

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["main()"]
        ArgParser["argparse.ArgumentParser"]
        Options["--debug-info<br/>--debug-loclists<br/>--debug-rnglists<br/>--verbose"]
    end
    
    subgraph "Core Processing Engine"
        ReadElfClass["ReadElf class"]
        ELFFileObj["ELFFile object"]
        DWARFInfoObj["DWARFInfo object"]
    end
    
    subgraph "DWARF Description System"
        FormDesc["FORM_DESCRIPTIONS dict"]
        AttrDesc["ATTR_DESCRIPTIONS dict"] 
        HelperFuncs["_desc_* helper functions"]
    end
    
    subgraph "Dump Methods"
        DumpInfo["dump_info()"]
        DumpLoc["dump_loclists()"]
        DumpRng["dump_rnglists()"]
    end
    
    subgraph "Output Generation"
        EmitLine["_emitline()"]
        DescribeAttr["describe_attr_value()"]
        Output["stdout/stream"]
    end
    
    CLI --> ArgParser
    ArgParser --> Options
    CLI --> ReadElfClass
    ReadElfClass --> ELFFileObj
    ReadElfClass --> DWARFInfoObj
    
    ReadElfClass --> DumpInfo
    ReadElfClass --> DumpLoc
    ReadElfClass --> DumpRng
    
    DumpInfo --> DescribeAttr
    DescribeAttr --> FormDesc
    DescribeAttr --> AttrDesc
    AttrDesc --> HelperFuncs
    
    DumpInfo --> EmitLine
    DumpLoc --> EmitLine
    DumpRng --> EmitLine
    EmitLine --> Output
```

Sources: [scripts/dwarfdump.py:341-360](), [scripts/dwarfdump.py:514-573]()

### DWARF Attribute Processing Pipeline

```mermaid
graph LR
    subgraph "DIE Processing"
        DIE["DIE object"]
        Attributes["die.attributes"]
    end
    
    subgraph "Attribute Description Resolution"
        DescribeAttrValue["describe_attr_value()"]
        AttrLookup["ATTR_DESCRIPTIONS lookup"]
        FormLookup["FORM_DESCRIPTIONS lookup"]
        DefaultFallback["str(attr.value)"]
    end
    
    subgraph "Specialized Descriptors"
        DescRef["_desc_ref()"]
        DescEnum["_desc_enum()"]  
        DescLocations["_desc_locations()"]
        DescRanges["_desc_ranges()"]
        DescExpression["_desc_expression()"]
        DescDatatype["_desc_datatype()"]
    end
    
    subgraph "Output Formatting"
        FormattedOutput["Formatted attribute string"]
    end
    
    DIE --> Attributes
    Attributes --> DescribeAttrValue
    DescribeAttrValue --> AttrLookup
    DescribeAttrValue --> FormLookup
    DescribeAttrValue --> DefaultFallback
    
    AttrLookup --> DescRef
    AttrLookup --> DescEnum
    AttrLookup --> DescLocations
    AttrLookup --> DescRanges
    AttrLookup --> DescExpression
    AttrLookup --> DescDatatype
    
    FormLookup --> FormattedOutput
    AttrLookup --> FormattedOutput
    DefaultFallback --> FormattedOutput
```

Sources: [scripts/dwarfdump.py:411-421](), [scripts/dwarfdump.py:108-132](), [scripts/dwarfdump.py:320-339]()

## Core Components

### ReadElf Class

The `ReadElf` class serves as the main processing engine, initialized with an ELF file stream and output destination. It maintains references to the underlying `ELFFile` and `DWARFInfo` objects for accessing parsed data.

**Key Initialization:**
```python
def __init__(self, filename, file, output):
    self.elffile = ELFFile(file)
    self.output = output
    self._dwarfinfo = self.elffile.get_dwarf_info()
```

**Architecture Detection:** The class automatically detects and reports the target architecture and file format in llvm-dwarfdump compatible format.

Sources: [scripts/dwarfdump.py:345-358]()

### Form Description System

The `FORM_DESCRIPTIONS` dictionary maps DWARF form types to formatting functions:

| Form Type | Handler Function | Purpose |
|-----------|------------------|---------|
| `DW_FORM_string` | lambda function | Direct string values |
| `DW_FORM_strp` | lambda function | String table references |
| `DW_FORM_addr` | lambda function | Address values with proper width |
| `DW_FORM_ref*` | `_desc_ref` | DIE references |
| `DW_FORM_exprloc` | `_desc_expression` | DWARF expressions |
| `DW_FORM_block*` | lambda function | Binary data blocks |

Sources: [scripts/dwarfdump.py:108-132]()

### Attribute Description System

The `ATTR_DESCRIPTIONS` dictionary provides specialized formatting for semantic DWARF attributes:

| Attribute | Handler | Functionality |
|-----------|---------|---------------|
| `DW_AT_language` | enum lookup | Programming language constants |
| `DW_AT_encoding` | enum lookup | Type encoding constants |
| `DW_AT_ranges` | `_desc_ranges` | Address range processing |
| `DW_AT_location` | `_desc_locations` | Location expressions and lists |
| `DW_AT_type` | `_desc_datatype` | Type reference with C++ datatype names |

Sources: [scripts/dwarfdump.py:320-339]()

## Command-Line Interface

### Supported Options

The script accepts the following command-line arguments:

| Option | Description | Implementation |
|--------|-------------|----------------|
| `--debug-info` | Display .debug_info contents | `dump_info()` method |
| `--debug-loclists` | Display .debug_loclists contents | `dump_loclists()` method |  
| `--debug-rnglists` | Display .debug_rnglists contents | `dump_rnglists()` method |
| `--verbose` | Compatibility flag (always enabled) | No-op for compatibility |
| `--help` | Display help information | Standard argparse |

**Usage Pattern:**
```bash
python scripts/dwarfdump.py --debug-info --verbose binary.elf
```

Sources: [scripts/dwarfdump.py:516-536]()

### Argument Processing

The argument parser is configured with custom help formatting and prog name to maintain compatibility with the original llvm-dwarfdump interface:

```python
argparser = argparse.ArgumentParser(
    usage='usage: %(prog)s [options] <elf-file>',
    description=SCRIPT_DESCRIPTION,
    add_help=False,
    prog='readelf.py')
```

Sources: [scripts/dwarfdump.py:516-520]()

## DWARF Section Processing

### Debug Info Dumping

The `dump_info()` method processes compilation units and their DIE trees, outputting detailed information about each DIE including:

- Compilation unit headers with format, version, and size information
- DIE hierarchical structure with parent-child relationships  
- Complete attribute listings with form-specific formatting
- Null DIE terminators for proper tree structure representation

**Output Format Example:**
```
0x0000000b: Compile Unit: length = 0x000000b2, format = DWARF32, version = 0x0004, abbr_offset = 0x0000, addr_size = 0x08
0x0000001e: DW_TAG_compile_unit [1] * (0x00000000)
              DW_AT_producer [DW_FORM_strp] ( .debug_str[0x00000000] = "clang version 11.0.0")
```

Sources: [scripts/dwarfdump.py:370-410]()

### Range List Processing  

The `dump_rnglists()` method handles both DWARFv4 (.debug_ranges) and DWARFv5 (.debug_rnglists) range data:

**DWARFv5 Range List Types:**
- `DW_RLE_base_address` - Updates base address for subsequent entries
- `DW_RLE_offset_pair` - Relative start/end offsets from base
- `DW_RLE_start_length` - Absolute start address with length
- `DW_RLE_start_end` - Absolute start and end addresses

Sources: [scripts/dwarfdump.py:447-510]()

## llvm-dwarfdump Compatibility

### Output Format Matching

The script implements careful output formatting to match llvm-dwarfdump v15 behavior:

- Hexadecimal addresses with appropriate zero-padding based on address size
- Consistent spacing and alignment in multi-column output
- Proper handling of indexed string and address forms
- Compatible enum constant display names

### Compatibility Hacks

Several compatibility adjustments are made for exact output matching:

```python
# Template parameter tag name adjustments
del ENUM_DW_TAG["DW_TAG_template_type_param"]
del ENUM_DW_TAG["DW_TAG_template_value_param"]
ENUM_DW_TAG['DW_TAG_template_type_parameter'] = 0x2f
ENUM_DW_TAG['DW_TAG_template_value_parameter'] = 0x30
```

Sources: [scripts/dwarfdump.py:544-550]()

## Testing Infrastructure

The script's correctness is validated through automated comparison testing against the reference `llvm-dwarfdump` implementation using `test/run_dwarfdump_tests.py`. This test framework:

- Executes both tools on identical test files
- Performs line-by-line output comparison with whitespace normalization
- Reports detailed diff information for any mismatches
- Supports parallel execution for performance

**Test Execution Pattern:**
```python
for exe_path in [DWARFDUMP_PATH, 'scripts/dwarfdump.py']:
    args = [option, '--verbose', filename]
    rc, stdout = run_exe(exe_path, args)
    stdouts.append(stdout)
rc, errmsg = compare_output(*stdouts)
```

Sources: [test/run_dwarfdump_tests.py:69-84]()

## Expression and Location Processing

### DWARF Expression Handling

The script includes comprehensive DWARF expression parsing and formatting through the `_desc_expression()` function, which handles:

- Register-based operations with architecture-specific register name resolution
- Stack manipulation operations (DW_OP_dup, DW_OP_swap, etc.)
- Arithmetic and logical operations
- Control flow operations (DW_OP_bra, DW_OP_skip)
- Type conversion operations

**Unsupported Operations:** A compatibility list maintains operations that are not yet implemented to match llvm-dwarfdump behavior:

```python
UNSUPPORTED_OPS = (
    'DW_OP_implicit_pointer',
    'DW_OP_deref_type',
    'DW_OP_GNU_parameter_ref',
    # ...
)
```

Sources: [scripts/dwarfdump.py:270-293](), [scripts/dwarfdump.py:236-267]()

### Location List Processing

Location lists are processed through `_desc_locations()` which handles both simple location expressions and complex location lists with address ranges:

- **LocationExpr:** Single expression applying to entire variable lifetime
- **LocationEntry:** Expression valid within specific address range  
- **BaseAddressEntry:** Updates base address for subsequent relative entries

Sources: [scripts/dwarfdump.py:188-215]()

---

# Page: ELF Processing Details

# ELF Processing Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/constants.py](elftools/elf/constants.py)
- [elftools/elf/descriptions.py](elftools/elf/descriptions.py)
- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/enums.py](elftools/elf/enums.py)
- [elftools/elf/relocation.py](elftools/elf/relocation.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [elftools/elf/structs.py](elftools/elf/structs.py)

</details>



This document covers the core ELF file parsing and processing implementation within pyelftools. It focuses on the binary structure parsing framework, section and segment processing, and the enumeration system that enables interpretation of ELF format constants. For information about specific section types like dynamic linking and relocations, see [Dynamic Linking and Relocations](#4.2). For information about the high-level ELF API, see [ELF File Processing](#2.1).

## ELF File Parsing Architecture

The ELF processing pipeline centers around the `ELFFile` class, which orchestrates the parsing of binary ELF data into structured Python objects. The architecture follows a two-phase approach: basic structure parsing followed by advanced component creation.

```mermaid
graph TD
    ElfBinary["ELF Binary Stream"] --> ELFFile["ELFFile.__init__()"]
    ELFFile --> IdentifyFile["_identify_file()"]
    IdentifyFile --> CreateStructs["ELFStructs.create_basic_structs()"]
    CreateStructs --> ParseHeader["_parse_elf_header()"]
    ParseHeader --> AdvancedStructs["ELFStructs.create_advanced_structs()"]
    AdvancedStructs --> SectionStringTable["_get_section_header_stringtable()"]
    
    ELFFile --> NumSections["num_sections()"]
    ELFFile --> GetSection["get_section(n)"]
    ELFFile --> IterSections["iter_sections()"]
    
    GetSection --> SectionHeader["_get_section_header(n)"]
    SectionHeader --> MakeSection["_make_section(section_header)"]
    
    MakeSection --> StringTableSection["StringTableSection"]
    MakeSection --> SymbolTableSection["SymbolTableSection"] 
    MakeSection --> RelocationSection["RelocationSection"]
    MakeSection --> DynamicSection["DynamicSection"]
    MakeSection --> NoteSection["NoteSection"]
```

Sources: [elftools/elf/elffile.py:35-91]()

The `ELFFile` class implements a lazy-loading approach where sections and segments are parsed on-demand. The [elftools/elf/elffile.py:134-141]() `get_section()` method demonstrates this pattern by parsing section headers and creating appropriate section objects only when requested.

## Binary Structure Framework  

The `ELFStructs` class provides the foundation for parsing binary ELF data by defining machine-specific binary structures. It handles endianness, word size, and architecture-specific variations in ELF format.

```mermaid
graph TB
    ELFStructs["ELFStructs(little_endian, elfclass)"] --> CreateBasic["create_basic_structs()"]
    CreateBasic --> ElfTypes["Elf_byte, Elf_half, Elf_word, Elf_addr"]
    CreateBasic --> CreateEhdr["_create_ehdr()"]
    
    ELFStructs --> CreateAdvanced["create_advanced_structs(e_type, e_machine, e_osabi)"]
    CreateAdvanced --> CreatePhdr["_create_phdr()"]
    CreateAdvanced --> CreateShdr["_create_shdr()"] 
    CreateAdvanced --> CreateSym["_create_sym()"]
    CreateAdvanced --> CreateRel["_create_rel()"]
    CreateAdvanced --> CreateDyn["_create_dyn()"]
    
    CreateShdr --> ShTypeDict["sh_type_dict selection"]
    ShTypeDict --> ENUM_SH_TYPE_ARM["ENUM_SH_TYPE_ARM"]
    ShTypeDict --> ENUM_SH_TYPE_MIPS["ENUM_SH_TYPE_MIPS"]
    ShTypeDict --> ENUM_SH_TYPE_BASE["ENUM_SH_TYPE_BASE"]
```

Sources: [elftools/elf/structs.py:22-116]()

The structure creation process adapts to the target architecture through machine-specific enumerations. For example, [elftools/elf/structs.py:185-201]() shows how section header parsing selects different `sh_type` enumerations based on `e_machine` values like `EM_ARM`, `EM_MIPS`, or `EM_X86_64`.

| Structure Type | 32-bit Size | 64-bit Size | Purpose |
|---|---|---|---|
| `Elf_Ehdr` | 52 bytes | 64 bytes | ELF file header |  
| `Elf_Phdr` | 32 bytes | 56 bytes | Program header |
| `Elf_Shdr` | 40 bytes | 64 bytes | Section header |
| `Elf_Sym` | 16 bytes | 24 bytes | Symbol table entry |

## Section Processing Framework

Section processing uses a factory pattern where the `_make_section()` method creates specialized section objects based on section type. Each section class inherits from the base `Section` class and provides type-specific functionality.

```mermaid
graph TD
    SectionHeader["Section Header"] --> MakeSection["_make_section(header)"]
    MakeSection --> GetSectionName["_get_section_name(header)"]
    GetSectionName --> SectionType["section_header['sh_type']"]
    
    SectionType --> SHT_STRTAB["SHT_STRTAB"] 
    SectionType --> SHT_SYMTAB["SHT_SYMTAB"]
    SectionType --> SHT_REL["SHT_REL/SHT_RELA"]
    SectionType --> SHT_DYNAMIC["SHT_DYNAMIC"]
    SectionType --> SHT_NOTE["SHT_NOTE"]
    SectionType --> SHT_HASH["SHT_HASH"]
    
    SHT_STRTAB --> StringTableSection["StringTableSection"]
    SHT_SYMTAB --> SymbolTableSection["SymbolTableSection"]
    SHT_REL --> RelocationSection["RelocationSection"]
    SHT_DYNAMIC --> DynamicSection["DynamicSection"]  
    SHT_NOTE --> NoteSection["NoteSection"]
    SHT_HASH --> ELFHashSection["ELFHashSection"]
    
    SymbolTableSection --> StringTable["linked StringTableSection"]
    RelocationSection --> SymbolTable2["linked SymbolTableSection"]
```

Sources: [elftools/elf/elffile.py:702-743](), [elftools/elf/sections.py:18-127]()

The base `Section` class [elftools/elf/sections.py:18-127]() provides common functionality including compressed section handling via the `SHF_COMPRESSED` flag and decompression using zlib for `ELFCOMPRESS_ZLIB` sections.

### Section Type Mapping

The section creation process maps ELF section types to Python classes:

```python
# From elftools/elf/elffile.py:708-743
if sectype == 'SHT_STRTAB':
    return StringTableSection(section_header, name, self)
elif sectype in ('SHT_SYMTAB', 'SHT_DYNSYM', 'SHT_SUNW_LDYNSYM'):
    return self._make_symbol_table_section(section_header, name)
elif sectype in ('SHT_REL', 'SHT_RELA'):
    return RelocationSection(section_header, name, self)
elif sectype == 'SHT_DYNAMIC':
    return DynamicSection(section_header, name, self)
```

Sources: [elftools/elf/elffile.py:708-743]()

## Enumeration and Constant System

The enumeration system provides symbolic names for ELF format constants and enables architecture-specific value interpretation. Constants are organized into dictionaries that map symbolic names to numeric values.

```mermaid
graph LR
    ELF_Constants["ELF Format Constants"] --> ENUM_E_MACHINE["ENUM_E_MACHINE"]
    ELF_Constants --> ENUM_SH_TYPE_BASE["ENUM_SH_TYPE_BASE"]  
    ELF_Constants --> ENUM_P_TYPE_BASE["ENUM_P_TYPE_BASE"]
    ELF_Constants --> ENUM_ST_INFO_TYPE["ENUM_ST_INFO_TYPE"]
    
    ENUM_SH_TYPE_BASE --> MergeDicts["merge_dicts()"]
    ENUM_SH_TYPE_ARM["ENUM_SH_TYPE_ARM"] --> MergeDicts
    ENUM_SH_TYPE_MIPS["ENUM_SH_TYPE_MIPS"] --> MergeDicts  
    ENUM_SH_TYPE_AMD64["ENUM_SH_TYPE_AMD64"] --> MergeDicts
    
    MergeDicts --> ArchSpecific["Architecture-Specific Enums"]
    
    ENUM_E_MACHINE --> EM_ARM["EM_ARM=40"]
    ENUM_E_MACHINE --> EM_X86_64["EM_X86_64=62"]  
    ENUM_E_MACHINE --> EM_MIPS["EM_MIPS=8"]
    ENUM_E_MACHINE --> EM_AARCH64["EM_AARCH64=183"]
```

Sources: [elftools/elf/enums.py:74-273](), [elftools/elf/enums.py:275-379]()

### Machine-Specific Enumeration Handling

Different architectures require different interpretations of ELF fields. The enumeration system handles this through architecture-specific enum dictionaries:

| Architecture | Section Types | Program Types | Relocation Types |
|---|---|---|---|
| ARM | `ENUM_SH_TYPE_ARM` | `ENUM_P_TYPE_ARM` | `ENUM_RELOC_TYPE_ARM` |
| x86-64 | `ENUM_SH_TYPE_AMD64` | `ENUM_P_TYPE_BASE` | `ENUM_RELOC_TYPE_x64` |
| MIPS | `ENUM_SH_TYPE_MIPS` | `ENUM_P_TYPE_MIPS` | `ENUM_RELOC_TYPE_MIPS` |
| AArch64 | `ENUM_SH_TYPE_AARCH64` | `ENUM_P_TYPE_AARCH64` | `ENUM_RELOC_TYPE_AARCH64` |

Sources: [elftools/elf/enums.py:321-379](), [elftools/elf/enums.py:418-436]()

## Description System Integration

The description system in [elftools/elf/descriptions.py]() converts numeric ELF values to human-readable strings. It works in conjunction with the enumeration system to provide meaningful output for tools like `readelf.py`.

```mermaid
graph TD
    NumericValue["Numeric ELF Value"] --> DescribeFunction["describe_*() functions"]
    DescribeFunction --> DESCR_Dict["_DESCR_* dictionaries"]
    DESCR_Dict --> HumanReadable["Human-readable string"]
    
    ENUM_Dict["ENUM_* dictionaries"] --> ReverseDict["_reverse_dict()"]
    ReverseDict --> DESCR_Dict
    
    ELFFile["ELFFile.get_machine_arch()"] --> ArchSpecific["Architecture-specific descriptions"]
    ArchSpecific --> describe_reloc_type["describe_reloc_type()"]
    ArchSpecific --> DESCR_RELOC_TYPE_ARM["_DESCR_RELOC_TYPE_ARM"]
    ArchSpecific --> DESCR_RELOC_TYPE_x64["_DESCR_RELOC_TYPE_x64"]
```

Sources: [elftools/elf/descriptions.py:142-163](), [elftools/elf/descriptions.py:689-713]()

The description system automatically generates reverse mappings from enumerations using the `_reverse_dict()` helper function [elftools/elf/descriptions.py:689-703](), ensuring consistency between numeric values and their symbolic representations.

## Error Handling and Validation

ELF processing includes extensive validation through the `elf_assert()` function and custom exception types. The validation ensures data integrity and provides meaningful error messages for malformed ELF files.

```python
# Example validation patterns from the codebase
elf_assert(self['sh_entsize'] > 0, 'Expected entry size > 0')
elf_assert(magic == b'\x7fELF', 'Magic number does not match')  
elf_assert(header['sh_type'] in ('SHT_REL', 'SHT_RELA'), 'Unknown relocation type')
```

Sources: [elftools/elf/sections.py:174-177](), [elftools/elf/elffile.py:632](), [elftools/elf/relocation.py:104-105]()

This comprehensive validation system ensures robust parsing of ELF files while providing clear diagnostic information when parsing fails.

---

# Page: Sections and Segments

# Sections and Segments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/notes.py](elftools/elf/notes.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [examples/elf_notes.py](examples/elf_notes.py)
- [examples/reference_output/elf_notes.out](examples/reference_output/elf_notes.out)
- [test/test_notes.py](test/test_notes.py)
- [test/testfiles_for_unittests/note_after_gnu_property/Makefile](test/testfiles_for_unittests/note_after_gnu_property/Makefile)
- [test/testfiles_for_unittests/note_after_gnu_property/link.ld](test/testfiles_for_unittests/note_after_gnu_property/link.ld)
- [test/testfiles_for_unittests/note_after_gnu_property/main.c](test/testfiles_for_unittests/note_after_gnu_property/main.c)
- [test/testfiles_for_unittests/note_after_gnu_property/main.elf](test/testfiles_for_unittests/note_after_gnu_property/main.elf)
- [test/testfiles_for_unittests/note_tc3xxx_blinky.elf](test/testfiles_for_unittests/note_tc3xxx_blinky.elf)

</details>



This document covers the processing of ELF sections and segments in pyelftools, including the architecture for parsing, representing, and accessing these fundamental ELF file components. This includes both generic section/segment handling and specialized processors for specific section types like notes, symbol tables, and attributes.

For information about dynamic linking and relocations, see [Dynamic Linking and Relocations](#4.2). For details about the underlying ELF file structure parsing, see [ELF File Processing](#2.1).

## Section and Segment Processing Architecture

The ELF file processing in pyelftools provides a unified interface for accessing both sections and segments through the `ELFFile` class. The architecture follows a factory pattern where the main `ELFFile` class determines the appropriate specialized class to instantiate based on the section or segment type.

```mermaid
graph TB
    ELFFile["ELFFile"]
    ELFStructs["ELFStructs"]
    
    subgraph "Section Processing"
        get_section["get_section()"]
        iter_sections["iter_sections()"]
        _make_section["_make_section()"]
        
        Section["Section (base)"]
        StringTableSection["StringTableSection"]
        SymbolTableSection["SymbolTableSection"] 
        NoteSection["NoteSection"]
        DynamicSection["DynamicSection"]
        RelocationSection["RelocationSection"]
        ARMAttributesSection["ARMAttributesSection"]
        RISCVAttributesSection["RISCVAttributesSection"]
    end
    
    subgraph "Segment Processing"
        get_segment["get_segment()"]
        iter_segments["iter_segments()"]
        _make_segment["_make_segment()"]
        
        Segment["Segment (base)"]
        InterpSegment["InterpSegment"]
        DynamicSegment["DynamicSegment"]
        NoteSegment["NoteSegment"]
    end

    ELFFile --> get_section
    ELFFile --> iter_sections
    ELFFile --> get_segment
    ELFFile --> iter_segments
    
    get_section --> _make_section
    _make_section --> Section
    _make_section --> StringTableSection
    _make_section --> SymbolTableSection
    _make_section --> NoteSection
    _make_section --> DynamicSection
    _make_section --> RelocationSection
    _make_section --> ARMAttributesSection
    _make_section --> RISCVAttributesSection
    
    get_segment --> _make_segment
    _make_segment --> Segment
    _make_segment --> InterpSegment
    _make_segment --> DynamicSegment
    _make_segment --> NoteSegment
    
    ELFStructs --> Section
    ELFStructs --> Segment
```

Sources: [elftools/elf/elffile.py:134-204](), [elftools/elf/elffile.py:220-237](), [elftools/elf/elffile.py:702-743](), [elftools/elf/elffile.py:666-677]()

## Section Processing

### Core Section Interface

All sections in pyelftools inherit from the base `Section` class, which provides dictionary-like access to section headers and handles compressed sections. The `ELFFile` class provides several methods for section access:

| Method | Purpose |
|--------|---------|
| `num_sections()` | Returns total number of sections |
| `get_section(n)` | Retrieves section by index |
| `get_section_by_name(name)` | Retrieves section by name |
| `iter_sections(type=None)` | Iterates through sections, optionally filtered by type |
| `has_section(section_name)` | Checks if a section exists by name |

The base `Section` class handles common functionality including compressed section decompression when the `SHF_COMPRESSED` flag is set.

Sources: [elftools/elf/elffile.py:117-204](), [elftools/elf/sections.py:18-127]()

### Section Type Specialization

The `_make_section()` method in `ELFFile` implements a factory pattern that instantiates the appropriate section subclass based on the section header's `sh_type` field:

```mermaid
graph TB
    _make_section["_make_section()"]
    
    SHT_STRTAB["SHT_STRTAB"] --> StringTableSection["StringTableSection"]
    SHT_NULL["SHT_NULL"] --> NullSection["NullSection"]
    SHT_SYMTAB["SHT_SYMTAB<br/>SHT_DYNSYM<br/>SHT_SUNW_LDYNSYM"] --> SymbolTableSection["SymbolTableSection"]
    SHT_SYMTAB_SHNDX["SHT_SYMTAB_SHNDX"] --> SymbolTableIndexSection["SymbolTableIndexSection"]
    SHT_NOTE["SHT_NOTE"] --> NoteSection["NoteSection"]
    SHT_REL["SHT_REL<br/>SHT_RELA"] --> RelocationSection["RelocationSection"]
    SHT_DYNAMIC["SHT_DYNAMIC"] --> DynamicSection["DynamicSection"]
    SHT_HASH["SHT_HASH"] --> ELFHashSection["ELFHashSection"]
    SHT_GNU_HASH["SHT_GNU_HASH"] --> GNUHashSection["GNUHashSection"]
    SHT_ARM_ATTRIBUTES["SHT_ARM_ATTRIBUTES"] --> ARMAttributesSection["ARMAttributesSection"]
    SHT_RISCV_ATTRIBUTES["SHT_RISCV_ATTRIBUTES"] --> RISCVAttributesSection["RISCVAttributesSection"]
    default["other types"] --> Section["Section (base)"]
    
    _make_section --> SHT_STRTAB
    _make_section --> SHT_NULL
    _make_section --> SHT_SYMTAB
    _make_section --> SHT_SYMTAB_SHNDX
    _make_section --> SHT_NOTE
    _make_section --> SHT_REL
    _make_section --> SHT_DYNAMIC
    _make_section --> SHT_HASH
    _make_section --> SHT_GNU_HASH
    _make_section --> SHT_ARM_ATTRIBUTES
    _make_section --> SHT_RISCV_ATTRIBUTES
    _make_section --> default
```

Sources: [elftools/elf/elffile.py:702-743]()

## Segment Processing

### Core Segment Interface

Segments represent the runtime view of the ELF file and are accessed through similar methods:

| Method | Purpose |
|--------|---------|
| `num_segments()` | Returns total number of segments |
| `get_segment(n)` | Retrieves segment by index |
| `iter_segments(type=None)` | Iterates through segments, optionally filtered by type |
| `address_offsets(start, size)` | Maps virtual addresses to file offsets |

The segment processing follows a similar factory pattern in `_make_segment()` but with fewer specialized types than sections.

Sources: [elftools/elf/elffile.py:205-250](), [elftools/elf/elffile.py:666-677]()

### Segment Type Specialization

```mermaid
graph TB
    _make_segment["_make_segment()"]
    
    PT_INTERP["PT_INTERP"] --> InterpSegment["InterpSegment"]
    PT_DYNAMIC["PT_DYNAMIC"] --> DynamicSegment["DynamicSegment"] 
    PT_NOTE["PT_NOTE"] --> NoteSegment["NoteSegment"]
    default["other types"] --> Segment["Segment (base)"]
    
    _make_segment --> PT_INTERP
    _make_segment --> PT_DYNAMIC
    _make_segment --> PT_NOTE
    _make_segment --> default
```

Sources: [elftools/elf/elffile.py:666-677]()

## Specialized Section Types

### String Table Sections

`StringTableSection` provides string lookup functionality with the `get_string(offset)` method, handling UTF-8 decoding with error replacement. This is used by other sections that reference strings by offset.

Sources: [elftools/elf/sections.py:136-144]()

### Symbol Table Sections

`SymbolTableSection` provides symbol enumeration and lookup:
- `num_symbols()` - Returns symbol count
- `get_symbol(n)` - Gets symbol by index
- `get_symbol_by_name(name)` - Gets symbol(s) by name
- `iter_symbols()` - Iterates through all symbols

Each symbol is represented by a `Symbol` object that provides dictionary-like access to symbol table entry fields.

Sources: [elftools/elf/sections.py:167-217]()

### Note Sections

`NoteSection` handles ELF note entries through the `iter_notes()` method, which processes the complex note format including name and descriptor data. The actual note parsing is delegated to the `iter_notes()` function in the notes module.

Sources: [elftools/elf/sections.py:271-279]()

## Note Processing

The note processing system handles various note types including GNU build IDs, ABI tags, and property notes. The `iter_notes()` function parses the note format and provides type-specific processing:

| Note Type | Processing |
|-----------|------------|
| `NT_GNU_ABI_TAG` | Parsed into `Elf_abi` structure |
| `NT_GNU_BUILD_ID` | Converted to hex string |
| `NT_GNU_GOLD_VERSION` | Converted to string |
| `NT_PRPSINFO` | Parsed into `Elf_Prpsinfo` structure |
| `NT_FILE` | Parsed into `Elf_Nt_File` structure |
| `NT_GNU_PROPERTY_TYPE_0` | Parsed into array of `Elf_Prop` structures |

The note processing handles proper alignment requirements and padding between note entries.

Sources: [elftools/elf/notes.py:13-70]()

### Note Processing Flow

```mermaid
graph TB
    NoteSection["NoteSection.iter_notes()"]
    iter_notes_func["notes.iter_notes()"]
    
    subgraph "Note Entry Processing"
        parse_header["Parse Elf_Nhdr"]
        parse_name["Parse n_name"]
        parse_desc["Parse n_descdata"]
        
        subgraph "Type-Specific Processing"
            NT_GNU_ABI_TAG["NT_GNU_ABI_TAG<br/>→ Elf_abi"]
            NT_GNU_BUILD_ID["NT_GNU_BUILD_ID<br/>→ hex string"]
            NT_GNU_PROPERTY_TYPE_0["NT_GNU_PROPERTY_TYPE_0<br/>→ Elf_Prop array"]
            NT_PRPSINFO["NT_PRPSINFO<br/>→ Elf_Prpsinfo"]
            raw_data["Other types<br/>→ raw data"]
        end
    end
    
    NoteSection --> iter_notes_func
    iter_notes_func --> parse_header
    parse_header --> parse_name
    parse_name --> parse_desc
    parse_desc --> NT_GNU_ABI_TAG
    parse_desc --> NT_GNU_BUILD_ID
    parse_desc --> NT_GNU_PROPERTY_TYPE_0
    parse_desc --> NT_PRPSINFO
    parse_desc --> raw_data
```

Sources: [elftools/elf/notes.py:13-70]()

## Architecture-Specific Attribute Sections

### ARM Attributes

`ARMAttributesSection` processes ARM build attributes with a nested structure:
- Subsections identified by vendor name
- Subsubsections containing attribute lists
- Individual attributes with tag-value pairs

The ARM attribute processing handles various data types including ULEB128 integers, null-terminated strings, and nested attribute structures.

Sources: [elftools/elf/sections.py:535-541](), [elftools/elf/sections.py:475-515]()

### RISC-V Attributes  

`RISCVAttributesSection` follows a similar structure to ARM attributes but with RISC-V specific attribute tags and processing rules, particularly for the `TAG_ARCH` attribute which contains architecture string information.

Sources: [elftools/elf/sections.py:589-594](), [elftools/elf/sections.py:543-568]()

## Usage Examples

The sections and segments system is commonly used for:

1. **Section enumeration:**
   ```python
   for section in elf_file.iter_sections():
       print(f"Section: {section.name}, Type: {section['sh_type']}")
   ```

2. **Note processing:**
   ```python
   for section in elf_file.iter_sections():
       if isinstance(section, NoteSection):
           for note in section.iter_notes():
               print(f"Note: {note['n_name']}, Type: {note['n_type']}")
   ```

3. **Symbol table access:**
   ```python
   symtab = elf_file.get_section_by_name('.symtab')
   if symtab:
       for symbol in symtab.iter_symbols():
           print(f"Symbol: {symbol.name}")
   ```

Sources: [examples/elf_notes.py:21-43](), [test/test_notes.py:8-38]()

---

# Page: Dynamic Linking and Relocations

# Dynamic Linking and Relocations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/constants.py](elftools/elf/constants.py)
- [elftools/elf/descriptions.py](elftools/elf/descriptions.py)
- [elftools/elf/dynamic.py](elftools/elf/dynamic.py)
- [elftools/elf/enums.py](elftools/elf/enums.py)
- [elftools/elf/hash.py](elftools/elf/hash.py)
- [elftools/elf/relocation.py](elftools/elf/relocation.py)
- [elftools/elf/structs.py](elftools/elf/structs.py)
- [test/test_dynamic.py](test/test_dynamic.py)
- [test/test_hash.py](test/test_hash.py)
- [test/test_relr.py](test/test_relr.py)
- [test/testfiles_for_unittests/lib_relro.so.elf](test/testfiles_for_unittests/lib_relro.so.elf)

</details>



This page covers pyelftools' functionality for processing dynamic linking information and relocations in ELF files. This includes parsing dynamic sections/segments, handling various relocation types across different architectures, and implementing symbol hash tables for efficient symbol resolution.

For general ELF section and segment processing, see [Sections and Segments](#4.1). For basic ELF file parsing, see [ELF File Processing](#2.1).

## Dynamic Linking Architecture

The dynamic linking system in pyelftools consists of several interconnected components that work together to parse and process dynamic ELF information.

```mermaid
graph TB
    subgraph "Dynamic Information Processing"
        DynamicSection["DynamicSection<br/>elftools.elf.dynamic"]
        DynamicSegment["DynamicSegment<br/>elftools.elf.dynamic"]
        Dynamic["Dynamic<br/>(shared functionality)"]
        DynamicTag["DynamicTag<br/>individual tag entries"]
    end
    
    subgraph "Relocation Processing"
        RelocationSection["RelocationSection<br/>SHT_REL/SHT_RELA sections"]
        RelocationTable["RelocationTable<br/>from dynamic tags"]
        RelrRelocationTable["RelrRelocationTable<br/>compressed relocations"]
        RelocationHandler["RelocationHandler<br/>applies relocations"]
    end
    
    subgraph "Symbol Resolution"
        ELFHashTable["ELFHashTable<br/>SYSV-style hash"]
        GNUHashTable["GNUHashTable<br/>GNU-style hash"]
        StringTable["_DynamicStringTable<br/>DT_STRTAB strings"]
    end
    
    subgraph "Structure Definitions"
        ELFStructs["ELFStructs<br/>Elf_Dyn, Elf_Rel, Elf_Rela"]
        Enums["Dynamic Enums<br/>ENUM_D_TAG_*, ENUM_RELOC_TYPE_*"]
    end
    
    DynamicSection --> Dynamic
    DynamicSegment --> Dynamic
    Dynamic --> DynamicTag
    Dynamic --> StringTable
    Dynamic --> RelocationTable
    Dynamic --> RelrRelocationTable
    Dynamic --> ELFHashTable
    Dynamic --> GNUHashTable
    
    RelocationSection --> RelocationTable
    RelocationHandler --> RelocationTable
    RelocationHandler --> ELFStructs
    
    Dynamic --> ELFStructs
    DynamicTag --> Enums
    RelocationTable --> Enums
```

Sources: [elftools/elf/dynamic.py:1-359](), [elftools/elf/relocation.py:1-477](), [elftools/elf/hash.py:1-202]()

## Dynamic Tags and Information

Dynamic tags provide metadata about dynamic linking requirements and locations of important tables in ELF files. The `Dynamic` class provides the core functionality shared between dynamic sections and segments.

### Dynamic Tag Processing

```mermaid
graph LR
    subgraph "Tag Discovery"
        DT_STRTAB["DT_STRTAB<br/>string table location"]
        DT_SYMTAB["DT_SYMTAB<br/>symbol table location"]
        DT_HASH["DT_HASH<br/>SYSV hash table"]
        DT_GNU_HASH["DT_GNU_HASH<br/>GNU hash table"]
    end
    
    subgraph "Relocation Tags"
        DT_REL["DT_REL<br/>REL relocations"]
        DT_RELA["DT_RELA<br/>RELA relocations"]
        DT_RELR["DT_RELR<br/>compressed relocations"]
        DT_JMPREL["DT_JMPREL<br/>PLT relocations"]
    end
    
    subgraph "String References"
        DT_NEEDED["DT_NEEDED<br/>required libraries"]
        DT_SONAME["DT_SONAME<br/>shared object name"]
        DT_RPATH["DT_RPATH<br/>runtime search paths"]
    end
    
    DT_STRTAB --> DT_NEEDED
    DT_STRTAB --> DT_SONAME
    DT_STRTAB --> DT_RPATH
    
    DT_SYMTAB --> DT_HASH
    DT_SYMTAB --> DT_GNU_HASH
```

The `Dynamic` class processes these tags through several key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `iter_tags(type=None)` | Iterate over dynamic tags | `DynamicTag` objects |
| `get_table_offset(tag_name)` | Find table location | `(virtual_addr, file_offset)` tuple |
| `get_relocation_tables()` | Load all relocation tables | Dict mapping table types to objects |

Sources: [elftools/elf/dynamic.py:73-230](), [elftools/elf/enums.py:494-648]()

### Dynamic Tag Types

Dynamic tags are categorized into several types based on their architecture and purpose:

```mermaid
graph TB
    subgraph "Common Tags"
        COMMON["ENUM_D_TAG_COMMON<br/>Standard dynamic tags<br/>DT_NULL, DT_NEEDED, etc."]
    end
    
    subgraph "Architecture Specific"
        MIPS["ENUM_D_TAG_MIPS<br/>MIPS-specific tags<br/>DT_MIPS_*"]
        AARCH64["ENUM_D_TAG_AARCH64<br/>AArch64-specific tags<br/>DT_AARCH64_*"]
    end
    
    subgraph "OS Specific"
        SOLARIS["ENUM_D_TAG_SOLARIS<br/>Solaris-specific tags<br/>DT_SUNW_*"]
    end
    
    subgraph "Flag Interpretation"
        DT_FLAGS["ENUM_DT_FLAGS<br/>DF_ORIGIN, DF_SYMBOLIC, etc."]
        DT_FLAGS_1["ENUM_DT_FLAGS_1<br/>DF_1_NOW, DF_1_GLOBAL, etc."]
    end
    
    COMMON --> MIPS
    COMMON --> AARCH64
    COMMON --> SOLARIS
    COMMON --> DT_FLAGS
    COMMON --> DT_FLAGS_1
```

The tag enumeration system uses machine-specific mappings in `ENUMMAP_EXTRA_D_TAG_MACHINE` to select the appropriate tag set based on the ELF file's architecture.

Sources: [elftools/elf/enums.py:495-687](), [elftools/elf/structs.py:288-299]()

## Relocation Processing

Relocations modify addresses and values in ELF files during loading and linking. pyelftools supports multiple relocation formats and architectures.

### Relocation Types and Formats

```mermaid
graph TB
    subgraph "Relocation Formats"
        REL["REL Format<br/>Elf_Rel structure<br/>offset + info"]
        RELA["RELA Format<br/>Elf_Rela structure<br/>offset + info + addend"]
        RELR["RELR Format<br/>Elf_Relr structure<br/>compressed relative"]
    end
    
    subgraph "Architecture Support"
        x86["x86 (i386)<br/>ENUM_RELOC_TYPE_i386<br/>REL format"]
        x64["x86_64<br/>ENUM_RELOC_TYPE_x64<br/>RELA format"]
        ARM["ARM<br/>ENUM_RELOC_TYPE_ARM<br/>REL format"]
        AARCH64["AArch64<br/>ENUM_RELOC_TYPE_AARCH64<br/>RELA format"]
        MIPS["MIPS<br/>ENUM_RELOC_TYPE_MIPS<br/>special 64-bit format"]
    end
    
    subgraph "Processing Classes"
        Relocation["Relocation<br/>individual entry wrapper"]
        RelocationTable["RelocationTable<br/>REL/RELA collections"]
        RelrRelocationTable["RelrRelocationTable<br/>RELR decompression"]
        RelocationSection["RelocationSection<br/>section-based access"]
    end
    
    REL --> x86
    REL --> ARM
    RELA --> x64
    RELA --> AARCH64
    RELA --> MIPS
    RELR --> RelrRelocationTable
    
    REL --> RelocationTable
    RELA --> RelocationTable
    
    RelocationTable --> Relocation
    RelrRelocationTable --> Relocation
    RelocationSection --> Relocation
```

Sources: [elftools/elf/relocation.py:21-108](), [elftools/elf/enums.py:689-1535]()

### RELR Compressed Relocations

RELR relocations use a compressed format for relative relocations:

```mermaid
graph LR
    subgraph "RELR Entry Types"
        Anchor["Anchor Entry<br/>even value<br/>base address"]
        Bitmap["Bitmap Entry<br/>odd value<br/>bit pattern"]
    end
    
    subgraph "Decompression Process"
        BaseAddr["Base Address<br/>from anchor"]
        BitTest["Bit Testing<br/>LSB = 1 means relocation"]
        CalcOffset["Calculate Offset<br/>base + bit_index * entry_size"]
        GenReloc["Generate Relocation<br/>Container(r_offset=calc_offset)"]
    end
    
    Anchor --> BaseAddr
    Bitmap --> BitTest
    BaseAddr --> CalcOffset
    BitTest --> CalcOffset
    CalcOffset --> GenReloc
```

The `RelrRelocationTable.iter_relocations()` method implements this decompression algorithm, handling both anchor entries and bitmap entries to reconstruct the full set of relative relocations.

Sources: [elftools/elf/relocation.py:111-195]()

### Relocation Application

The `RelocationHandler` class applies relocations using architecture-specific recipes:

| Architecture | Relocation Types | Format | Handler Recipes |
|-------------|------------------|--------|-----------------|
| x86 (i386) | R_386_32, R_386_PC32 | REL | `_RELOCATION_RECIPES_X86` |
| x86_64 | R_X86_64_64, R_X86_64_PC32 | RELA | `_RELOCATION_RECIPES_X64` |
| ARM | R_ARM_ABS32, R_ARM_CALL | REL | `_RELOCATION_RECIPES_ARM` |
| AArch64 | R_AARCH64_ABS64, R_AARCH64_PREL32 | RELA | `_RELOCATION_RECIPES_AARCH64` |
| MIPS | R_MIPS_32, R_MIPS_64 | REL/RELA | `_RELOCATION_RECIPES_MIPS_*` |

Each recipe specifies the byte size, whether it uses addends, and the calculation function for the relocation.

Sources: [elftools/elf/relocation.py:238-477]()

## Hash Tables for Symbol Resolution

Hash tables provide efficient symbol lookup in dynamic symbol tables. pyelftools implements both SYSV and GNU hash table formats.

### Hash Table Comparison

```mermaid
graph TB
    subgraph "SYSV Hash (ELFHashTable)"
        SysVStructure["Structure<br/>nbuckets, nchains<br/>buckets[], chains[]"]
        SysVHash["Hash Function<br/>elf_hash(name)<br/>simple algorithm"]
        SysVLookup["Lookup Process<br/>bucket = hash % nbuckets<br/>chain traversal"]
    end
    
    subgraph "GNU Hash (GNUHashTable)"
        GnuStructure["Structure<br/>nbuckets, symoffset<br/>bloom filter, buckets, chains"]
        GnuHash["Hash Function<br/>gnu_hash(name)<br/>improved distribution"]
        BloomFilter["Bloom Filter<br/>fast negative lookup<br/>reduces false searches"]
        GnuLookup["Lookup Process<br/>bloom test -> bucket -> chain"]
    end
    
    subgraph "Common Interface"
        GetSymbol["get_symbol(name)<br/>symbol lookup by name"]
        GetNumSymbols["get_number_of_symbols()<br/>count symbols in table"]
        HashParams["params dict<br/>parsed hash parameters"]
    end
    
    SysVHash --> SysVLookup
    GnuHash --> BloomFilter
    BloomFilter --> GnuLookup
    
    SysVLookup --> GetSymbol
    GnuLookup --> GetSymbol
    
    SysVStructure --> GetNumSymbols
    GnuStructure --> GetNumSymbols
```

### Hash Algorithm Implementations

The hash functions use different algorithms for symbol name hashing:

**SYSV Hash Algorithm:**
```python
def elf_hash(name):
    h = 0
    for c in bytearray(name):
        h = (h << 4) + c
        x = h & 0xF0000000
        if x != 0:
            h ^= (x >> 24)
        h &= ~x
    return h
```

**GNU Hash Algorithm:**
```python
def gnu_hash(key):
    h = 5381
    for c in bytearray(key):
        h = h * 33 + c
    return h & 0xFFFFFFFF
```

Sources: [elftools/elf/hash.py:16-202]()

### Symbol Table Integration

Hash tables work with dynamic symbol tables to provide symbol resolution:

```mermaid
graph LR
    subgraph "Symbol Resolution Chain"
        DynamicSegment["DynamicSegment<br/>num_symbols()<br/>get_symbol(index)"]
        HashTable["Hash Table<br/>ELFHashTable or<br/>GNUHashTable"]
        SymbolLookup["Symbol Lookup<br/>get_symbol(name)<br/>returns Symbol object"]
    end
    
    subgraph "Data Sources"
        DT_SYMTAB_ptr["DT_SYMTAB<br/>symbol table location"]
        DT_HASH_ptr["DT_HASH or DT_GNU_HASH<br/>hash table location"]
        DT_STRTAB_ptr["DT_STRTAB<br/>string table location"]
    end
    
    DT_SYMTAB_ptr --> DynamicSegment
    DT_HASH_ptr --> HashTable
    DT_STRTAB_ptr --> DynamicSegment
    
    HashTable --> SymbolLookup
    DynamicSegment --> SymbolLookup
```

This integration allows efficient symbol resolution in stripped binaries where section headers may not be available.

Sources: [elftools/elf/dynamic.py:265-358](), [elftools/elf/hash.py:28-69](), [elftools/elf/hash.py:111-181]()

## Integration and Usage Patterns

The dynamic linking components work together to provide comprehensive ELF dynamic analysis capabilities.

### Typical Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant ELFFile
    participant DynamicSection
    participant RelocationTable
    participant HashTable
    
    User->>ELFFile: get_section_by_name('.dynamic')
    ELFFile->>DynamicSection: DynamicSection object
    User->>DynamicSection: iter_tags()
    DynamicSection->>User: DynamicTag objects
    
    User->>DynamicSection: get_relocation_tables()
    DynamicSection->>RelocationTable: RelocationTable objects
    User->>RelocationTable: iter_relocations()
    RelocationTable->>User: Relocation objects
    
    User->>ELFFile: get_section_by_name('.gnu.hash')
    ELFFile->>HashTable: GNUHashSection object  
    User->>HashTable: get_symbol('symbol_name')
    HashTable->>User: Symbol object or None
```

### Key Integration Points

The dynamic linking system integrates with other pyelftools components through several mechanisms:

| Integration Point | Component 1 | Component 2 | Mechanism |
|------------------|-------------|-------------|-----------|
| Section Processing | `DynamicSection` | `Section` | Inheritance from base `Section` class |
| Symbol Resolution | `DynamicSegment` | `SymbolTableSection` | Shared `get_symbol()` interface |
| Structure Parsing | All classes | `ELFStructs` | Common structure definitions |
| Architecture Support | `RelocationHandler` | `ELFFile.get_machine_arch()` | Machine-specific relocation recipes |
| String Resolution | `DynamicTag` | String tables | Automatic string dereferencing |

Sources: [elftools/elf/dynamic.py:232-260](), [elftools/elf/relocation.py:96-109](), [elftools/elf/hash.py:88-96](), [elftools/elf/hash.py:194-201]()

---

# Page: DWARF Processing Details

# DWARF Processing Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/common/construct_utils.py](elftools/common/construct_utils.py)
- [elftools/dwarf/abbrevtable.py](elftools/dwarf/abbrevtable.py)
- [elftools/dwarf/dwarfinfo.py](elftools/dwarf/dwarfinfo.py)
- [elftools/dwarf/enums.py](elftools/dwarf/enums.py)
- [elftools/dwarf/locationlists.py](elftools/dwarf/locationlists.py)
- [elftools/dwarf/ranges.py](elftools/dwarf/ranges.py)
- [elftools/dwarf/structs.py](elftools/dwarf/structs.py)
- [test/test_dwarf_locationattr.py](test/test_dwarf_locationattr.py)
- [test/test_refaddr_bitness.py](test/test_refaddr_bitness.py)

</details>



This document provides a comprehensive guide to DWARF (Debugging With Attributed Record Formats) processing in pyelftools, covering the architecture, core components, and major DWARF section handlers. DWARF is a debugging format that provides rich debugging information for compiled programs, including source-to-binary mappings, variable locations, type information, and call frame data.

For information about specific DWARF components, see [Compilation Units and DIEs](#5.1), [Line Programs](#5.2), and [Location Lists and Expressions](#5.3). For ELF file processing that provides DWARF sections, see [ELF Processing Details](#4).

## DWARF Processing Architecture

The DWARF processing system in pyelftools is built around a context-based architecture centered on the `DWARFInfo` class, which acts as the main coordinator for all DWARF-related operations.

```mermaid
graph TB
    subgraph "DWARF Context"
        DWARFInfo["DWARFInfo<br/>elftools/dwarf/dwarfinfo.py<br/>Central DWARF Coordinator"]
        DwarfConfig["DwarfConfig<br/>Endianness, Address Size<br/>Machine Architecture"]
        DWARFStructs["DWARFStructs<br/>elftools/dwarf/structs.py<br/>Binary Format Parsers"]
    end
    
    subgraph "DWARF Sections"
        DebugInfo["debug_info<br/>Compilation Units & DIEs"]
        DebugAbbrev["debug_abbrev<br/>Abbreviation Tables"]
        DebugStr["debug_str<br/>String Tables"]
        DebugLine["debug_line<br/>Line Number Programs"]
        DebugLoc["debug_loc/debug_loclists<br/>Location Lists"]
        DebugRanges["debug_ranges/debug_rnglists<br/>Address Ranges"]
        DebugFrame["debug_frame<br/>Call Frame Info"]
        EhFrame["eh_frame<br/>Exception Handling"]
    end
    
    subgraph "DWARF Components"
        CompileUnit["CompileUnit<br/>elftools/dwarf/compileunit.py"]
        DIE["DIE (Debug Info Entry)<br/>elftools/dwarf/die.py"]
        AbbrevTable["AbbrevTable<br/>elftools/dwarf/abbrevtable.py"]
        LineProgram["LineProgram<br/>elftools/dwarf/lineprogram.py"]
        LocationLists["LocationLists<br/>elftools/dwarf/locationlists.py"]
        RangeLists["RangeLists<br/>elftools/dwarf/ranges.py"]
        CallFrameInfo["CallFrameInfo<br/>elftools/dwarf/callframe.py"]
    end
    
    DWARFInfo --> DwarfConfig
    DWARFInfo --> DWARFStructs
    DWARFInfo --> DebugInfo
    DWARFInfo --> DebugAbbrev
    DWARFInfo --> DebugStr
    DWARFInfo --> DebugLine
    DWARFInfo --> DebugLoc
    DWARFInfo --> DebugRanges
    DWARFInfo --> DebugFrame
    DWARFInfo --> EhFrame
    
    DebugInfo --> CompileUnit
    CompileUnit --> DIE
    DebugAbbrev --> AbbrevTable
    DebugLine --> LineProgram
    DebugLoc --> LocationLists
    DebugRanges --> RangeLists
    DebugFrame --> CallFrameInfo
```

Sources: [elftools/dwarf/dwarfinfo.py:61-127](), [elftools/dwarf/structs.py:21-115]()

## Core DWARF Classes

### DWARFInfo - Central Context Manager

The `DWARFInfo` class serves as the main entry point and context manager for all DWARF operations. It maintains references to all DWARF sections and provides unified access to DWARF components.

**Key Responsibilities:**
- Managing DWARF section descriptors and streams
- Providing compilation unit iteration and lookup
- Coordinating abbreviation table caching
- Handling DWARF version differences (v2-v5)
- Managing supplementary debug information

**Major Methods:**
- `iter_CUs()` - Iterate through compilation units
- `get_CU_containing(refaddr)` - Find CU containing a specific address
- `get_abbrev_table(offset)` - Get cached abbreviation table
- `line_program_for_CU(CU)` - Get line program for a compilation unit

Sources: [elftools/dwarf/dwarfinfo.py:61-127](), [elftools/dwarf/dwarfinfo.py:276-285]()

### DWARFStructs - Binary Format Handling

The `DWARFStructs` class provides Construct-based parsers for all DWARF binary structures, handling endianness, address sizes, and DWARF format variations (32-bit vs 64-bit).

```mermaid
graph LR
    subgraph "Structure Categories"
        BasicTypes["Basic Types<br/>Dwarf_uint8/16/32/64<br/>Dwarf_target_addr<br/>Dwarf_offset"]
        Headers["Headers<br/>Dwarf_CU_header<br/>Dwarf_TU_header<br/>Dwarf_lineprog_header"]
        Forms["DW_FORM Parsers<br/>Dwarf_dw_form<br/>All DWARF Forms"]
        Specialized["Specialized<br/>Dwarf_abbrev_declaration<br/>Call Frame Structures"]
    end
    
    subgraph "Configuration"
        Endianness["little_endian<br/>big_endian"]
        Format["dwarf_format<br/>32-bit / 64-bit"]
        AddressSize["address_size<br/>4 bytes / 8 bytes"]
        Version["dwarf_version<br/>v2 - v5"]
    end
    
    Endianness --> BasicTypes
    Format --> BasicTypes
    AddressSize --> BasicTypes
    Version --> Headers
    Version --> Forms
    
    BasicTypes --> Headers
    BasicTypes --> Forms
    BasicTypes --> Specialized
```

Sources: [elftools/dwarf/structs.py:86-115](), [elftools/dwarf/structs.py:121-178]()

## DWARF Section Processing

### Section Descriptors and Streams

DWARF sections are represented using `DebugSectionDescriptor` namedtuples that encapsulate the section stream, metadata, and addressing information:

```python
DebugSectionDescriptor = namedtuple('DebugSectionDescriptor',
    'stream name global_offset size address')
```

**Section Types Handled:**
- `.debug_info` - Core debug information (compilation units and DIEs)
- `.debug_abbrev` - Abbreviation tables for efficient DIE encoding
- `.debug_str` - String tables for shared strings
- `.debug_line` - Line number programs for source mapping
- `.debug_loc/.debug_loclists` - Variable location information
- `.debug_ranges/.debug_rnglists` - Address range information
- `.debug_frame` - Call frame information for unwinding
- `.eh_frame` - Exception handling frame information

Sources: [elftools/dwarf/dwarfinfo.py:29-42](), [elftools/dwarf/dwarfinfo.py:65-86]()

### Compilation Unit Processing

Compilation units are the top-level containers in DWARF debug information. The `DWARFInfo` class provides efficient compilation unit access through caching and binary search:

```mermaid
graph TB
    subgraph "CU Cache Management"
        CUCache["_cu_cache[]<br/>Cached CompileUnit Objects"]
        CUOffsets["_cu_offsets_map[]<br/>Parallel Offset Array"]
        BisectSearch["bisect_right()<br/>Efficient CU Lookup"]
    end
    
    subgraph "CU Iteration"
        ParseCUs["_parse_CUs_iter()<br/>Sequential CU Parsing"]
        CUAtOffset["_cached_CU_at_offset()<br/>Direct CU Access"]
        CUContaining["get_CU_containing()<br/>Address-based Lookup"]
    end
    
    subgraph "Version Handling"
        DWARFv4["DWARF v2-v4<br/>Traditional Format"]
        DWARFv5["DWARF v5<br/>Enhanced Unit Types"]
        VersionDetection["_is_supported_version()<br/>v2-v5 Support"]
    end
    
    CUCache --> BisectSearch
    CUOffsets --> BisectSearch
    BisectSearch --> CUContaining
    ParseCUs --> CUAtOffset
    CUAtOffset --> CUCache
    
    VersionDetection --> DWARFv4
    VersionDetection --> DWARFv5
```

Sources: [elftools/dwarf/dwarfinfo.py:134-137](), [elftools/dwarf/dwarfinfo.py:206-258](), [elftools/dwarf/dwarfinfo.py:457-477]()

## DWARF Enumerations and Constants

The DWARF format defines numerous constants and enumerations that are centrally managed in the `enums` module. These provide the vocabulary for DWARF attributes, forms, and tags.

**Key Enumeration Categories:**
- `ENUM_DW_TAG` - DIE tags (compile_unit, subprogram, variable, etc.)
- `ENUM_DW_AT` - Attribute names (name, location, type, etc.)
- `ENUM_DW_FORM` - Attribute encoding forms (addr, data4, strp, etc.)
- `ENUM_DW_LANG` - Programming language encodings
- `ENUM_DW_LLE/DW_RLE` - Location/Range list entry types (DWARF v5)

```mermaid
graph LR
    subgraph "Core Enumerations"
        DW_TAG["ENUM_DW_TAG<br/>DIE Types<br/>compile_unit, subprogram<br/>variable, base_type"]
        DW_AT["ENUM_DW_AT<br/>Attribute Names<br/>name, location, type<br/>stmt_list, ranges"]
        DW_FORM["ENUM_DW_FORM<br/>Encoding Forms<br/>addr, strp, data4<br/>exprloc, ref_addr"]
    end
    
    subgraph "Version-Specific"
        DWARFv5Enums["DWARF v5 Extensions<br/>ENUM_DW_UT (Unit Types)<br/>ENUM_DW_LLE (Location Lists)<br/>ENUM_DW_RLE (Range Lists)"]
        VendorExts["Vendor Extensions<br/>GNU, MIPS, Apple<br/>LLVM Extensions"]
    end
    
    subgraph "Usage Context"
        AbbrevDecl["AbbrevDecl<br/>Tag + Attribute Specs"]
        DIEParsing["DIE Parsing<br/>Attribute Resolution"]
        FormParsing["DW_FORM Dispatch<br/>Value Decoding"]
    end
    
    DW_TAG --> AbbrevDecl
    DW_AT --> AbbrevDecl
    DW_FORM --> FormParsing
    AbbrevDecl --> DIEParsing
    FormParsing --> DIEParsing
```

Sources: [elftools/dwarf/enums.py:12-108](), [elftools/dwarf/enums.py:334-386](), [elftools/dwarf/enums.py:427-459]()

## Advanced DWARF Components

### Location Lists Processing

Location lists describe where variables and expressions can be found throughout program execution. pyelftools supports both DWARF v4 `.debug_loc` and DWARF v5 `.debug_loclists` sections.

**Entry Types:**
- `LocationEntry` - Address range with location expression
- `BaseAddressEntry` - Base address for relative addresses
- `LocationViewPair` - GNU extension for location views

The `LocationListsPair` class handles binaries containing both v4 and v5 sections, automatically dispatching to the appropriate handler based on compilation unit version.

Sources: [elftools/dwarf/locationlists.py:36-63](), [elftools/dwarf/locationlists.py:83-98]()

### Range Lists Processing

Range lists specify non-contiguous address ranges for compilation units, functions, and lexical blocks. Similar to location lists, pyelftools supports both traditional and DWARF v5 formats.

**Processing Features:**
- Automatic version detection and dispatch
- Address resolution for indirect encodings
- Base address handling for position-independent code
- Overlapping range list enumeration support

Sources: [elftools/dwarf/ranges.py:36-84](), [elftools/dwarf/ranges.py:86-114]()

### Abbreviation Tables

Abbreviation tables provide compact encoding schemas for DIEs by defining reusable templates that specify which attributes a DIE contains and their encoding forms.

**Key Components:**
- `AbbrevTable` - Container for abbreviation declarations
- `AbbrevDecl` - Individual abbreviation with tag and attribute specifications
- Efficient caching system in `DWARFInfo` to avoid re-parsing

Sources: [elftools/dwarf/abbrevtable.py:12-37](), [elftools/dwarf/abbrevtable.py:57-81]()

## DWARF Version Support

pyelftools supports DWARF versions 2 through 5, with automatic version detection and appropriate parser selection:

**Version-Specific Features:**
- **DWARF v2-v3**: Basic debug information with traditional section formats
- **DWARF v4**: Enhanced expressions, call frame improvements, type units
- **DWARF v5**: Split debug information, improved location/range lists, string offsets

**Implementation Strategy:**
- Version detection at compilation unit level
- Conditional parsing based on version flags
- Backward compatibility for older formats
- Forward compatibility hooks for future versions

Sources: [elftools/dwarf/dwarfinfo.py:645-648](), [elftools/dwarf/structs.py:86-99]()

---

# Page: Compilation Units and DIEs

# Compilation Units and DIEs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/compileunit.py](elftools/dwarf/compileunit.py)
- [elftools/dwarf/die.py](elftools/dwarf/die.py)
- [elftools/dwarf/dwarfinfo.py](elftools/dwarf/dwarfinfo.py)
- [elftools/dwarf/structs.py](elftools/dwarf/structs.py)
- [test/test_refaddr_bitness.py](test/test_refaddr_bitness.py)

</details>



## Purpose and Scope

This document covers the core DWARF debug information structures in pyelftools: Compilation Units (CUs) and Debug Information Entries (DIEs). It explains how these fundamental DWARF components are parsed, structured, and navigated within the library. For information about DWARF line programs and source mapping, see [Line Programs](#5.2). For location lists and expression evaluation, see [Location Lists and Expressions](#5.3).

## Overview

DWARF debug information is organized hierarchically with Compilation Units as the top-level containers and Debug Information Entries (DIEs) as the individual debug records within each unit. A compilation unit typically represents the debug information contributed by a single source file or translation unit, while DIEs describe specific program elements like variables, functions, types, and scopes.

```mermaid
graph TD
    DWARFInfo["DWARFInfo<br/>Context Manager"] --> CU1["CompileUnit<br/>#1"]
    DWARFInfo --> CU2["CompileUnit<br/>#2"] 
    DWARFInfo --> CUn["CompileUnit<br/>#n"]
    
    CU1 --> TopDIE1["Top DIE<br/>DW_TAG_compile_unit"]
    CU2 --> TopDIE2["Top DIE<br/>DW_TAG_compile_unit"]
    
    TopDIE1 --> Function1["DIE<br/>DW_TAG_subprogram"]
    TopDIE1 --> Variable1["DIE<br/>DW_TAG_variable"]
    Function1 --> Parameter1["DIE<br/>DW_TAG_formal_parameter"]
    Function1 --> LocalVar1["DIE<br/>DW_TAG_variable"]
    
    TopDIE2 --> Struct1["DIE<br/>DW_TAG_structure_type"]
    Struct1 --> Member1["DIE<br/>DW_TAG_member"]
    Struct1 --> Member2["DIE<br/>DW_TAG_member"]
```

**DWARF Information Hierarchy**

Sources: [elftools/dwarf/dwarfinfo.py:61-274](), [elftools/dwarf/compileunit.py:14-113](), [elftools/dwarf/die.py:47-106]()

## Core Architecture

The DWARF compilation unit and DIE system in pyelftools is built around several key classes that work together to parse and provide access to debug information:

```mermaid
graph LR
    DWARFInfo --> CompileUnit
    CompileUnit --> DIE
    CompileUnit --> AbbrevTable
    DIE --> AttributeValue
    DWARFStructs --> CompileUnit
    DWARFStructs --> DIE
    
    DWARFInfo["`**DWARFInfo**
    Context & Section Manager
    - iter_CUs()
    - get_CU_containing()
    - get_DIE_from_refaddr()
    - get_abbrev_table()`"]
    
    CompileUnit["`**CompileUnit**
    CU Container & Parser
    - get_top_DIE()
    - iter_DIEs()
    - iter_DIE_children()
    - get_DIE_from_refaddr()`"]
    
    DIE["`**DIE**
    Debug Information Entry
    - tag, attributes
    - has_children
    - iter_children()
    - get_parent()`"]
    
    AbbrevTable["`**AbbrevTable**
    Abbreviation Definitions
    - get_abbrev(code)`"]
    
    AttributeValue["`**AttributeValue**
    DIE Attribute Data
    - name, form, value
    - raw_value, offset`"]
    
    DWARFStructs["`**DWARFStructs**
    Binary Format Parsers
    - Dwarf_CU_header
    - Dwarf_dw_form`"]
```

**Core Class Architecture**

Sources: [elftools/dwarf/dwarfinfo.py:61-150](), [elftools/dwarf/compileunit.py:14-81](), [elftools/dwarf/die.py:47-99]()

## Compilation Unit Structure

### CU Header and Parsing

Each compilation unit begins with a header that specifies the DWARF version, format, and other metadata. The `CompileUnit` class handles both the header parsing and management of DIEs within the unit:

| Header Field | Description | DWARF Versions |
|--------------|-------------|----------------|
| `unit_length` | Size of the CU data (excluding length field itself) | All |
| `version` | DWARF version number (2-5) | All |
| `debug_abbrev_offset` | Offset into .debug_abbrev section | All |
| `address_size` | Target address size in bytes | All |
| `unit_type` | Type of compilation unit | 5+ |

The parsing logic adapts to different DWARF versions and formats:

```mermaid
flowchart TD
    Start["CU Parsing Start"] --> ReadLength["Read Initial Length<br/>(4 or 12 bytes)"]
    ReadLength --> CheckFormat{"Format?"}
    CheckFormat -->|"< 0xFFFFFF00"| Format32["32-bit DWARF Format"]
    CheckFormat -->|"0xFFFFFFFF"| Format64["64-bit DWARF Format"]
    
    Format32 --> ParseHeader32["Parse with 32-bit structs"]
    Format64 --> ParseHeader64["Parse with 64-bit structs"]
    
    ParseHeader32 --> CheckVersion{"DWARF Version"}
    ParseHeader64 --> CheckVersion
    
    CheckVersion -->|"< 5"| HeaderV4["Parse DWARFv4 Header<br/>abbrev_offset, address_size"]
    CheckVersion -->|">= 5"| HeaderV5["Parse DWARFv5 Header<br/>unit_type, address_size, abbrev_offset"]
    
    HeaderV4 --> CreateCU["Create CompileUnit Object"]
    HeaderV5 --> CreateCU
    CreateCU --> CacheAbbrev["Cache Abbreviation Table"]
```

**Compilation Unit Parsing Flow**

Sources: [elftools/dwarf/dwarfinfo.py:554-598](), [elftools/dwarf/structs.py:198-240]()

### CU Management and Caching

The `DWARFInfo` class maintains a cache of parsed compilation units for efficient access. CUs are parsed on-demand and cached based on their offsets in the debug info section:

```python
# Key methods in DWARFInfo for CU management:
def iter_CUs(self)                    # Iterate all CUs
def get_CU_containing(self, refaddr)  # Find CU containing an address  
def get_CU_at(self, offset)          # Get CU at specific offset
```

The caching mechanism uses binary search for efficient CU lookup when resolving references across compilation unit boundaries.

Sources: [elftools/dwarf/dwarfinfo.py:276-285](), [elftools/dwarf/dwarfinfo.py:206-258]()

## Debug Information Entries (DIEs)

### DIE Structure and Attributes

Each DIE represents a specific program element and consists of:
- A **tag** identifying the type of entity (e.g., `DW_TAG_subprogram` for functions)
- A set of **attributes** providing details about the entity
- A flag indicating whether it has **children** DIEs

```mermaid
classDiagram
    class DIE {
        +tag: str
        +has_children: bool
        +abbrev_code: int
        +attributes: OrderedDict
        +offset: int
        +size: int
        +get_parent()
        +iter_children()
        +get_DIE_from_attribute(name)
    }
    
    class AttributeValue {
        +name: str
        +form: str  
        +value: Any
        +raw_value: Any
        +offset: int
        +indirection_length: int
    }
    
    DIE "1" *-- "*" AttributeValue : "contains"
```

**DIE and Attribute Structure**

### DIE Parsing Process

DIE parsing follows the abbreviation-driven approach specified in the DWARF standard:

```mermaid
sequenceDiagram
    participant DIE as "DIE.__init__"
    participant Stream as "Debug Info Stream"  
    participant AbbrevTable as "Abbreviation Table"
    participant Structs as "DWARFStructs"
    
    DIE->>Stream: Read abbrev_code (ULEB128)
    
    alt abbrev_code == 0
        DIE->>DIE: Mark as null DIE
    else abbrev_code > 0
        DIE->>AbbrevTable: get_abbrev(abbrev_code)
        AbbrevTable->>DIE: Return abbrev_decl
        
        DIE->>DIE: Set tag and has_children
        
        loop For each attr_spec in abbrev_decl
            DIE->>Stream: Parse attribute value using form
            DIE->>Structs: Dwarf_dw_form[form].parse_stream()
            Structs->>DIE: Return raw_value
            DIE->>DIE: Translate value based on form
            DIE->>DIE: Store AttributeValue
        end
    end
```

**DIE Parsing Sequence**

Sources: [elftools/dwarf/die.py:223-276](), [elftools/dwarf/die.py:301-332]()

### Attribute Forms and Value Translation

DWARF uses various attribute forms to encode values efficiently. The DIE parsing handles form-specific value translation:

| Form Type | Description | Translation |
|-----------|-------------|-------------|
| `DW_FORM_string` | Inline string | Direct value |
| `DW_FORM_strp` | String table offset | Lookup in .debug_str |
| `DW_FORM_ref4` | 4-byte CU-relative reference | Add CU offset |  
| `DW_FORM_ref_addr` | Section-absolute reference | Direct offset |
| `DW_FORM_flag` | Boolean flag | Convert to True/False |
| `DW_FORM_indirect` | Indirect form encoding | Recursive resolution |

The translation logic handles both traditional forms and newer DWARF v5 indexed forms that reference offset tables.

Sources: [elftools/dwarf/die.py:301-332](), [elftools/dwarf/structs.py:275-336]()

## DIE Relationships and Navigation

### Parent-Child Relationships

DIEs form a tree structure within each compilation unit, where parent DIEs represent scopes or containers and children represent nested entities:

```mermaid
graph TD
    CU["CompileUnit"] --> TopDIE["Top DIE<br/>DW_TAG_compile_unit<br/>has_children=true"]
    
    TopDIE --> Func["DIE: Function<br/>DW_TAG_subprogram<br/>has_children=true"]
    TopDIE --> GlobalVar["DIE: Global Var<br/>DW_TAG_variable<br/>has_children=false"]
    TopDIE --> Struct["DIE: Struct Type<br/>DW_TAG_structure_type<br/>has_children=true"]
    
    Func --> Param1["DIE: Parameter<br/>DW_TAG_formal_parameter"]
    Func --> LocalVar["DIE: Local Var<br/>DW_TAG_variable"] 
    Func --> NullTerm1["Null DIE<br/>Children Terminator"]
    
    Struct --> Member1["DIE: Struct Member<br/>DW_TAG_member"]
    Struct --> Member2["DIE: Struct Member<br/>DW_TAG_member"]
    Struct --> NullTerm2["Null DIE<br/>Children Terminator"]
    
    GlobalVar --> NullTerm3["(No children)"]
```

**DIE Tree Structure Within a Compilation Unit**

### Navigation Methods

The `DIE` and `CompileUnit` classes provide several methods for navigating the DIE hierarchy:

```python
# Parent-child navigation
die.get_parent()        # Get parent DIE (or None for top DIE)  
die.iter_children()     # Iterate immediate children
die.iter_siblings()     # Iterate sibling DIEs

# CU-level iteration  
cu.iter_DIEs()          # Iterate all DIEs in depth-first order
cu.iter_DIE_children(die)  # Iterate children of specific DIE
```

The navigation implementation handles the flattened storage format of DIEs by using null DIE terminators to identify the bounds of child subtrees.

Sources: [elftools/dwarf/die.py:130-189](), [elftools/dwarf/compileunit.py:132-189]()

## Reference Resolution

### DIE References and Cross-References

DWARF uses several reference forms to link DIEs together across the debug information:

```mermaid
graph LR
    DIE1["DIE<br/>Function"] -->|"DW_FORM_ref4<br/>CU-relative"| DIE2["DIE<br/>Return Type"]
    DIE3["DIE<br/>Variable"] -->|"DW_FORM_ref_addr<br/>Section-absolute"| DIE4["DIE<br/>Type Definition"]
    DIE5["DIE<br/>Type Ref"] -->|"DW_FORM_ref_sig8<br/>Type signature"| TU["Type Unit<br/>.debug_types"]
    
    subgraph "Same CU"
        DIE1
        DIE2
    end
    
    subgraph "Different CU"
        DIE3
        DIE4
    end
    
    subgraph "Type Units"
        DIE5
        TU
    end
```

**DIE Reference Types and Targets**

### Reference Resolution Implementation

The library provides methods at both the DIE and DWARFInfo levels to resolve references:

```python
# DIE-level reference resolution
die.get_DIE_from_attribute('DW_AT_type')  # Follow type reference

# DWARFInfo-level resolution  
dwarfinfo.get_DIE_from_refaddr(refaddr)   # Resolve section offset
dwarfinfo.get_DIE_by_sig8(signature)     # Resolve type signature
dwarfinfo.get_CU_containing(refaddr)     # Find containing CU
```

The resolution process automatically handles different reference forms and can cross compilation unit boundaries when necessary.

Sources: [elftools/dwarf/die.py:106-129](), [elftools/dwarf/dwarfinfo.py:166-204]()

---

# Page: Line Programs

# Line Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/dwarf_util.py](elftools/dwarf/dwarf_util.py)
- [elftools/dwarf/lineprogram.py](elftools/dwarf/lineprogram.py)
- [test/test_arm_support.py](test/test_arm_support.py)
- [test/test_callframe.py](test/test_callframe.py)
- [test/test_dwarf_lineprogram.py](test/test_dwarf_lineprogram.py)
- [test/test_dwarf_structs.py](test/test_dwarf_structs.py)
- [test/test_elffile.py](test/test_elffile.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

Line programs are DWARF's mechanism for efficiently encoding the mapping between machine instruction addresses and source code locations (file, line, column). They provide the debugging information necessary to correlate executable code with its original source during debugging sessions.

This document covers the implementation of DWARF line number programs in pyelftools, including the state machine processing, opcode handling, and line table generation. For information about other DWARF components like compilation units and debug information entries, see [Compilation Units and DIEs](#5.1). For location expressions and lists, see [Location Lists and Expressions](#5.3).

## Core Architecture

The line program system is built around three main classes that work together to decode DWARF line number information:

### Line Program Processing Flow

```mermaid
graph TB
    subgraph "Input"
        Header["Line Program Header<br/>minimum_instruction_length<br/>default_is_stmt<br/>line_base, line_range<br/>opcode_base"]
        Stream["Debug Line Stream<br/>Binary opcode sequence"]
    end
    
    subgraph "LineProgram Class"
        LP["LineProgram<br/>program_start_offset<br/>program_end_offset<br/>_decode_line_program()"]
    end
    
    subgraph "State Machine"
        LS["LineState<br/>address, file, line<br/>column, is_stmt<br/>basic_block, end_sequence"]
        
        Opcodes["Opcode Processing<br/>Special: >= opcode_base<br/>Standard: 1 to opcode_base-1<br/>Extended: 0 + ext_opcode"]
    end
    
    subgraph "Output"
        LPE["LineProgramEntry<br/>command, is_extended<br/>args, state"]
        LineTable["Line Table<br/>Sorted by address<br/>Address → Source mapping"]
    end
    
    Header --> LP
    Stream --> LP
    LP --> LS
    LP --> Opcodes
    LS --> LPE
    Opcodes --> LPE
    LPE --> LineTable
    
    style LP fill:#e1f5fe
    style LS fill:#f3e5f5
    style LineTable fill:#e8f5e8
```

Sources: [elftools/dwarf/lineprogram.py:77-267]()

### Class Relationships

```mermaid
classDiagram
    class LineProgram {
        +stream
        +header
        +structs: DWARFStructs
        +program_start_offset
        +program_end_offset
        +get_entries() List[LineProgramEntry]
        -_decode_line_program()
        -_decoded_entries
    }
    
    class LineState {
        +address: int
        +file: int
        +line: int
        +column: int
        +op_index: int
        +is_stmt: bool
        +basic_block: bool
        +end_sequence: bool
        +prologue_end: bool
        +epilogue_begin: bool
        +isa: int
        +discriminator: int
    }
    
    class LineProgramEntry {
        +command: int
        +is_extended: bool
        +args: List
        +state: LineState
    }
    
    LineProgram --> LineProgramEntry : creates
    LineProgramEntry --> LineState : contains
    LineProgram --> LineState : manages
```

Sources: [elftools/dwarf/lineprogram.py:39-75](), [elftools/dwarf/lineprogram.py:77-109]()

## Line State Machine

The DWARF line program operates as a state machine where each register tracks different aspects of the current execution context. The state registers correspond to the "state machine registers" described in section 6.2.2 of the DWARF specification.

### State Registers

| Register | Type | Purpose |
|----------|------|---------|
| `address` | int | Current instruction address |
| `file` | int | Index into file table |
| `line` | int | Current line number |
| `column` | int | Current column number |
| `op_index` | int | Operation index within instruction |
| `is_stmt` | bool | Whether address is start of statement |
| `basic_block` | bool | Whether address is start of basic block |
| `end_sequence` | bool | Whether address is end of sequence |
| `prologue_end` | bool | Whether address is end of function prologue |
| `epilogue_begin` | bool | Whether address is start of function epilogue |
| `isa` | int | Instruction set architecture identifier |
| `discriminator` | int | Discriminates multiple blocks at same source location |

The state machine starts with default values, with `address=0`, `file=1`, `line=1`, and `is_stmt` set to the header's `default_is_stmt` value.

Sources: [elftools/dwarf/lineprogram.py:43-62]()

## Opcode Processing

Line programs encode instructions using three types of opcodes, each processed differently by the state machine:

### Opcode Classification Flow

```mermaid
graph TD
    OpcodeByte["Read Opcode Byte"]
    
    SpecialCheck{"opcode >= opcode_base?"}
    ExtendedCheck{"opcode == 0?"}
    StandardProc["Standard Opcode Processing<br/>DW_LNS_copy, DW_LNS_advance_pc<br/>DW_LNS_advance_line, etc."]
    
    SpecialProc["Special Opcode Processing<br/>Calculate line_addend<br/>Calculate address_addend<br/>Update state and emit entry"]
    
    ExtendedProc["Extended Opcode Processing<br/>Read instruction length<br/>Read extended opcode<br/>DW_LNE_end_sequence<br/>DW_LNE_set_address<br/>DW_LNE_define_file"]
    
    OpcodeByte --> SpecialCheck
    SpecialCheck -->|Yes| SpecialProc
    SpecialCheck -->|No| ExtendedCheck
    ExtendedCheck -->|Yes| ExtendedProc
    ExtendedCheck -->|No| StandardProc
```

Sources: [elftools/dwarf/lineprogram.py:149-266]()

### Special Opcodes

Special opcodes (values >= `opcode_base`) encode both line and address advances in a single byte using the formula:

```
adjusted_opcode = opcode - opcode_base
operation_advance = adjusted_opcode // line_range  
line_addend = line_base + (adjusted_opcode % line_range)
```

The address advance calculation considers the `maximum_operations_per_instruction` for VLIW architectures.

Sources: [elftools/dwarf/lineprogram.py:160-174]()

### Standard Opcodes

Standard opcodes (1 to `opcode_base-1`) include:

- `DW_LNS_copy`: Emit current state as new line table entry
- `DW_LNS_advance_pc`: Advance program counter
- `DW_LNS_advance_line`: Advance line number  
- `DW_LNS_set_file`: Set current file
- `DW_LNS_set_column`: Set current column
- `DW_LNS_negate_stmt`: Toggle statement flag
- `DW_LNS_set_basic_block`: Mark start of basic block
- `DW_LNS_const_add_pc`: Add constant to program counter
- `DW_LNS_fixed_advance_pc`: Advance PC by fixed amount

Sources: [elftools/dwarf/lineprogram.py:211-264]()

### Extended Opcodes

Extended opcodes (prefixed with 0) handle special operations:

- `DW_LNE_end_sequence`: Mark end of instruction sequence
- `DW_LNE_set_address`: Set absolute address
- `DW_LNE_define_file`: Add file entry to header
- `DW_LNE_set_discriminator`: Set discriminator for identical source locations

Sources: [elftools/dwarf/lineprogram.py:175-209]()

## Usage and API

### Getting Line Program Entries

The primary interface to line programs is through the `get_entries()` method:

```python
# Get all decoded entries for the line program
entries = line_program.get_entries()

# Filter for entries that create new line table rows
line_table_entries = [entry for entry in entries if entry.state is not None]
```

### Line Program Entry Structure

Each `LineProgramEntry` contains:
- `command`: The numeric opcode 
- `is_extended`: Boolean indicating extended opcode
- `args`: List of decoded opcode arguments
- `state`: `LineState` object if entry creates new table row, `None` otherwise

### State Management

The line program decoder automatically manages state transitions:

- Creates new `LineState` copies when emitting entries
- Resets specific registers after emitting entries (`discriminator`, `basic_block`, `prologue_end`, `epilogue_begin`)
- Reinitializes state machine after `DW_LNE_end_sequence`

Sources: [elftools/dwarf/lineprogram.py:110-122](), [elftools/dwarf/lineprogram.py:134-147]()

## Testing and Validation

The line program implementation is validated against DWARF specification samples and real-world binaries:

### Test Coverage

- **Specification Samples**: Tests based on figures 59 and 60 from DWARF v3 specification
- **DWARFv4 Features**: Testing of `DW_LNE_set_discriminator` opcode
- **State Verification**: Validation of state machine register values at each step

The test framework creates line programs from encoded byte streams and verifies the decoded entries match expected values.

Sources: [test/test_dwarf_lineprogram.py:15-123]()

---

# Page: Location Lists and Expressions

# Location Lists and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/common/construct_utils.py](elftools/common/construct_utils.py)
- [elftools/dwarf/abbrevtable.py](elftools/dwarf/abbrevtable.py)
- [elftools/dwarf/dwarf_expr.py](elftools/dwarf/dwarf_expr.py)
- [elftools/dwarf/enums.py](elftools/dwarf/enums.py)
- [elftools/dwarf/locationlists.py](elftools/dwarf/locationlists.py)
- [elftools/dwarf/ranges.py](elftools/dwarf/ranges.py)
- [test/test_dwarf_expr.py](test/test_dwarf_expr.py)
- [test/test_dwarf_locationattr.py](test/test_dwarf_locationattr.py)

</details>



This document covers DWARF location lists and location expressions, which provide mechanisms for describing where program variables, parameters, and values are located during execution. Location expressions use a stack-based virtual machine to compute addresses, while location lists associate different location expressions with specific program counter ranges.

For information about DWARF compilation units and debug information entries that contain location attributes, see [Compilation Units and DIEs](#5.1).

## DWARF Expression System

DWARF expressions are sequences of opcodes that form programs for a stack-based virtual machine. These expressions calculate memory locations, values, or perform other computations needed for debugging.

### Expression Parser Architecture

```mermaid
graph TB
    subgraph "Expression Input"
        ByteStream["bytes()"]
        ExprList["List[int]"]
    end
    
    subgraph "Parser Core"
        DWARFExprParser["DWARFExprParser"]
        DispatchTable["_dispatch_table"]
        ParseExpr["parse_expr()"]
    end
    
    subgraph "Opcodes & Operations"
        OpcodeMap["DW_OP_name2opcode"]
        OpcodeName["DW_OP_opcode2name"] 
        ArgParsers["Argument Parsers"]
    end
    
    subgraph "Output"
        DWARFExprOp["DWARFExprOp"]
        ParsedList["List[DWARFExprOp]"]
    end
    
    ByteStream --> ParseExpr
    ExprList --> ParseExpr
    
    DWARFExprParser --> DispatchTable
    ParseExpr --> OpcodeMap
    ParseExpr --> OpcodeName
    DispatchTable --> ArgParsers
    
    ParseExpr --> DWARFExprOp
    DWARFExprOp --> ParsedList
    
    style DWARFExprParser fill:#e1f5fe
    style ParseExpr fill:#e8f5e8
    style DWARFExprOp fill:#fff3e0
```

Sources: [elftools/dwarf/dwarf_expr.py:126-163]()

The `DWARFExprParser` class handles parsing of DWARF expressions. It maintains a dispatch table mapping opcodes to argument parsing functions, initialized during construction with DWARF structure information.

### Expression Opcodes and Operations

The system supports over 100 DWARF operation codes, organized into several categories:

| Category | Examples | Purpose |
|----------|----------|---------|
| Literals | `DW_OP_lit0`-`DW_OP_lit31`, `DW_OP_const1u` | Push constant values |
| Arithmetic | `DW_OP_plus`, `DW_OP_minus`, `DW_OP_mul` | Stack arithmetic operations |
| Memory | `DW_OP_deref`, `DW_OP_addr` | Memory access operations |
| Registers | `DW_OP_reg0`-`DW_OP_reg31`, `DW_OP_regx` | Register access |
| Control Flow | `DW_OP_bra`, `DW_OP_skip` | Conditional and unconditional branches |
| Stack | `DW_OP_dup`, `DW_OP_drop`, `DW_OP_swap` | Stack manipulation |

Sources: [elftools/dwarf/dwarf_expr.py:16-101](), [elftools/dwarf/dwarf_expr.py:113-118]()

### Parsed Expression Structure

Each parsed operation is represented as a `DWARFExprOp` namedtuple containing:

```python
DWARFExprOp = namedtuple('DWARFExprOp', 'op op_name args offset')
```

- `op`: Numeric opcode value
- `op_name`: String name of the operation (e.g., "DW_OP_plus") 
- `args`: List of parsed arguments for the operation
- `offset`: Byte offset within the expression where this operation begins

Sources: [elftools/dwarf/dwarf_expr.py:121-123]()

## Location Lists System

Location lists associate location expressions with specific program counter ranges, allowing variables to have different locations as the program executes.

### Location Lists Architecture

```mermaid
graph TB
    subgraph "Input Sections"
        DebugLoc[".debug_loc (DWARF ≤4)"]
        DebugLoclists[".debug_loclists (DWARF 5+)"]
    end
    
    subgraph "Parser Layer" 
        LocationListsPair["LocationListsPair"]
        LocationListsV4["LocationLists (v4)"]
        LocationListsV5["LocationLists (v5)"]
    end
    
    subgraph "Entry Types"
        LocationEntry["LocationEntry"]
        BaseAddressEntry["BaseAddressEntry"] 
        LocationViewPair["LocationViewPair"]
    end
    
    subgraph "Integration"
        LocationParser["LocationParser"]
        DIEAttributes["DIE Attributes"]
    end
    
    DebugLoc --> LocationListsPair
    DebugLoclists --> LocationListsPair
    LocationListsPair --> LocationListsV4
    LocationListsPair --> LocationListsV5
    
    LocationListsV4 --> LocationEntry
    LocationListsV4 --> BaseAddressEntry
    LocationListsV5 --> LocationEntry
    LocationListsV5 --> BaseAddressEntry
    LocationListsV5 --> LocationViewPair
    
    LocationParser --> LocationListsPair
    DIEAttributes --> LocationParser
    
    style LocationListsPair fill:#e1f5fe
    style LocationParser fill:#e8f5e8
    style LocationEntry fill:#fff3e0
```

Sources: [elftools/dwarf/locationlists.py:36-64](), [elftools/dwarf/locationlists.py:65-89]()

### Location List Entry Types

The system defines several entry types representing different kinds of location information:

**LocationEntry**: Represents a location expression valid within a specific address range
- `entry_offset`: Offset in the location lists section
- `entry_length`: Length of this entry in bytes
- `begin_offset`/`end_offset`: Address range where expression is valid
- `loc_expr`: The location expression (list of bytes)
- `is_absolute`: Whether addresses are absolute or relative to base

**BaseAddressEntry**: Sets a new base address for subsequent relative entries
- `entry_offset`: Offset in section
- `entry_length`: Length in bytes  
- `base_address`: New base address value

**LocationViewPair**: GNU extension for location view debugging
- `entry_offset`: Offset in section
- `begin`/`end`: View pair values

Sources: [elftools/dwarf/locationlists.py:15-18]()

### DWARF Version Handling

The system handles differences between DWARF v4 and v5 location list formats:

```mermaid
graph LR
    subgraph "DWARF v4 (.debug_loc)"
        V4Format["Address Pairs + Expression Length"]
        V4Terminator["0x0, 0x0 Terminator"]
        V4BaseAddr["Max Address = Base Address Entry"]
    end
    
    subgraph "DWARF v5 (.debug_loclists)"
        V5Format["Entry Type + Type-specific Data"]
        V5Types["DW_LLE_* Entry Types"]
        V5Terminator["DW_LLE_end_of_list"]
    end
    
    subgraph "Entry Translation"
        EntryTranslate["entry_translate dict"]
        TranslateFuncs["Translation Functions"]
    end
    
    V4Format --> EntryTranslate
    V5Types --> EntryTranslate
    EntryTranslate --> TranslateFuncs
    
    style V5Types fill:#e8f5e8
    style EntryTranslate fill:#fff3e0
```

Sources: [elftools/dwarf/locationlists.py:24-34](), [elftools/dwarf/locationlists.py:205-235](), [elftools/dwarf/locationlists.py:237-248]()

The `entry_translate` dictionary maps DWARF v5 entry types to conversion functions that produce standardized `LocationEntry` or `BaseAddressEntry` objects.

## Location Parsing Integration

The `LocationParser` class provides the interface between DIE attributes and the location list/expression system.

### Location Attribute Detection

```mermaid
graph TB
    subgraph "Attribute Analysis"
        AttrForm["Attribute Form"]
        AttrName["Attribute Name"] 
        DwarfVersion["DWARF Version"]
    end
    
    subgraph "Classification Logic"
        IsLocListPtr["_attribute_is_loclistptr_class()"]
        HasLocExpr["_attribute_has_loc_expr()"]
        HasLocList["_attribute_has_loc_list()"]
        IsConstant["_attribute_is_constant()"]
    end
    
    subgraph "Location Types"
        LocationExpr["LocationExpr Object"]
        LocationList["Location List"]
        NotLocation["Not Location Info"]
    end
    
    AttrForm --> IsLocListPtr
    AttrName --> IsLocListPtr
    DwarfVersion --> HasLocExpr
    DwarfVersion --> HasLocList
    
    IsLocListPtr --> HasLocExpr
    IsLocListPtr --> HasLocList
    HasLocExpr --> IsConstant
    HasLocList --> IsConstant
    
    HasLocExpr --> LocationExpr
    HasLocList --> LocationList
    IsConstant --> NotLocation
    
    style IsLocListPtr fill:#e1f5fe
    style HasLocExpr fill:#e8f5e8
    style HasLocList fill:#e8f5e8
```

Sources: [elftools/dwarf/locationlists.py:293-317](), [elftools/dwarf/locationlists.py:320-343](), [elftools/dwarf/locationlists.py:344-361]()

The parser distinguishes between:
- **Location expressions**: Inline expressions in attributes like `DW_FORM_exprloc` or `DW_FORM_block*`
- **Location lists**: References to location lists via `DW_FORM_sec_offset` or `DW_FORM_loclistx`
- **Constants**: Numeric values that aren't location information (e.g., structure member offsets)

### Supported Location Attributes

The system recognizes these DIE attributes as potentially containing location information:

| Attribute | Purpose |
|-----------|---------|
| `DW_AT_location` | Variable/parameter location |
| `DW_AT_frame_base` | Function frame base address |
| `DW_AT_data_member_location` | Structure member offset |
| `DW_AT_vtable_elem_location` | Virtual table element location |
| `DW_AT_call_value` | Call site parameter values |
| `DW_AT_GNU_call_site_*` | GNU call site extensions |

Sources: [elftools/dwarf/locationlists.py:345-361]()

## Implementation Details

### Expression Argument Parsing

The dispatch table system handles different argument patterns for DWARF operations:

- **No arguments**: Stack operations like `DW_OP_dup`, `DW_OP_plus`
- **Single values**: Constants, register numbers, offsets
- **Address values**: Target address for `DW_OP_addr`
- **Nested expressions**: `DW_OP_entry_value` containing sub-expressions
- **Type-specific blobs**: Operations with type DIE references

Sources: [elftools/dwarf/dwarf_expr.py:165-287]()

### Location List Iteration

The system provides iteration over location lists with support for:
- Sequential scanning of location list sections
- GNU location view pairs (`DW_AT_GNU_locviews`)
- DWARF v5 compilation unit organization
- Gap handling in location list sections

Sources: [elftools/dwarf/locationlists.py:100-193](), [elftools/dwarf/locationlists.py:194-202]()

This architecture allows pyelftools to handle the complexity of DWARF location information across different versions while providing a consistent interface for accessing variable location data during debugging operations.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwarf_decode_address.py](examples/dwarf_decode_address.py)
- [examples/dwarf_die_tree.py](examples/dwarf_die_tree.py)
- [examples/elf_low_high_api.py](examples/elf_low_high_api.py)
- [examples/elf_relocations.py](examples/elf_relocations.py)
- [examples/elf_show_debug_sections.py](examples/elf_show_debug_sections.py)
- [examples/elfclass_address_size.py](examples/elfclass_address_size.py)
- [examples/examine_dwarf_info.py](examples/examine_dwarf_info.py)

</details>



This page provides practical examples demonstrating how to use pyelftools for ELF and DWARF analysis tasks. The examples show common patterns, workflows, and best practices for analyzing binary files using the library's API. For detailed ELF-specific examples, see [Basic ELF Inspection](#6.1). For DWARF debug information analysis, see [DWARF Analysis Examples](#6.2).

## Purpose and Scope

The pyelftools examples directory contains complete, working scripts that demonstrate various aspects of ELF and DWARF file analysis. These examples serve as both learning tools and starting points for custom analysis applications. Each example follows a consistent pattern of opening an ELF file, extracting specific information, and presenting results in a readable format.

## Example Structure and Common Patterns

All pyelftools examples follow a consistent structure that demonstrates the library's core workflow:

```mermaid
graph TD
    FileOpen["Open Binary File"] --> ELFFile["Create ELFFile object"]
    ELFFile --> CheckType{"Check file type"}
    CheckType -->|Has DWARF| DWARFInfo["Get DWARFInfo context"]
    CheckType -->|ELF only| ELFSections["Access ELF sections"]
    DWARFInfo --> ProcessDWARF["Process DWARF data"]
    ELFSections --> ProcessELF["Process ELF data"]
    ProcessDWARF --> Output["Display results"]
    ProcessELF --> Output
```

### File Opening Pattern

Every example uses the same pattern for opening and initializing ELF files:

| Step | Code Pattern | Purpose |
|------|--------------|---------|
| File Opening | `with open(filename, 'rb') as f:` | Open binary file in read-only mode |
| ELF Creation | `elffile = ELFFile(f)` | Create ELFFile parser object |
| Capability Check | `elffile.has_dwarf_info()` | Check for DWARF debug information |
| Context Creation | `dwarfinfo = elffile.get_dwarf_info()` | Get DWARF processing context |

This pattern appears in [examples/dwarf_decode_address.py:23-32](), [examples/examine_dwarf_info.py:21-30](), and [examples/dwarf_die_tree.py:22-31]().

## Core Analysis Workflows

The examples demonstrate three primary analysis workflows based on the type of information being extracted:

```mermaid
graph TB
    subgraph "ELF Structure Analysis"
        ELFWorkflow["ELF File Analysis"]
        ELFWorkflow --> Sections["Section Analysis<br/>get_section_by_name()"]
        ELFWorkflow --> Segments["Segment Analysis<br/>iter_segments()"]
        ELFWorkflow --> Headers["Header Analysis<br/>elffile['e_*']"]
    end
    
    subgraph "DWARF Debug Analysis"  
        DWARFWorkflow["DWARF Info Analysis"]
        DWARFWorkflow --> CompileUnits["Compile Units<br/>iter_CUs()"]
        DWARFWorkflow --> DIETraversal["DIE Traversal<br/>iter_DIEs()"]
        DWARFWorkflow --> LinePrograms["Line Programs<br/>line_program_for_CU()"]
    end
    
    subgraph "Address Resolution"
        AddressWorkflow["Address Decoding"]
        AddressWorkflow --> FunctionName["Function Name<br/>decode_funcname()"]
        AddressWorkflow --> SourceLocation["Source Location<br/>decode_file_line()"]
    end
    
    ELFFile["ELFFile Object"] --> ELFWorkflow
    ELFFile --> DWARFWorkflow  
    DWARFWorkflow --> AddressWorkflow
```

### ELF Structure Analysis Workflow

The `ELFFile` class provides the primary interface for all ELF analysis tasks. Examples demonstrate both high-level and low-level API approaches:

- **High-level API**: Uses convenience methods like `get_section_by_name()` and `iter_sections()`
- **Low-level API**: Direct access to ELF structures using `elffile.structs` and manual parsing

The [examples/elf_low_high_api.py]() demonstrates both approaches for symbol table analysis, showing how the high-level API simplifies common tasks while the low-level API provides more control.

### DWARF Processing Workflow

DWARF analysis follows a hierarchical structure where `DWARFInfo` serves as the entry point:

| Component | Access Method | Purpose |
|-----------|---------------|---------|
| `DWARFInfo` | `elffile.get_dwarf_info()` | Main DWARF context |
| `CompileUnit` | `dwarfinfo.iter_CUs()` | Compilation unit iterator |
| `DIE` | `CU.iter_DIEs()` | Debug Information Entry iterator |
| Line Program | `dwarfinfo.line_program_for_CU(CU)` | Line number information |

This hierarchy is demonstrated in [examples/examine_dwarf_info.py:32-47]() and [examples/dwarf_die_tree.py:33-50]().

## Address Resolution Examples

Address-to-source mapping represents one of the most complex DWARF analysis tasks. The `dwarf_decode_address.py` example demonstrates two key functions:

```mermaid
graph LR
    Address["Input Address<br/>0x400503"] --> FuncDecoding["Function Decoding<br/>decode_funcname()"]
    Address --> LineDecoding["Line Decoding<br/>decode_file_line()"]
    
    FuncDecoding --> SubprogramDIE["Search DW_TAG_subprogram<br/>DIEs for address range"]
    LineDecoding --> LineProgram["Process line program<br/>entries for address"]
    
    SubprogramDIE --> FunctionName["Function Name<br/>DW_AT_name attribute"]
    LineProgram --> SourceInfo["Source File + Line<br/>file_entry + line number"]
```

The function decoding process searches through DIEs with `DW_TAG_subprogram` tags, checking address ranges defined by `DW_AT_low_pc` and `DW_AT_high_pc` attributes. The implementation handles DWARF v4 semantics where `DW_AT_high_pc` can be either an absolute address or offset [examples/dwarf_decode_address.py:50-73]().

Line decoding processes line program entries to find the source location corresponding to an address. This requires handling line program state machines and understanding DWARF version differences [examples/dwarf_decode_address.py:76-104]().

## API Abstraction Levels

The library provides multiple levels of abstraction for different use cases:

```mermaid
graph TB
    subgraph "High-Level API"
        HighLevel["Convenience Methods"]
        HighLevel --> GetSection["get_section_by_name()"]
        HighLevel --> IterSections["iter_sections()"]
        HighLevel --> HasDWARF["has_dwarf_info()"]
    end
    
    subgraph "Medium-Level API"
        MediumLevel["Structured Access"]
        MediumLevel --> SectionObjects["Section Objects<br/>RelocationSection, SymbolTableSection"]
        MediumLevel --> DWARFObjects["DWARF Objects<br/>CompileUnit, DIE"]
    end
    
    subgraph "Low-Level API"
        LowLevel["Direct Structure Access"]
        LowLevel --> ELFStructs["elffile.structs<br/>Elf_Shdr, Elf_Phdr"]
        LowLevel --> DWARFStructs["DWARF Structs<br/>Binary format parsing"]
    end
    
    HighLevel --> MediumLevel
    MediumLevel --> LowLevel
```

The [examples/elf_low_high_api.py:29-55]() demonstrates low-level section header parsing using `elffile.structs.Elf_Shdr.parse_stream()`, while [examples/elf_low_high_api.py:57-83]() shows the equivalent high-level approach using `get_section_by_name()`.

## Error Handling and Validation

Examples demonstrate proper error handling patterns for common scenarios:

| Error Type | Detection Method | Example Location |
|------------|------------------|------------------|
| Missing DWARF | `has_dwarf_info()` check | [examples/examine_dwarf_info.py:24-26]() |
| Missing Sections | `isinstance()` type check | [examples/elf_relocations.py:31-32]() |
| Missing Attributes | `try/except KeyError` | [examples/dwarf_decode_address.py:71-72]() |
| File Access | Standard file operations | All examples use `with open()` pattern |

The address decoding example shows robust attribute access using try-except blocks to handle DIEs that may not have required attributes like `DW_AT_low_pc` or `DW_AT_high_pc`.

## Example Categories

The examples fall into distinct categories based on their analysis focus:

| Category | Examples | Key Classes Used |
|----------|----------|------------------|
| Basic ELF | `elf_low_high_api.py`, `elf_show_debug_sections.py` | `ELFFile`, `SymbolTableSection` |
| ELF Sections | `elf_relocations.py` | `RelocationSection` |
| DWARF Structure | `examine_dwarf_info.py`, `dwarf_die_tree.py` | `DWARFInfo`, `CompileUnit`, `DIE` |
| Address Analysis | `dwarf_decode_address.py` | Line programs, DIE traversal |
| File Properties | `elfclass_address_size.py` | ELF header fields, CU headers |

Each category demonstrates specific aspects of the pyelftools API while following the consistent file processing pattern established across all examples.

**Sources:** [examples/dwarf_decode_address.py](), [examples/examine_dwarf_info.py](), [examples/dwarf_die_tree.py](), [examples/elf_relocations.py](), [examples/elf_low_high_api.py](), [examples/elfclass_address_size.py](), [examples/elf_show_debug_sections.py]()

---

# Page: Basic ELF Inspection

# Basic ELF Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/elf_low_high_api.py](examples/elf_low_high_api.py)
- [examples/elf_relocations.py](examples/elf_relocations.py)
- [examples/elf_show_debug_sections.py](examples/elf_show_debug_sections.py)
- [examples/elfclass_address_size.py](examples/elfclass_address_size.py)

</details>



## Purpose and Scope

This document provides practical examples for performing basic ELF file analysis using pyelftools. It covers fundamental operations such as examining ELF headers, iterating through sections, accessing symbol tables, and processing relocations. The examples demonstrate both high-level convenience APIs and low-level direct structure access patterns.

For DWARF debug information analysis, see [DWARF Analysis Examples](#6.2). For detailed information about ELF file structure processing, see [ELF File Processing](#2.1).

## ELF File Access Patterns

### Basic File Opening and Header Inspection

The fundamental pattern for ELF analysis begins with opening a binary file and creating an `ELFFile` instance:

**ELF File Opening Pattern**
```mermaid
flowchart TD
    BinaryFile["Binary ELF File"] --> FileStream["file stream (rb mode)"]
    FileStream --> ELFFileInit["ELFFile(stream)"]
    ELFFileInit --> ELFFileObj["ELFFile object"]
    ELFFileObj --> HeaderAccess["elffile['e_field']"]
    ELFFileObj --> SectionAccess["elffile.iter_sections()"]
    ELFFileObj --> HighLevelAPI["elffile.get_section_by_name()"]
```

The `ELFFile` class provides access to ELF header fields through dictionary-style access and offers both iteration and direct access methods for sections. Key header fields include `e_shnum` (section count), `e_shoff` (section header offset), and `e_shentsize` (section header entry size).

*Sources: [examples/elf_low_high_api.py:23-27](), [examples/elf_low_high_api.py:36](), [examples/elf_low_high_api.py:63]()*

### ELF Class and Architecture Detection

**ELF Architecture Detection Flow**
```mermaid
flowchart LR
    ELFFile["ELFFile"] --> elfclass["elfclass attribute"]
    ELFFile --> has_dwarf["has_dwarf_info()"]
    elfclass --> ELFCLASS32["32-bit"]
    elfclass --> ELFCLASS64["64-bit"]
    has_dwarf --> DWARFInfo["get_dwarf_info()"]
    DWARFInfo --> CUs["iter_CUs()"]
    CUs --> AddressSize["CU['address_size']"]
```

The `elfclass` attribute indicates whether the ELF file is 32-bit or 64-bit, while compilation units provide address size information for DWARF-enabled binaries.

*Sources: [examples/elfclass_address_size.py:22-23](), [examples/elfclass_address_size.py:25-31]()*

## Section Processing

### Section Enumeration and Filtering

**Section Discovery Pattern**
```mermaid
flowchart TD
    ELFFile["ELFFile"] --> iter_sections["iter_sections()"]
    iter_sections --> Section["Section object"]
    Section --> SectionName["section.name"]
    Section --> SectionHeader["section['sh_type']"]
    SectionName --> NameFilter["section.name.startswith('.debug')"]
    SectionHeader --> TypeFilter["section['sh_type'] == 'SHT_SYMTAB'"]
```

Section iteration provides access to all sections in the ELF file, allowing filtering by name patterns (such as `.debug` sections) or by section type constants.

*Sources: [examples/elf_show_debug_sections.py:23-25](), [examples/elf_low_high_api.py:44]()*

### Section Access Methods Comparison

| Method | API Level | Use Case | Example |
|--------|-----------|----------|---------|
| `iter_sections()` | High | Section enumeration | `for section in elffile.iter_sections()` |
| `get_section_by_name()` | High | Direct section access | `section = elffile.get_section_by_name('.symtab')` |
| `structs.Elf_Shdr.parse_stream()` | Low | Manual header parsing | `section_header = elffile.structs.Elf_Shdr.parse_stream(stream)` |

*Sources: [examples/elf_low_high_api.py:39-44](), [examples/elf_low_high_api.py:64]()*

## Symbol Table Processing

### High-Level Symbol Table Access

**Symbol Table Processing Flow**
```mermaid
flowchart TD
    ELFFile["ELFFile"] --> GetSymTab["get_section_by_name('.symtab')"]
    GetSymTab --> SymTabSection["SymbolTableSection"]
    SymTabSection --> NumSymbols["num_symbols()"]
    SymTabSection --> GetSymbol["get_symbol(index)"]
    GetSymbol --> SymbolName["symbol.name"]
    SymbolName --> SymbolData["Symbol attributes"]
```

The `SymbolTableSection` class provides convenient methods for symbol enumeration and access, including `num_symbols()` for count and `get_symbol()` for indexed access.

*Sources: [examples/elf_low_high_api.py:78-82]()*

### Low-Level vs High-Level API Comparison

The codebase demonstrates both approaches for accessing the same data:

**Low-Level API Pattern:**
- Manual section header parsing using `elffile.structs.Elf_Shdr.parse_stream()`
- Direct offset calculations with `elffile['e_shoff']` and `elffile['e_shentsize']`
- Section names as numeric pointers requiring string table resolution

**High-Level API Pattern:**
- Section objects with decoded names and convenient methods
- Automatic type detection (e.g., `SymbolTableSection` instances)
- Direct access methods like `get_section_by_name()`

*Sources: [examples/elf_low_high_api.py:29-55](), [examples/elf_low_high_api.py:57-83]()*

## Relocation Processing

### Relocation Section Analysis

**Relocation Processing Architecture**
```mermaid
flowchart TD
    ELFFile["ELFFile"] --> GetRelaSection["get_section_by_name('.rela.dyn')"]
    GetRelaSection --> RelocationSection["RelocationSection"]
    RelocationSection --> isinstance["isinstance(section, RelocationSection)"]
    RelocationSection --> NumRelocations["num_relocations()"]
    RelocationSection --> IterRelocations["iter_relocations()"]
    IterRelocations --> RelocationEntry["Relocation entry"]
    RelocationEntry --> IsRELA["reloc.is_RELA()"]
    RelocationEntry --> Offset["reloc['r_offset']"]
```

Relocation sections require type checking with `isinstance(section, RelocationSection)` before processing. Each relocation entry provides access to fields like `r_offset` and type information through `is_RELA()`.

*Sources: [examples/elf_relocations.py:29-41]()*

### Relocation Entry Attributes

| Attribute | Description | Access Pattern |
|-----------|-------------|----------------|
| `r_offset` | Address where relocation applies | `reloc['r_offset']` |
| Type | REL vs RELA format | `reloc.is_RELA()` |
| Count | Number of relocations | `section.num_relocations()` |

*Sources: [examples/elf_relocations.py:35](), [examples/elf_relocations.py:38](), [examples/elf_relocations.py:40]()*

## Common Inspection Patterns

### File Processing Template

The examples follow a consistent pattern for ELF file processing:

1. Open file in binary read mode (`'rb'`)
2. Create `ELFFile` instance with file stream
3. Perform analysis using high-level or low-level APIs
4. Access section data through appropriate section classes
5. Extract and process specific information

This pattern supports both single-file analysis and batch processing operations.

*Sources: [examples/elf_relocations.py:20-41](), [examples/elf_low_high_api.py:21-27]()*

### Debug Section Discovery

**Debug Section Identification**
```mermaid
flowchart LR
    ELFFile["ELFFile"] --> IterSections["iter_sections()"]
    IterSections --> CheckName["section.name.startswith('.debug')"]
    CheckName --> DebugSection["Debug section found"]
    DebugSection --> SectionName["section.name"]
```

Debug sections follow the `.debug` prefix convention and can be systematically identified through name-based filtering during section iteration.

*Sources: [examples/elf_show_debug_sections.py:23-25]()*

---

# Page: DWARF Analysis Examples

# DWARF Analysis Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwarf_decode_address.py](examples/dwarf_decode_address.py)
- [examples/dwarf_die_tree.py](examples/dwarf_die_tree.py)
- [examples/examine_dwarf_info.py](examples/examine_dwarf_info.py)

</details>



## Purpose and Scope

This document provides practical examples demonstrating how to use pyelftools for DWARF debug information analysis. The examples cover address decoding, DIE (Debug Information Entry) tree traversal, and debug info extraction workflows. These examples serve as implementation patterns for common DWARF analysis tasks.

For detailed information about the underlying DWARF processing architecture, see [DWARF Processing Details](#5). For basic ELF file operations that may precede DWARF analysis, see [Basic ELF Inspection](#6.1).

## DWARF Analysis Workflow Overview

The following diagram shows how the example scripts utilize the core DWARF processing pipeline:

```mermaid
graph TB
    subgraph "Example Scripts"
        DecodeAddr[dwarf_decode_address.py<br/>"Address to Source Mapping"]
        ExamineInfo[examine_dwarf_info.py<br/>"Basic DWARF Inspection"]
        DIETree[dwarf_die_tree.py<br/>"DIE Tree Traversal"]
    end
    
    subgraph "Core DWARF Components"
        ELFFile[ELFFile<br/>"elffile.has_dwarf_info()"]
        DWARFInfo[DWARFInfo<br/>"elffile.get_dwarf_info()"]
        CompileUnit[CompileUnit<br/>"dwarfinfo.iter_CUs()"]
        DIE[DIE<br/>"CU.iter_DIEs()"]
        LineProgram[LineProgram<br/>"dwarfinfo.line_program_for_CU()"]
    end
    
    subgraph "DWARF Data Access"
        DIEAttrs[DIE.attributes<br/>"DW_AT_low_pc, DW_AT_high_pc, DW_AT_name"]
        LineState[LineProgram.get_entries<br/>"entry.state.address, file, line"]
        DIETree_Access[DIE.iter_children<br/>"Recursive tree traversal"]
    end
    
    DecodeAddr --> ELFFile
    ExamineInfo --> ELFFile
    DIETree --> ELFFile
    
    ELFFile --> DWARFInfo
    DWARFInfo --> CompileUnit
    CompileUnit --> DIE
    CompileUnit --> LineProgram
    
    DecodeAddr --> DIEAttrs
    DecodeAddr --> LineState
    ExamineInfo --> DIEAttrs
    DIETree --> DIETree_Access
```

Sources: [examples/dwarf_decode_address.py:21-40](), [examples/examine_dwarf_info.py:19-47](), [examples/dwarf_die_tree.py:20-51]()

## Address Decoding Analysis

The address decoding example demonstrates how to map memory addresses back to source code locations and function names. This is a fundamental debugging operation that requires coordinated access to both DIE attributes and line program information.

### Address Decoding Workflow

```mermaid
graph LR
    subgraph "Input"
        TargetAddr[Target Address<br/>"0x400503"]
        ELFBinary[ELF Binary<br/>"Debug Info Present"]
    end
    
    subgraph "Function Name Resolution"
        IterCUs[dwarfinfo.iter_CUs<br/>"Iterate Compile Units"]
        IterDIEs[CU.iter_DIEs<br/>"Find DW_TAG_subprogram"]
        CheckRange[Address Range Check<br/>"DW_AT_low_pc <= addr < DW_AT_high_pc"]
        ExtractName[Extract Function Name<br/>"DIE.attributes['DW_AT_name']"]
    end
    
    subgraph "Source Location Resolution"
        GetLineProgram[dwarfinfo.line_program_for_CU<br/>"Line Program Access"]
        IterEntries[lineprog.get_entries<br/>"Line Program Entries"]
        FindRange[Find Address Range<br/>"prevstate.address <= addr < entry.state.address"]
        ExtractLocation[Extract File/Line<br/>"filename, line number"]
    end
    
    subgraph "Output"
        FunctionName[Function Name<br/>"decode_funcname()"]
        SourceFile[Source Filename<br/>"decode_file_line()"]
        LineNumber[Line Number<br/>"decode_file_line()"]
    end
    
    TargetAddr --> IterCUs
    ELFBinary --> IterCUs
    
    IterCUs --> IterDIEs
    IterDIEs --> CheckRange
    CheckRange --> ExtractName
    ExtractName --> FunctionName
    
    IterCUs --> GetLineProgram
    GetLineProgram --> IterEntries
    IterEntries --> FindRange
    FindRange --> ExtractLocation
    ExtractLocation --> SourceFile
    ExtractLocation --> LineNumber
```

Sources: [examples/dwarf_decode_address.py:34-39](), [examples/dwarf_decode_address.py:42-73](), [examples/dwarf_decode_address.py:76-104]()

### Function Name Decoding Implementation

The `decode_funcname` function locates the function containing a given address by examining `DW_TAG_subprogram` DIEs:

| Step | Operation | Code Pattern |
|------|-----------|--------------|
| 1 | Iterate compilation units | `for CU in dwarfinfo.iter_CUs()` |
| 2 | Iterate DIEs in each CU | `for DIE in CU.iter_DIEs()` |
| 3 | Filter subprogram DIEs | `if DIE.tag == 'DW_TAG_subprogram'` |
| 4 | Extract address range | `lowpc = DIE.attributes['DW_AT_low_pc'].value` |
| 5 | Handle high_pc attribute class | `describe_form_class(highpc_attr.form)` |
| 6 | Check address containment | `if lowpc <= address < highpc` |
| 7 | Return function name | `return DIE.attributes['DW_AT_name'].value` |

The implementation handles DWARF v4 semantics for the `DW_AT_high_pc` attribute, where the attribute class determines interpretation as either an absolute address or offset from `DW_AT_low_pc`.

Sources: [examples/dwarf_decode_address.py:47-73]()

### Source Location Decoding Implementation

The `decode_file_line` function uses line program information to map addresses to source locations:

| Step | Operation | Implementation Detail |
|------|-----------|----------------------|
| 1 | Access line program | `lineprog = dwarfinfo.line_program_for_CU(CU)` |
| 2 | Handle DWARF version differences | `delta = 1 if lineprog.header.version < 5 else 0` |
| 3 | Iterate line program entries | `for entry in lineprog.get_entries()` |
| 4 | Track state transitions | `prevstate` and `entry.state` comparison |
| 5 | Find address range | `prevstate.address <= address < entry.state.address` |
| 6 | Extract file information | `lineprog['file_entry'][prevstate.file - delta].name` |
| 7 | Extract line number | `line = prevstate.line` |

Sources: [examples/dwarf_decode_address.py:79-104]()

## DIE Tree Traversal

The DIE tree example demonstrates recursive traversal of the hierarchical structure of Debug Information Entries within compilation units.

### DIE Traversal Implementation Pattern

```mermaid
graph TD
    subgraph "Compilation Unit Processing"
        GetCU[dwarfinfo.iter_CUs<br/>"Iterate Compilation Units"]
        GetTopDIE[CU.get_top_DIE<br/>"Root DIE Access"]
        ShowCUInfo[Display CU Information<br/>"cu_offset, unit_length"]
    end
    
    subgraph "Recursive DIE Processing"
        ProcessDIE[die_info_rec<br/>"Recursive Function"]
        ShowDIETag[Display DIE Tag<br/>"die.tag"]
        IterChildren[die.iter_children<br/>"Child DIE Iterator"]
        RecurseChildren[Recursive Call<br/>"die_info_rec(child, child_indent)"]
    end
    
    subgraph "Output Formatting"
        IndentLevel[Indent Management<br/>"indent_level parameter"]
        TreeVisualization[Hierarchical Display<br/>"Visual tree structure"]
    end
    
    GetCU --> GetTopDIE
    GetTopDIE --> ShowCUInfo
    GetTopDIE --> ProcessDIE
    
    ProcessDIE --> ShowDIETag
    ProcessDIE --> IterChildren
    IterChildren --> RecurseChildren
    RecurseChildren --> ProcessDIE
    
    ProcessDIE --> IndentLevel
    IndentLevel --> TreeVisualization
```

Sources: [examples/dwarf_die_tree.py:33-51](), [examples/dwarf_die_tree.py:53-61]()

The recursive `die_info_rec` function implements depth-first traversal with indentation management for visual tree representation. Each DIE's tag is displayed with appropriate indentation reflecting its depth in the hierarchy.

Sources: [examples/dwarf_die_tree.py:53-61]()

## Basic DWARF Information Examination

The examine DWARF info example provides a foundation for DWARF analysis by demonstrating compilation unit iteration and top-level DIE access patterns.

### DWARF Examination Workflow

| Operation | Method | Purpose |
|-----------|--------|---------|
| Check DWARF presence | `elffile.has_dwarf_info()` | Verify debug information availability |
| Access DWARF context | `elffile.get_dwarf_info()` | Obtain `DWARFInfo` object |
| Iterate compilation units | `dwarfinfo.iter_CUs()` | Process each compilation unit |
| Access top DIE | `CU.get_top_DIE()` | Get compilation unit root DIE |
| Extract source path | `top_DIE.get_full_path()` | Get original source file path |

The example demonstrates the standard initialization pattern for DWARF processing and shows how to access fundamental compilation unit information including offsets, lengths, and source file paths.

Sources: [examples/examine_dwarf_info.py:24-47]()

## Common Implementation Patterns

### DWARF Processing Initialization

All DWARF analysis examples follow this initialization pattern:

```python
with open(filename, 'rb') as f:
    elffile = ELFFile(f)
    if not elffile.has_dwarf_info():
        return
    dwarfinfo = elffile.get_dwarf_info()
```

### Compilation Unit Iteration

Standard pattern for processing all compilation units:

```python
for CU in dwarfinfo.iter_CUs():
    # CU processing logic
    top_DIE = CU.get_top_DIE()
```

### DIE Attribute Access

Robust attribute access with exception handling:

```python
try:
    attribute_value = DIE.attributes['DW_AT_attribute_name'].value
except KeyError:
    # Handle missing attribute
    continue
```

### Line Program Processing

Line program iteration for address mapping:

```python
lineprog = dwarfinfo.line_program_for_CU(CU)
for entry in lineprog.get_entries():
    if entry.state is None:
        continue
    # Process line program state
```

Sources: [examples/dwarf_decode_address.py:23-32](), [examples/examine_dwarf_info.py:22-30](), [examples/dwarf_die_tree.py:22-31](), [examples/dwarf_decode_address.py:47-72](), [examples/dwarf_decode_address.py:81-95]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [scripts/readelf.py](scripts/readelf.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)
- [test/test_arm_support.py](test/test_arm_support.py)
- [test/test_callframe.py](test/test_callframe.py)
- [test/test_dwarf_lineprogram.py](test/test_dwarf_lineprogram.py)
- [test/test_dwarf_structs.py](test/test_dwarf_structs.py)
- [test/test_elffile.py](test/test_elffile.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document covers the comprehensive testing infrastructure and development practices used in pyelftools. The testing framework ensures compatibility with reference implementations, validates core functionality through unit tests, and maintains code quality through automated continuous integration.

For information about the core library architecture being tested, see [Core Architecture](#2). For usage examples that demonstrate the library's capabilities, see [Usage Examples](#6).

## Testing Framework Overview

The pyelftools testing infrastructure is built around three main pillars: comparison testing against reference implementations, comprehensive unit testing, and automated validation of examples. This multi-layered approach ensures both functional correctness and compatibility with established tools.

**Testing Infrastructure Components**

```mermaid
graph TB
    subgraph "Comparison Testing"
        ReadElfTests["test/run_readelf_tests.py<br/>GNU readelf Comparison"]
        DwarfDumpTests["test/run_dwarfdump_tests.py<br/>llvm-dwarfdump Comparison"]
    end
    
    subgraph "Unit Testing"
        AllUnittests["test/run_all_unittests.py<br/>Unit Test Runner"]
        TestDwarfLineprogram["test/test_dwarf_lineprogram.py<br/>LineProgram Tests"]
        TestCallframe["test/test_callframe.py<br/>CallFrame Tests"]
        TestUtils["test/test_utils.py<br/>Utilities Tests"]
        TestElffile["test/test_elffile.py<br/>ELF File Tests"]
        TestArmSupport["test/test_arm_support.py<br/>ARM Architecture Tests"]
        TestDwarfStructs["test/test_dwarf_structs.py<br/>DWARF Structure Tests"]
    end
    
    subgraph "Example Validation"
        ExampleTests["test/run_examples_test.py<br/>Example Script Validation"]
    end
    
    subgraph "Reference Tools"
        GNUReadElf["GNU readelf<br/>System Binary"]
        LLVMDwarfDump["llvm-dwarfdump<br/>System Binary"]
    end
    
    subgraph "Test Data"
        TestFiles["test/testfiles_for_*/<br/>Sample ELF Binaries"]
    end
    
    subgraph "CI Pipeline"
        GitHubActions[".github/workflows/ci.yml<br/>Automated Testing"]
    end
    
    ReadElfTests --> GNUReadElf
    ReadElfTests --> TestFiles
    DwarfDumpTests --> LLVMDwarfDump
    DwarfDumpTests --> TestFiles
    AllUnittests --> TestDwarfLineprogram
    AllUnittests --> TestCallframe
    AllUnittests --> TestUtils
    AllUnittests --> TestElffile
    AllUnittests --> TestArmSupport
    AllUnittests --> TestDwarfStructs
    ExampleTests --> TestFiles
    GitHubActions --> ReadElfTests
    GitHubActions --> AllUnittests
    GitHubActions --> ExampleTests
```

Sources: [test/run_readelf_tests.py:1-327](), [.github/workflows/ci.yml:1-28]()

## Comparison Testing Infrastructure

The backbone of pyelftools testing is the comparison against reference implementations, particularly GNU readelf. The `run_readelf_tests.py` script orchestrates this process by executing both the reference tool and the pyelftools implementation on the same test files, then comparing their outputs.

**Comparison Testing Workflow**

```mermaid
graph LR
    subgraph "Test Discovery"
        DiscoverTestfiles["discover_testfiles()"]
        TestFilesDir["test/testfiles_for_readelf/"]
    end
    
    subgraph "Test Execution"
        RunTestOnFile["run_test_on_file()"]
        ReadelfPath["READELF_PATH<br/>(GNU readelf)"]
        ScriptsReadelf["scripts/readelf.py<br/>(pyelftools)"]
    end
    
    subgraph "Output Comparison"
        CompareOutput["compare_output()"]
        PrepareLines["prepare_lines()"]
        OutputNormalization["Output Normalization<br/>Whitespace, Hex Format"]
    end
    
    subgraph "Test Options"
        ElfHeader["-e (ELF Header)"]
        DynamicSection["-d (Dynamic Section)"]
        SymbolTables["-s (Symbol Tables)"]
        Notes["-n (Notes)"]
        Relocations["-r (Relocations)"]
        HexDump["-x.text (Hex Dump)"]
        DebugInfo["--debug-dump=info"]
        DebugFrames["--debug-dump=frames"]
    end
    
    DiscoverTestfiles --> TestFilesDir
    TestFilesDir --> RunTestOnFile
    RunTestOnFile --> ReadelfPath
    RunTestOnFile --> ScriptsReadelf
    ReadelfPath --> CompareOutput
    ScriptsReadelf --> CompareOutput
    CompareOutput --> PrepareLines
    PrepareLines --> OutputNormalization
    RunTestOnFile --> ElfHeader
    RunTestOnFile --> DynamicSection
    RunTestOnFile --> SymbolTables
    RunTestOnFile --> Notes
    RunTestOnFile --> Relocations
    RunTestOnFile --> HexDump
    RunTestOnFile --> DebugInfo
    RunTestOnFile --> DebugFrames
```

The comparison testing supports a comprehensive set of readelf options, defined in the `options` list within `run_test_on_file()`. Key features include:

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `-e` | ELF header information | [scripts/readelf.py:118-175]() |
| `-d` | Dynamic section contents | [scripts/readelf.py:502-558]() |
| `-s` | Symbol table information | [scripts/readelf.py:428-501]() |
| `-r` | Relocation information | [scripts/readelf.py:573-657]() |
| `--debug-dump=info` | DWARF debug information | [scripts/readelf.py:1184-1284]() |
| `--debug-dump=frames` | Call frame information | [scripts/readelf.py:1640-1790]() |

Sources: [test/run_readelf_tests.py:53-142](), [scripts/readelf.py:98-3158]()

## Unit Testing Framework

The unit testing framework uses Python's standard `unittest` module to validate individual components. Each major subsystem has dedicated test modules that verify functionality in isolation.

**Unit Test Architecture**

```mermaid
graph TB
    subgraph "Test Organization"
        TestRunner["test/run_all_unittests.py"]
    end
    
    subgraph "DWARF Testing"
        TestDwarfLineprogram["TestLineProgram"]
        TestCallframe["TestCallFrame"]
        TestDwarfStructs["TestDWARFStructs"]
        MakeProgramInStream["_make_program_in_stream()"]
        AssertLineState["assertLineState()"]
        AssertInstruction["assertInstruction()"]
    end
    
    subgraph "ELF Testing"
        TestElffile["TestMap<br/>TestSectionFilter"]
        TestArmSupport["TestARMSupport"]
        MockELF["MockELF<br/>(Test Double)"]
        AddressOffsets["address_offsets()"]
    end
    
    subgraph "Utility Testing"
        TestUtils["TestUtils"]
        TestParseCstring["Test_parse_cstring_from_stream"]
        TestPreserveStreamPos["Test_preserve_stream_pos"]
        TestMergeDicts["Test_merge_dicts"]
    end
    
    subgraph "Test Data"
        TestFilesUnittests["test/testfiles_for_unittests/"]
        SimpleGccElfArm["simple_gcc.elf.arm"]
        ArmExidxTestSo["arm_exidx_test.so"]
        SimpleMipselElf["simple_mipsel.elf"]
    end
    
    TestRunner --> TestDwarfLineprogram
    TestRunner --> TestCallframe
    TestRunner --> TestDwarfStructs
    TestRunner --> TestElffile
    TestRunner --> TestArmSupport
    TestRunner --> TestUtils
    TestDwarfLineprogram --> MakeProgramInStream
    TestDwarfLineprogram --> AssertLineState
    TestCallframe --> AssertInstruction
    TestElffile --> MockELF
    TestElffile --> AddressOffsets
    TestUtils --> TestParseCstring
    TestUtils --> TestPreserveStreamPos
    TestUtils --> TestMergeDicts
    TestDwarfLineprogram --> TestFilesUnittests
    TestArmSupport --> SimpleGccElfArm
    TestElffile --> ArmExidxTestSo
    TestCallframe --> SimpleMipselElf
```

Key unit test patterns include:

**Test Helper Methods**: Many test classes implement custom assertion methods for domain-specific validation:
- `assertLineState()` in `TestLineProgram` for validating DWARF line program states
- `assertInstruction()` in `TestCallFrame` for verifying call frame instructions
- `_make_program_in_stream()` for creating test DWARF line programs

**Mock Objects**: The framework uses mock objects like `MockELF` in `TestMap` to test specific functionality without requiring full ELF files.

**Test Data Files**: Unit tests reference specific test files in `test/testfiles_for_unittests/` for architecture-specific and feature-specific testing.

Sources: [test/test_dwarf_lineprogram.py:15-126](), [test/test_callframe.py:21-223](), [test/test_elffile.py:13-65](), [test/test_utils.py:15-68]()

## Test Data Management

The testing framework relies on carefully curated test data organized into specific directories based on testing type and reference tools.

**Test Data Organization**

```mermaid
graph TB
    subgraph "Test File Directories"
        TestfilesReadelf["test/testfiles_for_readelf/<br/>Comparison Test Data"]
        TestfilesDwarfdump["test/testfiles_for_dwarfdump/<br/>DWARF Comparison Data"]
        TestfilesUnittests["test/testfiles_for_unittests/<br/>Unit Test Data"]
    end
    
    subgraph "File Discovery"
        DiscoverTestfiles["discover_testfiles(rootdir)"]
        ElfExtension["*.elf filter"]
    end
    
    subgraph "Specialized Test Files"
        DwarfDebugTypes["dwarf_debug_types.elf<br/>(Skip frames tests)"]
        DwarfV4cie["dwarf_v4cie*<br/>(Skip frames-interp)"]
        CoreFiles["core* files<br/>(Skip notes tests)"]
        EabiFiles["*-eabi-* files<br/>(ARM-specific tests)"]
    end
    
    subgraph "Test File Properties"
        ElfFormat["ELF Binary Format"]
        DwarfSections["DWARF Debug Sections"]
        ArchSpecific["Architecture-Specific"]
        SpecialCases["Edge Cases & Regressions"]
    end
    
    DiscoverTestfiles --> TestfilesReadelf
    DiscoverTestfiles --> ElfExtension
    TestfilesReadelf --> DwarfDebugTypes
    TestfilesReadelf --> DwarfV4cie
    TestfilesReadelf --> CoreFiles
    TestfilesReadelf --> EabiFiles
    DwarfDebugTypes --> SpecialCases
    DwarfV4cie --> SpecialCases
    CoreFiles --> SpecialCases
    EabiFiles --> ArchSpecific
    TestfilesReadelf --> ElfFormat
    TestfilesReadelf --> DwarfSections
```

The test data management includes special handling for problematic files:

| File Pattern | Issue | Workaround |
|-------------|--------|------------|
| `dwarf_debug_types.elf` | Binutils bug #31973 in FDE length calculation | Skip `--debug-dump=frames*` tests |
| `dwarf_v4cie*` files | Binutils bug #31975 with CIE ahead of FDE | Skip `--debug-dump=frames-interp` |
| `core*` files | Incomplete note section implementation | Skip `-n` option tests |
| Non-EABI ARM files | Architecture-specific features | Skip `--arch-specific` tests |

Sources: [test/run_readelf_tests.py:44-84](), [test/run_readelf_tests.py:74-103]()

## Continuous Integration

The CI pipeline uses GitHub Actions to automatically test pyelftools across multiple Python versions, ensuring compatibility and preventing regressions.

**CI/CD Pipeline Configuration**

```mermaid
graph LR
    subgraph "Trigger Events"
        PushMain["Push to main branch"]
        PullRequest["Pull Request to main"]
    end
    
    subgraph "Test Matrix"
        Python39["Python 3.9"]
        Python310["Python 3.10"]  
        Python311["Python 3.11"]
        Python312["Python 3.12"]
        Python313["Python 3.13"]
        UbuntuLatest["ubuntu-latest OS"]
    end
    
    subgraph "CI Steps"
        Checkout["actions/checkout@v4"]
        SetupPython["actions/setup-python@v4"]
        RunTests["python test/all_tests.py"]
    end
    
    subgraph "Test Execution"
        AllTestsPy["test/all_tests.py<br/>Master Test Runner"]
        UnittestSuite["Unit Test Suite"]
        ComparisonTests["Comparison Tests"]
        ExampleTests["Example Validation"]
    end
    
    PushMain --> Python39
    PullRequest --> Python39
    PushMain --> Python310
    PushMain --> Python311
    PushMain --> Python312
    PushMain --> Python313
    Python39 --> UbuntuLatest
    Python310 --> UbuntuLatest
    Python311 --> UbuntuLatest
    Python312 --> UbuntuLatest
    Python313 --> UbuntuLatest
    UbuntuLatest --> Checkout
    Checkout --> SetupPython
    SetupPython --> RunTests
    RunTests --> AllTestsPy
    AllTestsPy --> UnittestSuite
    AllTestsPy --> ComparisonTests
    AllTestsPy --> ExampleTests
```

The CI configuration is minimal but comprehensive, testing across the full range of supported Python versions. The `test/all_tests.py` script serves as the entry point that orchestrates all test suites.

Key CI characteristics:
- **Multi-version testing**: Ensures compatibility across Python 3.9-3.13
- **Single OS focus**: Uses Ubuntu latest, which covers the primary deployment environment
- **Comprehensive test coverage**: Runs all test types through a single command
- **Fast feedback**: Lightweight configuration ensures quick build times

Sources: [.github/workflows/ci.yml:1-28]()

## Development Practices

The testing infrastructure embodies several key development practices that ensure code quality and maintainability.

**Output Comparison Methodology**

The comparison testing includes sophisticated output normalization to handle differences between GNU readelf and pyelftools that don't indicate functional problems:

```mermaid
graph TB
    subgraph "Output Processing"
        PrepareLines["prepare_lines()<br/>Normalize whitespace"]
        RemoveEmpty["Remove empty lines"]
        Lowercase["Convert to lowercase"]
    end
    
    subgraph "Comparison Logic"
        ExactMatch["Exact string comparison"]
        HexPrecision["Handle hex precision differences<br/>(008f3b vs 8f3b)"]
        Truncation["Handle symbol truncation<br/>([...] patterns)"]
        ArchSpecific["Architecture-specific differences"]
    end
    
    subgraph "Special Cases"
        ViewColumn["DWARF line table View column<br/>removal"]
        TlsFlags["TLS section flags<br/>t (tls), l (large), d (mbind)"]
        OsAbi["OS/ABI variations<br/>unix-gnu vs unix-linux"]
        ConstValue["32-bit LEB128 boundary values"]
    end
    
    PrepareLines --> RemoveEmpty
    RemoveEmpty --> Lowercase
    Lowercase --> ExactMatch
    ExactMatch --> HexPrecision
    HexPrecision --> Truncation
    Truncation --> ArchSpecific
    ExactMatch --> ViewColumn
    ExactMatch --> TlsFlags
    ExactMatch --> OsAbi
    ExactMatch --> ConstValue
```

**Error Handling and Debugging**: The testing framework includes comprehensive debugging support:

- `dump_output_to_temp_files()` function preserves failing test outputs for analysis
- Verbose mode provides detailed execution timing and command information
- Parallel testing mode for performance with automatic fallback to serial execution

**Test Organization Principles**:
- **Separation of concerns**: Unit tests for individual components, integration tests for tool compatibility
- **Reproducible test data**: Curated binary files with known properties
- **Defensive testing**: Special case handling for known binutils bugs and edge cases

Sources: [test/run_readelf_tests.py:145-257](), [test/utils.py:20-50]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [examples/dwarf_pubnames_types.py](examples/dwarf_pubnames_types.py)
- [examples/dwarf_range_lists.py](examples/dwarf_range_lists.py)
- [examples/reference_output/dwarf_pubnames_types.out](examples/reference_output/dwarf_pubnames_types.out)
- [scripts/readelf.py](scripts/readelf.py)
- [test/run_all_unittests.py](test/run_all_unittests.py)
- [test/run_examples_test.py](test/run_examples_test.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)
- [test/test_arm_support.py](test/test_arm_support.py)
- [test/test_callframe.py](test/test_callframe.py)
- [test/test_dwarf_lineprogram.py](test/test_dwarf_lineprogram.py)
- [test/test_dwarf_structs.py](test/test_dwarf_structs.py)
- [test/test_elffile.py](test/test_elffile.py)
- [test/test_utils.py](test/test_utils.py)

</details>



The pyelftools testing framework provides comprehensive validation of ELF and DWARF parsing functionality through multiple testing strategies. This document covers the test infrastructure, comparison testing against reference tools, unit testing, and continuous integration processes.

For information about the continuous integration pipeline and automated testing across Python versions, see [Continuous Integration](#7.2).

## Testing Architecture

The testing framework employs a multi-layered approach to ensure correctness and compatibility:

```mermaid
graph TB
    subgraph "Comparison Testing"
        ReadElfTests["test/run_readelf_tests.py<br/>GNU readelf Comparison"]
        DwarfTests["test/run_dwarfdump_tests.py<br/>llvm-dwarfdump Comparison"]
    end
    
    subgraph "Reference Tools"
        GNUReadElf["GNU readelf<br/>External Binary"]
        LLVMDwarfDump["llvm-dwarfdump<br/>External Binary"]
    end
    
    subgraph "Python Implementation"
        PyReadElf["scripts/readelf.py<br/>Python Implementation"]
        PyDwarfDump["scripts/dwarfdump.py<br/>Python Implementation"]
    end
    
    subgraph "Unit Testing"
        UnitRunner["test/run_all_unittests.py<br/>Unit Test Discovery"]
        UnitTests["test/test_*.py<br/>Component Tests"]
    end
    
    subgraph "Example Testing"
        ExampleRunner["test/run_examples_test.py<br/>Example Validation"]
        Examples["examples/*.py<br/>Usage Examples"]
        RefOutputs["examples/reference_output/<br/>Expected Outputs"]
    end
    
    subgraph "Test Data"
        ReadElfData["test/testfiles_for_readelf/<br/>ELF Test Files"]
        UnitTestData["test/testfiles_for_unittests/<br/>Specialized Test Cases"]
    end
    
    ReadElfTests --> GNUReadElf
    ReadElfTests --> PyReadElf
    DwarfTests --> LLVMDwarfDump
    DwarfTests --> PyDwarfDump
    
    UnitRunner --> UnitTests
    ExampleRunner --> Examples
    ExampleRunner --> RefOutputs
    
    ReadElfTests --> ReadElfData
    UnitTests --> UnitTestData
    ExampleRunner --> ReadElfData
    
    PyReadElf --> ReadElfData
    PyDwarfDump --> ReadElfData
```

Sources: [test/run_readelf_tests.py:1-327](), [test/run_examples_test.py:1-91](), [test/run_all_unittests.py:1-33]()

## Comparison Testing Framework

The core testing strategy compares pyelftools output against established reference implementations to ensure compatibility and correctness.

### GNU readelf Comparison

The `run_readelf_tests.py` script implements comprehensive comparison testing against GNU readelf:

```mermaid
graph LR
    subgraph "Test Execution Flow"
        TestFile["ELF Test File"]
        GNUExec["GNU readelf<br/>External Process"]
        PyExec["scripts/readelf.py<br/>Python Process"]
        Compare["compare_output()<br/>Diff Analysis"]
        Result["Test Result"]
    end
    
    subgraph "Test Options"
        BasicOpts["-e, -d, -s, -n, -r<br/>Basic ELF Info"]
        HexOpts["-x.text, -p.shstrtab<br/>Section Dumps"]
        VersionOpts["-V<br/>Version Info"]
        DwarfOpts["--debug-dump=info<br/>--debug-dump=decodedline<br/>--debug-dump=frames<br/>DWARF Sections"]
    end
    
    TestFile --> GNUExec
    TestFile --> PyExec
    GNUExec --> Compare
    PyExec --> Compare
    Compare --> Result
    
    BasicOpts --> GNUExec
    HexOpts --> GNUExec
    VersionOpts --> GNUExec
    DwarfOpts --> GNUExec
    
    BasicOpts --> PyExec
    HexOpts --> PyExec
    VersionOpts --> PyExec
    DwarfOpts --> PyExec
```

The comparison testing supports multiple readelf options including ELF headers (`-e`), dynamic sections (`-d`), symbol tables (`-s`), notes (`-n`), relocations (`-r`), and various DWARF debug sections.

Sources: [test/run_readelf_tests.py:53-143](), [test/run_readelf_tests.py:62-73]()

### Output Comparison Logic

The `compare_output()` function implements sophisticated comparison logic to handle legitimate differences between GNU readelf and pyelftools:

| Comparison Feature | Purpose |
|-------------------|---------|
| Whitespace Normalization | Ignore formatting differences |
| Hex Precision Handling | Handle different hex representations (008f3b vs 8f3b) |
| Truncation Support | Handle ellipsis truncations `[...]` |
| Architecture-specific Handling | Special cases for 32-bit vs 64-bit differences |
| GNU Quirk Handling | Work around known GNU readelf inconsistencies |

The comparison logic includes special handling for:
- DWARF line program view columns [test/run_readelf_tests.py:171-198]()
- Symbol name truncations with version information [test/run_readelf_tests.py:218-235]()
- Architecture-specific boundary conditions [test/run_readelf_tests.py:235-242]()

Sources: [test/run_readelf_tests.py:145-258]()

## Unit Testing Infrastructure

### Test Discovery and Execution

The unit testing framework uses Python's `unittest` module with automated test discovery:

```python
# From run_all_unittests.py
tests = unittest.TestLoader().discover('test', 'test*.py', 'test')
result = unittest.TextTestRunner().run(tests)
```

### Component-Specific Tests

Individual test modules validate specific functionality:

| Test Module | Component Tested | Key Test Classes |
|-------------|------------------|------------------|
| `test_dwarf_lineprogram.py` | DWARF Line Programs | `TestLineProgram` |
| `test_callframe.py` | Call Frame Information | `TestCallFrame` |
| `test_utils.py` | Common Utilities | `Test_parse_cstring_from_stream`, `Test_preserve_stream_pos` |
| `test_elffile.py` | ELF File Processing | `TestMap`, `TestSectionFilter` |
| `test_arm_support.py` | ARM Architecture Support | `TestARMSupport` |

Sources: [test/test_dwarf_lineprogram.py:15-127](), [test/test_callframe.py:21-224](), [test/test_utils.py:15-69]()

### Test Data Management

The framework uses structured test data directories:

```mermaid
graph TD
    subgraph "Test Data Organization"
        TestData["Test Data"]
        ReadElfFiles["test/testfiles_for_readelf/<br/>*.elf files"]
        UnitTestFiles["test/testfiles_for_unittests/<br/>Specialized binaries"]
        ExampleFiles["examples/<br/>sample_exe64.elf"]
    end
    
    TestData --> ReadElfFiles
    TestData --> UnitTestFiles
    TestData --> ExampleFiles
    
    subgraph "Test File Types"
        BasicELF["Basic ELF files"]
        DwarfELF["DWARF-enabled binaries"]
        ArchSpecific["Architecture-specific files<br/>ARM, MIPS, x86_64"]
        CornerCases["Edge cases and malformed files"]
    end
    
    ReadElfFiles --> BasicELF
    ReadElfFiles --> DwarfELF
    UnitTestFiles --> ArchSpecific
    UnitTestFiles --> CornerCases
```

Sources: [test/run_readelf_tests.py:44-51](), [test/test_elffile.py:56-63]()

## Example Validation System

The example testing system validates that code examples produce expected output:

```mermaid
graph LR
    subgraph "Example Testing Process"
        ExampleScript["examples/*.py<br/>Example Scripts"]
        TestExecution["run_exe() with --test flag"]
        ReferenceOutput["examples/reference_output/<br/>*.out files"]
        Comparison["Output Comparison"]
        ValidationResult["Pass/Fail Result"]
    end
    
    subgraph "Example Categories"
        BasicExamples["Basic ELF inspection"]
        DwarfExamples["DWARF analysis"]
        SpecializedExamples["Architecture-specific features"]
    end
    
    ExampleScript --> TestExecution
    ReferenceOutput --> Comparison
    TestExecution --> Comparison
    Comparison --> ValidationResult
    
    BasicExamples --> ExampleScript
    DwarfExamples --> ExampleScript
    SpecializedExamples --> ExampleScript
```

The validation process executes examples with the `--test` flag and compares output against pre-generated reference files, split by whitespace to avoid EOL issues.

Sources: [test/run_examples_test.py:44-69](), [examples/reference_output/dwarf_pubnames_types.out:1-30]()

## Test Execution and Results

### Parallel Test Execution

The framework supports parallel test execution for improved performance:

```python
# Parallel execution support
if args.parallel:
    pool = Pool()
    results = pool.map(run_test_on_file, filenames)
    failures = results.count(False)
```

### Error Handling and Debugging

The testing framework includes comprehensive error reporting and debugging support:

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Verbose Output | Detailed test execution logs | `--verbose` flag |
| Failure Isolation | Continue testing after failures | `--keep-going` flag |
| Output Preservation | Save failed test outputs to temp files | `dump_output_to_temp_files()` |
| Option Filtering | Test specific readelf options | `--opt` parameter |

### Platform-Specific Handling

The framework adapts to different operating systems and tool availability:

```python
# Platform-specific readelf paths
if platform.system() == "Darwin":
    READELF_PATH = 'greadelf'
elif platform.system() == "Windows":
    READELF_PATH = os.environ.get('READELF', "readelf.exe")
else:
    READELF_PATH = 'test/external_tools/readelf'
```

Sources: [test/run_readelf_tests.py:30-42](), [test/run_readelf_tests.py:301-312]()

## Test Coverage and Quality Assurance

### Edge Case Handling

The testing framework includes specific handling for known edge cases and tool limitations:

- Binary compatibility issues between different binutils versions
- Architecture-specific DWARF variations
- Malformed or corrupted ELF files
- GNU readelf bugs and workarounds

### Regression Prevention

The comprehensive test suite serves as a regression prevention mechanism, ensuring that:
- New features don't break existing functionality
- Output format changes are intentional and documented
- Cross-platform compatibility is maintained
- Performance characteristics remain stable

Sources: [test/run_readelf_tests.py:74-113](), [test/run_readelf_tests.py:206-257]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [test/__init__.py](test/__init__.py)
- [test/external_tools/Makefile](test/external_tools/Makefile)
- [test/external_tools/README.txt](test/external_tools/README.txt)
- [test/external_tools/elf_creator.c](test/external_tools/elf_creator.c)
- [test/external_tools/readelf](test/external_tools/readelf)

</details>



## Purpose and Scope

This document covers the continuous integration (CI) pipeline for pyelftools, including the GitHub Actions workflow configuration, automated testing across Python versions, and integration with external reference tools. The CI system ensures code quality by automatically running the full test suite on every push and pull request.

For detailed information about the testing infrastructure and comparison methodologies, see [Testing Framework](#7.1). For information about external debug file handling, see [Debug Link Support](#7.3).

## CI Pipeline Overview

The pyelftools continuous integration pipeline uses GitHub Actions to provide automated testing across multiple Python versions. The system integrates tightly with the comparison testing framework to validate pyelftools output against reference implementations.

```mermaid
flowchart TD
    Push["Push to main branch"] --> Trigger["GitHub Actions Trigger"]
    PR["Pull Request"] --> Trigger
    
    Trigger --> Matrix["Python Version Matrix"]
    Matrix --> P39["Python 3.9"]
    Matrix --> P310["Python 3.10"] 
    Matrix --> P311["Python 3.11"]
    Matrix --> P312["Python 3.12"]
    Matrix --> P313["Python 3.13"]
    
    P39 --> TestRunner["test/all_tests.py"]
    P310 --> TestRunner
    P311 --> TestRunner
    P312 --> TestRunner
    P313 --> TestRunner
    
    TestRunner --> CompTests["Comparison Tests"]
    TestRunner --> UnitTests["Unit Tests"]
    TestRunner --> ExampleTests["Example Tests"]
    
    CompTests --> ReadElfTests["run_readelf_tests.py"]
    CompTests --> DwarfTests["run_dwarfdump_tests.py"]
    
    ReadElfTests --> GNUReadElf["GNU readelf binary"]
    DwarfTests --> LLVMDwarfDump["llvm-dwarfdump binary"]
    
    GNUReadElf --> Results["Test Results"]
    LLVMDwarfDump --> Results
    UnitTests --> Results
    ExampleTests --> Results
```

Sources: [.github/workflows/ci.yml:1-28](), [test/external_tools/README.txt:1-19]()

## GitHub Actions Configuration

The CI pipeline is defined in the GitHub Actions workflow file, which specifies the trigger conditions, execution environment, and test commands.

### Workflow Triggers

The workflow is triggered on two main events:
- Pushes to the `main` branch
- Pull requests targeting the `main` branch

### Execution Environment

| Configuration | Value |
|---------------|-------|
| Operating System | `ubuntu-latest` |
| Python Versions | 3.9, 3.10, 3.11, 3.12, 3.13 |
| Checkout Action | `actions/checkout@v4` |
| Python Setup | `actions/setup-python@v4` |

The workflow uses a matrix strategy to test across all supported Python versions simultaneously, ensuring compatibility across the entire supported Python ecosystem.

Sources: [.github/workflows/ci.yml:2-24]()

## Test Execution Flow  

The CI system executes a comprehensive test suite through a single entry point that orchestrates all testing components.

```mermaid
flowchart TD
    CI["GitHub Actions Runner"] --> Entry["python test/all_tests.py"]
    
    Entry --> ReadElfComp["test/run_readelf_tests.py"]
    Entry --> DwarfComp["test/run_dwarfdump_tests.py"] 
    Entry --> UnitSuite["test/run_all_unittests.py"]
    Entry --> ExampleSuite["test/run_examples_test.py"]
    
    ReadElfComp --> ReadElfBinary["test/external_tools/readelf"]
    DwarfComp --> DwarfBinary["test/external_tools/llvm-dwarfdump"]
    
    ReadElfComp --> PyReadElf["scripts/readelf.py"]
    DwarfComp --> PyDwarfDump["scripts/dwarfdump.py"]
    
    ReadElfBinary --> Comparison1["Output Comparison"]
    PyReadElf --> Comparison1
    
    DwarfBinary --> Comparison2["Output Comparison"]
    PyDwarfDump --> Comparison2
    
    UnitSuite --> TestFiles["test/testfiles_for_*/*"]
    ExampleSuite --> Examples["examples/*"]
    
    TestFiles --> ELFFiles["ELF test binaries"]
    TestFiles --> DWARFFiles["DWARF test binaries"]
    
    Comparison1 --> Pass["Tests Pass"]
    Comparison2 --> Pass
    UnitSuite --> Pass
    ExampleSuite --> Pass
    
    Pass --> Success["CI Success"]
    
    Comparison1 --> Fail["Tests Fail"] 
    Comparison2 --> Fail
    UnitSuite --> Fail
    ExampleSuite --> Fail
    
    Fail --> Failure["CI Failure"]
```

Sources: [.github/workflows/ci.yml:25-27](), [test/external_tools/README.txt:3-18]()

## External Tool Dependencies

The CI pipeline depends on pre-built external reference tools for comparison testing. These tools are maintained as static binaries in the repository to ensure consistent test results across different environments.

### GNU readelf Binary

The `readelf` binary is built from the GNU binutils project:

- **Source**: binutils Git repository (https://sourceware.org/git/binutils-gdb.git)
- **Build Process**: Configure and make from tagged release
- **Platform**: 64-bit Ubuntu machine
- **Purpose**: Reference implementation for ELF analysis comparison

### LLVM dwarfdump Binary  

The `llvm-dwarfdump` binary is built from the LLVM project:

- **Source**: LLVM project repository
- **Build Environment**: Debian v10 on x86_64
- **Build Configuration**: CMake with Release build type
- **Purpose**: Reference implementation for DWARF analysis comparison

### Build Reproducibility

The external tools are built using specific tagged releases and documented build procedures to ensure reproducible results. The binaries are committed to the repository to avoid build environment variations during CI execution.

Sources: [test/external_tools/README.txt:3-18](), [test/external_tools/readelf:1-32]()

## Python Version Matrix Testing

The CI system employs matrix testing to validate pyelftools across all supported Python versions, ensuring broad compatibility and catching version-specific regressions.

### Supported Python Versions

| Python Version | Status | Purpose |
|----------------|--------|---------|
| 3.9 | Active | Minimum supported version |
| 3.10 | Active | Long-term support |
| 3.11 | Active | Current stable |
| 3.12 | Active | Latest stable |
| 3.13 | Active | Latest release |

### Matrix Configuration

The matrix testing is configured using GitHub Actions matrix strategy, which creates parallel jobs for each Python version. Each job:

1. Sets up the specified Python version using `actions/setup-python@v4`
2. Checks out the repository code using `actions/checkout@v4`  
3. Executes the complete test suite via `python test/all_tests.py`
4. Reports results independently for each Python version

This approach ensures that compatibility issues specific to any Python version are caught early in the development process.

Sources: [.github/workflows/ci.yml:14-27]()

## Test Artifact Management

The CI system relies on pre-built test artifacts and external tools to maintain consistent testing environments across all runs.

### Static Binary Dependencies

The repository includes statically built external tools to avoid runtime dependency issues:
- GNU `readelf` binary for ELF comparison testing
- LLVM `llvm-dwarfdump` binary for DWARF comparison testing  
- Custom ELF creation utility for specialized test cases

### Test File Collections

The testing framework utilizes curated collections of test files stored in the repository:
- ELF binary test files with known characteristics
- DWARF debug information samples
- Synthetic test files created using custom tooling

Sources: [test/external_tools/Makefile:1-17](), [test/external_tools/elf_creator.c:1-205]()

---

# Page: Debug Link Support

# Debug Link Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/elf/elffile.py](elftools/elf/elffile.py)
- [elftools/elf/sections.py](elftools/elf/sections.py)
- [test/test_debuglink.py](test/test_debuglink.py)
- [test/testfiles_for_readelf/struct-bitfield-packed.c](test/testfiles_for_readelf/struct-bitfield-packed.c)
- [test/testfiles_for_unittests/debuglink](test/testfiles_for_unittests/debuglink)
- [test/testfiles_for_unittests/debuglink.c](test/testfiles_for_unittests/debuglink.c)
- [test/testfiles_for_unittests/debuglink.debug](test/testfiles_for_unittests/debuglink.debug)
- [test/testfiles_for_unittests/debuglink.sh](test/testfiles_for_unittests/debuglink.sh)

</details>



This document explains pyelftools' support for external debug files, which allows ELF binaries to reference separate files containing debug information. This feature is commonly used when executables are stripped of debug symbols but the debug data is preserved in separate `.debug` files for later debugging.

For information about DWARF processing itself, see [DWARF Debug Information](#2.2). For general ELF file processing, see [ELF File Processing](#2.1).

## Overview

Debug link support in pyelftools enables loading DWARF debug information from external files referenced by stripped ELF binaries. This mechanism is primarily implemented through the GNU `.gnu_debuglink` section, which contains a filename and CRC32 checksum pointing to the external debug file.

The system automatically follows these links when processing DWARF information, making debug data transparent to users even when it resides in separate files.

```mermaid
graph TB
    subgraph "Stripped Binary"
        MainELF["Main ELF File<br/>(Stripped)"]
        DebugLink[".gnu_debuglink Section<br/>filename + checksum"]
    end
    
    subgraph "External Debug File"
        DebugELF["Debug ELF File<br/>(Contains DWARF)"]
        DWARFSections["DWARF Sections<br/>.debug_info, .debug_line, etc."]
    end
    
    MainELF --> DebugLink
    DebugLink --> DebugELF
    DebugELF --> DWARFSections
    
    subgraph "pyelftools Processing"
        ELFFile["elffile.ELFFile"]
        StreamLoader["stream_loader function"]
        DWARFInfo["DWARFInfo object"]
    end
    
    MainELF --> ELFFile
    ELFFile --> StreamLoader
    StreamLoader --> DebugELF
    DebugELF --> DWARFInfo
```

Sources: [elftools/elf/elffile.py:264-362](), [test/test_debuglink.py:70-84]()

## Core Components

### ELFFile Debug Link Methods

The `ELFFile` class provides several methods for debug link handling:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `has_dwarf_link()` | Check if binary has external debug info | `bool` |
| `get_dwarf_link()` | Parse .gnu_debuglink section | `Container` or `None` |
| `get_dwarf_info(follow_links=True)` | Get DWARF info, following links if enabled | `DWARFInfo` |
| `get_supplementary_dwarfinfo()` | Load supplementary DWARF info | `DWARFInfo` or `None` |

```mermaid
graph LR
    subgraph "ELFFile Methods"
        HasLink["has_dwarf_link()"]
        GetLink["get_dwarf_link()"]
        GetDWARF["get_dwarf_info()"]
        GetSupp["get_supplementary_dwarfinfo()"]
    end
    
    subgraph "Section Processing"
        GNUDebuglink[".gnu_debuglink Section"]
        Structs["structs.Gnu_debuglink"]
    end
    
    subgraph "File Loading"
        StreamLoader["stream_loader function"]
        ExtFile["External ELF File"]
    end
    
    HasLink --> GNUDebuglink
    GetLink --> GNUDebuglink
    GetLink --> Structs
    GetDWARF --> StreamLoader
    StreamLoader --> ExtFile
    GetSupp --> StreamLoader
```

Sources: [elftools/elf/elffile.py:364-374](), [elftools/elf/elffile.py:376-388]()

### Stream Loader Mechanism

The `stream_loader` function enables loading external files relative to the main ELF file's location:

```mermaid
graph TB
    subgraph "Stream Loader Creation"
        LoadFromPath["ELFFile.load_from_path()"]
        MakeRelativeLoader["make_relative_loader()"]
        BaseDirectory["os.path.dirname(base_path)"]
    end
    
    subgraph "File Resolution"
        RelativePath["Relative file path"]
        AbsolutePath["os.path.join(base_dir, rel_path)"]
        OpenFile["open(path, 'rb')"]
    end
    
    LoadFromPath --> MakeRelativeLoader
    MakeRelativeLoader --> BaseDirectory
    RelativePath --> AbsolutePath
    AbsolutePath --> OpenFile
    
    subgraph "Usage Context"
        DebugLink[".gnu_debuglink filename"]
        StreamLoader["stream_loader(filename)"]
        DebugFile["Debug file stream"]
    end
    
    DebugLink --> StreamLoader
    StreamLoader --> DebugFile
```

Sources: [elftools/elf/elffile.py:93-115]()

## Debug Link Processing Flow

### Automatic Debug Link Following

When `get_dwarf_info(follow_links=True)` is called on a stripped binary, the following process occurs:

```mermaid
flowchart TD
    Start["get_dwarf_info() called"]
    CheckStripped["Check if binary is stripped<br/>(no .debug_info but has .gnu_debuglink)"]
    HasStreamLoader{"stream_loader<br/>available?"}
    ParseLink["Parse .gnu_debuglink section<br/>struct_parse(structs.Gnu_debuglink)"]
    LoadExternal["Load external file<br/>stream_loader(filename)"]
    ValidateChecksum["Validate CRC32 checksum<br/>_file_crc32(ext_file)"]
    ChecksumMatch{"Checksum<br/>matches?"}
    CreateELFFile["Create ELFFile(ext_file, stream_loader)"]
    GetExternalDWARF["Call get_dwarf_info() on external file"]
    ReturnDWARF["Return DWARFInfo"]
    ProcessNormal["Process DWARF sections normally"]
    RaiseError["Raise ELFError<br/>'checksum mismatch'"]
    
    Start --> CheckStripped
    CheckStripped --> HasStreamLoader
    HasStreamLoader -->|Yes| ParseLink
    HasStreamLoader -->|No| ProcessNormal
    ParseLink --> LoadExternal
    LoadExternal --> ValidateChecksum
    ValidateChecksum --> ChecksumMatch
    ChecksumMatch -->|Yes| CreateELFFile
    ChecksumMatch -->|No| RaiseError
    CreateELFFile --> GetExternalDWARF
    GetExternalDWARF --> ReturnDWARF
    CheckStripped -->|Not stripped| ProcessNormal
```

Sources: [elftools/elf/elffile.py:281-293]()

### GNU Debuglink Section Structure

The `.gnu_debuglink` section contains:

| Field | Type | Description |
|-------|------|-------------|
| `filename` | null-terminated string | Name of debug file |
| padding | bytes | Align to 4-byte boundary |
| `checksum` | 32-bit CRC | CRC32 of debug file contents |

The structure is parsed using `structs.Gnu_debuglink` and accessed via `struct_parse()`.

Sources: [elftools/elf/elffile.py:284](), [elftools/dwarf/dwarf_util.py:33]()

## Integration with DWARF Processing

### DWARFInfo Construction

When debug links are followed, the resulting `DWARFInfo` object is constructed from the external file's DWARF sections:

```mermaid
graph TB
    subgraph "External Debug File"
        DebugSections["DWARF Sections<br/>.debug_info, .debug_abbrev, etc."]
        SectionReading["_read_dwarf_section()"]
        Decompression["_decompress_dwarf_section()"]
    end
    
    subgraph "DWARFInfo Creation"
        DWARFConfig["DwarfConfig<br/>(endianness, address_size)"]
        DebugSectionMap["debug_sections dictionary"]
        DWARFInfoObj["DWARFInfo object"]
    end
    
    subgraph "Supplementary Links"
        SupplementaryCheck["get_supplementary_dwarfinfo()"]
        DebugSup[".debug_sup section"]
        GNUDebugAltLink[".gnu_debugaltlink section"]
    end
    
    DebugSections --> SectionReading
    SectionReading --> Decompression
    Decompression --> DebugSectionMap
    DWARFConfig --> DWARFInfoObj
    DebugSectionMap --> DWARFInfoObj
    
    DWARFInfoObj --> SupplementaryCheck
    SupplementaryCheck --> DebugSup
    SupplementaryCheck --> GNUDebugAltLink
```

Sources: [elftools/elf/elffile.py:335-362]()

## Testing and Validation

### Test Infrastructure

The debug link functionality is tested through dedicated test cases that verify:

```mermaid
graph LR
    subgraph "Test Files"
        SourceC["debuglink.c<br/>(Source code)"]
        MainBinary["debuglink<br/>(Stripped binary)"]
        DebugFile["debuglink.debug<br/>(Debug file)"]
    end
    
    subgraph "Test Operations"
        LoadELF["ELFFile creation"]
        CheckLink["has_dwarf_link()"]
        GetLink["get_dwarf_link()"]
        ExtractDWARF["Extract subprograms"]
        ValidateResults["Validate function addresses"]
    end
    
    subgraph "Expected Results"
        MainFunc["main: (0x1161, 0x52)"]
        AddFunc["addNumbers: (0x1149, 0x18)"]
        ChecksumVal["checksum: 0x29b7c5f1"]
    end
    
    MainBinary --> LoadELF
    LoadELF --> CheckLink
    LoadELF --> GetLink
    LoadELF --> ExtractDWARF
    ExtractDWARF --> ValidateResults
    ValidateResults --> MainFunc
    ValidateResults --> AddFunc
    GetLink --> ChecksumVal
```

### Build Process Example

The test files demonstrate the typical debug link creation process:

```bash
gcc -g -o debuglink debuglink.c          # Compile with debug info
objcopy --only-keep-debug debuglink debuglink.debug    # Extract debug info
strip --strip-all debuglink               # Strip main binary
objcopy --add-gnu-debuglink=debuglink.debug debuglink  # Add debug link
```

Sources: [test/test_debuglink.py:70-89](), [test/testfiles_for_unittests/debuglink.sh:1-4]()

## Error Handling

The debug link system includes several error conditions:

| Error Type | Condition | Exception |
|------------|-----------|-----------|
| Missing stream_loader | No file loader provided | Silent fallback to normal processing |
| File not found | External debug file missing | OS error from stream_loader |
| Checksum mismatch | CRC32 validation fails | `ELFError` with descriptive message |
| Invalid section | Malformed .gnu_debuglink | Parse error from struct_parse |

The checksum validation ensures debug file integrity and prevents loading incorrect debug information.

Sources: [elftools/elf/elffile.py:287-288]()