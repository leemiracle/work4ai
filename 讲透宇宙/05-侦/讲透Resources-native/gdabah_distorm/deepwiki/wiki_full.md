# Page: Overview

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

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/java/Makefile](examples/java/Makefile)
- [include/distorm.h](include/distorm.h)
- [src/decoder.c](src/decoder.c)

</details>



This document outlines the key features and capabilities of the diStorm3 disassembler library. It provides an overview of supported architectures, instruction sets, decoding modes, and programming interfaces. For information about the internal architecture and components, see [Architecture](#2).

## Core Capabilities

diStorm3 is a powerful binary stream disassembler that functions as a decomposer rather than a traditional disassembler. This means it converts machine code into structured data objects that represent the decoded instructions rather than just static text output. This approach enables advanced binary code analysis with programmatic access to all instruction components.

### Supported Architectures and Modes

diStorm3 supports the following architectures and decoding modes:

| Architecture | Decoding Modes | Description |
|--------------|----------------|-------------|
| x86          | 16-bit         | Real mode and 16-bit protected mode instructions |
| x86          | 32-bit         | Protected mode and compatibility mode instructions |
| AMD64/x86-64 | 64-bit         | Long mode instructions with extended registers |

The library automatically handles the different addressing and operand size semantics between these modes, including the effects of prefixes that can override the default sizes.

```mermaid
graph TD
    subgraph "Decoding Modes"
        decode16["Decode16Bits Mode"]
        decode32["Decode32Bits Mode"]
        decode64["Decode64Bits Mode"]
    end
    
    subgraph "Instruction Components"
        prefixes["Instruction Prefixes"]
        opcode["Opcode Bytes"]
        modrm["ModR/M Byte"]
        sib["SIB Byte"]
        disp["Displacement"]
        imm["Immediates"]
    end
    
    decode16 --> prefixes
    decode32 --> prefixes
    decode64 --> prefixes
    
    prefixes --> opcode
    opcode --> modrm
    modrm --> sib
    sib --> disp
    disp --> imm
    
    subgraph "Output Formats"
        dInst["_DInst Structure\n(Binary Representation)"]
        decodedInst["_DecodedInst Structure\n(Text Representation)"]
    end
    
    imm --> dInst
    dInst --> decodedInst
```

Sources: [include/distorm.h:106-106](), [include/distorm.h:258-258](), [include/distorm.h:280-280](), [src/decoder.c:24-39]()

### Instruction Set Support

diStorm3 supports a comprehensive range of instruction sets:

| Category | Instruction Sets |
|----------|-----------------|
| Base     | General Integer |
| x87      | FPU, P6 |
| SIMD     | MMX, SSE, SSE2, SSE3, SSSE3, SSE4.1, SSE4.2, SSE4A |
| Advanced SIMD | AVX, FMA, AES, CLMUL |
| 3D Graphics | 3DNow!, 3DNow! Extensions |
| Virtualization | VMX (Intel), SVM (AMD) |

Each instruction set is identified with a specific instruction set class (ISC) that can be determined from the decoded instruction metadata.

Sources: [include/distorm.h:328-365]()

## Structural Decomposition

Unlike traditional disassemblers that only produce textual output, diStorm3 decomposes instructions into structured data objects, providing access to all components of an instruction.

### Instruction Representation

Instructions are represented using the `_DInst` structure, which contains fields for:

- Instruction opcode ID
- Size of the instruction in bytes
- Operands (up to 4)
- Immediate values and displacements
- Memory addressing components (base, index, scale)
- Instruction metadata and flags
- CPU flags affected (tested, modified, undefined)

```mermaid
classDiagram
    class "_DInst" {
        imm: _Value
        disp: uint64_t
        addr: offset
        flags: uint16_t
        unusedPrefixesMask: uint16_t
        usedRegistersMask: uint32_t
        opcode: uint16_t
        ops[4]: _Operand
        opsNo: uint8_t
        size: uint8_t
        segment: uint8_t
        base: uint8_t
        scale: uint8_t
        meta: uint16_t
        modifiedFlagsMask: uint16_t
        testedFlagsMask: uint16_t
        undefinedFlagsMask: uint16_t
    }
    
    class "_Operand" {
        type: uint8_t
        index: uint8_t
        size: uint16_t
    }
    
    class "_Value" {
        sbyte/byte
        sword/word
        sdword/dword
        sqword/qword
        addr
        ptr(seg, off)
        ex(i1, i2)
    }
    
    "_DInst" *-- "0..4" "_Operand" : contains
    "_DInst" *-- "1" "_Value" : contains
```

Sources: [include/distorm.h:228-258](), [include/distorm.h:149-183](), [include/distorm.h:121-147]()

### Operand Types and Representations

diStorm3 supports various operand types, each represented differently in the `_Operand` structure:

| Operand Type | Description | Fields Used |
|--------------|-------------|-------------|
| O_NONE       | No operand   | None |
| O_REG        | Register     | index, size |
| O_IMM        | Immediate value | imm, size |
| O_IMM1       | First immediate for ENTER | imm.ex.i1, size |
| O_IMM2       | Second immediate for ENTER | imm.ex.i2, size |
| O_DISP       | Memory with displacement only | disp, size |
| O_SMEM       | Simple memory (base register + optional displacement) | index (base), size |
| O_MEM        | Complex memory (optional base, index, scale, displacement) | base, index, scale, disp, size |
| O_PC         | Relative address for branches | imm.addr, size |
| O_PTR        | Far pointer for far branches | imm.ptr.seg, imm.ptr.off, size |

Sources: [include/distorm.h:119-119](), [include/distorm.h:149-183]()

## Advanced Decoding Features

diStorm3 offers several advanced features for controlling the decoding process:

### Flow Control Analysis

The library can identify and categorize flow control instructions, such as:

- Calls (near and far)
- Returns (near and far)
- Unconditional branches
- Conditional branches
- System calls
- Interrupts
- Conditional moves
- Halt instructions

```mermaid
graph LR
    subgraph "Flow Control Categories"
        direction TB
        fc_none["FC_NONE\nNon-flow control"]
        fc_call["FC_CALL\nCALL, CALL FAR"]
        fc_ret["FC_RET\nRET, IRET, RETF"]
        fc_sys["FC_SYS\nSYSCALL, SYSRET, etc."]
        fc_unc["FC_UNC_BRANCH\nJMP, JMP FAR"]
        fc_cnd["FC_CND_BRANCH\nJZ, JNZ, LOOP, etc."]
        fc_int["FC_INT\nINT, INT1, INT3, etc."]
        fc_cmov["FC_CMOV\nCMOVxx"]
        fc_hlt["FC_HLT\nHLT"]
    end
    
    subgraph "Decoding Features"
        direction TB
        df_fc["DF_RETURN_FC_ONLY"]
        df_call["DF_STOP_ON_CALL"]
        df_ret["DF_STOP_ON_RET"]
        df_sys["DF_STOP_ON_SYS"]
        df_unc["DF_STOP_ON_UNC_BRANCH"]
        df_cnd["DF_STOP_ON_CND_BRANCH"]
        df_int["DF_STOP_ON_INT"]
        df_cmov["DF_STOP_ON_CMOV"]
        df_hlt["DF_STOP_ON_HLT"]
    end
    
    df_fc --> fc_none
    df_call --> fc_call
    df_ret --> fc_ret
    df_sys --> fc_sys
    df_unc --> fc_unc
    df_cnd --> fc_cnd
    df_int --> fc_int
    df_cmov --> fc_cmov
    df_hlt --> fc_hlt
```

Sources: [include/distorm.h:405-425](), [include/distorm.h:373-403]()

### Selective Decoding and Filtering

diStorm3 provides options to control the decoding process:

- Address size limitations (16-bit or 32-bit maximum)
- Return only flow control instructions
- Stop decoding at specific instruction types
- Single-byte stepping
- Handle undecodable instructions
- Fill in CPU flags information

Sources: [include/distorm.h:367-403]()

### CPU Flags Tracking

When enabled, diStorm3 can provide information about which CPU flags (EFLAGS) are:

- Tested by the instruction
- Modified by the instruction
- Undefined after execution of the instruction

This information is particularly useful for code analysis and optimization tools.

Sources: [include/distorm.h:314-322](), [include/distorm.h:255-257]()

## Programming Interfaces

diStorm3 is designed to be easily integrated into various programming environments.

### Core C/C++ API

The library provides two main functions for disassembly:

1. `distorm_decompose` - Decomposes instructions into binary structures (`_DInst`)
2. `distorm_decode` - Decomposes and formats instructions into text representations (`_DecodedInst`)

Additionally, the library provides:

- `distorm_format` - Formats a decomposed instruction into text representation
- `distorm_version` - Returns the version of the library

Sources: [include/distorm.h:452-491]()

### Language Bindings

diStorm3 provides bindings for multiple programming languages:

| Language | Description |
|----------|-------------|
| Python   | Native Python module (installable via pip) |
| Java     | JNI binding for Java integration |
| C#       | .NET wrapper for C# applications |

```mermaid
graph TD
    subgraph "Core C/C++ Library"
        distorm_decompose["distorm_decompose()"]
        distorm_decode["distorm_decode()"]
        distorm_format["distorm_format()"]
    end
    
    subgraph "Language Bindings"
        py["Python Module\ndistorm3"]
        java["Java JNI\njdistorm"]
        csharp["C# Wrapper\ndistorm-net"]
    end
    
    distorm_decompose --> py
    distorm_decode --> py
    distorm_format --> py
    
    distorm_decompose --> java
    distorm_decode --> java
    distorm_format --> java
    
    distorm_decompose --> csharp
    distorm_decode --> csharp
    distorm_format --> csharp
```

Sources: [examples/java/Makefile:1-24](), [README.md:14-15]()

## Performance Characteristics

diStorm3 is designed with performance in mind:

- Lightweight footprint (~45KB)
- High-speed disassembly
- Table-driven approach for efficient instruction lookups
- Minimal memory allocation during disassembly
- Streaming capability for handling large code sections

Sources: [README.md:8-8](), [README.md:12-12]()

## Integration Features

diStorm3 can be integrated into various environments and use cases:

- Binary analysis tools
- Debuggers
- Code coverage tools
- Just-in-time (JIT) compilers
- Virtualization systems
- Binary instrumentation frameworks
- Security analysis tools

The library's structured output makes it particularly suitable for programmatic analysis rather than just display purposes.

Sources: [README.md:6-6]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [examples/ddk/dummy.c](examples/ddk/dummy.c)
- [examples/ddk/main.c](examples/ddk/main.c)
- [examples/linux/main.c](examples/linux/main.c)
- [examples/tests/tests.sln](examples/tests/tests.sln)
- [examples/tests/tests.vcxproj](examples/tests/tests.vcxproj)
- [make/linux/Makefile](make/linux/Makefile)
- [make/mac/Makefile](make/mac/Makefile)
- [make/win32/cdistorm.vcxproj](make/win32/cdistorm.vcxproj)
- [make/win32/cdistorm.vcxproj.filters](make/win32/cdistorm.vcxproj.filters)
- [make/win32/resource.h](make/win32/resource.h)
- [make/win32/resource.rc](make/win32/resource.rc)
- [python/python_module_init.c](python/python_module_init.c)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)

</details>



This document outlines the organization and structure of the diStorm3 disassembler library repository. It provides a comprehensive overview of the directory layout, key files, and how different components of the system relate to each other. For information about the high-level architecture and how these components interact, see [Architecture](#2).

## Repository Organization

The diStorm3 repository is organized into several key directories that separate different aspects of the project, including source code, build systems, language bindings, examples, and tests.

```mermaid
graph TD
    root["Root Directory"]
    src["src/ - Core C Source Files"]
    include["include/ - Public Headers"]
    python["python/ - Python Bindings"]
    make["make/ - Build Systems"]
    examples["examples/ - Example Code"]
    
    root --> src
    root --> include
    root --> python
    root --> make
    root --> examples
    
    make --> makeWin["win32/ - Visual Studio Files"]
    make --> makeLin["linux/ - Linux Makefile"]
    make --> makeMac["mac/ - Mac Makefile"]
    
    examples --> exDDK["ddk/ - Windows DDK Example"]
    examples --> exLinux["linux/ - Linux Example"]
    examples --> exTests["tests/ - Test Projects"]
```

Sources: [MANIFEST.in](), [make/linux/Makefile](), [make/mac/Makefile](), [make/win32/cdistorm.vcxproj]()

## Core Source Files

The heart of diStorm3 is contained in the `src/` directory, which houses the C implementation of the disassembler. These files implement the disassembly pipeline, from instruction decoding to text formatting.

| File | Purpose |
|------|---------|
| `distorm.c` | Main library interface and entry point |
| `decoder.c` | Core instruction decoding logic |
| `prefix.c` | Instruction prefix handling |
| `operands.c` | Instruction operands extraction |
| `instructions.c` | Instruction identification |
| `insts.c` | Instruction tables and database |
| `mnemonics.c` | Instruction mnemonic text |
| `textdefs.c` | Text definitions for formatting |

Sources: [make/linux/Makefile:6-6](), [make/win32/cdistorm.vcxproj:212-219]()

## Header Files

The library defines its public and internal interfaces through header files, which are organized into `include/` (public API) and `src/` (internal implementation):

```mermaid
graph LR
    subgraph "Public API (include/)"
        distorm_h["distorm.h - Main API"]
        mnemonics_h["mnemonics.h - Instruction Mnemonics"]
    end
    
    subgraph "Internal Headers (src/)"
        config_h["config.h - Build Configuration"]
        decoder_h["decoder.h - Decoder Internals"]
        instructions_h["instructions.h - Instruction Handling"]
        insts_h["insts.h - Instruction Tables"]
        operands_h["operands.h - Operands Handling"]
        prefix_h["prefix.h - Prefix Processing"]
        textdefs_h["textdefs.h - Text Formatting"]
        wstring_h["wstring.h - Wide String Handling"]
        x86defs_h["x86defs.h - x86 Architecture Defs"]
    end
    
    distorm_h -.-> decoder_h
    distorm_h -.-> config_h
    decoder_h --> instructions_h
    instructions_h --> insts_h
    instructions_h --> prefix_h
    instructions_h --> operands_h
    operands_h --> textdefs_h
    textdefs_h --> wstring_h
```

Sources: [make/win32/cdistorm.vcxproj:222-233](), [src/decoder.h]()

## Build Systems

diStorm3 includes several build systems to facilitate compilation across different platforms. The project can be built as both a static library and a dynamic library (shared object/DLL).

### Python Setup Script

The `setup.py` file at the root of the repository is used to build the Python extension module:

```mermaid
graph TD
    setup["setup.py"]
    distorm_module["_distorm3 Extension Module"]
    python_pkg["distorm3 Python Package"]
    
    setup --> distorm_module
    setup --> python_pkg
    
    subgraph "Source Files"
        c_files["C Source Files (src/*.c)"]
        py_init["python/python_module_init.c"]
    end
    
    c_files --> distorm_module
    py_init --> distorm_module
```

The Python setup script compiles all C source files from the `src/` directory along with the Python module initialization code to create the `_distorm3` extension module.

Sources: [setup.py:14-19]()

### Platform-Specific Build Systems

```mermaid
graph TD
    subgraph "Windows (make/win32/)"
        vs_proj["cdistorm.vcxproj"]
        vs_filters["cdistorm.vcxproj.filters"]
        resource_rc["Resource.rc"]
        
        vs_proj --> win_static["distorm.lib (Static)"]
        vs_proj --> win_dynamic["distorm3.dll (Dynamic)"]
    end
    
    subgraph "Linux (make/linux/)"
        linux_makefile["Makefile"]
        
        linux_makefile --> linux_so["libdistorm3.so (Shared)"]
        linux_makefile --> linux_a["distorm3.a (Static)"]
    end
    
    subgraph "macOS (make/mac/)"
        mac_makefile["Makefile"]
        
        mac_makefile --> mac_dylib["libdistorm3.dylib (Shared)"]
        mac_makefile --> mac_a["distorm3.a (Static)"]
    end
```

Each platform has its own build system:
- **Windows**: Visual Studio project files for building static and dynamic libraries
- **Linux**: Makefile for building shared objects and static libraries
- **macOS**: Makefile with special options for fat binaries (multiple architectures)

Sources: [make/linux/Makefile](), [make/mac/Makefile](), [make/win32/cdistorm.vcxproj]()

## Language Bindings

diStorm3 supports multiple programming languages through dedicated bindings. The primary focus is on the Python binding, which is directly included in the repository.

### Python Module Structure

```mermaid
graph TD
    setup["setup.py"]
    py_init["python/python_module_init.c"]
    py_mod["_distorm3 C Extension Module"]
    py_pkg["distorm3 Python Package"]
    
    setup --> py_mod
    py_init --> py_mod
    py_mod --> py_pkg
    
    subgraph "Python API Features"
        decode["Decode Function"]
        decompose["Decompose Function"]
        format["Format Function"]
        version["Version Function"]
    end
    
    py_pkg --> decode
    py_pkg --> decompose
    py_pkg --> format
    py_pkg --> version
```

The Python binding consists of:
- A C extension module (`_distorm3`) that interfaces with the native C library
- A Python package (`distorm3`) that provides a Pythonic interface to the library

Sources: [setup.py:21-29](), [python/python_module_init.c]()

## Examples and Tests

The repository includes several examples showing how to use diStorm3 in different environments:

| Directory | Purpose |
|-----------|---------|
| `examples/linux/` | Example using diStorm3 on Linux |
| `examples/ddk/` | Example for Windows Driver Development Kit |
| `examples/tests/` | Test projects for the library |

The examples demonstrate how to:
1. Initialize the disassembler
2. Provide machine code for disassembly
3. Configure the disassembly mode (16/32/64-bit)
4. Access the disassembled instruction structures

Sources: [examples/linux/main.c](), [examples/ddk/main.c](), [examples/tests/tests.vcxproj]()

## Configuration Options

diStorm3 can be configured with various options defined in `src/config.h`:

```mermaid
graph TD
    subgraph "Configuration Options"
        endian["Endianness Detection"]
        bits64["64-bit Offset Support"]
        dynamic["Dynamic Library Export"]
        light["Light Mode (No Text Formatting)"]
        compiler["Compiler-Specific Settings"]
    end
    
    subgraph "Compiler Support"
        gcc["GCC"]
        msvc["MSVC"]
        watcom["Watcom"]
        dmc["DMC"]
        tinyc["TinyC"]
    end
    
    compiler --> gcc
    compiler --> msvc
    compiler --> watcom
    compiler --> dmc
    compiler --> tinyc
```

Key configuration options include:
- `SUPPORT_64BIT_OFFSET`: Enables 64-bit offset support
- `DISTORM_DYNAMIC`: Configures the library for dynamic linking
- `DISTORM_LIGHT`: Reduces library size by excluding text formatting

Sources: [src/config.h:15-178]()

## Project Metadata

The project includes various metadata files for packaging and distribution:

| File | Purpose |
|------|---------|
| `setup.py` | Python package setup |
| `setup.cfg` | Python package configuration |
| `MANIFEST.in` | Files to include in Python package |
| `.gitignore` | Files to exclude from version control |

Sources: [setup.py:28-59](), [setup.cfg](), [MANIFEST.in](), [.gitignore]()

---

# Page: Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disOps/x86db.py](disOps/x86db.py)
- [disOps/x86generator.py](disOps/x86generator.py)
- [disOps/x86header.py](disOps/x86header.py)
- [make/win32/resource.rc](make/win32/resource.rc)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)
- [src/distorm.c](src/distorm.c)
- [src/instructions.h](src/instructions.h)

</details>



