<!-- source: DeepWiki mcp.deepwiki.com · repo encounter/objdiff · page 3 Architecture Support · fetched 2026-11-16 -->

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objdiff-core/Cargo.toml](objdiff-core/Cargo.toml)
- [objdiff-core/src/arch/arm.rs](objdiff-core/src/arch/arm.rs)
- [objdiff-core/src/arch/mod.rs](objdiff-core/src/arch/mod.rs)

</details>



This page documents the architecture support system in objdiff-core, which enables the tool to handle multiple CPU architectures when diffing object files. This component is responsible for architecture-specific operations such as instruction decoding, disassembly, relocation handling, and symbol demangling. For information about how specific architectures are implemented, see the corresponding pages for [MIPS Architecture](#3.1), [x86 Architecture](#3.2), and other supported architectures.

## Overview

The architecture support system is designed with a trait-based interface that abstracts the common operations needed across all CPU architectures. Each supported architecture implements this interface, integrating with specialized disassemblers and providing architecture-specific functionality.

```mermaid
classDiagram
    class Arch {
        <<trait>>
        +scan_instructions_internal()
        +display_instruction()
        +implcit_addend()
        +demangle()
        +reloc_name()
        +data_reloc_size()
        +symbol_address()
        +extra_symbol_flags()
        +post_init()
        +guess_data_type()
    }
    
    class ArchMips {
        -endianness
        -abi
    }
    
    class ArchX86 {
        -arch: X86/X86_64
        -endianness
    }
    
    class ArchArm {
        -disasm_modes
        -detected_version
        -endianness
    }
    
    class ArchPpc {
        -endianness
        -exception_info
    }
    
    class ArchSuperH {
        -endianness
    }
    
    class ArchArm64 {
        -endianness
    }
    
    Arch <|-- ArchMips
    Arch <|-- ArchX86 
    Arch <|-- ArchArm
    Arch <|-- ArchPpc
    Arch <|-- ArchSuperH
    Arch <|-- ArchArm64
```

Sources: [objdiff-core/src/arch/mod.rs:296-386]()

## Architecture Interface

The `Arch` trait defines the common interface that all architecture implementations must provide:

| Method | Description |
|--------|-------------|
| `scan_instructions_internal` | Parses binary code into instruction references |
| `display_instruction` | Formats an instruction for display |
| `implcit_addend` | Extracts implicit addends from relocations |
| `demangle` | Decodes mangled symbol names |
| `reloc_name` | Returns human-readable relocation type names |
| `data_reloc_size` | Returns the size of a data relocation |
| `symbol_address` | Adjusts symbol addresses as needed |
| `extra_symbol_flags` | Provides architecture-specific symbol flags |
| `post_init` | Performs initialization after sections are loaded |
| `guess_data_type` | Attempts to determine data types for data references |

Sources: [objdiff-core/src/arch/mod.rs:297-385]()

## Architecture Selection

When loading an object file, objdiff detects the architecture from the file's metadata and instantiates the appropriate implementation:

```mermaid
flowchart TD
    Start["Load Object File"] --> DetectArch["Detect Architecture\nnew_arch()"]
    DetectArch --> Decision{Architecture?}
    Decision -->|"MIPS"| InitMips["Initialize ArchMips"]
    Decision -->|"ARM"| InitArm["Initialize ArchArm"]
    Decision -->|"x86/x86_64"| InitX86["Initialize ArchX86"]
    Decision -->|"PowerPC"| InitPPC["Initialize ArchPpc"]
    Decision -->|"SuperH"| InitSH["Initialize ArchSuperH"]
    Decision -->|"ARM64"| InitARM64["Initialize ArchArm64"]
    Decision -->|"Unsupported"| Error["Error: Unsupported architecture"]
    
    InitMips --> Complete["Return Arch implementation"]
    InitArm --> Complete
    InitX86 --> Complete
    InitPPC --> Complete
    InitSH --> Complete
    InitARM64 --> Complete
```

Sources: [objdiff-core/src/arch/mod.rs:388-407]()

## Disassembler Integration

Each architecture implementation integrates with specialized third-party disassemblers to handle the complexities of instruction decoding:

```mermaid
graph TD
    subgraph "Architecture Implementations"
        ArchMips["ArchMips"]
        ArchX86["ArchX86"]
        ArchArm["ArchArm"]
        ArchPpc["ArchPpc"]
        ArchSuperH["ArchSuperH"]
        ArchArm64["ArchArm64"]
    end
    
    subgraph "External Disassemblers"
        Rabbitizer["rabbitizer\n(MIPS)"]
        IcedX86["iced-x86\n(x86/x86_64)"]
        Unarm["unarm\n(ARM)"]
        PPC750cl["ppc750cl\n(PowerPC)"]
        YaxpeaxArm["yaxpeax-arm\n(ARM64)"]
        InternalSH["Internal Implementation\n(SuperH)"]
    end
    
    ArchMips --> Rabbitizer
    ArchX86 --> IcedX86
    ArchArm --> Unarm
    ArchPpc --> PPC750cl
    ArchArm64 --> YaxpeaxArm
    ArchSuperH --> InternalSH
```

Sources: [objdiff-core/Cargo.toml:84-117]()

## Supported Architectures

The architecture support is implemented as optional features in the codebase, allowing users to include only the architectures they need:

| Architecture | Feature Flag | Disassembler | Demangler |
|--------------|--------------|--------------|-----------|
| MIPS | `mips` | rabbitizer | cpp_demangle, cwdemangle |
| PowerPC | `ppc` | ppc750cl | cwdemangle |
| x86/x86_64 | `x86` | iced-x86 | cpp_demangle, msvc-demangler |
| ARM | `arm` | unarm | cpp_demangle |
| ARM64 | `arm64` | yaxpeax-arm | cpp_demangle |
| SuperH | `superh` | (internal) | - |

Sources: [objdiff-core/Cargo.toml:84-117](), [objdiff-core/src/arch/mod.rs:20-31]()

## Instruction Processing Workflow

The architecture system uses a two-phase approach to process instructions - first a lightweight scan to identify basic instruction properties, then a more detailed parsing only when needed:

```mermaid
sequenceDiagram
    participant User as "Diff Process"
    participant Core as "objdiff-core"
    participant Arch as "Architecture Implementation"
    participant Disasm as "Disassembler"
    
    User->>Core: scan_instructions()
    Core->>Arch: scan_instructions_internal()
    Arch->>Disasm: Decode instructions
    Disasm-->>Arch: Instruction opcodes, sizes, branch targets
    Arch-->>Core: InstructionRef objects
    Core-->>User: Instruction references
    
    Note over User,Disasm: Later, when detailed comparison is needed:
    
    User->>Core: process_instruction()
    Core->>Arch: display_instruction()
    Arch->>Disasm: Parse instruction details
    Disasm-->>Arch: Detailed instruction information
    Arch-->>Core: Formatted instruction parts
    Core-->>User: ParsedInstruction with mnemonic and args
```

Sources: [objdiff-core/src/arch/mod.rs:185-255](), [objdiff-core/src/arch/mod.rs:258-295]()

## Example: ARM Architecture Implementation

To illustrate how architecture support works in practice, here's a closer look at the ARM implementation:

```mermaid
classDiagram
    class ArchArm {
        -disasm_modes: BTreeMap<usize, Vec<DisasmMode>>
        -detected_version: Option<unarm::ArmVersion>
        -endianness: object::Endianness
        +new(file: &object::File) -> Result<Self>
        +elf_detect_arm_version() -> Result<Option<unarm::ArmVersion>>
        +get_mapping_symbols() -> BTreeMap<usize, Vec<DisasmMode>>
        +parse_flags() -> unarm::ParseFlags
        +display_options() -> unarm::DisplayOptions
        +parse_ins_ref() -> (unarm::Ins, unarm::ParsedIns)
    }
    
    class DisasmMode {
        +address: u32
        +mapping: unarm::ParseMode
        +from_object_symbol()
        +from_symbol()
    }
    
    ArchArm --> DisasmMode : uses
    
    class ParseMode {
        <<enumeration>>
        Arm
        Thumb
        Data
    }
    
    DisasmMode --> ParseMode : contains
```

The ARM implementation handles:

1. Detecting ARM version from ELF attributes
2. Processing mapping symbols (`$a` for ARM code, `$t` for Thumb code, `$d` for data)
3. Configuring the disassembler based on user preferences
4. Parsing both ARM and Thumb instructions
5. Handling special cases like combined Thumb BL instructions

Sources: [objdiff-core/src/arch/arm.rs:22-182](), [objdiff-core/src/arch/arm.rs:185-457]()

## Data Type Support

The architecture system includes a `DataType` enum that helps interpret and display data referenced by instructions:

```mermaid
classDiagram
    class DataType {
        <<enumeration>>
        Int8
        Int16
        Int32
        Int64
        Float
        Double
        Bytes
        String
        +display_labels()
        +display_literals()
        +required_len()
    }
    
    class Arch {
        <<trait>>
        +guess_data_type()
    }
    
    Arch --> DataType : uses
```

This system allows objdiff to provide more meaningful displays of data values, showing them in appropriate formats based on how they're accessed by code.

Sources: [objdiff-core/src/arch/mod.rs:34-183]()

## Usage in the Diffing Process

The architecture support system is central to the diffing process, powering the following capabilities:

1. Disassembling and displaying executable code in architecture-specific syntax
2. Detecting branch destinations for better visualization of control flow
3. Understanding architecture-specific relocation types
4. Providing proper symbol demangling for ABI-specific name mangling schemes
5. Determining data types for data references based on instruction usage patterns

These capabilities enable objdiff to provide meaningful comparisons of object files across a wide range of architectures, making it a versatile tool for cross-platform decompilation projects.

Sources: [objdiff-core/src/arch/mod.rs:185-254]()

---

