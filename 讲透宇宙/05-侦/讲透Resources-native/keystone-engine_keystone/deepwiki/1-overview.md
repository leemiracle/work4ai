<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CREDITS.TXT](CREDITS.TXT)
- [README.md](README.md)
- [bindings/README](bindings/README)
- [bindings/csharp/README.md](bindings/csharp/README.md)
- [bindings/go/keystone/keystone_const.go](bindings/go/keystone/keystone_const.go)
- [bindings/nodejs/consts/keystone.js](bindings/nodejs/consts/keystone.js)
- [bindings/powershell/Keystone/Const/keystone_h.cs](bindings/powershell/Keystone/Const/keystone_h.cs)
- [bindings/python/Makefile](bindings/python/Makefile)
- [bindings/python/keystone/keystone_const.py](bindings/python/keystone/keystone_const.py)
- [bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb](bindings/ruby/keystone_gem/lib/keystone/keystone_const.rb)
- [bindings/vb6/keystone.def](bindings/vb6/keystone.def)
- [bindings/vb6/keystone.lib](bindings/vb6/keystone.lib)
- [include/keystone/keystone.h](include/keystone/keystone.h)
- [llvm/keystone/ks.cpp](llvm/keystone/ks.cpp)

</details>



Keystone Engine is a lightweight multi-platform, multi-architecture assembler framework that allows developers to convert assembly language into machine code (binary). This document provides a high-level overview of the Keystone project's architecture, capabilities, and components.

## Purpose and Scope

Keystone serves as a versatile assembly framework with the following key purposes:

- Convert assembly instructions to their binary machine code representation
- Support multiple CPU architectures and instruction sets
- Provide a clean, consistent API across different platforms
- Enable integration into various programming languages via bindings

