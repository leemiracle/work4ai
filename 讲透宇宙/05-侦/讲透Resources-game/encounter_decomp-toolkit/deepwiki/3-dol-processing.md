<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 3 DOL Processing · fetched 2026-11-16 -->

# DOL Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cmd/dol.rs](src/cmd/dol.rs)
- [src/obj/splits.rs](src/obj/splits.rs)
- [src/util/bin2c.rs](src/util/bin2c.rs)
- [src/util/split.rs](src/util/split.rs)

</details>



This page documents the DOL processing functionality within decomp-toolkit, focusing on the various commands and processes used to manipulate DOL (Dolphin Object Link) files for GameCube and Wii decompilation projects. For information about specific splitting processes, see [DOL Splitting](#3.1).

## Overview

DOL files are the primary executable file format used by the Nintendo GameCube and Wii consoles. The decomp-toolkit provides a comprehensive set of tools for analyzing, splitting, and manipulating these files to facilitate the decompilation process. DOL processing forms a core part of the decompilation workflow, allowing developers to convert monolithic executables into modular, relocatable objects that can be recompiled and linked back into a working program.

```mermaid
flowchart TD
    subgraph "DOL Processing"
        DOLFile["DOL File"] --> Process["process_dol()"]
        Process --> ObjInfo["ObjInfo Representation"]
        ObjInfo --> Commands["DOL Commands"]
        
        Commands --> Info["info"]
        Commands --> Split["split"]
        Commands --> Diff["diff"]
        Commands --> Apply["apply"]
        Commands --> Config["config"]
        
        Split --> SplitObj["split_obj()"]
        SplitObj --> RelocObjects["Relocatable Objects"]
        SplitObj --> Ldscript["Linker Script"]
        SplitObj --> Assembly["Assembly Files"]
        
        Info --> Display["Display Information"]
        Diff --> CompareSymbols["Compare Symbols"]
        Apply --> UpdateSymbols["Update Project Symbols"]
        Config --> GenerateConfig["Generate Configuration"]
    end
```

Sources: [src/cmd/dol.rs:65-81](), [src/util/dol.rs]()

## DOL File Structure

DOL files contain multiple code and data sections with fixed memory addresses. Understanding this structure is crucial for proper processing:

```mermaid
classDiagram
    class "DOL File" {
        +Header header
        +Text Sections textN
        +Data Sections dataN
        +BSS Section bss
        +Entry Point entry
    }
    
    class "Header" {
        +Text Offsets text_offs[7]
        +Data Offsets data_offs[11]
        +Text Addresses text_addr[7]
        +Data Addresses data_addr[11]
        +Text Sizes text_size[7]
        +Data Sizes data_size[11]
        +BSS Address bss_addr
        +BSS Size bss_size
        +Entry Point entry
    }
    
    "DOL File" *-- "Header"
```

Sources: [src/util/dol.rs]()

## DOL Commands

The toolkit provides five main commands for DOL processing:

### 1. Info Command

Displays detailed information about a DOL file, including sections, symbols, and function data.

```
dol info <dol_file> [-s <selfile>]
```

The info command loads the DOL file, performs signature analysis, detects functions through control flow analysis, and displays:
- Basic file information (name, entry point)
- Section details (name, address, size, file offset)
- Discovered symbols (section, address, size, name)
- Function information (discovered from exception tables)

If a selfile is provided, its symbol information will be applied to the DOL file before displaying the information.

Sources: [src/cmd/dol.rs:83-93](), [src/cmd/dol.rs:512-574]()

### 2. Split Command

Splits a DOL file into relocatable objects according to a configuration file.

```
dol split <config> <out_dir> [--no-update] [-j <jobs>]
```

This is the most complex command and performs several key operations:
1. Loads the configuration file
2. Analyzes the DOL file (and any associated modules)
3. Updates symbols and creates relocations
4. Splits the object into units based on configuration
5. Generates a linker script
6. Writes object files and assembly code
7. Extracts specified symbols to binary or header files

The `--no-update` flag skips updating splits and symbol files, which is useful for build systems. The `-j` option specifies the number of threads to use for parallel processing.

Sources: [src/cmd/dol.rs:95-111](), [src/cmd/dol.rs:575-1096]()

### 3. Diff Command

Compares symbols in a linked ELF file with the symbols in the project configuration.

```
dol diff <config> <elf_file>
```

This command is useful for identifying differences between an original DOL and a recompiled version, helping to ensure the decompilation matches the original.

Sources: [src/cmd/dol.rs:113-123]()

### 4. Apply Command

Applies updated symbols from a linked ELF to the project configuration.

```
dol apply <config> <elf_file> [--full]
```

This command updates the project's symbol information based on a newly linked ELF file, facilitating iterative improvement of the decompilation. The `--full` flag forces updating of anonymous local symbol names even if they are similar.

Sources: [src/cmd/dol.rs:125-138]()

### 5. Config Command

Generates a project configuration file from a DOL (and optionally REL files).

```
dol config <objects> -o <out_file>
```

This command creates an initial configuration file for a decompilation project based on the provided DOL and REL files.

Sources: [src/cmd/dol.rs:140-150]()

## DOL Processing Pipeline

The DOL processing pipeline follows several key steps:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant DOLCmd as "DOL Command"
    participant Processor as "DOL Processor"
    participant Analyzer as "Binary Analyzer"
    participant Splitter as "Object Splitter"
    participant Generator as "Output Generator"
    
    CLI->>DOLCmd: "Execute command"
    DOLCmd->>Processor: "process_dol()"
    Processor->>DOLCmd: "ObjInfo"
    
    alt Info Command
        DOLCmd->>Analyzer: "Detect functions"
        Analyzer->>DOLCmd: "Function info"
        DOLCmd->>CLI: "Display information"
    else Split Command
        DOLCmd->>Analyzer: "Analyze DOL"
        Analyzer->>DOLCmd: "Analysis result"
        DOLCmd->>Splitter: "update_splits()"
        Splitter->>DOLCmd: "Updated splits"
        DOLCmd->>Splitter: "split_obj()"
        Splitter->>DOLCmd: "Split objects"
        DOLCmd->>Generator: "Write ELF, assembly, etc."
        Generator->>CLI: "Output files"
    end
```

Sources: [src/cmd/dol.rs:417-425](), [src/util/dol.rs](), [src/util/split.rs:818-875]()

## Object Splitting Process

The object splitting process is a central feature of DOL processing:

```mermaid
flowchart TD
    ObjInfo["DOL as ObjInfo"] --> UpdateSplits["update_splits()"]
    
    UpdateSplits --> SplitCtors["Split .ctors/.dtors"]
    UpdateSplits --> SplitExtab["Split extab/extabindex"]
    UpdateSplits --> CreateGapSplits["Create gap splits"]
    UpdateSplits --> UpdateCommonSplits["Update common BSS"]
    UpdateSplits --> ValidateSplits["Validate splits"]
    UpdateSplits --> AddPaddingSymbols["Add padding symbols"]
    UpdateSplits --> ResolveLinkOrder["Resolve link order"]
    
    ResolveLinkOrder --> SplitObj["split_obj()"]
    
    SplitObj --> UnitCreation["Create unit objects"]
    UnitCreation --> HandleSymbols["Process symbols"]
    UnitCreation --> HandleRelocations["Process relocations"]
    
    SplitObj --> WriteObjects["Write ELF files"]
    SplitObj --> GenerateLdscript["Generate linker script"]
    SplitObj --> WriteAsm["Write assembly"]
```

Sources: [src/util/split.rs:818-875](), [src/util/split.rs:975-1118]()

### Splitting Sections

The toolkit employs several specialized strategies for splitting different section types:

1. **Constructor/Destructor Sections** (.ctors/.dtors): These sections contain function pointers that must be carefully split to preserve initialization/cleanup behavior.

2. **Exception Tables** (extab/extabindex): These sections contain exception handling data that must maintain alignment and correct references.

3. **Gap Handling**: The splitter creates new splits for gaps between existing splits, ensuring all code and data is properly allocated.

4. **Common BSS Handling**: Special handling for common BSS sections to maintain correct symbol visibility.

5. **Padding Symbols**: Creation of padding symbols to fill gaps between splits and symbols, ensuring proper linking.

Sources: [src/util/split.rs:23-117](), [src/util/split.rs:118-305](), [src/util/split.rs:308-456](), [src/util/split.rs:459-478](), [src/util/split.rs:545-731]()

## Symbol and Relocation Handling

A critical aspect of DOL processing is the correct handling of symbols and relocations:

| Process | Description |
|---------|-------------|
| Symbol Discovery | Identifies functions and data objects in the binary |
| Size Calculation | Determines symbol sizes based on adjacent symbols and control flow |
| Relocation Creation | Creates relocations for references between symbols |
| Symbol Extraction | Extracts specific symbols to binary or header files |
| Symbol Globalization | Promotes local symbols to global when needed for external references |

Sources: [src/cmd/dol.rs:586-673](), [src/cmd/dol.rs:674-811](), [src/util/bin2c.rs:52-118]()

### Binary and Header Extraction

The toolkit can extract symbols to binary files or C header files:

```mermaid
flowchart TD
    DOLSplit["DOL Split Command"] --> ExtractConfig["Extract Configuration"]
    ExtractConfig --> Binary["Binary Extraction"]
    ExtractConfig --> Header["Header Generation"]
    
    Binary --> BinaryFile[".bin File"]
    Header --> HeaderType{"Header Type"}
    
    HeaderType -->|"Symbol"| SymbolHeader["Full Symbol Definition"]
    HeaderType -->|"Raw"| RawHeader["Raw Byte Array"]
    HeaderType -->|"None"| NoHeader["No Header Output"]
    
    SymbolHeader & RawHeader --> HeaderFile[".h File"]
```

The extraction process can:
- Write binary data directly to a file
- Generate C header files with different formats:
  - Full symbol definitions with alignment attributes
  - Raw byte arrays
  - Skip header generation for custom processing

Sources: [src/cmd/dol.rs:1003-1063](), [src/util/bin2c.rs:52-118]()

## Configuration System

DOL processing is guided by a comprehensive configuration system:

```mermaid
classDiagram
    class ProjectConfig {
        +ModuleConfig base
        +Optional~String~ selfile
        +Optional~String~ selfile_hash
        +Optional~u8~ mw_comment_version
        +bool quick_analysis
        +Vector~ModuleConfig~ modules
        +bool detect_objects
        +bool detect_strings
        +bool write_asm
        +Optional~u32~ common_start
        +bool symbols_known
        +bool fill_gaps
        +bool export_all
        +Optional~String~ object_base
        +bool extract_objects
    }
    
    class ModuleConfig {
        +Optional~String~ name
        +String object
        +Optional~String~ hash
        +Optional~String~ splits
        +Optional~String~ symbols
        +Optional~String~ map
        +Vector~String~ force_active
        +Optional~String~ ldscript_template
        +Optional~Vector~String~~ links
        +Vector~ExtractConfig~ extract
        +Vector~BlockRelocationConfig~ block_relocations
        +Vector~AddRelocationConfig~ add_relocations
    }
    
    class ExtractConfig {
        +String symbol
        +Optional~String~ rename
        +Optional~String~ binary
        +Optional~String~ header
        +Optional~String~ header_type
        +Optional~String~ custom_type
        +Optional~Value~ custom_data
    }
    
    ProjectConfig *-- ModuleConfig
    ModuleConfig *-- ExtractConfig
```

The configuration defines:
- The DOL file and related modules to process
- Symbol and split file locations
- Analysis options
- Extraction settings
- Relocation overrides
- Output preferences

Sources: [src/cmd/dol.rs:198-367]()

## Integration with Binary Analysis

DOL processing makes extensive use of the toolkit's binary analysis capabilities to:

1. Detect functions and their boundaries
2. Identify object boundaries
3. Detect strings
4. Analyze control flow
5. Track relocations

These analysis capabilities are critical for accurate DOL splitting and symbol generation.

Sources: [src/cmd/dol.rs:22-31](), [src/cmd/dol.rs:866-879](), [src/cmd/dol.rs:909-924]()

## Common Use Cases

The DOL processing functionality supports several key decompilation workflows:

1. **Initial Project Setup**: Using `dol config` to generate an initial project configuration, followed by `dol split` to create the first set of object files.

2. **Iterative Refinement**: Using `dol diff` to identify differences between the original and recompiled code, and `dol apply` to update symbol information.

3. **Asset Extraction**: Using the extraction capabilities in `dol split` to extract binary data or generate header files for embedded assets.

4. **Analysis and Documentation**: Using `dol info` to explore the structure and content of a DOL file.

Sources: [src/cmd/dol.rs:65-150]()

## ObjSplit Structure

The ObjSplit structure is a fundamental component that defines how sections are divided:

```mermaid
classDiagram
    class ObjSplit {
        +String unit
        +u32 end
        +Optional~u32~ align
        +bool common
        +bool autogenerated
        +bool skip
        +Optional~String~ rename
    }
    
    class ObjSplits {
        +BTreeMap~u32, Vector~ObjSplit~~ splits
        +iter()
        +iter_mut()
        +for_address(u32)
        +for_range(Range)
        +for_unit(String)
        +push(u32, ObjSplit)
        +remove(u32)
    }
    
    ObjSplits o-- ObjSplit
```

Each ObjSplit defines:
- The translation unit it belongs to
- Its end address
- Alignment requirements
- Whether it's part of common BSS
- Whether it was automatically generated
- Whether to skip it during output
- An optional section name override

Sources: [src/obj/splits.rs:12-25](), [src/obj/splits.rs:51-116]()

---

