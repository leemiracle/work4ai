<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 4 Architecture Backends · fetched 2026-11-17 -->

# Architecture Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [asmjit-testing/tests/asmjit_test_assembler_a64.cpp](asmjit-testing/tests/asmjit_test_assembler_a64.cpp)
- [asmjit/arm/a64assembler.cpp](asmjit/arm/a64assembler.cpp)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)

</details>



AsmJit's architecture backends provide architecture-specific implementations of the core code generation abstractions. Each backend implements support for a particular CPU architecture (X86/X64 or AArch64) by providing instruction encoding, register definitions, and architecture-specific code generation capabilities.

## Overview

Architecture backends in AsmJit implement the core emitter hierarchy (`BaseAssembler`, `BaseBuilder`, `BaseCompiler`) for specific target architectures. The backend system allows AsmJit to support multiple architectures through a consistent interface while accommodating architecture-specific features and constraints.

**Backend Architecture Diagram**

```mermaid
graph TB
    subgraph "Core Abstractions"
        ["BaseEmitter"]
        ["BaseAssembler"]
        ["BaseBuilder"]
        ["BaseCompiler"]
        
        ["BaseEmitter"] --> ["BaseAssembler"]
        ["BaseAssembler"] --> ["BaseBuilder"]
        ["BaseBuilder"] --> ["BaseCompiler"]
    end
    
    subgraph "X86/X64 Backend"
        ["x86::Assembler"]
        ["x86::Builder"]
        ["x86::Compiler"]
        ["x86::InstDB"]
        ["x86::RAPass"]
        
        ["BaseAssembler"] -.implements.-> ["x86::Assembler"]
        ["BaseBuilder"] -.implements.-> ["x86::Builder"]
        ["BaseCompiler"] -.implements.-> ["x86::Compiler"]
        
        ["x86::Assembler"] -->|uses| ["x86::InstDB"]
        ["x86::Builder"] -->|uses| ["x86::InstDB"]
        ["x86::Compiler"] -->|uses| ["x86::InstDB"]
        ["x86::Compiler"] -->|uses| ["x86::RAPass"]
    end
    
    subgraph "AArch64 Backend"
        ["a64::Assembler"]
        ["a64::Builder"]
        ["a64::Compiler"]
        ["a64::InstDB"]
        ["a64::RAPass"]
        
        ["BaseAssembler"] -.implements.-> ["a64::Assembler"]
        ["BaseBuilder"] -.implements.-> ["a64::Builder"]
        ["BaseCompiler"] -.implements.-> ["a64::Compiler"]
        
        ["a64::Assembler"] -->|uses| ["a64::InstDB"]
        ["a64::Builder"] -->|uses| ["a64::InstDB"]
        ["a64::Compiler"] -->|uses| ["a64::InstDB"]
        ["a64::Compiler"] -->|uses| ["a64::RAPass"]
    end
```

Sources: [asmjit/core/emitter.h:284-310](), [asmjit/core/assembler.h:55-75](), [asmjit/core/builder.h:46-60](), [asmjit/core/compiler.h:50-65]()

## Backend Components

Each architecture backend consists of several key components that translate high-level requests into machine-specific bytes.

**Backend Component Structure**

```mermaid
graph TD
    subgraph "Backend Components"
        ["Assembler"]
        ["Builder"]
        ["Compiler"]
        ["InstDB"]
        ["RAPass"]
        ["Operands"]
    end
    
    ["Assembler"] -->|validates with| ["InstDB"]
    ["Assembler"] -->|encodes using| ["InstDB"]
    ["Builder"] -->|serializes to| ["Assembler"]
    ["Compiler"] -->|serializes to| ["Builder"]
    ["Compiler"] -->|uses| ["RAPass"]
    ["RAPass"] -->|queries| ["InstDB"]
    
    ["Assembler"] -->|manipulates| ["Operands"]
    ["Builder"] -->|manipulates| ["Operands"]
    ["Compiler"] -->|manipulates| ["Operands"]
```

| Component | Description |
|-----------|-------------|
| `Assembler` | Direct instruction emission to `CodeBuffer` |
| `Builder` | Node-based intermediate representation |
| `Compiler` | High-level code generation with virtual register allocation |
| `InstDB` | Instruction database with encoding and validation rules |
| `RAPass` | Architecture-specific register allocator implementation |
| `Operands` | Register, memory, and immediate operand definitions |

Sources: [asmjit/core/assembler.cpp:15-40](), [asmjit/core/compiler.cpp:20-45](), [asmjit/core/operand.h:35-100]()

## X86/X64 Backend Overview

The X86/X64 backend is AsmJit's most comprehensive backend, supporting both 32-bit (X86) and 64-bit (X64) code generation. It handles the significant complexity of the x86 ISA, including various encoding prefixes and extensions.

