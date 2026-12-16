<!-- source: DeepWiki mcp.deepwiki.com · repo N64Recomp/N64Recomp · page 3 Input Processing · fetched 2026-11-16 -->

# Input Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/elf.cpp](src/elf.cpp)
- [src/main.cpp](src/main.cpp)
- [src/symbol_lists.cpp](src/symbol_lists.cpp)

</details>



This page documents how the N64Recomp system processes various input files to prepare them for recompilation. Input processing is a critical first step in the recompilation pipeline, responsible for parsing different file formats, extracting code and data sections, and building the internal representation used throughout the recompilation process.

For information about the configuration options that control input processing, see [Configuration System](#3.1).

## Input Types Overview

N64Recomp supports multiple input formats, each serving different purposes:

| Input Type | Description | Primary Use Case |
|------------|-------------|------------------|
| ELF Files | Object files that contain compiled N64 code with symbols, sections, and relocations | Primary source for recompilation from source code |
| Symbol Files | Custom format with function and section definitions | Used with existing ROMs without source code |
| ROM Files | N64 ROM images (.z64, .n64, .v64) | Used alongside symbol files when no source is available |
| Reference Symbol Files | Symbol files from the original game | Used for mod development to identify and patch functions |

These different input types allow N64Recomp to handle both source-based recompilation and ROM-based recompilation scenarios.

Sources: [src/main.cpp:315-448]()

## Input Processing Workflow

```mermaid
flowchart TD
    Start["Start Recompilation"]
    ConfigLoad["Load Configuration File"]
    InputCheck["Check Input Type"]
    
    ELFPath["ELF File Path Present?"]
    SymPath["Symbol File Path Present?"]

    ReadELF["Read ELF File
    - Parse sections
    - Extract symbols
    - Process relocations"]
    
    ReadSym["Read Symbol File"]
    ReadROM["Read ROM File"]

    ManualFuncs["Add Manual Functions"]
    ApplyConfig["Apply Configuration
    - Mark stubbed functions
    - Mark ignored functions
    - Rename functions
    - Apply instruction patches"]

    Context["Create Context Object"]
    
    Start --> ConfigLoad
    ConfigLoad --> InputCheck
    InputCheck --> ELFPath
    
    ELFPath -->|Yes| ReadELF
    ELFPath -->|No| SymPath
    
    SymPath -->|Yes| ReadSym
    SymPath -->|No| Error["Error: No input file specified"]
    
    ReadSym --> ReadROM
    ReadROM --> Context
    
    ReadELF --> ManualFuncs
    ManualFuncs --> ApplyConfig
    
    ReadROM --> ApplyConfig
    
    ApplyConfig --> RecompileStart["Begin Recompilation"]
```

The workflow shows how N64Recomp processes input files based on configuration settings, building a unified context regardless of input type.

Sources: [src/main.cpp:269-448]()

## Context Building

The central data structure in N64Recomp is the `Context`, which holds all information extracted from input files:

```mermaid
classDiagram
    class Context {
        +vector~Section~ sections
        +vector~Function~ functions
        +map~string, size_t~ functions_by_name
        +map~uint32_t, vector~size_t~~ functions_by_vram
        +vector~vector~size_t~~ section_functions
        +vector~uint8_t~ rom
        +from_elf_file()
        +from_symbol_file()
        +import_reference_context()
    }
    
    class Section {
        +string name
        +uint32_t ram_addr
        +uint32_t rom_addr
        +uint32_t size
        +vector~Reloc~ relocs
        +uint16_t bss_section_index
        +uint32_t bss_size
        +bool relocatable
        +bool executable
        +bool has_mips32_relocs
    }
    
    class Function {
        +string name
        +uint32_t vram
        +uint32_t rom
        +vector~uint32_t~ words
        +uint16_t section_index
        +bool ignored
        +bool stubbed
        +bool reimplemented
        +map~size_t, string~ function_hooks
    }
    
    class Reloc {
        +uint32_t address
        +uint32_t symbol_index
        +uint32_t target_section_offset
        +uint16_t target_section
        +RelocType type
        +bool reference_symbol
    }
    
    Context "1" *-- "many" Section
    Context "1" *-- "many" Function
    Section "1" *-- "many" Reloc
```

This data structure represents the complete knowledge about the N64 binary being processed, containing all sections, functions, symbols, and their relationships.

Sources: [src/main.cpp:12-14](), [src/elf.cpp:9-193]()

## ELF File Processing

ELF (Executable and Linkable Format) files are the primary input source when recompiling from source code. The ELF processing involves several steps:

1. Loading the ELF file and verifying it's a 32-bit MIPS big-endian ELF
2. Reading all sections (code, data, bss, etc.)
3. Processing the symbol table to extract functions and data symbols
4. Handling relocations (R_MIPS_HI16, R_MIPS_LO16, R_MIPS_26, etc.)
5. Building the ROM image by copying section data

### ELF Section Processing

```mermaid
flowchart TD
    LoadELF["Load ELF File"]
    VerifyHeader["Verify ELF Header
    - 32-bit MIPS
    - Big Endian"]
    
    FindSegments["Find Load Segments"]
    ScanSections["Scan Sections for:
    - Executable code
    - Data
    - BSS
    - Relocations"]
    
    BuildROM["Build ROM Image
    - Copy section data
    - Calculate addresses"]
    
    ProcessSymbols["Process Symbol Table
    - Functions
    - Data symbols"]
    
    ProcessRelocs["Process Relocations
    - R_MIPS_HI16/LO16 pairs
    - R_MIPS_26 (jump targets)
    - R_MIPS_32 (data references)"]
    
    UpdateContext["Update Context with
    - Sections
    - Functions
    - Relocations"]
    
    LoadELF --> VerifyHeader
    VerifyHeader --> FindSegments
    FindSegments --> ScanSections
    ScanSections --> BuildROM
    BuildROM --> ProcessSymbols
    ProcessSymbols --> ProcessRelocs
    ProcessRelocs --> UpdateContext
```

This diagram illustrates the process of extracting information from an ELF file to build the context needed for recompilation.

Sources: [src/elf.cpp:198-608](), [src/elf.cpp:619-651]()

### Relocation Processing

One of the most complex aspects of ELF processing is handling relocations, which specify how to adjust addresses when code is loaded at a different base address:

| Relocation Type | Description | Handling |
|-----------------|-------------|----------|
| R_MIPS_HI16 | High 16 bits of 32-bit address | Paired with LO16, adjusted after calculating full address |
| R_MIPS_LO16 | Low 16 bits of 32-bit address | Paired with HI16, uses sign-extended immediate |
| R_MIPS_26 | 26-bit jump target | Adjusted relative to section base |
| R_MIPS_32 | 32-bit absolute address | Direct relocation |
| R_MIPS_NONE | No relocation | Used for disabled relocations |

N64Recomp pays special attention to HI16/LO16 pairs since they work together to reference 32-bit addresses in MIPS code.

Sources: [src/elf.cpp:367-604]()

## Symbol File Processing

For ROM-based recompilation where source code is unavailable, N64Recomp uses custom symbol files along with the actual ROM:

1. Read the ROM file to access the raw binary data
2. Load the symbol file which defines:
   - Sections (address ranges in the ROM)
   - Functions (name, address, size)
   - Data symbols
3. Apply special handling for renamed, reimplemented, or ignored functions
4. Create a context with the parsed information

```mermaid
flowchart TD
    ReadROM["Read ROM File"]
    ReadSymbols["Read Symbol File"]
    
    BuildSections["Build Sections"]
    BuildFunctions["Extract Functions"]
    
    HandleReimpl["Handle Special Functions
    - Renamed (_recomp suffix)
    - Reimplemented
    - Ignored"]
    
    BuildContext["Build Context"]
    
    ReadROM --> BuildContext
    ReadSymbols --> BuildSections
    BuildSections --> BuildFunctions
    BuildFunctions --> HandleReimpl
    HandleReimpl --> BuildContext
```

Symbol files provide a way to define the structure of an existing ROM without having the original source code.

Sources: [src/main.cpp:386-446]()

## Function and Symbol Management

After loading from either ELF or symbol files, N64Recomp applies several transformations to the functions:

### Special Function Handling

The system maintains lists of functions that need special handling:

1. **Reimplemented Functions**: Functions that are implemented natively in the runtime environment
2. **Ignored Functions**: Functions that should not be recompiled
3. **Renamed Functions**: Functions that need to be renamed (usually with _recomp suffix)

These lists are defined in the source code and can be extended via configuration.

Sources: [src/symbol_lists.cpp:3-660](), [src/main.cpp:472-510]()

### Manual Functions and Patches

N64Recomp supports adding manual function definitions and applying instruction patches:

1. **Manual Functions**: Functions explicitly added to the context that aren't in the input file
2. **Instruction Patches**: Single-instruction modifications applied to specific addresses
3. **Function Hooks**: Text inserted at specific points in a function's recompiled code

```mermaid
flowchart TD
    LoadContext["Loaded Context"]
    
    AddManual["Add Manual Functions
    from Configuration"]
    
    ApplyStubs["Apply Function Stubbing"]
    ApplyIgnore["Mark Ignored Functions"]
    ApplyRename["Rename Functions"]
    
    ApplyPatches["Apply Instruction Patches"]
    ApplyHooks["Apply Function Hooks"]
    
    FinalContext["Final Processed Context"]
    
    LoadContext --> AddManual
    AddManual --> ApplyStubs
    ApplyStubs --> ApplyIgnore
    ApplyIgnore --> ApplyRename
    ApplyRename --> ApplyPatches
    ApplyPatches --> ApplyHooks
    ApplyHooks --> FinalContext
```

This functionality allows for precise control over the recompilation process, enabling users to fix bugs or modify behavior of the original code.

Sources: [src/main.cpp:16-73](), [src/main.cpp:515-571]()

## Reference Symbol Handling

For modding purposes, N64Recomp supports reference symbol files:

1. **Function Reference Symbols**: Define functions from the original game
2. **Data Reference Symbols**: Define data structures from the original game
3. **Import Reference Context**: Merge reference symbols with the main context

Reference symbols allow mods to patch specific functions in the original game without needing to rebuild everything.

```mermaid
flowchart TD
    LoadConfig["Load Configuration"]
    
    CheckRefSym["Check for Reference Symbol Files"]
    
    LoadFuncRef["Load Function Reference Symbols"]
    LoadDataRef["Load Data Reference Symbols"]
    
    ImportRef["Import Reference Context"]
    
    ResolveRefs["Resolve References
    - Map Mod Functions to Original
    - Handle Cross-Module Relocations"]
    
    CheckRefSym -->|"Present"| LoadFuncRef
    CheckRefSym -->|"Not Present"| BuildMain["Build Main Context Only"]
    
    LoadFuncRef --> LoadDataRef
    LoadDataRef --> ImportRef
    ImportRef --> ResolveRefs
    ResolveRefs --> Continue["Continue Recompilation"]
```

Reference symbols are crucial for the modding workflow, allowing patches to target specific parts of the original game.

Sources: [src/main.cpp:324-345]()

## Context Dumping

For debugging and analysis purposes, N64Recomp can dump the processed context to TOML files:

1. Functions and sections are written to a function context file
2. Data symbols are written to a data context file
3. Relocations are also included in the dumped files

This functionality helps in understanding the structure of the binary and verifying that input processing worked correctly.

Sources: [src/main.cpp:160-251]()

---

