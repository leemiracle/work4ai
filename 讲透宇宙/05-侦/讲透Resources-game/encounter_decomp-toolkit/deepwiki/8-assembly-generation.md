<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/decomp-toolkit · page 8 Assembly Generation · fetched 2026-11-16 -->

# Assembly Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/util/asm.rs](src/util/asm.rs)
- [src/util/comment.rs](src/util/comment.rs)

</details>



The Assembly Generation system in decomp-toolkit converts binary object data into readable, annotated assembly code. This process is a critical component of the decompilation pipeline, allowing researchers to study the disassembled code and facilitate the matching process in decompilation projects.

This document focuses specifically on the conversion of processed object files to assembly language, not the binary analysis that precedes it (covered in [Binary Analysis](#6)) or object splitting (covered in [DOL Splitting](#3.1)).

## Assembly Generation Overview

```mermaid
flowchart TD
    ObjInfo["ObjInfo"] --> WriteAsm["write_asm()"]
    WriteAsm --> HeaderGen["Generate Headers"]
    WriteAsm --> SymbolSetup["Setup Symbol Entries"]
    WriteAsm --> LabelGen["Generate Jump Labels"]
    
    HeaderGen --> MakeMacros["Include macros.inc"]
    HeaderGen --> SetFileName["Set Source File Name"]
    
    SymbolSetup --> ProcessSymbols["Process Symbol Information"]
    SymbolSetup --> BuildEntries["Build Symbol Start/End Entries"]
    SymbolSetup --> ProcessCommon["Process Common Symbols"]
    
    LabelGen --> ScanBranches["Scan Branch Instructions"]
    LabelGen --> CreateLabels["Create Local Labels"]
    LabelGen --> ProcessJumpTables["Process Jump Tables"]
    
    WriteAsm --> WriteSections["Write Sections"]
    
    WriteSections --> WriteCode["write_code_chunk()"]
    WriteSections --> WriteData["write_data_chunk()"]
    WriteSections --> WriteBSS["write_bss()"]
    
    WriteCode --> WriteIns["write_ins()"]
    WriteIns --> ProcessReloc["Process Relocations"]
    
    WriteData --> WriteStrings["Write Strings"]
    WriteData --> WriteTables["Write Data Tables"]
    WriteData --> WriteNumbers["Write Numeric Values"]
```

Sources: [src/util/asm.rs:32-236]()

## Main Entry Point and Process Flow

The assembly generation process starts with the `write_asm` function, which takes an `ObjInfo` structure (the toolkit's internal representation of object files) and produces assembly code.

The main steps in this process are:

1. Write assembly file header (including macro inclusion)
2. Process and organize symbols
3. Generate local labels for branch targets
4. Iterate through sections and write them in the appropriate format
5. Handle different section types (code, data, BSS) with specialized writers

### Flow Control

The assembly writer traverses the object file section by section, addressing each section's content appropriately based on its type. For each section, it:

1. Writes a section header with directives
2. Determines how to process the content based on section type
3. Writes symbols at their appropriate locations
4. Handles relocations as needed

Sources: [src/util/asm.rs:32-236]()

## Assembly Representation Components

### Symbol Entry Management

Before writing any assembly code, the system organizes symbols into a structured format for easier processing:

```mermaid
flowchart TD
    Symbols["Object Symbols"] --> Entries["Section Entries Map"]
    Entries --> StartEntries["Symbol Start Entries"]
    Entries --> EndEntries["Symbol End Entries"]
    Entries --> LabelEntries["Label Entries"]
    
    Relocations["Section Relocations"] --> RelocMap["Relocation Map"]
    
    Code["Code Sections"] --> BranchScan["Branch Scan"]
    BranchScan --> LocalLabels["Local Labels"]
    LocalLabels --> BranchTargets["Branch Targets"]
    
    JumpTables["Jump Tables"] --> TableLabels["Table Labels"]
    
    StartEntries & EndEntries & LabelEntries & BranchTargets & TableLabels --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/asm.rs:46-163]()

The system uses three types of symbol entries:
- **Start entries**: Mark the beginning of a symbol
- **End entries**: Mark the end of a symbol (for symbols with known size)
- **Label entries**: Mark branch targets and other reference points

### Section Header Generation

Each section in the assembly output begins with an appropriate section directive based on its type and attributes:

| Section Type | Assembly Directive Example | Attributes |
|--------------|----------------------------|------------|
| .text        | `.section .text, "ax"`     | Executable code |
| .data        | `.section .data, "wa"`     | Writable data |
| .rodata      | `.section .rodata, "a"`    | Read-only data |
| .bss         | `.section .bss, "wa", @nobits` | Uninitialized data |

The system also handles alignment requirements and adds virtual address information as comments.

Sources: [src/util/asm.rs:938-1002]()

### Code Generation

For code sections, the assembly generator:

1. Processes each instruction in the section
2. Converts raw instruction bytes to readable PowerPC assembly
3. Handles relocations within instructions
4. Generates comments showing address information
5. Uses simplified mnemonics for better readability

The output preserves the original binary instruction in a comment, followed by its disassembled representation:

```
/* 80003100 00000100  38 60 00 00 */	li r3, 0
```

Sources: [src/util/asm.rs:238-342]()

### Data Section Handling

Data sections require special handling based on the data type:

| Data Type | Handling Method |
|-----------|----------------|
| Strings | Escaped as `.string` or `.ascii` |
| Shift-JIS strings | Displayed as comments + byte array |
| UTF-16 strings | Escaped as `.string16` |
| Integers/Floats | Displayed in appropriate size (`.4byte`, `.float`, etc.) |
| Arrays | Written in chunks with appropriate directives |

Sources: [src/util/asm.rs:647-842]()

### Relocation Processing

Relocations (references to symbols) are carefully handled to ensure proper assembly and linking:

```mermaid
flowchart TD
    Relocation["Relocation"] --> RelType{Relocation Type}
    
    RelType -->|"PpcRel24/PpcRel14"| BranchRel["Branch Relocation"]
    BranchRel --> WriteBranch["Write Branch Instruction"]
    
    RelType -->|"Absolute"| AbsRel["Absolute Relocation"]
    AbsRel --> WriteAbs["Write .4byte Symbol"]
    
    RelType -->|"PpcAddr16Hi"| HiRel["High Relocation"]
    HiRel --> WriteHi["Write Symbol@h"]
    
    RelType -->|"PpcAddr16Ha"| HaRel["Adjusted High Relocation"]
    HaRel --> WriteHa["Write Symbol@ha"]
    
    RelType -->|"PpcAddr16Lo"| LoRel["Low Relocation"]
    LoRel --> WriteLo["Write Symbol@l"]
    
    RelType -->|"PpcEmbSda21"| SdaRel["Small Data Area Relocation"]
    SdaRel --> WriteSda["Write Symbol@sda21"]
```

Sources: [src/util/asm.rs:344-365](), [src/util/asm.rs:843-886]()

### Symbol Formatting and Output

Symbols are written with appropriate directives based on their type and visibility:

| Symbol Type | Directive Example |
|-------------|------------------|
| Function    | `.fn symbol_name, global` |
| Object      | `.obj symbol_name, global` |
| Local Label | `.L_80003100:` |
| End Symbol  | `.endfn symbol_name` |

Sources: [src/util/asm.rs:367-456]()

## Special Features

### Exception Table Handling

For sections containing exception information (extab), the assembly generator:

1. Decodes the exception table entry
2. Adds a detailed comment showing the exception information
3. Includes function names referenced in the exception table

This makes the otherwise opaque exception handling data more understandable.

Sources: [src/util/asm.rs:440-468]()

### String Encoding Support

The system supports multiple string encodings:

1. **ASCII/UTF-8 Strings**: Handled with `.string` or `.ascii` directives
2. **Shift-JIS Strings**: Shown as comments with the decoded text, plus raw byte array
3. **UTF-16 Strings**: Handled with `.string16` directive
4. **String Tables**: Collections of strings processed individually

Sources: [src/util/asm.rs:646-782]()

### MetroWerks Comment Section

The toolkit also handles MetroWerks comment sections, which contain compiler-specific information:

```mermaid
flowchart TD
    CommentSection["MW Comment Section"] --> Version["Compiler Version"]
    CommentSection --> Settings["Compiler Settings"]
    
    Settings --> FloatMode["Float Mode (Soft/Hard)"]
    Settings --> Processor["Target Processor"]
    Settings --> PoolData["Data Pooling"]
    Settings --> Flags["Compatibility Flags"]
    
    CommentSection --> SymbolComments["Symbol Comments"]
    SymbolComments --> Alignment["Symbol Alignment"]
    SymbolComments --> Visibility["Symbol Visibility"]
    
    CommentSection --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/comment.rs:15-289]()

## Complete Assembly Generation Pipeline

The following diagram illustrates the complete assembly generation process:

```mermaid
flowchart TD
    ObjInfo["ObjInfo Structure"] --> Preprocess["Preprocess Object Data"]
    Preprocess --> AnalyzeSymbols["Analyze Symbols"]
    Preprocess --> AnalyzeRelocations["Analyze Relocations"]
    Preprocess --> GenerateLabels["Generate Local Labels"]
    
    AnalyzeSymbols & AnalyzeRelocations & GenerateLabels --> Process["Process Sections"]
    
    Process --> ProcessText["Process .text Sections"]
    Process --> ProcessData["Process .data/.rodata Sections"]
    Process --> ProcessBSS["Process .bss Sections"]
    
    ProcessText --> DisassembleCode["Disassemble Code"]
    DisassembleCode --> WriteCode["Write Assembly Code"]
    
    ProcessData --> AnalyzeDataType["Analyze Data Type"]
    AnalyzeDataType --> |"String"| WriteString["Write String Directive"]
    AnalyzeDataType --> |"Numeric"| WriteNumeric["Write Numeric Directive"]
    AnalyzeDataType --> |"Other"| WriteBytes["Write Byte Directive"]
    
    ProcessBSS --> WriteBSS["Write .skip Directive"]
    
    WriteCode & WriteString & WriteNumeric & WriteBytes & WriteBSS --> AssemblyOutput["Assembly Output"]
```

Sources: [src/util/asm.rs:32-236](), [src/util/asm.rs:469-580](), [src/util/asm.rs:734-842](), [src/util/asm.rs:887-929]()

## Generated Assembly Format

The assembly code generated by decomp-toolkit follows GNU assembler syntax with GameCube/Wii-specific extensions. The output includes:

1. Macro inclusion for platform-specific operations
2. Proper section directives with attributes
3. Symbol visibility information
4. Detailed address comments
5. Demangled C++ names as comments
6. Decoded exception table information
7. Annotations for binary data types

This produces assembly code that can be:
- Read and analyzed by developers
- Reassembled to match the original binary
- Used in the decompilation process to verify matching

Sources: [src/util/asm.rs:32-45](), [src/util/asm.rs:367-429]()

---

