<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/java/Makefile](examples/java/Makefile)
- [include/distorm.h](include/distorm.h)
- [make/win32/resource.rc](make/win32/resource.rc)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.c](src/decoder.c)
- [src/decoder.h](src/decoder.h)

</details>



diStorm3 is a powerful disassembler library for x86/AMD64 architectures that decomposes machine code into structured data rather than just static text. This approach makes it particularly well-suited for binary code analysis, debugging tools, and security applications. As a lightweight (~45KB) and high-performance library with a simple API, diStorm3 offers a comprehensive solution for machine code disassembly with support for multiple programming languages.

## Purpose and Design Philosophy

diStorm3's primary design goal is to provide detailed, accurate disassembly of x86/AMD64 instructions while representing the results in a structured, programmatically accessible format. Unlike traditional disassemblers that produce text output, diStorm3 decomposes instructions into binary structures that contain comprehensive information about each instruction, including:

- Opcode identification
- Operand types and values
- Instruction size and memory addressing
- Prefix information
- CPU flags affected
- Instruction set classification

This structural approach enables advanced binary analysis applications to process disassembled code programmatically rather than parsing text output.

## Key Components and Architecture

diStorm3 consists of several interconnected components that work together to provide its functionality:

```mermaid
graph TD
    subgraph "Core Library"
        decoder["decoder.c - Primary disassembly engine"]
        distorm["distorm.c - Main API implementation"]
        prefix["prefix.c - Instruction prefix handling"]
        operands["operands.c - Operand extraction & analysis"]
        instructions["instructions.c - Instruction lookup & identification"]
        insts["insts.c - Instruction tables & definitions"]
        textdefs["textdefs.c - Text formatting support"]
    end
    
    subgraph "API Layer"
        distorm_decompose["distorm_decompose() - Core disassembly function"]
        distorm_decode["distorm_decode() - Disassembly with text output"]
        distorm_format["distorm_format() - Format structured data as text"]
    end
    
    subgraph "Data Structures"
        CodeInfo["_CodeInfo - Input buffer information"]
        DInst["_DInst - Disassembled instruction"]
        DecodedInst["_DecodedInst - Human-readable instruction"]
        Operand["_Operand - Instruction operand"]
    end
    
    subgraph "Language Bindings"
        python["Python Module (distorm3)"]
        java["Java Binding (jdistorm)"]
        csharp["C# Wrapper"]
    end
    
    decoder --> instructions
    decoder --> prefix
    decoder --> operands
    distorm --> decoder
    instructions --> insts
    
    distorm_decompose --> decoder
    distorm_decode --> decoder
    distorm_decode --> textdefs
    distorm_format --> textdefs
    
    CodeInfo -.-> distorm_decompose
    distorm_decompose -.-> DInst
    distorm_decode -.-> DecodedInst
    DInst --> Operand
    
    python --> distorm_decompose
    python --> distorm_decode
    java --> distorm_decompose
    csharp --> distorm_decompose
```

Sources: [src/decoder.c:1-10](), [include/distorm.h:1-11](), [setup.py:13-27]()

## Disassembly Process Flow

The disassembly process in diStorm3 follows a well-defined pipeline:

```mermaid
flowchart LR
    subgraph "Input"
        code["Machine Code Buffer"]
        offset["Code Offset"]
        decodeType["Decode Type (16/32/64-bit)"]
    end
    
    subgraph "Disassembly Pipeline"
        decode["decode_internal()"]
        decodeInst["decode_inst()"]
        prefixDecode["prefixes_decode()"]
        instLookup["inst_lookup()"]
        operandsExtract["operands_extract()"]
    end
    
    subgraph "Output"
        DInst["_DInst Structure"]
        DecodedInst["_DecodedInst Structure"]
        Format["distorm_format()"]
    end
    
    code --> decode
    offset --> decode
    decodeType --> decode
    
    decode --> decodeInst
    decodeInst --> prefixDecode
    prefixDecode --> instLookup
    instLookup --> operandsExtract
    
    operandsExtract --> DInst
    DInst --> Format
    Format --> DecodedInst
```

Sources: [src/decoder.c:422-435](), [src/decoder.c:87-423]()

