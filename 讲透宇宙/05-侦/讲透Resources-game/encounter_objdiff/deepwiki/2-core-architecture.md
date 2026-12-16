<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/Cargo.toml](objdiff-core/Cargo.toml)
- [objdiff-core/src/diff/data.rs](objdiff-core/src/diff/data.rs)
- [objdiff-core/src/diff/mod.rs](objdiff-core/src/diff/mod.rs)

</details>



This document describes the internal architecture of the `objdiff-core` library that powers all objdiff interfaces. The core provides the fundamental functionality for object file parsing, diffing operations, architecture-specific processing, and result generation. For information about the user interfaces that leverage this core, see [User Interfaces](#4).

## System Overview

The `objdiff-core` serves as the central engine of the objdiff system, providing a modular foundation that can be used across different interfaces and with support for multiple CPU architectures. It handles the parsing of object files, matching of symbols, architecture-specific code disassembly, and generation of detailed difference reports.

```mermaid
graph TD
    subgraph "objdiff-core"
        Parser["Object Parser"]
        Diff["Diffing Engine"]
        Arch["Architecture Support"]
        Config["Configuration"]
        Report["Report Generation"]
        
        Parser --> Diff
        Arch --> Diff
        Config --> Diff
        Diff --> Report
    end
    
    subgraph "External Interfaces"
        CLI["objdiff-cli"]
        GUI["objdiff-gui"]
        WASM["objdiff-wasm"]
    end
    
    objdiff-core --> CLI
    objdiff-core --> GUI
    objdiff-core --> WASM
    
    subgraph "Architecture Modules"
        MIPS["MIPS Module"]
        X86["x86 Module"]
        ARM["ARM Module"]
        PPC["PowerPC Module"]
        SUPERH["SuperH Module"]
        ARM64["ARM64 Module"]
    end
    
    Arch --> MIPS
    Arch --> X86
    Arch --> ARM
    Arch --> PPC
    Arch --> SUPERH
    Arch --> ARM64
```

Sources: [objdiff-core/Cargo.toml:15-117]()

## Component Architecture

The core library is organized into several key functional components that work together to provide the complete diffing functionality. Each component handles a specific aspect of the diffing process.

```mermaid
classDiagram
    class DiffObjs{
        +diff_objs(left, right, prev, diff_config, mapping_config)
    }
    
    class ObjectDiff{
        +symbols: Vec~SymbolDiff~
        +sections: Vec~SectionDiff~
        +mapping_symbols: Vec~MappingSymbolDiff~
    }
    
    class SymbolDiff{
        +target_symbol: Option~usize~
        +match_percent: Option~f32~
        +diff_score: Option~(u64, u64)~
        +instruction_rows: Vec~InstructionDiffRow~
    }
    
    class SectionDiff{
        +match_percent: Option~f32~
        +data_diff: Vec~DataDiff~
        +reloc_diff: Vec~DataRelocationDiff~
    }
    
    class MappingConfig{
        +mappings: BTreeMap~String, String~
        +selecting_left: Option~String~
        +selecting_right: Option~String~
    }
    
    class DiffObjConfig{
        +space_between_args: bool
        +show_flags: bool
        +...other config options
    }
    
    DiffObjs --> ObjectDiff: produces
    DiffObjs --> MappingConfig: uses
    DiffObjs --> DiffObjConfig: uses
    ObjectDiff --> SymbolDiff: contains
    ObjectDiff --> SectionDiff: contains
    ObjectDiff --> MappingSymbolDiff: contains
```

Sources: [objdiff-core/src/diff/mod.rs:32-194]()

### Object Model

The core operates on a structured representation of object files, with the main components being:

1. **Object** - The top-level representation of a parsed object file
2. **Symbol** - Functions, variables, and other named entities within the object file
3. **Section** - Code, data, and BSS areas of the object file
4. **Relocation** - References to addresses that need to be resolved

When diffing objects, the system creates specialized diff structures for each of these components, tracking changes at multiple levels of granularity.

Sources: [objdiff-core/src/diff/mod.rs:32-152]()

## Diffing Process

The diffing engine follows a structured process to compare object files and generate detailed difference reports.

```mermaid
flowchart TD
    Start("Diff Objects") --> LoadObjects["Load Left, Right, and Prev Objects"]
    LoadObjects --> MatchSymbols["Match Symbols Between Objects"]
    MatchSymbols --> MatchSections["Match Sections Between Objects"]
    MatchSections --> InitializeDiffs["Initialize Diff Structures"]
    InitializeDiffs --> ProcessSymbols["Process Symbol Pairs"]
    
    ProcessSymbols --> |"Section Kind = Code"| DiffCode["Diff Code Symbols"]
    ProcessSymbols --> |"Section Kind = Data"| DiffData["Diff Data Symbols"]
    ProcessSymbols --> |"Section Kind = BSS/Common"| DiffBSS["Diff BSS Symbols"]
    
    DiffCode --> ProcessSections["Process Section Pairs"]
    DiffData --> ProcessSections
    DiffBSS --> ProcessSections
    
    ProcessSections --> |"Section Kind = Code"| DiffCodeSections["Diff Code Sections"]
    ProcessSections --> |"Section Kind = Data"| DiffDataSections["Diff Data Sections"]
    ProcessSections --> |"Section Kind = BSS/Common"| DiffBSSSections["Diff BSS Sections"]
    
    DiffCodeSections --> GenerateMappings["Generate Mapping Symbols (if needed)"]
    DiffDataSections --> GenerateMappings
    DiffBSSSections --> GenerateMappings
    
    GenerateMappings --> ReturnResult["Return DiffObjsResult"]
```

Sources: [objdiff-core/src/diff/mod.rs:188-371]()

### Symbol Matching Algorithm

One of the core components of the diffing process is the symbol matching algorithm, which determines which symbols from the left object should be compared with symbols from the right object.

```mermaid
flowchart TD
    Start["matching_symbols()"] --> ApplyMappings["Apply Manual Symbol Mappings"]
    ApplyMappings --> ProcessLeftSymbols["Process Left Object Symbols"]
    ProcessLeftSymbols --> |"For each symbol"| CheckSize["Check Symbol Size > 0"]
    CheckSize --> |"Yes"| CheckIgnored["Check Not Ignored"]
    CheckIgnored --> |"Yes"| FindMatch["Find Matching Symbol in Right Object"]
    FindMatch --> |"Exact Name Match"| AddMatch["Add to Symbol Matches"]
    FindMatch --> |"Compiler-Generated Match (@prefix)"| AddMatch
    FindMatch --> |"Metrowerks Symbol Match (name$number)"| AddMatch
    
    AddMatch --> NextSymbol["Next Symbol"]
    NextSymbol --> CheckSize
    
    CheckSize --> |"No"| NextSymbol
    CheckIgnored --> |"No"| NextSymbol
    
    ProcessLeftSymbols --> ProcessRightSymbols["Process Right Object Symbols"]
    ProcessRightSymbols --> |"For unmatched symbols"| AddRightOnly["Add Right-Only Symbols to Matches"]
    AddRightOnly --> ReturnMatches["Return Symbol Matches"]
```

Sources: [objdiff-core/src/diff/mod.rs:460-594](), [objdiff-core/src/diff/mod.rs:628-676]()

### Data Diffing

For data sections and symbols, the diffing process compares both the raw byte values and any relocations within the data.

```mermaid
flowchart TD
    Start["diff_data_symbol()"] --> GetSections["Get Symbol Sections"]
    GetSections --> CalculateRanges["Calculate Data Ranges"]
    CalculateRanges --> DiffRelocations["Diff Relocations in Ranges"]
    DiffRelocations --> DiffBytes["Diff Raw Bytes with Patience Algorithm"]
    DiffBytes --> CalculateByteMatchRatio["Calculate Byte Match Ratio"]
    
    CalculateByteMatchRatio --> AdjustForRelocations["Adjust Ratio for Relocation Matches"]
    AdjustForRelocations --> CalculatePercentage["Calculate Match Percentage"]
    CalculatePercentage --> CreateSymbolDiffs["Create Symbol Diff Results"]
    CreateSymbolDiffs --> Return["Return Left and Right SymbolDiffs"]
```

Sources: [objdiff-core/src/diff/data.rs:282-388]()

## Configuration System

The core library uses a configuration system that allows for customization of the diffing process through two main configuration structures:

1. **DiffObjConfig** - Controls diffing behavior such as display options and architecture-specific settings
2. **MappingConfig** - Manages manual symbol mappings and symbol selection for comparison

The configuration system allows for adaptability across different project requirements and architectures.

```mermaid
classDiagram
    class DiffObjConfig{
        +space_between_args: bool
        +show_flags: bool
        +mips_settings: MipsArchSettings
        +x86_settings: X86ArchSettings
        +separator() string
    }
    
    class MappingConfig{
        +mappings: BTreeMap~String, String~
        +selecting_left: Option~String~
        +selecting_right: Option~String~
    }
    
    class ProjectConfig{
        +diff_obj_config: DiffObjConfig
        +mapping_config: MappingConfig
    }
    
    ProjectConfig --> DiffObjConfig: contains
    ProjectConfig --> MappingConfig: contains
```

Sources: [objdiff-core/src/diff/mod.rs:26-30](), [objdiff-core/src/diff/mod.rs:449-458]()

## Result Generation

After processing all symbols and sections, the diffing engine produces a structured result that contains detailed information about the differences between the compared objects.

```mermaid
classDiagram
    class DiffObjsResult{
        +left: Option~ObjectDiff~
        +right: Option~ObjectDiff~
        +prev: Option~ObjectDiff~
    }
    
    class ObjectDiff{
        +symbols: Vec~SymbolDiff~
        +sections: Vec~SectionDiff~
        +mapping_symbols: Vec~MappingSymbolDiff~
    }
    
    class SymbolDiff{
        +target_symbol: Option~usize~
        +match_percent: Option~f32~
        +diff_score: Option~(u64, u64)~
        +instruction_rows: Vec~InstructionDiffRow~
    }
    
    class InstructionDiffRow{
        +ins_ref: Option~InstructionRef~
        +kind: InstructionDiffKind
        +branch_from: Option~InstructionBranchFrom~
        +branch_to: Option~InstructionBranchTo~
        +arg_diff: Vec~InstructionArgDiffIndex~
    }
    
    class SectionDiff{
        +match_percent: Option~f32~
        +data_diff: Vec~DataDiff~
        +reloc_diff: Vec~DataRelocationDiff~
    }
    
    DiffObjsResult --> ObjectDiff: contains
    ObjectDiff --> SymbolDiff: contains
    ObjectDiff --> SectionDiff: contains
    SymbolDiff --> InstructionDiffRow: contains
```

Sources: [objdiff-core/src/diff/mod.rs:154-186]()

## Feature System

The core library uses Cargo features to enable modular compilation, particularly for architecture-specific support. This allows users to include only the architectures they need, reducing binary size and compilation time.

| Feature Category | Available Features |
|-----------------|-------------------|
| Architectures   | mips, x86, arm, arm64, ppc, superh |
| Functionality   | bindings, build, config, dwarf, serde |
| Dependencies    | std (standard library support) |

Each architecture feature pulls in the necessary dependencies for parsing and disassembling code for that specific architecture, such as `rabbitizer` for MIPS, `iced-x86` for x86, and `unarm` for ARM.

Sources: [objdiff-core/Cargo.toml:15-117]()

## Extensibility

The architecture of objdiff-core is designed to be extensible in several ways:

1. **New Architectures** - Additional CPU architectures can be supported by implementing the `Arch` trait and integrating with a disassembler
2. **Custom Diffing Algorithms** - The diffing logic can be customized for specific project needs
3. **New Object Formats** - Support for additional object file formats can be added

This extensibility allows the system to adapt to various decompilation projects across different platforms and architectures.

Sources: [objdiff-core/Cargo.toml:84-117]()

## Integration with Interfaces

The `objdiff-core` library is designed to be a portable component that can be used by different user interfaces. It provides a clean API that is consumed by:

1. **objdiff-cli** - Command-line interface
2. **objdiff-gui** - Desktop graphical interface
3. **objdiff-wasm** - WebAssembly module for web use

Each interface presents the same diffing functionality with UI-specific adaptations, using the core library to handle the actual diffing work.

For more details about the specific interfaces, see [User Interfaces](#4).

---

