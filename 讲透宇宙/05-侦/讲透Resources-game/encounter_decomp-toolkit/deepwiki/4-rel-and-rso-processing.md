<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 4 REL and RSO Processing · fetched 2026-11-16 -->

# REL and RSO Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/ldscript.lcf](assets/ldscript.lcf)
- [src/cmd/elf2dol.rs](src/cmd/elf2dol.rs)
- [src/cmd/rel.rs](src/cmd/rel.rs)
- [src/cmd/rso.rs](src/cmd/rso.rs)
- [src/util/dol.rs](src/util/dol.rs)
- [src/util/lcf.rs](src/util/lcf.rs)
- [src/util/rel.rs](src/util/rel.rs)
- [src/util/rso.rs](src/util/rso.rs)

</details>



This page documents the functionality for processing Relocatable (REL) and Relocatable Shared Object (RSO) files in the decomp-toolkit. These file formats are used in GameCube and Wii development for dynamically loadable code modules. The toolkit provides commands for inspecting, creating, and manipulating these module formats.

## Overview of REL and RSO Files

REL and RSO files are both relocatable module formats used in GameCube/Wii development, but with different structures and use cases.

```mermaid
graph TD
    subgraph "Module Types"
        DOL["DOL (Main Executable)"]
        REL["REL (Relocatable Module)"]
        RSO["RSO (Relocatable Shared Object)"]
    end
    
    DOL --> |"runtime loading"| REL
    REL --> |"relocations"| REL
    DOL --> |"runtime loading"| RSO
    RSO --> |"exported symbols"| RSO
    
    subgraph "Usage"
        Game["Game Application"] --> |"uses"| DOL
        Game --> |"dynamically loads"| REL
        Game --> |"dynamically loads"| RSO
    end
```

**REL files** are typically used for game-specific modules that are loaded at runtime. They contain relocations that need to be resolved against symbols in the main executable (DOL) or other REL modules.

**RSO files** are a more sophisticated module format that includes explicit export and import symbol tables, making them more suitable for reusable library code.

Sources: [src/util/rel.rs:38-43](), [src/util/rso.rs:37-40]()

## REL File Structure

A REL file consists of the following components:

```mermaid
graph TD
    RelFile["REL File"] --> RelHeader["RelHeader"]
    RelFile --> SectionTable["Section Table (RelSectionHeader[])"]
    RelFile --> SectionData["Section Data"]
    RelFile --> ImportTable["Import Table (RelImport[])"]
    RelFile --> RelocationTable["Relocation Tables"]
    
    RelHeader --> ModuleId["module_id: Unique module identifier"]
    RelHeader --> NumSections["num_sections: Number of sections"]
    RelHeader --> SectionInfoOffset["section_info_offset: Offset to section table"]
    RelHeader --> RelOffset["rel_offset: Offset to relocation table"]
    RelHeader --> ImpOffset["imp_offset: Offset to import table"]
    RelHeader --> SpecialFunctions[".init/_prolog/_epilog/_unresolved function info"]
    RelHeader --> VersionFields["Version-specific fields (align, bss_align, fix_size)"]
    
    SectionTable --> Section["Section entries"]
    Section --> SectionOffset["offset_and_flags: Offset to section data"]
    Section --> SectionSize["size: Size of section data"]
    
    ImportTable --> Import["Import entries"]
    Import --> ImportModuleId["module_id: ID of imported module"]
    Import --> ImportOffset["offset: Offset to relocations for this module"]
    
    RelocationTable --> Relocation["Relocation entries (RelRelocRaw)"]
    Relocation --> RelocOffset["offset: Offset within section"]
    Relocation --> RelocKind["kind: Relocation type"]
    Relocation --> RelocSection["section: Target section index"]
    Relocation --> RelocAddend["addend: Relocation addend"]
```

Key structures:
- **RelHeader**: Contains metadata about the module including its ID, version, section counts, and offsets to other structures
- **RelSectionHeader**: Describes a section including its offset, size, and whether it's executable
- **RelImport**: References another module and points to relocations for that module
- **RelReloc**: Represents a processed relocation with source and target information

Sources: [src/util/rel.rs:38-93](), [src/util/rel.rs:232-307](), [src/util/rel.rs:603-623]()

## RSO File Structure

