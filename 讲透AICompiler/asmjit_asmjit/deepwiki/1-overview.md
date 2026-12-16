<!-- source: DeepWiki mcp.deepwiki.com · repo asmjit/asmjit · page 1 Overview · fetched 2026-11-17 -->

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

