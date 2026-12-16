<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 1 XED Overview · fetched 2026-11-16 -->

# XED Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datafiles/xed-nops.txt](datafiles/xed-nops.txt)
- [docsrc/Doxyfile.build](docsrc/Doxyfile.build)
- [docsrc/xed-build.txt](docsrc/xed-build.txt)
- [docsrc/xed-doc-top.txt](docsrc/xed-doc-top.txt)
- [examples/xed-examples-util.c](examples/xed-examples-util.c)
- [examples/xed-examples-util.h](examples/xed-examples-util.h)
- [examples/xed.c](examples/xed.c)
- [src/common/xed-version.c](src/common/xed-version.c)

</details>



Intel® X86 Encoder Decoder (Intel® XED) is a comprehensive software library for encoding and decoding x86 instructions. It provides a programmatic interface for analyzing, manipulating, and generating x86 machine code across all x86 instruction set extensions, including the latest Intel® AVX, AVX-512, and APX features.

This document provides a high-level introduction to XED's architecture, core components, and primary use cases. For detailed information about building XED, see [Build System](#2), and for API documentation, see [Runtime APIs](#5).

## Purpose and Capabilities

XED serves several key purposes:

1. **Instruction Decoding**: Convert raw binary instruction bytes into a structured representation
2. **Instruction Encoding**: Generate binary instruction bytes from a structured representation
3. **Disassembly**: Convert binary instructions to human-readable assembly text
4. **Instruction Analysis**: Examine instruction properties, operands, and resource usage

XED supports the full x86 instruction set architecture, including:
- Legacy x86 instructions (16/32-bit modes)
- Intel® 64 architecture extensions
- SIMD extensions (MMX, SSE, AVX, AVX-512)
- Advanced Performance Extensions (APX)
- All addressing modes and operand types

Sources: [docsrc/xed-doc-top.txt:30-62](), [README.md:1-9]()

## System Architecture

XED is organized into several major subsystems that work together to provide its functionality:

```mermaid
graph TB
    subgraph "Build & Code Generation Layer"
        BUILD["Build System<br/>Python-based build orchestration"]
        CODEGEN["Code Generation<br/>Converts ISA definitions to C code"]
    end
    
    subgraph "Data Definition Layer"
        ISA["ISA Definitions<br/>Instruction encodings & semantics"]
        FIELDS["Field Definitions<br/>Operand specifications"]
        CHIPS["Chip Models<br/>Processor feature sets"]
    end
    
    subgraph "Generated C Runtime Layer"
        ILD["Instruction Length Decoder<br/>Fast pattern matching"]
        DEC["Decoder Core<br/>Full instruction analysis"]
        ENC["Generic Encoder<br/>Flexible encoding"]
        ENC2["ENC2 Fast Encoder<br/>High-performance encoding"]
    end
    
    subgraph "Public API Layer"
        API["Public APIs<br/>xed_decoded_inst_t, xed_encoder_request_t"]
        UTILS["Utilities<br/>Disassembly, formatting"]
    end
    
    BUILD --> CODEGEN
    CODEGEN --> ISA
    CODEGEN --> FIELDS
    CODEGEN --> CHIPS
    
    ISA --> CODEGEN
    FIELDS --> CODEGEN
    CHIPS --> CODEGEN
    
    CODEGEN --> ILD
    CODEGEN --> DEC
    CODEGEN --> ENC
    CODEGEN --> ENC2
    
    ILD --> API
    DEC --> API
    ENC --> API
    ENC2 --> API
    
    API --> UTILS
```

Sources: [docsrc/xed-doc-top.txt:307-326](), [docsrc/xed-build.txt:34-49]()

## Core Components

### 1. Instruction Database

XED maintains a comprehensive database of x86 instruction definitions, which includes:

- Instruction encodings and formats
- Operand specifications
- Semantic information (e.g., which flags are affected)
- Processor feature requirements
- Instruction categorization

This database is stored in text files that are processed during the build to generate C code.

Sources: [docsrc/xed-doc-top.txt:168-247]()

### 2. Decoder