An RSO file has a more complex structure with explicit symbol tables:

```mermaid
graph TD
    RsoFile["RSO File"] --> RsoHeader["RsoHeader"]
    RsoFile --> SectionTable["Section Table (RsoSectionHeader[])"]
    RsoFile --> SectionData["Section Data"]
    RsoFile --> ExportTable["Export Symbol Table (RsoSymbol[])"]
    RsoFile --> ImportTable["Import Symbol Table (RsoSymbol[])"]
    RsoFile --> ExportNameTable["Export Symbol Name Table"]
    RsoFile --> ImportNameTable["Import Symbol Name Table"]
    RsoFile --> InternalReloc["Internal Relocations (RsoRelocation[])"]
    RsoFile --> ExternalReloc["External Relocations (RsoRelocation[])"]
    
    RsoHeader --> NumSections["num_sections: Number of sections"]
    RsoHeader --> SectionInfoOffset["section_info_offset: Offset to section table"]
    RsoHeader --> NameOffset["name_offset: Offset to module name"]
    RsoHeader --> RelocationOffsets["Offsets to relocation tables"]
    RsoHeader --> SymbolTableOffsets["Offsets to symbol tables"]
    
    ExportTable --> ExportEntry["Export symbol entries"]
    ExportEntry --> SymNameOffset["name_offset: Offset in name table"]
    ExportEntry --> SymOffset["offset: Offset within section"]
    ExportEntry --> SymSectionIdx["section_index: Section index"]
    ExportEntry --> SymHash["hash: Symbol name hash"]
    
    ImportTable --> ImportEntry["Import symbol entries"]
    ImportEntry --> ImpNameOffset["name_offset: Offset in name table"]
    ImportEntry --> ImpRelocOffset["section_index: Offset to first relocation"]
    
    InternalReloc --> InternalRelocEntry["Internal relocation entry"]
    InternalRelocEntry --> RelocOffset["offset: Offset in file"]
    InternalRelocEntry --> RelocIdType["id_and_type: Section index & relocation type"]
    InternalRelocEntry --> RelocTargetOffset["target_offset: Target offset in section"]
    
    ExternalReloc --> ExternalRelocEntry["External relocation entry"]
    ExternalRelocEntry --> ExtRelocOffset["offset: Offset in file"]
    ExternalRelocEntry --> ExtRelocIdType["id_and_type: Symbol index & relocation type"]
```

The key difference between RSO and REL files is that RSOs have explicit export and import symbol tables, making them more suitable for reusable library code.

Sources: [src/util/rso.rs:46-248](), [src/util/rso.rs:300-357](), [src/util/rso.rs:378-397]()

## Commands for REL Processing

The toolkit provides the following commands for REL processing:

| Command | Description | Key Parameters |
|---------|-------------|----------------|
| `rel info` | Displays information about a REL file | REL file path, `-r` to show relocations |
| `rel make` | Creates REL files from ELF/PLF files | Input files, project config, module names, version |
| `rel merge` | Merges a DOL + REL(s) into an ELF | DOL file, REL file(s), output ELF path |

### REL Info Command

The `rel info` command parses a REL file and displays information about its structure, including:
- Module ID and version
- Section information (name, type, size, offset)
- Discovered symbols
- Relocations (if `-r` flag is specified)

### REL Make Command

The `rel make` command creates REL files from ELF/PLF files. The workflow is:

```mermaid
flowchart TD
    InputFiles["Input ELF/PLF Files"] --> LoadModules["Load Module Objects"]
    ConfigFile["Project Configuration"] --> |"optional"| LoadExistingRELs["Load Existing REL Headers"]
    LoadModules --> CreateSymbolMap["Create Symbol Map"]
    CreateSymbolMap --> ResolveRelocations["Resolve Relocations"]
    LoadExistingRELs --> |"if specified"| WriteRELs["Write REL Files"]
    ResolveRelocations --> WriteRELs
    WriteRELs --> OutputRELs["Output REL Files"]
    
    subgraph "Key Functions"
        LoadModules --> |"uses"| LoadObj["load_obj()"]
        ResolveRelocations --> |"uses"| ResolveFunc["resolve_relocations()"]
        WriteRELs --> |"uses"| WriteRelFunc["write_rel()"]
    end
```

