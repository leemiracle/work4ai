<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [README.md](README.md)
- [assets/img/logo-dark.svg](assets/img/logo-dark.svg)
- [assets/img/logo-light.svg](assets/img/logo-light.svg)
- [assets/porting-guide-v4-v5.md](assets/porting-guide-v4-v5.md)
- [examples/ZydisPerfTest.c](examples/ZydisPerfTest.c)
- [include/Zydis/Decoder.h](include/Zydis/Decoder.h)
- [include/Zydis/DecoderTypes.h](include/Zydis/DecoderTypes.h)
- [include/Zydis/Encoder.h](include/Zydis/Encoder.h)
- [include/Zydis/Formatter.h](include/Zydis/Formatter.h)
- [include/Zydis/Internal/EncoderData.h](include/Zydis/Internal/EncoderData.h)
- [include/Zydis/Internal/SharedData.h](include/Zydis/Internal/SharedData.h)
- [include/Zydis/SharedTypes.h](include/Zydis/SharedTypes.h)
- [include/Zydis/Status.h](include/Zydis/Status.h)
- [src/Decoder.c](src/Decoder.c)
- [src/Encoder.c](src/Encoder.c)
- [src/Formatter.c](src/Formatter.c)
- [src/Generated/EncoderTables.inc](src/Generated/EncoderTables.inc)
- [src/Generated/GetRelInfo.inc](src/Generated/GetRelInfo.inc)
- [tools/ZydisDisasm.c](tools/ZydisDisasm.c)
- [tools/ZydisInfo.c](tools/ZydisInfo.c)
- [tools/ZydisTestEncoderAbsolute.c](tools/ZydisTestEncoderAbsolute.c)

</details>



This document provides a comprehensive overview of the Zydis architecture, explaining the main components and their interactions. It covers the fundamental design principles, core modules, data flow, and key data structures that form the foundation of this high-performance disassembler and code generation library.