## Core Data Structures

diStorm3 uses several key data structures to represent both the input parameters and the disassembly results:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `_CodeInfo` | Input parameters for disassembly | Code buffer, length, offset, decode type |
| `_DInst` | Disassembled instruction representation | Opcode, operands, size, flags, address |
| `_Operand` | Operand information | Type, size, register index |
| `_DecodedInst` | Human-readable formatted instruction | Text representation, offset, size |

Sources: [include/distorm.h:106-117](), [include/distorm.h:149-257](), [include/distorm.h:263-280]()

## Instruction Representation

Instructions are represented in a hierarchical structure that provides detailed information about each aspect of the instruction:

```mermaid
classDiagram
    class _DInst {
        imm: _Value
        disp: uint64_t
        addr: offset
        flags: uint16_t
        opcode: uint16_t
        ops[4]: _Operand
        opsNo: uint8_t
        size: uint8_t
        meta: uint16_t
        segment: uint8_t
        base: uint8_t
        scale: uint8_t
        modifiedFlagsMask: uint16_t
        testedFlagsMask: uint16_t
        undefinedFlagsMask: uint16_t
    }
    
    class _Operand {
        type: uint8_t
        index: uint8_t
        size: uint16_t
    }
    
    class _Value {
        sbyte/byte: int8_t/uint8_t
        sword/word: int16_t/uint16_t
        sdword/dword: int32_t/uint32_t
        sqword/qword: int64_t/uint64_t
        addr: _OffsetType
        ptr: struct
    }
    
    _DInst "1" *-- "0..4" _Operand : contains
    _DInst "1" *-- "1" _Value : contains
```

Sources: [include/distorm.h:121-147](), [include/distorm.h:149-257]()

## API Overview

diStorm3 provides a concise API for disassembly operations:

### Core Functions

- **`distorm_decompose`**: Decomposes machine code into structured `_DInst` records
- **`distorm_decode`**: Disassembles machine code into human-readable `_DecodedInst` records
- **`distorm_format`**: Formats a `_DInst` record into a human-readable `_DecodedInst` record

### Decode Types

- **`Decode16Bits`**: 16-bit decoding mode (real mode, 16-bit protected mode)
- **`Decode32Bits`**: 32-bit decoding mode (32-bit protected mode)
- **`Decode64Bits`**: 64-bit decoding mode (long mode)

Sources: [include/distorm.h:106](), [include/distorm.h:450-467](), [include/distorm.h:470-480]()

## Language Bindings

diStorm3 supports multiple programming languages through dedicated bindings:

| Language | Description | Implementation |
|----------|-------------|----------------|
| Python | Full-featured Python module | Native Python extension + wrapper |
| Java | Java JNI binding | JNI interface through libjdistorm |
| C# | .NET wrapper | P/Invoke wrapper for .NET applications |

For more detailed information about the language bindings, see [API Documentation](#3).

Sources: [setup.py:21-27](), [examples/java/Makefile:1-24]()

## Supported Architectures

diStorm3 supports a wide range of x86/AMD64 instruction sets:

- **Base x86/x64 instruction set**
- **FPU instructions**
- **MMX/SSE/SSE2/SSE3/SSSE3/SSE4.1/SSE4.2 extensions**
- **AVX/AVX2 extensions**
- **VMX/SVM virtualization instructions**
- **AES/CLMUL cryptographic instructions**
- **3DNow! and 3DNow! Extensions**

For detailed information about the capabilities and features, see [Features and Capabilities](#1.1).

Sources: [include/distorm.h:328-365]()

## Build and System Requirements

diStorm3 is designed to be cross-platform and can be built and used on:

- **Windows**
- **Linux**
- **macOS**
- **Other POSIX-compliant systems**

The library has minimal dependencies and can be built with various compilers including GCC, MSVC, and others. For detailed build instructions, see [Build and Deployment](#5).

Sources: [setup.py:46-57](), [src/config.h:52-102]()

## Licensing

diStorm3 is distributed under the BSD license, which allows for both commercial and non-commercial use with minimal restrictions.

Sources: [include/distorm.h:10](), [src/decoder.c:8](), [setup.py:47-48]()

---