This command handles all the complex work of resolving relocations between modules, preserving existing REL header information when available, and writing properly formatted REL files.

### REL Merge Command

The `rel merge` command combines a DOL file and one or more REL files into a single ELF file:

```mermaid
flowchart TD
    InputDOL["Input DOL File"] --> ProcessDOL["Process DOL"]
    InputRELs["Input REL Files"] --> ProcessRELs["Process RELs"]
    ProcessDOL --> MergeObjects["Merge Objects"]
    ProcessRELs --> MergeObjects
    MergeObjects --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> AnalyzeCode["Analyze Code (detect functions)"]
    AnalyzeCode --> WriteELF["Write ELF"]
    WriteELF --> OutputELF["Output ELF File"]
```

This is particularly useful for analysis or debugging purposes, as it allows tools to work with a single combined executable.

Sources: [src/cmd/rel.rs:51-124](), [src/cmd/rel.rs:266-409](), [src/cmd/rel.rs:412-475](), [src/cmd/rel.rs:480-618]()

## Commands for RSO Processing

The toolkit provides the following commands for RSO processing:

| Command | Description | Key Parameters |
|---------|-------------|----------------|
| `rso info` | Displays information about an RSO file | RSO file path |
| `rso make` | Creates an RSO from an ELF file | Input ELF, output path, module name, export file |

### RSO Info Command

The `rso info` command parses an RSO file and displays basic information about the module.

### RSO Make Command

The `rso make` command creates an RSO file from an ELF file:

```mermaid
flowchart TD
    InputELF["Input ELF File"] --> LoadELF["Load ELF Object"]
    ExportFile["Export Symbol List"] --> |"optional"| ProcessSymbols["Process Symbols"]
    LoadELF --> ProcessSymbols
    ProcessSymbols --> ProcessSections["Process Sections"]
    ProcessSections --> WriteHeader["Write RSO Header"]
    WriteHeader --> WriteSections["Write Sections"]
    WriteSections --> WriteName["Write Module Name"]
    WriteName --> CollectSymbols["Collect Export/Import Symbols"]
    CollectSymbols --> CollectRelocations["Collect Relocations"]
    CollectRelocations --> ApplyRelocations["Apply Relocations"]
    ApplyRelocations --> WriteSymbolTables["Write Symbol Tables"]
    WriteSymbolTables --> WriteRelocationTables["Write Relocation Tables"]
    WriteRelocationTables --> FinalizeHeader["Finalize Header"]
    FinalizeHeader --> OutputRSO["Output RSO File"]
```

The process involves carefully handling symbol tables, relocations, and section data to create a properly formatted RSO file.

Sources: [src/cmd/rso.rs:25-73](), [src/cmd/rso.rs:76-84](), [src/cmd/rso.rs:130-517]()

## Relocations in REL and RSO Files

Both REL and RSO files use relocations to reference symbols in other modules. The toolkit supports various relocation types:

| Relocation Type | Description |
|-----------------|-------------|
| `R_PPC_ADDR32` | 32-bit absolute address |
| `R_PPC_ADDR16_LO` | Low 16 bits of an address |
| `R_PPC_ADDR16_HI` | High 16 bits of an address |
| `R_PPC_ADDR16_HA` | High 16 bits of an address, adjusted |
| `R_PPC_REL24` | 24-bit relative branch |
| `R_PPC_REL14` | 14-bit relative branch |
| `R_DOLPHIN_NOP` | Special relocation for skipping offsets |
| `R_DOLPHIN_SECTION` | Special relocation for changing sections |
| `R_DOLPHIN_END` | Special relocation marking the end of a list |

The REL format also uses special Dolphin-specific relocations like `R_DOLPHIN_NOP`, `R_DOLPHIN_SECTION`, and `R_DOLPHIN_END` to navigate the relocation tables.

