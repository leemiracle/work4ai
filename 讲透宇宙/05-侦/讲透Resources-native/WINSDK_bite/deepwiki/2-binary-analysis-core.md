<!-- source: DeepWiki mcp.deepwiki.com · repo WINSDK/bite · page 2 Binary Analysis Core · fetched 2026-11-16 -->

# Binary Analysis Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [binformat/Cargo.toml](binformat/Cargo.toml)
- [binformat/src/elf.rs](binformat/src/elf.rs)
- [binformat/src/lib.rs](binformat/src/lib.rs)
- [binformat/src/macho.rs](binformat/src/macho.rs)
- [binformat/src/pe.rs](binformat/src/pe.rs)
- [debugvault/src/dwarf.rs](debugvault/src/dwarf.rs)
- [debugvault/src/lib.rs](debugvault/src/lib.rs)
- [debugvault/src/pdb.rs](debugvault/src/pdb.rs)
- [decoder-arm/src/armv7/thumb.rs](decoder-arm/src/armv7/thumb.rs)
- [processor/Cargo.toml](processor/Cargo.toml)
- [processor/src/blocks.rs](processor/src/blocks.rs)
- [processor/src/lib.rs](processor/src/lib.rs)
- [processor_shared/src/lib.rs](processor_shared/src/lib.rs)

</details>



