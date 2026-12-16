<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 4 Tools and Components · fetched 2026-11-16 -->

# Tools and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/BC/Callback.cpp](mcsema/BC/Callback.cpp)
- [mcsema/BC/External.cpp](mcsema/BC/External.cpp)
- [mcsema/BC/Function.cpp](mcsema/BC/Function.cpp)
- [mcsema/BC/Instruction.cpp](mcsema/BC/Instruction.cpp)
- [mcsema/BC/Instruction.h](mcsema/BC/Instruction.h)
- [mcsema/BC/Lift.cpp](mcsema/BC/Lift.cpp)
- [mcsema/BC/Optimize.cpp](mcsema/BC/Optimize.cpp)
- [mcsema/BC/Segment.cpp](mcsema/BC/Segment.cpp)
- [mcsema/BC/Util.cpp](mcsema/BC/Util.cpp)
- [mcsema/BC/Util.h](mcsema/BC/Util.h)
- [mcsema/CFG/CFG.cpp](mcsema/CFG/CFG.cpp)
- [mcsema/CFG/CFG.h](mcsema/CFG/CFG.h)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)
- [tools/mcsema_lift/Lift.cpp](tools/mcsema_lift/Lift.cpp)

</details>



This document provides an overview of McSema's main tools and their relationships within the binary lifting framework. It covers the core executables, supporting libraries, and integration components that enable the two-phase lifting process from native binaries to LLVM bitcode.

For detailed information about the lifting process itself, see [Architecture](#3). For build and development workflows, see [Development and Building](#5).

## Overview

McSema consists of two primary tools that implement the two-phase lifting approach: `mcsema-disass` for control flow recovery and `mcsema-lift` for instruction translation. These tools are supported by runtime libraries, ABI integration components, and external tool integrations.

```mermaid
graph TB
    subgraph "Phase 1: Control Flow Recovery"
        A["mcsema-disass"]
        B["IDA Pro / Binary Ninja"]
        C["CFG.proto"]
    end
    
    subgraph "Phase 2: Instruction Translation" 
        D["mcsema-lift-X.Y"]
        E["remill Library"]
        F["anvill Library"]
        G["LLVM Bitcode"]
    end
    
    subgraph "Supporting Components"
        H["Runtime Libraries"]
        I["ABI Libraries"] 
        J["Docker Integration"]
        K["CI/CD Pipeline"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    
    H --> D
    I --> D
    J --> A
    J --> D
    K --> J
```

**Tool Architecture Overview**

Sources: [README.md:1-16](), [CMakeLists.txt:22-130]()

## Core Tools

### mcsema-disass (Control Flow Recovery)

The `mcsema-disass` tool is a Python-based frontend that orchestrates control flow graph extraction from native binaries using external disassemblers. It produces structured CFG data in Protocol Buffers format.

```mermaid
graph LR
    subgraph "mcsema-disass Components"
        A["__main__.py"]
        B["get_cfg.py"] 
        C["flow.py"]
        D["refs.py"]
        E["segment.py"]
        F["table.py"]
    end
    
    subgraph "External Disassemblers"
        G["IDA Pro"]
        H["Binary Ninja"]
        I["DynInst"]
    end
    
    subgraph "Output"
        J["CFG.proto"]
        K["CFG_pb2.py"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    
    B --> G
    B --> H
    B --> I
    
    C --> J
    D --> J
    E --> J
    F --> J
    J --> K
```

**mcsema-disass Tool Architecture**

Key components include:
- **`tools/mcsema_disass/__main__.py`** - Main entry point and command-line interface
- **`tools/mcsema_disass/ida7/get_cfg.py`** - Core CFG extraction logic  
- **`tools/mcsema_disass/ida7/flow.py`** - Control flow analysis
- **`tools/mcsema_disass/ida7/refs.py`** - Cross-reference resolution
- **`tools/mcsema_disass/ida7/segment.py`** - Memory segment handling

The tool integrates with external disassemblers through plugin interfaces and generates `CFG.proto` files containing structured representations of the binary's control flow, data segments, and cross-references.

Sources: [CMakeLists.txt:156-191](), [tools/mcsema_disass/]()

### mcsema-lift (Instruction Translation)

The `mcsema-lift` tool converts CFG protocol buffer files into LLVM bitcode. It is implemented in C++ and integrates tightly with the Remill and Anvill libraries for instruction semantics and function recovery.

```mermaid
graph TB
    subgraph "mcsema-lift Core"
        A["tools/mcsema_lift/Lift.cpp"]
        B["mcsema/BC/Lift.cpp"]
        C["mcsema/BC/Function.cpp"]
        D["mcsema/BC/Instruction.cpp"]
        E["mcsema/CFG/CFG.cpp"]
    end
    
    subgraph "External Libraries"
        F["remill::InstructionLifter"]
        G["anvill::FunctionDecl"]
        H["llvm::Module"]
    end
    
    subgraph "Supporting Modules"
        I["mcsema/BC/Segment.cpp"]
        J["mcsema/BC/Callback.cpp"]
        K["mcsema/BC/External.cpp"]
        L["mcsema/BC/Optimize.cpp"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    C --> F
    D --> F
    E --> G
    B --> H
    
    B --> I
    B --> J
    B --> K
    B --> L
```

**mcsema-lift Internal Architecture**

Key lifting components:
- **`LiftFuncIntoModule`** - Main function lifting entry point
- **`InstructionLifter::LiftIntoBlock`** - Per-instruction translation
- **`TranslationContext`** - Maintains lifting state and cross-references
- **`GetOrCreateNativeToLiftedCallback`** - Creates transition functions

The tool processes CFG files through several phases:
1. **Module initialization** - Sets up LLVM context and target architecture
2. **Segment lifting** - Converts data segments to global variables  
3. **Function lifting** - Translates each function's basic blocks and instructions
4. **Optimization** - Applies McSema-specific and LLVM optimizations

Sources: [tools/mcsema_lift/Lift.cpp:1-579](), [mcsema/BC/Function.cpp:1-100](), [mcsema/BC/Lift.cpp:1-250]()

## Supporting Components

### Runtime System

McSema generates architecture-specific runtime libraries that handle transitions between native and lifted code execution contexts. These runtimes are essential for creating executable binaries from lifted bitcode.

The runtime generation system consists of:
- **Runtime generators** - C++ programs that emit assembly code for specific platforms
- **Generated runtimes** - Architecture-specific assembly implementing state marshaling
- **Transition functions** - Handle native ↔ lifted code boundaries

```mermaid
graph LR
    subgraph "Runtime Generators"
        A["print_ELF_64_linux.cpp"]
        B["print_ELF_32_linux.cpp"] 
        C["print_PE_64_windows.cpp"]
        D["print_PE_32_windows.cpp"]
    end
    
    subgraph "Generated Assembly"
        E["runtime_64.S"]
        F["runtime_32.S"]
        G["runtime_64.asm"] 
        H["runtime_32.asm"]
    end
    
    subgraph "Runtime Functions"
        I["__mcsema_attach_call"]
        J["__mcsema_detach_ret"]
        K["__remill_function_call"]
        L["__mcsema_get_reg_state"]
    end
    
    A --> E
    B --> F
    C --> G  
    D --> H
    
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
    I --> L
```

**Runtime Generation and Functions**

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:1-200](), [mcsema/BC/Callback.cpp:90-262]()