For information about specific components, see the dedicated pages for the [Decoder](#2.1), [Encoder](#2.2), [Formatter](#2.3), and [Instruction Definitions](#2.4).

## Design Principles

Zydis is built around several fundamental design principles:

1. **Performance-focused architecture** - Optimized for speed through table-driven design and minimal computations
2. **Zero heap allocations** - No dynamic memory allocation during core operations
3. **Thread-safety by design** - All operations are stateless or use explicit context objects
4. **Minimal dependencies** - Only relies on Zycore, a lightweight utility library
5. **Modularity** - Components (decoder, encoder, formatter) can be used independently
6. **Configurability** - Extensive options for customizing behavior

## Core Components

Zydis consists of three primary components that form its architecture:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder\nTranslates machine code to instruction structures"]
        Encoder["Encoder\nConverts instruction structures to machine code"]
        Formatter["Formatter\nGenerates human-readable assembly text"]
    end
    
    subgraph "Data Structures"
        DecodedInstr["ZydisDecodedInstruction\nStructured instruction representation"]
        DecodedOps["ZydisDecodedOperand[]\nOperand information"]
        EncoderReq["ZydisEncoderRequest\nEncoding specification"]
    end
    
    MachineCode["Machine Code"] --> Decoder
    Decoder --> DecodedInstr
    Decoder --> DecodedOps
    
    DecodedInstr --> Formatter
    DecodedOps --> Formatter
    Formatter --> AssemblyText["Human-Readable Assembly"]
    
    DecodedInstr --> Conversion["ZydisEncoderDecodedInstructionToEncoderRequest"]
    DecodedOps --> Conversion
    Conversion --> EncoderReq
    EncoderReq --> Encoder
    Encoder --> MachineCode
```

Sources: [src/Decoder.c](src/Decoder.c), [src/Encoder.c](src/Encoder.c), [src/Formatter.c](src/Formatter.c)

### Decoder

The Decoder translates machine code bytes into structured instruction data. It processes instruction prefixes, opcodes, ModRM bytes, and other components to build a complete representation of the instruction.

Key features:
- Multiple machine modes (16/32/64-bit)
- Configurable decoder modes
- Full semantic analysis of operands
- Support for all x86/x86-64 instruction encodings (legacy, VEX, EVEX, etc.)

### Encoder

The Encoder performs the reverse operation of the Decoder, converting a structured instruction representation back to machine code. It determines the optimal encoding for an instruction based on operands and constraints.

Key features:
- Support for encoding relative and absolute addresses
- Automatic selection of optimal instruction encoding
- Validation of encoding constraints
- API for converting decoded instructions to encoder requests

### Formatter

The Formatter generates human-readable assembly text from the structured instruction representation. It supports multiple output styles and customization options.

Key features:
- Multiple syntax styles (Intel, AT&T, MASM)
- Customizable number formatting
- Token-based output for syntax highlighting
- Hooks for custom formatting behavior

## Data Flow

The following diagram illustrates how data flows through the Zydis library during disassembly and assembly operations:

```mermaid
flowchart LR
    subgraph "Input Processing"
        MachineCode["Machine Code Bytes"] --> Decoder["ZydisDecoder"]
        Decoder --> DecodedInstruction["ZydisDecodedInstruction"]
        Decoder --> DecodedOperands["ZydisDecodedOperand[]"]
    end
    
    subgraph "Disassembly Flow"
        DecodedInstruction --> Formatter["ZydisFormatter"]
        DecodedOperands --> Formatter
        Formatter --> FormattedOutput["Assembly Text/Tokens"]
    end
    
    subgraph "Assembly Flow"
        DecodedInstruction --> Conversion["ZydisEncoderDecodedInstructionToEncoderRequest"]
        DecodedOperands --> Conversion
        Conversion --> EncoderRequest["ZydisEncoderRequest"]
        ManualRequest["Manual EncoderRequest"] --> EncoderAPI["ZydisEncoder API"]
        EncoderRequest --> EncoderAPI
        EncoderAPI --> EncodedBytes["Machine Code"]
    end
```

Sources: [src/Decoder.c:246-361](src/Decoder.c:246-361), [src/Encoder.c:257-481](src/Encoder.c:257-481), [src/Formatter.c:455-489](src/Formatter.c:455-489)

## Key Data Structures

The core data structures that form the API surface of Zydis include:

### Instruction and Operand Structures

```mermaid
classDiagram
    class ZydisDecodedInstruction {
        +ZyanU8 length
        +ZydisMachineMode machine_mode
        +ZydisStackWidth stack_width
        +ZydisInstructionEncoding encoding
        +ZydisMnemonic mnemonic
        +ZydisInstructionCategory category
        +ZydisInstructionAttributes attributes
        +ZyanU8 operand_count
        +ZyanU8 operand_count_visible
        +ZydisAccessedFlags cpu_flags
        +ZydisAccessedFlags fpu_flags
        +ZydisBranchType branch_type
        +ZydisInstructionRaw raw
    }
    
    class ZydisDecodedOperand {
        +ZyanU8 id
        +ZydisOperandVisibility visibility
        +ZydisOperandActions actions
        +ZydisOperandEncoding encoding
        +ZyanU16 size
        +ZydisElementType element_type
        +ZydisElementSize element_size
        +ZyanU16 element_count
        +ZydisOperandAttributes attributes
        +ZydisOperandType type
        +OperandDetail(reg/mem/ptr/imm)
    }
    
    class ZydisDecoder {
        +ZydisMachineMode machine_mode
        +ZydisStackWidth stack_width
        +ZyanU32 decoder_mode
    }
    
    class ZydisFormatter {
        +ZydisFormatterStyle style
        +Formatting properties
        +Number formatting options
        +Hook functions
    }
    
    class ZydisEncoderRequest {
        +ZydisMachineMode machine_mode
        +ZydisMnemonic mnemonic
        +ZyanU8 operand_count
        +ZydisEncoderOperand operands[ZYDIS_ENCODER_MAX_OPERANDS]
        +ZydisInstructionAttributes prefixes
        +ZydisOperandSizeHint operand_size_hint
        +ZydisAddressSizeHint address_size_hint
        +ZydisBranchWidth branch_width
    }
    
    ZydisDecodedInstruction "1" --> "*" ZydisDecodedOperand : has operands
    ZydisDecoder --> ZydisDecodedInstruction : produces
    ZydisFormatter --> "formats" ZydisDecodedInstruction
    ZydisDecodedInstruction --> ZydisEncoderRequest : can be converted to
```

Sources: [include/Zydis/DecoderTypes.h:213-267](include/Zydis/DecoderTypes.h:213-267), [include/Zydis/Decoder.h:177-191](include/Zydis/Decoder.h:177-191), [include/Zydis/Formatter.h](include/Zydis/Formatter.h), [include/Zydis/Encoder.h](include/Zydis/Encoder.h)

## Processing Pipeline

The following diagram illustrates the detailed processing pipeline within each major component:

```mermaid
flowchart TB
    subgraph "Decoder Pipeline"
        Input["Input Bytes"] --> PrefixDecoding["Prefix Decoding"]
        PrefixDecoding --> OpcodeDecoding["Opcode Decoding"]
        OpcodeDecoding --> ModRMDecoding["ModRM Decoding"]
        ModRMDecoding --> SIBDecoding["SIB Decoding"]
        SIBDecoding --> DisplacementDecoding["Displacement Decoding"]
        DisplacementDecoding --> ImmediateDecoding["Immediate Decoding"]
        ImmediateDecoding --> SemanticDecoding["Semantic Analysis"]
    end
    
    subgraph "Formatter Pipeline"
        DecodedData["Decoded Instruction/Operands"] --> PreInstruction["Pre-Instruction Hook"]
        PreInstruction --> FormatMnemonic["Format Mnemonic"]
        FormatMnemonic --> FormatPrefixes["Format Prefixes"]
        FormatPrefixes --> ProcessOperands["Process Operands"]
        ProcessOperands --> FormatDecorators["Format Decorators"]
        FormatDecorators --> PostInstruction["Post-Instruction Hook"]
    end
    
    subgraph "Encoder Pipeline"
        EncoderRequest["Encoder Request"] --> RequestValidation["Request Validation"]
        RequestValidation --> InstructionMatching["Instruction Definition Matching"]
        InstructionMatching --> PrefixEmission["Prefix Generation"]
        PrefixEmission --> OpcodeEmission["Opcode Generation"]
        OpcodeEmission --> ModRMEmission["ModRM Generation"]
        ModRMEmission --> SIBEmission["SIB Generation"]
        SIBEmission --> DisplacementEmission["Displacement Generation"]
        DisplacementEmission --> ImmediateEmission["Immediate Generation"]
    end
```

Sources: [src/Decoder.c:366-862](src/Decoder.c:366-862), [src/Formatter.c](src/Formatter.c), [src/Encoder.c](src/Encoder.c)

## Table-Driven Design

One of the key architectural features of Zydis is its extensive use of pre-generated lookup tables rather than complex runtime logic. This approach significantly improves performance while maintaining correctness.

```mermaid
flowchart LR
    subgraph "Generated Tables"
        InstructionDefs["Instruction Definitions\n(OpCode → Instruction mappings)"]
        DecoderTables["Decoder Tables\n(Lookup trees for fast decoding)"]
        EncoderTables["Encoder Tables\n(Instruction → Encoding mappings)"]
        OperandDefs["Operand Definitions\n(Operand encoding specifications)"]
    end
    
    subgraph "Core Engines"
        Decoder["Decoder Engine"] --> DecoderTables
        Decoder --> InstructionDefs
        Decoder --> OperandDefs
        
        Encoder["Encoder Engine"] --> EncoderTables
        Encoder --> InstructionDefs
        Encoder --> OperandDefs
    end
    
    CodeGenTools["Code Generation Tools"] -->|"Generate"| InstructionDefs
    CodeGenTools -->|"Generate"| DecoderTables
    CodeGenTools -->|"Generate"| EncoderTables
    CodeGenTools -->|"Generate"| OperandDefs
```

Sources: [src/Generated/EncoderTables.inc](src/Generated/EncoderTables.inc), [src/Generated/GetRelInfo.inc](src/Generated/GetRelInfo.inc), [include/Zydis/Internal/SharedData.h](include/Zydis/Internal/SharedData.h)

## Library Integration

Zydis can be integrated into other projects in several ways:

```mermaid
flowchart TB
    subgraph "Integration Methods"
        CMake["CMake Build System"]
        MSVC["Visual Studio Projects"]
        Amalgamated["Amalgamated Distribution\n(Single Header/Source)"]
        PackageManagers["Package Managers\n(vcpkg, apt, brew, etc.)"]
    end
    
    subgraph "Bindings"
        PyBindings["Python Bindings"]
        RustBindings["Rust Bindings"]
        ZasmCPP["zasm C++ Frontend"]
    end
    
    Application["Host Application"] --> CMake
    Application --> MSVC
    Application --> Amalgamated
    Application --> PackageManagers
    Application --> PyBindings
    Application --> RustBindings
    Application --> ZasmCPP
```

Sources: [README.md:71-135](README.md:71-135)

## Tools and Examples

Zydis includes several tools and examples that demonstrate its architecture and capabilities:

1. **ZydisInfo** - Detailed inspection of instruction properties ([tools/ZydisInfo.c](tools/ZydisInfo.c))
2. **ZydisDisasm** - Command-line disassembler ([tools/ZydisDisasm.c](tools/ZydisDisasm.c))
3. **Performance benchmark tools** - Measure decoding speed ([examples/ZydisPerfTest.c](examples/ZydisPerfTest.c))
4. **Encoder examples** - Demonstrate instruction encoding ([examples/EncodeMov.c](examples/EncodeMov.c))

These tools showcase the architecture's flexibility and provide practical examples of working with the Zydis API.

Sources: [tools/ZydisInfo.c](tools/ZydisInfo.c), [tools/ZydisDisasm.c](tools/ZydisDisasm.c)

## Performance Considerations

The architecture is specifically designed for high performance:

1. **Zero-allocation design** - No heap allocations during core operations
2. **Table-driven approach** - Pre-generated lookup tables minimize runtime computation
3. **Optimized data structures** - Compact representation of instructions and operands
4. **Minimal branching** - Predictable execution flow
5. **Configurable feature set** - Only include needed components (e.g., minimal mode for decoder)

The performance-oriented architecture makes Zydis suitable for applications with demanding requirements such as dynamic binary instrumentation, just-in-time compilation, and real-time analysis.

Sources: [examples/ZydisPerfTest.c](examples/ZydisPerfTest.c), [src/Decoder.c:52-138](src/Decoder.c:52-138)

## Conclusion

Zydis's architecture balances performance, accuracy, and ease of use through a clean separation of concerns between its core components. The decoder, encoder, and formatter can be used independently or together, providing flexibility for various use cases while maintaining high performance.

---