The decoder converts binary instruction bytes into a structured representation (`xed_decoded_inst_t`). The decoding process involves:

1. Identifying instruction length and boundaries
2. Parsing prefix bytes, opcode, ModRM, SIB, displacement, and immediate fields
3. Determining the instruction class, form, and operands
4. Extracting semantic information about the instruction

```mermaid
graph LR
    subgraph "Decoder Pipeline"
        RAW["Raw Bytes<br/>(1-15 bytes)"] --> ILD["Instruction Length<br/>Decoder"]
        ILD --> DECODE["Full Decoder"]
        DECODE --> XEDD["xed_decoded_inst_t<br/>Complete instruction info"]
    end
    
    subgraph "Decoded Information"
        XEDD --> ICLASS["Instruction Class<br/>(e.g., ADD, MOV)"]
        XEDD --> OPERANDS["Operand Information<br/>(registers, memory, immediates)"]
        XEDD --> ATTRIBUTES["Instruction Attributes<br/>(e.g., reads/writes flags)"]
        XEDD --> DISASM["Disassembly Text"]
    end
```

Sources: [examples/xed-examples-util.c:628-692](), [docsrc/xed-doc-top.txt:307-326]()

### 3. Encoder

XED provides two encoding interfaces:

1. **Generic Encoder**: A flexible interface that can encode any instruction based on a structured representation (`xed_encoder_request_t`)
2. **ENC2 Fast Encoder**: A high-performance interface with specialized functions for each instruction form

The encoding process involves:

1. Setting up an encoder request with instruction class, operands, and attributes
2. Converting the request into the appropriate binary representation
3. Generating the instruction bytes according to x86 encoding rules

Sources: [docsrc/xed-doc-top.txt:45-57](), [examples/xed-examples-util.c:696-784]()

### 4. Disassembly and Formatting

XED includes utilities for converting decoded instructions into human-readable assembly text. It supports multiple syntax formats:

- Intel syntax
- AT&T/SYSV syntax
- XED's internal format (with detailed resource information)

The disassembly process uses the decoded instruction information to generate appropriate text representation, including mnemonic, operands, and prefixes.

Sources: [examples/xed-examples-util.c:539-577](), [examples/xed.c:19-21]()

## Key Data Structures

XED's API is built around several core data structures:

### 1. xed_decoded_inst_t

The central data structure for representing a decoded instruction. It contains:

- Instruction class and category
- Operand information
- Addressing information
- Semantic details (flags affected, etc.)
- Machine mode and addressing width

```mermaid
graph TD
    subgraph "xed_decoded_inst_t"
        OPVALS["xed_operand_values_t<br/>Common operand fields"]
        INST["xed_inst_t<br/>Static instruction info"]
        OPERANDS["Operand array<br/>Ordered operands"]
        LENGTH["Instruction length"]
        IFORM["Instruction form"]
    end
    
    OPVALS --> REG["Register operands"]
    OPVALS --> MEM["Memory operands"]
    OPVALS --> IMM["Immediate values"]
    OPVALS --> DISP["Displacements"]
    
    INST --> ICLASS["Instruction class"]
    INST --> CATEGORY["Instruction category"]
    INST --> EXTENSION["ISA extension"]
    INST --> ATTRIBUTES["Instruction attributes"]
```

Sources: [docsrc/xed-doc-top.txt:312-326](), [examples/xed-examples-util.c:826-827]()

### 2. xed_encoder_request_t

The structure used to specify an instruction for encoding. It includes:

- Instruction class
- Operand specifications
- Machine mode and addressing width
- Explicit and implicit operands

Sources: [docsrc/xed-doc-top.txt:312-326](), [examples/xed-examples-util.c:724-726]()

## Instruction Set Architecture Support

XED supports the full x86 instruction set architecture, including:

