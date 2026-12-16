<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [README](README)
- [docs/manual/conf.py](docs/manual/conf.py)
- [docs/manual/getstarted.rst](docs/manual/getstarted.rst)
- [docs/manual/index.rst](docs/manual/index.rst)
- [docs/x86/optable.xsl](docs/x86/optable.xsl)

</details>



This document provides an overview of udis86, a comprehensive disassembler library for the x86 and x86-64 instruction set architectures. It covers the library's purpose, key features, main components, and overall system architecture. For detailed API documentation, see [Public API Reference](#4.4). For build instructions and basic usage examples, see [Getting Started](#2).

## What is udis86

udis86 is a disassembler engine that decodes streams of binary machine code bytes into human-readable assembly language instructions for x86 and x86-64 architectures. The project consists of two main components:

- **libudis86**: A C library providing a clean interface for disassembling binary code and inspecting instructions programmatically
- **udcli**: A command-line utility for quick disassembly tasks

The library is designed to support software projects that require analysis and manipulation of x86 binary code, offering both programmatic access through its API and direct command-line usage.

Sources: [README:1-92](), [docs/manual/index.rst:1-28]()

## Key Features and Capabilities

udis86 provides comprehensive support for x86 instruction set architectures with the following capabilities:

### Instruction Set Support
- Complete x86 and x86-64 (AMD64) general purpose and system instructions
- Extended instruction sets: MMX, FPU (x87), AMD 3DNow
- SSE family: SSE, SSE2, SSE3, SSSE3, SSE4.1, SSE4.2, AES
- Virtualization extensions: AMD-V, INTEL-VMX, SMX

### Output Formats
- **Intel syntax**: NASM-compatible assembly output
- **AT&T syntax**: GNU assembler (gas) compatible output
- Structured instruction data for programmatic analysis

### Input Methods
- File-based input for disassembling executable files
- Memory buffer input for in-memory binary data
- Function callback hooks for custom input sources

### Design Characteristics
- Re-entrant design suitable for multi-threaded applications
- No dynamic memory allocation during disassembly
- XML-driven instruction definitions with optimized lookup tables

Sources: [README:18-35]()

## System Architecture Overview

The udis86 system follows a multi-stage architecture that transforms human-readable instruction definitions into efficient runtime disassembly:

```mermaid
graph TB
    subgraph "Definition Layer"
        XML["optable.xml<br/>Human-readable instruction definitions"]
    end
    
    subgraph "Code Generation"
        SCRIPTS["Python Scripts<br/>ud_opcode.py, ud_itab.py"]
        TABLES["Generated Tables<br/>itab.c, itab.h"]
        XML --> SCRIPTS
        SCRIPTS --> TABLES
    end
    
    subgraph "Runtime Engine"
        UDIS86["udis86.c<br/>Main API (ud_init, ud_disassemble)"]
        DECODE["decode.c<br/>Instruction decoder (ud_decode)"]
        TYPES["types.h<br/>Data structures (ud_t, ud_operand)"]
        
        TABLES --> DECODE
        DECODE --> UDIS86
        TYPES --> UDIS86
        TYPES --> DECODE
    end
    
    subgraph "Output Generation"
        SYN["syn.c<br/>Common formatting (ud_asmprintf)"]
        INTEL["syn-intel.c<br/>Intel syntax formatter"]
        ATT["syn-att.c<br/>AT&T syntax formatter"]
        
        UDIS86 --> SYN
        SYN --> INTEL
        SYN --> ATT
    end
    
    subgraph "User Interfaces"
        LIB["libudis86<br/>Shared/Static Library"]
        CLI["udcli<br/>Command Line Tool"]
        
        UDIS86 --> LIB
        SYN --> LIB
        LIB --> CLI
    end
```

**Build-Time vs Runtime Architecture**

Sources: [README:27-28](), [docs/x86/optable.xsl:1-74]()

## Core Components

### Library Architecture

The core library is structured around several key components that work together to provide disassembly functionality:

```mermaid
graph LR
    subgraph "Public Interface"
        API["extern.h, udis86.h<br/>Public API definitions"]
    end
    
    subgraph "Core Engine"
        CONTEXT["ud_t struct<br/>Disassembly context"]
        INIT["ud_init()<br/>Context initialization"]
        DISASM["ud_disassemble()<br/>Main disassembly loop"]
        INPUT["input.c<br/>Input handling (file, buffer, hook)"]
    end
    
    subgraph "Instruction Processing"
        DECODER["ud_decode()<br/>Instruction decoder"]
        LOOKUP["itab.c lookup tables<br/>Opcode resolution"]
        OPERANDS["Operand decoding<br/>Register, memory, immediate"]
    end
    
    subgraph "Output Generation"
        FORMATTER["ud_insn_asm()<br/>Assembly string generation"]
        ACCESSOR["ud_insn_* functions<br/>Instruction inspection"]
    end
    
    API --> INIT
    INIT --> CONTEXT
    CONTEXT --> DISASM
    INPUT --> DISASM
    DISASM --> DECODER
    DECODER --> LOOKUP
    DECODER --> OPERANDS
    DISASM --> FORMATTER
    DISASM --> ACCESSOR
```

**Core Library Component Flow**

Sources: [README:39-48](), [docs/manual/getstarted.rst:29-48]()

### Typical Usage Pattern

The following example demonstrates the standard workflow for using libudis86:

| Step | Function Call | Purpose |
|------|---------------|---------|
| 1 | `ud_init(&ud_obj)` | Initialize disassembly context |
| 2 | `ud_set_input_file(&ud_obj, stdin)` | Configure input source |
| 3 | `ud_set_mode(&ud_obj, 64)` | Set architecture mode (16/32/64-bit) |
| 4 | `ud_set_syntax(&ud_obj, UD_SYN_INTEL)` | Choose output syntax |
| 5 | `ud_disassemble(&ud_obj)` | Decode next instruction |
| 6 | `ud_insn_asm(&ud_obj)` | Get assembly string representation |

This pattern provides a simple yet powerful interface for integrating disassembly capabilities into applications.

Sources: [README:37-50](), [docs/manual/getstarted.rst:22-57]()

## Project Structure

udis86 organizes its functionality across several key directories and systems:

### Source Organization
- **libudis86/**: Core disassembly library implementation
- **udcli/**: Command-line utility source code
- **scripts/**: Python-based code generation tools
- **docs/**: Documentation system using Sphinx
- **tests/**: Comprehensive testing framework

### Build and Development
- **Autotools-based**: Standard `./configure && make && make install` workflow
- **Cross-platform**: Support for Unix-like systems and Windows (Visual Studio)
- **Generated code**: XML instruction definitions compiled to optimized C lookup tables

### Documentation and Testing
- **API documentation**: Complete function reference and examples
- **Assembly validation**: Comprehensive test suite with multiple architectures
- **Continuous validation**: Automated testing against reference assemblers

Sources: [README:80-86](), [docs/manual/conf.py:1-37](), [CHANGES:1-48]()

## Getting Started

To begin using udis86, users typically follow this progression:

1. **Installation**: Build and install the library using the standard autotools workflow
2. **Basic API Usage**: Initialize a `ud_t` context and configure input/output options  
3. **Integration**: Link applications with `-ludis86` and include `udis86.h`
4. **Advanced Usage**: Explore structured instruction data access and custom input methods

For complete build instructions and detailed API examples, see [Getting Started](#2). For comprehensive API documentation, see [Core Library](#4).

Sources: [docs/manual/getstarted.rst:1-58]()

---