This page describes the core components of the diStorm3 disassembler library that enable the translation of x86/AMD64 machine code into a structured representation. The core components include the main disassembly engine, instruction tables, operand handlers, and the API interfaces that allow applications to use the library. For information on building and deploying diStorm3, see [Build and Deployment](#5).

## Architecture Overview

The following diagram illustrates the main architectural components of diStorm3 and how they interact during the disassembly process:

```mermaid
graph TD
    subgraph "External Interface"
        API["API Functions<br>(distorm_decompose/decode)"]
    end

    subgraph "Core Components"
        API --> Decoder["Decoder Engine<br>(decode_internal)"]
        Decoder --> InstructionLookup["Instruction Lookup<br>(inst_lookup)"]
        Decoder --> PrefixHandler["Prefix Handling<br>(prefixes_decode)"]
        Decoder --> OperandExtractor["Operand Extraction<br>(operands_extract)"]
        
        InstructionLookup --> InstructionTables["Instruction Tables<br>(InstructionsTree)"]
        InstructionLookup --> InstInfo["Instruction Information<br>(_InstInfo/_InstInfoEx)"]
    end

    subgraph "Output Formats"
        Decoder --> DInst["Structured Data<br>(_DInst)"]
        API --> Formatter["Formatter<br>(distorm_format)"]
        DInst --> Formatter
        Formatter --> DecodedInst["Formatted Text<br>(_DecodedInst)"]
    end
```

Sources: [src/distorm.c:23-44](), [src/decoder.h:19](), [src/instructions.h:475-476]()

## Key Components in Detail

### API Interface

The API interface, implemented in `distorm.c`, provides the public functions that applications use to interact with the library:

- `distorm_decompose64/32`: Disassembles machine code into structured `_DInst` structures
- `distorm_decode64/32`: Disassembles and formats machine code into human-readable `_DecodedInst` structures
- `distorm_format64/32`: Converts structured `_DInst` data into human-readable `_DecodedInst` structures
- `distorm_version`: Returns the version of the library

These functions validate input parameters and call the internal decoder engine to perform the actual disassembly.

```mermaid
graph LR
    subgraph "API Functions"
        Decompose["distorm_decompose64/32"]
        Decode["distorm_decode64/32"]
        Format["distorm_format64/32"]
        Version["distorm_version"]
    end

    Decompose --> Internal["decode_internal"]
    Decode --> Internal
    Decode --> Format
```

Sources: [src/distorm.c:22-44](), [src/distorm.c:135-354](), [src/distorm.c:357-412](), [src/distorm.c:416-419]()

### Decoder Engine

The decoder engine (`decode_internal` function) is the core of the disassembly process. It:

1. Reads machine code bytes
2. Processes instruction prefixes
3. Looks up instructions in the instruction tables
4. Extracts operands
5. Constructs `_DInst` structures

The decoder engine handles all the complexity of x86/AMD64 instruction decoding, including variable-length instructions, multiple prefixes, and different addressing modes.

Sources: [src/decoder.h:19]()

### Instruction Tables

The instruction tables store information about all supported x86/AMD64 instructions. The main data structures are:

- `InstructionsTree`: A tree-like structure for efficient opcode lookup
- `_InstInfo`: Basic instruction information (opcode ID, shared info index)
- `_InstInfoEx`: Extended instruction information (additional mnemonics, operands)
- `_InstSharedInfo`: Shared instruction information (operand types, flags, CPU flags affected)

```mermaid
classDiagram
    class _InstNode {
        uint16_t node
        // Contains index:13 bits, type:3 bits
    }
    
    class _InstInfo {
        uint16_t sharedIndex
        uint16_t opcodeId
    }
    
    class _InstInfoEx {
        _InstInfo BASE
        uint8_t flagsEx
        uint8_t op3, op4
        uint16_t opcodeId2, opcodeId3
    }
    
    class _InstSharedInfo {
        uint8_t flagsIndex
        uint8_t s, d
        uint8_t modifiedFlagsMask
        uint8_t testedFlagsMask
        uint8_t undefinedFlagsMask
        uint16_t meta
    }
    
    _InstNode --> _InstInfo: points to
    _InstNode --> _InstInfoEx: points to
    _InstInfo --> _InstSharedInfo: references
    _InstInfoEx --|> _InstInfo: extends
```

The instruction tables are organized for efficient lookup, with a trie-like structure allowing quick retrieval of instruction information based on opcode bytes.

Sources: [src/instructions.h:413-435](), [src/instructions.h:447-455](), [src/instructions.h:457-467](), [src/instructions.h:475-476]()

### Operand Handling

The operand extraction logic interprets the ModR/M, SIB, displacement, and immediate bytes that follow the opcode. The operand types are defined in `instructions.h` and include:

- Register operands
- Immediate values
- Memory operands
- Relative addresses

This code handles the complex addressing modes of x86/AMD64 instructions, extracting the correct operands based on the instruction type and prefixes.

Sources: [src/instructions.h:26-278]()

### Prefix Handling

Prefix handling processes the various prefixes that can modify instruction behavior:

- Operand size prefixes (0x66)
- Address size prefixes (0x67)
- Segment override prefixes (0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65)
- REP/REPNE prefixes (0xF3, 0xF2)
- LOCK prefix (0xF0)
- VEX prefixes (0xC4, 0xC5)

The `_PrefixState` structure tracks which prefixes are present and which are actually used by the instruction.

Sources: [src/instructions.h:300-360]()

## Core Data Structures

The library uses several key data structures to represent code to be disassembled and disassembled instructions:

### Input Structures

The `_CodeInfo` structure provides information about the code to be disassembled:

```c
typedef struct {
    _OffsetType codeOffset;  // Offset of the code buffer
    const uint8_t* code;     // Pointer to the code buffer
    int codeLen;             // Length of the code buffer
    _DecodeType dt;          // Decoding mode (16/32/64-bit)
    unsigned int features;   // Additional features
} _CodeInfo;
```

Sources: [src/distorm.c:391-398]()

### Output Structures

Two main structures represent disassembled instructions:

1. **`_DInst` (Disassembled Instruction)**: A structured representation:
   - Instruction address and size
   - Opcode information
   - Operands array
   - Immediate and displacement values
   - Metadata (flow control, etc.)

2. **`_DecodedInst` (Decoded Instruction)**: A human-readable representation:
   - Instruction address and size
   - Mnemonic string
   - Operands string
   - Instruction bytes in hexadecimal

```mermaid
classDiagram
    class _DInst {
        _Value imm
        uint64_t disp
        _OffsetType addr
        uint16_t flags
        uint16_t opcode
        _Operand ops[4]
        uint8_t opsNo
        uint8_t size
        uint16_t meta
    }
    
    class _DecodedInst {
        _OffsetType offset
        unsigned int size
        _WString mnemonic
        _WString operands
        _WString instructionHex
    }
    
    _DInst --> _DecodedInst: formatted as
```

Sources: [src/distorm.c:155-156](), [src/distorm.c:405-406]()

## Disassembly Process

The disassembly process in diStorm3 follows a clear flow:

```mermaid
flowchart TD
    Start["Start"] --> Input["Input Code & Parameters"]
    Input --> Validate["Validate Input"]
    Validate --> Decode["decode_internal"]
    
    subgraph "Disassembly Pipeline"
        Decode --> Prefix["Process Prefixes"]
        Prefix --> Lookup["Lookup Instruction"]
        Lookup --> Extract["Extract Operands"]
        Extract --> Build["Build _DInst Structure"]
    end
    
    Build --> Format{"Format Required?"}
    Format -->|Yes| FormatInst["Format to _DecodedInst"]
    Format -->|No| Return["Return _DInst Array"]
    FormatInst --> ReturnFormatted["Return _DecodedInst Array"]
    
    Return --> End["End"]
    ReturnFormatted --> End
```

1. The application calls one of the API functions with code to disassemble
2. The API function validates input parameters
3. The `decode_internal` function is called to perform the actual disassembly
4. Instruction prefixes are processed
5. The instruction is looked up in the instruction tables
6. Operands are extracted and processed
7. A `_DInst` structure is created with the disassembled information
8. If formatting is requested, the `_DInst` is converted to a `_DecodedInst`
9. The results are returned to the application

Sources: [src/distorm.c:23-43](), [src/distorm.c:357-412]()

## Code Generation System

One of the key aspects of diStorm3 is its use of code generation to create the instruction tables. Python scripts process instruction definitions and generate C code:

```mermaid
flowchart LR
    Database["Instruction Definitions<br>(x86db.py)"] --> Generator["Code Generator<br>(x86generator.py)"]
    Header["Constants & Enums<br>(x86header.py)"] --> Generator
    Generator --> Tables["Generated C Tables<br>(instructions.c)"]
    Tables --> Library["diStorm3 Library"]
```

The code generation system includes:

- `x86header.py`: Defines constants, enumerations, and types
- `x86db.py`: Contains the instruction database and table structure
- `x86generator.py`: Processes definitions and generates C code

This approach allows the maintenance of a large instruction set database in a more manageable format, while the generated C code is optimized for runtime performance.

Sources: [disOps/x86header.py:1-252](), [disOps/x86generator.py:1-632](), [disOps/x86db.py:1-411]()

## Cross-Platform Support

diStorm3 is designed to be cross-platform, with support for different compilers and operating systems. The `config.h` file contains platform-specific definitions:

| Compiler/Platform | Support Mechanism |
|-------------------|-------------------|
| GCC/LLVM          | `__GNUC__` macro  |
| MSVC              | `_MSC_VER` macro  |
| Other compilers   | Specific macros   |
| Endianness        | Runtime detection |

The library uses conditional compilation to handle platform-specific code and ensures consistent behavior across different systems.

Sources: [src/config.h:52-115](), [src/config.h:130-179]()

## Summary

The core components of diStorm3 work together to provide powerful x86/AMD64 disassembly capabilities. The modular design separates the API layer, decoder engine, instruction tables, and operand handling to create a clean, maintainable architecture. The code generation system enables efficient maintenance of the large instruction set, while the cross-platform support ensures the library can be used in various environments.

---

# Page: Disassembly Process Flow

# Disassembly Process Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/distorm.h](include/distorm.h)
- [src/decoder.c](src/decoder.c)
- [src/distorm.c](src/distorm.c)
- [src/instructions.c](src/instructions.c)
- [src/operands.c](src/operands.c)
- [src/operands.h](src/operands.h)
- [src/prefix.c](src/prefix.c)

</details>



This document explains the step-by-step process of how machine code is disassembled in diStorm3. It covers the core pipeline from receiving raw binary input to producing structured instruction data or formatted assembly text. For information about instruction representation, see [Instruction Representation](#2.3).

## Overview of the Disassembly Pipeline

diStorm3 provides two main interfaces for disassembly:
1. **Decomposition**: Converts machine code to structured data (`_DInst` structures)
2. **Decoding with formatting**: Converts machine code to human-readable assembly text (`_DecodedInst` structures)

The following diagram shows the high-level disassembly pipeline:

```mermaid
flowchart TD
    subgraph "Input"
        code["Raw Machine Code"]
        dt["Decode Type (16/32/64 bits)"]
        offset["Code Offset"]
        features["Features Flags"]
    end

    subgraph "Core Pipeline"
        di["decode_internal()"]
        dl["inst_lookup()"]
        dd["decode_inst()"]
        oe["operands_extract()"]
        pd["prefixes_decode()"]
    end

    subgraph "Output Options"
        dInst["_DInst Structure\n(Structured Data)"]
        decodedInst["_DecodedInst Structure\n(Text Representation)"]
    end

    code --> di
    dt --> di
    offset --> di
    features --> di

    di --> dl
    dl --> pd
    dl --> dd
    dd --> oe
    
    di --> dInst
    dInst --> df["distorm_format()"]
    df --> decodedInst

    oe --> dd
    dd --> di
```

Sources: [src/distorm.c:27-43](), [src/decoder.c:433-574]()

## Entry Points

The library provides two main entry points for disassembly operations:

```mermaid
flowchart LR
    subgraph "Public Entry Points"
        dc["distorm_decompose()\nReturns structured data"]
        dd["distorm_decode()\nReturns formatted text"]
    end

    subgraph "Core Function"
        di["decode_internal()"]
    end

    subgraph "Output Formatting"
        df["distorm_format()"]
    end

    dc --> di
    dd --> di
    di --> dInst["_DInst Structures"]
    dd --> df
    dInst --> df
    df --> decodedInst["_DecodedInst Structures"]
```

Sources: [src/distorm.c:22-44](), [src/distorm.c:356-412]()

### `distorm_decompose`

This function decomposes machine code into structured data without text formatting. It performs validation of inputs, then calls the core function `decode_internal` with a parameter that indicates it should only produce structured data.

The main responsibility of `distorm_decompose` is to:
1. Validate input parameters
2. Call `decode_internal` with the right parameters
3. Return structured instruction data (array of `_DInst` structures)

Sources: [src/distorm.c:22-44]()

### `distorm_decode`

This function provides the full disassembly pipeline, including text formatting. It:
1. Validates input parameters
2. Sets up a `_CodeInfo` structure with the input parameters
3. Calls `decode_internal` with a parameter that indicates it needs text formatting support
4. For each instruction, calls `distorm_format` to produce human-readable text
5. Returns an array of `_DecodedInst` structures

Sources: [src/distorm.c:356-412]()

## Core Disassembly Process

The core disassembly process is handled by `decode_internal`, which walks through the input code buffer and decodes each instruction in sequence.

```mermaid
flowchart TD
    start["decode_internal()"] --> loop["While there is code to decode"]
    loop --> code["Cache current code position"]
    code --> ps["Reset prefix state if needed"]
    ps --> insSpace["Check if we have space\nfor instruction output"]
    insSpace -- "Yes" --> decodeIns["decode_inst()"]
    insSpace -- "No" --> exit["Return DECRES_MEMORYERR"]
    decodeIns -- "Success" --> filter["Apply instruction filters\n(if requested)"]
    decodeIns -- "Failure" --> handleErr["Handle decoding error:\n1. Create DB instruction\n2. Skip one byte\n3. Continue"]
    filter --> nextIns["Move to next instruction"]
    handleErr --> nextIns
    nextIns --> loop
    loop -- "No more code" --> finish["Return results"]
```

Sources: [src/decoder.c:433-574]()

### Instruction Decoding Flow

The `decode_inst` function handles the decoding of a single instruction:

```mermaid
flowchart TD
    start["decode_inst()"] --> lookup["inst_lookup()"]
    lookup -- "Instruction found" --> getInfo["Get instruction info"]
    lookup -- "Not found" --> fail["Return DECRES_INPUTERR"]
    getInfo --> calcSizes["Calculate effective\naddress and operand sizes"]
    calcSizes --> checkModrm["Check if ModR/M is required"]
    checkModrm -- "Yes" --> readModrm["Read ModR/M byte"]
    checkModrm -- "No" --> skipModrm["Skip ModR/M handling"]
    readModrm --> setBase["Set instruction base info\n(address, opcode, flags)"]
    skipModrm --> setBase
    setBase --> checkOps["Check if instruction has operands"]
    checkOps -- "Yes" --> extractOps["Extract operands"]
    checkOps -- "No" --> skipOps["Skip operand extraction"]
    extractOps --> specialFlags["Handle special instruction flags"]
    skipOps --> specialFlags
    specialFlags --> opcodeLookup["Determine final opcode"]
    opcodeLookup --> setSize["Set instruction size"]
    setSize --> copyMeta["Copy instruction metadata"]
    copyMeta --> success["Return DECRES_SUCCESS"]
```

Sources: [src/decoder.c:88-423]()

### Prefix Decoding

Instruction prefixes modify the behavior of instructions. The `prefixes_decode` function scans for and processes all prefixes:

```mermaid
flowchart TD
    start["prefixes_decode()"] --> scan["Scan bytes for prefixes"]
    scan --> seg["Handle segment prefixes\n(CS, DS, SS, ES, FS, GS)"]
    seg --> op["Handle operand size\nprefix (0x66)"]
    op --> addr["Handle address size\nprefix (0x67)"]
    addr --> rep["Handle repeat prefixes\n(REP, REPNZ, LOCK)"]
    rep --> rex["Handle REX prefix\n(64-bit mode only)"]
    rex --> vex["Handle VEX prefixes\n(AVX instructions)"]
    vex --> validate["Validate prefix combinations"]
    validate --> count["Store prefix count"]
```

Sources: [src/prefix.c:126-337]()

### Instruction Lookup

The instruction lookup process uses a trie data structure to efficiently find instructions based on their opcode bytes:

```mermaid
flowchart TD
    start["inst_lookup()"] --> checkPrefix["Check for prefixes"]
    checkPrefix -- "Found prefixes" --> decodePrefixes["prefixes_decode()"]
    checkPrefix -- "No prefixes" --> checkWait["Check for WAIT instruction"]
    decodePrefixes --> checkVex["Check for VEX prefix"]
    checkVex -- "VEX found" --> vexLookup["inst_vex_lookup()"]
    checkVex -- "No VEX" --> checkWait
    checkWait -- "WAIT (0x9B) found" --> waitHandling["Handle WAIT prefix"]
    checkWait -- "No WAIT" --> readByte1["Read first opcode byte"]
    waitHandling --> readByte1
    readByte1 --> checkSingle["Check if single byte instruction"]
    checkSingle -- "Yes" --> handleSingle["Return single byte instruction"]
    checkSingle -- "No" --> readByte2["Read second opcode byte"]
    readByte2 --> checkType["Check instruction type"]
    checkType -- "Group (REG bits)" --> handleGroup["Handle group instruction"]
    checkType -- "Divided" --> handleDivided["Handle divided instruction"]
    checkType -- "Full" --> handleFull["Handle full instruction"]
    handleGroup --> return["Return instruction info"]
    handleDivided --> return
    handleFull --> check2Bytes["Check if 2-byte instruction"]
    check2Bytes -- "Yes" --> handle2Bytes["Return 2-byte instruction"]
    check2Bytes -- "No" --> checkPrefixed["Check if prefixed instruction"]
    checkPrefixed -- "Yes" --> handlePrefixed["inst_lookup_prefixed()"]
    checkPrefixed -- "No" --> readByte3["Read third opcode byte"]
    handlePrefixed --> return
    readByte3 --> handle3Bytes["Handle 3-byte instruction"]
    handle3Bytes --> return
```

Sources: [src/instructions.c:322-576]()

### Operand Extraction

The `operands_extract` function handles the extraction of instruction operands based on the operand type:

```mermaid
flowchart TD
    start["operands_extract()"] --> checkType["Check operand type"]
    checkType -- "Memory" --> handleMem["Handle memory operand"]
    checkType -- "Register/Memory" --> handleRM["Handle register/memory operand"]
    checkType -- "Register" --> handleReg["Handle register operand"]
    checkType -- "Immediate" --> handleImm["Handle immediate operand"]
    checkType -- "Other" --> handleOther["Handle other operand types"]
    
    handleMem --> extractModrm["Extract ModR/M byte"]
    handleRM --> checkMod["Check MOD field"]
    checkMod -- "MOD != 3 (Memory)" --> extractModrm
    checkMod -- "MOD == 3 (Register)" --> determineReg["Determine register type"]
    
    extractModrm --> checkSIB["Check if SIB byte needed"]
    checkSIB -- "Yes" --> extractSIB["Extract SIB byte"]
    checkSIB -- "No" --> handleDisp["Handle displacement"]
    extractSIB --> handleDisp
    
    handleDisp --> setSeg["Set segment register"]
    determineReg --> setReg["Set register details"]
    
    handleReg --> setReg
    handleImm --> readImm["Read immediate value"]
    handleOther --> setOther["Set other operand details"]
    
    setSeg --> finish["Return success/failure"]
    setReg --> finish
    readImm --> finish
    setOther --> finish
```

Sources: [src/operands.c:365-1020]()

## Data Flow Through Key Structures

The disassembly process involves several key data structures that hold information at different stages:

```mermaid
classDiagram
    class _CodeInfo {
        code: uint8_t* (Input code buffer)
        codeLen: int (Length of code)
        codeOffset: _OffsetType (Starting offset)
        dt: _DecodeType (16/32/64 bits)
        features: unsigned int (Decoding features)
        nextOffset: _OffsetType (Next instruction offset)
    }
    
    class _PrefixState {
        decodedPrefixes: _iflags
        usedPrefixes: _iflags
        unusedPrefixesMask: uint16_t
        count: unsigned int
        prefixExtType: _PrefixExtType
        isOpSizeMandatory: int
        vrex: unsigned int
        vexPos: const uint8_t*
        vexV: unsigned int
    }
    
    class _DInst {
        imm: _Value (Immediate value)
        disp: uint64_t (Displacement)
        addr: _OffsetType (Instruction address)
        flags: uint16_t (Instruction flags)
        opcode: uint16_t (Opcode identifier)
        ops[4]: _Operand (Operands)
        opsNo: uint8_t (Number of operands)
        size: uint8_t (Instruction size)
        segment: uint8_t (Segment register)
        base: uint8_t (Base register)
        scale: uint8_t (Scale factor)
        dispSize: uint8_t (Displacement size)
        meta: uint16_t (Metadata)
        usedRegistersMask: uint32_t (Used registers)
    }
    
    class _DecodedInst {
        offset: _OffsetType (Instruction offset)
        size: unsigned int (Instruction size)
        mnemonic: _WString (Instruction mnemonic)
        operands: _WString (Formatted operands)
        instructionHex: _WString (Instruction hex dump)
    }
    
    _CodeInfo --> _PrefixState: input for
    _PrefixState --> _DInst: influences
    _DInst --> _DecodedInst: formatted as
```

Sources: [include/distorm.h:110-258]()

## Table of Decoding Features

The `features` field in `_CodeInfo` controls various aspects of the disassembly process:

| Feature Flag | Description | Effect on Disassembly Flow |
|--------------|-------------|----------------------------|
| `DF_NONE` | No special features | Default behavior |
| `DF_MAXIMUM_ADDR16` | Limit addresses to 16 bits | Affects address calculation |
| `DF_MAXIMUM_ADDR32` | Limit addresses to 32 bits | Affects address calculation |
| `DF_RETURN_FC_ONLY` | Return only flow control instructions | Filters out non-flow-control instructions |
| `DF_STOP_ON_CALL` | Stop on CALL instructions | Early termination of decoding |
| `DF_STOP_ON_RET` | Stop on RET instructions | Early termination of decoding |
| `DF_STOP_ON_SYS` | Stop on system call/return | Early termination of decoding |
| `DF_STOP_ON_UNC_BRANCH` | Stop on unconditional branch | Early termination of decoding |
| `DF_STOP_ON_CND_BRANCH` | Stop on conditional branch | Early termination of decoding |
| `DF_STOP_ON_INT` | Stop on interrupt instructions | Early termination of decoding |
| `DF_STOP_ON_CMOV` | Stop on conditional move | Early termination of decoding |
| `DF_STOP_ON_HLT` | Stop on HLT instruction | Early termination of decoding |
| `DF_FILL_EFLAGS` | Fill CPU flags information | Adds flag information to output |
| `DF_SINGLE_BYTE_STEP` | Step one byte at a time | Affects error recovery |

Sources: [include/distorm.h:368-403]()

## Handling Errors and Special Cases

The disassembly process includes special handling for various edge cases:

1. **Invalid instructions**: When an instruction cannot be decoded, the system creates a special `DB` (define byte) instruction containing the byte value.

2. **Prefixes without instructions**: If a prefix byte appears but is not followed by a valid instruction, the prefix is treated as a standalone instruction, or the decoder moves on to the next byte.

3. **WAIT instruction**: The WAIT instruction (0x9B) gets special handling, as it can either be a standalone instruction or part of an x87 FPU instruction.

4. **REX prefix validation**: In 64-bit mode, REX prefixes must immediately precede the opcode byte to be valid.

5. **Instruction length limit**: x86 instructions have a maximum length of 15 bytes. The decoder enforces this limit.

Sources: [src/decoder.c:86-423](), [src/distorm.c:356-412]()

## Complete Disassembly Flow Example

The following diagram illustrates the complete flow from raw machine code to disassembled instruction:

```mermaid
sequenceDiagram
    participant User
    participant distorm_decode
    participant decode_internal
    participant prefixes_decode
    participant inst_lookup
    participant decode_inst
    participant operands_extract
    participant distorm_format
    
    User->>distorm_decode: Raw machine code, decode type, etc.
    
    activate distorm_decode
    distorm_decode->>decode_internal: Setup _CodeInfo with parameters
    
    activate decode_internal
    loop For each instruction in code
        decode_internal->>prefixes_decode: Scan for prefixes
        activate prefixes_decode
        prefixes_decode-->>decode_internal: Return prefix state
        deactivate prefixes_decode
        
        decode_internal->>inst_lookup: Look up instruction
        activate inst_lookup
        inst_lookup-->>decode_internal: Return _InstInfo
        deactivate inst_lookup
        
        decode_internal->>decode_inst: Decode instruction
        activate decode_inst
        
        decode_inst->>operands_extract: Extract operands
        activate operands_extract
        operands_extract-->>decode_inst: Fill _DInst operands
        deactivate operands_extract
        
        decode_inst-->>decode_internal: Return _DInst structure
        deactivate decode_inst
        
        Note over decode_internal: Store _DInst in result array
    end
    
    decode_internal-->>distorm_decode: Return array of _DInst
    deactivate decode_internal
    
    loop For each _DInst
        distorm_decode->>distorm_format: Format instruction
        activate distorm_format
        distorm_format-->>distorm_decode: Return _DecodedInst
        deactivate distorm_format
    end
    
    distorm_decode-->>User: Return array of _DecodedInst
    deactivate distorm_decode
```

Sources: [src/distorm.c:356-412](), [src/decoder.c:433-574]()

## Summary

The diStorm3 disassembly process follows a well-defined pipeline that transforms raw machine code into either structured data or human-readable assembly text. The key steps in this process are:

1. **Prefix decoding**: Identifying and processing instruction prefixes
2. **Instruction lookup**: Finding the instruction definition in the instruction tables
3. **Instruction decoding**: Processing the opcode and ModR/M byte
4. **Operand extraction**: Decoding the operands based on addressing modes
5. **Formatting** (optional): Converting the instruction to human-readable text

This process is highly configurable through the use of feature flags that allow fine-grained control over the disassembly behavior, making diStorm3 suitable for a wide range of applications from debuggers to security analysis tools.

---

# Page: Instruction Representation

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disOps/x86db.py](disOps/x86db.py)
- [disOps/x86generator.py](disOps/x86generator.py)
- [disOps/x86header.py](disOps/x86header.py)
- [include/mnemonics.h](include/mnemonics.h)
- [src/instructions.h](src/instructions.h)
- [src/insts.c](src/insts.c)
- [src/insts.h](src/insts.h)
- [src/x86defs.h](src/x86defs.h)

</details>



This page describes how instructions are represented internally within the diStorm3 disassembler library. We'll cover the core data structures, instruction information organization, operand types, and how these components work together to enable accurate x86/AMD64 instruction disassembly.

For information about the disassembly process flow, see [Disassembly Process Flow](#2.2).

## Core Data Structures

diStorm3 represents x86/AMD64 instructions using several key data structures that work together to encode all necessary information about an instruction.

```mermaid
classDiagram
    class _InstInfo {
        uint16_t sharedIndex
        uint16_t opcodeId
    }
    
    class _InstInfoEx {
        _InstInfo BASE
        uint8_t flagsEx
        uint8_t op3
        uint8_t op4
        uint16_t opcodeId2
        uint16_t opcodeId3
    }
    
    class _InstSharedInfo {
        uint8_t flagsIndex
        uint8_t s
        uint8_t d
        uint8_t modifiedFlagsMask
        uint8_t testedFlagsMask
        uint8_t undefinedFlagsMask
        uint16_t meta
    }
    
    class _WMnemonic {
        unsigned char length
        unsigned char p[1]
    }
    
    _InstInfo --> _InstSharedInfo : "references via sharedIndex"
    _InstInfoEx --|> _InstInfo : "extends"
    _InstInfo --> _WMnemonic : "references via opcodeId"
```

Sources: [src/instructions.h:413-455](), [include/mnemonics.h:21-24]()

### Instruction Information Structures

The most basic representation of an instruction is the `_InstInfo` structure, which contains:

- `sharedIndex`: An index into the `InstSharedInfoTable`, which contains information shared across multiple instructions
- `opcodeId`: An index into the mnemonics table that identifies the instruction's name

For more complex instructions that require additional operands or have alternative mnemonics based on operand size or processor mode, diStorm3 uses the extended `_InstInfoEx` structure:

- Inherits the base `_InstInfo` structure
- `flagsEx`: Additional flags specific to extended instructions
- `op3`, `op4`: Third and fourth operand types (when needed)
- `opcodeId2`, `opcodeId3`: Alternative mnemonics for 32-bit and 64-bit modes

The `_InstSharedInfo` structure contains common information shared by multiple instructions:

- `flagsIndex`: Index into the `FlagsTable` for instruction flags
- `s`, `d`: Source and destination operand types
- CPU flags information (modified, tested, undefined)
- `meta`: Instruction set class and flow control flags

Sources: [src/instructions.h:413-455](), [src/insts.c:19-129]()

## Instruction Tables

Instructions are organized in tables for efficient lookup based on their opcode bytes.

```mermaid
flowchart TD
    subgraph "Instruction Tables Organization"
        root["InstructionsTree (Root Table)"]
        table0F["Table_0F (0F Escape)"]
        table0F0F["Table_0F_0F (3DNow!)"]
        table0F38["Table_0F_38 (Three-byte Opcodes)"]
        table0F3A["Table_0F_3A (Three-byte Opcodes)"]
        
        root -->|"0F byte"| table0F
        table0F -->|"0F byte"| table0F0F
        table0F -->|"38 byte"| table0F38
        table0F -->|"3A byte"| table0F3A
        
        root -->|"Other bytes"| instInfo["Instruction Info"]
        table0F -->|"Other bytes"| instInfo0F["Instruction Info"]
        table0F0F -->|"Suffix byte"| inst3DNow["3DNow! Instruction"]
        table0F38 -->|"Opcode byte"| instInfo38["Instruction Info"]
        table0F3A -->|"Opcode byte"| instInfo3A["Instruction Info"]
    end
```

Sources: [src/insts.c:132-136](), [src/insts.h:19-36]()

The instruction tables are structured as a trie data structure:

1. `InstructionsTree`: The root table containing single-byte instructions and pointers to escape sequence tables
2. Escape tables for multi-byte instructions:
   - `Table_0F`: Two-byte instructions starting with 0F
   - `Table_0F_0F`: 3DNow! instructions (0F 0F)
   - `Table_0F_38` and `Table_0F_3A`: Three-byte instructions

Tables contain either pointers to instruction information structures or to nested tables. This organization allows for efficient lookup of instructions based on their opcode bytes.

Sources: [src/insts.h:19-36](), [src/instructions.h:457-467]()

## Operand Types

Instructions can have various types of operands, which are defined in the `OpType` enumeration. These operand types specify what kind of data an instruction operates on.

```mermaid
classDiagram
    class OperandTypes {
        <<enumeration>>
        OT_NONE
        OT_REG_TYPES
        OT_IMM_TYPES
        OT_MEM_TYPES
        OT_HYBRID_TYPES
    }
    
    class RegisterTypes {
        <<group>>
        OT_REG8 - 8-bit register
        OT_REG16 - 16-bit register
        OT_REG_FULL - Size depends on mode
        OT_REG32 - 32-bit register
        OT_REG32_64 - 32/64-bit register
        OT_XMM - XMM register
        OT_YMM - YMM register
    }
    
    class ImmediateTypes {
        <<group>>
        OT_IMM8 - 8-bit immediate
        OT_IMM16 - 16-bit immediate
        OT_IMM_FULL - Size depends on mode
        OT_IMM32 - 32-bit immediate
        OT_SEIMM8 - Sign-extended 8-bit
    }
    
    class MemoryTypes {
        <<group>>
        OT_MEM - General memory reference
        OT_MEM32 - 32-bit memory reference
        OT_MEM64 - 64-bit memory reference
        OT_MEM128 - 128-bit memory reference
        OT_FPUM80 - 80-bit FPU memory
    }
    
    class HybridTypes {
        <<group>>
        OT_RM8 - 8-bit reg/mem
        OT_RM16 - 16-bit reg/mem
        OT_RM_FULL - Size depends on mode
        OT_RM32 - 32-bit reg/mem
        OT_RM32_64 - 32/64-bit reg/mem
    }
    
    OperandTypes --> RegisterTypes
    OperandTypes --> ImmediateTypes
    OperandTypes --> MemoryTypes
    OperandTypes --> HybridTypes
```

Sources: [src/instructions.h:26-278](), [disOps/x86header.py:7-106]()

Operand types can be categorized into several groups:

1. **Register operands**: Specify a CPU register (e.g., `OT_REG8`, `OT_REG16`, `OT_REG32`)
2. **Immediate operands**: Constant values embedded in the instruction (e.g., `OT_IMM8`, `OT_IMM32`)
3. **Memory operands**: References to memory locations (e.g., `OT_MEM`, `OT_MEM64`)
4. **Hybrid operands**: Can be either a register or memory reference (e.g., `OT_RM8`, `OT_RM32_64`)
5. **Special operands**: Used for specific instructions (e.g., `OT_FPU_SI` for FPU registers)

The operand type determines how diStorm3 interprets the operand fields in the instruction bytes and how it formats the disassembled instruction.

Sources: [src/instructions.h:26-278](), [disOps/x86generator.py:61-153]()

## Mnemonic Representation

Instruction mnemonics (textual names) are stored efficiently using a custom structure:

```c
typedef struct WMnemonic {
    unsigned char length;
    unsigned char p[1]; /* p is a null terminated string, which contains 'length' characters. */
} _WMnemonic;
```

The `_MNEMONICS` array contains all instruction mnemonics packed into a continuous byte array. The `opcodeId` field in the `_InstInfo` structure points to the offset in this array where the mnemonic for that instruction begins.

The `_InstructionType` enum contains symbolic constants for all instruction mnemonics, with values corresponding to their offsets in the mnemonics table.

Sources: [include/mnemonics.h:21-24](), [include/mnemonics.h:43-283]()

## Instruction Flags

Instruction flags provide additional information about the instruction's behavior, requirements, and attributes.

```mermaid
flowchart LR
    subgraph "Instruction Flags Categories"
        direction TB
        format["Format Flags"]
        prefix["Prefix Flags"]
        behavior["Behavior Flags"]
        mode["Processor Mode Flags"]
        vex["VEX Flags"]
    end
    
    format --- MODRM_REQUIRED["INST_MODRM_REQUIRED: Requires ModR/M byte"]
    format --- MODRR_REQUIRED["INST_MODRR_REQUIRED: ModR/M.mod must be 11"]
    format --- USE_OP3["INST_USE_OP3: Uses third operand"]
    format --- USE_OP4["INST_USE_OP4: Uses fourth operand"]
    
    prefix --- PRE_LOCK["INST_PRE_LOCK: Can use LOCK prefix"]
    prefix --- PRE_REP["INST_PRE_REP: Can use REP prefix"]
    prefix --- PRE_REPNZ["INST_PRE_REPNZ: Can use REPNZ prefix"]
    prefix --- PRE_CS["INST_PRE_CS: Can use CS segment override"]
    
    behavior --- DST_WR["INST_DST_WR: Destination is writable"]
    behavior --- PSEUDO_OPCODE["INST_PSEUDO_OPCODE: Requires two suffixes"]
    behavior --- NATIVE["INST_NATIVE: Uses native size suffix"]
    
    mode --- INVALID_64BITS["INST_INVALID_64BITS: Invalid in 64-bit mode"]
    mode --- _64BITS["INST_64BITS: Automatically promoted to 64 bits"]
    mode --- _64BITS_FETCH["INST_64BITS_FETCH: Only valid in 64-bit mode"]
    
    vex --- PRE_VEX["INST_PRE_VEX: Uses VEX prefix"]
    vex --- VEX_L["INST_VEX_L: Uses VEX.L encoding"]
    vex --- VEX_W["INST_VEX_W: Uses VEX.W encoding"]
```

Sources: [src/instructions.h:284-354](), [disOps/x86header.py:134-183]()

The instruction flags are organized into several categories:

1. **Format Flags**: Describe the instruction's encoding format and requirements
2. **Prefix Flags**: Indicate which instruction prefixes can be used with the instruction
3. **Behavior Flags**: Specify the instruction's behavior (e.g., whether it modifies its destination)
4. **Processor Mode Flags**: Indicate compatibility with different processor modes (16/32/64-bit)
5. **VEX Flags**: Used for AVX instructions with VEX prefix encoding

These flags are stored in two places:
- The `FlagsTable` array contains predefined combinations of flags commonly used by instructions
- The `flagsIndex` field in the `_InstSharedInfo` structure points to the appropriate entry in this table

Sources: [src/instructions.h:284-354](), [src/insts.c:28-130]()

## CPU Flags Tracking

diStorm3 also tracks how instructions affect CPU flags (like carry, zero, etc.):

```mermaid
classDiagram
    class CPUFlags {
        <<enumeration>>
        CF - Carry Flag
        PF - Parity Flag
        AF - Auxiliary Flag
        ZF - Zero Flag
        SF - Sign Flag
        OF - Overflow Flag
        DF - Direction Flag
        IF - Interrupt Flag
    }
    
    class FlagsTracking {
        modifiedFlagsMask - Flags changed by instruction
        testedFlagsMask - Flags tested by instruction
        undefinedFlagsMask - Flags with undefined state after instruction
    }
    
    CPUFlags -- FlagsTracking : "tracks effects on"
```

Sources: [disOps/x86header.py:241-251](), [src/instructions.h:391-401]()

For each instruction, diStorm3 tracks:
- Which CPU flags the instruction modifies
- Which flags it tests (e.g., conditional jumps test specific flags)
- Which flags become undefined after the instruction executes

This information is stored in compact form in the `_InstSharedInfo` structure using bit masks.

Sources: [src/instructions.h:413-425](), [disOps/x86generator.py:286-390]()

## Flow Control Information

Instructions are also categorized by their flow control behavior:

```mermaid
classDiagram
    class FlowControl {
        <<enumeration>>
        CALL - Function call
        RET - Return from function
        SYS - System call
        UNC_BRANCH - Unconditional branch
        CND_BRANCH - Conditional branch
        INT - Interrupt
        CMOV - Conditional move
        HLT - Halt
    }
```

Sources: [disOps/x86header.py:211-221](), [disOps/x86generator.py:166-184]()

This flow control information is stored in the `meta` field of the `_InstSharedInfo` structure, allowing the disassembler to identify and properly handle instructions that affect program flow.

Sources: [src/instructions.h:422-425](), [disOps/x86generator.py:166-184]()

## Instruction Generation Process

The instruction information in diStorm3 is not manually coded but generated using Python tools:

```mermaid
flowchart TD
    x86db["x86db.py
    (Instruction Database)"] --> x86generator["x86generator.py
    (Code Generator)"]
    
    x86sets["x86sets.py
    (Instruction Definitions)"] --> x86db
    
    x86header["x86header.py
    (Enumerations & Constants)"] --> x86db
    x86header --> x86generator
    
    x86generator --> insts["insts.c
    (Generated Tables)"]
    
    disOps["disOps.py
    (Main Generator)"] --> x86sets
    disOps --> x86generator
```

Sources: [disOps/x86header.py](), [disOps/x86generator.py](), [disOps/x86db.py]()

The generation process:

1. Instruction definitions are specified in `x86sets.py` (not provided in the code snippets)
2. `x86db.py` builds a trie-based database of all instructions
3. `x86generator.py` formats the instructions into C code structures
4. `disOps.py` orchestrates the generation process
5. The output is the `insts.c` file containing all instruction tables

This approach allows diStorm3 to maintain a large database of x86/AMD64 instructions without having to hand-code the information for each instruction.

Sources: [src/insts.c:17-19](), [disOps/x86db.py:1-411]()

## Relationships Between Components

The following diagram shows how all the instruction representation components work together:

```mermaid
flowchart TD
    subgraph "Instruction Lookup"
        opcode["Machine Code Opcode Bytes"]
        tables["Instruction Tables
        (InstructionsTree)"]
        instInfo["Instruction Info
        (_InstInfo/_InstInfoEx)"]
        sharedInfo["Shared Info
        (_InstSharedInfo)"]
        flags["Flags Table
        (FlagsTable)"]
        mnemonics["Mnemonics Table
        (_MNEMONICS)"]
    end
    
    opcode -->|"Lookup"| tables
    tables -->|"Points to"| instInfo
    instInfo -->|"sharedIndex"| sharedInfo
    sharedInfo -->|"flagsIndex"| flags
    instInfo -->|"opcodeId"| mnemonics
    
    subgraph "Instruction Representation"
        dInst["_DInst Structure
        (Decoded Instruction)"]
        decodedInst["_DecodedInst Structure
        (Formatted Instruction)"]
    end
    
    instInfo -.->|"Used to populate"| dInst
    dInst -.->|"Formatted as"| decodedInst
```

Sources: [src/insts.h:19-36](), [src/instructions.h:413-455]()

When disassembling instructions, diStorm3:

1. Uses the opcode bytes to traverse the instruction tables
2. Retrieves the `_InstInfo` or `_InstInfoEx` structure for the instruction
3. Uses the `sharedIndex` to look up common information in `InstSharedInfoTable`
4. Retrieves flags from `FlagsTable` using the `flagsIndex`
5. Gets the mnemonic from the `_MNEMONICS` array using the `opcodeId`
6. Uses this information to populate a `_DInst` structure (internal representation)
7. May further format this into a `_DecodedInst` structure (human-readable form)

This comprehensive system allows diStorm3 to efficiently represent and disassemble the entire x86/AMD64 instruction set with all its complexities.

Sources: [src/insts.h:19-36](), [src/instructions.h:413-455]()

---

# Page: API Documentation

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/distorm.h](include/distorm.h)
- [python/distorm3/__init__.py](python/distorm3/__init__.py)
- [src/decoder.c](src/decoder.c)

</details>



This page provides comprehensive documentation for the diStorm3 API across all supported language bindings. diStorm3 offers a consistent interface for disassembling x86/AMD64 machine code through its native C/C++ API and various language bindings. For information about the architectural design of diStorm3, see [Architecture](#2).

## Core API Concepts

diStorm3 provides two primary API interfaces for disassembling code:

1. **Decode API** - Returns human-readable, formatted disassembly text
2. **Decompose API** - Returns structured data representing disassembled instructions

The API consistently supports three decoding modes across all language bindings:
- `Decode16Bits` (16-bit mode)
- `Decode32Bits` (32-bit mode)
- `Decode64Bits` (64-bit/AMD64 mode)

```mermaid
flowchart LR
    subgraph "diStorm3 API Structure"
        code["Machine Code"]
        
        subgraph "Decompose API Path"
            decompose["distorm_decompose()"] --> 
            dInst["_DInst Structure"]
        end
        
        subgraph "Decode API Path"
            decode["distorm_decode()"] --> 
            decodedInst["_DecodedInst Structure"]
        end
        
        code --> decompose
        code --> decode
        dInst --> format["distorm_format()"]
        format --> decodedInst
    end
```

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## C/C++ API

The native C/C++ API provides direct access to the core disassembly functionality.

### Key Data Structures

#### _CodeInfo

Contains information about the code to be disassembled:

```c
typedef struct {
    _OffsetType codeOffset, addrMask;
    _OffsetType nextOffset;
    const uint8_t* code;
    int codeLen;
    _DecodeType dt;
    unsigned int features;
} _CodeInfo;
```

- `codeOffset`: Memory address where the code is located
- `addrMask`: Mask for addresses (typically 0xFFFFFFFF for 32-bit)
- `nextOffset`: Output field containing the offset after decoding
- `code`: Pointer to the code buffer
- `codeLen`: Length of code buffer
- `dt`: Decode type (16/32/64 bits)
- `features`: Decoding features/options

Sources: [include/distorm.h:93-117]()

#### _DInst

Represents a disassembled instruction in structured format:

```c
typedef struct {
    _Value imm;
    uint64_t disp;
    _OffsetType addr;
    uint16_t flags;
    uint16_t unusedPrefixesMask;
    uint32_t usedRegistersMask;
    uint16_t opcode;
    _Operand ops[4];
    uint8_t opsNo;
    uint8_t size;
    uint8_t segment;
    uint8_t base, scale;
    uint8_t dispSize;
    uint16_t meta;
    uint16_t modifiedFlagsMask, testedFlagsMask, undefinedFlagsMask;
} _DInst;
```

This structure contains all the details of a disassembled instruction, including its operands, opcode, memory address, and more.

Sources: [include/distorm.h:228-179]()

#### _DecodedInst

Represents a formatted disassembled instruction with human-readable text:

```c
typedef struct {
    _OffsetType offset;
    unsigned int size;
    _WString mnemonic;
    _WString operands;
    _WString instructionHex;
} _DecodedInst;
```

- `offset`: Memory address of the instruction
- `size`: Size of instruction in bytes
- `mnemonic`: Instruction mnemonic (e.g., "MOV", "ADD")
- `operands`: Operands text representation
- `instructionHex`: Hexadecimal representation of the instruction bytes

Sources: [include/distorm.h:274-280]()

### Core Functions

```mermaid
classDiagram
    class "_DecodeType" {
        <<enumeration>>
        Decode16Bits = 0
        Decode32Bits = 1
        Decode64Bits = 2
    }
    
    class "distorm_decode" {
        +codeOffset: _OffsetType
        +code: uint8_t*
        +codeLen: int
        +dt: _DecodeType
        +result: _DecodedInst[]
        +maxInstructions: unsigned int
        +usedInstructionsCount: unsigned int*
        +returns: _DecodeResult
    }
    
    class "distorm_decompose" {
        +ci: _CodeInfo*
        +result: _DInst[]
        +maxInstructions: unsigned int
        +usedInstructionsCount: unsigned int*
        +returns: _DecodeResult
    }
    
    class "distorm_format" {
        +ci: _CodeInfo*
        +di: _DInst*
        +result: _DecodedInst*
        +returns: void
    }
    
    class "_DecodeResult" {
        <<enumeration>>
        DECRES_NONE = 0
        DECRES_SUCCESS = 1
        DECRES_MEMORYERR = 2
        DECRES_INPUTERR = 3
    }
    
    distorm_decode -- _DecodeType
    distorm_decompose -- _DecodeType
    distorm_decode -- _DecodeResult
    distorm_decompose -- _DecodeResult
```

Sources: [include/distorm.h:428-491]()

#### distorm_decompose

Decomposes machine code into `_DInst` structures:

```c
_DecodeResult distorm_decompose64(_CodeInfo* ci, _DInst result[], 
                                  unsigned int maxInstructions, 
                                  unsigned int* usedInstructionsCount);
```

- 32-bit version: `distorm_decompose32`
- 64-bit version: `distorm_decompose64`

Sources: [include/distorm.h:458-459]()

#### distorm_decode

Disassembles and formats machine code into `_DecodedInst` structures:

```c
_DecodeResult distorm_decode64(_OffsetType codeOffset, const unsigned char* code, 
                               int codeLen, _DecodeType dt, _DecodedInst result[], 
                               unsigned int maxInstructions, 
                               unsigned int* usedInstructionsCount);
```

- 32-bit version: `distorm_decode32`
- 64-bit version: `distorm_decode64`

Sources: [include/distorm.h:463-466]()

#### distorm_format

Formats a `_DInst` structure into a `_DecodedInst` structure:

```c
void distorm_format64(const _CodeInfo* ci, const _DInst* di, _DecodedInst* result);
```

- 32-bit version: `distorm_format32`
- 64-bit version: `distorm_format64`

Sources: [include/distorm.h:464-466]()

### Decoding Features

diStorm3 supports various decoding features that can be set in the `features` field of `_CodeInfo`:

| Feature Flag | Description |
|--------------|-------------|
| `DF_NONE` | No special features |
| `DF_MAXIMUM_ADDR16` | Limit addresses to 16 bits |
| `DF_MAXIMUM_ADDR32` | Limit addresses to 32 bits |
| `DF_RETURN_FC_ONLY` | Return only flow control instructions |
| `DF_STOP_ON_CALL` | Stop decoding on CALL instructions |
| `DF_STOP_ON_RET` | Stop decoding on RET instructions |
| `DF_STOP_ON_SYS` | Stop decoding on system call/return instructions |
| `DF_STOP_ON_UNC_BRANCH` | Stop decoding on unconditional branch instructions |
| `DF_STOP_ON_CND_BRANCH` | Stop decoding on conditional branch instructions |
| `DF_STOP_ON_INT` | Stop decoding on interrupt instructions |
| `DF_STOP_ON_CMOV` | Stop decoding on conditional move instructions |
| `DF_STOP_ON_HLT` | Stop decoding on HLT instruction |
| `DF_STOP_ON_PRIVILEGED` | Stop decoding on privileged instructions |
| `DF_STOP_ON_UNDECODEABLE` | Stop decoding on undecodeable instructions |
| `DF_SINGLE_BYTE_STEP` | Step one byte at a time |
| `DF_FILL_EFLAGS` | Fill in EFLAGS information |
| `DF_USE_ADDR_MASK` | Use address mask in CodeInfo |
| `DF_STOP_ON_FLOW_CONTROL` | Combination of all flow control stop flags |

Sources: [include/distorm.h:367-403]()

## Python API

diStorm3 provides Python bindings that wrap the C/C++ API in a Pythonic interface.

### Key Functions

#### Decode

Decodes instructions and returns a list of tuples:

```python
def Decode(offset, code, type=Decode32Bits):
    """
    @type  offset: long
    @param offset: Memory address where the code is located.
    @type  code: str
    @param code: Code to disassemble.
    @type  type: int
    @param type: Disassembly type (Decode16Bits/Decode32Bits/Decode64Bits)
    @rtype:  list of tuple(long, int, str, str)
    @return: List of (addr, size, mnemonic, hex_bytes) tuples
    """
```

Each tuple contains:
- Memory address of instruction
- Size of instruction in bytes
- Disassembly text
- Hexadecimal representation of instruction bytes

Sources: [python/distorm3/__init__.py:332-361]()

#### DecodeGenerator

Generator version of `Decode`:

```python
def DecodeGenerator(codeOffset, code, dt):
    """
    Generator version of Decode that yields instructions one at a time
    """
```

Sources: [python/distorm3/__init__.py:248-331]()

#### Decompose

Decomposes instructions and returns a list of `Instruction` objects:

```python
def Decompose(offset, code, type=Decode32Bits, features=0):
    """
    @type  offset: long
    @param offset: Memory address where the code is located.
    @type  code: str
    @param code: Code to disassemble.
    @type  type: int
    @param type: Disassembly type (Decode16Bits/Decode32Bits/Decode64Bits)
    @type  features: int
    @param features: Decoding features
    @rtype:  list of Instruction objects
    @return: List of Instruction objects
    """
```

Sources: [python/distorm3/__init__.py:720-747]()

#### DecomposeGenerator

Generator version of `Decompose`:

```python
def DecomposeGenerator(codeOffset, code, dt, features=0):
    """
    Generator version of Decompose that yields instructions one at a time
    """
```

Sources: [python/distorm3/__init__.py:651-719]()

### Key Classes

#### Instruction

Represents a disassembled instruction:

```python
class Instruction(object):
    """
    Represents a disassembled instruction with all its properties
    """
    # Properties:
    # - instructionBytes: Raw instruction bytes
    # - opcode: Instruction opcode ID
    # - operands: List of operands
    # - flags: Instruction flags
    # - address: Memory address of instruction
    # - size: Size of instruction in bytes
    # - mnemonic: Instruction mnemonic text
```

Sources: [python/distorm3/__init__.py:547-648]()

#### Operand

Represents an instruction operand:

```python
class Operand(object):
    """
    Represents an instruction operand
    """
    # Properties:
    # - type: Operand type (OPERAND_IMMEDIATE, OPERAND_REGISTER, etc.)
    # - index: Register index
    # - name: Register name
    # - size: Operand size in bits
    # - value: Immediate value
    # - disp: Displacement value
    # - dispSize: Displacement size
    # - base: Base register
    # - segment: Segment register
```

Sources: [python/distorm3/__init__.py:482-545]()

### Constants

The Python API provides several important constants:

```python
# Decoding modes
Decode16Bits = 0     # 80286 decoding
Decode32Bits = 1     # IA-32 decoding
Decode64Bits = 2     # AMD64 decoding

# Operand types
OPERAND_NONE = ""
OPERAND_IMMEDIATE = "Immediate"
OPERAND_REGISTER = "Register"
OPERAND_ABSOLUTE_ADDRESS = "AbsoluteMemoryAddress"
OPERAND_MEMORY = "AbsoluteMemory"
OPERAND_FAR_MEMORY = "FarMemory"

# Decoding feature flags
DF_NONE = 0
DF_MAXIMUM_ADDR16 = 1
DF_MAXIMUM_ADDR32 = 2
# ... (same as C/C++ API)
```

Sources: [python/distorm3/__init__.py:185-246]()

## API Usage Examples

### C/C++ Example

Basic usage of the decompose API:

```c
#include "distorm.h"

int main() {
    // Initialize code buffer with x86 machine code
    unsigned char code[] = {0x33, 0xC0, 0x83, 0xC0, 0x05, 0xC3}; // XOR EAX, EAX; ADD EAX, 5; RET
    
    _CodeInfo ci;
    ci.code = code;
    ci.codeLen = sizeof(code);
    ci.codeOffset = 0x1000; // Virtual address
    ci.dt = Decode32Bits;
    ci.features = DF_NONE;
    
    // Allocate instruction buffer
    _DInst instructions[MAX_INSTRUCTIONS];
    unsigned int instructionCount = 0;
    
    // Decompose the code
    distorm_decompose(&ci, instructions, MAX_INSTRUCTIONS, &instructionCount);
    
    // Process instructions...
    
    return 0;
}
```

### Python Example

#### Using the Decode API

```python
import distorm3

# Example code - XOR EAX, EAX; ADD EAX, 5; RET
code = b"\x33\xC0\x83\xC0\x05\xC3"
offset = 0x1000  # Virtual address

# Disassemble the code
instructions = distorm3.Decode(offset, code, distorm3.Decode32Bits)

# Print disassembled instructions
for addr, size, mnemonic, hexbytes in instructions:
    print("0x%08x (%d) %-20s %s" % (addr, size, hexbytes, mnemonic))
```

Output:
```
0x00001000 (2) 33 C0                XOR EAX, EAX
0x00001002 (3) 83 C0 05             ADD EAX, 5
0x00001005 (1) C3                   RET
```

#### Using the Decompose API

```python
import distorm3

# Example code - XOR EAX, EAX; ADD EAX, 5; RET
code = b"\x33\xC0\x83\xC0\x05\xC3"
offset = 0x1000  # Virtual address

# Decompose the code
instructions = distorm3.Decompose(offset, code, distorm3.Decode32Bits)

# Print disassembled instructions
for instruction in instructions:
    print("0x%08x: %s" % (instruction.address, instruction.mnemonic))
    for operand in instruction.operands:
        print("  Operand: %s" % operand)
```

Output:
```
0x00001000: XOR
  Operand: EAX
  Operand: EAX
0x00001002: ADD
  Operand: EAX
  Operand: 0x5
0x00001005: RET
```

## API Feature Relationships

The following diagram shows the relationships between key API features:

```mermaid
graph TD
    subgraph "API Entry Points"
        decode["distorm_decode()/Decode()"]
        decompose["distorm_decompose()/Decompose()"]
    end
    
    subgraph "Input Parameters"
        codeOffset["Code Offset (Virtual Address)"]
        codeBuffer["Code Buffer"]
        decodeType["Decode Type (16/32/64)"]
        features["Features (DF_*)"]
    end
    
    subgraph "Output Structures"
        dInst["_DInst/Instruction"]
        decodedInst["_DecodedInst/Tuple"]
    end
    
    codeOffset --> decode
    codeBuffer --> decode
    decodeType --> decode
    decode --> decodedInst
    
    codeOffset --> decompose
    codeBuffer --> decompose
    decodeType --> decompose
    features --> decompose
    decompose --> dInst
    
    dInst --> format["distorm_format()"]
    format --> decodedInst
```

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## API Data Flow

This diagram shows the data flow through the diStorm3 API:

```mermaid
flowchart TB
    subgraph "Input"
        code["Machine Code"]
        offset["Address Offset"]
        dt["Decode Type"]
    end
    
    subgraph "Processing"
        prefixDecode["prefixes_decode()"]
        instLookup["inst_lookup()"]
        decodeInst["decode_inst()"]
        extractOperands["operands_extract()"]
    end
    
    subgraph "Output Types"
        dInst["_DInst Structure"]
        instruction["Instruction Class"]
        tuple["(addr, size, text, hex)"]
        decodedInst["_DecodedInst Structure"]
    end
    
    code --> prefixDecode
    offset --> decodeInst
    dt --> decodeInst
    
    prefixDecode --> instLookup
    instLookup --> decodeInst
    decodeInst --> extractOperands
    
    extractOperands --> dInst
    dInst --> instruction
    dInst --> format["distorm_format()"]
    format --> decodedInst
    decodedInst --> tuple
```

Sources: [src/decoder.c:88-423](), [python/distorm3/__init__.py:248-320](), [python/distorm3/__init__.py:651-747]()

## Language Binding Comparison

The following table compares the API across different language bindings:

| Feature | C/C++ API | Python API |
|---------|-----------|------------|
| **Decode Function** | `distorm_decode32`/`distorm_decode64` | `Decode`/`DecodeGenerator` |
| **Decompose Function** | `distorm_decompose32`/`distorm_decompose64` | `Decompose`/`DecomposeGenerator` |
| **Instruction Structure** | `_DInst` | `Instruction` class |
| **Formatted Result** | `_DecodedInst` | Tuple of (addr, size, text, hex) |
| **Operand Structure** | `_Operand` | `Operand` class |
| **Decoding Modes** | `Decode16Bits`, `Decode32Bits`, `Decode64Bits` | `Decode16Bits`, `Decode32Bits`, `Decode64Bits` |
| **Feature Flags** | `DF_*` constants | `DF_*` constants |

Sources: [include/distorm.h:456-480](), [python/distorm3/__init__.py:16-27]()

---

# Page: C/C++ API

# C/C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/distorm.h](include/distorm.h)
- [src/decoder.c](src/decoder.c)
- [src/distorm.c](src/distorm.c)

</details>



This page documents the native C/C++ API for the diStorm3 disassembler library. It covers the core functions, data structures, and usage patterns for integrating diStorm3 into C/C++ applications. For information about language bindings, see [Python API](#3.2), [Java API](#3.3), or [C# API](#3.4).

## Overview

The diStorm3 C/C++ API provides a powerful interface for disassembling x86/AMD64 machine code into either structured data or formatted text. The API consists of several core functions and data structures that allow for flexible and efficient disassembly operations.

```mermaid
flowchart TB
    subgraph "API Entry Points"
        decompose["distorm_decompose()"]
        decode["distorm_decode()"]
        format["distorm_format()"]
        version["distorm_version()"]
    end
    
    subgraph "Core Data Structures"
        codeinfo["_CodeInfo"]
        dinst["_DInst"]
        decodedInst["_DecodedInst"]
    end
    
    decompose --> dinst
    codeinfo --> decompose
    codeinfo --> decode
    decode --> decodedInst
    dinst --> format
    format --> decodedInst
```

Sources: [include/distorm.h:456-491](), [src/distorm.c:22-46](), [src/distorm.c:135-354](), [src/distorm.c:356-412]()

## Core Data Structures

### CodeInfo Structure

The `_CodeInfo` structure contains all the information needed to disassemble a block of code:

```c
typedef struct {
    _OffsetType codeOffset, addrMask;
    _OffsetType nextOffset; /* nextOffset is OUT only. */
    const uint8_t* code;
    int codeLen; /* Using signed integer makes it easier to detect an underflow. */
    _DecodeType dt;
    unsigned int features;
} _CodeInfo;
```

| Field | Description |
|-------|-------------|
| `codeOffset` | The starting address of the code (virtual address) |
| `addrMask` | Mask for address truncation |
| `nextOffset` | Output parameter indicating the offset after disassembly |
| `code` | Pointer to the binary code buffer |
| `codeLen` | Length of the code buffer in bytes |
| `dt` | Decoding mode (16, 32, or 64 bits) |
| `features` | Decoding features/flags to control the disassembly process |

Sources: [include/distorm.h:110-117]()

### DInst Structure

The `_DInst` structure represents a disassembled instruction in a structured form, suitable for programmatic analysis:

```c
typedef struct {
    _Value imm;
    uint64_t disp;
    _OffsetType addr;
    uint16_t flags;
    uint16_t unusedPrefixesMask;
    uint32_t usedRegistersMask;
    uint16_t opcode;
    _Operand ops[4];
    uint8_t opsNo;
    uint8_t size;
    uint8_t segment;
    uint8_t base, scale;
    uint8_t dispSize;
    uint16_t meta;
    uint16_t modifiedFlagsMask, testedFlagsMask, undefinedFlagsMask;
} _DInst;
```

Key fields:
- `imm`: Immediate value (if any)
- `disp`: Displacement value for memory operands
- `addr`: Virtual address of the instruction
- `flags`: General flags of the instruction
- `opcode`: ID of the instruction opcode
- `ops`: Array of operands (up to 4)
- `opsNo`: Number of operands used
- `size`: Size of the instruction in bytes
- `meta`: Information about instruction set class and flow control

Sources: [include/distorm.h:228-258]()

### DecodedInst Structure

The `_DecodedInst` structure represents a human-readable formatted instruction:

```c
typedef struct {
    _OffsetType offset;
    unsigned int size;
    _WString mnemonic;
    _WString operands;
    _WString instructionHex;
} _DecodedInst;
```

| Field | Description |
|-------|-------------|
| `offset` | Virtual address of the instruction |
| `size` | Size of the instruction in bytes |
| `mnemonic` | Instruction mnemonic as text |
| `operands` | Operands of the instruction as text |
| `instructionHex` | Hexadecimal representation of the instruction bytes |

Sources: [include/distorm.h:274-280]()

```mermaid
classDiagram
    class "_CodeInfo" {
        codeOffset: _OffsetType
        addrMask: _OffsetType
        nextOffset: _OffsetType
        code: uint8_t*
        codeLen: int
        dt: _DecodeType
        features: unsigned int
    }
    
    class "_DInst" {
        imm: _Value
        disp: uint64_t
        addr: _OffsetType
        flags: uint16_t
        opcode: uint16_t
        ops[4]: _Operand
        opsNo: uint8_t
        size: uint8_t
        meta: uint16_t
    }
    
    class "_DecodedInst" {
        offset: _OffsetType
        size: unsigned int
        mnemonic: _WString
        operands: _WString
        instructionHex: _WString
    }
    
    class "_Operand" {
        type: uint8_t
        index: uint8_t
        size: uint16_t
    }
    
    _DInst "1" *-- "0..4" _Operand : contains
    _DInst --> _DecodedInst : formatted as
    _CodeInfo --> _DInst : input for
```

Sources: [include/distorm.h:110-280]()

## API Functions

### distorm_decompose

This function decomposes machine code into structured data without text formatting.

```c
_DecodeResult distorm_decompose(_CodeInfo* ci, _DInst result[], 
                               unsigned int maxInstructions, 
                               unsigned int* usedInstructionsCount);
```

Parameters:
- `ci`: Pointer to a `_CodeInfo` structure with information about the code to disassemble
- `result`: Array of `_DInst` structures to be filled
- `maxInstructions`: Maximum number of instructions to decode
- `usedInstructionsCount`: Output parameter for the number of instructions decoded

Return value: `_DecodeResult` indicating success or specific error

Sources: [include/distorm.h:456-459](), [src/distorm.c:22-44]()

### distorm_decode

This function disassembles machine code and produces human-readable text.

```c
_DecodeResult distorm_decode(_OffsetType codeOffset, const unsigned char* code,
                             int codeLen, _DecodeType dt, _DecodedInst result[],
                             unsigned int maxInstructions, 
                             unsigned int* usedInstructionsCount);
```

Parameters:
- `codeOffset`: Starting address of the code
- `code`: Pointer to the code buffer
- `codeLen`: Length of the code buffer
- `dt`: Decoding mode (16, 32, or 64 bits)
- `result`: Array of `_DecodedInst` structures to be filled
- `maxInstructions`: Maximum number of instructions to decode
- `usedInstructionsCount`: Output parameter for the number of instructions decoded

Return value: `_DecodeResult` indicating success or specific error

Sources: [include/distorm.h:463-464](), [src/distorm.c:356-412]()

### distorm_format

This function formats a `_DInst` structure into a human-readable `_DecodedInst` structure.

```c
void distorm_format(const _CodeInfo* ci, const _DInst* di, _DecodedInst* result);
```

Parameters:
- `ci`: Pointer to a `_CodeInfo` structure with context information
- `di`: Pointer to a `_DInst` structure with the instruction to format
- `result`: Pointer to a `_DecodedInst` structure to be filled

Sources: [include/distorm.h:464-465](), [src/distorm.c:135-354]()

### distorm_version

This function returns the version of the diStorm library.

```c
unsigned int distorm_version(void);
```

Return value: The version number of the library

Sources: [include/distorm.h:491](), [src/distorm.c:416-419]()

## Disassembly Process Flow

```mermaid
flowchart TD
    subgraph "User Code"
        setupCI["Setup _CodeInfo"]
        allocateResults["Allocate Results Array"]
        processResults["Process Results"]
    end
    
    subgraph "API Calls"
        decomposeCall["distorm_decompose()"]
        decodeCall["distorm_decode()"]
    end
    
    subgraph "Internal Processes"
        decodeInternal["decode_internal()"]
        decodeInst["decode_inst()"]
        formatInst["distorm_format()"]
    end
    
    setupCI --> allocateResults
    allocateResults --> decomposeCall
    allocateResults --> decodeCall
    
    decomposeCall --> decodeInternal
    decodeCall --> decodeInternal
    
    decodeInternal --> decodeInst
    decodeInst --> formatInst
    formatInst --> processResults
```

Sources: [src/distorm.c:22-44](), [src/distorm.c:356-412](), [src/decoder.c:433-574]()

## Configuration Macros

diStorm3 provides several configuration macros that affect the behavior of the C/C++ API:

| Macro | Description |
|-------|-------------|
| `SUPPORT_64BIT_OFFSET` | Enable support for 64-bit offsets |
| `DISTORM_STATIC` | Define for static linking |
| `DISTORM_DYNAMIC` | Define for dynamic linking |
| `DISTORM_LIGHT` | Define to exclude text-formatting functionality |

Sources: [include/distorm.h:26-34](), [include/distorm.h:260-282](), [include/distorm.h:461-480]()

## Operand Types and Flags

### Operand Types

diStorm3 defines several operand types in the `_OperandType` enumeration:

```c
typedef enum { O_NONE, O_REG, O_IMM, O_IMM1, O_IMM2, O_DISP, O_SMEM, O_MEM, O_PC, O_PTR } _OperandType;
```

| Type | Description |
|------|-------------|
| `O_NONE` | No operand |
| `O_REG` | Register operand |
| `O_IMM` | Immediate value |
| `O_DISP` | Memory with displacement only |
| `O_SMEM` | Simple memory dereference |
| `O_MEM` | Complex memory dereference |
| `O_PC` | Relative address |
| `O_PTR` | Far pointer |

Sources: [include/distorm.h:119]()

### Instruction Flags

diStorm3 defines numerous flags to indicate instruction properties:

| Flag | Description |
|------|-------------|
| `FLAG_LOCK` | Instruction has LOCK prefix |
| `FLAG_REPNZ` | Instruction has REPNZ prefix |
| `FLAG_REP` | Instruction has REP prefix |
| `FLAG_HINT_TAKEN` | Branch hint is taken |
| `FLAG_HINT_NOT_TAKEN` | Branch hint is not taken |
| `FLAG_IMM_SIGNED` | Immediate value is sign-extended |
| `FLAG_DST_WR` | Destination operand is writable |
| `FLAG_RIP_RELATIVE` | Instruction uses RIP-relative addressing |

Sources: [include/distorm.h:187-208]()

## Usage Example

Below is a simplified pattern for using the diStorm3 C/C++ API to disassemble a block of code:

1. Set up the `_CodeInfo` structure with code information
2. Allocate an array of `_DInst` or `_DecodedInst` structures
3. Call `distorm_decompose` or `distorm_decode`
4. Process the results

```c
// Set up code info
_CodeInfo ci;
ci.codeOffset = 0x1000;
ci.code = codeBuffer;
ci.codeLen = codeSize;
ci.dt = Decode32Bits;  // Or Decode16Bits, Decode64Bits
ci.features = DF_NONE;

// Allocate result array
_DInst results[MAX_INSTRUCTIONS];
unsigned int instructionsCount = 0;

// Decompose the code
_DecodeResult res = distorm_decompose(&ci, results, MAX_INSTRUCTIONS, &instructionsCount);

// Process results
if (res == DECRES_SUCCESS) {
    for (unsigned int i = 0; i < instructionsCount; i++) {
        // Access instruction details through results[i]
    }
}
```

Sources: [src/distorm.c:390-400]()

## Advanced Features

### Decoding Features

The `features` field of the `_CodeInfo` structure can be set to control various aspects of the disassembly process:

| Feature | Description |
|---------|-------------|
| `DF_NONE` | No special features |
| `DF_MAXIMUM_ADDR16` | Limit addresses to 16 bits |
| `DF_MAXIMUM_ADDR32` | Limit addresses to 32 bits |
| `DF_RETURN_FC_ONLY` | Return only flow control instructions |
| `DF_STOP_ON_CALL` | Stop disassembly after CALL instructions |
| `DF_STOP_ON_RET` | Stop disassembly after RET instructions |
| `DF_STOP_ON_FLOW_CONTROL` | Stop on any flow control instruction |
| `DF_SINGLE_BYTE_STEP` | Disassemble one byte at a time |
| `DF_FILL_EFLAGS` | Fill in CPU flags information |

Sources: [include/distorm.h:367-403]()

### CPU Flags

The `_DInst` structure contains masks for CPU flags that are affected by the instruction:

```c
uint16_t modifiedFlagsMask, testedFlagsMask, undefinedFlagsMask;
```

These fields are only filled when the `DF_FILL_EFLAGS` feature is enabled.

Sources: [include/distorm.h:257](), [src/decoder.c:386-391]()

## Building with diStorm3

To use the C/C++ API, you need to:

1. Include the header file: `#include <distorm.h>`
2. Link against the diStorm3 library

When building applications that use diStorm3, you may need to define certain macros:

- `SUPPORT_64BIT_OFFSET` - Enable if you need 64-bit offset support
- `DISTORM_STATIC` - Define when using static linking
- `DISTORM_DYNAMIC` - Define when using dynamic linking

Sources: [include/distorm.h:26-34]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [make/win32/resource.rc](make/win32/resource.rc)
- [python/distorm3/__init__.py](python/distorm3/__init__.py)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)

</details>



This page documents the Python API for the diStorm3 disassembler library. The Python binding provides a convenient interface to access the powerful disassembly capabilities of diStorm3, allowing Python applications to disassemble x86 and AMD64 machine code. For information about the native C/C++ API, see [C/C++ API](#3.1).

## Introduction

The diStorm3 Python API enables disassembly of binary code through two primary interfaces:
1. Text-based disassembly - generating human-readable assembly instructions
2. Structured decomposition - providing detailed programmatic access to instruction attributes

These interfaces allow developers to either display disassembled code or perform sophisticated binary code analysis within Python applications.

Sources: [python/distorm3/__init__.py:1-13]()

## Installation

### From PyPI

The simplest way to install diStorm3 is through pip:

```bash
pip install distorm3
```

### From Source

To build and install from source:

1. Clone the repository:
```bash
git clone https://github.com/gdabah/distorm.git
```

2. Build and install:
```bash
cd distorm
python setup.py install
```

The setup script compiles the native C library and installs the Python package.

Sources: [setup.py:1-65]()

## API Architecture

```mermaid
graph TD
    subgraph "Python Interface"
        PythonBinding["Python Binding<br>(distorm3 package)"]
        HighLevelAPI["High-Level API<br>(Decode, Decompose functions)"]
        ClassEntities["Class Entities<br>(Instruction, Operand)"]
        Constants["Constants<br>(Decode Types, Flags)"]
    end
    
    subgraph "Native Library"
        DistormDLL["Native Library<br>(_distorm3)"]
        Decode64["distorm_decode64 / distorm_decode32"]
        Decompose64["distorm_decompose64 / distorm_decompose32"]
        Format64["distorm_format64 / distorm_format32"]
    end
    
    PythonBinding --> HighLevelAPI
    PythonBinding --> ClassEntities
    PythonBinding --> Constants
    
    HighLevelAPI --> DistormDLL
    
    DistormDLL --> Decode64
    DistormDLL --> Decompose64
    DistormDLL --> Format64
    
    subgraph "Output Types"
        TextOutput["Text Output<br>(Assembly Instructions)"]
        StructuredOutput["Structured Output<br>(_DInst structures)"]
    end
    
    Decode64 --> TextOutput
    Decompose64 --> StructuredOutput
    
    style PythonBinding fill:#f9f9f9,stroke:#333
    style DistormDLL fill:#f9f9f9,stroke:#333
```

The Python API bridges between Python code and the native diStorm3 library, providing a Pythonic interface to the disassembler's core functionality.

Sources: [python/distorm3/__init__.py:38-69](), [setup.py:14-19]()

## Core API Functions

The diStorm3 Python API provides four main functions for disassembly:

| Function | Return Type | Description |
|---|---|---|
| `Decode` | List of tuples | Disassembles code to text representation |
| `DecodeGenerator` | Generator of tuples | Generator version of `Decode` |
| `Decompose` | List of `Instruction` objects | Disassembles code to structured instruction data |
| `DecomposeGenerator` | Generator of `Instruction` objects | Generator version of `Decompose` |

Each function supports different disassembly modes:

| Constant | Value | Description |
|---|---|---|
| `Decode16Bits` | 0 | 16-bit mode (80286 decoding) |
| `Decode32Bits` | 1 | 32-bit mode (IA-32 decoding) |
| `Decode64Bits` | 2 | 64-bit mode (AMD64 decoding) |

Sources: [python/distorm3/__init__.py:16-27](), [python/distorm3/__init__.py:185-188]()

## Text Disassembly Interface

### Decode Function

```python
Decode(offset, code, type=Decode32Bits)
```

The `Decode` function takes binary machine code and returns a list of disassembled instructions.

**Parameters:**
- `offset`: Memory address where the code is located (used for address display)
- `code`: Binary code to disassemble (bytes or string)
- `type`: Decoding mode (`Decode16Bits`, `Decode32Bits`, or `Decode64Bits`)

**Returns:**
A list of tuples, where each tuple contains:
1. Address of the instruction
2. Size of the instruction in bytes
3. Disassembly string of the instruction
4. Hexadecimal representation of the instruction bytes

**Example:**
```python
import distorm3

# Sample code bytes (x86 machine code)
code = b"\x90\x89\xD8\xC3"  # NOP, MOV EAX,EBX, RET
offset = 0x1000  # Virtual address

# Disassemble in 32-bit mode
instructions = distorm3.Decode(offset, code, distorm3.Decode32Bits)

for i, (address, size, instruction, hex_bytes) in enumerate(instructions):
    print(f"#{i}: 0x{address:08x} ({size}) {instruction} | {hex_bytes}")
```

This will output:
```
#0: 0x00001000 (1) NOP | 90
#1: 0x00001001 (2) MOV EAX, EBX | 89D8
#2: 0x00001003 (1) RET | C3
```

Sources: [python/distorm3/__init__.py:332-361]()

### DecodeGenerator Function

```python
DecodeGenerator(codeOffset, code, dt)
```

Works like `Decode` but returns a generator instead of a list, which is more memory-efficient for large code segments.

Sources: [python/distorm3/__init__.py:248-331]()

## Structured Disassembly Interface

```mermaid
classDiagram
    class "Instruction" {
        +address: int
        +size: int
        +mnemonic: str
        +instructionBytes: bytes
        +operands: list[Operand]
        +flags: list[str]
        +segment: int
        +privileged: bool
        +instructionClass: str
        +flowControl: str
        +modifiedFlags: int
        +testedFlags: int
        +undefinedFlags: int
        +__str__(): str
    }
    
    class "Operand" {
        +type: str
        +index: int
        +name: str
        +size: int
        +value: int
        +disp: int
        +dispSize: int
        +base: int
        +segment: int
        +scale: int
        +__str__(): str
    }
    
    class "Decompose()" {
        <<function>>
        Returns List[Instruction]
    }
    
    class "DecomposeGenerator()" {
        <<function>>
        Yields Instruction
    }
    
    Instruction "1" *-- "0..*" Operand
    Decompose --> Instruction : returns
    DecomposeGenerator --> Instruction : yields
```

### Decompose Function

```python
Decompose(offset, code, type=Decode32Bits, features=0)
```

The `Decompose` function returns detailed structured representation of disassembled instructions.

**Parameters:**
- `offset`: Memory address where the code is located
- `code`: Binary code to disassemble
- `type`: Decoding mode
- `features`: Optional flags to control disassembly behavior

**Returns:**
A list of `Instruction` objects, each providing detailed information about an instruction.

**Example:**
```python
import distorm3

code = b"\x90\x89\xD8\xC3"  # NOP, MOV EAX,EBX, RET
offset = 0x1000

# Get structured instruction information
instructions = distorm3.Decompose(offset, code, distorm3.Decode32Bits)

for inst in instructions:
    print(f"0x{inst.address:08x}: {inst.mnemonic}")
    for op in inst.operands:
        print(f"  - {op}")
```

Sources: [python/distorm3/__init__.py:720-747]()

### DecomposeGenerator Function

```python
DecomposeGenerator(codeOffset, code, dt, features=0)
```

Works like `Decompose` but returns a generator for memory-efficient processing of large code blocks.

Sources: [python/distorm3/__init__.py:651-719]()

## Instruction Class

The `Instruction` class represents a disassembled instruction with detailed information.

**Attributes:**
- `address`: Memory address of the instruction
- `size`: Size of the instruction in bytes
- `mnemonic`: Instruction mnemonic (e.g., "MOV", "ADD")
- `instructionBytes`: Raw bytes of the instruction
- `operands`: List of `Operand` objects
- `flags`: List of instruction flags as strings
- `rawFlags`: Raw flags value
- `meta`: Meta information about the instruction
- `privileged`: Whether this is a privileged instruction
- `instructionClass`: Instruction set class (e.g., "ISC_INTEGER", "ISC_FPU")
- `flowControl`: Flow control type (e.g., "FC_CALL", "FC_RET")
- `modifiedFlags`: CPU flags modified by this instruction
- `testedFlags`: CPU flags tested by this instruction
- `undefinedFlags`: CPU flags with undefined behavior after this instruction

Sources: [python/distorm3/__init__.py:547-648]()

## Operand Class

The `Operand` class represents an instruction operand with detailed information.

**Attributes:**
- `type`: Type of operand (e.g., "Immediate", "Register", "AbsoluteMemory")
- `index`: Register index (for register operands)
- `name`: Register name (for register operands)
- `size`: Size of the operand in bytes
- `value`: Value (for immediate operands)
- `disp`: Displacement value (for memory operands)
- `dispSize`: Displacement size
- `base`: Base register (for memory operands)
- `segment`: Segment register
- `scale`: Scale factor (for memory operands with scaled index)

**Operand Types:**
- `OPERAND_NONE`: No operand
- `OPERAND_IMMEDIATE`: Immediate value
- `OPERAND_REGISTER`: CPU register
- `OPERAND_ABSOLUTE_ADDRESS`: Memory address
- `OPERAND_MEMORY`: Memory reference
- `OPERAND_FAR_MEMORY`: Far memory reference (with segment)

Sources: [python/distorm3/__init__.py:363-371](), [python/distorm3/__init__.py:482-546]()

## Constants and Flags

### Instruction Set Classes

The API provides constants identifying the instruction set a particular instruction belongs to:

- `ISC_UNKNOWN`: Unknown instruction set
- `ISC_INTEGER`: General integer operations
- `ISC_FPU`: x87 FPU operations
- `ISC_MMX`: MMX instructions
- `ISC_SSE` to `ISC_SSE4_A`: Various SSE instruction sets
- `ISC_3DNOW` and `ISC_3DNOWEXT`: 3DNow! instructions
- `ISC_VMX`, `ISC_SVM`: Virtualization instructions
- `ISC_AVX`, `ISC_FMA`, `ISC_AES`, `ISC_CLMUL`: Advanced instruction sets

### Flow Control Flags

Flags indicating the flow control behavior of instructions:

- `FC_NONE`: Regular instruction without flow control
- `FC_CALL`: Call instruction
- `FC_RET`: Return instruction
- `FC_SYS`: System call instruction
- `FC_UNC_BRANCH`: Unconditional branch
- `FC_CND_BRANCH`: Conditional branch
- `FC_INT`: Interrupt
- `FC_CMOV`: Conditional move
- `FC_HLT`: Halt instruction

Sources: [python/distorm3/__init__.py:372-434]()

### Decode Features

The `features` parameter for `Decompose` and `DecomposeGenerator` functions can include:

- `DF_STOP_ON_CALL`: Stop disassembly on CALL instruction
- `DF_STOP_ON_RET`: Stop disassembly on RET instruction
- `DF_STOP_ON_UNC_BRANCH`: Stop disassembly on unconditional branch
- `DF_STOP_ON_CND_BRANCH`: Stop disassembly on conditional branch
- `DF_STOP_ON_INT`: Stop disassembly on interrupt
- `DF_STOP_ON_PRIVILEGED`: Stop disassembly on privileged instruction
- `DF_FILL_EFLAGS`: Fill in CPU flags information
- Many others for specific disassembly control

Sources: [python/distorm3/__init__.py:222-246]()

## Examples

### Basic Disassembly

```python
import distorm3

# Example machine code (x86)
code = b"\x55\x8b\xec\x83\xec\x10\x53\x56\x57\x8b\x45\x08"
base_address = 0x401000

# Disassemble to text
instructions = distorm3.Decode(base_address, code, distorm3.Decode32Bits)
for address, size, instruction_text, hex_bytes in instructions:
    print(f"0x{address:08x}: {instruction_text} ({hex_bytes})")

# Disassemble to structured data
instructions = distorm3.Decompose(base_address, code, distorm3.Decode32Bits)
for instruction in instructions:
    print(f"0x{instruction.address:08x}: {instruction.mnemonic} ({len(instruction.operands)} operands)")
    for i, op in enumerate(instruction.operands):
        print(f"  Operand {i}: {op} (Type: {op.type})")
```

### Working with Large Code Blocks

```python
import distorm3

# Read a binary file
with open("executable.bin", "rb") as f:
    code = f.read()

# Use generator for memory efficiency
base_address = 0x400000
for address, size, instruction, hex_bytes in distorm3.DecodeGenerator(
    base_address, code, distorm3.Decode64Bits
):
    # Process each instruction
    print(f"0x{address:08x}: {instruction}")
    
    # Stop after 100 instructions for brevity
    if address >= base_address + 100:
        break
```

### Control Flow Analysis Example

```python
import distorm3

code = b"\xe8\x05\x00\x00\x00\x90\x90\x90\x90\x90\xc3"  # CALL +5, NOPs, RET
base_address = 0x1000

# Analyze with flow control information
instructions = distorm3.Decompose(base_address, code, distorm3.Decode32Bits)

for inst in instructions:
    flow_type = inst.flowControl
    print(f"0x{inst.address:08x}: {inst.mnemonic} - Flow: {flow_type}")
```

## Python Version Compatibility

The diStorm3 Python binding is compatible with both Python 2.x and 3.x. The module handles the compatibility internally and provides the same API across Python versions.

For Python 3, additional features may be supported and the binding uses more modern Python constructs internally.

Sources: [python/distorm3/__init__.py:6-7](), [python/distorm3/__init__.py:34-35]()

## Technical Implementation

The Python API for diStorm3 uses Python's ctypes library to interface with the native diStorm3 library. The binding dynamically loads the appropriate library based on the platform and Python version.

```mermaid
flowchart TD
    subgraph "Python API Call Flow"
        PythonApp["Python Application"]
        PyAPI["distorm3 Python Package"]
        CtypesInterface["ctypes Interface"]
        NativeLib["_distorm3 Native Library"]
        DecodeFn["distorm_decode64/32"]
        DecomposeFn["distorm_decompose64/32"]
        FormatFn["distorm_format64/32"]
        HighLevelAPI["Decode/Decompose Functions"]
        
        PythonApp --> PyAPI
        PyAPI --> HighLevelAPI
        HighLevelAPI --> CtypesInterface
        CtypesInterface --> NativeLib
        NativeLib --> DecodeFn
        NativeLib --> DecomposeFn
        NativeLib --> FormatFn
        
        DecodeFn --> Result["Disassembly Result"]
        DecomposeFn --> Result
        Result --> PythonObj["Python Objects"]
        PythonObj --> PythonApp
    end
```

When the Python API is imported, it automatically determines whether to use 32-bit or 64-bit offset functions based on the available library features. The API adapts transparently to the capabilities of the underlying native library.

Sources: [python/distorm3/__init__.py:40-69](), [src/config.h:23-28]()

## Performance Considerations

- For large code blocks, use the generator functions (`DecodeGenerator` and `DecomposeGenerator`) to avoid loading all results into memory at once.
- The native library is optimized for speed and memory usage, making diStorm3 one of the fastest disassemblers available.
- Structured decomposition (`Decompose`) involves more processing than text-only disassembly (`Decode`), so use the appropriate function based on your needs.

Sources: [python/distorm3/__init__.py:248-252](), [python/distorm3/__init__.py:651-655]()

---

# Page: Java API

# Java API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/java/distorm/src/Main.java](examples/java/distorm/src/Main.java)
- [examples/java/distorm/src/diStorm3/DecomposedInst.java](examples/java/distorm/src/diStorm3/DecomposedInst.java)
- [examples/java/distorm/src/diStorm3/OpcodeEnum.java](examples/java/distorm/src/diStorm3/OpcodeEnum.java)
- [examples/java/distorm/src/diStorm3/Opcodes.java](examples/java/distorm/src/diStorm3/Opcodes.java)
- [examples/java/distorm/src/diStorm3/distorm3.java](examples/java/distorm/src/diStorm3/distorm3.java)
- [examples/java/jdistorm.c](examples/java/jdistorm.c)
- [python/distorm3/_generated.py](python/distorm3/_generated.py)

</details>



This document describes the Java bindings for the diStorm3 disassembler library. The Java API provides a convenient way for Java applications to access the powerful disassembly capabilities of diStorm3, allowing developers to convert x86/AMD64 machine code into structured instruction data. For information about the core C/C++ library, see [C/C++ API](#3.1).

## Overview

The Java API consists of a set of Java classes that wrap the native diStorm3 library through JNI (Java Native Interface). This allows Java applications to decompose machine code into meaningful instruction structures that can be analyzed programmatically.

```mermaid
graph TD
    subgraph "Java API"
        distorm3["distorm3"] --> CodeInfo["CodeInfo"]
        distorm3 --> DecodedResult["DecodedResult"]
        distorm3 --> DecomposedResult["DecomposedResult"]
        DecodedResult --> DecodedInst["DecodedInst"]
        DecomposedResult --> DecomposedInst["DecomposedInst"]
        DecomposedInst --> Operand["Operand"]
        DecomposedInst --> DispVariant["DispVariant"]
        DecomposedInst --> ImmVariant["ImmVariant"]
        Opcodes["Opcodes"] --> OpcodeEnum["OpcodeEnum"]
    end
    
    subgraph "Native Library"
        JNIWrapper["jdistorm.c (JNI)"]
        CoreLib["diStorm Core Library"]
    end
    
    distorm3 -.JNI Call.-> JNIWrapper
    JNIWrapper --> CoreLib
```

Sources: [examples/java/distorm/src/diStorm3/distorm3.java](), [examples/java/jdistorm.c]()

## Core Classes

The Java API consists of the following key classes:

| Class | Description |
|-------|-------------|
| `distorm3` | Main class with static methods to access the native library functions |
| `CodeInfo` | Contains information about the code to be disassembled |
| `DecodedResult` | Container for the results of the `Decode` operation |
| `DecodedInst` | Represents a human-readable disassembled instruction |
| `DecomposedResult` | Container for the results of the `Decompose` operation |
| `DecomposedInst` | Represents a structured disassembled instruction |
| `Operand` | Represents an operand in a decomposed instruction |
| `OpcodeEnum` | Enum of all x86/AMD64 opcodes |
| `Opcodes` | Utility class to look up opcode enums by value |

Sources: [examples/java/distorm/src/diStorm3/distorm3.java](), [examples/java/distorm/src/diStorm3/DecomposedInst.java](), [examples/java/distorm/src/diStorm3/OpcodeEnum.java]()

## Disassembly Process

The diStorm3 Java API provides two main methods for disassembly:

```mermaid
flowchart LR
    subgraph "Input"
        Code["Machine Code"]
        CI["CodeInfo object"]
    end
    
    subgraph "Processing"
        Decode["distorm3.Decode()"]
        Decompose["distorm3.Decompose()"]
        Format["distorm3.Format()"]
    end
    
    subgraph "Output"
        DR["DecodedResult"]
        DcR["DecomposedResult"]
        DI["DecodedInst"]
    end
    
    Code --> CI
    CI --> Decode
    CI --> Decompose
    Decode --> DR
    Decompose --> DcR
    DcR -- "individual instruction" --> Format
    Format --> DI
```

Sources: [examples/java/distorm/src/diStorm3/distorm3.java:18-20](), [examples/java/distorm/src/Main.java:15-38]()

## Class Relationships

```mermaid
classDiagram
    class distorm3 {
        +static void Decode(CodeInfo ci, DecodedResult dr)
        +static void Decompose(CodeInfo ci, DecomposedResult dr)
        +static DecodedInst Format(CodeInfo ci, DecomposedInst di)
    }
    
    class CodeInfo {
        -long mCodeOffset
        -ByteBuffer mCode
        -int mDecodeType
        -int mFeatures
        +CodeInfo(long offset, byte[] code, DecodeType dt, int features)
    }
    
    class DecodedResult {
        -DecodedInst[] mInstructions
        -int mMaxInstructions
        +DecodedResult(int maxInstructions)
    }
    
    class DecodedInst {
        -String mMnemonic
        -String mOperands
        -String mHex
        -int mSize
        -long mOffset
        +String getMnemonic()
        +String getOperands()
        +String getHex()
        +int getSize()
        +long getOffset()
    }
    
    class DecomposedResult {
        -DecomposedInst[] mInstructions
        -int mMaxInstructions
        +DecomposedResult(int maxInstructions)
    }
    
    class DecomposedInst {
        -long mAddr
        -int mSize
        -int mFlags
        -int mSegment
        -int mBase
        -int mScale
        -int mOpcode
        -Operand[] mOperands
        -DispVariant mDisp
        -ImmVariant mImm
        -int mUnusedPrefixesMask
        -int mMeta
        -int mRegistersMask
        -int mModifiedFlagsMask
        -int mTestedFlagsMask
        -int mUndefinedFlagsMask
        +long getAddress()
        +int getSize()
        +OpcodeEnum getOpcode()
        +int getSegment()
        +boolean isSegmentDefault()
        +int getBase()
        +int getScale()
    }
    
    class Operand {
        -int mType
        -int mIndex
        -int mSize
    }
    
    class ImmVariant {
        -long mValue
        -int mSize
        +long getImm()
        +int getSize()
    }
    
    class DispVariant {
        -long mDisplacement
        -int mSize
        +long getDisplacement()
        +int getSize()
    }
    
    class OpcodeEnum {
        <<enumeration>>
        UNDEFINED
        ADD
        PUSH
        POP
        ...
    }
    
    class Opcodes {
        -static Map<Integer, OpcodeEnum> mOpcodes
        +static OpcodeEnum lookup(int op)
    }
    
    distorm3 ..> CodeInfo
    distorm3 ..> DecodedResult
    distorm3 ..> DecomposedResult
    distorm3 ..> DecodedInst
    DecodedResult *-- DecodedInst
    DecomposedResult *-- DecomposedInst
    DecomposedInst *-- Operand
    DecomposedInst *-- ImmVariant
    DecomposedInst *-- DispVariant
    DecomposedInst ..> OpcodeEnum
    Opcodes ..> OpcodeEnum
```

Sources: [examples/java/distorm/src/diStorm3/DecomposedInst.java](), [examples/java/distorm/src/diStorm3/distorm3.java](), [examples/java/distorm/src/diStorm3/OpcodeEnum.java]()

## Using the Java API

### Basic Usage

To use the diStorm3 Java API, follow these steps:

1. Load the native library (automatically done through the static initializer in the `distorm3` class)
2. Create a `CodeInfo` object with your machine code and decoding parameters
3. Create a result object (`DecodedResult` or `DecomposedResult`)
4. Call the appropriate disassembly method
5. Access the disassembled instructions from the result object

Here's a basic example of disassembling 32-bit x86 code:

```java
// Create a buffer with your machine code
byte[] code = new byte[] { (byte)0xc3, (byte)0x33, (byte)0xc0, (byte)0xc3 };

// Create a CodeInfo object (starting at address 0x1000, 32-bit mode)
CodeInfo ci = new CodeInfo(0x1000, code, DecodeType.Decode32Bits, 0);

// Create a DecodedResult to hold the disassembled instructions
DecodedResult result = new DecodedResult(10);  // Maximum of 10 instructions

// Disassemble the code
distorm3.Decode(ci, result);

// Process the disassembled instructions
for (DecodedInst inst : result.mInstructions) {
    System.out.printf("%x %s %s\n", inst.getOffset(), inst.getMnemonic(), inst.getOperands());
}
```

Sources: [examples/java/distorm/src/Main.java:14-27]()

### Advanced Usage with Decompose

For more detailed analysis, you can use the `Decompose` method which provides structured information about each instruction:

```java
// Create a DecomposedResult to hold the detailed instruction information
DecomposedResult detailedResult = new DecomposedResult(10);

// Decompose the code
distorm3.Decompose(ci, detailedResult);

// Process the decomposed instructions
for (DecomposedInst inst : detailedResult.mInstructions) {
    // Access specific instruction details
    OpcodeEnum opcode = inst.getOpcode();
    long address = inst.getAddress();
    int size = inst.getSize();
    
    // If needed, convert to human-readable format
    if (opcode != OpcodeEnum.RET) {
        DecodedInst readableInst = distorm3.Format(ci, inst);
        System.out.printf("%x %s %s\n", 
            readableInst.getOffset(), 
            readableInst.getMnemonic(), 
            readableInst.getOperands());
    }
}
```

Sources: [examples/java/distorm/src/Main.java:29-38]()

## API Reference

### distorm3 Class

The main class in the Java API with static methods for disassembly operations.

#### Methods

| Method | Description |
|--------|-------------|
| `static void Decode(CodeInfo ci, DecodedResult dr)` | Disassembles code into human-readable instructions |
| `static void Decompose(CodeInfo ci, DecomposedResult dr)` | Disassembles code into structured instruction data |
| `static DecodedInst Format(CodeInfo ci, DecomposedInst di)` | Converts a decomposed instruction to human-readable format |

#### Enums

| Enum | Description |
|------|-------------|
| `DecodeType` | Specifies the disassembly mode (16-bit, 32-bit, or 64-bit) |
| `Registers` | Enum of all CPU registers that can be referenced in instructions |

Sources: [examples/java/distorm/src/diStorm3/distorm3.java:14-36]()

### CodeInfo Class

Contains information about the code to be disassembled.

#### Constructor

```java
CodeInfo(long offset, byte[] code, DecodeType dt, int features)
```

| Parameter | Description |
|-----------|-------------|
| `offset` | The starting address of the code |
| `code` | The machine code bytes to disassemble |
| `dt` | The decode type (16-bit, 32-bit, or 64-bit) |
| `features` | Additional features to enable (usually 0) |

### DecodedInst Class

Represents a disassembled instruction in human-readable format.

#### Properties

| Property | Description |
|----------|-------------|
| `getMnemonic()` | Returns the instruction mnemonic (e.g., "MOV", "ADD") |
| `getOperands()` | Returns the instruction operands as a formatted string |
| `getHex()` | Returns the hexadecimal representation of the instruction |
| `getSize()` | Returns the size of the instruction in bytes |
| `getOffset()` | Returns the address (offset) of the instruction |

### DecomposedInst Class

Represents a disassembled instruction in structured format.

#### Properties

| Property | Description |
|----------|-------------|
| `getAddress()` | Returns the address of the instruction |
| `getSize()` | Returns the size of the instruction in bytes |
| `getOpcode()` | Returns the instruction opcode as an `OpcodeEnum` value |
| `getSegment()` | Returns the segment register (if used) |
| `isSegmentDefault()` | Indicates if the segment is the default segment |
| `getBase()` | Returns the base register (for memory operands) |
| `getScale()` | Returns the scale factor (for indexed memory operands) |
| `getUnusedPrefixesMask()` | Returns a mask of unused instruction prefixes |
| `getMeta()` | Returns metadata about the instruction |
| `getRegistersMask()` | Returns a mask of registers used by the instruction |
| `getModifiedFlagsMask()` | Returns a mask of CPU flags modified by the instruction |
| `getTestedFlagsMask()` | Returns a mask of CPU flags tested by the instruction |
| `getUndefinedFlagsMask()` | Returns a mask of CPU flags with undefined behavior after the instruction |

Sources: [examples/java/distorm/src/diStorm3/DecomposedInst.java:6-88]()

## JNI Implementation

The Java API communicates with the native diStorm3 library through JNI (Java Native Interface). The JNI implementation is in `jdistorm.c` and handles the conversion between Java objects and native diStorm3 structures.

### Native Methods

The native methods defined in the `distorm3` class are implemented in C and handle the following operations:

1. **Decode**: Calls `distorm_decode()` to convert machine code to human-readable instructions
2. **Decompose**: Calls `distorm_decompose()` to convert machine code to structured instruction data
3. **Format**: Calls `distorm_format()` to convert structured instruction data to human-readable format

```mermaid
sequenceDiagram
    participant Java as "Java Application"
    participant JNI as "JNI Layer (jdistorm.c)"
    participant Native as "diStorm3 Native Library"
    
    Java->>JNI: distorm3.Decode(ci, dr)
    JNI->>JNI: Convert Java objects to native structures
    JNI->>Native: distorm_decode()
    Native-->>JNI: Return decoded instructions
    JNI->>JNI: Convert native structures to Java objects
    JNI-->>Java: Update DecodedResult

    Java->>JNI: distorm3.Decompose(ci, dr)
    JNI->>JNI: Convert Java objects to native structures
    JNI->>Native: distorm_decompose()
    Native-->>JNI: Return decomposed instructions
    JNI->>JNI: Convert native structures to Java objects
    JNI-->>Java: Update DecomposedResult

    Java->>JNI: distorm3.Format(ci, di)
    JNI->>JNI: Convert Java objects to native structures
    JNI->>Native: distorm_format()
    Native-->>JNI: Return formatted instruction
    JNI->>JNI: Convert native structure to Java object
    JNI-->>Java: Return DecodedInst
```

Sources: [examples/java/jdistorm.c:127-326]()

## Operand Types and Instruction Metadata

The `DecomposedInst` class provides detailed information about operands and instruction metadata.

### Operand Structure

Each `Operand` in a `DecomposedInst` contains:

| Property | Description |
|----------|-------------|
| `mType` | The operand type (register, memory, immediate, etc.) |
| `mIndex` | The register index (if the operand is a register) |
| `mSize` | The operand size in bytes |

### Immediate and Displacement Variants

For immediate values and memory displacements, the `DecomposedInst` class contains inner classes:

- **ImmVariant**: Represents immediate operand values
  - `getValue()`: The immediate value
  - `getSize()`: The size of the immediate value in bytes

- **DispVariant**: Represents memory displacement values
  - `getDisplacement()`: The displacement value
  - `getSize()`: The size of the displacement in bytes

Sources: [examples/java/distorm/src/diStorm3/DecomposedInst.java:7-32]()

## Opcodes and Registers

The Java API provides enumerations for all x86/AMD64 opcodes and registers.

### OpcodeEnum

The `OpcodeEnum` enum contains all possible instruction opcodes that diStorm3 can decode. The `Opcodes` class provides a static method to look up an enum value by its numeric code:

```java
OpcodeEnum opcode = Opcodes.lookup(numericOpcode);
```

### Registers Enum

The `Registers` enum in the `distorm3` class contains all CPU registers that can be referenced in instructions:

```java
public enum Registers {
    RAX, RCX, RDX, RBX, RSP, RBP, RSI, RDI, R8, R9, R10, R11, R12, R13, R14, R15,
    EAX, ECX, EDX, EBX, ESP, EBP, ESI, EDI, R8D, R9D, R10D, R11D, R12D, R13D, R14D, R15D,
    // ... and many more registers
}
```

Sources: [examples/java/distorm/src/diStorm3/OpcodeEnum.java](), [examples/java/distorm/src/diStorm3/distorm3.java:22-36]()

## Loading the Native Library

The diStorm3 Java API automatically loads the native library through a static initializer in the `distorm3` class:

```java
static {
    System.loadLibrary("jdistorm");
}
```

Make sure the `jdistorm` native library is available in your Java library path when using the diStorm3 Java API.

Sources: [examples/java/distorm/src/diStorm3/distorm3.java:38-40]()

---

# Page: C# API

# C# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cs/TestdiStorm/TestdiStorm.csproj](examples/cs/TestdiStorm/TestdiStorm.csproj)
- [examples/cs/distorm-net/diStorm3.cs](examples/cs/distorm-net/diStorm3.cs)
- [examples/cs/distorm-net/distorm-net.csproj](examples/cs/distorm-net/distorm-net.csproj)

</details>



This document describes the C# wrapper for the diStorm3 disassembler library, which allows .NET developers to disassemble x86/AMD64 machine code. For information about the core library implementation, see [C/C++ API](#3.1). For other language bindings, see [Python API](#3.2) and [Java API](#3.3).

## Overview

The diStorm3 C# API provides a managed wrapper around the native diStorm3 disassembly library. It enables .NET applications to convert machine code bytes into human-readable assembly instructions or detailed instruction information. The API supports all three decoding modes (16-bit, 32-bit, and 64-bit) and provides both high-level formatted output and detailed instruction decomposition.

```mermaid
graph TD
    subgraph ".NET Application"
        app["User Application"]
    end
    
    subgraph "diStorm C# API"
        csharpAPI["diStorm3 Class"]
        codeInfo["CodeInfo Class"]
        decodedResult["DecodedResult Class"]
        decomposedResult["DecomposedResult Class"]
    end
    
    subgraph "Native Library"
        distorm3dll["distorm3.dll"]
        decompose["distorm_decompose64"]
        decode["distorm_decode64"]
        format["distorm_format64"]
    end
    
    app --> csharpAPI
    csharpAPI --> codeInfo
    csharpAPI --> decodedResult
    csharpAPI --> decomposedResult
    
    csharpAPI -- "P/Invoke" --> distorm3dll
    distorm3dll --> decompose
    distorm3dll --> decode
    distorm3dll --> format
```

Sources: [examples/cs/distorm-net/diStorm3.cs:165-172](), [examples/cs/distorm-net/distorm-net.csproj:46-69]()

## Key Components

The C# API consists of several key components:

1. **Native Function Wrappers** - P/Invoke declarations for accessing the native diStorm3 library functions
2. **Data Structures** - C# representations of diStorm3's internal data structures
3. **High-Level API Methods** - Methods that simplify the use of diStorm3 from .NET code
4. **Helper Classes** - Classes that provide a more .NET-friendly interface

### Class Relationships

```mermaid
classDiagram
    class diStorm3 {
        +static void Decompose(CodeInfo, DecomposedResult)
        +static void Decode(CodeInfo, DecodedResult)
        +static DecodedInst Format(CodeInfo, DecomposedInst)
    }
    
    class CodeInfo {
        +byte[] _code
        +long _codeOffset
        +DecodeType _decodeType
        +int _features
    }
    
    class DecodedResult {
        +int MaxInstructions
        +DecodedInst[] Instructions
    }
    
    class DecomposedResult {
        +int MaxInstructions
        +DecomposedInst[] Instructions
    }
    
    class DecodedInst {
        +IntPtr Offset
        +uint Size
        +string Mnemonic
        +string Operands
        +string Hex
    }
    
    class DecomposedInst {
        +IntPtr Address
        +ushort Flags
        +int Size
        +Opcode Opcode
        +Operand[] Operands
        +ImmVariant Imm
        +DispVariant Disp
    }
    
    class Operand {
        +OperandType Type
        +int Index
        +int Size
    }
    
    diStorm3 ..> CodeInfo : uses
    diStorm3 ..> DecodedResult : fills
    diStorm3 ..> DecomposedResult : fills
    diStorm3 ..> DecodedInst : creates
    diStorm3 ..> DecomposedInst : uses
    DecodedResult *-- DecodedInst : contains
    DecomposedResult *-- DecomposedInst : contains
    DecomposedInst *-- Operand : contains
```

Sources: [examples/cs/distorm-net/diStorm3.cs:14-412](), [examples/cs/distorm-net/distorm-net.csproj:46-69]()

## Data Structures

The C# API defines several data structures that correspond to the native diStorm3 structures:

### Internal Structures

| Structure | Description | Source |
|-----------|-------------|--------|
| `_CodeInfo` | Contains information about the code to be disassembled | [diStorm3.cs:17-26]() |
| `_WString` | Represents a wide string with a maximum length | [diStorm3.cs:29-34]() |
| `_DecodedInst` | Represents a disassembled instruction in human-readable format | [diStorm3.cs:37-44]() |
| `_Value` | Union representing various types of immediate values | [diStorm3.cs:65-80]() |
| `_Operand` | Represents an operand of a disassembled instruction | [diStorm3.cs:82-117]() |
| `_DInst` | Represents a disassembled instruction in detailed format | [diStorm3.cs:119-163]() |

### Public API Structures

| Class | Description | Purpose |
|-------|-------------|---------|
| `CodeInfo` | Wrapper for `_CodeInfo` | Provides information about the code to disassemble |
| `DecodedInst` | Wrapper for `_DecodedInst` | Contains human-readable disassembled instruction |
| `DecomposedInst` | Wrapper for `_DInst` | Contains detailed instruction information |
| `Operand` | Wrapper for `_Operand` | Represents an instruction operand |
| `DecodedResult` | Container for `DecodedInst[]` | Holds results of `Decode()` method |
| `DecomposedResult` | Container for `DecomposedInst[]` | Holds results of `Decompose()` method |

Sources: [examples/cs/distorm-net/diStorm3.cs:17-163](), [examples/cs/distorm-net/distorm-net.csproj:66-70]()

## API Methods

The C# API provides three main methods for disassembling code:

### Decompose

```csharp
public static void Decompose(CodeInfo codeInfo, DecomposedResult result)
```

Disassembles machine code into detailed instruction information. This method provides the most comprehensive information about each instruction, including operands, flags, and other metadata.

Implementation: [examples/cs/distorm-net/diStorm3.cs:218-316]()

### Decode

```csharp
public static void Decode(CodeInfo codeInfo, DecodedResult result)
```

Disassembles machine code into human-readable text. This method is simpler to use than `Decompose` but provides less detailed information.

Implementation: [examples/cs/distorm-net/diStorm3.cs:318-353]()

### Format

```csharp
public static DecodedInst Format(CodeInfo codeInfo, DecomposedInst instruction)
```

Formats a decomposed instruction as human-readable text. This method is useful when you need to convert a `DecomposedInst` obtained from `Decompose` into a human-readable format.

Implementation: [examples/cs/distorm-net/diStorm3.cs:356-411]()

Sources: [examples/cs/distorm-net/diStorm3.cs:218-411]()

## Disassembly Process Flow

```mermaid
flowchart TD
    subgraph "Input"
        code["Machine Code"]
        dt["Decode Type: 16/32/64-bit"]
        offset["Starting Offset"]
    end
    
    subgraph "Processing"
        createCI["Create CodeInfo"]
        createResult["Create Result Container"]
        invoke["Invoke diStorm3 Method"]
        process["Process Native Results"]
    end
    
    subgraph "Output"
        decodedInst["DecodedInst[]"]
        decomposedInst["DecomposedInst[]"]
    end
    
    code --> createCI
    dt --> createCI
    offset --> createCI
    
    createCI --> createResult
    createResult --> invoke
    
    invoke -- "Decode()" --> process
    invoke -- "Decompose()" --> process
    
    process -- "Human-readable" --> decodedInst
    process -- "Detailed" --> decomposedInst
```

Sources: [examples/cs/distorm-net/diStorm3.cs:218-353]()

## Memory Management

The C# API uses P/Invoke to call into the native diStorm3 library. This requires careful memory management to avoid leaks and corruption. The API handles these concerns internally:

1. **Pinning** - Managed byte arrays are pinned during disassembly to prevent the garbage collector from moving them
2. **Allocation** - Memory for native structures is allocated using `Marshal.AllocHGlobal`
3. **Cleanup** - All allocated resources are properly released using `finally` blocks

Key methods handling memory management:

- `Malloc(int sz)` - Allocates unmanaged memory [diStorm3.cs:174-177]()
- `Free(void* mem)` - Frees unmanaged memory [diStorm3.cs:179-182]()
- `AcquireCodeInfoStruct(CodeInfo nci, out GCHandle gch)` - Prepares the CodeInfo structure [diStorm3.cs:184-200]()

Sources: [examples/cs/distorm-net/diStorm3.cs:174-200]()

## Usage Example

To use the C# API, you typically follow these steps:

1. Create a `CodeInfo` object with your machine code and decoding mode
2. Create a result container (`DecodedResult` or `DecomposedResult`)
3. Call `Decode` or `Decompose` method
4. Process the resulting instructions

Example workflow:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as diStorm3 API
    participant Native as Native Library
    
    App->>API: Create CodeInfo with machine code
    App->>API: Create DecodedResult
    App->>API: Call Decode(codeInfo, result)
    API->>Native: Pin memory and prepare structures
    API->>Native: Call distorm_decode64()
    Native-->>API: Return decoded instructions
    API->>API: Convert to managed structures
    API-->>App: Fill DecodedResult.Instructions
    App->>App: Process decoded instructions
```

Sources: [examples/cs/distorm-net/diStorm3.cs:318-353]()

## Building and Dependencies

The C# API requires:

1. The native diStorm3 library (`distorm3.dll`)
2. .NET Framework 4.0 or later
3. `AllowUnsafeBlocks` compiler option enabled

The library is built as a managed DLL that references the native diStorm3 library. The native library must be available at runtime for the C# API to work properly.

Sources: [examples/cs/distorm-net/distorm-net.csproj:1-80](), [examples/cs/TestdiStorm/TestdiStorm.csproj:59-61]()

## Enumerations

The C# API defines several enumerations to represent constants used by diStorm3:

- `DecodeType` - Specifies the decoding mode (16-bit, 32-bit, or 64-bit) [diStorm3.cs:7-12]()
- `OperandType` - Specifies the type of an operand (register, immediate, memory, etc.)
- `Opcode` - Enumerates the possible instruction opcodes

Sources: [examples/cs/distorm-net/diStorm3.cs:7-12](), [examples/cs/distorm-net/distorm-net.csproj:48-52]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mnemonics.h](include/mnemonics.h)
- [src/instructions.c](src/instructions.c)
- [src/insts.c](src/insts.c)
- [src/operands.c](src/operands.c)
- [src/operands.h](src/operands.h)
- [src/prefix.c](src/prefix.c)

</details>



This page provides an in-depth exploration of the internal architecture and implementation details of the diStorm3 disassembler. It explains how diStorm3 processes machine code bytes and converts them into structured instruction data. For information about the public API and usage patterns, see [API Documentation](#3).

## Instruction Representation Model

diStorm3 uses a sophisticated representation model to handle the complexity of the x86/AMD64 instruction set. It processes raw machine code bytes into structured data that accurately represents instructions with their operands, addressing modes, and other attributes.

### Internal Instruction Format

Instructions are represented internally using the `_DInst` structure, which contains all necessary information about a disassembled instruction:

```
_DInst {
    imm: _Value            // Immediate value if used
    disp: uint64_t         // Displacement value if used
    addr: offset           // Instruction address/offset
    flags: uint16_t        // Instruction flags (LOCK, REP, etc.)
    opcode: uint16_t       // The instruction opcode
    ops[4]: _Operand       // Up to 4 operands per instruction
    opsNo: uint8_t         // Number of operands used
    size: uint8_t          // Instruction size in bytes
    meta: uint16_t         // Additional metadata
}
```

The `_Operand` structure describes each operand with its type, register index, and size, allowing for comprehensive representation of complex addressing modes.

Sources: [src/operands.c:44-57](), [src/operands.h:20-24]()

### Instruction Tables Organization

diStorm3 organizes the x86/AMD64 instruction set in a table-driven approach using a trie data structure for efficient lookup:

```mermaid
graph TD
    subgraph "Instruction Tables Structure"
        rootTable[FirstByteTable]
        secondByte[SecondByteTable]
        thirdByte[ThirdByteTable]
        prefixed[PrefixedTable]
        groupTable[GroupTable]
        divided[DividedTable]
        instInfo[InstInfo]
        
        rootTable -->|"Opcode Byte (0-255)"| secondByte
        rootTable -->|"Special (0F)"| thirdByte
        rootTable -->|"Group Instructions"| groupTable
        rootTable -->|"Divided Instructions"| divided
        
        secondByte -->|"Second Byte"| instInfo
        thirdByte -->|"Third Byte"| prefixed
        prefixed -->|"Prefix (None/66/F3/F2)"| instInfo
        groupTable -->|"ModR/M Reg Field (0-7)"| instInfo
        divided -->|"ModR/M < 0xC0"| instInfo
        divided -->|"ModR/M >= 0xC0"| instInfo
    end
```

The instruction tables are defined in [src/insts.c]() and organized hierarchically to allow for efficient lookup of instructions based on their opcode bytes and other characteristics.

Sources: [src/insts.c:132-136](), [src/instructions.c:17-23]()

## Disassembly Process Flow

The disassembly process in diStorm3 follows a pipeline architecture, where each stage handles a specific aspect of the instruction decoding.

```mermaid
flowchart TD
    subgraph "diStorm3 Disassembly Pipeline"
        code["Machine Code Bytes"]
        
        prefixes["prefixes_decode()\nProcess instruction prefixes"]
        lookup["inst_lookup()\nIdentify instruction"]
        extract["operands_extract()\nExtract operands"]
        format["distorm_format()\nFormat instruction"]
        
        code --> prefixes
        prefixes --> lookup
        lookup --> extract
        extract --> format
        
        result["Structured Instruction Data\n(_DInst or _DecodedInst)"]
        format --> result
    end
```

This pipeline approach allows diStorm3 to handle the complexity of the x86/AMD64 instruction set efficiently, with each stage focused on a specific aspect of the decoding process.

Sources: [src/prefix.c:126-146](), [src/instructions.c:322-532](), [src/operands.c:365-456]()

## Prefix Handling

Prefixes are special bytes that modify the behavior of the x86/AMD64 instructions. diStorm3 has a dedicated subsystem for handling instruction prefixes.

### Types of Prefixes

diStorm3 categorizes prefixes into several types:

| Prefix Type | Examples | Effect | Flags |
|-------------|----------|--------|-------|
| Segment Override | CS (0x2E), DS (0x3E), ES (0x26), SS (0x36), FS (0x64), GS (0x65) | Specifies segment register | INST_PRE_SEGOVRD_MASK |
| Lock and Repeat | LOCK (0xF0), REP (0xF3), REPNZ (0xF2) | Controls atomic operations or string repetition | INST_PRE_LOKREP_MASK |
| Operand Size | 0x66 | Toggles between 16/32 bit operand size | INST_PRE_OP_SIZE |
| Address Size | 0x67 | Toggles between 16/32/64 bit address size | INST_PRE_ADDR_SIZE |
| REX | 0x40-0x4F | Extends registers in 64-bit mode | INST_PRE_REX |
| VEX | 0xC4, 0xC5 | Vector extensions | INST_PRE_VEX |

The prefix decoder scans up to 15 bytes looking for these prefixes and records which ones were found into the `_PrefixState` structure.

```mermaid
graph TD
    subgraph "Prefix Decoding Process"
        start["Begin prefix decoding"]
        scan["Scan byte from instruction stream"]
        checkType["Check prefix type"]
        
        segOvr["Process segment override"]
        lockRep["Process LOCK/REP prefix"]
        opSize["Process operand size prefix"]
        addrSize["Process address size prefix"]
        rex["Process REX prefix"]
        vex["Process VEX prefix"]
        
        record["Record in _PrefixState"]
        nextByte["Move to next byte"]
        end["End prefix decoding"]
        
        start --> scan
        scan --> checkType
        
        checkType --> segOvr
        checkType --> lockRep
        checkType --> opSize
        checkType --> addrSize
        checkType --> rex
        checkType --> vex
        checkType --> end
        
        segOvr --> record
        lockRep --> record
        opSize --> record
        addrSize --> record
        rex --> record
        vex --> record
        
        record --> nextByte
        nextByte --> scan
    end
```

The prefix decoder not only identifies which prefixes are present but also tracks which ones are actually used by the instruction, allowing for detection of redundant or illegal prefix combinations.

Sources: [src/prefix.c:126-337](), [src/prefix.c:25-61]()

## Operand Extraction System

The operand extraction system is responsible for decoding the ModR/M and SIB bytes that follow the instruction opcode to determine the operands.

### ModR/M Byte Decoding

The ModR/M byte is a fundamental part of x86/AMD64 instruction encoding that specifies addressing modes:

```mermaid
graph TD
    subgraph "ModR/M Byte Structure"
        modrmByte["ModR/M Byte"]
        mod["MOD (2 bits)"]
        reg["REG (3 bits)"]
        rm["R/M (3 bits)"]
        
        modrmByte --> mod
        modrmByte --> reg
        modrmByte --> rm
        
        modValue0["00: Memory mode without displacement"]
        modValue1["01: Memory mode with 8-bit displacement"]
        modValue2["10: Memory mode with 32-bit displacement"]
        modValue3["11: Register mode"]
        
        mod --> modValue0
        mod --> modValue1
        mod --> modValue2
        mod --> modValue3
    end
```

The operand extraction system uses the ModR/M byte to determine the operand type (register or memory) and, in the case of memory operands, to determine additional displacement and addressing mode information.

Sources: [src/operands.c:232-348]()

### SIB Byte Decoding

The SIB (Scale-Index-Base) byte is used when the ModR/M byte indicates a complex addressing mode:

```mermaid
graph TD
    subgraph "SIB Byte Structure"
        sibByte["SIB Byte"]
        scale["Scale (2 bits)"]
        index["Index (3 bits)"]
        base["Base (3 bits)"]
        
        sibByte --> scale
        sibByte --> index
        sibByte --> base
        
        scaleValue0["00: Scale = 1"]
        scaleValue1["01: Scale = 2"]
        scaleValue2["10: Scale = 4"]
        scaleValue3["11: Scale = 8"]
        
        scale --> scaleValue0
        scale --> scaleValue1
        scale --> scaleValue2
        scale --> scaleValue3
    end
```

The SIB byte allows for complex memory addressing expressions like `[base + index*scale + displacement]`.

Sources: [src/operands.c:147-218]()

## Instruction Lookup and Decoding

diStorm3 uses a multi-level trie data structure to efficiently look up instructions based on their opcode bytes.

### Trie-Based Instruction Lookup

The instruction lookup process traverses a trie data structure where each level corresponds to a byte of the instruction encoding:

```mermaid
flowchart TD
    subgraph "Instruction Lookup Process"
        start["Begin instruction lookup"]
        readByte1["Read first opcode byte"]
        checkWait["Check for WAIT prefix (0x9B)"]
        
        lookupFirstByte["Look up in root table"]
        checkNodeType["Check node type"]
        
        info["Instruction info\n(1-byte instruction)"]
        group["Group table\n(+ModR/M reg field)"]
        divided["Divided table\n(ModR/M < 0xC0 or >= 0xC0)"]
        full["Full table\n(+second byte)"]
        
        readByte2["Read second opcode byte"]
        lookupSecondByte["Look up in second-level table"]
        
        prefixed["Prefixed table\n(+prefix type)"]
        
        handlePrefix["Handle instruction prefixes"]
        
        result["Return instruction info"]
        
        start --> readByte1
        readByte1 --> checkWait
        checkWait --> lookupFirstByte
        
        lookupFirstByte --> checkNodeType
        
        checkNodeType --> info
        checkNodeType --> group
        checkNodeType --> divided
        checkNodeType --> full
        
        group --> result
        divided --> result
        
        full --> readByte2
        readByte2 --> lookupSecondByte
        
        lookupSecondByte --> prefixed
        prefixed --> handlePrefix
        handlePrefix --> result
        
        info --> result
    end
```

This trie structure allows diStorm3 to efficiently handle the complex encoding schemes of the x86/AMD64 instruction set, including escape sequences, prefix bytes, and ModR/M-dependent encodings.

Sources: [src/instructions.c:322-532](), [src/insts.c:132-136]()

### VEX Instruction Handling

VEX instructions (used in AVX and newer instruction sets) are handled by a specialized lookup process:

```mermaid
flowchart TD
    subgraph "VEX Instruction Lookup"
        start["Begin VEX instruction lookup"]
        checkVEX["Check VEX prefix type\n(2-byte or 3-byte)"]
        
        vex2["Process 2-byte VEX (0xC5)"]
        vex3["Process 3-byte VEX (0xC4)"]
        
        extractFields["Extract VEX fields\n(pp, L, W, vvvv, etc.)"]
        
        determineStart["Determine instruction table\n(0F, 0F38, or 0F3A)"]
        
        readOpcode["Read opcode byte"]
        lookup["Lookup in appropriate table"]
        
        checkMod["Check if instruction\ndepends on MOD field"]
        
        result["Return VEX instruction info"]
        
        start --> checkVEX
        checkVEX --> vex2
        checkVEX --> vex3
        
        vex2 --> extractFields
        vex3 --> extractFields
        
        extractFields --> determineStart
        determineStart --> readOpcode
        readOpcode --> lookup
        
        lookup --> checkMod
        checkMod --> result
    end
```

The VEX prefix extends the instruction set to support vector operations and provides fields to encode register operands and operation variants.

Sources: [src/instructions.c:224-320](), [src/prefix.c:247-312]()

## Core Data Structures and Components

diStorm3 uses several key data structures to represent and process instructions.

### Instruction Information Structures

The instruction information is stored in structured arrays:

| Structure | Purpose | Key Components |
|-----------|---------|---------------|
| `_InstInfo` | Basic instruction information | Shared index, opcode ID |
| `_InstInfoEx` | Extended instruction information | Additional flags for complex instructions |
| `_InstNode` | Node in the instruction trie | Type and index to next level or instruction info |
| `_iflags` | Instruction flags | Encoded bit fields indicating instruction properties |

These structures form the foundation of the instruction database that diStorm3 uses to decode machine code.

Sources: [src/insts.c:21-130](), [src/instructions.c:22-26]()

### Register Classification and Mapping

diStorm3 maintains a mapping between register indices and register classes to track register usage:

```mermaid
graph TD
    subgraph "Register Classification System"
        reg["Register Index\n(R_RAX, R_EBX, etc.)"]
        regClass["Register Class\n(RM_AX, RM_CX, etc.)"]
        usedMask["Used Registers Mask"]
        
        reg -->|"_REGISTERTORCLASS[]"| regClass
        regClass -->|"Accumulate"| usedMask
    end
```

This system allows diStorm3 to track which registers are used by an instruction, which is important for dependency analysis and other applications.

Sources: [src/operands.c:20-34](), [src/operands.c:51-57]()

## Safe Stream Reading

diStorm3 implements safe reading from the instruction byte stream to prevent buffer overruns:

```mermaid
flowchart TD
    subgraph "Safe Stream Reading System"
        start["Begin read operation"]
        checkLength["Check if enough bytes remain"]
        
        notEnough["Return FALSE\n(not enough bytes)"]
        readValue["Read value from stream"]
        updatePointers["Update code pointer and length"]
        
        result["Return TRUE\n(successful read)"]
        
        start --> checkLength
        checkLength -->|"codeLen < required"| notEnough
        checkLength -->|"codeLen >= required"| readValue
        readValue --> updatePointers
        updatePointers --> result
    end
```

This approach ensures that the library never attempts to read beyond the bounds of the provided input buffer, enhancing security and stability.

Sources: [src/operands.c:60-97]()

## Instruction Representation Flow

The overall flow of converting raw bytes to a structured instruction representation involves multiple stages:

```mermaid
flowchart LR
    subgraph "Instruction Representation Flow"
        bytes["Raw Machine Code Bytes"]
        codeInfo["_CodeInfo\nInput parameters"]
        
        prefixState["_PrefixState\nTracked prefixes"]
        instInfo["_InstInfo\nInstruction metadata"]
        
        dInst["_DInst\nDecomposed instruction"]
        decodedInst["_DecodedInst\nFormatted instruction"]
        
        bytes --> codeInfo
        codeInfo --> prefixState
        prefixState --> instInfo
        instInfo --> dInst
        dInst --> decodedInst
    end
```

This multi-stage approach separates the concerns of instruction decoding from formatting and presentation, allowing for flexibility in how the decoded instructions are used and displayed.

Sources: [src/prefix.c:126-337](), [src/instructions.c:322-532](), [src/operands.c:365-456]()

## Memory Handling and Indirection

One of the more complex aspects of x86/AMD64 instruction decoding is handling memory operands and indirection:

```mermaid
flowchart TD
    subgraph "Memory Operand Handling"
        modrm["ModR/M Byte"]
        
        direct["Direct Operand\n(Register or Immediate)"]
        indirect["Indirect Operand\n(Memory Reference)"]
        
        mod11["MOD=11\nRegister Mode"]
        modLess["MOD<11\nMemory Mode"]
        
        sibCheck["Check if R/M=4\n(SIB Required)"]
        
        dispOnly["Displacement Only\n(R/M=5, MOD=00)"]
        basePlusDisp["Base + Displacement"]
        sibParse["Parse SIB Byte"]
        
        complexAddr["Complex Addressing\n[Base + Index*Scale + Disp]"]
        
        modrm --> mod11
        modrm --> modLess
        
        mod11 --> direct
        modLess --> indirect
        
        indirect --> sibCheck
        indirect --> dispOnly
        indirect --> basePlusDisp
        
        sibCheck -->|"R/M=4"| sibParse
        sibParse --> complexAddr
    end
```

diStorm3 carefully handles all the various addressing modes supported by the x86/AMD64 architecture, including the complex cases involving SIB bytes and various displacement sizes.

Sources: [src/operands.c:130-218](), [src/operands.c:232-348]()

This technical documentation covers the core internal components and mechanisms of diStorm3, explaining how it parses and represents x86/AMD64 instructions. Understanding these details is essential for anyone working on the disassembler's codebase or building tools that integrate deeply with diStorm3.

---

# Page: Instruction Tables and Mnemonics

# Instruction Tables and Mnemonics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/mnemonics.h](include/mnemonics.h)
- [src/insts.c](src/insts.c)
- [src/mnemonics.c](src/mnemonics.c)

</details>



## Purpose and Scope

This document describes the instruction tables and mnemonic representation systems in diStorm3, which form the core of the disassembler's ability to translate machine code into human-readable assembly instructions. These components provide efficient mapping between binary instruction encodings and their textual representations, enabling accurate and fast disassembly.

The instruction tables contain the metadata required to decode instruction bytes, while mnemonics provide the standardized textual representations of assembly instructions. This page focuses on the structure and organization of these tables, how they're accessed, and their role in the disassembly process. For information about how operands are handled and extracted, see [Operand Handling](#4.2).

## Mnemonic Representation System

diStorm3 employs a compact, efficient system for storing instruction and register mnemonics.

### Mnemonic Structures

```mermaid
classDiagram
    class _WMnemonic {
        unsigned char length
        unsigned char p[1]
    }
    
    class _WRegister {
        unsigned int length
        unsigned char p[6]
    }
    
    class _InstructionType {
        <<enum>>
        I_UNDEFINED = 0
        I_AAA = 66
        I_AAD = 388
        ...
        I__3DNOW = 10067
    }
    
    class _RegisterType {
        <<enum>>
        R_RAX, R_RCX, R_RDX...
        R_EAX, R_ECX, R_EDX...
        ...
        R_DR6, R_DR7
    }
    
    _InstructionType -- _WMnemonic : references
    _RegisterType -- _WRegister : references
```

Mnemonics are represented using the following structures:

1. `_WMnemonic`: A compact structure for instruction mnemonics
   - `length`: The length of the mnemonic string
   - `p`: A null-terminated string (e.g., "MOV", "ADD", "JMP")

2. `_WRegister`: A structure for register names
   - `length`: The length of the register name
   - `p`: A null-terminated string (up to 6 characters)

The mnemonics and register names are stored in global arrays:
- `_MNEMONICS[]`: Contains all instruction mnemonic strings
- `_REGISTERS[]`: Contains all register name strings

These are accessed using macros:
```c
#define GET_MNEMONIC_NAME(m) ((_WMnemonic*)&_MNEMONICS[(m)])->p
#define GET_REGISTER_NAME(r) (unsigned char*)_REGISTERS[(r)].p
```

Sources: [include/mnemonics.h:21-42]()

### Instruction and Register Types

diStorm3 uses enumerations to map between numeric codes and mnemonics:

1. `_InstructionType`: An enumeration of all instruction types (over 1,200 entries)
   - Maps instruction IDs to offsets in the `_MNEMONICS` array
   - Example: `I_MOV = 218` defines the ID for the "MOV" instruction

2. `_RegisterType`: An enumeration of all register types
   - Maps register IDs to indices in the `_REGISTERS` array
   - Organized by register groups (general-purpose, segment, FPU, MMX, XMM, control, debug)

Sources: [include/mnemonics.h:43-299]()

## Instruction Tables Organization

diStorm3 uses a sophisticated table-based system to efficiently decode x86/AMD64 instructions.

### Instruction Tables Overview

```mermaid
flowchart TB
    subgraph "Instruction Decoding Tables"
        InstructionsTree["InstructionsTree[5688]"] -- "Forms decoding tree" --> InstInfos["InstInfos[1248]"]
        InstInfosEx["InstInfosEx[381]"] -- "Extended info" --> InstInfos
        InstInfos -- "Maps to" --> Mnemonics["_MNEMONICS[]"]
        FlagsTable["FlagsTable[101]"] -- "Defines attributes" --> InstInfos
    end
    
    subgraph "Instruction Byte Stream"
        Bytes["Machine Code Bytes"]
    end
    
    subgraph "Special Tables"
        OpcodeTablesIdx["Table_0F, Table_0F_0F,\nTable_0F_38, Table_0F_3A"]
    end
    
    Bytes --> InstructionsTree
    OpcodeTablesIdx --> InstructionsTree
```

The main instruction tables are:

1. `InstructionsTree[5688]`: A large array of `_InstNode` elements forming a lookup tree for instruction decoding
   - Each node represents a position in the instruction decoding tree
   - Used to efficiently navigate from instruction bytes to instruction info

2. `InstInfos[1248]`: Array of `_InstInfo` structures, each containing:
   - An index into a table of instruction characteristics
   - An offset to the corresponding mnemonic

3. `InstInfosEx[381]`: Extended information for instructions with complex characteristics
   - Contains additional data for special instructions

4. `FlagsTable[101]`: Array of instruction flags that define instruction attributes
   - These flags determine operand types, addressing modes, and other characteristics

5. Special prefix tables:
   - `Table_0F`: Index for 0F prefix instructions
   - `Table_0F_0F`: Index for 0F 0F prefix instructions
   - `Table_0F_38`: Index for 0F 38 prefix instructions
   - `Table_0F_3A`: Index for 0F 3A prefix instructions

Sources: [src/insts.c:132-1770]()

### Instruction Information Structures

The core data structures for instruction representation are:

```mermaid
classDiagram
    class _InstInfo {
        uint16_t sharedIndex
        uint16_t opcodeId
    }
    
    class _InstInfoEx {
        _InstInfo ii
        uint8_t modrm
        uint8_t flagsIndex
        uint8_t[3] reserved
        uint16_t usedPrefixes
    }
    
    _InstInfoEx -- _InstInfo : contains
```

1. `_InstInfo`: A compact structure (4 bytes) containing:
   - `sharedIndex`: Index to shared information (flags, operands)
   - `opcodeId`: Index to mnemonic information

2. `_InstInfoEx`: Extended information structure for complex instructions:
   - Contains an `_InstInfo` structure
   - Additional fields for ModR/M byte information
   - Prefix usage information
   - Used by instructions with complex encoding rules

Sources: [src/insts.c:21-26](), [src/insts.c:1388-1770]()

## Instruction Lookup Process

The instruction lookup process in diStorm3 follows a tree-based approach for efficient decoding.

```mermaid
flowchart TD
    subgraph "Instruction Byte Stream"
        FirstByte["First Instruction Byte"] --> Opcode0
        SecondByte["Second Instruction Byte"] --> Opcode1
    end
    
    subgraph "Lookup Tables"
        Opcode0["Primary Opcode"] --> InstructionsTree
        Opcode1["Secondary Opcode"] --> InstructionsTree
        InstructionsTree["InstructionsTree"] --> InstInfos["InstInfos"]
        InstInfos --> InstInfosEx["InstInfosEx (if needed)"]
    end
    
    subgraph "Mnemonic Extraction"
        InstInfos --> MnemonicIndex["Mnemonic Index (opcodeId)"]
        MnemonicIndex --> _MNEMONICS["_MNEMONICS Array"]
        _MNEMONICS --> MnemonicText["Human-Readable Mnemonic"]
    end
    
    subgraph "Instruction Properties"
        InstInfos --> FlagsIndex["Flags Index (sharedIndex)"]
        FlagsIndex --> FlagsTable["FlagsTable"]
        FlagsTable --> InstProperties["Instruction Properties"]
    end
```

The lookup process works as follows:

1. The instruction's first byte (opcode) is used to index into the `InstructionsTree`
2. For multi-byte opcodes (e.g., 0F prefix), additional lookups are performed
3. The lookup results in an index into the `InstInfos` array
4. The `_InstInfo` structure provides:
   - An index into `FlagsTable` for instruction properties
   - An index into `_MNEMONICS` for the textual representation
5. For complex instructions, additional information is retrieved from `InstInfosEx`

Sources: [src/insts.c:1772-5684]()

## Mnemonic and Instruction Mapping

The relationship between instruction encoding and mnemonics is central to the disassembler's functionality.

### Instruction to Mnemonic Flow

```mermaid
flowchart LR
    subgraph "Machine Code"
        Bytes["Instruction Bytes\n(e.g., 8B 45 08)"]
    end
    
    subgraph "Decoder Components"
        Decoder["Decoder Process"] --> InstTables["Instruction Tables"]
        InstTables --> InstInfo["_InstInfo Structure"]
    end
    
    subgraph "Mnemonic Resolution"
        InstInfo --> OpcodeId["opcodeId\n(e.g., 218 for MOV)"]
        OpcodeId --> _MNEMONICS["_MNEMONICS Array"]
        _MNEMONICS --> MnemonicText["Mnemonic Text\n(e.g., \"MOV\")"]
    end
    
    Bytes --> Decoder
    MnemonicText --> DisassembledInst["Disassembled Instruction\n(e.g., \"MOV EAX, [EBP+8]\")"]
```

For example, when disassembling the instruction bytes `8B 45 08`:

1. The decoder identifies `8B` as the primary opcode
2. Using the `InstructionsTree`, it finds the corresponding `_InstInfo` structure
3. The `opcodeId` field (e.g., 218) is used to index into `_MNEMONICS`
4. The mnemonic "MOV" is retrieved
5. Combined with operand information, the full instruction "MOV EAX, [EBP+8]" is formed

Sources: [src/insts.c:137-1386](), [include/mnemonics.h:43-283]()

## Table Generation

The instruction tables in diStorm3 are not handcrafted but automatically generated. This approach ensures accuracy and maintainability, given the vast number of x86/AMD64 instructions.

At the beginning of `insts.c`, a comment indicates:
```
/* GENERATED BY disOps at Fri Dec 17 10:22:38 2021 */
```

This reveals that the tables are generated by a tool named `disOps`, which processes instruction definitions and creates the optimized lookup tables. This generation process ensures that:

1. All instructions in the x86/AMD64 instruction set are properly represented
2. The tables are compact and efficient for runtime lookups
3. Consistency is maintained across the entire instruction set

For more information about the instruction table generation process, see [Instruction Table Generation](#6.1).

Sources: [src/insts.c:17-19]()

## Performance Considerations

The design of the instruction tables and mnemonic representation in diStorm3 is heavily optimized for performance:

1. **Compact Representation**: Instructions and mnemonics are stored in compact structures to minimize memory usage
2. **Tree-Based Lookup**: The `InstructionsTree` provides O(1) or O(log n) lookup time for instruction decoding
3. **Separated Concerns**: Mnemonics are stored separately from instruction metadata, allowing for efficient memory usage
4. **Generated Tables**: Auto-generated tables ensure optimal structure for lookup performance
5. **Minimal String Operations**: Mnemonics are directly referenced rather than constructed, minimizing string manipulation during disassembly

These optimizations allow diStorm3 to achieve high-speed disassembly while maintaining accuracy and comprehensive instruction support.

Sources: [src/insts.c:28-130](), [include/mnemonics.h:21-42]()

---

# Page: Operand Handling

# Operand Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/operands.c](src/operands.c)
- [src/operands.h](src/operands.h)

</details>



## Purpose and Scope

This document describes how diStorm3 extracts and processes operands from x86/AMD64 machine code instructions. Operand handling is a critical part of the disassembly process, determining how values are used by instructions. This includes identifying register operands, memory references, immediate values, and properly sizing each operand.

For information about instruction identification, see [Instruction Tables and Mnemonics](#4.1). For details on how instruction prefixes affect operand decoding, see [Prefix Decoding](#4.3).

## Operand Extraction Process

The operand extraction process determines what operands an instruction uses based on the instruction's encoding. This includes decoding ModR/M bytes, SIB bytes, displacements, immediate values, and implicit operands.

```mermaid
flowchart TD
    subgraph "Operand Extraction Process"
        direction LR
        inputData["Instruction Bytes + Metadata"]
        extractModrm["Decode ModR/M Byte"]
        extractSIB["Decode SIB Byte (if present)"]
        processDisp["Process Displacement"]
        processImmediate["Process Immediate Value"]
        determineType["Determine Operand Type"]
        determineSize["Determine Operand Size"]
        applyPrefixes["Apply Prefix Effects"]
        output["Populated _Operand Structures"]
        
        inputData --> determineType
        determineType --> extractModrm
        extractModrm --> extractSIB
        extractSIB --> processDisp
        determineType --> processImmediate
        processDisp --> determineSize
        processImmediate --> determineSize
        determineSize --> applyPrefixes
        applyPrefixes --> output
    end
```

Sources: [src/operands.c:364-1366]()

The main entry point is the `operands_extract()` function, which takes the following inputs:
- `_CodeInfo` structure with the code stream
- `_DInst` structure to store the decoded instruction
- `_InstInfo` structure with instruction metadata
- Flags describing the instruction's properties
- The operand type
- ModR/M byte (if present)
- Prefix state
- Effective operand and address sizes
- Pointer to the operand structure to populate

## ModR/M Byte Processing

The ModR/M byte is crucial in x86/AMD64 instruction encoding, specifying the addressing mode (Mod), register operand (Reg), and register/memory operand (R/M).

```mermaid
flowchart LR
    subgraph "ModR/M Byte Structure"
        direction LR
        modrm["ModR/M Byte"] --> mod["Mod (2 bits)"]
        modrm --> reg["Reg/Opcode (3 bits)"]
        modrm --> rm["R/M (3 bits)"]
    end

    subgraph "Mod Field Interpretation"
        direction TB
        mod0["Mod=00: No displacement*"]
        mod1["Mod=01: 8-bit displacement"]
        mod2["Mod=10: 32-bit displacement"]
        mod3["Mod=11: Register operand"]
    end
    
    subgraph "Special Cases"
        rm4Mod["When R/M=4: SIB follows"]
        rm5Mod0["When R/M=5 & Mod=0: 32-bit displacement only or RIP-relative"]
    end
```

Sources: [src/operands.c:232-348](), [src/operands.c:380-383]()

The ModR/M byte is decoded by `operands_extract_modrm()`, which handles the following:

1. Determining if the operand is a register or memory reference
2. Finding the correct register if it's a register operand
3. Computing the memory address components if it's a memory reference
4. Reading displacement values from the instruction stream
5. Handling 16-bit, 32-bit, and 64-bit addressing modes differently

## SIB Byte Processing

The SIB (Scale-Index-Base) byte provides additional flexibility for memory addressing by allowing a scaled index register to be added to a base register.

```mermaid
flowchart TD
    subgraph "SIB Byte Structure"
        direction LR
        sib["SIB Byte"] --> scale["Scale (2 bits)"]
        sib --> index["Index (3 bits)"]
        sib --> base["Base (3 bits)"]
    end
    
    subgraph "SIB Special Cases"
        index4["Index=4: No index used"]
        base5mod0["Base=5 & Mod=0: No base, 32-bit displacement"]
        base5mod["Base=5 & Mod!=0: Use EBP/RBP as base"]
    end

    subgraph "Memory Access Formula"
        formula["Address = Base + (Index * 2^Scale) + Displacement"]
    end
```

Sources: [src/operands.c:147-218]()

The SIB byte is processed by `operands_extract_sib()`, which:

1. Extracts scale, index, and base components
2. Handles special cases like no-index (index=4) and no-base (base=5 with mod=0)
3. Applies REX prefix extension to index and base registers in 64-bit mode
4. Calculates the effective scale factor (1, 2, 4, or 8)
5. Updates the operand structure and instruction with the decoded information

## Operand Types and Representation

diStorm3 supports a wide range of operand types, represented by the `_OpType` enumeration. The operand extraction function handles these different types by delegating to specific handlers.

| Operand Type Category | Examples | Description |
|----------------------|----------|-------------|
| Register Operands | `OT_REG8`, `OT_REG16`, `OT_REG32`, `OT_REG_FULL` | General-purpose registers of different sizes |
| Memory Operands | `OT_MEM`, `OT_MEM32`, `OT_MEM64` | Memory references with specific sizes |
| Immediate Values | `OT_IMM8`, `OT_IMM16`, `OT_IMM_FULL` | Immediate constants embedded in the instruction |
| Register/Memory | `OT_RM8`, `OT_RM16`, `OT_RM32` | Can be either register or memory based on ModR/M |
| Special Registers | `OT_SREG`, `OT_CREG`, `OT_DREG` | Segment, control, and debug registers |
| FPU Registers | `OT_FPU_SI`, `OT_FPU_SSI` | FPU stack registers |
| SIMD Registers | `OT_MM`, `OT_XMM`, `OT_YMM` | MMX, SSE, and AVX registers |
| Implicit Operands | `OT_ACC8`, `OT_REGDX`, `OT_REGCL` | Implicitly used registers like AL, DX, CL |

Sources: [src/operands.c:751-1362]()

## Memory Operands Handling

Memory operands require special handling to correctly identify all components: base register, index register, scale factor, displacement, and segment.

```mermaid
classDiagram
    class MemoryOperand {
        type: O_MEM/O_SMEM/O_DISP
        size: operand size in bits
        index: index register
        base: base register
        scale: scale factor
        disp: displacement value
        dispSize: displacement size
        segment: segment register
    }
    
    class O_MEM {
        "Memory reference with base+index"
    }
    
    class O_SMEM {
        "Memory reference with single register"
    }
    
    class O_DISP {
        "Memory reference with displacement only"
    }
    
    MemoryOperand <|-- O_MEM
    MemoryOperand <|-- O_SMEM
    MemoryOperand <|-- O_DISP
```

Sources: [src/operands.c:384-458](), [src/operands.c:459-564]()

Memory operands are processed differently based on their category:

1. **Pure Memory Operands**: Types `OT_MEM` to `OT_LMEM128_256` that cannot be general-purpose registers (handled in lines 385-458)
2. **Register/Memory Operands**: Types `OT_RM8` to `OT_LXMM64_128` that can be either register or memory (handled in lines 461-746)
3. **Special Memory References**: Specific memory references like string instruction operands (handled in various specialized cases)

## Register Operands Handling

Register operands are handled based on their type, with REX prefixes potentially extending the register range in 64-bit mode.

```mermaid
flowchart TD
    subgraph "Register Operand Handling"
        determineRegType["Determine Register Type"]
        checkREX["Check REX Prefix"]
        calculateRegIndex["Calculate Register Index"]
        determineSize["Determine Register Size"]
        
        determineRegType --> checkREX
        checkREX --> calculateRegIndex
        calculateRegIndex --> determineSize
    end
    
    subgraph "Register Extensions"
        rex["REX Prefix"]
        rexB["REX.B: Extends R/M field"]
        rexR["REX.R: Extends REG field"]
        rexW["REX.W: Promotes to 64-bit"]
        
        rex --> rexB
        rex --> rexR
        rex --> rexW
    end
```

Sources: [src/operands.c:572-740](), [src/operands.c:836-941]()

Register handling includes:

1. Determining the register base (AX, EAX, RAX, etc.) based on operand size
2. Adjusting for special cases like 8-bit registers with REX prefix
3. Supporting extended registers (R8-R15) in 64-bit mode
4. Handling specialized registers (MMX, XMM, YMM, segment, control, debug)
5. Adding the register to the used registers mask

## Size Determination

Operand size is determined by various factors including instruction type, operand type, prefixes, and processor mode.

| Factor | Effect on Size |
|--------|---------------|
| Operand Size Prefix (66h) | 16-bit ↔ 32-bit toggle |
| REX.W Prefix | Promotes to 64-bit in 64-bit mode |
| Default Operand Size | Based on processor mode (16/32/64) |
| Instruction Properties | Some instructions have fixed size operands |
| VEX.L Field | 128-bit ↔ 256-bit for SIMD |

Sources: [src/operands.c:43-48](), [src/operands.c:399-446](), [src/operands.c:574-613]()

Size determination is critical for correctly displaying disassembled instructions. The size affects:
- How many bytes to read for immediate values
- How to interpret register indices
- Memory access size for memory operands
- How to format the final disassembled instruction

## Immediate Value Handling

Immediate values are constants encoded directly in the instruction stream. diStorm3 handles immediate values of various sizes.

```mermaid
flowchart LR
    subgraph "Immediate Value Types"
        imm8["8-bit Immediate"]
        imm16["16-bit Immediate"]
        imm32["32-bit Immediate"]
        imm64["64-bit Immediate"]
        seimm8["Sign-Extended Immediate"]
    end
    
    subgraph "Reading Process"
        determineSize["Determine Immediate Size"]
        readBytes["Read Bytes from Stream"]
        signExtend["Sign Extend if Needed"]
        storeValue["Store in Instruction Structure"]
        
        determineSize --> readBytes
        readBytes --> signExtend
        signExtend --> storeValue
    end
```

Sources: [src/operands.c:753-831](), [src/operands.c:59-97]()

Immediate value handling includes:

1. Determining the immediate size based on operand type and prefixes
2. Reading the appropriate number of bytes from the instruction stream
3. Sign-extending values when required (for `OT_SEIMM8` and 32-bit immediates in 64-bit mode)
4. Storing the values in the instruction's `imm` field

## The `operands_extract` Function

The `operands_extract` function is the main entry point for operand handling in diStorm3. It's a complex function that handles all aspects of operand decoding.

```mermaid
flowchart TD
    subgraph "operands_extract Function"
        input["Input: Code, Instruction, Operand Type"]
        checkMemory["Check if Memory Operand"]
        checkRM["Check if Reg/Mem Operand"]
        checkOtherTypes["Process Other Operand Types"]
        output["Output: Populated Operand Structure"]
        
        input --> checkMemory
        checkMemory -- "Yes" --> handleMemory["Extract ModR/M & SIB"]
        checkMemory -- "No" --> checkRM
        checkRM -- "Yes" --> handleRM["Extract ModR/M or Register"]
        checkRM -- "No" --> checkOtherTypes
        handleMemory --> output
        handleRM --> output
        checkOtherTypes --> output
    end
```

Sources: [src/operands.c:364-1366]()

The function handles:

1. Over 50 different operand types with specialized processing for each
2. Integration with prefix handling to correctly interpret operands
3. Reading immediate values and displacements from the instruction stream
4. Building register and memory operand structures
5. Handling the complexity of x86/AMD64 operand encoding

## Data Structures

Several key data structures are used in operand handling:

| Structure | Purpose |
|-----------|---------|
| `_Operand` | Represents a decoded operand with type, size, and register index |
| `_DInst` | Holds the complete decoded instruction, including operands |
| `_CodeInfo` | Contains the instruction stream and decoding metadata |
| `_PrefixState` | Tracks the instruction prefixes that affect operand handling |

Sources: [src/operands.c:44-48](), [src/operands.c:51-57]()

The `_Operand` structure represents a single operand with the following fields:
- `type`: The operand type (register, memory, immediate, etc.)
- `index`: Register index or index register for memory operands
- `size`: Size of the operand in bits

A fully decoded instruction can have up to 4 operands, all handled by the operand extraction process.

---

# Page: Prefix Decoding

# Prefix Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tests/main.cpp](examples/tests/main.cpp)
- [python/test_distorm3.py](python/test_distorm3.py)
- [src/instructions.c](src/instructions.c)
- [src/prefix.c](src/prefix.c)
- [src/prefix.h](src/prefix.h)

</details>



## Purpose and Scope

This document describes the prefix decoding subsystem in diStorm3, which is responsible for identifying, parsing, and tracking instruction prefixes in x86/AMD64 machine code. In the x86/AMD64 architecture, instruction prefixes are special bytes that precede the instruction opcode and modify its behavior. The prefix decoding system is a critical component of the instruction decoding pipeline as it affects operand sizes, addressing modes, and instruction functionality.

## Overview of x86/AMD64 Prefixes

The x86/AMD64 architecture supports several types of instruction prefixes, each serving a specific purpose in modifying instruction behavior.

```mermaid
flowchart TD
    subgraph "X86/AMD64 Instruction Prefixes"
        direction LR
        A["Prefixes"] --> B["Segment Override"]
        A --> C["Operand Size (0x66)"]
        A --> D["Address Size (0x67)"]
        A --> E["Lock/Rep Prefixes"]
        A --> F["REX Prefixes (64-bit)"]
        A --> G["VEX Prefixes (AVX)"]
        
        B --> B1["CS (0x2E)"]
        B --> B2["SS (0x36)"]
        B --> B3["DS (0x3E)"]
        B --> B4["ES (0x26)"]
        B --> B5["FS (0x64)"]
        B --> B6["GS (0x65)"]
        
        E --> E1["LOCK (0xF0)"]
        E --> E2["REP/REPE (0xF3)"]
        E --> E3["REPNE (0xF2)"]
        
        F --> F1["0x40-0x4F"]
        
        G --> G1["2-Byte VEX (0xC5)"]
        G --> G2["3-Byte VEX (0xC4)"]
    end
```

Sources: [src/prefix.c:19-170](), [src/prefix.h:19-53]()

## Prefix State Management

The diStorm3 library uses a `_PrefixState` structure to maintain the current state of prefixes during instruction decoding. This structure tracks which prefixes have been decoded, which ones have been used by instructions, and maintains other important prefix-related information.

```mermaid
classDiagram
    class _PrefixState {
        +_iflags decodedPrefixes
        +_iflags usedPrefixes
        +unsigned int count
        +uint16_t unusedPrefixesMask
        +uint16_t pfxIndexer[PFXIDX_MAX]
        +_PrefixExtType prefixExtType
        +int isOpSizeMandatory
        +unsigned int vexV
        +unsigned int vrex
        +const uint8_t* vexPos
    }
    
    class _PrefixExtType {
        <<enumeration>>
        PET_NONE = 0
        PET_REX
        PET_VEX2BYTES
        PET_VEX3BYTES
    }
    
    class _PrefixIndexer {
        <<enumeration>>
        PFXIDX_NONE = -1
        PFXIDX_REX
        PFXIDX_LOREP
        PFXIDX_SEG
        PFXIDX_OP_SIZE
        PFXIDX_ADRS
        PFXIDX_MAX
    }
    
    _PrefixState --> _PrefixExtType
    _PrefixState --> _PrefixIndexer
```

Sources: [src/prefix.h:20-47]()

### Key Fields of _PrefixState

- `decodedPrefixes`: Bit flags representing prefixes that were read from the binary stream
- `usedPrefixes`: Bit flags representing prefixes that were actually used during decoding
- `count`: Number of prefixes scanned for the current instruction
- `unusedPrefixesMask`: Mask indicating which prefixes were seen but not used
- `pfxIndexer`: Tracks the position of each prefix type
- `prefixExtType`: Type of extension prefix (REX or VEX)
- `vexV`: The VEX.vvvv field if a VEX prefix is used
- `vrex`: Combined B/X/R/W/L fields from REX or VEX prefixes

Sources: [src/prefix.h:32-47]()

## The Prefix Decoding Process

The prefix decoding process in diStorm3 involves scanning the instruction stream for valid prefixes and updating the prefix state accordingly.

```mermaid
flowchart TD
    A["Start Prefix Decoding"] --> B{"Is byte a prefix?"}
    B -->|"Yes"| C["Track prefix in state"]
    C --> D{"Prefix type?"}
    D -->|"Lock/Rep"| E["Set LOCK, REP, or REPNZ flag"]
    D -->|"Segment"| F["Set segment override flag"]
    D -->|"Op Size"| G["Set operand size flag"]
    D -->|"Addr Size"| H["Set address size flag"]
    D -->|"REX (64-bit)"| I["Set REX flag and store REX fields"]
    D -->|"VEX"| J["Process VEX prefix"]
    E --> K["Track as unusable if same type exists"]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
    K --> L["Move to next byte"]
    L --> B
    B -->|"No"| M["Finish prefix scan"]
    M --> N["Handle special cases"]
    N --> O["Update prefix count"]
    O --> P["End Prefix Decoding"]
```

Sources: [src/prefix.c:126-337]()

### Main Steps in Prefix Decoding

1. **Prefix Identification**: Using the `PrefixTables` array to determine if a byte is a valid prefix
2. **Prefix Classification**: Determining the type of each prefix (segment, operand size, etc.)
3. **Prefix Tracking**: Storing information about each prefix in the `_PrefixState` structure
4. **Special Case Handling**: Processing special cases like REX and VEX prefixes
5. **Unused Prefix Detection**: Identifying prefixes that were read but not used by the instruction

Sources: [src/prefix.c:26-61](), [src/prefix.c:126-337]()

## VEX Prefix Handling

VEX prefixes require special handling due to their complex structure and the fields they encode.

```mermaid
flowchart TD
    A["Detect VEX prefix"] --> B{"2-byte or 3-byte?"}
    B -->|"2-byte (0xC5)"| C["Extract vvvv, L, and pp fields"]
    B -->|"3-byte (0xC4)"| D["Extract R, X, B, W, vvvv, L, and pp fields"]
    C --> E["Convert fields to VREX format"]
    D --> E
    E --> F["Check legality of prefix combination"]
    F --> G["Update prefix state"]
```

Sources: [src/prefix.c:248-312]()

### 2-Byte VEX Format

```
|7----3-2-10|
|R|vvvv|L|pp|
|-----------|
```

### 3-Byte VEX Format

```
|7-6-5-4----0|  |7-6--3-2-10|
|R|X|B|m-mmmm|  |W|vvvv|L|pp|
|------------|  |-----------|
```

Sources: [src/prefix.c:260-267](), [src/prefix.c:293-299]()

## Prefix Usage and Tracking

During the instruction decoding process, diStorm3 keeps track of which prefixes are actually used by the instruction. This is important because some prefixes may be read from the instruction stream but not actually affect the instruction's execution.

```mermaid
flowchart TD
    A["Start Prefix Tracking"] --> B["Decode prefixes"]
    B --> C["Decode instruction"]
    C --> D["Mark which prefixes were used"]
    D --> E["Calculate unused prefixes"]
    E --> F["Set bits in unusedPrefixesMask"]
    F --> G["End Prefix Tracking"]
```

Sources: [src/prefix.c:72-106]()

### Tracking Unused Prefixes

The `prefixes_set_unused_mask` function calculates which prefixes weren't used by XORing the `decodedPrefixes` and `usedPrefixes` flags. This identifies prefixes that were read from the stream but never used in actual decoding.

```
unusedPrefixesDiff = ps->decodedPrefixes ^ ps->usedPrefixes;
```

For each type of prefix found in the diff, the corresponding bit is set in the `unusedPrefixesMask`.

Sources: [src/prefix.c:72-106]()

## Segment Override Handling

Segment override prefixes require special handling, especially in 64-bit mode where some segment overrides are ignored.

```mermaid
flowchart TD
    A["prefixes_use_segment"] --> B{"Decoding mode?"}
    B -->|"64-bit"| C{"GS or FS prefix?"}
    C -->|"Yes"| D["Set segment to GS or FS"]
    C -->|"No"| E["Use default segment"]
    B -->|"16/32-bit"| F{"Segment override?"}
    F -->|"Yes"| G{"Is it the default?"}
    G -->|"No"| H["Set segment to override value"]
    G -->|"Yes"| I["Mark as default segment"]
    F -->|"No"| I
```

Sources: [src/prefix.c:348-381]()

## Integration with Instruction Decoding

The prefix decoding system is tightly integrated with the overall instruction decoding process in diStorm3.

```mermaid
flowchart TD
    A["Start Instruction Decoding"] --> B["Check for prefixes"]
    B -->|"Prefixes found"| C["Call prefixes_decode"]
    C --> D["Update instruction pointer"]
    D --> E["Look up instruction"]
    E --> F{"Is VEX instruction?"}
    F -->|"Yes"| G["Call inst_vex_lookup"]
    F -->|"No"| H{"Has mandatory prefix?"}
    H -->|"Yes"| I["Call inst_lookup_prefixed"]
    H -->|"No"| J["Standard instruction lookup"]
    G --> K["Extract operands"]
    I --> K
    J --> K
    K --> L["Format instruction"]
    L --> M["End Instruction Decoding"]
```

Sources: [src/instructions.c:322-576]()

### Handling Mandatory Prefixes

Some instructions use prefixes as part of their opcode rather than as modifiers. These are called "mandatory prefixes" and are handled differently from regular prefixes.

```mermaid
flowchart TD
    A["inst_lookup_prefixed"] --> B{"Check prefix combination"}
    B -->|"None"| C["Index = 0"]
    B -->|"0x66"| D["Index = 1, Mark as mandatory"]
    B -->|"0xF3"| E["Index = 2"]
    B -->|"0xF2"| F["Index = 3"]
    B -->|"Multiple"| G["Special handling"]
    C --> H["Get instruction info"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["Return instruction info"]
```

Sources: [src/instructions.c:132-199]()

## Conclusion

The prefix decoding system in diStorm3 is a crucial component of the instruction decoding pipeline. It accurately identifies and processes instruction prefixes, handling the complexities of modern x86/AMD64 instructions including REX and VEX prefixes. The system ensures that each prefix is properly accounted for, determining whether it modifies the instruction's behavior or is part of the opcode itself.

Understanding this system is essential for anyone working with or extending the diStorm3 disassembler, as prefixes affect virtually every aspect of instruction decoding and representation.

---

# Page: String and Text Formatting

# String and Text Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/textdefs.c](src/textdefs.c)
- [src/textdefs.h](src/textdefs.h)
- [src/wstring.h](src/wstring.h)

</details>



This document describes the string and text formatting subsystem in diStorm3, which is responsible for converting binary data and instruction components into readable text representations. The subsystem provides utilities for formatting hex dumps, integer values, register names, and other elements needed to present disassembled instructions in a human-readable format.

For information about how operands are handled during disassembly, see [Operand Handling](#4.2). For details on instruction mnemonics and tables, see [Instruction Tables and Mnemonics](#4.1).

## Overview of Text Formatting System

The text formatting system in diStorm3 converts raw binary data and internal instruction representations into formatted text strings. This is a crucial component that bridges the gap between diStorm3's internal instruction representation and the human-readable output presented to users.

```mermaid
flowchart TD
    subgraph "Disassembly Process"
        machineCode["Machine Code"]
        internalRep["Internal Instruction Representation (_DInst)"]
        textRep["Text Representation (_DecodedInst)"]
        
        machineCode --> internalRep
        internalRep --> textRep
    end
    
    subgraph "Text Formatting Subsystem"
        strHex["str_hex() - Convert bytes to hex"]
        strInt["str_int() - Format integers"]
        wStrUtils["Wide String Utilities"]
        
        strHex --> textRep
        strInt --> textRep
        wStrUtils --> textRep
    end
```

Sources: [src/textdefs.c:1-116](), [src/textdefs.h:1-58](), [src/wstring.h:1-38]()

## String Representation

diStorm3 uses a special wide-string representation for its text output, defined by the `_WString` structure. This structure is used throughout the formatting system to build and manipulate text strings.

```mermaid
classDiagram
    class "_WString" {
        unsigned char* p
        unsigned int length
    }
    
    class "_DecodedInst" {
        _WString mnemonic
        _WString operands
        _WString instructionHex
    }
    
    "_DecodedInst" *-- "_WString" : contains
```

Sources: [src/wstring.h:1-38]()

## Naming Convention

The text formatting subsystem follows a specific naming convention for its functions, which helps clarify their purpose and behavior.

| Prefix | Meaning |
|--------|---------|
| `get` | Returns a pointer to a string |
| `str` | Concatenates to an existing string |
| `hex` | Used for hex dumps (little-endian output) |
| `code` | Used for disassembled instructions (big-endian output) |
| `off` | Used for 64-bit offsets (big-endian output) |
| `h` | Adds '0x' prefix to the string |
| `b` | For byte values |
| `dw` | For double word values (can be used for words too) |
| `qw` | For quad word values |

Sources: [src/textdefs.h:27-44]()

## Key Functions

### Hexadecimal String Conversion

The `str_hex` function converts a buffer of bytes to a hexadecimal string representation:

```mermaid
flowchart LR
    subgraph "str_hex Function"
        direction TB
        input["Input: Binary Buffer"]
        process["Convert Each Byte to Hex Chars"]
        output["Output: Hex String"]
        
        input --> process
        process --> output
    end
```

The implementation uses a pre-generated lookup table (`TextBTable`) that maps each byte value to its two-character hexadecimal representation, making the conversion process efficient.

Sources: [src/textdefs.c:19-49]()

### Integer Formatting

diStorm3 provides specialized functions for formatting integer values (like memory addresses) as hexadecimal strings:

```mermaid
flowchart TD
    subgraph "Integer Formatting"
        direction TB
        input["Input: Integer Value"]
        prefix["Add '0x' Prefix"]
        format["Format Each Nibble"]
        output["Output: Formatted Hex String"]
        
        input --> prefix
        prefix --> format
        format --> output
    end
```

Two different implementations are provided:
1. `str_int_impl` for 64-bit architectures, which directly handles 64-bit values
2. `str_int_impl` for 32-bit architectures, which handles 64-bit values using an 8-byte buffer

Sources: [src/textdefs.c:51-114]()

## Wide String Utilities

The string formatting system includes several utilities for working with wide strings:

| Utility | Purpose |
|---------|---------|
| `strcat_WSR` | Concatenates a register name to a string |
| `strfinalize_WS` | Finalizes a string by adding null termination and updating length |
| `chrcat_WS` | Concatenates a single character to a string |
| `strcat_WS` | Concatenates a buffer to a string |

These utilities are implemented as inline functions or macros for efficiency.

Sources: [src/wstring.h:20-34]()

## Formatting Characters

The system defines several special characters used in formatting disassembled instructions:

| Character | Constant | Purpose |
|-----------|----------|---------|
| `+` | `PLUS_DISP_CHR` | Positive displacement |
| `-` | `MINUS_DISP_CHR` | Negative displacement |
| `[` | `OPEN_CHR` | Opening bracket for memory references |
| `]` | `CLOSE_CHR` | Closing bracket for memory references |
| ` ` | `SP_CHR` | Space character |
| `:` | `SEG_OFF_CHR` | Segment offset separator |

Sources: [src/textdefs.h:20-25]()

## Instruction Text Formatting Process

The following diagram illustrates how the text formatting subsystem contributes to the overall process of converting disassembled instructions to human-readable text:

```mermaid
flowchart TD
    subgraph "Input"
        disassembledInst["Disassembled Instruction (_DInst)"]
    end
    
    subgraph "Formatting Process"
        formatMnemonic["Format Mnemonic"]
        formatOperands["Format Operands"]
        formatHex["Format Instruction Hex"]
        
        disassembledInst --> formatMnemonic
        disassembledInst --> formatOperands
        disassembledInst --> formatHex
    end
    
    subgraph "Text Formatting Functions"
        strHex["str_hex()"]
        strInt["str_int()"]
        strcatWSR["strcat_WSR()"]
        
        formatMnemonic --> strcatWSR
        formatOperands --> strcatWSR
        formatOperands --> strInt
        formatHex --> strHex
    end
    
    subgraph "Output"
        decodedInst["Decoded Instruction (_DecodedInst)"]
    end
    
    formatMnemonic --> decodedInst
    formatOperands --> decodedInst
    formatHex --> decodedInst
```

Sources: [src/textdefs.c:1-116](), [src/textdefs.h:1-58](), [src/wstring.h:1-38]()

## Conditional Compilation

The text formatting subsystem includes conditional compilation directives to support different configurations:

1. `DISTORM_LIGHT` - When defined, many text formatting functions are excluded to create a lighter version of the library
2. `SUPPORT_64BIT_OFFSET` - Controls which implementation of `str_int_impl` is used, depending on whether 64-bit offsets are supported

This flexibility allows diStorm3 to be adapted for different environments and requirements.

Sources: [src/textdefs.c:14-116](), [src/textdefs.h:18-56](), [src/wstring.h:18-36]()

## Integration with Disassembly Pipeline

The string and text formatting subsystem integrates with the broader disassembly pipeline through the following interfaces:

```mermaid
flowchart LR
    subgraph "Disassembly Core"
        decoder["decoder.c"]
        operands["operands.c"]
        instructions["instructions.c"]
    end
    
    subgraph "Formatting Subsystem"
        textdefs["textdefs.c"]
        wstring["wstring.h"]
    end
    
    subgraph "Output Interface"
        distorm["distorm.c"]
        distorm_format["distorm_format()"]
    end
    
    decoder --> operands
    operands --> instructions
    instructions --> distorm
    
    textdefs --> distorm_format
    wstring --> distorm_format
    
    distorm --> distorm_format
    distorm_format --> "Human-Readable Output"
```

The `distorm_format` function is the main interface that uses the text formatting utilities to convert internal instruction representations to human-readable text.

Sources: [src/textdefs.c:1-116](), [src/textdefs.h:1-58](), [src/wstring.h:1-38]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddk/dummy.c](examples/ddk/dummy.c)
- [examples/ddk/main.c](examples/ddk/main.c)
- [examples/linux/main.c](examples/linux/main.c)
- [examples/tests/tests.sln](examples/tests/tests.sln)
- [examples/tests/tests.vcxproj](examples/tests/tests.vcxproj)
- [make/linux/Makefile](make/linux/Makefile)
- [make/mac/Makefile](make/mac/Makefile)
- [make/win32/cdistorm.vcxproj](make/win32/cdistorm.vcxproj)
- [make/win32/cdistorm.vcxproj.filters](make/win32/cdistorm.vcxproj.filters)
- [make/win32/resource.h](make/win32/resource.h)
- [make/win32/resource.rc](make/win32/resource.rc)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)

</details>



This page documents the process of building and deploying the diStorm3 disassembler library across different platforms. It covers compilation options, build systems, and deployment considerations for each supported environment. For information about using the library in your code, see [API Documentation](#3).

## Overview

diStorm3 offers multiple build configurations and can be compiled as:
- A static library (`.a`, `.lib`)
- A dynamic/shared library (`.so`, `.dll`, `.dylib`)
- A Python extension module

The library supports building on Windows, Linux, macOS, and includes cross-platform build tools.

```mermaid
flowchart TD
    subgraph "Source Code"
        srcFiles["C Source Files<br>(src/*.c)"]
        headers["Header Files<br>(include/*.h, src/*.h)"]
    end
    
    subgraph "Build Systems"
        setup["Python setup.py"]
        linuxMake["Linux Makefile"]
        winVS["Visual Studio Project"]
        macMake["macOS Makefile"]
    end
    
    subgraph "Build Artifacts"
        staticLib["Static Library<br>(distorm3.a, distorm.lib)"]
        sharedLib["Shared Library<br>(libdistorm3.so, distorm3.dll, libdistorm3.dylib)"]
        pyModule["Python Extension<br>(_distorm3.so, _distorm3.pyd)"]
    end
    
    srcFiles --> setup
    srcFiles --> linuxMake
    srcFiles --> winVS
    srcFiles --> macMake
    headers --> setup
    headers --> linuxMake
    headers --> winVS
    headers --> macMake
    
    setup --> pyModule
    setup --> sharedLib
    
    linuxMake --> staticLib
    linuxMake --> sharedLib
    
    winVS --> staticLib
    winVS --> sharedLib
    
    macMake --> staticLib
    macMake --> sharedLib
```

Sources: [setup.py:14-19](), [make/linux/Makefile:5-17](), [make/mac/Makefile:5-15](), [make/win32/cdistorm.vcxproj:13-19]()

## Build Configuration Options

diStorm3 supports several build-time configuration options that affect its functionality:

| Option | Description | Impact |
|--------|-------------|--------|
| `SUPPORT_64BIT_OFFSET` | Enables 64-bit offset support | Increases memory usage but allows addressing larger binaries |
| `DISTORM_DYNAMIC` | Configures for dynamic library build | Export symbols for shared library usage |
| `DISTORM_STATIC` | Configures for static library build | No symbol exporting |
| `DISTORM_LIGHT` | Excludes text formatting functionality | Reduces library size but removes `distorm_decode()` and `distorm_format()` functions |

These options are typically defined in the build system files or as compiler flags.

Sources: [src/config.h:23-45](), [setup.py:18](), [make/linux/Makefile:8](), [make/win32/cdistorm.vcxproj:110](), [make/win32/cdistorm.vcxproj:163]()

## Platform-Specific Build Instructions

### Building on Linux

The Linux build uses a standard Makefile system and creates both static and shared libraries.

```bash
# Navigate to the Linux Makefile directory
cd make/linux

# Build both static and shared libraries
make

# Install the libraries (optional, may require sudo)
sudo make install
```

The default installation location is `/usr/local/lib`. You can change this by setting the `PREFIX` variable:

```bash
make install PREFIX=/custom/path
```

The Makefile creates:
- A shared library: `libdistorm3.so.3.4.0` with a symbolic link to `libdistorm3.so`
- A static library: `distorm3.a`

Sources: [make/linux/Makefile:1-35]()

### Building on macOS

The macOS build system is similar to Linux but creates a dylib instead:

```bash
# Navigate to the macOS Makefile directory
cd make/mac

# Build the library (dynamic by default)
make

# For a static library build
make DISTORM_MODE=DISTORM_STATIC

# For a universal binary (x86_64 and i386)
make DISTORM_FAT=1
```

The macOS build creates:
- A dynamic library: `libdistorm3.dylib`
- A static library (if requested): `distorm3.a`

Sources: [make/mac/Makefile:1-32]()

### Building on Windows

Windows builds use Visual Studio project files for compilation:

```mermaid
flowchart LR
    subgraph "Visual Studio Configurations"
        dll32["dll | Win32<br>(32-bit DLL)"]
        dll64["dll | x64<br>(64-bit DLL)"]
        clib32["clib | Win32<br>(32-bit Static Library)"]
        clib64["clib | x64<br>(64-bit Static Library)"]
    end
    
    subgraph "Outputs"
        distorm3dll["distorm3.dll"]
        distorm3lib64["distorm.lib (x64)"]
        distorm3lib32["distorm.lib (x86)"]
    end
    
    dll32 --> distorm3dll
    dll64 --> distorm3dll
    clib32 --> distorm3lib32
    clib64 --> distorm3lib64
```

To build the library on Windows:

1. Open the Visual Studio solution: `make/win32/cdistorm.vcxproj`
2. Select the desired configuration:
   - `dll` for a dynamic library (creates `distorm3.dll`)
   - `clib` for a static library (creates `distorm.lib`)
3. Select the target platform (Win32 or x64)
4. Build the solution

For command-line builds with MSBuild:

```cmd
msbuild make\win32\cdistorm.vcxproj /p:Configuration=dll /p:Platform=x64
```

Sources: [make/win32/cdistorm.vcxproj:1-241]()

## Python Package

The diStorm3 Python package can be built and installed using standard Python setuptools mechanisms.

```mermaid
flowchart TD
    subgraph "Python Package Structure"
        setuppy["setup.py"]
        pyModule["python/python_module_init.c"]
        srcFiles["src/*.c Files"]
        distorm3pkg["python/distorm3/ Package"]
    end
    
    setuppy --> build["Build Process"]
    pyModule --> build
    srcFiles --> build
    distorm3pkg --> build
    
    build --> install["Installation"]
    install --> sitePackages["site-packages/distorm3/"]
    install --> extModule["_distorm3 Extension Module"]
```

To build and install the Python package:

```bash
# Install directly
pip install .

# Or using setuptools
python setup.py install
```

Key features of the Python package build:

1. Creates a C extension module named `_distorm3`
2. Combines all C source files from `src/` with Python bindings
3. Configures with `SUPPORT_64BIT_OFFSET` and `DISTORM_DYNAMIC` flags
4. Works on Windows, Linux, and macOS
5. Current version: 3.5.3

Sources: [setup.py:1-65]()

## Building the Examples

The repository includes several example programs demonstrating library usage:

### Windows Example

To build the tests example on Windows:
1. Open `examples/tests/tests.sln` in Visual Studio
2. Select the desired configuration (Debug/Release) and platform (Win32/x64)
3. Build the solution

Sources: [examples/tests/tests.sln:1-32](), [examples/tests/tests.vcxproj:1-148]()

### Linux Example

A Linux example is available in `examples/linux/main.c`, which can be compiled with:

```bash
gcc -o disasm examples/linux/main.c -I. -L. -ldistorm3
```

Sources: [examples/linux/main.c:1-182]()

### Kernel Mode Example

For Windows device driver developers, there's a DDK example showing how to use diStorm3 in kernel mode:

```bash
# Using the Windows DDK build environment
cd examples/ddk
build
```

Sources: [examples/ddk/main.c:1-92](), [examples/ddk/dummy.c:1-16]()

## Continuous Integration and Distribution

The repository doesn't contain explicit CI/CD configuration files, but the build tools are structured to support automated builds.

For packaging diStorm3:

1. **Linux/macOS**: Create standard packages (DEB, RPM, Homebrew) using the Makefiles
2. **Windows**: Create an installer or include as a binary dependency
3. **Python**: The package is available on PyPI and can be installed with `pip install distorm3`

## Version Information

Version numbers are defined in multiple places:

1. **Python package**: Version 3.5.3 in `setup.py`
2. **Windows resources**: Version 3.5.3.0 in `resource.rc`
3. **Linux Makefile**: Version 3.4.0 (note: this appears outdated)
4. **C header**: Version 0x030503 (3.5.3) in `config.h`

When updating the library, ensure all version references are synchronized.

Sources: [setup.py:30](), [make/win32/resource.rc:105-106](), [make/linux/Makefile:14](), [src/config.h:16]()

## Configuration Macros

The file `src/config.h` defines important macros that control library behavior:

```mermaid
flowchart TD
    subgraph "Configuration Macros"
        version["__DISTORMV__<br>Library Version"]
        offsets["SUPPORT_64BIT_OFFSET<br>64-bit Offset Support"]
        dynamic["DISTORM_DYNAMIC<br>Dynamic Library Export"]
        light["DISTORM_LIGHT<br>Exclude Text Formatting"]
        endian["BE_SYSTEM<br>Big Endian Support"]
    end
    
    subgraph "Compiler Detection"
        gcc["GCC"]
        msvc["MSVC"]
        watcom["Watcom"]
        dmc["DMC"]
        tinyc["TinyC"]
    end
    
    gcc --> endian
    msvc --> endian
    
    gcc --> platformDefs["Platform-specific Definitions"]
    msvc --> platformDefs
    watcom --> platformDefs
    dmc --> platformDefs
    tinyc --> platformDefs
    
    platformDefs --> macros["_DLLEXPORT_, _FASTCALL_, _INLINE_"]
```

These macros affect how the library is compiled and which features are included.

Sources: [src/config.h:1-182]()

---

# Page: Building on Linux/macOS

# Building on Linux/macOS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ddk/dummy.c](examples/ddk/dummy.c)
- [examples/ddk/main.c](examples/ddk/main.c)
- [examples/linux/main.c](examples/linux/main.c)
- [make/linux/Makefile](make/linux/Makefile)
- [make/mac/Makefile](make/mac/Makefile)

</details>



This document provides detailed instructions for building the diStorm3 disassembler library on Linux and macOS platforms. For information about building on Windows, see [Building on Windows](#5.2). For Python package building, see [Python Package](#5.3).

## Overview

diStorm3 can be built on Linux and macOS as both a static library (`.a`) and a shared/dynamic library (`.so` on Linux, `.dylib` on macOS). The build process uses straightforward Makefiles located in the `make` directory.

```mermaid
flowchart TD
    subgraph "Build Process"
        direction LR
        source["Source Files (*.c)"] --> compile["Compilation"]
        compile --> sharedLib["Shared Library\n(.so/.dylib)"]
        compile --> staticLib["Static Library\n(.a)"]
        sharedLib --> install["Installation"]
        staticLib --> install
    end
```

Sources: [make/linux/Makefile:23-26](), [make/mac/Makefile:20-28]()

## Prerequisites

Before building diStorm3, ensure you have the following:

| Requirement | Purpose |
|-------------|---------|
| GCC or compatible compiler | Compiles the C source files |
| GNU Make | Processes the Makefile |
| Standard C library development files | Required for compilation |

## Building on Linux

The Linux build process uses a Makefile that creates both shared and static libraries.

### Configuration

The Linux Makefile includes several configurable parameters:

```mermaid
classDiagram
    class "Linux Makefile Parameters" {
        TARGET_BASE = libdistorm3.so
        CC = gcc
        CFLAGS = -fPIC -O2 -Wall -DSUPPORT_64BIT_OFFSET -DDISTORM_STATIC -std=c99
        LDFLAGS = -shared
        PREFIX = /usr/local
        LIB_S_VERSION = 3
        LIB_R_VERSION = 3.4.0
    }
```

Sources: [make/linux/Makefile:5-17]()

### Building the Library

1. Navigate to the make/linux directory:
   ```
   cd make/linux
   ```

2. Run make:
   ```
   make
   ```

This will compile the source files and create:
- `libdistorm3.so.3.4.0` (shared library)
- `distorm3.a` (static library in the project root)

### Installation

To install the library to the system, run:
```
sudo make install
```

This will:
1. Install the shared library to `/usr/local/lib/libdistorm3.so.3.4.0`
2. Create a symbolic link `/usr/local/lib/libdistorm3.so` pointing to the installed library
3. Remind you to run `ldconfig` to update the shared library cache

You can change the installation directory by setting the `PREFIX` and/or `DESTDIR` variables:
```
sudo make install PREFIX=/usr DESTDIR=/tmp/package
```

Sources: [make/linux/Makefile:28-31]()

## Building on macOS

The macOS build process is similar to Linux but produces a `.dylib` file instead of `.so`.

### Configuration

The macOS Makefile has several configurable parameters:

```mermaid
classDiagram
    class "macOS Makefile Parameters" {
        DISTORM_MODE = DISTORM_DYNAMIC
        TARGET = libdistorm3.dylib
        CC = gcc 
        CFLAGS = -arch x86_64 -O2 -Wall -fPIC -DSUPPORT_64BIT_OFFSET -D${DISTORM_MODE}
    }
```

Sources: [make/mac/Makefile:5-10]()

### Building the Library

1. Navigate to the make/mac directory:
   ```
   cd make/mac
   ```

2. Run make:
   ```
   make
   ```

This will compile the source files and create:
- `libdistorm3.dylib` (dynamic library) if `DISTORM_MODE=DISTORM_DYNAMIC`
- `distorm3.a` (static library in the project root) if `DISTORM_MODE=DISTORM_STATIC`

### Building as Static Library

To build as a static library instead of dynamic:

```
make DISTORM_MODE=DISTORM_STATIC
```

### Fat Binary Support (Universal Binary)

macOS allows building universal binaries that support multiple architectures. To build a fat binary that supports both x86_64 and i386:

```
make DISTORM_FAT=1
```

This adds the `-arch i386` flag to the compilation process in addition to the default x86_64 architecture.

Sources: [make/mac/Makefile:11-13]()

## Build Artifacts and Directory Structure

The following diagram shows the relevant directory structure and where build artifacts are placed:

```mermaid
flowchart TD
    root["diStorm3 Repository Root"] --> src["src/\n(Source Files)"]
    root --> make["make/"]
    make --> linux["linux/\nMakefile"]
    make --> mac["mac/\nMakefile"]
    src --> object["*.o\n(Object Files)"]
    linux --> libso["libdistorm3.so.3.4.0\n(Linux Shared Library)"]
    mac --> libdylib["libdistorm3.dylib\n(macOS Dynamic Library)"]
    object --> liba["distorm3.a\n(Static Library)"]
```

Sources: [make/linux/Makefile:6](), [make/mac/Makefile:6-8]()

## Compilation Process Details

The compilation process involves compiling each source file into an object file, then linking those object files into the final library.

```mermaid
flowchart LR
    subgraph "Source Files"
        mnemonics["mnemonics.c"] 
        textdefs["textdefs.c"]
        prefix["prefix.c"]
        operands["operands.c"]
        insts["insts.c"]
        instructions["instructions.c"]
        distorm["distorm.c"]
        decoder["decoder.c"]
    end
    
    subgraph "Compilation"
        gcc["GCC Compiler"]
    end
    
    subgraph "Object Files"
        mnemonicsO["mnemonics.o"]
        textdefsO["textdefs.o"]
        prefixO["prefix.o"]
        operandsO["operands.o"]
        instsO["insts.o"]
        instructionsO["instructions.o"]
        distormO["distorm.o"]
        decoderO["decoder.o"]
    end
    
    subgraph "Linking"
        shared["Shared Library Linking"]
        static["Static Library Creation"]
    end
    
    subgraph "Final Libraries"
        libdistorm3["libdistorm3.so/.dylib"]
        distorm3a["distorm3.a"]
    end
    
    mnemonics --> gcc
    textdefs --> gcc
    prefix --> gcc
    operands --> gcc
    insts --> gcc
    instructions --> gcc
    distorm --> gcc
    decoder --> gcc
    
    gcc --> mnemonicsO
    gcc --> textdefsO
    gcc --> prefixO
    gcc --> operandsO
    gcc --> instsO
    gcc --> instructionsO
    gcc --> distormO
    gcc --> decoderO
    
    mnemonicsO --> shared
    textdefsO --> shared
    prefixO --> shared
    operandsO --> shared
    instsO --> shared
    instructionsO --> shared
    distormO --> shared
    decoderO --> shared
    
    mnemonicsO --> static
    textdefsO --> static
    prefixO --> static
    operandsO --> static
    instsO --> static
    instructionsO --> static
    distormO --> static
    decoderO --> static
    
    shared --> libdistorm3
    static --> distorm3a
```

Sources: [make/linux/Makefile:6-9](), [make/mac/Makefile:8]()

## Verification and Testing

After building the library, you can verify it's working correctly by building and running one of the example programs included in the repository:

### Linux Example

The `examples/linux/main.c` file provides a sample program that demonstrates how to use diStorm3 as a disassembler. This can be used to test if your build was successful.

To build the example:

1. Navigate to the examples/linux directory
2. Compile with GCC, linking against your newly built library:
   ```
   gcc -o disasm main.c -L../../ -ldistorm3
   ```
3. Run the example with an executable file:
   ```
   ./disasm [-b16|-b32|-b64] executable_file [offset]
   ```

Sources: [examples/linux/main.c:38-181]()

## Cleaning Up

To clean up compiled files and start fresh:

For Linux:
```
cd make/linux
make clean
```

For macOS:
```
cd make/mac
make clean
```

This will remove all object files, libraries, and other build artifacts.

Sources: [make/linux/Makefile:21-22](), [make/mac/Makefile:17-18]()

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Compilation errors about missing headers | Ensure you have the development files for the C standard library installed |
| "SUPPORT_64BIT_OFFSET undefined" error | Check if the flag is being correctly passed to the compiler |
| Linker errors about undefined references | Ensure all source files are being compiled and linked correctly |
| Library not found at runtime | Run `ldconfig` after installation or set `LD_LIBRARY_PATH` environment variable |

Sources: [make/linux/Makefile:8](), [examples/linux/main.c:148-150]()

---

# Page: Building on Windows

# Building on Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tests/tests.sln](examples/tests/tests.sln)
- [examples/tests/tests.vcxproj](examples/tests/tests.vcxproj)
- [make/win32/cdistorm.vcxproj](make/win32/cdistorm.vcxproj)
- [make/win32/cdistorm.vcxproj.filters](make/win32/cdistorm.vcxproj.filters)
- [make/win32/resource.h](make/win32/resource.h)

</details>



This document explains how to build the diStorm3 disassembler library on Windows platforms. It covers requirements, build configurations, and step-by-step instructions for compiling both static and dynamic libraries.

For building on Linux or macOS, see [Building on Linux/macOS](#5.1). For details about the Python package, see [Python Package](#5.3).

## Prerequisites

To build diStorm3 on Windows, you need:

- **Microsoft Visual Studio** (2019 or later recommended)
- **Windows SDK** (included with Visual Studio)
- **Git** (to clone the repository, if you haven't already)

## Project Structure

The Windows build files are located in the `make/win32` directory of the diStorm3 repository.

```mermaid
flowchart TD
    subgraph "Windows Build Files"
        vcxproj["cdistorm.vcxproj"]
        filters["cdistorm.vcxproj.filters"]
        resource["Resource.rc"]
        resourceh["resource.h"]
    end
    
    subgraph "Source Files"
        src["src/*.c files"]
        include["include/*.h files"]
    end
    
    vcxproj --> src
    filters --> vcxproj
    resource --> vcxproj
    resourceh --> resource
```

*Diagram: diStorm3 Windows Build File Structure*

Sources: [make/win32/cdistorm.vcxproj](), [make/win32/cdistorm.vcxproj.filters](), [make/win32/resource.h]()

## Build Configurations

The diStorm3 Visual Studio project supports multiple build configurations:

| Configuration | Platform | Description |
|---------------|----------|-------------|
| `clib` | Win32 | 32-bit static library (`.lib`) |
| `clib` | x64 | 64-bit static library (`.lib`) |
| `dll` | Win32 | 32-bit dynamic library (`.dll`) |
| `dll` | x64 | 64-bit dynamic library (`.dll`) |

Each configuration has specific preprocessor definitions and compiler settings:

- Static library: Uses `DISTORM_STATIC` preprocessor definition
- Dynamic library: Uses `DISTORM_DYNAMIC` preprocessor definition
- Both use `SUPPORT_64BIT_OFFSET` to enable 64-bit offset support

Sources: [make/win32/cdistorm.vcxproj:4-19](), [make/win32/cdistorm.vcxproj:102-153](), [make/win32/cdistorm.vcxproj:155-209]()

## Build Process Flow

```mermaid
flowchart LR
    subgraph "Build Process"
        direction LR
        vs["Visual Studio Build"]
        compile["Compile C Source Files"]
        link["Link/Archive"]
        output["Output Library"]
    end
    
    subgraph "Output Artifacts"
        static32["distorm.lib (32-bit)"]
        static64["distorm.lib (64-bit)"]
        dll32["distorm3.dll (32-bit)"]
        dll64["distorm3.dll (64-bit)"]
    end
    
    vs --> compile
    compile --> link
    link --> output
    output --> static32
    output --> static64
    output --> dll32
    output --> dll64
```

*Diagram: diStorm3 Windows Build Process Flow*

Sources: [make/win32/cdistorm.vcxproj:93-100]()

## Building with Visual Studio

### Method 1: Using Visual Studio IDE

1. **Open the Project**:
   - Launch Visual Studio
   - Select "Open a project or solution"
   - Navigate to the `make/win32` directory in your diStorm3 repository
   - Open `cdistorm.vcxproj`

2. **Select Configuration and Platform**:
   - In the Solution Explorer, right-click on the "distorm" project
   - Select "Properties"
   - Under "Configuration Properties", ensure the correct configuration (`clib` or `dll`) and platform (Win32 or x64) are selected

3. **Build the Library**:
   - Press F7 or select "Build → Build Solution" from the menu
   - The compiled library will be placed in the repository root directory

### Method 2: Using Command Line

You can also build diStorm3 from the command line using MSBuild:

1. **Open Developer Command Prompt**:
   - Open the "Developer Command Prompt for VS 2019" (or your Visual Studio version)
   - This ensures all necessary environment variables are set

2. **Navigate to Project Directory**:
   ```
   cd path\to\distorm\make\win32
   ```

3. **Build Using MSBuild**:
   - For 32-bit static library:
     ```
     msbuild cdistorm.vcxproj /p:Configuration=clib /p:Platform=Win32
     ```
   - For 64-bit static library:
     ```
     msbuild cdistorm.vcxproj /p:Configuration=clib /p:Platform=x64
     ```
   - For 32-bit DLL:
     ```
     msbuild cdistorm.vcxproj /p:Configuration=dll /p:Platform=Win32
     ```
   - For 64-bit DLL:
     ```
     msbuild cdistorm.vcxproj /p:Configuration=dll /p:Platform=x64
     ```

4. **Locate Output Files**:
   - The compiled libraries will be placed in the repository root directory

Sources: [make/win32/cdistorm.vcxproj:93-100]()

## Output Files

After a successful build, the following files will be generated in the repository root directory:

| Build Configuration | Output File | Description |
|---------------------|-------------|-------------|
| `clib` + Win32 | `distorm.lib` | 32-bit static library |
| `clib` + x64 | `distorm.lib` | 64-bit static library |
| `dll` + Win32 | `distorm3.dll` + `distorm3.lib` | 32-bit dynamic library and import library |
| `dll` + x64 | `distorm3.dll` + `distorm3.lib` | 64-bit dynamic library and import library |

Note that when building the DLL, both the DLL file and an import library (`.lib`) are generated. The import library is used when linking against the DLL.

Sources: [make/win32/cdistorm.vcxproj:93-100](), [make/win32/cdistorm.vcxproj:76-100]()

## Compiler and Linker Settings

The Visual Studio project uses specific compiler and linker settings to optimize diStorm3:

### Static Library (`clib`) Settings

- Optimization level: MaxSpeed
- Favor speed over size
- Omit frame pointers
- String pooling enabled
- No exception handling
- Multi-threaded runtime library (MT)

### Dynamic Library (`dll`) Settings

- Optimization level: MaxSpeed
- Favor speed over size
- Omit frame pointers
- String pooling enabled
- No exception handling
- Multi-threaded DLL runtime library (MD)
- Buffer security check enabled

Sources: [make/win32/cdistorm.vcxproj:102-125](), [make/win32/cdistorm.vcxproj:155-179]()

## Running Tests

The repository includes a test suite that can be built using Visual Studio:

1. **Open the Test Solution**:
   - Navigate to `examples/tests` directory
   - Open `tests.sln` in Visual Studio

2. **Build and Run Tests**:
   - Select the desired configuration (Debug/Release) and platform (Win32/x64)
   - Build the solution (F7)
   - Run the tests (F5)

Sources: [examples/tests/tests.sln](), [examples/tests/tests.vcxproj]()

## Using diStorm3 in Your Projects

After building diStorm3, you can use it in your own projects:

### For Static Library (`.lib`)

1. Add the diStorm3 include directory to your project's include paths
2. Add `distorm.lib` to your project's linker inputs
3. Define `DISTORM_STATIC` in your project's preprocessor definitions

### For Dynamic Library (`.dll`)

1. Add the diStorm3 include directory to your project's include paths
2. Add `distorm3.lib` (the import library) to your project's linker inputs
3. Define `DISTORM_DYNAMIC` in your project's preprocessor definitions
4. Ensure `distorm3.dll` is in the same directory as your executable or in the system's DLL search path

Sources: [make/win32/cdistorm.vcxproj:110](), [make/win32/cdistorm.vcxproj:163]()

## Troubleshooting

- **Missing Files**: Ensure you're using the correct file paths relative to the repository root
- **Compiler Errors**: Make sure you're using a compatible Visual Studio version (2019 or later recommended)
- **Linker Errors**: Verify that the correct configuration (static/dynamic) and platform (32-bit/64-bit) are selected

If issues persist, check the project's GitHub issues page or consider submitting a new issue with detailed error information.

---

# Page: Python Package

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [make/win32/resource.rc](make/win32/resource.rc)
- [python/distorm3/__init__.py](python/distorm3/__init__.py)
- [python/python_module_init.c](python/python_module_init.c)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [src/config.h](src/config.h)
- [src/decoder.h](src/decoder.h)

</details>



This page documents the diStorm3 Python package, which provides Python programmers with access to the powerful diStorm3 disassembler library. The Python package allows for decoding and decomposing x86/AMD64 machine code into human-readable assembly instructions or structured data objects for programmatic analysis.

For information about building the core diStorm3 library on different platforms, see [Building on Linux/macOS](#5.1) and [Building on Windows](#5.2).

## Architecture Overview

The diStorm3 Python package consists of multiple components working together to provide the disassembly functionality.

```mermaid
graph TD
    subgraph "Python Application"
        UserCode["User Code"]
    end
    
    subgraph "diStorm3 Python Package"
        PyAPI["distorm3 Python Module"]
        PyClasses["Python Classes<br>(Instruction, Operand)"]
    end
    
    subgraph "Native Binding"
        CExtension["_distorm3 Native Extension"]
    end
    
    subgraph "diStorm3 Core"
        CoreLib["diStorm3 C Library"]
    end
    
    UserCode --> PyAPI
    PyAPI --> PyClasses
    PyAPI --> CExtension
    CExtension --> CoreLib
```

The Python package follows a layered architecture:

1. The Python module (`distorm3`) provides a high-level API
2. The native extension (`_distorm3`) interfaces with the core library
3. The core diStorm3 library performs the actual disassembly

Sources: [python/distorm3/__init__.py:1-747](), [python/python_module_init.c:1-28]()

## Installation

### From PyPI

The simplest way to install the diStorm3 Python package is from PyPI:

```
pip install distorm3
```

### From Source

To install from source, clone the repository and run the setup script:

```
git clone https://github.com/gdabah/distorm
cd distorm
python setup.py install
```

The installation process compiles the C source files into a shared library and installs both the library and Python module.

```mermaid
flowchart TD
    subgraph "Build Process"
        setup["setup.py"] --> compile["Compile C Sources"]
        compile --> shared["Build _distorm3 Shared Library"]
        setup --> pymodule["Package Python Module"]
    end
    
    subgraph "Installation"
        shared --> install["Install Shared Library"]
        pymodule --> installpy["Install Python Module"]
        install --> package["Complete Package"]
        installpy --> package
    end
```

The setup script defines the extension module and all necessary build parameters.

Sources: [setup.py:14-19](), [setup.py:21-59](), [MANIFEST.in:1-6](), [setup.cfg:1-8]()

## API Reference

The diStorm3 Python API provides two main approaches to disassembling machine code:

1. **Decode functions** - Return human-readable assembly instructions as text
2. **Decompose functions** - Return structured instruction objects for detailed analysis

### Constants

The package exports several important constants:

| Constant | Description |
|----------|-------------|
| `Decode16Bits` | 16-bit decoding mode (80286) |
| `Decode32Bits` | 32-bit decoding mode (IA-32) |
| `Decode64Bits` | 64-bit decoding mode (AMD64) |
| `Mnemonics` | Dictionary of mnemonic names |
| `Registers` | Dictionary of register names |
| `RegisterMasks` | Dictionary of register masks |

Sources: [python/distorm3/__init__.py:16-26](), [python/distorm3/__init__.py:185-188]()

### Decode Functions

```mermaid
classDiagram
    class Decode {
        +offset: long
        +code: bytes
        +type: int
        +returns: list(tuple)
    }
    
    class DecodeGenerator {
        +offset: long
        +code: bytes
        +type: int
        +returns: generator(tuple)
    }
    
    Decode -- DecodeGenerator: "uses"
```

#### `Decode(offset, code, type)`

Disassembles machine code and returns a list of tuples. Each tuple contains:
- Memory address of instruction
- Size of instruction in bytes
- Disassembly string (mnemonic and operands)
- Hexadecimal representation of instruction

Parameters:
- `offset`: Memory address where the code is located
- `code`: Bytes to disassemble
- `type`: Disassembly type (`Decode16Bits`, `Decode32Bits`, or `Decode64Bits`)

#### `DecodeGenerator(offset, code, type)`

Same as `Decode` but returns a generator instead of a list, which is more memory-efficient for large code blocks.

Sources: [python/distorm3/__init__.py:248-331](), [python/distorm3/__init__.py:332-361]()

### Decompose Functions

```mermaid
classDiagram
    class Decompose {
        +offset: long
        +code: bytes
        +type: int
        +features: int
        +returns: list(Instruction)
    }
    
    class DecomposeGenerator {
        +offset: long
        +code: bytes
        +type: int
        +features: int
        +returns: generator(Instruction)
    }
    
    class Instruction {
        +opcode: int
        +operands: list(Operand)
        +flags: list(str)
        +address: int
        +size: int
        +mnemonic: str
        +__str__()
    }
    
    class Operand {
        +type: str
        +index: int
        +name: str
        +size: int
        +value: int
        +disp: int
        +__str__()
    }
    
    Decompose -- DecomposeGenerator: "uses"
    Decompose --> Instruction: "returns"
    DecomposeGenerator --> Instruction: "yields"
    Instruction "1" *-- "*" Operand: "contains"
```

#### `Decompose(offset, code, type, features)`

Disassembles machine code and returns a list of `Instruction` objects.

Parameters:
- `offset`: Memory address where the code is located
- `code`: Bytes to disassemble
- `type`: Disassembly type (`Decode16Bits`, `Decode32Bits`, or `Decode64Bits`)
- `features`: Flow control flags (optional)

#### `DecomposeGenerator(offset, code, type, features)`

Same as `Decompose` but returns a generator instead of a list.

Sources: [python/distorm3/__init__.py:651-718](), [python/distorm3/__init__.py:720-747]()

### Classes

#### `Instruction` Class

Represents a disassembled instruction with detailed information.

Notable attributes:
- `opcode`: Numeric instruction opcode
- `operands`: List of `Operand` objects
- `flags`: List of instruction flags
- `address`: Memory address of instruction
- `size`: Size of instruction in bytes
- `mnemonic`: Instruction mnemonic

#### `Operand` Class

Represents an instruction operand.

Notable attributes:
- `type`: Operand type (REGISTER, IMMEDIATE, MEMORY, etc.)
- `index`: Register index (for register operands)
- `name`: Register name (for register operands)
- `size`: Operand size in bytes
- `value`: Value (for immediate operands)
- `disp`: Displacement (for memory operands)

Sources: [python/distorm3/__init__.py:483-546](), [python/distorm3/__init__.py:547-648]()

## Feature Flags

The API supports various feature flags for flow control:

| Flag | Description |
|------|-------------|
| `DF_STOP_ON_CALL` | Stop disassembly on CALL instruction |
| `DF_STOP_ON_RET` | Stop on RET instruction |
| `DF_STOP_ON_SYS` | Stop on system calls |
| `DF_STOP_ON_UNC_BRANCH` | Stop on unconditional branch |
| `DF_STOP_ON_CND_BRANCH` | Stop on conditional branch |
| `DF_STOP_ON_INT` | Stop on interrupt |
| `DF_STOP_ON_PRIVILEGED` | Stop on privileged instruction |
| `DF_FILL_EFLAGS` | Fill CPU flags usage information |

Sources: [python/distorm3/__init__.py:222-246]()

## Usage Examples

### Basic Decoding

```python
import distorm3

# Sample code to disassemble (x86)
code = b"\x55\x8b\xec\x83\xec\x10\x53\x56\x57\x8b\x45\x08"
address = 0x1000  # Starting address for the code

# Decode to human-readable assembly
instructions = distorm3.Decode(address, code, distorm3.Decode32Bits)
for i in instructions:
    print("0x%08x (%02d) %-20s %s" % (i[0], i[1], i[3], i[2]))
```

### Using Decompose for Detailed Analysis

```python
# Decompose code into structured Instruction objects
instructions = distorm3.Decompose(address, code, distorm3.Decode32Bits)
for instruction in instructions:
    print("%s has %d operands" % (instruction.mnemonic, len(instruction.operands)))
    for op in instruction.operands:
        print("  - %s" % op)
```

### Using Flow Control Features

```python
# Stop disassembly at the first branch instruction
instructions = distorm3.Decompose(
    address, 
    code, 
    distorm3.Decode32Bits, 
    distorm3.DF_STOP_ON_UNC_BRANCH | distorm3.DF_STOP_ON_CND_BRANCH
)
```

## Technical Implementation

The Python package uses ctypes to interface with the compiled C library. This section describes how the binding works.

```mermaid
sequenceDiagram
    participant UserCode as "Python User Code"
    participant PyAPI as "distorm3 Module"
    participant CTypes as "ctypes Bridge"
    participant CLib as "_distorm3 C Extension"
    participant Core as "diStorm3 Core"

    UserCode->>PyAPI: Decode(addr, code, mode)
    PyAPI->>CTypes: Prepare arguments
    CTypes->>CLib: distorm_decode()
    CLib->>Core: decode_internal()
    Core-->>CLib: Return results
    CLib-->>CTypes: Convert to Python
    CTypes-->>PyAPI: Process data
    PyAPI-->>UserCode: Return Python objects
```

### Loading the Extension

The Python module dynamically loads the native `_distorm3` extension library using ctypes. It attempts to find and load the library based on the platform.

Sources: [python/distorm3/__init__.py:38-55]()

### Data Structures

The binding defines Python equivalents of the C data structures used by diStorm3:

| C Structure | Python Equivalent |
|-------------|-------------------|
| `_CodeInfo` | Defined via ctypes |
| `_DecodedInst` | Defined via ctypes |
| `_DInst` | Wrapped by `Instruction` class |
| `_Operand` | Wrapped by `Operand` class |
| `_Value` | Handled internally |

Sources: [python/distorm3/__init__.py:87-179]()

### C Function Bindings

The module retrieves function pointers from the native library:

```python
internal_decode = _distorm.distorm_decode64  # For 64-bit offset support
internal_decompose = _distorm.distorm_decompose64
internal_format = _distorm.distorm_format64
```

Or falls back to 32-bit versions if 64-bit is not available.

Sources: [python/distorm3/__init__.py:62-70]()

### Platform Support

The package includes conditional logic to handle differences between platforms:

1. Determining the appropriate library extension (`.dll`, `.so`, `.pyd`)
2. Support for 64-bit offsets
3. Python 2.x vs. 3.x compatibility

Sources: [python/distorm3/__init__.py:34-56](), [src/config.h:23-35]()

## Build System

The Python package is built using setuptools. The build process compiles the C source files with specific macros:

```python
Extension(
    "_distorm3",
    sources=sorted(glob('src/*.c')) + ["python/python_module_init.c"],
    include_dirs=['src', 'include'],
    define_macros=[('SUPPORT_64BIT_OFFSET', None), ('DISTORM_DYNAMIC', None)],
)
```

Key macros:
- `SUPPORT_64BIT_OFFSET`: Enables 64-bit address support
- `DISTORM_DYNAMIC`: Enables exporting functions for dynamic library loading

The extension modules are initialized differently for Python 2 and Python 3.

Sources: [setup.py:14-19](), [python/python_module_init.c:4-28]()

### Package Metadata

The package includes metadata for PyPI:

- Name: `distorm3`
- Version: 3.5.3
- Platforms: Windows, Linux, macOS
- Python compatibility: 3.5+

Sources: [setup.py:28-59]()

## Troubleshooting

Common issues when using the Python package:

1. **Import Error**: Ensure the native extension is properly built and installed
2. **Decoding Errors**: Verify the correct decode type is used for the architecture
3. **Performance Issues**: Use generator versions for large code blocks
4. **Cross-Platform Compatibility**: Be aware of path differences between platforms

For other build and deployment issues, see [CI/CD Pipeline](#5.4).

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/py.yml](.github/workflows/py.yml)
- [test-deps/yasm-1.3.0-win64.exe](test-deps/yasm-1.3.0-win64.exe)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline implemented for the diStorm3 disassembler library. The pipeline automates building, testing, and packaging processes across multiple operating systems to ensure cross-platform compatibility and code quality.

For information about building diStorm3 on specific platforms, see [Building on Linux/macOS](#5.1) and [Building on Windows](#5.2).

## 1. Pipeline Overview

The diStorm3 project uses GitHub Actions as its primary CI/CD tool. The pipeline automatically builds and tests the Python package on every code push, ensuring that changes don't break functionality across supported platforms.

```mermaid
flowchart TD
    push["Git Push to Repository"] --> trigger["GitHub Actions Workflow Triggered"]
    trigger --> matrix["Build Matrix Expansion"]
    matrix --> ubuntuBuild["Ubuntu Build Job"]
    matrix --> windowsBuild["Windows Build Job"]
    matrix --> macosBuild["macOS Build Job"]
    
    subgraph "Each Build Job"
        setup["Setup Environment"] --> build["Build Package"]
        build --> test["Run Tests"]
        test --> artifacts["Upload Artifacts"]
    end
    
    ubuntuBuild --> results["Build Results"]
    windowsBuild --> results
    macosBuild --> results
```

Sources: [.github/workflows/py.yml](https://github.com/gdabah/distorm/blob/master/.github/workflows/py.yml)

## 2. Workflow Configuration

The CI/CD pipeline is defined in the GitHub Actions workflow file, which specifies the build environments, steps, and conditions for execution.

### 2.1 Trigger Configuration

The pipeline is configured to run automatically on all code pushes to the repository.

```yaml
name: Python package
on: [push]
```

This ensures that every change is automatically built and tested, providing immediate feedback to developers.

Sources: [.github/workflows/py.yml:1-3]()

### 2.2 Build Matrix

The pipeline uses a build matrix strategy to test the package on multiple operating systems in parallel:

```mermaid
graph TD
    subgraph "Build Matrix"
        OS["Operating Systems"] --> ubuntu["Ubuntu 18.04"]
        OS --> windows["Windows Latest"]
        OS --> macos["macOS Latest"]
        PY["Python Versions"] --> py3["Python 3.x"]
    end
```

The matrix configuration in the workflow file:

```yaml
strategy:
  max-parallel: 4
  matrix:
    os: [ubuntu-18.04, windows-latest, macos-latest]
    python-version: [3.x]
```

This enables efficient testing across all supported platforms with a single workflow definition.

Sources: [.github/workflows/py.yml:7-12]()

## 3. Pipeline Steps

The CI/CD pipeline consists of several key steps that run on each platform defined in the build matrix.

### 3.1 Environment Setup

```mermaid
flowchart LR
    checkout["actions/checkout"] --> setupPython["actions/setup-python"]
    setupPython --> msvcSetup["Setup MSVC (Windows only)"]
    msvcSetup --> pipUpgrade["Upgrade pip, setuptools, wheel"]
```

For each job in the matrix, the pipeline:
1. Checks out the repository code
2. Sets up the specified Python version
3. Sets up MSVC for Windows builds
4. Upgrades pip and related tools

Sources: [.github/workflows/py.yml:14-22]()

### 3.2 Build and Packaging

The pipeline builds the diStorm3 Python package and installs it locally for testing:

```yaml
- name: Build and install package
  run: |
    python -m pip install --upgrade pip setuptools wheel
    python setup.py bdist_wheel
    pip install --find-links=dist --no-index distorm3
```

This creates a wheel distribution package that could be used for deployment.

Sources: [.github/workflows/py.yml:20-24]()

### 3.3 Artifact Management

Built wheel packages are uploaded as artifacts:

```yaml
- uses: actions/upload-artifact@v1
  with:
    name: Wheels
    path: dist
```

These artifacts can be downloaded from the GitHub Actions UI for local testing or deployment.

Sources: [.github/workflows/py.yml:25-28]()

### 3.4 Testing

The pipeline includes two levels of testing:

1. Basic import test to verify the package can be imported:
   ```yaml
   - name: Test importing
     run: python -c 'import distorm3'
   ```

2. Comprehensive test suite execution:
   ```yaml
   - name: Run test_distorm3.py
     working-directory: ./python
     run: python test_distorm3.py
   ```

Sources: [.github/workflows/py.yml:29-42]()

## 4. Platform-Specific Configuration

The pipeline includes platform-specific steps to ensure all dependencies are available on each operating system.

```mermaid
flowchart TD
    platform["Platform Detection"] --> isLinux{"Is Linux?"}
    platform --> isMacOS{"Is macOS?"}
    platform --> isWindows{"Is Windows?"}
    
    isLinux -->|Yes| aptInstall["Install yasm via apt-get"]
    isMacOS -->|Yes| brewInstall["Install yasm via Homebrew"]
    isWindows -->|Yes| copyYasm["Copy yasm from test-deps"]
    
    aptInstall --> runTests["Run Tests"]
    brewInstall --> runTests
    copyYasm --> runTests
```

The platform-specific setup for the `yasm` dependency:

| Platform | Installation Method |
|----------|-------------------|
| macOS | `brew install yasm` |
| Ubuntu | `sudo apt-get install -y yasm` |
| Windows | Copies pre-downloaded executable from `test-deps` |

Sources: [.github/workflows/py.yml:31-39]()

## 5. Pipeline in Action

The workflow achieves several important objectives:

1. **Cross-Platform Compatibility**: Ensures the package builds and runs correctly on Linux, Windows, and macOS.
2. **Python Compatibility**: Verifies compatibility with the current Python version.
3. **Artifact Generation**: Produces wheel packages for each platform.
4. **Automated Testing**: Runs tests automatically on every code push.

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub Repository"
    participant Actions as "GitHub Actions"
    participant Artifact as "Artifact Storage"
    
    Dev->>GitHub: Push Code Changes
    GitHub->>Actions: Trigger Workflow
    
    loop For each OS in Matrix
        Actions->>Actions: Setup Environment
        Actions->>Actions: Build Package
        Actions->>Actions: Run Tests
        Actions->>Artifact: Upload Wheel Package
    end
    
    Actions->>GitHub: Report Build Status
    GitHub->>Dev: Notify Results
```

The pipeline provides rapid feedback to developers about the impact of their changes on the library's functionality across all supported platforms.

Sources: [.github/workflows/py.yml]()

## 6. Future Enhancements

While the current CI/CD pipeline focuses on building and testing the Python package, potential enhancements could include:

1. Automated deployment of releases to PyPI when tags are pushed
2. Building and testing the core C/C++ library separately
3. Support for additional Python versions in the build matrix
4. Code coverage reporting integration
5. Static analysis and code quality checks

These enhancements would further improve the development workflow and code quality assurance for the diStorm3 project.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disOps/disOps.py](disOps/disOps.py)
- [examples/tests/main.cpp](examples/tests/main.cpp)
- [python/test_distorm3.py](python/test_distorm3.py)
- [src/prefix.h](src/prefix.h)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to or extend the diStorm3 disassembler library. It covers the development environment setup, codebase organization, development workflow, and common tasks. For more specialized topics, please refer to the following dedicated pages:

- [Instruction Table Generation](#6.1) - Details on generating instruction tables
- [Testing Framework](#6.2) - In-depth information about testing
- [Contributing Guidelines](#6.3) - Guidelines for submitting contributions

For API usage information, see the [API Documentation](#3) section.

## Development Environment Setup

### Prerequisites

To develop for diStorm3, you need:

- C compiler (GCC, Clang, or MSVC)
- Python 3.x
- YASM assembler (for running tests)
  - Set `YASM_PATH` environment variable to its location [python/test_distorm3.py:19-20]()

### Building from Source

**Linux/macOS**:
```
make
```

**Windows**:
```
nmake /f Makefile.win
```

**Python Binding**:
```
cd python
python setup.py install
```

## Codebase Organization

The diStorm3 codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        decoder["Decoder"] --> prefix["Prefix Handler"]
        decoder --> operands["Operand Extractor"]
        decoder --> instructions["Instructions"]
        instructions --> insts["Instruction Tables"]
    end
    
    subgraph "Generation Tools"
        disOps["disOps.py"] --> x86sets["x86sets.py"]
        x86sets --> x86db["x86db.py"]
        x86db --> x86generator["x86generator.py"]
        x86generator --> insts
    end
    
    subgraph "Bindings"
        distorm["Core Library"] --> pyBinding["Python Module"]
        distorm --> javaBinding["Java JNI"]
        distorm --> csBinding["C# Wrapper"]
    end
    
    subgraph "Testing"
        testDistorm["test_distorm3.py"] --> pyBinding
        examples["Example Code"] --> distorm
    end
```

Sources: [disOps/disOps.py:1-218](), [python/test_distorm3.py:1-45]()

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `include/` | Public C header files |
| `src/` | Core C implementation files |
| `python/` | Python binding and tests |
| `examples/` | Example code for various languages |
| `disOps/` | Instruction table generation scripts |

### Key Files

| File | Purpose |
|------|---------|
| `src/decoder.c` | Main disassembly logic |
| `src/prefix.c` | Handles instruction prefixes |
| `src/operands.c` | Extracts and processes operands |
| `src/instructions.c` | Instruction lookup and processing |
| `src/insts.c` | Generated instruction tables |
| `disOps/disOps.py` | Main table generation script |
| `python/test_distorm3.py` | Comprehensive test suite |

Sources: [src/prefix.h:1-80](), [examples/tests/main.cpp:1-44]()

## Development Workflow

The typical workflow for developing diStorm3 follows this pattern:

```mermaid
flowchart LR
    A["Edit Code"] --> B{"Modify Instructions?"}
    B -->|Yes| C["Run disOps.py"]
    B -->|No| D["Run Tests"]
    C --> D
    D --> E["Build Library"]
    E --> F["Submit PR"]
```

Sources: [disOps/disOps.py:45-185]()

### Instruction Table Generation

If you modify the instruction set definitions, you must regenerate the instruction tables:

```bash
cd disOps
python disOps.py
```

This process:
1. Processes instruction definitions in `x86sets.py`
2. Creates a database using `x86db.py`
3. Generates tables with `x86generator.py`
4. Writes updated tables to multiple files:
   - C: `src/insts.c`, `include/mnemonics.h`, `src/mnemonics.c`
   - Python: `python/distorm3/_generated.py`
   - Java: `examples/java/distorm/src/diStorm3/*.java`

Sources: [disOps/disOps.py:186-217]()

### Testing

The comprehensive test framework verifies instruction decoding across all supported CPU modes:

```bash
cd python
python test_distorm3.py
```

The test framework uses YASM to assemble test instructions, which are then decoded by diStorm3 and checked for correctness. It tests instruction mnemonics, operand types, register usage, addressing modes, and many other aspects.

Sources: [python/test_distorm3.py:52-1013]()

## Common Development Tasks

### Adding a New Instruction

1. Define the instruction in `disOps/x86sets.py`
2. Generate updated tables with `disOps.py`
3. Add test cases in `python/test_distorm3.py`
4. Verify with the test suite
5. Build the library

### Debugging Instruction Decoding

1. Create a test case that isolates the problematic instruction
2. Use the Python binding for quick iteration:
   ```python
   import distorm3
   code = bytes.fromhex("your_instruction_hex")
   instructions = distorm3.Decompose(0, code, distorm3.Decode32Bits)
   print(instructions)
   ```
3. Compare with assembly language output from other disassemblers
4. Check the instruction tables in `src/insts.c`

Sources: [python/test_distorm3.py:57-141](), [examples/tests/main.cpp:17-41]()

## Prefix Handling

The prefix handling system is a complex but crucial part of diStorm3. Prefixes alter instruction behavior, and proper handling is essential for correct disassembly.

The `_PrefixState` structure tracks prefix information during decoding:

```c
typedef struct {
    _iflags decodedPrefixes, usedPrefixes;
    unsigned int count;
    uint16_t unusedPrefixesMask;
    uint16_t pfxIndexer[PFXIDX_MAX];
    _PrefixExtType prefixExtType;
    int isOpSizeMandatory;
    unsigned int vexV;
    unsigned int vrex;
    const uint8_t* vexPos;
} _PrefixState;
```

Sources: [src/prefix.h:32-47]()

## Data Structures and Representation

diStorm3 uses various data structures to represent disassembled instructions:

| Structure | Purpose |
|-----------|---------|
| `_DInst` | Represents a decomposed instruction |
| `_DecodedInst` | Represents a formatted (text) instruction |
| `_CodeInfo` | Contains information about the code to disassemble |
| `_PrefixState` | Tracks instruction prefixes during decoding |
| `_InstInfo` | Contains information about an instruction type |

When working with the library's internals, understanding these data structures is essential.

## Known Issues and Special Cases

diStorm3 needs to handle several special cases that are documented in comments at [disOps/disOps.py:10-42]():

1. ARPL/MOVSXD share the same opcode but have different meanings in different modes
2. SSE CMP pseudo-instructions have special handling
3. The WAIT instruction may be coalesced with following instructions
4. EXTRQ instruction requires special handling
5. NOP (0x90) is internally represented as XCHG rAX, rAX
6. PAUSE (0xF3 0x90) instruction requires special handling
7. IO String instructions have special segment overrides
8. Pseudo-compare mnemonics need special handling

Being aware of these special cases is critical when modifying related code.

## Development Tools

### Table Generation Tools

The instruction table generation process is implemented by several Python scripts:

```mermaid
graph TD
    disOps["disOps.py"] --> x86sets["x86sets.py: Instruction Definitions"]
    x86sets --> x86db["x86db.py: Database Builder"]
    x86db --> x86generator["x86generator.py: Code Generator"]
    x86generator --> outputs["Generated Files"]
    outputs --> cFiles["C Files: insts.c, mnemonics.h/c"]
    outputs --> pyFiles["Python: _generated.py"]
    outputs --> javaFiles["Java: OpcodeEnum.java, Opcodes.java"]
```

Sources: [disOps/disOps.py:44-52]()

### Testing Framework

The testing framework provides several helper classes and functions:

```mermaid
graph TD
    Test["Base Test Class"] --> InstBin["InstBin: Test Raw Bytes"]
    Test --> Inst["Inst: Test Assembly"]
    
    InstBin --> checkMethods["Verification Methods: check_mnemonic, check_operands, etc."]
    Inst --> checkMethods
    
    subgraph "Mode-specific Tests"
        TestMode16["TestMode16"]
        TestMode32["TestMode32"]
        TestMode64["TestMode64"]
    end
    
    TestInstTable["TestInstTable: Instruction Table Tests"]
```

Sources: [python/test_distorm3.py:52-141]()

## Summary

This development guide provides an overview of the diStorm3 codebase and development process. For more detailed information on specific topics, please refer to:

- [Instruction Table Generation](#6.1)
- [Testing Framework](#6.2)
- [Contributing Guidelines](#6.3)

When contributing to diStorm3, make sure to:
1. Understand the codebase organization
2. Follow the development workflow
3. Regenerate tables if modifying instruction definitions
4. Test your changes thoroughly
5. Be aware of special cases and issues

Sources: [disOps/disOps.py:1-218](), [python/test_distorm3.py:1-1013](), [src/prefix.h:1-80]()

---

# Page: Instruction Table Generation

# Instruction Table Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disOps/disOps.py](disOps/disOps.py)
- [disOps/x86db.py](disOps/x86db.py)
- [disOps/x86generator.py](disOps/x86generator.py)
- [disOps/x86header.py](disOps/x86header.py)
- [disOps/x86sets.py](disOps/x86sets.py)
- [src/instructions.h](src/instructions.h)

</details>



This document explains the system for generating instruction tables used by the diStorm3 disassembler. These tables contain structured information about x86/AMD64 instructions that the disassembler uses during runtime to decode machine code accurately and efficiently.

## Purpose and Scope

The instruction table generation system serves several key purposes:

1. Defines the complete x86/AMD64 instruction set in a structured, maintainable Python format
2. Builds optimized tables that enable fast instruction lookup during disassembly
3. Generates C code structures that are compiled into the diStorm3 library
4. Updates instruction mnemonics for multiple language bindings (C, Python, Java)

This document focuses on the generation process itself. For information about how these tables are used at runtime during disassembly, see [Disassembly Process Flow](#2.2).

## System Architecture

The instruction table generation system consists of several Python modules that work together to generate and update the necessary instruction tables:

```mermaid
flowchart TD
    subgraph "Instruction Definition"
        x86sets["x86sets.py\nInstructions Class"]
    end
    
    subgraph "Database Construction"
        x86db["x86db.py\nInstructionsDB Class"]
    end
    
    subgraph "Table Generation"
        x86generator["x86generator.py\nCreateTables Function"]
    end
    
    subgraph "Orchestration"
        disOps["disOps.py\nmain Function"]
    end
    
    subgraph "Output Files"
        insts["src/insts.c\nInstruction Tables"]
        mnemonicsC["src/mnemonics.c\nMnemonics Text"]
        mnemonicsH["include/mnemonics.h\nMnemonics Enum"]
        python["Python Bindings"]
        java["Java Bindings"]
    end
    
    x86sets --"Defines instructions"--> x86db
    x86db --"Builds database"--> x86generator
    x86generator --"Creates tables"--> disOps
    disOps --"Writes tables"--> insts
    disOps --"Writes mnemonics"--> mnemonicsC
    disOps --"Writes enums"--> mnemonicsH
    disOps --"Updates bindings"--> python
    disOps --"Updates bindings"--> java
```

Sources: [disOps/disOps.py:1-217](), [disOps/x86sets.py:1-505](), [disOps/x86db.py:1-411](), [disOps/x86generator.py:1-632]()

## The Generation Process

The generation process follows a specific sequence of steps to transform instruction definitions into optimized C code:

```mermaid
sequenceDiagram
    participant main as "main() in disOps.py"
    participant db as "InstructionsDB"
    participant is as "Instructions"
    participant gen as "x86generator"
    participant files as "Output Files"
    
    main->>db: Initialize database
    main->>is: Initialize instruction sets
    is->>db: Set instruction (for each instruction)
    main->>gen: CreateTables(db)
    gen-->>main: Return mnemonicsIds and lists
    main->>files: WriteInstsC(lists)
    main->>files: WriteMnemonicsC(mnemonicsIds)
    main->>files: WriteMnemonicsPython(mnemonicsIds)
    main->>files: WriteMnemonicsJava(mnemonicsIds)
```

Sources: [disOps/disOps.py:200-217]()

### 1. Instruction Definition Format

Instructions are defined in `x86sets.py` using a structured format. Each instruction is defined with its opcode, mnemonics, operands, and flags. Here's the format used:

```
Set("opcode", ["mnemonic(s)"], [operands], flags)
```

For example:

```python
Set("00", ["ADD"], [OPT.RM8, OPT.REG8], IFlag.MODRM_REQUIRED | IFlag.PRE_LOCK)
```

This defines the ADD instruction with opcode 0x00, operands RM8 and REG8, and flags MODRM_REQUIRED and PRE_LOCK.

Instructions are categorized by their instruction set class (INTEGER, FPU, MMX, SSE, etc.) and initialized using specific methods in the `Instructions` class.

Sources: [disOps/x86sets.py:16-472]()

### 2. Database Structure

The instruction database is constructed as a trie (prefix tree) for efficient lookup by opcode. The database is built by the `InstructionsDB` class in `x86db.py`.

```mermaid
classDiagram
    class InstructionsDB {
        +root: InstructionsTable
        +exportedInstructions: list
        +SetInstruction(ISetClass, opcode, mnemonics, operands, flags)
        +CreateSet(type, table, position, instructionInfo)
        +GenerateTables(filter)
    }
    
    class InstructionsTable {
        +list: dict
        +size: int
        +type: NodeType
        +tag: string
        +pos: list
        +__iter__()
        +__next__()
    }
    
    class InstructionInfo {
        +tag: string
        +classType: ISetClass
        +pos: list
        +prefix: int
        +OL: OpcodeLength
        +mnemonics: list
        +operands: list
        +flags: int
    }
    
    InstructionsDB --> "1" InstructionsTable: has root
    InstructionsTable --> "*" InstructionsTable: contains nested tables
    InstructionsTable --> "*" InstructionInfo: contains instructions
```

Sources: [disOps/x86db.py:31-411]()

There are four types of tables in the trie:

1. **Full Table**: 256 entries, for regular opcodes
2. **Group Table**: 8 entries, for instructions that use the REG field of ModR/M
3. **Divided Table**: 72 entries, for instructions that use specific ModR/M patterns
4. **Prefixed Table**: 12 entries, for instructions with different mandatory prefixes

Sources: [disOps/x86db.py:86-117]()

### 3. Table Generation

The table generation process is handled by the `CreateTables` function in `x86generator.py`. This function:

1. Processes the instruction database
2. Formats each instruction's information
3. Generates C code for various tables and structures
4. Returns the mnemonics IDs and the generated code

```mermaid
flowchart TD
    CreateTables["CreateTables(db)"]
    FormatInst["FormatInstruction(ii, mnemonicsIds)"]
    UpdateFlags["UpdateInstructionAffectedFlags(ii)"]
    UpdateFC["UpdateForFlowControl(ii)"]
    UpdatePrivileged["UpdatePrivilegedInstruction(mnems, ii)"]
    
    CreateTables --> FormatInst
    FormatInst --> UpdateFlags
    FormatInst --> UpdateFC
    FormatInst --> UpdatePrivileged
    
    CreateTables --> InstInfos["Generate InstInfos array"]
    CreateTables --> InstInfosEx["Generate InstInfosEx array"]
    CreateTables --> InstructionsTree["Generate InstructionsTree array"]
    CreateTables --> FlagsTable["Generate FlagsTable array"]
    CreateTables --> SharedInfoTable["Generate InstSharedInfoTable array"]
```

Sources: [disOps/x86generator.py:486-631]()

The generated tables include:

1. **InstInfos**: Basic instruction information structures
2. **InstInfosEx**: Extended instruction information structures for instructions with extra mnemonics or operands
3. **InstructionsTree**: The trie structure for instruction lookup
4. **FlagsTable**: Table for instruction flags
5. **InstSharedInfoTable**: Shared information among instructions to reduce memory usage

Sources: [disOps/x86generator.py:622-629]()

### 4. Output Files

The final step is writing the generated code to the appropriate files. This is handled by functions in `disOps.py`:

1. **WriteInstsC**: Writes instruction tables to `src/insts.c`
2. **WriteMnemonicsC**: Writes mnemonic strings to `src/mnemonics.c`
3. **WriteMnemonicsPython**: Updates mnemonics in Python bindings
4. **WriteMnemonicsJava**: Updates mnemonics in Java bindings

Sources: [disOps/disOps.py:121-183]()

## Table Structures and Format

The instruction tables are carefully structured to optimize both memory usage and lookup performance. Let's look at the key data structures:

### Instruction Tree Structure

The instruction tree (`InstructionsTree`) is a flat array that represents the trie structure. Each entry is a 16-bit value (`_InstNode` type) where:

- The low 13 bits are an index
- The high 3 bits are the type of node (instruction info, extended info, another table, etc.)

```
_InstNode = {NODE_TYPE (3 bits) | INDEX (13 bits)}
```

Sources: [src/instructions.h:472-473]()

### Instruction Information Structures

The instruction information is stored in two types of structures:

1. **_InstInfo**: Basic instruction information
   ```c
   typedef struct {
       uint16_t sharedIndex; // Index into the SharedInfoTable
       uint16_t opcodeId;    // Index into the mnemonics table
   } _InstInfo;
   ```

2. **_InstInfoEx**: Extended instruction information for instructions with additional mnemonics or operands
   ```c
   typedef struct {
       _InstInfo BASE;      // Base structure
       uint8_t flagsEx;     // Extended flags
       uint8_t op3, op4;    // Additional operands
       uint16_t opcodeId2, opcodeId3; // Additional mnemonics
   } _InstInfoEx;
   ```

Sources: [src/instructions.h:431-455]()

### Shared Information Structure

To reduce memory usage, common information is shared among instructions using the `_InstSharedInfo` structure:

```c
typedef struct {
    uint8_t flagsIndex;        // Index into FlagsTables
    uint8_t s, d;             // Source and destination operand types
    uint8_t modifiedFlagsMask; // CPU flags modified by the instruction
    uint8_t testedFlagsMask;   // CPU flags tested by the instruction
    uint8_t undefinedFlagsMask; // CPU flags undefined after instruction
    uint16_t meta;             // Instruction set class and flow control info
} _InstSharedInfo;
```

Sources: [src/instructions.h:413-425]()

### Mnemonics Table

The mnemonics are stored as a single byte stream with each mnemonic preceded by its length and followed by a null terminator:

```
const unsigned char _MNEMONICS[] = 
    "\x09" "UNDEFINED\0" "\x03" "ADD\0" "\x02" "OR\0" ...
```

This format optimizes both memory usage and lookup speed.

Sources: [disOps/disOps.py:76-84]()

## Special Handling Cases

The generation system handles several special cases:

### Prefixed Instructions

Instructions with mandatory prefixes (0x66, 0xF2, 0xF3) are organized in a special prefixed table. The system automatically detects and handles these prefixes during table generation.

```
[0x0f, 0x2a], ["CVTPI2PS"]
[0x66, 0x0f, 0x2a], ["CVTPI2PD"]
[0xf3, 0x0f, 0x2a], ["CVTSI2SS"]
```

Sources: [disOps/x86db.py:42-49]()

### Group Instructions

Instructions that share the same opcode but are differentiated by the ModR/M byte's REG field (bits 5-3) are organized in a group table. The syntax for these is:

```
"0f, 00 /00" - where /00 indicates the REG field value
```

Sources: [disOps/x86db.py:368-373]()

### Divided Instructions

Instructions with specific patterns in the entire ModR/M byte are organized in a divided table. The syntax for these is:

```
"0f, 01 //00" - where //00 indicates the full ModR/M value
```

Sources: [disOps/x86db.py:361-366]()

### Generated Block Instructions

Some instructions have the operand encoded in the opcode itself (like INC EAX, INC ECX, etc.). These are handled using the `GenBlock` class to avoid redundancy in the database.

```python
Set("40", ["INC"], [OPT.IB_R_FULL], IFlag.INVALID_64BITS | IFlag.GEN_BLOCK)
```

The `GEN_BLOCK` flag indicates that this instruction represents a block of 8 consecutive opcodes with the same behavior but different implicit registers.

Sources: [disOps/x86db.py:148-202]()

## Table Usage

The generated tables are used by diStorm3 to decode instructions at runtime. The lookup process follows these steps:

1. Start at the root of the instruction tree
2. Read a byte from the input stream
3. Use the byte as an index into the current table
4. Based on the node type:
   - If it's an instruction, decode it
   - If it's another table, read the next byte and continue
   - If it's empty, the instruction is invalid

This trie-based lookup system provides efficient decoding while maintaining a compact memory footprint.

## Conclusion

The instruction table generation system is a critical component of diStorm3, providing:

1. A maintainable way to define the complex x86/AMD64 instruction set
2. Optimized table structures for efficient runtime lookup
3. Memory-efficient storage of instruction information
4. Support for multiple language bindings

By generating C code from high-level Python definitions, it ensures accuracy and consistency while making it easier to maintain and update the instruction database as new processor instructions are added.

Sources: [disOps/disOps.py:1-217](), [disOps/x86generator.py:486-631]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/tests/main.cpp](examples/tests/main.cpp)
- [python/test_distorm3.py](python/test_distorm3.py)
- [src/prefix.h](src/prefix.h)

</details>



## Purpose and Scope

This document describes the testing framework used for diStorm3, a powerful disassembler library for x86/AMD64 architectures. The testing framework is designed to ensure the accuracy and reliability of the disassembly process across different instruction types, CPU modes, and edge cases. This page covers the testing architecture, test execution flow, and how to run and extend the tests.

## Testing Architecture

The diStorm3 testing framework is built primarily around the Python unittest framework, with support for testing both the Python bindings and the core C library.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        PyTest["Python Test Suite<br>(test_distorm3.py)"] --> Assemble["Assembly Helper<br>(Assemble())"]
        Assemble --> YASM["YASM Assembler<br>(External Dependency)"]
        PyTest --> TestClasses["Test Classes<br>(Mode16/32/64, InstTable, AVX, Misc)"]
        PyTest --> TestHelper["Test Helper Classes<br>(Inst, InstBin)"]
        CPPTest["C++ Example Tests<br>(examples/tests/main.cpp)"]
    end
    
    subgraph "diStorm3 Library"
        Core["Core Library"] --> Decompose["distorm_decompose()"]
        Core --> Format["distorm_format()"]
        Core --> Decode["distorm_decode()"]
    end
    
    PyTest --> Core
    CPPTest --> Core
```

Sources: [python/test_distorm3.py:1-54](), [examples/tests/main.cpp:1-44]()

### Key Components

1. **Python Test Suite**: The main test driver in `test_distorm3.py`
2. **Assembly Helper**: A function that translates assembly code to machine code for testing
3. **Test Classes**: Specialized test classes for different instruction modes and scenarios
4. **YASM Assembler**: External tool used to generate test machine code
5. **C++ Example Tests**: Simpler tests demonstrating API usage

## Test Organization

The test classes are organized hierarchically to enable comprehensive testing of different instruction sets and CPU modes:

```mermaid
classDiagram
    unittest.TestCase <|-- Test
    Test <|-- InstBin
    Test <|-- Inst
    unittest.TestCase <|-- TestMode16
    unittest.TestCase <|-- TestMode32
    unittest.TestCase <|-- TestMode64
    unittest.TestCase <|-- TestInstTable
    unittest.TestCase <|-- TestAVXOperands
    unittest.TestCase <|-- TestMisc
    
    class Test {
        +test_dummy()
    }
    
    class InstBin {
        +insts
        +inst
        +check_valid()
        +check_invalid()
        +check_mnemonic()
    }
    
    class Inst {
        +insts
        +inst
        +check_mnemonic()
        +check_imm()
        +check_reg()
        +check_pc()
        +check_disp()
        +check_abs_disp()
        +check_simple_deref()
        +check_deref()
        +check_type_size()
        +check_addr_size()
    }
    
    class TestMode16 {
        +test_imm8()
        +test_imm16()
        +test_reg8()
        +test_modrm()
        +...()
    }
    
    class TestMode32 {
        +test_imm8()
        +test_imm32()
        +test_reg32()
        +test_modrm()
        +...()
    }
    
    class TestMode64 {
        +test_imm8()
        +test_imm64()
        +test_reg64()
        +test_modrm()
        +...()
    }
```

Sources: [python/test_distorm3.py:52-142](), [python/test_distorm3.py:162-397](), [python/test_distorm3.py:398-637](), [python/test_distorm3.py:687-1011]()

## Test Execution Flow

The following diagram illustrates how a typical test is executed in the diStorm3 testing framework:

```mermaid
sequenceDiagram
    participant Test as Test Case
    participant Assemble as Assemble Function
    participant YASM as YASM Assembler
    participant diStorm as diStorm3 Library
    participant Assert as Assertions
    
    Test->>Assemble: Pass assembly code
    Assemble->>YASM: Convert to machine code
    YASM-->>Assemble: Return binary
    Assemble-->>Test: Return binary
    Test->>diStorm: Call Decompose()
    diStorm-->>Test: Return disassembled instruction
    Test->>Assert: Verify properties (mnemonic, operands, etc.)
    Assert-->>Test: Pass/Fail result
```

Sources: [python/test_distorm3.py:33-50](), [python/test_distorm3.py:77-86]()

## Testing Approaches

The framework uses several approaches to thoroughly test the disassembler:

| Test Approach | Description | Implementation |
|---------------|-------------|----------------|
| Assembly to Binary | Converts assembly to binary, then disassembles it back | Uses `Assemble()` and YASM |
| Direct Binary Input | Tests raw binary input to verify specific edge cases | Uses `InstBin` class |
| Operand Testing | Verifies correct operand types, sizes, and values | Check methods in `Inst` class |
| Register Testing | Validates correct register identification | `check_reg()` method |
| Memory Addressing | Tests different memory addressing modes | `check_deref()`, `check_simple_deref()` |
| Instruction Table Coverage | Tests instruction table lookup algorithm | `TestInstTable` class |
| CPU Mode Testing | Tests 16-bit, 32-bit, and 64-bit modes | Mode-specific test classes |
| Special Instruction Sets | Tests AVX, VEX prefixes, and other special cases | `TestAVXOperands`, `TestMisc` |

Sources: [python/test_distorm3.py:58-136](), [python/test_distorm3.py:1015-1150](), [python/test_distorm3.py:1151-1243](), [python/test_distorm3.py:1244-1442]()

## Helper Classes and Functions

### Test Base Classes

The test framework includes two primary helper classes:

1. **InstBin**: Tests direct binary instruction bytes
2. **Inst**: Tests assembly instructions

These classes provide methods to verify different aspects of disassembled instructions.

### Helper Functions

```mermaid
flowchart LR
    subgraph "Helper Functions"
        Assemble["Assemble()<br>Converts assembly to binary"]
        I16["I16()<br>16-bit mode test"]
        IB16["IB16()<br>16-bit binary test"]
        I32["I32()<br>32-bit mode test"]
        IB32["IB32()<br>32-bit binary test"]
        I64["I64()<br>64-bit mode test"]
        IB64["IB64()<br>64-bit binary test"]
    end
    
    Assemble --> I16
    Assemble --> I32
    Assemble --> I64
    I16 --> TestCase["Test Case"]
    IB16 --> TestCase
    I32 --> TestCase
    IB32 --> TestCase
    I64 --> TestCase
    IB64 --> TestCase
```

Sources: [python/test_distorm3.py:140-156]()

### Verification Methods

The framework includes numerous verification methods for checking different aspects of disassembled instructions:

| Method | Purpose |
|--------|---------|
| `check_valid()` | Verifies an instruction is valid |
| `check_invalid()` | Verifies an instruction is invalid |
| `check_mnemonic()` | Verifies the correct mnemonic |
| `check_imm()` | Checks immediate operand value and size |
| `check_reg()` | Verifies register operand type and size |
| `check_pc()` | Checks program counter relative value |
| `check_disp()` | Verifies memory displacement |
| `check_abs_disp()` | Checks absolute memory displacement |
| `check_simple_deref()` | Verifies simple memory dereference |
| `check_deref()` | Checks complex memory dereference |
| `check_type_size()` | Verifies operand type and size |
| `check_addr_size()` | Checks addressing size |

Sources: [python/test_distorm3.py:68-138]()

## Running Tests

### Python Test Suite

The test suite can be run using the standard Python unittest framework:

```
python -m unittest python/test_distorm3.py
```

The tests require YASM assembler to be installed and available in the path or specified via the `YASM_PATH` environment variable:

```
export YASM_PATH=/path/to/yasm
```

### C++ Example Tests

The C++ example tests can be built and run:

```
cd examples/tests
make
./main
```

## Test Coverage Areas

The testing framework provides thorough coverage of diStorm3's capabilities:

```mermaid
flowchart TD
    subgraph "Test Coverage"
        direction TB
        InstructionDecoding["Instruction Decoding"]
        OperandHandling["Operand Handling"]
        PrefixDecoding["Prefix Decoding"]
        ModesSupport["CPU Modes Support"]
        InstructionSets["Specialized Instruction Sets"]
        EdgeCases["Edge Cases & Special Instructions"]
    end
    
    InstructionDecoding --> BasicInsts["Basic Instructions"]
    InstructionDecoding --> ComplexInsts["Complex Instructions"]
    
    OperandHandling --> Registers["Registers"]
    OperandHandling --> Memory["Memory Operands"]
    OperandHandling --> Immediates["Immediate Values"]
    
    PrefixDecoding --> SegmentPrefixes["Segment Prefixes"]
    PrefixDecoding --> REXPrefix["REX Prefix"]
    PrefixDecoding --> VEXPrefix["VEX Prefix"]
    
    ModesSupport --> Mode16["16-bit Mode"]
    ModesSupport --> Mode32["32-bit Mode"]
    ModesSupport --> Mode64["64-bit Mode"]
    
    InstructionSets --> SSE["SSE Instructions"]
    InstructionSets --> AVX["AVX Instructions"]
    InstructionSets --> ThreeDNow["3DNow! Instructions"]
    
    EdgeCases --> BranchHints["Branch Hints"]
    EdgeCases --> StringInsts["String Instructions"]
    EdgeCases --> WaitInsts["WAIT Instructions"]
```

Sources: [python/test_distorm3.py:162-397](), [python/test_distorm3.py:398-637](), [python/test_distorm3.py:687-1011](), [python/test_distorm3.py:1015-1150](), [python/test_distorm3.py:1244-1442]()

## Extending the Tests

To extend the testing framework with new tests:

1. For new instructions or instruction variants, add test methods to the appropriate test class based on instruction mode
2. For testing new features or behaviors, create a new test class extending `unittest.TestCase`
3. For testing edge cases, add to the `TestMisc` class
4. For testing specific instruction tables, add to the `TestInstTable` class

## Integration with the Disassembler

The testing framework directly interfaces with the diStorm3 library's core functions:

```mermaid
flowchart LR
    subgraph "Testing Framework"
        PyTestSuite["Python Test Suite"]
        CPPTests["C++ Tests"]
    end
    
    subgraph "diStorm3 API"
        Decompose["distorm_decompose()<br>Disassembles instructions"]
        Format["distorm_format()<br>Formats instructions"]
        Decode["distorm_decode()<br>Combines decompose & format"]
    end
    
    subgraph "Internal Components"
        Prefix["Prefix Handling<br>(prefix.c)"]
        Operands["Operand Extraction<br>(operands.c)"]
        InstLookup["Instruction Lookup<br>(instructions.c)"]
    end
    
    PyTestSuite --> Decompose
    PyTestSuite --> Format
    CPPTests --> Decompose
    CPPTests --> Format
    CPPTests --> Decode
    
    Decompose --> Prefix
    Decompose --> Operands
    Decompose --> InstLookup
```

Sources: [python/test_distorm3.py:84](), [examples/tests/main.cpp:36-41](), [src/prefix.h:32-47]()

## Conclusion

The diStorm3 testing framework provides comprehensive testing of the disassembler's functionality across different instruction types, CPU modes, and edge cases. The modular design of the test classes and helper functions makes it easy to add new tests as needed. The integration with YASM allows for bidirectional testing (assembly to binary and back), ensuring the accuracy and reliability of the disassembly process.

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)
- [README.md](README.md)
- [examples/java/Makefile](examples/java/Makefile)

</details>



This document outlines the process and standards for contributing to the diStorm3 disassembler library. It provides guidance on setting up a development environment, following code standards, submitting changes, and other important aspects of contributing to this open-source project. For information about the testing framework, see [Testing Framework](#6.2). For details on instruction table generation, refer to [Instruction Table Generation](#6.1).

## License Information

Before contributing to diStorm3, it's important to understand its licensing. The project is licensed under the BSD license, which allows for flexible use while maintaining copyright attribution.

```
Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:
    * Redistributions of source code must retain the above copyright
      notice, this list of conditions and the following disclaimer.
    * Redistributions in binary form must reproduce the above copyright
      notice, this list of conditions and the following disclaimer in the
      documentation and/or other materials provided with the distribution.
```

By contributing to diStorm3, you agree that your contributions will be licensed under the same BSD license.

Sources: [COPYING]()

## Development Environment Setup

### Development Workflow

The following diagram illustrates the typical workflow for contributing to the diStorm3 project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Set Up Development Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Changes"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -- No --> E
    G -- Yes --> H["Create Pull Request"]
    H --> I["Code Review"]
    I --> J{Changes Requested?}
    J -- Yes --> E
    J -- No --> K["Merge to Main"]
```

Sources: [README.md]()

### Setting Up Your Environment

The process for setting up your development environment depends on your operating system:

#### Cross-Platform Steps

1. Fork the diStorm3 repository on GitHub
2. Clone your fork: `git clone https://github.com/YOUR-USERNAME/distorm.git`
3. Create a feature branch: `git checkout -b feature-name`

#### Platform-Specific Setup

For compiling the library natively on different platforms, refer to the platform-specific build instructions:

| Platform | Reference Documentation |
|----------|------------------------|
| Linux/macOS | [Building on Linux/macOS](#5.1) |
| Windows | [Building on Windows](#5.2) |
| Python Package | [Python Package](#5.3) |

Sources: [examples/java/Makefile]()

## Code Structure and Organization

To effectively contribute to diStorm3, you should understand how the codebase is organized.

```mermaid
graph TD
    subgraph "Core Library Components"
        distorm["distorm.c - Main API Interface"]
        decoder["decoder.c - Main Decoder Logic"]
        prefix["prefix.c - Prefix Handling"]
        operands["operands.c - Operand Extraction"]
        instructions["instructions.c - Instruction Processing"]
        insts["insts.c - Instruction Tables"]
    end
    
    subgraph "Language Bindings"
        py["Python Module"]
        java["Java JNI Interface"]
        csharp["C# Wrapper"]
    end
    
    subgraph "Build System"
        makefile["Makefiles"]
        setuppy["setup.py"]
        vcproj["Visual Studio Projects"]
    end
    
    subgraph "Testing"
        testframework["Test Framework"]
        unittests["Unit Tests"]
        integrationtests["Integration Tests"]
    end
    
    Core["Core Library Components"] --- Language["Language Bindings"]
    Core --- Build["Build System"]
    Core --- Testing
```

Sources: [README.md]()

## Coding Standards

When contributing to diStorm3, follow these coding standards to maintain consistency throughout the codebase:

### C/C++ Code Standards

- Use C89/C90 standard for maximum compatibility
- Follow consistent indentation (4 spaces)
- Use meaningful variable and function names
- Keep functions focused on a single responsibility
- Add comments for complex logic
- Avoid platform-specific code unless absolutely necessary
- Always check return values and handle errors appropriately
- Optimize for performance where possible (diStorm3 is designed to be lightweight and fast)

### Documentation Standards

- Document all public APIs thoroughly
- Include usage examples where appropriate
- Document complex algorithms and data structures
- Use inline documentation for complex code sections

## Pull Request Process

The following diagram illustrates the pull request workflow for diStorm3:

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant M as "Maintainer"
    participant R as "Repository"
    
    C->>C: Fork repository
    C->>C: Create feature branch
    C->>C: Make changes
    C->>C: Run tests
    C->>R: Submit pull request
    R->>M: Notify of new PR
    M->>R: Review code
    alt Changes needed
        M->>C: Request changes
        C->>C: Make requested changes
        C->>R: Update pull request
        R->>M: Notify of PR update
    else No changes needed
        M->>R: Approve and merge
    end
    R->>C: Notify of merge
```

### Pull Request Guidelines

1. **Create focused pull requests** - Each PR should address a single feature, bug fix, or improvement
2. **Include thorough descriptions** - Describe what changes were made and why
3. **Reference related issues** - Link to any issues your PR addresses
4. **Ensure tests pass** - All existing tests must pass, and new features should include tests
5. **Follow coding standards** - Adhere to the project's coding standards
6. **Update documentation** - Update relevant documentation to reflect your changes

## Testing Requirements

Before submitting a pull request, ensure your changes have been properly tested:

1. **Run existing tests** - Ensure all existing tests pass with your changes
2. **Add new tests** - For new features or bug fixes, add appropriate tests
3. **Test on multiple platforms** - If possible, test on different operating systems
4. **Test different instruction sets** - If modifying the core disassembly logic, test across various x86/AMD64 instruction sets

For more details on the testing framework and how to create tests, see [Testing Framework](#6.2).

## Common Contribution Scenarios

### Adding Support for New Instructions

If you're adding support for new instructions, you'll need to:

1. Update the instruction database
2. Modify the instruction table generation scripts
3. Add tests for the new instructions
4. Document the changes

The following diagram illustrates the components involved in adding new instruction support:

```mermaid
graph TD
    subgraph "Instruction Definition Process"
        A["Update x86db.py with New Instructions"] --> B["Run Generation Tools"]
        B --> C["Review Generated Tables in insts.c"]
        C --> D["Add Tests for New Instructions"]
        D --> E["Verify Disassembly Results"]
    end
    
    subgraph "Affected Files"
        F["x86db.py - Instruction Database"]
        G["x86generator.py - Generation Tool"]
        H["insts.c - Generated Tables"]
        I["test_*.py - Test Files"]
    end
    
    A --- F
    B --- G
    C --- H
    D --- I
```

### Fixing Bugs

When fixing bugs:

1. Create a test case that reproduces the bug
2. Fix the bug in the appropriate component
3. Ensure the test passes with your fix
4. Document the fix in your PR

### Improving Performance

When making performance improvements:

1. Create benchmarks to measure current performance
2. Implement your optimization
3. Measure the impact of your changes
4. Document the performance improvement

## Communication Channels

To effectively collaborate with the diStorm3 community:

1. **Use GitHub Issues** for bug reports and feature requests
2. **Use Pull Requests** for code contributions
3. **Be respectful and constructive** in all communications

## Conclusion

Contributing to diStorm3 is a valuable opportunity to work on a high-performance disassembler used in various security and reverse engineering tools. By following these guidelines, you'll help maintain the quality and reliability of the project while expanding its capabilities.

Thank you for your interest in contributing to diStorm3!

Sources: [README.md](), [COPYING]()