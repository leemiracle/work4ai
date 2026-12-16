<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcsema/Arch/Arch.cpp](mcsema/Arch/Arch.cpp)
- [mcsema/Arch/Arch.h](mcsema/Arch/Arch.h)
- [mcsema/BC/Callback.cpp](mcsema/BC/Callback.cpp)
- [mcsema/BC/External.cpp](mcsema/BC/External.cpp)
- [mcsema/BC/Function.cpp](mcsema/BC/Function.cpp)
- [mcsema/BC/Instruction.cpp](mcsema/BC/Instruction.cpp)
- [mcsema/BC/Instruction.h](mcsema/BC/Instruction.h)
- [mcsema/BC/Lift.cpp](mcsema/BC/Lift.cpp)
- [mcsema/BC/Lift.h](mcsema/BC/Lift.h)
- [mcsema/BC/Optimize.cpp](mcsema/BC/Optimize.cpp)
- [mcsema/BC/Segment.cpp](mcsema/BC/Segment.cpp)
- [mcsema/BC/Util.cpp](mcsema/BC/Util.cpp)
- [mcsema/BC/Util.h](mcsema/BC/Util.h)
- [mcsema/CFG/CFG.cpp](mcsema/CFG/CFG.cpp)
- [mcsema/CFG/CFG.h](mcsema/CFG/CFG.h)
- [mcsema/CFG/CFG.proto](mcsema/CFG/CFG.proto)
- [tools/mcsema_disass/defs/linux.txt](tools/mcsema_disass/defs/linux.txt)
- [tools/mcsema_lift/Lift.cpp](tools/mcsema_lift/Lift.cpp)

</details>



This document provides a comprehensive overview of McSema's internal architecture, design principles, and core systems. It covers the two-phase lifting process, data models, runtime components, and integration points that transform native binaries into LLVM bitcode.