For detailed API reference and usage instructions, see [Core API](#2) and [API Reference](#2.1).

## Key Features

Keystone offers several distinctive features that set it apart from other assemblers:

- **Multi-architecture Support**: Assembles code for ARM, ARM64, MIPS, X86, PowerPC, Sparc, SystemZ, Hexagon, EVM (Ethereum Virtual Machine), and RISC-V architectures
- **Cross-platform**: Works on Windows, macOS, Linux, and other Unix-based systems
- **Customizable Syntax**: Supports multiple assembly syntax styles (Intel, AT&T, NASM)
- **Symbol Resolution**: Provides callback mechanisms for resolving symbols
- **Thread-safety**: Designed for concurrent use in multi-threaded applications
- **Extensive Language Support**: Official bindings for Python, Ruby, Go, Rust, C#, NodeJS, Java, and many other languages

Sources: [README.md:8-16](), [include/keystone/keystone.h:56-69]()

## System Architecture

### High-Level Architecture

```mermaid
flowchart TB
    User["User Application"] --> API["Keystone API"]
    API --> Backends["Architecture-specific Backends"]
    Backends --> LLVM["LLVM MC Layer"]
    
    Backends --> X86["X86 Assembly"]
    Backends --> ARM["ARM Assembly"]
    Backends --> ARM64["AArch64 Assembly"]
    Backends --> MIPS["MIPS Assembly"]
    Backends --> RISCV["RISC-V Assembly"]
    Backends --> Other["Other Architectures"]
    
    LLVM --> MCParser["MCParser"]
    LLVM --> MCCodeEmitter["MCCodeEmitter"]
    LLVM --> MCAsmBackend["MCAsmBackend"]
    
    User --> Bindings["Language Bindings"]
    Bindings --> PythonBinding["Python"]
    Bindings --> RustBinding["Rust"]
    Bindings --> CSharpBinding["C#"]
    Bindings --> OtherBindings["Other Languages"]
    
    User --> KSTool["kstool (CLI)"]
```

Sources: [llvm/keystone/ks.cpp:260-525](), [README.md:13-14](), [bindings/README:1-17]()

### Core Components

```mermaid
classDiagram
    class Engine {
        +Architecture arch
        +Mode mode
        +ErrorCode errnum
        +open(arch, mode)
        +close()
        +assemble(code, address)
        +option(type, value)
    }
    
    class ErrorHandler {
        +errno()
        +strerror(code)
    }
    
    class Assembler {
        +MCContext context
        +MCStreamer streamer
        +MCParser parser
        +MCCodeEmitter emitter
    }
    
    class Architecture {
        ARM
        ARM64
        MIPS
        X86
        PPC
        SPARC
        SYSTEMZ
        HEXAGON
        EVM
        RISCV
    }
    
    class Mode {
        LITTLE_ENDIAN
        BIG_ENDIAN
        16bit/32bit/64bit
        ARM/THUMB
    }
    
    Engine -- ErrorHandler
    Engine -- Assembler
    Engine -- Architecture
    Engine -- Mode
```

Sources: [include/keystone/keystone.h:57-99](), [llvm/keystone/ks.cpp:203-256]()

## API Workflow

The following sequence diagram illustrates the typical workflow when using Keystone:

```mermaid
sequenceDiagram
    participant App as Application
    participant KS as Keystone Engine
    participant Backend as Target Backend
    participant LLVM as LLVM Components
    
    App->>KS: ks_open(architecture, mode)
    KS->>KS: Initialize engine
    KS->>Backend: Select target backend
    KS-->>App: Return engine handle
    
    opt Configure Options
        App->>KS: ks_option(handle, option, value)
        KS->>Backend: Apply configuration
    end
    
    App->>KS: ks_asm(handle, assembly, address)
    KS->>Backend: Parse assembly
    Backend->>LLVM: Create MCInst
    Backend->>LLVM: Process MCInst
    LLVM->>Backend: Return encoded bytes
    Backend->>KS: Return machine code
    KS-->>App: Return encoded bytes
    
    App->>KS: ks_free(encoded)
    
    App->>KS: ks_close(handle)
    KS->>KS: Clean up resources
```

Sources: [llvm/keystone/ks.cpp:604-716](), [include/keystone/keystone.h:232-339]()

## Core API Functions

Keystone provides a simple API for assembly operations:

| Function | Purpose | Description |
|----------|---------|------------|
| `ks_version()` | Version information | Returns API version information |
| `ks_arch_supported()` | Capability check | Checks if an architecture is supported |
| `ks_open()` | Initialization | Creates a new Keystone engine instance |
| `ks_option()` | Configuration | Sets options for the engine |
| `ks_asm()` | Assembling | Converts assembly string to machine code |
| `ks_errno()` | Error handling | Gets the last error code |
| `ks_strerror()` | Error handling | Gets a string description of an error |
| `ks_free()` | Memory management | Frees memory allocated by `ks_asm()` |
| `ks_close()` | Cleanup | Closes the Keystone engine instance |

Sources: [include/keystone/keystone.h:218-339](), [llvm/keystone/ks.cpp:28-550]()

## Supported Architectures and Modes

Keystone supports a wide range of architectures and modes:

| Architecture | Modes | Description |
|--------------|-------|-------------|
| ARM | ARM, Thumb, V8 | 32-bit ARM architecture |
| ARM64 (AArch64) | Little-endian | 64-bit ARM architecture |
| MIPS | MIPS32, MIPS64, Big/Little-endian | MIPS architecture |
| X86 | 16-bit, 32-bit, 64-bit | x86 and x86-64 architectures |
| PowerPC | PPC32, PPC64, Big/Little-endian | PowerPC architecture |
| Sparc | Sparc32, Sparc64 | Sparc architecture |
| SystemZ | - | IBM SystemZ architecture |
| Hexagon | - | Qualcomm Hexagon architecture |
| EVM | - | Ethereum Virtual Machine |
| RISC-V | RISCV32, RISCV64 | RISC-V architecture |

Sources: [include/keystone/keystone.h:56-100](), [llvm/keystone/ks.cpp:274-512]()

## Assembly Process

The assembly process in Keystone follows these steps:

```mermaid
flowchart LR
    Start["Input Assembly Code"] --> Parse["Parse Assembly"]
    Parse --> MCInst["Create MCInst Representation"]
    MCInst --> MatchPatterns["Match Instruction Patterns"]
    MatchPatterns --> Encode["Encode to Machine Code"]
    Encode --> ApplyFixups["Apply Fixups/Relocations"]
    ApplyFixups --> End["Final Machine Code"]
```

Sources: [llvm/keystone/ks.cpp:636-641](), [llvm/keystone/ks.cpp:666-679]()

## Error Handling

Keystone provides detailed error reporting for issues encountered during assembly. The error codes are categorized into general errors, assembly parsing errors, and architecture-specific errors:

| Error Category | Description | Error Code Range |
|----------------|-------------|-----------------|
| General errors | API-related errors like invalid parameters | 0-127 |
| Assembly errors | Generic parsing errors | 128-511 |
| Architecture-specific errors | Backend-specific assembly errors | 512+ |

The `ks_errno()` function returns the last error code, while `ks_strerror()` provides a human-readable description of the error.

Sources: [include/keystone/keystone.h:102-160](), [llvm/keystone/ks.cpp:41-148]()

## Language Bindings

Keystone supports numerous programming languages through bindings:

| Language | Maintainer | Location |
|----------|------------|----------|
| Python | Keystone Team | bindings/python |
| Ruby | Sascha Schirra | bindings/ruby |
| Go | Remco Verhoef | bindings/go |
| Rust | Remco Verhoef | bindings/rust |
| Node.js | Ingmar Steen | bindings/nodejs |
| C# | Marco Fornaro | bindings/csharp |
| PowerShell | Ruben Boonen | bindings/powershell |
| Java | Jämes Ménétrey | bindings/java |
| Haskell | Adrian Herrera | bindings/haskell |
| OCaml | Aziem Chawdhary | bindings/ocaml |
| VB6 | David Zimmer | bindings/vb6 |

Sources: [bindings/README:1-17](), [CREDITS.TXT:40-54]()

## Basic Usage Example

Here's a simplified representation of Keystone's usage pattern:

1. Initialize the engine with the target architecture and mode
2. Configure options if needed
3. Assemble the code
4. Process the result (machine code)
5. Free resources
6. Close the engine

For specific code examples and details on API usage, see [API Reference](#2.1) and [Target Architecture Support](#4).

Sources: [include/keystone/keystone.h:232-339]()

---

