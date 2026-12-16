<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 5 ELF Processing · fetched 2026-11-16 -->

# ELF Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/elf.rs](src/cmd/elf.rs)
- [src/cmd/elf2dol.rs](src/cmd/elf2dol.rs)
- [src/cmd/rso.rs](src/cmd/rso.rs)
- [src/util/elf.rs](src/util/elf.rs)

</details>



The ELF (Executable and Linkable Format) processing module in decomp-toolkit provides powerful capabilities for working with ELF files in GameCube/Wii decompilation projects. This component handles loading, analyzing, manipulating, and converting ELF files to and from the toolkit's internal object representation. For DOL file processing, see [DOL Processing](#3), and for REL file processing, see [REL and RSO Processing](#4).

## ELF Processing Pipeline

```mermaid
flowchart TD
    ELFFile["ELF File"] --> ProcessELF["process_elf()"]
    ProcessELF --> ObjInfo["ObjInfo"]
    
    ObjInfo --> WriteELF["write_elf()"]
    WriteELF --> OutputELF["Output ELF"]
    
    ObjInfo --> |"elf2dol"| ConvertToDOL["ELF to DOL Conversion"]
    ConvertToDOL --> OutputDOL["DOL File"]
    
    ObjInfo --> |"rso make"| ConvertToRSO["ELF to RSO Conversion"]
    ConvertToRSO --> OutputRSO["RSO File"]
    
    ObjInfo --> |"elf fixup"| FixupELF["Fix GNU Assembler Issues"]
    FixupELF --> FixedELF["Fixed ELF"]
    
    ObjInfo --> |"elf info"| AnalyzeELF["Extract ELF Information"]
    AnalyzeELF --> InfoOutput["Information Display"]
    
    ObjInfo --> |"elf disasm"| Disassemble["Disassemble to Assembly"]
    Disassemble --> Assembly["Assembly Files"]
    
    subgraph "Core Processing"
        ProcessELF
        ObjInfo
        WriteELF
    end
```

Sources: [src/util/elf.rs:50-350](), [src/cmd/elf.rs:113-131](), [src/cmd/elf2dol.rs:50-160](), [src/cmd/rso.rs:130-517]()

## ELF Command Structure

decomp-toolkit provides several commands for working with ELF files, accessed through the `elf` subcommand:

```mermaid
flowchart LR
    CLI["CLI Interface"] --> ELFCommand["elf command"]
    
    ELFCommand --> Config["config"]
    ELFCommand --> Disasm["disasm"]
    ELFCommand --> Fixup["fixup"]
    ELFCommand --> Signatures["sigs"]
    ELFCommand --> Info["info"]
    
    Config --> ["Generate configuration files from executable ELF"]
    Disasm --> ["Disassemble ELF to assembly"]
    Fixup --> ["Fix GNU assembler object files"]
    Signatures --> ["Build function signatures from ELF"]
    Info --> ["Display ELF file information"]
```

Sources: [src/cmd/elf.rs:35-111]()

## ELF to Internal Object Conversion

The core of ELF processing is the conversion between ELF files and the toolkit's internal object representation (`ObjInfo`). This is primarily handled by the `process_elf()` function.

### Processing Flow

```mermaid
flowchart TD
    ELFFile["ELF File"] --> ParseELF["Parse with object::File"]
    ParseELF --> ValidateELF["Validate Architecture/Endianness"]
    ValidateELF --> ProcessSections["Process Sections"]
    
    ProcessSections --> LoadCommentSection["Load .comment Section"]
    ProcessSections --> LoadSplitMetaSection["Load .note.split Section"]
    ProcessSections --> ProcessSymbols["Process Symbols"]
    
    ProcessSymbols --> BuildLinkOrder["Build Link Order"]
    BuildLinkOrder --> ProcessRelocations["Process Relocations"]
    
    ProcessRelocations --> CreateObjInfo["Create ObjInfo"]
```

Sources: [src/util/elf.rs:50-350]()

### Section Mapping

During ELF processing, each ELF section is mapped to an internal `ObjSection` based on its characteristics:

| ELF Section Kind | Internal Section Kind | Description |
|------------------|----------------------|-------------|
| `SectionKind::Text` | `ObjSectionKind::Code` | Executable code sections |
| `SectionKind::Data` | `ObjSectionKind::Data` | Writable data sections |
| `SectionKind::ReadOnlyData` | `ObjSectionKind::ReadOnlyData` | Read-only data sections |
| `SectionKind::UninitializedData` | `ObjSectionKind::Bss` | Uninitialized data sections |

Sources: [src/util/elf.rs:73-107]()

### Symbol Mapping