This document covers the binary analysis system that powers BiTE. The Binary Analysis Core is responsible for loading, parsing, and analyzing binary files in various formats, extracting debug information, and providing a structured representation that can be visualized in the BiTE interface. For information about the specific instruction decoders, see [Instruction Decoders](#3).

## Overview

The Binary Analysis Core serves as the foundation of BiTE's analysis capabilities, providing the following key functions:

- Binary file format parsing (ELF, PE, Mach-O)
- Architecture detection and instruction decoding
- Debug information extraction and symbol resolution
- Section and segment identification
- Block-based content organization for display

```mermaid
graph TD
    subgraph "Binary Analysis Pipeline"
        BinaryFile["Binary File"] --> Processor["Processor"]
        Processor --> FormatParsing["Format Parsing"]
        Processor --> DebugInfo["Debug Information"]
        Processor --> InstructionDecoding["Instruction Decoding"]
        Processor --> BlockGeneration["Block Generation"]
        
        FormatParsing --> SectionExtraction["Section Extraction"]
        DebugInfo --> SymbolIndex["Symbol Index"]
        InstructionDecoding --> InstructionMap["Instruction Map"]
        
        SectionExtraction --> BlockGeneration
        SymbolIndex --> BlockGeneration
        InstructionMap --> BlockGeneration
        
        BlockGeneration --> TokenizedBlocks["Tokenized Blocks"]
    end
```

Sources: [processor/src/lib.rs](). [processor/src/blocks.rs]()

## Architecture

The Binary Analysis Core centers around the `Processor` struct, which orchestrates the entire analysis process and provides a unified interface for accessing binary information.

```mermaid
classDiagram
    class Processor {
        +entrypoint: PhysAddr
        +path: PathBuf
        +index: Index
        -sections: Vec~Section~
        -segments: Vec~Segment~
        -errors: AddressMap~Error~
        -instructions: AddressMap~Instruction~
        +parse(path: Path) -> Result~Self, Error~
        +instruction_tokens(instruction, symbols) -> Vec~Token~
        +instruction_by_addr(addr) -> Option~&Instruction~
        +error_by_addr(addr) -> Option~&Error~
        +section_by_addr(addr) -> Option~&Section~
        +compute_block_boundaries() -> Vec~usize~
        +parse_blocks(addr) -> Vec~Block~
    }
    
    class Index {
        +syms: AddressMap~Arc~Symbol~~
        +file_attrs: AddressMap~FileAttr~
        +prefixes: PrefixMatcher
        +parse(obj, path, syms) -> Result~Self, Error~
        +get_sym_by_addr(addr) -> Option~Arc~Symbol~~
        +get_file_by_addr(addr) -> Option~&FileAttr~
    }
    
    class Section {
        +name: String
        +ident: &'static str
        +kind: SectionKind
        -bytes: &'static [u8]
        +start: PhysAddr
        +end: PhysAddr
    }
    
    class Block {
        +addr: usize
        +content: BlockContent
        +len() -> usize
        +tokenize(&mut TokenStream)
    }
    
    class BlockContent {
        <<enum>>
        +SectionStart{section}
        +SectionEnd{section}
        +Label{symbol}
        +Instruction{inst, bytes}
        +Error{err, bytes}
        +CString{bytes}
        +Got{size, symbol}
        +Pointer{value, symbol}
        +DataStructure{ident, fields}
        +Bytes{bytes}
    }
    
    Processor --> "1" Index
    Processor --> "*" Section
    Processor ..> "creates" Block
    Block --> "1" BlockContent
```

Sources: [processor/src/lib.rs:130-174](), [debugvault/src/lib.rs:114-129](), [processor/src/blocks.rs:16-76]()

### Binary Analysis Workflow

The Binary Analysis Core follows a structured workflow to analyze binary files:

```mermaid
flowchart TD
    Start["Load Binary File"] --> DetectFormat["Detect Binary Format"]
    DetectFormat --> ParseSections["Parse Sections and Segments"]
    ParseSections --> ExtractDebug["Extract Debug Information"]
    ExtractDebug --> BuildSymbolIndex["Build Symbol Index"]
    BuildSymbolIndex --> DetectArch["Detect Architecture"]
    DetectArch --> DecodeInstructions["Decode Instructions"]
    DecodeInstructions --> GenerateBlocks["Generate Blocks"]
    GenerateBlocks --> End["Analysis Complete"]
```

Sources: [processor/src/lib.rs:177-428]()

## Processor System

The `Processor` struct is the core component that manages the binary analysis process. It's implemented in [processor/src/lib.rs:130-507]() and provides the following key capabilities:

1. **Binary Loading**: Loads and maps the binary file into memory
2. **Format Detection**: Identifies the binary format (ELF, PE, Mach-O)
3. **Section Analysis**: Extracts and categorizes sections from the binary
4. **Instruction Decoding**: Decodes instructions based on the detected architecture
5. **Symbol Resolution**: Builds a symbol index for resolving addresses to names
6. **Block Generation**: Creates displayable blocks from the binary content

### Binary Format Parsing

The Binary Analysis Core supports multiple binary formats through specific parsers:

| Format | Description | Implementation |
|--------|-------------|----------------|
| ELF | Executable and Linkable Format (Linux/Unix) | [binformat/src/elf.rs]() |
| PE | Portable Executable (Windows) | [binformat/src/pe.rs]() |
| Mach-O | Mach Object (macOS) | [binformat/src/macho.rs]() |

The format parsing process extracts key information:

```mermaid
graph TD
    FormatParser["Format Parser"] --> Sections["Sections"]
    FormatParser --> Segments["Segments"]
    FormatParser --> Symbols["Symbols"]
    FormatParser --> EntryPoint["Entry Point"]
    FormatParser --> ImportTable["Import Table"]
    
    Sections --> CodeSections["Code Sections"]
    Sections --> DataSections["Data Sections"]
    Sections --> DebugSections["Debug Sections"]
```

Sources: [processor/src/lib.rs:188-220](), [binformat/src/lib.rs]()

## Debug Information Processing

The Debug Information system, encapsulated in the `debugvault` crate, handles extracting and processing debug information from binary files.

```mermaid
graph TD
    DebugVault["Debug Vault"] --> SymbolExtraction["Symbol Extraction"]
    DebugVault --> SourceMapping["Source Mapping"]
    DebugVault --> SymbolDemangling["Symbol Demangling"]
    
    SymbolExtraction --> DwarfParser["DWARF Parser"]
    SymbolExtraction --> PdbParser["PDB Parser"]
    
    SourceMapping --> FileAttributes["File Attributes"]
    
    SymbolDemangling --> MsvcDemangler["MSVC Demangler"]
    SymbolDemangling --> ItaniumDemangler["Itanium Demangler"]
    SymbolDemangling --> RustDemangler["Rust Demangler"]
    
    DwarfParser --> SymbolIndexing["Symbol Indexing"]
    PdbParser --> SymbolIndexing
    
    SymbolIndexing --> PrefixMatcher["Prefix Matcher"]
```

Sources: [debugvault/src/lib.rs:114-284](), [debugvault/src/dwarf.rs](), [debugvault/src/pdb.rs]()

### Symbol Index

The Symbol Index (`Index` struct) provides efficient access to symbolic information:

1. **Symbol Resolution**: Maps addresses to symbol names
2. **Source Mapping**: Maps addresses to source file locations
3. **Fast Lookup**: Uses address maps and prefix matchers for efficient queries

The symbol index is built during the initial parsing phase and is used throughout the analysis process to provide meaningful names for addresses in the binary.

Sources: [debugvault/src/lib.rs:130-203]()

## Block System

The Block system organizes binary content into displayable units, each representing a logical element in the binary.

```mermaid
flowchart TD
    ComputeBoundaries["Compute Block Boundaries"] --> SectionBoundaries["Section Boundaries"]
    ComputeBoundaries --> InstructionBoundaries["Instruction Boundaries"]
    ComputeBoundaries --> SymbolBoundaries["Symbol Boundaries"]
    
    SectionBoundaries --> BlockList["Block List"]
    InstructionBoundaries --> BlockList
    SymbolBoundaries --> BlockList
    
    BlockList --> ParseBlock["Parse Block at Address"]
    ParseBlock --> DetermineSectionType["Determine Section Type"]
    
    DetermineSectionType -- "Code" --> ParseCodeBlock["Parse Code Block"]
    DetermineSectionType -- "Data" --> ParseDataBlock["Parse Data Block"]
    DetermineSectionType -- "String" --> ParseStringBlock["Parse String Block"]
    
    ParseCodeBlock --> CheckInstruction["Check for Instruction"]
    CheckInstruction -- "Found" --> CreateInstructionBlock["Create Instruction Block"]
    CheckInstruction -- "Not Found" --> CheckError["Check for Error"]
    CheckError -- "Found" --> CreateErrorBlock["Create Error Block"]
    CheckError -- "Not Found" --> CreateBytesBlock["Create Bytes Block"]
    
    ParseDataBlock --> DetermineDataType["Determine Data Type"]
    DetermineDataType -- "Pointer" --> CreatePointerBlock["Create Pointer Block"]
    DetermineDataType -- "Structure" --> CreateStructureBlock["Create Structure Block"]
    
    ParseStringBlock --> CreateStringBlock["Create String Block"]
```

Sources: [processor/src/blocks.rs:191-590]()

### Block Types

The `BlockContent` enum defines different types of blocks that can be displayed:

| Block Type | Description | Implementation |
|------------|-------------|----------------|
| SectionStart/End | Marks section boundaries | [processor/src/blocks.rs:17-22]() |
| Label | Named symbol | [processor/src/blocks.rs:23-25]() |
| Instruction | Decoded instruction | [processor/src/blocks.rs:26-29]() |
| Error | Error during decoding | [processor/src/blocks.rs:30-33]() |
| CString | Null-terminated string | [processor/src/blocks.rs:34-36]() |
| Got | Global Offset Table entry | [processor/src/blocks.rs:37-40]() |
| Pointer | Memory pointer | [processor/src/blocks.rs:41-44]() |
| DataStructure | Structured data type | [processor/src/blocks.rs:45-49]() |
| Bytes | Raw byte data | [processor/src/blocks.rs:50-52]() |

Each block type provides specific tokenization logic for proper display in the user interface.

Sources: [processor/src/blocks.rs:16-52](), [processor/src/blocks.rs:78-188]()

## Instruction Handling

The Binary Analysis Core handles instructions through a unified interface, regardless of the specific architecture:

```mermaid
classDiagram
    class Instruction {
        <<union>>
        +x86: ManuallyDrop~x86_64::protected_mode::Instruction~
        +x64: ManuallyDrop~x86_64::long_mode::Instruction~
        +riscv: ManuallyDrop~riscv::Instruction~
        +mips: ManuallyDrop~mips::Instruction~
        +armv7: ManuallyDrop~arm::armv7::Instruction~
        +aarch64: ManuallyDrop~arm::armv8::a64::Instruction~
    }
    
    class Processor {
        -instruction_tokens: fn(&Instruction, &Index) -> Vec~Token~
        -instruction_width: fn(&Instruction) -> usize
        +instruction_tokens(&self, instruction, symbols) -> Vec~Token~
        +instruction_width(&self, instruction) -> usize
    }
    
    Processor --> Instruction
```

The `Instruction` union type allows the processor to handle instructions from different architectures through a common interface. Function pointers are set up during initialization to handle architecture-specific operations like tokenization and width calculation.

Sources: [processor/src/lib.rs:35-42](), [processor/src/lib.rs:430-438]()

### Architecture Detection and Instruction Decoding

The processor detects the binary's architecture and sets up the appropriate decoder:

```mermaid
flowchart TD
    DetectArch["Detect Architecture"] --> ChooseDecoder["Choose Decoder"]
    
    ChooseDecoder -- "x86" --> X86Decoder["x86 Decoder"]
    ChooseDecoder -- "x86_64" --> X64Decoder["x64 Decoder"]
    ChooseDecoder -- "ARM" --> ARMDecoder["ARM Decoder"]
    ChooseDecoder -- "AArch64" --> AArch64Decoder["AArch64 Decoder"]
    ChooseDecoder -- "RISC-V" --> RISCVDecoder["RISC-V Decoder"]
    ChooseDecoder -- "MIPS" --> MIPSDecoder["MIPS Decoder"]
    
    X86Decoder --> DecodeInstructions["Decode Instructions"]
    X64Decoder --> DecodeInstructions
    ARMDecoder --> DecodeInstructions
    AArch64Decoder --> DecodeInstructions
    RISCVDecoder --> DecodeInstructions
    MIPSDecoder --> DecodeInstructions
    
    DecodeInstructions --> InstructionList["Instruction List"]
```

The instruction decoding process is implemented through the `impl_recursion!` macro, which sets up the appropriate decoder for the detected architecture and processes each code section. For detailed information on the specific instruction decoders, see [Instruction Decoders](#3).

Sources: [processor/src/lib.rs:287-399]()

## Integration with Other Systems

The Binary Analysis Core integrates with other components of BiTE:

```mermaid
graph TD
    BinaryAnalysisCore["Binary Analysis Core"] --> UISystem["UI System"]
    BinaryAnalysisCore --> CommandSystem["Command System"]
    
    BinaryAnalysisCore --> Tokenization["Tokenization"]
    Tokenization --> UISystem
    
    BinaryAnalysisCore --> BlockGeneration["Block Generation"]
    BlockGeneration --> InfiniteScroll["Infinite Scroll"]
    
    CommandSystem --> ProcessorQueries["Processor Queries"]
    ProcessorQueries --> BinaryAnalysisCore
```

1. **UI System**: The blocks and tokens generated by the Binary Analysis Core are displayed in the UI
2. **Command System**: Commands can query the Binary Analysis Core for information about the binary
3. **Tokenization**: Instructions and other elements are tokenized for display
4. **Infinite Scroll**: The block system enables efficient scrolling through large binaries

Sources: [processor/src/lib.rs](), [processor/src/blocks.rs]()

## Summary

The Binary Analysis Core provides the foundation for BiTE's binary analysis capabilities. It handles the parsing of binary files, extraction of debug information, decoding of instructions, and generation of displayable blocks. Through its unified interface, it enables higher-level components to access and visualize binary content, regardless of the specific binary format or target architecture.

The system is designed to be extensible, supporting multiple binary formats (ELF, PE, Mach-O) and architectures (x86, x86_64, ARM, AArch64, RISC-V, MIPS). Its modular design allows for the addition of new formats and architectures as needed.

For more detailed information on specific aspects of the Binary Analysis Core, see:
- [Processor System](#2.1)
- [Debug Information Processing](#2.2)
- [Binary Format Parsing](#2.3)

---

