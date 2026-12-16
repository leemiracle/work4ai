# Page: Introduction to Zydis

# Introduction to Zydis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/amalgamate.py](assets/amalgamate.py)
- [assets/img/logo-dark.svg](assets/img/logo-dark.svg)
- [assets/img/logo-light.svg](assets/img/logo-light.svg)
- [files.dox](files.dox)
- [include/Zydis/Zydis.h](include/Zydis/Zydis.h)
- [src/Zydis.c](src/Zydis.c)

</details>



Zydis is a fast and lightweight x86/x86-64 disassembler and code generation library designed for high performance, minimal overhead, and cross-platform compatibility. This document provides an overview of Zydis, its core features, architecture, and basic usage patterns. For detailed information about specific components, refer to their respective wiki pages.

## What is Zydis?

Zydis is a C library that provides functionality to:

1. **Decode** machine code instructions (x86/x86-64) into structured data representations
2. **Encode** instructions from structured definitions back into machine code
3. **Format** decoded instructions into human-readable assembly language

These capabilities enable a wide range of applications including debuggers, profilers, binary analysis tools, JIT compilers, and emulators.

Sources: [README.md:18-18](), [include/Zydis/Zydis.h:32-65]()

## Core Features

Zydis offers several distinctive features that set it apart from other disassembly libraries:

- **Complete Instruction Support**: Covers all x86 and x86-64 (AMD64) instructions and extensions
- **High Performance**: Optimized for speed with minimal overhead
- **No Dynamic Memory Allocation**: Doesn't use `malloc` or similar functions
- **Thread Safety**: Designed to be used safely in multi-threaded environments
- **Small Footprint**: Minimal file-size overhead compared to alternatives
- **Zero Dependencies**: No third-party dependencies, not even the C standard library
- **Cross-Platform**: Works on Windows, macOS, FreeBSD, Linux, and UEFI (both user and kernel mode)

Sources: [README.md:20-32]()

## System Architecture

Zydis is organized into several interconnected components, each with a specific responsibility in the instruction processing pipeline.

### Key Components

**Component Relationship Diagram**

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder\nTranslates machine code to instruction data"]
        Encoder["Encoder\nTranslates instruction data to machine code"]
        Formatter["Formatter\nConverts instruction data to text"]
        Disassembler["Disassembler\nCombines decoder and formatter"]
    end
    
    subgraph "Support Components"
        Zycore["Zycore\nUtility library"]
        Register["Register\nRegister information"]
        Utils["Utils\nAddress calculations, etc."]
    end
    
    subgraph "Data Definitions"
        InstrDefs["Instruction Definitions"]
        DecoderTables["Decoder Tables"]
        EncoderTables["Encoder Tables"]
    end
    
    Decoder --> InstrDefs
    Decoder --> DecoderTables
    Encoder --> InstrDefs
    Encoder --> EncoderTables
    
    Disassembler --> Decoder
    Disassembler --> Formatter
    
    Decoder --> Register
    Decoder --> Utils
    Encoder --> Register
    Encoder --> Utils
    Formatter --> Register
    
    Zycore -.-> Decoder
    Zycore -.-> Encoder
    Zycore -.-> Formatter
```

Sources: [CMakeLists.txt:209-262](), [include/Zydis/Zydis.h:32-65]()

### Instruction Processing Flow

**Processing Flow Diagram**

```mermaid
flowchart LR
    MachineCode["Machine Code\n(Raw bytes)"] --> Decoder["ZydisDecoderDecodeFull()"]
    Decoder --> DecodedInstr["DecodedInstruction\n(Structured data)"]
    
    DecodedInstr --> Formatter["ZydisFormatterFormatInstruction()"]
    Formatter --> Assembly["Assembly Text\n(Human-readable)"]
    
    InstrDef["Instruction Definition"] --> Encoder["ZydisEncoderEncodeInstruction()"]
    Encoder --> EncodedBytes["Encoded Bytes\n(Machine code)"]
    
    DecodedInstr --> ReEncoder["ZydisEncoderDecodedInstructionToEncoderRequest()"]
    ReEncoder --> InstrDef
```

Sources: [include/Zydis/Decoder.h](), [include/Zydis/Encoder.h](), [include/Zydis/Formatter.h]()

## Feature Configuration

Zydis employs a modular design where certain components can be enabled or disabled at compile time to optimize for size, performance, or specific use cases.

**Configurable Components Table**

| Component | CMake Option | Default | Description |
|-----------|--------------|---------|-------------|
| Decoder | `ZYDIS_FEATURE_DECODER` | ON | Enables instruction decoding functionality |
| Encoder | `ZYDIS_FEATURE_ENCODER` | ON | Enables instruction encoding functionality |
| Formatter | `ZYDIS_FEATURE_FORMATTER` | ON | Enables human-readable formatting |
| AVX-512 Support | `ZYDIS_FEATURE_AVX512` | ON | Enables support for AVX-512 instructions |
| KNC Support | `ZYDIS_FEATURE_KNC` | ON | Enables support for Knight's Corner instructions |
| Segment API | `ZYDIS_FEATURE_SEGMENT` | ON | Enables the instruction segment API |
| Minimal Mode | `ZYDIS_MINIMAL_MODE` | OFF | Enables a minimal decoder with reduced functionality |

Sources: [CMakeLists.txt:24-45](), [CMakeLists.txt:188-208]()

**Build Configuration Table**

| Option | CMake Flag | Default | Description |
|--------|------------|---------|-------------|
| Shared Library | `ZYDIS_BUILD_SHARED_LIB` | OFF | Build as shared (dynamic) library instead of static |
| Examples | `ZYDIS_BUILD_EXAMPLES` | ON* | Build example applications |
| Tools | `ZYDIS_BUILD_TOOLS` | ON* | Build utility tools like ZydisInfo |
| Documentation | `ZYDIS_BUILD_DOXYGEN` | ON* | Build API documentation |
| Tests | `ZYDIS_BUILD_TESTS` | ON* | Build test suite |

\* Default is ON when built as a standalone project, OFF when used as a subproject

Sources: [CMakeLists.txt:47-70]()

## Getting Started

### Basic Usage Example: Disassembling Code

The following example shows how to use Zydis to disassemble a code snippet:

```c
// Initialize decoder context
ZydisDecoder decoder;
ZydisDecoderInit(&decoder, ZYDIS_MACHINE_MODE_LONG_64, ZYDIS_STACK_WIDTH_64);

// Initialize formatter
ZydisFormatter formatter;
ZydisFormatterInit(&formatter, ZYDIS_FORMATTER_STYLE_INTEL);

// Example code to disassemble
uint8_t code[] = { 0x51, 0x8D, 0x45, 0xFF, 0x50, 0xFF, 0x75, 0x0C, 0xFF, 0x75, 
                    0x08, 0xFF, 0x15, 0xB1, 0xA5, 0x88, 0x07, 0x85, 0xC0, 0x0F, 
                    0x88, 0x14, 0xDB, 0x42, 0x00 };

// Iterate over the instructions in our buffer
ZyanU64 runtime_address = 0x007FFFFFFF400000;
ZyanUSize offset = 0;
ZydisDecodedInstruction instruction;
char buffer[256];

while (ZYAN_SUCCESS(ZydisDecoderDecodeBuffer(&decoder, code + offset, sizeof(code) - offset, 
                                           &instruction))) {
    // Format & print
    ZydisFormatterFormatInstruction(&formatter, &instruction, buffer, sizeof(buffer),
                                   runtime_address);
    printf("%016" PRIX64 "  %s\n", runtime_address, buffer);
    
    offset += instruction.length;
    runtime_address += instruction.length;
}
```

Sources: [README.md:38-57]()

### Additional Usage Examples

For more detailed usage examples, refer to:

- Simple Disassembly - [examples/DisassembleSimple.c]()
- Custom Formatting - [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c]()
- Instruction Encoding - [examples/EncodeMov.c](), [examples/EncodeFromScratch.c]()
- Code Rewriting - [examples/RewriteCode.c]()

See the complete examples page for more detailed information: [Example Code](#5.2)

Sources: [CMakeLists.txt:328-347]()

## Integration Options

Zydis provides multiple ways to integrate it into your projects:

**Integration Methods Diagram**

```mermaid
graph TD
    subgraph "Integration Methods"
        CMake["CMake Build\nFor most platforms"]
        VS["Visual Studio Project\nFor Windows"]
        Amalgamated["Amalgamated Distribution\nSingle header/source"]
        Package["Package Managers\nvcpkg, apt, etc."]
    end
    
    subgraph "Build Outputs"
        Static["Static Library\n.lib/.a files"]
        Shared["Shared Library\n.dll/.so files"]
        Headers["Header Files\nAPI includes"]
    end
    
    CMake --> Static
    CMake --> Shared
    CMake --> Headers
    
    VS --> Static
    VS --> Shared
    VS --> Headers
    
    Amalgamated --> SingleH["Single Header\nZydis.h"]
    Amalgamated --> SingleC["Single Source\nZydis.c"]
    
    Package --> Binary["Pre-built Binaries"]
```

Sources: [README.md:73-135](), [assets/amalgamate.py:1-176]()

### Amalgamated Distribution

For the simplest integration, Zydis provides an amalgamated distribution - a single header and source file that contains everything needed to use the library. This is generated using the `amalgamate.py` script and makes it extremely easy to add Zydis to any project.

Sources: [README.md:103-112](), [assets/amalgamate.py:1-176]()

### CMake Integration

For projects using CMake, you can integrate Zydis as a submodule:

```cmake
# Add Zydis as a subdirectory
add_subdirectory(path/to/zydis)

# Link your target against Zydis
target_link_libraries(your_target PRIVATE Zydis)
```

Sources: [README.md:136-138]()

## Tools

Zydis includes several tools that showcase its capabilities and can be useful for development and testing:

1. **ZydisInfo** - Displays detailed information about instructions
2. **ZydisDisasm** - Disassembles binary files
3. **ZydisFuzzDecoder** - Fuzzing tool for the decoder
4. **ZydisFuzzEncoder** - Fuzzing tool for the encoder
5. **ZydisFuzzReEncoding** - Tests decode->encode->decode roundtrips

For more information about these tools, see [Command-line Tools](#5.1).

Sources: [CMakeLists.txt:354-449]()

## Further Reading

Explore the following wiki pages for more detailed information about specific aspects of Zydis:

- [Architecture Overview](#2) - Detailed explanation of Zydis architecture
- [Decoder](#2.1) - In-depth coverage of the instruction decoder
- [Encoder](#2.2) - Details about the instruction encoder
- [Formatter](#2.3) - Information about formatting options and customization
- [Build System and Integration](#4) - Comprehensive guide to building and integrating Zydis

---

# Page: Architecture Overview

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

# Page: Decoder

# Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Zydis/DecoderTypes.h](include/Zydis/DecoderTypes.h)
- [include/Zydis/Generated/EnumISAExt.h](include/Zydis/Generated/EnumISAExt.h)
- [include/Zydis/Generated/EnumISASet.h](include/Zydis/Generated/EnumISASet.h)
- [include/Zydis/Generated/EnumInstructionCategory.h](include/Zydis/Generated/EnumInstructionCategory.h)
- [include/Zydis/Generated/EnumMnemonic.h](include/Zydis/Generated/EnumMnemonic.h)
- [include/Zydis/Internal/DecoderData.h](include/Zydis/Internal/DecoderData.h)
- [include/Zydis/Internal/SharedData.h](include/Zydis/Internal/SharedData.h)
- [include/Zydis/SharedTypes.h](include/Zydis/SharedTypes.h)
- [src/Decoder.c](src/Decoder.c)
- [src/DecoderData.c](src/DecoderData.c)
- [src/Generated/DecoderTables.inc](src/Generated/DecoderTables.inc)
- [src/Generated/EnumISAExt.inc](src/Generated/EnumISAExt.inc)
- [src/Generated/EnumISASet.inc](src/Generated/EnumISASet.inc)
- [src/Generated/EnumInstructionCategory.inc](src/Generated/EnumInstructionCategory.inc)
- [src/Generated/EnumMnemonic.inc](src/Generated/EnumMnemonic.inc)
- [src/Generated/InstructionDefinitions.inc](src/Generated/InstructionDefinitions.inc)
- [src/Generated/OperandDefinitions.inc](src/Generated/OperandDefinitions.inc)
- [src/SharedData.c](src/SharedData.c)

</details>



The Zydis Decoder is the core component of the Zydis disassembler library that converts x86/x86-64 machine code bytes into structured instruction representations. It provides a high-performance, table-driven approach to instruction decoding with support for all x86 instruction sets including legacy, MMX, SSE, AVX, AVX-512, and other extensions.

## Key Capabilities

The decoder offers:

- Full x86/x86-64 instruction set support
- Accurate decoding of instruction prefixes, opcodes, operands, and metadata
- Support for different machine modes (16-bit, 32-bit, 64-bit)
- Configurable decoding options
- Detailed output including operand information, instruction attributes, and CPU flags

Sources: [src/Decoder.c:1-40](), [include/Zydis/DecoderTypes.h:26-40]()

## Decoder Architecture

The Zydis decoder uses a sophisticated table-driven approach that processes instruction bytes step by step to identify the exact instruction and its operands.

```mermaid
flowchart TD
    subgraph "Decoder Components"
        DecoderAPI["ZydisDecoderDecodeFull()"]
        DecodePrefixes["Prefix Decoding"]
        DecodeTables["Decoder Tables\nLookup/Navigation"]
        DecodeOperands["Operand Decoding"]
        SemanticInfo["Semantic Information\nExtraction"]
    end
    
    subgraph "Generated Data"
        InstDefs["Instruction Definitions\n(InstructionDefinitions.inc)"]
        OpDefs["Operand Definitions\n(OperandDefinitions.inc)"]
        DecoderTrees["Decoder Tree Nodes\n(DecoderTables.inc)"]
    end
    
    subgraph "Input/Output"
        RawBytes["Raw Machine Code Bytes"]
        DecodedInst["ZydisDecodedInstruction\nStructure"]
        DecodedOps["ZydisDecodedOperand\nStructures"]
    end
    
    RawBytes --> DecoderAPI
    DecoderAPI --> DecodePrefixes
    DecodePrefixes --> DecodeTables
    DecodeTables --> DecodeOperands
    DecodeOperands --> SemanticInfo
    
    DecodeTables <--> DecoderTrees
    DecodeOperands <--> InstDefs
    DecodeOperands <--> OpDefs
    
    SemanticInfo --> DecodedInst
    SemanticInfo --> DecodedOps
```

Sources: [src/Decoder.c:40-150](), [src/Generated/DecoderTables.inc:1-20](), [src/Generated/InstructionDefinitions.inc:1-20]()

## Decoder Context and State

The decoder uses two primary internal structures to maintain state during decoding:

1. `ZydisDecoderState` - Tracks the current decoding state, including:
   - Input buffer and position
   - Prefix information
   - Reference to the decoder instance and context

2. `ZydisDecoderContext` - Contains context-specific information, including:
   - Vector instruction information (VEX/EVEX/etc.)
   - Register information
   - Element size and vector length

```mermaid
classDiagram
    class ZydisDecoderState {
        +ZydisDecoder* decoder
        +ZydisDecoderContext* context
        +ZyanU8* buffer
        +ZyanUSize buffer_len
        +prefixes [struct]
    }
    
    class ZydisDecoderContext {
        +vector_unified [struct]
        +reg_info [struct]
        +cache [struct]
        +evex [struct]
    }
    
    ZydisDecoderState --> ZydisDecoderContext : references
```

Sources: [src/Decoder.c:46-138]()

## Decoding Process

The decoder follows a systematic process to decode x86/x86-64 instructions:

1. **Input Handling**: Read bytes from the input buffer as needed
2. **Prefix Decoding**: Identify and decode instruction prefixes (LOCK, REP, segment, etc.)
3. **Opcode Decoding**: Determine the opcode and instruction type
4. **Extension Decoding**: Process VEX/XOP/EVEX prefixes for vector instructions
5. **ModRM/SIB Decoding**: Process addressing mode and register operands
6. **Displacement/Immediate**: Read displacement and immediate values
7. **Semantic Decoding**: Fill in semantic information about the instruction and operands

### Detailed Decoding Flow

```mermaid
flowchart TD
    Start["Start Decoding"] --> ReadByte["Read Next Byte\nZydisInputNext()"]
    ReadByte --> DecodePrefixes["Decode Prefixes\n(Lock, REP, Segment, etc.)"]
    DecodePrefixes --> ReadOpcode["Read Opcode Byte(s)"]
    ReadOpcode --> IsVectorExt{"Vector Extension?\n(VEX/XOP/EVEX)"}
    
    IsVectorExt -- "Yes" --> DecodeExt["Decode VEX/XOP/EVEX\n- W field\n- Registers\n- Vector length"]
    IsVectorExt -- "No" --> LegacyOpcode["Legacy Opcode Handling"]
    
    DecodeExt --> LookupInstruction["Look Up Instruction\nin Decoder Tables"]
    LegacyOpcode --> LookupInstruction
    
    LookupInstruction --> NeedsModRM{"Needs ModRM?"}
    NeedsModRM -- "Yes" --> DecodeModRM["Decode ModRM Byte\nZydisDecodeModRM()"]
    NeedsModRM -- "No" --> CheckDisp
    
    DecodeModRM --> NeedsSIB{"Needs SIB?"}
    NeedsSIB -- "Yes" --> DecodeSIB["Decode SIB Byte\nZydisDecodeSIB()"]
    NeedsSIB -- "No" --> CheckDisp
    
    DecodeSIB --> CheckDisp{"Has Displacement?"}
    CheckDisp -- "Yes" --> ReadDisp["Read Displacement\nZydisReadDisplacement()"]
    CheckDisp -- "No" --> CheckImm
    
    ReadDisp --> CheckImm{"Has Immediate?"}
    CheckImm -- "Yes" --> ReadImm["Read Immediate\nZydisReadImmediate()"]
    CheckImm -- "No" --> FillInstruction
    
    ReadImm --> FillInstruction["Fill ZydisDecodedInstruction Structure"]
    FillInstruction --> FillOperands["Fill ZydisDecodedOperand Structures"]
    FillOperands --> End["End Decoding"]
```

Sources: [src/Decoder.c:230-320](), [src/Decoder.c:366-520](), [src/Decoder.c:676-713](), [src/Decoder.c:725-862]()

## Instruction Representation

Decoded instructions are represented by the `ZydisDecodedInstruction` structure, which contains:

- Basic information (length, machine mode, instruction format)
- Instruction encoding and attributes
- Mnemonic and category classification
- Raw instruction components (prefixes, opcode, ModRM, etc.)
- CPU flags accessed
- Operand count and array of decoded operands

### Operand Representation

Each operand is represented by a `ZydisDecodedOperand` structure containing:

- Operand type (register, memory, immediate, etc.)
- Visibility and encoding information
- Size and element information
- Type-specific details (register ID, memory addressing, immediate value)

### Example Output Structure

```mermaid
classDiagram
    class ZydisDecodedInstruction {
        +ZyanU8 machine_mode
        +ZyanU8 mnemonic
        +ZyanU8 length
        +ZyanU8 encoding
        +ZyanU64 attributes
        +ZyanU8 operand_count
        +ZydisAccessedFlags accessed_flags
        +ZydisBranchType branch_type
        +ZydisInstructionMeta meta
        +ZydisDecodedOperand operands[ZYDIS_MAX_OPERAND_COUNT]
        +ZydisDecodedInstructionRaw raw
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
        +union {reg, mem, ptr, imm}
    }
    
    ZydisDecodedInstruction "1" --> "0..*" ZydisDecodedOperand : contains
```

Sources: [include/Zydis/DecoderTypes.h:213-267](), [include/Zydis/DecoderTypes.h:734-2133]()

## Decoder Tables and Lookup Strategy

The decoder uses a sophisticated table-driven approach to instruction identification. The tables are organized hierarchically:

1. **Filter tables**: Used to narrow down instruction possibilities based on opcode, ModRM pattern, etc.
2. **Instruction definition tables**: Contain detailed information about each instruction
3. **Operand definition tables**: Define the operands for each instruction type

### Decoder Tree Structure

```mermaid
flowchart TD
    subgraph "Decoder Tree Navigation"
        direction LR
        OpcodeFilter["Opcode Filter"]
        ModRMFilter["ModRM Filter"]
        PrefixFilter["Prefix Filter"]
        VEXFilter["VEX/EVEX/XOP\nFilter"]
        ModeFilter["Machine Mode\nFilter"]
    end
    
    subgraph "Instruction and Operand Data"
        InstDef["Instruction Definition\n- Mnemonic\n- Category\n- Operand count\n- Flags affected"]
        OpDef["Operand Definitions\n- Type (reg/mem/imm)\n- Size\n- Encoding\n- Action (r/w)"]
    end
    
    InputBytes["Input Byte Stream"] --> OpcodeFilter
    OpcodeFilter --> ModRMFilter
    ModRMFilter --> PrefixFilter
    PrefixFilter --> VEXFilter
    VEXFilter --> ModeFilter
    ModeFilter --> InstDef
    InstDef --> OpDef
```

Sources: [src/Generated/DecoderTables.inc:1-20](), [src/Generated/InstructionDefinitions.inc:1-50](), [src/Generated/OperandDefinitions.inc:1-50]()

## Register and Memory Operand Handling

The decoder has specialized handling for different operand types:

### Register Operands

- The decoder determines register IDs based on encoding and extension bits
- Different encoding methods (e.g., ModRM.reg, ModRM.rm, opcode-embedded)
- Register class determination (GPR, vector, segment, etc.)

### Memory Operands

- Memory operand types: Normal, AGEN, MIB, and VSIB
- Base, index, and scale calculations
- Segment register determination
- Displacement reading and interpretation

```mermaid
flowchart LR
    subgraph "Register Encoding Types"
        RegOpcode["OPCODE\n(ID in opcode)"]
        RegModRM["REG\n(ModRM.reg field)"]
        RegRM["RM\n(ModRM.rm field)"]
        RegNDSNDD["NDSNDD\n(VEX.vvvv field)"]
        RegBase["BASE\n(SIB.base field)"]
        RegIndex["INDEX\n(SIB.index field)"]
        RegMask["MASK\n(EVEX.aaa field)"]
    end
    
    subgraph "Memory Operand Types"
        MemNormal["MEM\nStandard memory"]
        MemAGEN["AGEN\nAddress generation"]
        MemMIB["MIB\nMemory indirect"]
        MemVSIB["VSIB\nVector SIB"]
    end
    
    ModRMByte["ModRM Byte"] --> RegModRM
    ModRMByte --> RegRM
    SIBByte["SIB Byte"] --> RegBase
    SIBByte --> RegIndex
    VEXPrefix["VEX/EVEX/XOP Prefix"] --> RegNDSNDD
    VEXPrefix --> RegMask
    OpcodeByte["Opcode Byte"] --> RegOpcode
    
    ModRMByte --> MemNormal
    ModRMByte --> MemAGEN
    ModRMByte --> MemMIB
    SIBByte --> MemVSIB
```

Sources: [src/Decoder.c:867-952](), [include/Zydis/DecoderTypes.h:125-167](), [src/Decoder.c:963-1057]()

## API Reference

The decoder exposes several main functions:

| Function | Description |
|----------|-------------|
| `ZydisDecoderInit` | Initializes a decoder instance with machine mode and features |
| `ZydisDecoderDecodeFull` | Decodes a complete instruction |
| `ZydisDecoderDecodeInstruction` | Decodes only the instruction, without operands |
| `ZydisDecoderEnableMode` | Enables specific decoding modes |

### Initialization Example

```c
ZydisDecoder decoder;
ZydisDecoderInit(&decoder, ZYDIS_MACHINE_MODE_LONG_64, ZYDIS_STACK_WIDTH_64);
```

### Decoding Example

```c
ZydisDecodedInstruction instruction;
ZydisDecodedOperand operands[ZYDIS_MAX_OPERAND_COUNT];
ZyanStatus status = ZydisDecoderDecodeFull(&decoder, 
                                          buffer, 
                                          buffer_length, 
                                          &instruction, 
                                          operands);
```

Sources: [include/Zydis/Decoder.h]()

## Optimizations

The decoder uses several optimization techniques:

1. **Table-driven approach**: Minimizes conditional logic for faster decoding
2. **Compact lookup tables**: Generated at build time for efficient memory usage
3. **Lazy operand decoding**: Operands can be decoded as needed
4. **Minimal mode**: Can be compiled without semantic decoding for size/speed optimization

Sources: [src/Decoder.c:234-321](), [src/Decoder.c:865-953]()

---

# Page: Encoder

# Encoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/porting-guide-v4-v5.md](assets/porting-guide-v4-v5.md)
- [include/Zydis/Encoder.h](include/Zydis/Encoder.h)
- [include/Zydis/Internal/EncoderData.h](include/Zydis/Internal/EncoderData.h)
- [src/Encoder.c](src/Encoder.c)
- [src/EncoderData.c](src/EncoderData.c)
- [src/Generated/EncoderTables.inc](src/Generated/EncoderTables.inc)
- [src/Generated/GetRelInfo.inc](src/Generated/GetRelInfo.inc)
- [tools/ZydisTestEncoderAbsolute.c](tools/ZydisTestEncoderAbsolute.c)

</details>



The Zydis Encoder is a component of the Zydis library that enables conversion from assembly language abstractions to machine code bytes. It provides a robust API for encoding x86/x86-64 instructions with support for all instruction sets, from legacy to the most recent extensions like AVX-512 and KNC (Knights Corner).

For information about the reverse process (converting machine code to assembly), see the [Decoder](#2.1).

## Overview

The Encoder takes a high-level description of an instruction, including its mnemonic, operands, and attributes, and produces the corresponding machine code bytes. It handles all the complexities of the x86 instruction encoding scheme, including operand and address size selection, optimized encoding selection, and relative offset calculations.

```mermaid
flowchart LR
    subgraph "Encoder System"
        direction TB
        Request["ZydisEncoderRequest\nInstruction specification"]
        EncodableInstructions["Encodable\nInstructions Database"]
        EncoderProcess["ZydisEncoderEncodeInstruction()"]
        MachineCode["Machine code\noutput buffer"]

        Request --> EncoderProcess
        EncodableInstructions --> EncoderProcess
        EncoderProcess --> MachineCode
    end
```

Sources: [include/Zydis/Encoder.h:400-463](), [src/Encoder.c:2643-2688]()

## Core Components

The Encoder consists of several key components working together to translate instruction specifications into machine code:

### 1. Encoder API

The public interface for the Encoder system consists of the following key functions:

```mermaid
classDiagram
    class "Encoder API" {
        +ZydisEncoderEncodeInstruction()
        +ZydisEncoderEncodeInstructionAbsolute()
        +ZydisEncoderDecodedInstructionToEncoderRequest()
        +ZydisEncoderNopFill()
    }
```

- **ZydisEncoderEncodeInstruction**: Encodes an instruction based on provided semantics
- **ZydisEncoderEncodeInstructionAbsolute**: Encodes an instruction with absolute addresses converted to relative offsets
- **ZydisEncoderDecodedInstructionToEncoderRequest**: Converts a decoded instruction to an encoder request (for round-trip encoding)
- **ZydisEncoderNopFill**: Utility function to fill a buffer with NOP instructions

Sources: [include/Zydis/Encoder.h:400-463]()

### 2. Data Structures

The Encoder uses several key data structures to represent instructions and their operands:

```mermaid
classDiagram
    class ZydisEncoderRequest {
        +ZydisMachineMode machine_mode
        +ZydisEncodableEncoding allowed_encodings
        +ZydisMnemonic mnemonic
        +ZydisInstructionAttributes prefixes
        +ZydisBranchType branch_type
        +ZydisBranchWidth branch_width
        +ZydisAddressSizeHint address_size_hint
        +ZydisOperandSizeHint operand_size_hint
        +ZyanU8 operand_count
        +ZydisEncoderOperand operands[5]
        +EVEX features
        +MVEX features
    }

    class ZydisEncoderOperand {
        +ZydisOperandType type
        +reg: Register operand info
        +mem: Memory operand info
        +ptr: Pointer operand info
        +imm: Immediate operand info
    }

    class ZydisEncodableInstruction {
        +ZyanU16 instruction_reference
        +ZyanU16 operand_mask
        +ZyanU8 opcode
        +ZyanU8 modrm
        +ZyanU8 encoding
        +ZyanU8 opcode_map
        +ZyanU8 modes
        +ZyanU8 address_sizes
        +ZyanU8 operand_sizes
        +ZyanU8 mandatory_prefix
        +ZyanU8 rex_w
        +ZyanU8 vector_length
        +ZyanU8 accepts_hint
        +ZyanU8 swappable
    }

    ZydisEncoderRequest "1" --> "0..5" ZydisEncoderOperand : contains