For information about installation and basic usage, see [Getting Started](#2). For detailed documentation of individual tools, see [Tools and Components](#4).

## High-Level Architecture Overview

McSema implements a **two-phase binary lifting architecture** that transforms native executables into analyzable LLVM bitcode through control flow recovery and instruction translation phases.

```mermaid
graph TB
    subgraph "Phase 1: Control Flow Recovery"
        A[Native Binary] --> B[mcsema-disass]
        B --> C[External Disassemblers]
        C --> D[CFG.proto]
    end
    
    subgraph "Phase 2: Instruction Translation" 
        D --> E[mcsema-lift]
        E --> F[remill::InstructionLifter]
        E --> G[TranslationContext]
        F --> H[LLVM Bitcode]
        G --> H
    end
    
    subgraph "Core Data Structures"
        I[NativeModule]
        J[NativeFunction] 
        K[NativeSegment]
        L[NativeInstruction]
    end
    
    subgraph "Runtime System"
        M[__mcsema_attach_call]
        N[__mcsema_detach_ret]
        O[State Structure]
    end
    
    D --> I
    I --> J
    I --> K
    I --> L
    E --> M
    E --> N
    E --> O
```

**McSema Two-Phase Lifting Architecture**

The architecture separates **structural analysis** from **semantic translation**, enabling modularity and supporting multiple disassemblers while maintaining consistent LLVM output.

Sources: [mcsema/BC/Lift.cpp:1-100](), [tools/mcsema_lift/Lift.cpp:1-100](), [mcsema/CFG/CFG.h:1-100]()

## Core Components and Data Models

### CFG Data Model

McSema uses a **protobuf-based CFG representation** as the intermediate format between control flow recovery and instruction translation phases.

```mermaid
graph LR
    subgraph "CFG.proto Schema"
        A[Module] --> B[Function]
        A --> C[Segment] 
        A --> D[ExternalFunction]
        A --> E[ExternalVariable]
        B --> F[Block]
        F --> G[Instruction]
        G --> H[CodeReference]
        C --> I[Variable]
    end
    
    subgraph "Native Data Structures"
        J[NativeModule] --> K[NativeFunction]
        J --> L[NativeSegment]
        J --> M[NativeExternalFunction]
        J --> N[NativeVariable]
        K --> O[NativeBlock]
        O --> P[NativeInstruction]
        P --> Q[NativeInstructionXref]
    end
    
    A --> J
    B --> K
    C --> L
    D --> M
    E --> N
    F --> O
    G --> P
    H --> Q
```

**CFG Data Model and Native Structure Mapping**

The `NativeModule` class serves as the **central repository** for all binary artifacts, providing lookup methods and managing cross-references between functions, variables, and segments.

Sources: [mcsema/CFG/CFG.h:220-350](), [mcsema/CFG/CFG.cpp:449-600](), [mcsema/CFG/CFG.proto:1-200]()

### Instruction Translation Pipeline

The instruction translation process uses a **specialized lifter** that extends Remill's capabilities with cross-reference resolution and McSema-specific transformations.

```mermaid
graph TB
    subgraph "Translation Context"
        A[TranslationContext] --> B[cfg_module]
        A --> C[cfg_func]
        A --> D[cfg_block] 
        A --> E[cfg_inst]
        A --> F[lifted_func]
        A --> G[ea_to_block]
    end
    
    subgraph "Instruction Lifting"
        H[InstructionLifter] --> I[LiftIntoBlock]
        I --> J[LiftImmediateOperand]
        I --> K[LiftAddressOperand]
        J --> L[GetAddress]
        K --> L
    end
    
    subgraph "Cross-Reference Resolution"
        M[NativeInstructionXref] --> N[target_ea]
        M --> O[mask]
        L --> P[LiftXrefInCode]
        L --> Q[LiftXrefInData]
    end
    
    A --> H
    E --> M
    P --> R[llvm::Constant]
    Q --> R
```

**Instruction Translation and Cross-Reference Resolution**

The `InstructionLifter` class extends `remill::InstructionLifter` to handle **McSema-specific cross-references**, resolving immediate operands, memory operands, and displacement operands to their target entities.

Sources: [mcsema/BC/Instruction.cpp:110-230](), [mcsema/BC/Instruction.h:42-82](), [mcsema/BC/Lift.h:47-71]()

## Function Lifting and State Management

### Function Lifting Architecture

McSema implements a **comprehensive function lifting system** that handles control flow, exception handling, and state transitions between native and lifted code.

```mermaid
graph TB
    subgraph "Function Lifting Process"
        A[LiftFuncIntoModule] --> B[CreateFunction]
        B --> C[LiftBlocks]
        C --> D[LiftInstructions]
        D --> E[HandleControlFlow]
    end
    
    subgraph "Control Flow Handling"
        F[LiftDirectJump] --> G[GetOrCreateBlock]
        H[LiftIndirectJump] --> I[CreateSwitch]
        I --> J[DevirtualizeIndirectFlow]
        K[LiftFunctionCall] --> L[FindFunction]
    end
    
    subgraph "State Management"
        M[TranslationContext] --> N[state_ptr]
        M --> O[stack_ptr_var]
        M --> P[frame_ptr_var]
        N --> Q[LoadStatePointer]
        N --> R[LoadMemoryPointer]
    end
    
    A --> F
    A --> H 
    A --> K
    C --> M
```

**Function Lifting and Control Flow Management**

The lifting process maintains a `TranslationContext` that tracks **basic block mappings**, **preserved registers**, and **exception handling information** throughout the translation.

Sources: [mcsema/BC/Function.cpp:568-800](), [mcsema/BC/Function.cpp:1000-1200](), [mcsema/BC/Lift.h:47-71]()

### Callback System and Native-Lifted Transitions

McSema implements a **sophisticated callback system** to enable seamless transitions between native and lifted code execution contexts.

```mermaid
graph LR
    subgraph "Native-to-Lifted Callbacks"
        A[ImplementNativeToLiftedCallback] --> B[GetAttachCallFunc]
        A --> C[InlineAssembly]
        C --> D[__mcsema_attach_call]
    end
    
    subgraph "Explicit Args Entry Points"
        E[ImplementExplicitArgsEntryPoint] --> F[CreateVerifyRegState]
        F --> G[InitialStackPointerValue]
        F --> H[InitialThreadLocalStorage]
    end
    
    subgraph "State Initialization"
        I[GetVerifyRegState] --> J[__mcsema_init_reg_state]
        J --> K[GetOrCreateMcSemaInitializer]
        L[__mcsema_early_init] --> M[LazyInitXRef]
    end
    
    B --> D
    E --> I
    K --> L
```

**Callback System and State Initialization**

The callback system generates **architecture-specific inline assembly** that marshals native register state into the lifted code's `State` structure, enabling transparent execution of lifted functions.

Sources: [mcsema/BC/Callback.cpp:90-262](), [mcsema/BC/Callback.cpp:453-640](), [mcsema/BC/Segment.cpp:271-332]()

## Data Segment Management and Cross-References

### Segment Lifting and Memory Layout

McSema reconstructs **data segments** with proper cross-reference resolution and memory layout preservation for compatibility with the original binary.

```mermaid
graph TB
    subgraph "Segment Structure"
        A[NativeSegment] --> B[entries]
        B --> C[NativeXref]
        B --> D[NativeBlob]
        C --> E[target_ea]
        C --> F[fixup_kind]
        D --> G[data_bytes]
    end
    
    subgraph "LLVM Representation"
        H[GetSegmentType] --> I[llvm::StructType]
        I --> J[byte_arrays]
        I --> K[cross_references]
        L[FillDataSegment] --> M[llvm::ConstantStruct]
    end
    
    subgraph "Cross-Reference Resolution"
        N[LazyInitXRef] --> O[__mcsema_constructor]
        P[LiftXrefInData] --> Q[llvm::GlobalAlias]
        R[GetAddress] --> S[variable_address]
        R --> T[function_address]
    end
    
    A --> H
    H --> L
    C --> N
    C --> P
    C --> R
```

**Segment Management and Cross-Reference Architecture**

The segment system uses **packed LLVM struct types** to represent data layout while supporting both **immediate cross-reference embedding** and **lazy runtime initialization** for external references.

Sources: [mcsema/BC/Segment.cpp:86-460](), [mcsema/BC/Segment.cpp:271-332](), [mcsema/BC/Util.cpp:64-124]()

## Platform Support and Runtime Generation

### Multi-Platform Runtime Architecture

McSema supports **multiple architectures and operating systems** through generated runtime code that handles platform-specific calling conventions and state marshaling.

```mermaid
graph TB
    subgraph "Supported Platforms"
        A[x86_32] --> D[print_ELF_32_linux]
        B[x86_64] --> E[print_ELF_64_linux] 
        C[AArch64] --> F[print_ELF_64_linux]
        A --> G[print_PE_32_windows]
        B --> H[print_PE_64_windows]
    end
    
    subgraph "Generated Runtime"
        D --> I[runtime_32.S]
        E --> J[runtime_64.S]
        G --> K[runtime_32.asm]
        H --> L[runtime_64.asm]
    end
    
    subgraph "Runtime Functions"
        M[__mcsema_attach_call] --> N[register_marshaling]
        O[__mcsema_detach_ret] --> P[return_value_handling]
        Q[__remill_function_call] --> R[external_function_calls]
    end
    
    I --> M
    J --> M
    K --> M
    L --> M
    M --> O
    M --> Q
```

**Multi-Platform Runtime Support Architecture**

The runtime generation system produces **architecture and OS-specific assembly code** that implements the low-level state transitions required for native-lifted code interoperability.

Sources: [mcsema/Arch/Arch.cpp:54-72](), [mcsema/BC/Callback.cpp:318-449](), [tools/mcsema_lift/Lift.cpp:560-700]()

### Integration with External Tools

McSema integrates with the **LLVM ecosystem** and external analysis tools through a modular architecture that supports various disassemblers and analysis frameworks.

```mermaid
graph LR
    subgraph "Disassembler Integration"
        A[IDA Pro] --> D[mcsema-disass]
        B[Binary Ninja] --> D
        C[DynInst] --> D
    end
    
    subgraph "LLVM Integration"
        E[remill::Arch] --> F[instruction_semantics]
        G[anvill::FunctionDecl] --> H[abi_specifications]
        I[llvm::Module] --> J[bitcode_generation]
    end
    
    subgraph "Analysis Tools"
        K[KLEE] --> L[symbolic_execution]
        M[libFuzzer] --> N[coverage_fuzzing]
        O[GDB] --> P[debugging_support]
    end
    
    D --> I
    F --> I
    H --> I
    I --> K
    I --> M
    I --> O
```

**External Tool Integration Architecture**

The integration architecture maintains **clean separation** between control flow recovery, instruction translation, and analysis phases, enabling modular replacement of components while preserving compatibility.

Sources: [tools/mcsema_lift/Lift.cpp:144-341](), [mcsema/BC/External.cpp:1-100](), [mcsema/BC/Optimize.cpp:1-100]()

---