```mermaid
flowchart TD
    RelocProcess["Relocation Processing"]
    
    subgraph "REL Relocations"
        RelRelocType["Relocation Type"] --> StandardRel["Standard ELF relocations"]
        RelRelocType --> DolphinRel["Dolphin-specific relocations"]
        
        StandardRel --> AddrRel["R_PPC_ADDR32, R_PPC_ADDR16_*"]
        StandardRel --> RelRel["R_PPC_REL24, R_PPC_REL14"]
        
        DolphinRel --> NopRel["R_DOLPHIN_NOP: Skip offset"]
        DolphinRel --> SectionRel["R_DOLPHIN_SECTION: Change section"]
        DolphinRel --> EndRel["R_DOLPHIN_END: End of list"]
    end
    
    subgraph "RSO Relocations"
        RsoRelocType["Relocation Type"]
        RsoRelocTarget["Relocation Target"]
        
        RsoRelocType --> InternalRso["Internal: Within the same module"]
        RsoRelocType --> ExternalRso["External: To another module"]
        
        RsoRelocTarget --> SectionRso["Section + Offset (for internal)"]
        RsoRelocTarget --> SymbolRso["Symbol (for external)"]
    end
    
    RelRelocType --> RelocProcess
    RsoRelocType --> RelocProcess
    RelocProcess --> ApplyReloc["Apply relocations to code/data"]
```

The toolkit provides functions for applying relocations during both REL creation and when merging REL files into an ELF.

Sources: [src/util/rel.rs:497-557](), [src/cmd/rel.rs:196-264](), [src/cmd/rel.rs:620-665]()

## Integration with Linker Scripts

When creating REL files, the toolkit can generate appropriate linker scripts. The `generate_ldscript_partial` function in `src/util/lcf.rs` handles this specifically for relocatable objects like REL and RSO.

The generated linker script ensures:
- All sections are properly aligned
- Special sections like `.data` include exception tables
- Required symbols are marked as "FORCEACTIVE" to prevent them from being optimized away
- Entry point sections (like `.init`) are present, even if empty

This helps ensure that the compiled modules will work correctly when loaded by the game.

Sources: [src/util/lcf.rs:60-98]()

## REL vs. RSO Comparison

| Feature | REL | RSO |
|---------|-----|-----|
| **Primary use** | Game-specific modules | Reusable library code |
| **Symbol handling** | Implicit (via relocations) | Explicit export/import tables |
| **Symbol lookup** | By offset/section | By name (with hash) |
| **Module interaction** | Via module IDs | Via symbol names |
| **Version support** | Multiple (1-3) | Single (1) |
| **Special relocations** | Dolphin-specific types | Standard ELF types |

Both formats serve the purpose of providing dynamically loadable code for GameCube/Wii applications, but with different approaches to symbol resolution and module interaction.

Sources: [src/util/rel.rs:38-93](), [src/util/rso.rs:46-158]()

## Process Flow Diagram

The following diagram shows how the toolkit processes REL and RSO files within the larger toolkit architecture:

```mermaid
flowchart TB
    CLICommands["CLI Commands"] --> RelCommands["rel commands"]
    CLICommands --> RsoCommands["rso commands"]
    
    RelCommands --> RelInfo["rel info"]
    RelCommands --> RelMake["rel make"]
    RelCommands --> RelMerge["rel merge"]
    
    RsoCommands --> RsoInfo["rso info"]
    RsoCommands --> RsoMake["rso make"]
    
    RelInfo --> ProcessREL["process_rel()"]
    RelMake --> LoadObj["load_obj()"]
    RelMake --> ResolveRelocations["resolve_relocations()"]
    RelMake --> WriteREL["write_rel()"]
    
    RelMerge --> ProcessDOL["process_dol()"]
    RelMerge --> ProcessREL
    RelMerge --> MergeObjects["merge objects"]
    RelMerge --> LinkRelocations["link_relocations()"]
    RelMerge --> WriteELF["write_elf()"]
    
    RsoInfo --> ProcessRSO["process_rso()"]
    RsoMake --> CreateRSO["create_rso()"]
    
    ProcessREL --> ObjInfo["ObjInfo representation"]
    ProcessRSO --> ObjInfo
    MergeObjects --> ObjInfo
    
    ObjInfo --> Analysis["Binary Analysis"]
    ObjInfo --> Signature["Signature Application"]
    
    subgraph "Core Object Model"
        ObjInfo
    end
```

This diagram shows how the REL and RSO processing components integrate with the rest of the toolkit, particularly how they all use the common `ObjInfo` representation.

Sources: [src/cmd/rel.rs:118-124](), [src/cmd/rso.rs:70-74](), [src/util/rel.rs:351-554](), [src/util/rso.rs:415-569]()

---