ELF symbols are mapped to internal `ObjSymbol` objects, preserving attributes such as name, address, size, and binding:

| ELF Symbol Kind | Internal Symbol Kind | Description |
|-----------------|----------------------|-------------|
| `SymbolKind::Text` | `ObjSymbolKind::Function` | Function symbols |
| `SymbolKind::Data` | `ObjSymbolKind::Object` | Data symbols |
| `SymbolKind::Section` | `ObjSymbolKind::Section` | Section symbols |
| `SymbolKind::Unknown / Label` | `ObjSymbolKind::Unknown` | Unknown symbol types |

Sources: [src/util/elf.rs:860-913]()

### Relocation Mapping

ELF relocations are converted to internal `ObjReloc` objects:

| ELF Relocation Type | Internal Relocation Kind | Description |
|---------------------|--------------------------|-------------|
| `R_PPC_ADDR32` | `ObjRelocKind::Absolute` | 32-bit absolute address |
| `R_PPC_ADDR16_LO` | `ObjRelocKind::PpcAddr16Lo` | Low 16 bits of absolute address |
| `R_PPC_ADDR16_HI` | `ObjRelocKind::PpcAddr16Hi` | High 16 bits of absolute address |
| `R_PPC_ADDR16_HA` | `ObjRelocKind::PpcAddr16Ha` | Adjusted high 16 bits of absolute address |
| `R_PPC_REL24` | `ObjRelocKind::PpcRel24` | 24-bit PC-relative offset |
| `R_PPC_REL14` | `ObjRelocKind::PpcRel14` | 14-bit PC-relative offset |
| `R_PPC_EMB_SDA21` | `ObjRelocKind::PpcEmbSda21` | Small data area relative offset |

Sources: [src/util/elf.rs:915-975]()

## Writing ELF Files

The `write_elf()` function converts the internal object representation back to an ELF file.

### Writing Flow

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> CreateWriter["Create ELF Writer"]
    CreateWriter --> ReserveSections["Reserve Sections"]
    ReserveSections --> GenerateComment[".comment Section"]
    ReserveSections --> GenerateSplitMeta[".note.split Section"]
    
    GenerateComment --> ProcessSymbols["Process Symbols"]
    GenerateSplitMeta --> ProcessSymbols
    
    ProcessSymbols --> WriteFileHeader["Write File Header"]
    WriteFileHeader --> WriteProgramHeaders["Write Program Headers"]
    WriteProgramHeaders --> WriteSectionData["Write Section Data"]
    
    WriteSectionData --> WriteRelocations["Write Relocations"]
    WriteRelocations --> WriteSymbols["Write Symbols"]
    WriteSymbols --> WriteStringTables["Write String Tables"]
    
    WriteStringTables --> WriteCommentData["Write .comment Data"]
    WriteCommentData --> WriteSplitMetaData["Write .note.split Data"]
    WriteSplitMetaData --> WriteSectionHeaders["Write Section Headers"]
```

Sources: [src/util/elf.rs:387-858]()

### Special Sections

The ELF writer can generate special Metrowerks-specific sections:

1. `.comment` - Contains Metrowerks compiler metadata, including:
   - Compiler version
   - Processor settings
   - Symbol attributes

2. `.note.split` - Contains split metadata for decompilation:
   - Generator information
   - Module information
   - Virtual addresses for symbols

Sources: [src/util/elf.rs:438-487](), [src/util/elf.rs:765-853]()

## ELF to DOL Conversion

The `elf2dol` command converts ELF files to DOL format (executable format used on GameCube/Wii).

### Conversion Process

```mermaid
flowchart TD
    ELFFile["ELF File"] --> OpenFile["Open File"]
    OpenFile --> CheckFormat["Check File Format"]
    
    CheckFormat -->|"ELF"| ParseELF["Parse ELF"]
    CheckFormat -->|"ALF"| ConvertALF["Convert ALF"]
    
    ParseELF --> ExtractTextSections["Extract Text Sections"]
    ParseELF --> ExtractDataSections["Extract Data Sections"]
    ParseELF --> ExtractBSSSections["Extract BSS Sections"]
    
    ExtractTextSections --> BuildDOLHeader["Build DOL Header"]
    ExtractDataSections --> BuildDOLHeader
    ExtractBSSSections --> BuildDOLHeader
    
    BuildDOLHeader --> WriteDOLFile["Write DOL File"]
    ConvertALF --> WriteDOLFile
