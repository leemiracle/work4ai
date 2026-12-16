<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)
- [setup.py](setup.py)

</details>



This document provides a high-level introduction to Anvill, its purpose, architecture, and core workflow. For detailed information about specific subsystems, see the System Architecture ([#2](#2)), Python Frontend ([#5](#5)), and C++ Backend ([#6](#6)) pages.

## Purpose and Scope

Anvill is a specification-based binary decompilation framework that lifts machine code to LLVM IR (Intermediate Representation). The primary goal is to produce "high quality bitcode" that is similar in form to what the Clang compiler would generate from semantically equivalent C source code. This lifted IR can then be further decompiled to C using tools like [Rellic](https://github.com/lifting-bits/rellic).

Anvill follows a two-layer architecture: a Python frontend for specification generation and platform integration, and a C++ backend for lifting and optimization. The system is designed to be specification-driven, meaning it relies on extracted metadata about functions, types, variables, and memory layouts rather than performing complex binary analysis itself.

**Sources:** [README.md:1-11](), [setup.py:19-20]()

## What is Anvill?

Anvill implements machine code lifting primitives built on top of [Remill](https://github.com/lifting-bits/remill), a library that provides instruction semantics for various architectures. Unlike traditional decompilers that attempt to infer program structure through analysis, Anvill operates on specifications—structured metadata describing functions, types, calling conventions, and program layout extracted by external tools.

The name "Anvill" reflects its purpose: forging raw binary code into structured LLVM IR through the application of specifications, much as a blacksmith shapes metal on an anvil.

**Key Capabilities:**
- Lifts x86, x86-64, ARM, and AArch64 binaries to LLVM IR
- Integrates with Binary Ninja, IDA Pro, and Ghidra for specification generation
- Supports multiple calling conventions (cdecl, stdcall, fastcall, System V ABI, AAPCS)
- Performs stack frame recovery and optimization
- Outputs LLVM bitcode (.bc) and textual IR (.ll)

**Sources:** [README.md:1-11](), [README.md:18-21]()

## Core Architecture

Anvill's architecture separates concerns between specification generation (Python) and code lifting (C++), communicating through a JSON/Protobuf serialization boundary.

```mermaid
graph TB
    subgraph "External Tools"
        BINJA["Binary Ninja"]
        IDA["IDA Pro"]
        GHIDRA["Ghidra + irene3"]
    end
    
    subgraph "Python Layer (Specification Generation)"
        SPEC_GEN["Specification<br/>python/anvill/program.py"]
        FUNC["Function<br/>python/anvill/function.py"]
        VAR["Variable<br/>python/anvill/var.py"]
        TYPE["Type<br/>python/anvill/type.py"]
        ARCH["Arch<br/>python/anvill/arch.py"]
    end
    
    subgraph "Serialization Boundary"
        JSON["JSON/Protobuf<br/>Specification Format"]
    end
    
    subgraph "C++ Backend (Lifting & Optimization)"
        SPEC_PARSER["Specification Parser<br/>lib/Specification.cpp"]
        PROVIDERS["Provider System<br/>TypeProvider<br/>MemoryProvider<br/>ControlFlowProvider"]
        LIFTERS["Lifting System<br/>EntityLifter<br/>FunctionLifter<br/>ValueLifter"]
        OPTIMIZE["OptimizeModule<br/>lib/Optimize.cpp"]
    end
    
    subgraph "Output"
        LLVM_IR["LLVM IR (.ll)<br/>LLVM Bitcode (.bc)"]
    end
    
    BINJA --> SPEC_GEN
    IDA --> SPEC_GEN
    GHIDRA --> SPEC_GEN
    
    SPEC_GEN --> FUNC
    SPEC_GEN --> VAR
    FUNC --> TYPE
    FUNC --> ARCH
    VAR --> TYPE
    
    SPEC_GEN --> JSON
    
    JSON --> SPEC_PARSER
    SPEC_PARSER --> PROVIDERS
    PROVIDERS --> LIFTERS
    LIFTERS --> OPTIMIZE
    OPTIMIZE --> LLVM_IR
```

**Sources:** [README.md:1-11](), [setup.py:26-34]()

## Technology Stack

Anvill builds upon several key technologies and libraries:

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Instruction Semantics** | Remill | Latest | Provides instruction lifting semantics for multiple architectures |
| **IR Generation** | LLVM | 14, 15 | Generates and optimizes intermediate representation |
| **Type Information** | C++ std::unordered_map | C++17 | Manages type dictionary and declarations |
| **Specification Format** | JSON/Protobuf | - | Serializes metadata between Python and C++ |
| **Build System** | CMake + vcpkg | 3.19+ | Manages dependencies and builds |
| **Python Integration** | setuptools | 3.8+ | Packages Python frontend components |
| **Disassemblers** | Binary Ninja, IDA Pro, Ghidra | Various | External specification sources |

**Sources:** [CMakeLists.txt:25-34](), [README.md:35-42](), [Dockerfile:1-7]()

## End-to-End Workflow

The following diagram illustrates how a binary executable flows through Anvill's pipeline to produce optimized LLVM IR:

```mermaid
flowchart LR
    subgraph "Stage 1: Analysis"
        BIN["Binary Executable<br/>(ELF/PE/Mach-O)"]
        DISASM["Disassembler<br/>(BN/IDA/Ghidra)"]
        BIN --> DISASM
    end
    
    subgraph "Stage 2: Specification"
        PY_SPEC["python -m anvill<br/>Specification Generator"]
        SPEC_JSON["specification.json<br/>(Functions, Types,<br/>Variables, Memory)"]
        DISASM --> PY_SPEC
        PY_SPEC --> SPEC_JSON
    end
    
    subgraph "Stage 3: Lifting"
        DECOMPILE["anvill-decompile-spec"]
        RAW_IR["Raw LLVM IR<br/>(Remill semantics<br/>inlined)"]
        SPEC_JSON --> DECOMPILE
        DECOMPILE --> RAW_IR
    end
    
    subgraph "Stage 4: Optimization"
        OPT["OptimizeModule<br/>Custom + LLVM passes"]
        CLEAN_IR["Optimized IR<br/>(output.bc / output.ll)"]
        RAW_IR --> OPT
        OPT --> CLEAN_IR
    end
```

**Workflow Steps:**

1. **Binary Analysis**: A reverse engineering tool (Binary Ninja, IDA Pro, or Ghidra) analyzes the binary to extract functions, types, variables, cross-references, and control flow information.

2. **Specification Generation**: The Python frontend (`python -m anvill` or platform-specific scripts) queries the disassembler's API and generates a JSON specification containing all extracted metadata.

3. **LLVM IR Lifting**: The C++ tool `anvill-decompile-spec` parses the specification and uses Remill to lift binary instructions to LLVM IR, building control flow graphs and resolving data references.

4. **Optimization**: The `OptimizeModule` pipeline applies custom Anvill passes (stack frame recovery, address-to-entity conversion) followed by standard LLVM optimizations (DCE, SROA, GVN) to produce clean, readable IR.

**Sources:** [README.md:1-11](), [Dockerfile:119]()

## Main Components

### Command-Line Tools

Anvill provides the following executable tools:

| Tool | Location | Purpose |
|------|----------|---------|
| `anvill-decompile-spec` | [bin/Decompile.cpp]() | Main decompilation tool that lifts specifications to LLVM IR |
| `python -m anvill` | [python/anvill/__main__.py]() | Python CLI for specification generation from Binary Ninja/IDA |

**Sources:** [Dockerfile:119](), [setup.py:26-34]()

### Python Modules

The Python layer is organized into several key modules:

```mermaid
graph TB
    subgraph "Core Abstractions"
        PROGRAM["anvill.program<br/>Specification class"]
        FUNCTION["anvill.function<br/>Function base class"]
        VARIABLE["anvill.var<br/>Variable base class"]
        TYPE_MOD["anvill.type<br/>Type hierarchy"]
        ARCH_MOD["anvill.arch<br/>Architecture support"]
    end
    
    subgraph "Platform Integrations"
        BINJA_MOD["anvill.binja<br/>BNFunction<br/>BNVariable<br/>BNProgram"]
        IDA_MOD["anvill.ida<br/>IDAFunction<br/>IDAVariable<br/>IDAProgram"]
    end
    
    subgraph "Supporting Modules"
        LOC["anvill.loc<br/>Location<br/>(registers/memory)"]
        MEM["anvill.mem<br/>Memory management"]
        EXC["anvill.exc<br/>Exception classes"]
    end
    
    PROGRAM --> FUNCTION
    PROGRAM --> VARIABLE
    FUNCTION --> TYPE_MOD
    FUNCTION --> LOC
    FUNCTION --> ARCH_MOD
    VARIABLE --> TYPE_MOD
    
    BINJA_MOD -.->|implements| FUNCTION
    BINJA_MOD -.->|implements| VARIABLE
    IDA_MOD -.->|implements| FUNCTION
    IDA_MOD -.->|implements| VARIABLE
```

**Sources:** [setup.py:26-34]()

### C++ Libraries

The C++ backend implements the core lifting and optimization logic:

```mermaid
graph TB
    subgraph "Specification Parsing"
        SPEC_CPP["lib/Specification.cpp<br/>DecodeFromPB()"]
        FUNC_DECL["FunctionDecl"]
        VAR_DECL["VariableDecl"]
        CALLABLE["CallableDecl"]
    end
    
    subgraph "Provider Architecture"
        TYPE_PROV["TypeProvider<br/>interface"]
        MEM_PROV["MemoryProvider<br/>interface"]
        CFG_PROV["ControlFlowProvider<br/>interface"]
    end
    
    subgraph "Lifting Engine"
        ENTITY_LIFT["EntityLifter<br/>Orchestrator"]
        FUNC_LIFT["FunctionLifter<br/>Instruction lifting"]
        VAL_LIFT["ValueLifter<br/>Data lifting"]
    end
    
    subgraph "Optimization"
        OPT_MODULE["OptimizeModule()<br/>lib/Optimize.cpp"]
        CUSTOM_PASSES["Custom Passes<br/>TransformRemillJumpIntrinsics<br/>RecoverBasicStackFrame<br/>ConvertAddressesToEntityUses"]
        LLVM_PASSES["LLVM Passes<br/>DCE, SROA, SimplifyCFG<br/>InstCombine, NewGVN"]
    end
    
    SPEC_CPP --> FUNC_DECL
    SPEC_CPP --> VAR_DECL
    FUNC_DECL --> CALLABLE
    
    SPEC_CPP --> TYPE_PROV
    SPEC_CPP --> MEM_PROV
    SPEC_CPP --> CFG_PROV
    
    TYPE_PROV --> ENTITY_LIFT
    MEM_PROV --> ENTITY_LIFT
    CFG_PROV --> ENTITY_LIFT
    
    ENTITY_LIFT --> FUNC_LIFT
    ENTITY_LIFT --> VAL_LIFT
    
    FUNC_LIFT --> OPT_MODULE
    VAL_LIFT --> OPT_MODULE
    OPT_MODULE --> CUSTOM_PASSES
    OPT_MODULE --> LLVM_PASSES
```

**Sources:** [CMakeLists.txt:69-74]()

## Supported Platforms

Anvill supports the following configurations:

### Operating Systems
- **Linux**: Ubuntu 20.04 (primary), Ubuntu 18.04 (legacy)
- **macOS**: macOS 11 (Big Sur) and later

### Architectures
- **Host**: x86-64 (amd64), ARM64 (aarch64)
- **Target**: x86 (32-bit), x86-64, ARM (32-bit), AArch64 (64-bit), SPARC (32/64-bit)

### LLVM Versions
- LLVM 14
- LLVM 15

### Build Requirements
| Requirement | Version |
|-------------|---------|
| CMake | 3.19+ |
| C++ Compiler | Clang 12.0+ |
| Python | 3.8+ |
| Ninja | Latest |

**Sources:** [README.md:27-42](), [.github/workflows/build.yml:53-58](), [Dockerfile:1-7]()

## Building and Installation

Anvill can be built from source or used via pre-built Docker images:

### Docker Usage (Quickest)
```bash
docker build . -t anvill-llvm15 \
  --build-arg LLVM_VERSION=15 \
  --build-arg UBUNTU_VERSION=20.04
```

### Local Build
```bash
# Clone with submodules
git clone --recursive https://github.com/lifting-bits/anvill
cd anvill

# Download dependencies
./scripts/build.sh --llvm-version 15

# Build and install
mkdir build && cd build
cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=<vcpkg-toolchain> \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  ..
cmake --build . --target install
```

For complete build instructions, see Getting Started ([#3](#3)).

**Sources:** [README.md:106-116](), [scripts/build.sh:1-25](), [CMakeLists.txt:9-21]()

## Testing and CI/CD

Anvill includes comprehensive testing infrastructure:

### Test Levels
1. **Unit Tests**: C++ tests using doctest framework
2. **Integration Tests**: 
   - AnghaBench-1K benchmark suite
   - AMP Challenge binaries
   - Ghidra specification roundtrip tests
3. **Platform Tests**: Binary Ninja and IDA Pro integration tests

### Continuous Integration
The CI pipeline ([.github/workflows/build.yml]()) runs on:
- Multiple LLVM versions (14, 15)
- Multiple platforms (Ubuntu 20.04, macOS 11)
- Produces distribution packages (.deb, .rpm, .tar.gz)
- Generates Docker images for deployment

**Sources:** [CMakeLists.txt:62-74](), [.github/workflows/build.yml:27-58](), [.github/workflows/build.yml:366-376]()

## Next Steps

- For architectural details, see System Architecture ([#2](#2))
- For build instructions, see Getting Started ([#3](#3))
- For workflow details, see Decompilation Pipeline ([#4](#4))
- For Python API usage, see Python Frontend ([#5](#5))
- For C++ implementation details, see C++ Backend ([#6](#6))

**Sources:** [README.md:1-132]()

---