```

Sources: [include/Zydis/Encoder.h:184-391](), [include/Zydis/Internal/EncoderData.h:135-201]()

### 3. Encoding Tables

The Encoder relies on generated tables containing instruction definitions and encoding rules:

```mermaid
flowchart LR
    subgraph "Encoding Tables System"
        InstructionLookup["encoder_instruction_lookup\nMnemonic to instruction map"]
        EncodableInstructions["encoder_instructions\nEncodable instruction definitions"]
        RelativeInfo["ZydisEncoderRelInfo\nJump/call size information"]
        
        InstructionLookup --> EncodableInstructions
        Mnemonic[/"Instruction Mnemonic"/] --> InstructionLookup
        Mnemonic --> RelativeInfo
    end
```

Sources: [src/Generated/EncoderTables.inc:1-1087](), [src/Generated/GetRelInfo.inc:1-57](), [src/EncoderData.c:32-43]()

## Encoding Process

The encoding process involves several steps to transform an abstract instruction representation into machine code:

```mermaid
flowchart TD
    subgraph "Encoding Workflow"
        direction TB
        
        Start[/"Start"/] --> ValidateRequest["Validate encoder request"]
        ValidateRequest --> LookupInstruction["Find matching instruction definition"]
        LookupInstruction --> Match{"Match found?"}
        
        Match -->|"Yes"| BuildInstruction["Build instruction representation"]
        Match -->|"No"| ReturnError["Return error"]
        
        BuildInstruction --> EncodeInstruction["Encode instruction bytes"]
        EncodeInstruction --> OutputBytes["Write encoded bytes to buffer"]
        OutputBytes --> End[/"End"/]
        
        ReturnError --> End
    end
```

Sources: [src/Encoder.c:2643-2688](), [src/Encoder.c:1654-2025]()

### Instruction Matching

The first major phase of encoding is matching the requested instruction to one of the available instruction definitions:

1. For a given mnemonic, the encoder retrieves all available instruction definitions
2. Each definition is checked against the request parameters (operand types, machine mode, etc.)
3. The most suitable definition is selected based on optimization criteria

```mermaid
flowchart LR
    subgraph "Instruction Matching Process"
        EncoderRequest["Encoder Request"] --> Mnemonic["Extract mnemonic"]
        Mnemonic --> LookupTable["Query instruction lookup table"]
        LookupTable --> DefinitionSet["Get matching instruction definitions"]
        DefinitionSet --> FilterByOperands["Filter by operand compatibility"]
        FilterByOperands --> FilterByMode["Filter by machine mode"]
        FilterByMode --> FilterByEncoding["Filter by allowed encodings"]
        FilterByEncoding --> RankResults["Rank matching definitions"]
        RankResults --> SelectBest["Select optimal definition"]
    end
```

Sources: [src/Encoder.c:1026-1653](), [src/EncoderData.c:32-43]()

### Instruction Building

Once a matching definition is found, the encoder builds a low-level instruction representation:

```mermaid
flowchart TD
    subgraph "Instruction Building"
        direction TB
        
        InstructionMatch["ZydisEncoderInstructionMatch"] --> BuildPrefixes["Determine required prefixes"]
        BuildPrefixes --> DetermineOperandSize["Calculate effective operand size"]
        DetermineOperandSize --> DetermineAddressSize["Calculate effective address size"]
        DetermineAddressSize --> EncodeOperands["Encode operands (ModR/M, SIB, etc.)"]
        EncodeOperands --> CalculateDisplacement["Calculate displacement value/size"]
        CalculateDisplacement --> CalculateImmediate["Calculate immediate value/size"]
        CalculateImmediate --> FinalInstruction["ZydisEncoderInstruction (ready for emission)"]
    end
```

Sources: [src/Encoder.c:2026-2195](), [src/Encoder.c:87-166]()

### Byte Emission

The final phase is emitting the encoded instruction bytes to the output buffer:

```mermaid
flowchart TD
    subgraph "Byte Emission Process"
        direction TB
        
        EncoderInstruction["ZydisEncoderInstruction"] --> LegacyPrefixes["Emit legacy prefixes"]
        LegacyPrefixes --> REXPrefix["Emit REX prefix (if needed)"]
        REXPrefix --> VEXPrefix["Emit VEX/XOP prefix (if needed)"]
        VEXPrefix --> EVEXPrefix["Emit EVEX prefix (if needed)"]
        EVEXPrefix --> MVEXPrefix["Emit MVEX prefix (if needed)"]
        MVEXPrefix --> Opcode["Emit opcode byte(s)"]
        Opcode --> ModRM["Emit ModR/M byte (if needed)"]
        ModRM --> SIB["Emit SIB byte (if needed)"]
        SIB --> Displacement["Emit displacement bytes (if needed)"]
        Displacement --> Immediate["Emit immediate bytes (if needed)"]
        Immediate --> EncodedInstruction["Complete encoded instruction"]
    end
```

Sources: [src/Encoder.c:2196-2640]()

## Special Features

### Absolute Address Handling

The `ZydisEncoderEncodeInstructionAbsolute` function provides a special mechanism for handling absolute addresses in jump and call instructions, converting them to the appropriate relative offsets:

```mermaid
flowchart TD
    subgraph "Absolute Address Encoding"
        direction TB
        
        Start[/"Start"/] --> PredictSize["Predict final instruction size"]
        PredictSize --> CalculateOffset["Calculate relative offset from runtime address"]
        CalculateOffset --> UpdateRequest["Update request with relative offset"]
        UpdateRequest --> RegularEncode["ZydisEncoderEncodeInstruction()"]
        RegularEncode --> End[/"End"/]
    end
```

Sources: [include/Zydis/Encoder.h:431-432](), [src/Encoder.c:2708-2854](), [tools/ZydisTestEncoderAbsolute.c:139-196]()

### Round-Trip Encoding

The Encoder provides the ability to take a previously decoded instruction and re-encode it:

```mermaid
flowchart LR
    subgraph "Round-Trip Workflow"
        direction TB
        
        MachineCode["Machine Code"] --> Decoder["ZydisDecoder"]
        Decoder --> DecodedInstruction["ZydisDecodedInstruction"]
        DecodedInstruction --> Converter["ZydisEncoderDecodedInstructionToEncoderRequest()"]
        Converter --> EncoderRequest["ZydisEncoderRequest"]
        EncoderRequest --> Encoder["ZydisEncoderEncodeInstruction()"]
        Encoder --> NewMachineCode["Equivalent Machine Code"]
    end
```

Sources: [include/Zydis/Encoder.h:450-453](), [src/Encoder.c:2855-3156]()

## Usage Examples

### Basic Instruction Encoding

```c
// Create an encoder request
ZydisEncoderRequest req;
ZyanUSize length = sizeof(buffer);

// Initialize the request 
ZYAN_MEMSET(&req, 0, sizeof(req));
req.machine_mode = ZYDIS_MACHINE_MODE_LONG_64;
req.mnemonic = ZYDIS_MNEMONIC_MOV;
req.operand_count = 2;

// Set first operand (register - destination)
req.operands[0].type = ZYDIS_OPERAND_TYPE_REGISTER;
req.operands[0].reg.value = ZYDIS_REGISTER_RAX;

// Set second operand (immediate - source)
req.operands[1].type = ZYDIS_OPERAND_TYPE_IMMEDIATE;
req.operands[1].imm.u = 0x1234567890ABCDEF;

// Encode the instruction
ZydisEncoderEncodeInstruction(&req, buffer, &length);
```

### Encoding a Jump Instruction with Absolute Address

```c
ZydisEncoderRequest req;
ZyanU8 buffer[ZYDIS_MAX_INSTRUCTION_LENGTH];
ZyanUSize length = sizeof(buffer);

// Create a JMP instruction to absolute address 0x1000
ZYAN_MEMSET(&req, 0, sizeof(req));
req.machine_mode = ZYDIS_MACHINE_MODE_LONG_64;
req.mnemonic = ZYDIS_MNEMONIC_JMP;
req.operand_count = 1;
req.operands[0].type = ZYDIS_OPERAND_TYPE_IMMEDIATE;
req.operands[0].imm.u = 0x1000; // Target address

// Encode the instruction with address conversion
ZydisEncoderEncodeInstructionAbsolute(&req, buffer, &length, 0x500); // Current address
```

Sources: [tools/ZydisTestEncoderAbsolute.c:139-249]()

## Encoder Integration with Other Components

The Encoder is designed to work seamlessly with other components of the Zydis library:

```mermaid
flowchart TB
    subgraph "Zydis Components Integration"
        direction TB
        
        Decoder["Decoder\nConvert bytes to instructions"] -->|"ZydisDecodedInstruction"| RoundTrip["ZydisEncoderDecodedInstructionToEncoderRequest()"]
        RoundTrip -->|"ZydisEncoderRequest"| Encoder["Encoder\nConvert instructions to bytes"]
        
        Formatter["Formatter\nGenerate text representation"] -.-> |"Can use for verification"| Encoder
        
        EncoderTables["EncoderTables\nInstruction definitions"] -->|"Lookup"| Encoder
        SharedTables["SharedData\nCommon instruction data"] -->|"Used by"| Encoder
        SharedTables -->|"Used by"| Decoder
    end
```

Sources: [src/Encoder.c:2855-3156](), [include/Zydis/Internal/EncoderData.h:118-128]()

## Limitations and Considerations

When using the Encoder, there are some important considerations to keep in mind:

1. The encoder will always choose the most efficient encoding for a given instruction
2. Some instruction variants may not be directly encodable and require specific operand combinations
3. The encoder prioritizes smaller encodings when multiple valid encodings exist
4. For proper relative offset calculations in branches, always use `ZydisEncoderEncodeInstructionAbsolute` when working with absolute addresses

Sources: [src/Encoder.c:1026-1653](), [include/Zydis/Encoder.h:431-432]()

## Performance Considerations

The Encoder is designed for high performance:

1. Uses lookup tables to quickly access instruction definitions
2. Minimizes memory allocations during the encoding process
3. Employs efficient matching algorithms to find the best instruction definition
4. Optimizes the generated code size automatically

Sources: [src/Encoder.c:265-308](), [src/Encoder.c:1026-1653]()

## Conclusion

The Zydis Encoder provides a powerful and flexible way to generate x86/x86-64 machine code from instruction specifications. It handles all the complexities of the x86 instruction encoding scheme, including the various prefixes, encodings, and operand types. Combined with the Decoder, it provides a comprehensive toolset for working with x86 machine code.

---

# Page: Formatter

# Formatter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ZydisPerfTest.c](examples/ZydisPerfTest.c)
- [include/Zydis/Decoder.h](include/Zydis/Decoder.h)
- [include/Zydis/Formatter.h](include/Zydis/Formatter.h)
- [include/Zydis/FormatterBuffer.h](include/Zydis/FormatterBuffer.h)
- [include/Zydis/Internal/FormatterATT.h](include/Zydis/Internal/FormatterATT.h)
- [include/Zydis/Internal/FormatterBase.h](include/Zydis/Internal/FormatterBase.h)
- [include/Zydis/Internal/FormatterIntel.h](include/Zydis/Internal/FormatterIntel.h)
- [include/Zydis/Status.h](include/Zydis/Status.h)
- [src/Formatter.c](src/Formatter.c)
- [src/FormatterATT.c](src/FormatterATT.c)
- [src/FormatterBase.c](src/FormatterBase.c)
- [src/FormatterBuffer.c](src/FormatterBuffer.c)
- [src/FormatterIntel.c](src/FormatterIntel.c)
- [src/Generated/FormatterStrings.inc](src/Generated/FormatterStrings.inc)
- [tools/ZydisDisasm.c](tools/ZydisDisasm.c)
- [tools/ZydisInfo.c](tools/ZydisInfo.c)

</details>



The Formatter is a key component of the Zydis library responsible for converting decoded instructions into human-readable assembly language text. It serves as the final step in the disassembly pipeline, transforming the structured representation of instructions (created by the [Decoder](#2.1)) into customizable textual output.

## Overview

The Formatter takes the decoded instructions (`ZydisDecodedInstruction`) and operands (`ZydisDecodedOperand`) produced by the Decoder and generates assembly language text in various syntax styles (Intel, AT&T, MASM). It provides extensive customization options to control the appearance of the output, including number formatting, case sensitivity, and decorations.

```mermaid
graph TD
    subgraph "Disassembly Pipeline"
        Decoder["Decoder"]
        Formatter["Formatter"]
        DecodedData["ZydisDecodedInstruction<br/>ZydisDecodedOperand[]"]
        Output["Assembly Language<br/>Text or Tokens"]
        
        Decoder -->|"Produces"| DecodedData
        DecodedData -->|"Input to"| Formatter
        Formatter -->|"Produces"| Output
    end
```

Sources: [src/Formatter.c:455-489](). [include/Zydis/Formatter.h:27-30]()

## Architecture

The Formatter system consists of several interconnected components:

```mermaid
graph TD
    subgraph "Formatter Components"
        ZydisFormatter["ZydisFormatter<br/>(Main formatter struct)"]
        FormatterBuffer["ZydisFormatterBuffer<br/>(Output management)"]
        FormatterContext["ZydisFormatterContext<br/>(Formatting context)"]
        
        subgraph "Style Implementations"
            FormatterIntel["Intel Formatter"]
            FormatterATT["AT&T Formatter"]
            FormatterMASM["MASM Formatter"]
        end
        
        subgraph "Common Functions"
            FormatterBase["Base Formatter Functions"]
        end
        
        ZydisFormatter -->|"Uses style-specific impl"| FormatterIntel
        ZydisFormatter -->|"Uses style-specific impl"| FormatterATT
        ZydisFormatter -->|"Uses style-specific impl"| FormatterMASM
        FormatterIntel -->|"Uses"| FormatterBase
        FormatterATT -->|"Uses"| FormatterBase
        FormatterMASM -->|"Uses"| FormatterBase
        ZydisFormatter -->|"Writes to"| FormatterBuffer
        ZydisFormatter -->|"References"| FormatterContext
    end
```

Sources: [src/Formatter.c:41-46](), [include/Zydis/Internal/FormatterIntel.h:92-172](), [include/Zydis/Internal/FormatterATT.h:93-173]()

## Formatter Styles

Zydis supports three assembly syntax styles:

| Style | Enum Value | Description | Example |
|-------|------------|-------------|---------|
| AT&T | `ZYDIS_FORMATTER_STYLE_ATT` | Uses AT&T syntax with reversed operand order and register prefixes | `movl $0x01, %eax` |
| Intel | `ZYDIS_FORMATTER_STYLE_INTEL` | Uses Intel syntax with destination operand first | `mov eax, 0x01` |
| MASM | `ZYDIS_FORMATTER_STYLE_INTEL_MASM` | Microsoft Assembler syntax, compatible with MASM assembler | `mov eax, 01h` |

You can initialize the formatter with your preferred style:

```c
ZydisFormatter formatter;
ZydisFormatterInit(&formatter, ZYDIS_FORMATTER_STYLE_INTEL);
```

Sources: [include/Zydis/Formatter.h:66-92](), [src/Formatter.c:120-130]()

## Formatter Configuration

### Properties

The formatter offers many configuration options through the `ZydisFormatterSetProperty` function:

```mermaid
graph TD
    subgraph "Formatter Property Categories"
        General["General Properties<br/>• Force size<br/>• Force segment<br/>• Force scale<br/>• Branch display"]
        
        NumericValues["Numeric Values<br/>• Address base/signedness/padding<br/>• Displacement base/signedness/padding<br/>• Immediate base/signedness/padding"]
        
        TextFormatting["Text Formatting<br/>• Case settings for prefixes,<br/>  mnemonics, registers, etc.<br/>• Number prefixes/suffixes"]
    end
```

Common properties include:

| Property | Description |
|----------|-------------|
| `ZYDIS_FORMATTER_PROP_FORCE_SIZE` | Always show operand size in memory operands |
| `ZYDIS_FORMATTER_PROP_FORCE_SEGMENT` | Always show segment registers |
| `ZYDIS_FORMATTER_PROP_ADDR_BASE` | Base for address values (hex/decimal) |
| `ZYDIS_FORMATTER_PROP_IMM_BASE` | Base for immediate values (hex/decimal) |
| `ZYDIS_FORMATTER_PROP_UPPERCASE_MNEMONIC` | Controls uppercase/lowercase for mnemonics |
| `ZYDIS_FORMATTER_PROP_HEX_PREFIX` | Sets prefix for hex values (e.g., "0x") |

Example of setting properties:

```c
// Force memory operand size to be shown
ZydisFormatterSetProperty(&formatter, ZYDIS_FORMATTER_PROP_FORCE_SIZE, ZYAN_TRUE);

// Use uppercase for mnemonics
ZydisFormatterSetProperty(&formatter, ZYDIS_FORMATTER_PROP_UPPERCASE_MNEMONIC, ZYAN_TRUE);

// Set hex prefix to "0x"
ZydisFormatterSetProperty(&formatter, ZYDIS_FORMATTER_PROP_HEX_PREFIX, "0x");
```

Sources: [include/Zydis/Formatter.h:101-341](), [src/Formatter.c:136-379]()

### Hooks

For advanced customization, you can use hooks to modify the formatting process:

```mermaid
flowchart TD
    subgraph "Formatter Hooks"
        PreInst["Pre-Instruction Hook"]
        FormatInst["Format Instruction Function"]
        PostInst["Post-Instruction Hook"]
        
        PreOp["Pre-Operand Hook"]
        FormatOp["Format Operand Functions<br/>(Register, Memory, Pointer, Immediate)"]
        PostOp["Post-Operand Hook"]
        
        ElementHooks["Element-specific Functions<br/>• Print mnemonic<br/>• Print register<br/>• Print address<br/>• Print immediate<br/>• etc."]
    end
    
    PreInst --> FormatInst --> PostInst
    PreOp --> FormatOp --> PostOp
    FormatInst --> FormatOp
    FormatOp --> ElementHooks
```

Example of setting a hook:

```c
ZydisFormatterFunc original_func = NULL;
ZydisFormatterSetHook(&formatter, ZYDIS_FORMATTER_FUNC_PRINT_MNEMONIC, 
    (const void**)&original_func);
```

Sources: [include/Zydis/Formatter.h:439-591](), [src/Formatter.c:381-449]()

## Formatting Process

The formatting process follows a predictable flow:

```mermaid
sequenceDiagram
    participant Client
    participant Formatter
    participant StyleImpl as Style Implementation
    participant Buffer

    Client->>Formatter: ZydisFormatterFormatInstruction()
    activate Formatter
    
    alt Optional pre-instruction hook
        Formatter->>Formatter: func_pre_instruction()
    end
    
    Formatter->>StyleImpl: func_format_instruction()
    activate StyleImpl
    
    StyleImpl->>StyleImpl: Print prefixes
    StyleImpl->>StyleImpl: Print mnemonic
    
    loop For each visible operand
        alt Optional pre-operand hook
            StyleImpl->>StyleImpl: func_pre_operand()
        end
        
        alt Operand type
            StyleImpl->>StyleImpl: func_format_operand_reg() for registers
            StyleImpl->>StyleImpl: func_format_operand_mem() for memory
            StyleImpl->>StyleImpl: func_format_operand_ptr() for pointers
            StyleImpl->>StyleImpl: func_format_operand_imm() for immediates
        end
        
        alt Optional post-operand hook
            StyleImpl->>StyleImpl: func_post_operand()
        end
        
        StyleImpl->>StyleImpl: Print decorators if needed
    end
    
    deactivate StyleImpl
    
    alt Optional post-instruction hook
        Formatter->>Formatter: func_post_instruction()
    end
    
    Formatter->>Client: Return status
    deactivate Formatter
```

Sources: [src/Formatter.c:455-489](), [src/FormatterIntel.c:45-194](), [src/FormatterATT.c:43-194]()

## String vs. Tokenized Output

The Formatter supports two output modes:

1. **String Output**: Simple text output (via `ZydisFormatterFormatInstruction`)
2. **Tokenized Output**: Structured tokens with type information (via `ZydisFormatterTokenizeInstruction`)

```mermaid
graph TD
    subgraph "Output Modes"
        FormatInstruction["ZydisFormatterFormatInstruction()"]
        TokenizeInstruction["ZydisFormatterTokenizeInstruction()"]
        
        StringOutput["String Output<br/>Simple text string"]
        TokenOutput["Token List<br/>Structured tokens with types"]
        
        FormatInstruction --> StringOutput
        TokenizeInstruction --> TokenOutput
    end
```

Token types include:

| Token Type | Description |
|------------|-------------|
| `ZYDIS_TOKEN_MNEMONIC` | Instruction mnemonic (e.g., "MOV") |
| `ZYDIS_TOKEN_REGISTER` | Register name (e.g., "EAX") |
| `ZYDIS_TOKEN_ADDRESS_ABS` | Absolute address |
| `ZYDIS_TOKEN_ADDRESS_REL` | Relative address |
| `ZYDIS_TOKEN_IMMEDIATE` | Immediate value |
| `ZYDIS_TOKEN_DECORATOR` | Instruction decorator |

Tokenized output is useful for syntax highlighting and advanced processing.

Sources: [include/Zydis/FormatterBuffer.h:57-118](), [src/Formatter.c:548-657]()

## Usage Examples

### Basic Instruction Formatting

```c
ZydisFormatter formatter;
ZydisFormatterInit(&formatter, ZYDIS_FORMATTER_STYLE_INTEL);

char buffer[256];
ZydisFormatterFormatInstruction(&formatter, &instruction, operands,
    instruction.operand_count_visible, buffer, sizeof(buffer),
    runtime_address, ZYAN_NULL);

printf("%s\n", buffer); // e.g., "mov eax, 0x01"
```

### Tokenized Formatting

```c
void* buffer = malloc(256);
ZydisFormatterTokenConst* token;
ZydisFormatterTokenizeInstruction(&formatter, &instruction, operands,
    instruction.operand_count_visible, buffer, 256,
    runtime_address, &token, ZYAN_NULL);

// Process tokens
while (1) {
    ZydisTokenType type;
    ZyanConstCharPointer value;
    ZydisFormatterTokenGetValue(token, &type, &value);
    
    // Use type and value for syntax highlighting, etc.
    
    if (ZydisFormatterTokenNext(&token) != ZYAN_STATUS_SUCCESS) {
        break;
    }
}
```

Sources: [tools/ZydisDisasm.c:86-101](), [tools/ZydisDisasm.c:220-222](), [tools/ZydisInfo.c:804-856]()

## Operand Formatting

You can also format individual operands:

```c
ZydisFormatterFormatOperand(&formatter, &instruction, &operand,
    buffer, sizeof(buffer), runtime_address, ZYAN_NULL);
```

Sources: [src/Formatter.c:491-542]()

## Performance Considerations

The formatter is designed for flexibility and performance. For maximum performance:

1. Prefer string output over tokenized output when tokenization isn't needed
2. Reuse formatter instances rather than recreating them
3. Consider the minimal mode when only basic disassembly is needed

Performance benchmarks from `ZydisPerfTest` show that formatting adds overhead compared to pure decoding, but the difference is acceptable for most use cases.

Sources: [examples/ZydisPerfTest.c:323-335](), [examples/ZydisPerfTest.c:568-574]()

## Integration with Decoder

The Formatter is typically used directly after the Decoder in a disassembly pipeline:

```c
// Decode instruction
ZydisDecodedInstruction instruction;
ZydisDecodedOperand operands[ZYDIS_MAX_OPERAND_COUNT];
ZydisDecoderDecodeFull(&decoder, buffer, length, &instruction, operands);

// Format instruction
ZydisFormatterFormatInstruction(&formatter, &instruction, operands,
    instruction.operand_count_visible, output_buffer, sizeof(output_buffer),
    runtime_address, ZYAN_NULL);
```

Sources: [tools/ZydisDisasm.c:199-222]()

---

# Page: Instruction Definitions

# Instruction Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Zydis/Generated/EnumISAExt.h](include/Zydis/Generated/EnumISAExt.h)
- [include/Zydis/Generated/EnumISASet.h](include/Zydis/Generated/EnumISASet.h)
- [include/Zydis/Generated/EnumInstructionCategory.h](include/Zydis/Generated/EnumInstructionCategory.h)
- [include/Zydis/Generated/EnumMnemonic.h](include/Zydis/Generated/EnumMnemonic.h)
- [include/Zydis/Internal/DecoderData.h](include/Zydis/Internal/DecoderData.h)
- [src/DecoderData.c](src/DecoderData.c)
- [src/Generated/DecoderTables.inc](src/Generated/DecoderTables.inc)
- [src/Generated/EnumISAExt.inc](src/Generated/EnumISAExt.inc)
- [src/Generated/EnumISASet.inc](src/Generated/EnumISASet.inc)
- [src/Generated/EnumInstructionCategory.inc](src/Generated/EnumInstructionCategory.inc)
- [src/Generated/EnumMnemonic.inc](src/Generated/EnumMnemonic.inc)
- [src/Generated/InstructionDefinitions.inc](src/Generated/InstructionDefinitions.inc)
- [src/Generated/OperandDefinitions.inc](src/Generated/OperandDefinitions.inc)
- [src/SharedData.c](src/SharedData.c)

</details>



## Purpose and Scope

This page documents the instruction definition system in Zydis, which forms the foundation of the disassembler's ability to translate machine code into structured instruction representations. Instruction definitions are comprehensive data structures that describe the properties and behaviors of each x86/x86-64 instruction. They include information about operands, encoding formats, CPU flags affected, and instruction semantics.

This documentation focuses on the internal structure of instruction definitions and how they are organized within the codebase. For information about how the decoder uses these definitions, see [Decoder](#2.1).

## Overview

Instruction definitions in Zydis are implemented using a table-driven approach. Instead of hardcoding logic for each instruction variation, Zydis stores metadata about instructions in structured arrays that can be efficiently accessed at runtime. This approach allows for comprehensive coverage of the x86/x86-64 instruction set while maintaining high performance.

```mermaid
graph TD
    subgraph "Instruction Definition System"
        InstrDefs["Instruction Definition Tables"]
        OpDefs["Operand Definition Tables"]
        DecoderTree["Decoder Tree"]
        FlagInfo["CPU Flag Information"]
    end
    
    subgraph "Consuming Systems"
        Decoder["Decoder System"]
        Encoder["Encoder System"]
        Formatter["Formatter System"]
    end
    
    DecoderTree --> InstrDefs
    InstrDefs --> OpDefs
    InstrDefs --> FlagInfo
    
    Decoder --> DecoderTree
    Decoder --> InstrDefs
    Encoder --> InstrDefs
    Formatter --> InstrDefs
```

Sources:
- [src/SharedData.c:36-45]()
- [src/DecoderData.c:36-52]()

## Instruction Definition Structure

Each instruction definition is a compact structure containing essential information about an instruction, including mnemonic, operand details, CPU flags affected, and architectural features.

### Core Structure

```mermaid
classDiagram
    class ZydisInstructionDefinition {
        +ZydisMnemonic mnemonic
        +uint8_t operand_count
        +uint16_t operand_reference
        +EncodingFlags flags
        +uint8_t cpu_flags_read
        +uint8_t cpu_flags_written
        +bool is_privileged
        +bool accepts_lock_prefix
        +ZydisInstructionCategory category
        +ZydisISASet isa_set
        +ZydisISAExt isa_ext
        +ZydisBranchType branch_type
        +ZydisExceptionClass exception_class
    }