### ABI Libraries  

ABI libraries provide type information and function signatures for external library calls. The system supports automatic loading of architecture-specific ABI definitions.

Key features:
- **Automatic library discovery** - Searches standard installation paths
- **Architecture-specific variants** - Separate libraries for x86, amd64, ARM64
- **Function signature preservation** - Maintains calling conventions and return types
- **Variadic function handling** - Special support for printf-style functions

Sources: [tools/mcsema_lift/Lift.cpp:144-341](), [mcsema/OS/Linux/generate_abi_wrapper.py:1-500]()

### External Integrations

#### Docker Integration

McSema provides containerized environments for consistent cross-platform building and execution:

- **Multi-stage builds** - Separate build and runtime environments
- **Architecture support** - Builds for amd64 and ARM64
- **Version management** - LLVM version-specific containers
- **Volume mounting** - Local development integration

#### CI/CD Pipeline

The continuous integration system ensures code quality across multiple configurations:

- **Matrix builds** - Tests multiple LLVM versions and Ubuntu releases  
- **Cross-platform support** - Linux and macOS build validation
- **Smoke testing** - Basic functionality verification
- **Automated testing** - Integration with test suite generator

Sources: [Dockerfile:1-105](), [.github/workflows/vcpkg_ci.yml:1-119]()

## Tool Interaction Flow

The complete McSema workflow involves coordination between multiple tools and components:

```mermaid
sequenceDiagram
    participant User
    participant mcsema_disass as "mcsema-disass"
    participant IDA as "IDA Pro"
    participant CFG as "CFG.proto"
    participant mcsema_lift as "mcsema-lift"
    participant Remill
    participant Anvill
    participant Bitcode as "LLVM Bitcode"
    
    User->>mcsema_disass: Execute with binary
    mcsema_disass->>IDA: Launch with plugin
    IDA->>mcsema_disass: Return CFG data
    mcsema_disass->>CFG: Serialize to protobuf
    
    User->>mcsema_lift: Execute with CFG
    mcsema_lift->>CFG: Parse protobuf
    mcsema_lift->>Remill: Request instruction semantics
    mcsema_lift->>Anvill: Request function types
    Remill->>mcsema_lift: Return LLVM IR
    Anvill->>mcsema_lift: Return type info
    mcsema_lift->>Bitcode: Generate final module
```

**Complete McSema Tool Workflow**

This sequence demonstrates how the tools coordinate to transform a native binary through control flow recovery, instruction translation, and bitcode generation phases.

Sources: [README.md:10-15](), [mcsema/CFG/CFG.cpp:449-561](), [mcsema/BC/Function.cpp:473-529]()

---