```

Sources: [src/cmd/elf2dol.rs:50-160]()

### DOL Structure

A DOL file consists of:
- A header containing section information
- Up to 7 text (code) sections
- Up to 11 data sections
- BSS information (address and size)

The `elf2dol` command maps ELF sections to DOL sections based on their type (text, data, or BSS) and ensures the output DOL file has properly aligned sections.

Sources: [src/cmd/elf2dol.rs:36-46](), [src/cmd/elf2dol.rs:261-289]()

## ELF to RSO Conversion

The `rso make` command converts ELF files to RSO (Relocatable Shared Object) format, used for dynamic libraries on GameCube/Wii.

### Conversion Process

```mermaid
flowchart TD
    ELFFile["ELF File"] --> OpenFile["Open File"]
    OpenFile --> ParseELF["Parse ELF"]
    
    ParseELF --> BuildHeader["Build RSO Header"]
    BuildHeader --> WriteSectionInfo["Write Section Info Table"]
    WriteSectionInfo --> ProcessSections["Process Sections"]
    
    ProcessSections --> WriteModuleName["Write Module Name"]
    WriteModuleName --> ProcessSymbols["Process Symbols"]
    
    ProcessSymbols --> ExportTable["Generate Export Table"]
    ProcessSymbols --> ImportTable["Generate Import Table"]
    
    ExportTable --> ProcessRelocations["Process Relocations"]
    ImportTable --> ProcessRelocations
    
    ProcessRelocations --> WriteExportTable["Write Export Table"]
    WriteExportTable --> WriteImportTable["Write Import Table"]
    
    WriteImportTable --> WriteRelocations["Write Relocation Tables"]
    WriteRelocations --> FinalizeDOLFile["Finalize RSO File"]
```

Sources: [src/cmd/rso.rs:130-517]()

### RSO Structure

An RSO file contains:
- A header with module information
- Section information
- Export and import symbol tables
- Internal and external relocation tables
- Symbol name tables

The `rso make` command processes each section, symbol, and relocation from the input ELF file and organizes them into the RSO format.

Sources: [src/cmd/rso.rs:131-142](), [src/cmd/rso.rs:203-241]()

## ELF Fixup

The `elf fixup` command fixes issues with GNU assembler built object files to make them compatible with the toolkit's processing requirements.

### Fixup Process

```mermaid
flowchart TD
    InputELF["Input ELF"] --> ParseELF["Parse ELF"]
    ParseELF --> CreateNewELF["Create New ELF"]
    
    CreateNewELF --> WriteFileSymbol["Write File Symbol"]
    WriteFileSymbol --> WriteSectionSymbols["Write Section Symbols"]
    
    WriteSectionSymbols --> CopySections["Copy Sections"]
    CopySections --> CopySymbols["Copy and Fix Symbols"]
    
    CopySymbols --> ProcessRelocations["Process and Fix Relocations"]
    ProcessRelocations --> WriteOutput["Write Output ELF"]
```

Sources: [src/cmd/elf.rs:193-342]()

### Key Fixup Tasks

The fixup process performs several important tasks:

1. Ensures a proper file symbol exists (adding one with an "asm" suffix if not found)
2. Correctly manages section symbols
3. Fixes symbol references in relocations
4. Replaces section symbol references with direct symbol references where possible

Sources: [src/cmd/elf.rs:203-233](), [src/cmd/elf.rs:288-335]()

## ELF Information Display

The `elf info` command provides detailed information about an ELF file's structure and contents.

### Information Categories

The command displays:

1. **Basic Information**:
   - ELF type
   - Section count
   - Symbol count
   - Relocation count

2. **Section Information**:
   - Name
   - Type
   - Size
   - File offset
   - Index

3. **Symbol Information**:
   - Section
   - Address
   - Size
   - Name

4. **Metrowerks Metadata** (if available):
   - Compiler version
   - Processor settings
   - Symbol attributes

5. **Split Metadata** (if available):
   - Generator information
   - Module information
   - Virtual addresses

Sources: [src/cmd/elf.rs:425-566]()

## Integration with Object Model

The ELF processing functionality integrates with the toolkit's [Object Data Model](#2.2) to provide a unified representation of different executable and object formats. This integration allows for consistent processing regardless of the source format.

```mermaid
flowchart TD
    ELFFile["ELF File"] -->|"process_elf()"| ObjInfo["ObjInfo"]
    DOLFile["DOL File"] -->|"process_dol()"| ObjInfo
    RELFile["REL File"] -->|"process_rel()"| ObjInfo
    
    ObjInfo -->|"write_elf()"| OutputELF["Output ELF"]
    ObjInfo -->|"Binary Analysis"| EnhancedInfo["Enhanced ObjInfo"]
    ObjInfo -->|"split_obj()"| SplitObjects["Split Objects"]
```

Sources: [src/util/elf.rs:50-65](), [src/util/elf.rs:387-396]()

---