```

Sources:
- [src/Generated/InstructionDefinitions.inc:1-50]()
- [src/SharedData.c:73-104]()

### Encoding-Specific Variants

Zydis maintains separate definition arrays for different instruction encoding formats:

| Encoding Type | Description | Array Name |
|---------------|-------------|------------|
| LEGACY | Traditional x86 encoding | `ISTR_DEFINITIONS_LEGACY` |
| 3DNOW | AMD 3D Now! extensions | `ISTR_DEFINITIONS_3DNOW` |
| XOP | AMD XOP extensions | `ISTR_DEFINITIONS_XOP` |
| VEX | Vector Extensions | `ISTR_DEFINITIONS_VEX` |
| EVEX | Enhanced Vector Extensions | `ISTR_DEFINITIONS_EVEX` |
| MVEX | Knights Corner Vector Extensions | `ISTR_DEFINITIONS_MVEX` |

Sources:
- [src/SharedData.c:73-104]()
- [src/Generated/InstructionDefinitions.inc:1-58]()

## Instruction Definition Tables

The instruction definition tables are the central data structures that contain all the information needed to decode, encode, and format x86/x86-64 instructions.

### Table Organization

```mermaid
graph TD
    subgraph "Instruction Definition Tables"
        LegacyDefs["ISTR_DEFINITIONS_LEGACY\n(Standard x86 instructions)"]
        VexDefs["ISTR_DEFINITIONS_VEX\n(Vector Extension instructions)"]
        XopDefs["ISTR_DEFINITIONS_XOP\n(AMD XOP instructions)"]
        EvexDefs["ISTR_DEFINITIONS_EVEX\n(AVX-512 instructions)"]
        MvexDefs["ISTR_DEFINITIONS_MVEX\n(KNC Vector instructions)"]
        ThreeDNowDefs["ISTR_DEFINITIONS_3DNOW\n(AMD 3DNow! instructions)"]
    end
    
    InstrAccess["ZydisGetInstructionDefinition()\nAccess function"]
    
    InstrAccess --> LegacyDefs
    InstrAccess --> VexDefs
    InstrAccess --> XopDefs
    InstrAccess --> EvexDefs
    InstrAccess --> MvexDefs
    InstrAccess --> ThreeDNowDefs
```

Sources:
- [src/SharedData.c:73-104]()
- [src/Generated/InstructionDefinitions.inc:1-10]()

### Example Entry

Each entry in the instruction definition tables contains detailed information about a specific instruction variant. Here's an analysis of the ADC instruction entry:

```
{ ZYDIS_MNEMONIC_ADC, 2, 2, 0xD42, 1, 0, 0x24, ZYAN_FALSE, ZYAN_FALSE, 
  ZYDIS_CATEGORY_BINARY, ZYDIS_ISA_SET_I86, ZYDIS_ISA_EXT_BASE, 
  ZYDIS_BRANCH_TYPE_NONE, ZYDIS_EXCEPTION_CLASS_NONE, 
  ZYDIS_REGKIND_GPR, ZYDIS_REGKIND_GPR, ... }
```

This entry for ADC (Add with Carry) shows:
- Mnemonic: ADC
- Operand count: 2
- Operand reference: 2 (index into operand definition table)
- Instruction flags: 0xD42
- CPU flags affected
- Is not privileged
- Does not accept LOCK prefix
- Category: BINARY
- ISA Set: I86 (Original 8086/8088)
- ISA Extension: BASE
- Register types for operands: General-purpose registers

Sources:
- [src/Generated/InstructionDefinitions.inc:11-22]()
- [include/Zydis/Generated/EnumMnemonic.h:5-112]()
- [include/Zydis/Generated/EnumISASet.h:4-215]()

## Operand Definitions

Instruction definitions reference operand definitions through an index into the operand definition table. This separate storage of operand information allows reuse across multiple instruction variants.

### Operand Definition Structure

```mermaid
classDiagram
    class ZydisOperandDefinition {
        +ZydisSemanticOpType type
        +ZydisOperandVisibility visibility
        +ZydisOperandAction action
        +uint16_t size[3]
        +ZydisInternalElementType element_type
        +ZydisOperandEncoding encoding
        +bool is_mutable
        +bool is_multisource
    }
```

Sources:
- [src/Generated/OperandDefinitions.inc:1-15]()
- [src/SharedData.c:110-121]()

### Example Operand Definitions

The operand definitions describe various types of operands including:

1. Register operands (e.g., `ZYDIS_REGKIND_GPR`)
2. Memory operands (e.g., `ZYDIS_MEMOP_TYPE_MEM`)
3. Immediate values (e.g., `ZYDIS_SEMANTIC_OPTYPE_IMM`)
4. Implicit operands (e.g., `ZYDIS_SEMANTIC_OPTYPE_IMPLICIT_REG`)

For example, entry #24 defines a 32-bit general-purpose register operand that is explicitly visible and writable:

```
{ ZYDIS_SEMANTIC_OPTYPE_GPR32, ZYDIS_OPERAND_VISIBILITY_EXPLICIT, 
  ZYDIS_OPERAND_ACTION_WRITE, { 4, 4, 4 }, ZYDIS_IELEMENT_TYPE_UINT8, 
  { .encoding = ZYDIS_OPERAND_ENCODING_MODRM_REG }, ZYAN_FALSE, ZYAN_FALSE }
```

Sources:
- [src/Generated/OperandDefinitions.inc:24-30]()
- [src/SharedData.c:110-121]()

## Integration with Decoder System

The instruction definitions are the core reference data used by the decoder to convert machine code bytes into structured instruction representations.

### Decoding Process Flow

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant Decoder as "Zydis Decoder"
    participant Tree as "Decoder Tree"
    participant InstrDefs as "Instruction Definitions"
    participant OpDefs as "Operand Definitions"
    
    User->>Decoder: ZydisDecoderDecodeFull(buffer, ...)
    Decoder->>Tree: Navigate decoder tree
    Note over Tree: Examine instruction bytes<br/>to find matching pattern
    Tree->>InstrDefs: Get instruction definition
    InstrDefs->>OpDefs: Get operand definitions
    InstrDefs-->>Decoder: Return definition data
    OpDefs-->>Decoder: Return operand data
    Decoder->>Decoder: Populate instruction structure
    Decoder-->>User: Return decoded instruction
```

Sources:
- [src/DecoderData.c:66-135]()
- [src/SharedData.c:73-104]()

### Decoder Tree Relationship

The decoder uses a hierarchical tree structure to efficiently navigate to the correct instruction definition based on the input byte stream.

```mermaid
graph TD
    Root["Decoder Tree Root\n(Filter by Opcode)"]
    
    Root --> Op00["Opcode 0x00\n(ADD r/m8, r8)"]
    Root --> Op01["Opcode 0x01\n(ADD r/m16/32/64, r16/32/64)"]
    Root --> OpFF["Opcode 0xFF\n(Multiple Instructions)"]
    
    OpFF --> ModRMFilter["Filter by ModRM.reg"]
    
    ModRMFilter --> Reg0["reg=0\n(INC r/m16/32/64)"]
    ModRMFilter --> Reg1["reg=1\n(DEC r/m16/32/64)"]
    ModRMFilter --> Reg2["reg=2\n(CALL r/m16/32/64)"]
    
    Reg2 --> ModFilter["Filter by ModRM.mod"]
    
    ModFilter --> Mod3["mod=3\n(Register operand)"]
    ModFilter --> ModOther["mod!=3\n(Memory operand)"]
```

Sources:
- [src/DecoderData.c:18-20]()
- [src/DecoderData.c:42-52]()
- [include/Zydis/Internal/DecoderData.h:62-185]()

## Related Categorization Systems

Instruction definitions include references to several categorization systems that provide additional context about each instruction.

### Instruction Categories

Instructions are grouped into functional categories (e.g., BINARY, DATAXFER, AVX) that help organize and understand their purpose.

| Category Example | Description |
|-----------------|-------------|
| ZYDIS_CATEGORY_BINARY | Basic binary operations (ADD, SUB, etc.) |
| ZYDIS_CATEGORY_SSE | Streaming SIMD Extensions |
| ZYDIS_CATEGORY_AVX | Advanced Vector Extensions |
| ZYDIS_CATEGORY_DATAXFER | Data Transfer instructions |
| ZYDIS_CATEGORY_LOGICAL | Logical operations |

Sources:
- [include/Zydis/Generated/EnumInstructionCategory.h:4-132]()
- [src/Generated/EnumInstructionCategory.inc:1-120]()

### ISA Sets and Extensions

ISA (Instruction Set Architecture) sets and extensions identify which processor feature set an instruction belongs to.

| ISA Set Example | Description |
|-----------------|-------------|
| ZYDIS_ISA_SET_I86 | Original 8086/8088 instructions |
| ZYDIS_ISA_SET_SSE | Streaming SIMD Extensions |
| ZYDIS_ISA_SET_AVX | Advanced Vector Extensions |
| ZYDIS_ISA_SET_AVX512F_512 | AVX-512 Foundation 512-bit |

Sources:
- [include/Zydis/Generated/EnumISASet.h:4-215]()
- [src/Generated/EnumISASet.inc:1-203]()
- [include/Zydis/Generated/EnumISAExt.h:4-120]()
- [src/Generated/EnumISAExt.inc:1-108]()

## Conclusion

The instruction definition system is a foundational component of Zydis that provides comprehensive metadata about x86/x86-64 instructions. This table-driven approach allows for efficient decoding, encoding, and formatting of instructions while maintaining a clean, maintainable codebase.

By separating instruction properties into structured definition tables, Zydis achieves both high performance and complete coverage of the complex x86/x86-64 instruction set. The various categorization systems and property fields allow for detailed analysis and manipulation of instructions throughout the library.

---

# Page: Support Libraries and Utilities

# Support Libraries and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [include/Zydis/Defines.h](include/Zydis/Defines.h)
- [include/Zydis/Generated/EnumRegister.h](include/Zydis/Generated/EnumRegister.h)
- [include/Zydis/Internal/String.h](include/Zydis/Internal/String.h)
- [include/Zydis/Mnemonic.h](include/Zydis/Mnemonic.h)
- [include/Zydis/Register.h](include/Zydis/Register.h)
- [include/Zydis/ShortString.h](include/Zydis/ShortString.h)
- [include/Zydis/Utils.h](include/Zydis/Utils.h)
- [resources/VersionInfo.rc](resources/VersionInfo.rc)
- [src/Generated/EnumRegister.inc](src/Generated/EnumRegister.inc)
- [src/Generated/RegisterLookup.inc](src/Generated/RegisterLookup.inc)
- [src/Register.c](src/Register.c)
- [src/String.c](src/String.c)
- [src/Utils.c](src/Utils.c)

</details>



This document provides an overview of the support libraries and auxiliary utility functions that complement the main Zydis disassembler and code generation capabilities. These components provide essential services for the core decoder, encoder, and formatter components while also offering valuable functionality for consumers of the Zydis library.

