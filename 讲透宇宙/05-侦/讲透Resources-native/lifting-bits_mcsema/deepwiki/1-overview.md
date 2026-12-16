<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [docs/CommonErrors.md](docs/CommonErrors.md)
- [docs/DebuggingTips.md](docs/DebuggingTips.md)
- [docs/LifeOfAnInstruction.md](docs/LifeOfAnInstruction.md)
- [docs/Limitations.md](docs/Limitations.md)
- [docs/McSemaWalkthrough.md](docs/McSemaWalkthrough.md)
- [docs/NavigatingTheCode.md](docs/NavigatingTheCode.md)
- [docs/UsingLibFuzzer.md](docs/UsingLibFuzzer.md)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This document provides a high-level introduction to McSema, its purpose as a binary lifting framework, and key capabilities. McSema translates native executable binaries into LLVM bitcode, enabling static analysis, symbolic execution, fuzzing, and binary recompilation on programs without access to source code.

For detailed information about installation and basic usage, see [Getting Started](#2). For deep architectural details, see [Architecture](#3). For comprehensive tool documentation, see [Tools and Components](#4).

## What is McSema?

McSema is an executable lifter that translates native machine code to LLVM bitcode through a two-phase process: control flow recovery and instruction translation. The resulting LLVM bitcode can be analyzed with LLVM-based tools like KLEE, libFuzzer, or recompiled back into working executables.

### Core Workflow

```mermaid
graph LR
    A["Native Binary<br/>(ELF/PE/Mach-O)"] --> B["mcsema-disass<br/>Control Flow Recovery"]
    B --> C["CFG.proto<br/>Control Flow Graph"]
    C --> D["mcsema-lift<br/>Instruction Translation"]
    D --> E["LLVM Bitcode<br/>(.bc file)"]
    E --> F["Analysis Tools<br/>(KLEE, libFuzzer)"]
    E --> G["Recompiled Binary<br/>(executable)"]
```

**McSema Two-Phase Lifting Process**

Sources: [README.md:8-14](), [docs/NavigatingTheCode.md:5-9]()

### Supported Platforms and Architectures

McSema supports lifting binaries across multiple architectures and operating systems:

| Architecture | 32-bit | 64-bit | Operating Systems |
|--------------|--------|---------|-------------------|
| x86/x86-64   | ✓      | ✓       | Linux, Windows    |
| AArch64      | -      | ✓       | Linux, macOS      |
| SPARC        | ✓      | ✓       | Linux             |

McSema provides cross-platform lifting capabilities - you can lift Linux binaries on Windows and vice versa.

Sources: [README.md:26-32](), [Dockerfile:26-50]()

## Key Components and Data Flow

### Primary Tools

```mermaid
graph TB
    subgraph "Control Flow Recovery"
        A["mcsema-disass<br/>Python Frontend"] --> B["IDA Pro / Binary Ninja<br/>External Disassemblers"]
        B --> C["CFG.proto<br/>Structured Control Flow"]
    end
    
    subgraph "Instruction Translation"
        C --> D["mcsema-lift-X.Y<br/>C++ Lifter"]
        D --> E["remill Library<br/>Instruction Semantics"]
        D --> F["anvill Library<br/>Function Recovery"]
        E --> G["LLVM Bitcode<br/>(.bc files)"]
        F --> G
    end
    
    subgraph "Runtime Support"
        G --> H["Runtime Libraries<br/>(mcsema_rt64)"]
        G --> I["ABI Libraries<br/>(External Function Wrappers)"]
        H --> J["Executable Binary"]
        I --> J
    end
```

**McSema Component Architecture**

Sources: [mcsema/BC/Lift.cpp:90-120](), [CMakeLists.txt:106-129](), [tools/mcsema_lift/Lift.cpp]()

### Data Models and Key Structures

The lifting process operates on several key data structures:

#### CFG Protocol Buffer Format
- `Module`: Top-level container with functions and segments
- `Function`: Contains basic blocks and instructions 
- `Block`: Sequence of instructions with control flow
- `Instruction`: Raw bytes and metadata for each instruction
- `Segment`: Data sections and global variables
- `ExternalFunction`/`ExternalVariable`: References to external symbols

#### Runtime State Management
- `State` structure: Emulates CPU registers and flags
- `Memory` intrinsics: Handle memory operations (`__remill_read_memory`, `__remill_write_memory`)
- Transition functions: (`__mcsema_attach_call`, `__mcsema_detach_ret`)

Sources: [mcsema/CFG/CFG.proto](), [docs/NavigatingTheCode.md:62-68](), [mcsema/Arch/X86/Runtime]()

## Instruction Translation Process

### Lifting Functions and Basic Blocks

```mermaid
graph TD
    A["CFG Function"] --> B["LiftFuncIntoModule"]
    B --> C["Create LLVM Function"]
    C --> D["Process Basic Blocks"]
    D --> E["InstructionLifter"]
    E --> F["remill Semantics"]
    F --> G["LLVM IR Instructions"]
    G --> H["Register State Updates"]
    G --> I["Memory Operations"]
    G --> J["Control Flow Transfers"]
```

**Instruction Lifting Pipeline**

The core lifting logic in `LiftCodeIntoModule` follows this sequence:
1. `DeclareExternals()` - Declare external function signatures
2. `DeclareLiftedFunctions()` - Create LLVM function stubs  
3. `AddDataSegments()` - Lift data sections as global variables
4. `DefineLiftedFunctions()` - Populate functions with lifted instructions
5. `ExportFunctions()` - Create entry point wrappers
6. `OptimizeModule()` - Apply LLVM optimization passes

Sources: [mcsema/BC/Lift.cpp:93-119](), [mcsema/BC/Function.cpp](), [mcsema/BC/Instruction.cpp]()

### Runtime Integration

McSema generates architecture-specific runtime code to handle transitions between lifted and native code:

```mermaid
graph LR
    A["Lifted Code<br/>(LLVM IR)"] --> B["__mcsema_detach_call<br/>Lifted→Native"]
    B --> C["Native Library Code<br/>(libc, etc.)"]
    C --> D["__mcsema_attach_ret<br/>Native→Lifted"]
    D --> E["Lifted Code<br/>(Continued)"]
    
    F["State Structure<br/>Register Marshaling"] --> B
    F --> D
```

**Native/Lifted Code Transitions**

The runtime system includes:
- Assembly stubs for register state marshaling
- Hypercalls for complex instruction modeling (`__remill_sync_hyper_call`)
- ABI libraries for external function compatibility

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:40-136](), [docs/DebuggingTips.md:414-417]()