**X86 Backend Features**

| Feature | Description |
|---------|-------------|
| Instruction Set | Support for GP, SSE, AVX, AVX2, AVX-512, FMA, and more |
| Encoding Schemes | Legacy (ModRM/SIB), VEX, EVEX, and XOP |
| Register Types | GP (8/16/32/64-bit), Vector (128/256/512-bit), MM, K, BND, TMM |
| Addressing Modes | Complex (Base + Index * Scale + Displacement) and RIP-relative |

**X86 Instruction Database Organization**

```mermaid
graph TD
    subgraph "Source Data"
        ["db/isa_x86.json"]
    end
    
    subgraph "Table Generator"
        ["tools/tablegen-x86.js"]
    end
    
    subgraph "Generated Tables"
        ["_mainOpcodeTable"]
        ["_altOpcodeTable"]
        ["_instSignatureTable"]
    end
    
    ["db/isa_x86.json"] -->|input| ["tools/tablegen-x86.js"]
    ["tools/tablegen-x86.js"] -->|generates| ["_mainOpcodeTable"]
    ["tools/tablegen-x86.js"] -->|generates| ["_altOpcodeTable"]
    ["tools/tablegen-x86.js"] -->|generates| ["_instSignatureTable"]
```

For detailed information, see [X86/X64 Backend](#4.1).

Sources: [db/isa_x86.json:1-100](), [CMakeLists.txt:72-72]()

## AArch64 Backend Overview

The AArch64 backend provides code generation for ARM's 64-bit architecture. It is characterized by fixed-length 32-bit instruction encoding and a more regular register file compared to x86.

**AArch64 Backend Features**

| Feature | Description |
|---------|-------------|
| Instruction Set | Load/store, arithmetic, SIMD (NEON), and floating-point |
| Encoding Scheme | Fixed 32-bit instruction encoding |
| Register Types | GP (32/64-bit), Vector (8/16/32/64/128-bit), and FP |
| Addressing Modes | Base register, offset, pre/post-indexed, and literal pool |

**AArch64 Instruction Database Organization**

```mermaid
graph TD
    subgraph "Source Data"
        ["db/isa_aarch64.json"]
    end
    
    subgraph "Table Generator"
        ["tools/tablegen.js"]
    end
    
    subgraph "Generated Tables"
        ["_instInfoTable"]
        ["_commonInfoTable"]
    end
    
    ["db/isa_aarch64.json"] -->|input| ["tools/tablegen.js"]
    ["tools/tablegen.js"] -->|generates| ["_instInfoTable"]
    ["tools/tablegen.js"] -->|generates| ["_commonInfoTable"]
```

The AArch64 implementation in `asmjit/arm/a64assembler.cpp` uses utility structures like `SizeOp` to manage the encoding of vector element sizes and scalar vs. vector operations [asmjit/arm/a64assembler.cpp:76-135]().

For detailed information, see [AArch64 Backend](#4.2).

Sources: [db/isa_aarch64.json:1-50](), [asmjit/arm/a64assembler.cpp:18-22](), [CMakeLists.txt:73-73]()

## UniCompiler Overview

UniCompiler provides a unified, cross-platform API that abstracts over X86/X64 and AArch64 backends. It allows users to write architecture-independent code that targets multiple platforms using a single interface.

UniCompiler features:
- Platform-independent instruction set covering common operations.
- Automatic backend selection based on the target architecture.
- Transparent translation to native instructions or sequences.

For detailed information, see [UniCompiler](#4.3).

Sources: [CMakeLists.txt:90-97]()

## Table Generation System

AsmJit uses a sophisticated table generation system to convert human-readable instruction definitions (JSON) into optimized C++ lookup tables used by the Assembler and Compiler.

**Table Generation Pipeline**

```mermaid
graph LR
    subgraph "Input"
        ["db/isa_x86.json"]
        ["db/isa_aarch64.json"]
    end
    
    subgraph "Generators"
        ["tools/tablegen-x86.js"]
        ["tools/tablegen.js"]
    end
    
    subgraph "Output"
        ["x86instdb.cpp"]
        ["a64instdb.cpp"]
    end
    
    ["db/isa_x86.json"] --> ["tools/tablegen-x86.js"]
    ["db/isa_aarch64.json"] --> ["tools/tablegen.js"]
    ["tools/tablegen-x86.js"] --> ["x86instdb.cpp"]
    ["tools/tablegen.js"] --> ["a64instdb.cpp"]
```

The system ensures that instruction metadata, such as CPU feature requirements and read/write effects, are consistently available across the library.

Sources: [db/isa_x86.json:1-10](), [db/isa_aarch64.json:1-10](), [.github/workflows/build.yml:28-31]()

---

