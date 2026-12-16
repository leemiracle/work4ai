# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)

</details>



AsmJit is a low-latency machine code generation library written in C++. It enables runtime code generation (JIT compilation) by providing infrastructure to assemble machine code at runtime, manage executable memory, and allocate registers automatically. AsmJit supports x86/x64 and AArch64 architectures with a unified API design across backends.

This document introduces AsmJit's core concepts, architectural organization, and primary workflows.

**Sources:** [README.md:1-80](), [asmjit/core.h:30-103]()

## Library Purpose and Scope

AsmJit provides three primary capabilities:

| Capability | Description | Key Classes |
|------------|-------------|-------------|
| **Code Generation** | Emit machine instructions through multiple abstraction levels | `BaseAssembler`, `BaseBuilder`, `BaseCompiler` |
| **Memory Management** | Allocate and manage executable memory with security compliance | `JitRuntime`, `JitAllocator`, `VirtMem` |
| **Code Storage** | Store generated code, relocations, and metadata | `CodeHolder`, `Section`, `CodeBuffer` |

The library is designed for embedding in projects that require dynamic code generation, such as scripting engines, JIT compilers, dynamic instrumentation tools, and performance optimization frameworks.

**Sources:** [README.md:4](), [asmjit/core.h:53-72]()

## System Architecture

The following diagram bridges the natural language concepts of the system to the specific C++ entities found in the codebase.

```mermaid
graph TB
    subgraph User["User API Layer"]
        UserCode["User Code"]
    end
    
    subgraph Emitters["Code Generation (BaseEmitter [asmjit/core/emitter.h])"]
        ASM["BaseAssembler<br/>[asmjit/core/assembler.h]"]
        BLD["BaseBuilder<br/>[asmjit/core/builder.h]"]
        CMP["BaseCompiler<br/>[asmjit/core/compiler.h]"]
    end
    
    subgraph Storage["Code Storage (CodeHolder [asmjit/core/codeholder.h])"]
        CH["CodeHolder"]
        SECT["Section"]
        CB["CodeBuffer"]
    end
    
    subgraph Backends["Architecture Backends"]
        X86["asmjit::x86 namespace<br/>x86::Assembler<br/>x86::Compiler"]
        A64["asmjit::a64 namespace<br/>a64::Assembler<br/>a64::Compiler"]
    end
    
    subgraph Memory["Memory Management"]
        JR["JitRuntime<br/>[asmjit/core/jitruntime.h]"]
        JA["JitAllocator<br/>[asmjit/core/jitallocator.h]"]
        VM["VirtMem<br/>[asmjit/core/virtmem.h]"]
    end
    
    subgraph Support["Support Infrastructure"]
        ARENA["Arena<br/>[asmjit/support/arena.h]"]
    end
    
    UserCode -->|"instantiate"| ASM
    UserCode -->|"instantiate"| BLD
    UserCode -->|"instantiate"| CMP
    
    ASM -->|"writes to"| CH
    BLD -->|"serializes to"| ASM
    CMP -->|"serializes to"| BLD
    
    ASM -.implements.-> X86
    ASM -.implements.-> A64
    
    CH -->|"contains"| SECT
    SECT -->|"contains"| CB
    
    CH -->|"added to"| JR
    JR -->|"uses"| JA
    JA -->|"uses"| VM
    
    JR -.returns.-> UserCode
    
    ARENA -->|"allocates for"| CH
    ARENA -->|"allocates for"| BLD
```

**AsmJit System Components**

This diagram shows the complete system organization from user code to executable memory. The three emitter abstraction levels (`BaseAssembler`, `BaseBuilder`, `BaseCompiler`) provide increasing levels of automation. Architecture-specific backends implement these abstractions for x86/x64 and AArch64. Generated code flows through `CodeHolder` to `JitRuntime`, which manages executable memory using `JitAllocator` and `VirtMem`.

**Sources:** [README.md:13-30](), [asmjit/core.h:53-72](), [asmjit/core.h:105-115]()

## Code Generation Abstraction Levels

AsmJit provides three emitter types with different trade-offs between control and convenience:

```mermaid
graph LR
    subgraph Levels["Abstraction Levels (asmjit/core/)"]
        direction TB
        L1["BaseAssembler<br/>Direct encoding"]
        L2["BaseBuilder<br/>Node-based IR"]
        L3["BaseCompiler<br/>Register allocation"]
        
        L1 -->|"parent of"| L2
        L2 -->|"parent of"| L3
    end
    
    subgraph X86Impl["x86 Implementation (asmjit/x86/)"]
        X86A["x86::Assembler"]
        X86B["x86::Builder"]
        X86C["x86::Compiler"]
        
        X86A -->|"parent of"| X86B
        X86B -->|"parent of"| X86C
    end
    
    subgraph A64Impl["AArch64 Implementation (asmjit/a64/)"]
        A64A["a64::Assembler"]
        A64B["a64::Builder"]
        A64C["a64::Compiler"]
        
        A64A -->|"parent of"| A64B
        A64B -->|"parent of"| A64C
    end
    
    L1 -.implements.-> X86A
    L2 -.implements.-> X86B
    L3 -.implements.-> X86C
    
    L1 -.implements.-> A64A
    L2 -.implements.-> A64B
    L3 -.implements.-> A64C
```

**Emitter Inheritance Hierarchy**

Each abstraction level builds on the previous one. `BaseAssembler` emits instructions directly to `CodeBuffer`. `BaseBuilder` adds a node-based intermediate representation allowing instruction reordering and optimization passes. `BaseCompiler` extends `BaseBuilder` with virtual register allocation and automatic register spilling.

**Sources:** [asmjit/core.h:53-72](), [README.md:16-23]()

## Core Code Entities

### Primary Classes by Function

| Function | Class | Header File | Purpose |
|----------|-------|-------------|---------|
| **Code Storage** | `CodeHolder` | `asmjit/core/codeholder.h` | Stores code, labels, relocations, and sections |
| **Direct Emission** | `BaseAssembler` | `asmjit/core/assembler.h` | Encodes instructions directly to buffer |
| **IR Emission** | `BaseBuilder` | `asmjit/core/builder.h` | Builds instruction node graph |
| **Compiled Emission** | `BaseCompiler` | `asmjit/core/compiler.h` | Provides register allocation |
| **JIT Execution** | `JitRuntime` | `asmjit/core/jitruntime.h` | Manages executable code lifecycle |
| **Page Allocation** | `JitAllocator` | `asmjit/core/jitallocator.h` | Allocates executable memory pages |
| **OS Abstraction** | `VirtMem` | `asmjit/core/virtmem.h` | Platform-specific memory operations |
| **Memory Arena** | `Arena` | `asmjit/support/arena.h` | Fast bump-pointer allocator |

**Sources:** [asmjit/core.h:53-72](), [README.md:16-23]()

### Architecture Backend Organization

```mermaid
graph TB
    subgraph Core["Core (asmjit/core/)"]
        BE["BaseEmitter"]
        BA["BaseAssembler"]
        BB["BaseBuilder"]
        BC["BaseCompiler"]
    end
    
    subgraph X86["x86 Backend (asmjit/x86/)"]
        X86ASM["x86::Assembler"]
        X86BLD["x86::Builder"]
        X86CMP["x86::Compiler"]
        X86DB["x86::InstDB"]
    end
    
    subgraph A64["a64 Backend (asmjit/a64/)"]
        A64ASM["a64::Assembler"]
        A64BLD["a64::Builder"]
        A64CMP["a64::Compiler"]
        A64DB["a64::InstDB"]
    end
    
    BE --> BA --> BB --> BC
    
    BA -.implements.-> X86ASM
    BB -.implements.-> X86BLD
    BC -.implements.-> X86CMP
    
    BA -.implements.-> A64ASM
    BB -.implements.-> A64BLD
    BC -.implements.-> A64CMP
```

**Backend Implementation Structure**

Both x86/x64 and AArch64 backends follow identical architectural patterns. Each implements the three emitter levels and includes an instruction database (`InstDB`) with encoding information.

**Sources:** [README.md:16-23](), [asmjit/core.h:34-37]()

## Code Generation Workflow

The typical workflow for generating executable code with AsmJit follows this sequence:

```mermaid
graph TD
    Start["Application Start"]
    
    Init["Initialize JitRuntime<br/>(asmjit/core/jitruntime.h)"]
    
    CreateCode["Create CodeHolder<br/>(asmjit/core/codeholder.h)"]
    
    CreateEmitter["Create Emitter<br/>(e.g., x86::Compiler)"]
    
    GenCode["Generate Code<br/>(emit instructions)"]
    
    AddRuntime["Add to Runtime<br/>JitRuntime::add()"]
    
    Execute["Execute Code<br/>(call function pointer)"]
    
    Release["Release Memory<br/>JitRuntime::release()"]
    
    Start --> Init
    Init --> CreateCode
    CreateCode --> CreateEmitter
    CreateEmitter --> GenCode
    GenCode --> AddRuntime
    AddRuntime --> Execute
    Execute --> Release
```

**Typical Code Generation Sequence**

This flow represents the most common usage pattern. `JitRuntime` provides both the execution environment and memory management. `CodeHolder` stores generated code and metadata. After code generation, `JitRuntime::add()` copies code to executable memory and returns a function pointer.

**Sources:** [asmjit/core.h:53-72](), [CONTRIBUTING.md:7-9]()

## Memory Management Architecture

AsmJit's memory management system has three layers providing increasing abstraction:

```mermaid
graph TB
    subgraph OSLayer["OS Abstraction (VirtMem)"]
        VM["VirtMem namespace<br/>[asmjit/core/virtmem.h]"]
    end
    
    subgraph AllocLayer["Page Allocation (JitAllocator)"]
        JA["JitAllocator<br/>[asmjit/core/jitallocator.h]"]
    end
    
    subgraph RuntimeLayer["Runtime Interface (JitRuntime)"]
        JR["JitRuntime<br/>[asmjit/core/jitruntime.h]"]
    end
    
    VM -->|"used by"| JA
    JA -->|"used by"| JR
    
    JR -.returns.-> USER["Function Pointer"]
```

**Three-Layer Memory Management**

`VirtMem` provides OS-specific virtual memory operations (like `mmap` or `VirtualAlloc`). `JitAllocator` implements malloc-like allocation with page management and dual mapping for W^X security. `JitRuntime` provides the high-level interface for code lifecycle management.

**Sources:** [README.md:18-19](), [asmjit/core.h:105-115]()

## Build and Integration

AsmJit supports multiple integration modes:

- **Static**: Define `ASMJIT_STATIC` and include the source in your project.
- **Shared**: Build as a dynamic library.
- **Embed**: Include the `src` directory directly in your project.

### Required Compiler Support

| Requirement | Value |
|----------|-----------------|
| **C++ Standard** | C++17 |
| **GCC** | 9+ |
| **Clang** | 14+ |
| **MSVC** | VS 2019+ (implied by C++17) |

**Sources:** [asmjit/core.h:110-134]()

---

# Page: Core Architecture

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

# Page: Emitter Hierarchy

# Emitter Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/assembler.cpp](asmjit/core/assembler.cpp)
- [asmjit/core/emitterutils_p.h](asmjit/core/emitterutils_p.h)

</details>



AsmJit provides a three-level emitter abstraction hierarchy that offers different levels of control and automation during code generation. The hierarchy progresses from low-level direct emission to high-level automatic register allocation, allowing users to choose the appropriate abstraction level for their use case.

## Overview of Emitter Levels

The emitter hierarchy consists of three main abstraction levels, each inheriting from the previous:

1. **BaseAssembler** - Direct instruction emission with low-level control.
2. **BaseBuilder** - Node-based intermediate representation with post-processing capabilities.
3. **BaseCompiler** - High-level interface with automatic register allocation.

### Emitter Inheritance Structure

```mermaid
graph TB
    BaseEmitter["BaseEmitter<br/>(Abstract Interface)"]
    BaseAssembler["BaseAssembler<br/>(Direct Emission)"]
    BaseBuilder["BaseBuilder<br/>(Node-based IR)"]
    BaseCompiler["BaseCompiler<br/>(Register Allocation)"]
    
    BaseEmitter -->|"inherits"| BaseAssembler
    BaseAssembler -->|"inherits"| BaseBuilder
    BaseBuilder -->|"inherits"| BaseCompiler
    
    x86Asm["x86::Assembler"]
    x86Build["x86::Builder"]
    x86Comp["x86::Compiler"]
    
    a64Asm["a64::Assembler"]
    a64Build["a64::Builder"]
    a64Comp["a64::Compiler"]
    
    BaseAssembler -.->|"implements"| x86Asm
    BaseBuilder -.->|"implements"| x86Build
    BaseCompiler -.->|"implements"| x86Comp
    
    BaseAssembler -.->|"implements"| a64Asm
    BaseBuilder -.->|"implements"| a64Build
    BaseCompiler -.->|"implements"| a64Comp
```

Sources: [asmjit/core.h:58-68](), [asmjit/core.h:34-49](), [README.md:18-23]()

## BaseEmitter - The Abstract Interface

`BaseEmitter` is the abstract base class that defines the common interface for all code emitters in AsmJit. It provides the foundation for instruction emission but does not implement any actual code generation itself.

### Core Functionality

| Method Category | Description |
|----------------|-------------|
| `emit()` | Emits an instruction with operands. |
| `new_label()` | Creates a new label. |
| `bind()` | Binds a label to the current position. |
| `section()` | Manages code sections. |
| `comment()` | Adds comments for logging. |
| `embed()` | Embeds data directly into the code. |

### Key Properties

All emitters maintain references to:
- `CodeHolder` - Storage for generated code and metadata.
- `Logger` - Optional logger for debugging.
- `ErrorHandler` - Handler for error reporting.
- `DiagnosticOptions` - Validation and diagnostic settings.

Sources: [asmjit/core.h:54-68](), [asmjit/core.h:73-97]()

## BaseAssembler - Direct Emission

`BaseAssembler` is the first concrete emitter implementation that writes machine code directly into a `CodeBuffer`. It provides the lowest-level abstraction with maximum control over the generated code.

### Characteristics of BaseAssembler

| Feature | Description |
|---------|-------------|
| **Emission Model** | Direct encoding to binary. |
| **Code Storage** | Writes to `CodeBuffer` immediately. |
| **Control Flow** | Labels resolved during or after emission. |
| **Performance** | Fastest emission, minimal overhead. |
| **Flexibility** | Cannot modify code after emission. |

### Direct Emission Flow

```mermaid
flowchart LR
    UserCode["User Code"]
    Assembler["BaseAssembler"]
    CodeWriter["CodeWriter"]
    Buffer["CodeBuffer"]
    Memory["Executable Memory"]
    
    UserCode -->|"mov(rax, rbx)"| Assembler
    Assembler -->|"ensure_space()"| CodeWriter
    CodeWriter -->|"emit_data()"| Buffer
    Buffer -->|"relocate & copy"| Memory
    
    subgraph "Direct Serialization"
        CodeWriter
        Buffer
    end
```

### Key Methods and Data Flow

- `set_offset(size_t offset)` - Sets the current relative offset within the section [asmjit/core/assembler.cpp:28-40]().
- `section(Section* section)` - Switches the current section for emission [asmjit/core/assembler.cpp:56-72]().
- `bind(const Label& label)` - Binds a label to the current offset and section [asmjit/core/assembler.cpp:107-126]().
- `embed(const void* data, size_t data_size)` - Directly writes raw data into the buffer using `CodeWriter` [asmjit/core/assembler.cpp:131-156]().
- `embed_const_pool(const Label& label, const ConstPool& pool)` - Aligns and binds a constant pool to a label [asmjit/core/assembler.cpp:214-255]().

### Internal Utilities

The `EmitterUtils` namespace provides internal helpers for calculating operand counts from arguments and logging instruction emission status [asmjit/core/emitterutils_p.h:24-99]().

Sources: [asmjit/core/assembler.cpp:20-255](), [asmjit/core/emitterutils_p.h:24-99]()

## BaseBuilder - Node-Based Representation

`BaseBuilder` extends `BaseAssembler` with an intermediate representation based on nodes. Instead of directly emitting machine code, it constructs a linked list of `BaseNode` objects that can be inspected, modified, removed, or reordered before final serialization.

### Characteristics of BaseBuilder

| Feature | Description |
|---------|-------------|
| **Emission Model** | Creates node-based IR. |
| **Code Storage** | Maintains linked list of `BaseNode` objects. |
| **Control Flow** | Full control flow analysis possible. |
| **Performance** | Slower than Assembler, faster than Compiler. |
| **Flexibility** | Can modify, reorder, and analyze code. |

### Node-Based Emission Flow

```mermaid
flowchart TB
    UserCode["User Code"]
    Builder["BaseBuilder"]
    CreateNode["Create Node"]
    NodeList["Node List<br/>(InstNode, LabelNode, etc.)"]
    Pass["Pass System<br/>(Optional Processing)"]
    Serialize["Serialize to Assembler"]
    Buffer["CodeBuffer"]
    
    UserCode -->|"mov(rax, rbx)"| Builder
    Builder -->|"create InstNode"| CreateNode
    CreateNode -->|"append"| NodeList
    NodeList -->|"process"| Pass
    Pass -->|"serialize"| Serialize
    Serialize -->|"emit bytes"| Buffer
    
    subgraph "Intermediate Representation"
        CreateNode
        NodeList
        Pass
    end
```

Sources: [asmjit/core.h:65-67](), [README.md:18-22]()

## BaseCompiler - High-Level with Register Allocation

`BaseCompiler` extends `BaseBuilder` with high-level code generation features, most notably automatic register allocation. It introduces the concept of virtual registers that are mapped to physical registers by the register allocator.

### Characteristics of BaseCompiler

| Feature | Description |
|---------|-------------|
| **Emission Model** | Virtual register-based. |
| **Code Storage** | Node list with liveness analysis. |
| **Control Flow** | Full CFG construction and analysis. |
| **Performance** | Slowest emission, but generates optimized code. |
| **Flexibility** | Automatic register allocation and spilling. |

### Compiler Emission Flow

```mermaid
flowchart TB
    UserCode["User Code"]
    Compiler["BaseCompiler"]
    VirtRegs["Virtual Registers"]
    FuncNode["FuncNode Creation"]
    NodeList["Node List"]
    RAPass["Register Allocator Pass<br/>(RAPass)"]
    PhysRegs["Physical Registers"]
    Serialize["Serialize to Assembler"]
    
    UserCode -->|"new_gp32(), new_vec128()"| Compiler
    Compiler -->|"create virtual regs"| VirtRegs
    VirtRegs -->|"emit instructions"| NodeList
    UserCode -->|"add_func() / end_func()"| FuncNode
    FuncNode -->|"defines scope"| NodeList
    NodeList -->|"finalize()"| RAPass
    RAPass -->|"allocate"| PhysRegs
    PhysRegs -->|"rewrite & serialize"| Serialize
    
    subgraph "High-Level Abstraction"
        VirtRegs
        FuncNode
        RAPass
    end
```

### Virtual Register System

The Compiler allows creation of unlimited virtual registers that are automatically assigned to physical registers. Users are encouraged to use diagnostic options like `DiagnosticOptions::kRAAnnotate` to debug register allocation behavior [asmjit/core.h:85-88]().

### Function Management

The Compiler introduces function-level abstractions:
- `FuncNode` - Provides insight into how a function is stored in the node-list and handled by the compiler [asmjit/core.h:70-72]().
- Function definition scope is typically bounded by `add_func()` and `end_func()`.

Sources: [asmjit/core.h:68-72](), [asmjit/core.h:85-88](), [README.md:18-22]()

---

# Page: Code Generation Pipeline

# Code Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/codeholder.cpp](asmjit/core/codeholder.cpp)
- [asmjit/core/codeholder.h](asmjit/core/codeholder.h)

</details>



The Code Generation Pipeline in AsmJit describes the complete flow from user code through various emitter abstractions to executable machine code. AsmJit provides three levels of code generation abstraction, each building upon the lower levels, allowing users to choose the appropriate trade-off between control and convenience.

## Pipeline Overview

AsmJit's code generation pipeline consists of multiple stages that transform high-level instructions into executable machine code. The pipeline supports three emitter types with increasing levels of abstraction, all eventually flowing through a common path to produce executable code.

**Complete Code Generation to Execution Pipeline**

```mermaid
graph TB
    User["User Code"]
    
    subgraph Emitter_Layer ["Emitter Layer - 3 Abstraction Levels"]
        ASM["BaseAssembler<br/>Direct encoding"]
        BUILD["BaseBuilder<br/>Node-based IR"]
        COMP["BaseCompiler<br/>Virtual registers"]
    end
    
    subgraph Architecture_Implementations ["Architecture Implementations"]
        X86A["x86::Assembler"]
        X86B["x86::Builder"]
        X86C["x86::Compiler"]
        A64A["a64::Assembler"]
        A64B["a64::Builder"]
        A64C["a64::Compiler"]
    end
    
    subgraph Code_Storage ["Code Storage"]
        CODE["CodeHolder"]
        BUF["CodeBuffer"]
        SEC["Section"]
    end
    
    subgraph Memory_Management ["Memory Management"]
        JR["JitRuntime"]
        JA["JitAllocator"]
    end
    
    EXEC["Executable Memory"]
    
    User -->|"Low-level"| ASM
    User -->|"Medium-level"| BUILD
    User -->|"High-level"| COMP
    
    COMP -->|"inherits"| BUILD
    BUILD -->|"inherits"| ASM
    
    ASM -->|"x86"| X86A
    BUILD -->|"x86"| X86B
    COMP -->|"x86"| X86C
    
    ASM -->|"AArch64"| A64A
    BUILD -->|"AArch64"| A64B
    COMP -->|"AArch64"| A64C
    
    X86A -->|"writes"| BUF
    X86B -->|"serializes via"| X86A
    X86C -->|"serializes via"| X86B
    
    A64A -->|"writes"| BUF
    A64B -->|"serializes via"| A64A
    A64C -->|"serializes via"| A64B
    
    BUF -->|"stored in"| SEC
    SEC -->|"managed by"| CODE
    CODE -->|"added to"| JR
    JR -->|"uses"| JA
    JA -->|"allocates"| EXEC
    
    EXEC -.->|"function pointer"| User
```

Sources: [asmjit/core.h:53-69](), [asmjit/core.h:105-116](), [README.md:16-23]()

## Emitter Abstraction Levels

AsmJit provides three levels of code generation abstraction, each inheriting from the previous level and adding more functionality. Users can choose the level that best fits their needs.

**Emitter Hierarchy**

```mermaid
graph TB
    BaseEmitter["BaseEmitter<br/>Abstract interface"]
    
    BaseAssembler["BaseAssembler<br/>Direct instruction encoding"]
    BaseBuilder["BaseBuilder<br/>Node-based IR"]
    BaseCompiler["BaseCompiler<br/>Virtual registers + RA"]
    
    subgraph X86_Implementations ["X86 Implementations"]
        X86Asm["x86::Assembler"]
        X86Build["x86::Builder"]
        X86Comp["x86::Compiler"]
    end
    
    subgraph AArch64_Implementations ["AArch64 Implementations"]
        A64Asm["a64::Assembler"]
        A64Build["a64::Builder"]
        A64Comp["a64::Compiler"]
    end
    
    BaseEmitter -->|"inherits"| BaseAssembler
    BaseAssembler -->|"inherits"| BaseBuilder
    BaseBuilder -->|"inherits"| BaseCompiler
    
    BaseAssembler -.->|"implements"| X86Asm
    BaseBuilder -.->|"implements"| X86Build
    BaseCompiler -.->|"implements"| X86Comp
    
    BaseAssembler -.->|"implements"| A64Asm
    BaseBuilder -.->|"implements"| A64Build
    BaseCompiler -.->|"implements"| A64Comp
```

Sources: [asmjit/core.h:58-69](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:25-31]()

### BaseAssembler - Direct Encoding

`BaseAssembler` provides direct machine code generation. It is the lowest-level emitter, offering maximum control with minimal overhead. Instructions are encoded immediately into the `CodeBuffer` associated with the current section.

**Characteristics:**
- Direct encoding to `CodeBuffer`.
- No intermediate representation (IR).
- Minimal memory overhead during generation.
- Instructions are emitted in the order they are called.
- Labels are resolved during emission or via a fixup chain if they are forward-references.

Sources: [asmjit/core.h:63-64](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:43-46]()

### BaseBuilder - Node-Based IR

`BaseBuilder` provides intermediate code generation using a node-based representation. This allows the code to be processed, reordered, or modified before it is serialized to a `BaseAssembler`.

**Characteristics:**
- Node-based intermediate representation (IR).
- Supports post-processing passes.
- Instructions can be modified, removed, or reordered.
- Serializes to an `Assembler` for final machine code encoding.

**Key Node Types:**
- `InstNode`: Represents a machine instruction with operands.
- `LabelNode`: Represents a label binding point.
- `FuncNode`: Represents a function definition from the Compiler perspective.

Sources: [asmjit/core.h:65-66](), [asmjit/core.h:69-72](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:48-52]()

### BaseCompiler - Virtual Registers

`BaseCompiler` is the highest-level emitter. It builds upon the `BaseBuilder` infrastructure but adds support for virtual registers and automatic register allocation (RA).

**Characteristics:**
- Inherits node-based IR from `BaseBuilder`.
- Unlimited virtual registers.
- Built-in register allocator maps virtual registers to physical ones.
- Automatic handling of function prologues, epilogues, and stack frames.

Sources: [asmjit/core.h:68-69](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:54-59]()

## CodeHolder - Central Code Storage

`CodeHolder` is the central class that holds the generated code. it manages code buffers, sections, labels, symbols, and relocation information.

**CodeHolder Structure and Data Flow**

```mermaid
graph TD
    CH["CodeHolder"]
    
    subgraph Storage ["Internal Storage"]
        ARENA["Support::Arena<br/>Internal Memory"]
        SECS["_sections<br/>Vector of Section*"]
        LABELS["_label_entries<br/>Vector of LabelEntry"]
        RELOCS["_relocations<br/>Vector of RelocEntry"]
    end
    
    subgraph BuiltIn_Sections ["Built-in Sections"]
        TEXT[".text<br/>_text_section"]
        ADDR[".addrtab<br/>_address_table_section"]
    end
    
    CH --> ARENA
    CH --> SECS
    CH --> LABELS
    CH --> RELOCS
    
    SECS --> TEXT
    SECS --> ADDR
    
    TEXT --> BUF["CodeBuffer<br/>Raw Bytes"]
```

Sources: [asmjit/core/codeholder.h:31-34](), [asmjit/core/codeholder.cpp:123-131](), [asmjit/core/codeholder.cpp:175-194]()

### Section Management
`CodeHolder` organizes code into sections. The `.text` section is built-in and created by default.
- `Section`: Contains a `CodeBuffer` for the raw bytes and metadata like alignment and flags (e.g., `SectionFlags::kExecutable`).
- `CodeBuffer`: A simple container for the binary data.

Sources: [asmjit/core/codeholder.h:165-181](), [asmjit/core/codeholder.cpp:89-105](), [asmjit/core/codeholder.cpp:123-131]()

### Label and Fixup System
Labels are managed via `LabelEntry`. If a label is referenced before it is bound (a forward jump), AsmJit creates a `Fixup`.
- `Fixup`: Stores information about an unresolved label reference that needs to be "patched" once the label's address is known.
- `ResolveFixupIterator`: An internal utility used by `CodeHolder` to traverse and resolve these pending patches.

Sources: [asmjit/core/codeholder.h:137-149](), [asmjit/core/codeholder.cpp:37-71]()

## Serialization and Execution Flow

The transformation from emitter calls to executable memory follows a structured path.

**The Serialization Flow**

```mermaid
graph LR
    subgraph Emitters ["Emitter Level"]
        COMP["cc.mov(vReg, 0)"]
        BUILD["builder.mov(eax, 0)"]
        ASM["a.mov(eax, 0)"]
    end
    
    subgraph Processing ["Finalization & Serialization"]
        RA["Register Allocation<br/>(Compiler Only)"]
        FIN["finalize()"]
        SER["serialize()"]
    end
    
    subgraph Encoding ["Binary Encoding"]
        ENC["Instruction Encoder"]
        WRITE["CodeWriter"]
    end
    
    COMP --> RA
    RA --> FIN
    FIN --> SER
    BUILD --> SER
    SER --> ASM
    ASM --> ENC
    ENC --> WRITE
    WRITE -->|"Append Bytes"| CB["CodeBuffer"]
```

Sources: [asmjit/core.h:53-69](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:25-36]()

### Moving to Executable Memory
Once the `CodeHolder` contains the finalized machine code, it must be moved to memory with execution permissions. This is typically handled by `JitRuntime`.

1. **Initialization**: `CodeHolder::init()` is called with the environment of the target runtime.
2. **Allocation**: `JitRuntime` uses `JitAllocator` to request a block of memory.
3. **Relocation**: If the code contains absolute addresses, `CodeHolder` performs relocation to the target base address.
4. **Copying**: The code is copied from `CodeHolder`'s internal buffers to the allocated executable memory.

Sources: [asmjit/core/codeholder.cpp:151-157](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:76-92](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:158-173]()

## Summary Table of Pipeline Components

| Component | Responsibility | Scope |
| :--- | :--- | :--- |
| `CodeHolder` | Manages buffers, sections, labels, and relocations. | Data Container |
| `BaseEmitter` | Abstract interface for all emitters. | Interface |
| `BaseAssembler` | Encodes instructions directly to binary. | Low-level |
| `BaseBuilder` | Manages instructions as a linked-list of nodes. | Mid-level (IR) |
| `BaseCompiler` | Manages virtual registers and register allocation. | High-level |
| `JitRuntime` | Handles the lifecycle of JIT-ed code in memory. | Runtime |

Sources: [asmjit/core.h:53-72](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:20-37]()

---

# Page: Operand System

# Operand System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/globals.h](asmjit/core/globals.h)
- [asmjit/x86/x86operand.cpp](asmjit/x86/x86operand.cpp)
- [asmjit/x86/x86operand.h](asmjit/x86/x86operand.h)

</details>



## Purpose and Scope

The Operand System defines the data structures and APIs used to represent instruction operands in AsmJit. An operand is any value that can be used with an instruction, such as a register, memory address, immediate value, or label. This system provides a unified 16-byte representation for all operand types, enabling type-safe construction, manipulation, and validation of operands across different architectures.

This page covers operand types, properties, construction, and manipulation. For information about how operands are used in code generation, see [Code Generation Pipeline](#2.2). For architecture-specific instruction encoding details, see [Architecture Backends](#4).

## Operand Class Hierarchy

AsmJit's operand system is built around a small, fixed-size data structure that can represent any operand type. All operands inherit from the base `Operand` class and maintain a consistent 16-byte size regardless of type.

```mermaid
classDiagram
    class Operand {
        +OperandType type()
        +bool isNone()
        +bool isReg()
        +bool isMem()
        +bool isImm()
        +bool isLabel()
    }
    
    class Reg {
        +RegType regType()
        +RegGroup regGroup()
        +uint32_t size()
        +uint32_t id()
        +bool isPhysReg()
        +bool isVirtReg()
    }
    
    class UniGp {
        +isGp8()
        +isGp16()
        +isGp32()
        +isGp64()
    }
    
    class UniVec {
        +isVec8()
        +isVec16()
        +isVec32()
        +isVec64()
        +isVec128()
        +isVec256()
        +isVec512()
    }
    
    class BaseMem {
        +bool hasBase()
        +bool hasIndex()
        +uint32_t size()
        +int64_t offset()
        +setBase()
        +setIndex()
        +addOffset()
    }
    
    class Imm {
        +int64_t value()
        +valueAs~T~()
        +setValue()
    }
    
    class Label {
        +uint32_t id()
        +bool isValid()
    }
    
    Operand <|-- Reg
    Operand <|-- BaseMem
    Operand <|-- Imm
    Operand <|-- Label
    
    Reg <|-- UniGp
    Reg <|-- UniVec
    
    UniGp <|-- x86_Gp["x86::Gp"]
    UniGp <|-- a64_Gp["a64::Gp"]
    
    UniVec <|-- x86_Vec["x86::Vec"]
    UniVec <|-- a64_Vec["a64::Vec"]
    
    BaseMem <|-- x86_Mem["x86::Mem"]
    BaseMem <|-- a64_Mem["a64::Mem"]
    
    Reg <|-- x86_Mm["x86::Mm"]
    Reg <|-- x86_KReg["x86::KReg"]
    Reg <|-- x86_Tmm["x86::Tmm"]
```

**Sources:** [asmjit/core.h:53-72](), [asmjit/x86/x86operand.h:42-131](), [asmjit/x86/x86operand.h:143-200]()

## Operand Type System

Each operand has a type that determines its interpretation and valid operations. The type system is hierarchical, with base types and architecture-specific subtypes.

### Operand Types

| OperandType | Description | Size | Contains |
|-------------|-------------|------|----------|
| `kNone` | No operand / default constructed | 16 bytes | All zeros |
| `kReg` | Register operand | 16 bytes | RegType, RegGroup, size, id |
| `kMem` | Memory address | 16 bytes | Base reg, index reg, offset, flags |
| `kImm` | Immediate value | 16 bytes | 64-bit integer value |
| `kLabel` | Label reference | 16 bytes | Label id |

### Register Types and Groups

Registers are organized into types (specific sizes) and groups (families of related registers).

```mermaid
graph TB
    subgraph "Register Groups"
        GP["RegGroup::kGp<br/>General Purpose"]
        VEC["RegGroup::kVec<br/>Vector/SIMD"]
        MASK["RegGroup::kMask<br/>Mask Registers"]
        X86_MM["RegGroup::kX86_MM<br/>X86 MMX"]
        X86_ST["RegGroup::kX86_St<br/>X86 FPU"]
    end
    
    subgraph "GP Register Types"
        GP8["RegType::kGp8Lo<br/>8-bit low"]
        GP8HI["RegType::kGp8Hi<br/>8-bit high (x86)"]
        GP16["RegType::kGp16<br/>16-bit"]
        GP32["RegType::kGp32<br/>32-bit"]
        GP64["RegType::kGp64<br/>64-bit"]
    end
    
    subgraph "Vector Register Types"
        VEC128["RegType::kVec128<br/>128-bit (XMM/NEON)"]
        VEC256["RegType::kVec256<br/>256-bit (YMM)"]
        VEC512["RegType::kVec512<br/>512-bit (ZMM)"]
    end
    
    GP --> GP8
    GP --> GP8HI
    GP --> GP16
    GP --> GP32
    GP --> GP64
    
    VEC --> VEC128
    VEC --> VEC256
    VEC --> VEC512
```

**Sources:** [asmjit/x86/x86operand.cpp:71-122](), [asmjit/x86/x86operand.h:51-68]()

## Register Operands

Register operands represent CPU registers. AsmJit provides both physical registers (with fixed hardware IDs) and virtual registers (allocated by the compiler).

### Register Properties

Every register operand contains properties such as `RegType`, `RegGroup`, and a unique identifier.

| Property | Description | X86 Examples |
|----------|-------------|--------------|
| `reg_type()` | Specific register type | `RegType::kGp32`, `RegType::kVec128` |
| `reg_group()` | Register family | `RegGroup::kGp`, `RegGroup::kVec` |
| `size()` | Size in bytes | `eax` (4), `rax` (8), `xmm0` (16) |
| `id()` | Physical or virtual ID | `kIdAx` (0), `kIdCx` (1) |

### Physical vs Virtual Registers

```mermaid
graph LR
    subgraph "Physical Registers"
        PHYS["id < 256<br/>Maps directly to hardware"]
        X86_EAX["x86::eax (id=0)"]
        X86_EBX["x86::ebx (id=3)"]
    end
    
    subgraph "Virtual Registers"
        VIRT["id >= 256<br/>Allocated by Compiler"]
        VIRT_GP["newGp() -> id=256"]
    end
    
    PHYS --> X86_EAX
    PHYS --> X86_EBX
    VIRT --> VIRT_GP
```

### Architecture Abstraction

AsmJit provides platform-independent base classes for common register types:

- **`UniGp`**: Universal general-purpose register base.
- **`UniVec`**: Universal vector register base.

**Example register construction (X86):**

```cpp
// Static constructors
x86::Gp eax = x86::Gp::make_r32(x86::Gp::kIdAx); // Physical EAX
x86::Gp r8  = x86::Gp::make_r8(x86::Gp::kIdAx);  // Physical AL
x86::Vec xmm0 = x86::Vec::make_xmm(0);           // Physical XMM0

// Register Accessors / Casting
x86::Gp rax = x86::rax;
x86::Gp eax_cast = rax.r32(); // Casts RAX to EAX
```

**Sources:** [asmjit/x86/x86operand.h:77-131](), [asmjit/x86/x86operand.h:149-169](), [asmjit/x86/x86operand.cpp:22-55]()

## Memory Operands

Memory operands represent memory addresses. The complexity of memory addressing varies significantly by architecture, but AsmJit provides a unified `BaseMem` and architecture-specific classes like `x86::Mem`.

### Memory Operand Structure

```mermaid
graph TB
    subgraph "BaseMem Components"
        BASE["Base Register / Label"]
        INDEX["Index Register"]
        OFFSET["64-bit Offset"]
        SIZE["Access Size"]
    end
    
    subgraph "x86::Mem Specifics"
        SHIFT["Index Shift (Scale)"]
        SEGMENT["Segment Override"]
    end
    
    BASE --> X86_MEM["x86::Mem"]
    INDEX --> X86_MEM
    OFFSET --> X86_MEM
    X86_MEM --> SHIFT
    X86_MEM --> SEGMENT
```

### X86 Memory Addressing Modes

X86 supports complex memory addressing. `x86::ptr` and related helpers are used to construct these operands.

| Form | Example Code | Logic |
|------|--------------|-------|
| Base + Offset | `ptr(rax, 16)` | `[rax + 16]` |
| Base + Index * Scale | `ptr(rax, rbx, 2)` | `[rax + rbx * 4]` |
| Absolute | `ptr(0x12345678)` | `[0x12345678]` |
| RIP-Relative | `ptr(rip, 100)` | `[rip + 100]` |
| Label-Based | `ptr(L)` | `[Label_Address]` |

**Example X86 memory operands:**

```cpp
using namespace x86;

Mem m = ptr(rax, rdi, 3, 0x123); // [rax + rdi*8 + 0x123]
m.add_offset(1);                 // [rax + rdi*8 + 0x124]
m.reset_index();                 // [rax + 0x124]
```

**Sources:** [asmjit/x86/x86operand.cpp:184-230](), [asmjit/x86/x86operand.h:19-30]()

## Immediate Operands

Immediate operands represent constant values encoded directly in instructions. They support 64-bit signed and unsigned integers.

### Immediate Properties

| Property | Description |
|----------|-------------|
| `value()` | Returns the 64-bit integer value |
| `is_int64()` | Checks if value fits in signed 64-bit |
| `is_uint32()` | Checks if value fits in unsigned 32-bit |

**Sources:** [asmjit/core/globals.h:109-112](), [asmjit/core.h:53-72]()

## Label Operands

Label operands represent symbolic locations in code or data. Labels are created by emitters and bound to specific offsets during code generation.

### Label Lifecycle

```mermaid
graph LR
    CREATE["emitter->newLabel()"] --> UNBOUND["Unbound State"]
    UNBOUND --> REF["Used in Instructions"]
    UNBOUND --> BIND["emitter->bind(label)"]
    BIND --> BOUND["Bound to Offset"]
```

**Example label usage:**

```cpp
Label L = a.newLabel(); // Create label with unique ID
a.jmp(L);               // Reference label
a.bind(L);              // Bind label to current instruction pointer
```

**Sources:** [asmjit/x86/x86operand.cpp:19-20](), [asmjit/core/globals.h:202-214]()

## Operand Storage and Layout

All operands use a fixed 16-byte layout. This design enables efficient storage in arrays and high-performance instruction encoding.

### Key Layout Properties

| Property | Value |
|----------|-------|
| **Size** | 16 bytes |
| **Alignment** | 8 or 16 bytes (architecture dependent) |
| **Max Op Count** | 6 operands per instruction (`Globals::kMaxOpCount`) |

**Sources:** [asmjit/core/globals.h:85-86](), [asmjit/core/globals.h:65-68]()

## Code Entity Mapping

The following diagram maps the logical operand concepts to the concrete C++ classes found in the AsmJit codebase.

```mermaid
graph TB
    subgraph "Natural Language"
        REG_L["Register"]
        MEM_L["Memory Address"]
        IMM_L["Constant/Immediate"]
        LAB_L["Jump Target/Label"]
    end

    subgraph "Code Entity Space"
        BASE_OP["asmjit::Operand"]
        BASE_REG["asmjit::Reg"]
        BASE_MEM["asmjit::BaseMem"]
        BASE_IMM["asmjit::Imm"]
        BASE_LAB["asmjit::Label"]

        X86_GP["asmjit::x86::Gp"]
        X86_VEC["asmjit::x86::Vec"]
        X86_MEM["asmjit::x86::Mem"]
    end

    REG_L --> BASE_REG
    MEM_L --> BASE_MEM
    IMM_L --> BASE_IMM
    LAB_L --> BASE_LAB

    BASE_REG --> X86_GP
    BASE_REG --> X86_VEC
    BASE_MEM --> X86_MEM
    BASE_OP --> BASE_REG
    BASE_OP --> BASE_MEM
```

**Sources:** [asmjit/core.h:53-72](), [asmjit/x86/x86operand.h:19-42](), [asmjit/core/globals.h:109-112]()

---

# Page: Function and Calling Conventions

# Function and Calling Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/globals.h](asmjit/core/globals.h)

</details>



## Purpose and Scope

This document describes how AsmJit handles function signatures, calling conventions, and function frame management across different architectures and platforms. It covers the abstractions used to define functions in a platform-independent manner and how they are translated into architecture-specific implementations.

For information about the node-based intermediate representation used by Builder and Compiler, see [Node System](./2.5). For details about the operand system, including how registers and memory operands work, see [Operand System](./2.3).

## Overview

AsmJit provides a comprehensive system for defining and working with functions in generated code. This system handles the complexity of platform-specific calling conventions, register assignments, stack management, and function frame construction automatically. The functionality is available at multiple abstraction levels, from manual frame calculation for Assembler users to automatic management by the Compiler.

```mermaid
graph TB
    subgraph "Platform-Independent Abstractions"
        TypeId["TypeId<br/>8-bit type identifiers"]
        FuncSig["FuncSignature<br/>Platform-independent signature<br/>CallConvId + return + args"]
    end
    
    subgraph "Platform-Specific Details"
        CallConv["CallConv<br/>Calling convention rules<br/>Register assignment logic"]
        FuncDetail["FuncDetail<br/>Expanded signature with<br/>register/stack assignments"]
        FuncValue["FuncValue<br/>Argument/return value details<br/>Register or stack location"]
    end
    
    subgraph "Function Frame Management"
        FuncFrame["FuncFrame<br/>Stack sizes and alignment<br/>Prolog/epilog attributes"]
        FuncArgsAssign["FuncArgsAssignment<br/>Custom register mapping"]
    end
    
    subgraph "Compiler Nodes"
        FuncNode["FuncNode<br/>Function definition node"]
        FuncRetNode["FuncRetNode<br/>Function return node"]
        InvokeNode["InvokeNode<br/>Function call node"]
    end
    
    TypeId -->|used by| FuncSig
    FuncSig -->|expanded via| CallConv
    CallConv -->|produces| FuncDetail
    FuncDetail -->|contains| FuncValue
    FuncDetail -->|used to build| FuncFrame
    FuncDetail -->|input to| FuncArgsAssign
    
    FuncFrame -->|used by| FuncNode
    FuncDetail -->|attached to| FuncNode
    FuncNode -->|creates| FuncRetNode
    FuncNode -->|contains| InvokeNode
    
    style FuncSig fill:#f9f9f9
    style FuncDetail fill:#f9f9f9
    style FuncFrame fill:#f9f9f9
    style FuncNode fill:#f9f9f9
```

Sources: [asmjit/core.h:53-72](), [asmjit/core.h:1492-1541]()

## Core Abstractions

### TypeId - Type Identification System

`TypeId` is an 8-bit enumeration that provides platform-independent type representation. It abstracts common C/C++ types and vector types needed for code generation.

**Key type categories:**
- **Scalar types**: `kInt8`, `kUInt32`, `kInt64`, `kFloat32`, `kFloat64`, etc.
- **Pointer types**: `kIntPtr`, `kUIntPtr`
- **Vector types**: Support for types up to 512-bit vectors (matching AVX-512)

`TypeId` values are used throughout AsmJit to describe function arguments, return values, and virtual register types in a platform-agnostic way.

Sources: [asmjit/core.h:1510-1512]()

### CallConv - Calling Convention Rules

The `CallConv` class describes the rules for passing arguments to functions and returning values. It specifies:

- Which registers are used for integer arguments
- Which registers are used for floating-point/vector arguments
- Stack alignment requirements
- Register preservation rules (caller-saved vs callee-saved)
- Return value handling

**Common calling convention identifiers** (`CallConvId`):
- `kCDecl` - C declaration (default)
- `kStdCall` - Standard call (Windows x86)
- `kFastCall` - Fast call
- Platform-specific conventions (Win64, SysV64, etc.)

```mermaid
graph LR
    subgraph "CallConv Components"
        CallConvId["CallConvId<br/>Convention identifier"]
        RegInfo["Register Assignment Rules<br/>GP args, Vec args<br/>Return registers"]
        StackRules["Stack Rules<br/>Alignment<br/>Shadow space<br/>Red zone"]
        PreserveRules["Preservation Rules<br/>Caller-saved regs<br/>Callee-saved regs"]
    end
    
    CallConvId --> RegInfo
    CallConvId --> StackRules
    CallConvId --> PreserveRules
    
    RegInfo -->|produces| Assignments["Argument Assignments<br/>Register or Stack"]
    StackRules -->|determines| FrameLayout["Frame Layout"]
    PreserveRules -->|affects| PrologEpilog["Prolog/Epilog Code"]
```

Sources: [asmjit/core.h:1515-1517]()

### FuncSignature - Platform-Independent Function Signature

`FuncSignature` describes a function's signature including:
- Calling convention ID
- Return value type(s) - uses `TypeId`
- Argument types - array of `TypeId` values
- Argument count (maximum 32 arguments as defined by `Globals::kMaxFuncArgs`)

This is a platform-independent representation that can be constructed from C++ templates or manually:

**Template-based construction:**
```cpp
// Constructs signature for: int func(int, float*)
FuncSignature sig = FuncSignature::build<int, int, float*>();
```

**Manual construction:**
```cpp
FuncSignature sig;
sig.init(CallConvId::kCDecl, TypeId::kInt32);
sig.addArg(TypeId::kInt32);
sig.addArg(TypeId::kIntPtr);
```

Sources: [asmjit/core/globals.h:88-88](), [asmjit/core.h:1519-1522]()

### FuncDetail - Architecture-Specific Function Details

`FuncDetail` is the expanded, architecture and ABI-dependent representation of a function. It is constructed by combining:
- A `FuncSignature` (platform-independent)
- A `CallConv` (convention rules)
- An `Environment` (target architecture/platform)

Each argument and return value is expanded into a `FuncValue` that contains:
- The original `TypeId`
- Whether it's passed/returned by register or stack
- If by register: which register(s)
- If by stack: stack offset
- Additional metadata (e.g., indirect passing for WIN64 vectors)

```mermaid
graph TB
    Input1["FuncSignature<br/>int func(int, float*)"]
    Input2["CallConv<br/>Win64 calling convention"]
    Input3["Environment<br/>x86_64 / Windows"]
    
    Process["FuncDetail::init()"]
    
    Input1 --> Process
    Input2 --> Process
    Input3 --> Process
    
    Process --> Output["FuncDetail"]
    
    Output --> Ret["Return Value<br/>FuncValue: EAX register"]
    Output --> Arg0["Argument 0<br/>FuncValue: ECX register"]
    Output --> Arg1["Argument 1<br/>FuncValue: RDX register"]
    
    style Output fill:#f9f9f9
```

Sources: [asmjit/core.h:1523-1528]()

### FuncValue - Argument and Return Value Details

Each `FuncValue` within `FuncDetail` describes how a single argument or return value is handled. AsmJit supports value packs (up to `Globals::kMaxValuePack`) for types that must be split across multiple registers.

**Key properties:**
- `typeId()` - The original `TypeId`
- `isReg()` / `isStack()` - Location type
- `regType()` / `regId()` - If by register
- `stackOffset()` - If by stack
- `isIndirect()` - If passed indirectly by pointer

Sources: [asmjit/core/globals.h:91-91](), [asmjit/core.h:1523-1528]()

### FuncFrame - Function Frame Information

`FuncFrame` contains the computed information needed to construct function prologs and epilogs:

**Frame components:**
- **Call stack size** - Space for outgoing function call arguments
- **Local stack size** - Space for local variables and spills
- **Stack alignment** - Required alignment (e.g., 16 bytes, up to `Globals::kMaxAlignment`)
- **Saved registers** - Which registers need to be preserved
- **Attributes** - Flags controlling prolog/epilog behavior

Sources: [asmjit/core/globals.h:97-97](), [asmjit/core.h:1530-1534]()

### FuncArgsAssignment - Custom Argument Mapping

`FuncArgsAssignment` is a helper class that allows remapping function arguments from their default calling convention locations to user-specified registers. This is useful when you want to:
- Use specific registers for arguments (e.g., for optimization)
- Adapt between different calling conventions
- Implement custom calling conventions

Sources: [asmjit/core.h:1536-1538]()

## Function-Related Nodes

When using `BaseBuilder` or `BaseCompiler`, functions are represented as nodes in the instruction stream. These nodes provide the structure for function bodies and enable proper control flow.

```mermaid
graph TB
    subgraph "Function Structure in Node List"
        FuncNode["FuncNode<br/>Marks function entry<br/>Contains FuncDetail + FuncFrame"]
        Prolog["[Generated Prolog]<br/>Save registers<br/>Allocate stack"]
        Body["Function Body Nodes<br/>InstNode, LabelNode, etc."]
        Epilog["[Generated Epilog]<br/>Restore registers<br/>Deallocate stack"]
        FuncRetNode["FuncRetNode<br/>Return from function"]
        SentinelNode["SentinelNode<br/>Marks function end"]
    end
    
    FuncNode --> Prolog
    Prolog --> Body
    Body --> Epilog
    Epilog --> FuncRetNode
    FuncRetNode --> SentinelNode
    
    FuncNode -.stores.-> FuncDetail["FuncDetail<br/>Argument/return details"]
    FuncNode -.stores.-> FuncFrame["FuncFrame<br/>Stack frame info"]
    
    style FuncNode fill:#f9f9f9
    style FuncRetNode fill:#f9f9f9
```

Sources: [asmjit/core.h:70-72](), [asmjit/core.h:1463-1468]()

### FuncNode - Function Definition

`FuncNode` marks the beginning of a function in the node list. It contains:
- Associated `FuncDetail` with calling convention details
- Associated `FuncFrame` with stack frame information
- Entry label
- Exit label

The Compiler uses `FuncNode` to establish the function boundary for register allocation and to generate prolog/epilog code based on the `FuncFrame`.

Sources: [asmjit/core.h:70-72](), [asmjit/core.h:1463-1468]()

### FuncRetNode - Function Return

`FuncRetNode` represents a return statement. It can specify return values that are automatically placed in the correct registers according to the calling convention.

Sources: [asmjit/core.h:1467]()

### InvokeNode - Function Call

`InvokeNode` represents a function call within generated code. It handles:
- Passing arguments according to calling convention
- Preserving caller-saved registers
- Retrieving return values

Sources: [asmjit/core.h:1468]()

## Cross-Platform Function Definition Workflow

The following diagram illustrates how platform-independent function definitions are translated into executable code:

```mermaid
graph TB
    Start["User Code<br/>Define function signature"]
    
    Start --> Sig["FuncSignature<br/>Platform-independent<br/>CallConvId + TypeIds"]
    
    Sig --> Detail["FuncDetail::init()<br/>+CallConv<br/>+Environment"]
    
    Detail --> Expanded["FuncDetail<br/>Contains FuncValue array<br/>Register/stack assignments"]
    
    Expanded --> Frame["FuncFrame::init()<br/>Calculate stack requirements"]
    
    Frame --> Node["Create FuncNode<br/>Attach FuncDetail + FuncFrame"]
    
    Node --> Body["Generate Function Body<br/>Virtual registers"]
    
    Body --> RA["Register Allocation Pass<br/>Virtual -> Physical"]
    
    RA --> UpdateFrame["Update FuncFrame<br/>Add saved registers<br/>Finalize stack sizes"]
    
    UpdateFrame --> PEI["Prolog/Epilog Insertion<br/>Generate entry/exit code"]
    
    PEI --> Serialize["Serialize to Assembler<br/>Generate machine code"]
    
    style Sig fill:#f9f9f9
    style Expanded fill:#f9f9f9
    style Frame fill:#f9f9f9
    style Node fill:#f9f9f9
```

Sources: [asmjit/core.h:1492-1541]()

## Summary

The function and calling convention system in AsmJit provides:

| Component | Purpose | Abstraction Level |
|-----------|---------|-------------------|
| `TypeId` | Platform-independent type identification | High |
| `FuncSignature` | Platform-independent signature | High |
| `CallConv` | Calling convention rules | Medium |
| `FuncDetail` | Architecture-specific expansion | Medium |
| `FuncValue` | Per-argument/return details | Low |
| `FuncFrame` | Stack frame management | Low |
| `FuncNode` | Compiler function representation | High (Builder/Compiler) |
| `FuncArgsAssignment` | Custom register mapping | Medium |

This layered design enables AsmJit to:
- Define functions in a platform-independent way
- Automatically handle architecture-specific calling conventions
- Support both high-level (Compiler) and low-level (Assembler) code generation
- Provide flexibility for custom calling conventions when needed

Sources: [asmjit/core.h:1492-1541]()

---

# Page: Node System

# Node System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/core/assembler.cpp](asmjit/core/assembler.cpp)
- [asmjit/core/emitterutils_p.h](asmjit/core/emitterutils_p.h)

</details>



## Purpose and Scope

The Node System provides an intermediate representation (IR) for code generation in AsmJit. It is used exclusively by `BaseBuilder` and `BaseCompiler` emitters to represent instructions, labels, data, and other code elements as a doubly-linked list of nodes that can be analyzed, transformed, and optimized before final serialization to machine code.

For information about the emitter hierarchy and how Builder/Compiler relate to Assembler, see [Emitter Hierarchy](#2.1). For details about operands used within instruction nodes, see [Operand System](#2.3). For function-specific nodes used by Compiler, see [Function and Calling Conventions](#2.4).

**Sources:** [asmjit/core.h:65-71](), [asmjit/core/assembler.cpp:20-21]()

---

## Architecture Overview

The node system sits between high-level code generation APIs and the low-level assembler. When using `BaseBuilder` or `BaseCompiler`, emitted instructions are not immediately encoded into machine code. Instead, they are represented as nodes in a doubly-linked list, enabling post-processing capabilities.

### Node System in the Code Generation Pipeline

```mermaid
graph TB
    subgraph "High-Level Emitters"
        BC["BaseCompiler<br/>Virtual registers<br/>Register allocation"]
        BB["BaseBuilder<br/>Post-processing<br/>Optimization"]
    end
    
    subgraph "Node-Based IR"
        NL["Node List<br/>Doubly-Linked List"]
        BN["BaseNode"]
        IN["InstNode"]
        LN["LabelNode"]
        FN["FuncNode"]
        DN["Data Nodes"]
    end
    
    subgraph "Pass System"
        PS["Pass Infrastructure"]
        RAP["Register Allocator Pass"]
        UP["User-Defined Passes"]
    end
    
    subgraph "Serialization"
        BA["BaseAssembler"]
        CB["CodeBuffer"]
    end
    
    BC -->|creates| NL
    BB -->|creates| NL
    
    NL -->|contains| BN
    BN -->|specialized by| IN
    BN -->|specialized by| LN
    BN -->|specialized by| FN
    BN -->|specialized by| DN
    
    NL -->|processed by| PS
    PS -->|includes| RAP
    PS -->|includes| UP
    
    PS -->|serializes to| BA
    BA -->|writes to| CB
    
    style NL fill:none
    style PS fill:none
    style BA fill:none
```

**Sources:** [asmjit/core.h:58-71](), [asmjit/core/assembler.cpp:20-21]()

---

## Node Type Hierarchy

AsmJit provides a comprehensive set of node types, each serving a specific purpose in the intermediate representation. All node types inherit from `BaseNode`.

### Complete Node Type Taxonomy

```mermaid
graph TB
    BN["BaseNode<br/>type, flags, position<br/>prev, next pointers"]
    
    subgraph "Instruction Nodes"
        IN["InstNode<br/>Instruction + operands"]
        INO["InstNodeWithOperands&lt;N&gt;<br/>Template with embedded operands"]
    end
    
    subgraph "Control Flow Nodes"
        LN["LabelNode<br/>Label binding point"]
        AN["AlignNode<br/>Alignment directive"]
    end
    
    subgraph "Data Nodes"
        EDN["EmbedDataNode<br/>Raw data bytes"]
        ELN["EmbedLabelNode<br/>Label address as data"]
        ELDN["EmbedLabelDeltaNode<br/>Label difference as data"]
        CPN["ConstPoolNode<br/>Constant pool data"]
    end
    
    subgraph "Function Nodes (Compiler)"
        FN["FuncNode<br/>Function definition<br/>Prolog/epilog"]
        FRN["FuncRetNode<br/>Function return"]
        IVN["InvokeNode<br/>Function call"]
    end
    
    subgraph "Informative Nodes"
        CN["CommentNode<br/>Comment text"]
        SN["SentinelNode<br/>Position marker"]
    end
    
    BN --> IN
    BN --> LN
    BN --> AN
    BN --> EDN
    BN --> ELN
    BN --> ELDN
    BN --> CPN
    BN --> FN
    BN --> FRN
    BN --> IVN
    BN --> CN
    BN --> SN
    
    IN -.specializes to.-> INO
    
    style BN fill:none
    style FN fill:none
```

### Node Type Descriptions

| Node Type | Purpose | Used By |
|-----------|---------|---------|
| `BaseNode` | Base class providing common structure and linked-list functionality | All nodes |
| `InstNode` | Represents a single machine instruction with operands | Builder, Compiler |
| `InstNodeWithOperands<N>` | Template for instruction nodes with N embedded operands | Internal (Compiler) |
| `LabelNode` | Marks the position where a label is bound in the code | Builder, Compiler |
| `AlignNode` | Represents an `.align` directive to align code/data | Builder, Compiler |
| `EmbedDataNode` | Embeds raw binary data into the code | Builder, Compiler |
| `EmbedLabelNode` | Embeds a label's address as data (for jump tables, etc.) | Builder, Compiler |
| `EmbedLabelDeltaNode` | Embeds the difference between two labels as data | Builder, Compiler |
| `ConstPoolNode` | Embeds a constant pool containing multiple constants | Builder, Compiler |
| `FuncNode` | Defines a function with arguments, frame, and sentinel | Compiler only |
| `FuncRetNode` | Represents a return from the current function | Compiler only |
| `InvokeNode` | Represents a function call with arguments | Compiler only |
| `CommentNode` | Stores a comment string for logging/debugging | Builder, Compiler |
| `SentinelNode` | Position marker that doesn't affect code generation | Builder, Compiler |

**Sources:** [asmjit/core.h:65-71](), [asmjit/core/assembler.cpp:214-255]()

---

## Node Structure and Lifecycle

### Doubly-Linked List Organization

Nodes are organized in a doubly-linked list structure managed by `BaseBuilder`. Each node contains pointers to the previous and next nodes, allowing efficient traversal and manipulation.

```mermaid
graph LR
    subgraph "BaseBuilder"
        FL["_firstNode"]
        LL["_lastNode"]
    end
    
    subgraph "Node List"
        N1["Node 1<br/>InstNode<br/>mov eax, 1"]
        N2["Node 2<br/>LabelNode<br/>L1:"]
        N3["Node 3<br/>InstNode<br/>add eax, 2"]
        N4["Node 4<br/>CommentNode<br/>// result"]
        N5["Node 5<br/>InstNode<br/>ret"]
    end
    
    FL -->|points to| N1
    N1 -->|_next| N2
    N2 -->|_prev| N1
    N2 -->|_next| N3
    N3 -->|_prev| N2
    N3 -->|_next| N4
    N4 -->|_prev| N3
    N4 -->|_next| N5
    N5 -->|_prev| N4
    LL -->|points to| N5
    
    style FL fill:none
    style LL fill:none
```

### Node Lifetime Phases

```mermaid
graph TB
    CREATE["1. Node Creation<br/>BaseBuilder::_newNodeT()"]
    INSERT["2. Insertion<br/>BaseBuilder::addNode()<br/>BaseBuilder::insertNode()"]
    PROCESS["3. Processing<br/>Pass::run()<br/>Transformation/Analysis"]
    SERIAL["4. Serialization<br/>BaseBuilder::serializeTo()"]
    DESTROY["5. Destruction<br/>Arena memory released"]
    
    CREATE --> INSERT
    INSERT --> PROCESS
    PROCESS -->|may loop| PROCESS
    PROCESS --> SERIAL
    SERIAL --> DESTROY
    
    style CREATE fill:none
    style PROCESS fill:none
    style SERIAL fill:none
```

**Key Characteristics:**

- **Arena Allocation**: All nodes are allocated from the `Arena` allocator attached to `BaseBuilder`, ensuring fast allocation and bulk deallocation.
- **No Individual Destruction**: Individual node destructors are typically not called; memory is released when the Arena is reset.
- **Type Safety**: Each node has a `NodeType` enum that identifies its concrete type for safe casting.
- **Position Tracking**: Nodes can track their position for debugging and error reporting.

**Sources:** [asmjit/core.h:65-71](), [README.md:18]()

---

## Pass System

The pass system allows users to implement custom transformations and analyses on the node list. `BaseBuilder` and `BaseCompiler` use passes to perform operations such as register allocation, liveness analysis, and instruction scheduling.

### Pass Architecture

```mermaid
graph TB
    subgraph "Pass Management"
        PH["Pass**<br/>Array of passes"]
        PA["PassAdder<br/>Helper for adding passes"]
    end
    
    subgraph "Pass Types"
        BP["Pass<br/>Base class"]
        RAP["RAPass<br/>Register allocator"]
        UCP["User Custom Pass<br/>User-defined transformations"]
    end
    
    subgraph "Pass Execution"
        RUN["Pass::run()<br/>virtual method"]
        NL["Node List<br/>Input/Output"]
    end
    
    PH -->|manages| BP
    BP -->|specialized by| RAP
    BP -->|specialized by| UCP
    
    BP -->|executes| RUN
    RUN -->|reads/writes| NL
    
    PA -->|adds to| PH
    
    style PH fill:none
    style RAP fill:none
```

### Pass Execution Flow

When `BaseBuilder::runPasses()` or `BaseCompiler::finalize()` is called, the following sequence occurs:

1. **Initialization**: Each pass's `run()` method is invoked in order.
2. **Node Traversal**: Passes iterate through the node list, typically from first to last.
3. **Transformation**: Passes may insert, remove, or modify nodes.
4. **Analysis**: Passes collect information about nodes for later use.

**Sources:** [asmjit/core.h:81-88](), [asmjit/core.h:65-68]()

---

## InstNode: The Core Instruction Node

`InstNode` is the most frequently used node type. It represents a single machine instruction along with its operands.

### InstNode Structure

```mermaid
graph TB
    subgraph "InstNode Components"
        BASE["BaseNode<br/>Inherited base structure"]
        INST["BaseInst<br/>_instId, _options, _extraReg"]
        OPS["Operands<br/>Up to 6 operands by default"]
        FLAGS["Instruction Flags<br/>Control flow, volatile, etc."]
    end
    
    IN["InstNode"]
    
    IN -->|inherits| BASE
    IN -->|contains| INST
    IN -->|contains| OPS
    IN -->|contains| FLAGS
    
    subgraph "Operand Access"
        OP0["operand(0)"]
        OP1["operand(1)"]
        OPN["operand(N)"]
    end
    
    OPS -->|provides| OP0
    OPS -->|provides| OP1
    OPS -->|provides| OPN
    
    style IN fill:none
```

**InstNode Special Properties:**

- **Operand Capacity**: By default, `InstNode` reserves space for a fixed number of operands (defined by `Globals::kMaxOpCount`).
- **Instruction ID**: Stores the specific architecture-neutral or architecture-specific instruction identifier.
- **Read/Write Information**: Analysis passes can query which operands are read or written by the instruction.

**Sources:** [asmjit/core/emitterutils_p.h:53-60](), [asmjit/core/assembler.cpp:84-96]()

---

## FuncNode: Function Representation in Compiler

`BaseCompiler` uses `FuncNode` to represent function boundaries. It encapsulates the function's signature, frame information, and marks the extent of the function body.

### FuncNode Structure and Sentinel Pattern

```mermaid
graph TB
    subgraph "Function Definition"
        FN["FuncNode<br/>Function entry<br/>Prolog insertion point"]
        ARG["Function Arguments<br/>Virtual registers"]
        SIG["FuncSignature<br/>Calling convention"]
        FRAME["FuncFrame<br/>Stack frame info"]
    end
    
    subgraph "Function Body (Node List)"
        N1["InstNode<br/>Function instructions"]
        N2["InstNode<br/>..."]
        N3["FuncRetNode<br/>Return instruction"]
        NX["More nodes..."]
    end
    
    subgraph "Function End"
        SENT["SentinelNode<br/>End marker"]
    end
    
    FN -->|contains| ARG
    FN -->|contains| SIG
    FN -->|contains| FRAME
    
    FN -->|first node| N1
    N1 -->|next| N2
    N2 -->|next| N3
    N3 -->|next| NX
    NX -->|...| SENT
    
    style FN fill:none
    style SENT fill:none
```

**FuncNode Key Features:**

- **Entry Point**: Marks where function begins; the prolog is inserted here during serialization.
- **Argument Mapping**: Associates function parameters with virtual registers.
- **Frame Management**: Stores `FuncFrame` that describes stack layout and saved registers.

**Sources:** [asmjit/core.h:70-71](), [asmjit/core/assembler.cpp:214-224]()

---

## Node Serialization to Machine Code

Serialization is the process where the node list is traversed and each node is converted into machine code via a `BaseAssembler`.

### Serialization Pipeline

```mermaid
graph TB
    subgraph "BaseBuilder"
        NL["Node List<br/>Post-processed nodes"]
        RUN["runPasses()<br/>Execute all passes"]
    end
    
    subgraph "Serialization Process"
        SERTO["serializeTo(assembler)"]
        ITER["Node Iteration<br/>firstNode() to lastNode()"]
    end
    
    subgraph "BaseAssembler"
        EMIT["Assembler::emit()<br/>Encode instructions"]
        BIND["Assembler::bind()<br/>Bind labels"]
        EMBED["Assembler::embed()<br/>Embed data"]
        CB["CodeBuffer<br/>Machine code output"]
    end
    
    NL --> RUN
    RUN --> SERTO
    SERTO --> ITER
    
    ITER -->|InstNode| EMIT
    ITER -->|LabelNode| BIND
    ITER -->|EmbedDataNode| EMBED
    
    EMIT --> CB
    BIND --> CB
    EMBED --> CB
    
    style SERTO fill:none
    style CB fill:none
```

**Sources:** [asmjit/core.h:63-68](), [asmjit/core/assembler.cpp:131-156]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)

</details>



## Purpose and Scope

This document describes AsmJit's memory management system for executable code generation and execution. It covers the three-layer architecture that manages virtual memory allocation, page tracking, and executable code lifecycle. For information about arena-based memory allocation used internally by AsmJit's data structures, see [Memory Management](#3).

The memory management system provides:
- Cross-platform virtual memory abstraction.
- Page-granular allocation with malloc-like API.
- W^X security compliance through dual mapping.
- Automatic handling of platform-specific constraints.

## Architecture Overview

AsmJit's memory management consists of three layers with increasing abstraction:

```mermaid
graph TB
    subgraph "Layer 3: High-Level Runtime"
        JR["JitRuntime<br/>asmjit/core/jitruntime.h<br/>add() / release()"]
        CH["CodeHolder<br/>asmjit/core/codeholder.h"]
    end
    
    subgraph "Layer 2: Page Management"
        JA["JitAllocator<br/>asmjit/core/jitallocator.h<br/>alloc() / write() / release()"]
        SPAN["JitAllocator::Span<br/>RW + RX pointers"]
        BITSET["BitSet<br/>Page usage tracking"]
    end
    
    subgraph "Layer 1: OS Abstraction"
        VM["VirtMem namespace<br/>asmjit/core/virtmem.h"]
        WIN["Windows<br/>VirtualAlloc/Free"]
        POSIX["POSIX<br/>mmap/munmap"]
        HAIKU["Haiku<br/>create_area"]
    end
    
    subgraph "W^X Security"
        DM["Dual Mapping<br/>Same physical memory<br/>Two virtual addresses"]
        RW["RW Mapping<br/>Code generation"]
        RX["RX Mapping<br/>Code execution"]
    end
    
    JR -->|uses| JA
    CH -->|added to| JR
    JA -->|allocates| SPAN
    SPAN -->|contains| RW
    SPAN -->|contains| RX
    JA -->|uses| BITSET
    JA -->|calls| VM
    JA -->|may use| DM
    DM -->|creates| RW
    DM -->|creates| RX
    VM -->|implements| WIN
    VM -->|implements| POSIX
    VM -->|implements| HAIKU
```

**Architecture Layers:**

| Layer | Component | Purpose | API Style |
|-------|-----------|---------|-----------|
| 1 | `VirtMem` namespace | OS virtual memory operations | Page-granular, platform-specific |
| 2 | `JitAllocator` | Page management and tracking | malloc-like, byte-granular |
| 3 | `JitRuntime` | Code lifecycle management | High-level, integrated with `CodeHolder` |

Sources: [asmjit/core.h:53-72](), [asmjit/core.h:121-160]()

## Virtual Memory Layer

The `VirtMem` namespace provides low-level, cross-platform virtual memory operations. It wraps platform-specific APIs into a unified interface. For details, see [Virtual Memory Layer](#3.1).

```mermaid
graph TB
    VM["VirtMem namespace<br/>asmjit/core/virtmem.h"]
    
    subgraph "Core Functions"
        ALLOC["VirtMem::alloc()<br/>Allocate virtual memory"]
        RELEASE["VirtMem::release()<br/>Free virtual memory"]
        PROTECT["VirtMem::protect()<br/>Change memory protection"]
        DUALMEM["VirtMem::allocDualMapping()<br/>Create RW+RX mappings"]
        RELEASEDUAL["VirtMem::releaseDualMapping()<br/>Free dual mappings"]
    end
    
    subgraph "Platform Implementations"
        WIN_IMPL["Windows<br/>VirtualAlloc()<br/>VirtualFree()<br/>VirtualProtect()"]
        POSIX_IMPL["POSIX<br/>mmap()<br/>munmap()<br/>mprotect()"]
        HAIKU_IMPL["Haiku<br/>create_area()<br/>delete_area()<br/>set_area_protection()"]
    end
    
    subgraph "Dual Mapping Support"
        SHM["shm_open()<br/>Linux/NetBSD"]
        MEMFD["memfd_create()<br/>Linux"]
        REMAP["mremap(MAP_REMAPDUP)<br/>NetBSD"]
        ANON["shm_open(SHM_ANON)<br/>BSD"]
    end
    
    VM --> ALLOC
    VM --> RELEASE
    VM --> PROTECT
    VM --> DUALMEM
    VM --> RELEASEDUAL
    
    ALLOC -.Windows.-> WIN_IMPL
    ALLOC -.POSIX.-> POSIX_IMPL
    ALLOC -.Haiku.-> HAIKU_IMPL
    
    DUALMEM --> SHM
    DUALMEM --> MEMFD
    DUALMEM --> REMAP
    DUALMEM --> ANON
```

### Platform-Specific Memory Operations

The `VirtMem` namespace abstracts the following operations:

| Function | Windows | POSIX | Haiku |
|----------|---------|-------|-------|
| Allocate | `VirtualAlloc()` | `mmap()` | `create_area()` |
| Release | `VirtualFree()` | `munmap()` | `delete_area()` |
| Protect | `VirtualProtect()` | `mprotect()` | `set_area_protection()` |

Sources: [CMakeLists.txt:71-75](), [asmjit/core.h:121-160]()

## JitAllocator

`JitAllocator` provides a middle layer between page-granular `VirtMem` operations and byte-granular code allocation. It manages pools of virtual memory pages and tracks usage with bit arrays. For details, see [JIT Allocator](#3.2).

```mermaid
graph TB
    JA["JitAllocator<br/>asmjit/core/jitallocator.h"]
    
    subgraph "Public API"
        ALLOC_API["JitAllocator::alloc(Span& out, size)<br/>Returns RW+RX span"]
        WRITE_API["JitAllocator::write(lambda)<br/>Ensures writability"]
        QUERY_API["JitAllocator::query(Span& out, rx_ptr)<br/>Reconstruct span from RX"]
        RELEASE_API["JitAllocator::release(rx_ptr)<br/>Free allocation"]
    end
    
    subgraph "Internal State"
        SPAN_DEF["JitAllocator::Span struct<br/>rx() - Execute pointer<br/>rw() - Write pointer"]
        POOL["Memory pools<br/>Allocated page blocks"]
        BITSET_USE["BitSet<br/>Track used bytes<br/>per page"]
        BITSET_STOP["BitSet<br/>Track allocation<br/>boundaries"]
    end
    
    subgraph "Memory Strategy"
        DUAL_MAP["Dual mapping enabled?"]
        RWX_MODE["Single RWX mapping"]
        RW_RX_MODE["Separate RW + RX mappings"]
    end
    
    JA --> ALLOC_API
    JA --> WRITE_API
    JA --> QUERY_API
    JA --> RELEASE_API
    
    ALLOC_API --> SPAN_DEF
    ALLOC_API --> POOL
    ALLOC_API --> BITSET_USE
    ALLOC_API --> BITSET_STOP
    
    ALLOC_API --> DUAL_MAP
    DUAL_MAP -->|Yes| RW_RX_MODE
    DUAL_MAP -->|No| RWX_MODE
    
    WRITE_API --> DUAL_MAP
```

### JitAllocator Memory Model

`JitAllocator` maintains pools of virtual memory organized into blocks. Each block is tracked using two bit arrays:

1. **Used Bits** - Mark which bytes in the block are allocated.
2. **Stop Bits** - Mark the last byte of each allocation.

Sources: [asmjit/core.h:121-160](), [CMakeLists.txt:75]()

## JitRuntime

`JitRuntime` is the high-level interface for managing executable code. It integrates with `CodeHolder` and handles the complete lifecycle from code generation to execution. For details, see [JIT Runtime](#3.3).

```mermaid
graph TB
    JR["JitRuntime<br/>asmjit/core/jitruntime.h"]
    
    subgraph "Public Interface"
        ADD["JitRuntime::add(fn_ptr, CodeHolder)<br/>Relocate and copy code"]
        RELEASE["JitRuntime::release(fn_ptr)<br/>Free executable code"]
        ENV["JitRuntime::environment()<br/>Target environment"]
        CPUFEAT["JitRuntime::cpu_features()<br/>Detected CPU features"]
    end
    
    subgraph "Internal Components"
        ALLOC["JitAllocator<br/>Manages executable memory"]
        TARGET["Target interface<br/>Base class for runtimes"]
    end
    
    subgraph "Code Processing"
        FLATTEN["CodeHolder::flatten()<br/>Assign section offsets"]
        RESOLVE["resolve_cross_section_fixups()<br/>Fix cross-section refs"]
        RELOCATE["relocate_to_base()<br/>Patch absolute addresses"]
        COPY["copy_flattened_data()<br/>Copy to executable memory"]
    end
    
    JR --> ADD
    JR --> RELEASE
    JR --> ENV
    JR --> CPUFEAT
    
    JR -.inherits.-> TARGET
    JR -->|uses| ALLOC
    
    ADD --> FLATTEN
    FLATTEN --> RESOLVE
    RESOLVE --> RELOCATE
    RELOCATE --> COPY
    
    COPY -->|writes to| ALLOC
```

### JitRuntime Usage Pattern

The typical workflow with `JitRuntime`:

1. **Initialize** - Create `JitRuntime` instance.
2. **Generate** - Use `CodeHolder` and emitters to generate code.
3. **Add** - Call `JitRuntime::add()` to relocate and copy code to executable memory.
4. **Execute** - Call the returned function pointer.
5. **Release** - Call `JitRuntime::release()` when done.

Sources: [asmjit/core.h:53-72](), [asmjit/core.h:121-160]()

## Dual Mapping and W^X Security

Modern operating systems enforce W^X (Write XOR Execute) policies, which prevent memory pages from being both writable and executable simultaneously. AsmJit addresses this through dual mapping.

### Dual Mapping Technique

Dual mapping creates two virtual memory mappings to the same physical memory with different permissions:

```mermaid
graph LR
    subgraph "Physical Memory"
        PHYS["Physical Pages<br/>RAM"]
    end
    
    subgraph "Virtual Address Space"
        RW["RW Mapping<br/>Virtual Address 1<br/>Read + Write<br/>Used by JIT compiler"]
        RX["RX Mapping<br/>Virtual Address 2<br/>Read + Execute<br/>Used by application"]
    end
    
    RW -.maps to.-> PHYS
    RX -.maps to.-> PHYS
    
    JIT_WRITE["JIT writes code<br/>via RW address"]
    APP_EXEC["App executes code<br/>via RX address"]
    
    JIT_WRITE --> RW
    APP_EXEC --> RX
```

**Benefits:**
- No need to change page permissions during execution.
- Thread-safe in multi-threaded environments.
- Complies with hardened OS policies (e.g., macOS Hardened Runtime, Linux SELinux).
- Eliminates race conditions between code generation and execution.

### Platform-Specific Dual Mapping

Different platforms provide different mechanisms for dual mapping:

| Platform | Mechanism | Requirements |
|----------|-----------|--------------|
| Linux | `memfd_create()` | Kernel 3.17+ |
| Linux/NetBSD | `shm_open()` | librt (conditionally linked) |
| BSD | `shm_open(SHM_ANON)` | Native support |
| NetBSD | `mremap(MAP_REMAPDUP)` | No file descriptor needed |
| Windows | `CreateFileMapping()` | Native support |

Sources: [CMakeLists.txt:71](), [CMakeLists.txt:450-500]()

## Build Configuration

Memory management features can be configured at build time:

### CMake Options

| Option | Default | Description |
|--------|---------|-------------|
| `ASMJIT_NO_JIT` | OFF | Disables `VirtMem`, `JitAllocator`, and `JitRuntime` |
| `ASMJIT_NO_SHM_OPEN` | OFF | Disables `shm_open()` support |

### Platform Dependencies

The build system automatically detects and links required libraries:

**Linux/NetBSD (if dual mapping enabled):**
- Checks if `shm_open()` is in libc.
- Links `librt` if `shm_open()` requires it.

**All Platforms:**
- Links pthread support for thread-safe operations.
- Windows: No extra dependencies.
- Haiku: Links `libroot` and `libpthread`.

Sources: [CMakeLists.txt:71-75](), [CMakeLists.txt:450-500]()

---

# Page: Virtual Memory Layer

# Virtual Memory Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)

</details>



## Purpose and Scope

The Virtual Memory Layer provides platform-independent abstractions for allocating and managing virtual memory pages. It serves as the lowest-level component in AsmJit's memory management hierarchy, wrapping OS-specific system calls for virtual memory operations into a unified interface. This layer is consumed by the `JitAllocator` (see [JIT Allocator](#3.2)) and forms the foundation for executable code memory management.

The `VirtMem` namespace provides functions for allocating, freeing, and modifying memory page protections across Windows, POSIX-compliant systems (Linux, BSD, macOS), and Haiku. It handles platform differences in memory allocation APIs, page size detection, and memory protection flags.

**Sources:** [asmjit/core/virtmem.h:1-202](), [asmjit/core/virtmem.cpp:1-203]()

---

## Architecture Overview

The Virtual Memory Layer abstracts three major OS families into a single interface. Each platform has distinct system calls for memory operations, which `VirtMem` unifies under common function signatures.

```mermaid
graph TB
    subgraph "VirtMem Namespace"
        API["VirtMem API<br/>• alloc()<br/>• release()<br/>• protect()<br/>• getInfo()"]
    end
    
    subgraph "Platform Implementations"
        WIN["Windows Implementation<br/>VirtualAlloc<br/>VirtualFree<br/>VirtualProtect"]
        POSIX["POSIX Implementation<br/>mmap<br/>munmap<br/>mprotect"]
        HAIKU["Haiku Implementation<br/>create_area<br/>delete_area<br/>set_area_protection"]
    end
    
    subgraph "Platform Detection"
        DETECT["Compile-time Detection<br/>_WIN32 / _WIN64<br/>__unix__ / __APPLE__<br/>__HAIKU__"]
    end
    
    subgraph "Higher Layers"
        JITALLOC["JitAllocator<br/>Uses VirtMem for<br/>page allocation"]
    end
    
    DETECT --> WIN
    DETECT --> POSIX
    DETECT --> HAIKU
    
    WIN --> API
    POSIX --> API
    HAIKU --> API
    
    API --> JITALLOC
```

**Diagram: VirtMem platform abstraction architecture**

The layer provides these core operations:

| Operation | Purpose | Windows | POSIX | Haiku |
|-----------|---------|---------|-------|-------|
| **alloc** | Allocate memory pages | `VirtualAlloc` | `mmap` | `create_area` |
| **release** | Free allocated pages | `VirtualFree` | `munmap` | `delete_area` |
| **protect** | Change page permissions | `VirtualProtect` | `mprotect` | `set_area_protection` |
| **getInfo** | Query memory info | `GetSystemInfo` | `sysconf` | `B_PAGE_SIZE` |

**Sources:** [asmjit/core/virtmem.h:202](), [asmjit/core/virtmem.cpp:203](), [CMakeLists.txt:450-500]()

---

## Platform-Specific Implementations

### Windows Implementation

On Windows platforms, `VirtMem` uses the Win32 API for memory management. The implementation detects Windows through the `_WIN32` or `_WIN64` preprocessor macros.

```mermaid
graph LR
    VIRTMEM["VirtMem::alloc()"]
    VIRTUALALLOC["VirtualAlloc()"]
    PAGES["Memory Pages<br/>RW or RX"]
    
    VIRTMEM -->|"flags, size"| VIRTUALALLOC
    VIRTUALALLOC -->|"allocates"| PAGES
    
    PARAMS["Parameters<br/>• lpAddress = NULL<br/>• dwSize = aligned size<br/>• flAllocationType = MEM_COMMIT | MEM_RESERVE<br/>• flProtect = PAGE_READWRITE | PAGE_EXECUTE_READ"]
    
    PARAMS -.configures.-> VIRTUALALLOC
```

**Diagram: Windows VirtMem allocation flow**

Key Windows-specific details:
- Uses `VirtualAlloc` with `MEM_COMMIT | MEM_RESERVE` for combined reservation and commitment [asmjit/core/virtmem.cpp:203]().
- `VirtualFree` with `MEM_RELEASE` releases entire regions.
- `VirtualProtect` modifies page protection after allocation.
- Page size obtained via `GetSystemInfo()` [asmjit/core/virtmem.cpp:203]().
- No external dependencies required [CMakeLists.txt:450-454]().

**Sources:** [CMakeLists.txt:450-454](), [asmjit/core/virtmem.cpp:203]()

### POSIX Implementation

POSIX systems (Linux, BSD, macOS) use the standard `mmap` interface. This implementation is used when neither Windows nor Haiku is detected.

```mermaid
graph TB
    VIRTMEM["VirtMem::alloc()"]
    MMAP["mmap()"]
    FD["File Descriptor<br/>-1 (anonymous)<br/>or shm_open()"]
    PAGES["Memory Pages"]
    
    VIRTMEM --> FD
    FD --> MMAP
    MMAP --> PAGES
    
    FLAGS["mmap Flags<br/>• PROT_READ | PROT_WRITE<br/>• MAP_PRIVATE | MAP_ANONYMOUS<br/>• fd = -1 or from shm_open"]
    
    FLAGS -.configures.-> MMAP
    
    MUNMAP["munmap()"]
    MPROTECT["mprotect()"]
    
    PAGES -->|"release"| MUNMAP
    PAGES -->|"protect"| MPROTECT
```

**Diagram: POSIX VirtMem memory operations**

Key POSIX-specific details:
- Anonymous mappings use `MAP_ANONYMOUS` with file descriptor `-1` [asmjit/core/virtmem.cpp:203]().
- Page size obtained via `sysconf(_SC_PAGESIZE)`.
- `MAP_PRIVATE` ensures copy-on-write semantics.
- `PROT_READ`, `PROT_WRITE`, `PROT_EXEC` flags for permissions.
- Requires `libc` dependency on all POSIX systems [CMakeLists.txt:463-482]().
- May require `libpthread` dependency, detected at configure time [CMakeLists.txt:468-482]().

**Sources:** [CMakeLists.txt:463-482](), [asmjit/core/virtmem.cpp:203]()

### Haiku Implementation

Haiku OS uses its native area-based memory management API rather than POSIX `mmap`.

Key Haiku-specific details:
- Uses `create_area()` instead of `mmap` [asmjit/core/virtmem.cpp:203]().
- `delete_area()` for deallocation.
- `set_area_protection()` for permission changes.
- Requires linking against `libroot` (Haiku's equivalent of `libc`) [CMakeLists.txt:459-462]().

**Sources:** [CMakeLists.txt:459-462](), [asmjit/core/virtmem.cpp:203]()

---

## Dual Mapping and W^X Security

The Virtual Memory Layer supports dual mapping, a technique where the same physical memory is mapped to two different virtual addresses with different permissions. This satisfies Write XOR Execute (W^X) security requirements on modern operating systems.

```mermaid
graph TB
    subgraph "Physical Memory"
        PHYS["Physical Page<br/>Code bytes"]
    end
    
    subgraph "Virtual Address Space"
        RW["RW Virtual Address<br/>Used for code generation<br/>Writable but not executable"]
        RX["RX Virtual Address<br/>Used for execution<br/>Executable but not writable"]
    end
    
    PHYS -.maps to.-> RW
    PHYS -.maps to.-> RX
    
    CODEGEN["Code Generation<br/>Write via RW address"]
    EXECUTE["Code Execution<br/>Execute via RX address"]
    
    CODEGEN --> RW
    RX --> EXECUTE
    
    RW -.same physical memory.-> RX
```

**Diagram: Dual mapping for W^X compliance**

The dual mapping is created differently per platform:
- **Linux/NetBSD with SHM_OPEN**: Uses `shm_open()` to create a memory descriptor, then maps it twice with different permissions [CMakeLists.txt:484-499]().
- **Other POSIX**: May use `memfd_create()` or fall back to single mapping with permission toggling.
- **Windows**: Uses `MapViewOfFile()` on file mapping objects.
- **Haiku**: Uses area cloning with `clone_area()`.

`JitAllocator` manages the dual mapping lifecycle and provides both pointers to users via the `JitAllocator::Span` structure [asmjit/core/jitallocator.h:171-172]().

**Sources:** [CMakeLists.txt:484-499](), [asmjit/core/jitallocator.h:171-172]()

---

## SHM_OPEN Support

On Linux and NetBSD systems, `VirtMem` can optionally use `shm_open()` for creating shared memory objects that enable dual mapping. This feature is enabled by default but can be disabled via build configuration.

```mermaid
graph TB
    CHECK["Configure-time Check<br/>ASMJIT_NO_SHM_OPEN=OFF"]
    
    SHM_TEST["Test Compilation<br/>shm_open() availability"]
    
    LIBC_HAS["libc provides shm_open()"]
    NEED_LIBRT["Needs librt"]
    
    CHECK --> SHM_TEST
    SHM_TEST --> LIBC_HAS
    SHM_TEST --> NEED_LIBRT
    
    LIBC_HAS -->|"no extra dependency"| ENABLED["SHM_OPEN Enabled"]
    NEED_LIBRT -->|"link librt"| ENABLED
    
    DISABLED["ASMJIT_NO_SHM_OPEN=ON"]
    DISABLED -->|"disables feature"| FALLBACK["Use fallback method"]
```

**Diagram: SHM_OPEN feature detection flow**

The detection process:
1. **Platform check**: Only enabled on Linux and NetBSD by default [CMakeLists.txt:484-486]().
2. **Compilation test**: CMake attempts to compile a test program using `shm_open()` [CMakeLists.txt:487-493]().
3. **Dependency resolution**: If `shm_open()` is not in `libc`, links against `librt` [CMakeLists.txt:494-498]().
4. **Fallback**: If disabled or unavailable, `VirtMem` uses alternative dual mapping strategies.

**Sources:** [CMakeLists.txt:71](), [CMakeLists.txt:484-499]()

### Build Configuration

The `SHM_OPEN` feature is controlled by:
```cmake
option(ASMJIT_NO_SHM_OPEN "Disable the use of shm_open() (some platforms have better options)" OFF)
```
When `ASMJIT_NO_SHM_OPEN` is `ON`, the preprocessor macro `-DASMJIT_NO_SHM_OPEN` is added to compiler flags, causing `VirtMem` to exclude `shm_open()` code paths at compile time [CMakeLists.txt:71](), [CMakeLists.txt:506-508]().

**Sources:** [CMakeLists.txt:71](), [CMakeLists.txt:506-508]()

---

## Memory Protection Flags

`VirtMem` uses platform-independent flags internally that map to OS-specific permission constants.

| AsmJit Flag | Windows | POSIX | Purpose |
|-------------|---------|-------|---------|
| `kAccessRead` | `PAGE_READONLY` | `PROT_READ` | Read-only access |
| `kAccessWrite` | `PAGE_READWRITE` | `PROT_READ \| PROT_WRITE` | Read and write |
| `kAccessExecute` | `PAGE_EXECUTE` | `PROT_EXEC` | Execute-only |
| `kAccessReadWrite` | `PAGE_READWRITE` | `PROT_READ \| PROT_WRITE` | Read and write |
| `kAccessReadExecute` | `PAGE_EXECUTE_READ` | `PROT_READ \| PROT_EXEC` | Read and execute |

The `protect()` function translates these flags to the appropriate OS-specific constants before calling the underlying system API [asmjit/core/virtmem.cpp:203]().

**Sources:** [asmjit/core/virtmem.h:202](), [asmjit/core/virtmem.cpp:203]()

---

## Thread Safety and Synchronization

The Virtual Memory Layer itself is stateless and does not require internal synchronization. Thread safety is provided by:
1. **OS guarantees**: System calls like `mmap`, `VirtualAlloc`, etc. are thread-safe.
2. **Higher-layer locking**: `JitAllocator` implements mutex protection when managing allocated pages.
3. **pthread dependency**: Required for higher layers' synchronization primitives [CMakeLists.txt:468-482]().

If `libc` doesn't provide pthread functions, AsmJit links explicitly against `libpthread` [CMakeLists.txt:477-480]().

**Sources:** [CMakeLists.txt:468-482]()

---

## Page Size Detection

Each platform provides page size information differently:

```mermaid
graph LR
    QUERY["VirtMem::getInfo()"]
    
    WIN_GSI["Windows:<br/>GetSystemInfo()"]
    POSIX_SC["POSIX:<br/>sysconf(_SC_PAGESIZE)"]
    HAIKU_PS["Haiku:<br/>B_PAGE_SIZE constant"]
    
    QUERY --> WIN_GSI
    QUERY --> POSIX_SC
    QUERY --> HAIKU_PS
    
    WIN_GSI --> PAGESIZE["Page Size<br/>Typically 4KB or 64KB"]
    POSIX_SC --> PAGESIZE
    HAIKU_PS --> PAGESIZE
```

**Diagram: Page size detection per platform**

`VirtMem` queries the system page size at initialization and uses it for aligning allocation sizes to page boundaries and computing allocation granularity [asmjit/core/virtmem.cpp:203]().

**Sources:** [asmjit/core/virtmem.cpp:203]()

---

## Build Configuration and Feature Flags

The Virtual Memory Layer can be completely disabled at build time.

### ASMJIT_NO_JIT Option

```cmake
option(ASMJIT_NO_JIT "Disable VirtMem, JitAllocator, and JitRuntime at build time" OFF)
```
When `ASMJIT_NO_JIT` is enabled:
- `VirtMem`, `JitAllocator`, and `JitRuntime` are excluded from compilation [CMakeLists.txt:514-524]().
- Code generation is limited to producing machine code buffers without execution support.
- Reduces binary size and eliminates system dependencies [CMakeLists.txt:75]().

**Sources:** [CMakeLists.txt:75](), [CMakeLists.txt:514-524]()

---

## Integration with JitAllocator

The Virtual Memory Layer serves as the foundation for `JitAllocator`'s page management.

```mermaid
graph TB
    JITALLOC["JitAllocator"]
    VIRTMEM["VirtMem"]
    
    ALLOC["allocate()<br/>Allocates memory spans"]
    RELEASE["release()<br/>Frees memory spans"]
    PROTECT["protect()<br/>Changes permissions"]
    
    JITALLOC -->|"calls for large blocks"| ALLOC
    JITALLOC -->|"calls when freeing"| RELEASE
    JITALLOC -->|"calls for dual mapping"| PROTECT
    
    ALLOC --> VIRTMEM
    RELEASE --> VIRTMEM
    PROTECT --> VIRTMEM
    
    PAGES["Virtual Memory Pages"]
    VIRTMEM --> PAGES
```

**Diagram: VirtMem and JitAllocator interaction**

`VirtMem` provides the primitive operations, while `JitAllocator` adds sub-page allocation via bitmap tracking and memory pooling [asmjit/core/jitallocator.h:1-172]().

**Sources:** [asmjit/core/virtmem.h:202](), [asmjit/core/jitallocator.h:171-172]()

---

## Source Files

The Virtual Memory Layer implementation consists of:

| File | Purpose |
|------|---------|
| [asmjit/core/virtmem.h:1-202]() | Public API declarations, flag constants, function prototypes |
| [asmjit/core/virtmem.cpp:1-203]() | Platform-specific implementations, OS detection, error handling |
| [asmjit/core/osutils.h:1-181]() | OS utility helpers used by VirtMem |
| [asmjit/core/osutils.cpp:1-180]() | OS utility implementations |

**Sources:** [CMakeLists.txt:180-203]()

---

# Page: JIT Allocator

# JIT Allocator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [asmjit/core.h](asmjit/core.h)

</details>



## Purpose and Scope

The `JitAllocator` provides a malloc-like memory allocation API for managing executable code pages. It sits between the low-level [Virtual Memory Layer](#3.1) (which abstracts OS-specific virtual memory operations) and the high-level [JIT Runtime](#3.3) (which manages code lifecycle). The allocator implements page-based memory management with dual mapping support to satisfy modern W^X (Write XOR Execute) security requirements, allowing the same physical memory to be mapped twice—once as writable for code generation and once as executable for code execution.

This page covers the `JitAllocator` class, its internal structures (`Span`, bitset tracking), and the dual mapping mechanism. For OS-specific virtual memory primitives, see [Virtual Memory Layer](#3.1). For the high-level code management interface, see [JIT Runtime](#3.3).

---

## Architecture Overview

The `JitAllocator` provides an abstraction layer that manages executable memory pages efficiently while maintaining W^X security compliance across different operating systems.

### Position in Memory Management Stack

```mermaid
graph TB
    VirtMem["VirtMem namespace<br/>(OS abstraction)"]
    JitAllocator["JitAllocator class<br/>(Page management)"]
    JitRuntime["JitRuntime class<br/>(Code lifecycle)"]
    UserCode["User Code"]
    
    VirtMem -->|"alloc/release dual pages"| JitAllocator
    JitAllocator -->|"provides malloc-like API"| JitRuntime
    JitRuntime -->|"add/release functions"| UserCode
    
    subgraph "Dual Mapping"
        RW["RW Page<br/>(write code)"]
        RX["RX Page<br/>(execute code)"]
        RW -.->|"same physical memory"| RX
    end
    
    JitAllocator -->|"manages"| RW
    JitAllocator -->|"manages"| RX
```

**Sources:** [CMakeLists.txt:75-75](), [asmjit/core/jitallocator.h:172-172](), [asmjit/core/jitallocator.cpp:171-171]()

---

## Core Components

### JitAllocator Class

The `JitAllocator` class is the central component that provides memory allocation and deallocation services for executable code.

```mermaid
graph LR
    JitAllocator["JitAllocator"]
    
    subgraph "Public API"
        alloc["alloc()"]
        release["release()"]
        shrink["shrink()"]
        query["query()"]
    end
    
    subgraph "Internal State"
        options["Options"]
        blockSize["blockSize"]
        granularity["granularity"]
        fillPattern["fillPattern"]
    end
    
    subgraph "Page Management"
        blocks["Block list"]
        bitsets["BitSet tracking"]
        spans["Span structures"]
    end
    
    JitAllocator --> alloc
    JitAllocator --> release
    JitAllocator --> shrink
    JitAllocator --> query
    
    JitAllocator --> options
    JitAllocator --> blockSize
    JitAllocator --> granularity
    JitAllocator --> fillPattern
    
    JitAllocator --> blocks
    JitAllocator --> bitsets
    JitAllocator --> spans
```

**Key Methods:**
- `alloc()` - Allocates a block of executable memory [asmjit/core/jitallocator.h:172-172]()
- `release()` - Releases previously allocated memory [asmjit/core/jitallocator.h:172-172]()
- `shrink()` - Shrinks an allocated block [asmjit/core/jitallocator.h:172-172]()
- `query()` - Queries information about an allocated block [asmjit/core/jitallocator.h:172-172]()

**Sources:** [asmjit/core/jitallocator.h:172-172](), [asmjit/core/jitallocator.cpp:171-171]()

---

### JitAllocator::Span Structure

The `Span` structure represents a single allocation within the allocator, containing both RW (writable) and RX (executable) pointers to the same physical memory.

```mermaid
graph TB
    Span["JitAllocator::Span"]
    
    subgraph "Dual Pointers"
        rx["rx pointer<br/>(executable view)"]
        rw["rw pointer<br/>(writable view)"]
    end
    
    PhysicalMem["Physical Memory Page"]
    
    Span --> rx
    Span --> rw
    
    rx -.->|"maps to"| PhysicalMem
    rw -.->|"maps to"| PhysicalMem
    
    subgraph "W^X Security"
        Write["Write via rw<br/>(generate code)"]
        Execute["Execute via rx<br/>(run code)"]
    end
    
    rw --> Write
    rx --> Execute
```

**Structure Members:**
- `rx` - Pointer to executable (read+execute) view of the memory [asmjit/core/jitallocator.h:172-172]()
- `rw` - Pointer to writable (read+write) view of the memory [asmjit/core/jitallocator.h:172-172]()

Both pointers reference the same underlying physical memory but with different virtual addresses and permissions.

**Sources:** [asmjit/core/jitallocator.h:172-172]()

---

## Dual Mapping Implementation

Dual mapping is the core security feature that allows AsmJit to comply with modern W^X requirements where memory pages cannot be simultaneously writable and executable.

### Dual Mapping Mechanism

```mermaid
graph TB
    subgraph "Virtual Address Space"
        VA1["Virtual Address 1<br/>RW permissions"]
        VA2["Virtual Address 2<br/>RX permissions"]
    end
    
    subgraph "Physical Memory"
        PM["Physical Page<br/>(machine code)"]
    end
    
    subgraph "Page Table"
        PTE1["PTE: VA1 -> PM<br/>flags: RW-"]
        PTE2["PTE: VA2 -> PM<br/>flags: R-X"]
    end
    
    VA1 -->|"page table lookup"| PTE1
    VA2 -->|"page table lookup"| PTE2
    
    PTE1 -->|"maps to"| PM
    PTE2 -->|"maps to"| PM
    
    subgraph "Code Generation Flow"
        Gen["1. Write code to RW address"]
        Exec["2. Execute code at RX address"]
    end
    
    VA1 -.->|"used in"| Gen
    VA2 -.->|"used in"| Exec
```

### Platform-Specific Implementation

The dual mapping technique varies by operating system:

| Platform | Implementation Method | VirtMem Function |
|----------|----------------------|------------------|
| **Linux/NetBSD** | `shm_open()` with `mmap()` twice | Requires librt if not in libc [CMakeLists.txt:484-499]() |
| **Other POSIX** | `MAP_JIT` flag (macOS) or anonymous mapping | Platform-specific flags [asmjit/core/virtmem.h:203-203]() |
| **Windows** | Separate allocations with manual sync | `VirtualAlloc()` [asmjit/core/virtmem.cpp:202-202]() |
| **Haiku** | Area-based memory management | `create_area()` [asmjit/core/virtmem.cpp:202-202]() |

**Sources:** [CMakeLists.txt:484-499](), [asmjit/core/virtmem.h:203-203](), [asmjit/core/virtmem.cpp:202-202]()

### W^X Security Compliance

```mermaid
graph LR
    subgraph "Traditional JIT (Insecure)"
        TradAlloc["Allocate RWX page"]
        TradWrite["Write code"]
        TradExec["Execute directly"]
        
        TradAlloc --> TradWrite
        TradWrite --> TradExec
    end
    
    subgraph "AsmJit Dual Mapping (Secure)"
        DualAlloc["Allocate dual mapping<br/>RW + RX"]
        DualWrite["Write code via RW"]
        DualExec["Execute via RX"]
        
        DualAlloc --> DualWrite
        DualWrite -.->|"memory barrier"| DualExec
    end
    
    style TradAlloc fill:#fee
    style DualAlloc fill:#efe
```

The dual mapping approach ensures:
- **Write Operations**: Only possible through RW mapping [asmjit/core/jitallocator.cpp:171-171]()
- **Execute Operations**: Only possible through RX mapping [asmjit/core/jitallocator.cpp:171-171]()
- **No RWX Pages**: No page is simultaneously writable and executable
- **Memory Consistency**: Changes written to RW are visible at RX (same physical memory)

**Sources:** [asmjit/core/jitallocator.cpp:171-171](), [asmjit/core/virtmem.cpp:202-202]()

---

## Page Management

The `JitAllocator` manages memory in fixed-size blocks, tracking used and free regions within each block using bitsets.

### Block and Allocation Structure

```mermaid
graph TB
    subgraph "JitAllocator"
        BlockList["Block List"]
        AllocGran["Allocation Granularity<br/>(default: 64 bytes)"]
        BlockSize["Block Size<br/>(default: 65536 bytes)"]
    end
    
    subgraph "Block Structure"
        Block1["Block 1"]
        Block2["Block 2"]
        Block3["Block N"]
        
        BlockList --> Block1
        BlockList --> Block2
        BlockList --> Block3
    end
    
    subgraph "Block 1 Details"
        RWPtr["RW pointer"]
        RXPtr["RX pointer"]
        BitSet["BitSet<br/>(usage tracking)"]
        Size["Block size"]
        
        Block1 --> RWPtr
        Block1 --> RXPtr
        Block1 --> BitSet
        Block1 --> Size
    end
    
    subgraph "BitSet Structure"
        Bit0["Bit 0: used"]
        Bit1["Bit 1: free"]
        Bit2["Bit 2: free"]
        Bit3["Bit 3: used"]
        BitN["Bit N"]
        
        BitSet --> Bit0
        BitSet --> Bit1
        BitSet --> Bit2
        BitSet --> Bit3
        BitSet --> BitN
    end
```

**Sources:** [asmjit/core/jitallocator.cpp:171-171](), [asmjit/support/arenabitset_p.h:208-208]()

### Allocation Algorithm

The allocator uses a first-fit strategy to find free regions within existing blocks [asmjit/core/jitallocator.cpp:171-171]:

```mermaid
graph TB
    Start["alloc(size) called"]
    CalcUnits["Calculate required units<br/>units = ceil(size / granularity)"]
    SearchBlocks["Search existing blocks"]
    
    CheckBlock{"Block has<br/>continuous<br/>free bits?"}
    MarkUsed["Mark bits as used in BitSet"]
    ReturnSpan["Return Span with<br/>RW and RX pointers"]
    
    NextBlock["Try next block"]
    HasMore{"More<br/>blocks?"}
    
    AllocNew["Allocate new block<br/>via VirtMem"]
    InitBlock["Initialize block<br/>with BitSet"]
    
    Start --> CalcUnits
    CalcUnits --> SearchBlocks
    SearchBlocks --> CheckBlock
    
    CheckBlock -->|"Yes"| MarkUsed
    CheckBlock -->|"No"| NextBlock
    
    MarkUsed --> ReturnSpan
    
    NextBlock --> HasMore
    HasMore -->|"Yes"| CheckBlock
    HasMore -->|"No"| AllocNew
    
    AllocNew --> InitBlock
    InitBlock --> MarkUsed
```

**Allocation Steps:**
1. Calculate required units based on size and granularity
2. Search existing blocks for contiguous free bits
3. If found, mark bits as used and return pointers
4. If not found, allocate a new block from VirtMem
5. Initialize the new block's tracking structures
6. Mark the required bits as used
7. Return `Span` with both RW and RX pointers

**Sources:** [asmjit/core/jitallocator.cpp:171-171]()

---

## BitSet Tracking

The allocator uses bitsets to track which portions of each block are allocated or free. Each bit represents one allocation unit (granule).

### BitSet Layout

```mermaid
graph LR
    subgraph "Memory Block (65536 bytes)"
        subgraph "Granule 0 (64 bytes)"
            G0["Bit 0 = 1<br/>(used)"]
        end
        subgraph "Granule 1 (64 bytes)"
            G1["Bit 1 = 0<br/>(free)"]
        end
        subgraph "Granule 2 (64 bytes)"
            G2["Bit 2 = 0<br/>(free)"]
        end
        subgraph "Granule 3 (64 bytes)"
            G3["Bit 3 = 1<br/>(used)"]
        end
        subgraph "..."
            GN["Bit N"]
        end
    end
    
    BitSetArray["BitSet Array<br/>(1024 bits for 64K block)"]
    
    G0 --> BitSetArray
    G1 --> BitSetArray
    G2 --> BitSetArray
    G3 --> BitSetArray
    GN --> BitSetArray
```

**BitSet Operations:**

| Operation | Purpose | Complexity |
|-----------|---------|-----------|
| `setBit(index)` | Mark granule as used | O(1) [asmjit/support/arenabitset_p.h:208-208]() |
| `clearBit(index)` | Mark granule as free | O(1) [asmjit/support/arenabitset_p.h:208-208]() |
| `findContiguousFree(count)` | Find N consecutive free bits | O(n) [asmjit/support/arenabitset.cpp:207-207]() |
| `testBit(index)` | Check if granule is used | O(1) [asmjit/support/arenabitset_p.h:208-208]() |

**Sources:** [asmjit/support/arenabitset_p.h:208-208](), [asmjit/support/arenabitset.cpp:207-207]()

### Deallocation Process

```mermaid
graph TB
    ReleaseStart["release(rx) called"]
    FindBlock["Find block containing rx pointer"]
    CalcOffset["Calculate offset within block"]
    CalcBitIndex["Calculate bit index<br/>index = offset / granularity"]
    
    ClearBits["Clear bits in BitSet"]
    CheckEmpty{"Block<br/>completely<br/>free?"}
    
    FreeBlock["Free entire block<br/>via VirtMem"]
    KeepBlock["Keep block for reuse"]
    Done["Done"]
    
    ReleaseStart --> FindBlock
    FindBlock --> CalcOffset
    CalcOffset --> CalcBitIndex
    CalcBitIndex --> ClearBits
    
    ClearBits --> CheckEmpty
    CheckEmpty -->|"Yes"| FreeBlock
    CheckEmpty -->|"No"| KeepBlock
    
    FreeBlock --> Done
    KeepBlock --> Done
```

**Deallocation Steps:**
1. Locate the block containing the memory address [asmjit/core/jitallocator.cpp:171-171]()
2. Calculate the offset within the block
3. Convert offset to bit index in the BitSet
4. Clear the corresponding bits
5. Check if the entire block is now free
6. If completely free, release the block to VirtMem
7. Otherwise, keep the block for future allocations

**Sources:** [asmjit/core/jitallocator.cpp:171-171]()

---

## Integration with Other Components

### VirtMem Integration

The `JitAllocator` relies on `VirtMem` for low-level memory operations:

```mermaid
graph TB
    JitAllocator["JitAllocator"]
    
    subgraph "VirtMem Functions"
        allocDualMapping["allocDualMapping()"]
        releaseDualMapping["releaseDualMapping()"]
        protectJitMemory["protectJitMemory()"]
    end
    
    subgraph "OS Layer"
        Windows["Windows: VirtualAlloc"]
        POSIX["POSIX: mmap"]
        Haiku["Haiku: create_area"]
    end
    
    JitAllocator -->|"allocate new block"| allocDualMapping
    JitAllocator -->|"free unused block"| releaseDualMapping
    JitAllocator -->|"change permissions"| protectJitMemory
    
    allocDualMapping --> Windows
    allocDualMapping --> POSIX
    allocDualMapping --> Haiku
    
    releaseDualMapping --> Windows
    releaseDualMapping --> POSIX
    releaseDualMapping --> Haiku
```

**Sources:** [asmjit/core/virtmem.h:203-203](), [asmjit/core/virtmem.cpp:202-202](), [asmjit/core/jitallocator.cpp:171-171]()

### JitRuntime Integration

The `JitRuntime` uses `JitAllocator` to manage code storage:

```mermaid
graph TB
    CodeHolder["CodeHolder<br/>(contains generated code)"]
    JitRuntime["JitRuntime"]
    JitAllocator["JitAllocator"]
    
    UserAdd["User: runtime.add(&holder)"]
    
    UserAdd --> JitRuntime
    
    JitRuntime -->|"1. get code size"| CodeHolder
    JitRuntime -->|"2. allocate memory"| JitAllocator
    
    JitAllocator -->|"3. return Span<br/>(rw, rx pointers)"| JitRuntime
    
    JitRuntime -->|"4. copy code to rw"| CodeHolder
    JitRuntime -->|"5. relocate"| CodeHolder
    JitRuntime -->|"6. return rx function pointer"| UserAdd
    
    subgraph "Memory Flow"
        AllocSpan["Span allocated"]
        CodeWrite["Code written to rw"]
        CodeExec["Code executed via rx"]
        
        AllocSpan --> CodeWrite
        CodeWrite --> CodeExec
    end
```

**Sources:** [asmjit/core/jitruntime.h:174-174](), [asmjit/core/jitruntime.cpp:173-173](), [asmjit/core/jitallocator.h:172-172]()

---

## Configuration and Options

### JitAllocator Options

The `JitAllocator` can be configured with various options to control its behavior [asmjit/core/jitallocator.h:172-172]:

| Option | Purpose | Default Value |
|--------|---------|---------------|
| **Block Size** | Size of each memory block | 65536 bytes (64 KB) |
| **Granularity** | Minimum allocation unit | 64 bytes |
| **Fill Pattern** | Pattern to fill freed memory (debugging) | 0xCC |
| **Use Dual Mapping** | Enable/disable W^X dual mapping | Platform-dependent |
| **Custom Allocator** | Use custom VirtMem implementation | Default VirtMem |

**Sources:** [asmjit/core/jitallocator.h:172-172]()

### Build-Time Configuration

The JitAllocator can be disabled entirely at build time:

```cmake
# Disable JIT features including JitAllocator
option(ASMJIT_NO_JIT "Disable VirtMem, JitAllocator, and JitRuntime" OFF)
```

When `ASMJIT_NO_JIT` is set to `ON`, the entire JIT memory management subsystem is excluded from the build [CMakeLists.txt:75-75]().

**Sources:** [CMakeLists.txt:75-75](), [CMakeLists.txt:514-514]()

---

## Thread Safety

The `JitAllocator` provides thread-safe operations through internal locking mechanisms [asmjit/core/jitallocator.cpp:171-171]:

```mermaid
graph TB
    Thread1["Thread 1<br/>alloc()"]
    Thread2["Thread 2<br/>alloc()"]
    Thread3["Thread 3<br/>release()"]
    
    Mutex["Internal Mutex"]
    
    CriticalSection["Critical Section:<br/>- Block list access<br/>- BitSet modifications<br/>- VirtMem calls"]
    
    Thread1 -->|"acquire"| Mutex
    Thread2 -->|"wait"| Mutex
    Thread3 -->|"wait"| Mutex
    
    Mutex -->|"protects"| CriticalSection
    
    CriticalSection -->|"release"| Mutex
```

**Thread Safety Guarantees:**
- All public methods are thread-safe.
- Internal state is protected by a mutex.
- Multiple threads can allocate/release simultaneously.

**Sources:** [asmjit/core/jitallocator.cpp:171-171]()

---

## Error Handling

The `JitAllocator` returns error codes for operations that can fail [asmjit/core/jitallocator.h:172-172]:

| Error Condition | Error Code | Cause |
|----------------|------------|-------|
| Out of memory | `kErrorOutOfMemory` | VirtMem allocation failed |
| Invalid address | `kErrorInvalidArgument` | Address not managed by allocator |
| Invalid size | `kErrorInvalidArgument` | Size is zero or too large |
| Already released | `kErrorInvalidState` | Memory was already freed |

**Sources:** [asmjit/core/jitallocator.h:172-172](), [asmjit/core/globals.h:166-166]()

---

## Platform-Specific Behavior

### Linux and NetBSD with SHM_OPEN

On Linux and NetBSD systems, the allocator can use `shm_open()` for more efficient dual mapping [CMakeLists.txt:484-499]():

```mermaid
graph TB
    ShmOpen["shm_open()<br/>Create shared memory object"]
    Ftruncate["ftruncate()<br/>Set size"]
    Mmap1["mmap() #1<br/>MAP_SHARED, PROT_READ|PROT_WRITE"]
    Mmap2["mmap() #2<br/>MAP_SHARED, PROT_READ|PROT_EXEC"]
    ShmUnlink["shm_unlink()<br/>Remove object"]
    
    ShmOpen --> Ftruncate
    Ftruncate --> Mmap1
    Ftruncate --> Mmap2
    Mmap1 -.->|"RW pointer"| Done
    Mmap2 -.->|"RX pointer"| Done
    Ftruncate --> ShmUnlink
    
    Done["Both map same backing store"]
```

This can be disabled with the `ASMJIT_NO_SHM_OPEN` build option [CMakeLists.txt:71-71]().

**Sources:** [CMakeLists.txt:71-71](), [CMakeLists.txt:484-499](), [CMakeLists.txt:506-508]()

### Dependency on librt

On some Linux systems, `shm_open()` requires linking with `librt` [CMakeLists.txt:484-499]():

```cmake
# Check if shm_open is in libc or requires librt
check_cxx_source_compiles("..." ASMJIT_LIBC_HAS_LIBRT)
if (NOT ASMJIT_LIBC_HAS_LIBRT)
    list(APPEND ASMJIT_LIBS rt)
endif()
```

**Sources:** [CMakeLists.txt:484-499]()

---

## Memory Debugging

### Fill Patterns

When memory is released, it can be filled with a specific pattern (default `0xCC`, an `INT3` instruction on x86) to detect use-after-free bugs [asmjit/core/jitallocator.cpp:171-171]:

```mermaid
graph LR
    Allocated["Allocated Memory<br/>(contains code)"]
    Released["Released Memory<br/>(filled with 0xCC)"]
    UseAfterFree["Use After Free<br/>(crashes on 0xCC)"]
    
    Allocated -->|"release()"| Released
    Released -.->|"invalid access"| UseAfterFree
    
    style UseAfterFree fill:#fee
```

**Sources:** [asmjit/core/jitallocator.cpp:171-171]()

---

## Performance Considerations

### Memory Overhead

The overhead is minimal:
- **BitSet**: 1 bit per granule (1/512 = 0.2% for 64-byte granules) [asmjit/core/jitallocator.cpp:171-171]().
- **Metadata**: Fixed per block (~200 bytes for headers and pointers).
- **Total Overhead**: Typically under 2% of allocated memory.

**Sources:** [asmjit/core/jitallocator.cpp:171-171]()

---

# Page: JIT Runtime

# JIT Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakePresets.json](CMakePresets.json)
- [README.md](README.md)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)
- [asmjit/core.h](asmjit/core.h)

</details>



## Purpose and Scope

This document describes the `JitRuntime` class, which provides a high-level interface for managing the lifecycle of JIT-compiled executable code. `JitRuntime` implements the `Target` interface and serves as the primary mechanism for adding generated code to executable memory and releasing it when no longer needed. It abstracts the complexities of the underlying memory allocation, relocation, and security compliance (W^X).

For information about the underlying memory allocation mechanisms, see [JIT Allocator](#3.2). For OS-level virtual memory primitives, see [Virtual Memory Layer](#3.1).

Sources: [asmjit/core.h:53-59](), [asmjit/core/jitruntime.h:18-40]()

## Overview

`JitRuntime` is the highest level abstraction in AsmJit's memory management architecture. It provides a user-friendly API for managing executable code by internally using `JitAllocator` to handle the complexities of executable memory allocation, dual mapping, and platform-specific requirements.

The primary responsibilities of `JitRuntime` include:
- Accepting generated code from `CodeHolder` instances.
- Allocating executable memory through `JitAllocator`.
- Performing code relocation and fixup resolution via `CodeHolder::relocate_to_base`.
- Returning function pointers to executable code.
- Managing the lifecycle of executable code regions via `add()` and `release()`.
- Providing environment and architecture information via the `Target` interface.

Sources: [asmjit/core/jitruntime.h:35-70](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:20-37]()

## Architecture Overview

The following diagram illustrates `JitRuntime`'s position in the memory management hierarchy and its association with specific code entities.

**JIT Runtime System Architecture**
```mermaid
graph TB
    subgraph "User Space"
        USER["User Application"]
        CODE["CodeHolder<br/>(asmjit/core/codeholder.h)"]
        EMIT["BaseEmitter<br/>(asmjit/core/emitter.h)"]
    end
    
    subgraph "JIT Runtime Layer"
        JR["JitRuntime<br/>(asmjit/core/jitruntime.h)"]
        TARGET["Target Interface<br/>(asmjit/core/target.h)"]
    end
    
    subgraph "Memory Allocator Layer"
        JA["JitAllocator<br/>(asmjit/core/jitallocator.h)"]
        SPAN["JitAllocator::Span<br/>(RW + RX pointers)"]
    end
    
    subgraph "OS Abstraction Layer"
        VM["VirtMem<br/>(asmjit/core/virtmem.h)"]
    end
    
    subgraph "Executable Memory"
        RW["RW Pages<br/>(Writable)"]
        RX["RX Pages<br/>(Executable)"]
    end
    
    EMIT -->|writes to| CODE
    CODE -->|passed to| JR
    USER -->|calls add/release| JR
    JR --"implements"--> TARGET
    JR -->|uses| JA
    JA -->|allocates| SPAN
    SPAN -->|maps to| RW
    SPAN -->|maps to| RX
    JA -->|uses| VM
    JR -->|returns ptr to| RX
    RX -->|executed by| USER
```

Sources: [asmjit/core.h:53-72](), [asmjit/core/jitruntime.h:35-80](), [asmjit/core/jitallocator.h:110-130]()

## Core Components

### JitRuntime Class

The `JitRuntime` class is the primary entry point for JIT users. It maintains an internal `JitAllocator` to manage the pool of executable memory.

**Key Responsibilities:**

| Responsibility | Code Entity | Description |
|----------------|-------------|-------------|
| Code Addition | `add()` | Accepts `CodeHolder` and relocates code to executable memory. |
| Code Release | `release()` | Deallocates executable memory associated with a function pointer. |
| Environment | `environment()` | Returns `Environment` (Arch, ABI, Platform). |
| CPU Features | `cpu_features()` | Returns `CpuFeatures` detected at runtime. |

Sources: [asmjit/core/jitruntime.h:42-100](), [asmjit/core/jitruntime.cpp:15-50]()

### Target Interface Implementation

`JitRuntime` implements the `Target` interface, which provides metadata about the execution environment to emitters and `CodeHolder`.

**Natural Language to Code Entity Mapping: Target Interface**
```mermaid
graph LR
    subgraph "Interface (Natural Language)"
        T_DESC["Target Execution Context"]
        E_DESC["Environment Info"]
        F_DESC["Hardware Capabilities"]
    end
    
    subgraph "Code Entity Space"
        TARGET["asmjit::Target"]
        ENV["asmjit::Environment"]
        FEAT["asmjit::CpuFeatures"]
        JR["asmjit::JitRuntime"]
    end
    
    JR --"inherits"--> TARGET
    JR --"provides"--> ENV
    JR --"provides"--> FEAT
    T_DESC -.-> TARGET
    E_DESC -.-> ENV
    F_DESC -.-> FEAT
```

Sources: [asmjit/core/target.h:18-40](), [asmjit/core/jitruntime.h:42-60]()

## Code Lifecycle Management

### Adding Code to Runtime

The `add()` function performs the heavy lifting of transforming generated bytes into executable code.

**Code Addition Flow**
```mermaid
sequenceDiagram
    participant User
    participant JitRuntime
    participant CodeHolder
    participant JitAllocator
    
    User->>JitRuntime: add(&fnPtr, &codeHolder)
    JitRuntime->>CodeHolder: flatten()
    JitRuntime->>CodeHolder: resolve_cross_section_fixups()
    JitRuntime->>JitAllocator: alloc(&span, codeSize)
    JitAllocator-->>JitRuntime: Return RW/RX Span
    JitRuntime->>CodeHolder: relocate_to_base(span.rx())
    JitRuntime->>CodeHolder: copy_flattened_data(span.rw())
    JitRuntime-->>User: Success (fnPtr = span.rx())
```

**Process Steps:**
1. **Flattening**: `CodeHolder::flatten()` organizes multiple sections into a single linear buffer.
2. **Allocation**: `JitAllocator::alloc()` provides a dual-mapped memory span (one address for writing, one for execution).
3. **Relocation**: `CodeHolder::relocate_to_base()` adjusts instruction pointers and displacements to the target RX address.
4. **Serialization**: `CodeHolder::copy_flattened_data()` writes the final bytes into the RW (writable) mapping.

Sources: [asmjit/core/jitruntime.cpp:60-120](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:165-170]()

### Releasing Code

The `release()` function accepts the function pointer previously returned by `add()` and returns the memory to the `JitAllocator` pool.

Sources: [asmjit/core/jitruntime.cpp:130-150](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:169-169]()

## Environment and CPU Features

`JitRuntime` detects host capabilities at construction. This information is vital for `CodeHolder` to ensure the generated code is compatible with the CPU.

**Typical Initialization:**
```cpp
JitRuntime rt;
CodeHolder code;
// Initialize code holder with runtime's environment and detected CPU features
code.init(rt.environment(), rt.cpu_features()); 
```

Sources: [asmjit/core/jitruntime.h:75-90](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:82-82]()

## Memory Management and Security

### Dual Mapping (W^X)

To comply with modern security requirements (Write XOR Execute), `JitRuntime` leverages `JitAllocator`'s dual-mapping capability. It writes code to a writable virtual address while the CPU executes it from a separate read-execute address, both backed by the same physical memory.

Sources: [asmjit/core/jitallocator.h:110-140](), [asmjit/core/virtmem.h:20-50]()

## Error Handling

`JitRuntime` methods return `asmjit::Error`. Common error codes include:
- `kErrorOk`: Success.
- `kErrorOutOfMemory`: Failed to allocate executable memory.
- `kErrorInvalidState`: `CodeHolder` is not in a state that allows relocation (e.g., unresolved labels).

Sources: [asmjit/core/globals.h:150-200](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:65-69]()

## Thread Safety

- `JitRuntime::add()` and `JitRuntime::release()` are thread-safe as they synchronize access to the underlying `JitAllocator`.
- Multiple threads can execute the JIT-compiled functions concurrently without locks.
- `CodeHolder` is **not** thread-safe; it should be used by a single thread before being passed to `JitRuntime::add()`.

Sources: [asmjit/core/jitruntime.cpp:15-150](), [asmjit/core/jitallocator.cpp:20-100]()

## Build-Time Configuration

The JIT subsystem can be excluded for static analysis or non-JIT environments:

| Flag | Effect |
|------|--------|
| `ASMJIT_NO_JIT` | Disables `JitRuntime` and `JitAllocator` entirely. |
| `ASMJIT_STATIC` | Links AsmJit as a static library. |

Sources: [CMakePresets.json:26-27](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:61-61]()

---

# Page: Architecture Backends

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

# Page: X86/X64 Backend

# X86/X64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit/x86/x86assembler.cpp](asmjit/x86/x86assembler.cpp)
- [asmjit/x86/x86operand.cpp](asmjit/x86/x86operand.cpp)
- [asmjit/x86/x86operand.h](asmjit/x86/x86operand.h)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)
- [db/x86.js](db/x86.js)

</details>



The X86/X64 backend provides comprehensive support for Intel and AMD processors, implementing instruction encoding, operand validation, and register allocation for the x86 (32-bit) and x64 (64-bit) architectures. This backend handles thousands of instruction variants including legacy encodings, SSE, AVX, AVX2, AVX-512, and the newer APX extensions.

For information about the AArch64 backend, see [AArch64 Backend](#4.2). For the unified cross-platform API that abstracts over both backends, see [UniCompiler](#4.3).

## Backend Architecture Overview

The x86/x64 backend implements the three-level emitter abstraction defined by the core architecture: `x86::Assembler`, `x86::Builder`, and `x86::Compiler`. Each level provides increasing functionality while maintaining the same instruction encoding capabilities.

```mermaid
graph TB
    subgraph "Core Abstractions"
        BaseEmitter["BaseEmitter<br/>Abstract interface"]
        BaseAssembler["BaseAssembler<br/>Direct encoding"]
        BaseBuilder["BaseBuilder<br/>Node-based IR"]
        BaseCompiler["BaseCompiler<br/>Register allocation"]
        
        BaseEmitter --> BaseAssembler
        BaseAssembler --> BaseBuilder
        BaseBuilder --> BaseCompiler
    end
    
    subgraph "X86/X64 Implementation"
        X86Assembler["x86::Assembler<br/>Direct instruction emission"]
        X86Builder["x86::Builder<br/>IR manipulation"]
        X86Compiler["x86::Compiler<br/>Virtual register allocation"]
        
        BaseAssembler -.implements.-> X86Assembler
        BaseBuilder -.implements.-> X86Builder
        BaseCompiler -.implements.-> X86Compiler
    end
    
    subgraph "Instruction Database"
        InstDB["x86::InstDB<br/>Instruction metadata"]
        MainOpTable["main_opcode_table<br/>Normalized opcodes"]
        AltOpTable["alt_opcode_table<br/>Alternate encodings"]
        SigTable["Signature tables<br/>Operand validation"]
        RWInfo["Read/Write info<br/>Data flow analysis"]
        
        InstDB --> MainOpTable
        InstDB --> AltOpTable
        InstDB --> SigTable
        InstDB --> RWInfo
    end
    
    X86Assembler --> InstDB
    X86Builder --> InstDB
    X86Compiler --> InstDB
    
    subgraph "Code Generation Tools"
        TableGen["tablegen-x86.js<br/>Table generator"]
        ISAJSON["isa_x86.json<br/>Instruction Definitions"]
        
        ISAJSON --> TableGen
        TableGen -.generates.-> InstDB
    end
```

**Sources:** [asmjit/x86/x86assembler.cpp:16-21](), [tools/tablegen-x86.js:449-794](), [db/x86.js:25-25]()

## Instruction Database Structure

The x86 instruction database is stored in JSON format (`isa_x86.json`) and contains comprehensive information about each instruction variant. The database uses a group-based organization where related instructions are grouped together by category (e.g., GP, SIMD).

### Database Record Format

Each instruction record contains:
- **Instruction signature**: Specifies operands with access patterns (R/W/X).
- **Opcode encoding**: Byte sequences and encoding types (VEX/EVEX/legacy/REX).
- **CPU features**: Required instruction set extensions.
- **Architecture constraints**: x86, x64, or ANY.
- **I/O behavior**: FLAGS register read/write patterns (e.g., `OF=W SF=W ZF=W`).

For details, see [X86 Instruction Database](#4.1.1).

```mermaid
graph LR
    subgraph "JSON Record Structure"
        Record["Instruction Record"]
        
        Arch["Architecture field<br/>any/x86/x64"]
        Signature["Instruction signature<br/>'any': 'add x:r8/m8, r8'"]
        Opcode["Opcode field<br/>'op': '[MR] 00 /r'"]
        IO["I/O field<br/>'io': 'OF=W SF=W'"]
        
        Record --> Arch
        Record --> Signature
        Record --> Opcode
        Record --> IO
    end
    
    subgraph "Operand Groups"
        Groups["Operand substitution<br/>rv/ry/xy/xyz"]
        Expansion["Multiple variants<br/>r16/r32/r64"]
        
        Signature --> Groups
        Groups --> Expansion
    end
```

**Sources:** [db/isa_x86.json:3-21](), [db/x86.js:30-64](), [db/x86.js:180-215]()

## Table Generation Pipeline

The `tablegen-x86.js` script converts the JSON instruction database into optimized C++ tables. This process involves parsing, normalization, deduplication, and index generation for efficient runtime lookups.

For details, see [X86 Table Generation System](#4.1.2).

### Table Generation Process

The generation process follows these stages:
1. **Query Database**: For each instruction name, query the JSON database to retrieve all variants.
2. **Normalize Opcodes**: Split opcodes into components, normalize fields, and extract the opcode byte for indexing.
3. **Build Signatures**: Create operand signatures by analyzing register types, memory sizes, and immediate values.
4. **Deduplicate**: Use `IndexedArray` to store unique entries and generate indices for lookup.

**Sources:** [tools/tablegen-x86.js:471-536](), [tools/tablegen-x86.js:778-793]()

## Opcode Encoding System

The x86/x64 instruction set uses multiple encoding schemes: legacy (1-3 byte opcodes), VEX (2-3 byte), EVEX (4-byte), and XOP (3-byte). The backend normalizes these into a unified representation.

### Opcode Components
- **Mandatory Prefixes**: `66`, `F3`, `F2` used for legacy SIMD or operand size overrides.
- **Opcode Maps**: `0F`, `0F38`, `0F3A` used to extend the opcode space.
- **REX/VEX/EVEX**: Prefixes that extend register addressing (REX.R/B/X) and provide vector length (L) or masking (aaa) capabilities.

For details, see [X86 Opcode Encoding](#4.1.3).

**Sources:** [asmjit/x86/x86assembler.cpp:32-81](), [asmjit/x86/x86assembler.cpp:89-116](), [db/x86.js:73-87]()

## Instruction Signature System

Instruction signatures define the valid operand combinations for each instruction. The signature system validates operand types, sizes, and access patterns during code generation.

### Register and Memory Types
The backend distinguishes between various register types and memory sizes:
- **GP Registers**: `r8`, `r8hi`, `r16`, `r32`, `r64`.
- **Vector Registers**: `xmm` (128-bit), `ymm` (256-bit), `zmm` (512-bit).
- **Special Registers**: `k` (mask), `mm` (MMX), `st` (FPU), `creg`, `dreg`, `tmm` (Tile).

For details, see [X86 Instruction Signatures](#4.1.4).

**Sources:** [asmjit/x86/x86operand.h:32-131](), [asmjit/x86/x86operand.h:143-169](), [db/x86.js:89-103](), [db/x86.js:151-169]()

## Read/Write Information System

The read/write information system tracks how instructions access their operands and which CPU flags are affected. This is used for data flow analysis and register allocation.

### I/O Pattern Examples
- `adc`: `OF=W SF=W ZF=W AF=W PF=W CF=X` (Writes most flags, reads Carry).
- `bt`: `OF=U SF=U AF=U PF=U CF=W` (Undefined flags, writes Carry).
- `bsf`: `ZF=W` (Writes Zero flag).

For details, see [X86 Read/Write Information](#4.1.5).

**Sources:** [db/isa_x86.json:4-47](), [tools/tablegen-x86.js:202-293]()

## Operand and Register API

The backend provides a rich C++ API for manipulating x86 operands. Registers are represented by classes like `x86::Gp` and `x86::Vec`, while memory is handled by `x86::Mem`.

### Register Accessors
Registers can be cloned and cast to different sizes using member functions:
- `Gp::r8()`, `Gp::r16()`, `Gp::r32()`, `Gp::r64()`: Cast GP register to specific size.
- `Vec::xmm()`, `Vec::ymm()`, `Vec::zmm()`: Cast vector register to specific width.

### Memory Addressing
The `x86::Mem` class supports complex x86 addressing modes: `[base + index * scale + displacement]`. It also handles segment overrides and RIP-relative addressing.

```mermaid
graph TD
    subgraph "x86::Mem Components"
        Base["Base Register / Label / RIP"]
        Index["Index Register"]
        Scale["Scale (1, 2, 4, 8)"]
        Offset["64-bit Offset"]
        Segment["Segment Prefix (FS, GS, etc.)"]
    end
    
    MemOp["x86::Mem Object"]
    Base --> MemOp
    Index --> MemOp
    Scale --> MemOp
    Offset --> MemOp
    Segment --> MemOp
```

**Sources:** [asmjit/x86/x86operand.h:103-130](), [asmjit/x86/x86operand.h:140-142](), [asmjit/x86/x86operand.cpp:184-228]()

---

# Page: X86 Instruction Database

# X86 Instruction Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)
- [db/isa_x86.md](db/isa_x86.md)
- [db/x86.js](db/x86.js)

</details>



This document describes the structure and format of the x86/x64 instruction database stored in `isa_x86.json`. This JSON file contains comprehensive definitions for approximately 1,500+ x86/x64 instructions, including operand syntax, opcode encodings, CPU feature requirements, and flag effects.

For information about how this database is converted into C++ code, see [X86 Table Generation System](#4.1.2). For details on opcode encoding and indexing, see [X86 Opcode Encoding](#4.1.3).

## Database File Location and Format

The instruction database is located at [db/isa_x86.json:1-46691]() and contains a single top-level JSON object with an `instructions` array. This array contains instruction group objects, each representing a category of related instructions.

Sources: [db/isa_x86.json:1-20]()

## High-Level Database Structure

```mermaid
graph TB
    DB["isa_x86.json"]
    INSTS["instructions array"]
    
    GP["Instruction Group<br/>category: 'GP'"]
    GP_EXT["Instruction Group<br/>category: 'GP GP_EXT'<br/>ext: 'BMI'"]
    SIMD["Instruction Group<br/>category: 'SIMD'<br/>ext: 'AVX'"]
    
    INST1["Instruction Record<br/>any: 'adc x:al, imm8'<br/>op: '[OP] 14 ib'"]
    INST2["Instruction Record<br/>x64: 'adcx X:~ry, R:~ry/my'<br/>op: '[RM] 66 0F 38 F6 /r'"]
    
    DB --> INSTS
    INSTS --> GP
    INSTS --> GP_EXT
    INSTS --> SIMD
    
    GP --> INST1
    GP_EXT --> INST2
    
    style DB stroke-width:2px
    style INSTS stroke-width:1px
```

**Figure 1: Database Organization Hierarchy**

Each instruction group shares common metadata (category, extension requirements, privilege level), while individual instruction records contain architecture-specific syntax and encoding information.

Sources: [db/isa_x86.json:1-50](), [db/x86.js:1188-1234]()

## Instruction Group Structure

Each instruction group object in the database has the following structure:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `category` | string | Yes | Instruction category (e.g., "GP", "SIMD", "FPU") |
| `ext` | string | No | Required CPU extension(s) (e.g., "AVX", "BMI", "SSE4_1") |
| `volatile` | boolean | No | Marks instructions with side effects (I/O, system state) |
| `privilege` | string | No | Privilege level ("L0" for ring 0 only) |
| `instructions` | array | Yes | Array of instruction records |

Example group from [db/isa_x86.json:454-467]():

```json
{
  "category": "GP GP_EXT",
  "ext": "BMI",
  "instructions": [
    {
      "any": "andn W:ry, R:ry, R:ry/my",
      "op": "[RVM] VEX.LZ.0F38.Wy F2 /r",
      "io": "OF=0 SF=W ZF=W AF=U PF=U CF=0"
    }
  ]
}
```

Sources: [db/isa_x86.json:3-50](), [db/x86.js:1161-1178](), [db/isa_x86.md:6-33]()

## Instruction Record Format

```mermaid
graph LR
    RECORD["Instruction Record"]
    
    ARCH["Architecture Selector<br/>any / x86 / x64 / apx"]
    SYNTAX["Instruction Syntax<br/>'add x:al, imm8'"]
    OP["Opcode Encoding<br/>'[OP] 04 ib'"]
    IO["Flag Effects<br/>'OF=W SF=W ZF=W ...'"]
    ATTRS["Attributes<br/>alt, volatile, privilege, tt"]
    
    RECORD --> ARCH
    RECORD --> SYNTAX
    RECORD --> OP
    RECORD --> IO
    RECORD --> ATTRS
    
    style RECORD stroke-width:2px
```

**Figure 2: Instruction Record Components**

Each instruction record contains:

| Field | Description | Example |
|-------|-------------|---------|
| Architecture key | `any`, `x86`, `x64`, or `apx` | `"any": "add x:al, imm8"` |
| `op` | Opcode encoding string | `"[OP] 04 ib"` |
| `io` | Flag input/output specification | `"OF=W SF=W ZF=W ..."` |
| `alt` | Alternate encoding flag | `"alt": true` |
| `volatile` | Has side effects flag | `"volatile": true` |
| `privilege` | Required privilege level | `"privilege": "L0"` |
| `tt` | AVX-512 tuple type | `"tt": "FV"` |

Sources: [db/isa_x86.json:4-50](), [db/x86.js:529-577](), [db/isa_x86.md:34-40]()

## Architecture Selection Keys

Each instruction record must have exactly one architecture selector key as defined in the database documentation [db/isa_x86.md:42-52]():

| Key | Description | Example Instructions |
|-----|-------------|---------------------|
| `any` | Valid in both 32-bit and 64-bit modes | `add`, `mov`, `jmp` |
| `x86` | 32-bit mode only | `dec r32` (short form), `push cs` |
| `x64` | 64-bit mode only | `movsxd`, `syscall` |
| `apx` | APX extension (64-bit mode) | EVEX-encoded GP instructions with NDD |

Example from [db/isa_x86.json:75-76]():

```json
{"x86": "dec x:r16", "op": "[OP] 66 48+r", "io": "OF=W SF=W ZF=W AF=W PF=W"},
{"x86": "dec X:r32", "op": "[OP] 48+r", "io": "OF=W SF=W ZF=W AF=W PF=W"}
```

The parser in [db/x86.js:1151-1159]() extracts this architecture key using the `findArch()` function.

Sources: [db/isa_x86.json:75-93](), [db/x86.js:1149-1159](), [db/isa_x86.md:42-52]()

## Operand Syntax Specification

The instruction syntax string follows a specific format to specify operands with their access patterns and types.

### Operand Prefix Notation

Operands can be prefixed with access modifiers [db/isa_x86.md:113-121]():

| Prefix | Meaning | Description |
|--------|---------|-------------|
| `R:` | Read | Operand is read only |
| `W:` | Write (zero-extend) | Operand is written, upper bits cleared |
| `w:` | Write (preserve) | Operand is written, upper bits preserved |
| `X:` | Read-Write (zero-extend) | Operand is read and written, upper bits cleared |
| `x:` | Read-Write (preserve) | Operand is read and written, upper bits preserved |

Example from [db/isa_x86.json:13]():
```json
{"any": "add x:al, imm8", "alt": true, "op": "[OP] 04 ib"}
```

Sources: [db/isa_x86.json:4-20](), [db/x86.js:328-336](), [db/isa_x86.md:113-121]()

### Operand Type Notation

```mermaid
graph TB
    OPERAND["Operand Type"]
    
    REG["Register<br/>r8, r16, r32, r64<br/>xmm, ymm, zmm<br/>st, mm, k, etc."]
    MEM["Memory<br/>m8, m16, m32, m64<br/>m128, m256, m512<br/>vm32x, vm64y"]
    IMM["Immediate<br/>imm8, imm16, imm32, imm64<br/>imms8, imms32<br/>immu16, immu32"]
    REL["Relative<br/>rel8, rel16, rel32"]
    
    OPERAND --> REG
    OPERAND --> MEM
    OPERAND --> IMM
    OPERAND --> REL
    
    style OPERAND stroke-width:2px
```

**Figure 3: Operand Type Categories**

Common operand types defined in [db/isa_x86.md:77-110]():

| Type | Description | Example |
|------|-------------|---------|
| `r8`, `r16`, `r32`, `r64` | General-purpose registers | `al`, `ax`, `eax`, `rax` |
| `rv` | Variable-size register (16/32/64) | Expands to 3 forms |
| `ry` | Variable-size register (32/64) | Expands to 2 forms |
| `m8`, `m32`, `m64`, etc. | Memory operands | Any memory location |
| `mv`, `my` | Variable-size memory | Matches `rv`, `ry` |
| `xmm`, `ymm`, `zmm` | Vector registers | 128/256/512-bit SIMD |
| `imm8`, `imm32`, etc. | Immediate values | Constant operands |
| `rel8`, `rel32` | Relative displacements | For branch instructions |

The [db/x86.js:218-233]() file contains utility functions to identify operand types.

Sources: [db/isa_x86.json:37-50](), [db/x86.js:218-233](), [db/x86.js:39-64](), [db/isa_x86.md:75-110]()

### Operand Group Substitution

To avoid duplication, the database uses operand groups that expand into multiple instruction forms. The groups are defined in [db/x86.js:39-64]():

| Group | Expands To | Use Case |
|-------|------------|----------|
| `rv` | `r16`, `r32`, `r64` | Instructions supporting 16/32/64-bit forms |
| `mv` | `m16`, `m32`, `m64` | Memory operands with 16/32/64-bit sizes |
| `ry` | `r32`, `r64` | Instructions supporting only 32/64-bit forms |
| `my` | `m32`, `m64` | Memory operands with 32/64-bit sizes |
| `xyz` | `xmm`, `ymm`, `zmm` | AVX/AVX-512 vector instructions |
| `mxyz` | `m128`, `m256`, `m512` | Vector memory operands |

Example from [db/isa_x86.json:455]():
```json
{"any": "andn W:ry, R:ry, R:ry/my", "op": "[RVM] VEX.LZ.0F38.Wy F2 /r"}
```

Sources: [db/isa_x86.json:455](), [db/x86.js:39-64](), [db/x86.js:310-320]()

## Opcode Encoding String Format

The `op` field specifies how the instruction is encoded. It consists of an encoding type in brackets followed by opcode components.

### Encoding Type Prefixes

| Encoding | Description | Operand Encoding |
|----------|-------------|------------------|
| `[OP]` | Opcode only | No ModR/M byte |
| `[M]` | ModR/M with reg field as opcode extension | ModR/M.rm = operand |
| `[MR]` | ModR/M reg-to-memory direction | ModR/M.reg = src, ModR/M.rm = dst |
| `[RM]` | ModR/M memory-to-reg direction | ModR/M.reg = dst, ModR/M.rm = src |
| `[RVM]` | VEX/EVEX 3-operand | VEX.vvvv = op2, ModR/M.reg = op1, ModR/M.rm = op3 |
| `[RMV]` | VEX/EVEX 3-operand variant | VEX.vvvv = op3, ModR/M.reg = op1, ModR/M.rm = op2 |
| `[VM]` | VEX/EVEX 2-operand | VEX.vvvv = op1, ModR/M.rm = op2 |

The encoding type is parsed in [db/x86.js:706-708]().

Sources: [db/isa_x86.json:15-21](), [db/x86.js:595-708]()

### Legacy Encoding Components

```mermaid
graph LR
    LEGACY["Legacy Encoding String"]
    
    PREFIX["Prefix Bytes<br/>66, F2, F3, REX.W"]
    MM["Opcode Map<br/>0F, 0F38, 0F3A"]
    OPCODE["Opcode Byte<br/>00-FF"]
    MODRM["ModR/M<br/>/r, /0-7"]
    IMM["Immediate<br/>ib, iw, id, iq"]
    DISP["Displacement<br/>cb, cw, cd"]
    
    LEGACY --> PREFIX
    PREFIX --> MM
    MM --> OPCODE
    OPCODE --> MODRM
    MODRM --> IMM
    MODRM --> DISP
    
    style LEGACY stroke-width:2px
```

**Figure 4: Legacy Instruction Encoding Components**

Component notation:

| Component | Description | Example |
|-----------|-------------|---------|
| `66`, `F2`, `F3` | Mandatory prefixes | Operand size override, REPNE, REP |
| `0F`, `0F38`, `0F3A` | Opcode escape sequences | Two-byte and three-byte opcodes |
| `REX.W` | REX prefix with W=1 (64-bit) | Forces 64-bit operation |
| `/r` | ModR/M with reg field as operand | Both reg and r/m used |
| `/0` - `/7` | ModR/M with reg field as opcode extension | Only r/m used as operand |
| `ib`, `iw`, `id`, `iq` | Immediate byte/word/dword/qword | 8/16/32/64-bit immediate |

Sources: [db/isa_x86.json:13-25](), [db/x86.js:805-969]()

### VEX/EVEX Encoding Components

VEX and EVEX encodings use a different format: `PREFIX.FIELDS OPCODE [/r|/0-7] [IMM]`

```mermaid
graph LR
    VEX["VEX/EVEX Encoding"]
    
    PREFIX["Prefix Type<br/>VEX, EVEX, XOP"]
    FIELDS["Encoding Fields"]
    
    LL["L/LL Field<br/>128, 256, 512, LZ, LIG"]
    PP["PP Field<br/>66, F2, F3, NP"]
    MM["MM Field<br/>0F, 0F38, 0F3A<br/>MAP4, MAP5, MAP6"]
    W["W Field<br/>W0, W1, WIG"]
    
    VEX --> PREFIX
    PREFIX --> FIELDS
    FIELDS --> LL
    FIELDS --> PP
    FIELDS --> MM
    FIELDS --> W
    
    style VEX stroke-width:2px
```

**Figure 5: VEX/EVEX Encoding Field Structure**

VEX/EVEX field notation:

| Field | Description | Values |
|-------|-------------|--------|
| L/LL | Vector length | `128`, `256`, `512`, `LZ`, `LIG` |
| PP | Prefix encoding | `66`, `F2`, `F3`, `NP` |
| MM/MAP | Opcode map | `0F`, `0F38`, `0F3A`, `MAP4`, `MAP5`, `MAP6` |
| W | Operand size bit | `W0`, `W1`, `WIG` |

Sources: [db/isa_x86.json:455-486](), [db/x86.js:715-803]()

## Flag Effects Specification

The `io` field specifies how instructions affect CPU flags. Format: `FLAG=ACCESS [FLAG=ACCESS ...]`

| Access | Meaning |
|--------|---------|
| `R` | Flag is read/tested |
| `W` | Flag is written/modified |
| `X` | Flag is both read and written |
| `0` | Flag is cleared to zero |
| `1` | Flag is set to one |
| `U` | Flag is undefined/unaffected |

Sources: [db/isa_x86.json:4-50](), [db/x86.js:613-666]()

## Instruction Prefixes

Instructions can specify allowed prefixes in brackets before the mnemonic [db/isa_x86.md:61-70]():

| Prefix | Description | Use Case |
|--------|-------------|----------|
| `lock` | LOCK prefix (F0) | Atomic memory operations |
| `rep` | REP prefix (F3) | String operation repeat |
| `xacqrel` | Both XACQUIRE and XRELEASE | TSX-enabled RMW operations |
| `repIgnore` | REP ignored | Instructions that ignore REP prefix (e.g. `rep ret`) |

Prefixes are parsed in [db/x86.js:182-186]() and stored in the instruction's `prefixes` dictionary.

Sources: [db/isa_x86.json:6-50](), [db/x86.js:180-203](), [db/isa_x86.md:61-70]()

## CPU Extension Requirements

The `ext` field specifies required CPU features [db/isa_x86.md:26]():

| Extension | Description | Example Instructions |
|-----------|-------------|---------------------|
| `SSE` | Streaming SIMD | Vector operations |
| `AVX`, `AVX2` | Advanced Vector | 256-bit vectors |
| `AVX512` | AVX-512 | 512-bit vectors |
| `BMI` | Bit manipulation | `andn`, `bzhi` |
| `APX_F` | Advanced Performance Extensions | EVEX-encoded GP with NDD/NF |

Sources: [db/isa_x86.json:433-486](), [db/x86.js:614-619](), [db/isa_x86.md:18-26]()

## Parsing and Validation

The [db/x86.js:529-1143]() file contains the `Instruction` class which parses and validates instruction records:

| Method | Purpose | Lines |
|--------|---------|-------|
| `assignData()` | Main entry point for parsing | [db/x86.js:588-611]() |
| `_assignOperands()` | Parse operand syntax string | [db/x86.js:668-704]() |
| `_assignOpcode()` | Parse opcode encoding string | [db/x86.js:710-982]() |
| `_assignAttribute()` | Handle special attributes | [db/x86.js:613-666]() |

The `Operand` class [db/x86.js:297-523]() handles individual operand parsing.

Sources: [db/x86.js:297-1143]()

---

# Page: X86 Table Generation System

# X86 Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/generator-commons.js](tools/generator-commons.js)
- [tools/generator-cxx.js](tools/generator-cxx.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)
- [tools/tablegen.js](tools/tablegen.js)

</details>



## Purpose and Scope

The X86 Table Generation System is a Node.js-based code generation tool that converts the x86 instruction database from JSON format into optimized C++ lookup tables. The system reads instruction definitions from `db/isa_x86.json` and produces deduplicated C++ tables that are injected into the AsmJit x86 backend source files. This enables efficient instruction encoding, validation, and analysis at runtime.

The system is primarily implemented in `tools/tablegen-x86.js`, which leverages common utilities from `tools/tablegen.js`, `tools/generator-commons.js`, and `tools/generator-cxx.js`.

**Sources:** [tools/tablegen-x86.js:1-50](), [tools/tablegen.js:1-32]()

---

## System Architecture

The table generation system operates as a multi-stage pipeline where each stage produces one or more C++ tables from the instruction database.

### System Data Flow and Code Entities

This diagram illustrates how the Node.js generator classes interact with the file system and internal data structures.

```mermaid
graph TB
    subgraph "Input Sources"
        JSON["db/isa_x86.json<br/>(Instruction Data)"]
        CPP_IN["asmjit/x86/x86instdb.cpp<br/>(Source Template)"]
    end
    
    subgraph "Generator Engine [tools/tablegen-x86.js]"
        ISA["asmdb.x86.ISA<br/>(Internal DB)"]
        TG["X86TableGen<br/>(Main Orchestrator)"]
        FILTER["Filter Class<br/>(Instruction Selection)"]
        GEN_UTILS["GenUtils Class<br/>(Metadata Extraction)"]
    end
    
    subgraph "Table Generators [tools/tablegen.js]"
        IND["InstructionNameData<br/>(String Packing)"]
    end
    
    subgraph "Output Files"
        GLOB["asmjit/x86/x86globals.h"]
        DB_CPP["asmjit/x86/x86instdb.cpp"]
        DB_H["asmjit/x86/x86instdb.h"]
    end
    
    JSON -->|"readJSON()"| ISA
    CPP_IN -->|"load()"| TG
    ISA --> TG
    TG --> FILTER
    TG --> GEN_UTILS
    TG --> IND
    
    TG -->|"inject()"| GLOB
    TG -->|"inject()"| DB_CPP
    TG -->|"inject()"| DB_H
```

**Sources:** [tools/tablegen-x86.js:33-50](), [tools/tablegen-x86.js:449-794](), [tools/tablegen.js:47-55]()

---

## Input and Output Files

### Input Files

| File | Purpose |
|------|---------|
| `db/isa_x86.json` | Source instruction database containing all x86/x64 instruction definitions, operands, encodings, and CPU features. |
| `asmjit/x86/x86instdb.cpp` | Existing C++ file containing instruction table; parsed to determine current structure. |

### Output Tables

The generator produces the following C++ tables injected into the source files:

| Table | Type | Purpose |
|-------|------|---------|
| `InstDB::_nameData` | `char[]` | Packed instruction name strings. |
| `InstDB::main_opcode_table[]` | `uint32_t[]` | Normalized opcodes with opcode byte extracted. |
| `InstDB::alt_opcode_table[]` | `uint32_t[]` | Alternate instruction encodings. |
| `InstDB::_inst_signature_table[]` | `InstSignature[]` | Instruction operand signatures. |
| `InstDB::_op_signature_table[]` | `OpSignature[]` | Individual operand specifications. |
| `InstDB::additional_info_table[]` | `AdditionalInfo[]` | CPU features and flag read/write info. |
| `InstDB::rw_info_a_table[]` | `RWInfo[]` | Read/write analysis for 2-operand instructions. |
| `InstDB::rw_info_b_table[]` | `RWInfo[]` | Read/write analysis for other instructions. |
| `InstDB::_inst_common_info_table[]` | `CommonInfo[]` | Common instruction metadata. |

**Sources:** [tools/tablegen-x86.js:28-33](), [tools/tablegen-x86.js:779-784](), [tools/tablegen.js:202-238]()

---

## Main Generator Class: X86TableGen

The `X86TableGen` class (extending `core.TableGen`) coordinates the entire generation process. It utilizes `GenUtils` to extract properties from instructions and `Filter` to handle architectural variants.

### X86TableGen Lifecycle

```mermaid
graph LR
    subgraph "X86TableGen Execution"
        LOAD["load()<br/>Read asmjit/x86 files"]
        PARSE["parse()<br/>Extract existing INST() records"]
        QUERY["query(name)<br/>Fetch from x86isa"]
        TASK["Task Pipeline<br/>Run NameTable, SigTable, etc."]
        INJECT["inject()<br/>Replace markers in C++"]
        SAVE["save()<br/>Write to disk"]
    end
    
    LOAD --> PARSE
    PARSE --> QUERY
    QUERY --> TASK
    TASK --> INJECT
    INJECT --> SAVE
```

**Sources:** [tools/tablegen-x86.js:449-794](), [tools/tablegen-x86.js:460-465]()

---

## Instruction Name Packing

Instruction names are processed by the `InstructionNameData` class to minimize the memory footprint of the instruction database.

### Packing Strategies

The system uses two primary strategies for storing instruction names:
1.  **Small Names**: Names up to 6 characters consisting of `[a-z0-4]` are encoded into a 32-bit integer using 5 bits per character.
2.  **Large Names**: Longer names are stored in a string table. The system attempts to deduplicate strings by finding common prefixes and suffixes.

```javascript
// tools/tablegen.js:69-77
if (/^[a-z0-4]{0,6}$/.test(name) && !alt) {
  let index = 0;
  for (let i = 0; i < name.length; i++) {
    index |= charTo5Bit(name[i]) << (i * 5);
  }
  this.primaryTable.push(index | (1 << 31)); // Mark as packed
}
```

**Sources:** [tools/tablegen.js:38-93](), [tools/tablegen.js:193-200]()

---

## Opcode Table Generation

### Opcode Normalization

The `AltOpcodeTable` task normalizes opcodes by extracting the actual opcode byte into a separate field and storing only the encoding metadata (Prefixes, VEX/EVEX flags) in the table. This enables deduplication across instructions with different opcode bytes but identical encoding characteristics.

### CDTT Simplification

The system simplifies EVEX tuple types (`EN` and `TT` fields) for more efficient storage:

| Original Tuple Type | Simplified Representation |
|---------------------|---------------------------|
| `FV`, `HV`, `QV`, `FVM` | `ByLL` |
| `T1S`, `T1F` | `None` |

**Sources:** [tools/tablegen-x86.js:868-987](), [tools/tablegen-x86.js:879-897]()

---

## Instruction Signature Generation

### Signature System Overview

The `InstSignatureTable` generates operand signatures that describe valid operand combinations (e.g., `r32, m32`). These are used for validation and instruction selection.

### Signature Compaction

The `compact()` method merges compatible signatures to reduce table size. Two signatures can merge if they differ in exactly one operand position and the operands at that position can be combined (e.g., merging `r32` and `m32` into a single entry that accepts both).

```javascript
// tools/tablegen-x86.js:1440-1460
compact() {
  let didSomething = true;
  while (didSomething) {
    didSomething = false;
    for (let i = 0; i < this.length; i++) {
      let row = this[i];
      let j = i + 1;
      while (j < this.length) {
        if (row.mergeWith(this[j])) {
          this.splice(j, 1);
          didSomething = true;
          continue;
        }
        j++;
      }
    }
  }
}
```

**Sources:** [tools/tablegen-x86.js:990-1754](), [tools/tablegen-x86.js:1440-1460]()

---

## Read/Write Information Generation

The system generates detailed tables describing how instructions read and write operands and CPU flags.

### RW Flags and Analysis

The system tracks specific register behaviors such as zero-extension (`ZExt`) and consecutive register requirements (`Consecutive`). It also tracks EFLAGS modifications:

| Flag Access | Description |
|-------------|-------------|
| `R` | Flag is read. |
| `W` | Flag is written (defined). |
| `X` | Flag is read and then written. |
| `0` / `1` | Flag is cleared or set to a constant value. |
| `U` | Flag becomes undefined. |

**Sources:** [tools/tablegen-x86.js:1906-2578](), [tools/tablegen-x86.js:1800-1850]()

---

## VEX/EVEX Compatibility Analysis

The system analyzes whether VEX and EVEX variants of an instruction are compatible for automatic transformation. This is managed by `GenUtils.assignVexEvexCompatibilityFlags`.

### VEX to EVEX Mapping

Some instructions have different names between VEX and EVEX encodings. The `VexToEvexMap` provides the necessary translation:

```javascript
// tools/tablegen-x86.js:89-106
const VexToEvexMap = {
  "vbroadcastf128": "vbroadcastf32x4",
  "vmovdqa": "vmovdqa32",
  "vpand": "vpandd",
  "vroundpd": "vrndscalepd"
  // ...
};
```

**Sources:** [tools/tablegen-x86.js:89-106](), [tools/tablegen-x86.js:149-200]()

---

## Deduplication Strategy

The table generation system employs extensive deduplication to minimize binary size:

1.  **IndexedArray**: A specialized array class that returns an existing index if an identical item is already present.
2.  **Signature Sequence Deduplication**: The system searches for existing subsequences of signatures to reuse within the `InstSignatureTable`.
3.  **Opcode Normalization**: By zeroing out the main opcode byte, many different instructions can share the same encoding metadata entry.

**Sources:** [tools/tablegen-x86.js:1469-1510](), [tools/tablegen-x86.js:868-880]()

---

# Page: X86 Opcode Encoding

# X86 Opcode Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit/x86/x86assembler.cpp](asmjit/x86/x86assembler.cpp)
- [db/x86.js](db/x86.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This document describes how x86 instruction opcodes are encoded, normalized, and indexed within AsmJit's table generation system. It covers the opcode format structure, the distinction between main and alternate opcode tables, the normalization process that prepares opcodes for efficient lookup, and the deduplication mechanisms that minimize table size.

For information about the broader table generation pipeline, see [X86 Table Generation System](4.1.2). For details on instruction signatures and operand encoding, see [X86 Instruction Signatures](4.1.4).

## Opcode Format Overview

X86 opcodes in AsmJit are represented as structured strings with a prefix indicating the encoding type followed by comma-separated components in parentheses. Each instruction has two opcode entries: a primary opcode (`opcode0`) and a secondary opcode (`opcode1`).

### Encoding Type Prefixes

```mermaid
graph TB
    subgraph "Opcode Encoding Types"
        O["O(...)<br/>Legacy/SSE encoding"]
        V["V(...)<br/>VEX/XOP encoding"]
        E["E(...)<br/>EVEX/AVX-512 encoding"]
        FPU["O_FPU(...)<br/>x87 FPU encoding"]
    end
    
    subgraph "Component Structure"
        C1["PP/MM prefix bytes<br/>(2+4 hex digits)"]
        C2["Opcode byte<br/>(2 hex digits)"]
        C3["ModR/M info<br/>(o field)"]
        C4["VEX.L<br/>(0/1/2/_/x)"]
        C5["VEX.W<br/>(0/1/_/x)"]
        C6["EVEX.W<br/>(0/1/_/x)"]
        C7["CDTT/EN<br/>(compression/extension)"]
        C8["TupleType/ModRM<br/>(EVEX metadata)"]
    end
    
    O --> C1
    V --> C1
    E --> C1
    FPU --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
    C5 --> C6
    C6 --> C7
    C7 --> C8
```

**Sources:** [tools/tablegen-x86.js:9208-9243]()

## Opcode Component Breakdown

Each opcode string contains up to 9 components after the encoding prefix. These components map directly to how the `Assembler` will eventually emit bytes.

| Component | Index | Description | Example Values |
|-----------|-------|-------------|----------------|
| PP/MM | 1 | Prefix bytes (PP) and opcode map (MM) | `000F38`, `66000F` |
| Opcode | 2 | Main opcode byte | `00`, `8B`, `C7` |
| O | 3 | ModR/M.reg field or `r` for ModR/M.rm | `0`-`7`, `r`, `_` |
| L | 4 | VEX.L vector length | `0` (128), `1` (256), `2` (512), `_`, `x` |
| W | 5 | VEX.W bit | `0`, `1`, `_`, `x` |
| EW | 6 | EVEX.W bit | `0`, `1`, `_`, `x` |
| EN | 7 | CDTT/compression displacement | `None`, `ByLL`, `2`, `3`, `4` |
| TT | 8 | Tuple type or ModR/M info | `FV`, `T1S`, `128`, `ModRM` |

The special values `_`, `I`, and `x` indicate "don't care" conditions and are normalized to `0` during processing. The `Assembler` uses these fields to construct `VEX`, `EVEX`, and `REX` prefixes at runtime [asmjit/x86/x86assembler.cpp:31-81]().

**Sources:** [tools/tablegen-x86.js:9212-9243](), [asmjit/x86/x86assembler.cpp:31-81]()

## Main Opcode Table

The main opcode table stores normalized opcode templates with the opcode byte extracted. Each instruction's opcode is normalized and deduplicated to create a compact lookup table.

### Main Opcode Indexing Process

```mermaid
graph LR
    subgraph "Input"
        I1["Original Opcode<br/>O(000F38,8B,0,0,0,0,0,0)"]
        I2["Original Opcode<br/>V(66000F,50,_,0,0,_,_,_)"]
    end
    
    subgraph "Processing"
        P1["splitOpcodeToComponents()"]
        P2["normalizeOpcodeComponents()"]
        P3["Extract opcode byte"]
        P4["Replace with 00"]
        P5["joinOpcodeComponents()"]
    end
    
    subgraph "Output"
        O1["Opcode Byte: 8B"]
        O2["Template: O(000F38,00,0,0,0,0,0,0)"]
        O3["Index in main_opcode_table"]
    end
    
    I1 --> P1
    I2 --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> O2
    P3 --> O1
    O2 --> O3
```

The `indexMainOpcode()` function performs this transformation:

1. **Split**: Parse opcode string into prefix and components.
2. **Normalize**: Convert contextual values (`_`, `I`, `x`) to `0`.
3. **Extract**: Remove opcode byte from component array.
4. **Template**: Replace opcode byte position with `00`.
5. **Index**: Add to `mainOpcodeTable` with deduplication using `IndexedArray`.

**Sources:** [tools/tablegen-x86.js:9245-9268]()

### Opcode Byte Extraction

Different encoding types have different opcode byte locations:

```javascript
// O_FPU format: opcode is at positions 2-3 of component[2]
// Example: O_FPU(00,D900,0,_,_,_,_,_)
//          Byte = "00", remainder = "D9"
opcodeByte = components[2].substr(2, 2);
components[2] = components[2].substr(0, 2) + "00";

// O/V/E format: opcode is entire component[2]
// Example: V(66000F,50,_,0,0,_,_,_)
//          Byte = "50"
opcodeByte = components[2];
components[2] = "00";
```

Each instruction stores both:
- `mainOpcodeValue`: The extracted opcode byte (e.g., `"8B"`).
- `mainOpcodeIndex`: Index into `InstDB::main_opcode_table[]`.

**Sources:** [tools/tablegen-x86.js:9252-9265]()

## Alternate Opcode Table

The alternate opcode table stores secondary opcodes for instructions with multiple encoding forms. Unlike the main table, alternate opcodes are not normalized—they store the complete opcode with all components intact.

### Alternate Opcode Structure

```mermaid
graph TB
    subgraph "Instruction Instance"
        INST["Instruction: 'add'"]
        OP0["opcode0 (Primary)<br/>O(000000,00,0,0,0,0,0,0)"]
        OP1["opcode1 (Alternate)<br/>O(000000,80,0,0,0,0,0,0)"]
    end
    
    subgraph "Table Indexing"
        MAIN["main_opcode_table[idx]<br/>Normalized, byte extracted"]
        ALT["alt_opcode_table[idx]<br/>Complete, not normalized"]
    end
    
    subgraph "Special Cases"
        ZERO["opcode1 == '0'<br/>No alternate form"]
        NOOP["alt_opcode_table[0]<br/>= O(000000,00,0,0,0,0,0,0)"]
    end
    
    INST --> OP0
    INST --> OP1
    
    OP0 --> MAIN
    OP1 --> ALT
    
    OP1 -.if zero.-> ZERO
    ZERO --> NOOP
```

The `indexAltOpcode()` function handles alternate opcodes:

1. **Check for zero**: If `opcode === "0"`, use the no-op template.
2. **Normalize**: Apply component normalization but keep opcode byte.
3. **Join**: Reconstruct the complete opcode string.
4. **Index**: Add to `altOpcodeTable` with deduplication.

**Sources:** [tools/tablegen-x86.js:9270-9276]()

## CDTT Simplification

CDTT (Compressed Displacement Tuple Type) values in EVEX encodings are simplified to reduce table size while maintaining essential information for the assembler. This is particularly relevant for `EVEX` broadcast and rounding control [asmjit/x86/x86assembler.cpp:77-79]().

### CDTT Mapping Table

```mermaid
graph LR
    subgraph "Original CDTT Values"
        FV["FV<br/>Full Vector"]
        HV["HV<br/>Half Vector"]
        QV["QV<br/>Quarter Vector"]
        FVM["FVM<br/>Full Vector Mem"]
        HVM["HVM<br/>Half Vector Mem"]
        QVM["QVM<br/>Quarter Vector Mem"]
        OVM["OVM<br/>Eighth Vector Mem"]
        T1S["T1S<br/>Tuple1 Scalar"]
        T1F["T1F<br/>Tuple1 Fixed"]
        T2["T2/T4/T8<br/>Tuple N"]
    end
    
    subgraph "Simplified Values"
        BYLL["ByLL<br/>(determined by VEX.L)"]
        NONE["None<br/>(no compression)"]
    end
    
    FV --> BYLL
    HV --> BYLL
    QV --> BYLL
    FVM --> BYLL
    HVM --> BYLL
    QVM --> BYLL
    OVM --> BYLL
    
    T1S --> NONE
    T1F --> NONE
    T2 --> NONE
```

The simplification only applies to VEX (`V`) and EVEX (`E`) prefixed opcodes and occurs during normalization.

**Sources:** [tools/tablegen-x86.js:9188-9206](), [tools/tablegen-x86.js:9226-9233]()

## Normalization Algorithm

The `normalizeOpcodeComponents()` function standardizes opcode components for efficient comparison and deduplication.

### Normalization Steps

```mermaid
flowchart TD
    START["Input: Opcode Components Array"]
    
    LOOP1["For each component (1-N)"]
    TRIM["Trim whitespace"]
    CHECK1{"Component is<br/>'_', 'I', or 'x'?"}
    ZERO["Replace with '0'"]
    KEEP["Keep as-is"]
    
    CHECK2{"Prefix is 'V' or 'E'?"}
    CHECK3{"Has CDTT field<br/>(index 8)?"}
    SIMPLIFY["Apply cdttSimplification"]
    
    END["Output: Normalized Components"]
    
    START --> LOOP1
    LOOP1 --> TRIM
    TRIM --> CHECK1
    CHECK1 -->|Yes| ZERO
    CHECK1 -->|No| KEEP
    ZERO --> LOOP1
    KEEP --> LOOP1
    
    LOOP1 -->|Done| CHECK2
    CHECK2 -->|Yes| CHECK3
    CHECK2 -->|No| END
    CHECK3 -->|Yes| SIMPLIFY
    CHECK3 -->|No| END
    SIMPLIFY --> END
```

**Sources:** [tools/tablegen-x86.js:9218-9235]()

## Instruction Opcode Mapping

Each instruction in the `InstDB::_inst_info_table[]` stores indices to both opcode tables along with the extracted opcode byte.

### Instruction Record Structure

```mermaid
graph TB
    subgraph "InstDB Entry for 'add'"
        NAME["enum: Add"]
        ENC["encoding: X86M_R"]
        OP0["opcode0:<br/>O(000000,00,0,0,0,0,0,0)"]
        OP1["opcode1:<br/>O(000000,80,0,0,0,0,0,0)"]
        
        BYTE["mainOpcodeValue: '00'"]
        MAIN["mainOpcodeIndex: 5"]
        ALT["altOpcodeIndex: 12"]
        COMMON["commonInfoIndex: 8"]
        ADDL["additionalInfoIndex: 3"]
    end
    
    subgraph "Generated Tables"
        MT["main_opcode_table[5]<br/>O(000000,00,0,0,0,0,0,0)"]
        AT["alt_opcode_table[12]<br/>O(000000,80,0,0,0,0,0,0)"]
    end
    
    MAIN --> MT
    ALT --> AT
    
    BYTE -.used during<br/>encoding.-> MT
```

The mapping occurs in the `run()` method of `AltOpcodeTable` where instructions are iterated and their opcode strings are passed to the indexing functions.

**Sources:** [tools/tablegen-x86.js:9278-9283]()

## Opcode Table Generation

The final opcode tables are emitted as C++ arrays in `x86instdb.cpp`.

### Table Output Format

```mermaid
graph LR
    subgraph "Generation Process"
        GEN["AltOpcodeTable.run()"]
        MAIN_IDX["mainOpcodeTable<br/>IndexedArray"]
        ALT_IDX["altOpcodeTable<br/>IndexedArray"]
    end
    
    subgraph "C++ Output"
        MAIN_CPP["InstDB::main_opcode_table[]<br/>const uint32_t[]"]
        ALT_CPP["InstDB::alt_opcode_table[]<br/>const uint32_t[]"]
    end
    
    subgraph "Injection Points"
        MAIN_INJ["//{{{{MainOpcodeTable}}}}"]
        ALT_INJ["//{{{{AltOpcodeTable}}}}"]
    end
    
    GEN --> MAIN_IDX
    GEN --> ALT_IDX
    
    MAIN_IDX --> MAIN_CPP
    ALT_IDX --> ALT_CPP
    
    MAIN_CPP --> MAIN_INJ
    ALT_CPP --> ALT_INJ
```

Example output:
```cpp
const uint32_t InstDB::main_opcode_table[] = {
  O(000000,00,0,0,0,0,0,0   ),
  O(000F38,00,0,0,0,0,0,0   ),
  V(66000F,00,0,0,0,0,0,None),
  E(66000F,00,0,0,0,0,0,ByLL)
};
```

**Sources:** [tools/tablegen-x86.js:9288-9295]()

## Deduplication Strategy

The `IndexedArray` class automatically deduplicates opcode entries by maintaining a lookup map. When `addIndexed()` is called, it checks if the normalized string exists and returns the existing index or creates a new one.

This deduplication significantly reduces table size. For example, the common no-op template `O(000000,00,0,0,0,0,0,0)` is shared by hundreds of instruction forms.

**Sources:** [tools/tablegen-x86.js:9245-9283]()

---

# Page: X86 Instruction Signatures

# X86 Instruction Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit/x86/x86operand.cpp](asmjit/x86/x86operand.cpp)
- [asmjit/x86/x86operand.h](asmjit/x86/x86operand.h)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This document describes the x86 instruction signature generation system, which creates compact lookup tables that encode the operand types and constraints for every x86/x64 instruction variant. These signatures enable runtime instruction validation and determine which instruction forms are legal for given operands.

For information about x86 opcode encoding and normalization, see [X86 Opcode Encoding](#4.1.3). For details on read/write behavior analysis, see [X86 Read/Write Information](#4.1.5). For the overall table generation process, see [X86 Table Generation System](#4.1.2).

## Overview

The signature system converts instruction operand specifications from the JSON database into two optimized C++ tables that capture all legal operand combinations. Each instruction can have multiple signatures representing different operand forms (e.g., `add r32, r32` vs `add r32, m32` vs `add r32, imm32`). The system performs aggressive deduplication to minimize table size while maintaining fast lookup performance.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Architecture

```mermaid
graph TB
    subgraph "Input Data"
        DBINST["dbInsts<br/>(from isa_x86.json)"]
    end
    
    subgraph "Signature Creation"
        MAKESIG["makeSignatures()<br/>Parse operand data"]
        OSIG["OSignature objects<br/>Individual operand flags"]
        ISIG["ISignature objects<br/>Operand sequences"]
        SIGARRAY["SignatureArray<br/>Per-instruction collection"]
    end
    
    subgraph "Optimization"
        IMPLICIT["calcImplicitMemSize()<br/>Determine size inference"]
        COMPACT["compact()<br/>Merge compatible signatures"]
    end
    
    subgraph "Deduplication"
        ISIGMAP["iSignatureMap<br/>Signature deduplication"]
        OSIGMAP["oSignatureMap<br/>Operand deduplication"]
        ISIGARRAY["iSignatureArr<br/>Deduplicated inst sigs"]
        OSIGARRAY["oSignatureArr<br/>Deduplicated op sigs"]
    end
    
    subgraph "Output Tables"
        INSTTABLE["_inst_signature_table[]<br/>InstDB::InstSignature"]
        OPTABLE["_op_signature_table[]<br/>InstDB::OpSignature"]
    end
    
    DBINST --> MAKESIG
    MAKESIG --> OSIG
    OSIG --> ISIG
    ISIG --> SIGARRAY
    SIGARRAY --> IMPLICIT
    IMPLICIT --> COMPACT
    COMPACT --> ISIGMAP
    COMPACT --> OSIGMAP
    
    ISIGMAP --> ISIGARRAY
    OSIGMAP --> OSIGARRAY
    
    ISIGARRAY --> INSTTABLE
    OSIGARRAY --> OPTABLE
```

**Diagram: Signature Generation Pipeline**

The pipeline flows from database instructions through signature creation, optimization, deduplication, and finally to the generated C++ tables.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Operand Signature (OSignature)

The `OSignature` class represents a single operand position's type constraints. Each signature is a collection of flags indicating which operand types are legal (registers, memory sizes, immediates, etc.).

```mermaid
graph TB
    subgraph "OSignature Structure"
        FLAGS["flags: Object<br/>Key-value pairs"]
        
        subgraph "Register Flags"
            R8LO["r8lo: GP 8-bit low"]
            R8HI["r8hi: GP 8-bit high"]
            R16["r16: GP 16-bit"]
            R32["r32: GP 32-bit"]
            R64["r64: GP 64-bit"]
            XMM["xmm: XMM register"]
            YMM["ymm: YMM register"]
            ZMM["zmm: ZMM register"]
        end
        
        subgraph "Memory Flags"
            M8["m8: 8-bit memory"]
            M16["m16: 16-bit memory"]
            M32["m32: 32-bit memory"]
            M64["m64: 64-bit memory"]
            M128["m128: 128-bit memory"]
            M256["m256: 256-bit memory"]
            M512["m512: 512-bit memory"]
            MEM["mem: Any size"]
        end
        
        subgraph "Immediate Flags"
            I8["i8: Signed 8-bit"]
            U8["u8: Unsigned 8-bit"]
            I32["i32: Signed 32-bit"]
            U32["u32: Unsigned 32-bit"]
            I64["i64: Signed 64-bit"]
        end
        
        subgraph "Special Flags"
            IMPL["implicit: Implicit operand"]
            MEMDS["memDS: DS segment"]
            MEMES["memES: ES segment"]
            MEMZAX["memZAX: [ZAX] addressing"]
        end
        
        FLAGS --> R8LO
        FLAGS --> R8HI
        FLAGS --> R16
        FLAGS --> R32
        FLAGS --> R64
        FLAGS --> XMM
        FLAGS --> YMM
        FLAGS --> ZMM
        FLAGS --> M8
        FLAGS --> M16
        FLAGS --> M32
        FLAGS --> M64
        FLAGS --> M128
        FLAGS --> M256
        FLAGS --> M512
        FLAGS --> MEM
        FLAGS --> I8
        FLAGS --> U8
        FLAGS --> I32
        FLAGS --> U32
        FLAGS --> I64
        FLAGS --> IMPL
        FLAGS --> MEMDS
        FLAGS --> MEMES
        FLAGS --> MEMZAX
    end
```

**Diagram: OSignature Flag Categories**

Each operand signature contains flags organized into categories for registers, memory operands, immediates, and special cases.

### Key Methods

| Method | Purpose |
|--------|---------|
| `equals(other)` | Checks if two operand signatures are identical |
| `xor(other)` | Returns flags that differ between signatures |
| `mergeWith(other)` | Attempts to merge two signatures; returns false if incompatible |
| `toString()` | Returns human-readable representation (e.g., `"r32\|m32\|mem"`) |
| `toAsmJitOpData()` | Converts to C++ `ROW()` macro for code generation |

### Conversion to C++ Format

The `toAsmJitOpData()` method converts operand flags to C++ code using the `ROW()` macro format:

```cpp
ROW(F(RegGpd) | F(Mem32) | F(MemUnspecified), 0xFF)
```

The first parameter combines all operand type flags, and the second is a register mask for fixed registers (0xFF for no constraint).

Sources: [tools/tablegen-x86.js:1027-1213]()

## Instruction Signature (ISignature)

The `ISignature` class extends `Array` and represents a complete instruction form as a sequence of operand signatures. It includes metadata about architecture support and implicit operands.

```mermaid
graph LR
    subgraph "ISignature Properties"
        NAME["name: string<br/>Instruction name"]
        X86["x86: boolean<br/>Supports 32-bit mode"]
        X64["x64: boolean<br/>Supports 64-bit mode"]
        IMPLICIT["implicit: number<br/>Count of implicit operands"]
        OPS["operands: OSignature[]<br/>Ordered operand list"]
    end
    
    subgraph "Example: add r32, r32"
        EX_NAME["name = 'add'"]
        EX_X86["x86 = true"]
        EX_X64["x64 = true"]
        EX_IMPL["implicit = 0"]
        EX_OP0["[0]: r32 flags"]
        EX_OP1["[1]: r32 flags"]
    end
    
    NAME --> EX_NAME
    X86 --> EX_X86
    X64 --> EX_X64
    IMPLICIT --> EX_IMPL
    OPS --> EX_OP0
    OPS --> EX_OP1
```

**Diagram: ISignature Structure and Example**

An instruction signature combines multiple operand signatures with architecture and implicit operand metadata.

### Signature Merging

The `mergeWith()` method attempts to merge two instruction signatures if they differ in only one operand position. This reduces the number of unique signatures:

**Merge Conditions:**
- Same architecture support (x86/x64)
- Same number of operands
- Same implicit operand count
- At most one operand position differs
- The differing operand can be merged (compatible register types)

**Example Merge:**
```
Signature A: add r32, r32
Signature B: add r32, m32
Result:      add r32, r32|m32
```

Sources: [tools/tablegen-x86.js:1215-1275]()

## Signature Array and Optimization

The `SignatureArray` class manages all signatures for a single instruction and performs two critical optimizations.

### Implicit Memory Size Calculation

The `calcImplicitMemSize()` method determines when memory operands don't need explicit size specifications because the size can be inferred from register operands.

```mermaid
graph TB
    START["Iterate all signatures"]
    FINDMEM["Find signature with<br/>explicit memory operand"]
    BUILDSAME["Build sameSizeSet:<br/>signatures with same mem size"]
    BUILDDIFF["Build diffSizeSet:<br/>signatures with different mem size"]
    CHECKKEY["Check register combinations<br/>for collisions"]
    COLLISION{"Collision between<br/>same and diff sets?"}
    IMPLICIT["Mark memory as implicit size"]
    EXPLICIT["Keep explicit size"]
    
    START --> FINDMEM
    FINDMEM --> BUILDSAME
    BUILDSAME --> BUILDDIFF
    BUILDDIFF --> CHECKKEY
    CHECKKEY --> COLLISION
    COLLISION -->|No collision| IMPLICIT
    COLLISION -->|Collision found| EXPLICIT
```

**Diagram: Implicit Memory Size Detection Algorithm**

The algorithm groups signatures by memory size and register patterns to detect when size can be safely inferred.

**Example:**
```
Instruction: movzx
Signatures:
  movzx r32, r8   (no mem)
  movzx r32, m8   (8-bit mem)
  movzx r32, r16  (no mem)
  movzx r32, m16  (16-bit mem)

Result: Both m8 and m16 can be implicit because the r32 destination 
        combined with r8/r16 source uniquely determines the size.
```

Sources: [tools/tablegen-x86.js:1283-1418]()

### Signature Compaction

The `compact()` method repeatedly attempts to merge compatible signatures until no more merges are possible:

```javascript
compact() {
  let didSomething = true;
  while (didSomething) {
    didSomething = false;
    for (let i = 0; i < this.length; i++) {
      let row = this[i];
      let j = i + 1;
      while (j < this.length) {
        if (row.mergeWith(this[j])) {
          this.splice(j, 1);
          didSomething = true;
          continue;
        }
        j++;
      }
    }
  }
}
```

**Compaction reduces:** `[add r32,r32] [add r32,m32] [add m32,r32]` → `[add r32,r32|m32] [add m32,r32]`

Sources: [tools/tablegen-x86.js:1420-1437]()

## Table Generation and Deduplication

The `InstSignatureTable` task orchestrates the entire signature generation process and performs global deduplication across all instructions.

```mermaid
graph TB
    subgraph "Per-Instruction Processing"
        INST["For each instruction"]
        MAKE["makeSignatures()"]
        OPTIMIZE["calcImplicitMemSize()<br/>compact()"]
    end
    
    subgraph "Global Deduplication"
        CONVERT["Convert to C++ ROW() format"]
        
        subgraph "Operand Signature Dedup"
            OSIGCHECK{"OpSig already<br/>in oSignatureMap?"}
            OSIGINDEX["Use existing index"]
            OSIGADD["Add to oSignatureArr<br/>Record index in oSignatureMap"]
        end
        
        subgraph "Instruction Signature Dedup"
            ISIGSEQ["Build InstSig sequence"]
            ISIGCHECK{"Sequence already<br/>in iSignatureMap?"}
            ISIGINDEX["Use existing index"]
            ISIGADD["Add to iSignatureArr<br/>Record indexes in iSignatureMap"]
        end
    end
    
    subgraph "Index Assignment"
        ASSIGN["inst.signatureIndex<br/>inst.signatureCount"]
    end
    
    INST --> MAKE
    MAKE --> OPTIMIZE
    OPTIMIZE --> CONVERT
    
    CONVERT --> OSIGCHECK
    OSIGCHECK -->|Yes| OSIGINDEX
    OSIGCHECK -->|No| OSIGADD
    
    OSIGINDEX --> ISIGSEQ
    OSIGADD --> ISIGSEQ
    
    ISIGSEQ --> ISIGCHECK
    ISIGCHECK -->|Yes| ISIGINDEX
    ISIGCHECK -->|No| ISIGADD
    
    ISIGINDEX --> ASSIGN
    ISIGADD --> ASSIGN
```

**Diagram: Signature Deduplication Process**

Signatures are deduplicated at two levels: individual operand signatures and complete instruction signature sequences.

### Deduplication Strategy

The system maintains two index maps to enable sharing:

| Structure | Purpose | Key | Value |
|-----------|---------|-----|-------|
| `oSignatureMap` | Operand deduplication | `ROW(...)` string | Index in `oSignatureArr` |
| `iSignatureMap` | Instruction deduplication | First signature's data | Array of indices in `iSignatureArr` |

The instruction-level deduplication uses the first signature's data as a hash key and stores multiple possible starting indices. When looking up a signature sequence, it checks if any indexed position matches the full sequence.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Generated C++ Tables

The signature system generates two main tables embedded in the C++ codebase.

### Instruction Signature Table

```cpp
#define ROW(count, x86, x64, implicit, o0, o1, o2, o3, o4, o5)
const InstDB::InstSignature InstDB::_inst_signature_table[] = {
  ROW(2, 1, 1, 0,   5,   7,   0,   0,   0,   0),  // add r32, r32
  ROW(2, 1, 1, 0,   5,   8,   0,   0,   0,   0),  // add r32, m32
  // ... more signatures ...
};
#undef ROW
```

**InstSignature Fields:**
- `count`: Number of operands
- `x86`: Supported in 32-bit mode (boolean)
- `x64`: Supported in 64-bit mode (boolean)
- `implicit`: Count of implicit operands
- `o0-o5`: Indices into `_op_signature_table` for each operand

### Operand Signature Table

```cpp
#define ROW(op_flags, reg_id)
#define F(VAL) uint64_t(InstDB::OpFlags::k##VAL)
const InstDB::OpSignature InstDB::_op_signature_table[] = {
  ROW(0, 0xFF),                                  // Null entry
  ROW(F(RegGpd), 0xFF),                         // r32, any register
  ROW(F(RegGpd), 0x01),                         // eax specifically
  ROW(F(Mem32) | F(MemUnspecified), 0xFF),      // m32
  // ... more operand signatures ...
};
#undef F
#undef ROW
```

**OpSignature Fields:**
- `op_flags`: Bitfield of `InstDB::OpFlags` enum values
- `reg_id`: Bitmask for fixed register constraint (0xFF = no constraint)

Sources: [tools/tablegen-x86.js:1562-1577]()

## Operand Type Flags

The generated operand signatures use extensive flag combinations to precisely specify operand constraints.

| Flag Category | Example Flags | Meaning |
|---------------|---------------|---------|
| **GP Registers** | `RegGpbLo`, `RegGpbHi`, `RegGpw`, `RegGpd`, `RegGpq` | 8-bit low, 8-bit high, 16-bit, 32-bit, 64-bit general purpose |
| **Vector Registers** | `RegXmm`, `RegYmm`, `RegZmm`, `RegMm` | 128-bit, 256-bit, 512-bit SIMD, 64-bit MMX |
| **Special Registers** | `RegSReg`, `RegCReg`, `RegDReg`, `RegKReg`, `RegBnd`, `RegSt`, `RegTmm` | Segment, control, debug, mask, bound, x87, tile |
| **Memory Sizes** | `Mem8`, `Mem16`, `Mem32`, `Mem64`, `Mem128`, `Mem256`, `Mem512`, `Mem1024` | Explicit memory operand sizes |
| **VSIB** | `Vm32x`, `Vm32y`, `Vm32z`, `Vm64x`, `Vm64y`, `Vm64z` | Vector memory indexing (gather/scatter) |
| **Immediates** | `ImmI8`, `ImmU8`, `ImmI32`, `ImmU32`, `ImmI64`, `ImmU64` | Signed/unsigned immediate values |
| **Relatives** | `Rel8`, `Rel32` | Relative offsets for jumps/calls |
| **Special** | `FlagImplicit`, `FlagMemBase`, `FlagMemDs`, `FlagMemEs`, `FlagMib`, `FlagTMem` | Implicit operands, segment overrides, special addressing |

Sources: [tools/tablegen-x86.js:993-1009, 1100-1212]()

## Signature Priority Comparison

Operand signatures are sorted using a priority comparison function to ensure consistent ordering in generated tables:

```javascript
const cmpOp = StringUtils.makePriorityCompare([
  "RegGpbLo", "RegGpbHi", "RegGpw", "RegGpd", "RegGpq",
  "RegXmm", "RegYmm", "RegZmm", "RegMm", "RegKReg",
  "RegSReg", "RegCReg", "RegDReg", "RegSt", "RegBnd", "RegTmm",
  "MemUnspecified", "Mem8", "Mem16", "Mem32", "Mem48", "Mem64",
  "Mem80", "Mem128", "Mem256", "Mem512", "Mem1024",
  "Vm32x", "Vm32y", "Vm32z", "Vm64x", "Vm64y", "Vm64z",
  "ImmI4", "ImmU4", "ImmI8", "ImmU8", "ImmI16", "ImmU16",
  "ImmI32", "ImmU32", "ImmI64", "ImmU64",
  "Rel8", "Rel32",
  "FlagMemBase", "FlagMemDs", "FlagMemEs", "FlagMib",
  "FlagTMem", "FlagConsecutive", "FlagImplicit"
]);
```

This ordering groups related operand types together and ensures deterministic output.

Sources: [tools/tablegen-x86.js:996-1009]()

## Runtime Usage

The generated signature tables are used during instruction validation and encoding to:

1. **Validate operand combinations** - Check if user-provided operands match any signature.
2. **Determine encoding form** - Select which instruction encoding to use based on operand types.
3. **Calculate operand sizes** - Infer memory operand sizes when marked implicit.
4. **Check architecture compatibility** - Verify instruction is legal in current mode (x86 vs x64).

The `InstDB` namespace provides accessor methods that search the signature tables based on instruction ID and operand count to quickly find matching signatures.

Sources: [tools/tablegen-x86.js:1444-1578]()

## Example: ADD Instruction Signatures

Consider the `add` instruction which has multiple forms:

```mermaid
graph TB
    subgraph "Database Entries"
        DB1["add r32, r32"]
        DB2["add r32, m32"]
        DB3["add m32, r32"]
        DB4["add r32, imm32"]
        DB5["add m32, imm32"]
    end
    
    subgraph "Initial Signatures"
        SIG1["[r32] [r32]"]
        SIG2["[r32] [m32]"]
        SIG3["[m32] [r32]"]
        SIG4["[r32] [imm32]"]
        SIG5["[m32] [imm32]"]
    end
    
    subgraph "After Compaction"
        COMP1["[r32] [r32|m32|imm32]"]
        COMP2["[m32] [r32|imm32]"]
    end
    
    subgraph "After Deduplication"
        FINAL["inst.signatureIndex = 42<br/>inst.signatureCount = 2"]
    end
    
    DB1 --> SIG1
    DB2 --> SIG2
    DB3 --> SIG3
    DB4 --> SIG4
    DB5 --> SIG5
    
    SIG1 --> COMP1
    SIG2 --> COMP1
    SIG4 --> COMP1
    SIG3 --> COMP2
    SIG5 --> COMP2
    
    COMP1 --> FINAL
    COMP2 --> FINAL
```

**Diagram: ADD Instruction Signature Generation Example**

Multiple database entries are optimized into two compact signatures through merging and deduplication.

Sources: [tools/tablegen-x86.js:1580-1754]()

## Special Cases and Hacks

The signature generation system includes several special case handlers for instructions with unusual semantics:

### LEA Instruction
```javascript
// HACK: Allow LEA to use any memory size.
if (/^(lea)$/.test(inst.name)) {
  op.flags.mem = true;
  Object.assign(op.flags, MemOp);
}
```
[tools/tablegen-x86.js:1717-1721]()

LEA calculates effective addresses and accepts memory operands of any size since it doesn't dereference memory.

### MOVSS/MOVSD Special Handling
The `InstDB::RWInfoRm::kFlagMovssMovsd` flag is explicitly set for `movss` and `movsd` instructions to handle their unique register/memory move semantics.

Sources: [tools/tablegen-x86.js:1671-1689]()

### Instruction-Specific Memory Size
String instructions like `insb`, `insw`, and `insd` explicitly set memory sizes for implicit operands during signature generation.

Sources: [tools/tablegen-x86.js:1722-1727]()

## Table Size Metrics

The signature system achieves significant compression through deduplication:

| Table | Purpose |
|-------|---------|
| `_inst_signature_table` | Maps instruction variants to operand signatures |
| `_op_signature_table` | Deduplicated operand type constraints |

Without deduplication, these tables would be 3-4x larger. The two-level indexing scheme (instruction signatures reference operand signatures) enables maximal sharing across similar instructions.

Sources: [tools/tablegen-x86.js:1444-1578]()

---

# Page: X86 Read/Write Information

# X86 Read/Write Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/x86.js](db/x86.js)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



## Purpose and Scope

This page describes the **Read/Write (RW) Information System** for x86 instructions, which analyzes and categorizes how instructions access their operands. The system generates compile-time tables that describe:

- Which operands are read, written, or both (read-modify-write).
- The bit ranges within operands that are accessed.
- Physical register dependencies and implicit operands.
- Relationships between register and memory operand sizes.

This information is critical for register allocation, instruction validation, and optimization analysis. The RW analysis is performed during the table generation phase by `tablegen-x86.js` and produces C++ lookup tables consumed by the x86 backend.

Sources: [tools/tablegen-x86.js:1910-2578]()

## System Architecture

The RW information system consists of multiple interconnected components that work together to analyze instruction operand behavior and generate optimized lookup tables.

### Component Overview

The following diagram bridges the high-level analysis concepts to the specific JavaScript entities in the table generation system.

Title: RW Information Generation Flow
```mermaid
graph TB
    subgraph "Input Data"
        DBINSTS["dbInsts array<br/>(from asmdb.x86.ISA)"]
        INSTDEF["Instruction definition<br/>(name, operands, encoding)"]
    end
    
    subgraph "InstRWInfoTable Task"
        RWINFO["rwInfo()<br/>Categorize access patterns"]
        RMINFO["rmInfo()<br/>Analyze reg/mem relationships"]
        OPINFO["Per-operand analysis<br/>(access, width, index)"]
    end
    
    subgraph "Categorization Logic"
        RWCAT["RW Categories<br/>Generic, Imul, Mov, etc."]
        RMCAT["RM Categories<br/>Fixed, Half, Quarter, etc."]
    end
    
    subgraph "C++ Index Tables"
        IDXA["rw_info_index_a_table<br/>(2-operand insts)"]
        IDXB["rw_info_index_b_table<br/>(other insts)"]
    end
    
    subgraph "C++ Data Tables"
        RWTA["rw_info_a_table<br/>RWInfo structs"]
        RWTB["rw_info_b_table<br/>RWInfo structs"]
        OPT["rw_info_op_table<br/>RWInfoOp structs"]
        RMT["rw_info_rm_table<br/>RWInfoRm structs"]
    end
    
    DBINSTS --> RWINFO
    INSTDEF --> RWINFO
    DBINSTS --> RMINFO
    
    RWINFO --> RWCAT
    RMINFO --> RMCAT
    
    RWINFO --> OPINFO
    
    RWCAT --> RWTA
    RWCAT --> RWTB
    RMCAT --> RMT
    OPINFO --> OPT
    
    RWTA --> IDXA
    RWTB --> IDXB
    
    RMT --> RWTA
    RMT --> RWTB
    OPT --> RWTA
    OPT --> RWTB
```

Sources: [tools/tablegen-x86.js:1910-2099](), [tools/tablegen-x86.js:2132-2311]()

### Dual-Index Strategy

The system maintains two parallel sets of tables to handle instructions with 2 operands separately from other operand counts. This separation improves analysis accuracy and reduces special-case handling.

Title: Dual-Index Processing Strategy
```mermaid
graph LR
    subgraph "Instruction Processing"
        INST["Instruction"]
        FILTER2["Filter 2-operand forms"]
        FILTERX["Filter other forms"]
    end
    
    subgraph "Path A: 2 Operands"
        RWA["rwInfo(o2Insts)"]
        RMA["rmInfo(o2Insts)"]
        IDXA["rw_info_index_a_table"]
        TABLEA["rw_info_a_table"]
    end
    
    subgraph "Path B: Other Operands"
        RWB["rwInfo(oxInsts)"]
        RMB["rmInfo(oxInsts)"]
        IDXB["rw_info_index_b_table"]
        TABLEB["rw_info_b_table"]
    end
    
    INST --> FILTER2
    INST --> FILTERX
    
    FILTER2 --> RWA
    FILTER2 --> RMA
    RWA --> TABLEA
    RMA --> TABLEA
    TABLEA --> IDXA
    
    FILTERX --> RWB
    FILTERX --> RMB
    RWB --> TABLEB
    RMB --> TABLEB
    TABLEB --> IDXB
```

Sources: [tools/tablegen-x86.js:1999-2076]()

## RW Categories

The system categorizes instructions into distinct classes based on their operand access patterns. Each category represents a common pattern that can be handled efficiently at runtime.

### Generic Categories

| Category | Description | Example Instructions |
|----------|-------------|---------------------|
| `Generic` | Standard access patterns where operands follow straightforward read/write rules. | Most arithmetic and logical instructions. |
| `GenericEx` | Extended generic pattern with complex operand interactions. | `vpternlogd`, `vpternlogq`. |

**Generic category** is assigned when all operands across all instruction forms follow consistent access patterns that can be described with simple read/write/modify flags and bit ranges.

Sources: [tools/tablegen-x86.js:2153-2242]()

### Special Instruction Categories

The following categories handle instructions with unique operand semantics that don't fit generic patterns:

| Category | Instructions | Rationale |
|----------|-------------|-----------|
| `Imul` | `imul` | Variable operand count with different semantics per form. |
| `Mov` | `mov` | Special handling for segment registers and control registers affecting flags. |
| `Movabs` | `movabs` | 64-bit immediate absolute addressing. |
| `Movh64` | `movhpd`, `movhps` | High 64-bit half operations. |
| `Punpcklxx` | `punpcklbw`, `punpckldq`, `punpcklwd` | Interleaved unpack operations. |
| `Vmaskmov` | `vmaskmovpd`, `vmaskmovps`, `vpmaskmovd`, `vpmaskmovq` | Conditional masked moves. |
| `Vmovddup` | `vmovddup` | Duplicate and move pattern. |
| `Vmovmskpd` | `vmovmskpd` | Extract packed double mask. |
| `Vmovmskps` | `vmovmskps` | Extract packed single mask. |

Sources: [tools/tablegen-x86.js:1922-1938](), [tools/tablegen-x86.js:2285-2287]()

### Vector Move Categories

These categories describe instructions that move partial data with specific width ratios between source and destination:

Title: Vector Move Ratio Categories
```mermaid
graph TB
    subgraph "Vmov1_8: Dest is 1/8 of Src"
        V18_1["128-bit → 16-bit"]
        V18_2["256-bit → 32-bit"]
        V18_3["512-bit → 64-bit"]
    end
    
    subgraph "Vmov1_4: Dest is 1/4 of Src"
        V14_1["128-bit → 32-bit"]
        V14_2["256-bit → 64-bit"]
        V14_3["512-bit → 128-bit"]
    end
    
    subgraph "Vmov1_2: Dest is 1/2 of Src"
        V12_1["128-bit → 64-bit"]
        V12_2["256-bit → 128-bit"]
        V12_3["512-bit → 256-bit"]
    end
    
    subgraph "Vmov2_1: Dest is 2x Src"
        V21_1["64-bit → 128-bit"]
        V21_2["128-bit → 256-bit"]
        V21_3["256-bit → 512-bit"]
    end
    
    subgraph "Vmov4_1: Dest is 4x Src"
        V41_1["32-bit → 128-bit"]
        V41_2["64-bit → 256-bit"]
        V41_3["128-bit → 512-bit"]
    end
    
    subgraph "Vmov8_1: Dest is 8x Src"
        V81_1["16-bit → 128-bit"]
        V81_2["32-bit → 256-bit"]
        V81_3["64-bit → 512-bit"]
    end
```

These categories are detected by pattern-matching against predefined operand width configurations in `rwCategoryByData`.

Sources: [tools/tablegen-x86.js:1940-1973](), [tools/tablegen-x86.js:2295-2299]()

## Operand Access Descriptors

Each operand in an instruction is described by an `RWInfoOp` structure that captures fine-grained access semantics.

### Access Patterns

Title: RWInfoOp Metadata Structure
```mermaid
graph LR
    subgraph "Access Types"
        R["Read ('R')<br/>Operand value is read"]
        W["Write ('W')<br/>Operand value is written"]
        X["Read-Write ('X')<br/>Value is read then modified"]
    end
    
    subgraph "Bit Range Info"
        INDEX["rwxIndex<br/>Starting bit position"]
        WIDTH["rwxWidth<br/>Number of bits accessed"]
    end
    
    subgraph "Special Flags"
        ZEXT["ZExt<br/>Zero-extend upper bits"]
        CONSEC["Consecutive<br/>Uses consecutive registers"]
        REGPHY["RegPhysId<br/>Fixed physical register"]
        MEMPHY["MemPhysId<br/>Fixed memory segment"]
    end
    
    R --> INDEX
    W --> INDEX
    X --> INDEX
    INDEX --> WIDTH
    
    WIDTH --> ZEXT
    WIDTH --> CONSEC
    WIDTH --> REGPHY
    WIDTH --> MEMPHY
```

### Byte Mask Encoding

The system uses 64-bit byte masks to represent which bytes of an operand are accessed. This allows efficient runtime queries about partial register usage.

**Algorithm** (`byteMaskFromBitRanges`):
1. Initialize 64-byte array to zeros.
2. For each bit range [start, end]:
   - Mark bytes containing any accessed bits as 1.
   - Byte position = bit_position / 8.
3. Pack 64 bytes into 16 hex digits (4 bits per digit).

Example: Accessing bits 0-15 (2 bytes) produces mask `0x0000000000000003`.

Sources: [tools/tablegen-x86.js:2101-2127](), [tools/tablegen-x86.js:2026-2048]()

### Operand Flags

| Flag | Meaning | Example |
|------|---------|---------|
| `Read` | Operand is read. | Source in `add eax, ebx`. |
| `Write` | Operand is overwritten. | Destination in `mov eax, 5`. |
| `RW` | Read-modify-write. | Destination in `add eax, ebx`. |
| `ZExt` | Zero-extends to full width. | 32-bit ops in x64 mode. |
| `Consecutive` | Requires consecutive regs. | Multi-reg operations. |
| `RegPhysId` | Fixed physical register. | `al` in `in al, dx`. |
| `MemPhysId` | Fixed memory location. | `[ds:esi]` in `lods`. |
| `MemBaseRW` | Memory base is modified. | String operations. |
| `MemBasePostModify` | Base register post-incremented. | `movs`, `cmps`. |
| `MemBaseWrite` | Base register is written. | `bndstx`. |
| `MemIndexWrite` | Index register is written. | `bndstx`. |
| `Unique` | Must be different from other operands. | Complex multiply-add. |

Sources: [tools/tablegen-x86.js:2025-2050](), [tools/tablegen-x86.js:2313-2329]()

## Register/Memory Relationships

The RM Info system analyzes the relationship between register and memory forms of instructions, particularly focusing on operand size consistency.

### RM Categories

Title: RM Category Decision Logic
```mermaid
graph TB
    START["Analyze instruction forms"]
    
    FIXED{"Has fixed<br/>memory size?"}
    CONSIST{"Reg and mem<br/>sizes match?"}
    REPLACE{"Can replace<br/>reg with mem?"}
    RATIO{"What is<br/>mem:reg ratio?"}
    
    START --> FIXED
    FIXED -->|Yes| CAT_FIXED["Category: Fixed"]
    FIXED -->|No| CONSIST
    
    CONSIST -->|Yes| CAT_CONSIST["Category: Consistent"]
    CONSIST -->|No| REPLACE
    
    REPLACE -->|No| CAT_NONE["Category: None"]
    REPLACE -->|Yes| RATIO
    
    RATIO -->|"1:1"| CAT_FIXED
    RATIO -->|"1:2"| CAT_HALF["Category: Half"]
    RATIO -->|"1:4"| CAT_QUARTER["Category: Quarter"]
    RATIO -->|"1:8"| CAT_EIGHTH["Category: Eighth"]
    RATIO -->|Other| CAT_SPECIAL["Category: InstructionName"]
```

Sources: [tools/tablegen-x86.js:2334-2354](), [tools/tablegen-x86.js:2356-2399]()

### Category Definitions

| Category | Memory Size | Register Size | Examples |
|----------|-------------|---------------|----------|
| `None` | N/A | N/A | No memory operand or irregular pattern. |
| `Fixed` | Fixed value | Any | Instructions with explicit memory size. |
| `Consistent` | Same as reg | Same as reg | Most ALU operations (`add`, `sub`, `xor`). |
| `Half` | reg / 2 | reg | `cvtps2pd` (32-bit mem → 64-bit reg). |
| `Quarter` | reg / 4 | reg | Narrow vector loads. |
| `Eighth` | reg / 8 | reg | Scalar vector loads. |

**Fixed memory size** is determined when all instruction forms have the same explicit memory operand size regardless of register sizes. For example, `movlps` always uses 64-bit memory.

Sources: [tools/tablegen-x86.js:2438-2456](), [tools/tablegen-x86.js:2356-2399]()

### Replaceability Analysis

The system determines which register operands can be replaced with memory operands based on consistency across instruction forms.

**Algorithm** (`rmReplaceableIndexes`):
1. For each instruction form with memory operands:
   - Extract memory operand bit positions (mi).
   - Extract register operand bit positions (ri) excluding those that can be memory.
2. Check if another form exists with registers at both ri and mi positions.
3. If all memory forms have matching register forms, mark those positions as replaceable.
4. Return bitmask of replaceable operand positions.

Example: `add eax, ebx` and `add eax, [mem]` exist → operand 1 is replaceable (mask = 0x02).

Sources: [tools/tablegen-x86.js:2401-2436]()

### Memory Ambiguity Detection

Some instructions have ambiguous memory forms where the operand size cannot be determined without additional context. The system flags these cases for special handling.

**Ambiguity detection** (`rmIsAmbiguous`):
- Build signature map of instruction forms using memory placeholder "m".
- If multiple forms map to same signature, memory size is ambiguous.
- Computed separately for X86 and X64 architectures (2-bit result).
- Special cases excluded: `call`, `movq` (marked as NOT_MEM_AMBIGUOUS).

Example: `mov [mem], 5` is ambiguous (could be byte, word, dword, or qword) → requires explicit size.

Sources: [tools/tablegen-x86.js:2477-2541](), [tools/tablegen-x86.js:1906-1908]()

## Data Structure Layout

The generated tables use a compact, cache-friendly layout optimized for runtime lookups.

### Table Hierarchy

Title: C++ Data Table Relationships
```mermaid
graph TB
    subgraph "Instruction Lookup"
        INSTID["Instruction ID"]
        OPCOUNT{"Operand<br/>count == 2?"}
    end
    
    subgraph "Index Tables (1 byte each)"
        IDXA["rw_info_index_a_table<br/>[instId]"]
        IDXB["rw_info_index_b_table<br/>[instId]"]
    end
    
    subgraph "RWInfo Tables (8 bytes each)"
        RWIA["rw_info_a_table<br/>[index]"]
        RWIB["rw_info_b_table<br/>[index]"]
    end
    
    subgraph "Supporting Tables"
        RMTBL["rw_info_rm_table<br/>RWInfoRm (4 bytes)"]
        OPTBL["rw_info_op_table<br/>RWInfoOp (24 bytes)"]
    end
    
    INSTID --> OPCOUNT
    OPCOUNT -->|Yes| IDXA
    OPCOUNT -->|No| IDXB
    
    IDXA --> RWIA
    IDXB --> RWIB
    
    RWIA --> RMTBL
    RWIA --> OPTBL
    RWIB --> RMTBL
    RWIB --> OPTBL
```

Sources: [tools/tablegen-x86.js:2078-2089](), [tools/tablegen-x86.js:1914-1920]()

### RWInfo Structure

Each `RWInfo` entry contains:

```cpp
struct RWInfo {
  uint8_t  category;         // RW category (Generic, Imul, etc.)
  uint8_t  rmInfoIndex;      // Index into rw_info_rm_table
  uint8_t  opInfoIndexes[6]; // Indices into rw_info_op_table (up to 6 operands)
};
```

The structure size is 8 bytes, providing efficient cache-line usage when accessed sequentially.

Sources: [tools/tablegen-x86.js:2065-2070]()

### RWInfoOp Structure

Each operand descriptor contains:

```cpp
struct RWInfoOp {
  uint64_t readByteMask;           // Byte mask of read bits (8 bytes)
  uint64_t writeByteMask;          // Byte mask of written bits (8 bytes)
  uint8_t  physId;                 // Physical register ID or 0xFF if none
  uint8_t  consecutiveLeadCount;   // Number of consecutive registers
  uint8_t  reserved[2];            // Padding for alignment
  uint32_t flags;                  // OpRWFlags
};
```

Total size: 24 bytes per operand descriptor.

Sources: [tools/tablegen-x86.js:2040-2048](), [tools/tablegen-x86.js:1987-1994]()

### RWInfoRm Structure

Register/Memory relationship descriptor:

```cpp
struct RWInfoRm {
  uint8_t  category;        // RM category (Fixed, Half, Quarter, etc.)
  uint8_t  rmIndexes;       // Bitmask of replaceable operand positions
  uint8_t  memFixedSize;    // Fixed memory size in bytes, or 0
  uint8_t  flags;           // Additional flags (ambiguous, etc.)
  uint32_t memExtension;    // CPU feature required for memory form
};
```

Total size: 8 bytes, but only 4 are used in the table (optimized away unused fields).

Sources: [tools/tablegen-x86.js:2052-2063](), [tools/tablegen-x86.js:1981-1985]()

## Code Generation Process

The table generation process is orchestrated by the `InstRWInfoTable` task within the larger X86TableGen pipeline.

### Generation Pipeline

Title: InstRWInfoTable.run() Pipeline
```mermaid
graph TB
    subgraph "Input Processing"
        PARSE["Parse x86instdb.cpp<br/>Extract instruction definitions"]
        QUERY["Query asmdb.x86.ISA<br/>Get all instruction forms"]
    end
    
    subgraph "InstRWInfoTable Processing"
        INIT["Initialize IndexedArrays<br/>Add default entries"]
        LOOP["For each instruction"]
        SPLIT["Split into 2-op and other"]
        ANALYZE["Analyze RW patterns (rwInfo)<br/>Analyze RM relationships (rmInfo)"]
        INDEX["Add to indexed tables<br/>Deduplicate entries"]
    end
    
    subgraph "Output Generation"
        FORMAT["Format C++ code<br/>With macros and comments"]
        INJECT["Inject into source files<br/>x86instdb.cpp"]
    end
    
    PARSE --> QUERY
    QUERY --> INIT
    INIT --> LOOP
    LOOP --> SPLIT
    SPLIT --> ANALYZE
    ANALYZE --> INDEX
    INDEX --> LOOP
    LOOP -->|Done| FORMAT
    FORMAT --> INJECT
```

Sources: [tools/tablegen-x86.js:1976-2098]()

### Analysis Flow for Each Instruction

The `rwInfo` method implements a multi-stage decision process:

1. **Special case lookup**: Check `rwCategoryByName` for hardcoded patterns.
2. **Generic analysis**: Try to fit into `Generic` category (7 passes with different step values).
3. **Pattern matching**: Try each pattern in `rwCategoryByData`.
4. **Failure handling**: Log unmatched patterns for developer review.

**Step parameter** in generic analysis:
- `-1`: Analyze all operands together.
- `0-5`: Focus analysis on specific operand position.
- Allows progressively more specific matching.

Sources: [tools/tablegen-x86.js:2285-2310]()

### Deduplication Strategy

The system uses `IndexedArray` to automatically deduplicate identical entries. This deduplication reduces table size significantly, as many instructions share identical RW patterns (e.g., all commutative arithmetic operations).

Sources: [tools/tablegen-x86.js:1917-1920](), [tools/tablegen-x86.js:1996-1997]()

## Special Cases and Edge Cases

The RW analysis system includes numerous special cases to handle x86's architectural quirks and irregular instruction patterns.

### Fixed Register Handling

Certain instructions use fixed physical registers that must be handled specially. The `fixedRegOf` function maps register names to their physical indices (0-7 for GPRs, etc.). When a fixed register is detected, the `RegPhysId` flag is set and the physical ID is stored.

Sources: [tools/tablegen-x86.js:395-434](), [tools/tablegen-x86.js:2211-2217]()

### String Instructions

String instructions modify their base registers implicitly and require special flag handling:

| Instruction | Operand 0 | Operand 1 | Special Flags |
|-------------|-----------|-----------|---------------|
| `cmps` | `[ds:rsi/esi/si]` | `[es:rdi/edi/di]` | Both: `MemBaseRW`, `MemBasePostModify` |
| `movs` | `[es:rdi/edi/di]` | `[ds:rsi/esi/si]` | Both: `MemBaseRW`, `MemBasePostModify` |
| `lods` | `al/ax/eax/rax` | `[ds:rsi/esi/si]` | Op1: `MemBaseRW`, `MemBasePostModify` |
| `stos` | `[es:rdi/edi/di]` | `al/ax/eax/rax` | Op0: `MemBaseRW`, `MemBasePostModify` |
| `scas` | `al/ax/eax/rax` | `[es:rdi/edi/di]` | Op1: `MemBaseRW`, `MemBasePostModify` |

These flags inform the register allocator that the base registers are both read and written, and that the write happens after the memory access (post-modify).

Sources: [tools/tablegen-x86.js:2313-2329]()

### Memory Extension Features

Some instruction memory forms require CPU features not required by their register forms. The system tracks these extension requirements in `RWInfoRm.memExtension` and `memExtensionIfRMI` fields.

**Example**: AVX2 `vpslld xmm, xmm, xmm` vs AVX-512 `vpslld xmm, xmm, [mem]`
- Register form: Requires AVX2.
- Memory form: Requires AVX512_F.

Sources: [tools/tablegen-x86.js:2543-2577]()

### Unique Operand Requirements

Some complex instructions require operands to use different registers. These instructions set the `Unique` flag on the destination operand, informing the register allocator that it cannot reuse source register assignments.

Sources: [tools/tablegen-x86.js:2185-2195]()

### MOV Special Handling

The `mov` instruction requires extensive special-case handling, including segment registers, control registers affecting flags, 64-bit absolute addressing (`movabs`), and zero-extension of 32-bit results in x64 mode.

Sources: [tools/tablegen-x86.js:1628-1629](), [tools/tablegen-x86.js:1785-1818](), [tools/tablegen-x86.js:1849-1858]()

## Runtime Usage

The generated tables are used throughout the x86 backend for instruction validation, optimization, and register allocation.

### Lookup Sequence

At runtime, the instruction analyzer performs this sequence:

1. Get instruction ID.
2. Determine operand count.
3. Select appropriate index table (`rw_info_index_a_table` or `rw_info_index_b_table`).
4. Load `RWInfo` entry.
5. For each operand:
   - Load `RWInfoOp` from `rw_info_op_table`.
   - Check read/write byte masks.
   - Apply flags and physical register constraints.
6. Load `RWInfoRm` for register/memory analysis.

Sources: [tools/tablegen-x86.js:2078-2089]()

### Integration with Register Allocator

The RW information directly feeds into the register allocation pass:

- **Read masks** determine liveness at instruction start.
- **Write masks** determine liveness at instruction end.
- **Consecutive flags** reserve adjacent physical registers.
- **Fixed register constraints** block allocator from using those registers.
- **Zero-extend flags** allow dead-code elimination of upper bits.

Sources: [tools/tablegen-x86.js:2197-2203]()

---

# Page: AArch64 Backend

# AArch64 Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asmjit-testing/tests/asmjit_test_assembler_a64.cpp](asmjit-testing/tests/asmjit_test_assembler_a64.cpp)
- [asmjit/arm/a64assembler.cpp](asmjit/arm/a64assembler.cpp)
- [asmjit/arm/a64compiler.h](asmjit/arm/a64compiler.h)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)

</details>



## Purpose and Scope

The AArch64 Backend provides complete support for ARM64 instruction encoding and code generation within the AsmJit framework. It implements all core abstractions (Assembler, Builder, Compiler) specifically for the ARM64 architecture, including NEON SIMD instructions. This backend enables low-latency machine code generation for 64-bit ARM processors.

For information about the x86/x64 backend, see [X86/X64 Backend](#4.1). For the unified cross-platform API that abstracts over both backends, see [UniCompiler](#4.3). Details about the core emitter hierarchy that all backends implement can be found in [Emitter Hierarchy](#2.1).

## Backend Architecture

The AArch64 backend follows the same architectural pattern as the x86 backend, implementing the three-level emitter hierarchy defined by the core system. All AArch64-specific classes reside in the `a64` namespace and inherit from corresponding base classes in the core.

**AArch64 Backend Component Structure**

```mermaid
graph TB
    subgraph "Core Abstractions"
        BaseEmitter["BaseEmitter"]
        BaseAssembler["BaseAssembler"]
        BaseBuilder["BaseBuilder"]
        BaseCompiler["BaseCompiler"]
    end
    
    subgraph "AArch64 Implementation (a64 namespace)"
        A64Assembler["a64::Assembler"]
        A64Builder["a64::Builder"]
        A64Compiler["a64::Compiler"]
        A64InstDB["a64::InstDB"]
        A64RAPass["a64::RAPass"]
        A64Operand["a64::Operand_"]
    end
    
    subgraph "Data Generation"
        ISA_JSON["db/isa_aarch64.json"]
        TableGen["tools/tablegen.js"]
    end
    
    BaseEmitter --> BaseAssembler
    BaseAssembler --> BaseBuilder
    BaseBuilder --> BaseCompiler
    
    BaseAssembler -.implements.-> A64Assembler
    BaseBuilder -.implements.-> A64Builder
    BaseCompiler -.implements.-> A64Compiler
    
    A64Assembler -->|uses| A64InstDB
    A64Builder -->|uses| A64InstDB
    A64Compiler -->|uses| A64InstDB
    
    A64Assembler -->|uses| A64Operand
    
    ISA_JSON -->|input to| TableGen
    TableGen -.generates.-> A64InstDB
```

Sources: [asmjit/arm/a64assembler.h:20-40](), [asmjit/arm/a64compiler.h:22-24](), [db/isa_aarch64.json:1-11]()

## Core Components

### a64::Assembler

The `a64::Assembler` class provides low-level, direct ARM64 instruction encoding. It inherits from `BaseAssembler` and implements ARM64-specific instruction emission methods. Each instruction is encoded immediately into the code buffer when called.

The assembler supports:
- All ARM64 base instructions (load/store, arithmetic, branches) [db/isa_aarch64.json:12-65]()
- NEON SIMD instructions (vector operations) [db/isa_aarch64.json:4-8]()
- Atomic memory operations (e.g., `cas`, `casa`) [asmjit-testing/tests/asmjit_test_assembler_a64.cpp:146-155]()
- Addressing modes including register offsets and extensions [asmjit/arm/a64assembler.cpp:48-69]()

### a64::Builder

The `a64::Builder` class extends `BaseBuilder` to provide a node-based intermediate representation for ARM64 code. Instructions are added as nodes rather than being encoded immediately, allowing post-processing, optimization, and analysis before final serialization.

### a64::Compiler

The `a64::Compiler` class is the highest-level interface, extending `BaseCompiler` with automatic register allocation capabilities. It provides methods to create virtual registers of various types:
- `new_gp32()` / `new_gp64()` for general purpose registers [asmjit/arm/a64compiler.h:55-60]()
- `new_vec128()` and scalar floating point variants (`f32x1`, `f64x1`) [asmjit/arm/a64compiler.h:87-96]()
- Stack management via `new_stack()` [asmjit/arm/a64compiler.h:128-132]()
- Constant pool management via `new_const()` [asmjit/arm/a64compiler.h:140-144]()

**AArch64 Code Generation Pipeline**

```mermaid
graph LR
    subgraph "User API"
        UserCode["User C++ Code<br/>a64::Compiler"]
    end
    
    subgraph "Compiler Layer"
        VirtRegs["Virtual Registers<br/>a64::Compiler::new_gp"]
        InstNodes["InstNode<br/>ARM64 instructions"]
        RAPass["a64::RAPass<br/>Register allocation"]
    end
    
    subgraph "Serialization"
        A64Asm["a64::Assembler"]
        CodeBuf["CodeBuffer"]
    end
    
    UserCode -->|emits| VirtRegs
    VirtRegs -->|used in| InstNodes
    InstNodes -->|processed by| RAPass
    RAPass -->|allocates physical regs| InstNodes
    InstNodes -->|serialized via| A64Asm
    A64Asm -->|encodes to| CodeBuf
```

Sources: [asmjit/arm/a64compiler.h:40-120](), [asmjit/arm/a64assembler.cpp:1-20]()

### a64::InstDB

The `a64::InstDB` namespace contains the complete ARM64 instruction database. This includes instruction encoding bits, operand signatures, and CPU feature requirements. The database handles complex ARM64 features like shifted immediates and logical immediates [db/isa_aarch64.json:31-38]().

### a64::RAPass

The `a64::RAPass` class implements register allocation specifically for ARM64. It manages the mapping of virtual registers to physical registers like `x0-x30` or `v0-v31`, while respecting special registers like `sp` (Stack Pointer) and `xzr` (Zero Register) [asmjit/arm/a64assembler.cpp:41-42]().

## Operand System

The AArch64 backend uses specific operand types defined in the `a64` namespace.

| Operand Type | Description | Code Entities |
|--------------|-------------|----------|
| `Gp` | General-purpose register | `w0-w30`, `x0-x30`, `sp`, `xzr` [db/isa_aarch64.json:3]() |
| `Vec` | Vector register | `v0-v31`, `b0-b31`, `h0-h31`, `s0-s31`, `d0-d31` [db/isa_aarch64.json:4-8]() |
| `Mem` | Memory operand | `ptr(x0)`, `ptr(x1, 16)` [asmjit-testing/tests/asmjit_test_assembler_a64.cpp:146-147]() |
| `Imm` | Immediate value | Integer constants [asmjit/arm/a64compiler.h:146-153]() |

### Instruction Database Structure

The AArch64 instruction database in `db/isa_aarch64.json` defines each instruction with its category, operand patterns, and bit-level encoding [db/isa_aarch64.json:11-30](). For detailed information about the database structure, see [AArch64 Instruction Database](#4.2.1).

## Table Generation

The AArch64 table generation process uses scripts to convert the JSON instruction database into optimized C++ data structures. This includes generating instruction IDs and name tables. For detailed information about the generation process, see [AArch64 Table Generation System](#4.2.2).

## Build Configuration

The AArch64 backend can be disabled at compile-time using the `ASMJIT_NO_AARCH64` feature flag [asmjit/arm/a64assembler.cpp:7](). This is useful for reducing binary size when ARM64 support is not required.

Sources: [asmjit/arm/a64assembler.cpp:1-21](), [asmjit/arm/a64compiler.h:1-24](), [db/isa_aarch64.json:1-10]()

---

# Page: AArch64 Instruction Database

# AArch64 Instruction Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [db/LICENSE.md](db/LICENSE.md)
- [db/aarch32.js](db/aarch32.js)
- [db/aarch64.js](db/aarch64.js)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_aarch64_sme.json](db/isa_aarch64_sme.json)
- [db/isa_x86.json](db/isa_x86.json)

</details>



## Purpose and Scope

This document describes the AArch64 instruction database structure used by AsmJit to define ARM64 assembly instructions. The database is stored in JSON format at `db/isa_aarch64.json` and serves as the canonical source for all AArch64 instruction definitions, including their encodings, operands, extensions, and metadata.

For information about how this database is converted into C++ code, see [AArch64 Table Generation System](#4.2.2). For details on the x86/x64 instruction database, see [X86 Instruction Database](#4.1.1).

## Database Location and Role

The AArch64 instruction database is located at `db/isa_aarch64.json` [db/isa_aarch64.json:1-62]() and is processed by the Node.js-based table generation system. It defines all ARM64 instructions supported by AsmJit, including:

- Base ARM64 instruction set (GP) [db/isa_aarch64.json:12-61]()
- NEON (Advanced SIMD) instructions
- Scalable Vector Extension (SVE) instructions
- Scalable Matrix Extension (SME) instructions [db/isa_aarch64_sme.json:1-15]()

The database is loaded by `db/aarch64.js` [db/aarch64.js:30-30]() and processed by `tools/tablegen.js` to generate C++ tables embedded in the AsmJit library.

**Sources:** [db/isa_aarch64.json:1-62](), [db/aarch64.js:25-30](), [db/isa_aarch64_sme.json:1-15]()

## Database Architecture

The following diagram illustrates the relationship between the JSON database, the JavaScript-based loading logic, and the final C++ entities used during code generation.

```mermaid
graph TB
    subgraph "Natural Language & Data Space"
        JSON["db/isa_aarch64.json<br/>JSON instruction definitions"]
        SME_JSON["db/isa_aarch64_sme.json<br/>SME definitions"]
    end
    
    subgraph "Processing Layer (Code Entity Space)"
        AARCH64JS["db/aarch64.js<br/>Database loader<br/>FieldInfo map"]
        TABLEGEN["tools/tablegen.js<br/>Table generator<br/>InstructionNameData"]
        UTILS["arm.Utils<br/>splitInstructionSignature()"]
    end
    
    subgraph "Generated C++ Entities"
        INSTDB["src/asmjit/arm/a64instdb.cpp<br/>Instruction tables"]
        INSTAPI["src/asmjit/arm/a64instapi.h<br/>InstId enum"]
    end
    
    JSON -->|"loaded by"| AARCH64JS
    SME_JSON -->|"loaded by"| AARCH64JS
    AARCH64JS -->|"uses"| UTILS
    AARCH64JS -->|"processed by"| TABLEGEN
    TABLEGEN -->|"generates"| INSTDB
    TABLEGEN -->|"generates"| INSTAPI
    
    INSTDB -->|"used by"| ASSEMBLER["a64::Assembler"]
    INSTAPI -->|"used by"| USERCODE["User Code"]
```

**Sources:** [db/aarch64.js:25-189](), [db/isa_aarch64.json:1-62](), [db/isa_aarch64_sme.json:1-15]()

## JSON Structure

The instruction database follows a hierarchical structure with register definitions and instruction groups:

### Register Definitions
The `registers` object defines the available register classes and their naming conventions.
```json
"registers": {
  "r": {"kind": "gp" , "any": "r", "names": ["r0-31"]},
  "v": {"kind": "vec", "any": "v", "names": ["v0-31"]}
}
```
**Sources:** [db/isa_aarch64.json:2-9]()

### Instruction Group Structure
Instructions are grouped by category (e.g., "GP", "SME").
```json
{
  "instructions": [
    {
      "category": "GP",
      "data": [
        {
          "inst": "adc Wd, Wn, Wm",
          "op": "00011010|000|Rm|000000|Rn|Rd",
          "io": "C=R"
        }
      ]
    }
  ]
}
```
**Sources:** [db/isa_aarch64.json:11-14]()

## Instruction Record Format

Each instruction record in the database defines a single instruction variant with its encoding and operands.

### Core Fields

| Field | Type | Description |
|-------|------|-------------|
| `inst` | String | Instruction signature (mnemonic and operands) [db/isa_aarch64.json:13-13]() |
| `op` | String | Bitwise encoding specification [db/isa_aarch64.json:13-13]() |
| `io` | String | Register/Flag read/write information (e.g., `C=R` for Carry Read) [db/isa_aarch64.json:13-13]() |
| `imm` | String | Immediate value encoding function (e.g., `LogicalImm(imm, 0)`) [db/isa_aarch64.json:33-33]() |
| `control` | String | Control flow type: `jump`, `branch`, or `call` [db/isa_aarch64.json:44-59]() |

**Sources:** [db/isa_aarch64.json:13-62]()

## Operand and Field Specification

### FieldInfo Map
The `FieldInfo` object in `db/aarch64.js` maps instruction fields (like `Rd`, `Rn`, `Rm`) to their bit widths and access patterns (read/write).

| Field | Bits | Access | Description |
|-------|------|--------|-------------|
| `Rd` | 5 | Write | Destination Register [db/aarch64.js:62-62]() |
| `Rn` | 5 | Read | First Source Register [db/aarch64.js:66-66]() |
| `Rm` | 5 | Read | Second Source Register [db/aarch64.js:67-67]() |
| `cond` | 4 | N/A | Condition Code [db/aarch64.js:53-53]() |
| `immZ` | 12 | N/A | Zero-extended Immediate [db/isa_aarch64.json:21-21]() |

**Sources:** [db/aarch64.js:38-111](), [db/isa_aarch64.json:21-21]()

### Instruction Signature Parsing
The `arm.Utils.splitInstructionSignature` function decomposes a signature like `adc Wd, Wn, Wm` into its mnemonic and operand list.
- **Mnemonic:** `adc`
- **Operands:** `Wd`, `Wn`, `Wm`

**Sources:** [db/aarch32.js:117-129]() (Utility logic shared across ARM backends)

## Encoding Field Format

The `op` field specifies the 32-bit instruction word using a pipe-separated bitmask format.

```
"op": "00011010|000|Rm|000000|Rn|Rd"
```

1. **Fixed Bits:** `00011010` (8 bits)
2. **Field Placeholder:** `Rm` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:67-67]()
3. **Field Placeholder:** `Rn` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:66-66]()
4. **Field Placeholder:** `Rd` (mapped to 5 bits via `FieldInfo`) [db/aarch64.js:62-62]()

For relative addressing, the syntax `relS[20:2]` is used to indicate bit slices of a signed relative offset. [db/isa_aarch64.json:29-30]()

**Sources:** [db/isa_aarch64.json:13-30](), [db/aarch64.js:38-111]()

## Data Flow: From JSON to Assembler

```mermaid
graph LR
    subgraph "Build Time"
        J[isa_aarch64.json] -->|"Parsed by"| T[tablegen.js]
        F[FieldInfo] -->|"Validates bits"| T
        T -->|"Generates"| C["a64instdb.cpp<br/>(Static Tables)"]
    end
    
    subgraph "Runtime"
        U["User: a.add(x0, x1, x2)"] -->|"Look up ID"| ID["Inst::kIdAdd"]
        ID -->|"Index into"| C
        C -->|"Get Bit Pattern"| E["Encoder"]
        E -->|"Emit"| BIN["32-bit Instruction"]
    end
```

**Sources:** [db/aarch64.js:38-111](), [db/isa_aarch64.json:11-22]()

## Comparison with X86 Database

The AArch64 database is significantly more streamlined than the X86 counterpart due to the fixed-width nature of the RISC instruction set.

| Feature | X86 (`isa_x86.json`) | AArch64 (`isa_aarch64.json`) |
| :--- | :--- | :--- |
| **Opcode Format** | Byte-based (e.g., `0F BC /r`) [db/isa_x86.json:37-37]() | Bit-based (e.g., `00011010...`) [db/isa_aarch64.json:13-13]() |
| **Instruction Length** | Variable (1-15 bytes) | Fixed (4 bytes) |
| **Complexity** | High (Prefixes, VEX/EVEX) [db/isa_x86.json:48-52]() | Low (Fixed fields) |
| **Field Mapping** | Implicit in opcode string | Explicit in `FieldInfo` [db/aarch64.js:38-111]() |

**Sources:** [db/isa_x86.json:1-53](), [db/isa_aarch64.json:1-62](), [db/aarch64.js:38-111]()

---

# Page: AArch64 Table Generation System

# AArch64 Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/generator-commons.js](tools/generator-commons.js)
- [tools/tablegen-a64.js](tools/tablegen-a64.js)
- [tools/tablegen.js](tools/tablegen.js)

</details>



## Purpose and Scope

The AArch64 Table Generation System is a Node.js-based build-time tool that converts the AArch64 instruction database into optimized C++ tables. This system generates instruction name tables, ID enumerations, and alias mappings that are compiled into the AArch64 backend.

The system is primarily implemented in `tools/tablegen.js`, which provides the core foundation and logic for instruction name encoding and task management [tools/tablegen.js:7-11](). The architecture-specific implementation for AArch64 is contained in `tools/tablegen-a64.js`, which specializes the base classes to handle AArch64-specific requirements [tools/tablegen-a64.js:76-79]().

Sources: [tools/tablegen.js:1-11](), [tools/tablegen-a64.js:1-23]()

## System Architecture

The table generation system uses a task-based architecture to manage the transformation from raw instruction data to C++ code.

```mermaid
graph TB
    subgraph "Input Layer"
        JSON["isa_aarch64.json<br/>Instruction definitions"]
    end
    
    subgraph "TableGen Core"
        TG["ArmTableGen (tablegen-a64.js)<br/>Main orchestrator"]
        INJ["Injector (tablegen.js)<br/>File injection system"]
        TG -- extends --> INJ
    end
    
    subgraph "Task Layer"
        IDENUM["IdEnum Task<br/>Generates InstId enum"]
        NAMETBL["NameTable Task<br/>Generates name tables"]
        
        TG -->|manages| IDENUM
        TG -->|manages| NAMETBL
    end
    
    subgraph "Data Structures"
        INSTNAME["InstructionNameData<br/>Name encoding/indexing"]
        ISA["asmdb.aarch64.ISA<br/>ISA Database"]
        
        IDENUM -->|uses| INSTNAME
        NAMETBL -->|uses| INSTNAME
        TG -->|queries| ISA
    end
    
    subgraph "Output Layer"
        A64DB_CPP["a64instdb.cpp<br/>Generated C++ tables"]
        A64DB_H["a64instdb.h<br/>Generated enums"]
    end
    
    JSON -->|read by| ISA
    INJ -->|injects into| A64DB_CPP
    INJ -->|injects into| A64DB_H
```

**Diagram: AArch64 TableGen Architecture**

The system follows a strict lifecycle:
1. **Load**: The `ArmTableGen` class loads the target C++ files into memory [tools/tablegen-a64.js:187-194]().
2. **Parse**: Existing instruction definitions are parsed from `a64instdb.cpp` using regex to populate the internal instruction list [tools/tablegen-a64.js:85-168]().
3. **Run**: Tasks are executed to generate new data structures based on the parsed instructions.
4. **Merge/Save**: The generated strings are injected back into the source files between specific markers [tools/tablegen-a64.js:170-181]().

Sources: [tools/tablegen.js:264-480](), [tools/tablegen-a64.js:76-203]()

## Core Components

### ArmTableGen Class

`ArmTableGen` is the AArch64-specific implementation of the generation orchestrator. It handles the specific regex parsing of the `INST()` macro used in AsmJit's AArch64 backend.

```mermaid
classDiagram
    class Injector {
        +files: Object
        +load(fileList)
        +save()
        +inject(key, str, size)
    }
    
    class TableGen {
        +arch: string
        +tasks: Task[]
        +insts: Instruction[]
        +addTask(task)
        +runTasks()
    }
    
    class ArmTableGen {
        +parse()
        +merge()
        +onBeforeRun()
        +onAfterRun()
    }
    
    Injector <|-- TableGen
    TableGen <|-- ArmTableGen
```

**Diagram: AArch64 TableGen Class Hierarchy**

The `parse()` method specifically extracts fields like `enumName`, `encoding`, `opcodeData`, and `rwInfo` from the C++ source [tools/tablegen-a64.js:133-162]().

| Method | File | Description |
|--------|------|-------------|
| `onBeforeRun` | [tools/tablegen-a64.js:187-196]() | Loads AArch64 source files and initiates parsing. |
| `parse` | [tools/tablegen-a64.js:85-168]() | Uses regex to extract instruction metadata from `a64instdb.cpp`. |
| `merge` | [tools/tablegen-a64.js:170-181]() | Re-formats instructions into the `INST()` macro and injects them. |

Sources: [tools/tablegen.js:373-480](), [tools/tablegen-a64.js:76-203]()

### Instruction Name Encoding

To minimize the memory footprint of instruction names, `InstructionNameData` implements a hybrid encoding scheme.

#### Small Name Encoding
Names up to 6 characters consisting only of `[a-z0-4]` are packed into a 32-bit integer using 5 bits per character [tools/tablegen.js:69-77](). Bit 31 is set to 1 to signal this encoding [tools/tablegen.js:76]().

- **Character Mapping**: 'a'-'z' maps to 1-26, '0'-'4' maps to 27-31 [tools/tablegen.js:38-45]().

#### Large Name Encoding
Names that do not fit the "small" criteria are split into a **prefix** and a **suffix** [tools/tablegen.js:124-126](). These parts are stored in a deduplicated string table.

- **Bit Layout**:
    - `[11:0]`: Prefix Index [tools/tablegen.js:181]()
    - `[15:12]`: Prefix Length [tools/tablegen.js:181]()
    - `[27:16]`: Suffix Index [tools/tablegen.js:181]()
    - `[31:28]`: Suffix Length [tools/tablegen.js:181]()

Sources: [tools/tablegen.js:38-200]()

## Task System

The system uses a `Task` class to encapsulate generation logic. Tasks can have dependencies on other tasks, ensuring correct execution order [tools/tablegen.js:264-280]().

### IdEnum Task
Generates the `InstId` enumeration for AArch64. It maps instruction names to unique identifiers and handles ASIMD (Neon) instruction naming conventions [tools/tablegen-a64.js:209-229]().

### NameTable Task
Generates the optimized lookup tables for instruction names. It utilizes the `InstructionNameData` class to produce the `_inst_name_index_table` and `_inst_name_string_table` [tools/tablegen.js:537-550]().

```mermaid
graph LR
    subgraph "NameTable Task (tools/tablegen.js)"
        A["Add Names"] --> B["index()"]
        B --> C["formatStringTable()"]
        B --> D["formatIndexTable()"]
        C --> E["Inject: NameStringTable"]
        D --> F["Inject: NameIndexTable"]
    end
```

**Diagram: NameTable Task Flow**

Sources: [tools/tablegen.js:486-655](), [tools/tablegen-a64.js:209-239]()

## Code Injection System

The `Injector` class manages the modification of C++ files. It searches for specific comment markers and replaces the content between them [tools/tablegen.js:328-351]().

**Marker Format**:
```cpp
// ${Key:Begin}
... generated content ...
// ${Key:End}
```

The `inject(key, str, size)` method performs the replacement and tracks the size of the generated data for reporting [tools/tablegen.js:336-348]().

Sources: [tools/tablegen.js:286-368]()

---

# Page: UniCompiler

# UniCompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [asmjit/ujit/unicompiler.h](asmjit/ujit/unicompiler.h)

</details>



## Purpose and Scope

UniCompiler is AsmJit's unified cross-platform compiler abstraction that provides a target-independent code generation API for X86, X86_64, and AArch64 architectures. It wraps architecture-specific compilers and translates platform-agnostic instruction calls into appropriate native instruction sequences. UniCompiler does not introduce its own intermediate representation; instead, it directly maps to backend-specific instructions while maintaining a consistent API surface.

The UniCompiler system is enabled by default unless `ASMJIT_NO_UJIT` is defined in the build configuration [CMakeLists.txt:91-97]().

Sources: [asmjit/ujit/unicompiler.h:1-23](), [CMakeLists.txt:91-97]()

## Architecture Overview

UniCompiler sits at the abstraction boundary between user code and architecture-specific compiler implementations. It uses a `BackendCompiler` pointer to delegate the actual node management and register allocation to the underlying architecture-specific compiler.

### Entity Mapping: Architecture to Code

The following diagram bridges the conceptual architecture to the specific classes and members found in the codebase.

```mermaid
graph TB
    subgraph "UniCompiler Layer [asmjit/ujit/unicompiler.h]"
        UC["UniCompiler Class"]
        CC_PTR["cc: BackendCompiler*"]
        FEAT["_features: CpuFeatures"]
        CT_REF["_ct_ref: VecConstTableRef"]
    end
    
    subgraph "Backend Abstraction [asmjit/ujit/ujitbase.h]"
        BC["BackendCompiler Alias"]
    end
    
    subgraph "Architecture Backends"
        X86C["x86::Compiler"]
        A64C["a64::Compiler"]
    end
    
    UC -->|"wraps"| CC_PTR
    CC_PTR -->|"points to"| BC
    BC -->|"resolves to (X86)"| X86C
    BC -->|"resolves to (ARM)"| A64C
    
    UC -->|"initializes"| FEAT
    UC -->|"manages constants"| CT_REF
```

Sources: [asmjit/ujit/unicompiler.h:136-169](), [asmjit/ujit/ujitbase.h:1-20]()

## Core Components

### BackendCompiler

`ujit::BackendCompiler` is a compile-time type alias that resolves to the appropriate architecture-specific compiler based on the target platform. This allows UniCompiler to maintain a single implementation while delegating actual code generation to specialized backends.

| Platform | BackendCompiler Resolves To |
|----------|----------------------------|
| X86/X64  | `x86::Compiler` |
| AArch64  | `a64::Compiler` |

The BackendCompiler is provided as the `cc` member of `UniCompiler` [asmjit/ujit/unicompiler.h:136](), allowing direct access to backend-specific functionality when universal abstractions are insufficient.

Sources: [asmjit/ujit/unicompiler.h:136](), [asmjit/ujit/ujitbase.h:9-15]()

### UniCompiler Class

`ujit::UniCompiler` wraps a `BackendCompiler` instance and provides platform-independent code generation methods. It requires explicit initialization with CPU features and hints, as these are used to select appropriate instruction encodings and optimization strategies [asmjit/ujit/unicompiler.h:222-227]().

**Key Members:**
- `cc`: Pointer to the underlying `BackendCompiler` [asmjit/ujit/unicompiler.h:136]().
- `_features`: Target `CpuFeatures` used for instruction selection [asmjit/ujit/unicompiler.h:169]().
- `_vec_width`: Current SIMD width (e.g., `k128`, `k256`) [asmjit/ujit/unicompiler.h:177]().
- `_ct_ref`: Reference to a `VecConstTable` for global constants [asmjit/ujit/unicompiler.h:141]().

Sources: [asmjit/ujit/unicompiler.h:136-183](), [asmjit/ujit/unicompiler.h:222-227]()

## Operand Abstractions

UniCompiler provides type aliases for operands that resolve to platform-specific implementations. These are defined in `uniop.h`.

### Universal Operand Mapping

```mermaid
graph LR
    subgraph "Universal Aliases [asmjit/ujit/uniop.h]"
        UGP["ujit::Gp"]
        UVEC["ujit::Vec"]
        UMEM["ujit::Mem"]
    end
    
    subgraph "X86 Types [asmjit/x86.h]"
        X86GP["x86::Gp"]
        X86VEC["x86::Vec"]
        X86MEM["x86::Mem"]
    end
    
    subgraph "AArch64 Types [asmjit/a64.h]"
        A64GP["a64::Gp"]
        A64VEC["a64::Vec"]
        A64MEM["a64::Mem"]
    end
    
    UGP -.->|"#ifdef ASMJIT_UJIT_X86"| X86GP
    UGP -.->|"#ifdef ASMJIT_UJIT_AARCH64"| A64GP
    UVEC -.->|"#ifdef ASMJIT_UJIT_X86"| X86VEC
    UVEC -.->|"#ifdef ASMJIT_UJIT_AARCH64"| A64VEC
    UMEM -.->|"#ifdef ASMJIT_UJIT_X86"| X86MEM
    UMEM -.->|"#ifdef ASMJIT_UJIT_AARCH64"| A64MEM
```

### Instruction Categories

UniCompiler organizes instructions into categories based on operand types to provide a consistent interface across architectures [asmjit/ujit/unicompiler.h:203-214]().

| Type | Description |
|------|-------------|
| `UniOpCond` | Condition-based operations (branches, selects) |
| `UniOpRM` / `UniOpMR` | Load/Store operations between registers and memory |
| `UniOpRR` / `UniOpRRR` | General-purpose register operations (2 or 3 operands) |
| `UniOpVVV` | Three-operand vector instructions (e.g., `v_add_i32`) |
| `UniOpVVVI` | Three-operand vector instructions with an immediate |

Sources: [asmjit/ujit/unicompiler.h:203-214](), [asmjit/ujit/uniop.h:1-50]()

## Code Generation Pipeline

The following diagram shows the data flow from a universal instruction call through to the final backend node insertion.

```mermaid
sequenceDiagram
    participant User
    participant UC as UniCompiler
    participant BE as BackendCompiler (cc)
    participant Node as BaseNode/InstNode
    
    User->>UC: v_add_i32(v0, v1, v2)
    Note over UC: Check _features for<br/>AVX/SSE or NEON
    UC->>BE: newInst(InstId, v0, v1, v2)
    BE->>Node: Create Instruction Node
    Node-->>BE: Return Node
    BE-->>UC: Return Node
    UC-->>User: Return Node
```

Sources: [asmjit/ujit/unicompiler.h:136-157](), [asmjit/ujit/unicompiler.h:237-240]()

## Architecture-Specific Extensions

UniCompiler tracks architecture extensions using internal bitmasks to determine which instructions can be safely emitted for the target CPU.

### X86 Extensions
- **GP Extensions**: ADX, BMI, BMI2, LZCNT, MOVBE, POPCNT [asmjit/ujit/unicompiler.h:39-48]().
- **SSE Extensions**: SSE2 through SSE4.2, PCLMULQDQ [asmjit/ujit/unicompiler.h:50-60]().
- **AVX Extensions**: AVX, AVX2, FMA, AVX512 (multiple variants) [asmjit/ujit/unicompiler.h:62-87]().

### AArch64 Extensions
- **GP Extensions**: LSE, LSE2, LSE128, FLAGM, LS64 [asmjit/ujit/unicompiler.h:91-102]().
- **ASIMD Extensions**: NEON, DOTPROD, SVE (via ASIMD mapping), SHA, SM3/SM4 [asmjit/ujit/unicompiler.h:104-126]().

Sources: [asmjit/ujit/unicompiler.h:38-128]()

## Testing and Validation

UniCompiler is tested using a dedicated test runner defined in the CI configuration.

- **Test Command**: `asmjit_test_unicompiler` [.github/workflows/build-config.json:21]().
- **CI Coverage**: Tested across Linux (GCC/Clang), Windows (MSVC), and macOS platforms [.github/workflows/build.yml:38-150]().

Sources: [.github/workflows/build-config.json:21](), [.github/workflows/build.yml:33-150]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [configure.sh](configure.sh)
- [configure_sanitizers.sh](configure_sanitizers.sh)
- [configure_vs2022_x64.bat](configure_vs2022_x64.bat)
- [configure_vs2022_x86.bat](configure_vs2022_x86.bat)

</details>



This page provides a comprehensive guide to AsmJit's CMake-based build system, covering library types, feature flags, platform detection, and compiler configuration.

## Overview

AsmJit uses CMake (minimum version 3.24) as its build system [CMakeLists.txt:46-46](). The build system is responsible for:

- Configuring library types (embed/static/shared) [CMakeLists.txt:8-9]()
- Managing feature flags and modular compilation [CMakeLists.txt:72-97]()
- Detecting platform capabilities and linking dependencies [CMakeLists.txt:450-500]()
- Setting compiler-specific flags and optimizations [CMakeLists.txt:384-427]()
- Building test suites and benchmarks [CMakeLists.txt:598-712]()

The build system produces a single unified target `asmjit::asmjit` that can be consumed in three different ways depending on configuration [CMakeLists.txt:4-9]().

**Related Pages:**
- **[CMake Configuration](#5.1)**: Detailed CMake target setup and library types
- **[Feature Flags and Modularity](#5.2)**: Feature dependency hierarchy and build options
- **[Platform Detection and Dependencies](#5.3)**: Platform-specific dependency resolution
- **[Compiler Flags and Optimization](#5.4)**: Compiler-specific flag configuration

Sources: [CMakeLists.txt:1-46](), [CMakeLists.txt:536-568]()

## Build System Architecture

**Diagram: CMake Build System Structure**

```mermaid
graph TB
    subgraph "CMakeLists.txt"
        CMAKE_OPTIONS["CMake Options<br/>ASMJIT_EMBED/STATIC/TEST<br/>Feature flags<br/>Backend selection"]
        CMAKE_UTILS["CMake Utilities<br/>asmjit_detect_target_arch()<br/>asmjit_detect_cflags()<br/>asmjit_detect_sanitizers()<br/>asmjit_add_target()"]
        CMAKE_PLATFORM["Platform Detection<br/>Windows/Linux/macOS/BSD<br/>Dependency resolution<br/>pthread/librt/libc"]
        CMAKE_COMPILER["Compiler Configuration<br/>MSVC/GCC/Clang flags<br/>Sanitizer setup<br/>Optimization levels"]
    end
    
    subgraph "Build Output"
        ASMJIT_SRC["ASMJIT_SRC<br/>Source file list<br/>asmjit/core.h, etc."]
        ASMJIT_LIBS["ASMJIT_LIBS<br/>Platform libraries<br/>c/pthread/rt/root"]
        ASMJIT_CFLAGS["ASMJIT_CFLAGS<br/>Public flags<br/>ASMJIT_STATIC"]
        ASMJIT_PRIVATE_CFLAGS["ASMJIT_PRIVATE_CFLAGS<br/>Private flags<br/>Warnings/optimizations"]
    end
    
    subgraph "CMake Targets"
        EMBED_TARGET["asmjit_embed<br/>INTERFACE library"]
        STATIC_TARGET["asmjit (STATIC)<br/>Static library"]
        SHARED_TARGET["asmjit (SHARED)<br/>Shared library"]
        ALIAS["asmjit::asmjit<br/>Target alias"]
    end
    
    CMAKE_OPTIONS --> CMAKE_UTILS
    CMAKE_OPTIONS --> CMAKE_PLATFORM
    CMAKE_OPTIONS --> CMAKE_COMPILER
    
    CMAKE_UTILS --> ASMJIT_SRC
    CMAKE_PLATFORM --> ASMJIT_LIBS
    CMAKE_COMPILER --> ASMJIT_CFLAGS
    CMAKE_COMPILER --> ASMJIT_PRIVATE_CFLAGS
    
    ASMJIT_SRC --> EMBED_TARGET
    ASMJIT_SRC --> STATIC_TARGET
    ASMJIT_SRC --> SHARED_TARGET
    
    ASMJIT_LIBS --> EMBED_TARGET
    ASMJIT_LIBS --> STATIC_TARGET
    ASMJIT_LIBS --> SHARED_TARGET
    
    EMBED_TARGET --> ALIAS
    STATIC_TARGET --> ALIAS
    SHARED_TARGET --> ALIAS
    
    style ALIAS stroke-width:3px
```

The build system determines `ASMJIT_TARGET_TYPE` based on options and creates the appropriate CMake target [CMakeLists.txt:111-118](). All variations are exposed through the `asmjit::asmjit` alias [CMakeLists.txt:565-568]().

Sources: [CMakeLists.txt:111-118](), [CMakeLists.txt:359-382](), [CMakeLists.txt:536-568]()

## Library Types and Integration

**Diagram: Library Type Selection**

```mermaid
graph TD
    OPTIONS["CMake Options"]
    
    EMBED_CHECK{ASMJIT_EMBED?}
    STATIC_CHECK{ASMJIT_STATIC?}
    
    EMBED_TYPE["ASMJIT_TARGET_TYPE=EMBED"]
    STATIC_TYPE["ASMJIT_TARGET_TYPE=STATIC"]
    SHARED_TYPE["ASMJIT_TARGET_TYPE=SHARED"]
    
    EMBED_TARGET["add_library(asmjit_embed INTERFACE)<br/>target_sources(INTERFACE)<br/>Header-only integration"]
    STATIC_TARGET["asmjit_add_target(asmjit STATIC)<br/>add_library(asmjit STATIC)<br/>Compiled static library"]
    SHARED_TARGET["asmjit_add_target(asmjit SHARED)<br/>add_library(asmjit SHARED)<br/>Compiled shared library"]
    
    ALIAS["add_library(asmjit::asmjit ALIAS)"]
    
    OPTIONS --> EMBED_CHECK
    EMBED_CHECK -->|ON| EMBED_TYPE
    EMBED_CHECK -->|OFF| STATIC_CHECK
    STATIC_CHECK -->|ON| STATIC_TYPE
    STATIC_CHECK -->|OFF| SHARED_TYPE
    
    EMBED_TYPE --> EMBED_TARGET
    STATIC_TYPE --> STATIC_TARGET
    SHARED_TYPE --> SHARED_TARGET
    
    EMBED_TARGET --> ALIAS
    STATIC_TARGET --> ALIAS
    SHARED_TARGET --> ALIAS
```

Sources: [CMakeLists.txt:64-65](), [CMakeLists.txt:111-118](), [CMakeLists.txt:538-568]()

### Embed Mode (INTERFACE Library)

When `ASMJIT_EMBED=ON`, the build system creates an INTERFACE library named `asmjit_embed` that includes source files directly [CMakeLists.txt:538-544](). No compilation occurs at this stage; AsmJit is compiled with the consumer target [CMakeLists.txt:11-15]().

### Static Library Mode

When `ASMJIT_STATIC=ON`, the build system creates a static library [CMakeLists.txt:558-563](). This mode defines `ASMJIT_STATIC` which affects symbol visibility [CMakeLists.txt:502-504]().

### Shared Library Mode

By default (when `ASMJIT_STATIC=OFF` and `ASMJIT_EMBED=OFF`), AsmJit builds as a shared library (.dll/.so/.dylib) [CMakeLists.txt:111-118]().

## Configuration Options

### Feature Flags and Backends

| Option | Default | Description |
|--------|---------|-------------|
| `ASMJIT_NO_X86` | `OFF` | Disable X86/X64 backend [CMakeLists.txt:72-72]() |
| `ASMJIT_NO_AARCH64` | `OFF` | Disable AArch64 backend [CMakeLists.txt:73-73]() |
| `ASMJIT_NO_JIT` | `OFF` | Disable `VirtMem`, `JitAllocator`, and `JitRuntime` [CMakeLists.txt:75-75]() |
| `ASMJIT_NO_LOGGING` | `${ASMJIT_NO_TEXT}` | Disable logging features [CMakeLists.txt:77-77]() |
| `ASMJIT_NO_BUILDER` | `OFF` | Disable `BaseBuilder` emitter [CMakeLists.txt:79-79]() |
| `ASMJIT_NO_COMPILER` | Auto | Disable `BaseCompiler` emitter [CMakeLists.txt:81-88]() |

For a complete list of modularity flags, see **[Feature Flags and Modularity](#5.2)**.

## Continuous Integration and Sanitizers

AsmJit employs a robust CI pipeline via GitHub Actions, testing across multiple compilers (GCC 9-14, Clang 14-19, MSVC) and architectures [build.yml:33-118]().

**Diagram: Diagnostic Build Flow**

```mermaid
graph LR
    subgraph "Sanitizers (ASMJIT_SANITIZE)"
        ASAN["ASMJIT_SANITIZE=address<br/>AddressSanitizer"]
        MSAN["ASMJIT_SANITIZE=memory<br/>MemorySanitizer"]
        UBSAN["ASMJIT_SANITIZE=undefined<br/>UBSan"]
    end
    
    subgraph "CI Verification"
        ANALYZE["analyze-build<br/>Static Analysis"]
        VALGRIND["valgrind<br/>Memory Tracking"]
        VERIFY["node enumgen.js --verify<br/>Source Consistency"]
    end
    
    ASAN --> TEST_RUNNER["asmjit_test_runner"]
    MSAN --> TEST_RUNNER
    UBSAN --> TEST_RUNNER
    VALGRIND --> TEST_RUNNER
```

Sources: [build.yml:38-43](), [build-config.json:2-6](), [CMakeLists.txt:61-62]()

### Integration Methods

The recommended way to consume AsmJit is via `add_subdirectory()` [CMakeLists.txt:20-29]():

```cmake
set(ASMJIT_STATIC ON)
add_subdirectory(3rdparty/asmjit asmjit)
target_link_libraries(test_app asmjit::asmjit)
```

Sources: [CMakeLists.txt:26-33]()

## Summary

AsmJit provides a flexible CMake-based build system that can be configured for shared, static, or embedded use. It features deep platform detection and extensive modularity through feature flags. For details on specific areas, refer to the child pages:

- **[CMake Configuration](#5.1)**
- **[Feature Flags and Modularity](#5.2)**
- **[Platform Detection and Dependencies](#5.3)**
- **[Compiler Flags and Optimization](#5.4)**

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)

</details>



This page describes AsmJit's CMake build system, focusing on library types, build options, target configuration, and integration patterns. For information about specific feature flags that disable components, see [5.2 Feature Flags and Modularity](). For platform-specific dependency detection, see [5.3 Platform Detection and Dependencies](). For compiler-specific optimization flags, see [5.4 Compiler Flags and Optimization]().

## Purpose and Scope

The CMake configuration system provides a flexible build infrastructure that supports three distinct library consumption models: embedded (interface library), static library, and shared library. The system creates a unified `asmjit::asmjit` target alias that adapts to the selected mode, simplifying integration into dependent projects. This page documents the core CMake structure, library type selection, target configuration, and consumption patterns.

## Library Types and Target Modes

AsmJit supports three library modes controlled by CMake options. The mode selection determines how AsmJit is compiled and linked into consuming projects.

### Library Type Decision Flow

```mermaid
graph TB
    START["CMake Configuration"]
    
    EMBED_CHECK{"ASMJIT_EMBED<br/>option set?"}
    STATIC_CHECK{"ASMJIT_STATIC<br/>option set?"}
    
    EMBED_TARGET["Target Type: EMBED<br/>Interface Library"]
    STATIC_TARGET["Target Type: STATIC<br/>Static Library"]
    SHARED_TARGET["Target Type: SHARED<br/>Shared Library (default)"]
    
    EMBED_LIB["add_library(asmjit_embed INTERFACE)"]
    STATIC_LIB["add_library(asmjit STATIC)"]
    SHARED_LIB["add_library(asmjit SHARED)"]
    
    ALIAS["add_library(asmjit::asmjit ALIAS ...)"]
    
    START --> EMBED_CHECK
    EMBED_CHECK -->|"ON"| EMBED_TARGET
    EMBED_CHECK -->|"OFF"| STATIC_CHECK
    STATIC_CHECK -->|"ON"| STATIC_TARGET
    STATIC_CHECK -->|"OFF"| SHARED_TARGET
    
    EMBED_TARGET --> EMBED_LIB
    STATIC_TARGET --> STATIC_LIB
    SHARED_TARGET --> SHARED_LIB
    
    EMBED_LIB --> ALIAS
    STATIC_LIB --> ALIAS
    SHARED_LIB --> ALIAS
```

**Sources:** [CMakeLists.txt:64-117]()

### Embedded Mode (Interface Library)

In embedded mode, AsmJit is provided as an interface library with no intermediate compilation step. Source files are directly compiled into the consuming target.

| Aspect | Behavior |
|--------|----------|
| CMake Option | `ASMJIT_EMBED=ON` |
| Target Name | `asmjit_embed` |
| Target Type | `INTERFACE` |
| Compilation | Sources compiled with consumer's flags |
| Installation | Disabled (no install instructions added) |
| Use Case | Maximum control over compilation settings |

```mermaid
graph LR
    EMBED_OPT["ASMJIT_EMBED=ON"]
    INTERFACE["add_library(asmjit_embed INTERFACE)"]
    SRC["target_sources(...INTERFACE ASMJIT_SRC)"]
    CONSUMER["User Target"]
    
    EMBED_OPT --> INTERFACE
    INTERFACE --> SRC
    SRC --> CONSUMER
    
    CONSUMER -->|"compiles directly"| CODE["Compiled Object Files"]
```

The embedded target is created using `add_library(... INTERFACE)` which ensures that the consuming target's C++ flags are used to compile the embedded AsmJit source code.

**Sources:** [CMakeLists.txt:11-15](), [CMakeLists.txt:64](), [CMakeLists.txt:111-112]()

### Static Library Mode

Static library mode creates a compiled static library that is linked into consuming targets.

| Aspect | Behavior |
|--------|----------|
| CMake Option | `ASMJIT_STATIC=ON` (implied by `ASMJIT_EMBED=ON`) |
| Target Name | `asmjit` |
| Target Type | `STATIC` |
| Compilation | Pre-compiled into `.a` or `.lib` |
| Installation | Enabled by default |
| Use Case | Standard static linking, single compilation |

**Sources:** [CMakeLists.txt:65](), [CMakeLists.txt:113-114]()

### Shared Library Mode

Shared library mode creates a dynamic library that is loaded at runtime.

| Aspect | Behavior |
|--------|----------|
| CMake Option | Default when both `EMBED` and `STATIC` are `OFF` |
| Target Name | `asmjit` |
| Target Type | `SHARED` |
| Compilation | Pre-compiled into `.so`, `.dll`, or `.dylib` |
| Installation | Enabled by default |
| Use Case | Reduce binary size, share code across processes |

**Sources:** [CMakeLists.txt:115-117]()

## Build Configuration Options

The build system exposes several categories of options that control library features, testing, and compilation behavior.

### Core Build Options

```mermaid
graph TB
    subgraph "Library Type Options"
        EMBED["ASMJIT_EMBED<br/>Default: OFF"]
        STATIC["ASMJIT_STATIC<br/>Default: OFF (or ON if EMBED=ON)"]
    end
    
    subgraph "Development Options"
        TEST["ASMJIT_TEST<br/>Build tests and benchmarks<br/>Default: OFF"]
        SANITIZE["ASMJIT_SANITIZE<br/>Sanitizer flags<br/>Default: empty string"]
        SANITIZE_OPTS["ASMJIT_SANITIZE_OPTS<br/>Extra sanitizer flags<br/>Default: empty string"]
    end
    
    subgraph "Feature Control Options"
        NO_ABI["ASMJIT_NO_ABI_NAMESPACE<br/>Default: OFF"]
        NO_NATVIS["ASMJIT_NO_NATVIS<br/>Default: OFF"]
        NO_CUSTOM["ASMJIT_NO_CUSTOM_FLAGS<br/>Default: OFF"]
        NO_SHM["ASMJIT_NO_SHM_OPEN<br/>Default: OFF"]
    end
    
    subgraph "Architecture & Feature Flags"
        NO_X86["ASMJIT_NO_X86<br/>Default: OFF"]
        NO_AARCH64["ASMJIT_NO_AARCH64<br/>Default: OFF"]
        NO_FOREIGN["ASMJIT_NO_FOREIGN<br/>Default: OFF"]
        NO_JIT["ASMJIT_NO_JIT<br/>Default: OFF"]
        NO_TEXT["ASMJIT_NO_TEXT<br/>Default: OFF"]
        NO_LOGGING["ASMJIT_NO_LOGGING<br/>Default: NO_TEXT"]
        NO_INTRO["ASMJIT_NO_INTROSPECTION<br/>Default: OFF"]
        NO_BUILDER["ASMJIT_NO_BUILDER<br/>Default: OFF"]
        NO_COMPILER["ASMJIT_NO_COMPILER<br/>Depends on BUILDER and INTROSPECTION"]
        NO_UJIT["ASMJIT_NO_UJIT<br/>Depends on COMPILER"]
    end
```

**Sources:** [CMakeLists.txt:61-97]()

### Option Dependencies

The CMake system enforces dependencies between options automatically. For example, `ASMJIT_NO_COMPILER` is forced to `ON` if either the Builder or Introspection components are disabled.

```mermaid
graph TB
    NO_BUILDER["ASMJIT_NO_BUILDER"]
    NO_INTRO["ASMJIT_NO_INTROSPECTION"]
    
    CHECK1{"Either NO_BUILDER<br/>or NO_INTROSPECTION<br/>enabled?"}
    
    NO_BUILDER --> CHECK1
    NO_INTRO --> CHECK1
    
    CHECK1 -->|"YES"| FORCE_COMPILER["Force<br/>ASMJIT_NO_COMPILER=ON"]
    CHECK1 -->|"NO"| ALLOW_COMPILER["Allow<br/>ASMJIT_NO_COMPILER option"]
    
    FORCE_COMPILER --> NO_COMPILER["ASMJIT_NO_COMPILER"]
    ALLOW_COMPILER --> NO_COMPILER
    
    NO_COMPILER --> CHECK2{"NO_COMPILER<br/>enabled?"}
    
    CHECK2 -->|"YES"| FORCE_UJIT["Force<br/>ASMJIT_NO_UJIT=ON"]
    CHECK2 -->|"NO"| ALLOW_UJIT["Allow<br/>ASMJIT_NO_UJIT option"]
    
    FORCE_UJIT --> NO_UJIT["ASMJIT_NO_UJIT"]
    ALLOW_UJIT --> NO_UJIT
```

**Sources:** [CMakeLists.txt:81-97]()

## Target Configuration

The build system defines several internal variables that configure compilation and linking.

### Configuration Variables

| Variable | Purpose | Scope |
|----------|---------|-------|
| `ASMJIT_INCLUDE_DIRS` | Include directories (root directory) | Public |
| `ASMJIT_LIBS` | Linker dependencies | Private |
| `ASMJIT_CFLAGS` | Public compiler flags | Public |
| `ASMJIT_PRIVATE_CFLAGS` | Private compiler flags independent of build type | Private |
| `ASMJIT_PRIVATE_CFLAGS_DBG` | Private compiler flags used by debug builds | Private |
| `ASMJIT_PRIVATE_CFLAGS_REL` | Private compiler flags used by release builds | Private |
| `ASMJIT_SANITIZE_CFLAGS` | Compiler flags required by enabled sanitizers | Private |
| `ASMJIT_SANITIZE_LFLAGS` | Linker flags required by enabled sanitizers | Private |

**Sources:** [CMakeLists.txt:102-109]()

### Target Type Variable

The `ASMJIT_TARGET_TYPE` variable holds the resolved target type string, which is logged during the configuration phase:

```mermaid
graph LR
    EMBED_ON["ASMJIT_EMBED=ON"]
    STATIC_ON["ASMJIT_STATIC=ON"]
    NEITHER["Both OFF"]
    
    EMBED_ON --> TYPE_EMBED["ASMJIT_TARGET_TYPE='EMBED'"]
    STATIC_ON --> TYPE_STATIC["ASMJIT_TARGET_TYPE='STATIC'"]
    NEITHER --> TYPE_SHARED["ASMJIT_TARGET_TYPE='SHARED'"]
    
    TYPE_EMBED --> LOG["message(STATUS ...configuring...)"]
    TYPE_STATIC --> LOG
    TYPE_SHARED --> LOG
```

**Sources:** [CMakeLists.txt:111-118]()

## Consumption and Integration Patterns

### Basic Integration Example

The recommended integration pattern uses `add_subdirectory()` to include AsmJit as a sub-project. This allows the consumer to control AsmJit options before they are processed.

```cmake
# == Configure AsmJit options ==
set(ASMJIT_EMBED  ON)                          # Embed as source
set(ASMJIT_STATIC ON)                          # Implied by EMBED
add_subdirectory(3rdparty/asmjit asmjit)       # Adds AsmJit as a sub-project

# == Consume AsmJit as a CMake dependency ==
add_executable(test_app main.cpp)
target_link_libraries(test_app asmjit::asmjit) # Unified alias
```

**Sources:** [CMakeLists.txt:26-33]()

### Standalone vs Sub-Project Detection

AsmJit's `CMakeLists.txt` detects if it is being built as a standalone project or as a dependency using `add_subdirectory()` or `include()`.

```mermaid
graph TB
    CHECK{"CMAKE_PROJECT_NAME<br/>not set OR<br/>equals 'asmjit'?"}
    
    CREATE["project(asmjit<br/>LANGUAGES CXX<br/>DESCRIPTION ...<br/>HOMEPAGE_URL ...)"]
    
    SKIP["Skip project() call<br/>Use parent's project"]
    
    CHECK -->|"YES (root)"| CREATE
    CHECK -->|"NO (subdirectory)"| SKIP
```

**Sources:** [CMakeLists.txt:51-59]()

## Testing and Development

### CMake Presets

AsmJit provides a `CMakePresets.json` file to standardize development environments. Presets include various configurations for debug/release, sanitizers (ASan, MSan, UBSan), and architecture-specific flags (e.g., AVX2).

| Preset Name | Inherits | Key Variables |
|-------------|----------|---------------|
| `debug` | `conf-debug`, `conf-test`, `conf-static` | `CMAKE_BUILD_TYPE=Debug`, `ASMJIT_TEST=ON` |
| `release` | `conf-release`, `conf-test`, `conf-static` | `CMAKE_BUILD_TYPE=Release`, `CMAKE_INTERPROCEDURAL_OPTIMIZATION=ON` |
| `debug-asan` | `debug`, `conf-asan` | `ASMJIT_SANITIZE=address` |
| `release-avx2`| `release`, `conf-avx2` | `CXXFLAGS="-mavx2 -mbmi -mbmi2"` |

**Sources:** [CMakePresets.json:3-52]()

### CI Configuration

The GitHub Actions workflow (`.github/workflows/build.yml`) utilizes these CMake options to test a wide matrix of configurations, including builds with specific features disabled (e.g., `ASMJIT_NO_LOGGING`, `ASMJIT_NO_COMPILER`).

| Job Title | Definitions (defs) |
|-----------|--------------------|
| `linux/no-logging` | `ASMJIT_TEST=1,ASMJIT_NO_LOGGING=1` |
| `linux/no-builder` | `ASMJIT_TEST=1,ASMJIT_NO_BUILDER=1` |
| `linux/no-jit` | `ASMJIT_TEST=1,ASMJIT_NO_JIT=1` |
| `linux/asan` | `ASMJIT_TEST=1`, `ASMJIT_SANITIZE=address` |

**Sources:** [.github/workflows/build.yml:38-51](), [.github/workflows/build-config.json:2-6]()

---

# Page: Feature Flags and Modularity

# Feature Flags and Modularity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document describes AsmJit's modular architecture and the feature flag system that allows users to disable components at build time. Feature flags enable tailoring the compiled library to specific use cases, reducing binary size and compilation time by excluding unused functionality. This page covers the available feature flags, their dependencies, implementation in the CMake build system, and validation through CI testing.

For information about library types (embed/static/shared) and overall build configuration, see [5.1 CMake Configuration](). For platform-specific dependencies, see [5.3 Platform Detection and Dependencies]().

---

## Overview of Modularity

AsmJit is designed as a collection of composable components rather than a monolithic library. Each component can be independently enabled or disabled through preprocessor definitions, allowing deployments ranging from minimal assemblers to full-featured JIT compilers.

### Design Philosophy

| Principle | Implementation |
|-----------|----------------|
| **Core Always Available** | Base emitters, `CodeHolder`, and memory management cannot be disabled |
| **Optional Features** | Higher-level abstractions like `Builder`, `Compiler`, and `UniCompiler` can be disabled |
| **Architecture Selection** | Backends for x86/x64 and AArch64 can be individually disabled |
| **Dependency Enforcement** | CMake automatically disables dependent features when prerequisites are disabled |
| **Zero-Cost Abstraction** | Disabled features are completely removed from compilation, not just runtime checks |

**Sources:** [CMakeLists.txt:64-97]()

---

## Core vs Optional Features

```mermaid
graph TB
    subgraph "Core Components (Always Available)"
        BASE["BaseEmitter<br/>BaseAssembler<br/>CodeHolder<br/>CodeBuffer"]
        MEM["Memory Management<br/>VirtMem<br/>ZoneAllocator<br/>Arena"]
        OPS["Operand System<br/>Reg, Mem<br/>Imm, Label"]
        ENV["Environment<br/>Arch detection<br/>CpuInfo"]
    end
    
    subgraph "Optional Components (Can Be Disabled)"
        TEXT["Text Representation<br/>ASMJIT_NO_TEXT"]
        LOG["Logging<br/>ASMJIT_NO_LOGGING"]
        INTRO["Introspection<br/>ASMJIT_NO_INTROSPECTION"]
        BUILD["Builder<br/>ASMJIT_NO_BUILDER"]
        COMP["Compiler<br/>ASMJIT_NO_COMPILER"]
        UJIT["UniCompiler<br/>ASMJIT_NO_UJIT"]
    end
    
    BASE --> TEXT
    BASE --> LOG
    BASE --> INTRO
    BASE --> BUILD
    BUILD --> COMP
    COMP --> UJIT
    
    TEXT --> LOG
    INTRO --> COMP
```

**Diagram: Core vs Optional Components**

The core components form the minimal AsmJit configuration and cannot be disabled. They provide fundamental code generation capabilities including direct instruction emission, memory management, and operand handling.

**Sources:** [CMakeLists.txt:120-165]()

---

## Feature Flag Categories

### Architecture Backend Flags

| Flag | Description | Affected Files |
|------|-------------|----------------|
| `ASMJIT_NO_X86` | Disables x86/x64 backend completely | `asmjit/x86/*.cpp`, `asmjit/x86/*.h` |
| `ASMJIT_NO_AARCH64` | Disables AArch64 backend completely | `asmjit/arm/*.cpp`, `asmjit/arm/a64*.h` |
| `ASMJIT_NO_FOREIGN` | Disables backends not matching target architecture | Automatic filtering |

When an architecture is disabled, all related source files are excluded from compilation, including assemblers, builders, compilers, instruction databases, and register allocators.

**Sources:** [CMakeLists.txt:72-74](), [CMakeLists.txt:510-524]()

### Emitter Hierarchy Flags

```mermaid
graph TD
    ASM["BaseAssembler<br/>Always compiled"]
    BUILD["BaseBuilder<br/>Node-based IR"]
    COMP["BaseCompiler<br/>Register allocation"]
    UJIT["UniCompiler<br/>Cross-platform API"]
    
    ASM --> BUILD
    BUILD --> COMP
    COMP --> UJIT
    
    NO_BUILD["ASMJIT_NO_BUILDER<br/>Disables Builder + Compiler + UniCompiler"]
    NO_COMP["ASMJIT_NO_COMPILER<br/>Disables Compiler + UniCompiler"]
    NO_UJIT["ASMJIT_NO_UJIT<br/>Disables UniCompiler only"]
    
    NO_BUILD -.excludes.-> BUILD
    NO_COMP -.excludes.-> COMP
    NO_UJIT -.excludes.-> UJIT
```

**Diagram: Emitter Hierarchy Dependency Chain**

The emitter flags follow a strict dependency hierarchy. Disabling `ASMJIT_NO_BUILDER` automatically disables both `Compiler` and `UniCompiler`. The CMake system enforces this through conditional option logic.

**Sources:** [CMakeLists.txt:79-97]()

### Memory and Runtime Flags

| Flag | Description | Impact |
|------|-------------|--------|
| `ASMJIT_NO_JIT` | Disables `VirtMem`, `JitAllocator`, and `JitRuntime` | Cannot allocate executable memory; code generation only |
| `ASMJIT_NO_SHM_OPEN` | Disables `shm_open()` for dual mapping | Falls back to standard allocation on supported platforms |

**Sources:** [CMakeLists.txt:71](), [CMakeLists.txt:75]()

### Introspection and Validation Flags

| Flag | Description | Use Case |
|------|-------------|----------|
| `ASMJIT_NO_INTROSPECTION` | Disables instruction validation API | Embedded systems where instruction verification is unnecessary |
| `ASMJIT_NO_TEXT` | Disables textual representation of instructions, enums, CPU features | Minimal builds; reduces string data significantly |
| `ASMJIT_NO_LOGGING` | Disables `Logger` interface and formatting | Production builds where debugging output is unwanted |

The `ASMJIT_NO_LOGGING` flag defaults to the value of `ASMJIT_NO_TEXT` since logging requires text representation.

**Sources:** [CMakeLists.txt:76-78]()

---

## Flag Dependencies and Enforcement

### Automatic Dependency Resolution

The CMake build system automatically enforces dependencies between feature flags. When a prerequisite is disabled, dependent features are also disabled regardless of their explicit settings.

```mermaid
graph LR
    subgraph "User Configuration"
        U_BUILD["User sets<br/>ASMJIT_NO_BUILDER=ON"]
        U_COMP["User sets<br/>ASMJIT_NO_COMPILER=OFF"]
    end
    
    subgraph "CMake Logic"
        CHECK["CMake checks:<br/>Is BUILDER disabled?"]
        FORCE["Force disable COMPILER<br/>unset cache"]
        SET["Set COMPILER=ON<br/>with forced value"]
    end
    
    subgraph "Result"
        R_BUILD["ASMJIT_NO_BUILDER=ON"]
        R_COMP["ASMJIT_NO_COMPILER=ON<br/>(forced)"]
    end
    
    U_BUILD --> CHECK
    U_COMP --> CHECK
    CHECK -->|Yes| FORCE
    FORCE --> SET
    SET --> R_BUILD
    SET --> R_COMP
```

**Diagram: Automatic Flag Dependency Resolution**

**Sources:** [CMakeLists.txt:81-97]()

### Implementation in CMakeLists.txt

The dependency enforcement logic for the `ASMJIT_NO_COMPILER` flag ensures it is enabled (disabling the feature) if `ASMJIT_NO_BUILDER` or `ASMJIT_NO_INTROSPECTION` is set:

```cmake
if (NOT ASMJIT_NO_BUILDER AND NOT ASMJIT_NO_INTROSPECTION)
  option(ASMJIT_NO_COMPILER "Disable AsmJit's Compiler emitter (build feature)" OFF)
else()
  if (NOT ASMJIT_NO_COMPILER)
    unset(ASMJIT_NO_COMPILER CACHE)
  endif()
  option(ASMJIT_NO_COMPILER "Disable AsmJit's Compiler emitter (build feature)" ON)
endif()
```

This pattern is repeated for `ASMJIT_NO_UJIT`, which requires the Compiler to be enabled.

**Sources:** [CMakeLists.txt:81-88](), [CMakeLists.txt:90-97]()

---

## Complete Feature Flag Reference

### Summary Table

| Flag | Default | Dependencies | Disables |
|------|---------|--------------|----------|
| `ASMJIT_NO_X86` | OFF | None | `x86::Assembler`, `x86::Builder`, `x86::Compiler`, `x86::InstDB` |
| `ASMJIT_NO_AARCH64` | OFF | None | `a64::Assembler`, `a64::Builder`, `a64::Compiler`, `a64::InstDB` |
| `ASMJIT_NO_FOREIGN` | OFF | None | Architectures not matching build target |
| `ASMJIT_NO_JIT` | OFF | None | `VirtMem`, `JitAllocator`, `JitRuntime` |
| `ASMJIT_NO_TEXT` | OFF | None | Instruction name strings, enum strings, CPU feature strings |
| `ASMJIT_NO_LOGGING` | Value of `ASMJIT_NO_TEXT` | Requires Text | `Logger`, `FileLogger`, `StringLogger`, `Formatter` |
| `ASMJIT_NO_INTROSPECTION` | OFF | None | Instruction validation, `InstAPI` |
| `ASMJIT_NO_BUILDER` | OFF | None | `BaseBuilder`, `x86::Builder`, `a64::Builder` |
| `ASMJIT_NO_COMPILER` | OFF | Requires Builder + Introspection | `BaseCompiler`, `x86::Compiler`, `a64::Compiler`, `RAPass` |
| `ASMJIT_NO_UJIT` | OFF | Requires Compiler | `UniCompiler` |
| `ASMJIT_NO_SHM_OPEN` | OFF | Linux/NetBSD only | Dual mapping via `shm_open()` |
| `ASMJIT_NO_ABI_NAMESPACE` | OFF | None | Inline ABI versioning namespace |

**Sources:** [CMakeLists.txt:68-97]()

---

## Using Feature Flags

### CMake Configuration

Feature flags are set as CMake options before adding the AsmJit subdirectory:

```cmake
# Minimal build: Only assembler for current architecture
set(ASMJIT_NO_BUILDER ON)
set(ASMJIT_NO_COMPILER ON)
set(ASMJIT_NO_UJIT ON)
set(ASMJIT_NO_FOREIGN ON)
set(ASMJIT_NO_LOGGING ON)
add_subdirectory(asmjit)
```

**Sources:** [CMakeLists.txt:26-33]()

### Direct Preprocessor Definition

For non-CMake builds, define flags directly:

```bash
g++ -DASMJIT_NO_BUILDER -DASMJIT_NO_LOGGING -c asmjit/core/*.cpp
```

### Embed Mode Special Case

When using `ASMJIT_EMBED=ON`, the flags are propagated to the interface library. The `asmjit::asmjit` alias automatically includes all configured flags in its compile options.

**Sources:** [CMakeLists.txt:111-117](), [CMakeLists.txt:538-544]()

---

## Build System Implementation

### Preprocessor Flag Generation

The CMake script converts all feature flags to preprocessor definitions by iterating through the options list and appending enabled flags to `ASMJIT_CFLAGS`.

```mermaid
graph LR
    subgraph "CMake Variables"
        OPT1["ASMJIT_NO_X86 = ON"]
        OPT2["ASMJIT_NO_BUILDER = OFF"]
        OPT3["ASMJIT_NO_COMPILER = ON"]
    end
    
    subgraph "Loop Processing"
        LOOP["foreach(build_option ...)"]
        CHECK["if(${build_option})"]
        APPEND["list(APPEND ASMJIT_CFLAGS<br/>-D${build_option})"]
    end
    
    subgraph "Compiler Flags"
        FLAG1["-DASMJIT_NO_X86"]
        FLAG3["-DASMJIT_NO_COMPILER"]
    end
    
    OPT1 --> LOOP
    OPT2 --> LOOP
    OPT3 --> LOOP
    LOOP --> CHECK
    CHECK -->|true| APPEND
    APPEND --> FLAG1
    APPEND --> FLAG3
```

**Diagram: Preprocessor Flag Generation Pipeline**

**Sources:** [CMakeLists.txt:510-524]()

### Source File Inclusion

Source files are added to the `ASMJIT_SRC` list. The feature flags work through conditional compilation using `#ifndef` guards in the source files themselves.

**Sources:** [CMakeLists.txt:120-290]()

---

## Code-Level Implementation

### Conditional Compilation Guards

AsmJit source files use preprocessor guards to conditionally compile features. These guards ensure that when a flag is defined, the corresponding code is completely excluded from compilation.

### api-config.h Configuration Header

The `asmjit/core/api-config.h` file centralizes feature detection and can be used to query which features are enabled.

**Sources:** [CMakeLists.txt:128]()

---

## CI Testing of Feature Combinations

### Test Matrix Coverage

The CI system validates multiple feature flag combinations to ensure modularity works correctly. The GitHub Actions workflow specifically tests configurations such as `linux/no-logging`, `linux/no-builder`, `linux/no-compiler`, and `linux/no-jit`.

| Configuration | Flags |
|--------------|-------|
| No Logging | `ASMJIT_NO_LOGGING=1` |
| No Builder | `ASMJIT_NO_BUILDER=1` |
| No Compiler | `ASMJIT_NO_COMPILER=1` |
| No JIT | `ASMJIT_NO_JIT=1` |
| No X86 | `ASMJIT_NO_X86=1` |
| No AArch64 | `ASMJIT_NO_AARCH64=1` |

**Sources:** [.github/workflows/build.yml:44-51]()

### Test Conditional Compilation

The test suite respects feature flags. For example, `asmjit_test_compiler` and `asmjit_test_unicompiler` are only executed if their respective features are enabled.

**Sources:** [.github/workflows/build-config.json:20-21]()

---

## Interaction with Library Types

Feature flags work identically across all three library types:

| Library Type | Flag Behavior |
|-------------|---------------|
| **Embed** (`ASMJIT_EMBED=ON`) | Flags applied via `target_compile_options` to interface library |
| **Static** (`ASMJIT_STATIC=ON`) | Flags baked into static library at compile time |
| **Shared** (`ASMJIT_STATIC=OFF`) | Flags baked into shared library; consumers see reduced API surface |

**Sources:** [CMakeLists.txt:111-117](), [CMakeLists.txt:538-568]()

---

## Summary

The feature flag system provides fine-grained control over AsmJit's compilation:

1. **Zero-Cost Abstraction**: Disabled features are completely removed via preprocessor guards.
2. **Automatic Dependencies**: CMake enforces relationships between features (e.g., Compiler requires Builder).
3. **Flexible Deployment**: Same codebase supports embedded assemblers and full JIT compilers.
4. **CI Validation**: Extensive combinations are tested in the build pipeline.

**Sources:** [CMakeLists.txt:64-524](), [.github/workflows/build.yml:44-51]()

---

# Page: Platform Detection and Dependencies

# Platform Detection and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [configure.sh](configure.sh)
- [configure_sanitizers.sh](configure_sanitizers.sh)
- [configure_vs2022_x64.bat](configure_vs2022_x64.bat)
- [configure_vs2022_x86.bat](configure_vs2022_x86.bat)

</details>



AsmJit is designed to be a self-contained library with minimal external dependencies. However, to provide low-level functionality such as executable memory management and multi-threaded safety, it must resolve platform-specific dependencies during the build process. This page details how AsmJit detects the host environment and handles dependencies like `pthreads`, `librt`, and shared memory support.

## Platform Detection Logic

AsmJit uses CMake to detect the target operating system and architecture. This detection influences which source files are included in the build and which system libraries are linked.

```mermaid
graph TD
    subgraph "CMake Detection Phase"
        A["CMakeLists.txt"] --> B{"Target OS?"}
        B -->|"Windows"| C["Set Win32 Defines"]
        B -->|"Linux/BSD/macOS"| D["Set POSIX Defines"]
        
        A --> E{"Target Arch?"}
        E -->|"X86/X64"| F["Enable X86 Backend"]
        E -->|"ARM/AArch64"| G["Enable AArch64 Backend"]
    end

    subgraph "Dependency Resolution"
        D --> H{"Needs librt?"}
        H -->|"Yes (Linux/Old POSIX)"| I["Check for shm_open"]
        D --> J{"Needs pthreads?"}
        J -->|"Yes"| K["FindThreads Package"]
    end

    I --> L["ASMJIT_LIBS += rt"]
    K --> M["ASMJIT_LIBS += Threads::Threads"]
```

Sources: [CMakeLists.txt:48-74](), [CMakeLists.txt:102-118]()

## System Dependencies

### Threading (pthreads)
AsmJit requires threading support for internal synchronization in components like `JitAllocator`. On POSIX systems, this typically resolves to `libpthread`. The build system uses the standard CMake `FindThreads` module to ensure portability across various Unix-like distributions.

### Real-time Extensions (librt)
On certain Linux distributions and older POSIX systems, functions related to shared memory (`shm_open`, `shm_unlink`) reside in `librt`. AsmJit's `VirtMem` layer may require these for specific memory mapping strategies.

### Shared Memory Support
The `ASMJIT_NO_SHM_OPEN` flag allows users to disable the use of `shm_open()`. This is useful for platforms where shared memory is restricted or where alternative memory mapping techniques (like anonymous `mmap`) are preferred.

| Feature Flag | Purpose | Default |
| :--- | :--- | :--- |
| `ASMJIT_NO_SHM_OPEN` | Disables `shm_open` for POSIX platforms | `OFF` |
| `ASMJIT_NO_JIT` | Disables `VirtMem` and `JitAllocator` (removes OS deps) | `OFF` |

Sources: [CMakeLists.txt:71-75]()

## Build Configuration Mapping

The following diagram maps CMake configuration options to the internal C++ macros and the resulting code entities that handle platform-specific tasks.

```mermaid
flowchart LR
    subgraph "CMake Options"
        OPT_JIT["ASMJIT_NO_JIT"]
        OPT_SHM["ASMJIT_NO_SHM_OPEN"]
    end

    subgraph "Code Entities (Natural Language Space)"
        VM["Virtual Memory Management"]
        JA["JIT Memory Allocator"]
        JR["JIT Runtime"]
    end

    subgraph "Code Entity Space (Symbols)"
        direction TB
        SYM_VM["asmjit::VirtMem"]
        SYM_JA["asmjit::JitAllocator"]
        SYM_JR["asmjit::JitRuntime"]
    end

    OPT_JIT -- "Disables" --> SYM_VM
    OPT_JIT -- "Disables" --> SYM_JA
    OPT_JIT -- "Disables" --> SYM_JR
    
    SYM_VM -- "Uses shm_open unless" --> OPT_SHM
```

Sources: [CMakeLists.txt:71-75](), [CMakeLists.txt:154-162]()

## Continuous Integration (CI) Matrix

AsmJit maintains a rigorous CI pipeline to ensure platform detection and dependency resolution work across a wide array of environments. The `.github/workflows/build.yml` file defines a matrix that covers:

*   **Operating Systems**: Linux (Ubuntu), Windows (Server), macOS, and various BSDs (via specialized runners).
*   **Compilers**: GCC (versions 9 through 14), Clang (versions 14 through 19), and MSVC (Visual Studio 2019/2022).
*   **Architectures**: x86, x64, and AArch64.
*   **Sanitizers**: AddressSanitizer (ASAN), MemorySanitizer (MSAN), and UndefinedBehaviorSanitizer (UBSAN).

### CI Environment Mapping

The CI system maps high-level "titles" to specific compiler and platform combinations to verify dependency integrity.

| CI Title | Host OS | Compiler | Target Arch |
| :--- | :--- | :--- | :--- |
| `linux/asan` | `ubuntu-24.04` | `clang-19` | `x64` |
| `linux/gcc-14` | `ubuntu-24.04` | `gcc-14` | `x86/x64` |
| `windows/2022` | `windows-2022` | `msvc` | `x86/x64` |

Sources: [.github/workflows/build.yml:33-82](), [.github/workflows/build-config.json:1-6]()

## Diagnostic and Sanitizer Builds

Dependency resolution also extends to diagnostic tools. When `ASMJIT_SANITIZE` is set, the build system injects specific compiler and linker flags to enable instrumentation.

*   **ASAN (AddressSanitizer)**: Uses `-fsanitize=address`. [build-config.json:3]()
*   **MSAN (MemorySanitizer)**: Uses `-fsanitize=memory`. [build-config.json:4]()
*   **UBSAN (UndefinedBehaviorSanitizer)**: Uses `-fsanitize=undefined`. [build-config.json:5]()

These sanitizers often introduce their own runtime dependencies, which AsmJit's CMake scripts handle by appending to `ASMJIT_SANITIZE_LFLAGS`.

Sources: [CMakeLists.txt:108-109](), [configure_sanitizers.sh:1-14]()

---

# Page: Compiler Flags and Optimization

# Compiler Flags and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document details the compiler-specific flags and optimization settings used when building AsmJit. It covers warning configurations, optimization levels, platform-specific compiler options, and sanitizer support for MSVC, GCC, and Clang compilers. For general CMake build configuration, see [CMake Configuration](#5.1). For feature-based build options, see [Feature Flags and Modularity](#5.2).

## Overview

AsmJit's build system configures compiler flags in several categories to balance performance, binary size, and developer diagnostics.

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Public Flags** | `ASMJIT_CFLAGS` | Propagated to consuming targets via `target_compile_options(asmjit PUBLIC ...)` |
| **Private Flags** | `ASMJIT_PRIVATE_CFLAGS` | Applied to AsmJit compilation only (independent of build type) |
| **Build-Type Flags** | `ASMJIT_PRIVATE_CFLAGS_DBG`, `ASMJIT_PRIVATE_CFLAGS_REL` | Debug or release-specific settings |
| **Sanitizer Flags** | `ASMJIT_SANITIZE_CFLAGS`, `ASMJIT_SANITIZE_LFLAGS` | Memory and undefined behavior detection |

All custom flags can be disabled via `ASMJIT_NO_CUSTOM_FLAGS=ON` for projects requiring full control over compilation settings.

**Sources:** [CMakeLists.txt:104-109](), [CMakeLists.txt:388](), [CMakeLists.txt:568]()

## Compiler Flag Flow

The following diagram illustrates how CMake variables and options are transformed into final compiler commands.

### Logic Flow: Configuration to Compilation
```mermaid
graph TB
    subgraph "Configuration Phase"
        CMAKE_ID["CMAKE_CXX_COMPILER_ID<br/>CMAKE_CXX_COMPILER_FRONTEND_VARIANT"]
        NO_CUSTOM["ASMJIT_NO_CUSTOM_FLAGS<br/>option"]
    end
    
    subgraph "Compiler Detection"
        CMAKE_ID --> IS_MSVC{"MSVC?"}
        CMAKE_ID --> IS_GNU{"GNU|Clang?"}
    end
    
    subgraph "MSVC Flag Sets"
        IS_MSVC -->|yes| MSVC_PRIVATE["ASMJIT_PRIVATE_CFLAGS<br/>-W4, -MP, -GF<br/>-Zc:__cplusplus, etc"]
        IS_MSVC --> MSVC_DBG["ASMJIT_PRIVATE_CFLAGS_DBG<br/>-GS"]
        IS_MSVC --> MSVC_REL["ASMJIT_PRIVATE_CFLAGS_REL<br/>-GS-, -O2, -Oi"]
    end
    
    subgraph "GCC/Clang Flag Sets"
        IS_GNU -->|yes| GNU_PRIVATE["ASMJIT_PRIVATE_CFLAGS<br/>-Wall, -Wextra, -Wconversion<br/>-fno-math-errno, etc"]
        IS_GNU --> GNU_DETECT["asmjit_detect_cflags()<br/>Optional warnings"]
        IS_GNU --> GNU_REL["ASMJIT_PRIVATE_CFLAGS_REL<br/>-O2, -fmerge-all-constants"]
    end
    
    subgraph "Sanitizer Support"
        SANITIZE_OPT["ASMJIT_SANITIZE option"] --> DETECT_SAN["asmjit_detect_sanitizers()"]
        DETECT_SAN --> SAN_FLAGS["ASMJIT_SANITIZE_CFLAGS<br/>ASMJIT_SANITIZE_LFLAGS"]
    end
    
    subgraph "Target Application"
        MSVC_PRIVATE --> APPLY["asmjit_add_target()"]
        MSVC_DBG --> APPLY
        MSVC_REL --> APPLY
        GNU_PRIVATE --> APPLY
        GNU_DETECT --> APPLY
        GNU_REL --> APPLY
        SAN_FLAGS --> APPLY
        
        NO_CUSTOM -->|ON| SKIP["Skip all custom flags"]
        NO_CUSTOM -->|OFF| APPLY
        
        APPLY --> TARGET_COMPILE["target_compile_options()"]
    end
    
    TARGET_COMPILE --> FINAL["Compiled asmjit library"]
```

**Sources:** [CMakeLists.txt:388-448](), [CMakeLists.txt:558-563]()

## MSVC Compiler Flags

### Warning Configuration
AsmJit enables warning level 4 (`-W4`) for comprehensive diagnostics on MSVC. This catches most potential issues while remaining manageable for a library of this complexity.

**Sources:** [CMakeLists.txt:390]()

### Compilation Optimizations
| Flag | Purpose | Impact |
|------|---------|--------|
| `-MP` | Multi-process compilation | Parallelizes compilation across CPU cores. |
| `-GF` | String pooling | Reduces binary size by eliminating duplicate strings. |
| `-Zc:__cplusplus` | Conforming macro | Reports the correct C++ standard version in `__cplusplus`. |
| `-Zc:inline` | Inline removal | Eliminates unreferenced COMDATs (unused inline functions). |
| `-Zc:strictStrings` | Const correctness | Enforces `const` qualification for string literals. |
| `-Zc:threadSafeInit-` | Disable guards | Removes overhead for thread-safe local statics (managed manually in AsmJit). |

**Sources:** [CMakeLists.txt:392-397]()

### Build-Type Specific Flags
Debug builds enable buffer security checks (`-GS`) to detect stack corruption. Release builds disable these checks (`-GS-`) and enable aggressive speed optimization (`-O2`) with intrinsic function generation (`-Oi`).

**Sources:** [CMakeLists.txt:399-402]()

## GCC and Clang Compiler Flags

### Warning Configuration
AsmJit enables a comprehensive set of warnings for GCC and Clang. The `asmjit_detect_cflags()` macro is used to probe for compiler support before applying them.

| Baseline Flags | Detected Flags (Conditional) |
|----------------|-----------------------------|
| `-Wall` | `-Wdouble-promotion` |
| `-Wextra` | `-Wduplicated-cond` |
| `-Wconversion` | `-Wduplicated-branches` |
| | `-Wlogical-op` |
| | `-Wrestrict` |

**Sources:** [CMakeLists.txt:404-410](), [CMakeLists.txt:322-333]()

### Performance Optimizations
| Flag | Purpose | Rationale |
|------|---------|-----------|
| `-fno-math-errno` | Skip `errno` setting | JIT-generated code rarely checks global math error state. |
| `-fno-threadsafe-statics` | No static guards | AsmJit controls its own initialization lifecycle. |
| `-fmerge-all-constants` | Constant merging | Aggressively reduces library size. |
| `-fno-semantic-interposition` | Direct calls | Faster function calls in shared libraries by skipping PLT. |
| `-fno-enforce-eh-specs` | No `noexcept` checks | Improves performance; assumes code follows specifications. |

**Sources:** [CMakeLists.txt:412-424]()

### Platform-Specific Considerations
The `-fno-semantic-interposition` flag is not added on Apple platforms because the compiler issues warnings that CMake cannot reliably detect [CMakeLists.txt:418-420](). Similarly, `-fno-enforce-eh-specs` is skipped on iOS targets [CMakeLists.txt:422-424]().

## Sanitizer Support

### Configuration and CI Integration
AsmJit supports sanitizers via the `ASMJIT_SANITIZE` cache variable. This is extensively used in the GitHub Actions CI pipeline to verify code quality across 89+ configurations [.github/workflows/build.yml:33-82]().

### Sanitizer Types and Flags
As defined in the build configuration, specific sanitizers map to internal definitions:
- **AddressSanitizer (ASan)**: `ASMJIT_SANITIZE=address` [.github/workflows/build-config.json:3]()
- **MemorySanitizer (MSan)**: `ASMJIT_SANITIZE=memory` [.github/workflows/build-config.json:4]()
- **UndefinedBehaviorSanitizer (UBSan)**: `ASMJIT_SANITIZE=undefined` [.github/workflows/build-config.json:5]()

When sanitizers are enabled, AsmJit preserves frame pointers for better stack traces:
- **MSVC**: `-Oy-` [CMakeLists.txt:439]()
- **GCC/Clang**: `-fno-omit-frame-pointer -g` [CMakeLists.txt:441-442]()

## Architecture-Specific Flags

### Instruction Set Requirements
For test and benchmark targets, AsmJit enables specific instruction set flags to test specialized code paths:

| Architecture | Flags | Purpose |
|--------------|-------|---------|
| **32-bit x86** | `-msse2` / `-arch:SSE2` | Enables SSE2 for vectorcall and XMM tests [CMakeLists.txt:651-654]() |
| **x86/x64** | `-mavx2 -mfma` / `-arch:AVX2` | Enables AVX2/FMA for advanced emitter tests [CMakeLists.txt:661-668]() |

### Target Mapping: Code to Flags
The following diagram bridges the CMake detection logic to the actual flags applied to test targets.

```mermaid
graph LR
    subgraph "Target Detection"
        X86_32["ASMJIT_ARCH_X86"]
        X86_64["ASMJIT_ARCH_X64"]
    end

    subgraph "Code Entities"
        AVX2_TEST["asmjit_test_unicompiler_avx2fma.cpp"]
        VEC_TEST["asmjit_test_vectorcall.cpp"]
    end

    subgraph "Optimization Flags"
        SSE2_FLAGS["ASMJIT_SSE2_CFLAGS<br/>-msse2 / -arch:SSE2"]
        AVX2_FLAGS["ASMJIT_AVX2FMA_CFLAGS<br/>-mavx2 -mfma / -arch:AVX2"]
    end

    X86_32 --> SSE2_FLAGS
    X86_64 --> AVX2_FLAGS
    
    SSE2_FLAGS --> VEC_TEST
    AVX2_FLAGS --> AVX2_TEST
```

**Sources:** [CMakeLists.txt:651-691]()

## Testing Infrastructure and Flags

The CI pipeline utilizes these flags across a wide array of test runners [.github/workflows/build-config.json:14-25](). For example, Valgrind builds use specific arguments to track origins and reachable memory [.github/workflows/build-config.json:8-12]().

### Build Matrix Sample
The GitHub Actions workflow demonstrates the breadth of compiler flag testing:
- **Hardened Builds**: `diagnostics: "hardened"` [.github/workflows/build.yml:42]()
- **Language Standards**: `-std=c++20`, `-std=c++23` [.github/workflows/build.yml:52-53]()
- **Minimal Builds**: `ASMJIT_NO_LOGGING=1`, `ASMJIT_NO_BUILDER=1` [.github/workflows/build.yml:44-46]()

**Sources:** [.github/workflows/build.yml:33-82](), [.github/workflows/build-config.json:1-26]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)

</details>



## Purpose and Scope

This document describes AsmJit's comprehensive testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline. It covers the test suite components, the GitHub Actions-based CI/CD workflow, diagnostic builds with sanitizers, and cross-platform testing strategies across 89+ build configurations.

For information about the build system configuration and CMake options, see [Build System](#5). For information about feature flags that affect testing, see [Feature Flags and Modularity](#5.2).

---

## Overview

AsmJit employs a multi-layered testing strategy that ensures code quality, portability, and correctness across diverse platforms, compilers, and configurations. The testing infrastructure consists of:

1.  **Test Suite**: A collection of specialized test executables that validate different components.
2.  **CI/CD Pipeline**: GitHub Actions workflow with 89+ build configurations.
3.  **Diagnostic Builds**: Sanitizer and analysis tools for detecting memory issues and undefined behavior.
4.  **Cross-Platform Testing**: Native builds, VM-based testing, and QEMU emulation for comprehensive coverage.

The entire CI/CD system is automated through GitHub Actions and runs on every push and pull request, with concurrency control to cancel outdated builds [.github/workflows/build.yml:1-9]().

**Testing Philosophy**: Every component is tested in isolation and in combination. Feature flags are tested to ensure modular builds work correctly. Multiple compilers and architectures are tested to catch platform-specific issues.

Sources: [.github/workflows/build.yml:1-220](), [.github/workflows/build-config.json:1-27]()

---

## Test Suite Architecture

### Test Executables

The test suite consists of several specialized test executables, each targeting specific aspects of the library. These are enabled via the `ASMJIT_TEST=ON` CMake option [CMakeLists.txt:39-42](), [CMakeLists.txt:66-66]().

| Executable | Purpose | Validation Level |
| :--- | :--- | :--- |
| `asmjit_test_runner` | Quick smoke tests and basic functionality | High-level integration |
| `asmjit_test_environment` | Environment detection and platform capabilities | System-level |
| `asmjit_test_assembler` | Direct instruction emission via Assembler | Low-level encoding |
| `asmjit_test_emitters` | All three emitter levels (Assembler/Builder/Compiler) | Mid-level abstraction |
| `asmjit_test_compiler` | Register allocation and virtual registers | High-level codegen |
| `asmjit_test_unicompiler` | Cross-platform UniCompiler API | Architecture-agnostic |
| `asmjit_test_instinfo` | Instruction database and metadata | Metadata validation |
| `asmjit_test_x86_sections` | x86-specific section handling | Architecture-specific |
| `asmjit_bench_codegen` | Code generation performance benchmarks | Performance measurement |

### Test Execution Modes

Tests support multiple execution modes to balance speed and thoroughness, as defined in the build configuration [.github/workflows/build-config.json:14-25]():

*   **Quick Mode**: `--quick` flag for rapid smoke testing (used by `asmjit_test_runner` and `asmjit_bench_codegen`).
*   **Validation Mode**: `--validate` flag for thorough verification (used by `asmjit_test_assembler`).
*   **Standard Mode**: Full test suite execution without flags.

```mermaid
graph TD
    subgraph "Test Suite Components"
        RUNNER["asmjit_test_runner<br/>Quick smoke tests"]
        ENV["asmjit_test_environment<br/>Platform capabilities"]
        ASM["asmjit_test_assembler<br/>Instruction encoding"]
        EMIT["asmjit_test_emitters<br/>All emitter types"]
        COMP["asmjit_test_compiler<br/>Register allocation"]
        UNI["asmjit_test_unicompiler<br/>Cross-platform API"]
        INFO["asmjit_test_instinfo<br/>Instruction metadata"]
        SEC["asmjit_test_x86_sections<br/>x86 sections"]
        BENCH["asmjit_bench_codegen<br/>Performance benchmarks"]
    end
    
    subgraph "Component Coverage"
        RUNNER -->|validates| CORE["Core Components"]
        ENV -->|validates| VIRT["asmjit::VirtMem & asmjit::JitAllocator"]
        ASM -->|validates| X86ASM["asmjit::x86::Assembler"]
        ASM -->|validates| A64ASM["asmjit::a64::Assembler"]
        EMIT -->|validates| BUILDER["asmjit::BaseBuilder"]
        EMIT -->|validates| COMPILER_BASE["asmjit::BaseCompiler"]
        COMP -->|validates| RA["Register Allocation"]
        UNI -->|validates| UCMP["UniCompiler API"]
        INFO -->|validates| INSTDB["InstDB tables"]
        SEC -->|validates| SECTIONS["Section handling"]
        BENCH -->|measures| PERF["Generation speed"]
    end
    
    subgraph "Test Configuration"
        CONFIG["build-config.json"]
        CONFIG -->|defines| TESTS["Test list"]
        CONFIG -->|defines| VALGRIND["valgrind_arguments"]
        CONFIG -->|defines| DIAG["diagnostics"]
    end
    
    TESTS -->|specifies| RUNNER
    TESTS -->|specifies| ENV
    TESTS -->|specifies| ASM
    TESTS -->|specifies| EMIT
    TESTS -->|specifies| COMP
    TESTS -->|specifies| UNI
    TESTS -->|specifies| INFO
    TESTS -->|specifies| SEC
    TESTS -->|specifies| BENCH
```

Sources: [.github/workflows/build-config.json:14-25](), [CMakeLists.txt:66-66](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:11-41]()

---

## CI/CD Pipeline Structure

### Workflow Organization

The CI/CD pipeline is defined in `.github/workflows/build.yml` and uses a job-based architecture with two primary jobs:

1.  **source-check**: Validates that generated enumerations are up-to-date by running `node enumgen.js --verify` [.github/workflows/build.yml:15-32]().
2.  **build**: Executes 89+ build configurations in parallel using a matrix strategy [.github/workflows/build.yml:33-135]().

```mermaid
graph TB
    subgraph "Workflow Triggers"
        PUSH["Push to repository"]
        PR["Pull request"]
    end
    
    subgraph "Concurrency Control"
        CONC["Concurrency group: github.ref"]
        CANCEL["Cancel outdated builds<br/>except master branch"]
    end
    
    PUSH --> CONC
    PR --> CONC
    CONC --> CANCEL
    
    subgraph "Job: source-check"
        CHECKOUT1["Checkout repository"]
        NODE["Setup Node.js"]
        ENUMGEN["node enumgen.js --verify"]
        
        CHECKOUT1 --> NODE
        NODE --> ENUMGEN
    end
    
    subgraph "Job: build (matrix strategy)"
        MATRIX["Build Matrix<br/>89 configurations"]
        
        CHECKOUT2["Checkout source"]
        CHECKOUT_BA["Checkout build-actions"]
        PYTHON["Setup Python 3.x"]
        
        MATRIX --> CHECKOUT2
        CHECKOUT2 --> CHECKOUT_BA
        CHECKOUT_BA --> PYTHON
        
        PYTHON --> DECISION{Build Type?}
        
        DECISION -->|Native| NATIVE["Native build & test"]
        DECISION -->|VM| VM["cross-platform-actions<br/>FreeBSD/NetBSD/OpenBSD"]
        DECISION -->|Docker| DOCKER["Docker + QEMU<br/>Debian ARM/RISC-V/PPC"]
        
        NATIVE --> TESTS["Run test suite"]
        VM --> TESTS
        DOCKER --> TESTS
    end
    
    CANCEL --> ENUMGEN
    CANCEL --> MATRIX
```

### Build Matrix Dimensions

The build matrix defines configurations spanning multiple dimensions [.github/workflows/build.yml:34-135]():

*   **Operating Systems**: Linux (Ubuntu 24.04), macOS (Intel & Apple Silicon), Windows (2022, 11-ARM).
*   **Compilers**: GCC 9-14, Clang 14-20, MSVC (VS2022).
*   **Architectures**: x86, x64, arm64, arm/v7, riscv64, ppc64le.
*   **Build Types**: Debug, Release.
*   **Special Variants**: UWP, BSD variants (FreeBSD, NetBSD, OpenBSD).

Sources: [.github/workflows/build.yml:1-135]()

---

## Diagnostic and Sanitizer Builds

### Sanitizer Coverage

AsmJit employs multiple sanitizers to detect memory safety issues and undefined behavior. These are controlled via the `ASMJIT_SANITIZE` CMake variable [CMakeLists.txt:61-62]().

| Diagnostic | Purpose | Implementation |
| :--- | :--- | :--- |
| **ASan** (AddressSanitizer) | Detects memory errors (use-after-free, buffer overflows, leaks) | `ASMJIT_SANITIZE=address` |
| **MSan** (MemorySanitizer) | Detects uninitialized memory reads | `ASMJIT_SANITIZE=memory` |
| **UBSan** (UndefinedBehaviorSanitizer) | Detects undefined behavior (overflow, misaligned access, etc.) | `ASMJIT_SANITIZE=undefined` |
| **Valgrind** | Runtime memory analysis with detailed leak checking | `--leak-check=full` [.github/workflows/build-config.json:9-11]() |
| **analyze-build** | Clang static analyzer for code quality | `diagnostics: analyze-build` |
| **hardened** | Compiler hardening flags for security | `diagnostics: hardened` |

```mermaid
graph TB
    subgraph "Sanitizer Mapping"
        CFG["build-config.json"]
        ASAN["ASMJIT_SANITIZE=address"]
        MSAN["ASMJIT_SANITIZE=memory"]
        UBSAN["ASMJIT_SANITIZE=undefined"]
        
        CFG --> ASAN
        CFG --> MSAN
        CFG --> UBSAN
    end
    
    subgraph "CI Job Configurations"
        L_ASAN["linux/asan"]
        L_MSAN["linux/msan"]
        L_UBSAN["linux/ubsan"]
        L_VAL["linux/valgrind"]
    end
    
    ASAN --> L_ASAN
    MSAN --> L_MSAN
    UBSAN --> L_UBSAN
    
    subgraph "Validation Targets"
        L_ASAN -->|detects| MEM["Buffer Overflows / Leaks"]
        L_MSAN -->|detects| UNINIT["Uninitialized Reads"]
        L_UBSAN -->|detects| UB["Undefined Behavior"]
        L_VAL -->|detects| V_MEM["Memory Access Errors"]
    end
```

Sources: [.github/workflows/build.yml:38-43](), [.github/workflows/build-config.json:2-12](), [CMakeLists.txt:61-62]()

---

## Feature Flag Testing

AsmJit tests various feature flag combinations to ensure modular builds work correctly. These tests verify that disabling components doesn't break the build or cause unexpected behavior [.github/workflows/build.yml:44-51]():

| Test Configuration | Disabled Components | CMake Flag |
| :--- | :--- | :--- |
| `linux/no-logging` | Logging infrastructure | `ASMJIT_NO_LOGGING=1` |
| `linux/no-logging-text` | Logging + text representation | `ASMJIT_NO_TEXT=1` |
| `linux/no-builder` | Builder emitter | `ASMJIT_NO_BUILDER=1` |
| `linux/no-compiler` | Compiler emitter + RA | `ASMJIT_NO_COMPILER=1` |
| `linux/no-introspection`| Validation API | `ASMJIT_NO_INTROSPECTION=1` |
| `linux/no-jit` | JIT runtime & memory | `ASMJIT_NO_JIT=1` |
| `linux/no-x86` | x86/x64 backend | `ASMJIT_NO_X86=1` |
| `linux/no-aarch64` | AArch64 backend | `ASMJIT_NO_AARCH64=1` |

Sources: [.github/workflows/build.yml:44-51](), [CMakeLists.txt:72-80]()

---

## Cross-Platform Testing Strategy

### Native and VM-Based Testing

AsmJit uses a combination of native runners and VM-based actions to cover a wide range of platforms:

*   **Native**: Linux, macOS, and Windows runners execute tests directly [.github/workflows/build.yml:160-171]().
*   **VM-Based**: FreeBSD, NetBSD, and OpenBSD are tested using `cross-platform-actions/action` [.github/workflows/build.yml:172-200]().
*   **QEMU-Emulated**: Debian containers with QEMU are used for `arm/v7`, `riscv64`, and `ppc64le` architectures [.github/workflows/build.yml:202-219]().

```mermaid
graph LR
    subgraph "Platform Abstraction"
        BA["build-actions/action.py"]
    end
    
    subgraph "Native Execution"
        LINUX["Ubuntu 24.04"]
        MACOS["macOS 15"]
        WIN["Windows 2022"]
    end
    
    subgraph "Virtualization (QEMU/VM)"
        BSD["FreeBSD/NetBSD/OpenBSD"]
        EXOTIC["RISC-V / PPC / ARMv7"]
    end
    
    BA --> LINUX
    BA --> MACOS
    BA --> WIN
    BA --> BSD
    BA --> EXOTIC
    
    LINUX --> TESTS["asmjit_test_runner<br/>asmjit_test_compiler<br/>..."]
    MACOS --> TESTS
    WIN --> TESTS
    BSD --> TESTS
    EXOTIC --> TESTS
```

Sources: [.github/workflows/build.yml:154-219](), [.github/workflows/build-config.json:14-25]()

---

## Summary

AsmJit's testing and CI/CD infrastructure provides comprehensive validation through:

*   **9 specialized test executables** covering different library components.
*   **89+ build configurations** spanning 6 operating systems and 7 architectures.
*   **6 diagnostic variants** (ASan, MSan, UBSan, Valgrind, etc.) for deep issue detection.
*   **Intelligent concurrency control** to optimize resource usage.

For details, see [Test Suite](#6.1), [CI/CD Pipeline](#6.2), [Diagnostic and Sanitizer Builds](#6.3), and [Cross-Platform Testing Strategy](#6.4).

Sources: [.github/workflows/build.yml:1-220](), [.github/workflows/build-config.json:1-27]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)
- [asmjit-testing/tests/asmjit_test_assembler_a64.cpp](asmjit-testing/tests/asmjit_test_assembler_a64.cpp)
- [asmjit/arm/a64assembler.cpp](asmjit/arm/a64assembler.cpp)

</details>



The test suite is AsmJit's comprehensive validation system that verifies the correctness of code generation, memory management, and architecture-specific implementations. It consists of multiple test executables that validate different components and abstraction levels, from low-level assemblers to high-level compilers. The test suite is designed to run across all supported platforms and architectures, with optional validation modes for instruction encoding verification.

For information about the CI/CD pipeline that executes these tests across 89+ configurations, see [CI/CD Pipeline](#6.2). For details about diagnostic builds (sanitizers, Valgrind), see [Diagnostic and Sanitizer Builds](#6.3).

## Test Components Overview

The test suite consists of multiple independent test executables, each targeting specific subsystems of AsmJit. All tests are marked as optional in the CI configuration, allowing partial builds to succeed when certain features are disabled through feature flags.

**Test Component Diagram**

```mermaid
graph TB
    subgraph "Test Executables"
        RUNNER["asmjit_test_runner<br/>--quick flag available"]
        ENV["asmjit_test_environment<br/>Platform/memory validation"]
        ASM["asmjit_test_assembler<br/>--validate flag available"]
        EMIT["asmjit_test_emitters<br/>Emitter hierarchy tests"]
        COMP["asmjit_test_compiler<br/>Compiler & register allocation"]
        UNIC["asmjit_test_unicompiler<br/>Cross-platform API"]
        INST["asmjit_test_instinfo<br/>Instruction metadata"]
        SEC["asmjit_test_x86_sections<br/>Section management"]
        BENCH["asmjit_bench_codegen<br/>--quick flag available"]
        BENCH_OH["asmjit_bench_overhead<br/>Initialization costs"]
    end
    
    subgraph "Tested Components"
        CORE["Core Components<br/>CodeHolder, BaseEmitter"]
        MEM["Memory Management<br/>JitAllocator, JitRuntime"]
        X86["x86/x64 Backend<br/>Assembler, Compiler"]
        ARM["AArch64 Backend<br/>Assembler, Compiler"]
        INSTDB["Instruction Databases<br/>InstDB, InstInfo"]
    end
    
    RUNNER -->|validates| CORE
    RUNNER -->|validates| X86
    RUNNER -->|validates| ARM
    
    ENV -->|validates| MEM
    ENV -->|validates| CORE
    
    ASM -->|validates| X86
    ASM -->|validates| ARM
    ASM -->|validates| INSTDB
    
    EMIT -->|validates| CORE
    EMIT -->|validates| X86
    EMIT -->|validates| ARM
    
    COMP -->|validates| X86
    COMP -->|validates| ARM
    
    UNIC -->|validates| X86
    UNIC -->|validates| ARM
    
    INST -->|validates| INSTDB
    
    SEC -->|validates| X86
    
    BENCH -->|benchmarks| CORE
    BENCH -->|benchmarks| X86
    BENCH -->|benchmarks| ARM

    BENCH_OH -->|benchmarks| MEM
    BENCH_OH -->|benchmarks| CORE
```

Sources: [.github/workflows/build-config.json:14-25](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:20-37]()

### Test Executables

| Executable | Primary Purpose | Optional Flags | Tested Components |
|------------|----------------|----------------|-------------------|
| `asmjit_test_runner` | General functionality tests | `--quick` | Core, all backends |
| `asmjit_test_environment` | Platform and memory subsystem validation | None | VirtMem, JitAllocator, JitRuntime |
| `asmjit_test_assembler` | Direct instruction encoding | `--validate` | Architecture assemblers, instruction databases |
| `asmjit_test_emitters` | Emitter hierarchy validation | None | BaseEmitter, BaseAssembler, BaseBuilder, BaseCompiler |
| `asmjit_test_compiler` | Register allocation and compilation | None | Architecture compilers, RAPass |
| `asmjit_test_unicompiler` | Cross-platform API validation | None | UniCompiler abstraction layer |
| `asmjit_test_instinfo` | Instruction metadata verification | None | InstDB, InstInfo structures |
| `asmjit_test_x86_sections` | Code section management | None | CodeHolder sections, x86 backend |
| `asmjit_bench_codegen` | Performance benchmarking | `--quick` | Code generation throughput |
| `asmjit_bench_overhead` | Initialization and reset overhead | `--count=n` | `CodeHolder` and `BaseEmitter` lifecycle |

Sources: [.github/workflows/build-config.json:14-25](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:39-39]()

## Test Execution Flow

The test suite integrates with the CI/CD pipeline through a standardized execution flow that handles platform differences, diagnostic configurations, and feature flag variations.

**Test Execution Pipeline**

```mermaid
graph LR
    subgraph "Build Configuration"
        CMAKE["CMake Configure<br/>ASMJIT_TEST=1<br/>Feature flags"]
        COMPILE["Compile<br/>Test executables"]
    end
    
    subgraph "Test Runner Configuration"
        CONFIG["build-config.json<br/>Test list<br/>Arguments"]
        DIAG["Diagnostic Config<br/>asan/msan/ubsan"]
        VALGRIND["valgrind_arguments<br/>leak-check=full<br/>track-origins=yes"]
    end
    
    subgraph "Test Execution"
        NATIVE["Native Execution<br/>Direct binary run"]
        VG["Valgrind Execution<br/>Memory checking"]
        DOCKER["Docker + QEMU<br/>Cross-architecture"]
        CPA["Cross-Platform Actions<br/>BSD VMs"]
    end
    
    subgraph "Test Results"
        PASS["All Tests Pass"]
        FAIL["Test Failure<br/>Exit code != 0"]
    end
    
    CMAKE --> COMPILE
    COMPILE --> CONFIG
    
    CONFIG -->|native builds| NATIVE
    CONFIG -->|valgrind diagnostic| VG
    CONFIG -->|QEMU builds| DOCKER
    CONFIG -->|BSD builds| CPA
    
    DIAG -->|modifies| COMPILE
    VALGRIND -->|configures| VG
    
    NATIVE --> PASS
    NATIVE --> FAIL
    VG --> PASS
    VG --> FAIL
    DOCKER --> PASS
    DOCKER --> FAIL
    CPA --> PASS
    CPA --> FAIL
```

Sources: [.github/workflows/build.yml:160-219](), [.github/workflows/build-config.json:1-26]()

### CMake Test Configuration

Tests are enabled through the `ASMJIT_TEST` CMake definition, which is set to `ON` for test builds. This can be configured via the command line or using CMake presets.

```bash
cmake . -B build/Debug -DCMAKE_BUILD_TYPE=Debug -DASMJIT_TEST=ON
```

Sources: [CMakeLists.txt:42-42](), [CMakeLists.txt:66-66](), [CMakePresets.json:26-26]()

### Test Configuration File

The `build-config.json` file defines the test execution parameters:

**Diagnostic Definitions**: Sanitizer configurations that are passed as CMake definitions during compilation:
- `asan`: `ASMJIT_SANITIZE=address` [build-config.json:3-3]()
- `msan`: `ASMJIT_SANITIZE=memory` [build-config.json:4-4]()
- `ubsan`: `ASMJIT_SANITIZE=undefined` [build-config.json:5-5]()

**Valgrind Arguments**: Memory checking parameters used when tests run under Valgrind:
- `--leak-check=full` [build-config.json:9-9]()
- `--show-reachable=yes` [build-config.json:10-10]()
- `--track-origins=yes` [build-config.json:11-11]()

**Tests Array**: Sequential list of test executables with their command-line arguments. All tests are marked `optional: true`, allowing builds to succeed even if some tests are not compiled due to feature flags. [build-config.json:14-25]()

## Test Categories

### Core Functionality Tests

**`asmjit_test_runner`**: Primary test executable that validates general functionality across the entire library. Runs with the `--quick` flag in CI to reduce execution time. Tests core components including `CodeHolder`, emitter hierarchy, and basic code generation patterns.

**`asmjit_test_environment`**: Validates platform-specific functionality and memory subsystem components. Tests the `VirtMem` abstraction layer, `JitAllocator` memory management, and `JitRuntime` code lifecycle.

**`asmjit_test_emitters`**: Validates the three-level emitter hierarchy: `BaseAssembler`, `BaseBuilder`, and `BaseCompiler`. Tests inheritance relationships and virtual dispatch correctness across different abstraction levels.

Sources: [.github/workflows/build-config.json:15-19]()

### Low-Level Encoding Tests

**`asmjit_test_assembler`**: Tests direct instruction encoding for architecture-specific assemblers. Validates that generated machine code matches expected byte sequences.

**Assembler Test Implementation Space**
```mermaid
graph TB
    subgraph "AArch64 Assembler Test"
        A64T["asmjit_test_assembler_a64.cpp"]
        A64_MACRO["TEST_INSTRUCTION macro"]
        A64_INST["abs(w1, w2)<br/>adc(x1, x2, x3)<br/>..."]
    end

    subgraph "AArch64 Backend Entities"
        A64_ASM["a64::Assembler"]
        A64_EMIT["a64::EmitHelper"]
        A64_DB["a64::InstDB"]
    end

    A64_MACRO -->|calls| A64_ASM
    A64_INST -->|encoded by| A64_ASM
    A64_ASM -->|uses| A64_DB
```
Sources: [asmjit-testing/tests/asmjit_test_assembler_a64.cpp:19-20](), [asmjit/arm/a64assembler.cpp:18-20]()

### Performance and Overhead Benchmarks

**`asmjit_bench_overhead`**: Measures the cost of initializing and resetting `CodeHolder` and emitters. It evaluates different strategies:
- **kInitReset**: Repeated calls to `init()` followed by `reset()`. [asmjit-testing/bench/asmjit_bench_overhead.cpp:72-72]()
- **kReinit**: Initial `init()` followed by repeated `reinit()` calls to reuse allocated buffers. [asmjit-testing/bench/asmjit_bench_overhead.cpp:73-73]()

**Benchmark Data Flow**
```mermaid
graph LR
    subgraph "Benchmarking Loop"
        CODE["CodeHolder"]
        EMIT["Emitter (Assembler/Builder/Compiler)"]
        RT["JitRuntime"]
    end

    subgraph "Phases"
        INIT["init / reinit"]
        GEN["emit_raw_func / compile_raw_func"]
        FINAL["finalize (Builder/Compiler)"]
        JIT["rt.add / rt.release"]
    end

    INIT --> GEN
    GEN --> FINAL
    FINAL --> JIT
    JIT -->|Reset| INIT
```
Sources: [asmjit-testing/bench/asmjit_bench_overhead.cpp:80-91](), [asmjit-testing/bench/asmjit_bench_overhead.cpp:158-173]()

## Feature Flag Testing

The CI pipeline includes dedicated test configurations that verify the library's modularity by disabling specific features.

| Configuration | Feature Flags | Test Behavior |
|--------------|---------------|---------------|
| `linux/no-logging` | `ASMJIT_NO_LOGGING=1` | Tests run without logging infrastructure |
| `linux/no-builder` | `ASMJIT_NO_BUILDER=1` | Disables `BaseBuilder`, tests assembler-only mode |
| `linux/no-compiler` | `ASMJIT_NO_COMPILER=1` | Disables `BaseCompiler` and register allocation |
| `linux/no-jit` | `ASMJIT_NO_JIT=1` | Disables `JitRuntime` and `JitAllocator` |
| `linux/no-x86` | `ASMJIT_NO_X86=1` | Disables x86/x64 backend |
| `linux/no-aarch64` | `ASMJIT_NO_AARCH64=1` | Disables AArch64 backend |

Sources: [.github/workflows/build.yml:44-51](), [CMakeLists.txt:72-88]()

## Diagnostic Test Modes

The test suite supports multiple diagnostic modes that add additional validation layers.

| Diagnostic | Configuration | Purpose |
|-----------|---------------|---------|
| `asan` | `ASMJIT_SANITIZE=address` | AddressSanitizer: Detects memory errors |
| `msan` | `ASMJIT_SANITIZE=memory` | MemorySanitizer: Detects uninitialized memory |
| `ubsan` | `ASMJIT_SANITIZE=undefined` | UndefinedBehaviorSanitizer: Detects UB |
| `valgrind` | Valgrind wrapper | Memory leak detection and origin tracking |

Sources: [.github/workflows/build-config.json:2-12](), [CMakeLists.txt:61-62]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01_bug_report.yml](.github/ISSUE_TEMPLATE/01_bug_report.yml)
- [.github/ISSUE_TEMPLATE/02_feature_request.yml](.github/ISSUE_TEMPLATE/02_feature_request.yml)
- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)

</details>



## Purpose and Scope

This document describes the automated continuous integration and deployment pipeline for AsmJit, which validates code quality across 89+ build configurations. The pipeline is implemented using GitHub Actions and tests the library across multiple operating systems, architectures, compilers, and feature configurations. 

For information about the test suite that executes within these builds, see [Test Suite](#6.1). For details on diagnostic tools and sanitizer configurations, see [6.3 Diagnostic and Sanitizer Builds](). For the cross-platform testing strategy, see [6.4 Cross-Platform Testing Strategy]().

Sources: [.github/workflows/build.yml:1-220]()

---

## Workflow Structure

The CI/CD pipeline consists of two primary jobs defined in the GitHub Actions workflow:

1. **Source Check Job**: Validates code generation correctness before building.
2. **Build Matrix Job**: Executes 89+ build configurations in parallel.

The workflow is triggered on both push and pull request events, with automatic cancellation of outdated runs for non-master branches to conserve CI resources.

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(push or pull_request)"]
    Concurrency["Concurrency Control<br/>cancel-in-progress for non-master"]
    
    SourceCheck["source-check job<br/>Validates enumerations"]
    BuildMatrix["build job<br/>89+ configurations"]
    
    Trigger --> Concurrency
    Concurrency --> SourceCheck
    Concurrency --> BuildMatrix
    
    subgraph "Source Check Steps"
        SC1["Checkout code"]
        SC2["Setup Node.js"]
        SC3["Run enumgen.js --verify"]
        
        SourceCheck --> SC1
        SC1 --> SC2
        SC2 --> SC3
    end
    
    subgraph "Build Matrix Steps"
        BM1["Checkout source"]
        BM2["Checkout build-actions"]
        BM3["Setup Python"]
        BM4{"Test Strategy?"}
        BM5["Native: action.py"]
        BM6["VM: cross-platform-actions"]
        BM7["QEMU: Docker container"]
        
        BuildMatrix --> BM1
        BM1 --> BM2
        BM2 --> BM3
        BM3 --> BM4
        BM4 -->|"!matrix.vm"| BM5
        BM4 -->|"matrix.vm && matrix.vm_ver"| BM6
        BM4 -->|"matrix.vm && !matrix.vm_ver"| BM7
    end
```

### Source Integrity Verification
The `source-check` job specifically ensures that auto-generated enumerations are up to date by running `tools/enumgen.js --verify` [[.github/workflows/build.yml:15-32]](). This prevents desynchronization between instruction definitions and C++ headers.

Sources: [.github/workflows/build.yml:1-13](), [.github/workflows/build.yml:15-32](), [.github/workflows/build.yml:137-219]()

---

## Build Matrix Configuration

The build matrix is defined using GitHub Actions matrix strategy with over 130 potential configuration entries. Each entry specifies dimensions including platform, architecture, compiler, build type, and optional features.

### Matrix Dimensions

| Dimension | Values | Description |
|-----------|--------|-------------|
| `title` | Platform identifier | `linux`, `macos`, `windows`, `freebsd`, `netbsd`, `openbsd`, `debian` |
| `host` | GitHub runner | `ubuntu-24.04`, `ubuntu-24.04-arm`, `macos-15`, `macos-15-intel`, `windows-2022`, `windows-11-arm`, `ubuntu-latest` |
| `arch` | Target architecture | `x86`, `x64`, `arm64`, `arm/v7`, `riscv64`, `ppc64le` |
| `cc` | Compiler | `gcc-9` through `gcc-14`, `clang-14` through `clang-20`, `vs2022` |
| `conf` | Build type | `Debug`, `Release` |
| `defs` | CMake definitions | Feature flags, test enablement, custom flags |
| `diagnostics` | Optional diagnostics | `asan`, `msan`, `ubsan`, `valgrind`, `analyze-build`, `hardened` |
| `vm` | Virtual machine type | `freebsd`, `netbsd`, `openbsd`, Docker image name |
| `vm_ver` | VM version | Version string for cross-platform-actions |

```mermaid
graph LR
    Matrix["Build Matrix<br/>(89+ configs)"]
    
    subgraph "Platform Distributions"
        Linux["Linux: 78 configs<br/>Ubuntu 24.04"]
        macOS["macOS: 6 configs<br/>Intel & Apple Silicon"]
        Windows["Windows: 5 configs<br/>VS2022, UWP"]
        BSD["BSD: 6 configs<br/>Free/Net/OpenBSD"]
        Other["Other: 3 configs<br/>Debian QEMU"]
    end
    
    subgraph "Linux Breakdown"
        L1["GCC 9-14<br/>2 arch × 2 config = 48"]
        L2["Clang 14-20<br/>2 arch × 2 config = 52"]
        L3["Diagnostics: 6 configs"]
        L4["Feature flags: 8 configs"]
        L5["C++ std/ISA: 3 configs"]
        L6["ARM64: 4 configs"]
    end
    
    Matrix --> Linux
    Matrix --> macOS
    Matrix --> Windows
    Matrix --> BSD
    Matrix --> Other
    
    Linux --> L1
    Linux --> L2
    Linux --> L3
    Linux --> L4
    Linux --> L5
    Linux --> L6
```

Sources: [.github/workflows/build.yml:34-133]()

---

## Compiler Coverage

The pipeline tests a comprehensive range of compiler versions to ensure compatibility across toolchains.

### GCC Versions
The pipeline tests GCC versions 9 through 14, covering both x86 and x64 architectures in Debug and Release modes [[.github/workflows/build.yml:55-78]]().

### Clang Versions
The pipeline tests Clang versions 14 through 20, including native ARM64 testing on `ubuntu-24.04-arm` runners [[.github/workflows/build.yml:79-110]]().

### MSVC and Platform-Specific Compilers

| Platform | Compiler | Architectures | Configurations |
|----------|----------|---------------|----------------|
| Windows | `vs2022` | x86, x64, arm64 | Debug, Release (6 configs) |
| Windows UWP | `vs2022` | x64 | Release only (1 config) |
| macOS Intel | `gcc-14`, `clang` | x64 | Debug, Release (4 configs) |
| macOS Apple Silicon | `clang` | arm64 | Debug, Release (2 configs) |
| BSD Systems | `clang` | x64, arm64 | Release only (6 configs) |

Sources: [.github/workflows/build.yml:111-129]()

---

## Testing Strategies

The pipeline employs three distinct testing strategies based on platform characteristics:

### Native Builds
Native builds execute directly on GitHub-hosted runners for platforms with native runner support. This is the fastest testing method and applies to Linux (Ubuntu), macOS, and Windows [[.github/workflows/build.yml:160-170]]().

### VM-Based Testing (BSD Systems)
BSD systems (FreeBSD, NetBSD, OpenBSD) use the `cross-platform-actions/action` to run builds inside virtual machines. This strategy applies when both `matrix.vm` and `matrix.vm_ver` are defined [[.github/workflows/build.yml:172-200]]().

### QEMU-Based Testing (Docker)
For architectures without native runner support (e.g., RISC-V, PowerPC), the pipeline uses Docker containers with QEMU emulation. This applies when `matrix.vm` is defined but `matrix.vm_ver` is not [[.github/workflows/build.yml:202-219]]().

```mermaid
graph TB
    subgraph "Execution Strategy Selection"
        Native["Native Run<br/>(Ubuntu/Windows/macOS)"]
        VM["VM Run<br/>(FreeBSD/NetBSD/OpenBSD)"]
        Docker["Docker/QEMU Run<br/>(RISC-V/PPC64LE/ARMv7)"]
    end

    Strategy{"Strategy Selection"}
    Strategy -->|"!matrix.vm"| Native
    Strategy -->|"matrix.vm && matrix.vm_ver"| VM
    Strategy -->|"matrix.vm && !matrix.vm_ver"| Docker

    subgraph "Common Build Logic"
        C1["Checkout asmjit"]
        C2["Invoke action.py"]
        C3["Execute tests defined in build-config.json"]
    end

    Native --> C1
    VM --> C1
    Docker --> C1
```

Sources: [.github/workflows/build.yml:154-219](), [.github/workflows/build-config.json:14-25]()

---

## Diagnostic Build Configurations

The pipeline includes specialized diagnostic builds using Clang-19 on Ubuntu 24.04 x64 in Release mode. These builds enable runtime analysis tools to detect bugs that standard compilation might miss.

### Diagnostic Matrix

| Diagnostic Type | Description | Matrix Entry |
|----------------|-------------|--------------|
| `analyze-build` | Clang static analyzer | Debug build, `ASMJIT_TEST=0` |
| `asan` | AddressSanitizer (memory errors) | `ASMJIT_SANITIZE=address` |
| `msan` | MemorySanitizer (uninitialized reads) | `ASMJIT_SANITIZE=memory` |
| `ubsan` | UndefinedBehaviorSanitizer | `ASMJIT_SANITIZE=undefined` |
| `hardened` | Hardened compilation flags | Release build with security hardening |
| `valgrind` | Valgrind memory debugger | Uses `valgrind_arguments` from config |

The `build-config.json` file maps these diagnostic identifiers to specific CMake definitions:
- `asan`: `ASMJIT_SANITIZE=address` [[.github/workflows/build-config.json:3]]()
- `msan`: `ASMJIT_SANITIZE=memory` [[.github/workflows/build-config.json:4]]()
- `ubsan`: `ASMJIT_SANITIZE=undefined` [[.github/workflows/build-config.json:5]]()

Sources: [.github/workflows/build.yml:38-43](), [.github/workflows/build-config.json:2-12]()

---

## Feature Flag Testing

The pipeline validates that AsmJit's modular architecture works correctly when features are disabled via CMake options [[CMakeLists.txt:64-98]](). These configurations test build-time feature flag combinations to ensure the library can be trimmed for minimal deployments.

| Flag | Purpose |
|------|---------|
| `ASMJIT_NO_LOGGING=1` | Disables logging features [[CMakeLists.txt:77]]() |
| `ASMJIT_NO_TEXT=1` | Disables textual representation [[CMakeLists.txt:76]]() |
| `ASMJIT_NO_BUILDER=1` | Disables Builder emitter [[CMakeLists.txt:79]]() |
| `ASMJIT_NO_COMPILER=1` | Disables Compiler emitter [[CMakeLists.txt:82]]() |
| `ASMJIT_NO_INTROSPECTION=1` | Disables validation/introspection [[CMakeLists.txt:78]]() |
| `ASMJIT_NO_JIT=1` | Disables JIT runtime/allocator [[CMakeLists.txt:75]]() |
| `ASMJIT_NO_X86=1` | Disables X86 backend [[CMakeLists.txt:72]]() |
| `ASMJIT_NO_AARCH64=1` | Disables AArch64 backend [[CMakeLists.txt:73]]() |

Sources: [.github/workflows/build.yml:44-51](), [CMakeLists.txt:64-98]()

---

## Build Action Integration

All build configurations ultimately invoke the `build-actions/action.py` Python script. This script handles platform-specific setup and executes the test commands defined in `build-config.json` [[.github/workflows/build-config.json:14-25]]().

### Test Suite Execution
The following tests are typically executed across all configurations:
- `asmjit_test_runner --quick`
- `asmjit_test_environment`
- `asmjit_test_assembler` (with and without `--validate`)
- `asmjit_test_compiler`
- `asmjit_test_unicompiler`
- `asmjit_bench_codegen --quick`

Sources: [.github/workflows/build-config.json:14-25](), [.github/workflows/build.yml:162-170]()

---

## Concurrency Control

The workflow implements intelligent concurrency control to optimize CI resource usage:

```yaml
concurrency:
  group: ${{github.ref}}
  cancel-in-progress: ${{github.ref != 'refs/heads/master'}}
```

This configuration creates a concurrency group per Git reference (branch or PR) and automatically cancels in-progress runs when new commits are pushed, except for the master branch where all runs complete to maintain historical build data [[.github/workflows/build.yml:6-8]]().

Sources: [.github/workflows/build.yml:6-8]()

---

# Page: Diagnostic and Sanitizer Builds

# Diagnostic and Sanitizer Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [asmjit-testing/bench/asmjit_bench_overhead.cpp](asmjit-testing/bench/asmjit_bench_overhead.cpp)
- [configure.sh](configure.sh)
- [configure_sanitizers.sh](configure_sanitizers.sh)
- [configure_vs2022_x64.bat](configure_vs2022_x64.bat)
- [configure_vs2022_x86.bat](configure_vs2022_x86.bat)

</details>



This page describes AsmJit's diagnostic and sanitizer build configurations used to detect memory errors, undefined behavior, and other runtime issues. These specialized builds are essential for maintaining code quality and correctness in a low-level JIT compiler that directly manipulates memory and generates executable code.

For information about the broader CI/CD testing infrastructure, see [CI/CD Pipeline](#6.2). For details about running standard test suites, see [Test Suite](#6.1).

## Purpose and Scope

Diagnostic builds instrument the compiled binary with additional runtime checks to detect:
- Memory safety violations (buffer overflows, use-after-free, memory leaks)
- Uninitialized memory usage
- Undefined behavior (integer overflow, alignment issues, null pointer dereferences)
- Logic errors that may not manifest as crashes in regular builds
- Static code analysis issues detectable at compile time

AsmJit's CI pipeline runs six types of diagnostic builds on every commit to catch issues early before they reach production.

## Diagnostic Build Types

### Overview

The following table summarizes the diagnostic builds configured in the CI pipeline:

| Diagnostic Type | Primary Detection | Build Mode | Runtime Overhead | Compiler Requirement |
|----------------|------------------|------------|------------------|---------------------|
| ASan (AddressSanitizer) | Memory errors, leaks | Release | ~2x slowdown | Clang/GCC |
| MSan (MemorySanitizer) | Uninitialized memory reads | Release | ~3x slowdown | Clang only |
| UBSan (UndefinedBehaviorSanitizer) | Undefined behavior | Release | ~20% slowdown | Clang/GCC |
| Valgrind | Memory leaks, invalid access | Release | ~10-50x slowdown | Any (runtime tool) |
| Hardened | Security vulnerabilities | Release | Minimal | Clang/GCC |
| analyze-build | Static analysis issues | Debug | N/A (compile-time) | Clang only |

Sources: [.github/workflows/build.yml:38-43]()

### Diagnostic Build Configuration Flow

The configuration flow bridges the high-level CI matrix definitions to the low-level CMake build variables.

```mermaid
graph TB
    subgraph "CI_Matrix_Configuration"
        MATRIX["Build Matrix Entry<br/>(.github/workflows/build.yml)"]
        DIAG_PARAM["'diagnostics' parameter<br/>e.g., 'asan', 'ubsan'"]
    end
    
    subgraph "Build_Configuration_Mapping"
        CONFIG["build-config.json"]
        DIAG_DEF["'diagnostics' JSON section"]
        ASAN_DEF["asan: ASMJIT_SANITIZE=address"]
        MSAN_DEF["msan: ASMJIT_SANITIZE=memory"]
        UBSAN_DEF["ubsan: ASMJIT_SANITIZE=undefined"]
    end
    
    subgraph "CMake_Build_System"
        CMAKE_LISTS["CMakeLists.txt"]
        SANITIZE_VAR["ASMJIT_SANITIZE (Cache String)"]
        SANITIZE_CFLAGS["ASMJIT_SANITIZE_CFLAGS"]
        SANITIZE_LFLAGS["ASMJIT_SANITIZE_LFLAGS"]
    end
    
    subgraph "Compilation_Output"
        INSTRUMENTED["Instrumented Binary<br/>with -fsanitize flags"]
        TEST_RUN["Test Execution"]
    end
    
    MATRIX -->|defines| DIAG_PARAM
    DIAG_PARAM -->|lookup| CONFIG
    CONFIG --> DIAG_DEF
    DIAG_DEF --> ASAN_DEF
    DIAG_DEF --> MSAN_DEF
    DIAG_DEF --> UBSAN_DEF
    
    ASAN_DEF -->|passed to| CMAKE_LISTS
    MSAN_DEF -->|passed to| CMAKE_LISTS
    UBSAN_DEF -->|passed to| CMAKE_LISTS
    
    CMAKE_LISTS -->|sets| SANITIZE_VAR
    SANITIZE_VAR -->|populates| SANITIZE_CFLAGS
    SANITIZE_VAR -->|populates| SANITIZE_LFLAGS
    
    SANITIZE_CFLAGS --> INSTRUMENTED
    INSTRUMENTED --> TEST_RUN
```

Sources: [.github/workflows/build.yml:38-43](), [.github/workflows/build-config.json:2-6](), [CMakeLists.txt:61-62](), [CMakeLists.txt:108-109]()

## AddressSanitizer (ASan)

### Description
AddressSanitizer detects memory safety issues including heap/stack buffer overflows and use-after-free.

### Configuration
The ASan build is triggered in CI via the `diagnostics: "asan"` parameter [[.github/workflows/build.yml:39]](). This maps to the CMake variable `ASMJIT_SANITIZE=address` [[.github/workflows/build-config.json:3]]().

In the build system, `ASMJIT_SANITIZE` is a cache string used to generate the necessary compiler and linker flags [[CMakeLists.txt:61, 108-109]]().

### Local Usage
Users can also use CMake presets for local ASan builds:
- `conf-asan`: Sets `ASMJIT_SANITIZE` to `address` [[CMakePresets.json:29]]().
- `debug-asan`: Inherits base debug and ASan configurations [[CMakePresets.json:37]]().
- `release-asan`: Inherits base release and ASan configurations [[CMakePresets.json:46]]().

Sources: [.github/workflows/build.yml:39](), [.github/workflows/build-config.json:3](), [CMakeLists.txt:61](), [CMakePresets.json:29, 37, 46]()

## MemorySanitizer (MSan)

### Description
MemorySanitizer detects reads of uninitialized memory. It is particularly useful for verifying that JIT-generated instruction encodings are fully initialized before being written to executable memory.

### Configuration
- CI Parameter: `diagnostics: "msan"` [[.github/workflows/build.yml:40]]().
- Definition: `ASMJIT_SANITIZE=memory` [[.github/workflows/build-config.json:4]]().
- Presets: `conf-msan`, `debug-msan`, `release-msan` [[CMakePresets.json:30, 38, 47]]().

Sources: [.github/workflows/build.yml:40](), [.github/workflows/build-config.json:4](), [CMakePresets.json:30, 38, 47]()

## UndefinedBehaviorSanitizer (UBSan)

### Description
UBSan detects various forms of undefined behavior such as integer overflows, misaligned memory access, and null pointer dereferences. This is critical for AsmJit's instruction encoding logic, which relies heavily on bitwise operations.

### Configuration
- CI Parameter: `diagnostics: "ubsan"` [[.github/workflows/build.yml:41]]().
- Definition: `ASMJIT_SANITIZE=undefined` [[.github/workflows/build-config.json:5]]().
- Presets: `conf-ubsan`, `debug-ubsan`, `release-ubsan` [[CMakePresets.json:32, 39, 48]]().

Sources: [.github/workflows/build.yml:41](), [.github/workflows/build-config.json:5](), [CMakePresets.json:32, 39, 48]()

## Valgrind

### Description
Valgrind performs dynamic analysis to detect memory leaks and invalid accesses at runtime.

### Configuration
Valgrind is executed in CI with specific arguments to ensure deep inspection of the JIT environment:
- `--leak-check=full`: Detailed leak reporting.
- `--show-reachable=yes`: Tracks memory that was not freed but still reachable.
- `--track-origins=yes`: Tracks the origin of uninitialized values.

Sources: [.github/workflows/build.yml:43](), [.github/workflows/build-config.json:8-12]()

## Hardened and Static Analysis

### Hardened Build
The hardened build [[.github/workflows/build.yml:42]]() enables security-focused compiler flags to ensure the library remains robust against exploitation techniques, verifying compatibility with stack protection and other hardening measures.

### analyze-build
The `analyze-build` diagnostic [[.github/workflows/build.yml:38]]() uses the Clang Static Analyzer. Unlike sanitizers, this is a compile-time check and does not require running the test suite (`ASMJIT_TEST=0`).

Sources: [.github/workflows/build.yml:38, 42]()

## CI Execution Flow

The diagnostic builds follow a structured execution path in the CI pipeline, running a battery of tests to ensure all library components (Assembler, Builder, Compiler) are healthy under instrumentation.

```mermaid
graph LR
    subgraph "Test_Execution_Sequence"
        RUNNER["asmjit_test_runner --quick"]
        ENV["asmjit_test_environment"]
        ASM["asmjit_test_assembler"]
        ASM_VAL["asmjit_test_assembler --validate"]
        EMIT["asmjit_test_emitters"]
        COMP["asmjit_test_compiler"]
        UNI["asmjit_test_unicompiler"]
        INST["asmjit_test_instinfo"]
        SECT["asmjit_test_x86_sections"]
        BENCH["asmjit_bench_codegen --quick"]
    end

    RUNNER --> ENV
    ENV --> ASM
    ASM --> ASM_VAL
    ASM_VAL --> EMIT
    EMIT --> COMP
    COMP --> UNI
    UNI --> INST
    INST --> SECT
    SECT --> BENCH
```

Sources: [.github/workflows/build-config.json:14-25]()

## Local Configuration Scripts

AsmJit provides helper scripts and presets to simplify diagnostic builds for developers:

- **`configure_sanitizers.sh`**: A shell script that runs CMake configuration for ASan, MSan, and UBSan release presets [[configure_sanitizers.sh:1-14]]().
- **`CMakePresets.json`**: Contains unified definitions for all sanitizer types across debug and release configurations [[CMakePresets.json:29-51]]().

Sources: [configure_sanitizers.sh:1-14](), [CMakePresets.json:29-51]()

---

# Page: Cross-Platform Testing Strategy

# Cross-Platform Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [configure.sh](configure.sh)
- [configure_sanitizers.sh](configure_sanitizers.sh)
- [configure_vs2022_x64.bat](configure_vs2022_x64.bat)
- [configure_vs2022_x86.bat](configure_vs2022_x86.bat)

</details>



## Purpose and Scope

This document describes AsmJit's cross-platform testing strategy and the mechanisms used to validate the library across 89+ build configurations spanning multiple operating systems, architectures, and compiler toolchains. The strategy employs three distinct testing approaches: native builds on GitHub-hosted runners, VM-based testing for BSD systems, and QEMU-based emulation for exotic architectures.

For information about the test suite itself and what tests are executed, see **6.1 Test Suite**. For details on the CI/CD pipeline configuration and workflow structure, see **6.2 CI/CD Pipeline**. For information about diagnostic builds (sanitizers, static analysis), see **6.3 Diagnostic and Sanitizer Builds**.

## Overview of Testing Approaches

AsmJit's testing strategy uses three different execution environments based on platform availability and GitHub Actions infrastructure capabilities. Each approach provides different trade-offs between execution speed, platform authenticity, and architecture coverage.

### Testing Strategy Selection
```mermaid
graph TB
    subgraph "Testing_Strategy_Selection"
        Platform["Platform + Architecture"]
        
        Platform --> Native{"Native Runner<br/>Available?"}
        Native -->|Yes| NativeBuild["Native Build<br/>Direct execution<br/>Fast, reliable"]
        Native -->|No| VM{"BSD OS?"}
        
        VM -->|Yes| VMBuild["VM-Based Testing<br/>cross-platform-actions<br/>Full OS environment"]
        VM -->|No| QEMUBuild["QEMU + Docker<br/>Emulated execution<br/>Exotic architectures"]
    end
    
    subgraph "Native_Platforms"
        NativeBuild --> Linux["Linux (Ubuntu 24.04)<br/>x86, x64, arm64"]
        NativeBuild --> MacOS["macOS 15<br/>x64 (Intel), arm64 (M1)"]
        NativeBuild --> Windows["Windows 2022/11<br/>x86, x64, arm64"]
    end
    
    subgraph "VM_Platforms"
        VMBuild --> FreeBSD["FreeBSD 14.2<br/>x64, arm64"]
        VMBuild --> NetBSD["NetBSD 10.1<br/>x64, arm64"]
        VMBuild --> OpenBSD["OpenBSD 7.4<br/>x64, arm64"]
    end
    
    subgraph "QEMU_Platforms"
        QEMUBuild --> Debian["Debian Unstable<br/>arm/v7, riscv64, ppc64le"]
    end
```
**Sources:** [.github/workflows/build.yml:1-220]()

The workflow file defines a build matrix at [.github/workflows/build.yml:34-133]() that specifies 89+ configurations. Each matrix entry includes:

| Field | Purpose | Example Values |
|-------|---------|----------------|
| `title` | Human-readable name | `linux`, `macos`, `windows`, `freebsd` |
| `host` | GitHub runner OS | `ubuntu-24.04`, `macos-15`, `windows-2022` |
| `arch` | Target architecture | `x86`, `x64`, `arm64`, `riscv64` |
| `cc` | Compiler toolchain | `gcc-9`, `clang-19`, `vs2022` |
| `conf` | Build configuration | `Debug`, `Release` |
| `defs` | CMake definitions | `ASMJIT_TEST=1`, feature flags |
| `diagnostics` | Diagnostic mode | `asan`, `msan`, `ubsan`, `valgrind` |
| `vm` | VM OS (if applicable) | `freebsd`, `netbsd`, `openbsd`, `debian:unstable` |
| `vm_ver` | VM version | `14.2`, `10.1`, `7.4` |

## Native Testing on GitHub Runners

Native testing executes directly on GitHub-hosted runners without virtualization. This provides the fastest execution and most reliable results for platforms with native runner support.

### Native Build Flow
```mermaid
graph LR
    subgraph "Native_Build_Flow"
        Checkout["Checkout<br/>actions/checkout@v5<br/>source + build-actions"]
        Python["Setup Python 3.x<br/>actions/setup-python@v6"]
        BuildAction["build-actions/action.py<br/>--source-dir=source<br/>--compiler=matrix.cc<br/>--architecture=matrix.arch<br/>--build-type=matrix.conf<br/>--build-defs=matrix.defs"]
        Tests["Execute Test Suite<br/>asmjit_test_runner"]
        
        Checkout --> Python
        Python --> BuildAction
        BuildAction --> Tests
    end
    
    subgraph "Native_Platforms_Tested"
        Linux["ubuntu-24.04<br/>78 configurations<br/>GCC 9-14, Clang 14-20<br/>x86, x64, arm64"]
        MacOS["macos-15 / macos-15-intel<br/>6 configurations<br/>GCC 14, Apple Clang<br/>x64, arm64"]
        Windows["windows-2022 / windows-11-arm<br/>5 configurations<br/>VS 2022<br/>x86, x64, arm64"]
    end
    
    BuildAction -.runs_on.-> Linux
    BuildAction -.runs_on.-> MacOS
    BuildAction -.runs_on.-> Windows
```
**Sources:** [.github/workflows/build.yml:160-170]()

### Linux Native Testing
Linux native testing uses `ubuntu-24.04` and `ubuntu-24.04-arm` runners. The workflow step at [.github/workflows/build.yml:160-170]() executes the Python build action directly.

The Linux configurations span:
- **Compilers:** GCC 9-14, Clang 14-20 [.github/workflows/build.yml:55-110]()
- **Architectures:** x86 (32-bit), x64, arm64 [.github/workflows/build.yml:55-110]()
- **Build types:** Debug and Release for each compiler/architecture combination [.github/workflows/build.yml:55-110]()
- **Special configurations:** Feature-disabled builds, diagnostic builds, C++20/C++23 standard tests [.github/workflows/build.yml:44-54]()

### macOS Native Testing
macOS testing uses two runner types:
- `macos-15-intel` for Intel x64 architecture [.github/workflows/build.yml:111-114]()
- `macos-15` for Apple Silicon arm64 architecture [.github/workflows/build.yml:115-116]()

Each platform tests both GCC 14 and Apple Clang in Debug and Release configurations.

### Windows Native Testing
Windows testing uses:
- `windows-2022` for x86 and x64 architectures [.github/workflows/build.yml:117-120]()
- `windows-11-arm` for arm64 architecture [.github/workflows/build.yml:121-122]()
- Special UWP (Universal Windows Platform) configuration [.github/workflows/build.yml:123]()

**Sources:** [.github/workflows/build.yml:55-123]()

## VM-Based Testing for BSD Systems

BSD operating systems (FreeBSD, NetBSD, OpenBSD) are tested using the `cross-platform-actions/action@master` GitHub Action, which provisions full virtual machines for authentic OS environments.

### VM Testing Flow
```mermaid
graph TB
    subgraph "VM_Testing_Flow"
        Setup["cross-platform-actions/action@master<br/>operating_system: matrix.vm<br/>architecture: matrix.arch<br/>version: matrix.vm_ver<br/>sync_files: runner-to-vm<br/>shutdown_vm: false"]
        
        Env["prepare-environment.sh<br/>Install pkgsrc/packages<br/>Set PATH, CI_NETBSD_USE_PKGIN"]
        
        BuildAction["build-actions/action.py<br/>(Same arguments as native)"]
        
        Tests["Execute tests in VM<br/>Native BSD environment"]
        
        Setup --> Env
        Env --> BuildAction
        BuildAction --> Tests
    end
    
    subgraph "VM_Configurations"
        FreeBSD["FreeBSD 14.2<br/>x64, arm64<br/>Clang compiler<br/>Release builds"]
        NetBSD["NetBSD 10.1<br/>x64, arm64<br/>Clang compiler<br/>Release builds<br/>pkgin package manager"]
        OpenBSD["OpenBSD 7.4<br/>x64, arm64<br/>Clang compiler<br/>Release builds"]
    end
    
    Tests -.validates.-> FreeBSD
    Tests -.validates.-> NetBSD
    Tests -.validates.-> OpenBSD
```
**Sources:** [.github/workflows/build.yml:172-200]()

### VM Execution Details
The VM-based testing workflow at [.github/workflows/build.yml:172-200]() performs these steps:
1. **VM Provisioning:** Provisions a full VM with the specified BSD OS and version.
2. **File Synchronization:** Copies source code and build actions into the VM via `sync_files: "runner-to-vm"`.
3. **Environment Preparation:** Executes `build-actions/prepare-environment.sh` to install dependencies.
4. **Build Execution:** Runs the `action.py` build script.
5. **VM Persistence:** `shutdown_vm: false` keeps the VM running for potential debugging.

NetBSD requires special configuration, specifically setting `CI_NETBSD_USE_PKGIN=1` to use the `pkgin` package manager [.github/workflows/build.yml:186]().

**Matrix Entries:**
- FreeBSD: [.github/workflows/build.yml:124-125]()
- NetBSD: [.github/workflows/build.yml:126-127]()
- OpenBSD: [.github/workflows/build.yml:128-129]()

## QEMU-Based Testing for Exotic Architectures

Architectures not available as native GitHub runners or VM images are tested using Docker containers with QEMU user-mode emulation. This enables testing on RISC-V, PowerPC, and ARM v7 architectures.

### QEMU Testing Flow
```mermaid
graph TB
    subgraph "QEMU_Testing_Flow"
        QEMU["docker/setup-qemu-action@v3<br/>platforms: linux/matrix.arch<br/>Install QEMU binfmt handlers"]
        
        Docker["docker run<br/>--platform linux/matrix.arch<br/>matrix.vm (debian:unstable)<br/>Volume mount workspace"]
        
        BuildAction["build-actions/action.sh<br/>In container with QEMU<br/>Emulated instruction execution"]
        
        Tests["Execute tests<br/>Emulated architecture<br/>Slower but functional"]
        
        QEMU --> Docker
        Docker --> BuildAction
        BuildAction --> Tests
    end
    
    subgraph "QEMU_Architectures"
        ARM32["arm/v7<br/>32-bit ARM<br/>Debian unstable"]
        RISCV["riscv64<br/>64-bit RISC-V<br/>Debian unstable"]
        PPC["ppc64le<br/>PowerPC 64-bit LE<br/>Debian unstable"]
    end
    
    Tests -.validates.-> ARM32
    Tests -.validates.-> RISCV
    Tests -.validates.-> PPC
```
**Sources:** [.github/workflows/build.yml:154-219]()

### QEMU Setup and Execution
The QEMU-based testing process involves:
1. **QEMU Installation:** Uses `docker/setup-qemu-action@v3` to install binfmt handlers [.github/workflows/build.yml:154-158]().
2. **Docker Execution:** Runs a container with the `--platform` flag for the target architecture. The kernel's `binfmt_misc` handler transparently invokes QEMU [.github/workflows/build.yml:202-219]().

**Matrix Entries:** [.github/workflows/build.yml:130-132]()

## Build Matrix Organization

The workflow matrix is structured to maximize coverage while minimizing redundant testing.

### Feature-Disabled Testing Configurations
AsmJit tests various feature-disabled configurations to ensure modularity [.github/workflows/build.yml:44-51]():

| Configuration | CMake Definitions | Purpose |
|---------------|-------------------|---------|
| no-logging | `ASMJIT_NO_LOGGING=1` | Test build without logging infrastructure |
| no-logging-text | `ASMJIT_NO_LOGGING=1,ASMJIT_NO_TEXT=1` | Test minimal text/logging |
| no-builder | `ASMJIT_NO_BUILDER=1` | Test without `BaseBuilder` |
| no-compiler | `ASMJIT_NO_COMPILER=1` | Test without `BaseCompiler` and Register Allocator |
| no-introspection | `ASMJIT_NO_COMPILER=1,ASMJIT_NO_INTROSPECTION=1` | Test without validation APIs |
| no-jit | `ASMJIT_NO_JIT=1` | Test without `VirtMem`, `JitAllocator`, and `JitRuntime` |
| no-x86 | `ASMJIT_NO_X86=1` | Test AArch64-only build |
| no-aarch64 | `ASMJIT_NO_AARCH64=1` | Test x86-only build |

**Sources:** [CMakeLists.txt:71-97](), [.github/workflows/build.yml:44-51]()

### Testing Strategy Decision Logic
The workflow uses conditional execution to select the appropriate testing method based on matrix configuration:

```mermaid
graph TB
    MatrixEntry["Matrix Entry<br/>title, host, arch, cc<br/>vm, vm_ver, defs"]
    
    CheckVM{"matrix.vm<br/>defined?"}
    
    MatrixEntry --> CheckVM
    
    CheckVM -->|No| NativeStep["Build & Test - Native<br/>if: !matrix.vm<br/>Python build-actions/action.py<br/>Direct on GitHub runner"]
    
    CheckVM -->|Yes| CheckVMVer{"matrix.vm_ver<br/>defined?"}
    
    CheckVMVer -->|Yes| VMStep["Build & Test - Cross Platform Actions<br/>if: matrix.vm && matrix.vm_ver<br/>cross-platform-actions/action@master<br/>Full VM provisioning"]
    
    CheckVMVer -->|No| QEMUStep["Build & Test - Docker + QEMU<br/>if: matrix.vm && !matrix.vm_ver<br/>docker run with QEMU<br/>Emulated execution"]
    
    subgraph "Step_Execution"
        NativeStep --> NativeRun["Execute on<br/>ubuntu-24.04<br/>macos-15<br/>windows-2022"]
        
        VMStep --> VMRun["Execute in VM<br/>FreeBSD<br/>NetBSD<br/>OpenBSD"]
        
        QEMUStep --> QEMURun["Execute in container<br/>arm/v7<br/>riscv64<br/>ppc64le"]
    end
```
**Sources:** [.github/workflows/build.yml:160-219]()

The conditional logic is implemented as follows:
1. **Native:** `if: ${{!matrix.vm}}` [.github/workflows/build.yml:161]()
2. **VM-based:** `if: ${{matrix.vm && matrix.vm_ver}}` [.github/workflows/build.yml:173]()
3. **QEMU-based:** `if: ${{matrix.vm && !matrix.vm_ver}}` [.github/workflows/build.yml:203]()

## Summary of Platform Coverage

The complete testing strategy provides comprehensive coverage across the matrix:

| Category | Count | Platforms |
|----------|-------|-----------|
| **Native Linux** | 78 | Ubuntu 24.04 (x86, x64, arm64) |
| **Native macOS** | 6 | macOS 15 Intel/ARM (x64, arm64) |
| **Native Windows** | 5 | Windows 2022/11 (x86, x64, arm64) |
| **VM BSD** | 6 | FreeBSD, NetBSD, OpenBSD (x64, arm64) |
| **QEMU Exotic** | 3 | Debian (arm/v7, riscv64, ppc64le) |
| **Total** | 98 | 13 distinct OS/architecture combinations |

**Sources:** [.github/workflows/build.yml:1-220]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-config.json](.github/workflows/build-config.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [asmjit-testing/tests/asmjit_test_assembler_a64.cpp](asmjit-testing/tests/asmjit_test_assembler_a64.cpp)
- [asmjit/arm/a64assembler.cpp](asmjit/arm/a64assembler.cpp)
- [asmjit/core.h](asmjit/core.h)
- [asmjit/ujit/unicompiler.h](asmjit/ujit/unicompiler.h)
- [db/isa_aarch64.json](db/isa_aarch64.json)
- [db/isa_x86.json](db/isa_x86.json)
- [tools/tablegen-x86.js](tools/tablegen-x86.js)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the AsmJit library. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the framework.

### Core Architectural Terms

| Term | Definition | Key Classes / Files |
| :--- | :--- | :--- |
| **CodeHolder** | The central container for generated code. It manages sections, labels, symbols, and relocations. | `CodeHolder` [asmjit/core/codeholder.h:138-138]() |
| **Emitter** | An abstract interface for emitting instructions. It has three main implementations: Assembler, Builder, and Compiler. | `BaseEmitter` [asmjit/core/emitter.h:151-151]() |
| **Assembler** | A low-level emitter that generates machine code directly into a buffer. | `BaseAssembler` [asmjit/core/assembler.h:133-133]() |
| **Builder** | An intermediate emitter that creates a linked-list of `BaseNode` objects, allowing for post-processing. | `BaseBuilder` [asmjit/core/builder.h:135-135]() |
| **Compiler** | The highest-level emitter. It uses the Node system and includes a sophisticated Register Allocator (RA). | `BaseCompiler` [asmjit/core/compiler.h:142-142]() |
| **Operand** | A representation of an instruction argument, such as a register, memory location, or immediate value. | `Operand` [asmjit/core/operand.h:182-182]() |
| **VirtMem** | A namespace providing OS-independent abstractions for virtual memory management (alloc, free, protect). | `VirtMem` [asmjit/core/virtmem.h:216-216]() |

**Sources:** [asmjit/core.h:53-72](), [asmjit/core/codeholder.h:138-138](), [asmjit/core/emitter.h:151-151](), [asmjit/core/virtmem.h:216-216]()

---

### Emitter and Node System

The "Node System" is the intermediate representation (IR) used by the `Builder` and `Compiler`. Instead of immediate serialization to machine code, instructions and directives are stored as nodes.

*   **InstNode**: Represents a machine instruction.
*   **FuncNode**: Represents a function definition, including its signature and stack frame. [asmjit/core.h:70-72]()
*   **LabelNode**: Represents a location in the code that can be jumped to.
*   **Pass**: A processing step that iterates over the node list (e.g., for optimization or register allocation).

#### Code Entity Space: Emitter Hierarchy
```mermaid
graph TD
    subgraph "Emitter Hierarchy"
    BaseEmitter["BaseEmitter (core/emitter.h)"]
    BaseAssembler["BaseAssembler (core/assembler.h)"]
    BaseBuilder["BaseBuilder (core/builder.h)"]
    BaseCompiler["BaseCompiler (core/compiler.h)"]
    end

    BaseEmitter --> BaseAssembler
    BaseEmitter --> BaseBuilder
    BaseBuilder --> BaseCompiler

    subgraph "Data Storage"
    CodeBuffer["CodeBuffer (core/codebuffer.h)"]
    NodeList["Node List (BaseNode)"]
    end

    BaseAssembler -- "Direct Write" --> CodeBuffer
    BaseBuilder -- "Creates" --> NodeList
    BaseCompiler -- "Extends" --> NodeList
    
    NodeList -- "Serialized by" --> BaseAssembler
```
**Sources:** [asmjit/core.h:53-72](), [asmjit/core/emitter.h:151-151](), [asmjit/core/builder.h:135-135](), [asmjit/core/compiler.h:142-142]()

---

### X86-Specific Jargon

*   **VEX/EVEX**: Encoding schemes for Intel AVX and AVX-512 instructions. AsmJit handles the complexities of mapping VEX instructions to EVEX equivalents when AVX-512 is available. [tools/tablegen-x86.js:89-106]()
*   **MIB**: Memory Index Base. A specific operand type used in instructions like `bndldx` and `bndstx`. [tools/tablegen-x86.js:205-207]()
*   **GPExt / AVXExt**: Enumerations used in the `UniCompiler` to track available CPU feature extensions. [asmjit/ujit/unicompiler.h:39-87]()

#### Natural Language to Code Entity: X86 Instruction Table Generation
```mermaid
graph LR
    subgraph "Natural Language Space"
    JSON_DB["Instruction JSON Database"]
    TableGen_Script["Table Generation Logic"]
    CPP_Tables["C++ Static Tables"]
    end

    subgraph "Code Entity Space"
    ISA_JSON["db/isa_x86.json"]
    JS_Logic["tools/tablegen-x86.js"]
    InstDB["asmjit/x86/x86instdb.cpp"]
    end

    JSON_DB -.-> ISA_JSON
    TableGen_Script -.-> JS_Logic
    CPP_Tables -.-> InstDB

    ISA_JSON -- "Read by" --> JS_Logic
    JS_Logic -- "Generates" --> InstDB
```
**Sources:** [tools/tablegen-x86.js:33-40](), [db/isa_x86.json:1-36](), [asmjit/ujit/unicompiler.h:39-87]()

---

### AArch64-Specific Jargon

*   **LogicalImm**: An encoded immediate value used in AArch64 logical instructions (AND, ORR). [db/isa_aarch64.json:33-38]()
*   **ShiftImm**: An immediate used for bitwise shifts (LSL, LSR, ASR) within an instruction. [db/isa_aarch64.json:31-36]()
*   **SizeOp**: A helper structure in the AArch64 assembler used to encode the `Q`, `Size`, and `Scalar` fields in SIMD opcodes. [asmjit/arm/a64assembler.cpp:76-135]()

**Sources:** [db/isa_aarch64.json:31-38](), [asmjit/arm/a64assembler.cpp:76-135]()

---

### Build and Configuration Terms

*   **ASMJIT_EMBED**: A CMake option to include AsmJit directly as source code in another project without creating a separate library file. [CMakeLists.txt:11-15]()
*   **ASMJIT_STATIC**: Builds AsmJit as a static library. [CMakeLists.txt:65-65]()
*   **ABI Namespace**: An inline namespace (e.g., `asmjit::v0`) used to prevent linking incompatible versions of the library. [CONTRIBUTING.md:84-85]()
*   **Sanitizers**: Tools like ASan (Address), MSan (Memory), and UBSan (Undefined Behavior) used in CI to detect memory and logic errors. [asmjit/core/api-config.h](), [.github/workflows/build.yml:39-41]()

### Testing Infrastructure

| Tool | Purpose | File |
| :--- | :--- | :--- |
| **asmjit_test_runner** | The primary unit testing executable. | [.github/workflows/build-config.json:15-15]() |
| **asmjit_test_instinfo** | Validates instruction database queries and properties. | [.github/workflows/build-config.json:22-22]() |
| **asmjit_bench_codegen** | Measures the performance of code generation. | [.github/workflows/build-config.json:24-24]() |

**Sources:** [CMakeLists.txt:64-75](), [CONTRIBUTING.md:84-85](), [.github/workflows/build.yml:39-41](), [.github/workflows/build-config.json:15-24]()