## Use Cases and Capabilities

### Binary Analysis and Transformation
- **Static Analysis**: Apply LLVM analysis passes to lifted bitcode
- **Symbolic Execution**: Use KLEE on binaries without source code  
- **Coverage-Guided Fuzzing**: Apply libFuzzer to lifted binaries
- **Binary Hardening**: Insert security checks and recompile
- **Reverse Engineering**: Analyze obfuscated or legacy binaries

### Research and Security Applications
- **Vulnerability Discovery**: Find bugs in closed-source software
- **Malware Analysis**: Analyze behavior without executing natively  
- **Program Verification**: Formally verify binary behavior
- **Cross-Architecture Analysis**: Analyze ARM binaries on x86 systems

Sources: [README.md:34-47](), [docs/UsingLibFuzzer.md:1-11](), [examples/Maze/README.md]()

## Development and Testing Infrastructure

McSema includes comprehensive development tooling:

### Build System
- CMake-based build with vcpkg dependency management
- Docker containerization for reproducible builds
- CI/CD pipeline with GitHub Actions
- Multi-LLVM version support (9, 10, 11)

### Testing Framework  
- Automated test suite generation
- Cross-architecture test execution
- Integration tests with prebuilt CFG files
- Debugging tools and tracing capabilities

Sources: [CMakeLists.txt:16-276](), [Dockerfile:16-105](), [.github/workflows/vcpkg_ci.yml:11-119]()

---