| ISA Feature | Description | Support |
|-------------|-------------|---------|
| Legacy x86 | Base 16/32-bit instructions | Full support |
| Intel® 64 | 64-bit extensions | Full support |
| MMX | Multimedia extensions | Full support |
| SSE/SSE2/SSE3/SSSE3/SSE4 | Streaming SIMD Extensions | Full support |
| AVX/AVX2 | Advanced Vector Extensions | Full support |
| AVX-512 | 512-bit vector extensions | Full support |
| APX | Advanced Performance Extensions | Full support |
| MPX | Memory Protection Extensions | Full support |
| CET | Control-flow Enforcement Technology | Full support |
| AMX | Advanced Matrix Extensions | Full support |
| AVX10 | Converged vector ISA | Full support |

Sources: [docsrc/xed-doc-top.txt:291-306](), [docsrc/xed-doc-top.txt:251-290]()

## CPUID Feature Detection

XED provides a mechanism to map instructions to the processor features required to execute them. This is done through:

1. ISA sets that group related instructions
2. CPUID mappings that link ISA sets to specific processor capabilities
3. Chip models that define which features are available on specific processors

```mermaid
graph LR
    subgraph "Feature Detection System"
        INST["Instruction"] --> ISASET["ISA Set<br/>(e.g., AVX512F_512)"]
        ISASET --> CPUIDGROUP["CPUID Group<br/>(e.g., avx10_enabled + avx10_ver1)"]
        CPUIDGROUP --> CPUIDREC["CPUID Records<br/>(register, leaf, subleaf, bit)"]
        CPUIDREC --> CHIP["Chip Support<br/>(e.g., SPR, EMR)"]
    end
```

Sources: [docsrc/xed-doc-top.txt:330-373]()

## Usage Examples

XED can be used in various ways:

1. **As a library**: Integrate XED into your application for instruction analysis, transformation, or generation
2. **Command-line tool**: Use the `xed` command-line tool for disassembly and analysis
3. **Instruction encoder**: Generate machine code programmatically

Basic usage pattern for decoding:

```c
// Initialize XED tables
xed_tables_init();

// Set up machine state (mode, address width)
xed_state_t state;
xed_state_init(&state, XED_MACHINE_MODE_LONG_64, XED_ADDRESS_WIDTH_64b);

// Decode an instruction
xed_decoded_inst_t xedd;
xed_decoded_inst_zero_set_mode(&xedd, &state);
xed_error_enum_t error = xed_decode(&xedd, bytes, length);

// Access instruction information
if (error == XED_ERROR_NONE) {
    xed_iclass_enum_t iclass = xed_decoded_inst_get_iclass(&xedd);
    unsigned int length = xed_decoded_inst_get_length(&xedd);
    // ...
}
```

Basic usage pattern for encoding:

```c
// Initialize XED tables
xed_tables_init();

// Set up encoder request
xed_encoder_request_t req;
xed_encoder_request_zero_set_mode(&req, &state);
xed_encoder_request_set_iclass(&req, XED_ICLASS_ADD);
// Set operands...

// Encode the instruction
unsigned char buffer[XED_MAX_INSTRUCTION_BYTES];
unsigned int olen;
xed_error_enum_t error = xed_encode(&req, buffer, sizeof(buffer), &olen);
```

Sources: [examples/xed.c:45-65](), [examples/xed.c:103-149]()

## Performance Considerations

XED is designed for high performance, with several optimizations:

1. **Fast instruction length decoder**: Quickly determines instruction boundaries
2. **ENC2 specialized encoder**: Provides high-performance encoding for common cases
3. **Efficient data structures**: Minimizes memory usage and access patterns

For performance-critical applications, consider:

- Using the ENC2 encoder instead of the generic encoder
- Pre-allocating and reusing decoder/encoder objects
- Using the instruction length decoder when only length information is needed

Sources: [docsrc/xed-doc-top.txt:45-57](), [examples/xed-examples-util.c:50-64]()

## Thread Safety

XED is designed to be thread-safe. The library initialization (`xed_tables_init()`) must be called before any other XED functions, but it only needs to be called once per process. After initialization, multiple threads can use XED functions concurrently without additional synchronization.

Each thread should use its own `xed_decoded_inst_t` and `xed_encoder_request_t` objects.

Sources: [docsrc/xed-doc-top.txt:59-61]()

---

