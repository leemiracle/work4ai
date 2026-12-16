<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 2 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/codeholder.cpp](asmjit/core/codeholder.cpp)
- [asmjit/core/codeholder.h](asmjit/core/codeholder.h)
- [asmjit/core/globals.h](asmjit/core/globals.h)

</details>



This document describes the fundamental architecture of AsmJit, including the `CodeHolder` (which stores generated code and metadata), the emitter hierarchy (which provides three levels of code generation abstraction), and how these components interact to enable flexible machine code generation. The core architecture serves as the foundation for all code generation in AsmJit.

AsmJit's core consists of three primary subsystems:

1. **CodeHolder** - Central storage for generated code, sections, labels, and relocations.
2. **Emitter Hierarchy** - Three-level abstraction for code generation (Assembler, Builder, Compiler).
3. **Memory Management** - Executable memory allocation and management (covered in detail in [Memory Management](#3)).

This page provides an architectural overview. For detailed information, see the child pages: [Emitter Hierarchy](#2.1), [Code Generation Pipeline](#2.2), [Operand System](#2.3), [Function and Calling Conventions](#2.4), and [Node System](#2.5).

## Core Components Overview

**Core Components Architecture**

```mermaid
graph TB
    subgraph "Code Storage Layer"
        CH["CodeHolder"]
        SEC["Section"]
        CB["CodeBuffer"]
        LE["LabelEntry"]
        RE["RelocEntry"]
        
        CH -->|"contains"| SEC
        SEC -->|"owns"| CB
        CH -->|"manages"| LE
        CH -->|"tracks"| RE
    end
    
    subgraph "Emitter Layer"
        BE["BaseEmitter"]
        BA["BaseAssembler"]
        BB["BaseBuilder"]
        BC["BaseCompiler"]
        
        BE <|-- BA
        BE <|-- BB
        BB <|-- BC
    end
    
    subgraph "Architecture Backends"
        X86A["x86::Assembler"]
        X86C["x86::Compiler"]
        A64A["a64::Assembler"]
        A64C["a64::Compiler"]
        
        BA <|-- X86A
        BC <|-- X86C
        BA <|-- A64A
        BC <|-- A64C
    end
    
    BE -->|"writes to"| CH
    BA -->|"emits to"| CB
    BB -->|"serializes via"| BA
    BC -->|"serializes via"| BA
```

Sources: [asmjit/core.h:53-68](), [asmjit/core/codeholder.h:31-181](), [asmjit/core/codeholder.cpp:123-149]()

AsmJit's architecture separates concerns into distinct layers:

- **Code Storage Layer** (`CodeHolder`) - Manages code sections, buffers, labels, and relocations [asmjit/core/codeholder.h:467-521]().
- **Emitter Layer** (`BaseEmitter` hierarchy) - Provides three abstraction levels for code generation [asmjit/core.h:58-68]().
- **Architecture Backends** - Platform-specific implementations (x86, AArch64) [README.md:20-22]().

## CodeHolder: Central Code Repository

`CodeHolder` is the central repository that stores all code generation artifacts. All emitters write to a `CodeHolder` instance.

**CodeHolder Structure**

```mermaid
classDiagram
    class CodeHolder {
        +Environment _environment
        +Arena _arena
        +ArenaVector~Section*~ _sections
        +ArenaVector~LabelEntry*~ _label_entries
        +ErrorHandler* _error_handler
        +Logger* _logger
        +init(Environment)
        +attach(BaseEmitter*)
        +detach(BaseEmitter*)
        +newLabelId()
        +flatten()
        +relocateToBase(uint64_t)
    }
    
    class Section {
        +uint32_t _section_id
        +SectionFlags _flags
        +char[36] _name
        +CodeBuffer _buffer
        +uint32_t _alignment
        +uint64_t _offset
    }
    
    class CodeBuffer {
        +uint8_t* _data
        +size_t _size
        +size_t _capacity
        +uint32_t _flags
    }
    
    class LabelEntry {
        +uint32_t _section_id
        +uint64_t _offset
        +Fixup* _fixups
    }
    
    CodeHolder "1" *-- "*" Section
    Section "1" *-- "1" CodeBuffer
    CodeHolder "1" *-- "*" LabelEntry
```

Sources: [asmjit/core/codeholder.h:467-600](), [asmjit/core/codeholder.h:201-260](), [asmjit/core/codebuffer.h:18-50](), [asmjit/core/codeholder.cpp:89-111]()

Key responsibilities of `CodeHolder`:

| Component | Description |
|-----------|-------------|
| **Environment** | Target architecture, platform, and ABI information [asmjit/core/codeholder.h:473-473](). |
| **Sections** | Manages multiple code/data sections (e.g., `.text`, `.data`) [asmjit/core/codeholder.h:508-510](). |
| **Labels** | Tracks label definitions and references via `LabelEntry` [asmjit/core/codeholder.h:503-503](). |
| **Relocations** | Handles address fixups for absolute/external references [asmjit/core/codeholder.h:501-501](). |
| **Memory Allocator** | Uses `Arena` for fast allocation of code generation artifacts [asmjit/core/codeholder.h:482-482](). |
| **Error Handling** | Propagates errors through attached `ErrorHandler` [asmjit/core/codeholder.h:479-479](). |
| **Logging** | Optional `Logger` for instruction formatting and debugging [asmjit/core/codeholder.h:478-478](). |

## Emitter Hierarchy

AsmJit provides three levels of code generation abstraction. Each level builds on the previous one, adding functionality while maintaining a common `BaseEmitter` interface.

**Emitter Class Hierarchy**

```mermaid
classDiagram
    BaseEmitter <|-- BaseAssembler
    BaseEmitter <|-- BaseBuilder
    BaseBuilder <|-- BaseCompiler
    
    class BaseEmitter {
        <<abstract>>
        +EmitterType _emitterType
        +CodeHolder* _code
        +Environment _environment
        +emit(InstId, operands...)
        +finalize()
        +onAttach(CodeHolder*)
        +onDetach(CodeHolder*)
    }
    
    class BaseAssembler {
        +Section* _section
        +CodeBuffer* _bufferPtr
        +_emit(InstId, ...)
        Direct emission to CodeBuffer
    }
    
    class BaseBuilder {
        +BaseNode* _firstNode
        +BaseNode* _lastNode
        +BaseNode* _cursor
        +finalize()
        Node-based IR
    }
    
    class BaseCompiler {
        +FuncNode* _func
        +newVirtReg()
        +addFunc()
        Virtual registers & RA
    }
```

Sources: [asmjit/core.h:58-68](), [asmjit/core/codeholder.cpp:133-149](), [asmjit/core/codeholder.h:30-34]()

### Abstraction Levels

| Emitter | Abstraction Level | Key Features |
|---------|-------------------|--------------|
| **BaseAssembler** | Low (Direct) | • Immediate machine code generation [asmjit/core.h:63-63]().<br>• No intermediate representation.<br>• Direct control over encoding. |
| **BaseBuilder** | Medium (IR) | • Node-based intermediate representation [asmjit/core.h:65-66]().<br>• Code can be processed before serialization.<br>• Allows for custom passes. |
| **BaseCompiler** | High (Virtual Registers) | • Built-in register allocation [asmjit/core.h:68-68]().<br>• Function signatures and calling conventions.<br>• Automatic stack management. |

Detailed information on each emitter type is available in [Emitter Hierarchy](#2.1).

## Operands and Instructions

AsmJit uses a type-safe operand system to represent instruction arguments. All operands inherit from the base `Operand` class.

**Operand Type System**

```mermaid
classDiagram
    class Operand {
        +OperandType _type
        +uint32_t _signature
        +union _data
        +isNone()
        +isReg()
        +isMem()
        +isImm()
        +isLabel()
    }
    
    class Reg {
        +RegType _type
        +RegGroup _group
        +uint32_t _id
    }
    
    class BaseMem {
        +uint32_t _baseType
        +uint32_t _baseId
        +uint32_t _indexType
        +uint32_t _indexId
        +int32_t _offset
    }
    
    class Imm {
        +int64_t _value
    }
    
    class Label {
        +uint32_t _id
    }
    
    Operand <|-- Reg
    Operand <|-- BaseMem
    Operand <|-- Imm
    Operand <|-- Label
```

Sources: [asmjit/core/operand.h:36-160](), [asmjit/core/operand.h:200-500]()

### Operand Types

| Operand | Description |
|---------|-------------|
| **Reg** | Register operand (GP, vector, etc.) [asmjit/core/operand.h:525-550](). |
| **BaseMem** | Memory address with base/index/offset [asmjit/core/operand.h:1150-1200](). |
| **Imm** | Immediate integer value [asmjit/core/operand.h:1950-2000](). |
| **Label** | Label reference for jumps/calls [asmjit/core/operand.h:1850-1900](). |

The operand system is architecture-independent at the base level, with platform-specific extensions providing additional functionality. See [Operand System](#2.3) for complete details.

## Code Generation Pipeline

The complete pipeline from user code to executable memory involves multiple stages. See [Code Generation Pipeline](#2.2) for detailed information.

**End-to-End Code Generation Flow**

```mermaid
flowchart LR
    subgraph "User Code"
        U["Application"]
    end
    
    subgraph "Emitter Selection"
        ASM["Assembler<br/>(Direct)"]
        BLD["Builder<br/>(IR)"]
        CMP["Compiler<br/>(VirtReg)"]
    end
    
    subgraph "Code Storage"
        CH["CodeHolder"]
        SEC["Sections"]
        BUF["CodeBuffer"]
    end
    
    subgraph "Memory Management"
        JA["JitAllocator"]
        JR["JitRuntime"]
    end
    
    subgraph "Execution"
        EXEC["Executable<br/>Memory"]
    end
    
    U --> ASM
    U --> BLD
    U --> CMP
    
    ASM -->|"emit()"| BUF
    BLD -->|"serialize()"| ASM
    CMP -->|"serialize()"| ASM
    
    BUF --> SEC
    SEC --> CH
    
    CH -->|"flatten()"| CH
    CH -->|"relocate()"| CH
    CH -->|"add()"| JR
    
    JR --> JA
    JA --> EXEC
    EXEC --> U
```

Sources: [asmjit/core.h:53-72](), [asmjit/core/codeholder.cpp:151-209](), [asmjit/core/codeholder.h:730-800]()

### Pipeline Stages

1. **Emitter Selection** - Choose abstraction level based on needs (Assembler, Builder, or Compiler).
2. **Code Generation** - Emit instructions using the selected emitter's API.
3. **Serialization** - Builder/Compiler serialize their IR to machine code via an Assembler [asmjit/core.h:65-66]().
4. **Code Storage** - Machine code is stored in `CodeBuffer` within `Section` objects managed by `CodeHolder` [asmjit/core/codeholder.cpp:123-132]().
5. **Finalization** - Flatten sections and resolve relocations via `CodeHolder` [asmjit/core/codeholder.h:840-860]().
6. **Memory Allocation** - `JitRuntime` uses `JitAllocator` to allocate executable memory.
7. **Execution** - Generated function is executed by the application.

## Support Infrastructure

### Arena Allocator

`Arena` is a fast bump-pointer allocator used throughout AsmJit for temporary allocations during code generation [asmjit/core/codeholder.h:482-482](). It is used for:
- Node structures in Builder/Compiler.
- Label entries and fixups [asmjit/core/codeholder.cpp:181-194]().
- Temporary data during register allocation.

### Error Handling

All AsmJit functions that can fail return an `Error` code [asmjit/core/globals.h:157-161](). `CodeHolder` can have an `ErrorHandler` attached for centralized error reporting [asmjit/core/codeholder.h:479-479]().

### Logging

`Logger` provides formatted output of generated code, which is crucial for debugging [asmjit/core.h:77-78](). It can be attached to a `CodeHolder` to capture all emission activity [asmjit/core/codeholder.h:478-478]().

Sources: [asmjit/core.h:73-98](), [asmjit/core/globals.h:153-214](), [asmjit/core/codeholder.cpp:151-157]()

---

