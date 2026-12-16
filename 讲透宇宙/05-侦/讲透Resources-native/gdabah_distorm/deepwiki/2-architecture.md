<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 2 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/distorm.h](include/distorm.h)
- [make/win32/resource.rc](make/win32/resource.rc)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.c](src/decoder.c)
- [src/decoder.h](src/decoder.h)
- [src/distorm.c](src/distorm.c)

</details>



This document describes the high-level architecture of the diStorm3 disassembler library, explaining its core components and how they interact to convert machine code into structured instruction data. For information about the API and usage, see [API Documentation](#3).

## Overview

diStorm3 is a disassembler library for x86/AMD64 architectures that converts binary machine code into either structured data representations or human-readable assembly text. The library is designed to be fast, accurate, and flexible, supporting 16-bit, 32-bit, and 64-bit instruction sets.

```mermaid
flowchart TB
    subgraph "diStorm3 Architecture"
        input["Input (Machine Code)"] --> decoder
        
        subgraph "Core Engine"
            decoder["Decoder Engine"] --> instLookup["Instruction Lookup"]
            decoder --> prefixHandler["Prefix Handler"]
            decoder --> operandExtractor["Operand Extractor"]
            instLookup --> instTables["Instruction Tables"]
        end
        
        decoder --> dinst["_DInst\nStructured Instruction Data"]
        
        subgraph "Formatting Layer"
            dinst --> formatter["Text Formatter"]
            formatter --> decodedInst["_DecodedInst\nHuman-Readable Text"]
        end
        
        subgraph "Language Bindings"
            dinst --> python["Python"]
            dinst --> csharp["C#"]
            dinst --> java["Java"]
            decodedInst --> python
            decodedInst --> csharp
            decodedInst --> java
        end
    end
```

Sources: [src/distorm.c:1-419](), [src/decoder.c:1-574](), [include/distorm.h:1-499](), [setup.py:1-65]()

## Core Components

diStorm3's architecture consists of several key components that work together to disassemble machine code:

1. **Decoder Engine**: The central component that orchestrates the disassembly process, handling instruction decoding and managing other components.

2. **Prefix Handler**: Processes instruction prefixes (LOCK, REP, etc.) and determines their effect on the instruction.

3. **Instruction Lookup**: Identifies instructions based on their opcode bytes using lookup tables.

4. **Operand Extractor**: Extracts and decodes instruction operands (registers, immediates, memory addresses).

5. **Formatting Engine**: Converts structured instruction data into human-readable assembly text.

6. **Data Structures**: Various structures for representing code, instructions, operands, and formatting outputs.

7. **Language Bindings**: Interfaces for using diStorm3 from different programming languages.

Sources: [src/distorm.c:22-44](), [src/decoder.c:11-21](), [include/distorm.h:65-104]()

### Key Data Structures

The following table shows the primary data structures used in diStorm3:

| Structure | Purpose | Defined In |
|-----------|---------|------------|
| `_CodeInfo` | Contains information about the code to be disassembled (pointer, length, mode, etc.) | `include/distorm.h` |
| `_DInst` | Represents a disassembled instruction in structured form | `include/distorm.h` |
| `_DecodedInst` | Represents a formatted, human-readable instruction | `include/distorm.h` |
| `_Operand` | Contains information about an instruction operand | `include/distorm.h` |
| `_PrefixState` | Tracks instruction prefix information | `src/decoder.c` |
| `_InstInfo` | Contains information about an instruction from the lookup tables | `src/decoder.c` |

Sources: [include/distorm.h:110-117](), [include/distorm.h:149-183](), [include/distorm.h:228-257](), [include/distorm.h:264-280]()

## Disassembly Process Flow

The disassembly process in diStorm3 follows a well-defined sequence of operations:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Distorm as "distorm_decompose/decode"
    participant Decoder as "decode_internal"
    participant InstDecoder as "decode_inst"
    participant PrefixHandler as "prefixes_decode"
    participant InstLookup as "inst_lookup"
    participant OpExtractor as "operands_extract"
    participant Formatter as "distorm_format"
    
    Client->>Distorm: Call with code buffer
    Distorm->>Decoder: Initialize and call
    
    loop For each instruction
        Decoder->>InstDecoder: Process next bytes
        InstDecoder->>PrefixHandler: Decode prefixes
        InstDecoder->>InstLookup: Identify instruction
        InstDecoder->>OpExtractor: Extract operands
        InstDecoder-->>Decoder: Return _DInst
        
        alt Format requested
            Decoder->>Formatter: Format instruction
            Formatter-->>Decoder: Return _DecodedInst
        end
    end
    
    Decoder-->>Distorm: Return results
    Distorm-->>Client: Return decoded instructions
```

Sources: [src/distorm.c:361-411](), [src/decoder.c:425-573](), [src/decoder.c:88-398]()

### Entry Points

diStorm3 provides two main API entry points:

1. **Decomposition**: Converts machine code to structured `_DInst` structures
   ```c
   _DecodeResult distorm_decompose(_CodeInfo* ci, _DInst result[], 
                                 unsigned int maxInstructions, 
                                 unsigned int* usedInstructionsCount);
   ```

2. **Decode and Format**: Converts machine code to human-readable `_DecodedInst` structures
   ```c
   _DecodeResult distorm_decode(_OffsetType codeOffset, const unsigned char* code, 
                              int codeLen, _DecodeType dt, _DecodedInst result[], 
                              unsigned int maxInstructions, 
                              unsigned int* usedInstructionsCount);
   ```

Sources: [include/distorm.h:452-467](), [src/distorm.c:22-44](), [src/distorm.c:356-412]()

## Internal Architecture

### Instruction Decoding Pipeline

The instruction decoding process is handled primarily by the `decode_inst` function, which follows a pipeline approach:

```mermaid
flowchart LR
    subgraph "Instruction Decoding Pipeline"
        direction LR
        input["Input Bytes"] --> prefixDecode["Prefix Decoding"]
        prefixDecode --> instLookup["Instruction Lookup"]
        instLookup --> modrmProcess["ModR/M Processing"]
        modrmProcess --> operandExtract["Operand Extraction"]
        operandExtract --> metaInfo["Set Metadata & Flags"]
    end
    
    subgraph "Output Types"
        direction TB
        structOutput["Structured Output\n(_DInst)"]
        textOutput["Formatted Output\n(_DecodedInst)"]
    end
    
    metaInfo --> structOutput
    structOutput -- "Format if requested" --> textOutput
```

Sources: [src/decoder.c:88-398](), [src/distorm.c:135-353]()

### Effective Size Calculation

A key aspect of the decoding process is determining the effective operand and address sizes based on the instruction context:

```mermaid
flowchart TD
    decodingMode["Decoding Mode\n(16/32/64-bit)"] --> checkPrefixes
    
    subgraph "Effective Size Determination"
        checkPrefixes["Check for Size Prefixes"] --> |"Operand Size"| effOpSize
        checkPrefixes --> |"Address Size"| effAddrSize
        
        effOpSize["Calculate Effective\nOperand Size"] --> opSize
        effAddrSize["Calculate Effective\nAddress Size"] --> addrSize
        
        subgraph "64-bit Mode Special Cases"
            rex["REX Prefix\nPresent?"] --> |"Yes"| rex64["REX.W = 1?"]
            rex64 --> |"Yes"| promote["Promote to 64-bit"]
            rex --> |"No"| default32["Default to 32-bit"]
        end
    end
    
    effOpSize --> rex
    opSize --> decoder["Main Decoder"]
    addrSize --> decoder
```

Sources: [src/decoder.c:24-72](), [src/distorm.c:95-132]()

## Cross-Platform Support

diStorm3 is designed to work across multiple platforms through careful configuration and abstraction:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Endianness Detection | Compile-time detection and byte-order handling | Ensures correct byte interpretation on all platforms |
| Platform Macros | Conditional compilation flags | Adapts code for different compilers and platforms |
| Portable Types | Use of `stdint.h` types or equivalents | Ensures consistent data sizes across platforms |
| Build System | Support for multiple build tools (Make, Visual Studio, etc.) | Enables compilation on various platforms |

Sources: [src/config.h:1-181](), [setup.py:1-65](), [make/win32/resource.rc:1-199]()

## Integration Architecture

diStorm3 supports integration with multiple programming languages through its architecture:

```mermaid
flowchart TD
    subgraph "C/C++ Core Library"
        distorm["distorm.c\nMain Interface"] --> decoder["decoder.c\nDecoding Engine"]
        decoder --> components["Supporting Components\n(prefix.c, operands.c, etc.)"]
    end
    
    subgraph "Language Binding Layer"
        pyModule["Python Module\n(python_module_init.c)"] --> distorm
        jniBinding["Java JNI Binding"] --> distorm
        csWrapper["C# P/Invoke Wrapper"] --> distorm
    end
    
    subgraph "Build Systems"
        makefile["Makefile\n(Linux/macOS)"] --> coreLib["Static/Shared Libraries"]
        vcproj["Visual Studio Project\n(Windows)"] --> coreLib
        setuppy["setup.py\n(Python Package)"] --> pyLib["Python Extension"]
    end
    
    distorm --> coreLib
    pyModule --> pyLib
```

Sources: [setup.py:14-27](), [include/distorm.h:25-57](), [src/config.h:54-121]()

## Configuration and Customization

diStorm3's architecture supports various configuration options through preprocessor definitions:

| Configuration | Purpose | Effect |
|---------------|---------|--------|
| `SUPPORT_64BIT_OFFSET` | Enable 64-bit offset support | Changes offset type from 32 to 64 bits |
| `DISTORM_DYNAMIC` | Build as a dynamic library | Exports functions with appropriate attributes |
| `DISTORM_LIGHT` | Minimal build without formatting | Reduces size by excluding text formatting |
| `BE_SYSTEM` | Big-endian system support | Enables byte swapping for big-endian platforms |

Sources: [include/distorm.h:18-34](), [src/config.h:16-45](), [src/config.h:130-179]()

## Summary

The diStorm3 architecture represents a well-designed, modular system that separates the concerns of instruction decoding, operand extraction, and text formatting while providing flexibility for different platforms and integration methods. This modular design enables diStorm3 to be used in various applications from debuggers to reverse engineering tools, with support for different programming languages and operational modes.

---