For information about the core library architecture, see [Architecture Overview](#2). For details about the primary Zycore dependency, see [Zycore Dependency](#3.1).

## Overview of Support Components

Zydis includes several utility components that provide critical functionality for working with x86/x86-64 architecture concepts:

```mermaid
graph TD
    subgraph "Support Libraries and Utilities"
        direction LR
        
        Register["Register Utilities<br/>Register information system"]
        Address["Address Utilities<br/>Address calculation"]
        String["String Utilities<br/>Efficient string operations"]
        
        Register -.-> Constants["Register Constants<br/>Types, classes, and names"]
        Register -.-> RegFunctions["Register Functions<br/>Information retrieval"]
        
        Address -.-> AbsAddress["Absolute Address Calculation<br/>Calculate jump targets and memory addresses"]
        Address -.-> ContextAddress["Context-Aware Address Calculation<br/>Uses register values"]
        
        String -.-> ShortString["ShortString<br/>Compact string storage"]
        String -.-> StrFormat["String Formatting<br/>Number formatting utilities"]
    end
    
    Constants --> RegFunctions
    AbsAddress --> ContextAddress
    ShortString --> StrFormat
```

Sources: [include/Zydis/Register.h:1-337](). [include/Zydis/Utils.h:1-111](). [include/Zydis/ShortString.h:1-93]().

## Register Utilities

The Register utilities provide comprehensive information about processor registers in the x86/x86-64 architecture.

### Register Information System

The Register module enables querying detailed information about CPU registers, including their classification, size, relationships, and textual representations.

```mermaid
classDiagram
    class ZydisRegister {
        ZYDIS_REGISTER_NONE
        ZYDIS_REGISTER_AL
        ZYDIS_REGISTER_CL
        ...
        ZYDIS_REGISTER_ZMM31
        ZYDIS_REGISTER_K0
        ...
    }
    
    class ZydisRegisterClass {
        ZYDIS_REGCLASS_INVALID
        ZYDIS_REGCLASS_GPR8
        ZYDIS_REGCLASS_GPR16
        ZYDIS_REGCLASS_GPR32
        ZYDIS_REGCLASS_GPR64
        ZYDIS_REGCLASS_X87
        ZYDIS_REGCLASS_MMX
        ZYDIS_REGCLASS_XMM
        ZYDIS_REGCLASS_YMM
        ZYDIS_REGCLASS_ZMM
        ...
    }
    
    class ZydisRegisterContext {
        ZyanU64 values[ZYDIS_REGISTER_MAX_VALUE + 1]
    }
    
    ZydisRegister --|> ZydisRegisterClass : classified into
    ZydisRegister --o ZydisRegisterContext : stored in
```

Sources: [include/Zydis/Register.h:48-196](). [include/Zydis/Register.h:210-220](). [include/Zydis/Generated/EnumRegister.h:1-322]().

### Key Register Functions

The Register module provides several functions for working with register information:

| Function | Description |
|----------|-------------|
| `ZydisRegisterEncode` | Returns a register value based on class and ID |
| `ZydisRegisterGetId` | Gets the numeric ID of a register within its class |
| `ZydisRegisterGetClass` | Returns the register class for a given register |
| `ZydisRegisterGetWidth` | Gets the bit width of a register in the current mode |
| `ZydisRegisterGetLargestEnclosing` | Gets the largest register that encloses the given register |
| `ZydisRegisterGetString` | Returns the textual representation of a register |
| `ZydisRegisterClassGetWidth` | Gets the bit width of an entire register class |

Sources: [src/Register.c:97-297](). [include/Zydis/Register.h:246-296]().

### Implementation Details

The register information system utilizes several generated lookup tables to efficiently map between register enumerations, classes, and properties:

1. `STR_REGISTERS` - Contains string representations of all registers
2. `REG_LOOKUP` - Maps registers to their classes, IDs, and bit widths
3. `REG_CLASS_LOOKUP` - Contains information about register classes

This design allows for high-performance register information retrieval without complex conditional logic.

Sources: [src/Generated/EnumRegister.inc:1-290](). [src/Register.c:62-87](). [src/Generated/RegisterLookup.inc:1-270]().

## Address Calculation Utilities

The address calculation utilities provide functions to compute effective addresses for jump targets and memory operands.

### Absolute Address Calculation

The address calculation utilities allow you to determine the target address for:

- Jump and call instructions with relative addresses
- RIP/EIP-relative memory operands
- Absolute memory addresses with potential truncation based on address width

```mermaid
flowchart LR
    subgraph "Address Calculation"
        direction TB
        Instruction["ZydisDecodedInstruction"] --> |"Input"| Calculator["ZydisCalcAbsoluteAddress()"]
        Operand["ZydisDecodedOperand"] --> |"Input"| Calculator
        RuntimeAddr["Runtime Address"] --> |"Input"| Calculator
        Calculator --> |"Output"| TargetAddr["Target Address"]
    end
    
    subgraph "Example Scenarios"
        direction TB
        JMP["JMP rel32<br/>JMP +0x1234"] -.-> |"Relative instruction"| Calculator
        RIPRelative["MOV RAX, [RIP+0x1000]"] -.-> |"RIP-relative memory"| Calculator
        AbsoluteAddr["MOV RAX, [0x12345678]"] -.-> |"Absolute memory"| Calculator
    end
```

Sources: [src/Utils.c:41-122](). [include/Zydis/Utils.h:56-76]().

### Register Context-based Address Calculation

For more advanced scenarios, Zydis provides an extended version of the address calculation function that takes register values into account:

```mermaid
flowchart LR
    Instruction["ZydisDecodedInstruction"] --> |"Input"| ExtendedCalc["ZydisCalcAbsoluteAddressEx()"]
    Operand["ZydisDecodedOperand"] --> |"Input"| ExtendedCalc
    RuntimeAddr["Runtime Address"] --> |"Input"| ExtendedCalc
    RegContext["ZydisRegisterContext"] --> |"Input"| ExtendedCalc
    ExtendedCalc --> |"Output"| TargetAddr["Target Address"]
    
    Register["Register Access<br/>e.g., [RAX+RCX*4+0x10]"] -.-> ExtendedCalc
```

This is particularly useful for:
- Memory operands with base and index registers (e.g., `[RAX+RCX*4+0x10]`)
- Gather/scatter operations
- AGEN/MIB memory operands

Sources: [src/Utils.c:124-182](). [include/Zydis/Utils.h:94-97]().

## String Utilities

Zydis includes specialized string utilities optimized for working with assembly text representations.

### ShortString Type

The `ZydisShortString` struct provides a compact way to store strings in constant tables:

```mermaid
classDiagram
    class ZydisShortString {
        const char* data
        ZyanU8 size
    }
    
    class ZYDIS_MAKE_SHORTSTRING {
        Macro to create ShortString constants
    }
    
    ZYDIS_MAKE_SHORTSTRING ..> ZydisShortString : creates
```

This structure is particularly important for storing register names, mnemonic names, and other constant string data in the most memory-efficient way.

Sources: [include/Zydis/ShortString.h:59-69](). [include/Zydis/ShortString.h:84-85]().

### String Formatting Utilities

Zydis provides highly optimized string formatting functions for numeric conversions:

| Function | Description |
|----------|-------------|
| `ZydisStringAppendDecU` | Format unsigned integer to decimal |
| `ZydisStringAppendDecS` | Format signed integer to decimal |
| `ZydisStringAppendHexU` | Format unsigned integer to hexadecimal |
| `ZydisStringAppendHexS` | Format signed integer to hexadecimal |

These functions are designed for performance, using lookup tables and optimized algorithms rather than the standard library's formatting functions.

Sources: [src/String.c:46-56](). [src/String.c:113-305](). [include/Zydis/Internal/String.h:343-460]().

## Integration with Core Components

The support libraries and utilities are used extensively throughout the main Zydis components:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder"]
        Encoder["Encoder"]
        Formatter["Formatter"]
    end
    
    subgraph "Support Libraries & Utilities"
        RegisterUtils["Register Utilities"]
        AddressUtils["Address Utilities"]
        StringUtils["String Utilities"]
    end
    
    Decoder --> RegisterUtils
    Decoder --> AddressUtils
    
    Encoder --> RegisterUtils
    
    Formatter --> RegisterUtils
    Formatter --> StringUtils
    Formatter --> AddressUtils
    
    User["Library User"] --> AddressUtils
    User --> RegisterUtils
```

Key integration points include:
- The Formatter heavily relies on the string utilities for efficient text generation
- Register utilities are used across all components for register information
- Address calculation is used in the Decoder for resolving relative addresses and by library consumers

Sources: [include/Zydis/Utils.h:31-110](). [include/Zydis/Register.h:31-336](). [src/String.c:317-372]().

## Exported API Interface

Zydis carefully manages the exported API of these utility functions:

```mermaid
flowchart TB
    subgraph "Public API (ZYDIS_EXPORT)"
        register["ZydisRegisterXxx() functions<br/>Register information"]
        address["ZydisCalcAbsoluteAddress()<br/>ZydisCalcAbsoluteAddressEx()"]
    end
    
    subgraph "Internal Implementation"
        regImpl["Register implementation"]
        addrImpl["Address calculation implementation"]
        stringImpl["String utilities implementation"]
    end
    
    regImpl --> register
    addrImpl --> address
    stringImpl -.- |"Not directly exported"| Public
    
    Public["Public API"] --> register
    Public --> address
```

The `ZYDIS_EXPORT` macro is used to control which functions are exposed in the library's public interface, handling different build configurations including static builds and shared libraries.

Sources: [include/Zydis/Defines.h:59-69](). [include/Zydis/Register.h:247-323](). [include/Zydis/Utils.h:75-97]().

## Utility Design Principles

The support libraries and utilities in Zydis follow several key design principles:

1. **Performance-oriented**: Optimized for low overhead with techniques like lookup tables
2. **No dynamic allocation**: Utilities avoid dynamic memory allocation for better predictability
3. **Minimal dependencies**: Only rely on Zycore for foundational types and macros
4. **Architecture-aware**: Designed to handle x86/x86-64 architecture details correctly
5. **Configurable export**: API is carefully managed through export macros

These principles enable Zydis to maintain its position as a high-performance disassembler while providing a clean and usable interface for developers.

Sources: [src/String.c:67-154](). [src/Register.c:42-60](). [include/Zydis/Defines.h:35-74]().

---

# Page: Zycore Dependency

# Zycore Dependency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [include/Zydis/Internal/String.h](include/Zydis/Internal/String.h)
- [include/Zydis/ShortString.h](include/Zydis/ShortString.h)
- [resources/VersionInfo.rc](resources/VersionInfo.rc)
- [src/String.c](src/String.c)

</details>



## Overview

Zycore is a lightweight utility library that serves as the foundational dependency for the Zydis disassembler. It provides essential low-level functionality such as memory management, string handling, data structures, and error management that enables Zydis to focus on its core disassembly tasks without reimplementing these common utilities.

This document explains the role of Zycore within the Zydis architecture, its key components, and how it integrates with the Zydis codebase.

Sources: [include/Zydis/Internal/String.h:43-50]()

## Relationship to Zydis

Zycore serves as the base layer in the Zydis architecture, providing fundamental utilities upon which the Zydis core components are built.

```mermaid
flowchart TD
    subgraph "Dependency Structure"
        direction TB
        Zycore["Zycore\nUtility Library"]
        ZydisCore["Zydis Core Components"]
        Decoder["Decoder"]
        Encoder["Encoder"]
        Formatter["Formatter"]
        
        Zycore --> ZydisCore
        ZydisCore --> Decoder
        ZydisCore --> Encoder
        ZydisCore --> Formatter
    end
```

Zydis only depends on Zycore, keeping external dependencies minimal. This design choice ensures that Zydis remains lightweight and easy to integrate into other projects.

Sources: [include/Zydis/Internal/String.h:43-50]()

## Key Components

Zycore provides several core components that are utilized throughout the Zydis codebase:

```mermaid
flowchart LR
    subgraph "Zycore Components"
        direction TB
        Zycore["Zycore Library"]
        
        Zycore --> Types["Types\nBasic type definitions"]
        Zycore --> String["String\nString manipulation"]
        Zycore --> Vector["Vector\nDynamic arrays"]
        Zycore --> Status["Status\nError handling"]
        Zycore --> LibC["LibC\nStandard library abstractions"]
        Zycore --> Format["Format\nText formatting"]
        Zycore --> Defines["Defines\nCommon macros"]
    end
```

### Types

Provides standardized type definitions (like `ZyanU8`, `ZyanU32`, `ZyanU64`, `ZyanUSize`, etc.) that ensure consistent data types across different platforms.

Sources: [include/Zydis/Internal/String.h:45](), [src/String.c:74-76]()

### String

Offers a comprehensive string handling system with the `ZyanString` type, providing functionality for string manipulation without the need for dynamic memory allocation, which is particularly useful for a non-malloc'ing library like Zydis.

Sources: [include/Zydis/Internal/String.h:44](), [src/String.c:27]()

### Vector

Implements dynamic array functionality through the `ZyanVector` type, which is used in Zydis for storing collections of data, such as string data in the `ZyanString` implementation.

Sources: [include/Zydis/Internal/String.h:50](), [src/String.c:91-95]()

### Status

Defines a standardized error handling system with status codes (like `ZYAN_STATUS_SUCCESS`, `ZYAN_STATUS_INSUFFICIENT_BUFFER_SIZE`) that are used throughout the Zydis codebase for consistent error reporting.

Sources: [include/Zydis/Internal/String.h:49](), [src/String.c:94-95]()

### LibC

Provides wrappers and abstractions for standard C library functions, ensuring consistent behavior across different platforms and compiler implementations.

Sources: [include/Zydis/Internal/String.h:43]()

### Format

Contains utilities for text formatting, particularly for converting between different data representations, such as numbers to strings.

Sources: [include/Zydis/Internal/String.h:46]()

### Defines

Includes common macro definitions used throughout the codebase for various purposes, from assertion handling to platform-specific optimizations.

Sources: [include/Zydis/Internal/String.h:48](), [src/String.c:37-40]()

## Usage Patterns in Zydis

Zycore's components are heavily used throughout Zydis in several common patterns:

### String Handling

Zydis extends Zycore's string functionality with specialized implementations for disassembler needs:

```mermaid
flowchart TD
    subgraph "String Handling"
        ZycoreString["Zycore::ZyanString\nBase string implementation"]
        ZydisString["Zydis Internal String\nOptimized string functions"]
        ZydisShortString["ZydisShortString\nCompact immutable strings"]
        
        ZycoreString --> ZydisString
        ZydisString --> StringAppendFunctions["String Append Functions\n- ZydisStringAppend\n- ZydisStringAppendCase\n- ZydisStringAppendDecU\n- ZydisStringAppendHexU"]
        ZydisShortString --> LookupTables["Used in generated lookup tables"]
    end
```

The `ZydisShortString` structure is specifically designed to be storage-efficient for use in generated tables:

| Component | Purpose |
|-----------|---------|
| `data` | Pointer to null-terminated string data |
| `size` | Length of the string (without null terminator) |

Sources: [include/Zydis/ShortString.h:59-69](), [include/Zydis/Internal/String.h:132-150](), [src/String.c:317-340]()

### Error Handling

Zydis uses Zycore's status codes and error handling mechanisms throughout the codebase:

```mermaid
flowchart LR
    subgraph "Error Handling"
        ZycoreStatus["Zycore::ZyanStatus\nStatus code type"]
        StatusCodes["Common Status Codes\n- ZYAN_STATUS_SUCCESS\n- ZYAN_STATUS_INSUFFICIENT_BUFFER_SIZE"]
        ErrorHandling["Error Handling Pattern\nZYAN_CHECK macro"]
        
        ZycoreStatus --> StatusCodes
        StatusCodes --> ErrorHandling
        ErrorHandling --> FunctionReturns["Return status codes\nfrom functions"]
    end
```

Sources: [src/String.c:94-95](), [include/Zydis/Internal/String.h:131-150]()

### Memory Management

Zydis is designed to be a non-malloc'ing library, and it uses Zycore's memory management facilities to achieve this:

```mermaid
flowchart TD
    subgraph "Memory Management"
        ZycoreVector["Zycore::ZyanVector\nBase vector implementation"]
        FixedBuffers["Fixed-size buffers\nNo dynamic allocation"]
        StringBuffers["String buffers with\npre-allocated capacity"]
        
        ZycoreVector --> FixedBuffers
        FixedBuffers --> StringBuffers
        StringBuffers --> SafetyChecks["Buffer size checks\nto prevent overflows"]
    end
```

Sources: [include/Zydis/Internal/String.h:36-38](), [src/String.c:91-95]()

## Platform Compatibility

Zycore provides abstraction layers to ensure Zydis works consistently across different platforms:

```mermaid
flowchart TD
    subgraph "Platform Compatibility"
        ZycoreDefines["Zycore::Defines\nPlatform detection macros"]
        PlatformSpecific["Platform-specific code paths"]
        
        ZycoreDefines --> PlatformSpecific
        PlatformSpecific --> X86["x86"]
        PlatformSpecific --> X64["x64"]
        PlatformSpecific --> ARM["ARM"]
        PlatformSpecific --> Others["Other platforms"]
    end
```

The codebase includes conditional compilation blocks for different architectures:

Sources: [src/String.c:68](), [src/String.c:160](), [src/String.c:325-333]()

## Integration and Usage

To use Zydis with its Zycore dependency, the build system automatically handles the inclusion of Zycore. Since Zycore is a fundamental dependency, it's always included when building Zydis.

| Integration Method | How Zycore is Included |
|--------------------|------------------------|
| CMake | Automatically includes and builds Zycore |
| Visual Studio | Project references include Zycore |
| Amalgamated Distribution | Zycore code is included in the single-file distribution |

For more information about the build system and integration options, see [Build System and Integration](#4).

Sources: [resources/VersionInfo.rc:46-52]()

## Conclusion

Zycore is a critical dependency for Zydis, providing the foundational utilities that enable Zydis to be efficient, portable, and easy to use. Understanding Zycore's components and how they're used in Zydis is essential for working with the Zydis codebase, especially when extending or modifying its functionality.

The design choice to have a single, lightweight dependency helps keep Zydis portable and maintainable while still providing all the necessary low-level functionality required for a high-performance disassembler.

---

# Page: Register and Address Utilities

# Register and Address Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/Zydis/Generated/EnumRegister.h](include/Zydis/Generated/EnumRegister.h)
- [include/Zydis/MetaInfo.h](include/Zydis/MetaInfo.h)
- [include/Zydis/Mnemonic.h](include/Zydis/Mnemonic.h)
- [include/Zydis/Register.h](include/Zydis/Register.h)
- [include/Zydis/Utils.h](include/Zydis/Utils.h)
- [src/Generated/EnumRegister.inc](src/Generated/EnumRegister.inc)
- [src/Generated/RegisterLookup.inc](src/Generated/RegisterLookup.inc)
- [src/MetaInfo.c](src/MetaInfo.c)
- [src/Mnemonic.c](src/Mnemonic.c)
- [src/Register.c](src/Register.c)
- [src/Utils.c](src/Utils.c)

</details>



This page documents the register information system and address calculation utilities in Zydis. These components provide essential functionality for querying metadata about CPU registers and performing address calculations, which are critical operations for disassembly, code analysis, and emulation tasks.

## Overview

The register and address utilities fulfill two primary functions in Zydis:

1. **Register Information System**: Provides comprehensive metadata about x86/x86-64 CPU registers, including their classification, encoding/decoding, and properties.

2. **Address Calculation Utilities**: Offers functions to calculate absolute memory addresses from various addressing modes in x86 instructions.

These utilities support the core [Decoder](#2.1) and [Formatter](#2.3) components by providing essential information about registers and addresses used in instructions.

```mermaid
graph TD
    subgraph "Register and Address Utilities"
        direction LR
        RegInfo["Register Information\nSystem"]
        AddrCalc["Address Calculation\nUtilities"]
    end
    
    subgraph "Register Properties"
        Classes["Register Classes"]
        Widths["Register Widths"]
        Strings["Register Names"]
        RegLookup["Register Lookup Tables"]
    end
    
    subgraph "Address Calculation"
        AbsAddr["Absolute Address\nCalculation"]
        RelAddr["Relative Address\nHandling"]
        RIPRel["RIP-Relative\nAddressing"]
        RegCtx["Register Context\nHandling"]
    end
    
    subgraph "Zydis Components"
        Decoder["Decoder"]
        Formatter["Formatter"]
        Encoder["Encoder"]
    end
    
    RegInfo --> Classes
    RegInfo --> Widths
    RegInfo --> Strings
    RegInfo --> RegLookup
    
    AddrCalc --> AbsAddr
    AddrCalc --> RelAddr
    AddrCalc --> RIPRel
    AddrCalc --> RegCtx
    
    RegInfo --> Decoder
    RegInfo --> Formatter
    RegInfo --> Encoder
    
    AddrCalc --> Decoder
    AddrCalc --> Encoder
    
    Classes -.-> RegLookup
    Widths -.-> RegLookup
```

Sources: [include/Zydis/Register.h](), [include/Zydis/Utils.h](), [src/Register.c](), [src/Utils.c]()

## Register Information System

The register information system provides detailed metadata about CPU registers and allows various types of lookups and conversions. This system is critical for the Zydis disassembler to properly decode and format registers used in instructions.

### Register Classification

Zydis organizes registers into several hierarchical categories:

```mermaid
graph TD
    Root["All Registers"]
    
    GPR["General Purpose\nRegisters"]
    VR["Vector Registers"]
    Ctrl["Control Registers"]
    Seg["Segment Registers"]
    FP["Floating Point"]
    DbgTst["Debug & Test"]
    Flg["Flags"]
    
    GPR8["8-bit GPRs\n(AL, BL, etc.)"]
    GPR16["16-bit GPRs\n(AX, BX, etc.)"]
    GPR32["32-bit GPRs\n(EAX, EBX, etc.)"]
    GPR64["64-bit GPRs\n(RAX, RBX, etc.)"]
    
    XMM["XMM Registers\n(128-bit)"]
    YMM["YMM Registers\n(256-bit)"]
    ZMM["ZMM Registers\n(512-bit)"]
    
    FPU["x87 FPU\n(ST0-ST7)"]
    MMX["MMX Registers\n(MM0-MM7)"]
    TMM["Matrix Registers\n(TMM0-TMM7)"]
    
    CR["Control Registers\n(CR0-CR15)"]
    DR["Debug Registers\n(DR0-DR15)"]
    TR["Test Registers\n(TR0-TR7)"]
    
    Mask["Mask Registers\n(K0-K7)"]
    Bound["Bound Registers\n(BND0-BND3)"]
    
    Root --> GPR
    Root --> VR
    Root --> FP
    Root --> Ctrl
    Root --> DbgTst
    Root --> Seg
    Root --> Flg
    
    GPR --> GPR8
    GPR --> GPR16
    GPR --> GPR32
    GPR --> GPR64
    
    VR --> XMM
    VR --> YMM
    VR --> ZMM
    
    FP --> FPU
    FP --> MMX
    FP --> TMM
    
    Ctrl --> CR
    
    DbgTst --> DR
    DbgTst --> TR
    
    VR --> Mask
    VR --> Bound
```

Sources: [include/Zydis/Register.h:108-196](), [src/Register.c:87-88]()

### Register Data Structure

The register system uses several key data structures to store and retrieve information:

1. **Register Enumerations**: Define all possible CPU registers (`ZydisRegister` enum)
2. **Register Classes**: Categorize registers by type and size (`ZydisRegisterClass` enum)
3. **Register Lookup Tables**: Map between registers and their properties

The information about registers is stored in lookup tables:

```mermaid
classDiagram
    class ZydisRegister {
        ZYDIS_REGISTER_NONE
        ZYDIS_REGISTER_AL
        ZYDIS_REGISTER_CL
        ...
        ZYDIS_REGISTER_ZMM31
        ZYDIS_REGISTER_TMM7
        ...
    }
    
    class ZydisRegisterClass {
        ZYDIS_REGCLASS_INVALID
        ZYDIS_REGCLASS_GPR8
        ZYDIS_REGCLASS_GPR16
        ZYDIS_REGCLASS_GPR32
        ZYDIS_REGCLASS_GPR64
        ZYDIS_REGCLASS_X87
        ZYDIS_REGCLASS_MMX
        ZYDIS_REGCLASS_XMM
        ZYDIS_REGCLASS_YMM
        ZYDIS_REGCLASS_ZMM
        ...
    }
    
    class ZydisRegisterLookupItem {
        ZydisRegisterClass class
        ZyanI8 id
        ZydisRegisterWidth width
        ZydisRegisterWidth width64
    }
    
    class ZydisRegisterClassLookupItem {
        ZydisRegister lo
        ZydisRegister hi
        ZydisRegisterWidth width
        ZydisRegisterWidth width64
    }
    
    class ZydisRegisterContext {
        ZyanU64 values[ZYDIS_REGISTER_MAX_VALUE + 1]
    }
    
    ZydisRegister -- ZydisRegisterLookupItem : "mapped in REG_LOOKUP"
    ZydisRegisterClass -- ZydisRegisterClassLookupItem : "mapped in REG_CLASS_LOOKUP"
    ZydisRegisterContext -- ZydisRegister : "stores values for registers"
```

Sources: [include/Zydis/Register.h:47-220](), [src/Register.c:38-86](), [src/Generated/RegisterLookup.inc]()

### Key Register Functions

The register information system provides the following main functions:

| Function | Description | Source File |
|----------|-------------|-------------|
| `ZydisRegisterEncode` | Creates a register value from class and ID | [src/Register.c:97-118]() |
| `ZydisRegisterGetId` | Gets the ID of a register within its class | [src/Register.c:120-128]() |
| `ZydisRegisterGetClass` | Gets the class of a register | [src/Register.c:130-138]() |
| `ZydisRegisterGetWidth` | Gets the width of a register in bits | [src/Register.c:140-150]() |
| `ZydisRegisterGetLargestEnclosing` | Gets the largest register that contains the given register | [src/Register.c:152-260]() |
| `ZydisRegisterGetString` | Gets the string representation of a register | [src/Register.c:262-270]() |
| `ZydisRegisterClassGetWidth` | Gets the width of a register class | [src/Register.c:286-297]() |

Sources: [include/Zydis/Register.h:234-323](), [src/Register.c:97-297]()

## Address Calculation Utilities

The address calculation utilities handle the translation of instruction operands to effective memory addresses. This includes calculating absolute addresses from relative offsets and handling complex addressing modes.

### Address Calculation Flow

The address calculation process handles multiple addressing scenarios common in x86 architecture:

```mermaid
flowchart TD
    subgraph "Input"
        Instr["Instruction"]
        Op["Operand"]
        RtAddr["Runtime Address"]
        RegCtx["Optional Register\nContext"]
    end
    
    subgraph "Address Types"
        RelImm["Relative Immediate\n(JMP, CALL)"]
        RIPRel["RIP-Relative\n(MOV RAX, [RIP+offset])"]
        AbsDisp["Absolute Displacement\n(MOV RAX, [0x12345678])"]
        BaseIdx["Base+Index+Scale+Disp\n(MOV RAX, [RBX+RCX*4+0x10])"]
    end
    
    subgraph "Processing"
        CheckType["Check Address Type"]
        Simple["Simple Address\nCalculation"]
        Complex["Complex Address\nCalculation with\nRegister Context"]
        MachineMode["Apply Machine\nMode Truncation"]
    end
    
    subgraph "Output"
        AbsAddr["Absolute Address"]
    end
    
    Instr --> CheckType
    Op --> CheckType
    RtAddr --> Simple
    RtAddr --> Complex
    RegCtx --> Complex
    
    CheckType --> RelImm
    CheckType --> RIPRel
    CheckType --> AbsDisp
    CheckType --> BaseIdx
    
    RelImm --> Simple
    RIPRel --> Simple
    AbsDisp --> Simple
    BaseIdx --> Complex
    
    Simple --> MachineMode
    Complex --> MachineMode
    
    MachineMode --> AbsAddr
```

Sources: [src/Utils.c:38-182](), [include/Zydis/Utils.h:56-97]()

### Address Calculation Functions

Zydis provides two main functions for address calculations:

1. **`ZydisCalcAbsoluteAddress`** - Basic address calculation for:
   - Immediate operands with relative addresses (JMP, CALL)
   - Memory operands with RIP/EIP-relative addressing
   - Memory operands with absolute addresses

2. **`ZydisCalcAbsoluteAddressEx`** - Extended address calculation that:
   - Takes a register context with current CPU register values
   - Supports complex addressing modes (base + index*scale + disp)
   - Handles memory operands that depend on register values

The calculation logic handles machine mode differences (16/32/64-bit) and properly truncates addresses according to the address width.

Sources: [src/Utils.c:41-122](), [src/Utils.c:124-182](), [include/Zydis/Utils.h:74-97]()

## Register Context

The `ZydisRegisterContext` structure enables address calculations that depend on runtime register values:

```c
typedef struct ZydisRegisterContext_
{
    ZyanU64 values[ZYDIS_REGISTER_MAX_VALUE + 1];
} ZydisRegisterContext;
```

This array stores the values of all registers, indexed by their corresponding `ZydisRegister` enum values, allowing you to calculate addresses for memory operands that use registers as part of their addressing mode.

### Register Context Usage Example

When using extended address calculation with register contexts:

1. Create and populate a `ZydisRegisterContext` with current register values
2. Call `ZydisCalcAbsoluteAddressEx` with the register context
3. Get the absolute address that incorporates the register values

This is particularly useful for:
- Dynamic analysis
- Debuggers
- Emulators
- Any tool that needs to resolve memory references

Sources: [include/Zydis/Register.h:210-220](), [include/Zydis/Utils.h:94-97](), [src/Utils.c:124-182]()

## Integration with Zydis Components

The register and address utilities integrate with other Zydis components as follows:

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder"]
        Encoder["Encoder"]
        Formatter["Formatter"]
    end
    
    subgraph "Register and Address Utilities"
        RegInfo["Register Information\nSystem"]
        AddrCalc["Address Calculation\nUtilities"]
    end
    
    subgraph "Supporting Components"
        RegContext["Register Context"]
        RegEnum["Register Enumerations"]
        RegClass["Register Classes"]
        RegLookup["Register Lookup Tables"]
    end
    
    Decoder --> RegInfo
    Decoder --> RegEnum
    Decoder --> RegClass
    
    Encoder --> RegInfo
    Encoder --> RegEnum
    Encoder --> RegClass
    
    Formatter --> RegInfo
    Formatter --> AddrCalc
    
    RegInfo --> RegLookup
    RegInfo --> RegEnum
    RegInfo --> RegClass
    
    AddrCalc --> RegContext
    AddrCalc --> RegInfo
    
    style RegInfo fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AddrCalc fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [include/Zydis/Register.h](), [include/Zydis/Utils.h](), [src/Register.c](), [src/Utils.c]()

## Common Use Cases

### Register Information Retrieval

Register information is commonly used for:

1. **Register Name Formatting** - Getting human-readable register names for disassembly output
2. **Register Property Analysis** - Determining register width, class, and relationships
3. **Register Set Enumeration** - Iterating through registers of a specific class
4. **Register Conversion** - Converting between different sizes of the same logical register (e.g., RAX → EAX → AX → AL)

### Address Calculation

Address calculation is essential for:

1. **Disassembly with Addresses** - Displaying absolute target addresses for branch instructions
2. **Control Flow Analysis** - Determining branch targets for control flow graph construction
3. **Code Navigation** - Allowing navigation to jump/call targets in disassembly viewers
4. **Memory Operand Resolution** - Resolving memory operands for debuggers or emulators
5. **RIP-Relative Resolution** - Converting RIP-relative references to absolute addresses

## Special Addressing Cases

The address calculation utilities handle several special cases:

1. **16-bit Address Truncation** - 16-bit addresses are properly truncated to 0xFFFF
2. **32-bit Address Truncation** - 32-bit addresses are properly truncated to 0xFFFFFFFF  
3. **64-bit Addresses** - Full 64-bit addresses are supported in 64-bit mode
4. **XBEGIN Exception** - Special handling for XBEGIN instruction which has unique address behavior
5. **Signed Overflow Handling** - Properly handles signed integer overflow for address wrapping

Sources: [src/Utils.c:38-122]()

## Related Components

- For instruction decoding details, see [Decoder](#2.1)
- For instruction encoding, see [Encoder](#2.2)
- For instruction formatting, see [Formatter](#2.3)
- For general utility library information, see [Zycore Dependency](#3.1)

---

# Page: Build System and Integration

# Build System and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [Doxyfile.meson.in](Doxyfile.meson.in)
- [Makefile](Makefile)
- [assets/amalgamate.py](assets/amalgamate.py)
- [assets/version-bump-checklist.txt](assets/version-bump-checklist.txt)
- [dependencies/zycore.wrap](dependencies/zycore.wrap)
- [examples/meson.build](examples/meson.build)
- [files.dox](files.dox)
- [include/Zydis/Zydis.h](include/Zydis/Zydis.h)
- [man/meson.build](man/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [msvc/dependencies/zycore/Zycore.vcxproj](msvc/dependencies/zycore/Zycore.vcxproj)
- [msvc/examples/ZydisPerfTest.vcxproj](msvc/examples/ZydisPerfTest.vcxproj)
- [msvc/examples/ZydisWinKernel.vcxproj](msvc/examples/ZydisWinKernel.vcxproj)
- [msvc/tools/ZydisDisasm.vcxproj](msvc/tools/ZydisDisasm.vcxproj)
- [msvc/tools/ZydisInfo.vcxproj](msvc/tools/ZydisInfo.vcxproj)
- [msvc/zydis/Zydis.vcxproj](msvc/zydis/Zydis.vcxproj)
- [src/Zydis.c](src/Zydis.c)

</details>



This document provides a comprehensive guide to building, configuring, and integrating the Zydis library into your projects. It covers the available build systems, configuration options, integration methods, and distribution formats.

For information about using the Zydis API after integration, refer to other wiki pages such as [Architecture Overview](#2) and [Decoder](#2.1).

## Supported Build Systems

Zydis offers multiple build systems to accommodate different development environments and platforms.

```mermaid
flowchart TD
    subgraph "Primary Build Systems"
        direction LR
        CMake["CMake\nMain build system"]
        MSBuild["Visual Studio/MSBuild\nWindows-specific build"]
        Meson["Meson\nAlternative build system"]
    end
    
    subgraph "Helper Systems"
        Makefile["Makefile\nSimple wrapper for CMake"]
        Amalgamation["Amalgamation\nSingle file distribution"]
    end
    
    CMake --> BuildLibrary["Static/Shared\nLibrary Build"]
    CMake --> BuildExamples["Example\nApplications"]
    CMake --> BuildTools["Command-line\nTools"]
    CMake --> BuildDocs["Documentation\n(Doxygen/Man pages)"]
    
    MSBuild --> VSLibrary["Static/Shared\nLibrary Build"]
    MSBuild --> VSKernel["Kernel Mode\nLibrary Build"]
    MSBuild --> VSExamples["Example\nApplications"]
    MSBuild --> VSTools["Command-line\nTools"]
    
    Meson --> MesonLibrary["Static/Shared\nLibrary Build"] 
    Meson --> MesonExamples["Example\nApplications"]
    Meson --> MesonTools["Command-line\nTools"]
    Meson --> MesonDocs["Documentation\n(Doxygen/Man pages)"]
    
    Makefile --> CMake
    
    Amalgamation --> AmalgamatedLib["Single Header/Source\nDistribution"]
```

Sources: [CMakeLists.txt:1-562](), [.github/workflows/main.yml:1-170](), [Makefile:1-43](), [msvc/zydis/Zydis.vcxproj:1-565](), [assets/amalgamate.py:1-177](), [meson.build:1-340]()

## CMake Build System

CMake is the primary build system for Zydis. It requires version 3.9 or newer and supports a wide range of configuration options.

### Prerequisites

- CMake 3.9 or newer
- C compiler with C11 support
- Git (optional, for automatically cloning submodules)

### Basic Build Process

```mermaid
flowchart TD
    Clone["Clone Repository"] --> ConfigureCMake["Configure with CMake\n(cmake -B build)"]
    ConfigureCMake --> BuildProject["Build Project\n(cmake --build build)"]
    BuildProject --> InstallLibrary["Install Library\n(cmake --install build)"]
    
    subgraph "Dependency Resolution"
        CheckZycore["Check for Zycore"]
        CheckZycore -->|"Found in specified path"| UseLocalZycore["Use Zycore from path"]
        CheckZycore -->|"Found as system library"| UseSystemZycore["Use system Zycore"]
        CheckZycore -->|"Not found, but git available"| CloneZycore["Clone Zycore submodule"]
        CheckZycore -->|"Not found, no git"| Error["Error: Zycore not found"]
    end
    
    ConfigureCMake --> CheckZycore
```

Sources: [CMakeLists.txt:83-141]()

### Configuration Options

Zydis offers many configuration options to customize the build according to your needs:

| Option | Default | Description |
|--------|---------|-------------|
| `ZYDIS_MINIMAL_MODE` | OFF | Enable minimal mode (forces ZYDIS_DECODER_MODE_MINIMAL runtime option) |
| `ZYDIS_FEATURE_DECODER` | ON | Enable instruction decoding functionality |
| `ZYDIS_FEATURE_ENCODER` | ON | Enable instruction encoding functionality |
| `ZYDIS_FEATURE_FORMATTER` | ON | Enable instruction formatting functionality |
| `ZYDIS_FEATURE_AVX512` | ON | Enable support for AVX-512 instructions |
| `ZYDIS_FEATURE_KNC` | ON | Enable support for KNC instructions |
| `ZYDIS_FEATURE_SEGMENT` | ON | Enable instruction segment API |
| `ZYDIS_BUILD_SHARED_LIB` | OFF | Build shared library instead of static library |
| `ZYDIS_BUILD_EXAMPLES` | Auto | Build examples (ON if root project) |
| `ZYDIS_BUILD_TOOLS` | Auto | Build tools (ON if root project) |
| `ZYDIS_BUILD_MAN` | OFF | Build manpages for the tools (requires Ronn-NG) |
| `ZYDIS_BUILD_DOXYGEN` | Auto | Build doxygen documentation (ON if root project) |
| `ZYDIS_BUILD_TESTS` | Auto | Build tests (ON if root project) |
| `ZYAN_SYSTEM_ZYCORE` | OFF | Force using system installed Zycore library |
| `ZYAN_ZYCORE_PATH` | "./dependencies/zycore" | The path to look for Zycore |

Sources: [CMakeLists.txt:19-80]()

### Feature Dependencies and Constraints

Some features depend on others being enabled:

```mermaid
flowchart TD
    Decoder["ZYDIS_FEATURE_DECODER"] -->|"required by"| Formatter["ZYDIS_FEATURE_FORMATTER"]
    Decoder -->|"required by"| Encoder["ZYDIS_FEATURE_ENCODER"]
    AVX512["ZYDIS_FEATURE_AVX512"] -->|"required by"| Encoder
    KNC["ZYDIS_FEATURE_KNC"] -->|"required by"| Encoder
    
    FullMode["Full Mode\n(MINIMAL_MODE disabled)"] -->|"required by"| Encoder
```

Sources: [CMakeLists.txt:170-186]()

### Example Usage

To configure and build Zydis as a static library with default options:

```bash
# Clone the repository with submodules
git clone --recursive https://github.com/zyantific/zydis.git
cd zydis

# Configure the project
cmake -B build

# Build the project
cmake --build build

# Install the library
cmake --install build
```

To build a shared library with minimal feature set:

```bash
cmake -B build-minimal -DZYDIS_BUILD_SHARED_LIB=ON -DZYDIS_MINIMAL_MODE=ON -DZYDIS_FEATURE_FORMATTER=OFF -DZYDIS_FEATURE_ENCODER=OFF
cmake --build build-minimal
```

Sources: [CMakeLists.txt:143-152](), [.github/workflows/main.yml:43-48]()

## Makefile Wrapper

A convenience `Makefile` is provided as a thin wrapper around CMake commands:

| Target | Description |
|--------|-------------|
| `make` or `make build` | Build the project |
| `make configure` | Configure the project |
| `make install` | Install the library |
| `make amalgamate` | Create an amalgamated distribution |
| `make clean` | Clean the build directory |
| `make test` | Run tests |
| `make doc` | Generate documentation |
| `make clangd` | Create compilation database for clangd |

Sources: [Makefile:1-43]()

## Visual Studio / MSBuild Integration

Zydis includes Visual Studio project files for building on Windows platforms. The solution supports multiple configurations for different platforms and runtime libraries.

### Project Structure

```mermaid
flowchart LR
    ZydisVS["Zydis.sln\nVisual Studio Solution"]
    
    subgraph "Libraries"
        ZydisLib["Zydis.vcxproj\nZydis Library"]
        ZycoreLib["Zycore.vcxproj\nZycore Library"]
    end
    
    subgraph "Tools"
        ZydisInfo["ZydisInfo.vcxproj\nZydisInfo Tool"]
        ZydisDisasm["ZydisDisasm.vcxproj\nZydisDisasm Tool"]
    end
    
    subgraph "Examples"
        Examples["Various Example Projects"]
        KernelExample["ZydisWinKernel.vcxproj\nKernel Mode Example"]
    end
    
    ZydisVS --> ZydisLib
    ZydisVS --> ZycoreLib
    ZydisVS --> ZydisInfo
    ZydisVS --> ZydisDisasm
    ZydisVS --> Examples
    ZydisVS --> KernelExample
    
    ZydisLib --> ZycoreLib
    ZydisInfo --> ZydisLib
    ZydisDisasm --> ZydisLib
    Examples --> ZydisLib
    KernelExample --> ZydisLib
```

Sources: [msvc/zydis/Zydis.vcxproj:1-565](), [msvc/examples/ZydisWinKernel.vcxproj:1-279](), [msvc/tools/ZydisInfo.vcxproj:1-368](), [msvc/tools/ZydisDisasm.vcxproj:1-368](), [msvc/dependencies/zycore/Zycore.vcxproj:1-416]()

### Configuration Matrix

The Visual Studio project supports a comprehensive configuration matrix:

| Platform | Runtime Library | Library Type | Configuration Type |
|----------|----------------|--------------|-------------------|
| x86 (Win32) | MD (MultiThreadedDLL) | Static | Debug / Release |
| x86 (Win32) | MD (MultiThreadedDLL) | DLL | Debug / Release |
| x86 (Win32) | MT (MultiThreaded) | Static | Debug / Release |
| x86 (Win32) | MT (MultiThreaded) | DLL | Debug / Release |
| x86 (Win32) | Kernel | Static | Debug / Release |
| x64 | MD (MultiThreadedDLL) | Static | Debug / Release |
| x64 | MD (MultiThreadedDLL) | DLL | Debug / Release |
| x64 | MT (MultiThreaded) | Static | Debug / Release |
| x64 | MT (MultiThreaded) | DLL | Debug / Release |
| x64 | Kernel | Static | Debug / Release |

Sources: [msvc/zydis/Zydis.vcxproj:4-83]()

### Building with Visual Studio

1. Open the solution file `msvc/Zydis.sln` in Visual Studio
2. Select the desired configuration and platform
3. Build the solution

### Building with MSBuild from Command Line

```bash
# Build user-mode library for x64 with release configuration and multithreaded DLL runtime
cd msvc
msbuild Zydis.sln /m /t:Rebuild /p:Configuration="Release MD" /p:Platform=X64

# Build kernel-mode library for x64
msbuild Zydis.sln /m /t:Rebuild /p:Configuration="Release Kernel" /p:Platform=X64
```

Sources: [.github/workflows/main.yml:120-126]()

## Meson Build System

Meson is provided as an alternative build system with similar configuration options to CMake.

### Prerequisites

- Meson 1.3 or newer
- Ninja build system
- C compiler with C11 support

### Configuration Options

The Meson build system offers configuration options similar to CMake:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `minimal` | feature | disabled | Enable minimal mode |
| `decoder` | feature | auto | Enable instruction decoding functionality |
| `encoder` | feature | auto | Enable instruction encoding functionality |
| `formatter` | feature | auto | Enable instruction formatting functionality |
| `avx512` | feature | auto | Enable support for AVX-512 instructions |
| `knc` | feature | auto | Enable support for KNC instructions |
| `segment` | feature | auto | Enable instruction segment API |
| `examples` | feature | auto | Build examples |
| `tools` | feature | auto | Build tools |
| `man` | feature | auto | Build manpages for the tools |
| `doc` | feature | auto | Build doxygen documentation |
| `tests` | feature | auto | Build tests |
| `nolibc` | boolean | false | Do not use any C standard library functions |

Sources: [meson_options.txt:1-88](), [meson.build:1-340]()

### Example Usage

```bash
# Configure the project with default options
meson setup build

# Build the project
meson compile -C build

# Run tests
meson test -C build

# Install the library
meson install -C build
```

To build with specific options:

```bash
meson setup build-minimal -Dminimal=enabled -Dencoder=disabled -Davx512=disabled
meson compile -C build-minimal
```

Sources: [.github/workflows/main.yml:96-107]()

## Amalgamated Distribution

Zydis provides a script to create an amalgamated (single-file) distribution, which can simplify integration into certain projects.

### How it Works

```mermaid
flowchart TD
    amalgamate["assets/amalgamate.py Script"] --> header["Generate Single Header File\n(Zydis.h)"]
    amalgamate --> source["Generate Single Source File\n(Zydis.c)"]
    
    subgraph "Header Processing"
        processZydisH["Process Zydis/Zydis.h"]
        processZydisH --> resolveIncludes["Resolve All Includes"]
        resolveIncludes --> mergeHeaders["Merge All Headers\nRecursively"]
    end
    
    subgraph "Source Processing"
        scanSources["Scan All .c Files in src/"]
        scanSources --> mergeSourceFiles["Merge Source Files"]
        mergeSourceFiles --> replaceIncludes["Replace Includes with\nInline Content"]
    end
    
    header --> processZydisH
    source --> scanSources
```

Sources: [assets/amalgamate.py:1-177]()

### Using the Amalgamated Distribution

1. Generate the amalgamated distribution:

```bash
./assets/amalgamate.py
```

2. The output is placed in the `amalgamated-dist` directory and consists of:
   - `Zydis.h` - Single header file containing all Zydis headers
   - `Zydis.c` - Single source file containing all Zydis source code

3. To use in your project, simply include these two files:

```c
#include "Zydis.h"

// Compile Zydis.c along with your project
```

Sources: [.github/workflows/main.yml:136-141](), [assets/amalgamate.py:151-171]()

## Feature Compatibility Matrix

The following table shows which features can be combined:

| Features | Minimal Mode | Full Mode |
|----------|--------------|-----------|
| Decoder | ✓ | ✓ |
| Formatter | Limited | ✓ |
| Encoder | ✗ | ✓ |
| AVX-512 Support | Optional | Required for Encoder |
| KNC Support | Optional | Required for Encoder |
| Segment | Optional | Optional |

Sources: [CMakeLists.txt:170-208](), [include/Zydis/Zydis.h:31-64]()

## Version Management

When upgrading Zydis, several files need to be updated to reflect the new version:

| File | Location of Version Information |
|------|--------------------------------|
| `CMakeLists.txt` | `project(Zydis VERSION 4.0.0.0 LANGUAGES C)` |
| `Doxyfile` | `PROJECT_NUMBER = v4.0.0` |
| `resources/VersionInfo.rc` | Multiple locations in the file |
| `include/Zydis/Zydis.h` | `#define ZYDIS_VERSION (ZyanU64)0x0004000000000000` |
| `dependencies/zycore.wrap` | Revision should match the tagged release |
| `meson.build` | `version: '4.0.0'` |

Sources: [assets/version-bump-checklist.txt:1-8]()

## Continuous Integration

Zydis uses GitHub Actions for continuous integration, testing builds with various configurations:

- CMake builds on Windows, macOS, and Linux with different configurations
- Meson builds on Windows, macOS, and Linux with different configurations
- MSBuild builds for Windows (user-mode and kernel-mode)
- Amalgamated distribution build
- Fuzzing with different sanitizers

Sources: [.github/workflows/main.yml:1-170]()

## Integration Best Practices

### Static Library Integration

1. Add Zydis as a submodule or copy the source code to your project.
2. Add the Zydis directory to your build system.
3. Configure the desired features.
4. Link against the Zydis static library.
5. Include the necessary headers: `#include <Zydis/Zydis.h>`
6. Define `ZYDIS_STATIC_BUILD` and `ZYCORE_STATIC_BUILD` in your project.

### Dynamic Library Integration

1. Build Zydis as a shared library.
2. Install the library and headers to your system.
3. Link against the shared library.
4. Include the necessary headers: `#include <Zydis/Zydis.h>`

### Amalgamated Distribution Integration

1. Generate the amalgamated distribution using `assets/amalgamate.py`.
2. Copy `Zydis.h` and `Zydis.c` to your project.
3. Include the header: `#include "Zydis.h"`
4. Compile `Zydis.c` along with your project.

### Windows Kernel Mode Integration

1. Use the Visual Studio solution with the "Kernel" configuration.
2. Define `ZYAN_NO_LIBC` and `ZYDIS_NO_LIBC` in your project.
3. Link against the kernel-mode library.

Sources: [msvc/examples/ZydisWinKernel.vcxproj:124-148]()

## Troubleshooting Common Issues

### Missing Zycore Dependency

If you get errors about missing Zycore, ensure you:
1. Cloned the repository with `--recursive` flag, or
2. Ran `git submodule update --init --recursive`, or
3. Set `ZYAN_ZYCORE_PATH` to the correct path, or
4. Installed Zycore as a system library and set `ZYAN_SYSTEM_ZYCORE=ON`

### Incompatible Feature Combinations

Some feature combinations are incompatible. For example:
- Encoder requires Decoder, AVX512, and KNC to be enabled
- Formatter requires Decoder to be enabled

If you get errors about incompatible features, check your configuration against the feature compatibility matrix.

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile.meson.in](Doxyfile.meson.in)
- [assets/version-bump-checklist.txt](assets/version-bump-checklist.txt)
- [dependencies/zycore.wrap](dependencies/zycore.wrap)
- [examples/meson.build](examples/meson.build)
- [include/Zydis/Zydis.h](include/Zydis/Zydis.h)
- [man/meson.build](man/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [src/Zydis.c](src/Zydis.c)

</details>



This page describes how to configure and build the Zydis library using CMake, including available options, feature flags, and dependencies. For alternative build systems, see the Meson configuration or Visual Studio integration pages.

## Overview

Zydis uses CMake as its primary build system, offering fine-grained control over which features are included in the build. The CMake configuration allows you to customize:

- Which components are built (decoder, encoder, formatter)
- Which instruction set extensions are supported (AVX-512, KNC)
- Whether to build static or shared libraries
- Whether to build additional components like examples, tools, and documentation

### CMake Configuration Diagram

```mermaid
flowchart TD
    subgraph "Required"
        CMake["CMake (min 3.9)"]
        Compiler["C Compiler"]
        Zycore["Zycore Library"]
    end

    subgraph "Optional Dependencies"
        Doxygen["Doxygen\n(Documentation)"]
        Ronn["Ronn-NG\n(Man Pages)"]
        Git["Git\n(Submodule Handling)"]
        Python["Python 3\n(Tests)"]
    end

    subgraph "Feature Options"
        MinimalMode["ZYDIS_MINIMAL_MODE"]
        FeatureDecoder["ZYDIS_FEATURE_DECODER"]
        FeatureEncoder["ZYDIS_FEATURE_ENCODER"]
        FeatureFormatter["ZYDIS_FEATURE_FORMATTER"]
        FeatureAVX512["ZYDIS_FEATURE_AVX512"]
        FeatureKNC["ZYDIS_FEATURE_KNC"]
        FeatureSegment["ZYDIS_FEATURE_SEGMENT"]
    end

    subgraph "Build Options"
        BuildShared["ZYDIS_BUILD_SHARED_LIB"]
        BuildExamples["ZYDIS_BUILD_EXAMPLES"]
        BuildTools["ZYDIS_BUILD_TOOLS"]
        BuildMan["ZYDIS_BUILD_MAN"]
        BuildDoxygen["ZYDIS_BUILD_DOXYGEN"]
        BuildTests["ZYDIS_BUILD_TESTS"]
    end

    CMake --> BuildProcess
    Compiler --> BuildProcess
    Zycore --> BuildProcess
    
    FeatureDecoder --> BuildProcess
    FeatureEncoder --> BuildProcess
    FeatureFormatter --> BuildProcess
    FeatureAVX512 --> BuildProcess
    FeatureKNC --> BuildProcess
    FeatureSegment --> BuildProcess
    MinimalMode --> BuildProcess
    
    BuildShared --> BuildProcess
    BuildExamples --> BuildProcess
    BuildTools --> BuildProcess
    BuildMan --> |"If enabled"| Ronn
    BuildDoxygen --> |"If enabled"| Doxygen
    BuildTests --> |"If enabled"| Python
    
    BuildProcess --> Targets
    
    subgraph "Targets"
        LibraryTarget["Zydis (static/shared)"]
        ExamplesTarget["Examples"]
        ToolsTarget["Tools (ZydisInfo, ZydisDisasm)"]
        TestsTarget["Tests"]
        DocsTarget["Documentation"]
    end
```

Sources: [CMakeLists.txt:22-71](), [CMakeLists.txt:146-152]()

## Basic Configuration

### Minimum Requirements

- CMake 3.9 or higher
- C compiler with C11 support
- Zycore library (included as a submodule)

### Configuring the Build

The basic command to configure the build is:

```bash
cmake -B build .
```

To specify a build type (Release, Debug, etc.):

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release .
```

Sources: [CMakeLists.txt:1-17]()

## Feature Options

Zydis offers several feature options that control which functionality is included in the build. These are set using CMake boolean options.

| Option | Default | Description |
|--------|---------|-------------|
| `ZYDIS_MINIMAL_MODE` | OFF | Enable minimal mode (reduces functionality but improves performance) |
| `ZYDIS_FEATURE_DECODER` | ON | Enable instruction decoding functionality |
| `ZYDIS_FEATURE_ENCODER` | ON | Enable instruction encoding functionality |
| `ZYDIS_FEATURE_FORMATTER` | ON | Enable instruction formatting functionality |
| `ZYDIS_FEATURE_AVX512` | ON | Enable support for AVX-512 instructions |
| `ZYDIS_FEATURE_KNC` | ON | Enable support for KNC instructions |
| `ZYDIS_FEATURE_SEGMENT` | ON | Enable instruction segment API |

These options can be set during CMake configuration:

```bash
cmake -B build -DZYDIS_MINIMAL_MODE=ON -DZYDIS_FEATURE_AVX512=OFF .
```

### Feature Dependencies and Constraints

```mermaid
flowchart TD
    subgraph "Feature Dependencies"
        direction TB
        FeatureDecoder["ZYDIS_FEATURE_DECODER"]
        FeatureEncoder["ZYDIS_FEATURE_ENCODER"]
        FeatureFormatter["ZYDIS_FEATURE_FORMATTER"]
        MinimalMode["ZYDIS_MINIMAL_MODE"]
        FeatureAVX512["ZYDIS_FEATURE_AVX512"]
        FeatureKNC["ZYDIS_FEATURE_KNC"]
        FeatureSegment["ZYDIS_FEATURE_SEGMENT"]
        
        FeatureFormatter --> |"Requires"| FeatureDecoder
        FeatureEncoder --> |"Requires"| FeatureDecoder
        FeatureEncoder --> |"Requires"| FeatureAVX512
        FeatureEncoder --> |"Requires"| FeatureKNC
        FeatureEncoder --> |"Cannot use"| MinimalMode
    end
```

**Important constraints:**
- The formatter requires the decoder to be enabled
- The encoder requires:
  - The decoder to be enabled
  - Minimal mode to be disabled
  - AVX512 and KNC features to be enabled

These constraints are enforced in the CMake configuration.

Sources: [CMakeLists.txt:23-45](), [CMakeLists.txt:170-186](), [include/Zydis/Zydis.h:38-57](), [src/Zydis.c:38-84]()

## Build Options

In addition to feature options, Zydis provides build options that control what components are built:

| Option | Default | Description |
|--------|---------|-------------|
| `ZYDIS_BUILD_SHARED_LIB` | OFF | Build as a shared library instead of static |
| `ZYDIS_BUILD_EXAMPLES` | ON (if root project) | Build example programs |
| `ZYDIS_BUILD_TOOLS` | ON (if root project) | Build command-line tools |
| `ZYDIS_BUILD_MAN` | OFF | Build man pages for tools (requires Ronn-NG) |
| `ZYDIS_BUILD_DOXYGEN` | ON (if root project) | Build API documentation (requires Doxygen) |
| `ZYDIS_BUILD_TESTS` | ON (if root project) | Build tests |

The default values for several options depend on `ZYDIS_ROOT_PROJECT`, which is automatically set to `ON` if Zydis is the top-level project, and `OFF` if it's included as a subproject.

Sources: [CMakeLists.txt:46-70](), [CMakeLists.txt:13-17]()

## Dependency Management

### Zycore Library

Zydis depends on the Zycore utility library. The CMake configuration tries to locate Zycore in the following order:

1. If `ZYAN_ZYCORE_PATH` is specified and valid, use that
2. If `ZYAN_SYSTEM_ZYCORE` is enabled, look for a system-installed Zycore
3. If this is a git repository, try to fetch the Zycore submodule
4. Otherwise, fail with an error

```mermaid
flowchart TD
    StartZycore["Start Zycore Location"]
    
    CheckPath["Check ZYAN_ZYCORE_PATH\n(Default: dependencies/zycore)"]
    CheckSystem["Try to find system Zycore\nvia find_package()"]
    CheckGit["Check if git repository\nand pull submodule"]
    Error["Error: Cannot find Zycore"]
    UseSpecified["Use specified Zycore"]
    UseSystem["Use system Zycore"]
    UseSubmodule["Use submodule Zycore"]
    
    StartZycore --> CheckPath
    
    CheckPath --> |"Exists and valid"| UseSpecified
    CheckPath --> |"Not valid"| CheckSystem
    
    CheckSystem --> |"ZYAN_SYSTEM_ZYCORE=ON\nand found"| UseSystem
    CheckSystem --> |"ZYAN_SYSTEM_ZYCORE=ON\nbut not found"| Error
    CheckSystem --> |"ZYAN_SYSTEM_ZYCORE=OFF"| CheckGit
    
    CheckGit --> |"Git available and\nis a git repository"| UseSubmodule
    CheckGit --> |"Not a git repository\nor git not available"| Error
```

To manually specify the Zycore path:

```bash
cmake -B build -DZYAN_ZYCORE_PATH=/path/to/zycore .
```

To use a system-installed Zycore:

```bash
cmake -B build -DZYAN_SYSTEM_ZYCORE=ON .
```

Sources: [CMakeLists.txt:73-141]()

## Library Configuration

Zydis is built as a static library by default, but can be built as a shared library by setting `ZYDIS_BUILD_SHARED_LIB=ON`.

The library's public interface is controlled by the feature flags mentioned above. When a feature is disabled, the corresponding header files are not included, and preprocessor definitions are added to conditionally exclude the related code.

For example, when `ZYDIS_FEATURE_DECODER` is disabled, the `ZYDIS_DISABLE_DECODER` preprocessor definition is set.

Sources: [CMakeLists.txt:146-152](), [CMakeLists.txt:189-208](), [include/Zydis/Zydis.h:38-57]()

## Building Examples, Tools, and Tests

### Examples

When `ZYDIS_BUILD_EXAMPLES` is enabled, example programs demonstrating Zydis usage are built. Different examples are built depending on which features are enabled:

| Feature Combination | Examples Built |
|---------------------|----------------|
| Decoder + Formatter | DisassembleSimple, Disassemble, Formatter01-03, ZydisPerfTest |
| Encoder | EncodeMov, EncodeFromScratch, RewriteCode |

Sources: [CMakeLists.txt:323-348](), [examples/meson.build:1-28]()

### Tools

When `ZYDIS_BUILD_TOOLS` is enabled, command-line tools are built:

- `ZydisDisasm`: Disassembly tool
- `ZydisInfo`: Information display tool
- Various fuzzing tools for testing

The tools depend on which features are enabled.

Sources: [CMakeLists.txt:351-451]()

### Tests

When `ZYDIS_BUILD_TESTS` is enabled, regression tests are set up using Python. These tests require Python 3 to be installed.

Sources: [CMakeLists.txt:534-562]()

## Documentation Generation

### API Documentation

When `ZYDIS_BUILD_DOXYGEN` is enabled, API documentation is generated using Doxygen. This requires Doxygen to be installed.

Sources: [CMakeLists.txt:457-508]()

### Man Pages

When `ZYDIS_BUILD_MAN` is enabled, man pages for the tools are built using Ronn-NG. This requires the `ronn` executable to be available.

Sources: [CMakeLists.txt:514-528](), [man/meson.build:1-26]()

## Installation

Zydis provides standard installation targets through CMake:

```bash
cmake --build build --target install
```

The installation includes:
- The library (static or shared)
- Header files
- CMake package configuration files
- Documentation (if built)
- Man pages (if built)
- Command-line tools (if built)

The library is installed with the proper version information, making it usable as a dependency in other CMake projects.

Sources: [CMakeLists.txt:277-299]()

## CMake Package Configuration

Zydis generates a CMake package configuration file, making it easy to use as a dependency in other CMake projects:

```cmake
find_package(Zydis REQUIRED)
target_link_libraries(your_target Zydis::Zydis)
```

The configuration includes version information, allowing for version-specific requirements:

```cmake
find_package(Zydis 4.0 REQUIRED)
```

Sources: [CMakeLists.txt:277-299]()

## Version Information

The Zydis version is defined in several places that need to be synchronized when updating:

- CMakeLists.txt (project version)
- include/Zydis/Zydis.h (ZYDIS_VERSION macro)
- resources/VersionInfo.rc (for Windows resources)
- Doxyfile (for documentation)

Sources: [CMakeLists.txt:8](), [include/Zydis/Zydis.h:89](), [assets/version-bump-checklist.txt:1-8]()

## Complete CMake Command Examples

### Basic Release Build

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release .
cmake --build build
```

### Minimal Feature Set

```bash
cmake -B build -DZYDIS_MINIMAL_MODE=ON -DZYDIS_FEATURE_ENCODER=OFF -DZYDIS_FEATURE_FORMATTER=OFF .
cmake --build build
```

### Full Build with Documentation

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Release -DZYDIS_BUILD_DOXYGEN=ON -DZYDIS_BUILD_MAN=ON .
cmake --build build
```

### Shared Library Build

```bash
cmake -B build -DZYDIS_BUILD_SHARED_LIB=ON .
cmake --build build
```

### Build for Embedding in Another Project

```bash
cmake -B build -DZYDIS_BUILD_EXAMPLES=OFF -DZYDIS_BUILD_TOOLS=OFF -DZYDIS_BUILD_TESTS=OFF .
cmake --build build
```

## CI/CD Configuration

The GitHub workflow configuration demonstrates common CMake configurations used for continuous integration:

- Regular builds on multiple platforms (Windows, macOS, Linux)
- No-libc builds for specialized environments
- Minimal mode configurations
- Use of alternative compilers (ClangCL on Windows)

This provides a good reference for how to customize Zydis builds for different environments.

Sources: [.github/workflows/main.yml:10-53]()

---

# Page: Visual Studio Integration

# Visual Studio Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [msvc/Zydis.sln](msvc/Zydis.sln)
- [msvc/dependencies/zycore/Zycore.vcxproj](msvc/dependencies/zycore/Zycore.vcxproj)
- [msvc/dependencies/zycore/Zycore.vcxproj.filters](msvc/dependencies/zycore/Zycore.vcxproj.filters)
- [msvc/examples/Formatter01.vcxproj](msvc/examples/Formatter01.vcxproj)
- [msvc/examples/Formatter02.vcxproj](msvc/examples/Formatter02.vcxproj)
- [msvc/examples/Formatter03.vcxproj](msvc/examples/Formatter03.vcxproj)
- [msvc/examples/ZydisPerfTest.vcxproj](msvc/examples/ZydisPerfTest.vcxproj)
- [msvc/examples/ZydisPerfTest.vcxproj.filters](msvc/examples/ZydisPerfTest.vcxproj.filters)
- [msvc/examples/ZydisWinKernel.vcxproj](msvc/examples/ZydisWinKernel.vcxproj)
- [msvc/examples/ZydisWinKernel.vcxproj.filters](msvc/examples/ZydisWinKernel.vcxproj.filters)
- [msvc/tools/ZydisDisasm.vcxproj](msvc/tools/ZydisDisasm.vcxproj)
- [msvc/tools/ZydisDisasm.vcxproj.filters](msvc/tools/ZydisDisasm.vcxproj.filters)
- [msvc/tools/ZydisInfo.vcxproj](msvc/tools/ZydisInfo.vcxproj)
- [msvc/tools/ZydisInfo.vcxproj.filters](msvc/tools/ZydisInfo.vcxproj.filters)
- [msvc/zydis/Zydis.vcxproj](msvc/zydis/Zydis.vcxproj)
- [msvc/zydis/Zydis.vcxproj.filters](msvc/zydis/Zydis.vcxproj.filters)

</details>



This document explains how to build, configure, and use the Zydis disassembler library with Visual Studio on Windows platforms. It covers the provided Visual Studio project files, available build configurations, and integration options for both user-mode and kernel-mode applications. For information about using CMake to build Zydis, see [CMake Configuration](#4.1).

## Project Structure

Zydis provides a complete Visual Studio solution with projects for the main library, its dependencies, example applications, and tools. The solution structure is organized as follows:

```mermaid
graph TD
    subgraph "Zydis.sln"
        ZydisLib["Zydis.vcxproj\nMain disassembler library"]
        ZycoreLib["Zycore.vcxproj\nSupport library"]
        
        subgraph "Examples"
            Formatter["Formatter01/02/03\nCustom formatting examples"]
            PerfTest["ZydisPerfTest\nPerformance benchmark"]
            KernelEx["ZydisWinKernel\nKernel mode integration"]
            EncodeExamples["EncodeMov/EncodeFromScratch\nInstruction encoding"]
            DisasmExamples["Disassemble/DisassembleSimple\nBasic disassembly"]
            RewriteCode["RewriteCode\nCode modification"]
        end
        
        subgraph "Tools"
            ZydisInfo["ZydisInfo\nInstruction query tool"]
            ZydisDisasm["ZydisDisasm\nDisassembler tool"]
            FuzzTools["ZydisFuzzDecoder/Encoder/ReEncoding\nFuzzing tools"]
        end
        
        ZydisLib --> ZycoreLib
        Examples --> ZydisLib
        Tools --> ZydisLib
    end
```

Sources: [msvc/Zydis.sln:1-107]()

## Build Configurations

The Visual Studio projects support multiple build configurations to accommodate different integration scenarios:

```mermaid
flowchart TD
    subgraph "Build Configuration Options"
        direction LR
        
        subgraph "Library Type"
            Static["Static Library (.lib)"]
            DLL["Dynamic Library (.dll)"]
        end
        
        subgraph "Runtime Library"
            MT["MT - Static CRT\n(/MT, /MTd)"]
            MD["MD - Dynamic CRT\n(/MD, /MDd)"]
        end
        
        subgraph "Build Mode"
            Debug["Debug\n(with symbols)"]
            Release["Release\n(optimized)"]
        end
        
        subgraph "Platform"
            x86["x86 (32-bit)"]
            x64["x64 (64-bit)"]
        end
        
        subgraph "Special"
            Kernel["Kernel Mode"]
        end
    end
```

This results in the following configuration combinations:

| Configuration | Description | Use Case |
|---------------|-------------|----------|
| Debug MD | Debug build with dynamic CRT | Development and debugging |
| Debug MT | Debug build with static CRT | Development with static linking |
| Debug MD DLL | Debug build as dynamic library | Plugin development |
| Debug MT DLL | Debug build as dynamic library with static CRT | Plugin development with static CRT |
| Debug Kernel | Debug build for kernel mode | Kernel driver development |
| Release MD | Release build with dynamic CRT | Production deployment |
| Release MT | Release build with static CRT | Production with static linking |
| Release MD DLL | Release build as dynamic library | Production plugin deployment |
| Release MT DLL | Release build as dynamic library with static CRT | Production plugin with static CRT |
| Release Kernel | Release build for kernel mode | Production kernel driver deployment |

Each configuration is available for both x86 and x64 platforms.

Sources: [msvc/zydis/Zydis.vcxproj:3-83](), [msvc/zydis/Zydis.vcxproj:95-264]()

## Building the Library

To build Zydis using Visual Studio:

1. Open the solution file `msvc/Zydis.sln` in Visual Studio
2. Select the desired configuration and platform
3. Build the solution (F7 or Build → Build Solution)

The compiled libraries will be placed in the following output directories:

- Debug builds: `msvc/bin/Debug[X86|X64]/`
- Release builds: `msvc/bin/Release[X86|X64]/`  
- Kernel builds: `msvc/bin/[Debug|Release][X86|X64]Kernel/`

Sources: [msvc/zydis/Zydis.vcxproj:273-392]()

## Adding Zydis to Your Project

### Static Library Integration

To integrate Zydis as a static library in your Visual Studio project:

1. **Add the required include directories:**
   - `zydis/dependencies/zycore/include`
   - `zydis/include`

2. **Add the library directories:**
   - Path to the compiled Zydis and Zycore libraries (e.g., `zydis/msvc/bin/ReleaseX64`)

3. **Add the library dependencies:**
   - `Zycore.lib`
   - `Zydis.lib`

4. **Add preprocessor definitions:**
   - `ZYCORE_STATIC_BUILD`
   - `ZYDIS_STATIC_BUILD`

Here's a diagram showing the integration process:

```mermaid
graph TD
    subgraph "Your Project"
        YourCode["Your Source Code"] --> ZydisAPI["Zydis API Calls"]
        ProjectSettings["Project Settings"]
    end
    
    subgraph "Integration Settings"
        IncludePaths["Include Paths:\n- zydis/dependencies/zycore/include\n- zydis/include"]
        LibPaths["Library Paths:\n- zydis/msvc/bin/[Config]"]
        Libs["Libraries:\n- Zycore.lib\n- Zydis.lib"]
        Defines["Preprocessor Definitions:\n- ZYCORE_STATIC_BUILD\n- ZYDIS_STATIC_BUILD"]
    end
    
    subgraph "Zydis Components"
        ZydisLib["Zydis.lib"]
        ZycoreLib["Zycore.lib"]
        Headers["Header Files"]
    end
    
    ProjectSettings --> IncludePaths
    ProjectSettings --> LibPaths
    ProjectSettings --> Libs
    ProjectSettings --> Defines
    
    IncludePaths --> Headers
    LibPaths --> ZydisLib
    LibPaths --> ZycoreLib
    Libs --> ZydisLib
    Libs --> ZycoreLib
    
    ZydisAPI --> Headers
    ZydisAPI --> ZydisLib
    ZydisLib --> ZycoreLib
```

Sources: [msvc/examples/ZydisPerfTest.vcxproj:287-317](), [msvc/examples/Formatter01.vcxproj:287-317]()

### Dynamic Library Integration

To use Zydis as a dynamic library (DLL):

1. Follow the same include directory setup as with the static library
2. Link against the DLL import libraries
3. Remove the `ZYCORE_STATIC_BUILD` and `ZYDIS_STATIC_BUILD` definitions
4. Ensure the DLLs are in the application's path at runtime

For DLL export/import configuration, the Zydis headers use the `ZYDIS_SHOULD_EXPORT` definition which is automatically set in DLL build configurations.

Sources: [msvc/zydis/Zydis.vcxproj:462-478](), [msvc/zydis/Zydis.vcxproj:598-614]()

## Kernel Mode Integration

Zydis provides special configurations for Windows kernel driver development. These configurations have specific settings required for kernel mode:

1. **Kernel-specific preprocessor definitions:**
   - `ZYAN_NO_LIBC` - Disable standard library dependencies
   - `ZYDIS_NO_LIBC` - Disable standard library dependencies in Zydis

2. **Kernel-specific compiler and linker options:**
   - `/kernel` compiler flag
   - Appropriate Windows Driver Kit (WDK) settings

The kernel example project demonstrates how to use Zydis in a Windows driver:

```mermaid
graph TD
    subgraph "Kernel Mode Example"
        DriverEntry["DriverEntry\nDriver entry point"]
        KernelCode["Kernel Disassembly Code"]
    end
    
    subgraph "Kernel Build Settings"
        KernelCompiler["Compiler Options:\n- /kernel\n- WindowsKernelModeDriver10.0"]
        KernelDefs["Kernel Definitions:\n- ZYAN_NO_LIBC\n- ZYDIS_NO_LIBC\n- ZYCORE_STATIC_BUILD\n- ZYDIS_STATIC_BUILD"]
        KernelLibs["Kernel Libraries:\n- ntoskrnl.lib\n- hal.lib\n- wmilib.lib"]
    end
    
    subgraph "Zydis Kernel Library"
        ZydisKernel["Zydis (Kernel Build)"]
    end
    
    DriverEntry --> KernelCode
    KernelCode --> ZydisKernel
    
    KernelCompiler --> ZydisKernel
    KernelDefs --> ZydisKernel
    KernelLibs --> DriverEntry
```

Sources: [msvc/examples/ZydisWinKernel.vcxproj:124-148](), [msvc/examples/ZydisWinKernel.vcxproj:180-207]()

## Examples

The Zydis solution includes several example projects demonstrating various use cases:

| Example | Description |
|---------|-------------|
| DisassembleSimple | Basic disassembly example |
| Disassemble | More advanced disassembly with detailed output |
| Formatter01 | Basic formatter customization |
| Formatter02 | Intermediate formatter customization |
| Formatter03 | Advanced formatter customization |
| EncodeMov | Basic instruction encoding example (MOV instructions) |
| EncodeFromScratch | Advanced encoding from user-defined specifications |
| RewriteCode | Example of modifying and rewriting code |
| ZydisPerfTest | Performance benchmarking application |
| ZydisWinKernel | Windows kernel mode driver example |

Each example project is configured to build against the Zydis static library, showing the proper integration approach.

Sources: [msvc/Zydis.sln:9-106]()

## Tools

The solution also includes command-line tools:

| Tool | Description |
|------|-------------|
| ZydisInfo | Displays detailed information about instructions |
| ZydisDisasm | General-purpose disassembler tool |
| ZydisFuzzDecoder | Fuzzing tool for the decoder |
| ZydisFuzzEncoder | Fuzzing tool for the encoder |
| ZydisFuzzReEncoding | Fuzzing tool for decode-encode roundtrips |

These tools can be useful for learning how to use the library and for testing purposes.

Sources: [msvc/Zydis.sln:45-74]()

## Troubleshooting

### Common Build Issues

1. **Missing include files**
   - Ensure all include paths are correctly set up
   - Check that both Zycore and Zydis include directories are added

2. **Linker errors**
   - Verify library paths point to the correct build configuration
   - Check that both Zycore.lib and Zydis.lib are included
   - Ensure all preprocessor definitions are correctly set

3. **Runtime errors with DLLs**
   - Ensure DLLs are in the application's path
   - Verify that the DLL build matches the application (x86/x64)
   - Check for C runtime library mismatches (MD vs MT)

4. **Kernel mode issues**
   - Ensure the WDK is properly installed
   - Use the kernel configurations for both Zycore and Zydis
   - Include all required kernel-specific preprocessor definitions

For further information about Zydis architecture and API usage, refer to other sections in this documentation.

---

# Page: Amalgamated Distribution

# Amalgamated Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.gitignore](.gitignore)
- [Doxyfile](Doxyfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/amalgamate.py](assets/amalgamate.py)
- [assets/img/logo-dark.svg](assets/img/logo-dark.svg)
- [assets/img/logo-light.svg](assets/img/logo-light.svg)
- [files.dox](files.dox)

</details>



The Amalgamated Distribution is a simplified integration option for the Zydis library that combines all necessary code into a single header file and a single source file. This approach allows developers to easily incorporate Zydis into their projects by including just two files, eliminating the need for complex build system integration or managing multiple dependencies.

## Overview and Purpose

The amalgamated distribution serves as an alternative to the standard library build process. Instead of building Zydis as a static or shared library and linking against it, users can simply add two files to their project's source code:

1. `Zydis.h` - A single header file containing all Zydis public APIs
2. `Zydis.c` - A single source file containing all implementation code

This approach is particularly useful for:
- Projects that prefer simplicity over separate library dependencies
- Environments where build system integration is limited or problematic
- Situations where you want to avoid ABI compatibility issues
- Embedded systems or specialized platforms

Sources: [README.md:103-113]()

## How the Amalgamation Works

The amalgamated distribution is generated automatically by a Python script that combines all header and source files while preserving the correct dependencies and inclusion order.

```mermaid
flowchart TD
    subgraph "Inputs"
        PublicHeaders["Public Headers\n(include/Zydis/*)"]
        ZycoreHeaders["Zycore Headers\n(dependencies/zycore/include/*)"]
        SourceFiles["Source Files\n(src/*)"]
    end

    subgraph "Amalgamation Process"
        AmalgamateScript["amalgamate.py"]
        HeaderProcessing["Process all headers\nstarting from Zydis.h"]
        SourceProcessing["Process all source files\nwith dependency tracking"]
    end

    subgraph "Output" 
        ZydisHeader["Zydis.h\n(Single Header File)"]
        ZydisSource["Zydis.c\n(Single Source File)"]
    end

    PublicHeaders --> AmalgamateScript
    ZycoreHeaders --> AmalgamateScript
    SourceFiles --> AmalgamateScript
    
    AmalgamateScript --> HeaderProcessing
    AmalgamateScript --> SourceProcessing
    
    HeaderProcessing --> ZydisHeader
    SourceProcessing --> ZydisSource
```

The amalgamation script performs the following key operations:

1. Starts with the main `Zydis/Zydis.h` header
2. Recursively resolves and inlines all included headers
3. Tracks included headers to prevent duplication
4. Processes all source files, including any missing internal headers
5. Generates the amalgamated output to the `amalgamated-dist` directory

Sources: [assets/amalgamate.py:1-176]()

## File Structure and Inclusion Hierarchy

The amalgamation process maintains the logical structure of the Zydis codebase while flattening it into two files.

```mermaid
flowchart TD
    subgraph "Original Structure"
        ZydisH["Zydis.h"]
        ZydisSubHeaders["Component Headers\n(Decoder.h, Encoder.h,\nFormatter.h, etc.)"]
        ZydisInternal["Internal Headers\n(DecoderData.h, etc.)"]
        ZydisSources["Source Files\n(.c files)"]
        ZycoreHeaders["Zycore Headers"]
    end

    subgraph "Amalgamated Structure"
        AmalgamatedH["Zydis.h\n(All public APIs)"]
        AmalgamatedC["Zydis.c\n(All implementation\ncode + internal headers)"]
    end

    ZydisH --> ZydisSubHeaders
    ZydisSubHeaders --> ZydisInternal
    ZydisInternal --> ZydisSources
    ZydisH --> ZycoreHeaders
    
    ZydisH --> AmalgamatedH
    ZydisSubHeaders --> AmalgamatedH
    ZycoreHeaders --> AmalgamatedH
    
    ZydisSources --> AmalgamatedC
    ZydisInternal --> AmalgamatedC
```

The header resolution logic in the script maintains a dependency tree to ensure headers are included in the correct order, preserving the original include hierarchy while eliminating redundant inclusions.

Sources: [assets/amalgamate.py:45-96](), [assets/amalgamate.py:99-148]()

## Obtaining and Using the Amalgamated Distribution

There are two ways to obtain the amalgamated distribution:

1. **Download from releases**: The amalgamated files are available in the official Zydis releases as `zydis-amalgamated.tar.gz`
2. **Generate yourself**: Run the amalgamation script directly from the Zydis repository

### Option 1: Using a Released Version

The easiest way to use the amalgamated distribution is to download the pre-built version from the Zydis release page.

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant GitHub as "GitHub Releases"
    participant Project as "Your Project"
    
    User->>GitHub: Download "zydis-amalgamated.tar.gz"
    User->>User: Extract archive
    User->>Project: Copy Zydis.h to project include directory
    User->>Project: Copy Zydis.c to project source directory
    User->>Project: Add Zydis.c to build system
    User->>Project: #include <Zydis.h> in code
```

### Option 2: Generating the Amalgamated Files

To generate the amalgamated files yourself:

1. Clone the Zydis repository with submodules
2. Run the amalgamation script
3. Copy the generated files to your project

Using the Makefile:

```bash
git clone --recursive https://github.com/zyantific/zydis.git
cd zydis
make amalgamate
```

Or running the script directly:

```bash
git clone --recursive https://github.com/zyantific/zydis.git
cd zydis
python3 assets/amalgamate.py
```

The generated files will be placed in the `amalgamated-dist` directory.

Sources: [README.md:103-113](), [Makefile:18-19](), [assets/amalgamate.py:151-171]()

## Integration Example

Here's how to integrate the amalgamated Zydis into your project:

```mermaid
flowchart TD
    subgraph "Your Project"
        direction LR
        ProjectSources["Your Source Files"]
        BuildSystem["Build System\n(Make, CMake, etc.)"]
        
        subgraph "Zydis Integration"
            ZydisH["Zydis.h"]
            ZydisC["Zydis.c"]
        end
        
        Executable["Final Executable"]
    end
    
    ProjectSources -->|"#include <Zydis.h>"| BuildSystem
    ZydisH -->|"Header included by"| BuildSystem
    ZydisC -->|"Compiled with"| BuildSystem
    BuildSystem --> Executable
```

### Integration Steps:

1. Copy `Zydis.h` and `Zydis.c` to your project
2. Add `Zydis.c` to your build system (compile it along with your other source files)
3. Include `Zydis.h` in your source files where needed
4. No separate linking step is required - the Zydis code becomes part of your executable

Sources: [README.md:103-113]()

## Benefits and Considerations

### Advantages

1. **Simplicity**: No complex build system integration needed
2. **Portability**: Works on any platform with a C11 compiler
3. **Self-contained**: No external dependencies to manage
4. **Versioning**: Guaranteed API and ABI compatibility (since the code is part of your build)
5. **Build system independence**: Works with any build system

### Considerations

1. **Longer build times**: Your project must compile all Zydis code
2. **No shared library benefits**: Cannot benefit from system-wide Zydis updates
3. **Redundancy**: Multiple projects using Zydis will each have their own copy

Sources: [README.md:30-32](), [README.md:103-113]()

## Implementation Details

The amalgamation script (`amalgamate.py`) performs several key operations:

1. **Header processing**: Starting with `Zydis/Zydis.h`, it recursively processes all included headers
2. **Source processing**: It processes all `.c` files in the `src` directory
3. **Include resolution**: It resolves and inlines all `#include` statements for Zydis headers
4. **Deduplication**: It tracks processed headers to avoid duplicate inclusions
5. **File generation**: It outputs the processed content to two files in the `amalgamated-dist` directory

The script is careful to maintain the original order of declarations and definitions to ensure the code still compiles correctly when combined into single files.

Sources: [assets/amalgamate.py:21-96](), [assets/amalgamate.py:99-171]()

## Relationship to Other Build Options

Zydis provides several build options, with the amalgamated distribution being just one approach:

```mermaid
flowchart TD
    subgraph "Zydis Distribution Options"
        direction TB
        
        SourceCode["Source Code Repository"]
        
        subgraph "Build Options"
            direction LR
            CMakeBuild["CMake Build\nStatic/Shared Libraries"]
            MesonBuild["Meson Build"]
            VSProject["Visual Studio Project"]
            Amalgamated["Amalgamated Distribution"]
            PackageManagers["Package Managers\n(apt, brew, etc.)"]
        end
        
        subgraph "Integration Methods"
            StaticLinking["Static Linking"]
            DynamicLinking["Dynamic Linking"]
            SourceIntegration["Source Integration"]
            SystemPackage["System Package"]
        end
    end
    
    SourceCode --> CMakeBuild
    SourceCode --> MesonBuild
    SourceCode --> VSProject
    SourceCode --> Amalgamated
    SourceCode --> PackageManagers
    
    CMakeBuild --> StaticLinking
    CMakeBuild --> DynamicLinking
    MesonBuild --> StaticLinking
    MesonBuild --> DynamicLinking
    VSProject --> StaticLinking
    VSProject --> DynamicLinking
    Amalgamated --> SourceIntegration
    PackageManagers --> SystemPackage
```

For other build and integration options, see:
- [CMake Configuration](#4.1) for details on the primary build system
- [Visual Studio Integration](#4.2) for Windows-specific build options

Sources: [README.md:73-135]()

## Common Use Cases

The amalgamated distribution is particularly well-suited for certain use cases:

1. **Embedded systems**: Where library dependencies might be difficult to manage
2. **Cross-platform projects**: When you need consistent behavior across different platforms
3. **Portable applications**: When you want to minimize external dependencies
4. **Educational projects**: When simplicity is more important than optimized builds
5. **Integration into other tooling**: When you need to embed Zydis into another tool

When deciding whether to use the amalgamated distribution, consider your project's specific needs regarding build complexity, deployment requirements, and performance considerations.

Sources: [README.md:20-32](), [README.md:103-113]()

---

# Page: Tools and Examples

# Tools and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/porting-guide-v3-v4.md](assets/porting-guide-v3-v4.md)
- [examples/Disassemble.c](examples/Disassemble.c)
- [examples/DisassembleSimple.c](examples/DisassembleSimple.c)
- [examples/EncodeFromScratch.c](examples/EncodeFromScratch.c)
- [examples/EncodeMov.c](examples/EncodeMov.c)
- [examples/Formatter01.c](examples/Formatter01.c)
- [examples/Formatter02.c](examples/Formatter02.c)
- [examples/Formatter03.c](examples/Formatter03.c)
- [examples/RewriteCode.c](examples/RewriteCode.c)
- [examples/ZydisWinKernel.c](examples/ZydisWinKernel.c)
- [tools/ZydisFuzzDecoder.c](tools/ZydisFuzzDecoder.c)
- [tools/ZydisFuzzEncoder.c](tools/ZydisFuzzEncoder.c)
- [tools/ZydisFuzzShared.c](tools/ZydisFuzzShared.c)

</details>



This page documents the various tools, examples, and testing infrastructure included with Zydis. The tools provide command-line interfaces to Zydis functionality, while the examples demonstrate how to integrate and use the library in your own projects. The fuzzing infrastructure helps ensure library reliability and robustness.

## Overview

```mermaid
flowchart TB
    subgraph "Zydis Tools and Examples"
        subgraph "Command-line Tools"
            ZydisInfo["ZydisInfo\nInspect instruction details"]
            ZydisDisasm["ZydisDisasm\nDisassembler tool"]
        end
        
        subgraph "Example Programs"
            direction LR
            DisasmExamples["Disassembly Examples\nBasic to advanced usage"]
            EncoderExamples["Encoder Examples\nInstruction encoding"]
            FormatterExamples["Formatter Examples\nCustomized output"]
            IntegrationExamples["Integration Examples\nPlatform-specific usage"]
        end
        
        subgraph "Fuzzing Infrastructure"
            FuzzShared["ZydisFuzzShared\nCommon fuzzing utilities"]
            FuzzDecoder["ZydisFuzzDecoder\nDecoder/formatter fuzzing"]
            FuzzEncoder["ZydisFuzzEncoder\nEncoder fuzzing"]
        end
    end
    
    ZydisAPI["Zydis API"]
    
    ZydisAPI --> ZydisInfo
    ZydisAPI --> ZydisDisasm
    ZydisAPI --> DisasmExamples
    ZydisAPI --> EncoderExamples
    ZydisAPI --> FormatterExamples
    ZydisAPI --> IntegrationExamples
    ZydisAPI --> FuzzShared
    FuzzShared --> FuzzDecoder
    FuzzShared --> FuzzEncoder
```

Sources: [tools/ZydisFuzzShared.c](), [tools/ZydisFuzzDecoder.c](), [tools/ZydisFuzzEncoder.c](), [examples/Disassemble.c](), [examples/DisassembleSimple.c](), [examples/EncodeFromScratch.c](), [examples/EncodeMov.c](), [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c](), [examples/RewriteCode.c](), [examples/ZydisWinKernel.c]()

## Command-line Tools

Zydis includes two primary command-line tools that demonstrate the library's functionality and provide utilities for working with x86/x86-64 machine code.

### ZydisInfo

ZydisInfo is a utility for inspecting detailed information about instructions. It can:

- Decode and display detailed instruction metadata
- Show instruction encoding details
- Display CPU flag information
- List available instruction operands

### ZydisDisasm

ZydisDisasm is a disassembler tool that can:

- Convert machine code binary files to human-readable assembly
- Display instruction bytes alongside disassembly
- Support multiple output formats
- Process both raw binary input and structured formats

## Example Programs

The Zydis repository includes several example programs demonstrating various aspects of the library. These examples serve as both documentation and starting points for your own implementations.

```mermaid
classDiagram
    class "Disassembly Examples" {
        Disassemble.c
        DisassembleSimple.c
    }
    
    class "Encoder Examples" {
        EncodeMov.c
        EncodeFromScratch.c
        RewriteCode.c
    }
    
    class "Formatter Examples" {
        Formatter01.c
        Formatter02.c
        Formatter03.c
    }
    
    class "Integration Examples" {
        ZydisWinKernel.c
    }
    
    "Disassembly Examples" --> "ZydisDecoder"
    "Disassembly Examples" --> "ZydisFormatter"
    "Encoder Examples" --> "ZydisEncoder"
    "Encoder Examples" --> "ZydisDecoder"
    "Formatter Examples" --> "ZydisFormatter"
    "Integration Examples" --> "Zydis Library"
```

Sources: [examples/Disassemble.c](), [examples/DisassembleSimple.c](), [examples/EncodeFromScratch.c](), [examples/EncodeMov.c](), [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c](), [examples/RewriteCode.c](), [examples/ZydisWinKernel.c]()

### Basic Disassembly Examples

#### Simple Disassembly

[examples/DisassembleSimple.c]() demonstrates the most straightforward way to use Zydis for disassembly using the "all-in-one" API:

Key features demonstrated:
- Using `ZydisDisassembleIntel` for one-call disassembly
- Iterating through a buffer of machine code
- Displaying disassembled instructions with runtime addresses

#### Decoder and Formatter API

[examples/Disassemble.c]() shows the more flexible approach using the separate decoder and formatter APIs:

Key features demonstrated:
- Initializing the `ZydisDecoder` and `ZydisFormatter`
- Using `ZydisDecoderDecodeFull` to decode instructions
- Formatting instructions with `ZydisFormatterFormatInstruction`
- Handling runtime addresses for relative operands

### Encoder Examples

#### Basic Encoding

[examples/EncodeMov.c]() demonstrates encoding a simple `mov rax, 0x1337` instruction:

Key features demonstrated:
- Setting up a `ZydisEncoderRequest` structure
- Configuring operands (register and immediate)
- Using `ZydisEncoderEncodeInstruction` to generate machine code

#### Encoding Complete Functions

[examples/EncodeFromScratch.c]() shows how to assemble a complete function that returns `0x1337` in RAX:

Key features demonstrated:
- Building multiple instructions
- Creating executable memory (JIT compilation)
- Executing dynamically generated code

#### Code Rewriting

[examples/RewriteCode.c]() demonstrates decoding, modifying, and re-encoding instructions:

Key features demonstrated:
- Converting decoded instructions to encoder requests
- Modifying instruction properties (mnemonics, operands)
- Re-encoding the modified instructions

### Formatter Examples

Zydis includes three formatter examples that demonstrate different customization options:

#### Symbol Resolution

[examples/Formatter01.c]() shows how to implement custom symbol resolution:

Key features demonstrated:
- Creating formatter hooks
- Implementing a custom symbol resolver
- Integrating with external symbol tables

#### Instruction Aliases

[examples/Formatter02.c]() demonstrates rewriting mnemonics to their corresponding alias forms:

Key features demonstrated:
- Creating multiple formatter hooks
- Manipulating instruction representation
- Conditionally omitting operands

#### Instruction Tokenization

[examples/Formatter03.c]() shows how to tokenize formatted instructions:

Key features demonstrated:
- Using `ZydisFormatterTokenizeInstruction`
- Accessing individual tokens and their types
- Processing tokens programmatically

### Platform-Specific Examples

#### Windows Kernel Integration

[examples/ZydisWinKernel.c]() demonstrates using Zydis in a Windows kernel driver:

Key features demonstrated:
- Initializing Zydis in a kernel-mode environment
- Disassembling the driver's own code
- Accessing PE headers and sections
- Logging disassembly output to kernel debugger

## Fuzzing Infrastructure

Zydis includes a robust fuzzing infrastructure to help ensure the reliability and security of the library. The fuzzing tools can detect crashes, hangs, and other unexpected behaviors across the API surface.

```mermaid
flowchart TD
    subgraph "Fuzzing Architecture"
        direction LR
        FuzzInput["Fuzz Input Sources\n(LibFuzzer/AFL/stdin)"]
        ZydisFuzzShared["ZydisFuzzShared\nCommon fuzzing utilities"]
        ZydisFuzzTarget["ZydisFuzzTarget\nTarget-specific implementations"]
        
        subgraph "Fuzz Targets"
            FuzzDecoder["ZydisFuzzDecoder\nTests decoder & formatter"]
            FuzzEncoder["ZydisFuzzEncoder\nTests encoder"]
        end
        
        ValidationFunctions["Validation Functions\n- ZydisValidateEnumRanges\n- ZydisValidateInstructionIdentity\n- ZydisReEncodeInstruction"]
    end
    
    FuzzInput --> ZydisFuzzShared
    ZydisFuzzShared --> ZydisFuzzTarget
    ZydisFuzzTarget --> FuzzDecoder
    ZydisFuzzTarget --> FuzzEncoder
    FuzzDecoder --> ValidationFunctions
    FuzzEncoder --> ValidationFunctions
```

Sources: [tools/ZydisFuzzShared.c](), [tools/ZydisFuzzDecoder.c](), [tools/ZydisFuzzEncoder.c]()

### Shared Fuzzing Components

The [tools/ZydisFuzzShared.c]() file provides common functionality used by all fuzz targets:

Key components:
- Stream reading abstractions for different input sources
- Common validation functions
- Instruction printing utilities
- Re-encoding verification functions

Important functions include:
- `ZydisValidateEnumRanges`: Ensures enum values are within expected ranges
- `ZydisValidateInstructionIdentity`: Verifies instruction decoding consistency
- `ZydisReEncodeInstruction`: Tests round-trip encoding and decoding

### Fuzz Targets

Zydis includes specialized fuzz targets for different components:

#### Decoder Fuzzer

[tools/ZydisFuzzDecoder.c]() focuses on testing the decoder and formatter:

Key features:
- Randomized machine modes and decoder settings
- Testing of instruction decoding and operand validation
- Formatter property fuzzing
- Register and address utilities testing

#### Encoder Fuzzer

[tools/ZydisFuzzEncoder.c]() tests the encoder functionality:

Key features:
- Generating random encoder requests
- Sanitizing and validating encoder inputs
- Verifying encoded instructions through round-trip testing
- Comparing request properties with decoded results

### Using the Fuzzing Tools

The fuzzing infrastructure supports several modes:

1. **LibFuzzer mode**: Enabled with the `ZYDIS_LIBFUZZER` definition
2. **AFL mode**: Enabled with `ZYDIS_FUZZ_AFL_FAST`
3. **Standalone mode**: Default mode for manual testing

The fuzzing tools can be built with standard compiler flags for the respective fuzzing engines.

## Example Usage Patterns

This section shows common patterns for using Zydis in applications.

### Basic Disassembly Pattern

```
1. Initialize decoder with machine mode and stack width
2. Optionally initialize formatter for human-readable output
3. Loop through input buffer:
   a. Decode instruction
   b. Format instruction (if needed)
   c. Process or display instruction
   d. Advance to next instruction
```

### Encoder-Decoder Round Trip

```
1. Initialize decoder
2. Decode original instruction
3. Convert to encoder request
4. Modify instruction properties as needed
5. Encode modified instruction
6. Verify by decoding the result
```

### Custom Formatter Implementation

```
1. Initialize formatter with base style
2. Create custom hook functions
3. Register hooks with formatter
4. Use formatter as normal
5. Custom hooks will be called during formatting
```

## Conclusion

The tools and examples provided with Zydis demonstrate the library's functionality and serve as practical guides for integrating Zydis into your own projects. From simple disassembly to advanced code generation and analysis, these examples cover a wide range of use cases and integration patterns.

The fuzzing infrastructure helps ensure the library's reliability and provides additional examples of how to test and validate decoder and encoder implementations.

---

# Page: Command-line Tools

# Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [README.md](README.md)
- [assets/img/logo-dark.svg](assets/img/logo-dark.svg)
- [assets/img/logo-light.svg](assets/img/logo-light.svg)
- [assets/porting-guide-v3-v4.md](assets/porting-guide-v3-v4.md)
- [examples/ZydisPerfTest.c](examples/ZydisPerfTest.c)
- [include/Zydis/Decoder.h](include/Zydis/Decoder.h)
- [include/Zydis/Formatter.h](include/Zydis/Formatter.h)
- [include/Zydis/Status.h](include/Zydis/Status.h)
- [src/Formatter.c](src/Formatter.c)
- [tools/ZydisDisasm.c](tools/ZydisDisasm.c)
- [tools/ZydisFuzzDecoder.c](tools/ZydisFuzzDecoder.c)
- [tools/ZydisFuzzEncoder.c](tools/ZydisFuzzEncoder.c)
- [tools/ZydisFuzzShared.c](tools/ZydisFuzzShared.c)
- [tools/ZydisInfo.c](tools/ZydisInfo.c)

</details>



This document provides detailed information about the command-line tools included in the Zydis disassembler library. These tools provide convenient ways to analyze and disassemble x86/x86-64 machine code from the command line, without needing to write any code. For information about programmatic usage of Zydis in your own applications, see [Architecture Overview](#2) and [Example Code](#5.2).

## Overview

Zydis includes two main command-line tools:

1. **ZydisInfo** - A detailed instruction analyzer that provides in-depth information about individual instructions, including operand details, flags affected, and various instruction attributes.

2. **ZydisDisasm** - A streamlined disassembler that processes binary input files or streams and outputs human-readable assembly code.

```mermaid
graph TD
    subgraph "Command-Line Tools"
        ZydisInfo["ZydisInfo\nDetailed instruction analyzer"]
        ZydisDisasm["ZydisDisasm\nStreamlined disassembler"]
    end
    
    subgraph "Core Library Components"
        Decoder["Decoder\nDecodes machine code to instruction structs"]
        Encoder["Encoder\nEncodes instructions to machine code"]
        Formatter["Formatter\nConverts instructions to readable text"]
    end
    
    ZydisInfo --> Decoder
    ZydisInfo --> Formatter
    ZydisDisasm --> Decoder
    ZydisDisasm --> Formatter
    
    subgraph "Input Sources"
        HexString["Hex Input String\nSingle instruction"]
        BinaryFile["Binary File\nMultiple instructions"]
        StdinStream["Standard Input\nByte stream"]
    end
    
    HexString --> ZydisInfo
    BinaryFile --> ZydisDisasm
    StdinStream --> ZydisDisasm
```

Sources: [README.md:145-146](), [tools/ZydisInfo.c:27-31](), [tools/ZydisDisasm.c:28-31]()

## Tool Architecture

Both command-line tools leverage the same core Zydis library components, but provide different interfaces and output formats:

```mermaid
graph TD
    subgraph "Tool Architecture"
        direction TB
        
        subgraph "Input Processing"
            CommandLine["Command Line Arguments\nMachine mode, input source"]
            InputReader["Input Reader\nParses file or CLI input"]
        end
        
        subgraph "Decoding Pipeline"
            ZydisDecoder["ZydisDecoder\nDecodes bytes to instructions"]
            ZydisOperands["Operand Decoder\nExtracts operand information"]
        end
        
        subgraph "Output Generation"
            ZydisFormatter["ZydisFormatter\nConverts to text representation"]
            OutputRenderer["Output Renderer\nPrints structured information"]
        end
        
        CommandLine --> InputReader
        InputReader --> ZydisDecoder
        ZydisDecoder --> ZydisOperands
        ZydisOperands --> ZydisFormatter
        ZydisFormatter --> OutputRenderer
    end
```

Sources: [tools/ZydisInfo.c:38-445](), [tools/ZydisDisasm.c:61-234]()

## ZydisInfo

ZydisInfo is designed for detailed analysis of individual instructions. It outputs comprehensive information about an instruction's encoding, operands, and attributes.

### Usage

```
ZydisInfo [-h] <hex bytes>
```

- **-h**: Optional. Shows a help message.
- **\<hex bytes\>**: Required. Hexadecimal bytes representing the instruction to analyze.

### Sample Output

When running ZydisInfo on an instruction, the output is divided into several sections:

1. **BASIC** - Basic information about the instruction (mnemonic, length, etc.)
2. **OPERANDS** - Detailed information about each operand
3. **FLAGS** - CPU and FPU flags that are read or modified
4. **AVX** - Information related to AVX operations (if applicable)
5. **SEGMENTS** - Breakdown of instruction encoding components
6. **ATT/INTEL** - Formatted disassembly in ATT and Intel syntax

The tool will also print additional sections such as META, RAW, and CPU when applicable.

### Example

```bash
ZydisInfo 48 89 C8
```

This command analyzes the instruction `48 89 C8` (which is `mov rax, rcx`) and outputs detailed information about it.

```mermaid
graph LR
    subgraph "ZydisInfo Workflow"
        Input["Input\n48 89 C8"] --> Parse["Parse Hex Input"]
        Parse --> Decode["Decode Instruction"]
        Decode --> |"ZydisDecodedInstruction\nZydisDecodedOperand"| Analysis["Analyze Components"]
        Analysis --> Sections["Generate Output Sections"]
        Sections --> Format["Format and Print Results"]
    end
```

Sources: [tools/ZydisInfo.c:177-795](), [README.md:145-146]()

### Output Format

ZydisInfo provides a structured output format with sections clearly delineated:

| Section | Description | Content Example |
|---------|-------------|----------------|
| BASIC | Basic instruction information | Mnemonic: MOV, Length: 3, Encoding: LEGACY |
| OPERANDS | Detailed operand information | Type: REGISTER, Size: 64, Value: RAX |
| FLAGS | CPU/FPU flags affected | [CF: -], [ZF: -], [OF: -] |
| AVX | AVX-specific information (when applicable) | Vector length, broadcast mode, etc. |
| INTEL | Intel syntax disassembly | mov rax, rcx |
| ATT | AT&T syntax disassembly | movq %rcx, %rax |

Sources: [tools/ZydisInfo.c:382-590](), [tools/ZydisInfo.c:601-685](), [tools/ZydisInfo.c:699-795]()

## ZydisDisasm

ZydisDisasm is a streamlined disassembler that processes entire files or input streams of machine code and outputs the corresponding assembly instructions.

### Usage

```
ZydisDisasm -[real|16|32|64] [input file]
```

- **-real**: Use real mode (16-bit)
- **-16**: Use 16-bit mode
- **-32**: Use 32-bit mode
- **-64**: Use 64-bit mode
- **[input file]**: Optional. If not provided, reads from stdin.

### Workflow

The tool processes binary input and outputs disassembled instructions line by line:

```mermaid
graph TD
    subgraph "ZydisDisasm Processing Flow"
        direction LR
        
        input["Input\nBinary file or stdin"]
        buffer["Buffer\nStores bytes for processing"]
        decoder["ZydisDecoder\nDecodes instructions"]
        formatter["ZydisFormatter\nFormats to text"]
        output["Output\nPrinted assembly"]
        
        input --> |"Read bytes"| buffer
        buffer --> |"Process chunks"| decoder
        decoder --> |"ZydisDecodedInstruction"| formatter
        formatter --> |"Formatted string"| output
        
        subgraph "Instruction Loop"
            decoder --> |"Next bytes"| decoder
        end
    end
```

Sources: [tools/ZydisDisasm.c:107-236]()

### Example

```bash
ZydisDisasm -64 program.bin
```

This command disassembles the binary file `program.bin` assuming 64-bit machine mode, printing each instruction on a separate line.

### Output Format

ZydisDisasm outputs each instruction with its address and disassembly:

```
<address> <disassembly>
```

For example:

```
00000000 mov rax, rcx
00000003 push rbx
00000004 call 0x12345678
```

If an invalid byte sequence is encountered, it outputs it as a `db` (define byte) directive:

```
0000000A db 0xFF
```

Sources: [tools/ZydisDisasm.c:68-101](), [tools/ZydisDisasm.c:186-225]()

## Comparison of Tools

| Feature | ZydisInfo | ZydisDisasm |
|---------|-----------|-------------|
| **Primary Purpose** | Detailed analysis of individual instructions | Disassembly of binary files or streams |
| **Input** | Hex bytes on command line | Binary files or stdin stream |
| **Output Detail** | Comprehensive (operands, flags, encoding) | Streamlined assembly only |
| **Use Case** | Understanding instruction details | Quick disassembly of executables |
| **Mode Selection** | N/A (auto-detects) | Required (-real, -16, -32, -64) |
| **Color Output** | Yes (when terminal supports it) | Yes (when terminal supports it) |

Sources: [tools/ZydisInfo.c:32-45](), [tools/ZydisDisasm.c:32-45]()

## Implementation Details

Both tools share common functionality for initializing the Zydis library components and formatting output:

1. **Decoder Initialization**
   - Creates a `ZydisDecoder` instance with the specified machine mode and stack width
   - Configures decoder options as needed

2. **Formatter Setup**
   - Creates a `ZydisFormatter` instance with INTEL syntax
   - Configures formatting options (segment display, operand size, etc.)

3. **Input Processing**
   - ZydisInfo parses hex bytes from command line
   - ZydisDisasm reads from file or stdin in chunks

4. **Output Generation**
   - Both tools use the decoder and formatter to generate human-readable output
   - ZydisInfo adds extensive additional information about each instruction

Sources: [tools/ZydisInfo.c:461-487](), [tools/ZydisDisasm.c:114-181](), [tools/ZydisDisasm.c:171-181]()

## Usage Examples

### Examining a Single Instruction with ZydisInfo

```bash
# Analyze the encoding of the "xor eax, eax" instruction
ZydisInfo 33 C0
```

### Disassembling a Binary File with ZydisDisasm

```bash
# Disassemble a 64-bit executable file
ZydisDisasm -64 /bin/ls > ls_disasm.txt

# Disassemble raw bytes from stdin
cat shellcode.bin | ZydisDisasm -32
```

### Piping Between Tools

```bash
# Extract a function from a binary and disassemble it
dd if=program.exe bs=1 skip=1000 count=256 | ZydisDisasm -64
```

Sources: [README.md:38-57]()

## Building the Tools

The command-line tools are built automatically when compiling the Zydis library. For build instructions, refer to the main Zydis build documentation in the README.md file.

Basic build commands:

```bash
git clone --recursive 'https://github.com/zyantific/zydis.git'
cd zydis
cmake -B build
cmake --build build -j4
```

The tools will be available in the `build/tools` directory.

Sources: [README.md:74-89]()

---

# Page: Example Code

# Example Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Disassemble.c](examples/Disassemble.c)
- [examples/DisassembleSimple.c](examples/DisassembleSimple.c)
- [examples/EncodeFromScratch.c](examples/EncodeFromScratch.c)
- [examples/EncodeMov.c](examples/EncodeMov.c)
- [examples/Formatter01.c](examples/Formatter01.c)
- [examples/Formatter02.c](examples/Formatter02.c)
- [examples/Formatter03.c](examples/Formatter03.c)
- [examples/RewriteCode.c](examples/RewriteCode.c)
- [examples/ZydisWinKernel.c](examples/ZydisWinKernel.c)

</details>



This page provides a detailed walkthrough of the example code provided with Zydis to demonstrate various library capabilities. These examples serve as practical guides for implementing common disassembly, encoding, and formatting tasks with the Zydis library. For command-line tools documentation, see [Command-line Tools](#5.1).

## Basic Disassembly Examples

Zydis provides multiple approaches to disassembling machine code, ranging from simplified high-level APIs to more detailed decoder and formatter interfaces.

### Simple Disassembly

The simplest way to disassemble code with Zydis is using the "all-in-one" disassembler API, which combines decoding and formatting in a single function call.

```mermaid
flowchart LR
    subgraph "Input"
        MachineCode["Machine Code\nRaw Bytes"]
    end
    
    subgraph "API Call"
        ZydisDisassembleIntel["ZydisDisassembleIntel()"]
    end
    
    subgraph "Output"
        FormattedInstruction["Formatted Instruction\nHuman-readable text"]
    end
    
    MachineCode -->|"Pass bytes"| ZydisDisassembleIntel
    ZydisDisassembleIntel -->|"Returns"| FormattedInstruction
```

Sources: [examples/DisassembleSimple.c:26-66]()

The `DisassembleSimple.c` example demonstrates this approach using the `ZydisDisassembleIntel` function to both decode and format x86-64 instructions. The key pattern is:

1. Define a buffer containing machine code bytes
2. Set a runtime address for proper visualization of relative addresses
3. Loop through the buffer, disassembling one instruction at a time
4. Print the formatted instruction text and advance the offset

This approach requires minimal setup but provides fewer customization options.

### Detailed Disassembly

For more control over the disassembly process, Zydis provides separate decoder and formatter interfaces.

```mermaid
flowchart LR
    subgraph "Input"
        MachineCode["Machine Code\nRaw Bytes"]
    end
    
    subgraph "Initialization"
        ZydisDecoder["ZydisDecoder\nInitialized with machine mode"]
        ZydisFormatter["ZydisFormatter\nInitialized with style"]
    end
    
    subgraph "Processing"
        ZydisDecoderDecodeFull["ZydisDecoderDecodeFull()"]
        ZydisFormatterFormatInstruction["ZydisFormatterFormatInstruction()"]
    end
    
    subgraph "Output"
        DecodedInstruction["Decoded Instruction\nStructured data"]
        DecodedOperands["Decoded Operands\nStructured data"]
        FormattedText["Formatted Text\nHuman-readable"]
    end
    
    MachineCode -->|"Input"| ZydisDecoderDecodeFull
    ZydisDecoder -->|"Used by"| ZydisDecoderDecodeFull
    ZydisDecoderDecodeFull -->|"Produces"| DecodedInstruction
    ZydisDecoderDecodeFull -->|"Produces"| DecodedOperands
    DecodedInstruction -->|"Input"| ZydisFormatterFormatInstruction
    DecodedOperands -->|"Input"| ZydisFormatterFormatInstruction
    ZydisFormatter -->|"Used by"| ZydisFormatterFormatInstruction
    ZydisFormatterFormatInstruction -->|"Produces"| FormattedText
```

Sources: [examples/Disassemble.c:27-82]()

The `Disassemble.c` example demonstrates this approach using the following workflow:

1. Initialize a `ZydisDecoder` with machine mode and stack width
2. Initialize a `ZydisFormatter` with a formatting style (Intel, AT&T, etc.)
3. Loop through the buffer and for each instruction:
   - Decode the raw bytes into a `ZydisDecodedInstruction` and `ZydisDecodedOperand` array using `ZydisDecoderDecodeFull`
   - Format the decoded instruction into human-readable text using `ZydisFormatterFormatInstruction`
   - Print the formatted instruction and update the offset

This approach provides more flexibility, giving you access to detailed instruction metadata and allowing customization of the formatting process.

### Windows Kernel Mode Application

Zydis can be used in Windows kernel mode drivers, as demonstrated by the `ZydisWinKernel.c` example.

```mermaid
flowchart TD
    subgraph "Driver Entry"
        DriverEntry["DriverEntry()"]
        FindDriverCode["Find Driver Code\nRtlPcToFileHeader()"]
        ParsePE["Parse PE Headers\nRtlImageNtHeader()"]
        FindInitSection["Find INIT Section"]
    end
    
    subgraph "Disassembly"
        InitDecoder["Initialize Decoder\nZydisDecoderInit()"]
        InitFormatter["Initialize Formatter\nZydisFormatterInit()"]
        DisassembleLoop["Disassembly Loop\nZydisDecoderDecodeFull()"]
        FormatInstruction["Format Instruction\nZydisFormatterFormatInstruction()"]
        PrintInstruction["Print Instruction\nvia DbgPrintEx"]
    end
    
    DriverEntry --> FindDriverCode
    FindDriverCode --> ParsePE
    ParsePE --> FindInitSection
    FindInitSection --> InitDecoder
    InitDecoder --> InitFormatter
    InitFormatter --> DisassembleLoop
    DisassembleLoop --> FormatInstruction
    FormatInstruction --> PrintInstruction
    PrintInstruction -->|"Loop"| DisassembleLoop
```

Sources: [examples/ZydisWinKernel.c:27-190]()

This example demonstrates:

1. How to integrate Zydis into a Windows kernel driver
2. Finding the driver's own entry point and PE headers using Windows kernel functions
3. Disassembling the driver's INIT section
4. Outputting disassembly via kernel debugging functions

The key components are similar to the detailed disassembly example, but adapted for the kernel environment and with additional Windows-specific code to locate the executable sections.

## Encoding Examples

Zydis provides encoder functionality to generate machine code from instruction specifications.

### Simple Instruction Encoding

The `EncodeMov.c` example demonstrates how to encode a single x86-64 instruction.

```mermaid
flowchart LR
    subgraph "Encoder Request"
        CreateRequest["Create ZydisEncoderRequest"]
        SetMnemonic["Set mnemonic = MOV"]
        SetMachineMode["Set machine_mode = LONG_64"]
        SetOperands["Set operands:\n- Register RAX\n- Immediate 0x1337"]
    end
    
    subgraph "Encoding"
        ZydisEncoderEncodeInstruction["ZydisEncoderEncodeInstruction()"]
    end
    
    subgraph "Result"
        EncodedBytes["Encoded Bytes"]
        PrintBytes["Print Bytes"]
    end
    
    CreateRequest --> SetMnemonic
    SetMnemonic --> SetMachineMode
    SetMachineMode --> SetOperands
    SetOperands --> ZydisEncoderEncodeInstruction
    ZydisEncoderEncodeInstruction --> EncodedBytes
    EncodedBytes --> PrintBytes
```

Sources: [examples/EncodeMov.c:27-66]()

The example demonstrates:

1. Creating a `ZydisEncoderRequest` structure
2. Setting the instruction mnemonic (`MOV`)
3. Setting the machine mode (`ZYDIS_MACHINE_MODE_LONG_64`)
4. Configuring operands (register `RAX` and immediate value `0x1337`)
5. Calling `ZydisEncoderEncodeInstruction` to generate the machine code bytes
6. Displaying the resulting encoded instruction bytes

This example shows the basic pattern for encoding any single instruction with Zydis.

### Building a Function from Scratch

The `EncodeFromScratch.c` example demonstrates how to build and execute a complete function using the encoder.

```mermaid
flowchart TD
    subgraph "Function Construction"
        AllocateMemory["Allocate executable memory"]
        EncodeMov["Encode: mov rax, 0x1337"]
        EncodeRet["Encode: ret"]
    end
    
    subgraph "Helper Function"
        AppendInstruction["AppendInstruction()\nCalls ZydisEncoderEncodeInstruction()"]
    end
    
    subgraph "Execution"
        ProtectMemory["Make memory executable\nZyanMemoryVirtualProtect()"]
        CreateFunctionPointer["Create function pointer"]
        ExecuteFunction["Execute JIT-compiled function"]
    end
    
    AllocateMemory --> EncodeMov
    EncodeMov -->|"Uses"| AppendInstruction
    AppendInstruction -->|"Updates buffer position"| EncodeRet
    EncodeRet -->|"Uses"| AppendInstruction
    AppendInstruction --> ProtectMemory
    ProtectMemory --> CreateFunctionPointer
    CreateFunctionPointer --> ExecuteFunction
```

Sources: [examples/EncodeFromScratch.c:27-132]()

This example demonstrates:

1. Allocating memory for the generated code
2. Creating and encoding multiple instructions (`mov rax, 0x1337` and `ret`)
3. Using a helper function to append each instruction to the buffer
4. Making the memory executable using `ZyanMemoryVirtualProtect`
5. Creating a function pointer to the generated code
6. Executing the JIT-compiled function and verifying the result (`0x1337`)

The example shows how to use Zydis to create Just-In-Time compiled code.

## Instruction Rewriting Example

The `RewriteCode.c` example demonstrates how to decode an instruction, modify it, and re-encode it.

```mermaid
flowchart TD
    subgraph "Input"
        ParseArguments["Parse command-line arguments\nto obtain instruction bytes"]
    end
    
    subgraph "Decoding"
        InitDecoder["Initialize decoder\nZydisDecoderInit()"]
        DecodeInstruction["Decode instruction\nZydisDecoderDecodeFull()"]
    end
    
    subgraph "Transformation"
        CreateEncoderRequest["Create encoder request\nZydisEncoderDecodedInstructionToEncoderRequest()"]
        ModifyMnemonic["Modify mnemonic\njz → jnz, add → sub"]
        ModifyOperands["Modify operands\nimm → 0x42, displacement → 0x1337"]
    end
    
    subgraph "Re-encoding"
        EncodeInstruction["Encode modified instruction\nZydisEncoderEncodeInstruction()"]
        DecodeAndFormat["Decode and format new instruction"]
        PrintNewInstruction["Print new instruction"]
    end
    
    ParseArguments --> InitDecoder
    InitDecoder --> DecodeInstruction
    DecodeInstruction --> CreateEncoderRequest
    CreateEncoderRequest --> ModifyMnemonic
    ModifyMnemonic --> ModifyOperands
    ModifyOperands --> EncodeInstruction
    EncodeInstruction --> DecodeAndFormat
    DecodeAndFormat --> PrintNewInstruction
```

Sources: [examples/RewriteCode.c:27-173]()

This example demonstrates:

1. Parsing input bytes from command-line arguments
2. Decoding the instruction using `ZydisDecoderDecodeFull`
3. Creating an encoder request from the decoded instruction using `ZydisEncoderDecodedInstructionToEncoderRequest`
4. Modifying various aspects of the instruction:
   - Changing instruction mnemonics (e.g., `jz` → `jnz`, `add` → `sub`)
   - Modifying immediate values to `0x42`
   - Changing memory operand displacements to `0x1337`
5. Re-encoding the modified instruction with `ZydisEncoderEncodeInstruction`
6. Decoding and formatting the new instruction to verify the changes
7. Outputting the new instruction and its raw bytes

This demonstrates a complete instruction transformation workflow, useful for binary rewriting applications.

## Formatter Customization Examples

Zydis provides extensive formatter customization capabilities to control how instructions are presented.

### Custom Symbol Resolution

The `Formatter01.c` example demonstrates how to customize the formatter to resolve memory addresses to symbolic names.

```mermaid
flowchart TD
    subgraph "Symbol Table"
        SymbolTable["Static Symbol Table\nAddress → Symbol Name mapping"]
    end
    
    subgraph "Formatter Hook"
        ZydisFormatterPrintAddressAbsolute["Custom print_address_absolute hook"]
        LookupSymbol["Look up address in symbol table"]
        FormatSymbol["Format address as symbol name"]
        DefaultFormatter["Call default formatter\nfor non-symbolic addresses"]
    end
    
    subgraph "Disassembly"
        InitFormatter["Initialize formatter"]
        InstallHook["Install custom hook\nZydisFormatterSetHook()"]
        DisassembleLoop["Disassemble and format instruction"]
    end
    
    SymbolTable --> LookupSymbol
    LookupSymbol --> FormatSymbol
    FormatSymbol --> DefaultFormatter
    ZydisFormatterPrintAddressAbsolute -->|"Contains"| LookupSymbol
    
    InitFormatter --> InstallHook
    InstallHook -->|"Sets"| ZydisFormatterPrintAddressAbsolute
    InstallHook --> DisassembleLoop
```

Sources: [examples/Formatter01.c:27-168]()

This example demonstrates:

1. Creating a symbol table mapping addresses to symbolic names
2. Implementing a custom formatter hook function that:
   - Calculates the absolute address
   - Looks up the address in the symbol table
   - Formats the address as a symbol name if found
   - Defaults to the standard formatter if no symbol is found
3. Installing the custom hook using `ZydisFormatterSetHook`
4. Using the customized formatter to disassemble code

This technique is useful for creating more readable disassembly with symbolic references.

### Mnemonic Aliasing and Operand Suppression

The `Formatter02.c` example demonstrates rewriting instruction mnemonics based on immediate values and suppressing those immediate operands.

```mermaid
flowchart TD
    subgraph "Instruction Aliases"
        ConditionCodes["Condition Code Strings\nMapping numeric codes to readable names"]
    end
    
    subgraph "Custom Formatter Hooks"
        PrintMnemonicHook["Custom mnemonic printer\nRewrite CMPPS/CMPPD instructions"]
        SuppressImmediateHook["Custom immediate formatter\nOmit condition code operand"]
    end
    
    subgraph "Formatting Process"
        DetectInstruction["Detect CMPPS/CMPPD instructions"]
        GetConditionCode["Extract condition code from immediate"]
        RewriteMnemonic["Rewrite mnemonic with condition suffix"]
        SignalSkip["Signal to skip immediate operand"]
    end
    
    subgraph "Result"
        Original["Original: vcmppd xmm1, xmm2, xmm3, 0x17"]
        Rewritten["Rewritten: vcmpord_spd xmm1, xmm2, xmm3"]
    end
    
    ConditionCodes --> RewriteMnemonic
    
    PrintMnemonicHook -->|"Contains"| DetectInstruction
    DetectInstruction --> GetConditionCode
    GetConditionCode --> RewriteMnemonic
    RewriteMnemonic --> SignalSkip
    
    SignalSkip --> SuppressImmediateHook
    SuppressImmediateHook --> Rewritten
    
    Original -->|"Transformation"| Rewritten
```

Sources: [examples/Formatter02.c:27-270]()

This example demonstrates:

1. Creating a mapping of condition codes to human-readable strings
2. Implementing two custom formatter hooks:
   - A mnemonic printer that rewrites `CMPPS/CMPPD` instructions to use human-readable condition names
   - An immediate formatter that suppresses the condition code operand when it's been incorporated into the mnemonic
3. Using custom user data to communicate between hooks
4. Comparing the output with and without the hooks

This technique is useful for creating more readable assembly by using instruction aliases and removing redundant operands.

### Tokenized Instruction Formatting

The `Formatter03.c` example demonstrates the tokenization capabilities of the Zydis formatter.

```mermaid
flowchart LR
    subgraph "Input"
        Instruction["vcmpps k2 {k7}, zmm2, dword ptr..."]
    end
    
    subgraph "Tokenization"
        ZydisFormatterTokenizeInstruction["ZydisFormatterTokenizeInstruction()"]
    end
    
    subgraph "Token Enumeration"
        GetToken["Get token"]
        GetTokenValue["ZydisFormatterTokenGetValue()"]
        NextToken["ZydisFormatterTokenNext()"]
    end
    
    subgraph "Token Types"
        Mnemonic["MNEMONIC: \"vcmpps\""]
        Register["REGISTER: \"k2\""]
        Decorator["DECORATOR: \"{k7}\""]
        OtherTokens["Other tokens..."]
    end
    
    Instruction --> ZydisFormatterTokenizeInstruction
    ZydisFormatterTokenizeInstruction --> GetToken
    GetToken --> GetTokenValue
    GetTokenValue --> NextToken
    NextToken -->|"Loop"| GetToken
    
    GetTokenValue -->|"Categorizes as"| Mnemonic
    GetTokenValue -->|"Categorizes as"| Register
    GetTokenValue -->|"Categorizes as"| Decorator
    GetTokenValue -->|"Categorizes as"| OtherTokens
```

Sources: [examples/Formatter03.c:27-131]()

This example demonstrates:

1. Setting up a formatter with custom properties
2. Using `ZydisFormatterTokenizeInstruction` to break an instruction into tokens
3. Iterating through the tokens using `ZydisFormatterTokenNext`
4. Retrieving token types and values using `ZydisFormatterTokenGetValue`
5. Displaying each token with its type and text

Tokenized formatting is useful for syntax highlighting, custom assembly language renderers, and specialized analysis tools that need to process individual components of instructions.

## Example Code Relationship to Zydis Components

The following diagram shows how the example code relates to the core components of the Zydis library:

```mermaid
flowchart TD
    subgraph "Zydis Core Components"
        Decoder["Decoder\nZydisDecoder"]
        Encoder["Encoder\nZydisEncoder"]
        Formatter["Formatter\nZydisFormatter"]
    end
    
    subgraph "Basic Examples"
        DisassembleSimple["DisassembleSimple.c\nAll-in-one API"]
        Disassemble["Disassemble.c\nDetailed disassembly"]
    end
    
    subgraph "Encoder Examples"
        EncodeMov["EncodeMov.c\nSingle instruction encoding"]
        EncodeFromScratch["EncodeFromScratch.c\nFunction building"]
    end
    
    subgraph "Advanced Examples"
        RewriteCode["RewriteCode.c\nInstruction transformation"]
        WinKernel["ZydisWinKernel.c\nKernel mode usage"]
    end
    
    subgraph "Formatter Examples"
        Formatter01["Formatter01.c\nSymbol resolution"]
        Formatter02["Formatter02.c\nMnemonic aliasing"]
        Formatter03["Formatter03.c\nTokenization"]
    end
    
    Decoder -->|"Used by"| DisassembleSimple
    Decoder -->|"Used by"| Disassemble
    Decoder -->|"Used by"| WinKernel
    Decoder -->|"Used by"| RewriteCode
    
    Encoder -->|"Used by"| EncodeMov
    Encoder -->|"Used by"| EncodeFromScratch
    Encoder -->|"Used by"| RewriteCode
    
    Formatter -->|"Used by"| Disassemble
    Formatter -->|"Used by"| WinKernel
    Formatter -->|"Used by"| RewriteCode
    Formatter -->|"Used by"| Formatter01
    Formatter -->|"Used by"| Formatter02
    Formatter -->|"Used by"| Formatter03
    
    DisassembleSimple -->|"Uses simplified API wrapping"| Decoder
    DisassembleSimple -->|"Uses simplified API wrapping"| Formatter
```

Sources: All example files

## Common Code Patterns

Across the Zydis example code, several common patterns emerge:

| Pattern | Description | Example File |
|---------|-------------|--------------|
| **Decoder Initialization** | Initialize the decoder with machine mode and stack width | [examples/Disassemble.c:49-50]() |
| **Formatter Initialization** | Initialize formatter with style (typically Intel) | [examples/Disassemble.c:54-55]() |
| **Decoder Loop** | Iterative decoding until end of buffer or error | [examples/Disassemble.c:65-79]() |
| **Encoder Request Setup** | Initialize encoder request with mnemonic and operands | [examples/EncodeMov.c:39-48]() |
| **Error Handling** | Check for success/failure using ZYAN_SUCCESS/ZYAN_FAILED | [examples/RewriteCode.c:49-56]() |
| **Formatter Hooks** | Install custom formatter functions for specialized output | [examples/Formatter01.c:111-113]() |

These patterns provide templates for implementing common Zydis functionality in your own applications.

---

# Page: Fuzzing Infrastructure

# Fuzzing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/porting-guide-v3-v4.md](assets/porting-guide-v3-v4.md)
- [tests/cases/vexc4_025.in](tests/cases/vexc4_025.in)
- [tests/cases/vexc4_025.out](tests/cases/vexc4_025.out)
- [tests/crash_tool.py](tests/crash_tool.py)
- [tests/enc_test_cases.json](tests/enc_test_cases.json)
- [tests/re_enc_test_cases.json](tests/re_enc_test_cases.json)
- [tests/zydis_encoder_types.py](tests/zydis_encoder_types.py)
- [tools/ZydisFuzzDecoder.c](tools/ZydisFuzzDecoder.c)
- [tools/ZydisFuzzEncoder.c](tools/ZydisFuzzEncoder.c)
- [tools/ZydisFuzzShared.c](tools/ZydisFuzzShared.c)

</details>



## Introduction

The Zydis Fuzzing Infrastructure provides a systematic approach for testing and validating the robustness and correctness of the Zydis disassembler and encoder libraries. This infrastructure encompasses specialized tools, shared components, and test cases designed to find edge cases, inconsistencies, and potential errors in the decoding, encoding, and formatting of x86/x86-64 instructions.

The primary objectives of the fuzzing infrastructure are:

1. Discover bugs and edge cases in instruction handling
2. Validate the correctness of instruction decoding and encoding
3. Ensure consistency between encoding and decoding operations
4. Test formatter output accuracy and stability
5. Generate regression tests from discovered issues

For information about the command-line tools built on Zydis, see [Command-line Tools](#5.1).

## Architecture Overview

The fuzzing infrastructure consists of shared components, specialized fuzz targets, and supporting tools that work together to test different aspects of the Zydis library.

### Fuzzing System Architecture

```mermaid
graph TD
    subgraph "Fuzzing Infrastructure"
        ZydisFuzzShared["ZydisFuzzShared\nCommon framework"]
        ZydisFuzzTarget["ZydisFuzzTarget\nTarget interface"]
        ZydisFuzzDecoder["ZydisFuzzDecoder\nDecoder target"]
        ZydisFuzzEncoder["ZydisFuzzEncoder\nEncoder target"]
    end
    
    subgraph "Input Handling"
        ZydisStdinRead["ZydisStdinRead\nStandalone input"]
        ZydisLibFuzzerRead["ZydisLibFuzzerRead\nLibFuzzer input"]
    end
    
    subgraph "Validation"
        ValidateEnumRanges["ZydisValidateEnumRanges"]
        ValidateInstructionIdentity["ZydisValidateInstructionIdentity"]
        ReEncodeInstruction["ZydisReEncodeInstruction"]
    end
    
    subgraph "Zydis Core"
        ZydisDecoder["ZydisDecoder"]
        ZydisEncoder["ZydisEncoder"]
        ZydisFormatter["ZydisFormatter"]
    end
    
    ZydisFuzzShared --> ZydisFuzzTarget
    ZydisFuzzTarget --> ZydisFuzzDecoder
    ZydisFuzzTarget --> ZydisFuzzEncoder
    
    ZydisStdinRead --> ZydisFuzzShared
    ZydisLibFuzzerRead --> ZydisFuzzShared
    
    ZydisFuzzShared --> ValidateEnumRanges
    ZydisFuzzShared --> ValidateInstructionIdentity
    ZydisFuzzShared --> ReEncodeInstruction
    
    ZydisFuzzDecoder --> ZydisDecoder
    ZydisFuzzDecoder --> ZydisFormatter
    ZydisFuzzEncoder --> ZydisEncoder
    
    ValidateInstructionIdentity --> ZydisDecoder
    ReEncodeInstruction --> ZydisEncoder
```

Sources: [tools/ZydisFuzzShared.c](), [tools/ZydisFuzzDecoder.c](), [tools/ZydisFuzzEncoder.c]()

### Key Components

1. **Shared Framework (`ZydisFuzzShared.c`)**
   - Provides common utilities and entry points for all fuzz targets
   - Implements input stream abstractions for different fuzzing engines
   - Contains validation functions for ensuring instruction correctness

2. **Fuzz Targets**
   - **Decoder Target (`ZydisFuzzDecoder.c`)**: Tests instruction decoding and formatting functionality
   - **Encoder Target (`ZydisFuzzEncoder.c`)**: Tests instruction encoding and re-encoding operations

3. **Support Tools**
   - **Crash Conversion Tool (`crash_tool.py`)**: Converts between binary crash files and JSON test cases
   - **Test Case Collections**: Predefined inputs for regression testing

## Shared Fuzzing Framework

The foundation of the fuzzing infrastructure is implemented in `ZydisFuzzShared.c`, which provides common functionality used by all fuzz targets.

### Stream Reading Abstractions

The framework includes stream reading abstractions to handle different input sources:

| Function | Purpose | Implementation Details |
|----------|---------|------------------------|
| `ZydisStdinRead` | Reads from standard input | Uses direct system calls when possible for better fuzzing stability |
| `ZydisLibFuzzerRead` | Provides interface for LibFuzzer | Uses a context structure to track buffer position |

These abstractions allow the same fuzz target to be used with different fuzzing engines while maintaining consistent behavior.

Sources: [tools/ZydisFuzzShared.c:50-85]()

### Validation Utilities

The framework provides several validation functions to ensure correctness:

| Function | Purpose |
|----------|---------|
| `ZydisValidateEnumRanges` | Checks that all enum values in decoded instructions are within valid ranges |
| `ZydisValidateImmediateSize` | Validates that immediate operand sizes match expected values |
| `ZydisValidateInstructionIdentity` | Compares two decoded instructions for functional equivalence |
| `ZydisReEncodeInstruction` | Tests decode-encode-decode roundtrip to ensure consistency |
| `ZydisPrintInstruction` | Formats and prints instructions for debugging |

These validation functions implement the core logic for detecting issues during fuzzing.

Sources: [tools/ZydisFuzzShared.c:139-520]()

## Fuzzing Workflow

The fuzzing process follows a structured workflow from input generation to issue detection and analysis:

```mermaid
flowchart LR
    subgraph "Input Sources"
        RandomInput["Random Input"]
        Mutations["Input Mutations"]
        TestCases["Test Cases\nJSON format"]
    end
    
    subgraph "Fuzzing Process"
        ZydisFuzzTarget["ZydisFuzzTarget"]
        ZydisStreamRead["ZydisStreamRead\nInput abstraction"]
        ProcessFuzzData["Process Fuzz Data"]
        Validate["Validate Results"]
    end
    
    subgraph "Output Processing"
        CrashFiles["Crash Files\nBinary format"]
        crash_tool["crash_tool.py\nConversion tool"]
        RegressionTests["Regression Tests\nJSON format"]
    end
    
    RandomInput --> ZydisStreamRead
    Mutations --> ZydisStreamRead
    TestCases --> ZydisStreamRead
    
    ZydisStreamRead --> ZydisFuzzTarget
    ZydisFuzzTarget --> ProcessFuzzData
    ProcessFuzzData --> Validate
    
    Validate --"Error detected"--> CrashFiles
    CrashFiles --> crash_tool
    crash_tool --> RegressionTests
    RegressionTests --> TestCases
```

Sources: [tools/ZydisFuzzShared.c:522-592](), [tests/crash_tool.py]()

## Fuzz Targets

### Decoder Fuzzing

The decoder fuzzing target (`ZydisFuzzDecoder.c`) tests the instruction decoding and formatting functionality of Zydis.

#### Decoder Fuzzing Process

```mermaid
flowchart TD
    subgraph "ZydisFuzzDecoder Target"
        InputControl["Control Block\nMachine mode, decoder modes, formatter style"]
        InputBytes["Instruction Bytes"]
        DecoderInit["ZydisDecoderInit"]
        FormatterInit["ZydisFormatterInit"]
        DecodeInstruction["ZydisDecoderDecodeFull"]
        ValidateEnums["ZydisValidateEnumRanges"]
        FormatInstruction["ZydisFormatterFormatInstruction"]
        TokenizeInstruction["ZydisFormatterTokenizeInstruction"]
        UtilityTesting["Test Register & Address Functions"]
    end
    
    InputControl --> DecoderInit
    InputControl --> FormatterInit
    InputBytes --> DecodeInstruction
    DecoderInit --> DecodeInstruction
    DecodeInstruction --> ValidateEnums
    ValidateEnums --> FormatInstruction
    FormatterInit --> FormatInstruction
    FormatInstruction --> TokenizeInstruction
    TokenizeInstruction --> UtilityTesting
```

Sources: [tools/ZydisFuzzDecoder.c:61-201]()

The decoder fuzzing process:

1. Parses a control block from the input that configures:
   - Machine mode and stack width
   - Decoder modes (e.g., KNC, AVX)
   - Formatter style and properties

2. Initializes the decoder and formatter with the specified configuration

3. Decodes an instruction from the input bytes

4. Validates that all enum values in the decoded instruction are within valid ranges

5. Formats the instruction to text and tokenizes it

6. Tests additional utilities including register functions and address calculations

### Encoder Fuzzing

The encoder fuzzing target (`ZydisFuzzEncoder.c`) tests the instruction encoding functionality of Zydis.

#### Encoder Fuzzing Process

```mermaid
flowchart TD
    subgraph "ZydisFuzzEncoder Target"
        EncoderRequest["ZydisEncoderRequest\nFrom fuzz input"]
        RequestSanitization["Request Sanitization\nFix invalid values"]
        EncodeInstruction["ZydisEncoderEncodeInstruction"]
        EncodedBytes["Encoded Instruction\nMachine code bytes"]
        DecoderInit["ZydisDecoderInit"]
        DecodeResults["ZydisDecoderDecodeFull"]
        CompareResults["ZydisCompareRequestToInstruction"]
        ReEncodeTest["ZydisReEncodeInstruction"]
    end
    
    EncoderRequest --> RequestSanitization
    RequestSanitization --> EncodeInstruction
    EncodeInstruction --> EncodedBytes
    EncodedBytes --> DecodeResults
    DecoderInit --> DecodeResults
    DecodeResults --> CompareResults
    EncoderRequest --> CompareResults
    CompareResults --> ReEncodeTest
```

Sources: [tools/ZydisFuzzEncoder.c:203-315](), [tools/ZydisFuzzEncoder.c:40-200]()

The encoder fuzzing process:

1. Parses an encoder request from the input including:
   - Machine mode
   - Instruction mnemonic
   - Operands (registers, memory, immediate values)
   - Encoding options

2. Sanitizes the request to ensure valid values:
   - Limits operand count
   - Sanitizes enum values
   - Handles special cases

3. Encodes the instruction to machine code

4. Decodes the resulting bytes

5. Compares the original request with the decoded instruction

6. Tests re-encoding to validate roundtrip consistency

## Fuzzing Modes

The fuzzing infrastructure supports multiple fuzzing engines through compilation options.

### Mode Comparison

| Mode | Define | Entry Point | Input Source | Purpose |
|------|--------|-------------|--------------|---------|
| LibFuzzer | `ZYDIS_LIBFUZZER` | `LLVMFuzzerTestOneInput` | In-memory buffer | Integration with LLVM's LibFuzzer |
| AFL | `ZYDIS_FUZZ_AFL_FAST` | `main` with `__AFL_LOOP` | Standard input | Integration with American Fuzzy Lop |
| Standalone | None | `main` | Standard input | Manual testing and reproduction |

Sources: [tools/ZydisFuzzShared.c:543-592]()

### Mode Selection

The fuzzing infrastructure uses conditional compilation to support different fuzzing engines:

```
#ifdef ZYDIS_LIBFUZZER
    // LibFuzzer integration
#else
    #ifdef ZYDIS_FUZZ_AFL_FAST
        // AFL integration with persistent mode
    #else
        // Standalone mode
    #endif
#endif
```

This approach allows the same core fuzzing logic to be used with different fuzzing engines without code duplication.

Sources: [tools/ZydisFuzzShared.c:543-592]()

## Tools and Utilities

### Crash Conversion Tool

The fuzzing infrastructure includes a Python-based crash conversion tool (`crash_tool.py`) for analyzing and reproducing issues.

#### Crash Tool Functionality

```mermaid
flowchart LR
    subgraph "Crash Tool Functions"
        BinaryCrash["Binary Crash File"]
        JsonTestCase["JSON Test Case"]
        
        ConvertToJson["convert_enc_crash_to_json\nconvert_re_enc_crash_to_json"]
        ConvertToBinary["convert_enc_json_to_crash\nconvert_re_enc_json_to_crash"]
    end
    
    BinaryCrash --> ConvertToJson
    ConvertToJson --> JsonTestCase
    JsonTestCase --> ConvertToBinary
    ConvertToBinary --> BinaryCrash
```

Sources: [tests/crash_tool.py:14-310]()

The crash conversion tool provides:

- Bidirectional conversion between binary crash files and JSON test cases
- Support for both encoder and re-encoder test cases
- Integration with ZydisInfo for generating instruction descriptions
- Command-line options for extracting and appending test cases

### Test Case Collections

The fuzzing infrastructure maintains JSON-based test case collections for regression testing:

| File | Purpose | Format |
|------|---------|--------|
| `enc_test_cases.json` | Encoder test cases | JSON array of encoder requests |
| `re_enc_test_cases.json` | Re-encoder test cases | JSON array of machine code samples |

These collections serve as regression tests and document supported instruction forms.

Sources: [tests/enc_test_cases.json](), [tests/re_enc_test_cases.json]()

## Testing and Development Workflow

### Running Fuzzers

To use the fuzzing infrastructure:

1. Build the fuzzing targets with appropriate compilation options:
   - For LibFuzzer: compile with `-DZYDIS_LIBFUZZER`
   - For AFL: compile with `-DZYDIS_FUZZ_AFL_FAST`
   - For standalone: no special options needed

2. Run the appropriate fuzzer:
   - LibFuzzer: `./ZydisFuzzDecoder corpus/ -max_len=32`
   - AFL: `afl-fuzz -i input/ -o output/ -- ./ZydisFuzzDecoder`
   - Standalone: `./ZydisFuzzDecoder < input_file`

### Managing Crashes

When a fuzzer discovers an issue:

1. Convert the crash file to a JSON test case:
   ```
   python crash_tool.py enc crash crash_file test_case.json --zydis-info /path/to/ZydisInfo
   ```

2. Analyze the test case to understand the issue

3. Add the test case to the appropriate test suite

4. Fix the issue in the Zydis library

5. Verify the fix by running the test case through the fuzzer

This workflow ensures issues are systematically discovered, analyzed, and fixed, while maintaining a comprehensive regression test suite.

Sources: [tools/ZydisFuzzShared.c](), [tests/crash_tool.py]()

## Conclusion

The Zydis Fuzzing Infrastructure provides comprehensive testing coverage for the core components of the Zydis library. By supporting multiple fuzzing engines and offering tools for analysis and reproduction, it enables both automated continuous testing and detailed investigation of specific issues.

This infrastructure has been instrumental in identifying edge cases in instruction handling, ensuring Zydis remains a reliable and robust disassembly library for x86/x86-64 architectures.

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Doxyfile.meson.in](Doxyfile.meson.in)
- [assets/version-bump-checklist.txt](assets/version-bump-checklist.txt)
- [dependencies/zycore.wrap](dependencies/zycore.wrap)
- [examples/meson.build](examples/meson.build)
- [man/meson.build](man/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [tests/cases/vexc4_025.in](tests/cases/vexc4_025.in)
- [tests/cases/vexc4_025.out](tests/cases/vexc4_025.out)
- [tests/crash_tool.py](tests/crash_tool.py)
- [tests/enc_test_cases.json](tests/enc_test_cases.json)
- [tests/re_enc_test_cases.json](tests/re_enc_test_cases.json)
- [tests/zydis_encoder_types.py](tests/zydis_encoder_types.py)

</details>



This document outlines the testing framework and continuous integration (CI) setup used by the Zydis project to ensure code quality and prevent regressions. It covers test organization, CI configurations, and fuzzing infrastructure used to verify the correct functioning of the x86/x86-64 disassembler and encoder.

## Test Framework Overview

Zydis employs several types of tests to verify the correctness of different components, particularly focusing on the decoder, encoder, and formatter functionality.

```mermaid
flowchart TD
    subgraph "Test Framework"
        DecoderTests["Decoder Tests"]
        EncoderTests["Encoder Tests"]
        ReEncoderTests["Re-encoder Tests"]
        FuzzTargets["Fuzz Targets"]
    end

    subgraph "Test Data"
        TestCases["Test Case Files\n(.in/.out pairs)"]
        EncoderJSON["Encoder Test Cases\n(JSON)"]
        ReEncoderJSON["Re-encoder Test Cases\n(JSON)"]
        CrashFiles["Crash Files"]
    end

    subgraph "Test Utilities"
        CrashTool["crash_tool.py\nConversion Utility"]
    end

    DecoderTests --> TestCases
    EncoderTests --> EncoderJSON
    ReEncoderTests --> ReEncoderJSON
    FuzzTargets --> CrashFiles
    CrashFiles --> CrashTool
    CrashTool --> EncoderJSON
    CrashTool --> ReEncoderJSON
```

Sources: [tests/enc_test_cases.json](), [tests/re_enc_test_cases.json](), [tests/crash_tool.py]()

### Decoder Tests

Decoder tests focus on verifying that Zydis correctly interprets machine code and translates it into the appropriate instruction representation. These tests consist of input/output file pairs:

- `.in` files: Contain raw machine code bytes or hex representation
- `.out` files: Contain the expected disassembler output, including detailed instruction information

Example test case:

| Input (vexc4_025.in) | Output (vexc4_025.out) |
|--------------------|------------------------|
| `-64 C4E25A5EDE` | Detailed disassembly output, including mnemonic (`tdpbsud`), encoding details, operands, etc. |

Sources: [tests/cases/vexc4_025.in](), [tests/cases/vexc4_025.out]()

### Encoder Tests

Encoder tests verify that Zydis can correctly generate machine code from instruction specifications. These tests are stored in a JSON file containing test case objects with the following fields:

- `machine_mode`: CPU mode (e.g., `ZYDIS_MACHINE_MODE_LONG_64`)
- `allowed_encodings`: Encoding types to use
- `mnemonic`: Instruction mnemonic
- `operands`: Array of operand specifications
- Additional instruction properties (prefixes, branch types, etc.)

Sources: [tests/enc_test_cases.json]()

### Re-Encoder Tests

Re-encoder tests verify the round-trip conversion process: decoding machine code to an instruction and then re-encoding it back to machine code. The test cases include:

- `machine_mode`: CPU mode
- `stack_width`: Stack width setting
- `payload`: Hex-encoded machine code bytes
- `description`: Human-readable description of the instruction

Sources: [tests/re_enc_test_cases.json]()

## Test Utilities

Zydis includes specialized utilities to support the testing process, especially for debugging and fuzz test integration.

### Crash Tool

The `crash_tool.py` utility provides bidirectional conversion between binary crash files (produced during fuzzing) and human-readable JSON test cases. This allows developers to:

1. Convert fuzzer-generated crashes into readable test cases for inspection
2. Add new test cases derived from crashes to prevent regressions
3. Convert JSON test specifications back to binary format for testing

```mermaid
flowchart LR
    subgraph "Input Formats"
        CrashFile["Binary Crash File"]
        JSONSpec["JSON Test Specification"]
    end

    subgraph "crash_tool.py"
        direction LR
        EncoderCrashToJSON["convert_enc_crash_to_json()"]
        ReEncoderCrashToJSON["convert_re_enc_crash_to_json()"]
        JSONToCrash["convert_enc_json_to_crash()"]
        ReEncJSONToCrash["convert_re_enc_json_to_crash()"]
    end

    subgraph "Output Formats"
        NewJSONSpec["JSON Test Case"]
        NewCrashFile["Binary Test Input"]
    end

    CrashFile --> EncoderCrashToJSON
    CrashFile --> ReEncoderCrashToJSON
    JSONSpec --> JSONToCrash
    JSONSpec --> ReEncJSONToCrash
    
    EncoderCrashToJSON --> NewJSONSpec
    ReEncoderCrashToJSON --> NewJSONSpec
    JSONToCrash --> NewCrashFile
    ReEncJSONToCrash --> NewCrashFile
```

The tool can be invoked with different parameters to handle both encoder and re-encoder test cases:

```
python crash_tool.py [enc|re-enc] [crash|json] input_file output_file [--zydis-info path] [--extract-single N] [--append]
```

Sources: [tests/crash_tool.py:1-309](), [tests/zydis_encoder_types.py]()

## Continuous Integration

Zydis uses GitHub Actions as its CI platform, with a comprehensive matrix of configurations to ensure compatibility across different platforms, build systems, and feature sets.

```mermaid
flowchart TD
    subgraph "GitHub Actions CI Workflow"
        direction TB
        CheckoutCode["Checkout Code\nwith Submodules"]
        
        subgraph "Build Systems"
            CMakeBuilds["CMake Builds + Tests"]
            MesonBuilds["Meson Builds + Tests"]
            MSBuildBuilds["MSBuild Builds"]
            AmalgamatedBuild["Amalgamated Build"]
        end
        
        subgraph "Platforms"
            Windows["Windows"]
            Ubuntu["Ubuntu"]
            macOS["macOS"]
        end
        
        subgraph "Configurations"
            DefaultBuild["Default Build"]
            NoLibCBuild["No LibC Build"]
            MinimalMode["Minimal Mode"]
            DisabledEncoder["Disabled Encoder"]
            ClangCLBuild["ClangCL Build"]
        end
        
        subgraph "Fuzzing"
            ASan["Address Sanitizer"]
            UBSan["Undefined Behavior Sanitizer"]
            MSan["Memory Sanitizer"]
        end
    end
    
    CheckoutCode --> CMakeBuilds
    CheckoutCode --> MesonBuilds
    CheckoutCode --> MSBuildBuilds
    CheckoutCode --> AmalgamatedBuild
    CheckoutCode --> Fuzzing
    
    Windows --- CMakeBuilds
    Windows --- MesonBuilds
    Windows --- MSBuildBuilds
    Ubuntu --- CMakeBuilds
    Ubuntu --- MesonBuilds
    Ubuntu --- AmalgamatedBuild
    Ubuntu --- Fuzzing
    macOS --- CMakeBuilds
    macOS --- MesonBuilds
    
    DefaultBuild --- CMakeBuilds
    DefaultBuild --- MesonBuilds
    NoLibCBuild --- CMakeBuilds
    NoLibCBuild --- MesonBuilds
    MinimalMode --- CMakeBuilds
    MinimalMode --- MesonBuilds
    DisabledEncoder --- CMakeBuilds
    ClangCLBuild --- CMakeBuilds
    
    Fuzzing --> ASan
    Fuzzing --> UBSan
    Fuzzing --> MSan
```

Sources: [.github/workflows/main.yml:1-169]()

### CMake Build and Tests

This job uses CMake to build Zydis and run the test suite with various configurations:

- Regular builds on Windows, macOS, and Ubuntu
- No-LibC builds (for environments without standard library)
- Minimal mode with disabled encoder
- ClangCL builds on Windows

Command example:
```bash
cmake -B build -DZYDIS_BUILD_TESTS=ON -DZYAN_DEV_MODE=ON [configuration flags] .
cmake --build build --config Release -j2
cd build && ctest -C Release --output-on-failure
```

Sources: [.github/workflows/main.yml:10-53]()

### Meson Build and Tests

This job uses Meson to build Zydis and run tests with various configurations, similar to the CMake builds:

- Debug and release builds
- Default settings and No-LibC builds
- Specialized minimal configuration

Command example:
```bash
meson setup build-[flavor] --buildtype=[flavor] [configuration flags]
meson compile -C build-[flavor]
meson test -C build-[flavor]
```

Sources: [.github/workflows/main.yml:55-107](), [meson.build:1-340]()

### MSBuild Build

Builds Zydis using Visual Studio's build system on Windows:

- User-mode builds
- Kernel-mode builds

Sources: [.github/workflows/main.yml:109-126]()

### Amalgamated Build

Tests the amalgamated distribution, which combines all Zydis source files into a single file for easier integration:

```bash
./assets/amalgamate.py
cd amalgamated-dist
gcc -shared -I. -fPIC -olibzydis.so Zydis.c
```

Sources: [.github/workflows/main.yml:128-142](), [assets/version-bump-checklist.txt]()

## Fuzzing Infrastructure

Zydis uses OSS-Fuzz for continuous fuzzing with multiple sanitizers. The CI runs short fuzzing sessions to quickly catch obvious issues.

```mermaid
flowchart TD
    subgraph "OSS-Fuzz Integration"
        FuzzTargets["Fuzz Targets"]
        BuildFuzzers["Build Fuzzers"]
        RunFuzzers["Run Fuzzers (10 min)"]
    end
    
    subgraph "Sanitizers"
        ASan["Address Sanitizer\nDetects memory errors"]
        UBSan["Undefined Behavior Sanitizer\nDetects undefined behavior"]
        MSan["Memory Sanitizer\nDetects uninitialized reads"]
    end
    
    subgraph "Crash Processing"
        DetectCrash["Detect Crash"]
        UploadArtifact["Upload Crash as Artifact"]
        ConvertCrash["Convert to Test Case\nusing crash_tool.py"]
    end
    
    FuzzTargets --> BuildFuzzers
    BuildFuzzers --> ASan
    BuildFuzzers --> UBSan
    BuildFuzzers --> MSan
    
    ASan --> RunFuzzers
    UBSan --> RunFuzzers
    MSan --> RunFuzzers
    
    RunFuzzers --> DetectCrash
    DetectCrash --> UploadArtifact
    UploadArtifact --> ConvertCrash
```

The fuzzing job in CI:
1. Builds fuzzers with different sanitizers (Address, Undefined Behavior, Memory)
2. Runs fuzzers for a limited time (600 seconds)
3. Uploads any crash artifacts found during fuzzing

Sources: [.github/workflows/main.yml:143-169]()

## Test Configuration Options

Zydis provides several build-time options to configure testing, available in both CMake and Meson build systems:

| Option | Description | Default |
|--------|-------------|---------|
| `ZYDIS_BUILD_TESTS` (CMake)<br>`tests` (Meson) | Build test suite | Auto |
| `ZYAN_DEV_MODE` (CMake) | Enable development mode | OFF |
| `ZYDIS_MINIMAL_MODE` | Enable minimal mode | OFF |
| `ZYAN_NO_LIBC`<br>`nolibc` (Meson) | Build without libc dependency | OFF |
| `llvm-fuzz` (Meson) | Enable LLVM libfuzzer mode | OFF |

Sources: [.github/workflows/main.yml:10-53](), [meson_options.txt:69-87](), [meson.build:29-66]()

## Test Suite Structure

The test suite is organized into several components:

1. **Decoder tests**: Test cases that verify the decoder functionality
2. **Encoder tests**: Test cases for the instruction encoder
3. **Re-encoder tests**: Tests that validate the round-trip process
4. **Fuzz targets**: Special-purpose builds for fuzzing

The Meson build system configures tests conditionally based on which features are enabled:

```
if decoder.enabled() and formatter.enabled()
  # Decoder and formatter tests
endif

if encoder.enabled()
  # Encoder tests
endif
```

Sources: [examples/meson.build:1-28]()

## Version Handling

When making version changes, several files need to be updated to maintain consistency:

- CMakeLists (VERSION)
- Doxyfile
- resources/VersionInfo.rc (4 locations)
- include/Zydis/Zydis.h (ZYDIS_VERSION macro)
- Create a tagged release of Zycore
- Sync revision in dependencies/zycore.wrap
- Create a tagged release of Zydis

Sources: [assets/version-bump-checklist.txt:1-8](), [dependencies/zycore.wrap:1-11]()

## Documentation Tests

In addition to functional tests, Zydis also builds documentation as part of CI:

- **API Documentation**: Generated using Doxygen
- **Man Pages**: Generated using Ronn

These ensure that documentation stays up-to-date with code changes.

Sources: [Doxyfile.meson.in:1-26](), [man/meson.build:1-26]()