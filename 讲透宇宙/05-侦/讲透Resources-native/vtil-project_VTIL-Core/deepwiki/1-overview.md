<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



VTIL-Core is the foundational framework for the Virtual-machine Translation Intermediate Language (VTIL) Project, an optimizing compiler designed specifically for binary de-obfuscation and de-virtualization. This document provides a comprehensive overview of the core architecture, components, and design principles that underpin the VTIL ecosystem.

Unlike traditional optimizing compilers such as LLVM, VTIL maintains a versatile intermediate representation that preserves native ISA concepts including physical registers, stack semantics, and non-SSA architecture. This design enables seamless lifting from any architecture, including stack machines, while supporting direct emission of native instructions within the IL stream.

For detailed information about specific subsystems, see [Getting Started](#2) for build instructions, [Core Architecture](#3) for IR fundamentals, [Symbolic Execution System](#4) for analysis capabilities, and [Compiler Framework](#6) for optimization components.

## High-Level Architecture

VTIL-Core is organized into four primary layers that build upon each other to provide a complete binary analysis and optimization framework:

```mermaid
graph TB
    subgraph "VTIL-Core Framework"
        subgraph "Foundation Layer"
            COMMON["VTIL-Common<br/>• Cross-platform utilities<br/>• Math & bitwise operations<br/>• I/O and formatting<br/>• Memory management"]
        end
        
        subgraph "Core Architecture Layer"
            ARCH["VTIL-Architecture<br/>• basic_block<br/>• instruction<br/>• routine<br/>• register_desc"]
            SYMEX["VTIL-SymEx<br/>• Symbolic expressions<br/>• Expression simplification<br/>• Directive system"]
        end
        
        subgraph "Optimization Layer"
            COMPILER["VTIL-Compiler<br/>• Optimization passes<br/>• Branch correction<br/>• Dead code elimination<br/>• Virtual machine interface"]
        end
        
        subgraph "External Dependencies"
            CAPSTONE["Capstone<br/>Disassembly Engine"]
            KEYSTONE["Keystone<br/>Assembly Engine"]
        end
    end
    
    COMMON --> ARCH
    COMMON --> SYMEX
    ARCH --> COMPILER
    SYMEX --> COMPILER
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    
    style COMMON fill:#f9f9f9
    style ARCH fill:#f9f9f9
    style SYMEX fill:#f9f9f9
    style COMPILER fill:#f9f9f9
```

**Sources:** [CMakeLists.txt:22-34](), [VTIL-Common/VTIL-Common.vcxproj:79-94](), [README.md:28-34]()

## Core Components

### VTIL-Common: Foundation Services

The foundation layer provides essential cross-platform utilities and services required by all other components. Key capabilities include:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **Architecture Support** | Cross-platform CPU architecture abstractions | `arch/amd64/`, `arch/x86/`, `arch/arm64/` |
| **Mathematical Operations** | Bitwise operations and symbolic math | `math/bitwise.hpp`, `math/operators.hpp` |
| **Memory Management** | Copy-on-write and object pooling | `util/copy_on_write.hpp`, `util/object_pool.hpp` |
| **I/O and Formatting** | Logging, string formatting, file operations | `io/logger.hpp`, `io/formatting.hpp` |
| **Utility Classes** | Container helpers, type traits, threading | `util/range.hpp`, `util/hashable.hpp` |

**Sources:** [VTIL-Common/VTIL-Common.vcxproj:227-289](), [VTIL-Common/includes/vtil/utility:1-32]()

### VTIL-Architecture: Intermediate Representation

The core IR layer defines the fundamental data structures and instruction set for VTIL programs:

```mermaid
graph LR
    subgraph "Control Flow Graph"
        ROUTINE["routine<br/>• Architecture ID<br/>• Entry point<br/>• Path cache"]
        BB1["basic_block<br/>VIP: 0x1000"]
        BB2["basic_block<br/>VIP: 0x2000"]
        BB3["basic_block<br/>VIP: 0x3000"]
    end
    
    subgraph "Instruction Components"
        INST["instruction<br/>• instruction_desc*<br/>• operands vector<br/>• VIP address"]
        IDESC["instruction_desc<br/>• Name & properties<br/>• Operand types<br/>• Memory access info"]
        REG["register_desc<br/>• Bit count/offset<br/>• Physical/Virtual<br/>• Architecture flags"]
    end
    
    ROUTINE ||--o{ BB1
    ROUTINE ||--o{ BB2
    ROUTINE ||--o{ BB3
    BB1 ||--o{ INST
    BB2 ||--o{ INST
    BB3 ||--o{ INST
    INST --> IDESC
    INST --> REG
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:61-283](), [VTIL-Architecture/routine/instruction.hpp:49-137](), [VTIL-Architecture/arch/register_desc.hpp:92-340]()

### VTIL-SymEx: Symbolic Expression Engine

The symbolic execution layer provides expression representation, analysis, and simplification capabilities essential for optimization and deobfuscation.

### VTIL-Compiler: Optimization Framework

The top layer implements optimization passes, virtual machine interfaces, and the overall compilation pipeline for transforming VTIL programs.

## Key Data Structures

The following diagram illustrates the relationship between VTIL's primary data structures and their responsibilities:

```mermaid
graph TD
    subgraph "Program Representation"
        ROUTINE["routine<br/>• architecture_identifier<br/>• explored_blocks<br/>• entry_point"]
        BASIC_BLOCK["basic_block<br/>• entry_vip<br/>• instruction list<br/>• sp_index/sp_offset<br/>• prev/next blocks"]
        INSTRUCTION["instruction<br/>• instruction_desc*<br/>• operands vector<br/>• vip<br/>• sp_context"]
    end
    
    subgraph "Instruction Definition"
        INSTRUCTION_DESC["instruction_desc<br/>• name<br/>• operand_types<br/>• symbolic_operator<br/>• memory_operand_index"]
        OPERAND["operand<br/>• register_desc | immediate_t<br/>• bit_count"]
        REGISTER_DESC["register_desc<br/>• flags<br/>• combined_id<br/>• bit_count/bit_offset"]
    end
    
    ROUTINE ||--o{ BASIC_BLOCK
    BASIC_BLOCK ||--o{ INSTRUCTION
    INSTRUCTION --> INSTRUCTION_DESC
    INSTRUCTION ||--o{ OPERAND
    OPERAND --> REGISTER_DESC
    
    style ROUTINE fill:#f9f9f9
    style BASIC_BLOCK fill:#f9f9f9
    style INSTRUCTION fill:#f9f9f9
```

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:244-276](), [VTIL-Architecture/routine/instruction.hpp:49-78](), [VTIL-Architecture/arch/operands.hpp:40-147](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Instruction Set Architecture

VTIL defines a comprehensive instruction set organized into functional categories:

| Category | Instructions | Example Operations |
|----------|-------------|-------------------|
| **Data/Memory** | `mov`, `movsx`, `str`, `ldd` | Register moves, memory operations |
| **Arithmetic** | `add`, `sub`, `mul`, `div`, `neg` | Mathematical operations |
| **Bitwise** | `and`, `or`, `xor`, `shl`, `shr` | Bit manipulation |
| **Conditional** | `tg`, `te`, `tl`, `ifs` | Comparison and conditional operations |
| **Control Flow** | `jmp`, `js`, `vexit`, `vxcall` | Branching and external calls |
| **Special** | `nop`, `sfence`, `lfence`, `vemit` | Virtual machine and utility operations |

Each instruction is defined by an `instruction_desc` structure that specifies operand types, memory access patterns, and symbolic operators for optimization.

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:41-201]()

## Build System and Dependencies

VTIL-Core uses CMake for cross-platform builds with the following dependency structure:

```mermaid
graph TD
    subgraph "External Dependencies"
        CAPSTONE["Capstone<br/>Disassembly Engine"]
        KEYSTONE["Keystone<br/>Assembly Engine"]
    end
    
    subgraph "Build System"
        CMAKE["CMakeLists.txt<br/>• Cross-platform builds<br/>• Dependency management<br/>• Test integration"]
        CI["GitHub Actions<br/>• Windows/Linux/macOS<br/>• Automated testing"]
    end
    
    subgraph "Project Structure"
        COMMON["VTIL-Common"]
        ARCH["VTIL-Architecture"]
        SYMEX["VTIL-SymEx"]
        COMPILER["VTIL-Compiler"]
        TESTS["VTIL-Tests"]
        INTERFACE["VTIL<br/>Unified Interface"]
    end
    
    CAPSTONE --> COMMON
    KEYSTONE --> COMMON
    COMMON --> ARCH
    COMMON --> SYMEX
    ARCH --> COMPILER
    SYMEX --> COMPILER
    COMMON --> INTERFACE
    ARCH --> INTERFACE
    SYMEX --> INTERFACE
    COMPILER --> INTERFACE
    INTERFACE --> TESTS
    CMAKE --> COMMON
    CMAKE --> ARCH
    CMAKE --> SYMEX
    CMAKE --> COMPILER
    CMAKE --> INTERFACE
    CMAKE --> TESTS
    CI --> CMAKE
```

The build system supports multiple platforms (Windows, Linux, macOS) with both Visual Studio and Ninja generators. Dependencies are managed through CMake's FetchContent for automated retrieval and building.

**Sources:** [CMakeLists.txt:1-42](), [.github/workflows/build.yml:1-43](), [VTIL-Common/VTIL-Common.vcxproj:77-104]()

## Design Principles

VTIL-Core is designed around several key principles that distinguish it from traditional compiler infrastructures:

1. **Architecture Preservation**: Unlike SSA-based IRs, VTIL maintains the concept of physical registers, stack operations, and native instruction semantics
2. **Bidirectional Translation**: Support for both lifting from native code and emitting back to native formats at arbitrary virtual addresses
3. **Versatile Lifting**: Capable of representing any architecture including stack machines and virtualized instruction sets
4. **Optimization Focus**: Built specifically for binary deobfuscation with symbolic execution and expression simplification at its core

These principles enable VTIL to serve as an effective intermediate representation for analyzing and transforming obfuscated binaries while preserving the semantic fidelity required for accurate decompilation and devirtualization.

**Sources:** [README.md:30-34](), [VTIL-Architecture/routine/basic_block.hpp:48-60]()

---

