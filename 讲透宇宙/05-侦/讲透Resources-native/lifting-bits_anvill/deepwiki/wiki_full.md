# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/type.py](python/anvill/type.py)

</details>



## Purpose and Scope

This document describes Anvill's overall system architecture, including the separation between its Python frontend and C++ backend layers, the specification-based approach to decompilation, and how major subsystems interact. For details on specific subsystems, see:
- Specification generation from binaries: [Specification Generation](#4.1)
- LLVM IR lifting process: [LLVM IR Lifting](#4.3)
- Optimization passes: [Optimization Pipeline](#4.4)
- Provider pattern details: [Provider System](#6.1)

---

## Two-Layer Architecture

Anvill employs a **specification-based decompilation model** with clear separation between frontend and backend:

| Layer | Language | Purpose | Key Output |
|-------|----------|---------|------------|
| **Frontend** | Python | Binary analysis and metadata extraction | JSON/Protobuf specification |
| **Backend** | C++ | LLVM IR generation and optimization | Optimized bitcode |

The layers communicate exclusively through a serialized specification format, enabling:
- Language isolation (Python analysis complexity vs C++ performance)
- Pluggable analysis frontends (Binary Ninja, IDA Pro, Ghidra)
- Offline processing (specification can be edited, versioned, shared)
- Independent testing and development

**Sources:** [bin/Decompile/Main.cpp:79-276](), [python/anvill/__init__.py:1-22](), [lib/Specification.cpp:1-497]()

---

## Core Component Architecture

```mermaid
graph TB
    subgraph "Python Frontend (python/anvill/)"
        Spec["Specification<br/>(program.py)"]
        Func["Function<br/>(function.py)"]
        Var["Variable<br/>(variable.py)"]
        Type["Type hierarchy<br/>(type.py)"]
        Arch["Arch hierarchy<br/>(arch.py)"]
        Loc["Location<br/>(loc.py)"]
        
        BNProg["BNProgram<br/>(binja/)"]
        IDAProg["IDAProgram<br/>(ida/)"]
    end
    
    subgraph "Serialization Boundary"
        JSON["JSON/Protobuf<br/>specification.pb"]
    end
    
    subgraph "C++ Backend (lib/, include/anvill/)"
        SpecImpl["SpecificationImpl<br/>(Specification.cpp)"]
        
        subgraph "Providers"
            TypeProv["SpecificationTypeProvider<br/>(Providers.h:219-244)"]
            MemProv["SpecificationMemoryProvider<br/>(Providers.h:315-328)"]
            CFProv["SpecificationControlFlowProvider<br/>(Providers.h:354-364)"]
        end
        
        subgraph "Declarations"
            FuncDecl["FunctionDecl<br/>(Declarations.h:185-216)"]
            VarDecl["VariableDecl<br/>(Declarations.h:80-96)"]
            CallableDecl["CallableDecl<br/>(Declarations.h:99-169)"]
        end
        
        subgraph "Lifters"
            EntLifter["EntityLifter<br/>(Lifters.h)"]
            FuncLifter["FunctionLifter"]
            ValLifter["ValueLifter<br/>(ValueLifter.cpp)"]
        end
        
        OptMod["OptimizeModule<br/>(Optimize.cpp:105-273)"]
    end
    
    subgraph "Output"
        LLVM_IR["LLVM IR/Bitcode"]
    end
    
    BNProg --> Spec
    IDAProg --> Spec
    Spec --> Func
    Spec --> Var
    Func --> Type
    Func --> Loc
    Func --> Arch
    Var --> Type
    
    Spec -->|"proto() method"| JSON
    
    JSON -->|"DecodeFromPB"| SpecImpl
    
    SpecImpl --> TypeProv
    SpecImpl --> MemProv
    SpecImpl --> CFProv
    SpecImpl --> FuncDecl
    SpecImpl --> VarDecl
    
    TypeProv --> EntLifter
    MemProv --> EntLifter
    CFProv --> EntLifter
    FuncDecl --> EntLifter
    VarDecl --> EntLifter
    
    EntLifter --> FuncLifter
    EntLifter --> ValLifter
    
    FuncLifter --> OptMod
    ValLifter --> OptMod
    
    OptMod --> LLVM_IR
```

**Component Diagram: Core Classes and Their Relationships**

This diagram shows the primary classes involved in specification generation, parsing, and lifting, using actual class names from the codebase.

**Sources:** [python/anvill/program.py](), [python/anvill/function.py:18-126](), [lib/Specification.cpp:33-241](), [include/anvill/Providers.h:37-364](), [include/anvill/Declarations.h:44-233](), [lib/Optimize.cpp:105-273]()

---

## Python Frontend Layer

The Python layer integrates with reverse engineering platforms to extract program semantics into a structured specification.

### Key Classes

| Class | Location | Purpose |
|-------|----------|---------|
| `Specification` | [python/anvill/program.py]() | Central data model managing functions, variables, symbols, memory |
| `Function` | [python/anvill/function.py:18-126]() | Abstract base class representing a function with parameters, returns, type |
| `Variable` | [python/anvill/variable.py]() | Abstract base class representing a global variable |
| `Type` | [python/anvill/type.py:16-598]() | Abstract base class for type system (integers, pointers, structures, etc.) |
| `Arch` | [python/anvill/arch.py:17-55]() | Abstract architecture providing register families, pointer size, stack details |
| `Location` | [python/anvill/loc.py:15-104]() | Represents value location (register or memory offset) |

### Platform Integrations

Concrete implementations for each platform:

```mermaid
graph LR
    Function["Function (ABC)"]
    Variable["Variable (ABC)"]
    
    BNFunction["BNFunction<br/>(binja/bnfunction.py:73-98)"]
    BNVariable["BNVariable<br/>(binja/)"]
    
    IDAFunction["IDAFunction<br/>(ida/)"]
    IDAVariable["IDAVariable<br/>(ida/)"]
    
    Function -.->|implements| BNFunction
    Function -.->|implements| IDAFunction
    Variable -.->|implements| BNVariable
    Variable -.->|implements| IDAVariable
```

**Platform Integration Class Hierarchy**

**Sources:** [python/anvill/function.py:18-126](), [python/anvill/binja/bnfunction.py:73-98](), [python/anvill/__init__.py:12-21]()

---

## C++ Backend Layer

The C++ layer parses specifications, lifts binary code to LLVM IR using Remill, and applies optimization passes.

### Main Entry Point

The `anvill-decompile-spec` tool ([bin/Decompile/Main.cpp:79-276]()) orchestrates the process:

1. **Parse specification** ([line 113-121]()): `Specification::DecodeFromPB()`
2. **Create providers** ([line 122-160]()): `SpecificationTypeProvider`, `SpecificationMemoryProvider`, `SpecificationControlFlowProvider`
3. **Initialize lifter** ([line 175]()): `EntityLifter(options)`
4. **Lift entities** ([line 208-238]()):
   - Functions: `lifter.LiftEntity(*decl)` or `lifter.DeclareEntity(*decl)`
   - Variables: `lifter.LiftEntity(*decl)`
5. **Optimize** ([line 244]()): `OptimizeModule(lifter, module)`
6. **Write output** ([line 262-273]()): LLVM IR or bitcode

**Sources:** [bin/Decompile/Main.cpp:79-276]()

### Specification Parsing

```mermaid
graph TB
    PB["Protobuf Binary<br/>(specification.pb)"]
    
    DecodeFromPB["Specification::DecodeFromPB<br/>(Specification.cpp:318-344)"]
    
    SpecImpl["SpecificationImpl<br/>(Specification.h:28-88)"]
    
    ParseSpec["ParseSpecification<br/>(Specification.cpp:41-241)"]
    
    subgraph "Parsed Data Structures"
        FuncMap["address_to_function<br/>unordered_map&lt;uint64_t, FunctionDecl*&gt;"]
        VarMap["address_to_var<br/>unordered_map&lt;uint64_t, VariableDecl*&gt;"]
        CallSiteMap["loc_to_call_site<br/>map&lt;pair&lt;uint64_t,uint64_t&gt;, CallSiteDecl*&gt;"]
        MemMap["memory<br/>map&lt;uint64_t, pair&lt;uint8_t, BytePermission&gt;&gt;"]
        SymMap["symbols<br/>multimap&lt;uint64_t, string&gt;"]
        CFMap["control_flow_overrides<br/>unordered_map&lt;uint64_t, ControlFlowOverride&gt;"]
    end
    
    PB --> DecodeFromPB
    DecodeFromPB --> SpecImpl
    SpecImpl --> ParseSpec
    ParseSpec --> FuncMap
    ParseSpec --> VarMap
    ParseSpec --> CallSiteMap
    ParseSpec --> MemMap
    ParseSpec --> SymMap
    ParseSpec --> CFMap
```

**Specification Parsing Data Structures**

The `SpecificationImpl` class ([lib/Specification.h:28-88]()) maintains several maps for efficient lookup during lifting:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `address_to_function` | `unordered_map<uint64_t, FunctionDecl*>` | Lookup function declarations by address |
| `address_to_var` | `unordered_map<uint64_t, VariableDecl*>` | Lookup variable declarations by address |
| `loc_to_call_site` | `map<pair<uint64_t,uint64_t>, CallSiteDecl*>` | Call-site specific declarations |
| `memory` | `map<uint64_t, pair<uint8_t, BytePermission>>` | Memory bytes and permissions |
| `symbols` | `multimap<uint64_t, string>` | Address-to-name mappings |
| `control_flow_overrides` | `unordered_map<uint64_t, ControlFlowOverride>` | CFG corrections |

**Sources:** [lib/Specification.h:28-88](), [lib/Specification.cpp:41-241]()

---

## Provider Architecture

Anvill uses the **Provider pattern** for dependency injection, decoupling data sources from lifting logic. This allows the lifting system to query type information, memory bytes, and control flow overrides without knowing where the data originates.

```mermaid
graph TB
    subgraph "Abstract Interfaces"
        TP["TypeProvider<br/>(Providers.h:37-93)"]
        MP["MemoryProvider<br/>(Providers.h:267-304)"]
        CFP["ControlFlowProvider<br/>(Providers.h:330-345)"]
    end
    
    subgraph "Concrete Implementations"
        SpecTP["SpecificationTypeProvider<br/>(Providers.h:219-244)"]
        SpecMP["SpecificationMemoryProvider<br/>(Providers.h:315-328)"]
        SpecCFP["SpecificationControlFlowProvider<br/>(Providers.h:354-364)"]
        
        NullTP["NullTypeProvider<br/>(Providers.h:128-138)"]
        NullMP["NullMemoryProvider<br/>(Providers.h:306-312)"]
        NullCFP["NullControlFlowProvider<br/>(Providers.h:347-352)"]
        
        ProxyTP["ProxyTypeProvider<br/>(Providers.h:142-184)"]
        DefaultCCTP["DefaultCallableTypeProvider<br/>(Providers.h:193-216)"]
    end
    
    subgraph "Consumer"
        LifterOpts["LifterOptions<br/>(Lifters.h:152-200)"]
        EntityLifter["EntityLifter"]
    end
    
    TP -.->|implements| SpecTP
    TP -.->|implements| NullTP
    TP -.->|implements| ProxyTP
    ProxyTP -.->|delegates to| TP
    DefaultCCTP -.->|extends| ProxyTP
    
    MP -.->|implements| SpecMP
    MP -.->|implements| NullMP
    
    CFP -.->|implements| SpecCFP
    CFP -.->|implements| NullCFP
    
    SpecTP --> LifterOpts
    SpecMP --> LifterOpts
    SpecCFP --> LifterOpts
    
    LifterOpts --> EntityLifter
```

**Provider Pattern Architecture with Concrete Class Names**

### Provider Interfaces

**`TypeProvider`** ([include/anvill/Providers.h:37-93]())
- `TryGetFunctionType(uint64_t address)`: Query function type at address
- `TryGetCalledFunctionType(...)`: Query call-site specific type
- `TryGetVariableType(uint64_t address)`: Query variable type
- `QueryRegisterStateAtInstruction(...)`: Query register types at instruction

**`MemoryProvider`** ([include/anvill/Providers.h:267-304]())
- `Query(uint64_t address)`: Returns `tuple<uint8_t, ByteAvailability, BytePermission>`

**`ControlFlowProvider`** ([include/anvill/Providers.h:330-345]())
- `GetControlFlowOverride(uint64_t addr)`: Returns override specification for address

### Concrete Implementations

| Implementation | Wraps | Purpose |
|----------------|-------|---------|
| `SpecificationTypeProvider` | `Specification` | Queries parsed specification data |
| `SpecificationMemoryProvider` | `Specification` | Queries memory map from specification |
| `SpecificationControlFlowProvider` | `Specification` | Queries control flow overrides |
| `NullTypeProvider` | None | Returns `nullopt` (default when no data) |
| `ProxyTypeProvider` | Another `TypeProvider` | Delegates to wrapped provider |
| `DefaultCallableTypeProvider` | Another `TypeProvider` | Adds architecture-specific defaults |

**Sources:** [include/anvill/Providers.h:37-364](), [lib/Providers/TypeProvider.cpp:25-302](), [lib/Providers/ControlFlowProvider.cpp:1-32]()

---

## Lifting Pipeline

The lifting process transforms binary code into LLVM IR through several stages coordinated by the `EntityLifter` class.

```mermaid
graph TB
    FuncDecl["FunctionDecl"]
    VarDecl["VariableDecl"]
    
    subgraph "EntityLifter"
        LiftFunc["LiftEntity(FunctionDecl)<br/>returns llvm::Function*"]
        LiftVar["LiftEntity(VariableDecl)<br/>returns llvm::Constant*"]
        DeclareFunc["DeclareEntity(FunctionDecl)<br/>returns llvm::Function*"]
    end
    
    subgraph "FunctionLifter"
        DeclareFunction["DeclareFunction<br/>(creates llvm::Function)"]
        LiftInstructions["LiftInstructions<br/>(decodes and lifts via Remill)"]
        BuildCFG["Build Control Flow<br/>(creates basic blocks, edges)"]
        InlineSemantics["Inline Semantics<br/>(inlines Remill intrinsics)"]
    end
    
    subgraph "ValueLifter"
        LiftData["Lift(string_view data, llvm::Type*)<br/>(interprets bytes as constant)"]
        GetPointer["GetPointer(uint64_t ea)<br/>(resolves address to entity)"]
    end
    
    TypeProvider["TypeProvider"]
    MemoryProvider["MemoryProvider"]
    CFProvider["ControlFlowProvider"]
    
    FuncDecl --> LiftFunc
    VarDecl --> LiftVar
    FuncDecl --> DeclareFunc
    
    TypeProvider --> LiftFunc
    MemoryProvider --> LiftFunc
    CFProvider --> LiftFunc
    
    TypeProvider --> LiftVar
    MemoryProvider --> LiftVar
    
    LiftFunc --> DeclareFunction
    DeclareFunction --> LiftInstructions
    LiftInstructions --> BuildCFG
    BuildCFG --> InlineSemantics
    
    LiftVar --> LiftData
    LiftData --> GetPointer
```

**Lifting Pipeline: Entity Lifters and Their Methods**

### EntityLifter Methods

**`LiftEntity(const FunctionDecl &decl)`** ([lib/Lifters/EntityLifter.cpp]())
1. Calls `FunctionLifter::DeclareFunction()` to create `llvm::Function`
2. Calls `FunctionLifter::LiftInstructions()` to decode and lift code
3. Builds control flow graph with basic blocks and edges
4. Inlines Remill semantic functions into the native function

**`LiftEntity(const VariableDecl &decl)`** ([lib/Lifters/EntityLifter.cpp]())
1. Creates `llvm::GlobalVariable`
2. Queries `MemoryProvider` for bytes at variable address
3. Calls `ValueLifter::Lift()` to interpret bytes as `llvm::Constant`
4. Sets as initializer for global variable

### ValueLifter Implementation

**`ValueLifter::Lift(string_view data, llvm::Type *type)`** ([lib/Lifters/ValueLifter.cpp:240-364]())

Recursively interprets memory bytes based on LLVM type:

| Type | Method | Description |
|------|--------|-------------|
| `IntegerTyID` | `ConsumeBytesAsInt()` ([line 30-44]()) | Reads bytes as integer, handles endianness |
| `PointerTyID` | `GetPointer()` ([line 200-235]()) | Resolves address to entity reference |
| `StructTyID` | Recursive | Lifts each field at appropriate offset |
| `ArrayTyID` | Recursive | Lifts each element |
| `FixedVectorTyID` | Recursive | Lifts each vector element |
| `FloatTyID` | `ConsumeBytesAsInt()` + `bitsToFloat()` | Interprets as float |
| `DoubleTyID` | `ConsumeBytesAsInt()` + `bitsToDouble()` | Interprets as double |

**`GetPointer()`** ([line 200-235]()) handles pointer resolution:
1. Check if entity already exists at address
2. Query `TypeProvider` for function type → create function pointer
3. Query `TypeProvider` for variable type → create variable pointer
4. Return `nullptr` if address is not a known entity

**Sources:** [lib/Lifters/ValueLifter.cpp:1-395](), [lib/Lifters/EntityLifter.cpp]()

---

## Optimization Pipeline

The `OptimizeModule` function ([lib/Optimize.cpp:105-273]()) applies a comprehensive optimization strategy in three conceptual phases:

### Phase 1: Preparation ([line 105-135]())

```cpp
// Materialize lazy-loaded IR
module.materializeAll();

// Remove Remill metadata
if (auto used = module.getGlobalVariable("llvm.used"))
  used->eraseFromParent();
if (auto used = module.getGlobalVariable("llvm.compiler.used"))
  used->eraseFromParent();

// Remove memory escape calls
if (auto memory_escape = module.getFunction(kMemoryPointerEscapeFunction)) {
  for (auto call : remill::CallersOf(memory_escape))
    call->eraseFromParent();
  memory_escape->eraseFromParent();
}
```

### Phase 2: Main Optimization ([line 143-236]())

**Pass Pipeline:**

| Pass Category | Passes Applied | Purpose |
|---------------|----------------|---------|
| **Module-level** | `GlobalOptPass`, `GlobalDCEPass` | Remove dead globals, optimize global initializers |
| **Standard LLVM** | `DCEPass`, `SCCPPass`, `SROAPass`, `EarlyCSEPass`, `BDCEPass`, `SimplifyCFGPass`, `InstCombinePass` | Standard optimizations |
| **Remill Cleanup** | `RemoveUnusedFPClassificationCalls`, `RemoveDelaySlotIntrinsics`, `RemoveErrorIntrinsics`, `LowerRemillMemoryAccessIntrinsics`, `RemoveCompilerBarriers`, `LowerTypeHintIntrinsics` | Remove Remill helper functions |
| **Stack Recovery** | `RemoveStackPointerCExprs`, `RecoverBasicStackFrame`, `SplitStackFrameAtReturnAddress` | Reconstruct stack frame structure |
| **Entity Resolution** | `ConvertAddressesToEntityUses` ([line 229]()) | Replace constant addresses with entity references |
| **Control Flow** | `BranchRecovery`, `LowerSwitchIntrinsics` | Recover high-level control flow |

### Phase 3: Finalization ([line 239-254]())

**Pass Pipeline:**

| Pass | Purpose |
|------|---------|
| `TransformRemillJumpIntrinsics` | Convert Remill jump intrinsics to native branches |
| `RemoveRemillFunctionReturns` | Remove Remill return boilerplate |
| `ConvertSymbolicReturnAddressToConcreteReturnAddress` | Materialize return addresses |
| `LowerRemillUndefinedIntrinsics` | Lower undefined value intrinsics |
| `RemoveFailedBranchHints` | Clean up unused branch hints |
| `NewGVNPass` | Final value numbering pass |
| `SpreadPCMetadata` | Propagate PC annotations |
| `CodeQualityStatCollector` | Collect statistics |
| `ConvertXorsToCmps` | Convert XOR patterns to comparisons |
| `DCEPass` | Final dead code elimination |

**Sources:** [lib/Optimize.cpp:105-273]()

---

## Decompilation Pipeline Data Flow

```mermaid
flowchart LR
    Binary["Binary<br/>(ELF/PE/Mach-O)"]
    
    subgraph "Frontend: Specification Generation"
        Disasm["Disassembler<br/>(Binary Ninja/IDA)"]
        BNProg["BNProgram.get<br/>(binja/bnprogram.py)"]
        Proto["spec.proto()"]
    end
    
    subgraph "Serialization"
        JSON["specification.json/<br/>specification.pb"]
    end
    
    subgraph "Backend: Parsing"
        Decode["Specification::DecodeFromPB<br/>(Specification.cpp:318)"]
        Parse["ParseSpecification<br/>(Specification.cpp:41)"]
    end
    
    subgraph "Backend: Provider Creation"
        CreateTP["SpecificationTypeProvider<br/>(Providers.cpp:103)"]
        CreateMP["SpecificationMemoryProvider"]
        CreateCFP["SpecificationControlFlowProvider"]
    end
    
    subgraph "Backend: Lifting"
        InitLifter["EntityLifter(options)<br/>(bin/Decompile/Main.cpp:175)"]
        LiftLoop["For each function/variable:<br/>lifter.LiftEntity(*decl)<br/>(Main.cpp:208-238)"]
        FuncLifter["FunctionLifter::LiftInstructions"]
        ValLifter["ValueLifter::Lift"]
    end
    
    subgraph "Backend: Optimization"
        Opt["OptimizeModule<br/>(Optimize.cpp:105)"]
        Phase1["Preparation passes"]
        Phase2["Main optimization passes"]
        Phase3["Finalization passes"]
    end
    
    Output["LLVM IR/Bitcode<br/>(.ll/.bc)"]
    
    Binary --> Disasm
    Disasm --> BNProg
    BNProg --> Proto
    Proto --> JSON
    
    JSON --> Decode
    Decode --> Parse
    
    Parse --> CreateTP
    Parse --> CreateMP
    Parse --> CreateCFP
    
    CreateTP --> InitLifter
    CreateMP --> InitLifter
    CreateCFP --> InitLifter
    
    InitLifter --> LiftLoop
    LiftLoop --> FuncLifter
    LiftLoop --> ValLifter
    
    FuncLifter --> Opt
    ValLifter --> Opt
    
    Opt --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    
    Phase3 --> Output
```

**Complete Decompilation Pipeline with Method and Function Names**

This diagram traces the complete flow from binary input to LLVM IR output, showing the specific methods and functions called at each stage.

**Sources:** [bin/Decompile/Main.cpp:79-276](), [python/anvill/binja/bnprogram.py](), [lib/Specification.cpp:318-373](), [lib/Optimize.cpp:105-273]()

---

## Key Data Structures

### FunctionDecl ([include/anvill/Declarations.h:185-216]())

```cpp
struct FunctionDecl : public CallableDecl {
  uint64_t address;                  // Function entry point
  uint64_t num_bytes_in_redzone;     // Redzone size
  bool lift_as_decl;                 // Lift as declaration only
  bool is_extern;                    // External function
  unordered_map<string, uint64_t> context_assignments;  // Entry context (e.g., ARM Thumb bit)
};
```

### CallableDecl ([include/anvill/Declarations.h:99-169]())

```cpp
struct CallableDecl {
  const remill::Arch *arch;
  shared_ptr<FunctionType> spec_type;
  llvm::FunctionType *type;
  
  ValueDecl return_address;          // Location of return address on entry
  const remill::Register *return_stack_pointer;
  int64_t return_stack_pointer_offset;
  
  vector<ParameterDecl> params;      // Parameter locations and types
  vector<ValueDecl> returns;         // Return value locations and types
  
  bool is_noreturn;
  bool is_variadic;
  llvm::CallingConv::ID calling_convention;
};
```

### VariableDecl ([include/anvill/Declarations.h:80-96]())

```cpp
struct VariableDecl {
  llvm::Type *type;
  TypeSpec spec_type;
  uint64_t address;
};
```

### ValueDecl ([include/anvill/Declarations.h:59-68]())

```cpp
struct ValueDecl {
  const remill::Register *reg;      // If in register
  const remill::Register *mem_reg;  // If in memory: base register
  int64_t mem_offset;                // If in memory: offset from base
  TypeSpec spec_type;
  llvm::Type *type;
};
```

**Sources:** [include/anvill/Declarations.h:59-216]()

---

## LifterOptions Configuration

The `LifterOptions` class ([include/anvill/Lifters.h:152-200]()) configures the lifting process:

```cpp
class LifterOptions {
public:
  const remill::Arch *arch;
  llvm::Module *module;
  const TypeProvider &type_provider;
  const ControlFlowProvider &control_flow_provider;
  const MemoryProvider &memory_provider;
  
  // State structure initialization
  StateStructureInitializationProcedure state_struct_init_procedure;
  
  // Stack frame recovery options
  StackFrameRecoveryOptions stack_frame_recovery_options;
  
  // Metadata names
  const char *pc_metadata_name;           // Annotate instructions with PC
  const char *entity_metadata_name;       // Annotate resolved entities
  
  // Control flags
  bool should_remove_anvill_pc;           // Remove __anvill_pc symbol
};
```

The `StackFrameRecoveryOptions` structure ([include/anvill/Lifters.h:100-149]()) controls stack frame analysis:

```cpp
class StackFrameRecoveryOptions {
public:
  StackFrameStructureInitializationProcedure stack_frame_struct_init_procedure;
  
  uint64_t stack_frame_lower_padding;     // Redzone size
  uint64_t stack_frame_higher_padding;    // Caller frame padding
  uint64_t max_stack_frame_size;          // Maximum frame size to consider
  unsigned stack_frame_word_size;         // Word size (0 = pointer size)
  
  const char *stack_offset_metadata_name; // Metadata for stack offsets
  
  bool stack_grows_down;                  // Stack growth direction
  bool stack_pointer_is_negative;         // SP sign (user vs kernel mode)
};
```

**Sources:** [include/anvill/Lifters.h:100-200]()

---

# Page: Core Components Overview

# Core Components Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



This page provides a comprehensive overview of Anvill's six major subsystems. Each component is described with its purpose, key classes, and interactions with other components. This material covers the entire decompilation pipeline from specification generation through optimized LLVM IR output.

For detailed information about the Python frontend's architecture, see [Language Layers](#2.2). For the specification JSON format details, see [Specification Format](#4.2). For optimization pipeline specifics, see [Optimization Pipeline](#4.4).

---

## Component Architecture

Anvill's architecture consists of six interconnected subsystems that work together to transform binary code into optimized LLVM IR. The following diagram maps these components to their primary code locations:

```mermaid
graph TB
    subgraph "Python Frontend (python/anvill/)"
        SPEC_GEN["Specification Generator<br/>program.py::Specification<br/>function.py::Function<br/>var.py::Variable"]
        TYPE_SYS["Type System<br/>type.py::Type<br/>type.py::IntegerType<br/>type.py::PointerType"]
        INTEGRATIONS["Platform Integrations<br/>binja/::BNProgram<br/>ida/::IDAProgram"]
    end
    
    subgraph "C++ Backend (lib/ + include/anvill/)"
        PROVIDERS["Provider System<br/>Providers.h::TypeProvider<br/>Providers.h::MemoryProvider<br/>Providers.h::ControlFlowProvider"]
        LIFTERS["Lifting System<br/>Lifters/FunctionLifter.cpp<br/>Lifters/ValueLifter.cpp<br/>Lifters.h::EntityLifter"]
        CALLING_CONV["Calling Convention System<br/>ABI.h::CallingConvention<br/>Arch/*.cpp implementations"]
        OPT_PIPELINE["Optimization Pipeline<br/>Optimize.cpp::OptimizeModule<br/>Passes/*.cpp"]
    end
    
    INTEGRATIONS --> SPEC_GEN
    SPEC_GEN --> TYPE_SYS
    SPEC_GEN --> PROVIDERS
    TYPE_SYS --> PROVIDERS
    PROVIDERS --> LIFTERS
    CALLING_CONV --> LIFTERS
    LIFTERS --> OPT_PIPELINE
```

**Sources**: [python/anvill/program.py](), [include/anvill/Providers.h](), [lib/Lifters/FunctionLifter.h]()

---

## 1. Specification Generator

The specification generator extracts program metadata from binary executables using reverse engineering platforms. It produces a structured representation of functions, variables, types, and control flow information.

### Key Classes

| Python Class | Location | Purpose |
|-------------|----------|---------|
| `Specification` | [python/anvill/program.py:31-286]() | Central data model managing all program entities |
| `Function` | [python/anvill/function.py]() | Abstract base for function representations |
| `Variable` | [python/anvill/var.py:15-42]() | Abstract base for variable representations |
| `BNProgram` | [python/anvill/binja/]() | Binary Ninja integration |
| `IDAProgram` | [python/anvill/ida/]() | IDA Pro integration |

### Specification Data Model

```mermaid
graph TB
    SPEC["Specification"]
    
    SPEC --> FUNCS["_func_defs: Dict[int, Function]<br/>_func_decls: Dict[int, Function]"]
    SPEC --> VARS["_var_defs: Dict[int, Variable]<br/>_var_decls: Dict[int, Variable]"]
    SPEC --> MEM["_memory: Memory"]
    SPEC --> SYMS["_symbols: Dict[int, Set[str]]"]
    SPEC --> CF_REDIR["_control_flow_redirections:<br/>Dict[int, int]"]
    SPEC --> CF_TGTS["_control_flow_targets:<br/>Dict[int, ControlFlowTargetList]"]
    SPEC --> ARCH["_arch: Arch"]
    SPEC --> OS["_os: OS"]
    
    FUNCS --> ADD_FUNC["add_function_definition()<br/>add_function_declaration()"]
    VARS --> ADD_VAR["add_variable_definition()<br/>add_variable_declaration()"]
    CF_TGTS --> SET_TGTS["set_control_flow_targets()"]
```

**Sources**: [python/anvill/program.py:31-286](), [python/anvill/__main__.py:27-177]()

The `Specification` class [python/anvill/program.py:31-286]() maintains separate dictionaries for definitions (`_func_defs`, `_var_defs`) and declarations (`_func_decls`, `_var_decls`). Definitions are entities with complete information including memory contents, while declarations are forward references. The specification generation workflow in [python/anvill/__main__.py:114-168]() iterates over all functions and symbols, adding them as definitions or declarations based on availability.

---

## 2. Type System

Anvill implements a two-layer type system: Python types for specification generation and C++ types for lifting. The Python layer serializes types into a compact string encoding, which the C++ layer parses and translates to LLVM types.

### Type Hierarchy

```mermaid
graph TB
    TYPE["Type (Abstract Base)"]
    
    TYPE --> INT["IntegerType"]
    TYPE --> PTR["PointerType"]
    TYPE --> VOID["VoidType"]
    TYPE --> FUNC["FunctionType"]
    TYPE --> STRUCT["StructureType"]
    TYPE --> ARRAY["ArrayType"]
    TYPE --> VECTOR["VectorType"]
    TYPE --> FLOAT["FloatingPointType"]
    TYPE --> BOOL["BoolType"]
    TYPE --> ENUM["EnumType"]
    
    INT --> INT_SUB["Signed/Unsigned variants"]
    STRUCT --> STRUCT_ELEM["fields: List[Field]"]
    FUNC --> FUNC_SIG["parameters<br/>return_type<br/>varargs"]
```

**Sources**: [python/anvill/type.py](), [include/anvill/Type.h]()

On the Python side, each type class implements `proto(arch)` to serialize itself into a string encoding. For example, pointer types encode as `P<pointee_encoding>` and structures encode element types recursively. On the C++ side, the `TypeTranslator` class [include/anvill/Type.h]() parses these encodings and produces corresponding `llvm::Type` instances.

---

## 3. Provider Architecture

The provider architecture implements dependency injection, decoupling data sources from lifting logic. This allows the lifting system to operate independently of whether data comes from a specification file, live analysis, or other sources.

### Provider Interfaces and Implementations

```mermaid
graph TB
    subgraph "Abstract Interfaces"
        TP_IF["TypeProvider<br/>TryGetFunctionType()<br/>TryGetVariableType()<br/>QueryRegisterState()"]
        MP_IF["MemoryProvider<br/>Query(address)"]
        CFP_IF["ControlFlowProvider<br/>GetControlFlowOverride()"]
    end
    
    subgraph "Specification-Based Implementations"
        SPEC_TP["SpecificationTypeProvider<br/>lib/Providers/TypeProvider.cpp:103"]
        SPEC_MP["SpecificationMemoryProvider<br/>lib/Providers/MemoryProvider.cpp"]
        SPEC_CFP["SpecificationControlFlowProvider<br/>lib/Providers/ControlFlowProvider.cpp:23"]
    end
    
    subgraph "Null/Default Implementations"
        NULL_TP["NullTypeProvider<br/>Returns std::nullopt"]
        NULL_MP["NullMemoryProvider<br/>Returns unavailable"]
        NULL_CFP["NullControlFlowProvider<br/>Returns empty override"]
        DEFAULT_TP["DefaultCallableTypeProvider<br/>Adds arch-specific defaults"]
    end
    
    subgraph "Consumer"
        LIFTER_OPTS["LifterOptions<br/>Aggregates all providers"]
        LIFTERS["FunctionLifter<br/>ValueLifter<br/>EntityLifter"]
    end
    
    TP_IF -.implements.- SPEC_TP
    TP_IF -.implements.- NULL_TP
    TP_IF -.wraps.- DEFAULT_TP
    MP_IF -.implements.- SPEC_MP
    MP_IF -.implements.- NULL_MP
    CFP_IF -.implements.- SPEC_CFP
    CFP_IF -.implements.- NULL_CFP
    
    SPEC_TP --> LIFTER_OPTS
    SPEC_MP --> LIFTER_OPTS
    SPEC_CFP --> LIFTER_OPTS
    LIFTER_OPTS --> LIFTERS
```

**Sources**: [include/anvill/Providers.h:37-367](), [lib/Providers/TypeProvider.cpp:1-302](), [lib/Providers/ControlFlowProvider.cpp:1-32]()

The provider pattern in [include/anvill/Providers.h]() defines three core interfaces:

- **`TypeProvider`** [include/anvill/Providers.h:37-93](): Returns types for functions and variables at given addresses
- **`MemoryProvider`** [include/anvill/Providers.h:267-304](): Returns byte values, availability, and permissions for memory addresses  
- **`ControlFlowProvider`** [include/anvill/Providers.h:330-364](): Returns control flow overrides (redirections, jump tables)

The `SpecificationTypeProvider` [lib/Providers/TypeProvider.cpp:103-141]() wraps a parsed `Specification` object and queries its internal maps. The `ProxyTypeProvider` [include/anvill/Providers.h:142-184]() implements the decorator pattern for stacking providers.

---

## 4. Lifting System

The lifting system converts binary instructions into LLVM IR through a three-stage process: instruction decoding via Remill, semantic lifting, and entity generation. The system is orchestrated by three primary lifter classes.

### Lifter Component Structure

```mermaid
graph TB
    subgraph "Orchestration Layer"
        ENTITY_LIFTER["EntityLifter<br/>Lifters.h::EntityLifter<br/>High-level API"]
        ENTITY_IMPL["EntityLifterImpl<br/>Internal implementation"]
    end
    
    subgraph "Code Lifting"
        FUNC_LIFTER["FunctionLifter<br/>Lifters/FunctionLifter.cpp::FunctionLifter"]
        DECODE["DecodeInstructionInto()<br/>FunctionLifter.cpp:237"]
        VISIT["VisitInstruction()<br/>Builds control flow"]
        INLINE["RecursivelyInlineLiftedFunction<br/>Flattens semantics"]
    end
    
    subgraph "Data Lifting"
        VALUE_LIFTER["ValueLifter<br/>Lifters/ValueLifter.cpp::ValueLifterImpl"]
        LIFT_DATA["Lift(data, type)<br/>Interprets bytes as constants"]
        LIFT_PTR["Lift(ea, type)<br/>Resolves address to entity"]
    end
    
    subgraph "Dependencies"
        PROVIDERS_BOX["TypeProvider<br/>MemoryProvider<br/>ControlFlowProvider"]
        REMILL["Remill<br/>Instruction decoder<br/>Semantics functions"]
    end
    
    ENTITY_LIFTER --> ENTITY_IMPL
    ENTITY_IMPL --> FUNC_LIFTER
    ENTITY_IMPL --> VALUE_LIFTER
    
    FUNC_LIFTER --> DECODE
    DECODE --> VISIT
    VISIT --> INLINE
    
    VALUE_LIFTER --> LIFT_DATA
    VALUE_LIFTER --> LIFT_PTR
    
    PROVIDERS_BOX --> FUNC_LIFTER
    PROVIDERS_BOX --> VALUE_LIFTER
    REMILL --> FUNC_LIFTER
```

**Sources**: [lib/Lifters/FunctionLifter.cpp:1-1239](), [lib/Lifters/ValueLifter.cpp:1-395](), [include/anvill/Lifters.h:291-342]()

### Function Lifting Process

The `FunctionLifter` class [lib/Lifters/FunctionLifter.cpp:52-473]() drives the instruction lifting process:

1. **Decode**: `DecodeInstructionInto()` [lib/Lifters/FunctionLifter.cpp:237-279]() reads instruction bytes via `MemoryProvider` and invokes Remill's decoder
2. **Visit**: `VisitInstruction()` lifts instruction semantics and orchestrates control flow via category-specific methods:
   - `VisitDirectJump()` [lib/Lifters/FunctionLifter.cpp:350-378](): Handles direct jumps
   - `VisitIndirectJump()` [lib/Lifters/FunctionLifter.cpp:488-534](): Handles indirect jumps and jump tables
   - `VisitDirectFunctionCall()` [lib/Lifters/FunctionLifter.cpp:684-692](): Handles direct calls
   - `VisitFunctionReturn()` [lib/Lifters/FunctionLifter.cpp:572-580](): Handles returns
3. **Build CFG**: `GetOrCreateBlock()` [lib/Lifters/FunctionLifter.cpp:206-224]() maintains work lists and creates basic blocks on demand
4. **Inline**: `RecursivelyInlineLiftedFunctionIntoNativeFunction()` flattens Remill semantic functions

The `ValueLifter` [lib/Lifters/ValueLifter.cpp:240-364]() interprets raw bytes as LLVM constants by recursively processing structures, arrays, vectors, and pointer references.

---

## 5. Calling Convention System

The calling convention system maps architecture-specific ABIs to LLVM function signatures. It determines parameter and return value locations (registers or stack), handles structure return conventions, and manages calling convention IDs.

### Calling Convention Architecture

```mermaid
graph TB
    subgraph "Factory Layer"
        CC_FACTORY["CallingConvention Factory"]
        CREATE_FROM_ARCH["CreateCCFromArch()<br/>Infers from Arch + OS"]
        CREATE_FROM_ID["CreateCCFromArchAndID()<br/>Explicit CC ID"]
    end
    
    subgraph "Concrete Implementations"
        X86_C["X86_C<br/>32-bit cdecl"]
        X86_STDCALL["X86_StdCall"]
        X86_64_SYSV["X86_64_SysV<br/>System V ABI"]
        AARCH32["AArch32_C<br/>AAPCS"]
        AARCH64["AArch64_C<br/>AAPCS64"]
    end
    
    subgraph "Register Constraint System"
        REG_CONSTRAINT["RegisterConstraint<br/>Tracks register usage"]
        VARIANT["VariantConstraint<br/>register_name<br/>type_constraint<br/>size_constraint"]
        ALLOC_STATE["AllocationState<br/>Tracks allocated registers"]
    end
    
    subgraph "Output"
        FUNC_DECL["FunctionDecl<br/>params: List[ValueDecl]<br/>returns: List[ValueDecl]<br/>calling_convention ID"]
    end
    
    CC_FACTORY --> CREATE_FROM_ARCH
    CC_FACTORY --> CREATE_FROM_ID
    
    CREATE_FROM_ARCH --> X86_C
    CREATE_FROM_ARCH --> X86_64_SYSV
    CREATE_FROM_ARCH --> AARCH32
    CREATE_FROM_ARCH --> AARCH64
    
    CREATE_FROM_ID --> X86_STDCALL
    
    X86_64_SYSV --> REG_CONSTRAINT
    REG_CONSTRAINT --> VARIANT
    REG_CONSTRAINT --> ALLOC_STATE
    ALLOC_STATE --> FUNC_DECL
```

**Sources**: [include/anvill/ABI.h](), [lib/Arch/X86_C.cpp](), [lib/Arch/AArch64_C.cpp]()

The `CallingConvention` base class defines the `AllocateSignature()` method which analyzes an `llvm::Function` and produces a `FunctionDecl` with complete ABI information. Each architecture-specific subclass implements register lists and constraint rules. For example, `X86_64_SysV` uses RDI, RSI, RDX, RCX, R8, R9 for integer parameters and XMM0-XMM7 for floating-point parameters.

The `RegisterConstraint` system handles multiple size variants (e.g., RAX/EAX/AX/AL) and tracks allocation state to determine when parameters must spill to the stack. The `VariantConstraint` class matches register names, types, and sizes when binding parameters.

---

## 6. Optimization Pipeline

The optimization pipeline applies a sequence of transformations to convert raw lifted IR into readable, optimized code. It combines custom Anvill-specific passes with standard LLVM optimizations.

### Optimization Pass Structure

```mermaid
graph TB
    subgraph "Entry Point"
        OPT_MODULE["OptimizeModule()<br/>lib/Optimize.cpp<br/>Orchestrates three-phase pipeline"]
    end
    
    subgraph "Phase 1: Preparation"
        MATERIALIZE["MaterializeDeclarationsInModule<br/>Inline declarations"]
        REMOVE_META["RemoveUnsupportedMetadata<br/>Strip unsupported metadata"]
    end
    
    subgraph "Phase 2: Main Optimization"
        CUSTOM["Custom Anvill Passes"]
        LLVM_STD["Standard LLVM Passes"]
    end
    
    subgraph "Custom Passes (Passes/)"
        TRANSFORM_JUMP["TransformRemillJumpIntrinsics<br/>Remove Remill intrinsics"]
        SPLIT_STACK["SplitStackFrameAtReturnAddress<br/>Separate stack frame"]
        CONVERT_ADDR["ConvertAddressesToEntityUses<br/>Resolve cross-references"]
        RECOVER_STACK["RecoverBasicStackFrame<br/>Reconstruct stack layout"]
        BRANCH_RECOVERY["BranchRecovery<br/>Simplify control flow"]
    end
    
    subgraph "LLVM Passes"
        GLOBAL_OPT["GlobalOpt"]
        DCE["DCE"]
        SCCP["SCCP"]
        SROA["SROA"]
        INSTCOMBINE["InstCombine"]
        SIMPLIFYCFG["SimplifyCFG"]
        NEWGVN["NewGVN"]
    end
    
    subgraph "Phase 3: Finalization"
        LOWER_UNDEF["LowerConstantIntrinsics<br/>Lower undefined intrinsics"]
        FINAL_GVN["NewGVN<br/>Final value numbering"]
    end
    
    OPT_MODULE --> MATERIALIZE
    MATERIALIZE --> REMOVE_META
    REMOVE_META --> CUSTOM
    REMOVE_META --> LLVM_STD
    
    CUSTOM --> TRANSFORM_JUMP
    CUSTOM --> SPLIT_STACK
    CUSTOM --> CONVERT_ADDR
    CUSTOM --> RECOVER_STACK
    CUSTOM --> BRANCH_RECOVERY
    
    LLVM_STD --> GLOBAL_OPT
    LLVM_STD --> DCE
    LLVM_STD --> SCCP
    LLVM_STD --> SROA
    LLVM_STD --> INSTCOMBINE
    LLVM_STD --> SIMPLIFYCFG
    LLVM_STD --> NEWGVN
    
    CUSTOM --> LOWER_UNDEF
    LLVM_STD --> LOWER_UNDEF
    LOWER_UNDEF --> FINAL_GVN
```

**Sources**: [lib/Optimize.cpp](), [lib/Passes/ConvertAddressesToEntityUses.cpp:1-186](), [include/anvill/Passes/ConvertAddressesToEntityUses.h:1-73]()

### Key Custom Passes

The `ConvertAddressesToEntityUses` pass [lib/Passes/ConvertAddressesToEntityUses.cpp:40-109]() demonstrates the typical structure of custom optimization passes:

1. **Enumerate**: `EnumeratePossibleEntityUsages()` [lib/Passes/ConvertAddressesToEntityUses.cpp:115-161]() walks instructions to find potential cross-references
2. **Resolve**: Uses `CrossReferenceResolver` to determine if values reference known entities
3. **Replace**: Replaces constant expressions with direct entity references
4. **Cleanup**: Erases dead instructions

The optimization pipeline is configurable through `LifterOptions` and includes options for stack frame recovery, metadata handling, and preservation of analysis information.

---

## Component Interactions

The following table summarizes how the six major components interact:

| From Component | To Component | Interaction | Interface/Method |
|---------------|--------------|-------------|------------------|
| Specification Generator | Type System | Serializes types to strings | `Type.proto(arch)` |
| Specification Generator | Provider System | Provides data source | `Specification` → `SpecificationTypeProvider` |
| Type System | Lifting System | Translates to LLVM types | `TypeTranslator` |
| Provider System | Lifting System | Supplies data | `LifterOptions` aggregation |
| Calling Convention | Lifting System | Generates signatures | `CallingConvention::AllocateSignature()` |
| Lifting System | Optimization Pipeline | Produces raw IR | `FunctionLifter::LiftFunction()` |
| Optimization Pipeline | Lifting System | Resolves references | `ConvertAddressesToEntityUses` uses `CrossReferenceResolver` |

**Sources**: [include/anvill/Lifters.h:152-285](), [lib/Declarations.cpp:216-246](), [lib/Optimize.cpp]()

---

# Page: Language Layers

# Language Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/type.py](python/anvill/type.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document describes the separation between Anvill's Python frontend and C++ backend layers, the serialization boundary that connects them, and the data flow between these layers. For details about the specification format itself, see the [Specification Format](#4.2) page. For information about the Python API for building specifications, see the [Python Frontend](#5) section. For details about the C++ lifting implementation, see the [C++ Backend](#6) section.

## Architectural Overview

Anvill implements a clean two-layer architecture that separates concerns between high-level binary analysis and low-level code lifting:

```mermaid
graph TB
    subgraph "Python Frontend Layer"
        PY_USER["User/Script"]
        PY_BINJA["BNProgram<br/>BNFunction<br/>BNVariable"]
        PY_IDA["IDAProgram<br/>IDAFunction<br/>IDAVariable"]
        PY_SPEC["Specification"]
        PY_FUNC["Function"]
        PY_VAR["Variable"]
        PY_TYPE["Type<br/>serialize()"]
        PY_LOC["Location<br/>proto()"]
        PY_ARCH["Arch"]
    end
    
    subgraph "Serialization Boundary"
        JSON["JSON/Protobuf<br/>specification.pb"]
    end
    
    subgraph "C++ Backend Layer"
        CPP_PARSE["Specification::DecodeFromPB"]
        CPP_SPEC["Specification"]
        CPP_FUNC["FunctionDecl"]
        CPP_VAR["VariableDecl"]
        CPP_TYPE["llvm::Type*"]
        CPP_LIFTER["EntityLifter"]
        CPP_LLVM["llvm::Function<br/>llvm::GlobalVariable"]
    end
    
    PY_USER -->|analyze binary| PY_BINJA
    PY_USER -->|analyze binary| PY_IDA
    PY_BINJA -->|extract| PY_SPEC
    PY_IDA -->|extract| PY_SPEC
    PY_SPEC --> PY_FUNC
    PY_SPEC --> PY_VAR
    PY_FUNC --> PY_TYPE
    PY_FUNC --> PY_LOC
    PY_FUNC --> PY_ARCH
    
    PY_SPEC -->|proto()| JSON
    
    JSON -->|parse| CPP_PARSE
    CPP_PARSE --> CPP_SPEC
    CPP_SPEC --> CPP_FUNC
    CPP_SPEC --> CPP_VAR
    CPP_FUNC --> CPP_TYPE
    
    CPP_SPEC --> CPP_LIFTER
    CPP_FUNC --> CPP_LIFTER
    CPP_VAR --> CPP_LIFTER
    CPP_LIFTER --> CPP_LLVM
```

**Key Design Principles:**

| Layer | Language | Primary Responsibility | Key Advantage |
|-------|----------|----------------------|---------------|
| Frontend | Python | Binary analysis integration, specification generation | Easy integration with reverse engineering tools |
| Backend | C++ | Code lifting, LLVM IR generation, optimization | Performance-critical operations in compiled code |

Sources: [setup.py:1-35](), [python/anvill/__init__.py:1-22](), [bin/Decompile/Main.cpp:1-277]()

## Python Frontend Layer

The Python layer provides high-level abstractions for representing program structure and integrates with binary analysis platforms. Its core responsibility is to extract metadata from binaries and serialize it into a specification format.

### Core Python Classes

```mermaid
graph TB
    SPEC["Specification<br/>python/anvill/program.py"]
    FUNC["Function (ABC)<br/>python/anvill/function.py"]
    VAR["Variable (ABC)<br/>python/anvill/var.py"]
    TYPE["Type (ABC)<br/>python/anvill/type.py"]
    LOC["Location<br/>python/anvill/loc.py"]
    ARCH["Arch (ABC)<br/>python/anvill/arch.py"]
    
    BNFUNC["BNFunction"]
    IDAFUNC["IDAFunction"]
    
    SPEC -->|contains| FUNC
    SPEC -->|contains| VAR
    FUNC -->|parameters/returns| LOC
    LOC -->|has type| TYPE
    FUNC -->|has type| TYPE
    VAR -->|has type| TYPE
    FUNC -->|uses| ARCH
    
    FUNC -.->|implemented by| BNFUNC
    FUNC -.->|implemented by| IDAFUNC
```

### Serialization Methods

Each Python class implements serialization methods that convert objects to JSON-compatible dictionaries:

| Class | Method | Returns | Purpose |
|-------|--------|---------|---------|
| `Type` | `serialize(arch, ids)` | `str` | Type encoding string |
| `Type` | `proto(arch)` | `str` | Public serialization wrapper |
| `Location` | `proto(arch)` | `Dict[str, Any]` | Location specification |
| `Function` | `proto()` | `Dict[str, Any]` | Function specification |
| `Variable` | `proto()` | `Dict[str, Any]` | Variable specification |
| `Specification` | `proto()` | `Dict[str, Any]` | Complete program specification |

**Example Type Serialization:**

```python
# From python/anvill/type.py
class Type(ABC):
    def proto(self, arch: Arch) -> str:
        return self.serialize(arch, {})
    
    @abstractmethod
    def serialize(self, arch: Arch, ids: Dict['Type', int]) -> str:
        ...

class IntegerType(Type):
    _FORM = {
        (1, True): "b",   # int8_t
        (1, False): "B",  # uint8_t
        (4, True): "i",   # int32_t
        (4, False): "I",  # uint32_t
        (8, True): "l",   # int64_t
        (8, False): "L",  # uint64_t
    }
    
    def serialize(self, arch: Arch, ids: Dict[Type, int]) -> str:
        return self._FORM[self._size, self._is_signed]
```

Sources: [python/anvill/type.py:16-28](), [python/anvill/type.py:350-406](), [python/anvill/loc.py:65-88](), [python/anvill/function.py:99-125]()

### Platform Integration

The Python layer conditionally imports platform-specific implementations:

```mermaid
graph LR
    INIT["__init__.py"]
    IDA_AVAIL{{"IDA available?"}}
    BN_AVAIL{{"Binary Ninja<br/>available?"}}
    IDA["ida module"]
    BN["binja module"]
    ERROR["NotImplementedError"]
    
    INIT --> IDA_AVAIL
    IDA_AVAIL -->|yes| IDA
    IDA_AVAIL -->|no| BN_AVAIL
    BN_AVAIL -->|yes| BN
    BN_AVAIL -->|no| ERROR
```

Platform-specific classes implement the abstract base classes:

| Base Class | Binary Ninja Implementation | IDA Pro Implementation |
|-----------|----------------------------|----------------------|
| `Function` | `BNFunction` | `IDAFunction` |
| `Variable` | `BNVariable` | `IDAVariable` |
| `Program` | `BNProgram` | `IDAProgram` |

Sources: [python/anvill/__init__.py:1-22](), [setup.py:26-34]()

## C++ Backend Layer

The C++ backend receives the serialized specification and performs the performance-critical operations of code lifting and optimization.

### C++ Specification Parsing

```mermaid
graph TB
    FILE["JSON/Protobuf File"]
    BUFFER["llvm::MemoryBuffer"]
    PBSPEC["specification::Specification<br/>(protobuf)"]
    DECODE["Specification::DecodeFromPB"]
    
    IMPL["SpecificationImpl"]
    ARCH["remill::Arch"]
    TYPEDICT["TypeDictionary"]
    TYPETRANS["TypeTranslator"]
    PBPARSE["ParseSpecification"]
    
    FUNCDECL["FunctionDecl"]
    VARDECL["VariableDecl"]
    MEMORY["memory map"]
    SYMBOLS["symbols map"]
    
    FILE --> BUFFER
    BUFFER --> PBSPEC
    PBSPEC --> DECODE
    DECODE --> ARCH
    DECODE --> IMPL
    
    IMPL --> TYPEDICT
    IMPL --> TYPETRANS
    IMPL --> PBPARSE
    
    PBPARSE --> FUNCDECL
    PBPARSE --> VARDECL
    PBPARSE --> MEMORY
    PBPARSE --> SYMBOLS
```

**Key C++ Classes:**

| Class | Header | Purpose |
|-------|--------|---------|
| `Specification` | `include/anvill/Specification.h` | Public specification interface |
| `SpecificationImpl` | `lib/Specification.h` | Internal implementation with data structures |
| `FunctionDecl` | `include/anvill/Declarations.h` | Parsed function declaration |
| `VariableDecl` | `include/anvill/Declarations.h` | Parsed variable declaration |
| `CallableDecl` | `include/anvill/Declarations.h` | Base for function/callsite declarations |

Sources: [lib/Specification.cpp:317-344](), [include/anvill/Specification.h:90-174](), [lib/Specification.h:28-88]()

### Parsing Workflow

```mermaid
sequenceDiagram
    participant User
    participant Main as Main.cpp
    participant Spec as Specification
    participant SpecImpl as SpecificationImpl
    participant PBTrans as ProtobufTranslator
    participant TypeTrans as TypeTranslator
    
    User->>Main: anvill-decompile-spec --spec file.json
    Main->>Main: llvm::MemoryBuffer::getFileOrSTDIN
    Main->>Spec: DecodeFromPB(context, buffer)
    Spec->>Spec: GetArch(spec.arch, spec.os)
    Spec->>SpecImpl: new SpecificationImpl(arch)
    SpecImpl->>SpecImpl: ParseSpecification(pb_spec)
    SpecImpl->>PBTrans: DecodeTypeMap
    SpecImpl->>PBTrans: DecodeFunction (for each)
    PBTrans->>TypeTrans: TranslateType
    TypeTrans-->>PBTrans: llvm::Type*
    PBTrans-->>SpecImpl: FunctionDecl
    SpecImpl->>SpecImpl: Sort functions by address
    SpecImpl-->>Spec: SpecificationImpl
    Spec-->>Main: Specification
    Main->>Main: Create providers, lifter, lift entities
```

Sources: [bin/Decompile/Main.cpp:86-156](), [lib/Specification.cpp:40-241]()

## Serialization Boundary

The JSON/Protobuf serialization boundary is the critical interface between the two layers. It is designed to be:

- **Self-contained**: All information needed for lifting is in the specification
- **Language-agnostic**: Could be generated by any language
- **Versionable**: Protocol buffers provide forward/backward compatibility

### Type Encoding System

Types are encoded using a compact ASCII string format to handle recursive structures efficiently:

```mermaid
graph LR
    subgraph "Python Encoding"
        PYTYPE["Type object"]
        PYSER["serialize(arch, ids)"]
        PYSTR["Type string"]
    end
    
    subgraph "JSON Document"
        JSON["'type': 'i'<br/>'type': '*i'<br/>'type': '=0{IL}'"]
    end
    
    subgraph "C++ Decoding"
        CPPPARSE["TypeTranslator"]
        CPPTYPE["llvm::Type*"]
    end
    
    PYTYPE --> PYSER
    PYSER --> PYSTR
    PYSTR --> JSON
    JSON --> CPPPARSE
    CPPPARSE --> CPPTYPE
```

**Type Encoding Examples:**

| Python Type | Encoding | Meaning |
|------------|----------|---------|
| `IntegerType(4, True)` | `"i"` | `int32_t` |
| `IntegerType(8, False)` | `"L"` | `uint64_t` |
| `PointerType()` | `"*"` | Generic pointer |
| `PointerType(IntegerType(4, True))` | `"*i"` | `int32_t*` |
| `ArrayType(IntegerType(1, False), 10)` | `"[Bx10]"` | `uint8_t[10]` |
| `StructureType([i32, i32])` | `"=0{ii}"` | `struct { int32_t, int32_t }` |
| `FunctionType(params=[i], ret=i)` | `"(ii)"` | `int32_t(int32_t)` |

Sources: [python/anvill/type.py:23-28](), [python/anvill/type.py:153-154](), [python/anvill/type.py:178-179](), [python/anvill/type.py:215-221](), [python/anvill/type.py:265-278](), [python/anvill/type.py:500-515]()

### Location Serialization

Locations specify where values reside (registers or memory):

```python
# From python/anvill/loc.py
def proto(self, arch) -> Dict[str, Any]:
    ret: Dict[str, Any] = {}
    if self._register is not None:
        ret["register"] = self._register
    elif self._mem_base_register is not None:
        ret["memory"] = {
            "register": self._mem_base_register,
            "offset": self._mem_offset,
        }
    if self._type is not None:
        ret["type"] = self._type.proto(arch)
    return ret
```

**Location Examples in JSON:**

```json
{
  "register": "RDI",
  "type": "i"
}

{
  "memory": {
    "register": "RSP",
    "offset": 8
  },
  "type": "L"
}
```

Sources: [python/anvill/loc.py:65-88](), [docs/SpecificationFormat.md:195-229]()

## Complete Data Flow

### End-to-End Workflow

```mermaid
graph TB
    subgraph "Stage 1: Binary Analysis (Python)"
        BIN["Binary<br/>(ELF/PE/Mach-O)"]
        BINJA["Binary Ninja API<br/>BNFunction.mlil"]
        IDA["IDA Pro API<br/>idaapi.get_func"]
        EXTRACT["Extract:<br/>- Function types<br/>- Parameters<br/>- Return values<br/>- Variables<br/>- Memory"]
        SPEC["Specification<br/>build specification"]
    end
    
    subgraph "Stage 2: Serialization (Python)"
        PROTO["proto() calls:<br/>- Function.proto()<br/>- Type.serialize()<br/>- Location.proto()"]
        JSON["specification.json<br/>or .pb"]
    end
    
    subgraph "Stage 3: Parsing (C++)"
        READ["Read specification<br/>MemoryBuffer"]
        PARSE["DecodeFromPB"]
        SPECIMPL["SpecificationImpl:<br/>- functions<br/>- variables<br/>- memory<br/>- symbols"]
    end
    
    subgraph "Stage 4: Provider Setup (C++)"
        TP["SpecificationTypeProvider"]
        MP["SpecificationMemoryProvider"]
        CFP["SpecificationControlFlowProvider"]
        OPTS["LifterOptions"]
    end
    
    subgraph "Stage 5: Lifting (C++)"
        LIFTER["EntityLifter"]
        FUNCLIFTER["FunctionLifter"]
        VALLIFTER["ValueLifter"]
        IR["LLVM IR"]
    end
    
    BIN --> BINJA
    BIN --> IDA
    BINJA --> EXTRACT
    IDA --> EXTRACT
    EXTRACT --> SPEC
    
    SPEC --> PROTO
    PROTO --> JSON
    
    JSON --> READ
    READ --> PARSE
    PARSE --> SPECIMPL
    
    SPECIMPL --> TP
    SPECIMPL --> MP
    SPECIMPL --> CFP
    TP --> OPTS
    MP --> OPTS
    CFP --> OPTS
    
    OPTS --> LIFTER
    SPECIMPL --> LIFTER
    LIFTER --> FUNCLIFTER
    LIFTER --> VALLIFTER
    FUNCLIFTER --> IR
    VALLIFTER --> IR
```

Sources: [bin/Decompile/Main.cpp:79-276](), [python/anvill/binja/bnfunction.py:346-377]()

### Function Declaration Flow

```mermaid
graph LR
    subgraph "Python"
        BNFUNC["bn.Function"]
        FUNC["BNFunction"]
        FPROTO["proto()"]
        FJSON["{<br/>&nbsp;'address': 0x1000,<br/>&nbsp;'parameters': [...],<br/>&nbsp;'return_values': [...],<br/>&nbsp;'calling_convention': 78<br/>}"]
    end
    
    subgraph "JSON"
        SPEC["specification.json"]
    end
    
    subgraph "C++"
        PBSPEC["::specification::Specification"]
        DECODE["DecodeFunction"]
        FDECL["FunctionDecl:<br/>- address<br/>- params (ValueDecl[])<br/>- returns (ValueDecl[])<br/>- type (llvm::FunctionType*)<br/>- calling_convention"]
        DECLARE["DeclareInModule"]
        LLVMFUNC["llvm::Function"]
    end
    
    BNFUNC --> FUNC
    FUNC --> FPROTO
    FPROTO --> FJSON
    FJSON --> SPEC
    SPEC --> PBSPEC
    PBSPEC --> DECODE
    DECODE --> FDECL
    FDECL --> DECLARE
    DECLARE --> LLVMFUNC
```

Sources: [python/anvill/function.py:99-125](), [lib/Specification.cpp:50-73](), [include/anvill/Declarations.h:185-215]()

## Architecture-Specific Handling

Both layers handle architecture-specific details, but at different levels:

### Python Architecture Abstractions

```python
# From python/anvill/arch.py
class AMD64Arch(Arch):
    def pointer_size(self) -> int:
        return 8
    
    def stack_pointer_name(self) -> Register:
        return cast(Register, "RSP")
    
    def return_address_proto(self) -> Dict:
        return {"memory": {"register": "RSP", "offset": 0}, "type": "L"}
    
    def register_family(self, reg_name: Register) -> Tuple[RegisterBounds, ...]:
        # Returns all sizes of a register (RAX, EAX, AX, AH, AL)
        return self._REG_FAMILY[self.register_name(reg_name)]
```

### C++ Architecture Usage

```cpp
// From bin/Decompile/Main.cpp
auto maybe_spec = anvill::Specification::DecodeFromPB(context, buffer);
anvill::Specification spec = maybe_spec.Value();

// Arch is embedded in the specification
auto arch = spec.Arch();  // std::shared_ptr<const remill::Arch>

// Used for lifting
anvill::LifterOptions options(arch.get(), module, type_provider, cfp, mp);
anvill::EntityLifter lifter(options);
```

The C++ backend uses `remill::Arch` for architecture-specific operations like:
- Instruction decoding
- Register semantics
- Memory access patterns
- Calling convention implementation

Sources: [python/anvill/arch.py:333-377](), [bin/Decompile/Main.cpp:113-160](), [lib/Specification.cpp:265-314]()

## Design Rationale

### Why Two Languages?

| Concern | Python Layer | C++ Layer |
|---------|-------------|-----------|
| **Development Velocity** | Rapid prototyping, easy debugging | Not applicable |
| **Platform Integration** | Native Python APIs (Binary Ninja, IDA) | Would require bindings |
| **Performance** | Less critical for analysis | Critical for lifting thousands of functions |
| **LLVM Integration** | Complex C++ API | Native C++ API access |
| **Flexibility** | Easy to experiment with extraction strategies | Stable, optimized implementation |

### Benefits of This Architecture

1. **Decoupling**: Python analysis tools can change without modifying C++ lifting code
2. **Testability**: Specifications are serializable artifacts that can be version-controlled
3. **Portability**: Specifications can be generated by any tool (Python, Ghidra plugin, custom scripts)
4. **Performance**: Only the performance-critical lifting runs in C++
5. **Debugging**: Intermediate JSON makes it easy to inspect/modify specifications

### Specification as Contract

The JSON/Protobuf specification serves as a formal contract between layers:

```mermaid
graph LR
    subgraph "Producers"
        BINJA["Binary Ninja"]
        IDA["IDA Pro"]
        GHIDRA["Ghidra"]
        CUSTOM["Custom Tool"]
    end
    
    subgraph "Contract"
        SPEC["Specification<br/>Format"]
    end
    
    subgraph "Consumers"
        ANVILL["anvill-decompile-spec"]
        REOPT["Reoptimization Tools"]
        ANALYSIS["Analysis Tools"]
    end
    
    BINJA --> SPEC
    IDA --> SPEC
    GHIDRA --> SPEC
    CUSTOM --> SPEC
    
    SPEC --> ANVILL
    SPEC --> REOPT
    SPEC --> ANALYSIS
```

Any tool that produces valid specifications can use Anvill for lifting, and any tool that consumes specifications can process Anvill's output.

Sources: [docs/SpecificationFormat.md:1-483](), [setup.py:1-35]()

## Summary

| Aspect | Python Frontend | Serialization | C++ Backend |
|--------|----------------|---------------|-------------|
| **Purpose** | Extract program metadata | Transfer data | Lift to LLVM IR |
| **Key Classes** | `Function`, `Variable`, `Type`, `Arch` | JSON/Protobuf | `FunctionDecl`, `EntityLifter` |
| **Platform** | Binary Ninja, IDA Pro | File system | LLVM, Remill |
| **Performance** | Less critical | N/A | Performance-critical |
| **Complexity** | Binary analysis integration | Format specification | Code generation |

The language layer separation enables Anvill to combine the flexibility of Python for binary analysis with the performance of C++ for code lifting, while maintaining a clean contract through the specification format.

Sources: [python/anvill/__init__.py:1-22](), [bin/Decompile/Main.cpp:1-277](), [lib/Specification.cpp:1-496]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/options.cmake](cmake/options.cmake)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)

</details>



This page provides practical instructions for installing and running Anvill for the first time. It covers the prerequisites, an overview of installation methods, and a basic workflow to perform your first decompilation. For detailed build instructions, see [Building from Source](#3.1). For Docker usage, see [Using Docker Images](#3.2). For package installation, see [Installation and Distribution](#3.3).

## Purpose and Scope

Anvill is a specification-based binary decompiler that lifts machine code to LLVM IR. To use Anvill, you need to:

1. Install the system (either by building from source, using Docker, or installing pre-built packages)
2. Generate a specification from a binary using a reverse engineering platform (Binary Ninja or Ghidra)
3. Run the decompiler to produce LLVM IR from the specification

This page focuses on installation and the end-to-end workflow. For details on the specification generation process, see [Specification Generation](#4.1). For information on the Python frontend and platform integrations, see [Python Frontend](#5).

Sources: [README.md:1-132]()

## Prerequisites

Before installing Anvill, ensure the following dependencies are available:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| Git | Latest | Source code management and submodules |
| CMake | 3.19+ | Build system configuration |
| Python | 3.8+ | Specification generation frontend |
| LLVM | 14 or 15 | IR generation and optimization |
| Clang | 12.0+ | C++ compiler |
| Remill | Latest | Instruction semantics library |
| Ninja | Latest | Build execution |

Additional dependencies are provided by the [cxx-common](https://github.com/lifting-bits/cxx-common) repository, which includes pre-built packages of XED, gflags, glog, Z3, doctest, and other libraries for supported platforms.

### Supported Platforms

- **Linux**: Ubuntu 20.04 (primary support)
- **macOS**: macOS 11 Big Sur (tested with Xcode 13.0)
- **Architectures**: x86_64 (amd64), ARM64 (aarch64)

Sources: [README.md:31-43](), [CMakeLists.txt:9-34](), [.github/workflows/build.yml:50-58]()

## Installation Methods

```mermaid
graph TB
    USER[User]
    
    subgraph "Installation Options"
        SOURCE["Build from Source<br/>(Section 3.1)"]
        DOCKER["Use Docker Images<br/>(Section 3.2)"]
        PACKAGES["Install Packages<br/>(Section 3.3)"]
    end
    
    subgraph "Source Build Path"
        CLONE["git clone<br/>git submodule update"]
        DEPS["Download cxx-common<br/>vcpkg packages"]
        BUILD_REMILL["cmake + ninja<br/>build remill"]
        BUILD_ANVILL["cmake + ninja<br/>build anvill"]
        INSTALL["make install or<br/>cpack packaging"]
    end
    
    subgraph "Docker Path"
        PULL["docker pull OR<br/>docker build"]
        RUN["docker run with<br/>volume mounts"]
    end
    
    subgraph "Package Path"
        DOWNLOAD["Download .deb/.rpm/.tar.gz<br/>from GitHub Releases"]
        PKG_INSTALL["dpkg -i / rpm -i / tar xzf"]
    end
    
    subgraph "Result"
        BINARY["anvill-decompile-spec<br/>command available"]
        PYTHON["Python modules<br/>in site-packages"]
    end
    
    USER --> SOURCE
    USER --> DOCKER
    USER --> PACKAGES
    
    SOURCE --> CLONE
    CLONE --> DEPS
    DEPS --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> INSTALL
    
    DOCKER --> PULL
    PULL --> RUN
    
    PACKAGES --> DOWNLOAD
    DOWNLOAD --> PKG_INSTALL
    
    INSTALL --> BINARY
    INSTALL --> PYTHON
    RUN --> BINARY
    PKG_INSTALL --> BINARY
    PKG_INSTALL --> PYTHON
```

**Diagram: Installation Pathways**

Anvill offers three primary installation methods:

### 1. Building from Source

Recommended for development or when targeting unsupported platforms. Requires manual dependency management and compilation. See [Building from Source](#3.1) for complete instructions.

**Key files**: [scripts/build.sh:1-472](), [scripts/build-preset.sh:1-160](), [CMakeLists.txt:1-75]()

### 2. Using Docker Images

Recommended for quick evaluation or containerized deployments. Pre-built Docker images include all dependencies and are available for multiple LLVM versions.

**Key files**: [Dockerfile:1-137]()

### 3. Installing Packages

Recommended for production use on supported platforms. Pre-compiled packages (.deb, .rpm, .tar.gz) are available from GitHub Releases and include both native binaries and Python modules.

**Key files**: [.github/workflows/build.yml:338-402]()

Sources: [README.md:44-116](), [Dockerfile:1-137](), [.github/workflows/build.yml:27-667]()

## Quick Start: Local Build

This section provides a minimal example for building and installing Anvill on Ubuntu 20.04.

### Step 1: Install System Dependencies

```bash
# Update package lists
sudo apt-get update

# Install baseline dependencies
sudo apt-get install -y \
    git \
    python3.8 \
    python3-pip \
    python3.8-venv \
    wget \
    curl \
    build-essential \
    cmake \
    ninja-build \
    ccache \
    lsb-release \
    zlib1g-dev
```

Sources: [README.md:47-73](), [.github/workflows/build.yml:118-128]()

### Step 2: Clone Repository and Submodules

```bash
# Clone Anvill
git clone https://github.com/lifting-bits/anvill.git
cd anvill

# Initialize submodules (includes Remill and lifting-tools-ci)
git submodule update --init --recursive
```

The repository includes two submodules defined in [.gitmodules:1-8]():
- `remill` - Instruction semantics library
- `libraries/lifting-tools-ci` - CI testing infrastructure

Sources: [README.md:78-82](), [.gitmodules:1-8](), [.github/workflows/build.yml:130-136]()

### Step 3: Build Using Presets

The recommended build method uses CMake presets, which require setting environment variables:

```bash
# Set required environment variables
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/anvill
export VCPKG_TARGET_TRIPLET=x64-linux-rel

# Build using preset script (builds Remill, then Anvill)
./scripts/build-preset.sh debug

# Or for release build
./scripts/build-preset.sh release
```

The preset system uses configuration defined in [CMakePresets.json:1-135](), which provides named configurations for different architectures (x64, arm64) and build types (debug, release).

Sources: [scripts/build-preset.sh:1-160](), [CMakePresets.json:8-94](), [.github/workflows/build.yml:262-327]()

### Step 4: Alternative - Manual Build

For more control, you can manually configure and build:

```bash
# Download cxx-common dependencies
# (This step is automated by scripts/build.sh)
LLVM_VERSION=15
CXX_COMMON_VERSION=0.2.16
wget https://github.com/lifting-bits/cxx-common/releases/download/v${CXX_COMMON_VERSION}/vcpkg_ubuntu-20.04_llvm-${LLVM_VERSION}_amd64.tar.xz
tar xf vcpkg_ubuntu-20.04_llvm-${LLVM_VERSION}_amd64.tar.xz

# Build Remill first
mkdir remill-build && cd remill-build
cmake ../remill \
    -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE=$(pwd)/../vcpkg_ubuntu-20.04_llvm-15_amd64/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
    -DCMAKE_INSTALL_PREFIX=/usr/local
cmake --build . --target install
cd ..

# Build Anvill
mkdir anvill-build && cd anvill-build
cmake .. \
    -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE=$(pwd)/../vcpkg_ubuntu-20.04_llvm-15_amd64/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
    -Dremill_DIR=/usr/local/lib/cmake/remill \
    -DANVILL_ENABLE_TESTS=true \
    -DANVILL_ENABLE_INSTALL=true \
    -DCMAKE_INSTALL_PREFIX=/usr/local
cmake --build . --target install
```

Sources: [scripts/build.sh:105-254](), [.github/workflows/build.yml:221-316]()

## Quick Start: Docker

For the fastest setup, use the pre-built Docker images:

```bash
# Build the Docker image (or pull from registry)
docker build . \
    -t anvill-llvm15-ubuntu20.04-amd64 \
    -f Dockerfile \
    --target=dist \
    --build-arg UBUNTU_VERSION=20.04 \
    --build-arg ARCH=amd64 \
    --build-arg LLVM_VERSION=15

# Run Anvill in a container
docker run -it \
    -v /path/to/specifications:/anvill/local \
    anvill-llvm15-ubuntu20.04-amd64 \
    --spec /anvill/local/program.json \
    --bc_out /anvill/local/program.bc
```

The Dockerfile defines multiple stages and targets:

```mermaid
graph LR
    BASE["base stage<br/>FROM ubuntu:20.04<br/>runtime deps"]
    DEPS["deps stage<br/>FROM cxx-common-vcpkg-builder<br/>build deps + vcpkg"]
    BUILD["build stage<br/>COPY source<br/>cmake + build"]
    DIST["dist target<br/>final image<br/>ENTRYPOINT anvill-decompile-spec"]
    BINJA["binja target<br/>dist + Binary Ninja<br/>spec-entrypoint.sh"]
    
    BASE --> DEPS
    DEPS --> BUILD
    BUILD --> DIST
    DIST --> BINJA
```

**Diagram: Docker Build Stages**

Sources: [Dockerfile:1-137](), [README.md:104-116](), [.github/workflows/build.yml:736-754]()

## CMake Build Options

The build system provides several configuration options via [cmake/options.cmake:1-29]():

| Option | Default | Description |
|--------|---------|-------------|
| `ANVILL_ENABLE_INSTALL` | ON | Enable install targets for native and Python components |
| `ANVILL_ENABLE_PYTHON3_LIBS` | ON | Build Python 3 libraries |
| `ANVILL_INSTALL_PYTHON3_LIBS` | OFF | Install Python libs to local machine at build time |
| `ANVILL_ENABLE_TESTS` | ON | Build and enable unit tests |
| `ANVILL_ENABLE_SANITIZERS` | OFF | Enable sanitizers (may not work with vcpkg) |
| `CMAKE_BUILD_TYPE` | RelWithDebInfo | Build configuration (Debug/Release/RelWithDebInfo) |

Example usage:

```bash
cmake .. \
    -DANVILL_ENABLE_TESTS=true \
    -DCMAKE_BUILD_TYPE=Debug \
    -DANVILL_ENABLE_SANITIZERS=true
```

Sources: [cmake/options.cmake:1-29](), [CMakeLists.txt:62-74]()

## Running Tests

After building with `ANVILL_ENABLE_TESTS=true`, run the test suite:

```bash
# From the build directory
cd anvill-build
ctest -V

# Or with CTest output on failure
CTEST_OUTPUT_ON_FAILURE=1 ctest -V
```

The test suite includes:
- Unit tests using doctest framework ([CMakeLists.txt:29]())
- Integration tests in `tests/` directory
- Roundtrip tests with AnghaBench-1K and AMP Challenge Binaries (when available)

Sources: [CMakeLists.txt:62-74](), [README.md:99-102](), [.github/workflows/build.yml:328-336]()

## First Decompilation Example

```mermaid
graph LR
    BINARY["Binary Executable<br/>example.elf"]
    GHIDRA["Ghidra + irene3 plugin<br/>OR<br/>Binary Ninja"]
    SPEC["Specification JSON<br/>example.json"]
    ANVILL["anvill-decompile-spec"]
    BC["LLVM Bitcode<br/>example.bc"]
    LL["LLVM IR<br/>example.ll"]
    
    BINARY --> GHIDRA
    GHIDRA --> SPEC
    SPEC --> ANVILL
    ANVILL --> BC
    ANVILL --> LL
```

**Diagram: End-to-End Decompilation Workflow**

### Generate Specification (Using Ghidra)

```bash
# Assuming Ghidra is installed and irene3 plugin is configured
# Use Ghidra to analyze binary and export specification
ghidra-headless /path/to/project ProjectName \
    -import /path/to/binary \
    -postScript ExportAnvillSpec.java output_spec.json
```

Note: The main branch requires Ghidra with the irene3 plugin for specification generation. For Binary Ninja support, see the `binja-final-version` tag.

Sources: [README.md:18-21](), [.github/workflows/build.yml:157-182]()

### Decompile the Specification

```bash
# Basic usage
anvill-decompile-spec \
    --spec output_spec.json \
    --bc_out lifted.bc \
    --ir_out lifted.ll

# With additional options
anvill-decompile-spec \
    --spec output_spec.json \
    --bc_out lifted.bc \
    --ir_out lifted.ll \
    --entry_point main \
    --add_reg_tracer
```

The `anvill-decompile-spec` binary is the main command-line tool, defined as the Docker entrypoint in [Dockerfile:119]() and built from sources in `bin/` directory.

For complete command-line reference, see [Command-Line Tools](#9.1).

Sources: [Dockerfile:119](), [README.md:1-11]()

## Verification

After installation, verify that Anvill is working:

```bash
# Check that the binary is in PATH
which anvill-decompile-spec

# Verify version and build info
anvill-decompile-spec --version

# Check Python module installation
python3 -c "import anvill; print(anvill.__file__)"

# Run a simple test (if built with tests enabled)
cd anvill-build && ctest -R simple
```

Sources: [.github/workflows/build.yml:362-365](), [Dockerfile:108-110]()

## Troubleshooting Common Issues

### CMake Cannot Find Remill

Ensure the `remill_DIR` variable points to the correct installation:

```bash
cmake .. -Dremill_DIR=/usr/local/lib/cmake/remill
```

Sources: [README.md:97](), [CMakeLists.txt:34]()

### VCPKG Dependency Issues

The build system relies heavily on vcpkg packages from cxx-common. Ensure:
1. The correct cxx-common version is downloaded for your platform
2. `CMAKE_TOOLCHAIN_FILE` points to the vcpkg toolchain
3. `VCPKG_TARGET_TRIPLET` matches your platform (e.g., `x64-linux-rel`)

Sources: [scripts/build.sh:106-227](), [Dockerfile:43-48]()

### Python Module Import Errors

If the Python module is not found, ensure it was installed:

```bash
# Install Python components manually
cd anvill-build
cmake --build . --target install

# Or set PYTHONPATH
export PYTHONPATH=/usr/local/lib/python3.8/site-packages:$PYTHONPATH
```

Sources: [cmake/options.cmake:20-22]()

## Next Steps

After successfully installing Anvill:

1. **Learn the specification format**: See [Specification Format](#4.2) to understand the JSON schema
2. **Explore platform integrations**: See [Binary Ninja Integration](#5.5) or [IDA Pro Integration](#5.6)
3. **Understand the decompilation pipeline**: See [Decompilation Pipeline](#4) for the complete workflow
4. **Configure optimization**: See [Optimization Pipeline](#4.4) for customization options
5. **Develop custom passes**: See [Custom LLVM Passes](#7.2) for advanced usage

For help and support, visit the #binary-lifting channel on the [Empire Hacking Slack](https://slack.empirehacking.nyc/).

Sources: [README.md:23-25]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/options.cmake](cmake/options.cmake)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)

</details>



This document provides instructions for building Anvill from source using CMake. It covers the manual build process, preset-based builds, and automated build scripts suitable for local development.

For Docker-based builds, see [Using Docker Images](#3.2). For post-build installation procedures and distribution packages, see [Installation and Distribution](#3.3). For in-depth build system internals intended for contributors, see [Build System Details](#8.1).

---

## Prerequisites

### System Requirements

Anvill has been tested on the following platforms:

| Platform | Version | Architecture |
|----------|---------|--------------|
| Ubuntu | 20.04 | x86_64, aarch64 |
| macOS | 11 (Big Sur) | x86_64, arm64 |

**Sources:** [README.md:29](), [scripts/build.sh:37-77]()

### Required Build Tools

| Tool | Minimum Version | Purpose |
|------|-----------------|---------|
| CMake | 3.19 | Build system generator |
| Ninja or Make | Latest | Build executor |
| Clang | 12.0+ | C++ compiler (required by LLVM) |
| Python | 3.8+ | For Python bindings and scripts |
| Git | Latest | Source control and submodule management |

**Sources:** [CMakeLists.txt:9](), [README.md:38-42]()

### Core Dependencies

Anvill requires the following libraries, which are typically provided via the [cxx-common](https://github.com/lifting-bits/cxx-common) VCPKG packages:

| Library | Version | Purpose |
|---------|---------|---------|
| LLVM | 14 or 15 | IR generation and optimization |
| Remill | Latest (submodule) | Instruction semantics lifting |
| XED | Latest | Intel instruction decoding |
| gflags | Latest | Command-line flag parsing |
| glog | Latest | Logging infrastructure |
| Z3 | Latest | SMT solver (used by dependencies) |
| doctest | Latest | Unit testing framework |

**Sources:** [CMakeLists.txt:25-34](), [README.md:33-42]()

---

## Getting the Source Code

Clone the repository with submodules:

```bash
git clone https://github.com/lifting-bits/anvill.git
cd anvill
git submodule update --init --recursive
```

The repository contains two critical submodules:

- **remill**: The instruction semantics library ([.gitmodules:5-7]())
- **libraries/lifting-tools-ci**: Testing and CI infrastructure ([.gitmodules:1-4]())

**Sources:** [README.md:78-82](), [.gitmodules:1-7]()

---

## Build Process Overview

The following diagram illustrates the complete build workflow from dependencies to installation:

```mermaid
flowchart TB
    START["Source Repository"]
    
    subgraph "Dependency Acquisition"
        VCPKG["Download cxx-common VCPKG<br/>Contains: LLVM, XED, gflags,<br/>glog, Z3, doctest"]
        SUBMOD["Initialize Git Submodules<br/>remill/<br/>libraries/lifting-tools-ci/"]
    end
    
    subgraph "Remill Build"
        REMILL_CONFIG["Configure Remill<br/>cmake -G Ninja<br/>-DCMAKE_TOOLCHAIN_FILE=vcpkg"]
        REMILL_BUILD["Build Remill<br/>cmake --build remill_build"]
        REMILL_INSTALL["Install Remill<br/>cmake --build --target install"]
    end
    
    subgraph "Anvill Build"
        ANVILL_CONFIG["Configure Anvill<br/>cmake -G Ninja<br/>-Dremill_DIR=path/to/remill<br/>-DCMAKE_TOOLCHAIN_FILE=vcpkg"]
        ANVILL_BUILD["Build Anvill<br/>cmake --build anvill_build"]
        ANVILL_TEST["Run Tests<br/>ctest"]
        ANVILL_INSTALL["Install Anvill<br/>cmake --build --target install"]
    end
    
    START --> VCPKG
    START --> SUBMOD
    
    VCPKG --> REMILL_CONFIG
    SUBMOD --> REMILL_CONFIG
    
    REMILL_CONFIG --> REMILL_BUILD
    REMILL_BUILD --> REMILL_INSTALL
    
    REMILL_INSTALL --> ANVILL_CONFIG
    VCPKG --> ANVILL_CONFIG
    
    ANVILL_CONFIG --> ANVILL_BUILD
    ANVILL_BUILD --> ANVILL_TEST
    ANVILL_TEST --> ANVILL_INSTALL
```

**Sources:** [.github/workflows/build.yml:221-336](), [Dockerfile:72-104](), [scripts/build.sh:229-333]()

---

## Manual Build with CMake

### Step 1: Obtain VCPKG Dependencies

Download pre-built cxx-common packages for your platform:

```bash
# Set LLVM version (14 or 15)
LLVM_VERSION=15
OS_VERSION=ubuntu-20.04  # or macos-11
ARCH=amd64  # or arm64
CXX_COMMON_VERSION=0.2.16

# Download and extract
curl -L https://github.com/lifting-bits/cxx-common/releases/download/v${CXX_COMMON_VERSION}/vcpkg_${OS_VERSION}_llvm-${LLVM_VERSION}_${ARCH}.tar.xz \
  -o vcpkg.tar.xz
tar -xJf vcpkg.tar.xz
```

**Sources:** [scripts/build.sh:105-139](), [.github/workflows/build.yml:183-213]()

### Step 2: Build Remill

Remill must be built and installed before Anvill:

```bash
mkdir remill_build && cd remill_build

cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  -DCMAKE_INSTALL_PREFIX=/usr/local \
  ../remill

cmake --build . -j$(nproc)
cmake --build . --target install
```

**Sources:** [.github/workflows/build.yml:221-258](), [Dockerfile:77-84]()

### Step 3: Configure Anvill

Configure the Anvill build with CMake:

```bash
mkdir anvill_build && cd anvill_build

cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  -Dremill_DIR=/usr/local/lib/cmake/remill \
  -Dsleigh_DIR=/usr/local/lib/cmake/sleigh \
  -DANVILL_ENABLE_TESTS=ON \
  -DANVILL_ENABLE_INSTALL=ON \
  -DCMAKE_INSTALL_PREFIX=/usr/local \
  ..
```

**Key CMake Variables:**

| Variable | Default | Description |
|----------|---------|-------------|
| `CMAKE_BUILD_TYPE` | `RelWithDebInfo` | Build type: Debug, Release, RelWithDebInfo |
| `ANVILL_ENABLE_TESTS` | `ON` | Enable unit tests |
| `ANVILL_ENABLE_INSTALL` | `ON` | Generate install targets |
| `ANVILL_ENABLE_PYTHON3_LIBS` | `ON` | Build Python 3 bindings |
| `CMAKE_INSTALL_PREFIX` | `/usr` | Installation directory |
| `remill_DIR` | (required) | Path to RemillConfig.cmake |
| `sleigh_DIR` | (required) | Path to sleighConfig.cmake |
| `VCPKG_TARGET_TRIPLET` | (required) | VCPKG triplet (e.g., x64-linux-rel) |

**Sources:** [.github/workflows/build.yml:273-291](), [cmake/options.cmake:1-29](), [CMakeLists.txt:9-74]()

### Step 4: Build Anvill

Execute the build:

```bash
cmake --build . -j$(nproc)
```

The build process compiles the following targets:

- **Libraries**: `libanvill.so` containing core lifting logic
- **Tools**: `anvill-decompile-spec`, command-line decompiler
- **Python Modules**: Python 3 bindings in `python/anvill/`
- **Tests**: Unit test executables (if `ANVILL_ENABLE_TESTS=ON`)

**Sources:** [.github/workflows/build.yml:293-301](), [CMakeLists.txt:69-74]()

### Step 5: Run Tests

Verify the build by running tests:

```bash
ctest -V
```

The test suite includes:
- Unit tests using doctest framework
- Function lifting tests
- Type parsing tests
- Calling convention tests

**Sources:** [.github/workflows/build.yml:328-336](), [CMakeLists.txt:62-74]()

### Step 6: Install

Install the built artifacts:

```bash
# System installation (requires sudo)
sudo cmake --build . --target install

# Or install to a staging directory
DESTDIR=/path/to/staging cmake --build . --target install
```

Installed components:
- Binaries: `${CMAKE_INSTALL_PREFIX}/bin/anvill-decompile-spec`
- Libraries: `${CMAKE_INSTALL_PREFIX}/lib/libanvill.so`
- Headers: `${CMAKE_INSTALL_PREFIX}/include/anvill/`
- CMake configs: `${CMAKE_INSTALL_PREFIX}/lib/cmake/anvill/`
- Python modules: `${CMAKE_INSTALL_PREFIX}/lib/python3.8/site-packages/anvill/`

**Sources:** [.github/workflows/build.yml:303-316](), [CMakeLists.txt:19-56]()

---

## Build Using CMake Presets

Anvill provides CMake presets for streamlined configuration. Presets require environment variables to be set.

### Understanding CMake Presets

The preset configuration is defined in [CMakePresets.json:1-134](). Available presets:

| Preset Name | Build Type | Architecture | Description |
|-------------|------------|--------------|-------------|
| `vcpkg-x64-dbg` | Debug | x86_64 | Debug build with frame pointers |
| `vcpkg-x64-rel` | Release | x86_64 | Optimized release build |
| `vcpkg-arm64-dbg` | Debug | ARM64 | Debug build for ARM64 |
| `vcpkg-arm64-rel` | Release | ARM64 | Optimized release for ARM64 |

**Sources:** [CMakePresets.json:8-94]()

### Using the build-preset.sh Script

The [scripts/build-preset.sh:1-160]() script automates preset-based builds:

```bash
# Set required environment variables
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install
export VCPKG_TARGET_TRIPLET=x64-linux-rel

# Build debug version
./scripts/build-preset.sh debug

# Build release version
./scripts/build-preset.sh release

# Pass additional CMake arguments
./scripts/build-preset.sh debug -- -DANVILL_ENABLE_SANITIZERS=ON
```

**Required Environment Variables:**

| Variable | Purpose | Example |
|----------|---------|---------|
| `CMAKE_TOOLCHAIN_FILE` | Path to VCPKG toolchain | `/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake` |
| `INSTALL_DIR` | Installation directory | `/opt/anvill` |
| `VCPKG_TARGET_TRIPLET` | VCPKG target triplet | `x64-linux-rel` or `x64-osx-rel` |

The script performs the following actions:
1. Validates environment variables ([scripts/build-preset.sh:13-27]())
2. Detects architecture and OS ([scripts/build-preset.sh:44-72]())
3. Configures using `cmake --preset vcpkg-${ARCH}-${BUILD_TYPE}` ([scripts/build-preset.sh:128]())
4. Builds using `cmake --build --preset ${ARCH}-${BUILD_TYPE}` ([scripts/build-preset.sh:139]())
5. Installs to `${INSTALL_DIR}/install` ([scripts/build-preset.sh:149-151]())

**Sources:** [scripts/build-preset.sh:1-160](), [CMakePresets.json:48-94]()

---

## Automated Build with build.sh

The [scripts/build.sh:1-472]() script provides a fully automated build that handles dependency download, Remill compilation, and Anvill building.

### Script Capabilities

```mermaid
flowchart LR
    INPUT["User Options<br/>--prefix<br/>--llvm-version<br/>--build-dir"]
    
    DOWNLOAD["DownloadLibraries<br/>Downloads cxx-common<br/>Extracts VCPKG packages"]
    
    BUILD_REMILL["BuildRemill<br/>Clones submodules<br/>Configures & builds Remill"]
    
    CONFIGURE["Configure<br/>Sets up Anvill CMake<br/>with remill_DIR"]
    
    BUILD["Build<br/>Compiles Anvill"]
    
    OUTPUT{"Output Mode"}
    INSTALL["Install<br/>--install flag"]
    PACKAGE["Package<br/>Creates .deb, .rpm, .tar.gz"]
    
    INPUT --> DOWNLOAD
    DOWNLOAD --> BUILD_REMILL
    BUILD_REMILL --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> OUTPUT
    OUTPUT -->|"--install"| INSTALL
    OUTPUT -->|"default"| PACKAGE
```

### Using build.sh

Basic usage:

```bash
# Default build (creates packages)
./scripts/build.sh

# Custom installation prefix
./scripts/build.sh --prefix /opt/anvill

# Different LLVM version
./scripts/build.sh --llvm-version 14

# Debug build
./scripts/build.sh --debug

# Install only (no packaging)
./scripts/build.sh --install

# Custom build directory
./scripts/build.sh --build-dir ~/custom-build
```

**Command-Line Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix PATH` | Installation directory | `/usr/local` |
| `--llvm-version N` | LLVM version (14 or 15) | `15` |
| `--build-dir PATH` | Build directory | `./anvill-build` |
| `--download-dir PATH` | Download cache directory | `../lifting-bits-downloads` |
| `--debug` | Build with debug symbols | Release build |
| `--install` | Only install, skip packaging | Package by default |
| `--extra-cmake-args "..."` | Additional CMake arguments | None |

**Sources:** [scripts/build.sh:358-469]()

### What build.sh Does

The script executes the following stages:

1. **Platform Detection** ([scripts/build.sh:141-167]())
   - Determines OS (Ubuntu, macOS, etc.)
   - Detects architecture (amd64, arm64)

2. **Dependency Download** ([scripts/build.sh:105-227]())
   - Downloads cxx-common release matching OS/LLVM version
   - Extracts to `${DOWNLOAD_DIR}`
   - Caches downloads for reuse

3. **Remill Build** ([scripts/build.sh:229-254]())
   - Initializes git submodules
   - Configures Remill with VCPKG toolchain
   - Builds and installs to `${INSTALL_DIR}`

4. **Anvill Build** ([scripts/build.sh:256-286]())
   - Configures with `remill_DIR` pointing to installed Remill
   - Uses same VCPKG toolchain as Remill
   - Builds with Ninja

5. **Installation or Packaging** ([scripts/build.sh:287-334]())
   - **Install mode** (`--install`): Installs directly to `${INSTALL_DIR}`
   - **Package mode** (default): Creates distributable packages (.deb, .rpm, .tar.gz)

**Sources:** [scripts/build.sh:21-472]()

---

## Build Configuration Reference

### CMake Options

The following table lists all CMake options defined in [cmake/options.cmake:1-29]():

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `CMAKE_BUILD_TYPE` | STRING | `RelWithDebInfo` | Build type: Debug, Release, RelWithDebInfo, MinSizeRel |
| `ANVILL_ENABLE_INSTALL` | BOOL | `ON` | Enable install targets for both C++ and Python components |
| `ANVILL_ENABLE_PYTHON3_LIBS` | BOOL | `ON` | Build Python 3 libraries |
| `ANVILL_INSTALL_PYTHON3_LIBS` | BOOL | `OFF` | Install Python libs locally at build time (for development) |
| `ANVILL_ENABLE_TESTS` | BOOL | `ON` | Build and enable test targets |
| `ANVILL_ENABLE_SANITIZERS` | BOOL | `OFF` | Enable address/undefined behavior sanitizers |
| `CMAKE_INSTALL_PREFIX` | PATH | `/usr` | Installation prefix directory |

**Sources:** [cmake/options.cmake:1-29]()

### VCPKG Target Triplets

VCPKG triplets control the build configuration for dependencies:

| Platform | Debug Triplet | Release Triplet |
|----------|---------------|-----------------|
| Linux x86_64 | `x64-linux` | `x64-linux-rel` |
| Linux ARM64 | `arm64-linux` | `arm64-linux-rel` |
| macOS x86_64 | `x64-osx` | `x64-osx-rel` |
| macOS ARM64 | `arm64-osx` | `arm64-osx-rel` |

Release triplets (`*-rel`) are optimized and lack debug symbols, resulting in smaller binaries and faster builds.

**Sources:** [scripts/build.sh:202-215](), [CMakePresets.json:53]()

---

## Build Output Artifacts

### C++ Components

After building, the following C++ artifacts are generated:

```mermaid
graph TB
    BUILD_DIR["Build Directory<br/>(anvill_build/)"]
    
    subgraph "Libraries"
        LIBANVILL["libanvill.so<br/>Core lifting library<br/>Contains EntityLifter,<br/>FunctionLifter, etc."]
    end
    
    subgraph "Executables"
        DECOMPILE["anvill-decompile-spec<br/>CLI decompiler tool<br/>Reads JSON specs,<br/>outputs LLVM IR"]
    end
    
    subgraph "Tests"
        UNIT_TESTS["Unit test executables<br/>(if ANVILL_ENABLE_TESTS=ON)"]
    end
    
    BUILD_DIR --> LIBANVILL
    BUILD_DIR --> DECOMPILE
    BUILD_DIR --> UNIT_TESTS
```

**Sources:** [CMakeLists.txt:69-74]()

### Python Components

Python modules are built in the source tree under `python/anvill/`:

- `python/anvill/__init__.py`: Package initialization
- `python/anvill/program.py`: Specification class
- `python/anvill/function.py`: Function representation
- `python/anvill/type.py`: Type system
- `python/anvill/arch.py`: Architecture abstractions
- Platform integrations under `python/anvill/binja/` and `python/anvill/ida/`

**Sources:** High-level architecture diagram (Diagram 5)

---

## Verifying the Build

### Running Unit Tests

Execute the test suite:

```bash
cd anvill_build
ctest -V  # Verbose output
ctest -j$(nproc)  # Parallel execution
```

Test failures will output detailed error messages. Common test categories:
- Type parsing and encoding tests
- Function signature tests
- Calling convention tests
- Lifting transformation tests

**Sources:** [.github/workflows/build.yml:328-336](), [README.md:99-102]()

### Testing the CLI Tool

Verify the `anvill-decompile-spec` binary:

```bash
# From build directory
./bin/anvill-decompile-spec --help

# After installation
anvill-decompile-spec --version
```

**Sources:** [README.md:118-131]()

---

## Common Build Issues

### Issue: VCPKG Toolchain Not Found

**Symptom:**
```
CMake Error: CMAKE_TOOLCHAIN_FILE not set
```

**Solution:**
Ensure `CMAKE_TOOLCHAIN_FILE` points to the VCPKG toolchain:
```bash
-DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
```

**Sources:** [scripts/build-preset.sh:14-19]()

### Issue: Remill Not Found

**Symptom:**
```
CMake Error: Could not find a package configuration file provided by "remill"
```

**Solution:**
Remill must be installed first and `-Dremill_DIR` must point to its CMake config:
```bash
-Dremill_DIR=/usr/local/lib/cmake/remill
```

**Sources:** [.github/workflows/build.yml:286](), [README.md:97]()

### Issue: LLVM Version Mismatch

**Symptom:**
```
undefined reference to LLVM symbols
```

**Solution:**
Ensure all components (VCPKG packages, Remill, Anvill) use the same LLVM version:
- Use matching `llvm-14` or `llvm-15` in cxx-common package name
- Configure all components with the same VCPKG toolchain file

**Sources:** [scripts/build.sh:338-356]()

### Issue: Python Module Import Failures

**Symptom:**
```python
ImportError: No module named 'anvill'
```

**Solution:**
Install Python modules or add to PYTHONPATH:
```bash
# Install system-wide
sudo cmake --build . --target install

# Or set PYTHONPATH
export PYTHONPATH=/path/to/install/lib/python3.8/site-packages:$PYTHONPATH
```

**Sources:** [cmake/options.cmake:20-22]()

---

## Next Steps

After successfully building Anvill:

- For Docker-based workflows, see [Using Docker Images](#3.2)
- For installation and packaging details, see [Installation and Distribution](#3.3)
- For development and contributing, see [Build System Details](#8.1)
- To run integration tests, see [Testing and Benchmarking](#8.3)
- For command-line usage, see [Command-Line Tools](#9.1)

---

# Page: Using Docker Images

# Using Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ci/BinaryNinja-headless.zip.gpg](ci/BinaryNinja-headless.zip.gpg)
- [scripts/build.sh](scripts/build.sh)
- [scripts/emit-artifact.sh](scripts/emit-artifact.sh)

</details>



This page explains how to use Anvill's Docker images for decompilation workflows. Docker images provide a pre-configured environment with all dependencies installed, eliminating the need to build Anvill from source. For information about building from source, see [Building from Source](#3.1).

Anvill provides two Docker image variants: a default distribution image (`dist`) for general decompilation tasks, and a Binary Ninja integration image (`binja`) for specification generation workflows that require Binary Ninja headless.

## Docker Image Variants

Anvill's Docker build produces two distinct image targets, each serving different use cases in the decompilation pipeline.

```mermaid
graph LR
    subgraph "Base Images"
        BASE["base<br/>Runtime dependencies<br/>Ubuntu + LLVM + Python"]
        DEPS["deps<br/>Build dependencies<br/>vcpkg + cxx-common"]
    end
    
    subgraph "Build Stage"
        BUILD["build<br/>Compiles Remill + Anvill<br/>Runs tests"]
    end
    
    subgraph "Distribution Images"
        DIST["dist (default)<br/>anvill-decompile-spec<br/>For consuming specifications"]
        BINJA["binja<br/>docker-spec-entrypoint.sh<br/>For Binary Ninja workflows"]
    end
    
    BASE --> DEPS
    DEPS --> BUILD
    BUILD --> DIST
    DIST --> BINJA
    
    style DIST fill:#e1f5ff
    style BINJA fill:#ffe1e1
```

**Sources:** [Dockerfile:1-137]()

### dist Image (Default)

The `dist` image is the default target and provides a minimal runtime environment for decompiling existing specifications.

| Feature | Value |
|---------|-------|
| Base Stage | `base` (Ubuntu 20.04) |
| Entrypoint | `anvill-decompile-spec` |
| Working Directory | `/anvill/local` |
| Install Path | `/opt/trailofbits` |
| Use Case | Decompiling `.json` or `.pb` specifications to LLVM IR |

The image includes the compiled `anvill-decompile-spec` binary and required runtime libraries. It is optimized for consuming pre-generated specifications and producing LLVM bitcode or IR output.

**Sources:** [Dockerfile:105-120]()

### binja Image (Binary Ninja Integration)

The `binja` image extends `dist` with support for Binary Ninja headless integration, enabling specification generation within the container.

| Feature | Value |
|---------|-------|
| Base Stage | `dist` |
| Entrypoint | `/opt/trailofbits/docker-spec-entrypoint.sh` |
| Virtual Environment | `/opt/trailofbits/venv` |
| Additional Tools | `gpg`, `unzip` |
| Use Case | End-to-end decompilation from binary to IR |

This image is designed for workflows where specifications are generated from binaries using Binary Ninja's API, then immediately decompiled. The custom entrypoint script handles Python environment activation and Binary Ninja license configuration.

**Sources:** [Dockerfile:122-133]()

## Building Docker Images Locally

To build Docker images locally, use the provided build arguments to customize LLVM version, Ubuntu version, and target architecture.

### Build Command Structure

```bash
docker build . \
  -t anvill-llvm${LLVM}-ubuntu${UBUNTU}-${ARCH} \
  -f Dockerfile \
  --target=${TARGET} \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg ARCH=${ARCH} \
  --build-arg LLVM_VERSION=${LLVM}
```

**Sources:** [README.md:104-116]()

### Build Arguments

The Dockerfile accepts the following build-time arguments to parameterize the build:

| Argument | Default | Options | Description |
|----------|---------|---------|-------------|
| `LLVM_VERSION` | `15` | `14`, `15` | LLVM toolchain version |
| `UBUNTU_VERSION` | `20.04` | `20.04` | Base Ubuntu image version |
| `ARCH` | `amd64` | `amd64` | Target architecture |
| `CXX_COMMON_VERSION` | `0.2.16` | Version string | cxx-common dependency version |
| `--target` | `dist` | `dist`, `binja` | Output image variant |

**Sources:** [Dockerfile:1-7](), [Dockerfile:135-136]()

### Example: Building the Default Image

Build the default `dist` image with LLVM 15 on Ubuntu 20.04:

```bash
ARCH=amd64
UBUNTU_VERSION=20.04
LLVM=15

docker build . \
  -t anvill-llvm${LLVM}-ubuntu${UBUNTU_VERSION}-${ARCH} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU_VERSION} \
  --build-arg ARCH=${ARCH} \
  --build-arg LLVM_VERSION=${LLVM}
```

**Sources:** [README.md:108-116]()

### Example: Building the Binary Ninja Image

Build the `binja` target for Binary Ninja integration:

```bash
docker build . \
  -t anvill-binja-llvm15-ubuntu20.04-amd64 \
  -f Dockerfile \
  --target=binja \
  --build-arg UBUNTU_VERSION=20.04 \
  --build-arg ARCH=amd64 \
  --build-arg LLVM_VERSION=15
```

**Sources:** [Dockerfile:122-133]()

## Multi-Stage Build Architecture

The Docker build uses a multi-stage architecture to minimize final image size while supporting complex build requirements.

```mermaid
graph TB
    subgraph "Stage 1: base"
        BASE_APT["apt-get install<br/>git, curl, python3<br/>cmake, unzip"]
        BASE_RUNTIME["Runtime libraries<br/>libdbus-1-3"]
    end
    
    subgraph "Stage 2: deps"
        DEPS_BASE["FROM cxx-common-vcpkg-builder"]
        DEPS_DOWNLOAD["Download cxx-common<br/>LLVM + vcpkg packages"]
        DEPS_EXTRACT["Extract to<br/>/dependencies/vcpkg_*"]
    end
    
    subgraph "Stage 3: build"
        BUILD_VENV["Create virtualenv<br/>/opt/trailofbits/venv"]
        BUILD_REMILL["Build Remill<br/>cmake + ninja"]
        BUILD_ANVILL["Build Anvill<br/>cmake + ninja"]
        BUILD_TEST["Run CTest<br/>CTEST_OUTPUT_ON_FAILURE=1"]
    end
    
    subgraph "Stage 4: dist"
        DIST_COPY["COPY --from=build<br/>/opt/trailofbits"]
        DIST_ENTRYPOINT["ENTRYPOINT<br/>anvill-decompile-spec"]
        DIST_WORKDIR["WORKDIR<br/>/anvill/local"]
    end
    
    subgraph "Stage 5: binja"
        BINJA_VENV["Setup virtualenv<br/>ENV VIRTUAL_ENV"]
        BINJA_ENTRYPOINT["ENTRYPOINT<br/>docker-spec-entrypoint.sh"]
    end
    
    BASE_APT --> BASE_RUNTIME
    DEPS_BASE --> DEPS_DOWNLOAD
    DEPS_DOWNLOAD --> DEPS_EXTRACT
    DEPS_EXTRACT --> BUILD_VENV
    BUILD_VENV --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> BUILD_TEST
    BUILD_TEST --> DIST_COPY
    DIST_COPY --> DIST_ENTRYPOINT
    DIST_ENTRYPOINT --> DIST_WORKDIR
    DIST_WORKDIR --> BINJA_VENV
    BINJA_VENV --> BINJA_ENTRYPOINT
    
    style DIST_COPY fill:#e1f5ff
    style BUILD_TEST fill:#e1ffe1
```

**Sources:** [Dockerfile:11-137]()

### Dependency Management

The build stage downloads pre-compiled dependencies from the cxx-common release:

```bash
# Downloaded in deps stage
curl -L https://github.com/lifting-bits/cxx-common/releases/download/v${CXX_COMMON_VERSION}/vcpkg_ubuntu-${UBUNTU_VERSION}_llvm-${LLVM_VERSION}_amd64.tar.xz
```

The archive is extracted to `/dependencies/vcpkg_*` and contains:
- LLVM toolchain binaries and libraries
- vcpkg-managed C++ dependencies (Remill, Sleigh, etc.)
- CMake configuration files for vcpkg triplets

**Sources:** [Dockerfile:43-48]()

### Build Configuration

Both Remill and Anvill are configured using CMake with vcpkg toolchain files:

```bash
# Remill configuration (line 77-84)
cmake -G Ninja -B build -S /anvill/remill \
    -DREMILL_ENABLE_INSTALL=true \
    -DCMAKE_INSTALL_PREFIX=/opt/trailofbits \
    -DCMAKE_TOOLCHAIN_FILE=/dependencies/vcpkg_*/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel

# Anvill configuration (line 90-100)
cmake -G Ninja -B build -S . \
    -DANVILL_ENABLE_INSTALL=true \
    -DANVILL_ENABLE_TESTS=true \
    -Dremill_DIR=/opt/trailofbits/cmake/remill \
    -DCMAKE_INSTALL_PREFIX=/opt/trailofbits \
    -DCMAKE_TOOLCHAIN_FILE=/dependencies/vcpkg_*/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel
```

**Sources:** [Dockerfile:77-100]()

## Using the Default (dist) Image

The default image is designed for interactive specification decompilation. Mount a directory containing specification files and execute `anvill-decompile-spec`.

### Basic Usage

The default entrypoint is `anvill-decompile-spec`, so command-line arguments are passed directly:

```bash
docker run --rm -v $(pwd):/anvill/local \
  anvill-llvm15-ubuntu20.04-amd64 \
  --spec input.json \
  --bc_out output.bc \
  --ir_out output.ll
```

**Sources:** [Dockerfile:119]()

### Volume Mounting

The working directory inside the container is `/anvill/local`, designed for mounting local directories:

```bash
# Mount current directory
docker run --rm -v $(pwd):/anvill/local anvill-llvm15-ubuntu20.04-amd64 --spec spec.json --ir_out out.ll

# Mount specific directory
docker run --rm -v /path/to/specs:/anvill/local anvill-llvm15-ubuntu20.04-amd64 --spec /anvill/local/spec.json --ir_out /anvill/local/out.ll
```

**Sources:** [Dockerfile:113]()

### Environment Variables

The `dist` image sets environment variables for LLVM version discovery:

| Variable | Value | Purpose |
|----------|-------|---------|
| `PATH` | `/opt/trailofbits/bin:${PATH}` | Access to Anvill binaries |
| `LLVM_VERSION_NUM` | `${LLVM_VERSION}` (e.g., `15`) | Numeric LLVM version |
| `LLVM_VERSION` | `llvm${LLVM_VERSION}` (e.g., `llvm15`) | Prefixed LLVM version string |

**Sources:** [Dockerfile:108-110]()

### Interactive Shell

Override the entrypoint to access a shell for debugging or exploration:

```bash
docker run --rm -it --entrypoint /bin/bash \
  -v $(pwd):/anvill/local \
  anvill-llvm15-ubuntu20.04-amd64

# Inside container
root@container:/anvill/local# anvill-decompile-spec --help
root@container:/anvill/local# ls /opt/trailofbits/bin
```

**Sources:** [Dockerfile:119]()

## Using the Binary Ninja (binja) Image

The `binja` image requires additional configuration for Binary Ninja licensing and provides a custom entrypoint script.

### Entrypoint Script

The `binja` target uses a custom entrypoint at `/opt/trailofbits/docker-spec-entrypoint.sh` that:

1. Activates the Python virtual environment at `/opt/trailofbits/venv`
2. Configures Binary Ninja licensing (if credentials are provided)
3. Executes the user-specified command

**Sources:** [Dockerfile:131-132](), [scripts/docker-spec-entrypoint.sh]()

### Environment Variables

The `binja` image requires the `VIRTUAL_ENV` variable for Python package management:

```bash
VIRTUAL_ENV=/opt/trailofbits/venv
```

This virtual environment contains the Anvill Python package and its dependencies for specification generation.

**Sources:** [Dockerfile:124]()

### Binary Ninja Licensing

To use the `binja` image with Binary Ninja headless, mount a Binary Ninja license file or provide credentials via environment variables:

```bash
# With license file
docker run --rm \
  -v $(pwd):/anvill/local \
  -v ~/.binaryninja/license.dat:/root/.binaryninja/license.dat:ro \
  anvill-binja-llvm15-ubuntu20.04-amd64 \
  python3 -m anvill --bin binary.elf --spec out.json

# With environment variables (if supported by Binary Ninja)
docker run --rm \
  -e BINJA_LICENSE_KEY=your_key \
  -v $(pwd):/anvill/local \
  anvill-binja-llvm15-ubuntu20.04-amd64 \
  python3 -m anvill --bin binary.elf --spec out.json
```

**Sources:** [Dockerfile:122-133]()

## CI/CD Docker Builds

The GitHub Actions workflow builds and publishes Docker images automatically.

```mermaid
graph LR
    subgraph "Trigger Events"
        PUSH["Push to branch"]
        TAG["Tag push"]
        PR["Pull Request"]
    end
    
    subgraph "Build Matrix"
        MATRIX["Build Matrix<br/>LLVM: 14, 15<br/>Ubuntu: 20.04"]
    end
    
    subgraph "Build Process"
        CHECKOUT["actions/checkout<br/>with submodules"]
        DOCKER_BUILD["docker build<br/>--target=dist"]
        DOCKER_TAG["Tag as<br/>docker.pkg.github.com/.../anvill-llvm*"]
    end
    
    subgraph "Artifacts"
        GITHUB_PKG["GitHub Packages<br/>Container Registry"]
    end
    
    PUSH --> MATRIX
    TAG --> MATRIX
    PR --> MATRIX
    MATRIX --> CHECKOUT
    CHECKOUT --> DOCKER_BUILD
    DOCKER_BUILD --> DOCKER_TAG
    DOCKER_TAG --> GITHUB_PKG
```

**Sources:** [.github/workflows/build.yml:736-754]()

### Build Matrix

The CI builds multiple image variants:

| LLVM Version | Ubuntu Version | Target | Image Tag Pattern |
|--------------|----------------|--------|-------------------|
| 14 | 20.04 | dist | `anvill-llvm14-ubuntu20.04-amd64:latest` |
| 15 | 20.04 | dist | `anvill-llvm15-ubuntu20.04-amd64:latest` |

**Sources:** [.github/workflows/build.yml:742-746]()

### Docker Build Command

The CI uses this build command:

```bash
docker build . \
  -t docker.pkg.github.com/lifting-bits/anvill/anvill-llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}:latest \
  -f Dockerfile \
  --target=dist \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg ARCH=${ARCH} \
  --build-arg LLVM_VERSION=${LLVM}
```

**Sources:** [.github/workflows/build.yml:752-753]()

## Image Installation Layout

Both image variants install Anvill components to `/opt/trailofbits` following this structure:

```
/opt/trailofbits/
├── bin/
│   ├── anvill-decompile-spec      # Main decompilation tool
│   └── anvill-specify-bitcode     # Bitcode specification tool
├── lib/
│   ├── cmake/
│   │   ├── anvill/                # Anvill CMake config
│   │   └── remill/                # Remill CMake config
│   └── libanvill*.so              # Anvill shared libraries
├── include/
│   └── anvill/                    # C++ headers
└── venv/                          # Python virtual environment (binja only)
    ├── bin/
    │   └── python3
    └── lib/
        └── python3.8/
            └── site-packages/
                └── anvill/        # Python package
```

**Sources:** [Dockerfile:79](), [Dockerfile:95](), [Dockerfile:108](), [Dockerfile:115]()

## Troubleshooting

### Permission Issues

If you encounter permission errors when mounting volumes, ensure the container user has access:

```bash
# Run as current user
docker run --rm --user $(id -u):$(id -g) \
  -v $(pwd):/anvill/local \
  anvill-llvm15-ubuntu20.04-amd64 \
  --spec input.json --ir_out output.ll
```

### Missing Dependencies

If the container reports missing LLVM tools or libraries:

1. Verify the image was built with the correct LLVM version
2. Check the `LLVM_VERSION` environment variable inside the container
3. Ensure `/opt/trailofbits/bin` is in the PATH

### Binary Ninja License Errors (binja image)

If Binary Ninja fails to activate in the `binja` image:

1. Verify the license file is mounted to the correct location
2. Check that the license file has correct permissions (readable by container user)
3. Ensure the Binary Ninja version in the image matches your license

**Sources:** [Dockerfile:1-137](), [.github/workflows/build.yml:736-754]()

---

# Page: Installation and Distribution

# Installation and Distribution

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



This document covers the installation and distribution mechanisms for Anvill, including system package formats, Python package installation, Docker deployment, and manual installation from source. For information on building Anvill from source, see [Building from Source](#3.1). For Docker-based development workflows, see [Using Docker Images](#3.2).

---

## Installation Methods Overview

Anvill can be installed through multiple distribution channels, each suited for different deployment scenarios. The system supports native package managers, Python package installation, containerized deployments, and manual installation from compiled artifacts.

**Installation Method Comparison**

| Method | Use Case | Platforms | Components Included |
|--------|----------|-----------|---------------------|
| System Packages (.deb, .rpm) | Production deployment | Ubuntu, Debian, RHEL, Fedora | C++ binaries, Python modules, shared libraries |
| Python Package (pip) | Python development | All platforms with pip | Python modules only (requires separate C++ tools) |
| Docker Images | Isolated execution | All platforms with Docker | Complete environment with all dependencies |
| Manual Installation | Custom deployments | All platforms | Full control over installation paths |
| Tarball (.tar.gz) | Universal installation | All Unix-like systems | Relocatable binaries and libraries |

Sources: [README.md:44-116](), [CMakeLists.txt:19-56](), [.github/workflows/build.yml:338-402]()

---

## System Package Installation

### Debian/Ubuntu Packages (.deb)

Anvill provides native Debian packages for Ubuntu 20.04 and compatible distributions. These packages handle dependency resolution and system integration automatically.

```bash
# Download the package from GitHub releases
wget https://github.com/lifting-bits/anvill/releases/download/vX.Y.Z/anvill_X.Y.Z_amd64.deb

# Install using dpkg
sudo dpkg -i anvill_X.Y.Z_amd64.deb

# Verify installation
anvill-decompile-spec --version
which anvill-decompile-spec
```

**Installation Paths**

The `.deb` package installs components to standard FHS-compliant locations:

| Component | Default Path | Description |
|-----------|-------------|-------------|
| Executables | `/usr/local/bin/` | `anvill-decompile-spec` and other CLI tools |
| Libraries | `/usr/local/lib/` | Shared libraries and LLVM modules |
| Headers | `/usr/local/include/anvill/` | C++ API headers |
| CMake Config | `/usr/local/lib/cmake/anvill/` | `anvillConfig.cmake`, `anvillTargets.cmake` |
| Python Modules | System site-packages | `anvill` Python package |

Sources: [.github/workflows/build.yml:362-365](), [CMakeLists.txt:39-55]()

### RPM Packages (RHEL/Fedora)

```bash
# Install using rpm
sudo rpm -i anvill_X.Y.Z_x86_64.rpm

# Or using yum/dnf
sudo yum localinstall anvill_X.Y.Z_x86_64.rpm
```

Sources: [.github/workflows/build.yml:392-396]()

### Universal Tarball Installation

For systems without package manager support or custom installation paths:

```bash
# Extract tarball
tar -xzf anvill_X.Y.Z_linux_x86_64.tar.gz

# Contents are extracted to usr/local/ structure
cd anvill_X.Y.Z_linux_x86_64

# Copy to desired location (requires appropriate permissions)
sudo cp -r usr/local/* /usr/local/

# Or install to custom prefix
PREFIX=/opt/anvill
sudo cp -r usr/local/* ${PREFIX}/

# Add to PATH if using custom prefix
export PATH="${PREFIX}/bin:${PATH}"
export LD_LIBRARY_PATH="${PREFIX}/lib:${LD_LIBRARY_PATH}"
```

Sources: [.github/workflows/build.yml:398-402](), [scripts/build.sh:302-334]()

---

## Python Package Installation

### Installing from PyPI (Future)

Currently, the Python package is included in system packages. Future versions may support standalone PyPI distribution:

```bash
# Install Python package only
pip install anvill

# This installs the Python modules but requires
# separate installation of C++ components
```

### Installing from Source Repository

```bash
# From repository root
cd python
pip install -e .

# This installs in development mode, linking to source
```

**Python Package Structure**

The `anvill` Python package includes multiple submodules organized by functionality:

```
anvill/
├── __init__.py          # Package initialization
├── __main__.py          # CLI entrypoint (python -m anvill)
├── arch.py              # Architecture abstractions
├── type.py              # Type system
├── function.py          # Function representation
├── var.py               # Variable representation
├── program.py           # Specification class
├── loc.py               # Location (register/memory)
├── mem.py               # Memory abstractions
├── call.py              # Calling convention helpers
├── exc.py               # Exception classes
├── binja/               # Binary Ninja integration
│   ├── __init__.py
│   ├── bnfunction.py    # BNFunction implementation
│   ├── bnprogram.py     # BNProgram implementation
│   └── bnvariable.py    # BNVariable implementation
└── ida/                 # IDA Pro integration
    ├── __init__.py
    ├── idafunction.py   # IDAFunction implementation
    ├── idaprogram.py    # IDAProgram implementation
    └── idavariable.py   # IDAVariable implementation
```

Sources: [setup.py:17-34]()

---

## Docker Image Installation

### Standard Distribution Image

The default Docker image (`dist` target) provides a complete Anvill environment with all dependencies pre-installed.

```bash
# Build locally
docker build -t anvill:latest \
  --target dist \
  --build-arg LLVM_VERSION=15 \
  --build-arg UBUNTU_VERSION=20.04 \
  .

# Or pull from registry (when available)
docker pull ghcr.io/lifting-bits/anvill:llvm15-ubuntu20.04
```

**Running the Container**

```bash
# Basic usage - decompile a specification
docker run -v $(pwd):/anvill/local anvill:latest \
  --spec /anvill/local/binary.json \
  --bc_out /anvill/local/output.bc

# Interactive shell for exploration
docker run -it --entrypoint /bin/bash anvill:latest
```

**Docker Image Configuration**

```mermaid
graph TB
    subgraph "Docker Build Stages"
        BASE["base<br/>FROM ubuntu:20.04<br/>Runtime dependencies<br/>Python 3.8, dbus, curl"]
        DEPS["deps<br/>FROM cxx-common-vcpkg-builder<br/>Build dependencies<br/>VCPKG packages, compilers"]
        BUILD["build<br/>Build Anvill + Remill<br/>Run tests<br/>Install to /opt/trailofbits"]
        DIST["dist (default)<br/>Copy artifacts from build<br/>ENTRYPOINT anvill-decompile-spec<br/>WORKDIR /anvill/local"]
        BINJA["binja<br/>FROM dist<br/>Add Binary Ninja support<br/>Custom entrypoint script"]
    end
    
    BASE --> DEPS
    DEPS --> BUILD
    BUILD --> DIST
    DIST --> BINJA
    
    subgraph "Environment Variables"
        ENV_PATH["PATH=/opt/trailofbits/bin:$PATH"]
        ENV_LLVM["LLVM_VERSION_NUM=15"]
        ENV_VENV["VIRTUAL_ENV=/opt/trailofbits/venv"]
    end
    
    DIST --> ENV_PATH
    DIST --> ENV_LLVM
    BINJA --> ENV_VENV
```

**Docker Image Stages**

Sources: [Dockerfile:1-137]()

### Binary Ninja Integration Image

The `binja` target extends the base image with Binary Ninja integration:

```bash
# Build Binary Ninja image
docker build -t anvill:binja \
  --target binja \
  --build-arg LLVM_VERSION=15 \
  .

# Run with Binary Ninja license
docker run -v $(pwd):/anvill/local \
  -v ~/.binaryninja:/root/.binaryninja \
  anvill:binja \
  --binary /anvill/local/program.exe \
  --output /anvill/local/spec.json
```

Sources: [Dockerfile:122-133]()

---

## Manual Installation from Build

### Using CMake Install Target

After building from source, install to system directories or custom prefix:

```bash
# Install to default prefix (/usr/local)
cd build
sudo cmake --build . --target install

# Install to custom prefix
cmake --build . --target install --prefix /opt/anvill

# Or using environment variable
export DESTDIR=/tmp/staging
cmake --build . --target install
# Files installed to ${DESTDIR}/usr/local/
```

**CMake Installation Configuration**

The build system uses CMake's standard installation mechanism with `GNUInstallDirs`:

```cmake
# From CMakeLists.txt
include(GNUInstallDirs)

if(ANVILL_ENABLE_INSTALL)
  install(EXPORT "${PROJECT_NAME}Targets"
    DESTINATION "${cmake_install_dir}"
    NAMESPACE "${PROJECT_NAME}::"
  )
endif()
```

Sources: [CMakeLists.txt:16-56](), [scripts/build.sh:289-299]()

---

## Package Generation and Structure

### Package Creation Pipeline

The CI/CD system automatically generates distribution packages for each release. This process is orchestrated by GitHub Actions and CPack.

```mermaid
graph LR
    subgraph "Build Stage"
        SOURCE["Source Code<br/>anvill repository"]
        CMAKE_BUILD["cmake --build<br/>Compile C++ code<br/>Build Python modules"]
        TESTS["ctest<br/>Run unit tests<br/>Verify build"]
    end
    
    subgraph "Installation Staging"
        DESTDIR["DESTDIR Installation<br/>cmake --build . --target install<br/>Files staged in DESTDIR"]
        STAGED_FILES["Staged Files<br/>/usr/local/bin/<br/>/usr/local/lib/<br/>/usr/local/include/"]
    end
    
    subgraph "Package Generation"
        CPACK["CPack<br/>--config packaging/main.cmake<br/>-R version_tag"]
        VERSION["Version Calculation<br/>tag: git describe --tags<br/>commit: git rev-parse HEAD"]
    end
    
    subgraph "Distribution Artifacts"
        DEB["anvill_X.Y.Z_amd64.deb<br/>Debian package"]
        RPM["anvill_X.Y.Z_x86_64.rpm<br/>RPM package"]
        TGZ["anvill_X.Y.Z_linux.tar.gz<br/>Universal tarball"]
    end
    
    SOURCE --> CMAKE_BUILD
    CMAKE_BUILD --> TESTS
    TESTS --> DESTDIR
    DESTDIR --> STAGED_FILES
    STAGED_FILES --> CPACK
    VERSION --> CPACK
    CPACK --> DEB
    CPACK --> RPM
    CPACK --> TGZ
```

Sources: [.github/workflows/build.yml:338-361](), [scripts/build.sh:302-334]()

### Version Numbering Scheme

Package versions follow a Git-based semantic versioning scheme:

```bash
# Version calculation from build script
anvill_tag=$(git describe --tags --always --abbrev=0)
anvill_commit=$(git rev-parse HEAD | cut -c1-7)
anvill_version="${anvill_tag:1}.${anvill_commit}"

# Example: v1.2.3 + commit abc1234 → 1.2.3.abc1234
```

Sources: [scripts/build.sh:304-313](), [.github/workflows/build.yml:342-347]()

### CPack Configuration

Package generation is controlled by `packaging/main.cmake` which configures CPack generators for each package type:

```bash
# Invoke CPack from build directory
cpack -D ANVILL_DATA_PATH="${DESTDIR}" \
      -R ${anvill_version} \
      --config "${SRC_DIR}/packaging/main.cmake"
```

This generates:
- **DEB Generator**: Debian package with dependency metadata
- **RPM Generator**: RedHat package with spec file
- **TGZ Generator**: Compressed tarball with standard directory layout

Sources: [.github/workflows/build.yml:349-351](), [scripts/build.sh:328-330]()

---

## Distribution Package Contents

### Installed Components Breakdown

Each distribution package includes the following components organized by category:

**Executables** (`bin/`)
- `anvill-decompile-spec` - Main decompilation tool that processes JSON/Protobuf specifications

**Libraries** (`lib/`)
- `libanvill.a` or `libanvill.so` - Core C++ lifting and optimization library
- Remill dependencies and LLVM integration libraries

**Headers** (`include/anvill/`)
- Public C++ API headers for integration with other tools
- Type declarations, provider interfaces, lifter APIs

**CMake Package Files** (`lib/cmake/anvill/`)
- `anvillConfig.cmake` - Package configuration file
- `anvillTargets.cmake` - Exported CMake targets for downstream projects
- Allows `find_package(anvill)` in other CMake projects

**Python Modules** (site-packages or `lib/python3.x/site-packages/anvill/`)
- Complete `anvill` Python package with all submodules
- Binary Ninja and IDA Pro integration modules

Sources: [CMakeLists.txt:36-55]()

---

## CMake Package Integration

### Using Anvill in Downstream Projects

Once installed, Anvill can be discovered and linked by other CMake-based projects:

```cmake
# In downstream project's CMakeLists.txt
find_package(anvill REQUIRED CONFIG)

add_executable(my_tool main.cpp)
target_link_libraries(my_tool PRIVATE anvill::anvill)

# Access installation paths
message(STATUS "Anvill include dir: ${anvill_INCLUDE_DIRS}")
message(STATUS "Anvill libraries: ${anvill_LIBRARIES}")
```

**Package Configuration Structure**

The installation creates a relocatable CMake package:

```
lib/cmake/anvill/
├── anvillConfig.cmake          # Package configuration
└── anvillTargets.cmake         # Exported targets with dependencies
```

Sources: [CMakeLists.txt:36-55]()

---

## CI/CD Distribution Pipeline

### Automated Package Deployment

The GitHub Actions workflow manages the complete package lifecycle from build to release.

```mermaid
graph TB
    subgraph "Build Matrix"
        MATRIX["Build Matrix<br/>OS: ubuntu-20.04, macos-11<br/>LLVM: 14, 15<br/>Arch: amd64"]
    end
    
    subgraph "Build Jobs"
        LINUX_BUILD["build_linux<br/>Build on Ubuntu<br/>Create .deb, .rpm, .tgz"]
        MACOS_BUILD["build_macos<br/>Build on macOS<br/>Create .tgz"]
        DOCKER_BUILD["Docker_Linux<br/>Build Docker images<br/>Push to registry"]
    end
    
    subgraph "Artifact Storage"
        ARTIFACTS["GitHub Artifacts<br/>Upload build outputs<br/>Temporary storage"]
    end
    
    subgraph "Release Process"
        TAG_CHECK["Tag Detection<br/>if: startsWith(github.ref, 'refs/tags')"]
        CHANGELOG["Generate Changelog<br/>scripts/generate_changelog.sh"]
        DOWNLOAD["Download All Artifacts<br/>actions/download-artifact"]
        ZIP["Group Packages by Platform<br/>zip -r9 anvill_ubuntu-20.04_packages.zip"]
        DRAFT_RELEASE["Create Draft Release<br/>actions/create-release<br/>Upload packages"]
    end
    
    MATRIX --> LINUX_BUILD
    MATRIX --> MACOS_BUILD
    MATRIX --> DOCKER_BUILD
    
    LINUX_BUILD --> ARTIFACTS
    MACOS_BUILD --> ARTIFACTS
    DOCKER_BUILD --> ARTIFACTS
    
    ARTIFACTS --> TAG_CHECK
    TAG_CHECK -->|Tag Push| CHANGELOG
    CHANGELOG --> DOWNLOAD
    DOWNLOAD --> ZIP
    ZIP --> DRAFT_RELEASE
```

Sources: [.github/workflows/build.yml:668-735]()

### Release Artifact Organization

When a tagged release is pushed, the workflow:

1. **Collects all build artifacts** from the matrix builds
2. **Groups packages by platform**:
   - `anvill_ubuntu-20.04_packages.zip` (contains all Ubuntu .deb, .rpm, .tgz)
   - `anvill_macos-11_packages.zip` (contains macOS .tgz)
3. **Generates changelog** from Git history
4. **Creates draft GitHub release** with all packages attached
5. **Marks as prerelease** for manual verification before publishing

Sources: [.github/workflows/build.yml:704-734]()

---

## Installation Verification

### Post-Installation Checks

After installing through any method, verify the installation:

```bash
# Check executable is in PATH
which anvill-decompile-spec
# Expected: /usr/local/bin/anvill-decompile-spec

# Verify version
anvill-decompile-spec --version

# Check Python module import
python3 -c "import anvill; print(anvill.__file__)"

# Test basic decompilation (requires specification)
anvill-decompile-spec --help
```

### Library Verification

If using Anvill as a library in other projects:

```bash
# Check CMake package discovery
cmake --find-package -DNAME=anvill -DCOMPILER_ID=GNU -DLANGUAGE=CXX -DMODE=EXIST

# Verify shared libraries (Linux)
ldconfig -p | grep anvill

# Check headers (if installed)
ls -l /usr/local/include/anvill/
```

Sources: [README.md:93-95](), [.github/workflows/build.yml:362-365]()

---

## Installation Paths and Environment

### Default Installation Locations

| Installation Method | Binaries | Libraries | Python Modules | CMake Config |
|---------------------|----------|-----------|----------------|--------------|
| System Package (.deb, .rpm) | `/usr/local/bin/` | `/usr/local/lib/` | Site-packages | `/usr/local/lib/cmake/anvill/` |
| Docker Image | `/opt/trailofbits/bin/` | `/opt/trailofbits/lib/` | `/opt/trailofbits/venv/` | `/opt/trailofbits/lib/cmake/` |
| Manual with prefix | `${PREFIX}/bin/` | `${PREFIX}/lib/` | `${PREFIX}/lib/python*/` | `${PREFIX}/lib/cmake/anvill/` |
| Tarball | User-defined | User-defined | User-defined | User-defined |

### Environment Configuration

When installing to non-standard locations, configure environment variables:

```bash
# For custom prefix installation
export ANVILL_PREFIX=/opt/anvill

# Add binaries to PATH
export PATH="${ANVILL_PREFIX}/bin:${PATH}"

# Add libraries to library path (Linux)
export LD_LIBRARY_PATH="${ANVILL_PREFIX}/lib:${LD_LIBRARY_PATH}"

# Add libraries to library path (macOS)
export DYLD_LIBRARY_PATH="${ANVILL_PREFIX}/lib:${DYLD_LIBRARY_PATH}"

# Python module path (if needed)
export PYTHONPATH="${ANVILL_PREFIX}/lib/python3.8/site-packages:${PYTHONPATH}"

# CMake prefix path for find_package()
export CMAKE_PREFIX_PATH="${ANVILL_PREFIX}:${CMAKE_PREFIX_PATH}"
```

Sources: [Dockerfile:108-110](), [scripts/build.sh:27-33]()

---

## Platform-Specific Considerations

### Ubuntu/Debian

- Packages target Ubuntu 20.04 as the base distribution
- Compatible with Debian 11+ and Ubuntu 20.04+
- Uses `dpkg` dependency management

### RHEL/Fedora

- RPM packages generated for RedHat-based distributions
- May require manual dependency installation (LLVM, etc.)
- Use `rpm -qpR package.rpm` to check dependencies

### macOS

- Tarball distribution only (no native .pkg yet)
- Built against macOS 11 (Big Sur) SDK
- Requires Xcode Command Line Tools

### Docker

- Multi-architecture support (amd64, arm64 planned)
- Isolated dependency management
- Suitable for CI/CD integration

Sources: [.github/workflows/build.yml:50-67](), [scripts/build.sh:38-77](), [scripts/build.sh:173-196]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



## Purpose and Scope

This document describes the end-to-end decompilation workflow in Anvill, from binary input to optimized LLVM IR output. The pipeline consists of five distinct stages that transform binary code into readable, optimized LLVM bitcode. For details on the Python frontend that generates specifications, see [Python Frontend](#5). For details on the C++ backend implementation, see [C++ Backend](#6).

## Pipeline Overview

The Anvill decompilation pipeline processes binary code through five sequential stages:

| Stage | Input | Output | Primary Components |
|-------|-------|--------|-------------------|
| 1. Specification Generation | Binary executable | JSON/Protobuf specification | Python frontend, Binary Ninja/IDA Pro integration |
| 2. Entity Resolution | JSON specification | Internal data structures | `Specification`, `TypeDictionary`, `FunctionDecl`, `VariableDecl` |
| 3. LLVM IR Lifting | Parsed entities, Provider system | Raw LLVM IR | `FunctionLifter`, `ValueLifter`, Remill instruction semantics |
| 4. Optimization | Raw LLVM IR | Optimized LLVM IR | `OptimizeModule`, custom passes, standard LLVM passes |
| 5. Output Generation | Optimized LLVM IR | Bitcode (.bc) or IR (.ll) files | LLVM Module serialization |

```mermaid
flowchart TB
    subgraph "Stage 1: Specification Generation"
        BIN["Binary Executable<br/>(ELF/PE/Mach-O)"]
        DISASM["Disassembler<br/>(Binary Ninja or IDA Pro)"]
        EXTRACT["Metadata Extraction<br/>BNFunction::visit()<br/>IDAFunction::visit()"]
        SPEC["JSON Specification<br/>specification.pb"]
        
        BIN --> DISASM
        DISASM --> EXTRACT
        EXTRACT --> SPEC
    end
    
    subgraph "Stage 2: Entity Resolution"
        PARSE["Specification::DecodeFromPB()"]
        TYPES["TypeDictionary<br/>TypeTranslator"]
        FUNCS["FunctionDecl Map<br/>address_to_function"]
        VARS["VariableDecl Map<br/>address_to_var"]
        MEM["Memory Map<br/>address -> byte, perms"]
        
        SPEC --> PARSE
        PARSE --> TYPES
        PARSE --> FUNCS
        PARSE --> VARS
        PARSE --> MEM
    end
    
    subgraph "Stage 3: LLVM IR Lifting"
        PROVIDERS["Provider System<br/>TypeProvider<br/>MemoryProvider<br/>ControlFlowProvider"]
        LIFTER["EntityLifter<br/>FunctionLifter::LiftFunction()"]
        DECODE["Remill Instruction Decode<br/>DecodeInstructionInto()"]
        SEMANTIC["Lift Semantics<br/>VisitInstruction()"]
        CFG["Build Control Flow<br/>GetOrCreateBlock()"]
        RAW_IR["Raw LLVM IR<br/>llvm::Module"]
        
        TYPES --> PROVIDERS
        FUNCS --> LIFTER
        VARS --> LIFTER
        MEM --> PROVIDERS
        PROVIDERS --> LIFTER
        LIFTER --> DECODE
        DECODE --> SEMANTIC
        SEMANTIC --> CFG
        CFG --> RAW_IR
    end
    
    subgraph "Stage 4: Optimization"
        OPT["OptimizeModule()"]
        PHASE1["Phase 1: Preparation<br/>GlobalOpt, GlobalDCE"]
        PHASE2["Phase 2: Main Optimization<br/>SCCP, SROA, Stack Frame Recovery<br/>ConvertAddressesToEntityUses"]
        PHASE3["Phase 3: Finalization<br/>TransformRemillJumpIntrinsics<br/>NewGVN"]
        OPT_IR["Optimized LLVM IR"]
        
        RAW_IR --> OPT
        OPT --> PHASE1
        PHASE1 --> PHASE2
        PHASE2 --> PHASE3
        PHASE3 --> OPT_IR
    end
    
    subgraph "Stage 5: Output"
        BC["Bitcode File<br/>(.bc)"]
        LL["IR Text File<br/>(.ll)"]
        
        OPT_IR --> BC
        OPT_IR --> LL
    end
```

**Diagram: Five-Stage Decompilation Pipeline**

Sources: [bin/Decompile/Main.cpp:79-276](), [lib/Specification.cpp:40-241](), [lib/Lifters/FunctionLifter.cpp:155-188](), [lib/Optimize.cpp:105-273]()

## Stage 1: Specification Generation

The specification generation stage extracts semantic information from a binary executable using a disassembler frontend. Anvill supports two primary frontends:

- **Binary Ninja**: Uses `BNFunction`, `BNVariable`, and `BNProgram` classes
- **IDA Pro**: Uses `IDAFunction`, `IDAVariable`, and `IDAProgram` classes

These frontends analyze the binary to extract:
- Function boundaries and types
- Variable locations and types  
- Memory layout and permissions
- Control flow information (jump targets, call sites)
- Symbol names and cross-references

The extracted information is serialized into a JSON or Protobuf specification document. For complete details on this stage, see [Specification Generation](#4.1).

```mermaid
flowchart LR
    BIN["Binary"]
    BV["BinaryView<br/>(Binary Ninja)"]
    BNFUNC["BNFunction"]
    EXTRACT["visit()<br/>_fill_bytes()<br/>_visit_calls()"]
    SPEC["Specification<br/>(Python)"]
    JSON["specification.pb<br/>(Protobuf)"]
    
    BIN --> BV
    BV --> BNFUNC
    BNFUNC --> EXTRACT
    EXTRACT --> SPEC
    SPEC --> JSON
```

**Diagram: Binary Ninja Specification Generation Flow**

Sources: [python/anvill/binja/bnfunction.py:73-379](), [docs/SpecificationFormat.md:1-483]()

## Stage 2: Specification Parsing and Entity Resolution

The specification parsing stage transforms the JSON/Protobuf specification into internal C++ data structures. The `Specification::DecodeFromPB()` method orchestrates this process:

```mermaid
flowchart TB
    PB["Protobuf String"]
    DECODE["Specification::DecodeFromPB()"]
    ARCH["remill::Arch<br/>(x86, AMD64, AArch64, etc.)"]
    IMPL["SpecificationImpl"]
    
    subgraph "Entity Parsing"
        PARSE["ParseSpecification()"]
        TRANS["ProtobufTranslator"]
        TYPEMAP["DecodeTypeMap()"]
        FUNCMAP["DecodeFunction()"]
        VARMAP["DecodeGlobalVar()"]
        CFMAP["DecodeCallsite()"]
    end
    
    subgraph "Data Structures"
        TD["TypeDictionary<br/>type_dictionary"]
        TT["TypeTranslator<br/>type_translator"]
        FUNCS["vector<FunctionDeclPtr><br/>functions"]
        VARS["vector<VariableDeclPtr><br/>variables"]
        CS["vector<CallSiteDeclPtr><br/>call_sites"]
        MEM["map<address, byte, perms><br/>memory"]
        SYM["multimap<address, name><br/>symbols"]
        CFO["unordered_map<address, override><br/>control_flow_overrides"]
    end
    
    PB --> DECODE
    DECODE --> ARCH
    ARCH --> IMPL
    IMPL --> PARSE
    PARSE --> TRANS
    TRANS --> TYPEMAP
    TRANS --> FUNCMAP
    TRANS --> VARMAP
    TRANS --> CFMAP
    
    TYPEMAP --> TD
    TYPEMAP --> TT
    FUNCMAP --> FUNCS
    VARMAP --> VARS
    CFMAP --> CS
    PARSE --> MEM
    PARSE --> SYM
    PARSE --> CFO
```

**Diagram: Specification Parsing and Data Structure Creation**

The key data structures created during this stage:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `type_dictionary` | `TypeDictionary` | Maps type IDs to `llvm::Type*` representations |
| `functions` | `vector<FunctionDeclPtr>` | Sorted list of function declarations |
| `variables` | `vector<VariableDeclPtr>` | Sorted list of global variable declarations |
| `call_sites` | `vector<CallSiteDeclPtr>` | Sorted list of call site declarations |
| `memory` | `map<uint64_t, pair<uint8_t, BytePermission>>` | Byte-level memory map with permissions |
| `symbols` | `multimap<uint64_t, string>` | Address-to-symbol name mappings |
| `control_flow_overrides` | `unordered_map<uint64_t, ControlFlowOverride>` | Jump tables, calls, returns |

For details on the specification format, see [Specification Format](#4.2).

Sources: [lib/Specification.cpp:243-373](), [lib/Specification.h:28-88](), [include/anvill/Specification.h:90-174]()

## Stage 3: LLVM IR Lifting

The lifting stage converts binary instructions into LLVM IR using the parsed specification and the Remill instruction semantics library. The `EntityLifter` orchestrates this process, delegating to `FunctionLifter` for code and `ValueLifter` for data.

### Lifting Architecture

```mermaid
flowchart TB
    subgraph "Configuration"
        OPTS["LifterOptions<br/>arch, module, providers"]
        TP["TypeProvider<br/>TryGetFunctionType()"]
        MP["MemoryProvider<br/>Query(address)"]
        CFP["ControlFlowProvider<br/>GetControlFlowOverride()"]
    end
    
    subgraph "Entity Lifting"
        EL["EntityLifter<br/>LiftEntity()"]
        FL["FunctionLifter<br/>LiftFunction()"]
        VL["ValueLifter<br/>LiftVariable()"]
    end
    
    subgraph "Instruction Processing"
        DECODE["DecodeInstructionInto()<br/>Remill::DecodeInstruction()"]
        VISIT["VisitInstruction()<br/>VisitInstructions()"]
        SEMANTIC["Lift Semantics<br/>inst.GetLifter()->LiftIntoBlock()"]
    end
    
    subgraph "Control Flow Construction"
        BLOCK["GetOrCreateBlock()"]
        WORKLIST["edge_work_list<br/>set<from_addr, to_addr>"]
        BRANCH["BranchToInst()"]
        CALL["CallFunction()"]
        RET["VisitFunctionReturn()"]
    end
    
    subgraph "Output"
        NATIVE["Native Function<br/>llvm::Function"]
        LIFTED["Lifted Function<br/>3-arg Remill form"]
        INLINE["Inline Semantics<br/>RecursivelyInline()"]
        FINAL["Final LLVM IR"]
    end
    
    OPTS --> EL
    TP --> OPTS
    MP --> OPTS
    CFP --> OPTS
    
    EL --> FL
    EL --> VL
    
    FL --> DECODE
    DECODE --> VISIT
    VISIT --> SEMANTIC
    VISIT --> BLOCK
    BLOCK --> WORKLIST
    BLOCK --> BRANCH
    VISIT --> CALL
    VISIT --> RET
    
    FL --> NATIVE
    FL --> LIFTED
    LIFTED --> INLINE
    INLINE --> FINAL
```

**Diagram: LLVM IR Lifting Architecture**

### Instruction Lifting Process

The `FunctionLifter` processes instructions using a worklist algorithm:

1. **Initialize**: Start with function entry address in `edge_work_list`
2. **Decode**: Call `DecodeInstructionInto()` to decode instruction bytes
3. **Lift Semantics**: Call Remill's `LiftIntoBlock()` to generate IR
4. **Process Control Flow**: Based on instruction category, call appropriate `Visit*()` method:
   - `VisitNormal()` - straight-line execution
   - `VisitDirectJump()` - direct branches with known target
   - `VisitIndirectJump()` - computed jumps (may use jump table analysis)
   - `VisitDirectFunctionCall()` / `VisitIndirectFunctionCall()` - function calls
   - `VisitFunctionReturn()` - returns
   - `VisitConditionalInstruction()` - conditional branches
5. **Create Successors**: Add successor addresses to worklist
6. **Repeat**: Continue until worklist is empty

The key distinction in Anvill's lifting approach is the use of **provider interfaces** to decouple data sources from lifting logic. See [Provider System](#6.1) for details.

For complete details on the lifting process, see [LLVM IR Lifting](#4.3).

Sources: [lib/Lifters/FunctionLifter.cpp:153-473](), [lib/Lifters/FunctionLifter.h:52-473]()

### Control Flow Handling

Different instruction categories require different control flow handling:

| Instruction Category | Handler Method | Control Flow Action |
|---------------------|----------------|---------------------|
| Normal | `VisitNormal()` | Branch to `inst.next_pc` |
| Direct Jump | `VisitDirectJump()` | Branch to `inst.branch_taken_pc` |
| Indirect Jump | `VisitIndirectJump()` | Tail-call `__remill_jump` or switch statement for jump tables |
| Direct Call | `VisitDirectFunctionCall()` | Call target function, branch to return address |
| Indirect Call | `VisitIndirectFunctionCall()` | Call via `CallCallableDecl()`, branch to return address |
| Conditional Branch | `VisitConditionalInstruction()` | Create taken/not-taken blocks, branch on condition |
| Function Return | `VisitFunctionReturn()` | Tail-call `__remill_function_return` |
| Error | `VisitError()` | Tail-call `__remill_error` |
| Invalid | `VisitInvalid()` | Tail-call `__remill_error` |

Sources: [lib/Lifters/FunctionLifter.cpp:248-841](), [lib/Lifters/FunctionLifter.h:248-398]()

## Stage 4: Optimization Pipeline

The optimization stage transforms raw lifted IR into readable, optimized code. The `OptimizeModule()` function in [lib/Optimize.cpp:105-273]() implements a three-phase optimization strategy:

### Phase 1: Preparation

Cleanup and preparation passes that set up the module for optimization:

- `llvm::GlobalOptPass` - optimize global variables
- `llvm::GlobalDCEPass` - remove unused globals
- `llvm::StripDeadDebugInfoPass` - remove unused debug metadata
- Remove `llvm.used` and `llvm.compiler.used` metadata
- Remove `__anvill_memory_escape` function calls

### Phase 2: Main Optimization

The core optimization phase applies both standard LLVM passes and custom Anvill transformations:

**Standard LLVM Passes:**
- `llvm::DCEPass` - dead code elimination
- `llvm::SCCPPass` - sparse conditional constant propagation
- `llvm::SROAPass` - scalar replacement of aggregates
- `llvm::EarlyCSEPass` - common subexpression elimination
- `llvm::BDCEPass` - bit-tracking dead code elimination
- `llvm::SimplifyCFGPass` - control flow graph simplification
- `llvm::InstCombinePass` - instruction combining

**Custom Anvill Passes:**
- `AddSinkSelectionsIntoBranchTargets()` - sink select operations into branch targets
- `AddRemoveUnusedFPClassificationCalls()` - remove unused floating-point classification intrinsics
- `AddRemoveDelaySlotIntrinsics()` - remove delay slot markers
- `AddRemoveErrorIntrinsics()` - remove error intrinsics
- `AddLowerRemillMemoryAccessIntrinsics()` - lower Remill memory access intrinsics
- `AddRemoveCompilerBarriers()` - remove compiler barriers
- `AddLowerTypeHintIntrinsics()` - lower type hint intrinsics
- `AddConvertMasksToCasts()` - convert bitwise masks to cast operations
- `AddRemoveTrivialPhisAndSelects()` - simplify phi nodes and selects
- `AddRemoveStackPointerCExprs()` - remove constant expressions involving stack pointer
- `AddRecoverBasicStackFrame()` - recover stack frame structure
- `AddSplitStackFrameAtReturnAddress()` - split stack frame at return address
- `AddCombineAdjacentShifts()` - combine adjacent shift operations
- `AddConvertAddressesToEntityUses()` - convert raw addresses to references to lifted entities
- `AddBranchRecovery()` - recover branch conditions
- `AddLowerSwitchIntrinsics()` - lower `__anvill_switch` intrinsics to switch statements

### Phase 3: Finalization

Final cleanup and polishing passes:

- `AddTransformRemillJumpIntrinsics()` - transform Remill jump intrinsics
- `AddRemoveRemillFunctionReturns()` - remove Remill function return markers
- `AddConvertSymbolicReturnAddressToConcreteReturnAddress()` - convert symbolic return addresses
- `AddLowerRemillUndefinedIntrinsics()` - lower undefined value intrinsics
- `AddRemoveFailedBranchHints()` - remove failed branch hints
- `llvm::NewGVNPass` - global value numbering
- `AddSpreadPCMetadata()` - propagate program counter metadata
- `CodeQualityStatCollector()` - collect code quality statistics
- `AddConvertXorsToCmps()` - convert XOR patterns to comparisons
- `llvm::DCEPass` - final dead code elimination

```mermaid
flowchart TB
    RAW["Raw Lifted IR<br/>Remill intrinsics<br/>State structure<br/>Memory pointer"]
    
    subgraph "Phase 1: Preparation"
        GLOBAL["Global Optimization<br/>GlobalOptPass<br/>GlobalDCEPass"]
        CLEANUP["Metadata Cleanup<br/>Remove llvm.used<br/>Remove __anvill_memory_escape"]
    end
    
    subgraph "Phase 2: Main Optimization"
        STD["Standard LLVM Passes<br/>DCE, SCCP, SROA<br/>EarlyCSE, BDCE<br/>SimplifyCFG, InstCombine"]
        ANVILL["Anvill Custom Passes<br/>Stack Frame Recovery<br/>Address to Entity Conversion<br/>Branch Recovery<br/>Lower Intrinsics"]
    end
    
    subgraph "Phase 3: Finalization"
        REMILL["Remill Cleanup<br/>TransformRemillJumpIntrinsics<br/>RemoveRemillFunctionReturns<br/>LowerRemillUndefinedIntrinsics"]
        FINAL["Final Passes<br/>NewGVN<br/>Spread PC Metadata<br/>Convert XORs to CMPs"]
    end
    
    OPT["Optimized LLVM IR<br/>Readable code<br/>Reduced complexity<br/>Recovered high-level constructs"]
    
    RAW --> GLOBAL
    GLOBAL --> CLEANUP
    CLEANUP --> STD
    STD --> ANVILL
    ANVILL --> REMILL
    REMILL --> FINAL
    FINAL --> OPT
```

**Diagram: Three-Phase Optimization Pipeline**

For complete details on the optimization process, see [Optimization Pipeline](#4.4).

Sources: [lib/Optimize.cpp:105-273](), [include/anvill/Optimize.h]()

## Stage 5: Output Generation

The final stage serializes the optimized LLVM module to disk. The `anvill-decompile-spec` tool supports two output formats:

- **LLVM Bitcode** (`.bc`): Binary format via `remill::StoreModuleToFile()`
- **LLVM IR Text** (`.ll`): Human-readable format via `remill::StoreModuleIRToFile()`

Additionally, if enabled, the tool can emit decompilation statistics in JSON format via `llvm::PrintStatisticsJSON()`.

Sources: [bin/Decompile/Main.cpp:262-273]()

## End-to-End Example

The following example shows a complete decompilation workflow for a simple binary:

### Command-Line Invocation

```bash
anvill-decompile-spec \
  --spec function_spec.json \
  --bc_out lifted.bc \
  --ir_out lifted.ll \
  --stats_out stats.json
```

### Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        BIN["binary.exe"]
        BINJA["Binary Ninja<br/>Analysis"]
    end
    
    subgraph "Stage 1"
        PY["Python Frontend<br/>BNProgram.proto()"]
        SPEC["function_spec.json<br/>{arch, functions, memory}"]
    end
    
    subgraph "Stages 2-3"
        MAIN["Main::main()<br/>anvill-decompile-spec"]
        PARSE["Specification::DecodeFromPB()"]
        LIFTER["EntityLifter<br/>LiftEntity()"]
        MODULE["llvm::Module<br/>'lifted_code'"]
    end
    
    subgraph "Stage 4"
        OPT["OptimizeModule()"]
        OPT_MODULE["Optimized Module"]
    end
    
    subgraph "Stage 5"
        BC["lifted.bc<br/>(bitcode)"]
        LL["lifted.ll<br/>(text IR)"]
        STATS["stats.json<br/>(statistics)"]
    end
    
    BIN --> BINJA
    BINJA --> PY
    PY --> SPEC
    SPEC --> MAIN
    MAIN --> PARSE
    PARSE --> LIFTER
    LIFTER --> MODULE
    MODULE --> OPT
    OPT --> OPT_MODULE
    OPT_MODULE --> BC
    OPT_MODULE --> LL
    OPT_MODULE --> STATS
```

**Diagram: End-to-End Decompilation Example**

### Key Code Paths

1. **Specification Loading**: [bin/Decompile/Main.cpp:97-119]()
2. **Provider Setup**: [bin/Decompile/Main.cpp:122-159]()
3. **Entity Lifting Loop**: [bin/Decompile/Main.cpp:208-238]()
4. **Optimization**: [bin/Decompile/Main.cpp:244]()
5. **Output**: [bin/Decompile/Main.cpp:262-273]()

Sources: [bin/Decompile/Main.cpp:79-276]()

---

# Page: Specification Generation

# Specification Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/exc.py](python/anvill/exc.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



Specification generation is the first stage of Anvill's decompilation pipeline, where the Python frontend extracts program metadata from binary executables using either Binary Ninja or IDA Pro. This process analyzes the disassembled binary to identify functions, variables, types, symbols, memory contents, and control flow information, packaging them into a structured specification that will be serialized to JSON. 

For details on the specification format itself, see [Specification Format](#4.2). For information about the platform-specific integration implementations, see [Binary Ninja Integration](#5.5) and [IDA Pro Integration](#5.6).

## Overview and Entry Point

Specification generation begins with the command-line interface in `__main__.py`, which orchestrates the entire extraction process. The CLI opens a binary using Binary Ninja, constructs a `Specification` object, iterates through functions and variables, and exports the result to JSON.

```mermaid
flowchart TB
    CLI["__main__.py main()"]
    PARSE["Parse Arguments<br/>--bin_in, --spec_out<br/>--entrypoint, --base_address"]
    OPEN["get_program()<br/>Open binary with Binary Ninja"]
    SPEC["Specification Object<br/>BNProgram instance"]
    
    FUNCS["Iterate BinaryView.functions"]
    ADD_FUNC["add_function_definition(ea, True)"]
    
    SYMS["Iterate BinaryView.symbols"]
    ADD_SYM["add_symbol(ea, name)"]
    ADD_VAR["add_variable_definition(ea, True)"]
    
    EXPORT["proto() → JSON"]
    WRITE["Write to spec_out file"]
    
    CLI --> PARSE
    PARSE --> OPEN
    OPEN --> SPEC
    SPEC --> FUNCS
    FUNCS --> ADD_FUNC
    SPEC --> SYMS
    SYMS --> ADD_SYM
    SYMS --> ADD_VAR
    SPEC --> EXPORT
    EXPORT --> WRITE
    
    ADD_FUNC -.->|"Recursively visits<br/>referenced entities"| ADD_FUNC
    ADD_VAR -.->|"Recursively visits<br/>referenced entities"| ADD_VAR
```
**Figure 1: Command-Line Entry Point Flow**

Sources: [python/anvill/__main__.py:27-177]()

### Key CLI Workflow Steps

The entry point performs these operations in sequence:

| Step | Method/Operation | Purpose |
|------|------------------|---------|
| 1 | Parse arguments | Extract input binary path, output spec path, optional entrypoint filter |
| 2 | `get_program(binary_path, base_address)` | Initialize Binary Ninja `BinaryView` and create `BNProgram` |
| 3 | Iterate `bv.functions` | Enumerate all functions (or reachable from entrypoint) |
| 4 | `add_function_definition(ea, True)` | Extract each function with `add_refs_as_defs=True` |
| 5 | Iterate `bv.get_symbols()` | Process symbols for naming and entity classification |
| 6 | `add_symbol(ea, name)` | Attach symbolic names to addresses |
| 7 | `add_variable_definition(ea, True)` | Extract global variables from data symbols |
| 8 | `proto()` | Serialize specification to JSON-compatible dictionary |
| 9 | Write to file | Output final JSON specification |

Sources: [python/anvill/__main__.py:76-172]()

## Specification Class Architecture

The `Specification` class in `program.py` serves as the central repository for all extracted program metadata. It maintains separate dictionaries for function definitions, function declarations, variable definitions, variable declarations, symbols, memory contents, and control flow information.

```mermaid
graph TB
    subgraph "Specification (ABC)"
        ARCH["_arch: Arch"]
        OS_["_os: OS"]
        MEMORY["_memory: Memory"]
        
        FUNC_DEFS["_func_defs: Dict[int, Function]"]
        FUNC_DECLS["_func_decls: Dict[int, Function]"]
        VAR_DEFS["_var_defs: Dict[int, Variable]"]
        VAR_DECLS["_var_decls: Dict[int, Variable]"]
        
        SYMBOLS["_symbols: DefaultDict[int, Set[str]]"]
        CF_REDIR["_control_flow_redirections: Dict[int, int]"]
        CF_TARGETS["_control_flow_targets: Dict[int, ControlFlowTargetList]"]
        CALL_SITES["_call_sites: Dict[Tuple[int,int], CallSite]"]
    end
    
    subgraph "Abstract Methods (Platform-Specific)"
        GET_FUNC["get_function_impl(ea) → Function"]
        GET_VAR["get_variable_impl(ea) → Variable"]
        GET_SYMS["get_symbols_impl(ea) → Iterator[str]"]
        GET_CTX["get_context_assignments_for_addr(ea) → Dict"]
    end
    
    subgraph "Public Add Methods"
        ADD_FUNC_DEF["add_function_definition(ea, add_refs_as_defs)"]
        ADD_FUNC_DECL["add_function_declaration(ea, add_refs_as_defs)"]
        ADD_VAR_DEF["add_variable_definition(ea, add_refs_as_defs)"]
        ADD_VAR_DECL["add_variable_declaration(ea, add_refs_as_defs)"]
        ADD_SYMBOL["add_symbol(ea, name)"]
        SET_CF_TARGETS["set_control_flow_targets(source, destinations)"]
    end
    
    GET_FUNC --> ADD_FUNC_DEF
    GET_VAR --> ADD_VAR_DEF
    
    ADD_FUNC_DEF --> FUNC_DEFS
    ADD_FUNC_DECL --> FUNC_DECLS
    ADD_VAR_DEF --> VAR_DEFS
    ADD_VAR_DECL --> VAR_DECLS
    ADD_SYMBOL --> SYMBOLS
    SET_CF_TARGETS --> CF_TARGETS
```
**Figure 2: Specification Class Internal Structure**

Sources: [python/anvill/program.py:31-286]()

### Entity Management Strategy

The `Specification` class distinguishes between **definitions** and **declarations**:

- **Definitions**: Complete entity information including body/data (functions with analyzed code, variables with memory contents)
- **Declarations**: Forward references (external functions, imported variables)

The class maintains separate dictionaries for each category to ensure that definitions take precedence over declarations. When adding an entity:

1. Check if already in definitions → skip
2. Check if in declarations → upgrade to definition (removing from declarations)
3. Otherwise → add to appropriate dictionary

Sources: [python/anvill/program.py:105-162]()

### Key Specification Methods

| Method | Purpose | Parameters |
|--------|---------|-----------|
| `get_function(ea)` | Retrieve or create function at address | `ea: int` → `Optional[Function]` |
| `get_variable(ea)` | Retrieve or create variable at address | `ea: int` → `Optional[Variable]` |
| `add_function_definition(ea, add_refs_as_defs)` | Register function with full analysis | `ea: int`, `add_refs_as_defs: bool` |
| `add_variable_definition(ea, add_refs_as_defs, ignore_no_refs)` | Register variable with memory data | `ea: int`, `add_refs_as_defs: bool`, `ignore_no_refs: bool` |
| `add_symbol(ea, name)` | Attach symbolic name to address | `ea: int`, `name: str` |
| `set_control_flow_targets(source, dest_list, complete)` | Record branch targets with context | `source: int`, `dest_list: List[int]`, `complete: bool` |
| `proto()` | Serialize to JSON dictionary | Returns `Dict[str, Any]` |

Sources: [python/anvill/program.py:47-285]()

## Platform Adapter Pattern

Anvill's specification generation uses an abstract base class pattern to support multiple disassembler platforms. The `Specification`, `Function`, and `Variable` classes define abstract methods that are implemented by platform-specific adapters.

```mermaid
classDiagram
    class Specification {
        <<abstract>>
        +get_function_impl(ea)*
        +get_variable_impl(ea)*
        +get_symbols_impl(ea)*
        +get_context_assignments_for_addr(ea)*
    }
    
    class Function {
        <<abstract>>
        +visit(program, is_def, add_refs)*
        +address() int
        +type() FunctionType
        +parameters() List~Location~
        +return_values() List~Location~
    }
    
    class Variable {
        <<abstract>>
        +visit(program, is_def, add_refs, ignore)*
        +address() int
        +type() Type
    }
    
    class BNProgram {
        +bv: BinaryView
        +get_function_impl(ea)
        +get_variable_impl(ea)
    }
    
    class BNFunction {
        +_bn_func: BinaryNinja.Function
        +visit(program, is_def, add_refs)
    }
    
    class BNVariable {
        +_bn_var: DataVariable
        +visit(program, is_def, add_refs, ignore)
    }
    
    class IDAProgram {
        +get_function_impl(ea)
        +get_variable_impl(ea)
    }
    
    class IDAFunction {
        +visit(program, is_def, add_refs)
    }
    
    class IDAVariable {
        +_ida_seg
        +visit(program, is_def, add_refs, ignore)
    }
    
    Specification <|-- BNProgram
    Specification <|-- IDAProgram
    Function <|-- BNFunction
    Function <|-- IDAFunction
    Variable <|-- BNVariable
    Variable <|-- IDAVariable
    
    BNProgram ..> BNFunction : creates
    BNProgram ..> BNVariable : creates
    IDAProgram ..> IDAFunction : creates
    IDAProgram ..> IDAVariable : creates
```
**Figure 3: Platform Adapter Class Hierarchy**

Sources: [python/anvill/program.py:31-99](), [python/anvill/function.py:18-126](), [python/anvill/var.py:15-42]()

## Entity Extraction Process

The extraction process uses a **visitor pattern** where each entity type (Function, Variable) implements a `visit()` method that recursively processes referenced entities. The `add_refs_as_defs` parameter controls whether references should be extracted as full definitions or minimal declarations.

```mermaid
sequenceDiagram
    participant Main as __main__.py
    participant Spec as Specification
    participant Func as Function
    participant Var as Variable
    participant Mem as Memory
    
    Main->>Spec: add_function_definition(ea, True)
    Spec->>Spec: get_function(ea)
    Spec->>Spec: get_function_impl(ea)
    Note over Spec: Platform creates BNFunction<br/>or IDAFunction
    Spec->>Func: visit(spec, is_def=True, add_refs=True)
    
    loop For each referenced entity
        Func->>Spec: try_add_referenced_entity(ref_ea, True)
        alt Reference is function
            Spec->>Spec: try_add_function_definition(ref_ea, True)
            Note over Spec: Recursive function extraction
        else Reference is variable
            Spec->>Spec: add_variable_definition(ref_ea, True)
            Spec->>Var: visit(spec, is_def=True, add_refs=True)
            Var->>Mem: map_byte(ea, val, writable, executable)
            Note over Mem: Extract memory contents
        end
    end
    
    Main->>Spec: add_variable_definition(ea, True)
    Spec->>Var: visit(spec, is_def=True, add_refs=True)
    
    loop For each byte in variable
        Var->>Mem: map_byte(ea, val, writable, executable)
    end
```
**Figure 4: Recursive Entity Extraction via Visitor Pattern**

Sources: [python/anvill/program.py:140-220](), [python/anvill/binja/bnvariable.py:21-66]()

### Add References As Definitions

The `add_refs_as_defs` parameter controls the extraction depth:

- **`add_refs_as_defs=True`**: Referenced entities are extracted as definitions with full analysis
  - Used for functions and variables reachable from the specified entrypoint
  - Recursively processes all references, building the complete closure
  - Extracts memory contents for variables

- **`add_refs_as_defs=False`**: Referenced entities are added as declarations only
  - Used for external/imported functions
  - Creates forward references without full analysis
  - Minimal metadata extraction

Sources: [python/anvill/program.py:187-220]()

### Entity Extraction Flow

```mermaid
flowchart TD
    START["add_function_definition(ea, add_refs=True)"]
    GET["get_function(ea)"]
    CHECK_EXISTS{"Already in<br/>_func_defs?"}
    CHECK_DECL{"In _func_decls?"}
    ADD_DEF["Add to _func_defs"]
    REMOVE_DECL["Remove from _func_decls"]
    VISIT["func.visit(spec, is_def=True, add_refs=True)"]
    
    FIND_REFS["Platform extracts<br/>code references"]
    TRY_REF["try_add_referenced_entity(ref_ea, True)"]
    IS_FUNC{"Is function?"}
    RECURSE["add_function_definition(ref_ea, True)"]
    ADD_VAR["add_variable_definition(ref_ea, True)"]
    
    START --> GET
    GET --> CHECK_EXISTS
    CHECK_EXISTS -->|Yes| DONE["Return True"]
    CHECK_EXISTS -->|No| CHECK_DECL
    CHECK_DECL -->|Yes| REMOVE_DECL
    CHECK_DECL -->|No| ADD_DEF
    REMOVE_DECL --> ADD_DEF
    ADD_DEF --> VISIT
    
    VISIT --> FIND_REFS
    FIND_REFS --> TRY_REF
    TRY_REF --> IS_FUNC
    IS_FUNC -->|Yes| RECURSE
    IS_FUNC -->|No| ADD_VAR
    RECURSE --> TRY_REF
    ADD_VAR --> TRY_REF
```
**Figure 5: Function Definition Extraction with Reference Recursion**

Sources: [python/anvill/program.py:140-151](), [python/anvill/program.py:199-219]()

## Memory and Symbol Collection

During variable extraction, the Binary Ninja adapter reads the actual byte contents from the binary and records them in the `Memory` object. This ensures that the specification contains not just variable declarations but also their initialized data values.

### Memory Mapping Process

The `BNVariable.visit()` method demonstrates memory extraction:

```mermaid
flowchart LR
    VAR["BNVariable.visit()"]
    CHECK_DEF{"is_definition?"}
    CHECK_TYPE{"Type valid?"}
    CALC["Calculate range<br/>begin = address<br/>end = address + type.size()"]
    
    LOOP["For each byte ea in [begin, end)"]
    GET_SEG["Get segment at ea"]
    READ["BinaryReader.read8()"]
    MAP["memory.map_byte(ea, val, writable, executable)"]
    
    VAR --> CHECK_DEF
    CHECK_DEF -->|No| RETURN
    CHECK_DEF -->|Yes| CHECK_TYPE
    CHECK_TYPE -->|Invalid| RETURN
    CHECK_TYPE -->|Valid| CALC
    CALC --> LOOP
    LOOP --> GET_SEG
    GET_SEG --> READ
    READ --> MAP
    MAP --> LOOP
```
**Figure 6: Variable Memory Extraction Process**

Sources: [python/anvill/binja/bnvariable.py:21-66]()

### Memory Class Structure

| Field | Type | Purpose |
|-------|------|---------|
| `_bytes` | `Dict[int, Tuple[int, bool, bool]]` | Maps address → (value, writable, executable) |

The `Memory.proto()` method consolidates adjacent bytes with identical permissions into contiguous regions for efficient serialization:

Sources: [python/anvill/mem.py:12-39]()

### Symbol Collection

The CLI processes Binary Ninja symbols to attach human-readable names:

```python
# From __main__.py
for s in bv.get_symbols():
    ea, name = s.address, s.name
    
    # External symbols keep original name
    if section_name == ".extern":
        p.add_symbol(ea, name)
    
    # main, Global, and Weak bindings keep original name
    elif name == "main" or \
         s.binding == GlobalBinding or \
         s.binding == WeakBinding:
        p.add_symbol(ea, name)
    
    # Others get address suffix to avoid collisions
    else:
        p.add_symbol(ea, f"{name}_{ea:x}")
```

Sources: [python/anvill/__main__.py:122-144]()

## Control Flow Information

The specification can include control flow override information, which is particularly useful for handling indirect branches and switch statements. The `set_control_flow_targets()` method records the possible destinations from a given source address along with processor context assignments.

### ControlFlowTargetList Structure

```python
@dataclass
class ControlFlowTargetList:
    source: int = 0
    destination_list: List[Tuple[int, Dict[str, int]]] = field(default_factory=list)
    complete: bool = False
```

- **`source`**: The address of the branch instruction
- **`destination_list`**: List of (target_address, context_assignments) tuples
- **`complete`**: Whether this is the complete set of targets (vs. partial analysis)

Sources: [python/anvill/program.py:23-29]()

### Context Assignments

Context assignments capture processor-specific state at branch targets, such as:
- ARM/Thumb mode switching (T32/A32)
- MIPS delay slot information
- Other architecture-specific execution context

The specification queries platform-specific context information via the abstract method:

```python
@abstractmethod
def get_context_assignments_for_addr(self, ea: int) -> Dict[str, int]:
    ...
```

Sources: [python/anvill/program.py:86-87](), [python/anvill/program.py:164-185]()

## Serialization to JSON

The final step converts the in-memory `Specification` object to a JSON-compatible dictionary via the `proto()` method. This method aggregates all collected metadata:

### Proto Output Structure

| Field | Source | Description |
|-------|--------|-------------|
| `arch` | `_arch.name()` | Architecture name (e.g., "amd64", "x86", "aarch64") |
| `os` | `_os.name()` | Operating system name (e.g., "linux", "windows", "macos") |
| `functions` | `_func_defs` + `_func_decls` | All function entities with parameters, returns, calling convention |
| `variables` | `_var_defs` + `_var_decls` | All variable entities with types |
| `symbols` | `_symbols` | Address → name mappings |
| `memory` | `_memory.proto()` | Consolidated memory regions with byte data |
| `control_flow_redirections` | `_control_flow_redirections` | Source → destination address mappings |
| `control_flow_targets` | `_control_flow_targets` | Branch target lists with context |
| `call_sites` | `_call_sites` | Function call metadata |

The method sorts all collections by address for deterministic output:

```python
funcs.sort(key=lambda o: o["address"])
variables.sort(key=lambda o: o["address"])
symbols.sort(key=lambda t: t[0])
redirects.sort(key=lambda t: t[0])
targets.sort(key=lambda o: o["source"])
call_sites.sort(key=lambda o: (o["function_address"], o["address"]))
```

Sources: [python/anvill/program.py:225-285]()

### Complete Extraction Summary

The specification generation process can be summarized as:

```mermaid
graph LR
    BINARY["Binary Executable<br/>(ELF/PE/Mach-O)"]
    BV["Binary Ninja<br/>BinaryView"]
    FUNCS["Function Extraction<br/>via BNFunction.visit()"]
    VARS["Variable Extraction<br/>via BNVariable.visit()"]
    SYMS["Symbol Collection<br/>from BinaryView.symbols"]
    MEM["Memory Extraction<br/>via BinaryReader"]
    CF["Control Flow<br/>via set_control_flow_targets()"]
    
    SPEC["Specification Object<br/>Central Repository"]
    PROTO["proto() Method"]
    JSON["JSON Output<br/>Specification File"]
    
    BINARY --> BV
    BV --> FUNCS
    BV --> VARS
    BV --> SYMS
    BV --> MEM
    BV --> CF
    
    FUNCS --> SPEC
    VARS --> SPEC
    SYMS --> SPEC
    MEM --> SPEC
    CF --> SPEC
    
    SPEC --> PROTO
    PROTO --> JSON
```
**Figure 7: Complete Specification Generation Data Flow**

Sources: [python/anvill/__main__.py:27-177](), [python/anvill/program.py:31-286]()

---

# Page: Specification Format

# Specification Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



The specification format is the JSON/Protobuf serialization schema that serves as the data exchange boundary between Anvill's Python frontend and C++ backend. It encodes low-level ABI information about functions, global variables, memory maps, control flow, and symbols extracted from binary programs. The specification enables the Python layer to communicate program structure to the C++ lifting and optimization infrastructure without requiring direct runtime integration.

For information about the recursive type encoding strings used within specifications, see [Type Encoding](#7.1).

## Overview and Purpose

The specification format is designed to be:

- **Modular**: Multiple specification documents can represent different portions of a single binary
- **Architecture-agnostic**: Supports x86, x86-64, ARM, AArch64, SPARC architectures
- **ABI-explicit**: Captures register/memory locations of parameters, return values, and calling conventions
- **Self-contained**: Includes concrete memory bytes alongside metadata

A specification document is not intended to encode an entire binary comprehensively. Instead, it focuses on specific functions, variables, and memory regions of interest, allowing incremental and targeted decompilation workflows.

Sources: [docs/SpecificationFormat.md:1-483](), [python/anvill/program.py:31-286]()

## Specification Document Structure

```mermaid
graph TB
    SPEC["Specification Document<br/>(JSON/Protobuf)"]
    
    ARCH["arch<br/>Architecture Name"]
    OS["os<br/>Operating System"]
    FUNCS["functions[]<br/>Function Declarations"]
    VARS["variables[]<br/>Variable Declarations"]
    SYMS["symbols[]<br/>Address-to-Name Mappings"]
    MEM["memory[]<br/>Memory Range Specifications"]
    CFR["control_flow_redirections[]<br/>Jump Redirections"]
    CFT["control_flow_targets[]<br/>Indirect Jump Targets"]
    CS["call_sites[]<br/>Call Site Declarations"]
    
    SPEC --> ARCH
    SPEC --> OS
    SPEC --> FUNCS
    SPEC --> VARS
    SPEC --> SYMS
    SPEC --> MEM
    SPEC --> CFR
    SPEC --> CFT
    SPEC --> CS
    
    FUNCS --> FDECL["FunctionDecl<br/>address, parameters,<br/>return_values, calling_convention,<br/>context_assignments"]
    VARS --> VDECL["VariableDecl<br/>address, type"]
    MEM --> MRANGE["MemoryRange<br/>address, data,<br/>is_writeable, is_executable"]
    CFT --> TLIST["TargetList<br/>source, destinations,<br/>is_complete"]
```

**Top-Level Fields**

The root specification object contains the following fields:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `arch` | string | Yes | Architecture name (e.g., "amd64", "x86", "aarch64") |
| `os` | string | Yes | Operating system name (e.g., "linux", "macos", "windows") |
| `functions` | array | Yes | List of function declaration objects |
| `variables` | array | Yes | List of global variable declaration objects |
| `symbols` | array | Yes | List of `[address, name]` tuples |
| `memory` | array | Yes | List of memory range objects with concrete bytes |
| `control_flow_redirections` | array | Optional | List of `[source_addr, dest_addr]` tuples |
| `control_flow_targets` | array | Optional | List of indirect jump target specifications |
| `call_sites` | array | Optional | List of call site specific declarations |

Sources: [python/anvill/program.py:225-285](), [docs/SpecificationFormat.md:72-79]()

## Architecture and Operating System

### Architecture Specification

The `arch` field specifies the instruction set architecture and determines:
- Instruction decoder selection
- Register set definition
- Memory access endianness
- Pointer size (address width)

Supported architectures include:

| Architecture Name | Address Width | Endianness | Instruction Sets |
|------------------|---------------|------------|------------------|
| `x86` | 32-bit | Little | x87, MMX, SSE |
| `x86_avx` | 32-bit | Little | x87, MMX, SSE, AVX |
| `x86_avx512` | 32-bit | Little | x87, MMX, SSE, AVX, AVX512 |
| `amd64` | 64-bit | Little | x87, MMX, SSE |
| `amd64_avx` | 64-bit | Little | x87, MMX, SSE, AVX |
| `amd64_avx512` | 64-bit | Little | x87, MMX, SSE, AVX, AVX512 |
| `aarch64` | 64-bit | Little | ARMv8 with NEON |
| `aarch32` | 32-bit | Little | ARMv8 32-bit mode |
| `sparc32` | 32-bit | Big | SPARCv8+ |
| `sparc64` | 64-bit | Big | SPARCv9 |

Sources: [lib/Specification.cpp:265-314](), [docs/SpecificationFormat.md:95-110]()

### Operating System Specification

The `os` field specifies the operating system, which influences:
- Default calling conventions
- System call interfaces
- Dynamic linking semantics

Supported operating systems:

| OS Name | Platforms |
|---------|-----------|
| `linux` | x86, x86-64, ARM, AArch64, SPARC |
| `macos` | x86-64, AArch64 |
| `windows` | x86, x86-64 |
| `solaris` | SPARC |

Sources: [lib/Specification.cpp:296-302](), [docs/SpecificationFormat.md:134-139]()

## Function Declarations

Function declarations encode sufficient information to:
1. Generate valid function calls with correct argument placement
2. Extract arguments on function entry
3. Extract return values after function calls
4. Store return values before function returns

```mermaid
graph TB
    FDECL["FunctionDecl"]
    
    ADDR["address<br/>uint64_t<br/>Function entry point"]
    CTX["context_assignments<br/>map&lt;string, uint64_t&gt;<br/>Decoder context registers"]
    RA["return_address<br/>ValueDecl<br/>Return address location"]
    RSP["return_stack_pointer<br/>ValueDecl<br/>SP after return"]
    PARAMS["parameters[]<br/>ParameterDecl<br/>Input values"]
    RETS["return_values[]<br/>ValueDecl<br/>Output values"]
    CC["calling_convention<br/>uint32_t<br/>LLVM CC ID"]
    FLAGS["is_variadic, is_noreturn<br/>bool<br/>Function properties"]
    
    FDECL --> ADDR
    FDECL --> CTX
    FDECL --> RA
    FDECL --> RSP
    FDECL --> PARAMS
    FDECL --> RETS
    FDECL --> CC
    FDECL --> FLAGS
    
    PARAMS --> PLOC["Location<br/>register or memory"]
    RETS --> RLOC["Location<br/>register or memory"]
    RA --> RALOC["Location<br/>register or memory"]
    RSP --> RSPLOC["Location<br/>register + offset"]
    
    PLOC --> PTYPE["type<br/>Type encoding string"]
    RLOC --> RTYPE["type<br/>Type encoding string"]
```

### Function Address

Each function is uniquely identified by its `address` field. Functions whose addresses do not correspond to memory ranges in the `memory` section are treated as external declarations (e.g., library functions).

```json
{
  "address": 4416
}
```

Sources: [docs/SpecificationFormat.md:161-177](), [include/anvill/Declarations.h:185-204]()

### Context Assignments

The `context_assignments` field specifies initial values for architecture-specific context registers that control instruction decoding. This is essential for architectures like ARM where the Thumb mode bit determines instruction set interpretation.

```json
{
  "context_assignments": {
    "TMReg": 1
  }
}
```

The ARM Thumb mode register (`TMReg`) set to 1 indicates Thumb-2 instruction decoding should be used for this function.

Sources: [docs/SpecificationFormat.md:179-189](), [python/anvill/binja/bnfunction.py:61-69](), [lib/Specification.cpp:177-186]()

### Return Address Location

The `return_address` field describes where the return address resides upon function entry, expressed relative to the machine state before the first instruction executes.

**Register-based return address (AArch64 example):**
```json
{
  "return_address": {
    "register": "LR",
    "type": "L"
  }
}
```

**Memory-based return address (x86-64 example):**
```json
{
  "return_address": {
    "memory": {
      "register": "RSP",
      "offset": 0
    },
    "type": "L"
  }
}
```

This specifies that `QWORD [RSP + 0]` contains the return address on entry.

Sources: [docs/SpecificationFormat.md:191-236](), [include/anvill/Declarations.h:113-117]()

### Return Stack Pointer

The `return_stack_pointer` field models the stack pointer value after the function returns, expressed in terms of the entry state.

```json
{
  "return_stack_pointer": {
    "register": "RSP",
    "offset": 8,
    "type": "L"
  }
}
```

This indicates that after returning, the stack pointer equals its entry value plus 8 bytes (accounting for the popped return address on x86-64).

Sources: [docs/SpecificationFormat.md:238-258](), [include/anvill/Declarations.h:119-125]()

### Parameters

Parameters are specified as an array of `ParameterDecl` objects, each containing:
- `register`: Name of the register holding the parameter (if register-based)
- `memory`: Memory location specification (if stack-based)
- `type`: Type encoding string (see [Type Encoding](#7.1))
- `name`: Optional parameter name

**Register parameter example:**
```json
{
  "register": "RDI",
  "type": "i",
  "name": "argc"
}
```

**Stack parameter example:**
```json
{
  "memory": {
    "register": "ESP",
    "offset": 4
  },
  "type": "i"
}
```

Parameters in the specification directly represent ABI-level locations. If a high-level language parameter is split across multiple registers, each component appears as a separate parameter in the specification.

Sources: [docs/SpecificationFormat.md:260-307](), [include/anvill/Declarations.h:71-75](), [python/anvill/binja/bnfunction.py:266-295]()

### Return Values

Return values are specified similarly to parameters but without names. Multiple return values represent components of a packed structure or multiple output registers.

```json
{
  "return_values": [
    {
      "register": "RAX",
      "type": "i"
    }
  ]
}
```

For functions returning 64-bit values on 32-bit x86, two return value entries would appear:
```json
{
  "return_values": [
    {
      "register": "EAX",
      "type": "I"
    },
    {
      "register": "EDX",
      "type": "I"
    }
  ]
}
```

Sources: [docs/SpecificationFormat.md:308-327](), [include/anvill/Declarations.h:134-139]()

### Calling Convention

The `calling_convention` field specifies the LLVM calling convention ID:

| ID | Convention | Description |
|----|-----------|-------------|
| 0 | C | Default C calling convention |
| 64 | X86_StdCall | Windows stdcall (32-bit) |
| 65 | X86_FastCall | Windows fastcall (32-bit) |
| 70 | X86_ThisCall | C++ thiscall (32-bit) |
| 78 | X86_64_SysV | System V AMD64 ABI |
| 79 | Win64 | Windows x64 calling convention |
| 80 | X86_VectorCall | MSVC vectorcall |

```json
{
  "calling_convention": 78
}
```

Sources: [docs/SpecificationFormat.md:355-387](), [include/anvill/Declarations.h:149-150]()

### Function Flags

**Variadic Functions:**
```json
{
  "is_variadic": true
}
```

Indicates the function accepts a variable number of arguments (e.g., `printf`).

**No-return Functions:**
```json
{
  "is_noreturn": true
}
```

Indicates the function never returns (e.g., `abort`, `exit`).

Sources: [docs/SpecificationFormat.md:329-353](), [include/anvill/Declarations.h:142-147]()

## Variable Declarations

Global variables are specified by their address and type. Like functions, variables not backed by memory ranges in the `memory` section are treated as external.

```json
{
  "variables": [
    {
      "address": 12345,
      "type": "i"
    }
  ]
}
```

The `type` field uses the same encoding as function parameters (see [Type Encoding](#7.1)).

Sources: [docs/SpecificationFormat.md:389-408](), [python/anvill/var.py:15-41](), [include/anvill/Declarations.h:80-96]()

## Symbol Mappings

Symbols associate addresses with names. Multiple symbols may map to the same address (e.g., at section boundaries).

```json
{
  "symbols": [
    [4416, "__libc_csu_init"],
    [4420, ".text_start"]
  ]
}
```

Symbols are represented as `[address, name]` tuples in a flat array, sorted by address for deterministic ordering.

Sources: [python/anvill/program.py:233-236](), [docs/SpecificationFormat.md:410-428](), [lib/Specification.cpp:133-144]()

## Memory Ranges

Memory ranges provide concrete byte values and permission flags for linear address ranges.

```json
{
  "memory": [
    {
      "address": 4416,
      "is_writeable": false,
      "is_executable": true,
      "data": "f30f1efa41574c8d3da32c00004..."
    }
  ]
}
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `address` | integer | Starting address of the range |
| `data` | string | Hex-encoded bytes (even-length string) |
| `is_writeable` | boolean | Write permission flag |
| `is_executable` | boolean | Execute permission flag |

All ranges are implicitly readable. The size of the range is determined by `len(data) / 2`.

Sources: [docs/SpecificationFormat.md:432-463](), [python/anvill/mem.py:1-50](), [lib/Specification.cpp:146-171]()

## Control Flow Information

### Control Flow Redirections

Control flow redirections specify unconditional jump re-targetings, typically used for thunks or trampolines.

```json
{
  "control_flow_redirections": [
    [4144, 16488]
  ]
}
```

This indicates that control flow from address `4144` should be redirected to address `16488`.

Sources: [python/anvill/program.py:256-257](), [lib/Specification.cpp:177-196]()

### Control Flow Targets

For indirect jumps, the `control_flow_targets` array specifies possible successor addresses and associated context assignments.

```json
{
  "control_flow_targets": [
    {
      "source": 4144,
      "is_complete": true,
      "destinations": [
        [16488, {"TMReg": 1}],
        [16492, {"TMReg": 0}]
      ]
    }
  ]
}
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `source` | integer | Address of the indirect jump instruction |
| `is_complete` | boolean | Whether all possible targets are enumerated |
| `destinations` | array | List of `[address, context_assignments]` tuples |

This enables the lifter to construct complete control flow graphs even when jumps are indirect.

Sources: [docs/SpecificationFormat.md:465-483](), [python/anvill/program.py:164-185](), [lib/Specification.cpp:177-196]()

### Call Sites

Call site declarations provide function-specific type information for individual call sites, overriding general function declarations when available.

Sources: [python/anvill/binja/bnfunction.py:184-327](), [lib/Specification.cpp:75-106]()

## Specification Generation in Python

```mermaid
graph TB
    BV["BinaryView<br/>(Binary Ninja)"]
    PROG["BNProgram / IDAProgram<br/>Specification subclass"]
    FUNC["BNFunction / IDAFunction<br/>Function subclass"]
    VAR["BNVariable / IDAVariable<br/>Variable subclass"]
    MEM["Memory<br/>mem.py"]
    
    BV -->|"extract functions"| FUNC
    BV -->|"extract variables"| VAR
    BV -->|"extract bytes"| MEM
    
    FUNC --> PROG
    VAR --> PROG
    MEM --> PROG
    
    PROG -->|"proto() method"| JSON["JSON/Protobuf<br/>Specification"]
    FUNC -->|"proto() method"| JSON
    VAR -->|"proto() method"| JSON
    MEM -->|"proto() method"| JSON
```

The Python frontend generates specifications through the `Specification.proto()` method, which aggregates data from functions, variables, and memory objects.

**Generation flow:**

1. **Platform Integration**: `BNProgram` or `IDAProgram` classes wrap Binary Ninja or IDA Pro APIs
2. **Entity Extraction**: Functions and variables are extracted via `add_function_definition()` and `add_variable_definition()`
3. **Visitor Pattern**: Each entity's `visit()` method populates memory maps and discovers cross-references
4. **Serialization**: The `proto()` method recursively serializes all entities to JSON

Sources: [python/anvill/program.py:225-285](), [python/anvill/__main__.py:76-173](), [python/anvill/binja/bnfunction.py:346-378]()

### Example: Function Serialization

The `Function.proto()` method in [python/anvill/function.py]() constructs the function declaration JSON:

```python
def proto(self) -> Dict[str, Any]:
    proto = {
        "address": self.address(),
        "parameters": [p.proto() for p in self._params],
        "return_values": [r.proto() for r in self._ret_vals],
    }
    if self._calling_convention:
        proto["calling_convention"] = self._calling_convention.value()
    if self._context_assignments:
        proto["context_assignments"] = self._context_assignments
    # ... additional fields
    return proto
```

Sources: [python/anvill/function.py]()

## Specification Parsing in C++

```mermaid
graph TB
    PB["Protobuf String<br/>specification.pb.h"]
    DECODE["Specification::DecodeFromPB<br/>lib/Specification.cpp:318-373"]
    
    ARCH_OS["GetArch()<br/>Validate arch + OS"]
    PARSE["ParseSpecification()<br/>lib/Specification.cpp:40-241"]
    
    TRANS["ProtobufTranslator<br/>lib/Protobuf.cpp"]
    
    FDECL["FunctionDecl objects<br/>Declarations.h"]
    VDECL["VariableDecl objects<br/>Declarations.h"]
    CSDECL["CallSiteDecl objects<br/>Declarations.h"]
    TDICT["TypeDictionary<br/>Type.h"]
    MEM["Memory map<br/>map&lt;uint64_t, byte&gt;"]
    
    PB --> DECODE
    DECODE --> ARCH_OS
    ARCH_OS --> PARSE
    
    PARSE --> TRANS
    TRANS -->|"DecodeFunction()"| FDECL
    TRANS -->|"DecodeGlobalVar()"| VDECL
    TRANS -->|"DecodeCallsite()"| CSDECL
    TRANS -->|"DecodeTypeMap()"| TDICT
    
    PARSE --> MEM
    
    FDECL --> SPEC_IMPL["SpecificationImpl<br/>lib/Specification.h"]
    VDECL --> SPEC_IMPL
    CSDECL --> SPEC_IMPL
    TDICT --> SPEC_IMPL
    MEM --> SPEC_IMPL
    
    SPEC_IMPL --> SPEC["Specification<br/>Public API"]
```

The C++ backend parses specifications through `Specification::DecodeFromPB()`, which:

1. **Validates architecture and OS**: Creates a `remill::Arch` object via `GetArch()`
2. **Constructs implementation object**: Creates `SpecificationImpl` with `TypeDictionary` and `TypeTranslator`
3. **Parses entities**: Iterates through protobuf message fields, decoding each entity type
4. **Builds indices**: Populates maps for efficient lookup (`address_to_function`, `address_to_var`)
5. **Sorts collections**: Ensures deterministic ordering of functions, variables, etc.

Sources: [lib/Specification.cpp:317-373](), [lib/Specification.h:28-88]()

### Decoding Process

The `ProtobufTranslator` class in [lib/Protobuf.cpp]() handles the conversion from protobuf messages to C++ objects:

```cpp
// Decode a function from protobuf
auto maybe_func = translator.DecodeFunction(func);
if (!maybe_func.Succeeded()) {
  // Handle error
}
auto func_obj = maybe_func.Value();
auto func_ptr = new FunctionDecl(std::move(func_obj));
functions.emplace_back(func_ptr);
address_to_function.emplace(func_address, func_ptr);
```

Each decoding method (`DecodeFunction`, `DecodeGlobalVar`, etc.) returns a `Result<T, std::string>` that either contains the decoded object or an error message.

Sources: [lib/Specification.cpp:50-73](), [lib/Protobuf.cpp]()

### Type Translation

Type encoding strings are parsed into LLVM types through the `TypeTranslator`:

```cpp
TypeDictionary type_dictionary(context);
TypeTranslator type_translator(type_dictionary, arch.get());
```

The translator maintains a `TypeDictionary` that caches parsed types to avoid redundant parsing and ensures structural sharing for recursive types.

Sources: [lib/Specification.cpp:35-38](), [anvill/Type.h]()

## Specification Consumption by Lifters

```mermaid
graph TB
    SPEC["Specification"]
    
    PROVIDERS["Provider Interfaces"]
    TP["SpecificationTypeProvider<br/>Providers.cpp"]
    MP["SpecificationMemoryProvider<br/>Providers.cpp"]
    CFP["SpecificationControlFlowProvider<br/>Providers.cpp"]
    
    LIFTER["EntityLifter<br/>Lifters.cpp"]
    FUNC_LIFT["LiftEntity(FunctionDecl)<br/>FunctionLifter"]
    VAR_LIFT["LiftEntity(VariableDecl)<br/>ValueLifter"]
    
    LLVM_IR["LLVM IR<br/>Functions & Globals"]
    
    SPEC --> TP
    SPEC --> MP
    SPEC --> CFP
    
    TP --> PROVIDERS
    MP --> PROVIDERS
    CFP --> PROVIDERS
    
    PROVIDERS --> LIFTER
    
    LIFTER --> FUNC_LIFT
    LIFTER --> VAR_LIFT
    
    FUNC_LIFT --> LLVM_IR
    VAR_LIFT --> LLVM_IR
```

The parsed specification feeds into the Provider architecture:

- **SpecificationTypeProvider**: Provides function types, variable types, and register states from the specification
- **SpecificationMemoryProvider**: Provides byte values and permissions from memory ranges
- **SpecificationControlFlowProvider**: Provides control flow overrides for indirect jumps and calls

These providers are injected into `LifterOptions` and used by `EntityLifter` to drive the lifting process.

Sources: [lib/Providers.cpp](), [lib/Lifters.cpp](), [bin/Decompile/Main.cpp:121-160]()

## Example: Complete Specification

```json
{
  "arch": "amd64",
  "os": "linux",
  "functions": [
    {
      "address": 4416,
      "context_assignments": {},
      "return_address": {
        "memory": {
          "register": "RSP",
          "offset": 0
        },
        "type": "L"
      },
      "return_stack_pointer": {
        "register": "RSP",
        "offset": 8,
        "type": "L"
      },
      "parameters": [
        {
          "register": "RDI",
          "type": "i",
          "name": "argc"
        },
        {
          "register": "RSI",
          "type": "**b",
          "name": "argv"
        }
      ],
      "return_values": [
        {
          "register": "RAX",
          "type": "i"
        }
      ],
      "calling_convention": 78,
      "is_variadic": false,
      "is_noreturn": false
    }
  ],
  "variables": [
    {
      "address": 8192,
      "type": "i"
    }
  ],
  "symbols": [
    [4416, "main"],
    [8192, "global_counter"]
  ],
  "memory": [
    {
      "address": 4416,
      "is_writeable": false,
      "is_executable": true,
      "data": "554889e5..."
    },
    {
      "address": 8192,
      "is_writeable": true,
      "is_executable": false,
      "data": "00000000"
    }
  ],
  "control_flow_redirections": [],
  "control_flow_targets": [],
  "call_sites": []
}
```

Sources: [docs/SpecificationFormat.md:8-69](), [bin/Decompile/tests/scripts/roundtrip.py:75-88]()

---

# Page: LLVM IR Lifting

# LLVM IR Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/Arch.h](lib/Arch/Arch.h)
- [lib/Arch/X86_64_SysV.cpp](lib/Arch/X86_64_SysV.cpp)
- [lib/Arch/X86_C.cpp](lib/Arch/X86_C.cpp)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)

</details>



## Purpose and Scope

LLVM IR Lifting is the C++ backend process that transforms parsed specifications into executable LLVM IR bitcode. This phase consumes the JSON/Protobuf specification (see [Specification Format](#4.2)) and produces lifted LLVM IR modules containing functions and global variables. The lifting process includes instruction decoding via Remill, semantic lifting of individual instructions, control flow graph construction, function call handling, and data initialization.

This page covers the core lifting mechanisms. For specification generation, see [Specification Generation](#4.1). For post-lifting optimizations, see [Optimization Pipeline](#4.4). For architectural details like calling conventions, see [Calling Convention System](#6.3).

---

## System Architecture

### Lifting Flow

```mermaid
flowchart TB
    subgraph Input["Input Layer"]
        SPEC["Specification<br/>(parsed from JSON)"]
        TYPE_DICT["TypeDictionary"]
        FUNC_DECL["FunctionDecl"]
        VAR_DECL["VariableDecl"]
    end
    
    subgraph Providers["Provider Layer"]
        TYPE_PROV["TypeProvider<br/>SpecificationTypeProvider"]
        MEM_PROV["MemoryProvider<br/>SpecificationMemoryProvider"]
        CF_PROV["ControlFlowProvider<br/>SpecificationControlFlowProvider"]
    end
    
    subgraph Lifters["Lifting Layer"]
        ENT_LIFTER["EntityLifter<br/>EntityLifterImpl"]
        FUNC_LIFTER["FunctionLifter"]
        VAL_LIFTER["ValueLifter<br/>ValueLifterImpl"]
    end
    
    subgraph Remill["Remill Integration"]
        ARCH["remill::Arch"]
        DECODER["DecodeInstruction"]
        SEM_LIFTER["InstructionLifter<br/>(semantics)"]
        INTRINSICS["IntrinsicTable"]
    end
    
    subgraph Output["Output Layer"]
        LIFTED_FUNC["llvm::Function<br/>(lifted code)"]
        GLOBAL_VAR["llvm::GlobalVariable<br/>(lifted data)"]
        MODULE["llvm::Module"]
    end
    
    SPEC --> TYPE_DICT
    SPEC --> FUNC_DECL
    SPEC --> VAR_DECL
    SPEC --> TYPE_PROV
    SPEC --> MEM_PROV
    SPEC --> CF_PROV
    
    TYPE_PROV --> ENT_LIFTER
    MEM_PROV --> ENT_LIFTER
    CF_PROV --> ENT_LIFTER
    TYPE_DICT --> ENT_LIFTER
    
    FUNC_DECL --> FUNC_LIFTER
    VAR_DECL --> VAL_LIFTER
    
    ENT_LIFTER --> FUNC_LIFTER
    ENT_LIFTER --> VAL_LIFTER
    
    FUNC_LIFTER --> ARCH
    FUNC_LIFTER --> DECODER
    FUNC_LIFTER --> SEM_LIFTER
    FUNC_LIFTER --> INTRINSICS
    
    VAL_LIFTER --> GLOBAL_VAR
    FUNC_LIFTER --> LIFTED_FUNC
    
    LIFTED_FUNC --> MODULE
    GLOBAL_VAR --> MODULE
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:155-189](), [lib/Lifters/ValueLifter.cpp:366-370](), [include/anvill/Lifters.h:291-342]()

The lifting system operates in layers. The Provider layer abstracts data sources (types, memory, control flow). The Lifting layer coordinates instruction decoding and LLVM IR generation. Remill provides architecture-specific instruction decoding and semantic lifting.

---

## Core Components

### EntityLifter and LifterOptions

`EntityLifter` is the top-level interface for lifting entities (functions and variables). It wraps `EntityLifterImpl` which orchestrates the entire lifting process.

```mermaid
graph TB
    OPTS["LifterOptions"]
    ENT["EntityLifter"]
    ENT_IMPL["EntityLifterImpl"]
    FUNC_LIFT["FunctionLifter"]
    VAL_LIFT_IMPL["ValueLifterImpl"]
    
    OPTS -->|"arch<br/>module<br/>providers"| ENT
    ENT -->|"impl"| ENT_IMPL
    ENT_IMPL -->|"contains"| FUNC_LIFT
    ENT_IMPL -->|"contains"| VAL_LIFT_IMPL
    ENT_IMPL -->|"entity_map<br/>(address → llvm::Constant)"| TRACKING["Entity Tracking"]
```

**Sources:** [include/anvill/Lifters.h:152-285](), [include/anvill/Lifters.h:291-342]()

`LifterOptions` configures the lifting process:
- `arch`: Target architecture (Remill's `remill::Arch`)
- `module`: LLVM module into which code is lifted
- `type_provider`, `memory_provider`, `control_flow_provider`: Data source abstractions
- `state_struct_init_procedure`: How to initialize the Remill State structure
- `program_counter_init_procedure`, `stack_pointer_init_procedure`: Register initialization strategies
- `pc_metadata_name`: Metadata to attach to instructions for provenance tracking

---

### FunctionLifter

`FunctionLifter` is the core component responsible for lifting function code. It manages instruction decoding, control flow orchestration, and integration with Remill's semantic lifters.

**Key Responsibilities:**
- Decode instructions from memory using `DecodeInstructionInto`
- Orchestrate control flow via `Visit*` methods
- Build LLVM basic blocks and branches
- Handle function calls (direct, indirect)
- Integrate with calling conventions

**Sources:** [lib/Lifters/FunctionLifter.h:52-473](), [lib/Lifters/FunctionLifter.cpp:153-189]()

### ValueLifter

`ValueLifter` handles lifting of global data, constants, and pointers. It interprets byte sequences as LLVM constants based on type information.

**Key Responsibilities:**
- Interpret byte arrays as typed LLVM constants
- Resolve pointer references to functions and variables
- Handle recursive type structures (structs, arrays, vectors)

**Sources:** [lib/Lifters/ValueLifter.cpp:372-394](), [include/anvill/Lifters.h:344-366]()

---

## Instruction Decoding and Semantic Lifting

### Decoding Process

```mermaid
flowchart TB
    START["Instruction Address"]
    
    subgraph Decode["DecodeInstructionInto"]
        READ_BYTES["Read bytes from<br/>MemoryProvider"]
        CHECK_EXEC["Check executable<br/>permissions"]
        CALL_REMILL["Call arch->DecodeInstruction<br/>or DecodeDelayedInstruction"]
    end
    
    subgraph Result["remill::Instruction"]
        BYTES["bytes: vector<char>"]
        PC["pc: uint64_t"]
        NEXT_PC["next_pc: uint64_t"]
        CATEGORY["category: variant"]
        OPS["operands: vector"]
    end
    
    START --> READ_BYTES
    READ_BYTES --> CHECK_EXEC
    CHECK_EXEC --> CALL_REMILL
    CALL_REMILL --> BYTES
    CALL_REMILL --> PC
    CALL_REMILL --> NEXT_PC
    CALL_REMILL --> CATEGORY
    CALL_REMILL --> OPS
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:237-279]()

The decoding process:
1. **Read Instruction Bytes**: Query `MemoryProvider` for bytes at the instruction address. For variable-length architectures (x86), read up to `MaxInstructionSize`; for fixed-width (ARM, SPARC), read exactly the instruction width.
2. **Validate Permissions**: Ensure bytes have executable permissions (`kReadableExecutable` or `kReadableWritableExecutable`).
3. **Invoke Remill Decoder**: Call `arch->DecodeInstruction()` or `arch->DecodeDelayedInstruction()` (for delay slot architectures) to populate a `remill::Instruction` structure.
4. **Categorize**: The instruction's category (normal, jump, call, return, etc.) determines subsequent control flow handling.

### Semantic Lifting via Remill

After decoding, Remill lifts instruction semantics:

```mermaid
flowchart LR
    INST["remill::Instruction"]
    LIFTER["inst.GetLifter()->LiftIntoBlock"]
    SEMANTICS["Instruction Semantics Function<br/>(from semantics_module)"]
    BLOCK["llvm::BasicBlock"]
    STATE["State pointer"]
    
    INST --> LIFTER
    LIFTER -->|"inline call"| SEMANTICS
    SEMANTICS -->|"updates"| STATE
    LIFTER -->|"produces instructions in"| BLOCK
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:858]()

Remill provides pre-lifted instruction semantics in a module (`semantics_module`). Each instruction is associated with a semantics function. The lifter inlines this function into the target basic block, operating on the emulated `State` structure.

---

## Control Flow Construction

### Work List Algorithm

Function lifting uses a work-list driven approach:

```mermaid
flowchart TB
    ENTRY["Start at function<br/>entry address"]
    WORKLIST["edge_work_list<br/>set<from_addr, to_addr>"]
    POP["Pop edge from worklist"]
    BLOCK_EXIST{"Block for<br/>to_addr exists?"}
    CREATE["Create llvm::BasicBlock<br/>at to_addr"]
    DECODE["Decode instruction<br/>at to_addr"]
    VISIT["Visit instruction<br/>(control flow categorization)"]
    ADD_EDGES["Add successor edges<br/>to worklist"]
    EMPTY{"Worklist<br/>empty?"}
    DONE["Lifting complete"]
    
    ENTRY --> WORKLIST
    WORKLIST --> POP
    POP --> BLOCK_EXIST
    BLOCK_EXIST -->|"No"| CREATE
    BLOCK_EXIST -->|"Yes"| DECODE
    CREATE --> DECODE
    DECODE --> VISIT
    VISIT --> ADD_EDGES
    ADD_EDGES --> EMPTY
    EMPTY -->|"No"| POP
    EMPTY -->|"Yes"| DONE
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:205-224](), [lib/Lifters/FunctionLifter.cpp:1437-1453]()

The work list stores control flow edges `(from_addr, to_addr)`. The algorithm:
1. Creates an `llvm::BasicBlock` for each unique target address
2. Decodes the instruction at that address
3. Invokes the appropriate `Visit*` method based on instruction category
4. Adds successor edges to the work list
5. Continues until the work list is empty

### Control Flow Categorization

Instructions are visited based on their category:

| Category | Visit Method | Description |
|----------|-------------|-------------|
| `NormalInsn` | `VisitNormal` | Straight-line instruction, branch to `next_pc` |
| `NoOp` | `VisitNoOp` | No-op, treated like normal |
| `DirectJump` | `VisitDirectJump` | Jump to known `branch_taken_pc` |
| `IndirectJump` | `VisitIndirectJump` | Register/memory-indirect jump |
| `DirectFunctionCall` | `VisitDirectFunctionCall` | Call to known address |
| `IndirectFunctionCall` | `VisitIndirectFunctionCall` | Call via register/memory |
| `FunctionReturn` | `VisitFunctionReturn` | Return from function |
| `ConditionalInstruction` | `VisitConditionalInstruction` | Conditional branch |
| `InvalidInsn` | `VisitInvalid` | Invalid/undecoded bytes |
| `ErrorInsn` | `VisitError` | Guaranteed trap (e.g., `ud2`) |
| `AsyncHyperCall` | `VisitAsyncHyperCall` | System call |

**Sources:** [lib/Lifters/FunctionLifter.h:240-310](), [lib/Lifters/FunctionLifter.cpp:283-841]()

### Jump Tables and Switch Instructions

Indirect jumps with known targets (e.g., switch/jump tables) are lifted as LLVM `switch` instructions:

```mermaid
flowchart TB
    IND_JUMP["Indirect jump instruction"]
    CF_OVERRIDE["ControlFlowProvider<br/>returns Jump with targets"]
    
    subgraph Switch["DoSwitchBasedIndirectJump"]
        LOAD_PC["Load program counter<br/>into register"]
        ANVILL_SWITCH["Call __anvill_switch_complete<br/>(pc, target1, target2, ...)"]
        SWITCH_INST["Create llvm::SwitchInst<br/>mapping indices to blocks"]
    end
    
    IND_JUMP --> CF_OVERRIDE
    CF_OVERRIDE --> LOAD_PC
    LOAD_PC --> ANVILL_SWITCH
    ANVILL_SWITCH --> SWITCH_INST
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:390-481]()

The `__anvill_switch_complete` intrinsic takes the computed jump target and all possible targets. It returns an index (0, 1, 2...) that maps to the actual target block. This allows LLVM optimizations to reason about the switch structure.

---

## Function Call Handling

### Direct Function Calls

```mermaid
flowchart TB
    DIRECT_CALL["Direct call instruction<br/>branch_taken_pc known"]
    
    subgraph Resolve["CallFunction"]
        GET_TYPE["TryGetTargetFunctionType<br/>from TypeProvider"]
        HAVE_TYPE{"Have function<br/>type?"}
        GET_DECL["Get CallableDecl"]
        CALL["CallCallableDecl"]
    end
    
    subgraph CallDecl["CallCallableDecl"]
        LOAD_PARAMS["Load parameters from<br/>State structure"]
        CREATE_CALL["Create llvm::CallInst"]
        STORE_RETS["Store return values to<br/>State structure"]
        UPDATE_SP["Update stack pointer"]
        UPDATE_PC["Update return PC"]
    end
    
    DIRECT_CALL --> GET_TYPE
    GET_TYPE --> HAVE_TYPE
    HAVE_TYPE -->|"Yes"| GET_DECL
    HAVE_TYPE -->|"No"| FALLBACK["Call __remill_function_call<br/>intrinsic"]
    GET_DECL --> CALL
    CALL --> LOAD_PARAMS
    LOAD_PARAMS --> CREATE_CALL
    CREATE_CALL --> STORE_RETS
    STORE_RETS --> UPDATE_SP
    UPDATE_SP --> UPDATE_PC
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:622-678](), [lib/Lifters/FunctionLifter.cpp:592-617](), [lib/Declarations.cpp:98-193]()

For direct calls:
1. Query `TypeProvider` for the function type at the target address
2. If type information exists, create a proper LLVM `call` instruction
3. Marshal parameters from the emulated State structure according to the calling convention
4. Store return values back to State
5. Update the stack pointer and return address
6. Branch to the return address block

Without type information, fall back to `__remill_function_call` intrinsic.

### Indirect Function Calls

Indirect calls follow the same pattern but query the type provider with both the call site and potential target (if known via control flow overrides).

**Sources:** [lib/Lifters/FunctionLifter.cpp:701-710]()

### Calling Convention Integration

The `CallableDecl::CallFromLiftedBlock` method orchestrates ABI-compliant calling:

1. **Load Return Address**: Extract return address from State (location specified by `return_address`)
2. **Load Parameters**: For each `ParameterDecl`, load value from register or stack location
3. **Create Call**: Generate `llvm::CallInst` with marshaled arguments
4. **Store Returns**: For each `ValueDecl` in `returns`, store result to State
5. **Update Stack Pointer**: Compute new SP based on `return_stack_pointer_offset`
6. **Branch to Return**: Jump to basic block at return address

**Sources:** [lib/Declarations.cpp:98-193]()

---

## Data Lifting

### Global Variable Lifting

```mermaid
flowchart TB
    VAR_DECL["VariableDecl<br/>(address, type)"]
    
    subgraph Query["Memory Query"]
        MEM_PROV["MemoryProvider"]
        READ["Read bytes at address"]
        PERMS["Check permissions"]
    end
    
    subgraph Interpret["ValueLifterImpl::Lift"]
        TYPE_ID["Switch on type->getTypeID()"]
        INTEGER["IntegerTyID:<br/>ConsumeBytesAsInt"]
        POINTER["PointerTyID:<br/>GetPointer → resolve entity"]
        STRUCT["StructTyID:<br/>Recurse on elements"]
        ARRAY["ArrayTyID:<br/>Recurse on elements"]
        VECTOR["VectorTyID:<br/>Recurse on elements"]
    end
    
    GLOBAL["llvm::GlobalVariable<br/>with initializer"]
    
    VAR_DECL --> MEM_PROV
    MEM_PROV --> READ
    READ --> PERMS
    PERMS --> TYPE_ID
    
    TYPE_ID --> INTEGER
    TYPE_ID --> POINTER
    TYPE_ID --> STRUCT
    TYPE_ID --> ARRAY
    TYPE_ID --> VECTOR
    
    INTEGER --> GLOBAL
    POINTER --> GLOBAL
    STRUCT --> GLOBAL
    ARRAY --> GLOBAL
    VECTOR --> GLOBAL
```

**Sources:** [lib/Lifters/ValueLifter.cpp:240-364]()

Data lifting interprets byte sequences as typed LLVM constants:

- **Integers**: Read bytes, handle endianness, create `llvm::ConstantInt`
- **Pointers**: Extract address, resolve to entity via `GetPointer`
  - Query `TypeProvider` for function or variable at address
  - Return pointer to lifted entity or constant expression
- **Structs**: Recurse on each element at its offset
- **Arrays/Vectors**: Recurse on each element
- **Floats/Doubles**: Interpret bits as floating-point

### Pointer Resolution

```mermaid
flowchart TB
    ADDR["Address in binary"]
    SEARCH["TryGetPointerForAddress"]
    
    ENTITY_MAP{"Exists in<br/>entity_map?"}
    FUNC_QUERY["TryGetFunctionType<br/>from TypeProvider"]
    VAR_QUERY["TryGetVariableType<br/>from TypeProvider"]
    
    LIFT_FUNC["GetFunctionPointer<br/>→ lift or declare function"]
    LIFT_VAR["GetVarPointer<br/>→ lift or declare variable"]
    
    RESULT["llvm::Constant*<br/>(pointer to entity)"]
    
    ADDR --> SEARCH
    SEARCH --> ENTITY_MAP
    ENTITY_MAP -->|"Yes"| RESULT
    ENTITY_MAP -->|"No"| FUNC_QUERY
    FUNC_QUERY -->|"Is function"| LIFT_FUNC
    FUNC_QUERY -->|"Not function"| VAR_QUERY
    VAR_QUERY -->|"Is variable"| LIFT_VAR
    VAR_QUERY -->|"Not found"| NULL["nullptr"]
    
    LIFT_FUNC --> RESULT
    LIFT_VAR --> RESULT
```

**Sources:** [lib/Lifters/ValueLifter.cpp:130-195](), [lib/Lifters/ValueLifter.cpp:200-235]()

When lifting a pointer value:
1. Check if an entity already exists at that address in `entity_map`
2. Query `TypeProvider::TryGetFunctionType` - if it's a function, lift it
3. Query `TypeProvider::TryGetVariableType` - if it's a variable, lift it
4. Return `nullptr` if the address doesn't resolve (will emit a warning)

---

## Lifted Function Structure

A lifted function has this structure:

```llvm
define void @lifted_function(ptr %state, i64 %pc, ptr %memory) {
entry:
  ; Initialize State structure
  store i64 <value>, ptr %state.PC
  store i64 <value>, ptr %state.SP
  ; ... initialize other registers

  br label %inst_<address>

inst_<address>:
  ; Lifted semantics for instruction at <address>
  ; May update State, Memory
  br label %inst_<next_address>  ; or conditional branch

; ... more blocks

return:
  ; Return updated memory pointer
  ret ptr %memory
}
```

After lifting, optimization passes (see [Optimization Pipeline](#4.4)) inline the semantics and simplify the code.

**Sources:** [lib/Lifters/FunctionLifter.cpp:1086-1305]()

---

## Integration with Providers

The lifting process queries three provider interfaces:

### TypeProvider

Provides function and variable type information:
- `TryGetFunctionType(address)`: Get function signature
- `TryGetCalledFunctionType(function_address, from_inst)`: Get call site-specific type
- `TryGetVariableType(address)`: Get variable type

**Sources:** [include/anvill/Providers.h:37-93](), [lib/Providers/TypeProvider.cpp:49-141]()

### MemoryProvider

Provides raw bytes from the binary:
- `Query(address)`: Returns `(byte, availability, permissions)` tuple

**Sources:** [include/anvill/Providers.h:267-304]()

### ControlFlowProvider

Provides control flow overrides for disambiguation:
- `GetControlFlowOverride(address)`: Returns `Jump`, `Call`, `Return`, or `Misc` override

Used to:
- Distinguish calls from jumps
- Provide jump table targets
- Mark stop points

**Sources:** [include/anvill/Providers.h:330-346](), [lib/Providers/ControlFlowProvider.cpp:14-30]()

---

## Metadata and Provenance Tracking

If `pc_metadata_name` is set in `LifterOptions`, the lifter attaches metadata to instructions:

```cpp
// Each instruction gets annotated with its original PC
inst->setMetadata(pc_annotation_id, pc_annotation);
```

This metadata survives LLVM optimizations and enables:
- Mapping optimized IR back to original instructions
- Debugging and verification
- Post-processing analyses

**Sources:** [lib/Lifters/FunctionLifter.cpp:185-187](), [lib/Lifters/FunctionLifter.cpp:196-198]()

The `ConvertAddressesToEntityUses` pass (see [Custom LLVM Passes](#7.2)) uses this metadata to annotate recovered entities with their addresses.

**Sources:** [lib/Passes/ConvertAddressesToEntityUses.cpp:27-36]()

---

## Architecture-Specific Handling

### Delay Slots (SPARC)

For architectures with delay slots (SPARC), the lifter:
1. Decodes the delay slot instruction separately
2. Lifts it conditionally based on whether the branch is taken
3. Uses `VisitDelayedInstruction` to handle the timing

**Sources:** [lib/Lifters/FunctionLifter.cpp:849-861](), [lib/Lifters/FunctionLifter.cpp:271-278]()

### SPARC Structure Returns

SPARC has a quirk where an `unimp` instruction follows certain calls to encode the return structure size. The lifter detects this pattern and adjusts the return address accordingly.

**Sources:** [lib/Lifters/FunctionLifter.cpp:721-801]()

### x86 Decoding Context

For x86, the decoding context (e.g., REX prefix state) is preserved across edges using `decoding_contexts` map.

**Sources:** [lib/Lifters/FunctionLifter.cpp:169-170](), [lib/Lifters/FunctionLifter.cpp:222]()

---

## Summary

LLVM IR Lifting transforms binary specifications into executable LLVM IR through a multi-stage process:

1. **Instruction Decoding**: Read bytes via `MemoryProvider`, decode via Remill
2. **Semantic Lifting**: Inline Remill instruction semantics into basic blocks
3. **Control Flow Construction**: Build CFG using work-list algorithm, handle jumps/calls/returns
4. **Function Calling**: Marshal parameters/returns according to calling conventions
5. **Data Lifting**: Interpret byte sequences as typed constants, resolve pointer references

The lifting system is architected around provider interfaces for extensibility, uses Remill for architecture-specific details, and produces well-formed LLVM IR ready for optimization.

---

# Page: Optimization Pipeline

# Optimization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Passes/BranchRecovery.h](include/anvill/Passes/BranchRecovery.h)
- [include/anvill/Passes/RemoveUnusedBranchHints.h](include/anvill/Passes/RemoveUnusedBranchHints.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/TransformRemillJumpIntrinsics.cpp](lib/Passes/TransformRemillJumpIntrinsics.cpp)

</details>



## Purpose and Scope

This document describes the optimization pipeline that transforms raw LLVM IR produced by the lifting system into readable, optimized code. The pipeline applies a combination of custom Anvill transformation passes and standard LLVM optimization passes in a carefully orchestrated three-phase strategy.

For information about the lifting process that produces the input to this pipeline, see [LLVM IR Lifting](#4.3). For details on individual custom transformation passes, see [Custom LLVM Passes](#7.2) and [Stack Frame Recovery](#7.3).

## Overview

The optimization pipeline is implemented by the `OptimizeModule` function in [lib/Optimize.cpp:105-273](). This function takes a lifted module containing raw instruction semantics and applies multiple optimization phases to produce high-quality decompiled output.

The pipeline operates in three distinct phases:

1. **Preparation Phase**: Module-level cleanup, dead code elimination, and global optimization
2. **Main Optimization Phase**: Intensive function-level transformations including stack frame recovery, address-to-entity conversion, and standard LLVM simplifications
3. **Finalization Phase**: Jump intrinsic lowering, return address resolution, and final cleanup

Sources: [lib/Optimize.cpp:105-273]()

## Pipeline Architecture

```mermaid
flowchart TB
    subgraph Input["Input"]
        RAW_IR["Raw LLVM IR<br/>from EntityLifter"]
    end
    
    subgraph Setup["Pipeline Setup"]
        MAT["Materialize Module<br/>module.materializeAll()"]
        CLEANUP["Remove Metadata<br/>llvm.used<br/>llvm.compiler.used"]
        ESCAPE["Remove Memory Escape<br/>__anvill_memory_ptr_escape"]
    end
    
    subgraph Phase1["Phase 1: Preparation"]
        PB1["PassBuilder Setup<br/>Register Analyses"]
        MPM1["Module Pass Manager"]
        GLOBALOPT["GlobalOptPass"]
        GLOBALDCE["GlobalDCEPass"]
        STRIPDBG["StripDeadDebugInfoPass"]
    end
    
    subgraph Phase2["Phase 2: Main Optimization"]
        FPM1["Function Pass Manager"]
        STD_PASSES["Standard LLVM Passes<br/>DCE, SCCP, SROA, BDCE<br/>SimplifyCFG, InstCombine"]
        REMILL_PASSES["Remill Lowering Passes<br/>SinkSelectionsIntoBranchTargets<br/>LowerRemillMemoryAccessIntrinsics<br/>LowerTypeHintIntrinsics"]
        STACK_PASSES["Stack Frame Recovery<br/>RemoveStackPointerCExprs<br/>RecoverBasicStackFrame<br/>SplitStackFrameAtReturnAddress"]
        ANVILL_PASSES["Anvill Transform Passes<br/>ConvertAddressesToEntityUses<br/>BranchRecovery<br/>LowerSwitchIntrinsics"]
    end
    
    subgraph Phase3["Phase 3: Finalization"]
        FPM2["Second Function Pass Manager"]
        JUMP_XFORM["TransformRemillJumpIntrinsics"]
        RET_XFORM["RemoveRemillFunctionReturns"]
        LOWER_UNDEF["LowerRemillUndefinedIntrinsics"]
        HINT_CLEANUP["RemoveFailedBranchHints"]
        NEWGVN["NewGVNPass"]
        PC_META["SpreadPCMetadata"]
        STATS["CodeQualityStatCollector"]
        XOR_CMP["ConvertXorsToCmps"]
    end
    
    subgraph Output["Output"]
        OPT_IR["Optimized LLVM IR"]
        VERIFY["Module Verification"]
    end
    
    RAW_IR --> MAT
    MAT --> CLEANUP
    CLEANUP --> ESCAPE
    ESCAPE --> PB1
    
    PB1 --> MPM1
    MPM1 --> GLOBALOPT
    GLOBALOPT --> GLOBALDCE
    GLOBALDCE --> STRIPDBG
    
    STRIPDBG --> FPM1
    FPM1 --> STD_PASSES
    STD_PASSES --> REMILL_PASSES
    REMILL_PASSES --> STACK_PASSES
    STACK_PASSES --> ANVILL_PASSES
    
    ANVILL_PASSES --> FPM2
    FPM2 --> JUMP_XFORM
    JUMP_XFORM --> RET_XFORM
    RET_XFORM --> LOWER_UNDEF
    LOWER_UNDEF --> HINT_CLEANUP
    HINT_CLEANUP --> NEWGVN
    NEWGVN --> PC_META
    PC_META --> STATS
    STATS --> XOR_CMP
    
    XOR_CMP --> OPT_IR
    OPT_IR --> VERIFY
```

**Figure 1: Optimization Pipeline Three-Phase Architecture**

Sources: [lib/Optimize.cpp:105-273]()

## Pipeline Initialization

Before optimization begins, `OptimizeModule` performs several initialization and cleanup steps:

### Module Materialization

The module is fully materialized to ensure all lazy-loaded content is available [lib/Optimize.cpp:112-114]():

```
if (auto err = module.materializeAll(); remill::IsError(err)) {
  LOG(FATAL) << remill::GetErrorString(err);
}
```

### Metadata Cleanup

Internal LLVM metadata variables `llvm.used` and `llvm.compiler.used` are removed as they interfere with dead code elimination [lib/Optimize.cpp:116-124]():

| Variable Name | Purpose | Action |
|---------------|---------|--------|
| `llvm.used` | Prevents DCE of marked globals | Changed to private linkage and erased |
| `llvm.compiler.used` | Prevents DCE of compiler-internal globals | Changed to private linkage and erased |

### Memory Escape Function Removal

The `__anvill_memory_ptr_escape` function and its callers are removed [lib/Optimize.cpp:128-133](). This function was used during lifting to prevent certain memory optimizations but is no longer needed.

Sources: [lib/Optimize.cpp:105-135]()

## Pass Manager Infrastructure

The optimization pipeline uses LLVM's New Pass Manager architecture with four analysis managers:

```mermaid
graph TB
    subgraph PassBuilder["PassBuilder Configuration"]
        PB["llvm::PassBuilder pb"]
    end
    
    subgraph AnalysisManagers["Analysis Managers"]
        MAM["ModuleAnalysisManager<br/>Module-level analyses"]
        FAM["FunctionAnalysisManager<br/>Function-level analyses"]
        CAM["CGSCCAnalysisManager<br/>Call graph analyses"]
        LAM["LoopAnalysisManager<br/>Loop analyses"]
    end
    
    subgraph CustomAnalyses["Custom Anvill Analyses"]
        BA["BranchAnalysis<br/>Tracks branch conditions"]
        JTA["JumpTableAnalysis<br/>Detects jump tables"]
    end
    
    subgraph PassManagers["Pass Managers"]
        MPM["ModulePassManager<br/>Module-level passes"]
        FPM1["FunctionPassManager<br/>Phase 2 function passes"]
        FPM2["FunctionPassManager<br/>Phase 3 function passes"]
    end
    
    PB --> MAM
    PB --> FAM
    PB --> CAM
    PB --> LAM
    
    FAM --> BA
    FAM --> JTA
    
    MAM --> MPM
    FAM --> FPM1
    FAM --> FPM2
    
    PB -.->|crossRegisterProxies| LAM
```

**Figure 2: Pass Manager and Analysis Manager Infrastructure**

### Analysis Registration

Custom Anvill analyses are registered with the `FunctionAnalysisManager` [lib/Optimize.cpp:156-157]():

- **`BranchAnalysis`**: Analyzes branch conditions and flag computations to recover high-level control flow
- **`JumpTableAnalysis`**: Detects and analyzes indirect jumps through jump tables

### Cross-Registration

The `crossRegisterProxies` method enables analysis results to be shared between different analysis managers [lib/Optimize.cpp:234](), allowing passes to query analyses managed by other pass managers.

Sources: [lib/Optimize.cpp:143-157](), [lib/Optimize.cpp:234]()

## Phase 1: Preparation

The first phase applies module-level optimizations to eliminate dead code and prepare for function-level transformations [lib/Optimize.cpp:163-165]():

| Pass | Purpose | Implementation |
|------|---------|----------------|
| `GlobalOptPass` | Optimize global variables and constants | `llvm::GlobalOptPass()` |
| `GlobalDCEPass` | Remove dead global variables and functions | `llvm::GlobalDCEPass()` |
| `StripDeadDebugInfoPass` | Remove unused debug information | `llvm::StripDeadDebugInfoPass()` |

These passes run at module scope and eliminate lifted functions and globals that are unreachable or unused.

Sources: [lib/Optimize.cpp:163-165]()

## Phase 2: Main Optimization

Phase 2 contains the bulk of the optimization work, applying a carefully ordered sequence of function-level passes. The passes are organized into several logical groups:

### Standard LLVM Simplifications

Initial cleanup and simplification passes [lib/Optimize.cpp:169-186]():

```mermaid
flowchart LR
    DCE1["DCEPass<br/>Dead Code Elimination"]
    SCCP["SCCPPass<br/>Sparse Conditional<br/>Constant Propagation"]
    SROA1["SROAPass<br/>Scalar Replacement<br/>of Aggregates"]
    EARLYCSE["EarlyCSEPass<br/>Common Subexpression<br/>Elimination"]
    BDCE["BDCEPass<br/>Bit-Tracking Dead<br/>Code Elimination"]
    SCFG1["SimplifyCFGPass<br/>Control Flow<br/>Simplification"]
    INSTCOMB1["InstCombinePass<br/>Instruction Combining"]
    
    DCE1 --> SCCP
    SCCP --> SROA1
    SROA1 --> EARLYCSE
    EARLYCSE --> BDCE
    BDCE --> SCFG1
    SCFG1 --> INSTCOMB1
```

**Figure 3: Standard LLVM Pass Ordering**

Note: `SinkingPass`, `DSEPass` (DeadStoreElimination), and `NewGVNPass` are commented out due to performance issues with LLVM 14 [lib/Optimize.cpp:171-178]().

### Remill Intrinsic Lowering

Passes that lower or remove Remill-specific intrinsics [lib/Optimize.cpp:188-194]():

| Pass | Function Name | Purpose |
|------|---------------|---------|
| Sink Selections | `AddSinkSelectionsIntoBranchTargets` | Move select instructions into branch targets |
| Remove FP Classification | `AddRemoveUnusedFPClassificationCalls` | Remove floating-point classification intrinsics |
| Remove Delay Slots | `AddRemoveDelaySlotIntrinsics` | Remove delay slot annotations |
| Remove Errors | `AddRemoveErrorIntrinsics` | Remove error intrinsics |
| Lower Memory Access | `AddLowerRemillMemoryAccessIntrinsics` | Convert Remill memory operations to loads/stores |
| Remove Barriers | `AddRemoveCompilerBarriers` | Remove compiler barriers |
| Lower Type Hints | `AddLowerTypeHintIntrinsics` | Lower type hint intrinsics |

### Additional Cleanup

Further simplification and preparation for stack analysis [lib/Optimize.cpp:200-213]():

- `InstCombinePass`: Additional instruction combining
- `DCEPass`: Eliminate newly dead code
- `SROAPass`: Break down aggregates
- `AddConvertMasksToCasts`: Fix truncation patterns in PC/SP offsets [lib/Optimize.cpp:210]()
- `AddSinkSelectionsIntoBranchTargets`: Second application for newly exposed opportunities
- `AddRemoveTrivialPhisAndSelects`: Remove trivial phi nodes and select instructions

### Stack Frame Recovery

Critical passes for reconstructing stack frame structure [lib/Optimize.cpp:215-219]():

```mermaid
flowchart LR
    DCE["DCEPass"]
    RMSP["RemoveStackPointerCExprs<br/>Remove SP constant expressions"]
    REC["RecoverBasicStackFrame<br/>Identify stack variables"]
    SPLIT["SplitStackFrameAtReturnAddress<br/>Split frame at return address"]
    SROA["SROAPass<br/>Promote stack allocations"]
    
    DCE --> RMSP
    RMSP --> REC
    REC --> SPLIT
    SPLIT --> SROA
```

**Figure 4: Stack Frame Recovery Pass Sequence**

These passes work together to identify stack variables and reconstruct the stack frame layout. See [Stack Frame Recovery](#7.3) for detailed documentation.

### Address Resolution and Branch Recovery

Final transformation passes for Phase 2 [lib/Optimize.cpp:222-232]():

- `AddCombineAdjacentShifts`: Combine multiple shift operations
- `AddConvertAddressesToEntityUses`: Convert constant addresses to references to lifted functions/variables (see [ConvertAddressesToEntityUses](#7.2))
- `AddBranchRecovery`: Recover branch conditions from flag computations (see [BranchRecovery](#7.2))
- `AddLowerSwitchIntrinsics`: Lower switch-related intrinsics using memory provider

Sources: [lib/Optimize.cpp:167-237]()

## Phase 3: Finalization

The third phase performs final transformations and cleanup [lib/Optimize.cpp:239-254]():

### Jump and Return Processing

```mermaid
flowchart TB
    JUMP["TransformRemillJumpIntrinsics<br/>Convert __remill_jump to<br/>__remill_function_return<br/>when returning"]
    REM_RET["RemoveRemillFunctionReturns<br/>Replace __remill_function_return<br/>with actual returns"]
    CONV_RA["ConvertSymbolicReturnAddressToConcreteReturnAddress<br/>Resolve symbolic return addresses"]
    
    JUMP --> REM_RET
    REM_RET --> CONV_RA
```

**Figure 5: Jump Intrinsic Transformation Pipeline**

The `TransformRemillJumpIntrinsics` pass is particularly important for architectures like AArch32 where multiple instruction patterns can implement returns [lib/Passes/TransformRemillJumpIntrinsics.cpp:197-203](). It analyzes the program counter argument to `__remill_jump` and converts it to `__remill_function_return` when the argument is a return address.

### Final Cleanup and Analysis

| Pass | Purpose | Line Reference |
|------|---------|----------------|
| `LowerRemillUndefinedIntrinsics` | Lower undefined value intrinsics | [lib/Optimize.cpp:244]() |
| `RemoveFailedBranchHints` | Clean up branch hints that couldn't be resolved | [lib/Optimize.cpp:245]() |
| `NewGVNPass` | Global value numbering for final optimizations | [lib/Optimize.cpp:246]() |
| `SpreadPCMetadata` | Propagate PC metadata through the IR | [lib/Optimize.cpp:247]() |
| `CodeQualityStatCollector` | Collect metrics about decompilation quality | [lib/Optimize.cpp:248]() |
| `ConvertXorsToCmps` | Convert XOR-based conditions to comparisons | [lib/Optimize.cpp:249]() |
| `DCEPass` | Final dead code elimination | [lib/Optimize.cpp:250]() |

### Symbolic PC Cleanup

After all optimizations, the symbolic program counter variable `__anvill_pc` is replaced with null if configured [lib/Optimize.cpp:257-263]():

```
if (lifter.Options().should_remove_anvill_pc) {
  if (auto anvill_pc = module.getGlobalVariable(::anvill::kSymbolicPCName)) {
    remill::ReplaceAllUsesOfConstant(
        anvill_pc, llvm::Constant::getNullValue(anvill_pc->getType()),
        &module);
  }
}
```

Sources: [lib/Optimize.cpp:239-263]()

## Custom Transformation Passes

The optimization pipeline includes several custom Anvill transformation passes that are essential for producing high-quality decompiled output:

| Pass | Header File | Purpose |
|------|-------------|---------|
| `TransformRemillJumpIntrinsics` | [include/anvill/Passes/TransformRemillJumpIntrinsics.h]() | Converts jump intrinsics to return intrinsics when appropriate |
| `BranchRecovery` | [include/anvill/Passes/BranchRecovery.h:30-45]() | Recovers high-level branch conditions from flag computations |
| `RemoveUnusedBranchHints` | [include/anvill/Passes/RemoveUnusedBranchHints.h:12-37]() | Removes branch hint intrinsics that couldn't be optimized |

### TransformRemillJumpIntrinsics Details

This pass identifies when `__remill_jump` intrinsics are actually function returns by analyzing the target address [lib/Passes/TransformRemillJumpIntrinsics.cpp:115-144]():

1. **Query Return Address**: Determines if the jump target is a return address using `QueryReturnAddress` [lib/Passes/TransformRemillJumpIntrinsics.cpp:88-112]()
2. **Replace Intrinsic**: If confirmed as a return, replaces `__remill_jump` with `__remill_function_return` [lib/Passes/TransformRemillJumpIntrinsics.cpp:122-133]()
3. **Run Cleanup**: Executes local optimizations (DCE, SROA, SimplifyCFG, InstCombine) to clean up the replacement [lib/Passes/TransformRemillJumpIntrinsics.cpp:182-188]()

The detection logic handles several cases:
- Direct return address references via `IsReturnAddress` 
- Pointer-to-integer casts of return addresses
- Constant expressions involving the return address with a magic value check

Sources: [lib/Passes/TransformRemillJumpIntrinsics.cpp:1-212](), [include/anvill/Passes/RemoveUnusedBranchHints.h:1-38](), [include/anvill/Passes/BranchRecovery.h:1-46]()

## Pass Ordering Rationale

The specific ordering of passes is critical for optimization effectiveness:

1. **Early Standard Optimizations**: Remove obviously dead code and simplify basic patterns before expensive analysis
2. **Remill Lowering**: Convert Remill-specific constructs to standard LLVM IR for better optimization
3. **Mask-to-Cast Conversion**: Fix truncation artifacts before stack analysis, which depends on accurate displacement calculations
4. **Stack Frame Recovery**: Needs simplified IR with accurate pointer arithmetic
5. **Address-to-Entity Conversion**: Benefits from stack analysis results and requires the `CrossReferenceResolver`
6. **Branch Recovery**: Needs clean IR with simplified arithmetic for pattern matching
7. **Jump Transformation**: Must run after address resolution so return address detection works
8. **NewGVN**: Placed late to benefit from all previous simplifications

Sources: [lib/Optimize.cpp:105-273]()

## Analysis Manager Cleanup

At the end of optimization, all analysis managers are explicitly cleared to prevent ASAN failures in their destructors [lib/Optimize.cpp:266-270]():

```
mam.clear();
fam.clear();
cam.clear();
lam.clear();
```

This is necessary because the analysis results may contain references to IR objects that are being destroyed.

Sources: [lib/Optimize.cpp:266-272]()

## Key Classes and Functions

| Symbol | Location | Role |
|--------|----------|------|
| `OptimizeModule` | [lib/Optimize.cpp:105]() | Main entry point for the optimization pipeline |
| `EntityLifter` | Parameter to `OptimizeModule` | Provides lifting context including options and providers |
| `LifterOptions` | Accessed via `lifter.Options()` | Configuration for optimization behavior |
| `EntityCrossReferenceResolver` | [lib/Optimize.cpp:110]() | Resolves references between lifted entities |
| `llvm::PassBuilder` | [lib/Optimize.cpp:143]() | Factory for creating and configuring passes |
| `llvm::ModulePassManager` | [lib/Optimize.cpp:144]() | Manages module-level passes |
| `llvm::FunctionPassManager` | [lib/Optimize.cpp:167](), [lib/Optimize.cpp:239]() | Manages function-level passes |

Sources: [lib/Optimize.cpp:105-273]()

---

# Page: Python Frontend

# Python Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Python Frontend is the specification generation layer of Anvill, responsible for extracting metadata from binary executables using reverse engineering platforms (Binary Ninja or IDA Pro) and converting it into a structured JSON/Protobuf specification format. This specification serves as the input to the C++ backend for LLVM IR lifting.

This page provides an overview of the Python layer's architecture, core abstractions, and platform integration mechanisms. For detailed documentation on specific subsystems:
- Type system and encoding: See [Type System](#5.1)
- Architecture-specific abstractions: See [Architecture Abstractions](#5.2)
- Function and variable representation: See [Function and Variable Representation](#5.3)
- Central data model: See [Program Specification Class](#5.4)
- Binary Ninja integration details: See [Binary Ninja Integration](#5.5)
- IDA Pro integration details: See [IDA Pro Integration](#5.6)

**Sources:** [python/anvill/program.py:1-286](), [python/anvill/__init__.py:1-22](), [setup.py:1-35]()

## Architecture Overview

The Python Frontend implements a two-tier architecture: platform-agnostic abstractions and platform-specific implementations. The abstract base classes (`Specification`, `Function`, `Variable`) define the contract for metadata extraction, while platform-specific subclasses (`BNFunction`, `IDAFunction`, etc.) implement these contracts using Binary Ninja or IDA Pro APIs.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["__main__.py<br/>CLI Entry Point"]
        INIT["__init__.py<br/>Platform Detection"]
    end
    
    subgraph "Core Abstractions"
        SPEC["Specification<br/>Abstract Base Class<br/>program.py"]
        FUNC["Function<br/>Abstract Base Class<br/>function.py"]
        VAR["Variable<br/>Abstract Base Class<br/>var.py"]
        TYPE["Type Hierarchy<br/>type.py"]
        ARCH["Arch Hierarchy<br/>arch.py"]
        LOC["Location<br/>loc.py"]
        MEM["Memory<br/>mem.py"]
        OS["OS<br/>os.py"]
    end
    
    subgraph "Binary Ninja Integration"
        BNPROG["BNProgram<br/>extends Specification"]
        BNFUNC["BNFunction<br/>extends Function"]
        BNVAR["BNVariable<br/>extends Variable"]
        BNCACHE["TypeCache<br/>BN Type Mapping"]
    end
    
    subgraph "IDA Pro Integration"
        IDAPROG["IDAProgram<br/>extends Specification"]
        IDAFUNC["IDAFunction<br/>extends Function"]
        IDAVAR["IDAVariable<br/>extends Variable"]
        IDAUTILS["IDA Utilities"]
    end
    
    subgraph "Output"
        JSON["JSON Specification<br/>proto() methods"]
    end
    
    CLI --> INIT
    INIT --> SPEC
    INIT --> BNPROG
    INIT --> IDAPROG
    
    SPEC --> FUNC
    SPEC --> VAR
    SPEC --> MEM
    SPEC --> OS
    FUNC --> LOC
    FUNC --> TYPE
    FUNC --> ARCH
    VAR --> TYPE
    
    BNPROG -.->|implements| SPEC
    BNFUNC -.->|implements| FUNC
    BNVAR -.->|implements| VAR
    BNPROG --> BNCACHE
    BNFUNC --> BNCACHE
    
    IDAPROG -.->|implements| SPEC
    IDAFUNC -.->|implements| FUNC
    IDAVAR -.->|implements| VAR
    IDAFUNC --> IDAUTILS
    IDAVAR --> IDAUTILS
    
    SPEC --> JSON
    FUNC --> JSON
    VAR --> JSON
    TYPE --> JSON
    LOC --> JSON
```

**Sources:** [python/anvill/__init__.py:9-21](), [python/anvill/program.py:31-46](), [python/anvill/function.py:18-30](), [python/anvill/var.py:15-23]()

## Core Abstractions

### Abstract Base Classes

The Python Frontend defines five primary abstract base classes that platform integrations must implement:

| Class | File | Purpose | Key Methods |
|-------|------|---------|-------------|
| `Specification` | [program.py:31-286]() | Central data model for program metadata | `get_function_impl()`, `get_variable_impl()`, `get_symbols_impl()`, `proto()` |
| `Function` | [function.py:18-126]() | Represents function signatures and metadata | `visit()`, `parameters()`, `return_values()`, `proto()` |
| `Variable` | [var.py:15-42]() | Represents global variables | `visit()`, `type()`, `address()`, `proto()` |
| `Type` | [type.py:16-598]() | Base class for type hierarchy | `size()`, `serialize()`, `flatten()`, `proto()` |
| `Arch` | [arch.py:17-1186]() | Architecture-specific details | `register_family()`, `pointer_size()`, `return_address_proto()` |

**Sources:** [python/anvill/program.py:31-46](), [python/anvill/function.py:18-30](), [python/anvill/var.py:15-23](), [python/anvill/type.py:16-29](), [python/anvill/arch.py:17-55]()

### Type Hierarchy

The `Type` class hierarchy represents all data types encountered in binary analysis. Each type implements serialization to a compact ASCII encoding format:

```mermaid
graph TB
    TYPE["Type<br/>Abstract Base"]
    
    VOID["VoidType<br/>singleton"]
    PTR["PointerType<br/>size = arch.pointer_size()"]
    INT["IntegerType<br/>size, is_signed<br/>cached instances"]
    FLOAT["FloatingPointType<br/>size, cached instances"]
    STRUCT["StructureType<br/>_elem_types list"]
    UNION["UnionType<br/>_elem_types list"]
    ARRAY["ArrayType<br/>extends SequentialType"]
    VECTOR["VectorType<br/>extends SequentialType"]
    FUNC["FunctionType<br/>_param_types, _return_type"]
    ALIAS["AliasType<br/>_underlying_type"]
    ENUM["EnumType<br/>extends AliasType"]
    TYPEDEF["TypedefType<br/>extends AliasType"]
    CHAR["CharacterType<br/>extends IntegerType"]
    BOOL["BoolType<br/>extends AliasType"]
    PADDING["PaddingType<br/>extends SequentialType"]
    MMX["MMXType<br/>8 bytes"]
    
    TYPE --> VOID
    TYPE --> PTR
    TYPE --> INT
    TYPE --> FLOAT
    TYPE --> STRUCT
    TYPE --> UNION
    TYPE --> ARRAY
    TYPE --> VECTOR
    TYPE --> FUNC
    TYPE --> ALIAS
    TYPE --> PADDING
    TYPE --> MMX
    
    ALIAS --> ENUM
    ALIAS --> TYPEDEF
    ALIAS --> BOOL
    INT --> CHAR
```

Each type implements three critical methods:
- `size(arch: Arch) -> int`: Returns the byte size of the type
- `serialize(arch: Arch, ids: Dict) -> str`: Converts to ASCII type encoding
- `flatten(arch: Arch, out_list: List)`: Decomposes composite types into primitive elements

**Sources:** [python/anvill/type.py:16-598]()

### Architecture Abstractions

Concrete architecture classes implement platform-specific details:

```mermaid
graph LR
    ARCH["Arch<br/>Abstract Base"]
    
    AMD64["AMD64Arch<br/>64-bit x86<br/>_has_avx<br/>_has_avx512"]
    X86["X86Arch<br/>32-bit x86<br/>_has_avx<br/>_has_avx512"]
    AARCH64["AArch64Arch<br/>ARMv8 64-bit"]
    AARCH32["AArch32Arch<br/>ARMv7 32-bit"]
    SPARC32["SPARC32Arch<br/>32-bit SPARC"]
    SPARC64["SPARC64Arch<br/>64-bit SPARC"]
    
    ARCH --> AMD64
    ARCH --> X86
    ARCH --> AARCH64
    ARCH --> AARCH32
    ARCH --> SPARC32
    ARCH --> SPARC64
```

Each architecture implementation provides:
- **Register families**: Mapping register names to their aliased variants (e.g., `RAX` → `EAX` → `AX` → `AL`/`AH`)
- **Pointer size**: Native pointer width in bytes
- **Stack conventions**: Stack pointer name, return address location, stack growth direction
- **Program counter**: Instruction pointer register name

**Sources:** [python/anvill/arch.py:57-1186]()

## Platform Integration Model

Platform integrations implement the abstract base classes to extract metadata from Binary Ninja or IDA Pro. The `Specification` class caches extracted entities to avoid redundant queries:

```mermaid
graph TB
    subgraph "Specification Caching"
        SPEC["Specification<br/>Abstract Base"]
        FUNC_DEFS["_func_defs: Dict[int, Function]<br/>Function definitions"]
        FUNC_DECLS["_func_decls: Dict[int, Function]<br/>Function declarations"]
        VAR_DEFS["_var_defs: Dict[int, Variable]<br/>Variable definitions"]
        VAR_DECLS["_var_decls: Dict[int, Variable]<br/>Variable declarations"]
        SYMBOLS["_symbols: Dict[int, Set[str]]<br/>Symbol names by address"]
        MEMORY["_memory: Memory<br/>Byte-level memory map"]
        CF_REDIRECT["_control_flow_redirections<br/>Indirect jump targets"]
        CF_TARGETS["_control_flow_targets<br/>Branch destination lists"]
    end
    
    subgraph "Query Interface"
        GET_FUNC["get_function(ea: int)<br/>Returns cached or calls<br/>get_function_impl()"]
        GET_VAR["get_variable(ea: int)<br/>Returns cached or calls<br/>get_variable_impl()"]
        GET_SYMS["get_symbols(ea: int)<br/>Returns cached or calls<br/>get_symbols_impl()"]
    end
    
    subgraph "Platform Implementation"
        IMPL["Platform Subclass<br/>BNProgram or IDAProgram"]
        IMPL_FUNC["get_function_impl(ea)<br/>Query disassembler API"]
        IMPL_VAR["get_variable_impl(ea)<br/>Query disassembler API"]
        IMPL_SYM["get_symbols_impl(ea)<br/>Query disassembler API"]
    end
    
    SPEC --> FUNC_DEFS
    SPEC --> FUNC_DECLS
    SPEC --> VAR_DEFS
    SPEC --> VAR_DECLS
    SPEC --> SYMBOLS
    SPEC --> MEMORY
    SPEC --> CF_REDIRECT
    SPEC --> CF_TARGETS
    
    SPEC --> GET_FUNC
    SPEC --> GET_VAR
    SPEC --> GET_SYMS
    
    GET_FUNC --> FUNC_DEFS
    GET_FUNC --> FUNC_DECLS
    GET_FUNC -.->|cache miss| IMPL_FUNC
    
    GET_VAR --> VAR_DEFS
    GET_VAR --> VAR_DECLS
    GET_VAR -.->|cache miss| IMPL_VAR
    
    GET_SYMS --> SYMBOLS
    GET_SYMS -.->|cache miss| IMPL_SYM
    
    IMPL -.->|implements| IMPL_FUNC
    IMPL -.->|implements| IMPL_VAR
    IMPL -.->|implements| IMPL_SYM
```

**Sources:** [python/anvill/program.py:34-99]()

### Visitor Pattern for Reference Tracking

Functions and variables implement a `visit()` method that allows them to recursively discover referenced entities during specification generation:

```python
# Function.visit() in function.py
def visit(self, program, is_definition: bool, add_refs_as_defs: bool):
    # Platform-specific implementation discovers:
    # - Called functions (via call instructions)
    # - Referenced global variables (via memory operands)
    # - Type dependencies

# Variable.visit() in var.py  
def visit(self, program, is_definition: bool, add_refs_as_defs: bool, ignore_no_refs: bool):
    # Platform-specific implementation discovers:
    # - Memory contents (for initialized data)
    # - Referenced functions (via function pointers)
    # - Referenced variables (via pointer fields)
```

**Sources:** [python/anvill/function.py:80-82](), [python/anvill/var.py:31-33]()

## Specification Generation Workflow

The specification generation process follows a systematic workflow driven by the CLI entry point or programmatic API:

```mermaid
sequenceDiagram
    participant CLI as __main__.py
    participant BV as Binary View<br/>(Binary Ninja/IDA)
    participant SPEC as Specification<br/>(BNProgram/IDAProgram)
    participant FUNC as Function<br/>(BNFunction/IDAFunction)
    participant VAR as Variable<br/>(BNVariable/IDAVariable)
    participant MEM as Memory
    
    CLI->>BV: Load binary executable
    BV-->>CLI: Return binary view
    CLI->>SPEC: Create Specification(arch, os)
    
    loop For each function
        CLI->>SPEC: add_function_definition(ea, add_refs_as_defs=True)
        SPEC->>SPEC: get_function(ea)
        SPEC->>BV: Query function metadata
        BV-->>SPEC: Return function info
        SPEC->>FUNC: Create Function instance
        SPEC->>FUNC: visit(program, is_definition=True)
        FUNC->>SPEC: Discover called functions
        FUNC->>SPEC: Discover referenced variables
        SPEC->>SPEC: Cache in _func_defs
    end
    
    loop For each symbol
        CLI->>SPEC: add_symbol(ea, name)
        alt Symbol is function
            CLI->>SPEC: add_function_declaration(ea)
        else Symbol is variable
            CLI->>SPEC: add_variable_definition(ea)
            SPEC->>VAR: Create Variable instance
            SPEC->>VAR: visit(program, is_definition=True)
            VAR->>MEM: map_byte(ea, val, writable, executable)
        end
    end
    
    CLI->>SPEC: proto()
    SPEC->>SPEC: Serialize to JSON
    SPEC-->>CLI: Return JSON specification
    CLI->>CLI: Write to output file
```

**Sources:** [python/anvill/__main__.py:27-178](), [python/anvill/program.py:140-220]()

### Entity Addition Methods

The `Specification` class provides several methods for adding entities, distinguishing between definitions (with implementation details) and declarations (external references):

| Method | Purpose | Caching Behavior |
|--------|---------|------------------|
| `add_function_definition(ea, add_refs_as_defs)` | Add function with body | Stores in `_func_defs`, removes from `_func_decls` if present |
| `add_function_declaration(ea, add_refs_as_defs)` | Add external function reference | Stores in `_func_decls` only if not already a definition |
| `add_variable_definition(ea, add_refs_as_defs, ignore_no_refs)` | Add global variable with data | Stores in `_var_defs`, removes from `_var_decls` if present |
| `add_variable_declaration(ea, add_refs_as_defs, ignore_no_refs)` | Add external variable reference | Stores in `_var_decls` only if not already a definition |
| `try_add_referenced_entity(ea, add_refs_as_defs, ignore_no_refs)` | Attempt to add entity (function or variable) | Tries function first, then variable; catches exceptions |

**Sources:** [python/anvill/program.py:105-220]()

## Serialization to JSON

All Python abstractions implement a `proto()` method that converts them to JSON-serializable dictionaries. The specification format is consumed by the C++ backend's protobuf parser.

### Specification Proto Structure

```python
{
  "arch": "amd64_avx",              # Architecture name
  "os": "linux",                    # Operating system
  "functions": [                     # List of function descriptors
    {
      "address": 0x401000,
      "parameters": [...],           # List of Location protos
      "return_values": [...],        # List of Location protos
      "return_address": {...},       # Location proto
      "return_stack_pointer": {...}, # Location proto
      "is_variadic": false,
      "is_noreturn": false,
      "calling_convention": 78       # CC enum value
    }
  ],
  "variables": [                     # List of variable descriptors
    {
      "address": 0x404000,
      "type": "=0{LLLL}"            # Type encoding string
    }
  ],
  "symbols": [                       # List of [address, name] tuples
    [0x401000, "main"],
    [0x401100, "helper_func_401100"]
  ],
  "memory": [                        # Memory map entries
    {
      "address": 0x404000,
      "data": "48656c6c6f",         # Hex-encoded bytes
      "is_writeable": true,
      "is_executable": false
    }
  ],
  "control_flow_redirections": [    # Indirect jump targets
    [0x401050, 0x401100]            # [source_ea, destination_ea]
  ],
  "control_flow_targets": [         # Branch destination lists
    {
      "source": 0x401060,
      "destinations": [              # List of [target_ea, context_assignments]
        [0x401070, {"REG_X": 5}],
        [0x401080, {"REG_X": 10}]
      ],
      "is_complete": true            # Whether list is exhaustive
    }
  ]
}
```

**Sources:** [python/anvill/program.py:225-286]()

### Type Encoding Format

Types are serialized to a compact ASCII encoding. The `Type.proto()` method delegates to `Type.serialize()` which builds the encoding string:

| Type | Encoding Example | Description |
|------|------------------|-------------|
| Void | `v` | No type |
| Integers | `b`, `B`, `h`, `H`, `i`, `I`, `l`, `L` | Signed/unsigned 1/2/4/8-byte integers |
| Floats | `e`, `f`, `F`, `d`, `D`, `Q` | Half/single/double/extended/quad precision |
| Pointers | `*` | Pointer (size determined by architecture) |
| Arrays | `[Ix10]` | 10-element array of unsigned 4-byte integers |
| Vectors | `<fx4>` | 4-element SIMD vector of floats |
| Structures | `=0{IILL}` | Structure with ID 0, containing 2 ints and 2 longs |
| Functions | `(IIIv)` | Function taking 3 ints, returning void |
| Padding | `pppp` | 4 bytes of padding |

Recursive structures use back-references: `=0{*%0}` represents a structure containing a pointer to itself.

**Sources:** [python/anvill/type.py:23-28](), [python/anvill/type.py:153-598]()

### Location Proto Structure

The `Location` class represents where values (parameters, return values) are stored:

```python
# Register location
{"register": "RDI", "type": "L", "name": "param1"}

# Memory location relative to register
{"memory": {"register": "RSP", "offset": 8}, "type": "I"}

# Absolute memory location
{"memory": {"register": "MEMORY", "offset": 0x404000}, "type": "*"}
```

**Sources:** [python/anvill/loc.py:15-104]()

## Command-Line Interface

The `__main__.py` module provides a CLI for generating specifications from binaries using Binary Ninja:

```bash
python -m anvill \
  --bin_in /path/to/binary \
  --spec_out /path/to/spec.json \
  --entrypoint main \
  --base_address 0x400000 \
  --ignore_no_refs \
  --verbose
```

### CLI Workflow

1. **Binary Loading**: Load binary using Binary Ninja's `BinaryView` API
2. **Function Discovery**: If `--entrypoint` specified, perform transitive closure over callees; otherwise process all functions
3. **Function Addition**: Call `add_function_definition()` for each discovered function
4. **Symbol Processing**: Iterate symbols to add declarations and determine names
5. **Variable Addition**: For non-function symbols, call `add_variable_definition()`
6. **Serialization**: Call `proto()` on the specification and write JSON to output file

**Sources:** [python/anvill/__main__.py:27-178]()

## Platform Detection and Initialization

The package initialization automatically detects the available reverse engineering platform:

```python
# From __init__.py
try:
    import ida_idp
    from .ida import *
except ImportError:
    try:
        import binaryninja
        from .binja import *
    except ImportError:
        raise NotImplementedError("Could not find either IDA or Binary Ninja APIs")
```

This allows the same Python API to work seamlessly with either Binary Ninja or IDA Pro, with the platform-specific implementation selected at runtime.

**Sources:** [python/anvill/__init__.py:12-21]()

## Memory Management

The `Memory` class maintains a byte-level map of initialized data with permission flags:

```python
# From mem.py
class Memory(object):
    def __init__(self):
        self._bytes: Dict[int, Tuple[int, bool, bool]] = {}
    
    def map_byte(self, ea: int, val: int, can_write: bool, can_exec: bool):
        self._bytes[ea] = (int(val & 0xFF), can_write, can_exec)
```

The `proto()` method coalesces consecutive bytes with identical permissions into contiguous memory regions to reduce JSON size.

**Sources:** [python/anvill/mem.py:12-39]()

## Control Flow Override System

The specification supports overriding control flow analysis for indirect branches:

### Control Flow Redirections

Map source addresses to their resolved indirect targets:
```python
add_control_flow_redirection(source_ea=0x401050, destination_ea=0x401100)
```

### Control Flow Target Lists

Specify complete or partial sets of possible destinations for computed branches:
```python
set_control_flow_targets(
    source_ea=0x401060,
    destination_list=[0x401070, 0x401080, 0x401090],
    complete=True  # Indicates this list is exhaustive
)
```

These overrides guide the C++ backend's control flow reconstruction, enabling accurate handling of switch statements, virtual function calls, and other indirect control flow constructs.

**Sources:** [python/anvill/program.py:116-186]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/type.py](python/anvill/type.py)

</details>



The Type System provides Python abstractions for representing C/C++ data types that can be extracted from binary executables and serialized into specifications. This system forms the foundational layer for describing function signatures, variable types, and memory layouts in the Python frontend.

For information about how types are encoded as compact ASCII strings in the specification format, see [Type Encoding Scheme](#7.1). For how types are used in function and variable declarations, see [Function and Variable Representation](#5.3). For architecture-specific type sizing, see [Architecture Abstractions](#5.2).

## Type Class Hierarchy

The type system is built around an abstract base class `Type` that defines the interface all concrete types must implement. All type classes are architecture-aware, meaning their size and representation can vary based on the target architecture.

```mermaid
classDiagram
    class Type {
        <<abstract>>
        +size(arch: Arch) int
        +serialize(arch: Arch, ids: Dict) str
        +flatten(arch: Arch, out_list: List)
        +proto(arch: Arch) str
        +extract(arch: Arch, offset: int, size: int) Type
        +unaliased_type() Type
    }
    
    class VoidType {
        -_INSTANCE
        +size(arch) raises Exception
        +serialize(arch, ids) "v"
    }
    
    class PointerType {
        -_elem_type: Type
        +size(arch) arch.pointer_size()
        +serialize(arch, ids) "*"
        +set_element_type(elem_type)
    }
    
    class IntegerType {
        -_size: int
        -_is_signed: bool
        -_FORM: Dict
        -_CACHE: Dict
        +size(arch) _size
        +is_signed() bool
    }
    
    class FloatingPointType {
        -_size: int
        -_FORM: Dict
        -_CACHE: Dict
        +size(arch) _size
    }
    
    class SequentialType {
        <<abstract>>
        -_elem_type: Type
        -_num_elems: int
        +set_element_type(elem_type)
        +set_num_elements(num)
        +size(arch) _elem_type.size() * _num_elems
    }
    
    class ArrayType {
        +serialize(arch, ids) "[...x...]"
    }
    
    class VectorType {
        +serialize(arch, ids) "<...x...>"
    }
    
    class PaddingType {
        +serialize(arch, ids) "p"*
    }
    
    class StructureType {
        -_elem_types: List~Type~
        +add_element_type(elem_type)
        +serialize(arch, ids) "={...}"
    }
    
    class UnionType {
        -_elem_types: List~Type~
        +add_element_type(elem_type)
    }
    
    class FunctionType {
        -_return_type: Type
        -_param_types: List~Type~
        -_is_variadic: bool
        -_num_bytes_popped_off_stack: int
        +set_return_type(return_type)
        +add_parameter_type(param_type)
        +set_is_variadic(is_variadic)
    }
    
    class AliasType {
        -_underlying_type: Type
        +set_underlying_type(underlying_type)
        +unaliased_type() _underlying_type.unaliased_type()
    }
    
    class EnumType
    class TypedefType
    class CharacterType
    class MMXType
    class BoolType
    
    Type <|-- VoidType
    Type <|-- PointerType
    Type <|-- IntegerType
    Type <|-- FloatingPointType
    Type <|-- SequentialType
    Type <|-- StructureType
    Type <|-- UnionType
    Type <|-- FunctionType
    Type <|-- AliasType
    
    SequentialType <|-- ArrayType
    SequentialType <|-- VectorType
    SequentialType <|-- PaddingType
    
    AliasType <|-- EnumType
    AliasType <|-- TypedefType
    
    IntegerType <|-- CharacterType
    Type <|-- MMXType
    AliasType <|-- BoolType
```

**Sources:** [python/anvill/type.py:16-598]()

## Core Type Interface

Every type in the system implements four fundamental operations defined in the abstract `Type` class:

| Method | Purpose | Returns |
|--------|---------|---------|
| `size(arch: Arch)` | Compute the size in bytes for the given architecture | `int` |
| `serialize(arch: Arch, ids: Dict[Type, int])` | Convert type to compact ASCII encoding | `str` |
| `proto(arch: Arch)` | Generate specification-compatible representation | `str` |
| `flatten(arch: Arch, out_list: List[Type])` | Decompose type into atomic elements | `None` |
| `extract(arch: Arch, offset: int, size: int)` | Extract a sub-type at an offset | `Type` |
| `unaliased_type()` | Resolve through alias types | `Type` |

### Architecture-Dependent Sizing

Type sizes are computed dynamically based on the architecture parameter. Pointer types delegate to `arch.pointer_size()`, while most primitive types have fixed sizes. This allows the same type representation to work across 32-bit and 64-bit architectures.

**Sources:** [python/anvill/type.py:19-28](), [python/anvill/arch.py:41-42]()

## Fundamental Type Classes

### VoidType

Singleton representing C/C++ `void` type. Has no size and cannot be used directly except in pointer types (`void*`) and function return types. Serializes to `"v"`.

**Sources:** [python/anvill/type.py:143-161]()

### IntegerType

Represents signed and unsigned integer types with sizes from 1 to 16 bytes. Uses a flyweight pattern with caching to ensure only one instance per (size, signedness) combination exists.

```mermaid
graph LR
    subgraph "IntegerType Encoding"
        size1s["1 byte signed"] -->|"serialize"| b["'b'"]
        size1u["1 byte unsigned"] -->|"serialize"| B["'B'"]
        size2s["2 byte signed"] -->|"serialize"| h["'h'"]
        size2u["2 byte unsigned"] -->|"serialize"| H["'H'"]
        size4s["4 byte signed"] -->|"serialize"| i["'i'"]
        size4u["4 byte unsigned"] -->|"serialize"| I["'I'"]
        size8s["8 byte signed"] -->|"serialize"| l["'l'"]
        size8u["8 byte unsigned"] -->|"serialize"| L["'L'"]
        size16s["16 byte signed"] -->|"serialize"| o["'o'"]
        size16u["16 byte unsigned"] -->|"serialize"| O["'O'"]
    end
```

The `_FORM` dictionary maps (size, is_signed) tuples to single-character encodings. The `_CACHE` dictionary ensures singleton behavior.

**Sources:** [python/anvill/type.py:350-406]()

### FloatingPointType

Represents IEEE 754 floating-point types with sizes from 2 to 16 bytes:

| Size | C Type | Encoding |
|------|--------|----------|
| 2 bytes | `float16_t` | `'e'` |
| 4 bytes | `float` | `'f'` |
| 8 bytes | `double` | `'F'` |
| 10 bytes | `long double` (x87 extended) | `'d'` |
| 12 bytes | `long double` (aligned) | `'D'` |
| 16 bytes | `__float128` | `'Q'` |

**Sources:** [python/anvill/type.py:408-452]()

### PointerType

Represents pointer types. Size depends on architecture (4 or 8 bytes). Always serializes to `"*"` regardless of pointee type, as the encoding is architecture-specific rather than type-specific.

**Sources:** [python/anvill/type.py:163-183]()

### CharacterType

Specialized integer type for characters with three signedness states: signed (`'s'`), unsigned (`'S'`), or platform-default (`'c'`). This distinction matters for C/C++ where `char` signedness is implementation-defined.

**Sources:** [python/anvill/type.py:552-566]()

### BoolType

Singleton representing C/C++ boolean types. Implemented as an alias to 1-byte unsigned integer but serializes to `"?"` for clarity.

**Sources:** [python/anvill/type.py:582-598]()

## Composite Type Classes

### ArrayType and VectorType

Both inherit from `SequentialType` and represent contiguous sequences of elements. Arrays use `[` `]` delimiters, vectors use `<` `>`:

```python
# ArrayType serialization: "[{element_type}x{count}]"
# Example: "[Bx8]" = array of 8 uint8_t

# VectorType serialization: "<{element_type}x{count}>"
# Example: "<ix4>" = vector of 4 int32_t (SIMD)
```

The distinction reflects their intended use: arrays for general data storage, vectors for SIMD operations.

**Sources:** [python/anvill/type.py:185-234]()

### PaddingType

Special sequential type representing explicit padding bytes in structures. Always uses 1-byte unsigned elements and serializes as a sequence of `'p'` characters:

```python
# PaddingType with 3 bytes: "ppp"
```

This makes structure padding explicit in the type encoding.

**Sources:** [python/anvill/type.py:236-250]()

### StructureType

Represents C/C++ structures as ordered sequences of member types. Supports recursive type definitions through an identification system using integer IDs:

```mermaid
graph TD
    subgraph "Structure Serialization"
        struct["StructureType"] -->|"first call"| check_ids{"Type in ids?"}
        check_ids -->|"no"| assign["Assign new ID"]
        check_ids -->|"yes"| ref["Return %ID"]
        assign --> serialize_members["Serialize each member"]
        serialize_members --> format["Format as =ID{...}"]
        
        struct2["Later reference"] --> check_ids2{"Type in ids?"}
        check_ids2 -->|"yes"| ref2["Return %ID"]
    end
```

Example of recursive structure (linked list):
- First occurrence: `"=0{*%0i}"` (struct with ID 0 containing pointer to ID 0 and int)
- Later reference: `"%0"` (reference to struct ID 0)

**Sources:** [python/anvill/type.py:252-293]()

### UnionType

Represents C/C++ unions. During serialization, selects the largest member type to represent the entire union, ensuring sufficient storage. This is a practical simplification since unions share storage among members.

**Sources:** [python/anvill/type.py:295-348]()

### FunctionType

Represents function signatures including parameter types, return type, and calling convention details:

```mermaid
graph LR
    subgraph "FunctionType Structure"
        func["FunctionType"] --> return["_return_type: Type"]
        func --> params["_param_types: List[Type]"]
        func --> variadic["_is_variadic: bool"]
        func --> stack_bytes["_num_bytes_popped_off_stack: int"]
    end
    
    subgraph "Serialization Format"
        format["( params return )"]
        params_serial["Parameter types concatenated"]
        variadic_marker["& if variadic"]
        return_serial["Return type"]
        
        format --> params_serial
        params_serial --> variadic_marker
        variadic_marker --> return_serial
    end
```

Serialization examples:
- `"(vv)"` = void function with no parameters
- `"(i?f)"` = function taking int and bool, returning float
- `"(i&f)"` = function taking int and variadic args, returning float
- `"(&v)"` = function taking only variadic args, returning void

**Sources:** [python/anvill/type.py:454-519]()

## Type Serialization Process

Types serialize to compact ASCII strings suitable for JSON/Protobuf specifications. The serialization process maintains a dictionary of already-serialized types to handle recursive definitions:

```mermaid
flowchart TD
    start["Type.proto(arch)"] --> clear_ids["Create empty ids dict"]
    clear_ids --> serialize["Type.serialize(arch, ids)"]
    
    serialize --> is_struct{"Is StructureType?"}
    is_struct -->|"yes"| in_ids{"Already in ids?"}
    in_ids -->|"yes"| return_ref["Return '%ID'"]
    in_ids -->|"no"| assign_id["Assign next ID"]
    assign_id --> recurse["Recursively serialize members"]
    recurse --> return_encoded["Return '=ID{...}'"]
    
    is_struct -->|"no"| simple["Return type encoding"]
    
    return_ref --> done["Return encoded string"]
    return_encoded --> done
    simple --> done
```

The `ids` dictionary maps `Type` instances to integer IDs, allowing structure types to reference each other. The first occurrence of a structure assigns it an ID, and subsequent occurrences reference that ID.

**Sources:** [python/anvill/type.py:23-28](), [python/anvill/type.py:265-278]()

## Type Flattening

The `flatten()` method decomposes composite types into their atomic (non-composite) elements. This is essential for operations that need to understand the byte-level layout:

| Type | Flattening Behavior |
|------|---------------------|
| `IntegerType` | Appends self |
| `FloatingPointType` | Appends self |
| `PointerType` | Appends self |
| `SequentialType` | Recursively flattens each element |
| `StructureType` | Recursively flattens each member |
| `UnionType` | Flattens only the largest member |
| `AliasType` | Delegates to underlying type |

**Sources:** [python/anvill/type.py:31-32](), [python/anvill/type.py:181-183](), [python/anvill/type.py:205-209](), [python/anvill/type.py:290-292]()

## Type Extraction

The `extract()` method allows extracting a sub-type from a composite type at a specific byte offset with a specific size. This is crucial for register allocation and parameter passing:

```mermaid
flowchart TD
    start["extract(arch, offset, size)"] --> flatten_source["Flatten source type"]
    flatten_source --> iterate["Iterate through flattened elements"]
    
    iterate --> check_pos{"Current offset < target offset?"}
    check_pos -->|"yes"| advance["Advance to next element"]
    advance --> iterate
    
    check_pos -->|"no"| at_target{"At exact target offset?"}
    at_target -->|"yes"| collect_exact["Collect elements spanning target size"]
    at_target -->|"no"| need_split{"Element spans boundary?"}
    
    need_split -->|"IntegerType"| split_int["Split integer into smaller integers"]
    need_split -->|"Other"| byte_array["Create byte array"]
    
    split_int --> build_result["Build result type"]
    byte_array --> build_result
    collect_exact --> build_result
    
    build_result --> single{"Single element?"}
    single -->|"yes"| return_elem["Return element"]
    single -->|"no"| wrap_struct["Wrap in StructureType"]
    
    return_elem --> maybe_pad["Add padding if needed"]
    wrap_struct --> maybe_pad
    maybe_pad --> done["Return extracted type"]
```

The extraction algorithm handles complex cases:
1. **Aligned extraction**: Elements align perfectly with offset and size
2. **Integer splitting**: IntegerType can be split into smaller integers
3. **Fallback**: Non-splittable types become byte arrays
4. **Padding**: Result is padded to match requested size

Example: Extracting 4 bytes at offset 2 from a structure containing `{i64, i32}`:
1. Flatten to `[i64, i32]` (8 bytes, 4 bytes)
2. Offset 2 falls inside i64 - split it
3. Result: `{i16, i32}` or padded as needed

**Sources:** [python/anvill/type.py:37-140]()

## Alias Types

### AliasType Base Class

Provides a transparent wrapper around another type, delegating size and serialization to the underlying type. The `unaliased_type()` method recursively resolves through chains of aliases.

**Sources:** [python/anvill/type.py:521-542]()

### EnumType and TypedefType

Both inherit from `AliasType` without additional behavior. They exist as distinct classes to preserve semantic information about whether a type is a C `enum` or a `typedef`, even though they serialize identically to their underlying types.

**Sources:** [python/anvill/type.py:544-550]()

## Special-Purpose Types

### MMXType

Represents x86 MMX 64-bit vector types (`__m64`). Fixed 8-byte size, serializes to `"M"`.

**Sources:** [python/anvill/type.py:568-580]()

## Integration with Specifications

Types integrate with the specification system through the `proto()` method, which generates the final string encoding used in JSON specifications:

```mermaid
flowchart LR
    subgraph "Python Layer"
        func["Function object"] --> func_type["FunctionType"]
        var["Variable object"] --> var_type["Type"]
        loc["Location object"] --> loc_type["Type"]
    end
    
    subgraph "Serialization"
        func_type --> serialize1["proto(arch)"]
        var_type --> serialize2["proto(arch)"]
        loc_type --> serialize3["proto(arch)"]
        
        serialize1 --> json1["Type string in JSON"]
        serialize2 --> json2["Type string in JSON"]
        serialize3 --> json3["Type string in JSON"]
    end
    
    subgraph "Specification JSON"
        json1 --> spec["Specification document"]
        json2 --> spec
        json3 --> spec
    end
    
    subgraph "C++ Backend"
        spec --> parser["Specification parser"]
        parser --> cpp_types["LLVM types"]
    end
```

The `proto()` method serves as the entry point, creating an empty ID dictionary and delegating to `serialize()`. This ensures each specification has its own ID namespace for recursive types.

**Sources:** [python/anvill/type.py:23-24](), [python/anvill/function.py:99-125](), [python/anvill/loc.py:65-88]()

## Type System Design Patterns

### Singleton Pattern

`VoidType` and `BoolType` use singletons to ensure only one instance exists globally, reducing memory overhead and allowing identity comparisons.

**Sources:** [python/anvill/type.py:143-151](), [python/anvill/type.py:582-595]()

### Flyweight Pattern

`IntegerType` and `FloatingPointType` use flyweight pattern with class-level caches (`_CACHE`), ensuring only one instance per unique (size, signedness) or size configuration.

**Sources:** [python/anvill/type.py:369-386](), [python/anvill/type.py:424-437]()

### Visitor Pattern

The `serialize()` method with the `ids` dictionary parameter implements a visitor-like pattern for traversing type graphs while maintaining state (ID assignments) for recursive structures.

**Sources:** [python/anvill/type.py:265-278]()

---

# Page: Architecture Abstractions

# Architecture Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/Arch.h](lib/Arch/Arch.h)
- [lib/Arch/X86_64_SysV.cpp](lib/Arch/X86_64_SysV.cpp)
- [lib/Arch/X86_C.cpp](lib/Arch/X86_C.cpp)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/type.py](python/anvill/type.py)

</details>



This page documents the architecture abstraction layer in Anvill's Python frontend, which provides a uniform interface for handling different CPU architectures during specification generation. These abstractions encapsulate architecture-specific details such as register naming, pointer sizes, calling conventions, and stack layouts.

For information about the Type system, see [Type System](#5.1). For the C++ calling convention implementations that consume these specifications, see [Calling Convention System](#6.3).

## Purpose and Scope

The `Arch` class hierarchy provides:
- Normalized register naming and register family relationships
- Architecture-specific configuration (pointer size, stack layout, program counter)
- Serialization of architecture details to the JSON specification format
- Support for instruction set extensions (AVX, AVX512)
- Foundation for platform-specific function signature extraction

This abstraction layer enables the Python frontend to generate specifications that are architecture-agnostic at the interface level while preserving all necessary architecture-specific details.

## The Arch Abstract Base Class

The `Arch` ABC defines the contract that all architecture implementations must fulfill:

```mermaid
classDiagram
    class Arch {
        <<abstract>>
        +name() ArchName
        +program_counter_name() Register
        +stack_pointer_name() Register
        +return_address_proto() Dict
        +return_stack_pointer_proto(num_bytes) Dict
        +pointer_size() int
        +stack_offset() int
        +register_family(reg_name) Tuple[RegisterBounds]
        +register_name(reg_name) Register
    }
    
    class AMD64Arch {
        -_has_avx: bool
        -_has_avx512: bool
        -_REG_FAMILY: Dict
        +name() "amd64" | "amd64_avx" | "amd64_avx512"
        +pointer_size() 8
        +stack_offset() 8
    }
    
    class X86Arch {
        -_has_avx: bool
        -_has_avx512: bool
        -_REG_FAMILY: Dict
        +name() "x86" | "x86_avx" | "x86_avx512"
        +pointer_size() 4
        +stack_offset() 4
    }
    
    class AArch64Arch {
        -_REG_FAMILY: Dict
        +name() "aarch64"
        +pointer_size() 8
        +stack_offset() 8
    }
    
    class AArch32Arch {
        -_REG_FAMILY: Dict
        +name() "aarch32"
        +pointer_size() 4
        +stack_offset() 4
    }
    
    class SPARC32Arch {
        -_REG_FAMILY: Dict
        +name() "sparc32"
        +pointer_size() 4
        +stack_offset() 4
    }
    
    class SPARC64Arch {
        -_REG_FAMILY: Dict
        +name() "sparc64"
        +pointer_size() 8
        +stack_offset() 8
    }
    
    Arch <|-- AMD64Arch
    Arch <|-- X86Arch
    Arch <|-- AArch64Arch
    Arch <|-- AArch32Arch
    Arch <|-- SPARC32Arch
    Arch <|-- SPARC64Arch
```

**Sources:** [python/anvill/arch.py:17-55]()

### Core Interface Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `name()` | Returns the canonical architecture name (e.g., "amd64", "aarch64") | `ArchName` |
| `program_counter_name()` | Returns the program counter register name | `Register` |
| `stack_pointer_name()` | Returns the stack pointer register name | `Register` |
| `pointer_size()` | Returns pointer size in bytes | `int` |
| `stack_offset()` | Returns default stack slot size | `int` |
| `register_family(reg_name)` | Returns all size variants of a register | `Tuple[RegisterBounds, ...]` |
| `register_name(reg_name)` | Normalizes register name (handles "%" prefix, case) | `Register` |

**Sources:** [python/anvill/arch.py:17-55]()

## Supported Architectures

Anvill supports six architecture families, each with specific characteristics:

### AMD64 (x86-64)

```mermaid
graph TB
    AMD64["AMD64Arch"]
    
    AMD64 --> PC["Program Counter: RIP"]
    AMD64 --> SP["Stack Pointer: RSP"]
    AMD64 --> PS["Pointer Size: 8 bytes"]
    AMD64 --> SO["Stack Offset: 8 bytes"]
    
    AMD64 --> EXT["Extension Support"]
    EXT --> AVX["AVX: YMM0-YMM31"]
    EXT --> AVX512["AVX512: ZMM0-ZMM31"]
    
    AMD64 --> REGS["Register Families"]
    REGS --> GP["General Purpose: RAX/EAX/AX/AH/AL, R8-R15"]
    REGS --> VEC["Vector: XMM/YMM/ZMM 0-31"]
    REGS --> FP["FPU: ST0-ST7, MM0-MM7"]
```

The AMD64 implementation dynamically detects and enables AVX/AVX512 extensions based on register usage. When a register like `YMM0` is encountered, the `_has_avx` flag is set, changing the architecture name to `"amd64_avx"`.

**Sources:** [python/anvill/arch.py:57-377]()

### X86 (32-bit)

```mermaid
graph TB
    X86["X86Arch"]
    
    X86 --> PC["Program Counter: EIP"]
    X86 --> SP["Stack Pointer: ESP"]
    X86 --> PS["Pointer Size: 4 bytes"]
    X86 --> SO["Stack Offset: 4 bytes"]
    
    X86 --> EXT["Extension Support"]
    EXT --> AVX["AVX: YMM0-YMM31"]
    EXT --> AVX512["AVX512: ZMM0-ZMM31"]
    
    X86 --> REGS["Register Families"]
    REGS --> GP["General Purpose: EAX/AX/AH/AL"]
    REGS --> VEC["Vector: XMM/YMM/ZMM 0-31"]
    REGS --> FP["FPU: ST0-ST7, MM0-MM7"]
```

Similar to AMD64, the X86 implementation supports AVX/AVX512 extensions with dynamic detection.

**Sources:** [python/anvill/arch.py:379-640]()

### AArch64 (ARMv8 64-bit)

```mermaid
graph TB
    AARCH64["AArch64Arch"]
    
    AARCH64 --> PC["Program Counter: PC"]
    AARCH64 --> SP["Stack Pointer: SP"]
    AARCH64 --> LR["Link Register: LP/X30"]
    AARCH64 --> PS["Pointer Size: 8 bytes"]
    AARCH64 --> SO["Stack Offset: 8 bytes"]
    
    AARCH64 --> REGS["Register Families"]
    REGS --> GP["General Purpose: X0-X30 / W0-W30"]
    REGS --> VEC["Vector: V0-V31 / Q0-Q31 / D0-D31 / S0-S31"]
    REGS --> SPECIAL["Special: SP/WSP, ZR/WZR"]
```

**Sources:** [python/anvill/arch.py:642-874]()

### AArch32 (ARMv7 32-bit)

```mermaid
graph TB
    AARCH32["AArch32Arch"]
    
    AARCH32 --> PC["Program Counter: PC"]
    AARCH32 --> SP["Stack Pointer: SP"]
    AARCH32 --> LR["Link Register: LR"]
    AARCH32 --> PS["Pointer Size: 4 bytes"]
    AARCH32 --> SO["Stack Offset: 4 bytes"]
    
    AARCH32 --> REGS["Register Families"]
    REGS --> GP["General Purpose: R0-R15"]
    REGS --> VEC["Vector: D0-D31, S0-S31, Q0-Q15"]
```

**Sources:** [python/anvill/arch.py:877-1018]()

### SPARC (32-bit and 64-bit)

Both `SPARC32Arch` and `SPARC64Arch` support Sun SPARC processors with their distinctive windowed register architecture.

**Sources:** [python/anvill/arch.py:1021-1302]()

## Register Family System

The register family system maps register names to their size variants and offsets. Each register family is represented as a tuple of `RegisterBounds` entries, where each entry specifies:
- Register name (e.g., "RAX", "EAX", "AX", "AL")
- Byte offset within the full register (usually 0, except for high-byte registers like "AH")
- Size in bytes

### AMD64 Register Family Examples

```mermaid
graph LR
    RAX["RAX Family"]
    RAX --> RAX_R["RAX: offset=0, size=8"]
    RAX --> EAX_R["EAX: offset=0, size=4"]
    RAX --> AX_R["AX: offset=0, size=2"]
    RAX --> AH_R["AH: offset=1, size=1"]
    RAX --> AL_R["AL: offset=0, size=1"]
    
    XMM0["XMM0 Family (AVX512)"]
    XMM0 --> ZMM_R["ZMM0: offset=0, size=64"]
    XMM0 --> YMM_R["YMM0: offset=0, size=32"]
    XMM0 --> XMM_R["XMM0: offset=0, size=16"]
```

The register family definitions are stored in class-level dictionaries like `_REG_FAMILY` and accessed via the `register_family()` method:

**AMD64 General Purpose Register Family:**
```python
_REG_FAMILY_AX = (
    ("RAX", 0, 8),
    ("EAX", 0, 4),
    ("AX", 0, 2),
    ("AH", 1, 1),
    ("AL", 0, 1),
)
```

**AMD64 Vector Register Family:**
```python
_REG_FAMILY_XMM0 = (
    ("ZMM0", 0, 64),
    ("YMM0", 0, 32),
    ("XMM0", 0, 16),
)
```

**Sources:** [python/anvill/arch.py:63-331]()

### Register Name Normalization

The `register_name()` method normalizes register names by:
1. Stripping leading "%" prefix (AT&T syntax compatibility)
2. Converting to uppercase
3. Detecting AVX/AVX512 extensions based on register prefixes
4. Validating against the `_REG_FAMILY` dictionary

Example from AMD64Arch:
```python
def register_name(self, reg_name: str) -> Optional[Register]:
    if reg_name.startswith("%"):
        reg_name = reg_name[1:].upper()
    else:
        reg_name = reg_name.upper()
    
    if reg_name.startswith("ZMM"):
        self._has_avx512 = True
    elif reg_name.startswith("YMM"):
        self._has_avx = True
    
    if reg_name in self._REG_FAMILY:
        return cast(Register, reg_name)
    else:
        return None
```

**Sources:** [python/anvill/arch.py:362-377]()

## AVX/AVX512 Extension Support

X86 and AMD64 architectures support dynamic extension detection. The architecture name changes based on detected register usage:

```mermaid
stateDiagram-v2
    [*] --> Base: Default
    Base --> AVX: YMM register used
    AVX --> AVX512: ZMM register used
    
    note right of Base
        x86 / amd64
        XMM0-XMM7 available
    end note
    
    note right of AVX
        x86_avx / amd64_avx
        XMM/YMM 0-15 available
    end note
    
    note right of AVX512
        x86_avx512 / amd64_avx512
        XMM/YMM/ZMM 0-31 available
    end note
```

The extension detection is stateful - once a higher extension is detected, the architecture name reflects it:

```python
def name(self) -> ArchName:
    if self._has_avx512:
        return "amd64_avx512"
    elif self._has_avx:
        return "amd64_avx"
    else:
        return "amd64"
```

**Sources:** [python/anvill/arch.py:333-340](), [python/anvill/arch.py:596-603]()

## Architecture-Specific Configuration

Each architecture provides configuration for ABI-specific details:

### Return Address Location

The `return_address_proto()` method generates a location specification for where the return address is stored on function entry:

| Architecture | Location | Type |
|--------------|----------|------|
| AMD64 | `[RSP + 0]` | 8-byte integer ("L") |
| X86 | `[ESP + 0]` | 4-byte integer ("I") |
| AArch64 | `LP` register | 8-byte integer ("L") |
| AArch32 | `LR` register | 4-byte integer ("I") |
| SPARC64 | `[O7 + 8]` | 8-byte integer ("L") |
| SPARC32 | `[O7 + 8]` | 4-byte integer ("I") |

**Example (AMD64):**
```python
def return_address_proto(self) -> Dict:
    return {"memory": {"register": "RSP", "offset": 0}, "type": "L"}
```

**Sources:** [python/anvill/arch.py:347-348](), [python/anvill/arch.py:610-611](), [python/anvill/arch.py:842-843]()

### Return Stack Pointer

The `return_stack_pointer_proto()` method specifies where the stack pointer points after function return:

```python
def return_stack_pointer_proto(self, num_bytes_popped) -> Dict:
    return {"register": "RSP", "offset": abs(num_bytes_popped) + 8, "type": "L"}
```

The offset accounts for:
- The return address size (e.g., 8 bytes on AMD64)
- Additional bytes popped by the callee (for stdcall-style conventions)

**Sources:** [python/anvill/arch.py:350-351](), [python/anvill/arch.py:613-614]()

### Pointer Size and Stack Offset

These fundamental properties determine type sizes and stack layout:

| Architecture | Pointer Size | Stack Offset |
|--------------|--------------|--------------|
| AMD64 | 8 bytes | 8 bytes |
| X86 | 4 bytes | 4 bytes |
| AArch64 | 8 bytes | 8 bytes |
| AArch32 | 4 bytes | 4 bytes |
| SPARC64 | 8 bytes | 8 bytes |
| SPARC32 | 4 bytes | 4 bytes |

**Sources:** [python/anvill/arch.py:353-357]()

## Integration with Type System

The `Arch` abstraction is consumed by the Type system (see [Type System](#5.1)) to determine type sizes. The `Type.size(arch)` method uses `arch.pointer_size()` for pointer types and architecture-specific alignment rules.

Example from `PointerType`:
```python
def size(self, arch: Arch) -> int:
    return arch.pointer_size()
```

**Sources:** [python/anvill/type.py:171-172]()

## Serialization to Specification Format

Architecture abstractions produce JSON fragments that are included in the specification. These proto methods are called by higher-level abstractions (Function, Variable) to embed architecture-specific details:

```mermaid
sequenceDiagram
    participant Func as Function
    participant Arch as Arch
    participant Spec as Specification JSON
    
    Func->>Arch: return_address_proto()
    Arch-->>Func: {"memory": {"register": "RSP", "offset": 0}, "type": "L"}
    
    Func->>Arch: return_stack_pointer_proto(num_bytes)
    Arch-->>Func: {"register": "RSP", "offset": 8, "type": "L"}
    
    Func->>Spec: Write proto with arch details
```

**Sources:** [python/anvill/function.py:99-125]()

## Connection to C++ Calling Conventions

The Python architecture abstractions generate architecture identifiers that the C++ backend uses to instantiate calling conventions. The mapping occurs in `CallingConvention::CreateCCFromArch()`:

```mermaid
graph TB
    PY_ARCH["Python Arch.name()"]
    
    PY_ARCH -->|"amd64"|AMD64_CC["remill::kArchAMD64"]
    PY_ARCH -->|"amd64_avx"|AMD64_AVX_CC["remill::kArchAMD64_AVX"]
    PY_ARCH -->|"amd64_avx512"|AMD64_AVX512_CC["remill::kArchAMD64_AVX512"]
    
    AMD64_CC --> SYSV["X86_64_SysV (Linux/macOS)"]
    AMD64_AVX_CC --> SYSV
    AMD64_AVX512_CC --> SYSV
    
    PY_ARCH -->|"x86"|X86_CC["remill::kArchX86"]
    X86_CC --> CDECL["X86_C (Linux/macOS)"]
    X86_CC --> STDCALL["X86_StdCall (Windows)"]
    
    PY_ARCH -->|"aarch64"|AARCH64_CC["remill::kArchAArch64LittleEndian"]
    AARCH64_CC --> AARCH64_C["AArch64_C"]
    
    PY_ARCH -->|"aarch32"|AARCH32_CC["remill::kArchAArch32LittleEndian"]
    AARCH32_CC --> AARCH32_C["AArch32_C"]
```

The C++ backend uses Remill's architecture infrastructure and extends it with calling convention-specific register allocation:

**Sources:** [lib/Arch/Arch.cpp:45-109]()

### AVX Extension Handling in C++

The C++ calling conventions handle AVX/AVX512 by transforming register constraints. The `ApplyX86Ext()` function expands XMM register constraints to include YMM and ZMM variants:

```cpp
std::vector<RegisterConstraint>
ApplyX86Ext(const std::vector<RegisterConstraint> &constraints,
            remill::ArchName arch_name) {
  // For each XMM register, add YMM and/or ZMM variants
  if (reg_name.rfind("XMM", 0) == 0) {
    if (is_avx512) {
      ret.push_back(RegisterConstraint({
        VariantConstraint("XMM" + num, kTypeFloatOrVec, kMaxBit128),
        VariantConstraint("YMM" + num, kTypeFloatOrVec, kMaxBit256),
        VariantConstraint("ZMM" + num, kTypeFloatOrVec, kMaxBit512),
      }));
    }
  }
}
```

**Sources:** [lib/Arch/Arch.cpp:253-308]()

## Summary

The architecture abstraction system provides:

1. **Uniform Interface**: All architectures implement the same `Arch` ABC, enabling architecture-agnostic code in the frontend
2. **Register Management**: Register families encode aliasing relationships (RAX/EAX/AX/AL)
3. **Extension Support**: Dynamic detection and handling of AVX/AVX512 instruction set extensions
4. **ABI Details**: Architecture-specific stack layouts, return address locations, and pointer sizes
5. **Serialization**: Conversion to JSON specification format for C++ backend consumption
6. **Type System Integration**: Provides sizing information for architecture-dependent types

This abstraction layer enables Anvill to support multiple architectures while maintaining clean separation between the Python specification generation frontend and the C++ lifting backend.

**Sources:** [python/anvill/arch.py:1-1302](), [lib/Arch/Arch.cpp:1-326](), [lib/Arch/Arch.h:1-183]()

---

# Page: Function and Variable Representation

# Function and Variable Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



This page documents the Python frontend abstractions for representing functions and global variables in Anvill. These classes define the interface for extracting function signatures, parameters, return values, and variable metadata from disassemblers. The abstractions use `Location` objects to specify where parameters and return values are stored (registers or memory) and support multiple calling conventions.

For information about type representation, see [Type System](#5.1). For architecture-specific details like register names, see [Architecture Abstractions](#5.2). For the overall program specification container, see [Program Specification Class](#5.4). For platform-specific implementations, see [Binary Ninja Integration](#5.5) and [IDA Pro Integration](#5.6).

## Function Class

The `Function` class is an abstract base class representing a function in the binary. It captures the function's signature including its address, parameter locations, return value locations, type information, and calling convention.

### Structure and Attributes

The `Function` class is defined in [python/anvill/function.py:18-126]() with the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_arch` | `Arch` | Architecture description (immutable) |
| `_address` | `int` | Function entry point address (immutable) |
| `_parameters` | `List[Location]` | Parameter locations in calling convention order |
| `_return_values` | `List[Location]` | Return value locations |
| `_type` | `Optional[FunctionType]` | Function type signature |
| `_cc` | `CC` | Calling convention identifier |
| `_is_entrypoint` | `bool` | Whether this is a program entry point |
| `_context_assignments` | `Dict[Tuple[str, int]]` | Architecture context register assignments |

The constructor enforces type constraints at [python/anvill/function.py:46-69]():
- Parameters cannot be `VoidType` or `FunctionType`
- Return values cannot be `VoidType` or `FunctionType`
- Multiple return values are implicitly wrapped in a `StructureType`

Sources: [python/anvill/function.py:18-70]()

### Parameter and Return Value Representation

Parameters and return values are represented as lists of `Location` objects. Each `Location` specifies where the value is stored and its type. The order of parameters in the list corresponds to the logical parameter order according to the calling convention.

```mermaid
graph TD
    Function["Function"]
    Parameters["_parameters: List[Location]"]
    Returns["_return_values: List[Location]"]
    
    Location1["Location<br/>RAX register<br/>Type: int64"]
    Location2["Location<br/>RDI register<br/>Type: pointer"]
    Location3["Location<br/>RSP+8 memory<br/>Type: int32"]
    
    Function --> Parameters
    Function --> Returns
    
    Parameters --> Location2
    Parameters --> Location3
    
    Returns --> Location1
```

**Diagram: Function parameter and return value structure using Location objects**

The `parameters()` method at [python/anvill/function.py:96-97]() returns a copy of the parameter list, and `return_values()` at [python/anvill/function.py:93-94]() returns a copy of the return value list.

Sources: [python/anvill/function.py:32-42](), [python/anvill/function.py:93-97]()

### Calling Convention Specification

The calling convention is specified using the `CC` type (a `NewType` wrapping `int`). Common calling convention constants are defined in [python/anvill/os.py:14-20]():

| Constant | Value | Description |
|----------|-------|-------------|
| `DEFAULT_CC` | 0 | Default/cdecl calling convention |
| `X86_CDECL_CC` | 0 | 32-bit x86 cdecl |
| `X86_STDCALL_CC` | 64 | 32-bit x86 stdcall |
| `X86_THISCALL_CC` | 70 | 32-bit x86 thiscall (C++ member functions) |
| `AARCH32_CDECL_CC` | 48 | 32-bit ARM AAPCS |

The calling convention value is typically determined by the `OS` class's `default_calling_convention()` method at [python/anvill/os.py:28-29](), which returns the appropriate convention based on the architecture and operating system.

The function's calling convention can be retrieved via the `calling_convention()` method at [python/anvill/function.py:77-78]().

Sources: [python/anvill/function.py:27](), [python/anvill/function.py:42](), [python/anvill/os.py:14-29]()

### Visitor Pattern

The abstract method `visit()` at [python/anvill/function.py:80-82]() implements the visitor pattern for specification building:

```python
@abstractmethod
def visit(self, program, is_definition: bool, add_refs_as_defs: bool):
    ...
```

This method is called by `Specification.add_function_definition()` or `Specification.add_function_declaration()` to allow the function to register any referenced entities (other functions or variables) with the program specification.

Sources: [python/anvill/function.py:80-82]()

### Serialization to JSON

The `proto()` method at [python/anvill/function.py:99-125]() serializes the function to a dictionary suitable for JSON encoding:

| Field | Type | Description |
|-------|------|-------------|
| `address` | int | Function entry point address |
| `return_stack_pointer` | dict | Stack pointer location after return |
| `is_variadic` | bool | Whether function accepts variable arguments |
| `is_noreturn` | bool | Whether function never returns |
| `calling_convention` | int | Calling convention ID |
| `context_assignments` | dict | Context register values (optional) |
| `return_address` | dict | Return address location (not for entrypoints) |
| `parameters` | list | Parameter locations (if specified explicitly) |
| `return_values` | list | Return value locations (if specified explicitly) |
| `type` | str | Function type encoding (if parameters/returns not explicit) |

The serialization uses `Location.proto()` to encode parameter and return value locations (discussed in the Location Class section below).

Sources: [python/anvill/function.py:99-125]()

## Variable Class

The `Variable` class represents a global variable in the binary. It is a simpler abstraction than `Function`, capturing only the variable's address and type.

### Structure and Attributes

The `Variable` class is defined in [python/anvill/var.py:15-42]() with the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `_arch` | `Arch` | Architecture description |
| `_address` | `int` | Variable address in memory |
| `_type` | `Type` | Variable type |

The class provides accessor methods:
- `address()` at [python/anvill/var.py:25-26]() returns the variable's address
- `type()` at [python/anvill/var.py:28-29]() returns the variable's type

Sources: [python/anvill/var.py:15-29]()

### Visitor Pattern

Like `Function`, `Variable` implements the visitor pattern with an abstract `visit()` method at [python/anvill/var.py:31-33]():

```python
@abstractmethod
def visit(self, program: "Specification", is_definition: bool, 
          add_refs_as_defs: bool, ignore_no_refs: bool):
    ...
```

This is called when the variable is added to a specification via `Specification.add_variable_definition()` or `Specification.add_variable_declaration()`. The concrete implementations (e.g., `BNVariable`) use this to populate the specification's memory map with the variable's bytes.

Sources: [python/anvill/var.py:31-33]()

### Serialization to JSON

The `proto()` method at [python/anvill/var.py:35-41]() serializes the variable:

```python
def proto(self) -> Dict[str, Any]:
    proto = {}
    proto["address"] = self.address()
    if self.type() != None:
        proto["type"] = self.type().proto(self._arch)
    return proto
```

The output dictionary contains the variable's address and its type encoding.

Sources: [python/anvill/var.py:35-41]()

## Location Class

The `Location` class represents where a value (parameter or return value) is stored. It supports three storage locations: registers, memory relative to a base register, and absolute memory addresses.

### Location Types

```mermaid
graph LR
    Location["Location"]
    
    RegLoc["Register Location<br/>_register: Register<br/>Example: RAX"]
    MemLoc["Memory Location<br/>_mem_base_register: Register<br/>_mem_offset: int<br/>Example: RSP + 16"]
    AbsLoc["Absolute Memory<br/>_mem_offset: int<br/>Example: 0x401000"]
    
    Location --> RegLoc
    Location --> MemLoc
    Location --> AbsLoc
```

**Diagram: Three types of locations supported by the Location class**

The `Location` class at [python/anvill/loc.py:15-104]() uses the following internal state:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_register` | `Optional[Register]` | Register name for register locations |
| `_mem_base_register` | `Optional[Register]` | Base register for memory locations |
| `_mem_offset` | `Optional[int]` | Offset for memory locations or absolute address |
| `_name` | `Optional[str]` | Optional parameter/return value name |
| `_type` | `Optional[Type]` | Type of the value at this location |

Sources: [python/anvill/loc.py:15-26]()

### Setting Location Data

The `Location` class provides three mutually exclusive setter methods:

1. **Register location** via `set_register()` at [python/anvill/loc.py:28-35]():
   ```python
   def set_register(self, reg_name: Optional['Register']):
       if reg_name is None:
           raise InvalidLocationException("Unable to set register location")
       else:
           assert self._register is None
           assert self._mem_offset is None
           assert self._mem_base_register is None
           self._register = reg_name
   ```

2. **Memory location** (base + offset) via `set_memory()` at [python/anvill/loc.py:37-45]():
   ```python
   def set_memory(self, base_reg_name: Optional['Register'], offset: int):
       if base_reg_name is None:
           raise InvalidLocationException("Unable to set base register location")
       else:
           assert self._register is None
           assert self._mem_offset is None
           assert self._mem_base_register is None
           self._mem_base_register = base_reg_name
           self._mem_offset = offset
   ```

3. **Absolute memory** location via `set_absolute_memory()` at [python/anvill/loc.py:47-49]():
   ```python
   def set_absolute_memory(self, address: int):
       assert self._mem_offset is None
       self._mem_offset = address
   ```

Additional methods:
- `set_name()` at [python/anvill/loc.py:51-53]() sets an optional parameter name
- `set_type()` at [python/anvill/loc.py:55-57]() associates a type with the location

Sources: [python/anvill/loc.py:28-57]()

### Type Association

Each `Location` can have an associated `Type` object that describes the type of the value stored at that location. This is set via `set_type()` and retrieved via `type()` at [python/anvill/loc.py:59-60]().

The type information is critical for the C++ backend to correctly interpret the size and semantics of parameters and return values during LLVM IR generation.

Sources: [python/anvill/loc.py:55-60]()

### Serialization to JSON

The `proto()` method at [python/anvill/loc.py:65-88]() serializes the location to a dictionary:

**Register location:**
```json
{
  "register": "RAX",
  "type": "L"
}
```

**Memory location (base + offset):**
```json
{
  "memory": {
    "register": "RSP",
    "offset": 8
  },
  "type": "I"
}
```

**Absolute memory location:**
```json
{
  "memory": {
    "register": "MEMORY",
    "offset": 4194304
  },
  "type": "*"
}
```

The special register name `"MEMORY"` at [python/anvill/loc.py:76]() indicates an absolute memory address rather than a register-relative location.

Sources: [python/anvill/loc.py:65-88]()

## Concrete Implementations

Platform-specific disassembler integrations provide concrete implementations of the `Function` and `Variable` abstract classes.

### Binary Ninja Implementation

`BNVariable` at [python/anvill/binja/bnvariable.py:16-66]() implements the `Variable` interface for Binary Ninja. Its `visit()` method:

1. Verifies the variable has a non-void type
2. Uses `BinaryReader` to read bytes from the binary view
3. Calls `program.memory.map_byte()` for each byte in the variable's range
4. Handles special cases like the `.extern` section at [python/anvill/binja/bnvariable.py:55-63]()
5. Supports the `ignore_no_refs` flag to skip variables with no references

The implementation reads from Binary Ninja's segment information to determine memory permissions (readable, writable, executable).

Sources: [python/anvill/binja/bnvariable.py:16-66]()

### IDA Pro Implementation

`IDAVariable` at [python/anvill/ida/idavariable.py:16-36]() provides the IDA Pro implementation. Its `visit()` method:

1. Checks if the variable is in an import table segment
2. Forces `is_definition = True` for import table variables at [python/anvill/ida/idavariable.py:28-29]()
3. Populates the program's memory map (implementation incomplete in the provided code)

Sources: [python/anvill/ida/idavariable.py:16-36]()

## Class Relationships

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        Function["Function<br/>_arch: Arch<br/>_address: int<br/>_parameters: List[Location]<br/>_return_values: List[Location]<br/>_type: FunctionType<br/>_cc: CC"]
        Variable["Variable<br/>_arch: Arch<br/>_address: int<br/>_type: Type"]
    end
    
    subgraph "Supporting Classes"
        Location["Location<br/>_register: Optional[Register]<br/>_mem_base_register: Optional[Register]<br/>_mem_offset: Optional[int]<br/>_type: Optional[Type]"]
        FunctionType["FunctionType<br/>from type.py"]
        Type["Type<br/>from type.py"]
        Arch["Arch<br/>from arch.py"]
    end
    
    subgraph "Concrete Implementations"
        BNFunction["BNFunction<br/>from binja"]
        BNVariable["BNVariable<br/>from binja"]
        IDAFunction["IDAFunction<br/>from ida"]
        IDAVariable["IDAVariable<br/>from ida"]
    end
    
    subgraph "Usage Context"
        Specification["Specification<br/>from program.py"]
    end
    
    Function --> Location
    Function --> FunctionType
    Function --> Arch
    Variable --> Type
    Variable --> Arch
    Location --> Type
    
    BNFunction -.->|implements| Function
    BNVariable -.->|implements| Variable
    IDAFunction -.->|implements| Function
    IDAVariable -.->|implements| Variable
    
    Specification -->|manages| Function
    Specification -->|manages| Variable
```

**Diagram: Class hierarchy and relationships for Function and Variable abstractions**

Sources: [python/anvill/function.py:18-126](), [python/anvill/var.py:15-42](), [python/anvill/loc.py:15-104](), [python/anvill/binja/bnvariable.py:16-66](), [python/anvill/ida/idavariable.py:16-36]()

## Usage in Specification Building

The `Function` and `Variable` classes interact with the `Specification` class during program analysis. The typical workflow:

```mermaid
sequenceDiagram
    participant D as Disassembler
    participant S as Specification
    participant F as Function/Variable
    participant L as Location
    
    D->>S: get_function(address)<br/>or get_variable(address)
    S->>D: get_function_impl(address)<br/>or get_variable_impl(address)
    D->>F: Create Function/Variable instance
    D->>L: Create Location instances<br/>for parameters/returns
    F->>L: set_register() / set_memory()
    F->>L: set_type()
    D->>F: Return initialized object
    
    S->>S: add_function_definition(address)<br/>or add_variable_definition(address)
    S->>F: visit(program, is_definition=True)
    F->>S: Add referenced entities
    F->>S: Populate memory map
    
    S->>F: proto()
    F->>L: proto(arch)
    F->>S: Return JSON dict
```

**Diagram: Sequence of operations when building a specification with Function and Variable objects**

The `Specification` class uses these methods defined in [python/anvill/program.py:59-82]():
- `get_function(ea: int)` to retrieve a function at an address
- `get_variable(ea: int)` to retrieve a variable at an address
- `add_function_definition(ea: int)` to add a function definition
- `add_function_declaration(ea: int)` to add a function declaration
- `add_variable_definition(ea: int)` to add a variable definition
- `add_variable_declaration(ea: int)` to add a variable declaration

Sources: [python/anvill/program.py:59-162](), [python/anvill/function.py:99-125](), [python/anvill/var.py:35-41](), [python/anvill/loc.py:65-88]()

---

# Page: Program Specification Class

# Program Specification Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



## Purpose and Scope

This document describes the `Specification` class in the Python frontend, which serves as the central data model for representing a program being decompiled. The `Specification` class manages collections of functions, variables, symbols, memory mappings, and control flow information, and provides the interface for serializing this information into JSON/Protobuf format for consumption by the C++ backend.

For information about the JSON/Protobuf specification format itself, see [Specification Format](#4.2). For platform-specific implementations that populate specifications, see [Binary Ninja Integration](#5.5) and [IDA Pro Integration](#5.6). For the C++ backend's specification parsing, see [Provider System](#6.1).

Sources: [python/anvill/program.py:1-286]()

## Class Structure

The `Specification` class is defined as an abstract base class (ABC) in `python/anvill/program.py`. It provides both an abstract interface that must be implemented by platform-specific subclasses (like `BNProgram` or `IDAProgram`) and concrete functionality for managing program entities.

```mermaid
classDiagram
    class Specification {
        <<abstract>>
        -Arch _arch
        -OS _os
        -Memory _memory
        -Dict~int,Variable~ _var_defs
        -Dict~int,Variable~ _var_decls
        -Dict~int,Function~ _func_defs
        -Dict~int,Function~ _func_decls
        -Dict~int,int~ _control_flow_redirections
        -Dict~int,ControlFlowTargetList~ _control_flow_targets
        -DefaultDict~int,Set[str]~ _symbols
        -Dict~Tuple[int,int],CallSite~ _call_sites
        +get_function(ea: int) Optional~Function~
        +get_variable(ea: int) Optional~Variable~
        +add_function_definition(ea: int, add_refs_as_defs: bool) bool
        +add_function_declaration(ea: int, add_refs_as_defs: bool) bool
        +add_variable_definition(ea: int, add_refs_as_defs: bool, ignore_no_refs: bool) bool
        +add_variable_declaration(ea: int, add_refs_as_defs: bool, ignore_no_refs: bool) bool
        +add_control_flow_redirection(source_ea: int, destination_ea: int)
        +set_control_flow_targets(source_ea: int, destination_list: List[int], complete: bool) bool
        +add_symbol(ea: int, name: str)
        +try_add_referenced_entity(ea: int, add_refs_as_defs: bool, ignore_no_refs: bool) bool
        +proto() Dict~str,Any~
        +get_symbols_impl(ea: int)* Iterator~str~
        +get_function_impl(ea: int)* Optional~Function~
        +get_variable_impl(ea: int)* Optional~Variable~
        +get_context_assignments_for_addr(ea: int)* Dict~str,int~
    }
    
    class BNProgram {
        +bv: BinaryView
        +get_symbols_impl(ea: int) Iterator~str~
        +get_function_impl(ea: int) Optional~Function~
        +get_variable_impl(ea: int) Optional~Variable~
        +get_context_assignments_for_addr(ea: int) Dict~str,int~
    }
    
    class IDAProgram {
        +get_symbols_impl(ea: int) Iterator~str~
        +get_function_impl(ea: int) Optional~Function~
        +get_variable_impl(ea: int) Optional~Variable~
        +get_context_assignments_for_addr(ea: int) Dict~str,int~
    }
    
    class ControlFlowTargetList {
        +int source
        +List~Tuple[int,Dict[str,int]]~ destination_list
        +bool complete
    }
    
    Specification <|-- BNProgram
    Specification <|-- IDAProgram
    Specification *-- ControlFlowTargetList
    Specification --> Memory
    Specification --> Function
    Specification --> Variable
    Specification --> CallSite
```

Sources: [python/anvill/program.py:22-46](), [python/anvill/binja/__init__.py]()

## Internal Data Management

The `Specification` class maintains separate collections for definitions and declarations of functions and variables. This distinction allows the specification to represent both entities with full implementation details (definitions) and entities that are referenced but not fully specified (declarations).

### Storage Categories

| Storage Field | Type | Purpose |
|---------------|------|---------|
| `_func_defs` | `Dict[int, Function]` | Functions with full implementation details |
| `_func_decls` | `Dict[int, Function]` | Function declarations (e.g., external functions) |
| `_var_defs` | `Dict[int, Variable]` | Variables with memory mappings |
| `_var_decls` | `Dict[int, Variable]` | Variable declarations (e.g., external variables) |
| `_symbols` | `DefaultDict[int, Set[str]]` | Symbol names associated with addresses |
| `_memory` | `Memory` | Byte-level memory mappings with permissions |
| `_control_flow_redirections` | `Dict[int, int]` | Source address to destination address mappings |
| `_control_flow_targets` | `Dict[int, ControlFlowTargetList]` | Indirect jump target information |
| `_call_sites` | `Dict[Tuple[int, int], CallSite]` | Call-site-specific type information |

The key invariant is that an address can appear in either the `_defs` or `_decls` dictionary, but never both. When a definition is added for an address that already has a declaration, the declaration is removed.

Sources: [python/anvill/program.py:34-45]()

## Entity Retrieval and Caching

The `Specification` class implements a caching pattern for retrieving functions and variables. When an entity is requested, the class first checks its internal caches before delegating to platform-specific implementation methods.

```mermaid
flowchart TD
    A["get_function(ea)"] --> B{ea in _func_defs?}
    B -->|Yes| C["Return _func_defs[ea]"]
    B -->|No| D{ea in _func_decls?}
    D -->|Yes| E["Return _func_decls[ea]"]
    D -->|No| F["Call get_function_impl(ea)"]
    F --> G["Platform-specific lookup<br/>(BinaryView or IDA API)"]
    G --> H["Return Function or None"]
    
    I["get_variable(ea)"] --> J{ea in _var_defs?}
    J -->|Yes| K["Return _var_defs[ea]"]
    J -->|No| L{ea in _var_decls?}
    L -->|Yes| M["Return _var_decls[ea]"]
    L -->|No| N["Call get_variable_impl(ea)"]
    N --> O["Platform-specific lookup<br/>(BinaryView or IDA API)"]
    O --> P["Return Variable or None"]
```

This pattern ensures that once an entity has been processed and cached, subsequent requests are served quickly without re-querying the underlying binary analysis platform.

Sources: [python/anvill/program.py:59-81]()

## Adding Entities to the Specification

The `Specification` class provides a comprehensive API for populating itself with program entities. The API distinguishes between definitions (entities with full details) and declarations (entities referenced but not fully specified).

### Function and Variable Addition

```mermaid
flowchart TB
    subgraph "add_function_definition(ea)"
        AFD1["Call get_function(ea)"] --> AFD2{Function exists?}
        AFD2 -->|No| AFD3["Return False"]
        AFD2 -->|Yes| AFD4{Already in _func_defs?}
        AFD4 -->|Yes| AFD5["Return True (no-op)"]
        AFD4 -->|No| AFD6["Remove from _func_decls if present"]
        AFD6 --> AFD7["Add to _func_defs"]
        AFD7 --> AFD8["Call func.visit(self, is_definition=True, add_refs_as_defs)"]
        AFD8 --> AFD9["Return True"]
    end
    
    subgraph "add_variable_definition(ea)"
        AVD1["Call get_variable(ea)"] --> AVD2{Variable exists?}
        AVD2 -->|No| AVD3["Return False"]
        AVD2 -->|Yes| AVD4{Already in _var_defs?}
        AVD4 -->|Yes| AVD5["Return True (no-op)"]
        AVD4 -->|No| AVD6["Remove from _var_decls if present"]
        AVD6 --> AVD7["Add to _var_defs"]
        AVD7 --> AVD8["Call var.visit(self, is_definition=True, add_refs_as_defs, ignore_no_refs)"]
        AVD8 --> AVD9["Return True"]
    end
```

The `visit()` method pattern allows each entity (Function or Variable) to populate the specification with additional information, such as memory bytes, cross-references, and nested entities.

Sources: [python/anvill/program.py:105-162]()

### Referenced Entity Resolution

The `try_add_referenced_entity()` method implements a fallback strategy for adding entities discovered during analysis:

```mermaid
flowchart TD
    A["try_add_referenced_entity(ea, add_refs_as_defs, ignore_no_refs)"] --> B{add_refs_as_defs?}
    B -->|Yes| C["Try add_function_definition(ea)"]
    C --> D{Success?}
    D -->|Yes| E["Return True"]
    D -->|No| F["Try add_variable_definition(ea)"]
    F --> G{Success?}
    G -->|Yes| H["Return True"]
    G -->|No| I["Try add_function_declaration(ea)"]
    B -->|No| I
    I --> J{Success?}
    J -->|Yes| K["Return True"]
    J -->|No| L["Try add_variable_declaration(ea)"]
    L --> M{Success?}
    M -->|Yes| N["Return True"]
    M -->|No| O["Return False"]
```

This strategy prefers definitions over declarations when `add_refs_as_defs` is true, which is typically used when analyzing code that has been definitively identified (e.g., within a function's control flow).

Sources: [python/anvill/program.py:199-219]()

## Control Flow Information

The `Specification` class maintains two types of control flow information:

### Control Flow Redirections

Simple one-to-one mappings where control flow from one address should be redirected to another. This is used for cases like jump table entries or function pointer indirection.

```python
# Example usage from add_control_flow_redirection
self._control_flow_redirections[source_ea] = destination_ea
```

### Control Flow Targets

More complex structures used for indirect jumps where multiple targets are possible. Each target includes context register assignments needed for proper instruction decoding.

```mermaid
classDiagram
    class ControlFlowTargetList {
        +int source
        +List~Tuple[int, Dict[str, int]]~ destination_list
        +bool complete
    }
    
    class DestinationInfo {
        +int address
        +Dict~str, int~ context_assignments
    }
    
    ControlFlowTargetList --> DestinationInfo : contains multiple
    
    note for ControlFlowTargetList "source: Address of the indirect jump<br/>destination_list: [(address, context), ...]<br/>complete: Whether all targets are known"
    
    note for DestinationInfo "address: Target address<br/>context_assignments: e.g. {'TMReg': 1} for Thumb mode"
```

The `set_control_flow_targets()` method enriches each destination address with context assignments by calling the abstract `get_context_assignments_for_addr()` method:

Sources: [python/anvill/program.py:116-185]()

## Abstract Interface

Platform-specific subclasses must implement four abstract methods to integrate with their respective binary analysis frameworks:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_symbols_impl(ea: int)` | `Iterator[str]` | Yield symbol names at the given address |
| `get_function_impl(ea: int)` | `Optional[Function]` | Create a `Function` object from platform-specific analysis |
| `get_variable_impl(ea: int)` | `Optional[Variable]` | Create a `Variable` object from platform-specific analysis |
| `get_context_assignments_for_addr(ea: int)` | `Dict[str, int]` | Return context register values at the address (e.g., Thumb mode) |

These methods provide the bridge between the generic `Specification` interface and platform-specific binary analysis tools like Binary Ninja or IDA Pro.

```mermaid
flowchart LR
    subgraph "Binary Ninja Implementation"
        BN_BV["BinaryView API"] --> BN_IMPL["BNProgram methods"]
        BN_IMPL --> BN_FUNC["get_function_impl:<br/>bn.Function → BNFunction"]
        BN_IMPL --> BN_VAR["get_variable_impl:<br/>bn.DataVariable → BNVariable"]
        BN_IMPL --> BN_SYM["get_symbols_impl:<br/>bn.Symbol iteration"]
        BN_IMPL --> BN_CTX["get_context_assignments_for_addr:<br/>Check for Thumb mode"]
    end
    
    subgraph "IDA Pro Implementation"
        IDA_API["IDA Python API"] --> IDA_IMPL["IDAProgram methods"]
        IDA_IMPL --> IDA_FUNC["get_function_impl:<br/>ida_funcs → IDAFunction"]
        IDA_IMPL --> IDA_VAR["get_variable_impl:<br/>ida_bytes → IDAVariable"]
        IDA_IMPL --> IDA_SYM["get_symbols_impl:<br/>ida_name iteration"]
        IDA_IMPL --> IDA_CTX["get_context_assignments_for_addr:<br/>Processor context"]
    end
    
    SPEC["Specification<br/>Abstract Base Class"] --> BN_IMPL
    SPEC --> IDA_IMPL
```

Sources: [python/anvill/program.py:85-99](), [python/anvill/binja/bnfunction.py:63-70]()

## Symbol Management

The `_symbols` field is a `DefaultDict[int, Set[str]]`, allowing multiple symbol names to be associated with a single address. This handles cases where section boundaries or weak symbols result in multiple names at the same location.

The `get_symbols()` method implements lazy evaluation and caching:

```python
def get_symbols(self, ea: int) -> Iterator[str]:
    if ea in self._symbols:
        # Return cached symbols
        for sym in self._symbols[ea]:
            yield sym
    else:
        # Query and cache symbols
        syms: Set[str] = self._symbols[ea]
        for name in self.get_symbols_impl(ea):
            old_len = len(syms)
            syms.add(name)
            if old_len < len(syms):  # Only yield if newly added
                yield name
```

This ensures symbols are only queried from the underlying platform once, while maintaining the iterator interface.

Sources: [python/anvill/program.py:47-57](), [python/anvill/__main__.py:122-144]()

## Serialization to Protobuf/JSON

The `proto()` method serializes the entire specification into a dictionary suitable for JSON encoding or protobuf conversion. The method carefully sorts all collections to ensure deterministic output.

```mermaid
flowchart TB
    A["proto()"] --> B["Collect Functions"]
    A --> C["Collect Variables"]
    A --> D["Collect Symbols"]
    A --> E["Collect Memory"]
    A --> F["Collect Control Flow Info"]
    A --> G["Collect Call Sites"]
    
    B --> B1["_func_decls.values()"]
    B --> B2["_func_defs.values()"]
    B1 --> B3["func.proto() for each"]
    B2 --> B3
    B3 --> B4["Sort by address"]
    
    C --> C1["_var_decls.values()"]
    C --> C2["_var_defs.values()"]
    C1 --> C3["var.proto() for each"]
    C2 --> C3
    C3 --> C4["Sort by address"]
    
    D --> D1["_symbols.items()"]
    D1 --> D2["Flatten to (ea, name) tuples"]
    D2 --> D3["Sort by address"]
    
    F --> F1["_control_flow_redirections.items()"]
    F --> F2["_control_flow_targets.values()"]
    F1 --> F3["Sort by source address"]
    F2 --> F4["Sort destinations and by source"]
    
    G --> G1["_call_sites.values()"]
    G1 --> G2["cs.proto() for each"]
    G2 --> G3["Sort by (function_address, address)"]
    
    B4 --> H["Assemble Final Dict"]
    C4 --> H
    D3 --> H
    E --> H
    F3 --> H
    F4 --> H
    G3 --> H
    
    H --> I["Return dict with keys:<br/>arch, os, functions, variables,<br/>symbols, memory, control_flow_*,<br/>call_sites"]
```

### Output Format Structure

The serialized dictionary contains the following top-level keys:

| Key | Type | Content |
|-----|------|---------|
| `arch` | `str` | Architecture name (from `self._arch.name()`) |
| `os` | `str` | Operating system name (from `self._os.name()`) |
| `functions` | `List[Dict]` | Sorted list of function protobuf representations |
| `variables` | `List[Dict]` | Sorted list of variable protobuf representations |
| `symbols` | `List[Tuple[int, str]]` | Sorted list of (address, name) pairs |
| `memory` | `Dict` | Memory ranges with byte data and permissions |
| `control_flow_redirections` | `List[Tuple[int, int]]` | Sorted list of (source, dest) pairs |
| `control_flow_targets` | `List[Dict]` | Indirect jump targets with context info |
| `call_sites` | `List[Dict]` | Call-site-specific type information |

Sources: [python/anvill/program.py:225-285]()

## Integration with C++ Backend

The Python `Specification` class serializes to JSON/Protobuf format, which is then parsed by the C++ backend's `Specification::DecodeFromPB()` method. The C++ implementation creates provider objects that expose this data to the lifting system.

```mermaid
flowchart LR
    subgraph "Python Frontend"
        PY_SPEC["Specification<br/>(Python ABC)"]
        PY_BN["BNProgram"]
        PY_IDA["IDAProgram"]
        
        PY_BN -.->|implements| PY_SPEC
        PY_IDA -.->|implements| PY_SPEC
        
        PY_SPEC --> PY_PROTO["proto() method"]
        PY_PROTO --> JSON["JSON/Protobuf<br/>Serialization"]
    end
    
    subgraph "C++ Backend"
        JSON --> CPP_DECODE["Specification::DecodeFromPB()"]
        CPP_DECODE --> CPP_IMPL["SpecificationImpl"]
        
        CPP_IMPL --> CPP_MAPS["Internal Data:<br/>address_to_function<br/>address_to_var<br/>symbols<br/>memory<br/>control_flow_overrides"]
        
        CPP_IMPL --> CPP_PROVIDERS["Provider Objects:<br/>SpecificationTypeProvider<br/>SpecificationMemoryProvider<br/>SpecificationControlFlowProvider"]
        
        CPP_PROVIDERS --> LIFTERS["Lifting System:<br/>EntityLifter<br/>FunctionLifter<br/>ValueLifter"]
    end
    
    style JSON fill:#f9f9f9
```

The C++ `SpecificationImpl` maintains similar data structures to the Python version, but uses pointer-based storage for efficient sharing via `shared_ptr`:

- `std::vector<std::unique_ptr<FunctionDecl>>` for functions
- `std::vector<std::unique_ptr<VariableDecl>>` for variables  
- `std::unordered_map<uint64_t, const FunctionDecl*>` for address lookup
- `std::map<uint64_t, std::pair<uint8_t, BytePermission>>` for memory

Sources: [python/anvill/program.py:225-285](), [lib/Specification.cpp:33-241](), [lib/Specification.h:28-88]()

## Usage Example

Here's how the `Specification` class is typically used in practice, from the `anvill-specify-bitcode` tool:

```mermaid
sequenceDiagram
    participant Main as __main__.py
    participant BN as Binary Ninja
    participant Prog as BNProgram
    participant Spec as Specification
    participant Func as BNFunction
    participant Var as BNVariable
    
    Main->>BN: Open binary file
    BN-->>Main: BinaryView
    Main->>Prog: get_program(binary_path)
    Prog->>Spec: __init__(arch, os)
    
    loop For each function
        Main->>Prog: add_function_definition(ea, add_refs_as_defs=True)
        Prog->>Spec: get_function(ea)
        Spec->>Func: get_function_impl(ea)
        Func-->>Spec: BNFunction instance
        Spec->>Func: visit(self, is_definition=True, add_refs_as_defs=True)
        Func->>Spec: Add memory bytes, xrefs, call sites
    end
    
    loop For each symbol
        Main->>Prog: add_symbol(ea, name)
        Prog->>Spec: _symbols[ea].add(name)
    end
    
    loop For each variable
        Main->>Prog: add_variable_definition(ea, add_refs_as_defs=True, ignore_no_refs=args.ignore_no_refs)
        Prog->>Spec: get_variable(ea)
        Spec->>Var: get_variable_impl(ea)
        Var-->>Spec: BNVariable instance
        Spec->>Var: visit(self, is_definition=True, add_refs_as_defs=True, ignore_no_refs)
        Var->>Spec: Add memory bytes
    end
    
    Main->>Prog: proto()
    Prog->>Spec: Serialize to dict
    Spec-->>Main: Dictionary
    Main->>Main: json.dumps(dict)
```

Sources: [python/anvill/__main__.py:27-177](), [python/anvill/binja/bnfunction.py:346-379](), [python/anvill/binja/bnvariable.py:21-66]()

---

# Page: Binary Ninja Integration

# Binary Ninja Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)
- [scripts/build.sh](scripts/build.sh)

</details>



## Overview

The Binary Ninja integration provides a Python frontend for extracting program specifications from binary executables using the Binary Ninja API. This integration implements Anvill's abstract specification classes (`Function`, `Variable`, `Specification`) to bridge Binary Ninja's analysis capabilities with Anvill's decompilation pipeline.

The integration extracts function signatures, type information, control flow data, and memory contents from Binary Ninja's Medium Level Intermediate Language (MLIL) and Low Level Intermediate Language (LLIL), producing JSON specifications consumable by Anvill's C++ backend.

For information about the alternative disassembler integration, see [IDA Pro Integration](#5.6). For details on the specification format produced, see [Specification Format](#4.2).

**Sources:** [python/anvill/__main__.py:1-178](), [python/anvill/__init__.py:1-22](), [README.md:18-21]()

## Integration Architecture

The Binary Ninja integration follows Anvill's provider pattern, implementing three primary classes that extend abstract base classes:

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        Specification["Specification<br/>(program.py)"]
        Function["Function<br/>(function.py)"]
        Variable["Variable<br/>(var.py)"]
    end
    
    subgraph "Binary Ninja Implementation"
        BNProgram["BNProgram<br/>extends Specification"]
        BNFunction["BNFunction<br/>extends Function"]
        BNVariable["BNVariable<br/>extends Variable"]
    end
    
    subgraph "Binary Ninja API"
        BinaryView["bn.BinaryView"]
        BNFunc["bn.Function"]
        DataVar["bn.DataVariable"]
        MLIL["Medium Level IL"]
        LLIL["Low Level IL"]
    end
    
    Specification -.->|implements| BNProgram
    Function -.->|implements| BNFunction
    Variable -.->|implements| BNVariable
    
    BNProgram --> BinaryView
    BNFunction --> BNFunc
    BNFunction --> MLIL
    BNFunction --> LLIL
    BNVariable --> DataVar
    
    BNProgram -->|creates| BNFunction
    BNProgram -->|creates| BNVariable
    
    style Specification fill:#f9f9f9
    style Function fill:#f9f9f9
    style Variable fill:#f9f9f9
```

**Key Classes:**

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `BNProgram` | Root specification container | Manages `BinaryView`, creates function/variable instances, coordinates specification extraction |
| `BNFunction` | Function representation | Extracts function signatures, parameters, return values from MLIL/LLIL |
| `BNVariable` | Global variable representation | Extracts data variables, reads memory contents, determines writability/executability |

**Sources:** [python/anvill/binja/bnvariable.py:1-66](), [python/anvill/program.py:31-286](), [python/anvill/function.py:18-126]()

## Module Initialization and Discovery

Anvill attempts to load disassembler integrations in priority order, first trying IDA Pro, then Binary Ninja:

```mermaid
graph LR
    Init["anvill.__init__.py"]
    TryIDA["Try import ida_idp"]
    TryBinja["Try import binaryninja"]
    LoadIDA["from .ida import *"]
    LoadBinja["from .binja import *"]
    Error["Raise NotImplementedError"]
    
    Init --> TryIDA
    TryIDA -->|Success| LoadIDA
    TryIDA -->|ImportError| TryBinja
    TryBinja -->|Success| LoadBinja
    TryBinja -->|ImportError| Error
```

This design allows Anvill to work with either disassembler transparently, falling back to Binary Ninja when IDA is unavailable. The integration is automatically selected based on which Python API is importable.

**Sources:** [python/anvill/__init__.py:12-21]()

## Command-Line Interface

The main entry point for Binary Ninja-based specification generation is [python/anvill/__main__.py:27-174](). The CLI accepts a binary and produces a JSON specification:

```mermaid
graph TB
    CLI["anvill.__main__.py"]
    Parse["Parse Arguments<br/>--bin_in, --spec_out<br/>--entrypoint, --base_address"]
    GetProg["get_program()<br/>Initialize BinaryView"]
    AddFunc["Add Functions<br/>bv.functions"]
    AddSym["Process Symbols<br/>bv.get_symbols()"]
    AddVar["Add Variables<br/>bv.data_vars"]
    Output["Write JSON<br/>program.proto()"]
    
    CLI --> Parse
    Parse --> GetProg
    GetProg --> AddFunc
    AddFunc --> AddSym
    AddSym --> AddVar
    AddVar --> Output
    
    AddFunc -.->|"add_function_definition(ea, True)"| AddFunc
    AddVar -.->|"add_variable_definition(ea, True)"| AddVar
    AddSym -.->|"add_symbol(ea, name)"| AddSym
```

**Key Arguments:**

| Argument | Purpose |
|----------|---------|
| `--bin_in` | Path to input binary (required) |
| `--spec_out` | Path to output JSON specification (required) |
| `--base_address` | Override image load address (hex format) |
| `--entrypoint` | Only extract functions reachable from specified entry point |
| `--ignore_no_refs` | Skip global variables with no references |
| `--verbose` | Enable debug logging |

**Sources:** [python/anvill/__main__.py:27-59]()

## Function Extraction Process

The function extraction workflow processes each Binary Ninja function to build a complete specification:

```mermaid
graph TB
    Start["Iterate bv.functions"]
    CheckEP["Filter by entrypoint?<br/>(if --entrypoint)"]
    AddFunc["add_function_definition(ea, True)"]
    GetFunc["BNProgram.get_function_impl(ea)"]
    CreateBN["Create BNFunction instance"]
    ExtractSig["Extract signature from MLIL/LLIL"]
    Visit["func.visit()<br/>Add to specification"]
    
    Start --> CheckEP
    CheckEP -->|"Include"| AddFunc
    AddFunc --> GetFunc
    GetFunc --> CreateBN
    CreateBN --> ExtractSig
    ExtractSig --> Visit
    CheckEP -->|"Exclude"| Start
```

When the `--entrypoint` argument is provided, the CLI performs a call graph traversal starting from the specified function, only including reachable functions in the specification. This enables targeted specification generation for specific analysis tasks.

**Entry Point Processing:**

1. Resolve entry point name or address [python/anvill/__main__.py:90-96]()
2. Build worklist starting with entry function [python/anvill/__main__.py:100-101]()
3. Traverse callees recursively [python/anvill/__main__.py:102-112]()
4. Collect all reachable functions into filtered list

**Sources:** [python/anvill/__main__.py:114-120](), [python/anvill/program.py:140-151]()

## Symbol Processing

Binary Ninja symbols are processed to assign names and determine whether entities should be treated as definitions or declarations:

```mermaid
graph TB
    GetSym["bv.get_symbols()"]
    CheckType{"Symbol Type"}
    CheckSec["Check section name"]
    AddSym["add_symbol(ea, name)"]
    
    FuncSym["FunctionSymbol"]
    ExtSym["ExternalSymbol"]
    LibFunc["LibraryFunctionSymbol"]
    DataSym["Other Data Symbol"]
    
    GetSym --> CheckType
    
    CheckType -->|"Function"| FuncSym
    CheckType -->|"External"| ExtSym
    CheckType -->|"Library/Imported"| LibFunc
    CheckType -->|"Data"| DataSym
    
    ExtSym --> CheckSec
    CheckSec -->|".extern section"| AddSym
    
    FuncSym -->|"Skip<br/>(already added)"| GetSym
    LibFunc -->|"Skip<br/>(TODO)"| GetSym
    
    DataSym --> AddVar["add_variable_definition(ea)"]
    
    AddSym --> CheckBinding["Check Symbol Binding"]
    CheckBinding -->|"Global/Weak/main"| UseName["Use original name"]
    CheckBinding -->|"Local"| UseAddr["Append _address suffix"]
```

**Symbol Name Resolution:**

- **Global/Weak bindings:** Use original symbol name [python/anvill/__main__.py:137-140]()
- **`main` function:** Always uses original name
- **Extern symbols:** Prefixed with original name [python/anvill/__main__.py:131-132]()
- **Local symbols:** Appended with `_<address>` suffix [python/anvill/__main__.py:143-144]()

**Sources:** [python/anvill/__main__.py:122-169](), [python/anvill/program.py:101-104]()

## Variable and Memory Extraction

The `BNVariable` class handles extraction of global variables and memory contents:

```mermaid
graph TB
    CreateVar["BNVariable.__init__()"]
    Visit["visit(program, is_definition)"]
    CheckDef{"is_definition?"}
    CheckType{"self._type valid?"}
    GetSize["Calculate size<br/>type.size(arch)"]
    IterBytes["For ea in range(begin, end)"]
    ReadByte["BinaryReader.read8()"]
    GetSeg["get_segment_at(ea)"]
    CheckExtern{"Is .externs section?"}
    MapByte["memory.map_byte(ea, val,<br/>writable, executable)"]
    
    CreateVar --> Visit
    Visit --> CheckDef
    CheckDef -->|"No (declaration)"| Return["Return early"]
    CheckDef -->|"Yes"| CheckType
    CheckType -->|"None/VoidType"| Return
    CheckType -->|"Valid"| GetSize
    GetSize --> IterBytes
    IterBytes --> ReadByte
    ReadByte --> GetSeg
    GetSeg --> CheckExtern
    CheckExtern -->|"Yes"| SetExec["Set executable=True<br/>(workaround)"]
    CheckExtern -->|"No"| MapByte
    SetExec --> MapByte
```

**Special Handling:**

1. **Null pointer references:** Skipped (address 0) [python/anvill/binja/bnvariable.py:42-44]()
2. **No-reference variables:** Optionally skipped with `--ignore_no_refs` [python/anvill/binja/bnvariable.py:47-50]()
3. **`.externs` section workaround:** Binary Ninja creates a fictional `.externs` section that is marked as non-readable, non-writable, and non-executable. The integration marks these as executable to satisfy control flow validation [python/anvill/binja/bnvariable.py:52-63]()

**Memory Mapping:**

Each byte is mapped with permissions derived from segment attributes:
- **Writable:** `segment.writable`
- **Executable:** `segment.executable` (with `.externs` override)

**Sources:** [python/anvill/binja/bnvariable.py:16-66](), [python/anvill/var.py:15-42](), [python/anvill/mem.py:12-38]()

## Type System Mapping

The Binary Ninja integration must translate Binary Ninja's type system to Anvill's type encoding. This mapping occurs during function signature and variable extraction:

| Binary Ninja Type | Anvill Type | Encoding |
|-------------------|-------------|----------|
| `IntegerType` | `IntegerType` | `b`/`B`/`h`/`H`/`i`/`I`/`l`/`L` |
| `FloatType` | `FloatingPointType` | `f`/`F`/`d`/`D` |
| `PointerType` | `PointerType` | `*` |
| `ArrayType` | `ArrayType` | `[type x count]` |
| `StructureType` | `StructureType` | `=id{fields}` |
| `FunctionType` | `FunctionType` | `(params return)` |
| `VoidType` | `VoidType` | `v` |

The actual type extraction implementation resides in the `BNFunction` and `BNProgram` classes (not provided in the file list), which query Binary Ninja's type information and construct corresponding Anvill `Type` instances.

**Sources:** [python/anvill/type.py:1-598](), [python/anvill/function.py:33-36]()

## Docker Integration

Anvill provides a Docker image with Binary Ninja support for containerized specification generation:

```mermaid
graph TB
    Base["dist stage<br/>(default Anvill)"]
    Binja["binja stage<br/>(Binary Ninja support)"]
    
    Base -->|"FROM dist as binja"| Binja
    
    Binja --> VEnv["Create virtual environment<br/>/opt/trailofbits/venv"]
    VEnv --> InstallGPG["Install dependencies<br/>gpg, unzip"]
    InstallGPG --> CopyScript["Copy docker-spec-entrypoint.sh"]
    CopyScript --> SetEP["ENTRYPOINT=/opt/trailofbits/<br/>docker-spec-entrypoint.sh"]
```

**Building the Binary Ninja Image:**

```bash
docker build . -t anvill-binja \
  --target=binja \
  --build-arg LLVM_VERSION=15 \
  --build-arg UBUNTU_VERSION=20.04
```

**Docker Stages:**

| Stage | Purpose | Entrypoint |
|-------|---------|------------|
| `dist` | Default Anvill (no disassembler) | `anvill-decompile-spec` |
| `binja` | Binary Ninja support | `docker-spec-entrypoint.sh` |

The `docker-spec-entrypoint.sh` script handles Binary Ninja license activation and environment setup before invoking the Python specification generator.

**Sources:** [Dockerfile:122-132](), [Dockerfile:105-120]()

## CI/CD Testing

The GitHub Actions workflow includes Binary Ninja integration testing:

```mermaid
graph TB
    Matrix["Build Matrix<br/>Binary Ninja 3.1.3479"]
    InstallDeps["Install System Dependencies"]
    CloneAnvill["Clone Anvill Repository"]
    BuildRemill["Build Remill"]
    BuildAnvill["Build Anvill"]
    RunTests["Run Tests<br/>ctest -V"]
    UseKey["Use BINJA_DECODE_KEY<br/>secret"]
    
    Matrix --> InstallDeps
    InstallDeps --> CloneAnvill
    CloneAnvill --> BuildRemill
    BuildRemill --> BuildAnvill
    BuildAnvill --> RunTests
    RunTests --> UseKey
```

**Binary Ninja Configuration:**

- **Version:** 3.1.3479 (headless channel) [.github/workflows/build.yml:56]()
- **License Key:** Stored as `BINJA_DECODE_KEY` GitHub secret [.github/workflows/build.yml:330]()
- **Test Execution:** CTest with verbose output [.github/workflows/build.yml:328-336]()

The CI system validates that Binary Ninja-generated specifications can be successfully lifted and optimized by the C++ backend.

**Sources:** [.github/workflows/build.yml:47-403]()

## Specification Generation Workflow

The complete workflow from binary input to JSON specification follows this sequence:

```mermaid
sequenceDiagram
    participant CLI as __main__.py
    participant BNP as BNProgram
    participant BV as BinaryView
    participant BNF as BNFunction
    participant BNV as BNVariable
    participant Spec as Specification
    participant JSON as spec.json
    
    CLI->>BNP: get_program(binary_path)
    BNP->>BV: Open binary with BinaryView
    BV-->>BNP: Return BinaryView instance
    
    loop For each function
        CLI->>BNP: add_function_definition(ea)
        BNP->>BNP: get_function_impl(ea)
        BNP->>BNF: Create BNFunction
        BNF->>BV: Query MLIL/LLIL
        BNF->>Spec: Add to _func_defs
    end
    
    loop For each symbol
        CLI->>BNP: add_symbol(ea, name)
        BNP->>Spec: Store in _symbols
    end
    
    loop For each variable
        CLI->>BNP: add_variable_definition(ea)
        BNP->>BNP: get_variable_impl(ea)
        BNP->>BNV: Create BNVariable
        BNV->>BV: Read memory bytes
        BNV->>Spec: Map memory regions
    end
    
    CLI->>Spec: proto()
    Spec-->>CLI: Return specification dict
    CLI->>JSON: Write JSON output
```

This workflow ensures complete extraction of all program metadata required by Anvill's C++ backend for lifting and optimization.

**Sources:** [python/anvill/__main__.py:76-173](), [python/anvill/program.py:31-286]()

## Integration Points with C++ Backend

The Binary Ninja integration produces JSON specifications that are consumed by Anvill's C++ backend through the serialization boundary:

| Python Output | C++ Input | Purpose |
|---------------|-----------|---------|
| `functions` list | `Specification::DecodeFromPB()` | Function declarations and definitions |
| `variables` list | `SpecificationTypeProvider` | Global variable types |
| `symbols` list | Symbol resolution | Name-to-address mapping |
| `memory` list | `SpecificationMemoryProvider` | Memory contents |
| `control_flow_targets` | `SpecificationControlFlowProvider` | CFG overrides |

The specification format is documented in detail in [Specification Format](#4.2). The C++ backend's provider architecture is described in [Provider System](#6.1).

**Sources:** [python/anvill/program.py:225-286]()

---

# Page: IDA Pro Integration

# IDA Pro Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)

</details>



## Purpose and Scope

This document describes Anvill's integration with IDA Pro, a commercial disassembler and binary analysis platform. The integration provides concrete implementations of Anvill's Python frontend abstractions (`Specification`, `Function`, `Variable`) that extract metadata from IDA Pro's analysis results to generate specifications for decompilation.

For information about the abstract base classes that IDA implementations extend, see [Function and Variable Representation](#5.3) and [Program Specification Class](#5.4). For the alternative disassembler integration, see [Binary Ninja Integration](#5.5).

**Sources:** [python/anvill/__init__.py:1-22](), [python/anvill/ida/idavariable.py:1-36]()

## Integration Loading and Priority

Anvill's module initialization attempts to import IDA Pro APIs before Binary Ninja, establishing IDA as the preferred integration when both are available:

```python
try:
    import ida_idp
    from .ida import *
except ImportError as e:
    try:
        import binaryninja
        from .binja import *
    except ImportError as e:
        raise NotImplementedError("Could not find either IDA or Binary Ninja APIs")
```

This import strategy means that when Anvill is executed within an IDA Pro Python environment (e.g., via `ida_idp` availability), IDA-specific implementations are loaded. The fallback to Binary Ninja only occurs if IDA modules are unavailable.

**Sources:** [python/anvill/__init__.py:12-21]()

## IDA-Specific Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        Specification["Specification<br/>(ABC)"]
        Function["Function<br/>(ABC)"]
        Variable["Variable"]
    end
    
    subgraph "IDA Implementations"
        IDAProgram["IDAProgram<br/>extends Specification"]
        IDAFunction["IDAFunction<br/>extends Function"]
        IDAVariable["IDAVariable<br/>extends Variable"]
    end
    
    subgraph "IDA Pro APIs"
        ida_idp["ida_idp<br/>IDA Python API"]
        ida_seg["Segment APIs<br/>find_segment_containing_ea<br/>is_imported_table_seg"]
        ida_funcs["Function APIs<br/>get_func<br/>func_t"]
        ida_names["Name/Symbol APIs"]
    end
    
    Specification --> IDAProgram
    Function --> IDAFunction
    Variable --> IDAVariable
    
    IDAProgram --> ida_idp
    IDAProgram --> ida_funcs
    IDAProgram --> ida_names
    
    IDAFunction --> ida_funcs
    IDAFunction --> ida_idp
    
    IDAVariable --> ida_seg
    
    style IDAProgram fill:#f9f9f9
    style IDAFunction fill:#f9f9f9
    style IDAVariable fill:#f9f9f9
```

**Sources:** [python/anvill/program.py:31-285](), [python/anvill/function.py:18-126](), [python/anvill/var.py:15-42](), [python/anvill/ida/idavariable.py:16-36]()

## IDAVariable Implementation

The `IDAVariable` class extends the abstract `Variable` base class with IDA-specific metadata and behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `_arch` | `Arch` | Architecture abstraction (inherited) |
| `_address` | `int` | Variable address (inherited) |
| `_type` | `Type` | Variable type (inherited) |
| `_ida_seg` | IDA segment | IDA-specific segment information |

### Segment-Aware Variable Handling

The `visit` method implements special logic for IDA's segment model, particularly for imported symbols:

```python
def visit(self, program, is_definition, add_refs_as_defs, ignore_no_refs):
    seg_ref = [None]
    seg = find_segment_containing_ea(self.address(), seg_ref)
    if seg and is_imported_table_seg(seg):
        DEBUG("Variable at {:x} is in an import table!".format(self.address()))
        is_definition = True
    
    if not is_definition:
        return
    
    memory = program.memory
    # TODO: Memory mapping implementation
```

This logic recognizes when a variable resides in an import table segment and treats it as a definition regardless of the `is_definition` parameter. This reflects IDA's organization of external symbols into dedicated segments.

**Sources:** [python/anvill/ida/idavariable.py:16-36](), [python/anvill/var.py:15-42]()

## IDA Analysis Leveraging

```mermaid
graph LR
    subgraph "IDA Pro Database"
        IDB["IDA Database<br/>.idb/.i64"]
        Funcs["Function Database<br/>func_t structures"]
        Segs["Segment Database<br/>Segment attributes"]
        Names["Name Database<br/>Symbols & Labels"]
        Types["Type Database<br/>Type information"]
        Xrefs["Cross-References<br/>Code & Data refs"]
    end
    
    subgraph "IDA API Layer"
        ida_idp_api["ida_idp<br/>Processor module"]
        ida_segment["ida_segment<br/>Segment queries"]
        ida_funcs_api["ida_funcs<br/>Function queries"]
        ida_name["ida_name<br/>Name queries"]
    end
    
    subgraph "Anvill IDA Classes"
        IDAProgram_impl["IDAProgram"]
        IDAFunction_impl["IDAFunction"]
        IDAVariable_impl["IDAVariable"]
    end
    
    subgraph "Specification Output"
        SpecJSON["Specification JSON<br/>Functions<br/>Variables<br/>Types<br/>Memory"]
    end
    
    IDB --> Funcs
    IDB --> Segs
    IDB --> Names
    IDB --> Types
    IDB --> Xrefs
    
    Funcs --> ida_funcs_api
    Segs --> ida_segment
    Names --> ida_name
    Types --> ida_idp_api
    
    ida_funcs_api --> IDAFunction_impl
    ida_segment --> IDAVariable_impl
    ida_name --> IDAProgram_impl
    ida_idp_api --> IDAProgram_impl
    
    IDAProgram_impl --> SpecJSON
    IDAFunction_impl --> SpecJSON
    IDAVariable_impl --> SpecJSON
```

**Sources:** [python/anvill/__init__.py:12-14](), [python/anvill/ida/idavariable.py:9-10]()

## Specification Generation Workflow

The IDA integration follows the same specification generation pattern as Binary Ninja, implementing the abstract methods defined in the base classes:

```mermaid
flowchart TD
    Start["IDA Pro Session<br/>Binary loaded in IDA"]
    
    Init["Initialize IDAProgram<br/>Create Specification instance"]
    
    IterFuncs["Iterate IDA Functions<br/>ida_funcs APIs"]
    CreateFunc["Create IDAFunction<br/>Extract parameters, returns<br/>calling convention"]
    AddFunc["Add to Specification<br/>add_function_definition()"]
    
    IterVars["Iterate Data Variables<br/>& Import Segments"]
    CreateVar["Create IDAVariable<br/>Extract type, segment info"]
    AddVar["Add to Specification<br/>add_variable_definition()"]
    
    IterSyms["Iterate Symbols<br/>ida_name APIs"]
    AddSyms["Add to Specification<br/>add_symbol()"]
    
    Memory["Extract Memory Bytes<br/>Segment permissions"]
    
    Serialize["Serialize to JSON<br/>proto() method"]
    
    Output["Specification JSON"]
    
    Start --> Init
    Init --> IterFuncs
    IterFuncs --> CreateFunc
    CreateFunc --> AddFunc
    AddFunc --> IterVars
    IterVars --> CreateVar
    CreateVar --> AddVar
    AddVar --> IterSyms
    IterSyms --> AddSyms
    AddSyms --> Memory
    Memory --> Serialize
    Serialize --> Output
```

### Key IDA-Specific Extraction Points

1. **Function Metadata**: IDA's `func_t` structures provide function boundaries, stack frame information, and calling conventions
2. **Type Information**: IDA's type system (accessible via `ida_typeinf`) provides rich type information for function signatures and data structures
3. **Segment Analysis**: IDA's segment model distinguishes code, data, BSS, import tables, and other section types
4. **Cross-References**: IDA's Xref database identifies relationships between functions and data

**Sources:** [python/anvill/program.py:59-286](), [python/anvill/ida/idavariable.py:24-36]()

## Memory and Segment Mapping

The IDA integration must translate IDA's segment model into Anvill's `Memory` abstraction:

| IDA Segment Type | Handling Strategy |
|------------------|-------------------|
| Code Segments | Map as executable memory with instruction bytes |
| Data Segments | Map as readable/writable memory with initialized data |
| BSS Segments | Typically not mapped (uninitialized) |
| Import Tables | Treated as variable definitions (external references) |
| EXTERN Segments | Mapped as external function/variable declarations |

The segment-aware logic in `IDAVariable.visit()` demonstrates this translation:

```python
seg = find_segment_containing_ea(self.address(), seg_ref)
if seg and is_imported_table_seg(seg):
    is_definition = True  # Import table entries are definitions
```

This ensures that symbols in IDA's `.idata` or similar import segments are correctly represented as external definitions in the specification.

**Sources:** [python/anvill/ida/idavariable.py:24-36](), [python/anvill/mem.py:12-38]()

## Integration with Type System

```mermaid
graph TB
    subgraph "IDA Type Information"
        tinfo_t["tinfo_t<br/>IDA type objects"]
        ida_typeinf["ida_typeinf module<br/>Type queries"]
        func_type["Function types<br/>Parameters, returns"]
        struct_type["Structure types<br/>Member layout"]
    end
    
    subgraph "Anvill Type Classes"
        Type["Type (ABC)"]
        IntegerType["IntegerType"]
        PointerType["PointerType"]
        StructureType["StructureType"]
        FunctionType["FunctionType"]
    end
    
    subgraph "IDA Integration Layer"
        IDATypeConverter["Type Conversion Logic<br/>(Not shown in excerpts)"]
    end
    
    subgraph "Specification Output"
        TypeEncoding["Type Encoding Strings<br/>L, *, =N{...}, etc."]
    end
    
    tinfo_t --> ida_typeinf
    ida_typeinf --> IDATypeConverter
    func_type --> IDATypeConverter
    struct_type --> IDATypeConverter
    
    IDATypeConverter --> Type
    Type --> IntegerType
    Type --> PointerType
    Type --> StructureType
    Type --> FunctionType
    
    IntegerType --> TypeEncoding
    PointerType --> TypeEncoding
    StructureType --> TypeEncoding
    FunctionType --> TypeEncoding
```

The IDA integration must convert IDA's `tinfo_t` type objects into Anvill's type hierarchy. While the specific conversion code is not shown in the provided excerpts, the pattern follows the same approach as Binary Ninja: extracting type information from IDA's type system and instantiating appropriate `Type` subclasses.

**Sources:** [python/anvill/type.py:16-598](), [python/anvill/function.py:31-125]()

## Calling Convention Detection

IDA Pro provides calling convention information through its function analysis. The IDA integration extracts this and maps it to Anvill's calling convention enumeration:

| IDA Calling Convention | Anvill CC Constant | Description |
|------------------------|-------------------|-------------|
| `__cdecl` | `X86_CDECL_CC` (0) | C declaration convention (x86) |
| `__stdcall` | `X86_STDCALL_CC` (64) | Standard call (Windows x86) |
| `__thiscall` | `X86_THISCALL_CC` (70) | C++ member function (x86) |
| `__fastcall` | (Various) | Register-based parameter passing |
| System V ABI | `DEFAULT_CC` (varies) | Linux/Unix AMD64 |

The `Function` base class stores this in the `_cc` field, which `IDAFunction` must populate from IDA's analysis results.

**Sources:** [python/anvill/function.py:27-107](), [python/anvill/os.py:14-79]()

## Comparison with Binary Ninja Integration

```mermaid
graph TB
    subgraph "Common Abstractions"
        Specification_base["Specification<br/>Abstract Base"]
        Function_base["Function<br/>Abstract Base"]
        Variable_base["Variable<br/>Abstract Base"]
    end
    
    subgraph "IDA Implementation"
        IDAProgram_cmp["IDAProgram"]
        IDAFunction_cmp["IDAFunction"]
        IDAVariable_cmp["IDAVariable"]
        
        ida_seg_cmp["Segment-based<br/>analysis"]
        ida_xref["Xref database"]
        ida_func_t["func_t structures"]
    end
    
    subgraph "Binary Ninja Implementation"
        BNProgram["BNProgram"]
        BNFunction["BNFunction"]
        BNVariable["BNVariable"]
        
        bn_mlil["MLIL/LLIL<br/>Intermediate Representations"]
        bn_seg["Section-based<br/>analysis"]
        bn_func["Function objects"]
    end
    
    Specification_base --> IDAProgram_cmp
    Specification_base --> BNProgram
    Function_base --> IDAFunction_cmp
    Function_base --> BNFunction
    Variable_base --> IDAVariable_cmp
    Variable_base --> BNVariable
    
    IDAProgram_cmp --> ida_seg_cmp
    IDAFunction_cmp --> ida_func_t
    IDAFunction_cmp --> ida_xref
    
    BNProgram --> bn_seg
    BNFunction --> bn_mlil
    BNFunction --> bn_func
```

### Key Differences

| Aspect | IDA Pro | Binary Ninja |
|--------|---------|--------------|
| **Priority** | First choice in import order | Fallback if IDA unavailable |
| **API Style** | C-style functions (`ida_funcs`, `ida_segment`) | Object-oriented (`bn.Function`, `bn.BinaryView`) |
| **Intermediate Representation** | Uses native IDA representations | Leverages MLIL/LLIL for higher-level analysis |
| **Segment Model** | Rich segment typing (imports, EXTERN, etc.) | Section-based with attributes |
| **Type System** | `tinfo_t` objects with extensive type library | Native type objects with integration |
| **Variable Handling** | Explicit import table detection | Unified data variable handling |

**Sources:** [python/anvill/__init__.py:12-21](), [python/anvill/ida/idavariable.py:24-36](), [python/anvill/binja/bnvariable.py:16-66]()

## Example IDA Integration Usage

When running Anvill within IDA Pro (e.g., via IDA's script interpreter or as a plugin), the typical usage pattern would be:

1. Load binary in IDA Pro and let IDA complete its automatic analysis
2. Execute Anvill script that imports `anvill` (loads IDA integration automatically)
3. Create `IDAProgram` instance from current IDA database
4. Iterate through IDA functions and add them to the specification
5. Iterate through IDA data variables and symbols
6. Serialize specification to JSON

This workflow contrasts with the standalone Binary Ninja approach shown in [python/anvill/__main__.py:27-177](), which opens binaries directly. With IDA, the integration assumes an existing IDA session with completed analysis.

**Sources:** [python/anvill/__init__.py:12-21](), [python/anvill/__main__.py:27-177]()

## Future Extensions

The IDA integration shown in the provided code excerpts is minimal, with TODO comments indicating incomplete implementation:

```python
def visit(self, program, is_definition, add_refs_as_defs, ignore_no_refs):
    # ... segment checking logic ...
    memory = program.memory
    # TODO
```

Potential enhancements to the IDA integration include:

1. **Complete Memory Mapping**: Full implementation of byte-by-byte memory extraction from IDA segments
2. **Decompiler Integration**: Leverage IDA's Hex-Rays decompiler for higher-level type recovery
3. **Microcode Support**: Use IDA's microcode representation for more accurate type and control flow inference
4. **Plugin Architecture**: Develop as a proper IDA plugin with UI integration
5. **Incremental Specification**: Support updating specifications as IDA analysis progresses

**Sources:** [python/anvill/ida/idavariable.py:33-36]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/exc.py](python/anvill/exc.py)

</details>



## Purpose and Scope

This document describes the custom exception hierarchy used throughout Anvill's Python frontend. The exception system provides structured error reporting during specification generation, type extraction, architecture detection, and entity validation. These exceptions enable precise error handling when integrating with binary analysis platforms like Binary Ninja and IDA Pro.

For information about the Python frontend's type system, see [Type System](#5.1). For architecture abstractions, see [Architecture Abstractions](#5.2). For function and variable representation, see [Function and Variable Representation](#5.3).

## Exception Hierarchy

The exception system is organized as a single-level hierarchy with all custom exceptions inheriting from a common base class `AnvillException`, which itself inherits from Python's standard `Exception`.

```mermaid
graph TD
    Exception["Exception<br/>(Python Built-in)"]
    AnvillException["AnvillException<br/>python/anvill/exc.py:9"]
    
    UnhandledArchitectureType["UnhandledArchitectureType<br/>python/anvill/exc.py:13"]
    UnhandledTypeException["UnhandledTypeException<br/>python/anvill/exc.py:17<br/>Stores: type attribute"]
    UnhandledOSException["UnhandledOSException<br/>python/anvill/exc.py:23"]
    InvalidFunctionException["InvalidFunctionException<br/>python/anvill/exc.py:27"]
    InvalidParameterException["InvalidParameterException<br/>python/anvill/exc.py:31"]
    InvalidVariableException["InvalidVariableException<br/>python/anvill/exc.py:35"]
    InvalidLocationException["InvalidLocationException<br/>python/anvill/exc.py:39"]
    ParseException["ParseException<br/>python/anvill/exc.py:43"]
    
    Exception --> AnvillException
    AnvillException --> UnhandledArchitectureType
    AnvillException --> UnhandledTypeException
    AnvillException --> UnhandledOSException
    AnvillException --> InvalidFunctionException
    AnvillException --> InvalidParameterException
    AnvillException --> InvalidVariableException
    AnvillException --> InvalidLocationException
    AnvillException --> ParseException
```

**Sources:** [python/anvill/exc.py:1-45]()

## Base Exception Class

The `AnvillException` class serves as the root of all Anvill-specific exceptions. This allows client code to catch all Anvill errors with a single exception handler while still permitting fine-grained handling of specific error conditions.

| Exception Class | Line Number | Constructor Signature | Purpose |
|----------------|-------------|----------------------|---------|
| `AnvillException` | 9-10 | `__init__(self, *args, **kwargs)` | Base class for all Anvill exceptions |

The base class uses the default `Exception` constructor and does not add any custom attributes or behavior.

**Sources:** [python/anvill/exc.py:9-10]()

## Architecture and Operating System Exceptions

These exceptions are raised when Anvill encounters architecture or operating system configurations that it does not support or cannot handle during specification generation.

### UnhandledArchitectureType

Raised when the architecture detected from the binary is not supported by Anvill's architecture abstraction layer. This typically occurs when attempting to create an `Arch` instance for an unsupported architecture.

**Declaration:** [python/anvill/exc.py:13-14]()

**Usage Context:** Architecture factory methods in `python/anvill/arch.py` when `get_arch()` encounters an unknown architecture name.

### UnhandledOSException

Raised when the operating system detected from the binary is not supported by Anvill's architecture-specific implementations. Since Anvill supports architecture-OS combinations (e.g., `X86_64_SysV` for Linux, `X86_64_Windows` for Windows), this exception indicates a missing OS implementation for a given architecture.

**Declaration:** [python/anvill/exc.py:23-24]()

**Usage Context:** Operating system detection and validation in architecture modules.

**Sources:** [python/anvill/exc.py:13-14](), [python/anvill/exc.py:23-24]()

## Type System Exceptions

### UnhandledTypeException

This exception is raised when the type extraction or parsing system encounters a type construct that cannot be represented in Anvill's type system. Unlike other exceptions in the hierarchy, `UnhandledTypeException` provides enhanced functionality by storing the problematic type object.

**Declaration:** [python/anvill/exc.py:17-20]()

**Constructor:**
```python
def __init__(self, msg, ty=None):
    super(UnhandledTypeException, self).__init__(msg)
    self.type = ty
```

**Attributes:**
- `type`: The type object that could not be handled (optional)

**Usage Context:**
- Extracting types from Binary Ninja's type system
- Extracting types from IDA Pro's type system  
- Converting platform-specific types to Anvill's canonical type representation
- Parsing type encoding strings during deserialization

The `type` attribute allows error handlers to inspect the problematic type for debugging or fallback strategies.

**Sources:** [python/anvill/exc.py:17-20]()

## Entity Validation Exceptions

These exceptions are raised during validation of functions, variables, parameters, and locations when constructing or manipulating specification entities.

### Exception Summary Table

| Exception | Line | Raised When |
|-----------|------|-------------|
| `InvalidFunctionException` | 27-28 | Function entity has invalid attributes (missing return type, invalid calling convention, etc.) |
| `InvalidParameterException` | 31-32 | Function parameter has invalid type or location specification |
| `InvalidVariableException` | 35-36 | Global or local variable has invalid type or address |
| `InvalidLocationException` | 39-40 | Memory or register location specification is malformed |

### InvalidFunctionException

Raised when a `Function` object fails validation. Common scenarios include:
- Missing or invalid return type
- Invalid calling convention specification
- Inconsistent parameter list
- Address conflicts

**Declaration:** [python/anvill/exc.py:27-28]()

**Usage Context:** Validation methods in `python/anvill/function.py` and platform-specific function implementations.

### InvalidParameterException

Raised when a function parameter's specification is invalid. This can occur during:
- Parameter type extraction
- Parameter location (register or stack) specification
- Calling convention analysis

**Declaration:** [python/anvill/exc.py:31-32]()

**Usage Context:** Parameter construction in `Function` subclasses and `Location` parsing.

### InvalidVariableException

Raised when a `Variable` object fails validation. Common scenarios include:
- Missing or invalid variable type
- Invalid memory address
- Conflicting variable declarations

**Declaration:** [python/anvill/exc.py:35-36]()

**Usage Context:** Validation methods in `python/anvill/variable.py` and platform-specific variable implementations.

### InvalidLocationException

Raised when a `Location` object (representing register or memory locations) has an invalid specification. This includes:
- Unknown register names
- Invalid memory expressions
- Type-location size mismatches

**Declaration:** [python/anvill/exc.py:39-40]()

**Usage Context:** `Location` class construction and serialization in `python/anvill/loc.py`.

**Sources:** [python/anvill/exc.py:27-28](), [python/anvill/exc.py:31-32](), [python/anvill/exc.py:35-36](), [python/anvill/exc.py:39-40]()

## Parse Exceptions

### ParseException

Raised when parsing operations fail, typically during deserialization of specification JSON/Protobuf or when parsing type encoding strings.

**Declaration:** [python/anvill/exc.py:43-44]()

**Usage Context:**
- JSON/Protobuf specification deserialization
- Type encoding string parsing
- Configuration file parsing

**Sources:** [python/anvill/exc.py:43-44]()

## Exception Flow in Specification Pipeline

The following diagram illustrates where different exception types are raised during the specification generation pipeline:

```mermaid
flowchart TD
    Binary["Binary Input<br/>ELF/PE/Mach-O"]
    
    subgraph "Platform Analysis"
        BN["Binary Ninja"]
        IDA["IDA Pro"]
    end
    
    subgraph "Architecture Detection"
        ArchFactory["Arch.get_arch()<br/>python/anvill/arch.py"]
        OSDetect["OS Detection"]
        UnhandledArchEx["⚠ UnhandledArchitectureType"]
        UnhandledOSEx["⚠ UnhandledOSException"]
        ArchFactory --> UnhandledArchEx
        OSDetect --> UnhandledOSEx
    end
    
    subgraph "Type Extraction"
        TypeExtract["Type Extraction<br/>platform → anvill.Type"]
        TypeParse["Type Encoding Parser"]
        UnhandledTypeEx["⚠ UnhandledTypeException<br/>stores type attribute"]
        TypeExtract --> UnhandledTypeEx
        TypeParse --> UnhandledTypeEx
    end
    
    subgraph "Function Processing"
        FuncExtract["Function Extraction<br/>BNFunction/IDAFunction"]
        FuncValidate["Function Validation"]
        ParamExtract["Parameter Processing"]
        LocParse["Location Parsing"]
        
        InvalidFuncEx["⚠ InvalidFunctionException"]
        InvalidParamEx["⚠ InvalidParameterException"]
        InvalidLocEx["⚠ InvalidLocationException"]
        
        FuncValidate --> InvalidFuncEx
        ParamExtract --> InvalidParamEx
        LocParse --> InvalidLocEx
    end
    
    subgraph "Variable Processing"
        VarExtract["Variable Extraction<br/>BNVariable/IDAVariable"]
        VarValidate["Variable Validation"]
        
        InvalidVarEx["⚠ InvalidVariableException"]
        VarValidate --> InvalidVarEx
    end
    
    subgraph "Specification Assembly"
        SpecBuild["Specification.proto()"]
        SpecParse["JSON/Protobuf Parsing"]
        
        ParseEx["⚠ ParseException"]
        SpecParse --> ParseEx
    end
    
    Binary --> BN
    Binary --> IDA
    
    BN --> ArchFactory
    IDA --> ArchFactory
    ArchFactory --> OSDetect
    
    BN --> TypeExtract
    IDA --> TypeExtract
    TypeExtract --> TypeParse
    
    BN --> FuncExtract
    IDA --> FuncExtract
    FuncExtract --> FuncValidate
    FuncExtract --> ParamExtract
    ParamExtract --> LocParse
    
    BN --> VarExtract
    IDA --> VarExtract
    VarExtract --> VarValidate
    
    FuncValidate --> SpecBuild
    VarValidate --> SpecBuild
    SpecBuild --> SpecParse
    
    SpecParse --> Output["Specification JSON"]
```

**Sources:** [python/anvill/exc.py:1-45]()

## Usage Patterns and Best Practices

### Catching Exceptions

Client code can catch all Anvill exceptions using the base class:

```python
try:
    spec = generate_specification(binary)
except AnvillException as e:
    # Handle any Anvill-specific error
    log_error(f"Specification generation failed: {e}")
```

For fine-grained error handling, catch specific exception types:

```python
try:
    arch = Arch.get_arch(arch_name, os_name)
except UnhandledArchitectureType:
    # Fall back to generic architecture
    arch = get_default_arch()
except UnhandledOSException:
    # Use default OS conventions
    arch = get_arch_with_default_os(arch_name)
```

### Accessing Type Information

When catching `UnhandledTypeException`, the `type` attribute provides access to the problematic type object:

```python
try:
    anvill_type = extract_type(binja_type)
except UnhandledTypeException as e:
    # Log detailed information about the problematic type
    log_warning(f"Could not handle type: {e}")
    if e.type is not None:
        log_debug(f"Problematic type object: {repr(e.type)}")
    # Use a fallback type
    anvill_type = get_default_type()
```

### Error Propagation

The exception hierarchy enables error propagation through multiple layers:

```python
# Low-level function
def parse_location(loc_str: str) -> Location:
    if not is_valid_location(loc_str):
        raise InvalidLocationException(f"Invalid location: {loc_str}")
    return Location(loc_str)

# Mid-level function
def extract_parameter(param_info) -> Parameter:
    try:
        loc = parse_location(param_info.location)
    except InvalidLocationException:
        # Add context and re-raise
        raise InvalidParameterException(
            f"Parameter {param_info.name} has invalid location"
        )
    return Parameter(loc, param_info.type)

# High-level function
def extract_function(func_info) -> Function:
    try:
        params = [extract_parameter(p) for p in func_info.params]
    except InvalidParameterException:
        # Add function context and re-raise
        raise InvalidFunctionException(
            f"Function {func_info.name} has invalid parameters"
        )
    return Function(func_info.name, params)
```

**Sources:** [python/anvill/exc.py:1-45]()

## Exception Design Rationale

The flat exception hierarchy design (all exceptions inheriting directly from `AnvillException`) provides several benefits:

1. **Simplicity**: No complex exception hierarchies to understand
2. **Catch-all capability**: Single base class for catching all Anvill errors
3. **Explicit semantics**: Each exception type has a clear, specific meaning
4. **Easy extension**: New exception types can be added without restructuring

The single enhanced exception (`UnhandledTypeException` with its `type` attribute) demonstrates how specific exceptions can provide additional diagnostic information when needed.

**Sources:** [python/anvill/exc.py:1-45]()

---

# Page: C++ Backend

# C++ Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



The C++ backend is the core decompilation engine that parses JSON/Protobuf specifications, lifts binary code to LLVM IR, and applies optimization transformations. It consumes specifications generated by the Python frontend ([Python Frontend](#5)) and produces optimized LLVM bitcode.

For information about:
- The Python frontend that generates specifications, see [Python Frontend](#5)
- The specification format itself, see [Specification Format](#4.2)
- The optimization pipeline details, see [Optimization Pipeline](#4.4)

## Architecture Overview

The C++ backend follows a clean separation of concerns with three primary subsystems:

**Specification Parsing**: The `Specification` class parses JSON/Protobuf documents into internal data structures (`FunctionDecl`, `VariableDecl`, memory maps, control flow overrides).

**Provider Architecture**: Abstract interfaces (`TypeProvider`, `MemoryProvider`, `ControlFlowProvider`) decouple data sources from lifting logic, allowing the lifters to query information without knowing the underlying source ([Provider System](#6.1)).

**Lifting Engine**: The `EntityLifter` orchestrates `FunctionLifter` and `ValueLifter` to convert specifications into LLVM IR, handling instruction semantics, control flow, and data initialization ([Lifting System](#6.2)).

Sources: [lib/Specification.cpp:1-496](), [include/anvill/Providers.h:1-368](), [include/anvill/Lifters.h:1-368](), [bin/Decompile/Main.cpp:1-277]()

## Component Interaction Flow

```mermaid
graph TB
    subgraph "Input Layer"
        SPEC_JSON["Protobuf/JSON<br/>Specification"]
    end
    
    subgraph "Parsing Layer"
        SPEC_CLASS["Specification"]
        SPEC_IMPL["SpecificationImpl"]
        DECODE["DecodeFromPB()"]
        
        SPEC_JSON --> DECODE
        DECODE --> SPEC_CLASS
        SPEC_CLASS --> SPEC_IMPL
    end
    
    subgraph "Data Structures"
        FUNC_DECL["std::vector&lt;FunctionDecl&gt;<br/>functions"]
        VAR_DECL["std::vector&lt;VariableDecl&gt;<br/>variables"]
        MEM_MAP["std::map&lt;address, byte&gt;<br/>memory"]
        CF_OVERRIDES["std::unordered_map&lt;addr, CF&gt;<br/>control_flow_overrides"]
        
        SPEC_IMPL --> FUNC_DECL
        SPEC_IMPL --> VAR_DECL
        SPEC_IMPL --> MEM_MAP
        SPEC_IMPL --> CF_OVERRIDES
    end
    
    subgraph "Provider Layer"
        SPEC_TP["SpecificationTypeProvider"]
        SPEC_MP["SpecificationMemoryProvider"]
        SPEC_CFP["SpecificationControlFlowProvider"]
        
        SPEC_IMPL -.-> SPEC_TP
        SPEC_IMPL -.-> SPEC_MP
        SPEC_IMPL -.-> SPEC_CFP
    end
    
    subgraph "Lifting Configuration"
        LIFTER_OPTS["LifterOptions"]
        
        SPEC_TP --> LIFTER_OPTS
        SPEC_MP --> LIFTER_OPTS
        SPEC_CFP --> LIFTER_OPTS
    end
    
    subgraph "Lifting Engine"
        ENTITY_LIFTER["EntityLifter"]
        FUNC_LIFTER["FunctionLifter"]
        VALUE_LIFTER["ValueLifter"]
        
        LIFTER_OPTS --> ENTITY_LIFTER
        ENTITY_LIFTER --> FUNC_LIFTER
        ENTITY_LIFTER --> VALUE_LIFTER
    end
    
    subgraph "Output"
        LLVM_FUNC["llvm::Function*"]
        LLVM_GVAR["llvm::GlobalVariable*"]
        
        FUNC_LIFTER --> LLVM_FUNC
        VALUE_LIFTER --> LLVM_GVAR
    end
```

Sources: [lib/Specification.cpp:318-344](), [lib/Providers/TypeProvider.cpp:101-141](), [bin/Decompile/Main.cpp:107-176]()

## Specification Parser

The `Specification` class provides the main API for parsing and accessing specification data. The static method `Specification::DecodeFromPB()` parses Protobuf binary strings or input streams.

```mermaid
graph LR
    subgraph "Public API"
        DECODE_PB["Specification::DecodeFromPB()"]
        ARCH["Arch()"]
        FUNC_AT["FunctionAt()"]
        VAR_AT["VariableAt()"]
        FOR_EACH["ForEachFunction()<br/>ForEachVariable()"]
    end
    
    subgraph "Internal Implementation"
        SPEC_IMPL["SpecificationImpl"]
        PARSE["ParseSpecification()"]
        PROTO_TRANS["ProtobufTranslator"]
    end
    
    subgraph "Data Storage"
        ADDR_TO_FUNC["address_to_function"]
        ADDR_TO_VAR["address_to_var"]
        FUNCTIONS["functions vector"]
        VARIABLES["variables vector"]
        MEMORY["memory map"]
        CF_MAP["control_flow_overrides"]
    end
    
    DECODE_PB --> SPEC_IMPL
    SPEC_IMPL --> PARSE
    PARSE --> PROTO_TRANS
    PROTO_TRANS --> ADDR_TO_FUNC
    PROTO_TRANS --> ADDR_TO_VAR
    PROTO_TRANS --> FUNCTIONS
    PROTO_TRANS --> VARIABLES
    PROTO_TRANS --> MEMORY
    PROTO_TRANS --> CF_MAP
    
    FUNC_AT -.query.-> ADDR_TO_FUNC
    VAR_AT -.query.-> ADDR_TO_VAR
    FOR_EACH -.iterate.-> FUNCTIONS
    FOR_EACH -.iterate.-> VARIABLES
```

The parser populates several key data structures in `SpecificationImpl`:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `functions` | `std::vector<FunctionDeclPtr>` | Sorted list of function declarations |
| `variables` | `std::vector<VariableDeclPtr>` | Sorted list of global variable declarations |
| `address_to_function` | `std::unordered_map<uint64_t, FunctionDecl*>` | Fast lookup of functions by address |
| `address_to_var` | `std::unordered_map<uint64_t, VariableDecl*>` | Fast lookup of variables by address |
| `memory` | `std::map<uint64_t, pair<byte, permissions>>` | Byte-level memory map |
| `control_flow_overrides` | `std::unordered_map<uint64_t, CF>` | Control flow override instructions |
| `loc_to_call_site` | `std::map<pair<func_addr, inst_addr>, CallSiteDecl*>` | Call-site specific type information |

Sources: [lib/Specification.cpp:40-241](), [lib/Specification.h:1-91](), [include/anvill/Specification.h:1-177]()

## Lifter Initialization

The typical initialization sequence follows this pattern (as seen in `bin/Decompile/Main.cpp`):

```mermaid
sequenceDiagram
    participant Main
    participant Spec as Specification
    participant Providers
    participant LifterOpts as LifterOptions
    participant EntityLifter
    
    Main->>Spec: DecodeFromPB(context, protobuf)
    Spec-->>Main: Specification object
    
    Main->>Providers: new SpecificationTypeProvider(spec)
    Main->>Providers: new SpecificationMemoryProvider(spec)
    Main->>Providers: new SpecificationControlFlowProvider(spec)
    
    Main->>LifterOpts: LifterOptions(arch, module, providers...)
    Note over LifterOpts: Configure metadata names,<br/>stack frame options
    
    Main->>EntityLifter: EntityLifter(options)
    
    loop For each function/variable
        Main->>EntityLifter: LiftEntity(decl)
        EntityLifter-->>Main: llvm::Function* or llvm::Constant*
    end
```

Sources: [bin/Decompile/Main.cpp:107-238]()

## Entity Lifter

The `EntityLifter` class provides the high-level interface for lifting both functions and variables. It maintains a shared implementation (`EntityLifterImpl`) that coordinates between `FunctionLifter` and `ValueLifter`.

```mermaid
graph TB
    subgraph "Public Interface"
        ENTITY_LIFTER["EntityLifter"]
        LIFT_FUNC["LiftEntity(FunctionDecl)"]
        LIFT_VAR["LiftEntity(VariableDecl)"]
        DECL_FUNC["DeclareEntity(FunctionDecl)"]
        DECL_VAR["DeclareEntity(VariableDecl)"]
    end
    
    subgraph "Shared Implementation"
        ENTITY_IMPL["EntityLifterImpl"]
        FUNC_LIFTER["FunctionLifter"]
        VALUE_LIFTER_IMPL["ValueLifterImpl"]
        DATA_LIFTER["DataLifter"]
    end
    
    subgraph "Coordination"
        ENTITY_MAP["entity_to_address"]
        ADDR_MAP["address_to_entity"]
        XREF_RESOLVER["CrossReferenceResolver"]
    end
    
    ENTITY_LIFTER --> ENTITY_IMPL
    LIFT_FUNC --> FUNC_LIFTER
    LIFT_VAR --> DATA_LIFTER
    DECL_FUNC --> FUNC_LIFTER
    DECL_VAR --> DATA_LIFTER
    
    FUNC_LIFTER --> ENTITY_MAP
    DATA_LIFTER --> ENTITY_MAP
    FUNC_LIFTER --> ADDR_MAP
    DATA_LIFTER --> ADDR_MAP
    
    VALUE_LIFTER_IMPL -.uses.-> XREF_RESOLVER
    XREF_RESOLVER -.queries.-> ENTITY_MAP
    XREF_RESOLVER -.queries.-> ADDR_MAP
```

The `EntityLifter` maintains bidirectional mappings between addresses and lifted entities, enabling:
- Forward resolution: given an address, find the corresponding `llvm::Constant*` or `llvm::Function*`
- Reverse resolution: given an LLVM entity, find its original binary address
- Cross-reference resolution: identify when constant expressions reference other entities

Sources: [include/anvill/Lifters.h:291-342]()

## Function Lifter Core

The `FunctionLifter` class orchestrates instruction-level lifting through a work-list algorithm:

```mermaid
graph TB
    subgraph "Entry Point"
        LIFT_FUNC["LiftFunction(FunctionDecl)"]
        DECLARE_FUNC["DeclareFunction(FunctionDecl)"]
    end
    
    subgraph "Function Setup"
        GET_OR_DECL["GetOrDeclareFunction()"]
        NATIVE_FUNC["native_func<br/>(high-level signature)"]
        LIFTED_FUNC["lifted_func<br/>(Remill 3-arg form)"]
        ALLOC_STATE["AllocateAndInitializeStateStructure()"]
    end
    
    subgraph "Work List Processing"
        VISIT_INSTS["VisitInstructions()"]
        DECODE["DecodeInstructionInto()"]
        VISIT_INST["VisitInstruction()"]
        
        VISIT_NORMAL["VisitNormal()"]
        VISIT_JUMP["VisitDirectJump()"]
        VISIT_IJUMP["VisitIndirectJump()"]
        VISIT_CALL["VisitDirectFunctionCall()"]
        VISIT_ICALL["VisitIndirectFunctionCall()"]
        VISIT_RET["VisitFunctionReturn()"]
    end
    
    subgraph "Work List Data"
        EDGE_WORK["edge_work_list<br/>set&lt;tuple&lt;to, from&gt;&gt;"]
        EDGE_TO_BLOCK["edge_to_dest_block<br/>map&lt;edge, BasicBlock*&gt;"]
        DECODE_CTXS["decoding_contexts<br/>map&lt;edge, Context&gt;"]
    end
    
    LIFT_FUNC --> GET_OR_DECL
    GET_OR_DECL --> NATIVE_FUNC
    GET_OR_DECL --> LIFTED_FUNC
    LIFTED_FUNC --> ALLOC_STATE
    ALLOC_STATE --> VISIT_INSTS
    
    VISIT_INSTS --> EDGE_WORK
    EDGE_WORK --> DECODE
    DECODE --> VISIT_INST
    
    VISIT_INST --> VISIT_NORMAL
    VISIT_INST --> VISIT_JUMP
    VISIT_INST --> VISIT_IJUMP
    VISIT_INST --> VISIT_CALL
    VISIT_INST --> VISIT_ICALL
    VISIT_INST --> VISIT_RET
    
    VISIT_NORMAL -.creates edges.-> EDGE_WORK
    VISIT_JUMP -.creates edges.-> EDGE_WORK
    VISIT_CALL -.creates edges.-> EDGE_WORK
    
    EDGE_TO_BLOCK -.stores.-> VISIT_INST
    DECODE_CTXS -.provides context.-> DECODE
```

Sources: [lib/Lifters/FunctionLifter.cpp:1-1429](), [lib/Lifters/FunctionLifter.h:1-476]()

## Control Flow Handling

The `FunctionLifter` implements visitors for different instruction categories. Each visitor method consults the `ControlFlowProvider` to handle overrides:

| Visitor Method | Instruction Category | Default Behavior | Override Handling |
|----------------|---------------------|------------------|-------------------|
| `VisitNormal()` | Sequential instructions | Branch to `inst.next_pc` | Check for `Misc` override with `stop` flag |
| `VisitDirectJump()` | Direct jumps | Branch to `inst.branch_taken_pc` | May redirect to `Call` or alternative target |
| `VisitIndirectJump()` | Indirect jumps | Tail-call `__remill_jump` | May use `Jump` with target list for switch tables |
| `VisitDirectFunctionCall()` | Direct calls | Call target, continue at return addr | Uses `Call` override for target resolution |
| `VisitIndirectFunctionCall()` | Indirect calls | Call `__remill_function_call` | Uses `Call` override and type provider |
| `VisitFunctionReturn()` | Returns | Tail-call `__remill_function_return` | May be used for indirect jumps |

Sources: [lib/Lifters/FunctionLifter.cpp:283-581]()

## Switch Table Handling

When the `ControlFlowProvider` returns a `Jump` override with multiple targets, the lifter generates an `llvm::SwitchInst`:

```mermaid
graph TB
    subgraph "Switch Detection"
        INDIRECT_JUMP["Indirect jump instruction"]
        QUERY_CFP["control_flow_provider<br/>.GetControlFlowOverride()"]
        JUMP_SPEC["Jump with targets vector"]
    end
    
    subgraph "Anvill Switch Intrinsic"
        LOAD_PC["Load PC from state"]
        CALL_SWITCH["call @__anvill_switch_complete<br/>(pc, target0, target1, ...)<br/>returns index"]
    end
    
    subgraph "LLVM Switch Generation"
        SWITCH_INST["llvm::SwitchInst"]
        CASE_0["case 0: goto block_target0"]
        CASE_1["case 1: goto block_target1"]
        CASE_N["case N: goto block_targetN"]
        DEFAULT["default: unreachable"]
    end
    
    INDIRECT_JUMP --> QUERY_CFP
    QUERY_CFP --> JUMP_SPEC
    JUMP_SPEC --> LOAD_PC
    LOAD_PC --> CALL_SWITCH
    CALL_SWITCH --> SWITCH_INST
    SWITCH_INST --> CASE_0
    SWITCH_INST --> CASE_1
    SWITCH_INST --> CASE_N
    SWITCH_INST --> DEFAULT
```

The `__anvill_switch_complete` intrinsic is defined by `GetAnvillSwitchFunc()` and serves as a marker for optimization passes. It takes the computed jump target and all possible targets, returning an index for the switch statement.

Sources: [lib/Lifters/FunctionLifter.cpp:390-481]()

## Value Lifter

The `ValueLifter` class interprets raw bytes as typed LLVM constants, recursively handling structured types:

```mermaid
graph TB
    subgraph "Public Interface"
        VALUE_LIFTER["ValueLifter"]
        LIFT_DATA["Lift(data, type)"]
        LIFT_PTR["Lift(address, type, addrspace)"]
    end
    
    subgraph "Implementation"
        VALUE_IMPL["ValueLifterImpl"]
        LIFT_IMPL["Lift(data, type, entity_lifter, loc_ea)"]
        GET_PTR["GetPointer(ea, type, entity_lifter, loc_ea, as)"]
        TRY_GET_PTR["TryGetPointerForAddress()"]
    end
    
    subgraph "Type Handling"
        INTEGER["IntegerTyID<br/>ConsumeBytesAsInt()"]
        POINTER["PointerTyID<br/>GetPointer() recursively"]
        STRUCT["StructTyID<br/>Iterate elements"]
        ARRAY["ArrayTyID<br/>Iterate elements"]
        VECTOR["FixedVectorTyID<br/>Iterate elements"]
        FLOAT["Float/DoubleTyID<br/>bitsToFloat/Double()"]
    end
    
    subgraph "Pointer Resolution"
        FIND_ENTITY["ForEachEntityAtAddress()"]
        GET_FUNC_PTR["GetFunctionPointer()"]
        GET_VAR_PTR["GetVarPointer()"]
        CREATE_ON_DEMAND["Create FunctionDecl on-demand"]
    end
    
    VALUE_LIFTER --> VALUE_IMPL
    LIFT_DATA --> LIFT_IMPL
    LIFT_PTR --> GET_PTR
    
    LIFT_IMPL --> INTEGER
    LIFT_IMPL --> POINTER
    LIFT_IMPL --> STRUCT
    LIFT_IMPL --> ARRAY
    LIFT_IMPL --> VECTOR
    LIFT_IMPL --> FLOAT
    
    POINTER --> GET_PTR
    GET_PTR --> TRY_GET_PTR
    TRY_GET_PTR --> FIND_ENTITY
    TRY_GET_PTR --> GET_FUNC_PTR
    TRY_GET_PTR --> GET_VAR_PTR
    TRY_GET_PTR --> CREATE_ON_DEMAND
```

The recursive lifting process handles:
- **Integers**: Consumed from byte stream, respecting endianness via `ConsumeBytesAsInt()`
- **Pointers**: Resolved to existing entities or created on-demand via `TryGetPointerForAddress()`
- **Structures**: Decomposed using `DataLayout::getStructLayout()` to get element offsets
- **Arrays/Vectors**: Element-wise iteration with computed offsets
- **Floats**: Bit-pattern conversion using `APInt::bitsToFloat()`

Sources: [lib/Lifters/ValueLifter.cpp:1-395](), [lib/Lifters/ValueLifter.h:1-95]()

## Calling Convention Integration

When a `FunctionLifter` encounters a call instruction, it queries the `TypeProvider` for a `CallableDecl`. The `CallableDecl::CallFromLiftedBlock()` method marshals parameters from the lifted state structure into the native function signature:

```mermaid
graph TB
    subgraph "Call Site Processing"
        ENCOUNTER_CALL["Encounter call instruction"]
        CALL_FUNC["CallFunction(inst, block, target_pc)"]
        QUERY_TP["type_provider<br/>.TryGetCalledFunctionType()"]
        GET_DECL["Obtain CallableDecl"]
    end
    
    subgraph "Marshalling"
        CALL_FROM_LIFTED["CallableDecl<br/>.CallFromLiftedBlock()"]
        LOAD_PARAMS["LoadLiftedValue()<br/>for each param"]
        LOAD_RET_ADDR["LoadLiftedValue()<br/>for return_address"]
        CREATE_CALL["ir.CreateCall(func, params)"]
        STORE_RETS["StoreNativeValue()<br/>for each return"]
    end
    
    subgraph "State Management"
        STATE_PTR["state_ptr (alloca State)"]
        MEM_PTR["mem_ptr (Memory*)"]
        SP_UPDATE["Update stack pointer"]
        PC_UPDATE["Update program counter"]
    end
    
    ENCOUNTER_CALL --> CALL_FUNC
    CALL_FUNC --> QUERY_TP
    QUERY_TP --> GET_DECL
    GET_DECL --> CALL_FROM_LIFTED
    
    CALL_FROM_LIFTED --> LOAD_PARAMS
    CALL_FROM_LIFTED --> LOAD_RET_ADDR
    LOAD_PARAMS --> CREATE_CALL
    LOAD_RET_ADDR --> CREATE_CALL
    CREATE_CALL --> STORE_RETS
    
    LOAD_PARAMS -.reads from.-> STATE_PTR
    LOAD_PARAMS -.uses.-> MEM_PTR
    STORE_RETS -.writes to.-> STATE_PTR
    STORE_RETS -.updates.-> MEM_PTR
    STORE_RETS --> SP_UPDATE
    STORE_RETS --> PC_UPDATE
```

For details on how `CallableDecl` is constructed from ABI rules, see [Calling Convention System](#6.3).

Sources: [lib/Lifters/FunctionLifter.cpp:592-679](), [lib/Declarations.cpp:98-193]()

## Post-Lifting Transformations

After lifting completes, the `EntityLifter` can trigger several transformations:

1. **Recursive Inlining**: The `RecursivelyInlineLiftedFunctionIntoNativeFunction()` method flattens the three-argument Remill form into the native high-level signature by inlining all semantics functions.

2. **Variable Name Clearing**: The `ClearVariableNames()` helper removes auto-generated names from LLVM values to reduce clutter.

3. **Cross-Reference Resolution**: The `ConvertAddressesToEntityUses` pass ([documented in 7.2](#7.2)) identifies constant expressions related to `__anvill_pc` and replaces them with direct references to lifted entities.

Sources: [lib/Lifters/FunctionLifter.cpp:52-61](), [lib/Passes/ConvertAddressesToEntityUses.cpp:1-186]()

## Key Data Flow Summary

The typical data flow through the C++ backend:

```mermaid
graph LR
    A["JSON/Protobuf"] --> B["Specification::DecodeFromPB()"]
    B --> C["SpecificationImpl<br/>data structures"]
    C --> D["Provider instances"]
    D --> E["LifterOptions"]
    E --> F["EntityLifter"]
    F --> G["FunctionLifter<br/>ValueLifter"]
    G --> H["LLVM IR in Module"]
    H --> I["OptimizeModule()"]
    I --> J["Optimized Bitcode"]
```

Each component maintains strict boundaries:
- **Specification**: Parses and stores structured data
- **Providers**: Abstract queries over specification data
- **Lifters**: Generate LLVM IR using provider queries
- **Optimizers**: Transform IR to improve readability and correctness

Sources: [bin/Decompile/Main.cpp:79-276]()

## Configuration Options

The `LifterOptions` class centralizes configuration for the lifting process:

| Option | Type | Purpose |
|--------|------|---------|
| `arch` | `const remill::Arch*` | Target architecture |
| `module` | `llvm::Module*` | Destination module for lifted code |
| `type_provider` | `const TypeProvider&` | Source of type information |
| `control_flow_provider` | `const ControlFlowProvider&` | Source of control flow overrides |
| `memory_provider` | `const MemoryProvider&` | Source of memory bytes |
| `state_struct_init_procedure` | enum | How to initialize State structure |
| `pc_metadata_name` | `const char*` | Name for PC metadata annotations |
| `program_counter_init_procedure` | function pointer | How to initialize PC register |
| `stack_pointer_init_procedure` | function pointer | How to initialize SP register |
| `return_address_init_procedure` | function pointer | How to initialize return address |
| `stack_frame_recovery_options` | struct | Options for stack frame analysis |
| `add_breakpoints` | bool | Insert breakpoint functions |
| `track_provenance` | bool | Enable data provenance tracking |

The initialization procedures allow symbolic representations (e.g., `(add (ptrtoint __anvill_pc) <address>)`) or concrete values, enabling different levels of abstraction.

Sources: [include/anvill/Lifters.h:152-285]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



## Purpose and Scope

This document describes the Provider System, which is Anvill's dependency injection architecture for abstracting data sources during the lifting process. The Provider System decouples the lifting logic from the sources of type information, memory bytes, and control flow data, allowing the same lifting code to work with different data sources (e.g., offline specifications, live disassembler analysis, or hybrid approaches).

For information about the lifting system that consumes these providers, see [Lifting System](#6.2). For details on the specification format that feeds the specification-backed providers, see [Specification Format](#4.2).

## Architecture Overview

The Provider System implements a dependency injection pattern with three orthogonal provider interfaces that supply different categories of information to the lifting process:

- **TypeProvider**: Supplies type information for functions, variables, and register states
- **MemoryProvider**: Supplies byte values and permissions for memory addresses
- **ControlFlowProvider**: Supplies control flow overrides and targets for indirect branches

Each interface has multiple implementations, including specification-backed providers (which read from parsed JSON specifications), null providers (which return empty results), and decorator providers (which add functionality by wrapping other providers).

```mermaid
graph TB
    subgraph "Provider Interfaces"
        TP["TypeProvider<br/>(abstract)"]
        MP["MemoryProvider<br/>(abstract)"]
        CFP["ControlFlowProvider<br/>(abstract)"]
    end
    
    subgraph "Concrete Implementations"
        STP["SpecificationTypeProvider"]
        SMP["SpecificationMemoryProvider"]
        SCFP["SpecificationControlFlowProvider"]
        
        NTP["NullTypeProvider"]
        NMP["NullMemoryProvider"]
        NCFP["NullControlFlowProvider"]
        
        PTP["ProxyTypeProvider"]
        DCTP["DefaultCallableTypeProvider"]
    end
    
    subgraph "Consumer"
        LO["LifterOptions"]
        EL["EntityLifter"]
        FL["FunctionLifter"]
        VL["ValueLifter"]
    end
    
    TP --> STP
    TP --> NTP
    TP --> PTP
    PTP --> DCTP
    
    MP --> SMP
    MP --> NMP
    
    CFP --> SCFP
    CFP --> NCFP
    
    STP --> LO
    SMP --> LO
    SCFP --> LO
    
    LO --> EL
    EL --> FL
    EL --> VL
    
    FL -.->|queries| TP
    FL -.->|queries| MP
    FL -.->|queries| CFP
    VL -.->|queries| TP
    VL -.->|queries| MP
```

**Sources:** [include/anvill/Providers.h:1-368](), [Diagram 3 from high-level architecture]()

## TypeProvider Interface

The `TypeProvider` interface supplies type information needed during lifting. It provides methods to query function types, variable types, and register states at specific program locations.

### Core Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `TryGetFunctionType(uint64_t address)` | Get the type of a function at the given address | `std::optional<FunctionDecl>` |
| `TryGetCalledFunctionType(...)` | Get the type of a function being called, potentially call-site specific | `std::optional<CallableDecl>` |
| `TryGetVariableType(uint64_t address, ...)` | Get the type of a variable at or containing the given address | `std::optional<VariableDecl>` |
| `QueryRegisterStateAtInstruction(...)` | Query typed register values at a specific instruction | Invokes callback with register info |
| `Dictionary()` | Access the underlying type dictionary | `const TypeDictionary &` |

### TypeProvider Hierarchy

```mermaid
classDiagram
    class TypeProvider {
        <<interface>>
        +TryGetFunctionType(address) optional~FunctionDecl~
        +TryGetCalledFunctionType(...) optional~CallableDecl~
        +TryGetVariableType(address) optional~VariableDecl~
        +QueryRegisterStateAtInstruction(...) void
        +Dictionary() TypeDictionary
        +GetDefaultFunctionType(address) optional~FunctionDecl~
        +GetDefaultVariableDecl(address) optional~VariableDecl~
    }
    
    class BaseTypeProvider {
        #context: LLVMContext
        #type_dictionary: TypeDictionary
        +Dictionary() TypeDictionary
    }
    
    class NullTypeProvider {
        +TryGetFunctionType(address) nullopt
        +TryGetVariableType(address) nullopt
    }
    
    class SpecificationTypeProvider {
        -impl: shared_ptr~SpecificationImpl~
        +TryGetFunctionType(address) optional~FunctionDecl~
        +TryGetCalledFunctionType(...) optional~CallableDecl~
        +TryGetVariableType(address) optional~VariableDecl~
    }
    
    class ProxyTypeProvider {
        -deleg: TypeProvider
        +TryGetFunctionType(address) delegates
        +TryGetCalledFunctionType(...) delegates
        +TryGetVariableType(address) delegates
    }
    
    class DefaultCallableTypeProvider {
        -impl: unique_ptr~DefaultCallableTypeProviderImpl~
        +SetDefault(arch, decl) void
        +TryGetCalledFunctionType(...) optional~CallableDecl~
    }
    
    TypeProvider <|-- BaseTypeProvider
    BaseTypeProvider <|-- NullTypeProvider
    BaseTypeProvider <|-- SpecificationTypeProvider
    TypeProvider <|-- ProxyTypeProvider
    ProxyTypeProvider <|-- DefaultCallableTypeProvider
```

**Sources:** [include/anvill/Providers.h:37-244](), [lib/Providers/TypeProvider.cpp:1-302]()

### SpecificationTypeProvider Implementation

The `SpecificationTypeProvider` queries the parsed `Specification` object to retrieve type information. It maintains references to the specification's internal data structures:

- `address_to_function`: Maps function addresses to `FunctionDecl` pointers
- `address_to_var`: Maps variable addresses to `VariableDecl` pointers  
- `loc_to_call_site`: Maps `(function_address, call_site_address)` pairs to `CallSiteDecl` pointers

When queried, it performs lookups in these maps and returns the corresponding declarations wrapped in `std::optional`.

**Sources:** [include/anvill/Providers.h:219-244](), [lib/Providers/TypeProvider.cpp:101-141](), [lib/Specification.h:28-88]()

### DefaultCallableTypeProvider

The `DefaultCallableTypeProvider` decorates an underlying `TypeProvider` by adding architecture-specific default function types. When the underlying provider returns `std::nullopt`, it falls back to a pre-configured default `CallableDecl` for the target architecture.

This is useful for handling calls to unknown functions (e.g., dynamically resolved function pointers) where the specification doesn't provide explicit type information. The default calling convention and signature ensure that lifting can proceed even without complete type information.

```mermaid
graph LR
    Query["Query for function<br/>at address A"]
    DCTP["DefaultCallableTypeProvider"]
    Deleg["Underlying TypeProvider"]
    Check{{"Has value?"}}
    Default["Get default for<br/>architecture"]
    Return["Return result"]
    
    Query --> DCTP
    DCTP --> Deleg
    Deleg --> Check
    Check -->|Yes| Return
    Check -->|No| Default
    Default --> Return
```

**Sources:** [include/anvill/Providers.h:193-216](), [lib/Providers/TypeProvider.cpp:29-205](), [bin/Decompile/Main.cpp:124-156]()

## MemoryProvider Interface

The `MemoryProvider` interface supplies byte values and permission information for memory addresses. It has a single query method that returns a tuple of three values.

### Query Method

```cpp
virtual std::tuple<std::uint8_t, ByteAvailability, BytePermission>
Query(std::uint64_t address) const = 0;
```

The return tuple contains:

1. **Byte Value** (`uint8_t`): The byte at the given address (only meaningful if available)
2. **ByteAvailability**: Whether the byte is available, unavailable, or unknown
3. **BytePermission**: The permissions (readable, writable, executable, or combinations)

### ByteAvailability Enum

| Value | Meaning |
|-------|---------|
| `kUnknown` | Address is valid but byte value is not available |
| `kUnavailable` | Address is not mapped in the address space |
| `kAvailable` | Address is mapped and byte value is available |

### BytePermission Enum

| Value | Meaning |
|-------|---------|
| `kUnknown` | Permissions are unknown |
| `kReadable` | Memory is readable only |
| `kReadableWritable` | Memory is readable and writable |
| `kReadableExecutable` | Memory is readable and executable (code) |
| `kReadableWritableExecutable` | Memory has all permissions |

**Sources:** [include/anvill/Providers.h:246-304]()

### SpecificationMemoryProvider

The `SpecificationMemoryProvider` queries the specification's `memory` map, which stores `(address → (byte_value, permission))` mappings. This map is populated from the `memory` section of the JSON specification.

When queried for an address:
1. It looks up the address in `impl->memory`
2. If found, returns `(byte_value, kAvailable, permission)`
3. If not found, returns `(0, kUnavailable, kUnknown)`

**Sources:** [include/anvill/Providers.h:315-328](), [lib/Specification.h:72](), [lib/Specification.cpp:146-171]()

## ControlFlowProvider Interface

The `ControlFlowProvider` interface supplies control flow override information, which tells the lifter how to handle control flow at specific instruction addresses (e.g., targets of indirect jumps, forced returns, call targets).

### Core Method

```cpp
virtual ControlFlowOverride GetControlFlowOverride(uint64_t addr) const = 0;
```

Returns a `ControlFlowOverride`, which is a `std::variant` that can hold:

- `std::monostate`: No override
- `Jump`: Information about jump targets and context assignments
- `Call`: Information about call target and return address
- `Return`: Indicates a forced return instruction
- `Misc`: Other control flow overrides

### Control Flow Override Types

| Type | Fields | Purpose |
|------|--------|---------|
| `Jump` | `address`, `stop`, `targets[]` | Specifies targets of an indirect jump and any context register assignments per target |
| `Call` | `address`, `stop`, `return_address`, `target_address`, `is_tailcall` | Specifies call target and return behavior |
| `Return` | `address`, `stop` | Forces interpretation as a return instruction |
| `Misc` | `address`, `stop` | Other control flow modifications |

**Sources:** [include/anvill/Specification.h:57-81](), [include/anvill/Providers.h:330-364]()

### SpecificationControlFlowProvider

The `SpecificationControlFlowProvider` queries the specification's `control_flow_overrides` map, which maps addresses to their respective overrides parsed from the JSON specification.

```mermaid
graph LR
    JSON["JSON Specification<br/>overrides section"]
    Parse["ParseSpecification"]
    Map["control_flow_overrides<br/>map"]
    SCFP["SpecificationControlFlowProvider"]
    Query["GetControlFlowOverride(addr)"]
    
    JSON --> Parse
    Parse --> Map
    Map --> SCFP
    SCFP --> Query
```

**Sources:** [include/anvill/Providers.h:354-364](), [lib/Providers/ControlFlowProvider.cpp:1-32](), [lib/Specification.cpp:177-236]()

## Provider Instantiation and Lifecycle

The typical lifecycle of providers in Anvill follows this pattern:

1. **Parse Specification**: Decode JSON/Protobuf into `Specification` object
2. **Create Specification-Backed Providers**: Instantiate `SpecificationTypeProvider`, `SpecificationMemoryProvider`, `SpecificationControlFlowProvider` from the specification
3. **Wrap with Decorators** (optional): Wrap `TypeProvider` with `ProxyTypeProvider` or `DefaultCallableTypeProvider`
4. **Aggregate into LifterOptions**: Pass all providers to `LifterOptions` constructor
5. **Create EntityLifter**: Create `EntityLifter` with the options
6. **Lifting Operations**: Lifters query providers as needed during entity lifting

```mermaid
sequenceDiagram
    participant Main as Main.cpp
    participant Spec as Specification
    participant STP as SpecificationTypeProvider
    participant DCTP as DefaultCallableTypeProvider
    participant SMP as SpecificationMemoryProvider
    participant SCFP as SpecificationControlFlowProvider
    participant LO as LifterOptions
    participant EL as EntityLifter
    
    Main->>Spec: DecodeFromPB(context, buffer)
    Spec-->>Main: Specification instance
    
    Main->>STP: SpecificationTypeProvider(spec)
    STP-->>Main: type_provider
    
    Main->>DCTP: DefaultCallableTypeProvider(arch, type_provider)
    DCTP-->>Main: wrapped_provider
    
    Main->>SMP: SpecificationMemoryProvider(spec)
    SMP-->>Main: memory_provider
    
    Main->>SCFP: SpecificationControlFlowProvider(spec)
    SCFP-->>Main: cf_provider
    
    Main->>LO: LifterOptions(arch, module, wrapped_provider,<br/>cf_provider, memory_provider)
    LO-->>Main: options
    
    Main->>EL: EntityLifter(options)
    EL-->>Main: lifter
```

**Sources:** [bin/Decompile/Main.cpp:97-175]()

### Example: Main.cpp Usage

The `bin/Decompile/Main.cpp` demonstrates the standard provider setup:

```cpp
// Parse specification
auto maybe_spec = Specification::DecodeFromPB(context, buffer->getBuffer().str());
Specification spec = maybe_spec.Value();

// Create specification-backed type provider
SpecificationTypeProvider spec_tp(spec);

// Optionally wrap with default callable provider
std::unique_ptr<TypeProvider> tp = 
    std::make_unique<ProxyTypeProvider>(spec_tp);
if (!FLAGS_default_callable_spec.empty()) {
    auto dtp = std::make_unique<DefaultCallableTypeProvider>(arch_name, spec_tp);
    dtp->SetDefault(arch_name, default_callable_decl);
    tp = std::move(dtp);
}

// Create other providers
SpecificationControlFlowProvider cfp(spec);
SpecificationMemoryProvider mp(spec);

// Aggregate into options
LifterOptions options(spec.Arch().get(), module, *tp.get(), cfp, mp);

// Create lifter
EntityLifter lifter(options);
```

**Sources:** [bin/Decompile/Main.cpp:113-175]()

## Provider Usage in Lifting

During the lifting process, `FunctionLifter` and `ValueLifter` query providers to make decisions about how to lift instructions and data.

### FunctionLifter Queries

The `FunctionLifter` queries providers when:
- **Decoding instructions**: Uses `MemoryProvider::Query` to fetch instruction bytes
- **Resolving call targets**: Uses `TypeProvider::TryGetCalledFunctionType` to determine call target type
- **Handling indirect branches**: Uses `ControlFlowProvider::GetControlFlowOverride` to find jump targets
- **Querying register types**: Uses `TypeProvider::QueryRegisterStateAtInstruction` for type-aware register handling

### ValueLifter Queries

The `ValueLifter` queries providers when:
- **Lifting pointer values**: Uses `TypeProvider::TryGetVariableType` to resolve pointer target types
- **Lifting function pointers**: Uses `TypeProvider::TryGetFunctionType` to get function declaration
- **Reading memory initializers**: Uses `MemoryProvider::Query` to read byte sequences for constants
- **Creating cross-references**: Uses `TypeProvider` to determine if an address refers to a known entity

```mermaid
graph TB
    subgraph "Lifting Process"
        FL["FunctionLifter::LiftFunction"]
        VL["ValueLifter::Lift"]
        DecodeInst["Decode Instruction"]
        LiftData["Lift Global Data"]
        ResolveCall["Resolve Call Target"]
        HandleBranch["Handle Indirect Branch"]
        LiftPointer["Lift Pointer Value"]
    end
    
    subgraph "Provider Queries"
        TP["TypeProvider"]
        MP["MemoryProvider"]
        CFP["ControlFlowProvider"]
    end
    
    FL --> DecodeInst
    FL --> ResolveCall
    FL --> HandleBranch
    VL --> LiftData
    VL --> LiftPointer
    
    DecodeInst -.->|Query(addr)| MP
    ResolveCall -.->|TryGetCalledFunctionType(...)| TP
    HandleBranch -.->|GetControlFlowOverride(addr)| CFP
    LiftData -.->|Query(addr)| MP
    LiftPointer -.->|TryGetVariableType(addr)| TP
    LiftPointer -.->|TryGetFunctionType(addr)| TP
```

**Sources:** [lib/Lifters/ValueLifter.cpp:125-236](), [lib/Passes/ConvertAddressesToEntityUses.cpp:40-109]()

## Null Providers

Null providers serve as default implementations that return empty results. They are useful for:
- Testing lifting logic in isolation
- Providing default behavior when data sources are unavailable
- Serving as base cases in decorator patterns

| Provider | Behavior |
|----------|----------|
| `NullTypeProvider` | Returns `std::nullopt` for all type queries |
| `NullMemoryProvider` | Returns `(0, kUnavailable, kUnknown)` for all addresses |
| `NullControlFlowProvider` | Returns `std::monostate` (no override) for all addresses |

**Sources:** [include/anvill/Providers.h:128-138,306-312,347-352](), [lib/Providers/TypeProvider.cpp:50-57]()

## ProxyTypeProvider Pattern

The `ProxyTypeProvider` implements a delegation pattern that allows stacking multiple type providers. It forwards all queries to an underlying `TypeProvider` reference. This enables:

1. **Decoration**: Adding functionality without modifying existing providers
2. **Composition**: Combining multiple data sources with priority ordering
3. **Interception**: Logging or modifying queries/results transparently

The `DefaultCallableTypeProvider` extends `ProxyTypeProvider` to add default function type fallback behavior.

**Sources:** [include/anvill/Providers.h:142-184](), [lib/Providers/TypeProvider.cpp:209-254]()

---

# Page: Lifting System

# Lifting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)

</details>



The Lifting System is the core C++ component responsible for converting decoded binary instructions and data into LLVM IR. It orchestrates instruction decoding via Remill, constructs control flow graphs, lifts function semantics, and converts binary data into typed LLVM constants. The system consists of three main lifter classes: `EntityLifter` (public API and orchestrator), `FunctionLifter` (instruction and control-flow lifting), and `ValueLifter` (data and constant lifting).

For specification parsing and provider architecture, see [Provider System](#6.1). For optimization of lifted IR, see [LLVM Pass Pipeline](#6.4).

## System Architecture

```mermaid
graph TB
    subgraph "Public API"
        EL[EntityLifter<br/>include/anvill/Lifters.h]
        EL_IMPL[EntityLifterImpl<br/>lib/Lifters/EntityLifter.cpp]
    end
    
    subgraph "Function Lifting"
        FL[FunctionLifter<br/>lib/Lifters/FunctionLifter.h]
        FL_IMPL[FunctionLifter Implementation<br/>lib/Lifters/FunctionLifter.cpp]
        VISIT_METHODS["Visit Methods:<br/>VisitNormal<br/>VisitDirectJump<br/>VisitIndirectJump<br/>VisitDirectFunctionCall<br/>VisitIndirectFunctionCall<br/>VisitFunctionReturn<br/>VisitConditionalInstruction"]
    end
    
    subgraph "Data Lifting"
        VL[ValueLifter<br/>include/anvill/Lifters.h]
        VL_IMPL[ValueLifterImpl<br/>lib/Lifters/ValueLifter.cpp]
    end
    
    subgraph "Provider Dependencies"
        TP[TypeProvider]
        MP[MemoryProvider]
        CFP[ControlFlowProvider]
    end
    
    subgraph "External Dependencies"
        REMILL[Remill<br/>Instruction Decoding<br/>Semantics Functions<br/>IntrinsicTable]
        LLVM[LLVM IR<br/>Module<br/>Function<br/>BasicBlock<br/>Constant]
    end
    
    subgraph "Configuration"
        OPTS[LifterOptions<br/>include/anvill/Lifters.h]
    end
    
    EL --> EL_IMPL
    EL_IMPL --> FL
    EL_IMPL --> VL
    FL --> FL_IMPL
    FL_IMPL --> VISIT_METHODS
    VL --> VL_IMPL
    
    OPTS --> TP
    OPTS --> MP
    OPTS --> CFP
    
    EL_IMPL --> OPTS
    FL --> OPTS
    VL_IMPL --> OPTS
    
    FL_IMPL --> REMILL
    FL_IMPL --> TP
    FL_IMPL --> MP
    FL_IMPL --> CFP
    
    VL_IMPL --> TP
    VL_IMPL --> MP
    
    FL_IMPL --> LLVM
    VL_IMPL --> LLVM
```

**Sources:** [include/anvill/Lifters.h:1-368](), [lib/Lifters/FunctionLifter.h:1-476](), [lib/Lifters/FunctionLifter.cpp:1-1523](), [lib/Lifters/ValueLifter.cpp:1-395]()

## EntityLifter: Public API

`EntityLifter` is the primary public interface for lifting binary entities into LLVM IR. It maintains the lifting context and coordinates between `FunctionLifter` and `ValueLifter`.

### Key Responsibilities

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| Function lifting | `LiftEntity(FunctionDecl)`, `DeclareEntity(FunctionDecl)` | Lift or declare functions |
| Data lifting | `LiftEntity(VariableDecl)`, `DeclareEntity(VariableDecl)` | Lift or declare global variables |
| Entity tracking | `AddressOfEntity(Constant*)` | Map lifted entities back to binary addresses |
| Configuration | `Options()`, `DataLayout()` | Access lifting configuration |
| Provider access | `MemoryProvider()`, `TypeProvider()` | Access underlying data sources |

The class uses a `shared_ptr<EntityLifterImpl>` to manage its internal state, allowing efficient copying and shared ownership semantics.

```mermaid
graph LR
    subgraph "EntityLifter Public Interface"
        LIFT_FUNC["LiftEntity(FunctionDecl)"]
        DECL_FUNC["DeclareEntity(FunctionDecl)"]
        LIFT_VAR["LiftEntity(VariableDecl)"]
        DECL_VAR["DeclareEntity(VariableDecl)"]
    end
    
    subgraph "EntityLifterImpl Internal State"
        FUNC_LIFTER["FunctionLifter<br/>function_lifter"]
        DATA_LIFTER["DataLifter<br/>data_lifter"]
        VALUE_LIFTER["ValueLifterImpl<br/>value_lifter"]
        ENTITY_MAP["Entity Tracking<br/>address_to_entity<br/>entity_to_address"]
    end
    
    LIFT_FUNC --> FUNC_LIFTER
    DECL_FUNC --> FUNC_LIFTER
    LIFT_VAR --> DATA_LIFTER
    DECL_VAR --> DATA_LIFTER
    DATA_LIFTER --> VALUE_LIFTER
    FUNC_LIFTER --> ENTITY_MAP
    DATA_LIFTER --> ENTITY_MAP
```

**Sources:** [include/anvill/Lifters.h:290-343](), [lib/Lifters/EntityLifter.cpp:1-300]()

## FunctionLifter: Instruction and Control Flow Lifting

`FunctionLifter` is responsible for decoding binary instructions using Remill and orchestrating control flow to produce LLVM IR functions. It operates in two phases: creating a "lifted function" (Remill's 3-argument form) and a "native function" (high-level C-like form).

### Lifted Function vs Native Function

```mermaid
graph TB
    subgraph "Native Function (High-Level)"
        NATIVE["native_func<br/>C-like signature<br/>RetType func(Param1, Param2, ...)"]
        ENTRY["Entry Block:<br/>Allocate State structure<br/>Initialize registers<br/>Marshal parameters to State"]
        CALL["Call lifted_func(State*, Memory*, PC)"]
        EXIT["Extract return values from State<br/>Return"]
    end
    
    subgraph "Lifted Function (Remill Form)"
        LIFTED["lifted_func<br/>Remill signature<br/>Memory* func(State*, Memory*, PC)"]
        BB_WORK["Basic Block Work List<br/>edge_work_list:<br/>(dest_pc, src_pc)"]
        BB_MAP["Control Flow Graph<br/>edge_to_dest_block:<br/>(from_pc, to_pc) → BasicBlock*"]
        INST_LIFT["Instruction Lifting<br/>Decode → Semantics → CFG"]
    end
    
    NATIVE --> ENTRY
    ENTRY --> CALL
    CALL --> LIFTED
    LIFTED --> BB_WORK
    BB_WORK --> BB_MAP
    BB_MAP --> INST_LIFT
    INST_LIFT --> EXIT
    EXIT --> NATIVE
```

**Sources:** [lib/Lifters/FunctionLifter.h:120-183](), [lib/Lifters/FunctionLifter.cpp:990-1084]()

### Instruction Decoding and Work List Algorithm

The lifter uses a work list algorithm to discover and decode instructions on-demand:

1. Start with the function entry address
2. Decode instruction at current address using `DecodeInstructionInto`
3. Lift instruction semantics by calling Remill semantics function
4. Analyze control flow and add target addresses to work list
5. Process work list until empty

```mermaid
graph TB
    START["Entry Address"] --> WORK_LIST["edge_work_list<br/>set&lt;(dest_pc, src_pc)&gt;"]
    WORK_LIST --> POP["Pop (dest_pc, src_pc)"]
    POP --> DECODE["DecodeInstructionInto()<br/>Query MemoryProvider<br/>Accumulate bytes<br/>Call Remill decoder"]
    DECODE --> VALID{Valid<br/>Instruction?}
    VALID -->|No| ERROR["VisitInvalid()<br/>Call __remill_error"]
    VALID -->|Yes| LIFT["Lift Semantics<br/>Call Remill semantics function"]
    LIFT --> CFG["Analyze Control Flow<br/>Determine category"]
    CFG --> VISIT["Visit* Method<br/>based on category"]
    VISIT --> EDGES["Add target edges<br/>to work list"]
    EDGES --> WORK_LIST
    WORK_LIST --> CHECK{Work List<br/>Empty?}
    CHECK -->|No| POP
    CHECK -->|Yes| DONE["Lifting Complete"]
```

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `edge_work_list` | `set<(dest_pc, src_pc)>` | Ordered work list of control flow edges to process |
| `edge_to_dest_block` | `map<(from_pc, to_pc), BasicBlock*>` | Maps CFG edges to basic blocks |
| `addr_to_block` | `unordered_map<pc, BasicBlock*>` | Maps instruction addresses to containing blocks |
| `decoding_contexts` | `map<(to_pc, from_pc), DecodingContext>` | Decoding context per edge (for context-sensitive architectures) |

**Sources:** [lib/Lifters/FunctionLifter.h:159-183](), [lib/Lifters/FunctionLifter.cpp:193-224, 233-279, 999-1084]()

### Control Flow Orchestration

The lifter categorizes instructions by control-flow behavior and delegates to specialized `Visit*` methods:

```mermaid
graph TB
    INST["Decoded Instruction"] --> CAT{Instruction<br/>Category}
    
    CAT -->|Normal| NORMAL["VisitNormal()<br/>Straight-line flow<br/>Branch to inst.next_pc"]
    CAT -->|NoOp| NOOP["VisitNoOp()<br/>Same as Normal"]
    CAT -->|DirectJump| DJ["VisitDirectJump()<br/>Known target<br/>Branch to inst.branch_taken_pc"]
    CAT -->|IndirectJump| IJ["VisitIndirectJump()<br/>Unknown target<br/>Switch table or __remill_jump"]
    CAT -->|DirectCall| DC["VisitDirectFunctionCall()<br/>Call target function<br/>Continue at return address"]
    CAT -->|IndirectCall| IC["VisitIndirectFunctionCall()<br/>Call via register/memory<br/>Continue at return address"]
    CAT -->|FunctionReturn| RET["VisitFunctionReturn()<br/>Tail call __remill_function_return"]
    CAT -->|Conditional| COND["VisitConditionalInstruction()<br/>Create taken/not-taken blocks<br/>Conditional branch"]
    CAT -->|AsyncHyperCall| AHC["VisitAsyncHyperCall()<br/>System call<br/>Tail call __remill_async_hyper_call"]
    CAT -->|Error/Invalid| ERR["VisitError()/VisitInvalid()<br/>Tail call __remill_error"]
```

**Sources:** [lib/Lifters/FunctionLifter.h:217-398](), [lib/Lifters/FunctionLifter.cpp:283-841]()

### Switch-Based Indirect Jumps (Jump Tables)

When the `ControlFlowProvider` provides target information for indirect jumps, the lifter generates an LLVM `switch` instruction:

```mermaid
graph TB
    IJ["Indirect Jump Instruction"] --> CF["Query ControlFlowProvider"]
    CF --> TARGETS{Target List<br/>Available?}
    
    TARGETS -->|No| GENERIC["Tail call __remill_jump"]
    TARGETS -->|Yes| COUNT{Count<br/>Targets}
    
    COUNT -->|1| DIRECT["Direct Branch<br/>to single target"]
    COUNT -->|N &gt; 1| SWITCH["Generate Switch"]
    
    SWITCH --> ANVILL_SWITCH["Call __anvill_switch_complete<br/>with PC and all target addresses"]
    ANVILL_SWITCH --> SWITCH_INST["Create LLVM SwitchInst<br/>Map indices to target blocks"]
    SWITCH_INST --> CASES["Add cases:<br/>case 0: block_target_0<br/>case 1: block_target_1<br/>...<br/>default: unreachable"]
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:389-481, 99-120]()

### Function Calls and ABI Integration

Function calls integrate with the calling convention system to properly marshal arguments and return values:

```mermaid
graph TB
    CALL["Function Call Instruction"] --> CFO["Query ControlFlowProvider<br/>Get Call override"]
    CFO --> TARGET{Target<br/>Known?}
    
    TARGET -->|Yes| TYPE["TryGetTargetFunctionType()<br/>Get CallableDecl"]
    TARGET -->|No| TYPE
    
    TYPE --> DECL{Have<br/>CallableDecl?}
    
    DECL -->|No| GENERIC["Call __remill_function_call"]
    DECL -->|Yes| MARSHAL["CallCallableDecl()<br/>Marshal arguments<br/>Perform call<br/>Unmarshal returns"]
    
    MARSHAL --> NORETURN{is_noreturn?}
    NORETURN -->|Yes| ERROR["Insert __remill_error"]
    NORETURN -->|No| CONTINUE["Continue at return address<br/>LoadFunctionReturnAddress()"]
    
    CONTINUE --> SPARC{SPARC<br/>Architecture?}
    SPARC -->|Yes| CHECK_UNIMP["Check for unimp instruction<br/>Handle struct return"]
    SPARC -->|No| NEXT["Branch to next_pc"]
    CHECK_UNIMP --> NEXT
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `CallFunction` | Orchestrates function call lifting |
| `TryGetTargetFunctionType` | Resolves call target to `CallableDecl` |
| `CallCallableDecl` | Performs the actual call with ABI marshalling |
| `LoadFunctionReturnAddress` | Determines return address (handles SPARC quirks) |
| `VisitAfterFunctionCall` | Links return address into CFG |

**Sources:** [lib/Lifters/FunctionLifter.cpp:582-829](), [lib/Declarations.cpp:98-193]()

## ValueLifter: Data and Constant Lifting

`ValueLifter` interprets binary bytes as typed LLVM constants, resolving pointer references to lifted entities:

### Lifting Pipeline

```mermaid
graph TB
    INPUT["Input:<br/>std::string_view data<br/>llvm::Type* type<br/>uint64_t loc_ea"] --> DISPATCH{Type<br/>Category}
    
    DISPATCH -->|Integer| INT["ConsumeBytesAsInt()<br/>Read N bytes<br/>Handle endianness<br/>Return ConstantInt"]
    
    DISPATCH -->|Pointer| PTR["Read address value<br/>TryGetPointerForAddress()"]
    PTR --> ENTITY_SEARCH["Search for entity:<br/>1. Check entity_to_address map<br/>2. Query TypeProvider for FunctionDecl<br/>3. Query TypeProvider for VariableDecl"]
    ENTITY_SEARCH --> FOUND{Entity<br/>Found?}
    FOUND -->|Yes| UNWRAP["UnwrapZeroIndices()<br/>Return entity pointer"]
    FOUND -->|No| NULL_CHECK{Address<br/>is zero?}
    NULL_CHECK -->|Yes| NULL["Return nullptr constant"]
    NULL_CHECK -->|No| INTVAL["Return integer value<br/>(best effort)"]
    
    DISPATCH -->|Struct| STRUCT["Traverse fields<br/>Recursive Lift() for each<br/>Return ConstantStruct"]
    
    DISPATCH -->|Array| ARRAY["Traverse elements<br/>Recursive Lift() for each<br/>Return ConstantArray"]
    
    DISPATCH -->|Vector| VECTOR["Traverse elements<br/>Recursive Lift() for each<br/>Return ConstantVector"]
    
    DISPATCH -->|Float/Double| FP["ConsumeBytesAsInt()<br/>Convert bits to float<br/>Return ConstantFP"]
```

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Lift` | `Constant* Lift(string_view data, Type* type)` | Main entry point for data lifting |
| `ConsumeBytesAsInt` | `APInt ConsumeBytesAsInt(string_view& data, unsigned num_bytes)` | Read bytes as integer with endianness handling |
| `TryGetPointerForAddress` | `Constant* TryGetPointerForAddress(uint64_t ea, Type* hinted_type)` | Resolve address to entity |
| `GetPointer` | `Constant* GetPointer(uint64_t ea, Type* value_type, unsigned address_space)` | Lift address as typed pointer |
| `GetFunctionPointer` | `Constant* GetFunctionPointer(FunctionDecl& decl)` | Get pointer to lifted function |
| `GetVarPointer` | `Constant* GetVarPointer(uint64_t var_ea, Type* opt_elem_type)` | Get pointer to lifted variable |

**Sources:** [lib/Lifters/ValueLifter.cpp:1-395](), [lib/Lifters/ValueLifter.h:1-100]()

### Pointer Resolution Strategy

When lifting a pointer value, the system attempts multiple strategies in order:

1. **Check existing entities**: Search `entity_to_address` map for already-lifted entities at the address
2. **Query TypeProvider for functions**: Use `TryGetFunctionTypeOrDefault(ea)` to get function declaration
3. **On-demand function creation**: If `hinted_type` is a function type, create a temporary function declaration
4. **Query TypeProvider for variables**: Use `TryGetVariableType(ea)` or `TryGetVariableType(ea - 1)` for boundary cases
5. **Fallback to integer**: If all else fails, represent as integer constant

**Sources:** [lib/Lifters/ValueLifter.cpp:124-235]()

## Configuration: LifterOptions

`LifterOptions` aggregates all configuration for the lifting process:

| Configuration | Type | Default | Purpose |
|---------------|------|---------|---------|
| `arch` | `const remill::Arch*` | Required | Target architecture |
| `module` | `llvm::Module*` | Required | Destination LLVM module |
| `type_provider` | `const TypeProvider&` | Required | Source for type information |
| `control_flow_provider` | `const ControlFlowProvider&` | Required | Source for CFG overrides |
| `memory_provider` | `const MemoryProvider&` | Required | Source for binary bytes |
| `state_struct_init_procedure` | `StateStructureInitializationProcedure` | `kGlobalRegisterVariablesAndZeroes` | How to initialize State structure |
| `program_counter_init_procedure` | `function<Value*(IRBuilder&, Register*, uint64_t)>` | `SymbolicProgramCounterInit` | How to initialize PC |
| `stack_pointer_init_procedure` | `function<Value*(IRBuilder&, Register*, uint64_t)>` | `SymbolicStackPointerInit` | How to initialize SP |
| `return_address_init_procedure` | `function<Value*(IRBuilder&, IntegerType*, uint64_t)>` | `SymbolicReturnAddressInit` | How to initialize return address |
| `pc_metadata_name` | `const char*` | `nullptr` | Name for PC annotation metadata |
| `add_breakpoints` | `bool` | `false` | Insert breakpoint calls |
| `track_provenance` | `bool` | `false` | Enable data provenance tracking |
| `stack_frame_recovery_options` | `StackFrameRecoveryOptions` | See struct | Configuration for stack frame recovery |

**Initialization Procedures**: The `*_init_procedure` callbacks allow customizing how the State structure is populated. The default symbolic initialization creates constant expressions involving special globals like `__anvill_pc`, `__anvill_sp`, and `__anvill_ra`, which enable later optimization passes to reason about pointer provenance.

**Sources:** [include/anvill/Lifters.h:48-285]()

## Integration with Remill

The lifting system heavily depends on Remill for instruction decoding and semantics:

```mermaid
graph TB
    subgraph "Remill Components"
        ARCH["remill::Arch<br/>Architecture abstraction"]
        DECODER["Decoder<br/>DecodeInstruction()<br/>DecodeDelayedInstruction()"]
        INST["remill::Instruction<br/>Decoded instruction info"]
        SEM_MOD["Semantics Module<br/>LLVM bitcode with<br/>instruction semantics"]
        INTRINSICS["IntrinsicTable<br/>__remill_jump<br/>__remill_function_call<br/>__remill_function_return<br/>__remill_error"]
        OP_LIFTER["OperandLifter<br/>Lift operands to LLVM IR"]
    end
    
    subgraph "FunctionLifter Usage"
        INIT["Constructor:<br/>Load semantics module<br/>Create IntrinsicTable"]
        DECODE_CALL["DecodeInstructionInto():<br/>Call arch->DecodeInstruction()"]
        LIFT_CALL["VisitInstruction():<br/>Call inst.GetLifter()->LiftIntoBlock()"]
        INTRINSIC_CALL["Visit* methods:<br/>Call remill::AddTerminatingTailCall()<br/>or remill::AddCall()"]
        OP_LOAD["CallCallableDecl():<br/>Use op_lifter->LoadRegValue()"]
    end
    
    ARCH --> DECODER
    DECODER --> INST
    ARCH --> SEM_MOD
    SEM_MOD --> INTRINSICS
    ARCH --> OP_LIFTER
    
    INIT --> ARCH
    INIT --> SEM_MOD
    DECODE_CALL --> DECODER
    LIFT_CALL --> INST
    INTRINSIC_CALL --> INTRINSICS
    OP_LOAD --> OP_LIFTER
```

**Key Remill Integration Points:**

1. **Instruction Decoding**: [lib/Lifters/FunctionLifter.cpp:233-279]() calls `arch->DecodeInstruction()` to decode bytes into `remill::Instruction`
2. **Semantics Lifting**: [lib/Lifters/FunctionLifter.cpp:1085-1147]() calls `inst.GetLifter()->LiftIntoBlock()` to invoke Remill semantics functions
3. **Intrinsic Calls**: Visit methods use `remill::AddTerminatingTailCall()` and `remill::AddCall()` to insert control-flow intrinsics
4. **State Access**: Uses Remill's `OperandLifter` to read/write registers in the State structure

**Sources:** [lib/Lifters/FunctionLifter.h:81-112](), [lib/Lifters/FunctionLifter.cpp:153-188, 233-279, 1085-1147]()

## Delayed Instruction Handling (SPARC, MIPS)

Architectures with delay slots require special handling:

```mermaid
graph TB
    INST["Control Flow Instruction<br/>(jump, call, etc.)"] --> DELAYED{Has delay<br/>slot?}
    
    DELAYED -->|No| NORMAL["Execute normally"]
    DELAYED -->|Yes| FETCH["Fetch delayed instruction"]
    
    FETCH --> DECODE["Decode delayed instruction<br/>is_delayed = true"]
    DECODE --> TAKEN{On taken<br/>path?}
    
    TAKEN -->|Yes| CHECK_TAKEN["arch->NextInstructionIsDelayed()<br/>on_taken_path = true"]
    TAKEN -->|No| CHECK_NOT["arch->NextInstructionIsDelayed()<br/>on_taken_path = false"]
    
    CHECK_TAKEN --> SHOULD_EXEC{Should<br/>execute?}
    CHECK_NOT --> SHOULD_EXEC
    
    SHOULD_EXEC -->|Yes| LIFT_DELAYED["Lift delayed instruction<br/>before main instruction"]
    SHOULD_EXEC -->|No| SKIP["Skip delayed instruction"]
    
    LIFT_DELAYED --> MAIN["Execute main instruction"]
    SKIP --> MAIN
```

The `VisitDelayedInstruction()` method handles this complexity, consulting the architecture to determine if the delayed instruction should execute based on the control-flow path.

**Sources:** [lib/Lifters/FunctionLifter.cpp:849-861]()

## State Structure Initialization

The lifter supports multiple strategies for initializing the Remill State structure:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `kNone` | No initialization | Fastest, assumes undefined initial state |
| `kZeroes` | Store aggregate zero | Conservative, assumes zero-initialized state |
| `kUndef` | Store undef value | Optimization-friendly, explicitly undefined |
| `kGlobalRegisterVariables` | Load from `__anvill_reg_*` globals | Show unmodelled dependencies |
| `kGlobalRegisterVariablesAndZeroes` | Combination of above | Default, balance between visibility and correctness |
| `kGlobalRegisterVariablesAndUndef` | Combination of above | Like above but with undef |

The global register variable approach generates code like:

```llvm
%rax_ptr = getelementptr %State, ptr %state, i32 0, i32 N
%rax_val = load i64, ptr @__anvill_reg_RAX
store i64 %rax_val, ptr %rax_ptr
```

This makes unmodelled inputs visible in the IR, which is useful for analysis and debugging.

**Sources:** [include/anvill/Lifters.h:48-75](), [lib/Lifters/FunctionLifter.cpp:1265-1332]()

---

# Page: Calling Convention System

# Calling Convention System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Arch/Arch.cpp](lib/Arch/Arch.cpp)
- [lib/Arch/Arch.h](lib/Arch/Arch.h)
- [lib/Arch/X86_64_SysV.cpp](lib/Arch/X86_64_SysV.cpp)
- [lib/Arch/X86_C.cpp](lib/Arch/X86_C.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)

</details>



The Calling Convention System implements Application Binary Interface (ABI) specifications for multiple architectures and operating systems. It allocates function parameters and return values to physical registers or stack memory locations, producing `FunctionDecl` objects that guide LLVM IR generation during function lifting.

For information about how calling conventions are used during the lifting process, see [Lifting System](#6.2). For architecture-specific abstractions in the Python layer, see [Architecture Abstractions](#5.2).

## System Purpose

The calling convention system bridges the gap between high-level function signatures (expressed as LLVM `FunctionType`) and low-level ABI requirements. It answers questions such as:

- Which register should the first integer parameter occupy?
- Should a struct return value use Return Value Optimization (RVO) or be split across multiple registers?
- What is the stack pointer offset for the return address?
- How do AVX/AVX512 extensions affect floating-point parameter passing?

**Sources:** [lib/Arch/Arch.h:123-182](), [lib/Arch/Arch.cpp:45-109]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Factory Layer"
        ARCH["remill::Arch<br/>(Architecture Info)"]
        CREATE_ARCH["CreateCCFromArch()"]
        CREATE_ID["CreateCCFromArchAndID()"]
    end
    
    subgraph "CallingConvention Base"
        CC_BASE["CallingConvention<br/>abstract base class"]
        ALLOC_SIG["AllocateSignature(FunctionDecl&, Function&)"]
        CC_ID["llvm::CallingConv::ID identity"]
    end
    
    subgraph "Concrete Implementations"
        X86_C["X86_C<br/>cdecl 32-bit"]
        X86_STDCALL["X86_StdCall<br/>Windows 32-bit"]
        X86_FASTCALL["X86_FastCall"]
        X86_THISCALL["X86_ThisCall"]
        X86_64_SYSV["X86_64_SysV<br/>Linux/macOS 64-bit"]
        AARCH32["AArch32_C"]
        AARCH64["AArch64_C"]
        SPARC32["SPARC32_C"]
        SPARC64["SPARC64_C"]
    end
    
    subgraph "Internal Components"
        REG_CONSTRAINTS["kParamRegConstraints<br/>kReturnRegConstraints"]
        ALLOC_STATE["AllocationState"]
        BIND_PARAMS["BindParameters()"]
        BIND_RETURNS["BindReturnValues()"]
    end
    
    subgraph "Output"
        FUNC_DECL["FunctionDecl<br/>params: ParameterDecl[]<br/>returns: ValueDecl[]<br/>return_stack_pointer<br/>return_address"]
    end
    
    ARCH --> CREATE_ARCH
    ARCH --> CREATE_ID
    CREATE_ARCH --> X86_C
    CREATE_ARCH --> X86_64_SYSV
    CREATE_ID --> X86_STDCALL
    CREATE_ID --> X86_FASTCALL
    
    CC_BASE --> X86_C
    CC_BASE --> X86_64_SYSV
    CC_BASE --> AARCH32
    
    X86_C --> REG_CONSTRAINTS
    X86_64_SYSV --> REG_CONSTRAINTS
    
    ALLOC_SIG --> BIND_RETURNS
    ALLOC_SIG --> BIND_PARAMS
    BIND_RETURNS --> ALLOC_STATE
    BIND_PARAMS --> ALLOC_STATE
    
    ALLOC_STATE --> FUNC_DECL
```

**Diagram: Calling Convention System Architecture**

The system uses a factory pattern to instantiate architecture-specific implementations. Each concrete calling convention maintains register constraint tables and implements the `AllocateSignature` method using internal `BindParameters` and `BindReturnValues` helpers.

**Sources:** [lib/Arch/Arch.cpp:45-170](), [lib/Arch/X86_C.cpp:73-149](), [lib/Arch/X86_64_SysV.cpp:124-192]()

## CallingConvention Base Class

The `CallingConvention` abstract base class defines the interface for all ABI implementations:

```cpp
class CallingConvention {
public:
  using Ptr = std::unique_ptr<CallingConvention>;
  
  static Result<Ptr, std::string> CreateCCFromArch(const remill::Arch *arch);
  static Result<Ptr, std::string> CreateCCFromArchAndID(
      const remill::Arch *arch, llvm::CallingConv::ID cc_id);
  
  Result<FunctionDecl, std::string> AllocateSignature(llvm::Function &func);
  virtual llvm::Error AllocateSignature(FunctionDecl &fdecl, 
                                        llvm::Function &func) = 0;
  
  llvm::CallingConv::ID ID(void) const;
  
protected:
  const remill::Arch *const arch;
  const llvm::CallingConv::ID identity;
};
```

Each concrete implementation must:
1. Maintain register constraint tables for parameters and returns
2. Implement `AllocateSignature(FunctionDecl&, llvm::Function&)`
3. Populate `FunctionDecl.params`, `FunctionDecl.returns`, and metadata fields

**Sources:** [lib/Arch/Arch.h:123-182](), [lib/Arch/Arch.cpp:172-193]()

## Factory Pattern

### CreateCCFromArch

The `CreateCCFromArch` factory method infers the calling convention from architecture and OS name:

| Architecture | OS | Calling Convention |
|--------------|----|--------------------|
| `kArchX86` | Linux/macOS/Solaris | `X86_C` (cdecl) |
| `kArchX86` | Windows | `X86_StdCall` |
| `kArchAMD64` | Linux/macOS/Solaris | `X86_64_SysV` |
| `kArchAArch32LittleEndian` | Any | `AArch32_C` |
| `kArchAArch64LittleEndian` | Any | `AArch64_C` |
| `kArchSparc32` | Linux/Solaris | `SPARC32_C` |
| `kArchSparc64` | Linux/Solaris | `SPARC64_C` |

**Sources:** [lib/Arch/Arch.cpp:45-109]()

### CreateCCFromArchAndID

The `CreateCCFromArchAndID` factory method allows explicit selection by LLVM calling convention ID:

| CC ID | X86 Result | AMD64 Result |
|-------|------------|--------------|
| `llvm::CallingConv::C` | `X86_C` | `X86_64_SysV` |
| `llvm::CallingConv::X86_StdCall` | `X86_StdCall` | `X86_C` (ignored) |
| `llvm::CallingConv::X86_FastCall` | `X86_FastCall` | `X86_C` (ignored) |
| `llvm::CallingConv::X86_ThisCall` | `X86_ThisCall` | `X86_C` (ignored) |
| `llvm::CallingConv::X86_64_SysV` | N/A | `X86_64_SysV` |

**Sources:** [lib/Arch/Arch.cpp:112-170]()

## Register Constraint System

The constraint system models the fact that a single logical register can appear in multiple forms with different sizes and type constraints.

### Core Data Structures

```mermaid
classDiagram
    class RegisterConstraint {
        +vector~VariantConstraint~ variants
        +bool ContainsVariant(string name)
    }
    
    class VariantConstraint {
        +string register_name
        +TypeConstraint type_constraint
        +SizeConstraint size_constraint
    }
    
    class TypeConstraint {
        <<enumeration>>
        kTypeInt
        kTypePtr
        kTypeFloat
        kTypeVec
        kTypeIntegral
        kTypeNumeric
        kTypeFloatOrVec
    }
    
    class SizeConstraint {
        <<enumeration>>
        kBit8
        kBit16
        kBit32
        kBit64
        kBit80
        kBit128
        kBit256
        kBit512
        kMaxBit*
        kMinBit*
    }
    
    RegisterConstraint "1" *-- "N" VariantConstraint
    VariantConstraint --> TypeConstraint
    VariantConstraint --> SizeConstraint
```

**Diagram: Register Constraint Data Model**

**Sources:** [lib/Arch/Arch.h:36-99]()

### Example: X86_64_SysV Parameter Registers

The first parameter register in X86_64_SysV can accept integer or pointer values in four different sizes:

```cpp
RegisterConstraint({
    VariantConstraint("DIL", kTypeIntegral, kMaxBit8),
    VariantConstraint("DI", kTypeIntegral, kMaxBit16),
    VariantConstraint("EDI", kTypeIntegral, kMaxBit32),
    VariantConstraint("RDI", kTypeIntegral, kMaxBit64),
})
```

This models the fact that an 8-bit integer parameter uses `DIL`, a 16-bit uses `DI`, etc. The `kMaxBit*` constraint means "this variant can hold types up to this size."

**Sources:** [lib/Arch/X86_64_SysV.cpp:20-56]()

### Type Constraints

| Constraint | Meaning |
|------------|---------|
| `kTypeInt` | Integer types only |
| `kTypePtr` | Pointer types only |
| `kTypeFloat` | Floating-point types only |
| `kTypeVec` | Vector types only |
| `kTypeIntegral` | `kTypeInt \| kTypePtr` |
| `kTypeNumeric` | `kTypeIntegral \| kTypeFloat` |
| `kTypeFloatOrVec` | `kTypeFloat \| kTypeVec` |

**Sources:** [lib/Arch/Arch.h:67-76]()

## Allocation Process

```mermaid
flowchart TD
    START["AllocateSignature(FunctionDecl&, Function&)"]
    
    BIND_RET["BindReturnValues()<br/>Allocate return values<br/>May inject sret"]
    
    CHECK_SRET{"Injected<br/>sret?"}
    
    BIND_PARAMS["BindParameters()<br/>Allocate parameters<br/>Account for sret"]
    
    SET_STACK["Set return_stack_pointer_offset<br/>Set return_address location"]
    
    OVERRIDE["OverrideFunctionTypeWithABIReturnLayout()<br/>OverrideFunctionTypeWithABIParamLayout()"]
    
    END["Return FunctionDecl"]
    
    START --> BIND_RET
    BIND_RET --> CHECK_SRET
    CHECK_SRET -->|Yes| BIND_PARAMS
    CHECK_SRET -->|No| BIND_PARAMS
    BIND_PARAMS --> SET_STACK
    SET_STACK --> OVERRIDE
    OVERRIDE --> END
```

**Diagram: AllocateSignature Workflow**

The allocation process follows a two-phase approach:

1. **Bind Return Values**: Attempt to allocate return values to registers. If the return type cannot fit in registers, inject an implicit `sret` parameter (Return Value Optimization).

2. **Bind Parameters**: Allocate parameters to registers or stack, accounting for any injected `sret` parameter.

**Sources:** [lib/Arch/X86_C.cpp:109-149](), [lib/Arch/X86_64_SysV.cpp:160-192](), [lib/Arch/Arch.cpp:172-193]()

### AllocationState

The `AllocationState` class tracks which registers have been consumed during allocation:

```cpp
class AllocationState {
  std::vector<bool> reserved;  // Tracks used constraints
  const std::vector<RegisterConstraint> &constraints;
  const remill::Arch *arch;
  const CallingConvention *cc;
  
  std::optional<std::vector<ValueDecl>> TryRegisterAllocate(llvm::Type &type);
  llvm::Error CoalescePacking(const std::vector<ValueDecl> &input,
                              std::vector<ValueDecl> &output);
};
```

The `TryRegisterAllocate` method attempts to find an unused register constraint that satisfies the type's requirements. It returns `std::nullopt` if no suitable register is available.

**Sources:** [lib/Arch/AllocationState.h:22-78]() (referenced but not provided), [lib/Arch/X86_64_SysV.cpp:361-431]()

## X86_C Calling Convention (cdecl)

The `X86_C` class implements the 32-bit cdecl calling convention used on Linux, macOS, and Solaris.

### Parameter Allocation

For X86_C, parameters are generally passed on the stack at `[ESP + 4]`, with one exception: vector parameters (e.g., `<4 x float>`) can be passed in `XMM0-XMM7`.

```cpp
static const std::vector<RegisterConstraint> kParamRegConstraints = {
    RegisterConstraint({VariantConstraint("XMM0", kTypeVec, kMaxBit128)}),
    RegisterConstraint({VariantConstraint("XMM1", kTypeVec, kMaxBit128)}),
    // ... XMM2-XMM7
};
```

Stack parameters begin at `[ESP + 4]` to account for the return address at `[ESP]`.

**Sources:** [lib/Arch/X86_C.cpp:20-42](), [lib/Arch/X86_C.cpp:296-339]()

### Return Value Allocation

Return values follow this priority:

1. **Integers ≤ 32 bits**: `EAX`
2. **Integers ≤ 64 bits**: `EDX:EAX`
3. **Integers ≤ 96 bits**: `ECX:EDX:EAX`
4. **Floats/Doubles/X87**: `ST0`
5. **MMX**: `MM0`
6. **Structs**: Attempt register splitting over `EAX, EDX, ECX, ST0, ST1`. Fall back to RVO (return via `EAX` pointer) if splitting fails.

**Sources:** [lib/Arch/X86_C.cpp:151-294]()

### Special Case: sret Cleanup

If an explicit or injected `sret` parameter exists, the callee must clean it from the stack with `ret 4`, changing the return stack pointer offset from 4 to 8:

```cpp
if (func.hasParamAttribute(0, llvm::Attribute::StructRet) || injected_sret) {
  fdecl.return_stack_pointer_offset = 8;
} else {
  fdecl.return_stack_pointer_offset = 4;
}
```

**Sources:** [lib/Arch/X86_C.cpp:136-142]()

## X86_64_SysV Calling Convention

The `X86_64_SysV` class implements the System V AMD64 ABI used on Linux, macOS, and Solaris.

### Parameter Register Sequence

Parameters are allocated in order to:

1. **Integer/Pointer**: `RDI, RSI, RDX, RCX, R8, R9`
2. **Float/Vector**: `XMM0-XMM7`

Each `RegisterConstraint` includes multiple `VariantConstraint` entries to handle sub-register access (e.g., `RDI/EDI/DI/DIL`).

```cpp
static const std::vector<RegisterConstraint> kParamRegConstraints = {
    RegisterConstraint({
        VariantConstraint("DIL", kTypeIntegral, kMaxBit8),
        VariantConstraint("DI", kTypeIntegral, kMaxBit16),
        VariantConstraint("EDI", kTypeIntegral, kMaxBit32),
        VariantConstraint("RDI", kTypeIntegral, kMaxBit64),
    }),
    // ... RSI, RDX, RCX, R8, R9, XMM0-XMM7
};
```

**Sources:** [lib/Arch/X86_64_SysV.cpp:20-74]()

### Struct Splitting

If a struct can be completely split across available registers, it is allocated greedily. Otherwise, the entire struct is passed on the stack:

```cpp
if (auto allocation = alloc_param.TryRegisterAllocate(*param_type)) {
  // Struct split across registers succeeded
  for (const auto &param_decl : allocation.getValue()) {
    // Populate parameter_declarations with split fields
  }
} else {
  // Allocate entire struct on stack
  declaration.mem_offset = static_cast<int64_t>(stack_offset);
  declaration.mem_reg = rsp_reg;
  stack_offset += dl.getTypeAllocSize(argument.getType());
}
```

**Sources:** [lib/Arch/X86_64_SysV.cpp:388-428]()

### Return Value Allocation

Return values follow this strategy:

1. **Integers ≤ 64 bits**: `RAX`
2. **Integers ≤ 128 bits**: `RDX:RAX`
3. **Integers ≤ 192 bits**: `RCX:RDX:RAX`
4. **Float/Double**: `XMM0`
5. **X87 Long Double**: `ST0`
6. **Structs**: Attempt register splitting over `RAX, RDX, RCX, XMM0, XMM1, ST0, ST1`. Fall back to RVO if splitting fails.

**Sources:** [lib/Arch/X86_64_SysV.cpp:194-345]()

### Return Stack Pointer

For X86_64_SysV, the return address is always at `[RSP]` on function entry, so:

```cpp
fdecl.return_stack_pointer_offset = 8;
fdecl.return_stack_pointer = arch->RegisterByName("RSP");
fdecl.return_address.mem_reg = fdecl.return_stack_pointer;
fdecl.return_address.mem_offset = 0;
```

**Sources:** [lib/Arch/X86_64_SysV.cpp:176-191]()

## AVX and AVX512 Extension Handling

The `ApplyX86Ext` function dynamically extends register constraints to include larger vector registers when AVX or AVX512 is enabled:

```cpp
std::vector<RegisterConstraint>
ApplyX86Ext(const std::vector<RegisterConstraint> &constraints,
            remill::ArchName arch_name);
```

For each `XMM*` constraint, it adds `YMM*` (256-bit) for AVX and `ZMM*` (512-bit) for AVX512:

```cpp
if (is_avx) {
  ret.push_back(RegisterConstraint({
      VariantConstraint("XMM" + reg_num_str, kTypeFloatOrVec, kMaxBit128),
      VariantConstraint("YMM" + reg_num_str, kTypeFloatOrVec, kMaxBit256),
  }));
} else if (is_avx512) {
  ret.push_back(RegisterConstraint({
      VariantConstraint("XMM" + reg_num_str, kTypeFloatOrVec, kMaxBit128),
      VariantConstraint("YMM" + reg_num_str, kTypeFloatOrVec, kMaxBit256),
      VariantConstraint("ZMM" + reg_num_str, kTypeFloatOrVec, kMaxBit512),
  }));
}
```

This allows the same constraint table to work across `kArchAMD64`, `kArchAMD64_AVX`, and `kArchAMD64_AVX512`.

**Sources:** [lib/Arch/Arch.cpp:253-308]()

### SelectX86Constraint Helper

The `SelectX86Constraint` function chooses the appropriate constraint table based on architecture:

```cpp
const std::vector<RegisterConstraint> &
SelectX86Constraint(remill::ArchName arch_name,
                    const std::vector<RegisterConstraint> &basic,
                    const std::vector<RegisterConstraint> &avx,
                    const std::vector<RegisterConstraint> &avx512) {
  switch (arch_name) {
    case remill::kArchX86:
    case remill::kArchAMD64: return basic;
    case remill::kArchX86_AVX:
    case remill::kArchAMD64_AVX: return avx;
    default: return avx512;
  }
}
```

Concrete calling conventions use this to initialize their constraint members:

```cpp
X86_64_SysV::X86_64_SysV(const remill::Arch *arch)
    : CallingConvention(llvm::CallingConv::X86_64_SysV, arch),
      parameter_register_constraints(SelectX86Constraint(
          arch->arch_name, kParamRegConstraints, kAVXParamRegConstraints,
          kAVX512ParamRegConstraints)),
      // ...
```

**Sources:** [lib/Arch/Arch.cpp:310-323](), [lib/Arch/X86_64_SysV.cpp:148-155]()

## Integration with Function Lifting

The `FunctionLifter` uses the calling convention system when calling functions:

```mermaid
flowchart LR
    VISIT_CALL["VisitDirectFunctionCall()<br/>VisitIndirectFunctionCall()"]
    
    CALL_FUNC["CallFunction()<br/>Get CallableDecl"]
    
    GET_TYPE["TryGetTargetFunctionType()<br/>Query TypeProvider"]
    
    CALL_DECL["CallCallableDecl()<br/>Generate LLVM IR"]
    
    ALLOC_SIG["decl.CallFromLiftedBlock()<br/>Uses FunctionDecl ABI info"]
    
    GEN_IR["Generate parameter loads<br/>Generate call instruction<br/>Generate return value stores"]
    
    VISIT_CALL --> CALL_FUNC
    CALL_FUNC --> GET_TYPE
    GET_TYPE --> CALL_DECL
    CALL_DECL --> ALLOC_SIG
    ALLOC_SIG --> GEN_IR
```

**Diagram: Calling Convention Usage in Function Lifting**

When the lifter encounters a function call instruction, it:

1. Queries the `TypeProvider` for a `CallableDecl` (which contains a `FunctionDecl`)
2. Uses `FunctionDecl.params` to know which registers/stack slots to load arguments from
3. Generates the call instruction
4. Uses `FunctionDecl.returns` to know which registers/stack slots to store return values to

The `CallableDecl::CallFromLiftedBlock` method encapsulates this logic:

```cpp
llvm::Value *CallableDecl::CallFromLiftedBlock(
    llvm::Value *dest_func,
    const TypeDictionary &types,
    const remill::IntrinsicTable &intrinsics,
    llvm::BasicBlock *block,
    llvm::Value *state_ptr,
    llvm::Value *mem_ptr);
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:592-617](), [lib/Lifters/FunctionLifter.cpp:622-678](), [include/anvill/Declarations.h]() (not provided, inferred)

## Parameter Name Recovery

The `TryRecoverParamNames` function attempts to extract parameter names from debug information or falls back to synthetic names:

```cpp
std::vector<std::string> TryRecoverParamNames(const llvm::Function &function) {
  std::vector<std::string> param_names;
  
  // First, try argument.hasName()
  for (auto &param : function.args()) {
    if (param.hasName()) {
      param_names.push_back(param.getName().str());
    } else {
      param_names.push_back("param" + std::to_string(i));
    }
  }
  
  // Then, scan for DbgDeclareInst and DbgValueInst
  for (auto &inst : block) {
    if (auto debug_inst = llvm::dyn_cast<llvm::DbgInfoIntrinsic>(&inst)) {
      // Extract DILocalVariable and update param_names
    }
  }
  
  return param_names;
}
```

This allows generated code to use meaningful parameter names when available.

**Sources:** [lib/Arch/Arch.cpp:198-249]()

## Summary

The Calling Convention System provides:

| Component | Purpose |
|-----------|---------|
| `CallingConvention` | Abstract base class defining ABI interface |
| `RegisterConstraint` | Models register variants with type/size constraints |
| `AllocationState` | Tracks register usage during allocation |
| `AllocateSignature` | Core method producing `FunctionDecl` from `llvm::Function` |
| Factory methods | Instantiate architecture-specific implementations |
| `ApplyX86Ext` | Extends constraints for AVX/AVX512 |

The system supports nine concrete calling conventions across X86, AMD64, AArch32, AArch64, and SPARC architectures, handling parameter/return allocation, struct splitting, RVO, and extension registers.

**Sources:** [lib/Arch/Arch.h:123-182](), [lib/Arch/Arch.cpp:45-323](), [lib/Arch/X86_C.cpp](), [lib/Arch/X86_64_SysV.cpp]()

---

# Page: LLVM Pass Pipeline

# LLVM Pass Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Passes/BranchRecovery.h](include/anvill/Passes/BranchRecovery.h)
- [include/anvill/Passes/RemoveUnusedBranchHints.h](include/anvill/Passes/RemoveUnusedBranchHints.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/TransformRemillJumpIntrinsics.cpp](lib/Passes/TransformRemillJumpIntrinsics.cpp)

</details>



## Purpose and Scope

The LLVM Pass Pipeline orchestrates the transformation of raw lifted LLVM IR into optimized, readable code through the `OptimizeModule` function. This document describes the pass manager architecture, analysis registration, and the three-phase optimization strategy implemented in [lib/Optimize.cpp](). 

For information about the lifting process that produces the input to this pipeline, see [LLVM IR Lifting](#4.3). For details about specific custom transformation passes, see [Custom LLVM Passes](#7.2) and [Stack Frame Recovery](#7.3).

## Pass Manager Architecture

The optimization pipeline uses LLVM's new pass manager infrastructure, which organizes passes and analyses hierarchically across different IR granularities (module, CGSCC, function, loop).

### Manager Hierarchy

```mermaid
graph TB
    PB["PassBuilder<br/>(pb)"]
    MPM["ModulePassManager<br/>(mpm)"]
    MAM["ModuleAnalysisManager<br/>(mam)"]
    CAM["CGSCCAnalysisManager<br/>(cam)"]
    FAM["FunctionAnalysisManager<br/>(fam)"]
    LAM["LoopAnalysisManager<br/>(lam)"]
    
    PB -->|"registerModuleAnalyses()"| MAM
    PB -->|"registerCGSCCAnalyses()"| CAM
    PB -->|"registerFunctionAnalyses()"| FAM
    PB -->|"registerLoopAnalyses()"| LAM
    
    PB -->|"crossRegisterProxies()"| LAM
    PB -->|"crossRegisterProxies()"| FAM
    PB -->|"crossRegisterProxies()"| CAM
    PB -->|"crossRegisterProxies()"| MAM
    
    MPM -->|"run(module, mam)"| MAM
    
    MAM -.->|"proxy to"| FAM
    FAM -.->|"proxy to"| LAM
    MAM -.->|"proxy to"| CAM
    
    style PB fill:#f9f9f9
    style MPM fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:143-154](), [lib/Optimize.cpp:234]()

The `PassBuilder` (`pb`) initializes and connects four analysis managers that operate at different IR levels:
- **ModuleAnalysisManager** (`mam`): Module-level analyses
- **CGSCCAnalysisManager** (`cam`): Call graph SCC analyses  
- **FunctionAnalysisManager** (`fam`): Function-level analyses
- **LoopAnalysisManager** (`lam`): Loop-level analyses

The `crossRegisterProxies` call at [lib/Optimize.cpp:234]() establishes bidirectional communication between these managers, enabling function passes to query module-level analyses and vice versa.

### Custom Analysis Registration

```mermaid
graph LR
    FAM["FunctionAnalysisManager"]
    BA["BranchAnalysis"]
    JTA["JumpTableAnalysis"]
    EL["EntityLifter"]
    
    FAM -->|"registerPass([&] { return ...})"| BA
    FAM -->|"registerPass([&] { return ...})"| JTA
    EL -->|"lifter reference"| JTA
    
    style FAM fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:156-157]()

Anvill registers two custom analyses with the function analysis manager:

| Analysis | Purpose | Dependencies |
|----------|---------|--------------|
| `BranchAnalysis` | Analyzes branch conditions and flag computations | None |
| `JumpTableAnalysis` | Detects and analyzes jump table patterns | Requires `EntityLifter` reference |

These analyses are used by later transformation passes to perform architecture-aware optimizations.

## Three-Phase Optimization Strategy

The optimization pipeline implements a three-phase strategy designed specifically for lifted binary code:

### Phase 1: Preparation (Module-Level Cleanup)

```mermaid
graph LR
    START["Raw Lifted Module"]
    
    START -->|"GlobalOptPass"| GOPT["Optimize globals"]
    GOPT -->|"GlobalDCEPass"| GDCE["Remove dead globals"]
    GDCE -->|"StripDeadDebugInfoPass"| STRIP["Remove debug info"]
    
    STRIP --> FPM["Function Pass Manager<br/>(Phase 2)"]
    
    style START fill:#f9f9f9
    style FPM fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:163-165]()

Phase 1 performs module-level cleanup operations:
- **Line 163**: `GlobalOptPass` - Optimizes global variables and initializers
- **Line 164**: `GlobalDCEPass` - Removes dead global declarations
- **Line 165**: `StripDeadDebugInfoPass` - Cleans up unused debug metadata

This phase also performs preparatory work at [lib/Optimize.cpp:112-133]():
- Materializes lazy-loaded functions
- Removes `llvm.used` and `llvm.compiler.used` globals
- Erases `__anvill_memory_pointer_escape` function calls
- Verifies module correctness

### Phase 2: Main Optimization (Function-Level Transformations)

This is the largest phase, containing both standard LLVM optimizations and Anvill-specific transformations. The passes are carefully ordered to enable each other.

#### Standard LLVM Optimizations

```mermaid
graph TB
    FPM_START["FunctionPassManager Start"]
    
    FPM_START --> DCE1["DCEPass"]
    DCE1 --> SCCP["SCCPPass<br/>(Sparse Conditional<br/>Constant Propagation)"]
    SCCP --> SROA1["SROAPass<br/>(Scalar Replacement<br/>of Aggregates)"]
    SROA1 --> ECSE["EarlyCSEPass<br/>(Early Common<br/>Subexpr Elimination)"]
    ECSE --> BDCE["BDCEPass<br/>(Bit-tracking DCE)"]
    BDCE --> SCFG1["SimplifyCFGPass"]
    SCFG1 --> SCFG2["SimplifyCFGPass"]
    SCFG2 --> ICOMB1["InstCombinePass"]
    
    style FPM_START fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:169-186]()

Notable observations:
- **Lines 171, 178, 184**: Sinking passes are commented out due to performance issues with LLVM 14
- **Line 174**: `NewGVNPass` is disabled due to bugs with specific functions
- **Line 182**: Double `SimplifyCFGPass` invocation to maximize CFG simplification

#### Remill Intrinsic Lowering

```mermaid
graph TB
    A["AddSinkSelectionsIntoBranchTargets"]
    B["AddRemoveUnusedFPClassificationCalls"]
    C["AddRemoveDelaySlotIntrinsics"]
    D["AddRemoveErrorIntrinsics"]
    E["AddLowerRemillMemoryAccessIntrinsics"]
    F["AddRemoveCompilerBarriers"]
    G["AddLowerTypeHintIntrinsics"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    
    G --> ICOMB2["InstCombinePass"]
```

**Sources:** [lib/Optimize.cpp:188-201]()

These passes lower Remill-specific intrinsics and remove architecture-specific artifacts:
- **Line 188**: Sink select instructions into branch targets for better readability
- **Line 189**: Remove unused floating-point classification calls
- **Line 190**: Remove delay slot intrinsics (SPARC, MIPS)
- **Line 191**: Remove error-reporting intrinsics
- **Line 192**: Lower memory access intrinsics to standard loads/stores
- **Line 193**: Remove compiler barrier intrinsics
- **Line 194**: Lower type hint intrinsics

#### Stack Frame Recovery

```mermaid
graph TB
    DCE2["DCEPass"]
    MASKS["AddConvertMasksToCasts"]
    SINK2["AddSinkSelectionsIntoBranchTargets"]
    TRIVIAL["AddRemoveTrivialPhisAndSelects"]
    DCE3["DCEPass"]
    SP_EXPRS["AddRemoveStackPointerCExprs"]
    BASIC_SF["AddRecoverBasicStackFrame"]
    SPLIT_SF["AddSplitStackFrameAtReturnAddress"]
    SROA2["SROAPass"]
    
    DCE2 --> MASKS
    MASKS --> SINK2
    SINK2 --> TRIVIAL
    TRIVIAL --> DCE3
    DCE3 --> SP_EXPRS
    SP_EXPRS --> BASIC_SF
    BASIC_SF --> SPLIT_SF
    SPLIT_SF --> SROA2
    
    style SP_EXPRS fill:#f9f9f9
    style BASIC_SF fill:#f9f9f9
    style SPLIT_SF fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:202-219]()

Stack frame recovery is performed in three stages:
1. **Line 210**: `AddConvertMasksToCasts` - Fixes truncated PC/SP offsets that appear as large 32-bit values
2. **Line 216**: `AddRemoveStackPointerCExprs` - Removes complex constant expressions involving the stack pointer
3. **Line 217**: `AddRecoverBasicStackFrame` - Identifies stack frame structure
4. **Line 218**: `AddSplitStackFrameAtReturnAddress` - Separates return address from frame
5. **Line 219**: `SROAPass` - Promotes recovered stack slots to SSA registers

Each pass receives `options.stack_frame_recovery_options` configuration.

#### Cross-Reference Resolution

```mermaid
graph TB
    SHIFTS["AddCombineAdjacentShifts"]
    ADDR_ENT["AddConvertAddressesToEntityUses"]
    BRANCH_REC["AddBranchRecovery"]
    SWITCH_LOW["AddLowerSwitchIntrinsics"]
    
    XR["EntityCrossReferenceResolver<br/>(xr)"]
    MP["MemoryProvider<br/>(mp)"]
    PC_META["pc_metadata_id"]
    
    SHIFTS --> ADDR_ENT
    ADDR_ENT --> BRANCH_REC
    BRANCH_REC --> SWITCH_LOW
    
    XR -.->|"used by"| ADDR_ENT
    PC_META -.->|"used by"| ADDR_ENT
    MP -.->|"used by"| SWITCH_LOW
    
    style XR fill:#f9f9f9
    style MP fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:222-232](), [lib/Optimize.cpp:110]()

Critical transformations that resolve symbolic addresses to concrete entities:
- **Line 229**: `AddConvertAddressesToEntityUses` - Replaces numeric addresses with references to lifted functions/globals using `EntityCrossReferenceResolver`
- **Line 230**: `AddBranchRecovery` - Recovers high-level branch conditions from flag computations
- **Line 232**: `AddLowerSwitchIntrinsics` - Lowers switch intrinsics using `MemoryProvider` for jump table data

The `EntityCrossReferenceResolver` (`xr`) is initialized at [lib/Optimize.cpp:110]() and provides address-to-entity mappings.

### Phase 3: Finalization (Cleanup and Final Optimizations)

```mermaid
graph TB
    SECOND_FPM["Second FunctionPassManager"]
    
    TRANS_JUMP["AddTransformRemillJumpIntrinsics"]
    REM_RET["AddRemoveRemillFunctionReturns"]
    CONV_RA["AddConvertSymbolicReturnAddress<br/>ToConcreteReturnAddress"]
    LOW_UNDEF["AddLowerRemillUndefinedIntrinsics"]
    REM_HINTS["AddRemoveFailedBranchHints"]
    NEWGVN["NewGVNPass"]
    SPREAD_PC["AddSpreadPCMetadata"]
    STATS["CodeQualityStatCollector"]
    XOR_CMP["AddConvertXorsToCmps"]
    DCE_FINAL["DCEPass"]
    
    SECOND_FPM --> TRANS_JUMP
    TRANS_JUMP --> REM_RET
    REM_RET --> CONV_RA
    CONV_RA --> LOW_UNDEF
    LOW_UNDEF --> REM_HINTS
    REM_HINTS --> NEWGVN
    NEWGVN --> SPREAD_PC
    SPREAD_PC --> STATS
    STATS --> XOR_CMP
    XOR_CMP --> DCE_FINAL
    
    style SECOND_FPM fill:#f9f9f9
    style NEWGVN fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:239-254]()

Phase 3 performs final cleanup and optimizations:

| Pass | Line | Purpose |
|------|------|---------|
| `AddTransformRemillJumpIntrinsics` | 241 | Transforms `__remill_jump` to `__remill_function_return` for detected returns |
| `AddRemoveRemillFunctionReturns` | 242 | Removes Remill function return intrinsics |
| `AddConvertSymbolicReturnAddressToConcreteReturnAddress` | 243 | Converts symbolic return addresses |
| `AddLowerRemillUndefinedIntrinsics` | 244 | Lowers undefined value intrinsics |
| `AddRemoveFailedBranchHints` | 245 | Removes unused branch hint intrinsics |
| `NewGVNPass` | 246 | Global value numbering for final optimizations |
| `AddSpreadPCMetadata` | 247 | Propagates PC metadata to instructions |
| `CodeQualityStatCollector` | 248 | Collects metrics on code quality |
| `AddConvertXorsToCmps` | 249 | Converts `(expr ^ 1)` patterns to comparisons |
| `DCEPass` | 250 | Final dead code elimination |

**Sources:** [lib/Optimize.cpp:239-250]()

The second function pass manager runs after all entity resolution is complete, enabling final transformations that depend on fully resolved cross-references.

### Post-Pipeline Cleanup

```mermaid
graph LR
    PIPELINE_END["Pipeline Complete"]
    CHECK_PC["Check should_remove_anvill_pc"]
    REPLACE["Replace __anvill_pc with null"]
    CLEAR["Clear Analysis Managers"]
    VERIFY["Verify Module"]
    DONE["Optimized Module"]
    
    PIPELINE_END --> CHECK_PC
    CHECK_PC -->|"true"| REPLACE
    REPLACE --> CLEAR
    CHECK_PC -->|"false"| CLEAR
    CLEAR --> VERIFY
    VERIFY --> DONE
    
    style PIPELINE_END fill:#f9f9f9
    style DONE fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:257-272]()

Final cleanup operations:
- **Lines 257-263**: Optionally removes all uses of `__anvill_pc` symbolic program counter by replacing with null
- **Lines 266-270**: Manually clears all analysis managers to prevent ASAN failures in destructors
- **Line 272**: Final module verification

## Pass Ordering Rationale

The pass ordering in `OptimizeModule` follows several key principles:

### Dependency-Driven Ordering

1. **Lowering before optimization**: Remill intrinsics are lowered (Phase 2, lines 188-194) before heavy optimization begins, enabling standard LLVM passes to work with normal IR
2. **Stack analysis before entity resolution**: Stack frame recovery (lines 216-218) occurs before address-to-entity conversion (line 229), as stack accesses need to be identified first
3. **Entity resolution before finalization**: Cross-reference resolution completes in Phase 2 before Phase 3's transformations that depend on resolved entities

### Repeated Patterns

Several passes appear multiple times with specific purposes:
- **SimplifyCFGPass** (lines 182, 185): Run twice to maximize control flow simplification
- **DCEPass** (lines 169, 201, 215, 250): Applied after major transformations to clean up dead code
- **SROAPass** (lines 179, 202, 219): Promotes aggregates after different transformation stages
- **InstCombinePass** (lines 186, 200): Canonicalizes instructions after groups of transformations

### Disabled Passes

Several passes are explicitly disabled with comments explaining why:

| Pass | Location | Reason |
|------|----------|--------|
| `SinkingPass` | Lines 171, 178, 184 | Extremely slow with LLVM 14 |
| `DSEPass` | Line 178 | Extremely slow with LLVM 14 |
| `NewGVNPass` | Line 174 | Bugs with specific functions (e.g., `____strtold_l_internal`) |
| `HoistUsersOfSelectsAndPhis` | Line 198 | Issues with ARM64 `SMIME_write_ASN1` function |

**Sources:** [lib/Optimize.cpp:171](), [lib/Optimize.cpp:174](), [lib/Optimize.cpp:178](), [lib/Optimize.cpp:184](), [lib/Optimize.cpp:196-198]()

## Integration with Lifter and Providers

The optimization pipeline is tightly integrated with Anvill's lifting infrastructure:

```mermaid
graph TB
    EL["EntityLifter<br/>(lifter)"]
    OPTS["LifterOptions"]
    MP["MemoryProvider"]
    XR["EntityCrossReferenceResolver<br/>(xr)"]
    
    MODULE["llvm::Module"]
    OPT_FUNC["OptimizeModule(lifter, module)"]
    
    EL -->|"Options()"| OPTS
    EL -->|"MemoryProvider()"| MP
    EL -->|"constructor arg"| XR
    
    EL --> OPT_FUNC
    MODULE --> OPT_FUNC
    
    OPTS -.->|"stack_frame_recovery_options"| STACK_PASSES["Stack Frame Passes"]
    OPTS -.->|"pc_metadata_name"| PC_META["PC Metadata Tracking"]
    OPTS -.->|"should_remove_anvill_pc"| PC_CLEANUP["__anvill_pc Cleanup"]
    
    MP -.->|"used by"| SWITCH_LOW["LowerSwitchIntrinsics"]
    XR -.->|"used by"| ADDR_CONV["ConvertAddressesToEntityUses"]
    XR -.->|"used by"| TRANS_JUMP["TransformRemillJumpIntrinsics"]
    
    style EL fill:#f9f9f9
    style OPT_FUNC fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:105-110](), [lib/Optimize.cpp:137-141]()

### EntityLifter Dependency

The `OptimizeModule` function signature at [lib/Optimize.cpp:105]() takes an `EntityLifter` reference, providing access to:

- **LifterOptions**: Configuration options including stack frame recovery settings, PC metadata name, and cleanup flags
- **MemoryProvider**: Interface for querying binary memory contents (used by `AddLowerSwitchIntrinsics`)
- **Architecture information**: Used indirectly through the cross-reference resolver

### CrossReferenceResolver

The `EntityCrossReferenceResolver` is initialized at [lib/Optimize.cpp:110]() and provides:

- **Address-to-entity mapping**: Resolves numeric addresses to `FunctionDecl` and `VariableDecl` references
- **Return address detection**: Identifies return address values for the `TransformRemillJumpIntrinsics` pass
- **Symbol resolution**: Used by various passes to replace addresses with symbolic references

### Configuration Flow

Configuration flows from `LifterOptions` to specific passes:

```mermaid
graph TB
    LO["LifterOptions"]
    SFRO["stack_frame_recovery_options"]
    PCM["pc_metadata_name"]
    SRPC["should_remove_anvill_pc"]
    
    LO --> SFRO
    LO --> PCM
    LO --> SRPC
    
    SFRO -->|"passed to"| RSP["AddRemoveStackPointerCExprs"]
    SFRO -->|"passed to"| RBF["AddRecoverBasicStackFrame"]
    SFRO -->|"passed to"| SSF["AddSplitStackFrameAtReturnAddress"]
    
    PCM -->|"converted to MD kind ID"| PCID["pc_metadata_id"]
    PCID -->|"passed to"| ACE["AddConvertAddressesToEntityUses"]
    PCID -->|"passed to"| SPM["AddSpreadPCMetadata"]
    
    SRPC -->|"checked at"| CLEANUP["Post-pipeline __anvill_pc cleanup"]
    
    style LO fill:#f9f9f9
    style SFRO fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:137-141](), [lib/Optimize.cpp:216-218](), [lib/Optimize.cpp:229](), [lib/Optimize.cpp:247](), [lib/Optimize.cpp:257-263]()

The `pc_metadata_name` from options is converted to an LLVM metadata kind ID at [lib/Optimize.cpp:138-141]() and passed to passes that propagate or query program counter information.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [include/anvill/Passes/BranchRecovery.h](include/anvill/Passes/BranchRecovery.h)
- [include/anvill/Passes/RemoveUnusedBranchHints.h](include/anvill/Passes/RemoveUnusedBranchHints.h)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [lib/Passes/TransformRemillJumpIntrinsics.cpp](lib/Passes/TransformRemillJumpIntrinsics.cpp)

</details>



This page covers advanced implementation details and specialized features of Anvill for users who need a deep understanding of its internals. Topics include the type encoding scheme used for specification serialization, custom LLVM transformation passes, and stack frame recovery techniques.

For information about the overall decompilation pipeline, see [Decompilation Pipeline](#4). For details on the Python frontend's type system, see [Type System](#5.1). For details on the C++ backend lifting system, see [Lifting System](#6.2).

## Overview

Anvill implements several sophisticated subsystems that enable accurate binary-to-LLVM lifting and optimization:

- **Type Encoding Scheme**: A compact ASCII format for representing recursive types in JSON specifications
- **Custom LLVM Passes**: Specialized transformations for lifted code that standard LLVM passes cannot handle
- **Stack Frame Recovery**: Techniques for reconstructing high-level stack frame structure from low-level memory operations

These advanced features distinguish Anvill from simpler lifting tools and enable it to produce more readable, analyzable LLVM IR.

## Type Encoding System

Anvill uses a custom ASCII-based encoding to represent types as strings in JSON specifications. This encoding supports recursive type definitions (e.g., linked lists, trees) while remaining compact and human-readable.

### Encoding Format

The type encoding uses single-character codes for fundamental types, with special syntax for composite types:

| Category | Syntax | Example | Meaning |
|----------|--------|---------|---------|
| Fundamental | Single character | `i` | `int32_t` |
| Pointer | `*` | `*i` | Pointer to `int32_t` |
| Vector | `<type x count>` | `<Bx8>` | Vector of 8 `uint8_t` |
| Array | `[type x count]` | `[ix4]` | Array of 4 `int32_t` |
| Structure | `{types...}` | `{ii}` | Struct with two integers |
| Function | `(params...return)` | `(iii)` | Function taking int, returning int |
| Identified | `=N{...}` and `%N` | `=0{*%0i}` | Recursive structure (linked list) |

### Identified Structures for Recursion

The encoding supports recursive types through identified structures using `=N` for definition and `%N` for reference:

```
=0{*%0i}
```

This represents a linked list node: a structure identified as `0` containing a pointer to itself (`*%0`) and an integer (`i`).

```mermaid
graph LR
    subgraph "Python Layer"
        Type[Type Classes<br/>IntegerType<br/>PointerType<br/>StructureType]
        Serialize["serialize() method"]
    end
    
    subgraph "Serialization Boundary"
        TypeString["Type String Encoding<br/>'i', '*i', '=0{*%0i}'"]
    end
    
    subgraph "C++ Layer"
        Parser["Type Parser<br/>anvill/Type.h"]
        LLVMType["llvm::Type*<br/>llvm::FunctionType*"]
    end
    
    Type --> Serialize
    Serialize --> TypeString
    TypeString --> Parser
    Parser --> LLVMType
    
    style TypeString fill:#f9f9f9
```

**Sources:** [docs/TypeEncoding.md:1-138]()

For complete details on the type encoding format including endianness, fundamental types, and complex examples, see [Type Encoding Scheme](#7.1).

## Custom LLVM Transformation Passes

Anvill implements numerous custom LLVM passes to transform lifted code into more readable and analyzable form. These passes address patterns specific to binary lifting that standard LLVM optimizations cannot handle.

### Pass Categories

The custom passes fall into several categories:

**Control Flow Recovery**
- `TransformRemillJumpIntrinsics`: Converts `__remill_jump` intrinsics to `__remill_function_return` when the target is a return address
- `BranchRecovery`: Recovers high-level branch conditions from flag computations
- `RemoveRemillFunctionReturns`: Simplifies function return sequences
- `LowerSwitchIntrinsics`: Converts switch table intrinsics to LLVM switch instructions

**Memory and Address Operations**
- `ConvertAddressesToEntityUses`: Replaces constant addresses with direct references to functions/variables
- `LowerRemillMemoryAccessIntrinsics`: Simplifies memory access intrinsics
- `ConvertMasksToCasts`: Converts truncating masks to explicit casts

**Stack Frame Recovery**
- `SplitStackFrameAtReturnAddress`: Splits stack allocations at return address boundaries
- `RecoverBasicStackFrame`: Reconstructs local variables and parameters from stack operations
- `RemoveStackPointerCExprs`: Simplifies stack pointer calculations

**Cleanup and Simplification**
- `RemoveUnusedBranchHints`: Removes unused branch hint intrinsics
- `LowerRemillUndefinedIntrinsics`: Converts undefined value intrinsics to LLVM `undef`
- `RemoveErrorIntrinsics`: Removes error handling intrinsics
- `SpreadPCMetadata`: Propagates program counter metadata for debugging

### Pass Orchestration

The optimization pipeline in `OptimizeModule` applies passes in three phases:

```mermaid
graph TB
    subgraph "Phase 1: Preparation"
        MAT["materializeAll<br/>Remove lazy loaded code"]
        CLEANUP["Remove llvm.used<br/>Remove llvm.compiler.used"]
        ESCAPE["Remove __anvill_memory_escape"]
    end
    
    subgraph "Phase 2: Main Optimization"
        GLOBAL["GlobalOptPass<br/>GlobalDCEPass"]
        STD["Standard Passes<br/>DCEPass, SCCPPass<br/>SROAPass, EarlyCSEPass<br/>BDCEPass, SimplifyCFGPass"]
        CUSTOM1["Custom Anvill Passes<br/>RemoveUnusedFPClassification<br/>RemoveDelaySlotIntrinsics<br/>LowerRemillMemoryAccessIntrinsics"]
        STACK["Stack Frame Recovery<br/>RemoveStackPointerCExprs<br/>RecoverBasicStackFrame<br/>SplitStackFrameAtReturnAddress"]
        XREF["Cross-Reference Resolution<br/>ConvertAddressesToEntityUses<br/>BranchRecovery"]
        SWITCH["LowerSwitchIntrinsics"]
    end
    
    subgraph "Phase 3: Finalization"
        JUMPS["TransformRemillJumpIntrinsics"]
        RETURNS["RemoveRemillFunctionReturns"]
        UNDEF["LowerRemillUndefinedIntrinsics"]
        HINTS["RemoveFailedBranchHints"]
        GVN["NewGVNPass"]
        METADATA["SpreadPCMetadata"]
    end
    
    MAT --> CLEANUP
    CLEANUP --> ESCAPE
    ESCAPE --> GLOBAL
    GLOBAL --> STD
    STD --> CUSTOM1
    CUSTOM1 --> STACK
    STACK --> XREF
    XREF --> SWITCH
    SWITCH --> JUMPS
    JUMPS --> RETURNS
    RETURNS --> UNDEF
    UNDEF --> HINTS
    HINTS --> GVN
    GVN --> METADATA
    
    style STACK fill:#f9f9f9
    style XREF fill:#f9f9f9
    style JUMPS fill:#f9f9f9
```

**Sources:** [lib/Optimize.cpp:105-273]()

### TransformRemillJumpIntrinsics Example

This pass illustrates the sophistication of Anvill's custom transformations. It identifies when `__remill_jump` intrinsics actually represent function returns (rather than arbitrary jumps) by analyzing whether the target address is derived from a return address:

```mermaid
graph TB
    subgraph "Detection Logic"
        CALL["CallBase to __remill_jump"]
        TARGET["Extract PC argument"]
        QUERY["QueryReturnAddress"]
        CHECK{"Is Return Address?"}
    end
    
    subgraph "Analysis Methods"
        RA["IsReturnAddress<br/>Direct llvm.returnaddress"]
        PTOI["PtrToIntOperator<br/>Cast from __anvill_ra"]
        XREF["CrossReferenceFolder<br/>Magic return address value"]
    end
    
    subgraph "Transformation"
        REPLACE["Replace with<br/>__remill_function_return"]
        UNDEF["Set state pointer to undef"]
        DELETE["Delete if no other uses"]
    end
    
    CALL --> TARGET
    TARGET --> QUERY
    QUERY --> CHECK
    CHECK -->|Yes| REPLACE
    CHECK -->|No| SKIP["Keep as __remill_jump"]
    
    QUERY --> RA
    QUERY --> PTOI
    QUERY --> XREF
    
    REPLACE --> UNDEF
    UNDEF --> DELETE
    
    style CHECK fill:#f9f9f9
```

**Sources:** [lib/Passes/TransformRemillJumpIntrinsics.cpp:86-212]()

For detailed documentation of each custom pass, see [Custom LLVM Passes](#7.2).

## Stack Frame Recovery

Stack frame recovery reconstructs high-level abstractions (local variables, parameters, return addresses) from low-level `alloca` instructions and memory operations in lifted code. This is one of Anvill's most complex transformations.

### The Challenge

Lifted code initially represents the entire stack as a single large `alloca` instruction of a structure type. All stack accesses are `getelementptr` operations with constant or variable offsets. The goal is to split this into semantically meaningful pieces.

### Two-Phase Approach

**Phase 1: SplitStackFrameAtReturnAddress**

This pass identifies where the return address is stored on the stack and splits the monolithic stack frame into three separate allocations:

1. **Above return address**: Function parameters (if stack grows down) or local variables (if stack grows up)
2. **At return address**: The return address storage location itself
3. **Below return address**: Local variables (if stack grows down) or parameters (if stack grows up)

```mermaid
graph TB
    subgraph "Input: Monolithic Stack"
        ALLOCA["alloca Stack<br/>Large structure type"]
        USES["All uses are GEPs<br/>with constant/variable offsets"]
    end
    
    subgraph "Analysis"
        FIND["FindFixedOffsetUses<br/>Track all uses and offsets"]
        STORE["FindReturnAddressStore<br/>Locate return address"]
        CLASSIFY["Classify uses:<br/>above, at, or below RA"]
    end
    
    subgraph "Output: Split Allocations"
        ABOVE["alloca parameters<br/>(stack grows down)<br/>or alloca locals<br/>(stack grows up)"]
        AT["alloca return_address_loc"]
        BELOW["alloca locals<br/>(stack grows down)<br/>or alloca parameters<br/>(stack grows up)"]
    end
    
    subgraph "Substitution"
        DEMAND["DemandedOffset<br/>Create GEPs to correct offsets"]
        SUBST["SubstituteUse<br/>Replace uses with new allocas"]
    end
    
    ALLOCA --> FIND
    FIND --> STORE
    STORE --> CLASSIFY
    CLASSIFY --> ABOVE
    CLASSIFY --> AT
    CLASSIFY --> BELOW
    
    ABOVE --> DEMAND
    AT --> DEMAND
    BELOW --> DEMAND
    DEMAND --> SUBST
    
    style CLASSIFY fill:#f9f9f9
    style DEMAND fill:#f9f9f9
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:30-641]()

**Phase 2: RecoverBasicStackFrame**

After splitting, this pass (detailed in [Stack Frame Recovery](#7.3)) further refines the allocations, attempting to identify individual local variables and promote them to registers via SROA.

### Architecture-Specific Behavior

The passes respect the `StackFrameRecoveryOptions` configuration, which includes:

- `stack_grows_down`: Whether the stack grows toward lower addresses (x86, ARM) or higher addresses (rare)
- `stack_offset_metadata_name`: Name for annotating instructions with stack offsets
- Architecture-specific return address conventions

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:486-641]()

For complete details on stack frame recovery algorithms and options, see [Stack Frame Recovery](#7.3).

## Roundtrip Testing Methodology

Anvill validates its correctness using roundtrip testing: source code is compiled, decompiled to LLVM IR, recompiled, and the behavior of the original and roundtripped binaries is compared.

### Roundtrip Workflow

```mermaid
graph LR
    subgraph "Original Compilation"
        SRC["Source Code<br/>.c file"]
        CLANG1["clang compile"]
        BIN1["Binary<br/>executable"]
        OUT1["Execution Output<br/>stdout, stderr, retcode"]
    end
    
    subgraph "Decompilation"
        SPEC["anvill spec generation<br/>python -m anvill"]
        JSON["Specification JSON"]
        DECOMP["anvill-decompile-spec"]
        BC["LLVM Bitcode<br/>.bc file"]
    end
    
    subgraph "Recompilation"
        CLANG2["clang compile<br/>-Wno-everything"]
        BIN2["Rebuilt Binary<br/>executable"]
        OUT2["Execution Output<br/>stdout, stderr, retcode"]
    end
    
    subgraph "Validation"
        CMP["Compare Outputs<br/>assertEqual"]
    end
    
    SRC --> CLANG1
    CLANG1 --> BIN1
    BIN1 --> OUT1
    BIN1 --> SPEC
    SPEC --> JSON
    JSON --> DECOMP
    DECOMP --> BC
    BC --> CLANG2
    CLANG2 --> BIN2
    BIN2 --> OUT2
    OUT1 --> CMP
    OUT2 --> CMP
    
    style CMP fill:#f9f9f9
```

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:106-142]()

### Test Execution

The roundtrip test harness:

1. Compiles the original source with `clang` ([bin/Decompile/tests/scripts/roundtrip.py:58-73]())
2. Executes the compiled binary and captures output ([bin/Decompile/tests/scripts/roundtrip.py:116-117]())
3. Generates a specification using `python -m anvill` ([bin/Decompile/tests/scripts/roundtrip.py:75-88]())
4. Decompiles to LLVM bitcode using `anvill-decompile-spec` ([bin/Decompile/tests/scripts/roundtrip.py:91-103]())
5. Recompiles the bitcode with `clang -Wno-everything` ([bin/Decompile/tests/scripts/roundtrip.py:126-129]())
6. Executes the rebuilt binary and captures output
7. Asserts that stdout, stderr, and return code match ([bin/Decompile/tests/scripts/roundtrip.py:136-141]())

This methodology provides strong evidence that Anvill preserves program semantics through the lifting process.

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:1-177]()

## Summary

The advanced topics covered in this section represent the core innovations in Anvill:

- **Type Encoding** enables compact, recursive type specifications
- **Custom LLVM Passes** implement binary-lifting-specific transformations
- **Stack Frame Recovery** reconstructs high-level abstractions from memory operations
- **Roundtrip Testing** validates semantic preservation

These features work together to enable Anvill to produce high-quality, analyzable LLVM IR from binary code.

For implementation details on each topic, see the child pages: [Type Encoding Scheme](#7.1), [Custom LLVM Passes](#7.2), and [Stack Frame Recovery](#7.3).

---

# Page: Type Encoding Scheme

# Type Encoding Scheme

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



This document describes Anvill's custom ASCII-based type encoding format for representing recursive types in specifications. The encoding enables compact, human-readable representation of types including pointers, structures, arrays, vectors, and function signatures. For information about the overall specification format, see [Specification Format](#4.2). For implementation details of the type system classes, see [Type System](#5.1).

## Purpose and Design Principles

The type encoding scheme serves as a serialization format for type information passed between the Python frontend and C++ backend. It must support:

- **Recursive types**: Linked lists, trees, and other self-referential structures
- **Multiple representations**: A given type may have multiple valid encodings
- **Architecture independence**: Endianness inherited from specification architecture, not encoded in type string
- **Compact syntax**: Single-character codes for common types
- **Human readability**: ASCII-based format suitable for JSON embedding

The encoding is used throughout specification documents to describe function parameters, return values, global variables, and memory-resident data.

Sources: [docs/TypeEncoding.md:1-13]()

## Type Encoding Flow Through Anvill

```mermaid
flowchart TB
    subgraph "Python Frontend"
        PyType["Type Classes<br/>(IntegerType, PointerType,<br/>StructureType, etc.)"]
        Serialize["serialize() method<br/>python/anvill/type.py"]
        PyType --> Serialize
    end
    
    subgraph "JSON Specification"
        TypeString["Type String<br/>Examples:<br/>'i' (int32_t)<br/>'*b' (int8_t*)<br/>'{iiii}' (struct)"]
        FuncDecl["Function Declarations<br/>parameters[].type<br/>return_values[].type"]
        VarDecl["Variable Declarations<br/>variables[].type"]
        
        Serialize --> TypeString
        TypeString --> FuncDecl
        TypeString --> VarDecl
    end
    
    subgraph "C++ Backend"
        SpecParse["Specification::DecodeFromPB<br/>lib/Specification.cpp"]
        ProtobufTrans["ProtobufTranslator<br/>lib/Protobuf.cpp"]
        TypeTrans["TypeTranslator<br/>lib/Type.cpp"]
        TypeDict["TypeDictionary<br/>lib/Type.cpp"]
        LLVMType["llvm::Type*<br/>llvm::FunctionType*<br/>llvm::StructType*"]
        
        FuncDecl --> SpecParse
        VarDecl --> SpecParse
        SpecParse --> ProtobufTrans
        ProtobufTrans --> TypeTrans
        TypeTrans --> TypeDict
        TypeDict --> LLVMType
    end
    
    subgraph "Usage"
        ValueDecl["ValueDecl::type<br/>ValueDecl::spec_type"]
        FunctionDecl["FunctionDecl::type<br/>FunctionDecl::spec_type"]
        VariableDecl["VariableDecl::type<br/>VariableDecl::spec_type"]
        
        LLVMType --> ValueDecl
        LLVMType --> FunctionDecl
        LLVMType --> VariableDecl
    end
    
    style TypeString fill:#e1f5ff
    style TypeTrans fill:#ffe1e1
    style LLVMType fill:#e1ffe1
```

**Type Encoding Data Flow**: Type information originates in Python `Type` classes which serialize to compact ASCII strings. These strings are embedded in JSON specifications and parsed by the C++ backend's `ProtobufTranslator`, which uses `TypeTranslator` and `TypeDictionary` to construct LLVM type representations. Each declaration maintains both the original type string (`spec_type`) and the translated LLVM type pointer (`type`).

Sources: [python/anvill/binja/bnfunction.py:1-543](), [lib/Specification.cpp:40-48](), [include/anvill/Declarations.h:59-88]()

## Fundamental Types

Fundamental types use single-character codes representing integers, floating-point values, and special types:

| Encoding | Size (bytes) | C/C++ Equivalent | Description |
|----------|--------------|------------------|-------------|
| `?` | 1 | `_Bool`, `bool` | Boolean value |
| `c` | 1 | `char` | Character (signedness unspecified) |
| `s` | 1 | `signed char` | Signed character |
| `S` | 1 | `unsigned char` | Unsigned character |
| `b` | 1 | `int8_t` | Signed 8-bit integer |
| `B` | 1 | `uint8_t` | Unsigned 8-bit integer |
| `h` | 2 | `int16_t`, `short` | Signed 16-bit integer |
| `H` | 2 | `uint16_t`, `unsigned short` | Unsigned 16-bit integer |
| `w` | 4 | `int24_t` | Signed 24-bit integer |
| `W` | 4 | `uint24_t` | Unsigned 24-bit integer |
| `i` | 4 | `int32_t`, `int` | Signed 32-bit integer |
| `I` | 4 | `uint32_t`, `unsigned` | Unsigned 32-bit integer |
| `l` | 8 | `int64_t`, `long long` | Signed 64-bit integer |
| `L` | 8 | `uint64_t`, `unsigned long long` | Unsigned 64-bit integer |
| `o` | 16 | `int128_t`, `__int128` | Signed 128-bit integer |
| `O` | 16 | `uint128_t`, `__uint128` | Unsigned 128-bit integer |
| `e` | 2 | `float16_t` | IEEE754 half-precision float |
| `f` | 4 | `float` | IEEE754 single-precision float |
| `F` | 8 | `double` | IEEE754 double-precision float |
| `d` | 10 | `long double` | IEEE754 extended precision float |
| `D` | 12 | `long double` | IEEE754 extended precision float (aligned) |
| `M` | 8 | `__m64` | x86 MMX vector type |
| `Q` | 16 | `__float128` | IEEE754 quadruple-precision float |
| `v` | 0 | `void` | Void type (only in pointers/functions) |
| `p` | 1 | (padding) | Explicit padding byte |

Sources: [docs/TypeEncoding.md:15-45]()

## Pointer Types

Pointer types are represented by the `*` character. Pointer size is architecture-dependent (4 bytes for 32-bit architectures, 8 bytes for 64-bit architectures) and specified in the specification's `arch` field.

**Examples:**
- `*b` - Pointer to `int8_t`
- `**b` - Pointer to pointer to `int8_t` (used in `argv`)
- `*v` - Void pointer
- `*{ii}` - Pointer to structure containing two `int32_t` values

The void type (`v`) has no size and cannot be used directly, but is valid as a pointer target type (`*v`) and in function signatures.

Sources: [docs/TypeEncoding.md:50-54](), [docs/SpecificationFormat.md:36-43]()

## Vector Types

Vector types represent SIMD data using angle bracket delimiters. The syntax is:

```
<element_type x count>
```

**Examples:**
- `<Bx8>` - Vector of 8 `uint8_t` values (64-bit MMX-style)
- `<ix4>` - Vector of 4 `int32_t` values (128-bit SSE-style)
- `<fx8>` - Vector of 8 `float` values (256-bit AVX-style)
- `<Lx8>` - Vector of 8 `uint64_t` values (512-bit AVX512-style)

Vector types are used for representing values passed through SIMD registers like XMM, YMM, and ZMM.

Sources: [docs/TypeEncoding.md:56-66]()

## Array Types

Array types use square bracket delimiters with identical syntax to vectors:

```
[element_type x count]
```

**Examples:**
- `[Bx8]` - Array of 8 `uint8_t` values
- `[ix4]` - Array of 4 `int32_t` values
- `[*bx10]` - Array of 10 pointers to `int8_t`

The distinction between arrays and vectors is semantic: arrays represent contiguous memory layouts, while vectors represent values in SIMD registers.

Sources: [docs/TypeEncoding.md:68-75]()

## Structure Types

### Basic Structures

Structure types concatenate element type encodings within curly braces. All structures are **packed** with no implicit padding:

```
{element1 element2 element3 ...}
```

**Examples:**
- `{iiii}` - Structure containing four `int32_t` (16 bytes)
- `{*bL}` - Structure with pointer to `int8_t` and `uint64_t`
- `{{i}[{i}x4]}` - Nested structure with inner struct and array of structs

Padding must be explicit using the `p` type:
- `{ipppL}` - Structure: `int32_t`, 3 padding bytes, `uint64_t` (12 bytes)

### Portability Considerations

The packed structure model eliminates platform-specific padding rules but introduces portability challenges:

- Extended precision floats (`D`) may occupy 10 or 12 bytes depending on x86 vs AMD64
- Explicit padding must match target architecture alignment requirements
- Structure layouts must be carefully specified for cross-architecture compatibility

Sources: [docs/TypeEncoding.md:77-93]()

## Identified Structure Types

Identified structures enable **recursive type definitions** using a two-part mechanism:

1. **Definition**: `=N{...}` assigns integer identifier `N` to a structure
2. **Reference**: `%N` refers back to previously defined structure `N`

Identifiers must be:
- Non-negative integers
- Sequential starting from 0
- Defined before use

### Recursive Structure Example

```mermaid
graph LR
    LinkList["=0{*%0i}"]
    
    subgraph "Breakdown"
        Def["=0"]
        StructStart["{"]
        NextPtr["*%0"]
        Data["i"]
        StructEnd["}"]
    end
    
    LinkList --> Def
    LinkList --> StructStart
    LinkList --> NextPtr
    LinkList --> Data
    LinkList --> StructEnd
    
    Def -.->|"Assigns ID 0"| NextPtr
    NextPtr -.->|"References ID 0"| Def
    
    style Def fill:#e1f5ff
    style NextPtr fill:#ffe1e1
```

**Linked List Structure Encoding**: The encoding `=0{*%0i}` defines identifier 0 as a structure containing a pointer to itself (`*%0`) followed by an integer (`i`). This enables representing recursive data structures like linked lists, binary trees, and graphs.

**Additional Examples:**
- `=0{{i}*%0*%0}` - Binary tree node: data struct, left child pointer, right child pointer
- `=0{i=1{*%0*%1}}` - Graph: integer data with struct containing two pointer types
- `=0{[*%0x10]}` - Structure containing array of 10 pointers to itself

Sources: [docs/TypeEncoding.md:95-108]()

## Function Types

Function types encode parameter types and return type within parentheses:

```
(param1_type param2_type ... return_type)
```

### Function Type Rules

1. **Minimum one parameter**: If no parameters, use `v` (void)
2. **Exactly one return type**: If no return, use `v`
3. **Variadic marker**: `&` before return type indicates variadic arguments
4. **Not pointers**: Function types themselves are not pointers; `*` creates function pointer

```mermaid
graph TB
    subgraph "Function Type Structure"
        OpenParen["'('"]
        Params["Zero or more<br/>parameter types"]
        Variadic["Optional '&'<br/>for variadic"]
        Return["Return type<br/>(required)"]
        CloseParen["')'"]
        
        OpenParen --> Params
        Params --> Variadic
        Variadic --> Return
        Return --> CloseParen
    end
    
    subgraph "Examples"
        Ex1["(vv)<br/>void(void)"]
        Ex2["(vi)<br/>int(void)"]
        Ex3["(&v)<br/>void(...)"]
        Ex4["(i?f)<br/>float(int, bool)"]
        Ex5["(i&f)<br/>float(int, ...)"]
        Ex6["*(ii)<br/>int(*)(int)<br/>function pointer"]
    end
    
    style Variadic fill:#ffe1e1
    style Return fill:#e1ffe1
```

**Function Type Anatomy**: Function types must include at least one parameter type (use `v` if none) and exactly one return type. The variadic marker `&` appears immediately before the return type. Function pointers prepend `*` to the function type.

### Function Type Examples

| Encoding | C Equivalent | C++ Equivalent | Description |
|----------|--------------|----------------|-------------|
| `(vv)` | `void(void)` | `void(void)` | No parameters, no return |
| `(vi)` | `int(void)` | `int(void)` | No parameters, returns int |
| `(&v)` | `void()` | `void(...)` | Variadic, no return |
| `(i?f)` | `float(int, _Bool)` | `float(int, bool)` | Two parameters, float return |
| `(i&f)` | `float(int, ...)` | `float(int, ...)` | Integer and variadic params |
| `*(ii)` | `int(*)(int)` | `int(*)(int)` | Pointer to function |
| `(*bL&v)` | `void(char*, unsigned long long, ...)` | Same | Pointer, integer, variadic |

Sources: [docs/TypeEncoding.md:110-136]()

## Usage in Specification Documents

Type encoding strings appear throughout JSON specifications in multiple contexts:

### Function Parameters and Returns

```json
{
  "functions": [
    {
      "address": 4416,
      "parameters": [
        {
          "register": "RDI",
          "type": "i"
        },
        {
          "register": "RSI", 
          "type": "**b"
        }
      ],
      "return_values": [
        {
          "register": "RAX",
          "type": "i"  
        }
      ]
    }
  ]
}
```

### Global Variables

```json
{
  "variables": [
    {
      "address": 12345,
      "type": "{iL*b}"
    }
  ]
}
```

### Return Address Location

```json
{
  "return_address": {
    "memory": {
      "register": "RSP",
      "offset": 0
    },
    "type": "L"
  }
}
```

Sources: [docs/SpecificationFormat.md:10-69](), [docs/SpecificationFormat.md:280-322]()

## Implementation Architecture

```mermaid
graph TB
    subgraph "Python Serialization<br/>python/anvill/type.py"
        PyIntType["IntegerType.serialize()<br/>Returns: 'b', 'h', 'i', 'l', etc."]
        PyPtrType["PointerType.serialize()<br/>Returns: '*' + target.serialize()"]
        PyStructType["StructureType.serialize()<br/>Returns: '{' + members + '}'"]
        PyFuncType["FunctionType.serialize()<br/>Returns: '(' + params + ret + ')'"]
        PyArrayType["ArrayType.serialize()<br/>Returns: '[' + elem + 'x' + count + ']'"]
        PyVectorType["VectorType.serialize()<br/>Returns: '<' + elem + 'x' + count + '>'"]
    end
    
    subgraph "Type String Storage<br/>include/anvill/Type.h"
        TypeSpec["TypeSpec struct<br/>std::string encoding"]
    end
    
    subgraph "C++ Parsing<br/>lib/Type.cpp"
        TypeDict["TypeDictionary<br/>Caches llvm::Type* by string"]
        TypeTrans["TypeTranslator<br/>DecodeType(std::string_view)"]
        TypeParse["Type Parsing Logic<br/>ParseFundamentalType<br/>ParsePointerType<br/>ParseStructType<br/>ParseFunctionType"]
    end
    
    subgraph "LLVM IR Types"
        LLVMInt["llvm::IntegerType"]
        LLVMPtr["llvm::PointerType"]
        LLVMStruct["llvm::StructType"]
        LLVMFunc["llvm::FunctionType"]
        LLVMArray["llvm::ArrayType"]
        LLVMVector["llvm::VectorType"]
    end
    
    PyIntType --> TypeSpec
    PyPtrType --> TypeSpec
    PyStructType --> TypeSpec
    PyFuncType --> TypeSpec
    PyArrayType --> TypeSpec
    PyVectorType --> TypeSpec
    
    TypeSpec --> TypeTrans
    TypeTrans --> TypeDict
    TypeTrans --> TypeParse
    
    TypeDict --> LLVMInt
    TypeDict --> LLVMPtr
    TypeDict --> LLVMStruct
    TypeDict --> LLVMFunc
    TypeDict --> LLVMArray
    TypeDict --> LLVMVector
    
    style TypeSpec fill:#e1f5ff
    style TypeDict fill:#ffe1e1
    style TypeTrans fill:#e1ffe1
```

**Type Translation Architecture**: Python `Type` classes implement `serialize()` methods that produce encoding strings. These strings are stored in `TypeSpec` structures within specifications. The C++ `TypeTranslator` parses encoding strings and uses `TypeDictionary` to cache the resulting `llvm::Type*` pointers, avoiding redundant parsing and construction.

### Key Implementation Classes

**Python Side:**
- `Type` base class with abstract `serialize()` method
- Subclasses: `IntegerType`, `PointerType`, `StructureType`, `FunctionType`, `ArrayType`, `VectorType`
- Each subclass produces its portion of the encoding string

**C++ Side:**
- `TypeSpec`: Simple struct holding `std::string` encoding
- `TypeTranslator`: Parses encoding strings to `llvm::Type*`
- `TypeDictionary`: Maps encoding strings to cached `llvm::Type*` instances
- `ProtobufTranslator`: Bridges Protobuf messages to type system

**Declaration Structures:**
- `ValueDecl`: Contains both `TypeSpec spec_type` and `llvm::Type* type`
- `ParameterDecl`: Extends `ValueDecl` with parameter name
- `FunctionDecl`: Contains `std::shared_ptr<FunctionType> spec_type` and `llvm::FunctionType* type`
- `VariableDecl`: Contains both type representations

Sources: [include/anvill/Declarations.h:44-96](), [lib/Specification.cpp:35-48](), [lib/Specification.h:28-46]()

## Parsing Process

The C++ backend parses type encoding strings in stages:

1. **Specification Loading**: `Specification::DecodeFromPB()` reads JSON/Protobuf
2. **Type Map Construction**: `ProtobufTranslator::DecodeTypeMap()` processes type aliases
3. **Function Decoding**: `ProtobufTranslator::DecodeFunction()` extracts function types
4. **Variable Decoding**: `ProtobufTranslator::DecodeGlobalVar()` extracts variable types
5. **Type Translation**: `TypeTranslator::DecodeType()` converts strings to `llvm::Type*`
6. **Caching**: `TypeDictionary` stores results for reuse

For identified structures (recursive types), the parser must:
- Track identifier assignments (`=N`)
- Build forward references for incomplete types
- Resolve references (`%N`) to previously defined structures
- Handle mutually recursive definitions correctly

Sources: [lib/Specification.cpp:40-241]()

## Example Encodings

### Complex Structure with Padding

```
{iippL*{ff}[Bx16]}
```

Breakdown:
- `i` - `int32_t` (4 bytes)
- `i` - `int32_t` (4 bytes)
- `pp` - 2 padding bytes
- `L` - `uint64_t` (8 bytes)
- `*{ff}` - Pointer to struct with two floats
- `[Bx16]` - Array of 16 `uint8_t`

### Function Pointer in Structure

```
{*(*bvi)}
```

Breakdown:
- `{` - Structure start
- `*` - Pointer to...
- `(*bvi)` - Function taking pointer to `int8_t`, returning `int32_t`
- `}` - Structure end

### Recursive Tree Node

```
=0{i*%0*%0}
```

Breakdown:
- `=0` - Define structure with ID 0
- `{` - Structure start
- `i` - `int32_t` data
- `*%0` - Pointer to structure 0 (left child)
- `*%0` - Pointer to structure 0 (right child)
- `}` - Structure end

Sources: [docs/TypeEncoding.md:1-137]()

---

# Page: Custom LLVM Passes

# Custom LLVM Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/BranchRecovery.h](include/anvill/Passes/BranchRecovery.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Passes/RemoveUnusedBranchHints.h](include/anvill/Passes/RemoveUnusedBranchHints.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Passes/TransformRemillJumpIntrinsics.cpp](lib/Passes/TransformRemillJumpIntrinsics.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)

</details>



This page documents the custom LLVM transformation passes implemented by Anvill to optimize lifted bitcode. These passes complement standard LLVM optimizations by handling patterns specific to decompiled code, such as Remill intrinsics, stack frame recovery, and address-to-entity resolution. For information about the overall optimization pipeline orchestration, see the `OptimizeModule` function. For details about stack frame recovery specifically, see [Stack Frame Recovery](#7.3).

## Purpose and Scope

Anvill's custom passes transform raw lifted LLVM IR into more readable, analyzable code by:

- **Removing lifting artifacts**: Cleaning up Remill intrinsics and metadata that served their purpose during lifting
- **Recovering high-level structures**: Reconstructing stack frames, identifying returns, and resolving control flow patterns
- **Resolving cross-references**: Converting symbolic addresses to direct references to lifted entities (functions, global variables)
- **Simplifying code patterns**: Eliminating redundant constructs and normalizing lifted idioms

These passes execute within a three-phase optimization strategy orchestrated by `OptimizeModule` in [lib/Optimize.cpp:105-273]().

**Sources:** [lib/Optimize.cpp:105-273]()

---

## Three-Phase Optimization Strategy

The `OptimizeModule` function implements a three-phase optimization pipeline that interleaves standard LLVM passes with custom Anvill transformations.

### Phase 1: Preparation and Main Optimization

**Phase 1a: Preparation** ([lib/Optimize.cpp:163-166]())

Removes metadata and prepares the module:
- `GlobalOptPass`: Optimizes global variables
- `GlobalDCEPass`: Eliminates dead global declarations
- `StripDeadDebugInfoPass`: Removes unused debug information

**Phase 1b: Standard Optimizations** ([lib/Optimize.cpp:168-186]())

Applies foundational LLVM passes:
- `DCEPass`: Dead code elimination
- `SCCPPass`: Sparse conditional constant propagation
- `SROAPass`: Scalar replacement of aggregates
- `EarlyCSEPass`: Common subexpression elimination
- `BDCEPass`: Bit-tracking dead code elimination
- `SimplifyCFGPass`: Control flow graph simplification
- `InstCombinePass`: Instruction combining

**Phase 1c: Remill Intrinsic Lowering** ([lib/Optimize.cpp:188-194]())

Lowers and removes Remill-specific constructs:
- `AddSinkSelectionsIntoBranchTargets`: Sinks select instructions into branch targets
- `AddRemoveUnusedFPClassificationCalls`: Removes unused floating-point classification calls
- `AddRemoveDelaySlotIntrinsics`: Removes delay slot intrinsics (architecture-specific)
- `AddRemoveErrorIntrinsics`: Removes error handling intrinsics
- `AddLowerRemillMemoryAccessIntrinsics`: Lowers memory access intrinsics to standard operations
- `AddRemoveCompilerBarriers`: Removes compiler barrier intrinsics
- `AddLowerTypeHintIntrinsics`: Lowers type hint intrinsics

**Phase 1d: Stack Frame Recovery** ([lib/Optimize.cpp:200-219]())

Reconstructs stack frame structures:
- `AddConvertMasksToCasts`: Converts mask operations to casts to fix truncation patterns
- `AddRemoveTrivialPhisAndSelects`: Simplifies trivial PHI nodes and selects
- `AddRemoveStackPointerCExprs`: Removes stack pointer constant expressions
- `AddRecoverBasicStackFrame`: Reconstructs stack frame allocation (see [7.3](#7.3))
- `AddSplitStackFrameAtReturnAddress`: Splits stack frames at return addresses

**Phase 1e: Address Resolution** ([lib/Optimize.cpp:222-232]())

Resolves addresses to entities:
- `AddCombineAdjacentShifts`: Combines adjacent shift operations
- `AddConvertAddressesToEntityUses`: Converts symbolic addresses to entity references
- `AddBranchRecovery`: Recovers branch conditions from flag computations
- `AddLowerSwitchIntrinsics`: Lowers switch intrinsics based on memory provider data

**Sources:** [lib/Optimize.cpp:163-232]()

### Phase 2: Finalization

**Phase 2a: Jump Intrinsic Transformation** ([lib/Optimize.cpp:241-250]())

Finalizes control flow:
- `AddTransformRemillJumpIntrinsics`: Transforms `__remill_jump` to `__remill_function_return` where appropriate
- `AddRemoveRemillFunctionReturns`: Removes Remill function return intrinsics
- `AddConvertSymbolicReturnAddressToConcreteReturnAddress`: Converts symbolic return addresses
- `AddLowerRemillUndefinedIntrinsics`: Lowers undefined value intrinsics
- `AddRemoveFailedBranchHints`: Removes branch hints that couldn't be resolved

**Phase 2b: Final Optimization** ([lib/Optimize.cpp:246-250]())

- `NewGVNPass`: Global value numbering for redundancy elimination
- `AddSpreadPCMetadata`: Propagates program counter metadata
- `CodeQualityStatCollector`: Collects code quality statistics (analysis pass)
- `AddConvertXorsToCmps`: Converts XOR patterns to comparisons
- `DCEPass`: Final dead code elimination pass

**Sources:** [lib/Optimize.cpp:241-250]()

### Phase 3: Cleanup

**Symbolic PC Removal** ([lib/Optimize.cpp:257-263]())

If `should_remove_anvill_pc` is enabled, replaces all remaining uses of `__anvill_pc` with null values.

**Analysis Cleanup** ([lib/Optimize.cpp:266-270]())

Manually clears all analysis managers to prevent ASAN failures in destructors.

**Sources:** [lib/Optimize.cpp:257-270]()

### Optimization Pipeline Diagram

```mermaid
flowchart TD
    START["OptimizeModule Entry"]
    
    subgraph "Phase 1: Preparation & Main"
        PREP["Global Optimization<br/>GlobalOpt, GlobalDCE<br/>StripDeadDebugInfo"]
        STD["Standard Passes<br/>DCE, SCCP, SROA<br/>EarlyCSE, BDCE<br/>SimplifyCFG, InstCombine"]
        REMILL["Remill Lowering<br/>SinkSelections<br/>RemoveFPClass<br/>LowerMemAccess<br/>RemoveBarriers"]
        MASKS["ConvertMasksToCasts<br/>Fix truncation patterns"]
        STACK["Stack Recovery<br/>RemoveStackPointerCExprs<br/>RecoverBasicStackFrame<br/>SplitStackFrameAtReturnAddress"]
        ADDR["Address Resolution<br/>CombineAdjacentShifts<br/>ConvertAddressesToEntityUses<br/>BranchRecovery<br/>LowerSwitchIntrinsics"]
    end
    
    subgraph "Phase 2: Finalization"
        JUMP["Jump Transform<br/>TransformRemillJumpIntrinsics<br/>RemoveRemillFunctionReturns<br/>ConvertSymbolicReturnAddress"]
        FINAL["Final Optimization<br/>NewGVN<br/>SpreadPCMetadata<br/>ConvertXorsToCmps<br/>DCE"]
    end
    
    subgraph "Phase 3: Cleanup"
        CLEANUP["Remove __anvill_pc<br/>Clear Analysis Managers"]
    end
    
    START --> PREP
    PREP --> STD
    STD --> REMILL
    REMILL --> MASKS
    MASKS --> STACK
    STACK --> ADDR
    ADDR --> JUMP
    JUMP --> FINAL
    FINAL --> CLEANUP
    CLEANUP --> END["Optimized Module"]
```

**Sources:** [lib/Optimize.cpp:105-273]()

---

## Key Custom Passes

### TransformRemillJumpIntrinsics

**Purpose:** Transforms `__remill_jump` intrinsics into `__remill_function_return` intrinsics when the jump target is determined to be a return address.

**Implementation:** [lib/Passes/TransformRemillJumpIntrinsics.cpp:1-212]()

**Header:** [include/anvill/Passes/TransformRemillJumpIntrinsics.h]()

#### Functionality

The pass analyzes calls to `__remill_jump` and identifies cases where the target program counter (PC argument) is actually a return address. This occurs frequently on architectures like ARM32 where return instructions may be lifted as indirect jumps.

**Detection Strategy** ([lib/Passes/TransformRemillJumpIntrinsics.cpp:87-112]()):

1. **Direct Return Address Check**: Tests if the value is produced by `llvm.returnaddress` intrinsic or references `__anvill_ra`
2. **Constant Expression Analysis**: Uses `CrossReferenceFolder` to resolve complex constant expressions involving `__anvill_ra`, checking if they evaluate to the "magic" return address value
3. **Pointer Cast Stripping**: Recursively strips pointer-to-integer casts to find the underlying value

**Transformation** ([lib/Passes/TransformRemillJumpIntrinsics.cpp:115-144]()):

When a return address is detected:
- Replaces the called function from `__remill_jump` to `__remill_function_return`
- Sets the state pointer argument to `undef` to signal that state is not propagated
- Preserves metadata on transformed values
- Erases the original `__remill_jump` function if it has no remaining uses

#### Integration

The pass requires a `CrossReferenceResolver` instance ([lib/Passes/TransformRemillJumpIntrinsics.cpp:89-91]()) to resolve symbolic addresses. It is added to the pipeline via `AddTransformRemillJumpIntrinsics` ([lib/Passes/TransformRemillJumpIntrinsics.cpp:205-209]()) and runs late in Phase 2 after address resolution.

**Sources:** [lib/Passes/TransformRemillJumpIntrinsics.cpp:1-212](), [lib/Optimize.cpp:241]()

---

### ConvertAddressesToEntityUses

**Purpose:** Converts symbolic address expressions involving `__anvill_pc` into direct references to lifted entities (functions, global variables).

**Implementation:** [lib/Passes/ConvertAddressesToEntityUses.cpp:1-186]()

**Header:** [include/anvill/Passes/ConvertAddressesToEntityUses.h:1-73]()

#### Functionality

This pass identifies instruction operands that contain symbolic address calculations and resolves them to concrete entity references.

**Entity Enumeration** ([lib/Passes/ConvertAddressesToEntityUses.cpp:115-161]()):

The `EnumeratePossibleEntityUsages` method scans all instruction operands:

1. **Cross-Reference Folding**: Uses `CrossReferenceFolder` to evaluate constant expressions and determine if they reference entities
2. **Filtering**: Keeps only references that:
   - Reference an existing lifted entity (`references_entity`)
   - Reference a global value (`references_global_value`)
   - Reference the program counter (`references_program_counter`)
3. **Exclusion**: Ignores references to return address or stack pointer

**Entity Resolution** ([lib/Passes/ConvertAddressesToEntityUses.cpp:54-109]()):

For each identified reference:

1. **Address Lookup**: Queries `CrossReferenceResolver::EntityAtAddress` to find the entity at the resolved address
2. **Type Adaptation**: Uses `AdaptToType` to cast/convert the entity pointer to match the expected type of the use
3. **PHI Handling**: For PHI node operands, inserts the conversion in the predecessor block
4. **PC Metadata Application**: If `pc_metadata_id` is set, attaches program counter metadata to resolved global objects

**Cleanup** ([lib/Passes/ConvertAddressesToEntityUses.cpp:102-106]()):

Erases instruction values that become unused after replacement.

#### Integration

The pass requires:
- `CrossReferenceResolver`: To resolve addresses to entities ([lib/Passes/ConvertAddressesToEntityUses.cpp:49]())
- `pc_metadata_id` (optional): To annotate resolved entities with their addresses ([lib/Passes/ConvertAddressesToEntityUses.cpp:52]())

Added to the pipeline via `AddConvertAddressesToEntityUses` ([lib/Passes/ConvertAddressesToEntityUses.cpp:179-183]()) in Phase 1e after stack frame recovery.

#### Entity Resolution Workflow

```mermaid
flowchart LR
    SCAN["Scan Instruction<br/>Operands"]
    FOLD["CrossReferenceFolder<br/>Evaluate Expression"]
    FILTER{"Valid<br/>Reference?"}
    RESOLVE["EntityAtAddress<br/>Lookup Entity"]
    FOUND{"Entity<br/>Found?"}
    ADAPT["AdaptToType<br/>Cast to Expected Type"]
    REPLACE["Replace Use"]
    METADATA["Attach PC<br/>Metadata"]
    CLEANUP["Erase Unused<br/>Instructions"]
    SKIP["Skip"]
    
    SCAN --> FOLD
    FOLD --> FILTER
    FILTER -->|No| SKIP
    FILTER -->|Yes| RESOLVE
    RESOLVE --> FOUND
    FOUND -->|No| SKIP
    FOUND -->|Yes| ADAPT
    ADAPT --> REPLACE
    REPLACE --> METADATA
    METADATA --> CLEANUP
```

**Sources:** [lib/Passes/ConvertAddressesToEntityUses.cpp:1-186](), [include/anvill/Passes/ConvertAddressesToEntityUses.h:1-73]()

---

### BranchRecovery

**Purpose:** Recovers high-level branch conditions by replacing `anvill_compare` and flag intrinsics with native LLVM comparison instructions.

**Header:** [include/anvill/Passes/BranchRecovery.h:1-46]()

#### Functionality

The pass consumes results from `BranchAnalysis` (an analysis pass that identifies equivalent comparisons) and transforms compare intrinsics into `icmp` instructions.

**Base Class:** Inherits from `BranchHintPass` ([include/anvill/Passes/BranchRecovery.h:30-32]()), which provides infrastructure for processing branch hint intrinsics.

**Intrinsic Detection** ([include/anvill/Passes/BranchRecovery.h:30-45]()):

The pass targets call instructions to functions with names starting with:
- `anvill_compare` prefix: Comparison operations
- Flag computation intrinsics: Architecture-specific flag calculations

**Transformation** ([include/anvill/Passes/BranchRecovery.h:40-41]()):

The `runOnIntrinsic` method processes each identified intrinsic call:
1. Queries `BranchAnalysis` for proven equivalent comparisons
2. Creates an `icmp` instruction with the proven predicate and operands
3. Replaces uses of the intrinsic with the `icmp` result

#### Integration

Added to the pipeline via `AddBranchRecovery` ([lib/Optimize.cpp:230]()) in Phase 1e, after address-to-entity conversion enables better analysis.

**Sources:** [include/anvill/Passes/BranchRecovery.h:1-46](), [lib/Optimize.cpp:230]()

---

### RemoveUnusedBranchHints

**Purpose:** Removes branch hint intrinsics (`anvill_compare`, flag intrinsics) that were not successfully replaced by `BranchRecovery`.

**Header:** [include/anvill/Passes/RemoveUnusedBranchHints.h:1-38]()

#### Functionality

This cleanup pass executes after `BranchRecovery` to eliminate any remaining branch hint intrinsics that couldn't be transformed.

**Base Class:** Inherits from `IntrinsicPass` ([include/anvill/Passes/RemoveUnusedBranchHints.h:13-14]()), which provides a framework for processing specific intrinsic calls.

**Target Intrinsics** ([include/anvill/Passes/RemoveUnusedBranchHints.h:22-29]()):

The `isTargetInstrinsic` method identifies calls to:
- Functions with `kCompareInstrinsicPrefix` prefix
- Functions with `kFlagIntrinsicPrefix` prefix

**Cleanup** ([include/anvill/Passes/RemoveUnusedBranchHints.h:32-33]()):

The `runOnIntrinsic` method removes each identified intrinsic call that remains in the code, indicating it wasn't successfully replaced.

#### Integration

Added via `AddRemoveFailedBranchHints` ([lib/Optimize.cpp:245]()) in Phase 2a, after all branch recovery attempts have completed.

**Sources:** [include/anvill/Passes/RemoveUnusedBranchHints.h:1-38](), [lib/Optimize.cpp:245]()

---

### Stack Frame Recovery Passes

Stack frame recovery is handled by a collection of passes that work together to reconstruct high-level stack frame structures. See [Stack Frame Recovery](#7.3) for detailed documentation of:

- `SplitStackFrameAtReturnAddress`: Separates return addresses from local variables
- `RecoverBasicStackFrame`: Reconstructs `alloca`-based stack frame structure
- `RemoveStackPointerCExprs`: Eliminates constant expressions involving the stack pointer

**Integration Points:**

- `AddRemoveStackPointerCExprs` ([lib/Optimize.cpp:216]())
- `AddRecoverBasicStackFrame` ([lib/Optimize.cpp:217]())
- `AddSplitStackFrameAtReturnAddress` ([lib/Optimize.cpp:218]())

These passes run in Phase 1d after mask-to-cast conversion and before address resolution.

**Sources:** [lib/Optimize.cpp:216-218]()

---

## Other Transformation Passes

Anvill includes numerous other custom passes that handle specific transformation patterns. These are typically added via helper functions in `include/anvill/Transforms.h` and invoked from `OptimizeModule`.

### Remill Intrinsic Lowering

**SinkSelectionsIntoBranchTargets** ([lib/Optimize.cpp:188]())
- Sinks select instructions into their respective branch targets to improve code locality

**RemoveUnusedFPClassificationCalls** ([lib/Optimize.cpp:189]())
- Removes unused floating-point classification calls (e.g., `isnan`, `isinf`)

**RemoveDelaySlotIntrinsics** ([lib/Optimize.cpp:190]())
- Removes delay slot handling intrinsics for architectures like MIPS and SPARC

**RemoveErrorIntrinsics** ([lib/Optimize.cpp:191]())
- Removes error signaling intrinsics inserted during lifting

**LowerRemillMemoryAccessIntrinsics** ([lib/Optimize.cpp:192]())
- Converts Remill memory access intrinsics to standard loads/stores

**RemoveCompilerBarriers** ([lib/Optimize.cpp:193]())
- Removes compiler barrier intrinsics that served their purpose during lifting

**LowerTypeHintIntrinsics** ([lib/Optimize.cpp:194]())
- Lowers type hint intrinsics used for type recovery

**Sources:** [lib/Optimize.cpp:188-194]()

### Pattern Simplification

**ConvertMasksToCasts** ([lib/Optimize.cpp:210]())
- Converts mask operations to casts, fixing patterns where PC/SP offsets are accidentally truncated

**CombineAdjacentShifts** ([lib/Optimize.cpp:222]())
- Combines adjacent shift operations into a single shift

**ConvertXorsToCmps** ([lib/Optimize.cpp:249]())
- Converts XOR patterns like `(expr ^ 1)` used as branch conditions into explicit comparisons

**RemoveTrivialPhisAndSelects** ([lib/Optimize.cpp:213]())
- Simplifies trivial PHI nodes and select instructions

**Sources:** [lib/Optimize.cpp:210-249]()

### Control Flow and Return Handling

**RemoveRemillFunctionReturns** ([lib/Optimize.cpp:242]())
- Removes `__remill_function_return` intrinsics and converts them to native return instructions

**ConvertSymbolicReturnAddressToConcreteReturnAddress** ([lib/Optimize.cpp:243]())
- Converts symbolic return address expressions to concrete addresses or `llvm.returnaddress` intrinsics

**LowerRemillUndefinedIntrinsics** ([lib/Optimize.cpp:244]())
- Lowers undefined value intrinsics to LLVM's `undef`

**LowerSwitchIntrinsics** ([lib/Optimize.cpp:232]())
- Lowers switch intrinsics using data from the `MemoryProvider` to recover jump table structure

**Sources:** [lib/Optimize.cpp:232-244]()

### Metadata and Analysis

**SpreadPCMetadata** ([lib/Optimize.cpp:247]())
- Propagates program counter metadata annotations throughout the function

**CodeQualityStatCollector** ([lib/Optimize.cpp:248]())
- Analysis pass that collects statistics about code quality metrics

**Sources:** [lib/Optimize.cpp:247-248]()

---

## Pass Infrastructure

### Pass Registration and Execution

Custom passes integrate with LLVM's new pass manager infrastructure. The `OptimizeModule` function ([lib/Optimize.cpp:105-273]()) sets up the pass pipeline:

**Analysis Manager Setup** ([lib/Optimize.cpp:143-157]()):

```cpp
llvm::PassBuilder pb;
llvm::ModulePassManager mpm;
llvm::ModuleAnalysisManager mam;
llvm::LoopAnalysisManager lam;
llvm::CGSCCAnalysisManager cam;
llvm::FunctionAnalysisManager fam;

pb.registerFunctionAnalyses(fam);
pb.registerModuleAnalyses(mam);
pb.registerCGSCCAnalyses(cam);
pb.registerLoopAnalyses(lam);
```

**Custom Analysis Registration** ([lib/Optimize.cpp:156-157]()):

```cpp
fam.registerPass([&] { return BranchAnalysis(); });
fam.registerPass([&] { return JumpTableAnalysis(lifter); });
```

**Function Pass Manager** ([lib/Optimize.cpp:167-253]()):

Custom passes are added to `llvm::FunctionPassManager` instances via helper functions:

```cpp
llvm::FunctionPassManager fpm;
// Standard LLVM passes
fpm.addPass(llvm::DCEPass());
fpm.addPass(llvm::SROAPass());
// Custom Anvill passes via helper functions
AddConvertAddressesToEntityUses(fpm, xr, pc_metadata_id);
AddBranchRecovery(fpm);
AddLowerSwitchIntrinsics(fpm, mp);
```

**Module-to-Function Adapter** ([lib/Optimize.cpp:236-237]()):

Function passes are wrapped for module-level execution:

```cpp
mpm.addPass(llvm::createModuleToFunctionPassAdaptor(std::move(fpm)));
mpm.run(module, mam);
```

**Sources:** [lib/Optimize.cpp:143-237]()

### Pass Dependencies

Many custom passes depend on:

**CrossReferenceResolver** ([include/anvill/CrossReferenceResolver.h]())
- Resolves symbolic addresses to entities
- Required by: `ConvertAddressesToEntityUses`, `TransformRemillJumpIntrinsics`, `RemoveRemillFunctionReturns`

**EntityLifter** ([include/anvill/Lifters.h:291-342]())
- Provides lifting context and entity mapping
- Required by: `JumpTableAnalysis`

**MemoryProvider** ([include/anvill/Providers.h:267-304]())
- Provides memory bytes from the binary
- Required by: `LowerSwitchIntrinsics`

**TypeProvider** ([include/anvill/Providers.h:37-93]())
- Provides type information for entities
- Indirectly used through `EntityLifter`

**LifterOptions** ([include/anvill/Lifters.h:152-285]())
- Configuration for lifting and optimization
- Contains stack frame recovery options, metadata names, etc.

**Sources:** [lib/Optimize.cpp:105-110](), [include/anvill/Lifters.h:152-342](), [include/anvill/Providers.h:37-304]()

### Pass Dependencies Diagram

```mermaid
flowchart TD
    subgraph "Configuration"
        LIFTER_OPTS["LifterOptions<br/>stack_frame_recovery_options<br/>pc_metadata_name"]
    end
    
    subgraph "Providers"
        TYPE_PROV["TypeProvider<br/>TryGetFunctionType<br/>TryGetVariableType"]
        MEM_PROV["MemoryProvider<br/>Query(address)"]
        CFG_PROV["ControlFlowProvider<br/>GetControlFlowOverride"]
    end
    
    subgraph "Core Services"
        ENTITY_LIFTER["EntityLifter<br/>LiftEntity<br/>AddressOfEntity"]
        XREF_RESOLVER["CrossReferenceResolver<br/>EntityAtAddress<br/>AddressOfEntity"]
    end
    
    subgraph "Custom Passes"
        CONV_ADDR["ConvertAddressesToEntityUses"]
        TRANSFORM_JUMP["TransformRemillJumpIntrinsics"]
        BRANCH_REC["BranchRecovery"]
        STACK_REC["RecoverBasicStackFrame"]
        LOWER_SWITCH["LowerSwitchIntrinsics"]
    end
    
    LIFTER_OPTS --> ENTITY_LIFTER
    TYPE_PROV --> ENTITY_LIFTER
    MEM_PROV --> ENTITY_LIFTER
    CFG_PROV --> ENTITY_LIFTER
    
    ENTITY_LIFTER --> XREF_RESOLVER
    
    XREF_RESOLVER --> CONV_ADDR
    XREF_RESOLVER --> TRANSFORM_JUMP
    
    ENTITY_LIFTER --> LOWER_SWITCH
    MEM_PROV --> LOWER_SWITCH
    
    LIFTER_OPTS --> STACK_REC
```

**Sources:** [lib/Optimize.cpp:105-110](), [include/anvill/Lifters.h:152-342](), [include/anvill/Providers.h:37-304](), [include/anvill/CrossReferenceResolver.h]()

---

## Pass Execution Flow

The following diagram shows how passes execute within the `OptimizeModule` function and interact with module state:

```mermaid
flowchart TD
    START["OptimizeModule<br/>(EntityLifter, Module)"]
    
    INIT["Initialize Infrastructure<br/>- Create PassBuilder<br/>- Setup Analysis Managers<br/>- Register Custom Analyses"]
    
    XREF["Create EntityCrossReferenceResolver<br/>(wraps EntityLifter)"]
    
    MAT["Materialize Module<br/>module.materializeAll()"]
    
    CLEANUP_META["Remove llvm.used<br/>llvm.compiler.used"]
    
    CLEANUP_ESC["Remove Memory Escape<br/>Function Calls"]
    
    PHASE1["Phase 1: Main Optimization<br/>- Global optimization<br/>- Standard passes<br/>- Remill lowering<br/>- Stack recovery<br/>- Address resolution"]
    
    PHASE2["Phase 2: Finalization<br/>- Jump transformation<br/>- Return handling<br/>- Final optimization"]
    
    REMOVE_PC["Remove __anvill_pc<br/>(if enabled)"]
    
    CLEAR["Clear Analysis Managers<br/>(prevent ASAN failures)"]
    
    VERIFY["Verify Module"]
    
    END["Optimized Module"]
    
    START --> INIT
    INIT --> XREF
    XREF --> MAT
    MAT --> CLEANUP_META
    CLEANUP_META --> CLEANUP_ESC
    CLEANUP_ESC --> VERIFY
    VERIFY --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> REMOVE_PC
    REMOVE_PC --> CLEAR
    CLEAR --> VERIFY
    VERIFY --> END
```

**Sources:** [lib/Optimize.cpp:105-273]()

---

## Summary

Anvill's custom LLVM passes transform lifted bitcode through a carefully orchestrated pipeline that:

1. **Prepares the module** by removing metadata and dead code
2. **Applies standard optimizations** to simplify the IR
3. **Lowers Remill intrinsics** to native LLVM constructs
4. **Recovers stack frames** to reconstruct local variable structure
5. **Resolves addresses** to concrete entity references
6. **Transforms control flow** to identify returns and branches
7. **Finalizes the IR** by removing symbolic constructs and performing final optimization

The passes leverage the Provider architecture ([6.1](#6.1)) and cross-reference resolution to transform symbolic addresses into typed entity references, producing readable, analyzable LLVM IR suitable for further analysis or compilation.

**Sources:** [lib/Optimize.cpp:105-273](), [lib/Passes/ConvertAddressesToEntityUses.cpp:1-186](), [lib/Passes/TransformRemillJumpIntrinsics.cpp:1-212](), [include/anvill/Passes/BranchRecovery.h:1-46]()

---

# Page: Stack Frame Recovery

# Stack Frame Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)

</details>



Stack frame recovery is the process of transforming the monolithic stack frame structure created during initial lifting into a more readable representation with separate allocations for function parameters, local variables, and the return address. This transformation occurs during the optimization pipeline and is essential for producing human-readable decompiled code that matches the original function's stack layout.

For information about the overall optimization pipeline that includes stack frame recovery, see [Optimization Pipeline](#4.4). For details on custom LLVM passes in general, see [Custom LLVM Passes](#7.2).

## Purpose and Process

When Anvill lifts binary code to LLVM IR, it initially represents the entire stack frame as a single large structure allocation. This structure contains all stack-allocated data: incoming parameters passed on the stack, the saved return address, and local variables. While functionally correct, this representation obscures the logical organization of the stack and produces difficult-to-read code.

Stack frame recovery addresses this by:
1. Identifying the return address storage location within the monolithic frame
2. Splitting the frame into separate `alloca` instructions for distinct regions
3. Annotating stack accesses with offset metadata for downstream analysis
4. Adjusting all pointer arithmetic and memory accesses to reference the new allocations

The recovery process must handle architecture-specific details such as stack growth direction (upward vs. downward) and calling convention requirements.

**Sources:** [lib/Optimize.cpp:216-219](), [lib/Passes/SplitStackFrameAtReturnAddress.cpp:1-641]()

## Stack Frame Structure Before and After Recovery

```mermaid
flowchart TB
    subgraph "Before Recovery"
        MONO["Monolithic Stack Frame<br/>alloca %FunctionName.frame"]
        MONO_LAYOUT["<table><tr><td>Offset 0</td><td>Parameters</td></tr><tr><td>Offset N</td><td>Return Address</td></tr><tr><td>Offset N+8</td><td>Local Variables</td></tr></table>"]
        MONO --> MONO_LAYOUT
        
        USES1["All GEPs reference<br/>single base pointer"]
        MONO_LAYOUT --> USES1
    end
    
    subgraph "After Recovery (Stack Grows Down)"
        PARAMS["alloca i64, N<br/>name: 'parameters'"]
        RA["alloca i64, 1<br/>name: 'return_address_loc'"]
        LOCALS["alloca i64, M<br/>name: 'locals'"]
        
        PARAMS_DESC["Parameters from caller<br/>(above return address)"]
        RA_DESC["Saved return address<br/>(at split point)"]
        LOCALS_DESC["Function local variables<br/>(below return address)"]
        
        PARAMS --> PARAMS_DESC
        RA --> RA_DESC
        LOCALS --> LOCALS_DESC
    end
    
    subgraph "After Recovery (Stack Grows Up)"
        LOCALS2["alloca i64, M<br/>name: 'parameters'"]
        RA2["alloca i64, 1<br/>name: 'return_address_loc'"]
        PARAMS2["alloca i64, N<br/>name: 'locals'"]
        
        LOCALS2_DESC["Function local variables<br/>(below return address)"]
        RA2_DESC["Saved return address<br/>(at split point)"]
        PARAMS2_DESC["Parameters from caller<br/>(above return address)"]
        
        LOCALS2 --> LOCALS2_DESC
        RA2 --> RA2_DESC
        PARAMS2 --> PARAMS2_DESC
    end
    
    MONO ==>|"SplitStackFrameAtReturnAddress"| PARAMS
    MONO ==>|"SplitStackFrameAtReturnAddress"| RA
    MONO ==>|"SplitStackFrameAtReturnAddress"| LOCALS
    
    MONO ==>|"SplitStackFrameAtReturnAddress"| LOCALS2
    MONO ==>|"SplitStackFrameAtReturnAddress"| RA2
    MONO ==>|"SplitStackFrameAtReturnAddress"| PARAMS2
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:485-601]()

## Integration in Optimization Pipeline

Stack frame recovery executes during Phase 2 of the three-phase optimization pipeline, after basic cleanup passes but before final transformations. The recovery consists of three sequential passes that progressively refine the stack representation.

| Pass Name | Purpose | Position in Pipeline |
|-----------|---------|---------------------|
| `RemoveStackPointerCExprs` | Removes constant expressions involving stack pointer, simplifying subsequent analysis | Before recovery |
| `RecoverBasicStackFrame` | Initial recovery pass that identifies stack frame structure | Before split |
| `SplitStackFrameAtReturnAddress` | Splits monolithic frame into separate allocations | After basic recovery |
| `SROA` (LLVM) | Scalar Replacement of Aggregates - breaks down remaining structures | After split |

**Sources:** [lib/Optimize.cpp:216-219]()

## The SplitStackFrameAtReturnAddress Pass

The `SplitStackFrameAtReturnAddress` pass is the core of stack frame recovery. It identifies the monolithic stack frame allocation, locates the return address storage, and creates separate allocations for each logical region.

```mermaid
flowchart TD
    START["SplitStackFrameAtReturnAddress::run"]
    
    FIND_ALLOCA["FindStackFrameAlloca<br/>Locate alloca with name<br/>FunctionName.frame"]
    
    CHECK_ALLOCA{"Found<br/>alloca?"}
    
    FIND_USES["FindFixedOffsetUses<br/>Traverse uses to find<br/>constant offset accesses"]
    
    CHECK_USES{"Has<br/>uses?"}
    
    ANNOTATE["AnnotateStackUses<br/>Add stack offset metadata<br/>to instructions"]
    
    FIND_RA["FindReturnAddressStore<br/>Locate store of<br/>return address"]
    
    SPLIT["SplitStackFrameAround<br/>Create separate allocas<br/>for each region"]
    
    SUBSTITUTE["SubstituteUse<br/>For each use:<br/>- Compute new pointer<br/>- Replace instruction<br/>- Fix up types"]
    
    RETURN_NONE["Return<br/>PreservedAnalyses::none()"]
    
    RETURN_ALL["Return<br/>PreservedAnalyses::all()"]
    
    START --> FIND_ALLOCA
    FIND_ALLOCA --> CHECK_ALLOCA
    CHECK_ALLOCA -->|No| RETURN_ALL
    CHECK_ALLOCA -->|Yes| FIND_USES
    FIND_USES --> CHECK_USES
    CHECK_USES -->|No| RETURN_ALL
    CHECK_USES -->|Yes| ANNOTATE
    ANNOTATE --> FIND_RA
    FIND_RA --> SPLIT
    SPLIT --> SUBSTITUTE
    SUBSTITUTE --> RETURN_NONE
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:606-634]()

## Finding the Stack Frame Allocation

The pass begins by identifying the stack frame allocation in the function's entry block. The allocation is recognized by:
- Being an `llvm::AllocaInst` in the entry block
- Having an allocated type that is a named `llvm::StructType`
- The structure name matching the pattern `<FunctionName>.frame`

```mermaid
flowchart LR
    ENTRY["Function Entry Block"]
    
    subgraph "Scan Instructions"
        INST1["Instruction 1"]
        INST2["Instruction 2"]
        ALLOCA["AllocaInst<br/>type: %func.frame"]
        INST4["Instruction 4"]
    end
    
    CHECK["Check:<br/>1. Is AllocaInst?<br/>2. Type is StructType?<br/>3. Name ends with .frame?"]
    
    RESULT["Return AllocaInst*<br/>or nullptr"]
    
    ENTRY --> INST1
    INST1 --> INST2
    INST2 --> ALLOCA
    ALLOCA --> INST4
    
    ALLOCA --> CHECK
    CHECK --> RESULT
```

The `FindStackFrameAlloca` function implements this search:

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:31-54]()

## Tracking Fixed Offset Uses

Once the frame allocation is found, the pass must identify all uses that access the frame at constant offsets. The `FindFixedOffsetUses` function performs a worklist-based traversal that:

1. Starts with the `alloca` instruction at offset 0
2. Follows through casting and pointer arithmetic instructions
3. Accumulates constant offsets through `getelementptr` (GEP) instructions
4. Records each use along with its computed offset

The traversal handles the following instruction types:

| Instruction Type | Behavior |
|-----------------|----------|
| `BitCast` | Pass through with same offset |
| `PtrToInt` | Pass through with same offset |
| `IntToPtr` | Pass through with same offset |
| `GetElementPtr` | Accumulate constant offset if all indices are constant |

Each discovered use is recorded as a `FixedOffsetUse` structure containing:
- A pointer to the `llvm::Use` object
- An `llvm::APInt` representing the offset from the frame base

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:56-117]()

## Locating the Return Address

The return address storage location determines where to split the stack frame. The `FindReturnAddressStore` function searches through the fixed offset uses to find a `StoreInst` that:
1. Stores a value identified as a return address (via `IsReturnAddress` helper)
2. Stores to a pointer derived from the stack frame

If multiple return address stores are found (unusual but possible), the pass selects the appropriate one based on stack growth direction:
- **Stack grows down**: Use the highest offset (closest to frame base)
- **Stack grows up**: Use the lowest offset (furthest from frame base)

```mermaid
flowchart TD
    USES["All FixedOffsetUses"]
    
    FILTER["Filter to StoreInsts<br/>storing return address"]
    
    CHECK{"Multiple<br/>stores?"}
    
    SINGLE["Use the single store"]
    
    COMPARE{"Stack<br/>grows down?"}
    
    SELECT_HIGH["Select store with<br/>highest offset"]
    
    SELECT_LOW["Select store with<br/>lowest offset"]
    
    RESULT["Return FixedOffsetUse*<br/>or nullptr if not found"]
    
    USES --> FILTER
    FILTER --> CHECK
    CHECK -->|No| SINGLE
    CHECK -->|Yes| COMPARE
    COMPARE -->|Yes| SELECT_HIGH
    COMPARE -->|No| SELECT_LOW
    SINGLE --> RESULT
    SELECT_HIGH --> RESULT
    SELECT_LOW --> RESULT
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:176-218]()

## Stack Offset Metadata Annotation

Before splitting the frame, the pass can optionally annotate stack accesses with metadata indicating their offset from a "zero point" in the stack. This metadata is useful for downstream analysis passes and debugging.

The annotation process:
1. Checks if the original `alloca` has metadata named `anvill_stack_zero`
2. Extracts the zero-point value from this metadata
3. For each use, computes the displacement from the zero point
4. Attaches metadata with the computed displacement to each instruction

The displacement calculation accounts for stack growth direction:
- **Stack grows down**: `displacement = zero_point - offset`
- **Stack grows up**: `displacement = offset - zero_point`

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:119-172]()

## Creating Split Allocations

The `SplitStackFrameAround` function performs the actual frame splitting by creating new `alloca` instructions for each region. The regions are determined by the return address location:

**For stack-grows-down architectures:**
```
Region 1 (above RA):  alloca named "parameters"   - size: offset_of_ra
Region 2 (at RA):     alloca named "return_address_loc" - size: pointer_size  
Region 3 (below RA):  alloca named "locals"       - size: frame_size - (offset_of_ra + pointer_size)
```

**For stack-grows-up architectures:**
```
Region 1 (below RA):  alloca named "parameters"   - size: offset_of_ra
Region 2 (at RA):     alloca named "return_address_loc" - size: pointer_size
Region 3 (above RA):  alloca named "locals"       - size: frame_size - (offset_of_ra + pointer_size)
```

Note: The region names swap between architectures to maintain semantic consistency (parameters are always "above" the return address in the logical call stack, regardless of physical memory layout).

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:485-601]()

## Use Substitution and Pointer Adjustment

After creating the new allocations, all uses of the original monolithic frame must be updated to reference the appropriate split allocation. The `SubstituteUse` function handles this complex transformation:

```mermaid
graph TD
    USE["Use with known offset"]
    
    DEMAND["DemandedOffset<br/>Create GEP to reach offset<br/>in appropriate alloca"]
    
    CHECK_USER{"User instruction<br/>type?"}
    
    PTRTOINT["PtrToInt:<br/>Create new ptrtoint<br/>from split pointer"]
    
    INTTOPTR["IntToPtr/BitCast:<br/>Create new bitcast<br/>from split pointer"]
    
    LOAD["Load:<br/>Cast pointer to correct type<br/>Update pointer operand"]
    
    STORE["Store:<br/>Cast pointer or value<br/>Update operands"]
    
    ARITHMETIC["Add/Sub/etc:<br/>Convert to integer<br/>with ptrtoint"]
    
    GEP["GetElementPtr:<br/>If constant: replace with bitcast<br/>If variable: create new GEP"]
    
    REPLACE["Schedule for replacement<br/>or update operand in place"]
    
    USE --> DEMAND
    DEMAND --> CHECK_USER
    CHECK_USER --> PTRTOINT
    CHECK_USER --> INTTOPTR
    CHECK_USER --> LOAD
    CHECK_USER --> STORE
    CHECK_USER --> ARITHMETIC
    CHECK_USER --> GEP
    PTRTOINT --> REPLACE
    INTTOPTR --> REPLACE
    LOAD --> REPLACE
    STORE --> REPLACE
    ARITHMETIC --> REPLACE
    GEP --> REPLACE
```

The `DemandedOffset` helper function computes the appropriate GEP to reach a desired offset within one of the split allocations. It maintains a cache of computed offsets to avoid redundant calculations and handles alignment requirements by choosing appropriate element types (i8*, i16*, i32*, or i64*).

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:223-483]()

## Configuration Through StackFrameRecoveryOptions

Stack frame recovery behavior is controlled through the `StackFrameRecoveryOptions` structure, which configures:

| Option | Type | Purpose |
|--------|------|---------|
| `stack_grows_down` | `bool` | Indicates stack growth direction (true for x86/x86-64, false for some embedded architectures) |
| `stack_offset_metadata_name` | `const char*` | Name for metadata annotations on stack accesses (e.g., "anvill.stack_offset") |

The options are passed to the pass during construction and influence:
- How regions are named ("parameters" vs "locals")
- Direction of offset calculations in metadata
- Selection criteria for return address location when multiple candidates exist

**Example usage in optimization pipeline:**

```cpp
// From lib/Optimize.cpp
AddRemoveStackPointerCExprs(fpm, options.stack_frame_recovery_options);
AddRecoverBasicStackFrame(fpm, options.stack_frame_recovery_options);
AddSplitStackFrameAtReturnAddress(fpm, options.stack_frame_recovery_options);
```

**Sources:** [lib/Optimize.cpp:216-218](), [lib/Passes/SplitStackFrameAtReturnAddress.cpp:636-639]()

## Pass Registration and Integration

The `SplitStackFrameAtReturnAddress` class implements the LLVM `PassInfoMixin` interface for integration with the new pass manager. Key methods:

```mermaid
classDiagram
    class SplitStackFrameAtReturnAddress {
        +StackFrameRecoveryOptions options
        +run(Function, FunctionAnalysisManager) PreservedAnalyses
        +name() StringRef
    }
    
    class PassInfoMixin {
        <<interface>>
    }
    
    class FunctionPass {
        <<concept>>
    }
    
    PassInfoMixin <|-- SplitStackFrameAtReturnAddress
    FunctionPass <|.. SplitStackFrameAtReturnAddress
```

The `AddSplitStackFrameAtReturnAddress` function provides a convenient way to add the pass to a function pass manager:

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:606-639]()

## Interaction with SROA

After stack frame splitting, the standard LLVM Scalar Replacement of Aggregates (SROA) pass runs to further decompose the split allocations. SROA can:
- Replace array-typed allocas with individual scalar allocas
- Promote allocations to SSA registers where possible
- Eliminate unnecessary memory operations

The combination of `SplitStackFrameAtReturnAddress` followed by SROA produces highly optimized code where stack accesses are minimized and many stack slots are promoted to registers.

**Sources:** [lib/Optimize.cpp:219]()

## Example Transformation

Consider a simple function with parameters, local variables, and a saved return address:

**Before recovery:**
```llvm
%func.frame = type { i64, i64, i64, i64, i64 }
%frame = alloca %func.frame

; All accesses use the monolithic frame
%param_ptr = getelementptr %func.frame, ptr %frame, i32 0, i32 0
%param = load i64, ptr %param_ptr

%ra_ptr = getelementptr %func.frame, ptr %frame, i32 0, i32 2
store i64 %return_address, ptr %ra_ptr

%local_ptr = getelementptr %func.frame, ptr %frame, i32 0, i32 4
```

**After recovery (x86-64, stack grows down):**
```llvm
%parameters = alloca i64, i64 2    ; Two parameter slots
%return_address_loc = alloca i64, i64 1
%locals = alloca i64, i64 2        ; Two local slots

; Each access uses the appropriate allocation
%param = load i64, ptr %parameters

store i64 %return_address, ptr %return_address_loc

%local_ptr = getelementptr i64, ptr %locals, i32 1
```

**Sources:** [lib/Passes/SplitStackFrameAtReturnAddress.cpp:485-601]()

## Related Passes

Stack frame recovery is part of a broader effort to improve stack-related code quality. Related passes include:

- `RemoveStackPointerCExprs` - Eliminates constant expressions involving the stack pointer before recovery
- `RecoverBasicStackFrame` - Initial frame recovery (implementation details not shown in provided files)
- `ConvertAddressesToEntityUses` - Converts raw addresses to symbolic references after frame recovery
- Standard LLVM passes like SROA, DCE, and InstCombine that clean up after frame splitting

**Sources:** [lib/Optimize.cpp:216-229]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [ci/challenge_bins_test_settings.json](ci/challenge_bins_test_settings.json)
- [scripts/build.sh](scripts/build.sh)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-amp-challenge-bins.sh](scripts/test-amp-challenge-bins.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)

</details>



This guide provides information for developers contributing to Anvill, covering the build system, testing infrastructure, and CI/CD pipeline. It serves as an entry point for understanding the development workflow and common tasks when working on the codebase.

For detailed information on specific topics, see:
- [Build System Details](#8.1) - In-depth CMake configuration and options
- [CI/CD Infrastructure](#8.2) - GitHub Actions workflows and packaging
- [Testing and Benchmarking](#8.3) - Test suite organization and benchmarking methodology

## Development Environment Setup

Anvill development requires a properly configured environment with specific toolchains and dependencies. The project uses CMake with VCPKG for dependency management and supports both local builds and containerized development.

### Prerequisites

The core development dependencies include:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| CMake | 3.19+ | Build system |
| Clang/LLVM | 14 or 15 | C++ compiler and IR framework |
| Python | 3.8+ | Specification generation frontend |
| Git | Latest | Source control with submodules |
| Ninja | Latest | Build backend (recommended) |
| ccache | Latest | Compilation caching |

The [CMakeLists.txt:9-34]() file declares the minimum CMake version and locates required packages including XED, gflags, glog, Z3, doctest, and LLVM.

### Recommended Development Tools

For efficient development on Anvill:

- **ccache**: The build system integrates ccache support via [cmake/ccache.cmake]() to speed up recompilation
- **Docker**: Pre-configured development environments via [Dockerfile]() eliminate environment setup issues
- **Binary Ninja** or **IDA Pro**: Required for specification generation testing (Binary Ninja headless version 3.1.3479 used in CI)
- **Ghidra**: Required for integration tests with the irene3 specification generator

### Local Development Setup

The typical development setup follows this structure:

```
/path/to/home/
├── anvill/                    # Source repository
│   ├── remill/                # Remill submodule
│   └── libraries/
│       └── lifting-tools-ci/  # Testing infrastructure submodule
├── anvill-build/              # Build directory
├── remill-build/              # Separate Remill build
└── lifting-bits-downloads/    # Downloaded VCPKG packages
```

Sources: [scripts/build.sh:16-26]()

## Build System Architecture

Anvill uses a CMake-based build system with VCPKG for C++ dependency management. The build is organized into distinct phases with clear separation between Remill dependencies and Anvill-specific components.

```mermaid
graph TB
    subgraph "Dependency Layer"
        VCPKG["VCPKG Package Manager<br/>vcpkg_OS_llvm-VER_ARCH"]
        CXX_COMMON["cxx-common Releases<br/>Pre-built packages"]
        REMILL["Remill<br/>Git submodule"]
    end
    
    subgraph "Build Configuration"
        CMAKE_MAIN["CMakeLists.txt<br/>Root configuration"]
        CMAKE_OPTIONS["cmake/options.cmake<br/>ANVILL_ENABLE_*"]
        CMAKE_CCACHE["cmake/ccache.cmake<br/>Compilation caching"]
        CMAKE_SYSTEM["cmake/system.cmake<br/>Platform detection"]
        CMAKE_PACKAGING["cmake/packaging.cmake<br/>CPack configuration"]
    end
    
    subgraph "Build Targets"
        LIBRARIES["libraries/<br/>Third-party deps"]
        LIB_DIR["lib/<br/>Core C++ library"]
        BIN_DIR["bin/<br/>CLI tools"]
        TESTS_DIR["tests/<br/>Unit tests"]
    end
    
    subgraph "Output Artifacts"
        ANVILL_LIB["libanvill.a<br/>Static library"]
        ANVILL_TOOLS["anvill-decompile-spec<br/>Command-line tools"]
        TEST_EXEC["test executables<br/>doctest runners"]
        PACKAGES["Packages<br/>.deb .rpm .tar.gz"]
    end
    
    CXX_COMMON --> VCPKG
    VCPKG --> CMAKE_MAIN
    REMILL --> CMAKE_MAIN
    
    CMAKE_MAIN --> CMAKE_OPTIONS
    CMAKE_MAIN --> CMAKE_CCACHE
    CMAKE_MAIN --> CMAKE_SYSTEM
    CMAKE_OPTIONS --> CMAKE_PACKAGING
    
    CMAKE_MAIN --> LIBRARIES
    CMAKE_MAIN --> LIB_DIR
    CMAKE_MAIN --> BIN_DIR
    CMAKE_OPTIONS --> TESTS_DIR
    
    LIB_DIR --> ANVILL_LIB
    BIN_DIR --> ANVILL_TOOLS
    TESTS_DIR --> TEST_EXEC
    CMAKE_PACKAGING --> PACKAGES
```

Sources: [CMakeLists.txt:9-75](), [scripts/build.sh:16-26]()

### CMake Configuration Options

The build system exposes several configuration options controlled through CMake variables:

| Option | Default | Description |
|--------|---------|-------------|
| `ANVILL_ENABLE_INSTALL` | OFF | Enable installation targets and export configuration |
| `ANVILL_ENABLE_TESTS` | OFF | Build and register unit tests with CTest |
| `CMAKE_TOOLCHAIN_FILE` | (required) | Path to VCPKG toolchain file |
| `VCPKG_TARGET_TRIPLET` | (platform-specific) | VCPKG triplet: x64-linux-rel, x64-osx-rel |
| `remill_DIR` | (required) | Path to Remill CMake config |

The [cmake/options.cmake]() file defines these options and their default values. The [CMakeLists.txt:62-67]() section conditionally enables testing infrastructure based on `ANVILL_ENABLE_TESTS`.

### Build Scripts

Two primary build approaches are supported:

**1. Manual CMake Configuration**

```bash
# Configure Remill
cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  /path/to/anvill/remill

# Build and install Remill
cmake --build . --target install

# Configure Anvill
cmake -G Ninja \
  -DANVILL_ENABLE_INSTALL=true \
  -DANVILL_ENABLE_TESTS=true \
  -Dremill_DIR=/path/to/remill/lib/cmake/remill \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  /path/to/anvill

# Build
cmake --build .
```

Sources: [.github/workflows/build.yml:228-291]()

**2. Automated Build Script**

The [scripts/build.sh]() script automates the entire process:

```bash
./scripts/build.sh \
  --prefix /usr/local \
  --llvm-version 15 \
  --build-dir ./anvill-build \
  --install
```

The script handles:
- OS detection and VCPKG package selection ([scripts/build.sh:141-167]())
- Downloading pre-built cxx-common packages ([scripts/build.sh:105-139]())
- Building Remill dependency ([scripts/build.sh:229-254]())
- Configuring and building Anvill ([scripts/build.sh:256-286]())
- Creating distribution packages ([scripts/build.sh:301-334]())

Sources: [scripts/build.sh:1-472]()

## Testing Infrastructure

Anvill employs a multi-tier testing strategy with unit tests for individual components and integration tests against benchmark datasets. The testing infrastructure validates both the Python specification generation layer and the C++ lifting backend.

```mermaid
graph TB
    subgraph "Unit Tests"
        DOCTEST["doctest Framework<br/>C++ unit tests"]
        TEST_DIR["tests/<br/>Test source files"]
        CTEST["CTest<br/>Test runner"]
    end
    
    subgraph "Integration Tests"
        ANGHA_1K["AnghaBench-1K<br/>1000 functions × 4 architectures"]
        AMP_BINS["AMP Challenge Binaries<br/>Real-world test programs"]
        GHIDRA_TESTS["Ghidra Spec Generation<br/>irene3 plugin tests"]
    end
    
    subgraph "Test Execution Scripts"
        ANGHA_SCRIPT["scripts/test-angha-1k.sh<br/>Roundtrip testing"]
        AMP_SCRIPT["scripts/test-amp-challenge-bins.sh<br/>Challenge binary testing"]
        LIFTING_CI["libraries/lifting-tools-ci/<br/>Test harness infrastructure"]
    end
    
    subgraph "Test Configuration"
        ANGHA_SETTINGS["ci/angha_1k_test_settings.json<br/>Known failures/timeouts"]
        AMP_SETTINGS["ci/challenge_bins_test_settings.json<br/>Go binary exclusions"]
    end
    
    subgraph "Results Validation"
        STATS_MODULE["stats.Stats()<br/>Python statistics module"]
        STATS_JSON["stats.json<br/>Per-phase results"]
    end
    
    TEST_DIR --> DOCTEST
    DOCTEST --> CTEST
    
    ANGHA_SCRIPT --> ANGHA_1K
    AMP_SCRIPT --> AMP_BINS
    ANGHA_SCRIPT --> LIFTING_CI
    AMP_SCRIPT --> LIFTING_CI
    
    ANGHA_SETTINGS --> ANGHA_SCRIPT
    AMP_SETTINGS --> AMP_SCRIPT
    
    ANGHA_SCRIPT --> STATS_MODULE
    AMP_SCRIPT --> STATS_MODULE
    STATS_MODULE --> STATS_JSON
```

Sources: [scripts/test-angha-1k.sh:1-151](), [scripts/test-amp-challenge-bins.sh:1-147](), [CMakeLists.txt:62-74]()

### Unit Tests

Unit tests are implemented using the doctest framework and integrated with CMake's CTest system:

1. **Building with Tests**: Enable via `-DANVILL_ENABLE_TESTS=true` during CMake configuration ([CMakeLists.txt:62-67]())
2. **Running Tests**: Execute `ctest -V` in the build directory or `cmake --build . --target test`
3. **Test Organization**: Test files are located in [tests/]() directory and automatically registered with CTest

The CI workflow runs unit tests on every build ([.github/workflows/build.yml:328-336]()) with `CTEST_OUTPUT_ON_FAILURE=1` to display detailed failure information.

### Integration Tests

Integration tests validate the end-to-end decompilation pipeline by processing real binaries:

**AnghaBench-1K Testing**

The [scripts/test-angha-1k.sh]() script tests against a curated dataset of 1000 functions per architecture:

```bash
./scripts/test-angha-1k.sh \
  --python-cmd "python3 -m anvill" \
  --decompile-cmd "anvill-decompile-spec"
```

The test workflow:
1. Fetches pre-compiled binaries from lifting-tools-ci dataset ([scripts/test-angha-1k.sh:109]())
2. Runs specification generation for each architecture (x86, amd64, armv7, arm64)
3. Decompiles specifications to LLVM IR
4. Validates results against [ci/angha_1k_test_settings.json]() known failures
5. Reports statistics via the Stats module ([scripts/test-angha-1k.sh:26-43]())

**AMP Challenge Binaries Testing**

The [scripts/test-amp-challenge-bins.sh]() script tests against more complex real-world binaries:

```bash
./scripts/test-amp-challenge-bins.sh \
  --ghidra-install-dir ~/ghidra_10.1.5_PUBLIC/ \
  --decompile-cmd "anvill-decompile-spec"
```

This test suite uses Ghidra-based specification generation via the irene3 plugin and validates lifting quality on challenge programs. Known issues (e.g., Go binaries) are excluded via [ci/challenge_bins_test_settings.json]().

Sources: [scripts/test-angha-1k.sh:104-151](), [scripts/test-amp-challenge-bins.sh:98-147](), [ci/angha_1k_test_settings.json:1-12](), [ci/challenge_bins_test_settings.json:1-21]()

### Running Tests Locally

To run the complete test suite locally:

```bash
# 1. Build with tests enabled
cmake -DANVILL_ENABLE_TESTS=true -G Ninja /path/to/anvill
cmake --build . --target test

# 2. Install anvill
sudo cmake --build . --target install

# 3. Install test dependencies
python3 -m pip install -r libraries/lifting-tools-ci/requirements.txt

# 4. Run integration tests
./scripts/test-angha-1k.sh
```

The test framework uses the Stats class from lifting-tools-ci to track successes, failures, and ignored tests. Results are written to JSON files for analysis ([scripts/test-angha-1k.sh:130-139]()).

Sources: [README.md:99-102](), [scripts/test-angha-1k.sh:85-151]()

## CI/CD Pipeline Overview

The Anvill CI/CD pipeline is implemented via GitHub Actions and provides automated building, testing, packaging, and release management across multiple platforms and LLVM versions.

```mermaid
graph TB
    subgraph "Trigger Events"
        PUSH["Push/PR to any branch"]
        TAG["Tag push (vX.Y.Z)"]
    end
    
    subgraph "Workflow Jobs"
        CLEANUP["cleanup_stale_workflows<br/>Cancel old runs"]
        LINUX["build_linux<br/>Matrix: Ubuntu 20.04 × LLVM 14/15"]
        MACOS["build_macos<br/>Matrix: macOS 11 × LLVM 14/15"]
        DOCKER["Docker_Linux<br/>Build container images"]
        RELEASE["release_packages<br/>Create GitHub release"]
    end
    
    subgraph "Build Steps (per matrix cell)"
        SETUP_PATHS["Setup Build Paths<br/>build/, install/, downloads/"]
        CACHE["Restore Caches<br/>VCPKG + ccache"]
        CLONE_REPOS["Clone Repositories<br/>anvill + irene3"]
        DOWNLOAD_DEPS["Download cxx-common<br/>Pre-built VCPKG packages"]
        BUILD_REMILL["Build Remill<br/>CMake + Ninja"]
        BUILD_ANVILL["Build Anvill<br/>CMake + Ninja"]
        RUN_TESTS["Run Tests<br/>CTest + Integration"]
        CREATE_PACKAGES["Create Packages<br/>CPack: .deb .rpm .tar.gz"]
    end
    
    subgraph "Artifacts & Release"
        DEB["DEB Package"]
        RPM["RPM Package"]
        TGZ["TGZ Package"]
        DOCKER_IMAGES["Docker Images<br/>dist + binja"]
        GH_RELEASE["GitHub Release<br/>Draft with changelog"]
    end
    
    PUSH --> CLEANUP
    TAG --> CLEANUP
    
    CLEANUP --> LINUX
    CLEANUP --> MACOS
    CLEANUP --> DOCKER
    
    LINUX --> SETUP_PATHS
    SETUP_PATHS --> CACHE
    CACHE --> CLONE_REPOS
    CLONE_REPOS --> DOWNLOAD_DEPS
    DOWNLOAD_DEPS --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> RUN_TESTS
    RUN_TESTS --> CREATE_PACKAGES
    
    CREATE_PACKAGES --> DEB
    CREATE_PACKAGES --> RPM
    CREATE_PACKAGES --> TGZ
    DOCKER --> DOCKER_IMAGES
    
    LINUX --> RELEASE
    MACOS --> RELEASE
    TAG --> RELEASE
    
    DEB --> GH_RELEASE
    RPM --> GH_RELEASE
    TGZ --> GH_RELEASE
    DOCKER_IMAGES --> GH_RELEASE
```

Sources: [.github/workflows/build.yml:1-754]()

### Build Matrix Configuration

The CI system builds Anvill across multiple configurations defined in the workflow matrix ([.github/workflows/build.yml:50-58]()):

**Linux Builds**
- **Container**: `vcpkg-builder-ubuntu:20.04`
- **LLVM Versions**: 14, 15
- **Binary Ninja**: headless 3.1.3479
- **cxx-common**: v0.2.16

**macOS Builds**
- **Runner**: macOS-11
- **LLVM Versions**: 14, 15
- **cxx-common**: v0.2.16

Each matrix cell executes independently, producing platform-specific packages.

### Build Acceleration

The CI pipeline employs several strategies to minimize build time:

1. **VCPKG Caching**: Pre-built dependencies are cached by key `gitmodules_${platform}_${llvm}_${cxxcommon}_${sha}` ([.github/workflows/build.yml:95-115]())
2. **ccache Integration**: Compilation cache persists across builds ([.github/workflows/build.yml:106-115]())
3. **Parallel Builds**: Build job count set to `$(nproc) + 1` on Linux, `$(sysctl -n hw.logicalcpu) + 1` on macOS ([.github/workflows/build.yml:215-219]())

### Testing in CI

The CI workflow runs comprehensive testing after each build:

1. **Unit Tests**: Via CTest with verbose output ([.github/workflows/build.yml:328-336]())
2. **Integration Tests**: AMP Challenge Binaries with Ghidra spec generation ([.github/workflows/build.yml:366-376]())
3. **Package Installation**: Validates .deb package via `dpkg -i` ([.github/workflows/build.yml:362-364]())

Test configurations are loaded from [ci/angha_1k_test_settings.json]() and [ci/challenge_bins_test_settings.json]() to handle known failures.

Sources: [.github/workflows/build.yml:328-403]()

### Packaging and Release

**Package Generation**

Packages are created using CPack with configuration from [packaging/main.cmake]():

```bash
cpack -D ANVILL_DATA_PATH="${DESTDIR}" \
      -R ${version} \
      --config "${SRC_DIR}/packaging/main.cmake"
```

This produces three package formats:
- **DEB**: Debian/Ubuntu packages
- **RPM**: Red Hat/Fedora packages  
- **TGZ**: Universal tarball archives

Version numbers are derived from git tags: `${tag:1}.${commit_sha:0-7}` ([.github/workflows/build.yml:342-351]())

**Docker Images**

The [Dockerfile]() defines a multi-stage build producing two image variants:

1. **dist** (default): Minimal runtime with `anvill-decompile-spec` entrypoint ([Dockerfile:105-120]())
2. **binja**: Includes Binary Ninja integration for specification generation ([Dockerfile:122-133]())

The Docker build process ([.github/workflows/build.yml:736-754]()):
```bash
docker build . \
  -t anvill-llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}:latest \
  --target=dist \
  --build-arg LLVM_VERSION=${LLVM}
```

**Release Automation**

On tag pushes matching `refs/tags/*`, the `release_packages` job:
1. Downloads all build artifacts ([.github/workflows/build.yml:687-688]())
2. Generates changelog via [scripts/generate_changelog.sh]() ([.github/workflows/build.yml:681-685]())
3. Creates draft GitHub release ([.github/workflows/build.yml:690-702]())
4. Uploads platform-grouped packages ([.github/workflows/build.yml:704-734]())

Sources: [.github/workflows/build.yml:668-734](), [Dockerfile:1-137]()

## Contributing Workflow

### Code Organization

Understanding the codebase structure is essential for effective contributions:

```
anvill/
├── CMakeLists.txt              # Root build configuration
├── cmake/                      # Build system modules
│   ├── options.cmake           # User-configurable options
│   ├── ccache.cmake            # Compilation caching
│   ├── system.cmake            # Platform detection
│   └── packaging.cmake         # CPack configuration
├── lib/                        # C++ backend implementation
├── bin/                        # Command-line tools
├── tests/                      # Unit tests
├── python/anvill/              # Python frontend
│   ├── binja/                  # Binary Ninja integration
│   └── ida/                    # IDA Pro integration
├── scripts/                    # Build and test scripts
│   ├── build.sh                # Automated build script
│   ├── test-angha-1k.sh        # Integration testing
│   └── test-amp-challenge-bins.sh
├── ci/                         # CI configuration files
├── libraries/                  # Third-party dependencies
│   ├── lifting-tools-ci/       # Testing infrastructure
│   └── remill/                 # Instruction semantics (submodule)
└── .github/workflows/          # GitHub Actions workflows
```

Sources: [CMakeLists.txt:23-74](), [README.md:1-132]()

### Common Development Tasks

**Adding a New Test**

1. Create test file in `tests/` directory using doctest macros
2. Tests are automatically discovered if `ANVILL_ENABLE_TESTS` is enabled
3. Run `ctest -V` to execute new tests

**Modifying the Python Frontend**

1. Edit files in `python/anvill/`
2. No recompilation needed - Python changes are immediately active
3. Validate with integration tests: `./scripts/test-angha-1k.sh`

**Changing C++ Backend Code**

1. Modify files in `lib/` or `bin/`
2. Rebuild: `cmake --build build`
3. Run unit tests: `cd build && ctest -V`
4. Install: `cmake --build build --target install`
5. Run integration tests to verify lifting correctness

**Testing Against Custom Binaries**

Use the lifting-tools-ci framework directly:

```bash
python3 libraries/lifting-tools-ci/tool_run_scripts/anvill.py \
  --anvill-decompile "anvill-decompile-spec" \
  --input-dir /path/to/binaries \
  --output-dir /path/to/results \
  --run-name "custom-test" \
  --dump-stats
```

Sources: [scripts/test-angha-1k.sh:118-128]()

### Development Best Practices

1. **Use ccache**: Configure via `cmake -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache`
2. **Enable verbose output**: Add `-DCMAKE_VERBOSE_MAKEFILE=True` to diagnose build issues
3. **Test across LLVM versions**: Verify compatibility with both LLVM 14 and 15
4. **Run integration tests**: Always validate with at least AnghaBench-1K before submitting PRs
5. **Check formatting**: Follow existing code style in the repository
6. **Update tests**: Add or modify test cases for new functionality

### Building Documentation

This wiki and other documentation should be updated when:
- Adding new command-line options
- Introducing new CMake configuration variables
- Changing the specification format
- Modifying the optimization pipeline
- Adding new calling convention support

Sources: [CMakeLists.txt:58-67](), [.github/workflows/build.yml:27-46]()

---

# Page: Build System Details

# Build System Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/options.cmake](cmake/options.cmake)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)

</details>



This page documents Anvill's CMake-based build system, including configuration options, the presets system, VCPKG integration, and build customization. For information about the CI/CD pipeline that uses this build system, see [CI/CD Infrastructure](#8.2). For test execution, see [Testing and Benchmarking](#8.3).

## Overview

Anvill uses CMake 3.19+ as its build system with Ninja as the default generator. The build system is designed to support multiple LLVM versions (14, 15), multiple platforms (Linux, macOS), and multiple architectures (x86_64, ARM64). Dependencies are managed through VCPKG, and the build system provides both traditional CMake configuration and a modern presets-based workflow.

Sources: [CMakeLists.txt:9-14]()

## CMake Project Structure

The build system is organized hierarchically with a root `CMakeLists.txt` that orchestrates the entire build:

```mermaid
graph TB
    ROOT["CMakeLists.txt<br/>(Root)"]
    
    subgraph "Configuration Files"
        OPTIONS["cmake/options.cmake<br/>Build options"]
        CCACHE["cmake/ccache.cmake<br/>CCache setup"]
        SYSTEM["cmake/system.cmake<br/>System detection"]
        PACKAGING["cmake/packaging.cmake<br/>CPack configuration"]
    end
    
    subgraph "Build Subdirectories"
        LIBRARIES["libraries/<br/>Git submodules"]
        LIB["lib/<br/>C++ libraries"]
        BIN["bin/<br/>C++ executables"]
        TESTS["tests/<br/>Test suite"]
    end
    
    subgraph "External Dependencies"
        VCPKG["VCPKG Toolchain"]
        REMILL["remill package"]
        LLVM["LLVM package"]
        GFLAGS["gflags package"]
        GLOG["glog package"]
        XED["XED package"]
        Z3["Z3 package"]
        DOCTEST["doctest package"]
    end
    
    ROOT --> OPTIONS
    ROOT --> CCACHE
    ROOT --> SYSTEM
    ROOT --> PACKAGING
    
    ROOT --> LIBRARIES
    ROOT --> LIB
    ROOT --> BIN
    ROOT --> TESTS
    
    ROOT --> VCPKG
    VCPKG --> REMILL
    VCPKG --> LLVM
    VCPKG --> GFLAGS
    VCPKG --> GLOG
    VCPKG --> XED
    VCPKG --> Z3
    VCPKG --> DOCTEST
```

The root `CMakeLists.txt` follows this sequence:

1. **Initial Setup** ([CMakeLists.txt:11-17]()): Includes options and system detection
2. **Packaging Configuration** ([CMakeLists.txt:19-21]()): Conditionally includes packaging support
3. **Submodules** ([CMakeLists.txt:23]()): Adds the `libraries/` directory for git submodules
4. **Dependency Discovery** ([CMakeLists.txt:25-34]()): Uses `find_package()` for external dependencies
5. **Export Configuration** ([CMakeLists.txt:36-56]()): Sets up CMake package exports for downstream consumers
6. **Compiler Settings** ([CMakeLists.txt:58-60]()): Sets C++17 standard
7. **Testing Setup** ([CMakeLists.txt:62-67]()): Conditionally enables CTest
8. **Source Directories** ([CMakeLists.txt:69-74]()): Adds lib, bin, and tests subdirectories

Sources: [CMakeLists.txt:1-75]()

## Build Options

Build behavior is controlled through CMake cache variables defined in `cmake/options.cmake`:

| Option | Default | Description |
|--------|---------|-------------|
| `CMAKE_BUILD_TYPE` | `RelWithDebInfo` (Linux/macOS)<br/>`Release` (Windows) | Build configuration type |
| `ANVILL_ENABLE_INSTALL` | `TRUE` | Enable install directives for both native and Python components |
| `ANVILL_ENABLE_PYTHON3_LIBS` | `TRUE` | Build Python 3 libraries |
| `ANVILL_INSTALL_PYTHON3_LIBS` | `FALSE` | Install Python 3 libraries at build time (for local development) |
| `ANVILL_ENABLE_TESTS` | `TRUE` | Enable test suite compilation |
| `ANVILL_ENABLE_SANITIZERS` | `OFF` | Enable sanitizers (may not work with VCPKG) |
| `CMAKE_INSTALL_PREFIX` | `/usr` | Installation prefix path |

The build type logic differentiates between platforms:

```mermaid
graph LR
    PLATFORM{"Platform?"}
    PLATFORM -->|"Windows"| RELEASE["default_build_type = Release"]
    PLATFORM -->|"Linux/macOS"| RELWITHDEBINFO["default_build_type = RelWithDebInfo"]
```

The `ANVILL_INSTALL_PYTHON3_LIBS` option is defined as a dependent option that requires `ANVILL_ENABLE_INSTALL` to be enabled first, preventing invalid configuration combinations.

Sources: [cmake/options.cmake:1-29]()

## CMake Presets System

Anvill provides a modern CMake presets system defined in `CMakePresets.json` that simplifies configuration by encoding common build scenarios:

```mermaid
graph TB
    subgraph "Hidden Base Presets"
        DEBUG_FLAGS["debug-flags<br/>-O0 -gfull<br/>No frame pointer omission"]
        RELEASE_FLAGS["release-flags<br/>CMAKE_BUILD_TYPE=Release"]
        ARM64["arm64<br/>VCPKG_ARCH=arm64"]
        X86_64["x86_64<br/>VCPKG_ARCH=x64"]
        VCPKG_COMMON["vcpkg-common<br/>Ninja, install paths,<br/>VCPKG_TARGET_TRIPLET"]
        VCPKG_DEBUG["vcpkg-debug"]
        VCPKG_RELEASE["vcpkg-release"]
    end
    
    subgraph "Concrete Configure Presets"
        X64_DBG["vcpkg-x64-dbg"]
        X64_REL["vcpkg-x64-rel"]
        ARM64_DBG["vcpkg-arm64-dbg"]
        ARM64_REL["vcpkg-arm64-rel"]
    end
    
    subgraph "Build Presets"
        X64_DBG_BUILD["x64-dbg"]
        X64_REL_BUILD["x64-rel"]
        ARM64_DBG_BUILD["arm64-dbg"]
        ARM64_REL_BUILD["arm64-rel"]
    end
    
    DEBUG_FLAGS --> VCPKG_DEBUG
    RELEASE_FLAGS --> VCPKG_RELEASE
    VCPKG_COMMON --> VCPKG_DEBUG
    VCPKG_COMMON --> VCPKG_RELEASE
    
    VCPKG_DEBUG --> X64_DBG
    VCPKG_RELEASE --> X64_REL
    VCPKG_DEBUG --> ARM64_DBG
    VCPKG_RELEASE --> ARM64_REL
    
    X86_64 --> X64_DBG
    X86_64 --> X64_REL
    ARM64 --> ARM64_DBG
    ARM64 --> ARM64_REL
    
    X64_DBG --> X64_DBG_BUILD
    X64_REL --> X64_REL_BUILD
    ARM64_DBG --> ARM64_DBG_BUILD
    ARM64_REL --> ARM64_REL_BUILD
```

### Configure Presets

All concrete presets inherit from `vcpkg-common` ([CMakePresets.json:48-60]()), which sets:

- **Binary Directory**: `$env{INSTALL_DIR}/build/anvill`
- **Generator**: `Ninja`
- **VCPKG Integration**: `CMAKE_TOOLCHAIN_FILE` and `VCPKG_TARGET_TRIPLET` from environment
- **Install Prefix**: `$env{INSTALL_DIR}/install`
- **RPATH Configuration**: `CMAKE_BUILD_WITH_INSTALL_RPATH=ON`
- **Anvill Options**: Tests and install both enabled

Debug builds ([CMakePresets.json:10-16]()) use aggressive debugging flags:

```cmake
CMAKE_BUILD_TYPE=Debug
CMAKE_C_FLAGS="-fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0"
CMAKE_CXX_FLAGS="-fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0"
```

### Build Presets

Build presets ([CMakePresets.json:96-133]()) reference their corresponding configure preset and set the CMake configuration type (`Debug` or `Release`).

### Required Environment Variables

Presets require three environment variables:

1. **`CMAKE_TOOLCHAIN_FILE`**: Path to VCPKG's CMake toolchain file
2. **`INSTALL_DIR`**: Base directory for build and install outputs
3. **`VCPKG_TARGET_TRIPLET`**: VCPKG triplet (e.g., `x64-linux-rel`, `x64-osx-rel`)

Sources: [CMakePresets.json:1-135]()

## VCPKG Integration and Dependency Management

Anvill uses VCPKG as its primary dependency manager, obtaining precompiled packages from the [cxx-common](https://github.com/lifting-bits/cxx-common) project:

```mermaid
graph TB
    CXX_COMMON["cxx-common Repository<br/>Releases v0.2.16"]
    
    subgraph "VCPKG Package Naming"
        PKG_NAME["vcpkg_<os>_llvm-<version>_<arch>.tar.xz<br/>Examples:<br/>vcpkg_ubuntu-20.04_llvm-15_amd64.tar.xz<br/>vcpkg_macos-11_llvm-15_xcode-13.0_amd64.tar.xz"]
    end
    
    subgraph "Extracted VCPKG Layout"
        VCPKG_ROOT["vcpkg_..._amd64/"]
        SCRIPTS["scripts/buildsystems/vcpkg.cmake"]
        INSTALLED["installed/<triplet>/"]
        LIBS["lib/ include/ bin/ tools/"]
    end
    
    subgraph "VCPKG Triplets"
        LINUX_REL["x64-linux-rel"]
        OSX_REL["x64-osx-rel"]
        ARM_LINUX["arm64-linux-rel"]
        ARM_OSX["arm64-osx-rel"]
    end
    
    subgraph "Packages Provided"
        LLVM_PKG["LLVM 14/15"]
        REMILL_PKG["Remill"]
        GFLAGS_PKG["gflags"]
        GLOG_PKG["glog"]
        XED_PKG["Intel XED"]
        Z3_PKG["Z3 SMT solver"]
        DOCTEST_PKG["doctest"]
        PROTOBUF["protobuf"]
    end
    
    CXX_COMMON --> PKG_NAME
    PKG_NAME --> VCPKG_ROOT
    VCPKG_ROOT --> SCRIPTS
    VCPKG_ROOT --> INSTALLED
    INSTALLED --> LIBS
    
    VCPKG_ROOT -.->|"Triplet"| LINUX_REL
    VCPKG_ROOT -.->|"Triplet"| OSX_REL
    VCPKG_ROOT -.->|"Triplet"| ARM_LINUX
    VCPKG_ROOT -.->|"Triplet"| ARM_OSX
    
    INSTALLED --> LLVM_PKG
    INSTALLED --> REMILL_PKG
    INSTALLED --> GFLAGS_PKG
    INSTALLED --> GLOG_PKG
    INSTALLED --> XED_PKG
    INSTALLED --> Z3_PKG
    INSTALLED --> DOCTEST_PKG
    INSTALLED --> PROTOBUF
```

### Dependency Resolution

The root `CMakeLists.txt` uses `find_package()` in CONFIG mode to locate dependencies:

```cmake
find_package(XED CONFIG REQUIRED)
find_package(gflags CONFIG REQUIRED)
find_package(glog CONFIG REQUIRED)
find_package(Z3 CONFIG REQUIRED)
find_package(doctest CONFIG REQUIRED)
find_package(LLVM CONFIG REQUIRED)
find_package(sleigh CONFIG)
find_package(remill CONFIG REQUIRED)
```

LLVM requires special handling to map components to libraries ([CMakeLists.txt:31]()):

```cmake
llvm_map_components_to_libnames(llvm_libs support core irreader bitreader bitwriter)
```

### Triplet Selection

VCPKG triplets encode the target platform, architecture, and build type:

| Platform | Architecture | Build Type | Triplet |
|----------|--------------|------------|---------|
| Linux | x64 | Release | `x64-linux-rel` |
| macOS | x64 | Release | `x64-osx-rel` |
| Linux | ARM64 | Release | `arm64-linux-rel` |
| macOS | ARM64 | Release | `arm64-osx-rel` |

The build scripts automatically set `VCPKG_TARGET_TRIPLET` based on detected OS and architecture.

Sources: [CMakeLists.txt:25-34](), [scripts/build.sh:202-215](), [Dockerfile:82-83,98]()

## Build Scripts

Anvill provides two primary build scripts with different workflows:

### Traditional Build Script: `build.sh`

The `scripts/build.sh` script implements a complete build workflow including dependency download:

```mermaid
graph TB
    START["scripts/build.sh"]
    PARSE["Parse Arguments<br/>--prefix, --llvm-version<br/>--build-dir, --debug"]
    DETECT["Detect Platform<br/>GetOSVersion()<br/>GetArchVersion()"]
    DOWNLOAD["Download cxx-common<br/>DownloadVcpkgLibraries()"]
    REMILL["Build Remill<br/>BuildRemill()"]
    CONFIG["Configure Anvill<br/>Configure()"]
    BUILD["Build Anvill<br/>Build()"]
    CHOICE{"Install mode?"}
    INSTALL["Install<br/>Install()"]
    PACKAGE["Package<br/>Package()"]
    
    START --> PARSE
    PARSE --> DETECT
    DETECT --> DOWNLOAD
    DOWNLOAD --> REMILL
    REMILL --> CONFIG
    CONFIG --> BUILD
    BUILD --> CHOICE
    CHOICE -->|"--install"| INSTALL
    CHOICE -->|"default"| PACKAGE
```

**Key Functions**:

- **`GetOSVersion()`** ([scripts/build.sh:142-167]()): Detects Linux distribution and maps to supported OS version
- **`GetArchVersion()`** ([scripts/build.sh:80-103]()): Maps `uname -m` output to `amd64` or `arm64`
- **`DownloadVcpkgLibraries()`** ([scripts/build.sh:105-139]()): Downloads cxx-common packages with curl and extracts them
- **`BuildRemill()`** ([scripts/build.sh:230-254]()): Configures and builds the Remill submodule
- **`Configure()`** ([scripts/build.sh:257-275]()): Runs CMake configuration with VCPKG toolchain
- **`Build()`** ([scripts/build.sh:278-286]()): Executes the build
- **`Package()`** ([scripts/build.sh:302-334]()): Creates .deb, .rpm, and .tar.gz packages using CPack

Default values ([scripts/build.sh:21-33]()):
- `LLVM_VERSION=llvm-15`
- `CXX_COMMON_VERSION=0.2.12`
- `INSTALL_DIR=/usr/local`
- `BUILD_DIR=./anvill-build`

Sources: [scripts/build.sh:1-472]()

### Preset-Based Build Script: `build-preset.sh`

The `scripts/build-preset.sh` script uses CMake presets for a simplified workflow:

```mermaid
graph TB
    START["scripts/build-preset.sh"]
    CHECK["Sanity Check<br/>CMAKE_TOOLCHAIN_FILE set?<br/>INSTALL_DIR set?"]
    PARSE["Parse Arguments<br/>debug|release<br/>--debug-vcpkg"]
    ARCH["Set Architecture<br/>set_arch()"]
    OS["Set OS<br/>set_os()"]
    TRIPLET["Set VCPKG_TARGET_TRIPLET<br/>&lt;arch&gt;-&lt;os&gt;&lt;suffix&gt;"]
    CONFIGURE["cmake --preset<br/>vcpkg-&lt;arch&gt;-&lt;build_type&gt;"]
    BUILD["cmake --build --preset<br/>&lt;arch&gt;-&lt;build_type&gt;"]
    INSTALL["cmake --build<br/>--target install"]
    
    START --> CHECK
    CHECK --> PARSE
    PARSE --> ARCH
    ARCH --> OS
    OS --> TRIPLET
    TRIPLET --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> INSTALL
```

**Key Functions**:

- **`set_arch()`** ([scripts/build-preset.sh:44-57]()): Maps `uname -m` to `x64` or `arm64`
- **`set_os()`** ([scripts/build-preset.sh:59-72]()): Maps `uname -s` to `osx` or `linux`
- **`sanity_check()`** ([scripts/build-preset.sh:13-27]()): Validates required environment variables

**VCPKG Suffix Logic** ([scripts/build-preset.sh:9,94-95]()):
- Default: `-rel` suffix (uses release VCPKG packages)
- With `--debug-vcpkg`: empty suffix (uses debug VCPKG packages)

The script constructs preset names like `vcpkg-x64-dbg` and invokes:
```bash
cmake --preset vcpkg-x64-dbg ${extra_args}
cmake --build --preset x64-dbg --parallel
cmake --build --preset x64-dbg --target install --parallel
```

Sources: [scripts/build-preset.sh:1-160]()

## Build Targets and Outputs

The build system produces multiple artifacts organized by subdirectory:

```mermaid
graph TB
    subgraph "lib/ Directory"
        ANVILL_LIB["libanvill<br/>Core lifting library"]
        PASSES_LIB["libanvill_passes<br/>LLVM optimization passes"]
    end
    
    subgraph "bin/ Directory"
        DECOMPILE["anvill-decompile-spec<br/>Main decompilation tool"]
        SPECIFY["anvill-specify-bitcode<br/>Specification generator"]
    end
    
    subgraph "tests/ Directory"
        TEST_EXEC["Test executables<br/>(if ANVILL_ENABLE_TESTS)"]
    end
    
    subgraph "Python Components"
        PY_PACKAGE["anvill Python package<br/>(if ANVILL_ENABLE_PYTHON3_LIBS)"]
    end
    
    subgraph "Install Outputs"
        BIN_INSTALL["bin/<br/>Executables"]
        LIB_INSTALL["lib/<br/>Shared/static libraries"]
        INCLUDE_INSTALL["include/<br/>Public headers"]
        CMAKE_INSTALL["lib/cmake/anvill/<br/>CMake package config"]
        PYTHON_INSTALL["lib/python3.x/site-packages/<br/>Python package"]
    end
    
    ANVILL_LIB --> LIB_INSTALL
    PASSES_LIB --> LIB_INSTALL
    DECOMPILE --> BIN_INSTALL
    SPECIFY --> BIN_INSTALL
    PY_PACKAGE --> PYTHON_INSTALL
    
    ANVILL_LIB -.->|"headers"| INCLUDE_INSTALL
    PASSES_LIB -.->|"headers"| INCLUDE_INSTALL
    
    ANVILL_LIB -.->|"export"| CMAKE_INSTALL
    PASSES_LIB -.->|"export"| CMAKE_INSTALL
```

The installation structure is controlled by `CMAKE_INSTALL_PREFIX` and follows GNU Install Directories conventions ([CMakeLists.txt:16]()).

Sources: [CMakeLists.txt:16,69-74]()

## CMake Package Export

When `ANVILL_ENABLE_INSTALL` is enabled, the build system generates CMake package config files for downstream consumers:

```mermaid
graph LR
    CONFIG_IN["anvillConfig.cmake.in"]
    CONFIGURE["configure_package_config_file()"]
    CONFIG_OUT["anvillConfig.cmake"]
    EXPORTS["anvillTargets.cmake"]
    DOWNSTREAM["Downstream Project<br/>find_package(anvill)"]
    
    CONFIG_IN --> CONFIGURE
    CONFIGURE --> CONFIG_OUT
    CONFIG_OUT --> DOWNSTREAM
    EXPORTS --> DOWNSTREAM
```

The export process ([CMakeLists.txt:36-56]()):

1. **Export Declaration**: `export(PACKAGE "anvill")` registers the build tree
2. **Config Generation**: `configure_package_config_file()` creates the package config
3. **Install Config**: Installs `anvillConfig.cmake` to `lib/cmake/anvill/`
4. **Install Targets**: Installs `anvillTargets.cmake` with namespace `anvill::`

Downstream projects can then use:
```cmake
find_package(anvill CONFIG REQUIRED)
target_link_libraries(my_target anvill::anvill)
```

Sources: [CMakeLists.txt:36-56]()

## Docker Build Integration

The `Dockerfile` implements a multi-stage build using the CMake system:

```mermaid
graph TB
    BASE["FROM ubuntu:20.04<br/>base stage"]
    DEPS["FROM cxx-common-vcpkg-builder<br/>deps stage"]
    BUILD["FROM deps<br/>build stage"]
    DIST["FROM base<br/>dist stage"]
    BINJA["FROM dist<br/>binja stage"]
    
    subgraph "deps Stage"
        DOWNLOAD_VCPKG["Download cxx-common<br/>vcpkg tarball"]
        EXTRACT["Extract VCPKG packages"]
    end
    
    subgraph "build Stage"
        COPY_SRC["COPY source code"]
        VENV["Create Python venv"]
        BUILD_REMILL["Build Remill<br/>cmake -G Ninja<br/>-DCMAKE_TOOLCHAIN_FILE"]
        BUILD_ANVILL["Build Anvill<br/>cmake -G Ninja<br/>-DCMAKE_TOOLCHAIN_FILE"]
        RUN_TESTS["Run Tests<br/>ctest -V"]
    end
    
    subgraph "dist Stage"
        COPY_INSTALL["COPY from build<br/>/opt/trailofbits"]
        ENTRYPOINT["ENTRYPOINT<br/>anvill-decompile-spec"]
    end
    
    BASE --> DIST
    DEPS --> BUILD
    DEPS --> DOWNLOAD_VCPKG
    DOWNLOAD_VCPKG --> EXTRACT
    
    BUILD --> COPY_SRC
    COPY_SRC --> VENV
    VENV --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> RUN_TESTS
    
    BUILD --> COPY_INSTALL
    COPY_INSTALL --> ENTRYPOINT
    DIST --> BINJA
```

**Build Arguments** ([Dockerfile:1-7]()):
- `LLVM_VERSION`: LLVM version (14 or 15)
- `UBUNTU_VERSION`: Ubuntu base (20.04)
- `ARCH`: Architecture (amd64, arm64)
- `CXX_COMMON_VERSION`: cxx-common release version
- `LIBRARIES`: Installation prefix (`/opt/trailofbits`)

**Key CMake Configuration** ([Dockerfile:77-84,90-100]()):
```bash
cmake -G Ninja \
    -DCMAKE_INSTALL_PREFIX=${LIBRARIES} \
    -DCMAKE_TOOLCHAIN_FILE=/dependencies/vcpkg_..._amd64/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
    -DANVILL_ENABLE_INSTALL=true \
    -DANVILL_ENABLE_TESTS=true
```

The final image sets up the environment:
```bash
ENV PATH="/opt/trailofbits/bin:${PATH}"
ENV LLVM_VERSION_NUM=${LLVM_VERSION}
ENV LLVM_VERSION=llvm${LLVM_VERSION}
```

Sources: [Dockerfile:1-137]()

## CCache Integration

Anvill integrates CCache for faster rebuilds through `cmake/ccache.cmake` (referenced in [CMakeLists.txt:12]()):

The CI workflows configure CCache with:
```bash
export CCACHE_DIR=/path/to/ccache
```

And cache the directory across builds ([.github/workflows/build.yml:106-115,457-466]()), significantly reducing compilation time for incremental builds.

Sources: [CMakeLists.txt:12](), [.github/workflows/build.yml:106-115,225-226,240-241]()

## Compilation Flags and Standards

The build system enforces strict compilation settings:

**C++ Standard** ([CMakeLists.txt:58-60]()):
```cmake
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_EXTENSIONS OFF)
```

**Debug Build Flags** ([CMakePresets.json:14-15]()):
```cmake
CMAKE_C_FLAGS="-fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0"
CMAKE_CXX_FLAGS="-fno-omit-frame-pointer -fno-optimize-sibling-calls -gfull -O0"
```

These flags ensure:
- Frame pointers preserved for debugging
- Sibling call optimization disabled for clearer stack traces
- Full debug information
- No optimization for accurate debugging

Sources: [CMakeLists.txt:58-60](), [CMakePresets.json:14-15]()

## Build Configuration Summary

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Configuration Methods"
        MANUAL["Manual CMake<br/>cmake -B build -S .<br/>-DCMAKE_TOOLCHAIN_FILE=..."]
        PRESET["Preset-Based<br/>cmake --preset vcpkg-x64-rel"]
        BUILD_SH["build.sh Script<br/>Downloads dependencies"]
        PRESET_SH["build-preset.sh Script<br/>Requires pre-downloaded deps"]
        DOCKER["Docker Build<br/>Fully automated"]
    end
    
    subgraph "Dependency Sources"
        SYSTEM["System Packages"]
        VCPKG_MANUAL["Manual VCPKG Build"]
        CXX_COMMON["cxx-common Prebuilt"]
    end
    
    subgraph "Build Outputs"
        BINARIES["Binaries<br/>anvill-decompile-spec"]
        LIBRARIES["Libraries<br/>libanvill"]
        PYTHON["Python Package"]
        PACKAGES["Packages<br/>.deb .rpm .tar.gz"]
    end
    
    DEV --> MANUAL
    DEV --> PRESET
    DEV --> BUILD_SH
    DEV --> PRESET_SH
    DEV --> DOCKER
    
    SYSTEM --> MANUAL
    VCPKG_MANUAL --> MANUAL
    CXX_COMMON --> BUILD_SH
    CXX_COMMON --> PRESET_SH
    CXX_COMMON --> DOCKER
    
    MANUAL --> BINARIES
    PRESET --> BINARIES
    BUILD_SH --> PACKAGES
    PRESET_SH --> BINARIES
    DOCKER --> BINARIES
    
    BINARIES --> LIBRARIES
    BINARIES --> PYTHON
```

**Recommended Approaches**:

1. **Local Development**: Use `build-preset.sh` with presets for fastest iteration
2. **From Scratch**: Use `build.sh` for automated dependency download and packaging
3. **Containerized**: Use Docker for reproducible builds
4. **CI/CD**: Use preset-based builds with CCache for optimal performance

Sources: [scripts/build.sh:1-472](), [scripts/build-preset.sh:1-160](), [CMakePresets.json:1-135](), [Dockerfile:50-103]()

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [ci/BinaryNinja-headless.zip.gpg](ci/BinaryNinja-headless.zip.gpg)
- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [ci/challenge_bins_test_settings.json](ci/challenge_bins_test_settings.json)
- [scripts/build.sh](scripts/build.sh)
- [scripts/emit-artifact.sh](scripts/emit-artifact.sh)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-amp-challenge-bins.sh](scripts/test-amp-challenge-bins.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)

</details>



## Purpose and Scope

This document describes Anvill's continuous integration and continuous deployment (CI/CD) infrastructure, including GitHub Actions workflows, build matrices, caching strategies, Docker image generation, and the release process. For information about the CMake build system configuration and presets, see [Build System Details](#8.1). For details on test suites and benchmarking methodology, see [Testing and Benchmarking](#8.3).

The CI/CD infrastructure ensures that Anvill builds correctly across multiple platforms and LLVM versions, runs comprehensive test suites, and produces distributable packages and Docker images.

## GitHub Actions Workflow Architecture

### Workflow Triggers

The main build workflow is defined in [.github/workflows/build.yml:1-754]() and triggers on three events:

| Event Type | Configuration | Purpose |
|------------|---------------|---------|
| `push` | All branches and tags ([.github/workflows/build.yml:16-21]()) | Continuous integration on every commit |
| `pull_request` | All branches ([.github/workflows/build.yml:23-25]()) | Validation of pull requests |
| Tag push | Pattern: `refs/tags/*` ([.github/workflows/build.yml:20-21]()) | Triggers release process |

### Job Structure

```mermaid
graph TB
    cleanup["cleanup_stale_workflows"]
    
    cleanup --> build_linux["build_linux"]
    cleanup --> build_macos["build_macos"]
    cleanup --> docker["Docker_Linux"]
    
    build_linux --> release["release_packages"]
    build_macos --> release
    
    subgraph "Linux Build Matrix"
        build_linux
    end
    
    subgraph "macOS Build Matrix"
        build_macos
    end
    
    subgraph "Docker Build Matrix"
        docker
    end
    
    subgraph "Release (tags only)"
        release
    end
```

**Sources:** [.github/workflows/build.yml:28-735]()

## Build Matrix Configuration

### Linux Build Matrix

The `build_linux` job uses a comprehensive build matrix defined at [.github/workflows/build.yml:50-58]():

| Matrix Dimension | Values | Purpose |
|------------------|--------|---------|
| `image.name` | `ubuntu` | Base OS distribution |
| `image.tag` | `20.04` | Ubuntu version |
| `llvm` | `14`, `15` | LLVM version to build against |
| `cxxcommon_version` | `v0.2.16` | cxx-common dependency version |
| `binja.channel` | `headless` | Binary Ninja variant |
| `binja.version` | `3.1.3479` | Binary Ninja version for tests |

This configuration produces 2 build variants (LLVM 14 and 15) for Ubuntu 20.04.

**Sources:** [.github/workflows/build.yml:50-58]()

### macOS Build Matrix

The `build_macos` job matrix ([.github/workflows/build.yml:410-415]()) is more constrained:

| Matrix Dimension | Values |
|------------------|--------|
| `os` | `macos-11` |
| `llvm` | `14`, `15` |
| `cxxcommon_version` | `v0.2.16` |

**Sources:** [.github/workflows/build.yml:410-415]()

### Docker Build Matrix

The `Docker_Linux` job ([.github/workflows/build.yml:736-754]()) builds Docker images:

| Matrix Dimension | Values |
|------------------|--------|
| `llvm` | `14`, `15` |
| `ubuntu` | `20.04` |
| `binja.channel` | `headless` |
| `binja.version` | `3.1.3479` |

**Sources:** [.github/workflows/build.yml:741-746]()

## Dependency Management and Caching

### Directory Structure

```mermaid
graph TB
    workspace["Workspace Root"]
    
    workspace --> src["src/<br/>Source Code"]
    workspace --> build["build/<br/>Build Artifacts"]
    workspace --> install["install/<br/>Installation Staging"]
    workspace --> downloads["downloads/<br/>Cached Downloads"]
    workspace --> ccache["ccache/<br/>Compiler Cache"]
    workspace --> workspace_dir["workspace/<br/>Preset Builds"]
    
    src --> anvill["anvill/<br/>Anvill Source"]
    src --> irene3["irene3/<br/>Ghidra Spec Gen"]
    
    install --> vcpkg["vcpkg/<br/>C++ Dependencies"]
    install --> remill["remill/<br/>Remill Installation"]
    install --> anvill_install["anvill/<br/>Anvill Installation"]
    
    build --> remill_build["remill_build/"]
    build --> anvill_build["anvill_build/"]
```

Build paths are configured in [.github/workflows/build.yml:69-93]() for Linux and [.github/workflows/build.yml:420-444]() for macOS using the `build_paths` step.

**Sources:** [.github/workflows/build.yml:69-93](), [.github/workflows/build.yml:420-444]()

### VCPKG Cache Strategy

The workflow downloads pre-built cxx-common packages containing VCPKG dependencies:

```mermaid
graph LR
    check["Check Local Cache"]
    download["Download from<br/>GitHub Releases"]
    extract["Extract Archive"]
    use["Use Dependencies"]
    
    check -->|"Cache Miss"| download
    check -->|"Cache Hit"| use
    download --> extract
    extract --> use
```

The download logic is implemented at [.github/workflows/build.yml:183-213]() and uses this cache key pattern:
```
gitmodules_${{ matrix.image.name }}_${{ matrix.image.tag }}_${{ matrix.llvm }}_${{ matrix.cxxcommon_version }}_${{ github.sha }}
```

Archive naming convention: `vcpkg_<os>-<version>_llvm-<version>_<arch>.tar.xz`

**Sources:** [.github/workflows/build.yml:95-115](), [.github/workflows/build.yml:183-213]()

### Compiler Cache (ccache)

The workflow uses GitHub Actions cache for `ccache` at [.github/workflows/build.yml:106-115]():

```yaml
key: gitmodules_${{ matrix.image.name }}_${{ matrix.image.tag }}_${{ matrix.llvm }}_${{ matrix.cxxcommon_version }}_${{ github.sha }}
restore-keys: gitmodules_${{ matrix.image.name }}_${{ matrix.image.tag }}_${{ matrix.llvm }}_${{ matrix.cxxcommon_version }}
```

The cache directory is set via `CCACHE_DIR` environment variable throughout build steps ([.github/workflows/build.yml:225](), [.github/workflows/build.yml:240]()).

**Sources:** [.github/workflows/build.yml:106-115]()

## Build Process Pipeline

### Linux Build Steps

```mermaid
graph TB
    setup["Setup Build Paths"]
    deps["Install System Dependencies"]
    clone["Clone Repositories"]
    rust["Install Rust & Just"]
    java["Setup Java 11"]
    ghidra_clone["Clone irene3"]
    ghidra_setup["Setup Ghidra 10.1.5"]
    ghidra_install["Install irene3"]
    
    cxx_download["Download cxx-common"]
    
    remill_cfg["Configure Remill"]
    remill_build["Build Remill"]
    remill_install["Install Remill"]
    remill_preset["Build Remill (Presets)"]
    
    anvill_cfg["Configure Anvill"]
    anvill_build["Build Anvill"]
    anvill_install["Install Anvill"]
    anvill_preset["Build Anvill (Presets)"]
    
    test["Run Unit Tests"]
    package["Create Packages"]
    install_deb["Install DEB Package"]
    integration_amp["Integration Test:<br/>AMP Challenge Bins"]
    
    upload["Upload Artifacts"]
    
    setup --> deps
    deps --> clone
    clone --> rust
    rust --> java
    java --> ghidra_clone
    ghidra_clone --> ghidra_setup
    ghidra_setup --> ghidra_install
    ghidra_install --> cxx_download
    
    cxx_download --> remill_cfg
    remill_cfg --> remill_build
    remill_build --> remill_install
    remill_install --> remill_preset
    
    remill_preset --> anvill_cfg
    anvill_cfg --> anvill_build
    anvill_build --> anvill_install
    anvill_install --> anvill_preset
    
    anvill_preset --> test
    test --> package
    package --> install_deb
    install_deb --> integration_amp
    integration_amp --> upload
```

#### Remill Build Configuration

Remill is built at [.github/workflows/build.yml:221-246]() with these CMake arguments:

```cmake
-DCMAKE_VERBOSE_MAKEFILE=true
-DCMAKE_TOOLCHAIN_FILE="${vcpkg_path}/scripts/buildsystems/vcpkg.cmake"
-DVCPKG_TARGET_TRIPLET="x64-linux-rel"
-G Ninja
```

#### Anvill Build Configuration

Anvill is configured at [.github/workflows/build.yml:273-291]() with:

```cmake
-DCMAKE_VERBOSE_MAKEFILE=true
-DCMAKE_TOOLCHAIN_FILE="${vcpkg_path}/scripts/buildsystems/vcpkg.cmake"
-DVCPKG_TARGET_TRIPLET="x64-linux-rel"
-Dremill_DIR:PATH=${remill_install}/usr/local/lib/cmake/remill
-Dsleigh_DIR:PATH=${remill_install}/usr/local/lib/cmake/sleigh
-DANVILL_ENABLE_TESTS=true
-DANVILL_ENABLE_INSTALL=true
-G Ninja
```

**Sources:** [.github/workflows/build.yml:221-291]()

### Preset-Based Builds

Both Remill and Anvill also perform preset-based builds using `scripts/build-preset.sh` at [.github/workflows/build.yml:262-271]() and [.github/workflows/build.yml:318-327]():

```bash
CMAKE_TOOLCHAIN_FILE=${vcpkg_path}/scripts/buildsystems/vcpkg.cmake \
INSTALL_DIR=${workspace_path} \
scripts/build-preset.sh debug
```

**Sources:** [.github/workflows/build.yml:262-327]()

## Testing Pipeline

### Unit Tests

Unit tests are executed via CTest at [.github/workflows/build.yml:328-336]():

```bash
CTEST_OUTPUT_ON_FAILURE=1 ctest -V
```

Environment variable `BINJA_DECODE_KEY` is provided for Binary Ninja integration tests.

**Sources:** [.github/workflows/build.yml:328-336]()

### Integration Tests

#### Ghidra Integration Setup

The workflow sets up Ghidra-based specification generation:

1. Install Java 11 ([.github/workflows/build.yml:153-156]())
2. Clone `irene3` repository ([.github/workflows/build.yml:157-164]())
3. Download Ghidra 10.1.5 ([.github/workflows/build.yml:171-175]())
4. Install irene3-ghidra plugin ([.github/workflows/build.yml:177-181]())

**Sources:** [.github/workflows/build.yml:153-181]()

#### AMP Challenge Binaries Test

Executes [scripts/test-amp-challenge-bins.sh:1-147]() at [.github/workflows/build.yml:366-375]():

```bash
scripts/test-amp-challenge-bins.sh \
  --ghidra-install-dir $GHIDRA_INSTALL_DIR \
  --decompile-cmd "anvill-decompile-spec"
```

This test:
1. Fetches encrypted AMP challenge binaries using `TOB_AMP_PASSPHRASE`
2. Generates specifications via Ghidra/irene3
3. Decompiles using `anvill-decompile-spec`
4. Validates results against expected outputs
5. Reports statistics via `stats.Stats` class from `lifting-tools-ci`

Test exclusions are configured in [ci/challenge_bins_test_settings.json:1-21]().

**Sources:** [.github/workflows/build.yml:366-375](), [scripts/test-amp-challenge-bins.sh:1-147](), [ci/challenge_bins_test_settings.json:1-21]()

#### AnghaBench-1K Test (Disabled)

The AnghaBench-1K test is currently disabled ([.github/workflows/build.yml:377-384]()) but would execute [scripts/test-angha-1k.sh:1-151](). When enabled, it tests 1,000 functions per architecture using Binary Ninja specification generation.

Test exclusions would be configured in [ci/angha_1k_test_settings.json:1-11]().

**Sources:** [.github/workflows/build.yml:377-384](), [scripts/test-angha-1k.sh:1-151](), [ci/angha_1k_test_settings.json:1-11]()

## Package Creation

### Package Generation

Packages are created using CPack at [.github/workflows/build.yml:338-361]():

```bash
anvill_tag=$(git describe --tags --always --abbrev=0)
anvill_commit=$(git rev-parse HEAD | cut -c1-7)
anvill_version="${anvill_tag:1}.${anvill_commit}"

cpack -D ANVILL_DATA_PATH="${install_path}" \
      -R ${anvill_version} \
      --config "${source_path}/anvill/packaging/main.cmake"
```

This generates three package formats:

| Format | Platform | Output Pattern |
|--------|----------|----------------|
| `.deb` | Debian/Ubuntu | `anvill-<version>-<os>_<llvm>-<arch>.deb` |
| `.rpm` | RHEL/Fedora | `anvill-<version>-<os>_<llvm>-<arch>.rpm` |
| `.tar.gz` | Universal | `anvill-<version>-<os>_<llvm>-<arch>.tar.gz` |

**Sources:** [.github/workflows/build.yml:338-361]()

### Package Testing

The DEB package is validated by installing it on the build host at [.github/workflows/build.yml:362-364]():

```bash
dpkg -i ${deb_package_path}
```

This ensures the package contains all necessary files and dependencies before being released.

**Sources:** [.github/workflows/build.yml:362-364]()

### Artifact Storage

Packages are uploaded as GitHub Actions artifacts at [.github/workflows/build.yml:386-402]():

- **DEB**: `<os>-<version>_llvm<llvm>_deb_package`
- **RPM**: `<os>-<version>_llvm<llvm>_rpm_package`
- **TGZ**: `<os>-<version>_llvm<llvm>_tgz_package`

**Sources:** [.github/workflows/build.yml:386-402]()

## Docker Infrastructure

### Multi-Stage Dockerfile Architecture

```mermaid
graph TB
    build_base["BUILD_BASE<br/>ubuntu:20.04"]
    
    base["base<br/>(Runtime dependencies)"]
    deps["deps<br/>(Build dependencies)"]
    build["build<br/>(Compile Anvill)"]
    dist["dist<br/>(Default image)"]
    binja["binja<br/>(Binary Ninja support)"]
    
    build_base --> base
    build_base -.->|"Different base image"| deps
    
    deps --> build
    base --> dist
    build --> dist
    dist --> binja
```

**Sources:** [Dockerfile:1-137]()

#### Stage 1: `base` (Runtime Environment)

Defined at [Dockerfile:11-23](), installs minimal runtime dependencies:

```dockerfile
FROM ${BUILD_BASE} AS base
RUN apt-get install -qqy \
    git libdbus-1-3 curl unzip \
    python3 python3-pip python3.8 python3.8-venv \
    python3-setuptools xz-utils cmake
```

**Sources:** [Dockerfile:11-23]()

#### Stage 2: `deps` (Build Dependencies)

Defined at [Dockerfile:26-48](), extends `trailofbits/cxx-common-vcpkg-builder-ubuntu`:

1. Install build tools: `xz-utils`, `python3.8-venv`, `make`, `rpm`
2. Download and extract cxx-common VCPKG package from GitHub releases
3. Extract to `/dependencies/vcpkg_ubuntu-<version>_llvm-<version>_amd64/`

**Sources:** [Dockerfile:26-48]()

#### Stage 3: `build` (Compilation)

Defined at [Dockerfile:50-103](), performs the full build:

1. Create Python virtual environment at `/opt/trailofbits/venv` ([Dockerfile:58-62]())
2. Configure git user for submodule operations ([Dockerfile:69]())
3. Update submodules ([Dockerfile:70]())
4. Build Remill ([Dockerfile:72-84]())
5. Build Anvill ([Dockerfile:86-100]())
6. Run tests ([Dockerfile:102-103]())

CMake configuration for Anvill:
```cmake
-DANVILL_ENABLE_INSTALL=true
-DANVILL_ENABLE_TESTS=true
-Dremill_DIR=${LIBRARIES}/cmake/remill
-Dsleigh_DIR=${LIBRARIES}/cmake/sleigh
-DCMAKE_INSTALL_PREFIX:PATH="${LIBRARIES}"
-DCMAKE_TOOLCHAIN_FILE=/dependencies/vcpkg_<...>/scripts/buildsystems/vcpkg.cmake
-DVCPKG_TARGET_TRIPLET=x64-linux-rel
```

**Sources:** [Dockerfile:50-103]()

#### Stage 4: `dist` (Distribution Image)

Defined at [Dockerfile:105-120](), the default target:

1. Copy artifacts from `build` stage to `/opt/trailofbits/`
2. Set `PATH=/opt/trailofbits/bin:${PATH}`
3. Set working directory to `/anvill/local` for mounting user binaries
4. Set entrypoint to `anvill-decompile-spec`

**Usage:**
```bash
docker run anvill-llvm15-ubuntu20.04-amd64 --spec input.json --bc_out output.bc
```

**Sources:** [Dockerfile:105-120]()

#### Stage 5: `binja` (Binary Ninja Support)

Defined at [Dockerfile:122-133](), extends `dist`:

1. Install GPG and unzip for Binary Ninja installation
2. Copy entrypoint script: `scripts/docker-spec-entrypoint.sh`
3. Set custom entrypoint that can invoke Binary Ninja for specification generation

**Sources:** [Dockerfile:122-133]()

### Docker Build Command

Docker images are built in the workflow at [.github/workflows/build.yml:751-753]():

```bash
docker build . \
  -t docker.pkg.github.com/lifting-bits/anvill/anvill-llvm${LLVM}-ubuntu${UBUNTU}-amd64:latest \
  -f Dockerfile \
  --target=dist \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg ARCH=amd64 \
  --build-arg LLVM_VERSION=${LLVM}
```

Build arguments:

| Argument | Default | Purpose |
|----------|---------|---------|
| `LLVM_VERSION` | `15` | LLVM major version |
| `ARCH` | `amd64` | Target architecture |
| `UBUNTU_VERSION` | `20.04` | Ubuntu base version |
| `CXX_COMMON_VERSION` | `0.2.16` | cxx-common release version |
| `LIBRARIES` | `/opt/trailofbits` | Installation prefix |

**Sources:** [Dockerfile:1-7](), [.github/workflows/build.yml:751-753]()

## Release Process

### Release Job Trigger

The `release_packages` job is conditionally executed at [.github/workflows/build.yml:668-735]():

```yaml
if: github.event_name == 'push' && startsWith(github.event.ref, 'refs/tags')
```

It depends on both `build_linux` and `build_macos` completing successfully.

**Sources:** [.github/workflows/build.yml:668-672]()

### Release Workflow

```mermaid
graph TB
    trigger["Tag Push Event"]
    clone["Clone Repository"]
    changelog["Generate Changelog"]
    download["Download All Artifacts"]
    create["Create Draft Release"]
    
    group_ubuntu["Package Ubuntu<br/>Artifacts into ZIP"]
    group_macos["Package macOS<br/>Artifacts into ZIP"]
    
    upload_ubuntu["Upload Ubuntu ZIP"]
    upload_macos["Upload macOS ZIP"]
    
    trigger --> clone
    clone --> changelog
    changelog --> download
    download --> create
    
    create --> group_ubuntu
    create --> group_macos
    
    group_ubuntu --> upload_ubuntu
    group_macos --> upload_macos
```

#### Changelog Generation

Generated using [scripts/generate_changelog.sh]() at [.github/workflows/build.yml:681-685]():

```bash
./scripts/generate_changelog.sh changelog.md
```

The changelog is included in the release body.

**Sources:** [.github/workflows/build.yml:681-685]()

#### Artifact Download

All artifacts from `build_linux` and `build_macos` jobs are downloaded at [.github/workflows/build.yml:687-688]() using `actions/download-artifact@v2`.

**Sources:** [.github/workflows/build.yml:687-688]()

#### Release Creation

A draft release is created at [.github/workflows/build.yml:690-702]():

```yaml
- uses: actions/create-release@v1
  env:
    GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
  with:
    tag_name: ${{ github.ref }}
    release_name: Version ${{ github.ref }}
    body_path: anvill/changelog.md
    draft: true
    prerelease: true
```

**Sources:** [.github/workflows/build.yml:690-702]()

#### Artifact Grouping

Platform-specific packages are grouped into ZIP archives at [.github/workflows/build.yml:704-710]():

```bash
zip -r9 anvill_ubuntu-20.04_packages.zip ubuntu-20.04*
zip -r9 anvill_macos-11_packages.zip macos-11*
```

Each ZIP contains:
- DEB package (Ubuntu only)
- RPM package (Ubuntu only)  
- TAR.GZ package (both platforms)

**Sources:** [.github/workflows/build.yml:704-710]()

#### Asset Upload

ZIP archives are uploaded as release assets at [.github/workflows/build.yml:712-734]() using `actions/upload-release-asset@v1`.

**Sources:** [.github/workflows/build.yml:712-734]()

## Alternative Build Scripts

### Standalone Build Script

[scripts/build.sh:1-472]() provides a standalone build script for local development:

```bash
./scripts/build.sh \
  --prefix /usr/local \
  --llvm-version 15 \
  --build-dir anvill-build \
  --install
```

Key features:
- Downloads cxx-common packages automatically
- Detects OS version and architecture
- Builds both Remill and Anvill
- Supports `--install` (install only) or packaging mode
- Configurable via command-line arguments

**Sources:** [scripts/build.sh:1-472]()

### Preset-Based Build

Both Remill and Anvill support CMake presets via `scripts/build-preset.sh`, invoked in CI at [.github/workflows/build.yml:271]() and [.github/workflows/build.yml:327]().

**Sources:** [.github/workflows/build.yml:262-327]()

## Optimization Strategies

### Parallel Build Jobs

Build job counts are calculated dynamically:

**Linux:** `nproc + 1` ([.github/workflows/build.yml:215-219]())
**macOS:** `sysctl -n hw.logicalcpu + 1` ([.github/workflows/build.yml:519-523]())

```bash
cmake --build . -j ${job_count}
```

**Sources:** [.github/workflows/build.yml:215-219](), [.github/workflows/build.yml:519-523]()

### Cache Effectiveness

Cache restoration uses hierarchical keys:

```yaml
key: gitmodules_${os}_${llvm}_${version}_${sha}
restore-keys: gitmodules_${os}_${llvm}_${version}
```

This allows:
1. Exact match on current commit (ideal)
2. Fallback to same configuration, different commit (still very effective)
3. Cold start if no match (rare)

**Sources:** [.github/workflows/build.yml:100-115]()

### Artifact Compression

Packages use parallel XZ compression (`pixz`) for faster artifact creation, as seen in [scripts/emit-artifact.sh:15-18]():

```bash
tar -Ipixz -cf ${output} -C /opt/trailofbits anvill remill
```

**Sources:** [scripts/emit-artifact.sh:15-18]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/angha_1k_test_settings.json](ci/angha_1k_test_settings.json)
- [ci/challenge_bins_test_settings.json](ci/challenge_bins_test_settings.json)
- [ci/switcher.py](ci/switcher.py)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [scripts/build.sh](scripts/build.sh)
- [scripts/run-on-anghabench.sh](scripts/run-on-anghabench.sh)
- [scripts/test-amp-challenge-bins.sh](scripts/test-amp-challenge-bins.sh)
- [scripts/test-angha-1k.sh](scripts/test-angha-1k.sh)

</details>



This page documents Anvill's testing infrastructure, including unit tests, integration tests with benchmark datasets, and the roundtrip testing methodology used to validate end-to-end decompilation correctness. For information about the CI/CD build system that executes these tests, see [CI/CD Infrastructure](#8.2). For details on build configuration options, see [Build System Details](#8.1).

## Testing Layers

Anvill employs a multi-layered testing strategy covering unit tests, integration tests, and roundtrip validation.

```mermaid
graph TB
    subgraph "Unit Testing Layer"
        CTEST["CTest Test Runner"]
        DOCTEST["doctest Framework"]
        UNIT_TESTS["C++ Unit Tests<br/>bin/Decompile/tests/"]
        
        CTEST --> DOCTEST
        DOCTEST --> UNIT_TESTS
    end
    
    subgraph "Integration Testing Layer"
        ANGHA["AnghaBench-1K Dataset<br/>1000 binaries per arch"]
        AMP["AMP Challenge Binaries<br/>Trail of Bits challenge set"]
        GHIDRA_INT["Ghidra Integration<br/>irene3 spec generation"]
        
        TEST_SCRIPT["tool_run_scripts/anvill.py"]
        STATS["statistics collection<br/>stats.json"]
        
        ANGHA --> TEST_SCRIPT
        AMP --> TEST_SCRIPT
        GHIDRA_INT --> TEST_SCRIPT
        TEST_SCRIPT --> STATS
    end
    
    subgraph "Roundtrip Testing Layer"
        RT_COMPILE1["1. Compile C to Binary<br/>clang"]
        RT_SPEC["2. Generate Spec<br/>python3 -m anvill"]
        RT_DECOMPILE["3. Decompile to LLVM IR<br/>anvill-decompile-spec"]
        RT_COMPILE2["4. Recompile LLVM IR<br/>clang"]
        RT_COMPARE["5. Compare Outputs"]
        
        RT_COMPILE1 --> RT_SPEC
        RT_SPEC --> RT_DECOMPILE
        RT_DECOMPILE --> RT_COMPILE2
        RT_COMPILE2 --> RT_COMPARE
    end
    
    subgraph "CI Execution Environment"
        GH_ACTIONS["GitHub Actions"]
        DOCKER_BUILD["Docker Build<br/>Dockerfile:103"]
        BUILD_MATRIX["Build Matrix<br/>LLVM 14/15<br/>Ubuntu 20.04<br/>macOS 11"]
        
        GH_ACTIONS --> BUILD_MATRIX
        BUILD_MATRIX --> DOCKER_BUILD
    end
    
    BUILD_MATRIX -.-> CTEST
    BUILD_MATRIX -.-> TEST_SCRIPT
    BUILD_MATRIX -.-> RT_COMPILE1
```

**Sources:** [.github/workflows/build.yml:1-754](), [Dockerfile:103](), [bin/Decompile/tests/scripts/roundtrip.py:1-177](), [scripts/test-angha-1k.sh:1-151]()

### Unit Tests

Unit tests are implemented using the `doctest` C++ testing framework and executed via CTest. Tests are enabled at build time with the CMake option `-DANVILL_ENABLE_TESTS=true`.

**Key Characteristics:**
- Located in `bin/Decompile/tests/`
- Run automatically during Docker builds
- Execute in CI on every push and pull request
- Parallel execution supported

**Running Unit Tests Locally:**
```bash
# Configure with tests enabled
cmake -B build -S . -DANVILL_ENABLE_TESTS=true

# Build
cmake --build build

# Run tests
cd build && ctest -V
```

**CI Execution:**
- Docker: [Dockerfile:103]() runs `CTEST_OUTPUT_ON_FAILURE=1 ctest -V`
- GitHub Actions: [.github/workflows/build.yml:328-336]() executes tests with full output on failure

**Sources:** [README.md:99-103](), [Dockerfile:102-103](), [.github/workflows/build.yml:328-336]()

### Integration Tests

Integration tests validate Anvill against real-world benchmark datasets, testing both specification generation (Python frontend) and decompilation (C++ backend) across multiple architectures.

| Test Dataset | Binary Count | Architectures | Purpose | Status |
|--------------|--------------|---------------|---------|--------|
| AnghaBench-1K | 1,000 per arch | x86, amd64, armv7, arm64 | Broad coverage testing | Currently disabled in CI |
| AMP Challenge Binaries | ~20 per arch | x86, amd64, armv7, arm64 | Challenging edge cases | Active in CI |
| Ghidra Integration | Varies | Multiple | Ghidra plugin validation | Active in CI |

**Sources:** [.github/workflows/build.yml:366-385](), [scripts/test-angha-1k.sh:1-151](), [scripts/test-amp-challenge-bins.sh:1-147]()

#### AnghaBench-1K Integration Test

AnghaBench-1K contains 1,000 binaries per architecture extracted from real-world open-source projects. This test is currently commented out in CI but can be run manually.

```mermaid
graph LR
    FETCH["fetch_anghabench.sh<br/>--run-size 1k<br/>--binaries"]
    EXTRACT["Extract Archives<br/>tar -xJf *.tar.xz"]
    
    subgraph "Per Architecture Testing"
        BINARIES["binaries/arch/"]
        ANVILL_PY["anvill.py<br/>--anvill-python<br/>--anvill-decompile"]
        SPEC_GEN["Spec Generation<br/>python/stats.json"]
        DECOMPILE["Decompilation<br/>decompile/stats.json"]
        CHECK["check_test()<br/>Validate Failures"]
    end
    
    FETCH --> EXTRACT
    EXTRACT --> BINARIES
    BINARIES --> ANVILL_PY
    ANVILL_PY --> SPEC_GEN
    ANVILL_PY --> DECOMPILE
    SPEC_GEN --> CHECK
    DECOMPILE --> CHECK
```

**Test Configuration:** [ci/angha_1k_test_settings.json]() contains test-specific settings including ignored tests and timeout values.

**Ignored Tests:** Some binaries are excluded due to known issues:
- `SoftEtherVPN/src/See/extr_memory_t.h_SW_LONG_AT` (all architectures)
- Python-compiled ELF files with specific extraction issues
- FFmpeg/reactos edge cases

**Running Manually:**
```bash
./scripts/test-angha-1k.sh \
  --python-cmd "python3 -m anvill" \
  --decompile-cmd "anvill-decompile-spec"
```

**Sources:** [scripts/test-angha-1k.sh:1-151](), [ci/angha_1k_test_settings.json:1-12](), [.github/workflows/build.yml:377-384]()

#### AMP Challenge Binaries Integration Test

The AMP Challenge Binaries are a curated set of challenging test cases developed by Trail of Bits to stress-test lifting and decompilation tools.

```mermaid
graph TB
    FETCH_AMP["fetch_amp_challengebins.sh<br/>TOB_AMP_PASSPHRASE required"]
    EXTRACT_AMP["Extract Archives"]
    
    subgraph "Ghidra-Based Testing"
        GHIDRA["Ghidra 10.1.5<br/>GHIDRA_INSTALL_DIR"]
        IRENE3["irene3 Plugin<br/>Spec Generation"]
        BINARIES["challenge-binaries/"]
        
        GHIDRA --> IRENE3
        IRENE3 --> BINARIES
    end
    
    ANVILL_TEST["anvill.py<br/>--ghidra-install-dir<br/>--anvill-decompile"]
    STATS_OUT["results/challenge-binaries/<br/>python/stats.json<br/>decompile/stats.json"]
    BENCHMARK["Benchmark Output<br/>--dump-benchmark"]
    
    FETCH_AMP --> EXTRACT_AMP
    EXTRACT_AMP --> BINARIES
    BINARIES --> ANVILL_TEST
    ANVILL_TEST --> STATS_OUT
    ANVILL_TEST --> BENCHMARK
```

**Test Configuration:** [ci/challenge_bins_test_settings.json]() specifies:
- Timeout: 800 seconds per test
- Ignored tests: All Go binaries from `challenge-3` (known incompatibility)

**CI Integration:** [.github/workflows/build.yml:366-376]() executes this test after DEB package installation:
1. Install Python requirements from `libraries/lifting-tools-ci/requirements.txt`
2. Run test script with Ghidra integration
3. Validate statistics for failures

**Sources:** [scripts/test-amp-challenge-bins.sh:1-147](), [ci/challenge_bins_test_settings.json:1-21](), [.github/workflows/build.yml:366-376]()

## Roundtrip Testing Methodology

Roundtrip tests validate end-to-end correctness by compiling source code, lifting it to LLVM IR, recompiling, and comparing execution behavior.

### Roundtrip Test Flow

```mermaid
graph TD
    SOURCE["C Source File<br/>bin/Decompile/tests/"]
    
    subgraph "Forward Path"
        COMPILE1["clang compile<br/>source.c → binary"]
        RUN1["Execute Binary<br/>Capture stdout/stderr/exitcode"]
        SPEC["python3 -m anvill<br/>--bin_in binary<br/>--spec_out spec.json"]
        DECOMPILE["anvill-decompile-spec<br/>--spec spec.json<br/>--bc_out lifted.bc"]
    end
    
    subgraph "Return Path"
        COMPILE2["clang compile<br/>lifted.bc → rebuilt<br/>-Wno-everything"]
        RUN2["Execute Rebuilt<br/>Capture stdout/stderr/exitcode"]
    end
    
    COMPARE["Compare Outputs<br/>assertEqual stdout<br/>assertEqual stderr<br/>assertEqual returncode"]
    CLEANUP["Cleanup or Save<br/>If workspace specified,<br/>keep artifacts"]
    
    SOURCE --> COMPILE1
    COMPILE1 --> RUN1
    RUN1 --> SPEC
    SPEC --> DECOMPILE
    DECOMPILE --> COMPILE2
    COMPILE2 --> RUN2
    RUN1 --> COMPARE
    RUN2 --> COMPARE
    COMPARE --> CLEANUP
```

**Implementation:** [bin/Decompile/tests/scripts/roundtrip.py]() implements the roundtrip test harness using Python's `unittest` framework.

**Key Functions:**
- `compile()`: Compiles source or bitcode to binary
- `specify()`: Generates specification from binary
- `decompile()`: Lifts specification to LLVM IR
- `roundtrip()`: Orchestrates full roundtrip cycle

**Command Log:** Each test run creates `commands.log` in the workspace directory documenting all executed commands for debugging.

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:1-177]()

### Test Case Organization

```
bin/Decompile/tests/
├── scripts/
│   └── roundtrip.py           # Test harness
└── broken_cases/               # Known failing tests
    ├── binja_var_none_type.c  # Binary Ninja type extraction issue
    └── cast.c                  # Address cast edge case
```

**Broken Cases:** Tests in `broken_cases/` document known limitations:
- `binja_var_none_type.c`: Binary Ninja produces variables with `None` type
- `cast.c`: Casting global variable addresses to integers

**Usage:**
```bash
python3 roundtrip.py \
  /path/to/anvill-decompile-spec \
  /path/to/tests/directory \
  /path/to/clang \
  /optional/workspace/dir \
  --timeout 60
```

**Sources:** [bin/Decompile/tests/scripts/roundtrip.py:148-176](), [bin/Decompile/tests/broken_cases/binja_var_none_type.c:1-23](), [bin/Decompile/tests/broken_cases/cast.c:1-4]()

## Statistics Collection and Analysis

Integration tests collect detailed statistics about test outcomes using the `Stats` class from `lifting-tools-ci`.

### Statistics Schema

Test results are stored in `stats.json` files with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `run_name` | string | Identifier for the test run |
| `tests` | object | Map of test name to outcome |
| `ignored` | array | List of intentionally ignored tests |
| `failed` | array | List of failed test names |
| `passed` | array | List of passed test names |
| `total_count` | integer | Total tests executed |
| `fail_count` | integer | Number of failures |
| `pass_count` | integer | Number of passes |

**Analysis Functions:**
- `get_fail_count()`: Returns number of failures
- `print_fails()`: Outputs detailed failure information
- `load_json()`: Loads statistics from stdin or file

**Sources:** [scripts/test-angha-1k.sh:27-43](), [scripts/test-amp-challenge-bins.sh:17-44]()

### Failure Validation

Both integration test scripts ([test-angha-1k.sh]() and [test-amp-challenge-bins.sh]()) use the `check_test()` function to validate outcomes:

```bash
function check_test() {
    local input_json=${1}
    
    # Count failures
    fail_msg=$(PYTHONPATH=${SRC_DIR}/libraries/lifting-tools-ci/tool_run_scripts \
        python3 -c "import stats,sys; s=stats.Stats(); \
        s.load_json(sys.stdin); print(s.get_fail_count())" < ${input_json})
    
    # Print failure details
    PYTHONPATH=${SRC_DIR}/libraries/lifting-tools-ci/tool_run_scripts \
        python3 -c "import stats,sys; s=stats.Stats(); \
        s.load_json(sys.stdin); s.print_fails()" < ${input_json}
    
    if [[ "${fail_msg}" != "0" ]]; then
        return 1
    fi
    
    return 0
}
```

**Sources:** [scripts/test-angha-1k.sh:17-44](), [scripts/test-amp-challenge-bins.sh:17-44]()

## CI/CD Test Execution

### GitHub Actions Test Matrix

```mermaid
graph TB
    TRIGGER["GitHub Actions Trigger<br/>Push/PR/Tag"]
    
    subgraph "Build Matrix"
        LINUX["Linux Builds<br/>Ubuntu 20.04"]
        MACOS["macOS Builds<br/>macOS 11"]
        
        LLVM14["LLVM 14"]
        LLVM15["LLVM 15"]
        
        LINUX --> LLVM14
        LINUX --> LLVM15
        MACOS --> LLVM14
        MACOS --> LLVM15
    end
    
    subgraph "Test Stages"
        UNIT["Unit Tests<br/>ctest -V"]
        GHIDRA["Ghidra Integration<br/>irene3 + AMP bins"]
        BINJA["Binary Ninja Integration<br/>Optional BINJA_DECODE_KEY"]
    end
    
    TRIGGER --> LINUX
    TRIGGER --> MACOS
    
    LLVM14 --> UNIT
    LLVM15 --> UNIT
    UNIT --> GHIDRA
    GHIDRA --> BINJA
```

**Platform-Specific Execution:**
- **Linux:** Full test suite including AMP Challenge Binaries
- **macOS:** Unit tests only (no Binary Ninja integration in CI)

**Caching Strategy:**
- `ccache`: Compilation cache ([.github/workflows/build.yml:106-115]())
- VCPKG downloads: Dependency cache ([.github/workflows/build.yml:95-104]())

**Sources:** [.github/workflows/build.yml:47-667]()

### Docker Build Testing

Docker builds execute tests as part of the image creation process:

```dockerfile
# Run Anvill tests
RUN cd build && CTEST_OUTPUT_ON_FAILURE=1 ctest -V
```

This ensures that distributed Docker images only contain tested, working builds.

**Sources:** [Dockerfile:102-103]()

## Test Configuration Files

### AnghaBench-1K Configuration

[ci/angha_1k_test_settings.json]() excludes problematic tests:
```json
{
    "tests.ignore": [
        "x86/SoftEtherVPN/src/See/extr_memory_t.h_SW_LONG_AT",
        "amd64/SoftEtherVPN/src/See/extr_memory_t.h_SW_LONG_AT",
        "armv7/SoftEtherVPN/src/See/extr_memory_t.h_SW_LONG_AT",
        "amd64/python/success/reactos/drivers/...",
        ...
    ]
}
```

**Sources:** [ci/angha_1k_test_settings.json:1-12]()

### AMP Challenge Configuration

[ci/challenge_bins_test_settings.json]() sets longer timeouts and ignores Go binaries:
```json
{
    "timeout.seconds": "800",
    "tests.ignore": [
        "challenge-3_amd64_program_go_patched.elf",
        "challenge-3_amd64_program_go.elf",
        ...
    ]
}
```

**Rationale:** Go binaries use unconventional calling conventions and runtime structures not yet supported by Anvill.

**Sources:** [ci/challenge_bins_test_settings.json:1-21]()

## Binary Ninja Version Management

For tests requiring Binary Ninja, the `switcher.py` script manages version selection:

```python
def main():
    channel = UpdateChannel[args.channel_string]
    for v in channel.versions:
        if args.version_string in v.version:
            v.update()
            if is_update_installation_pending():
                install_pending_update()
```

**Usage in CI:**
```bash
python3 ci/switcher.py --version ${BINJA_VERSION} ${BINJA_CHANNEL}
```

**Sources:** [ci/switcher.py:1-44](), [.github/workflows/build.yml:42]()

## Benchmark Datasets

### Dataset Fetching

Integration test scripts fetch datasets from Trail of Bits infrastructure:

**AnghaBench:**
```bash
datasets/fetch_anghabench.sh --run-size 1k --binaries --clang ${LLVM_VERSION}
```

**AMP Challenge Binaries:**
```bash
TOB_AMP_PASSPHRASE=${TOB_AMP_PASSPHRASE} \
  datasets/fetch_amp_challengebins.sh
```

Datasets are compressed with `pixz` for faster extraction and distributed via DigitalOcean Spaces S3-compatible storage.

**Sources:** [scripts/run-on-anghabench.sh:61](), [scripts/test-amp-challenge-bins.sh:104]()

### Architecture Coverage

All datasets include binaries for:
- **x86**: 32-bit Intel/AMD
- **amd64**: 64-bit Intel/AMD (x86_64)
- **armv7**: 32-bit ARM
- **arm64**: 64-bit ARM (aarch64)

This ensures cross-architecture validation of lifting and calling convention implementations.

**Sources:** [ci/angha_1k_test_settings.json:1-12](), [ci/challenge_bins_test_settings.json:1-21]()

## Running Tests Locally

### Quick Start

```bash
# Enable tests in build
cmake -B build -S . \
  -DANVILL_ENABLE_TESTS=true \
  -Dremill_DIR=/path/to/remill

# Build
cmake --build build -j$(nproc)

# Run unit tests
cd build && ctest -V
```

### Integration Tests

```bash
# AnghaBench-1K (requires Python dependencies)
pip install -r libraries/lifting-tools-ci/requirements.txt
./scripts/test-angha-1k.sh \
  --python-cmd "python3 -m anvill" \
  --decompile-cmd "anvill-decompile-spec"

# AMP Challenge Binaries (requires Ghidra and passphrase)
export TOB_AMP_PASSPHRASE="..."
export GHIDRA_INSTALL_DIR="/path/to/ghidra"
./scripts/test-amp-challenge-bins.sh \
  --ghidra-install-dir "${GHIDRA_INSTALL_DIR}" \
  --decompile-cmd "anvill-decompile-spec"
```

### Roundtrip Tests

```bash
cd bin/Decompile/tests
python3 scripts/roundtrip.py \
  /path/to/anvill-decompile-spec \
  /path/to/test/cases \
  /path/to/clang \
  /tmp/workspace \
  --timeout 60
```

**Sources:** [README.md:99-103](), [scripts/test-angha-1k.sh:85-151](), [scripts/test-amp-challenge-bins.sh:85-147](), [bin/Decompile/tests/scripts/roundtrip.py:148-176]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/var.py](python/anvill/var.py)
- [setup.py](setup.py)

</details>



This section provides quick reference documentation for Anvill's command-line interfaces, programming APIs, and configuration options. It is organized as a lookup resource for developers and users working with Anvill.

For detailed explanations of underlying concepts and workflows, see:
- Specification format details: [Specification Format](#4.2)
- Type system implementation: [Type System](#5.1)
- Python integration examples: [Python Frontend](#5)
- C++ implementation details: [C++ Backend](#6)

---

## 9.1 Command-Line Tools

### anvill-decompile-spec

The primary decompilation tool that consumes JSON/Protobuf specifications and produces LLVM IR.

#### Synopsis

```bash
anvill-decompile-spec --spec <path> [options]
```

#### Required Flags

| Flag | Type | Description |
|------|------|-------------|
| `--spec` | string | Path to JSON or Protobuf specification file. Use `/dev/stdin` or `-` for standard input. |

#### Output Flags

| Flag | Type | Description |
|------|------|-------------|
| `--ir_out` | string | Path to save LLVM IR in text format (`.ll` file). |
| `--bc_out` | string | Path to save LLVM bitcode in binary format (`.bc` file). |
| `--stats_out` | string | Path to emit decompilation statistics in JSON format. Enables LLVM statistics tracking. |

#### Lifting Control Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--add_breakpoints` | bool | false | Generate `breakpoint_XXXXXXXX` functions in the lifted bitcode for debugging. |
| `--add_names` | bool | false | Apply symbol names from the specification to lifted entities (functions and variables). |
| `--lift_list` | string | "" | Comma-separated list of function addresses (hex format) to lift. If empty, lifts all functions in specification. Example: `--lift_list=1040,1050,1060` |
| `--default_callable_spec` | string | "" | Path to a default callable specification for functions without type information. |

#### Example Usage

```bash
# Basic decompilation
anvill-decompile-spec --spec program.json --ir_out program.ll

# Selective lifting with symbols
anvill-decompile-spec \
  --spec program.json \
  --bc_out program.bc \
  --add_names \
  --lift_list=401000,401040,401080

# With statistics and default types
anvill-decompile-spec \
  --spec program.json \
  --ir_out output.ll \
  --stats_out stats.json \
  --default_callable_spec default_func.json
```

```mermaid
graph LR
    INPUT["Specification JSON/PB<br/>--spec"]
    DECOMPILER["anvill-decompile-spec"]
    IR_OUT["LLVM IR (.ll)<br/>--ir_out"]
    BC_OUT["LLVM Bitcode (.bc)<br/>--bc_out"]
    STATS["Statistics JSON<br/>--stats_out"]
    
    INPUT --> DECOMPILER
    DECOMPILER --> IR_OUT
    DECOMPILER --> BC_OUT
    DECOMPILER --> STATS
    
    LIFT_LIST["--lift_list<br/>Selective Lifting"] -.->|Controls| DECOMPILER
    DEFAULT_SPEC["--default_callable_spec<br/>Fallback Types"] -.->|Provides| DECOMPILER
    ADD_NAMES["--add_names<br/>Symbol Application"] -.->|Modifies| DECOMPILER
```

**Sources:** [bin/Decompile/Main.cpp:33-52](), [bin/Decompile/Main.cpp:79-276]()

---

### Python Command-Line Interface

The Python module provides a command-line interface for generating specifications from binary files using Binary Ninja.

#### Synopsis

```bash
python -m anvill --bin_in <binary> --spec_out <spec.json> [options]
```

#### Required Flags

| Flag | Type | Description |
|------|------|-------------|
| `--bin_in` | string | Path to input binary executable (ELF, PE, Mach-O). |
| `--spec_out` | string | Path to output JSON specification file. |

#### Optional Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--log_file` | string | None | Path to log file. If not specified, logs to stderr. |
| `--verbose` | bool | false | Enable debug-level logging output. |
| `--base_address` | string | None | Load address for the binary (hex format, e.g., `0x10000`). Overrides default image base. |
| `--entrypoint` | string | None | Function name or address (hex) to use as entrypoint. Only functions reachable from this entrypoint will be included. |
| `--ignore_no_refs` | bool | false | Exclude global variables that have no code or data references. |

#### Example Usage

```bash
# Basic specification generation
python -m anvill --bin_in ./program --spec_out program.json

# With custom load address and verbose logging
python -m anvill \
  --bin_in firmware.bin \
  --spec_out firmware.json \
  --base_address 0x8000000 \
  --verbose

# Extract only main() and callees
python -m anvill \
  --bin_in ./app \
  --spec_out app.json \
  --entrypoint main \
  --ignore_no_refs
```

```mermaid
graph TB
    BINARY["Input Binary<br/>--bin_in"]
    PYTHON_CLI["python -m anvill"]
    BINJA["Binary Ninja Analysis"]
    SPEC_OUT["Specification JSON<br/>--spec_out"]
    
    BINARY --> PYTHON_CLI
    PYTHON_CLI --> BINJA
    BINJA --> SPEC_OUT
    
    BASE["--base_address"] -.->|Configures| BINJA
    ENTRY["--entrypoint"] -.->|Filters| BINJA
    VERBOSE["--verbose"] -.->|Controls| PYTHON_CLI
    IGNORE["--ignore_no_refs"] -.->|Filters| BINJA
```

**Sources:** [python/anvill/__main__.py:27-178]()

---

## 9.2 Python API Reference

The Python API provides classes for programmatically generating and manipulating Anvill specifications.

### Core Classes

```mermaid
classDiagram
    class Specification {
        +Arch _arch
        +OS _os
        +Memory _memory
        +get_function(ea) Function
        +get_variable(ea) Variable
        +add_function_definition(ea, add_refs_as_defs) bool
        +add_variable_definition(ea, add_refs_as_defs, ignore_no_refs) bool
        +add_symbol(ea, name)
        +proto() Dict
    }
    
    class Function {
        +int _address
        +List~Location~ _params
        +List~Location~ _returns
        +FunctionType _type
        +address() int
        +parameters() List~Location~
        +return_values() List~Location~
        +is_variadic() bool
        +is_noreturn() bool
        +proto() Dict
    }
    
    class Variable {
        +int _address
        +Type _type
        +address() int
        +type() Type
        +proto() Dict
    }
    
    class Location {
        +Type _type
        +set_register(name)
        +set_memory(reg, offset)
        +register() Optional~str~
        +extract_type() Type
    }
    
    class Type {
        <<abstract>>
        +size(arch) int
        +proto(arch) str
    }
    
    class Arch {
        <<abstract>>
        +name() str
        +pointer_size() int
        +stack_pointer_name() str
        +register_name(bn_name) str
    }
    
    Specification "1" --> "*" Function
    Specification "1" --> "*" Variable
    Function "*" --> "*" Location
    Variable "*" --> "1" Type
    Location "*" --> "1" Type
    Function --> "1" Arch
    Variable --> "1" Arch
```

**Sources:** [python/anvill/program.py:31-286](), [python/anvill/var.py:15-42]()

---

### Specification Class

The central class representing a program specification.

```python
class Specification(ABC):
    def __init__(self, arch: Arch, os: OS)
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `arch` | `Arch` | Target architecture (AMD64Arch, X86Arch, AArch64Arch, etc.) |
| `os` | `OS` | Operating system (Linux, Windows, macOS, Solaris) |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `memory` | `Memory` | Memory map containing byte values and permissions |

#### Entity Access Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_function(ea: int)` | `Optional[Function]` | Retrieve function at address `ea`. Returns `None` if not found. |
| `get_variable(ea: int)` | `Optional[Variable]` | Retrieve variable at address `ea`. Returns `None` if not found. |
| `get_symbols(ea: int)` | `Iterator[str]` | Iterate over symbol names at address `ea`. |

#### Entity Addition Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `add_function_definition(ea: int, add_refs_as_defs: bool = False)` | `bool` | Add function at `ea` as a definition. If `add_refs_as_defs` is true, recursively add referenced entities as definitions. |
| `add_function_declaration(ea: int, add_refs_as_defs: bool = False)` | `bool` | Add function at `ea` as a declaration (external). |
| `add_variable_definition(ea: int, add_refs_as_defs: bool = False, ignore_no_refs: bool = False)` | `bool` | Add variable at `ea` as a definition. |
| `add_variable_declaration(ea: int, add_refs_as_defs: bool = False, ignore_no_refs: bool = False)` | `bool` | Add variable at `ea` as a declaration. |
| `add_symbol(ea: int, name: str)` | `None` | Associate symbol name with address `ea`. |

#### Control Flow Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `set_control_flow_targets(source_ea: int, destination_list: List[int], complete: bool)` | `bool` | Set indirect jump targets for instruction at `source_ea`. `complete` indicates if list is exhaustive. |
| `add_control_flow_redirection(source_ea: int, destination_ea: int)` | `None` | Redirect control flow from `source_ea` to `destination_ea`. |

#### Serialization Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `proto()` | `Dict[str, Any]` | Serialize specification to JSON-compatible dictionary. |

#### Abstract Methods (Must Implement)

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_context_assignments_for_addr(ea: int)` | `Dict[str, int]` | Get context register assignments at address `ea` (e.g., `{"TMReg": 1}` for Thumb mode). |
| `get_symbols_impl(ea: int)` | `Iterator[str]` | Implementation for retrieving symbols at `ea`. |
| `get_function_impl(ea: int)` | `Optional[Function]` | Implementation for retrieving function at `ea`. |
| `get_variable_impl(ea: int)` | `Optional[Variable]` | Implementation for retrieving variable at `ea`. |

**Sources:** [python/anvill/program.py:31-286]()

---

### Function Class

Represents a function with parameters, return values, and type information.

```python
class Function(ABC):
    def __init__(self, arch: Arch, address: int, parameters: List[Location],
                 returns: List[Location], func_type: Type, 
                 context_assignments: Dict[str, int] = None,
                 is_entrypoint: bool = False)
```

#### Properties and Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `address()` | `int` | Function entry address. |
| `parameters()` | `List[Location]` | List of parameter locations. |
| `return_values()` | `List[Location]` | List of return value locations. |
| `type()` | `Type` | Function type (usually `FunctionType`). |
| `calling_convention()` | `CC` | Calling convention ID (0=default, 64=stdcall, 78=SysV, etc.). |
| `is_variadic()` | `bool` | Whether function accepts variable arguments. |
| `is_noreturn()` | `bool` | Whether function never returns (like `abort()`). |
| `is_entrypoint()` | `bool` | Whether this is a program entrypoint. |
| `proto()` | `Dict[str, Any]` | Serialize to JSON-compatible dictionary. |
| `visit(program, is_definition, add_refs_as_defs)` | `None` | Visitor pattern for traversing references. |

**Sources:** Referenced in [python/anvill/program.py](), implemented in platform-specific modules like [python/anvill/binja/bnfunction.py:73-527]()

---

### Variable Class

Represents a global variable with type information.

```python
class Variable:
    def __init__(self, arch: Arch, address: int, type_: Type)
```

#### Properties and Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `address()` | `int` | Variable address in memory. |
| `type()` | `Type` | Variable type. |
| `proto()` | `Dict[str, Any]` | Serialize to JSON-compatible dictionary. |
| `visit(program, is_definition, add_refs_as_defs, ignore_no_refs)` | `None` | Visitor pattern for traversing references. |

**Sources:** [python/anvill/var.py:15-42]()

---

### Location Class

Represents a parameter or return value location (register or memory).

#### Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `set_register(name: str)` | `None` | Set location to register with given name. |
| `set_memory(register: str, offset: int)` | `None` | Set location to memory at `[register + offset]`. |
| `register()` | `Optional[str]` | Get register name if location is in register. |
| `memory_offset()` | `Optional[Tuple[str, int]]` | Get `(register, offset)` if location is in memory. |
| `set_type(type_: Type)` | `None` | Set the type of this location. |
| `extract_type()` | `Type` | Get the type of this location. |

---

### Type Hierarchy

```mermaid
graph TB
    Type["Type (Abstract)"]
    IntegerType["IntegerType"]
    BoolType["BoolType"]
    FloatType["FloatType"]
    VoidType["VoidType"]
    PointerType["PointerType"]
    ArrayType["ArrayType"]
    StructureType["StructureType"]
    FunctionType["FunctionType"]
    VectorType["VectorType"]
    
    Type --> IntegerType
    Type --> BoolType
    Type --> FloatType
    Type --> VoidType
    Type --> PointerType
    Type --> ArrayType
    Type --> StructureType
    Type --> FunctionType
    Type --> VectorType
    
    PointerType -.->|points to| Type
    ArrayType -.->|element type| Type
    StructureType -.->|field types| Type
    FunctionType -.->|param/return types| Type
    VectorType -.->|element type| Type
```

#### Key Type Methods

| Method | Description |
|--------|-------------|
| `size(arch: Arch)` | Size in bytes on target architecture. |
| `proto(arch: Arch)` | Serialize to type encoding string (e.g., `"i"` for int32, `"*b"` for char*). |

**Common Type Encodings:**
- `b` - `int8_t` / `char`
- `h` - `int16_t` / `short`
- `i` - `int32_t` / `int`
- `l` - `int64_t` / `long long`
- `B`, `H`, `I`, `L` - Unsigned variants
- `f` - `float`
- `d` - `double`
- `v` - `void`
- `*T` - Pointer to type T
- `[N:T]` - Array of N elements of type T

**Sources:** Referenced throughout, see [Type Encoding Scheme](#7.1) for full details.

---

### Arch Hierarchy

```mermaid
graph TB
    Arch["Arch (Abstract)"]
    AMD64["AMD64Arch"]
    X86["X86Arch"]
    AArch64["AArch64Arch"]
    AArch32["AArch32Arch"]
    SPARC32["SPARC32Arch"]
    SPARC64["SPARC64Arch"]
    
    Arch --> AMD64
    Arch --> X86
    Arch --> AArch64
    Arch --> AArch32
    Arch --> SPARC32
    Arch --> SPARC64
```

#### Key Arch Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `name()` | `str` | Architecture name (e.g., `"amd64"`, `"aarch64"`). |
| `pointer_size()` | `int` | Size of pointers in bytes. |
| `stack_pointer_name()` | `str` | Name of stack pointer register (e.g., `"RSP"`, `"SP"`). |
| `register_name(binja_name: str)` | `Optional[str]` | Convert Binary Ninja register name to Remill register name. |
| `return_address_proto()` | `Dict` | Protocol for where return address is stored. |

**Sources:** For architecture details, see [Architecture Abstractions](#5.2).

---

## 9.3 Configuration Options

### LifterOptions

Configuration structure for controlling the LLVM IR lifting process.

```cpp
struct LifterOptions {
  const remill::Arch *arch;
  llvm::Module &module;
  const TypeProvider &type_provider;
  const ControlFlowProvider &control_flow_provider;
  const MemoryProvider &memory_provider;
  
  // Metadata annotation names
  std::string pc_metadata_name;
  
  // Stack frame recovery options
  StackFrameRecoveryOptions stack_frame_recovery_options;
  
  // State structure initialization
  StateStructureInitializationProcedure state_struct_init_procedure;
};
```

#### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `arch` | `const remill::Arch*` | Target architecture for lifting. |
| `module` | `llvm::Module&` | LLVM module to populate with lifted code. |
| `type_provider` | `const TypeProvider&` | Source of type information for functions and variables. |
| `control_flow_provider` | `const ControlFlowProvider&` | Source of control flow override information. |
| `memory_provider` | `const MemoryProvider&` | Source of memory byte values. |
| `pc_metadata_name` | `std::string` | Name for PC metadata annotations (e.g., `"pc"`). Empty string disables. |
| `stack_frame_recovery_options` | `StackFrameRecoveryOptions` | Configuration for stack frame analysis. |
| `state_struct_init_procedure` | `StateStructureInitializationProcedure` | How to initialize register state structure. |

#### Example Usage in C++

```cpp
llvm::LLVMContext context;
llvm::Module module("lifted_code", context);

anvill::Specification spec = /* ... */;
anvill::SpecificationTypeProvider type_provider(spec);
anvill::SpecificationMemoryProvider memory_provider(spec);
anvill::SpecificationControlFlowProvider cf_provider(spec);

anvill::LifterOptions options(spec.Arch().get(), module, 
                               type_provider, cf_provider, memory_provider);

// Configure metadata
options.pc_metadata_name = "pc";
options.stack_frame_recovery_options.stack_offset_metadata_name = "stack_offset";

anvill::EntityLifter lifter(options);
```

**Sources:** [bin/Decompile/Main.cpp:158-175]()

---

### StackFrameRecoveryOptions

Configuration for stack frame analysis and recovery.

```cpp
struct StackFrameRecoveryOptions {
  std::string stack_offset_metadata_name;
  bool recover_stack_frame;
};
```

#### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `stack_offset_metadata_name` | `std::string` | `""` | Name for stack offset metadata annotations. Empty string disables. |
| `recover_stack_frame` | `bool` | `true` | Whether to run stack frame recovery passes. |

#### Purpose

Stack frame recovery transforms low-level memory accesses through the stack pointer into high-level `alloca` operations and structured stack variables. The `stack_offset_metadata_name` enables tracking offsets relative to entry stack pointer.

**Example Metadata Output:**

```llvm
%1 = load i32, i32* %rsp_offset_4, !stack_offset !{i32 4}
```

**Sources:** [bin/Decompile/Main.cpp:172-173]()

---

### StateStructureInitializationProcedure

Enumeration controlling how the Remill register state structure is initialized at function entry.

```cpp
enum class StateStructureInitializationProcedure {
  kNone,           // No initialization
  kZeroes,         // Initialize all fields to zero
  kUndef           // Initialize all fields to undef
};
```

#### Values

| Value | Description |
|-------|-------------|
| `kNone` | Do not initialize state structure. Lifted code assumes register values are already set. |
| `kZeroes` | Initialize all state structure fields to zero before lifting. Useful for testing. |
| `kUndef` | Initialize all state structure fields to `undef`. Standard option for optimization. |

**Sources:** Referenced in configuration patterns throughout the codebase.

---

### Provider Interface Summary

The Provider system abstracts data sources for the lifting process.

```mermaid
graph TB
    TypeProvider["TypeProvider Interface"]
    MemoryProvider["MemoryProvider Interface"]
    ControlFlowProvider["ControlFlowProvider Interface"]
    
    SpecTypeProvider["SpecificationTypeProvider"]
    DefaultCallable["DefaultCallableTypeProvider"]
    ProxyTypeProvider["ProxyTypeProvider"]
    NullTypeProvider["NullTypeProvider"]
    
    SpecMemProvider["SpecificationMemoryProvider"]
    NullMemProvider["NullMemoryProvider"]
    
    SpecCFProvider["SpecificationControlFlowProvider"]
    NullCFProvider["NullControlFlowProvider"]
    
    TypeProvider -.->|implements| SpecTypeProvider
    TypeProvider -.->|implements| DefaultCallable
    TypeProvider -.->|implements| ProxyTypeProvider
    TypeProvider -.->|implements| NullTypeProvider
    
    MemoryProvider -.->|implements| SpecMemProvider
    MemoryProvider -.->|implements| NullMemProvider
    
    ControlFlowProvider -.->|implements| SpecCFProvider
    ControlFlowProvider -.->|implements| NullCFProvider
    
    DefaultCallable -->|wraps| TypeProvider
    ProxyTypeProvider -->|wraps| TypeProvider
```

#### TypeProvider

```cpp
class TypeProvider {
public:
  virtual Result<FunctionDecl, std::string> 
  TryGetFunctionType(uint64_t address) const;
  
  virtual Result<VariableDecl, std::string>
  TryGetVariableType(uint64_t address) const;
  
  virtual Result<CallSiteDecl, std::string>
  TryGetCallSiteType(uint64_t function_address, 
                     uint64_t callsite_address) const;
};
```

#### MemoryProvider

```cpp
class MemoryProvider {
public:
  virtual Result<std::pair<std::uint8_t, BytePermission>, std::string>
  Query(uint64_t address) const;
};
```

#### ControlFlowProvider

```cpp
class ControlFlowProvider {
public:
  virtual std::optional<ControlFlowOverride>
  GetControlFlowOverride(uint64_t address) const;
};
```

**Sources:** For detailed Provider architecture, see [Provider System](#6.1).

---

### Command-Line Flag Reference Summary

```mermaid
graph TB
    subgraph "Input Flags"
        SPEC["--spec<br/>Specification File"]
        BIN_IN["--bin_in<br/>Binary Input (Python)"]
    end
    
    subgraph "Output Flags"
        IR_OUT["--ir_out<br/>LLVM IR Text"]
        BC_OUT["--bc_out<br/>LLVM Bitcode"]
        SPEC_OUT["--spec_out<br/>Specification Output (Python)"]
        STATS["--stats_out<br/>Statistics JSON"]
    end
    
    subgraph "Control Flags"
        LIFT_LIST["--lift_list<br/>Selective Lifting"]
        ADD_NAMES["--add_names<br/>Apply Symbols"]
        DEFAULT_SPEC["--default_callable_spec<br/>Fallback Types"]
        ENTRYPOINT["--entrypoint<br/>Reachability Filter"]
        BASE_ADDR["--base_address<br/>Load Address"]
    end
    
    subgraph "Debug Flags"
        VERBOSE["--verbose<br/>Debug Logging"]
        LOG_FILE["--log_file<br/>Log Output"]
        ADD_BP["--add_breakpoints<br/>Debug Functions"]
    end
```

**Sources:** [bin/Decompile/Main.cpp:33-52](), [python/anvill/__main__.py:27-59]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [bin/Decompile/tests/broken_cases/binja_var_none_type.c](bin/Decompile/tests/broken_cases/binja_var_none_type.c)
- [bin/Decompile/tests/broken_cases/cast.c](bin/Decompile/tests/broken_cases/cast.c)
- [bin/Decompile/tests/scripts/roundtrip.py](bin/Decompile/tests/scripts/roundtrip.py)
- [ci/switcher.py](ci/switcher.py)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [docs/TypeEncoding.md](docs/TypeEncoding.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Passes/SplitStackFrameAtReturnAddress.cpp](lib/Passes/SplitStackFrameAtReturnAddress.cpp)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)

</details>



This page provides a complete reference for Anvill's command-line utilities, including all flags, options, and usage patterns. For information about the specification format consumed by these tools, see [Specification Format](#4.2). For details about the optimization pipeline that runs during decompilation, see [Optimization Pipeline](#4.4).

Anvill provides two primary command-line interfaces: **`anvill-decompile-spec`** (C++ backend tool) and **`python -m anvill`** (Python frontend specification generator). These tools work together to convert binary executables into optimized LLVM IR.

---

## Overview of Command-Line Workflow

```mermaid
flowchart LR
    subgraph "Input"
        BIN["Binary Executable<br/>(ELF/PE/Mach-O)"]
    end
    
    subgraph "Specification Generation"
        PY_CLI["python -m anvill<br/>--bin_in binary<br/>--spec_out spec.json<br/>--entrypoint main"]
        BINJA_BACKEND["Binary Ninja<br/>or IDA Pro Backend"]
    end
    
    subgraph "Decompilation"
        CPP_CLI["anvill-decompile-spec<br/>--spec spec.json<br/>--bc_out output.bc<br/>--ir_out output.ll<br/>--add_names"]
    end
    
    subgraph "Output"
        BC["LLVM Bitcode<br/>(*.bc)"]
        IR["LLVM IR Text<br/>(*.ll)"]
        STATS["Statistics JSON<br/>(optional)"]
    end
    
    BIN --> PY_CLI
    PY_CLI --> BINJA_BACKEND
    BINJA_BACKEND --> SPEC["Specification JSON<br/>(*.json)"]
    SPEC --> CPP_CLI
    CPP_CLI --> BC
    CPP_CLI --> IR
    CPP_CLI --> STATS
```

**Typical Two-Stage Pipeline**: Specification generation extracts function prototypes, types, and memory layout from a binary using a disassembler backend. The decompiler then lifts these specifications to LLVM IR with full optimization.

Sources: [bin/Decompile/Main.cpp:1-277](), [bin/Decompile/tests/scripts/roundtrip.py:58-143]()

---

## anvill-decompile-spec

The primary C++ decompilation tool that converts specification JSON files into optimized LLVM IR or bitcode.

### Synopsis

```bash
anvill-decompile-spec --spec <input.json> [OPTIONS]
```

### Required Flags

| Flag | Type | Description |
|------|------|-------------|
| `--spec` | string | Path to JSON/Protobuf specification file. Use `-` or `/dev/stdin` for standard input. |

### Output Flags

| Flag | Type | Description |
|------|------|-------------|
| `--ir_out` | string | Path where LLVM IR text (`.ll`) should be saved. Human-readable format suitable for inspection. |
| `--bc_out` | string | Path where LLVM bitcode (`.bc`) should be saved. Binary format suitable for further compilation. |
| `--stats_out` | string | Path to emit decompilation statistics in JSON format. Includes LLVM pass statistics. |

At least one of `--ir_out` or `--bc_out` must be specified.

### Configuration Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--add_names` | bool | false | Apply symbol names from the specification's symbol table to lifted entities. Without this, functions and variables receive auto-generated names. |
| `--add_breakpoints` | bool | false | Generate `breakpoint_XXXXXXXX` functions in the output. Useful for debugging lifted code. |
| `--default_callable_spec` | string | (empty) | Path to a default callable specification protobuf for functions lacking type information. Overrides architecture defaults. |
| `--lift_list` | string | (empty) | Comma-separated hexadecimal list of function addresses to lift. Functions not in this list are declared but not lifted. Example: `--lift_list 0x1000,0x2000,0x3000` |

### Invocation Details

```mermaid
flowchart TB
    subgraph "Input Processing"
        SPEC_FILE["Specification File<br/>(JSON/Protobuf)"]
        STDIN["Standard Input<br/>(optional)"]
        DEFAULT_SPEC["Default Callable Spec<br/>(optional)"]
    end
    
    subgraph "anvill-decompile-spec Process"
        PARSE["Specification::DecodeFromPB<br/>(context, buffer)"]
        TYPE_PROV["SpecificationTypeProvider<br/>ProxyTypeProvider"]
        DEFAULT_PROV["DefaultCallableTypeProvider<br/>(if --default_callable_spec)"]
        LIFTER_OPTS["LifterOptions<br/>pc_metadata_name='pc'<br/>stack_offset_metadata_name='stack_offset'"]
        ENTITY_LIFTER["EntityLifter"]
        LIFT_FUNCS["spec.ForEachFunction<br/>LiftEntity or DeclareEntity"]
        LIFT_VARS["spec.ForEachVariable<br/>LiftEntity"]
        OPTIMIZE["OptimizeModule"]
    end
    
    subgraph "Output Generation"
        BC_OUT["LLVM Bitcode<br/>(*.bc)"]
        IR_OUT["LLVM IR<br/>(*.ll)"]
        STATS_OUT["Statistics JSON"]
    end
    
    SPEC_FILE --> PARSE
    STDIN --> PARSE
    DEFAULT_SPEC --> DEFAULT_PROV
    PARSE --> TYPE_PROV
    TYPE_PROV --> DEFAULT_PROV
    DEFAULT_PROV --> LIFTER_OPTS
    LIFTER_OPTS --> ENTITY_LIFTER
    ENTITY_LIFTER --> LIFT_FUNCS
    ENTITY_LIFTER --> LIFT_VARS
    LIFT_FUNCS --> OPTIMIZE
    LIFT_VARS --> OPTIMIZE
    OPTIMIZE --> BC_OUT
    OPTIMIZE --> IR_OUT
    OPTIMIZE --> STATS_OUT
```

**Execution Flow**: The tool parses the specification, constructs provider objects, initializes the lifter with metadata names for debugging, lifts entities (functions and variables), applies optimization passes, and writes output files.

Sources: [bin/Decompile/Main.cpp:79-276]()

### Usage Examples

**Basic decompilation to LLVM IR:**
```bash
anvill-decompile-spec --spec program.json --ir_out program.ll
```

**Decompilation to bitcode with symbol names:**
```bash
anvill-decompile-spec --spec program.json --bc_out program.bc --add_names
```

**Selective lifting of specific functions:**
```bash
anvill-decompile-spec --spec program.json --bc_out partial.bc \
  --lift_list 0x401000,0x401100,0x402000
```

**Decompilation with statistics output:**
```bash
anvill-decompile-spec --spec program.json --bc_out program.bc \
  --stats_out stats.json --add_names
```

**Using stdin for specification input:**
```bash
cat program.json | anvill-decompile-spec --spec - --ir_out program.ll
```

**With default callable specification:**
```bash
anvill-decompile-spec --spec program.json --bc_out program.bc \
  --default_callable_spec default_func.pb --add_names
```

Sources: [bin/Decompile/Main.cpp:86-95](), [bin/Decompile/Main.cpp:126-156](), [bin/Decompile/Main.cpp:196-226]()

### Metadata Annotations

The tool automatically annotates lifted instructions with LLVM metadata for debugging and analysis:

| Metadata Kind | Description |
|---------------|-------------|
| `!pc` | Program counter address of the original instruction. Enables tracing lifted IR back to binary locations. |
| `!stack_offset` | Stack offset relative to function entry. Facilitates stack frame analysis. Set via `LifterOptions.stack_frame_recovery_options.stack_offset_metadata_name`. |

Sources: [bin/Decompile/Main.cpp:165-173]()

### Logging and Diagnostics

The tool uses Google's glog library for logging. Control verbosity with environment variables:

```bash
# Enable verbose logging
GLOG_v=1 anvill-decompile-spec --spec program.json --bc_out program.bc

# Log to stderr
GLOG_logtostderr=1 anvill-decompile-spec --spec program.json --ir_out program.ll
```

Parsing errors, specification warnings, and lifting failures are logged to `stderr`. A non-zero exit code indicates failure.

Sources: [bin/Decompile/Main.cpp:84]()

### Version Information

```bash
anvill-decompile-spec --version
```

Displays commit hash, commit date, author information, and whether uncommitted changes were present during build.

Sources: [bin/Decompile/Main.cpp:54-77]()

---

## Python Specification Generator (python -m anvill)

The Python frontend generates specification JSON files from binary executables using Binary Ninja or IDA Pro as the analysis backend.

### Synopsis

```bash
python3 -m anvill --bin_in <binary> --spec_out <output.json> [OPTIONS]
```

### Common Flags

| Flag | Type | Description |
|------|------|-------------|
| `--bin_in` | string | Path to input binary executable (ELF, PE, Mach-O). |
| `--spec_out` | string | Path to output specification JSON file. |
| `--entrypoint` | string | Name or address of entrypoint function to begin analysis from (e.g., `main`, `0x401000`). |

Additional flags vary by backend (Binary Ninja vs. IDA Pro). The Python module delegates to platform-specific implementations.

### Backend Detection

```mermaid
flowchart LR
    INVOKE["python3 -m anvill"]
    CHECK_BN["Check Binary Ninja<br/>API Available"]
    CHECK_IDA["Check IDA Pro<br/>API Available"]
    BN_IMPL["anvill.binja<br/>BNProgram<br/>BNFunction"]
    IDA_IMPL["anvill.ida<br/>IDAProgram<br/>IDAFunction"]
    ERROR["Error: No backend<br/>available"]
    
    INVOKE --> CHECK_BN
    CHECK_BN -->|Available| BN_IMPL
    CHECK_BN -->|Not Available| CHECK_IDA
    CHECK_IDA -->|Available| IDA_IMPL
    CHECK_IDA -->|Not Available| ERROR
    
    BN_IMPL --> SPEC["Specification.proto()"]
    IDA_IMPL --> SPEC
    SPEC --> JSON["Output JSON"]
```

**Backend Selection**: The module automatically detects which disassembler API is available. Binary Ninja is preferred if both are present.

Sources: [bin/Decompile/tests/scripts/roundtrip.py:75-88]()

### Usage Examples

**Generate specification from binary:**
```bash
python3 -m anvill --bin_in ./program --spec_out program.json --entrypoint main
```

**Specification generation in CI/testing:**
```bash
python3 -m anvill --bin_in compiled_test --spec_out test.json --entrypoint main
```

Sources: [bin/Decompile/tests/scripts/roundtrip.py:75-88]()

### Integration with Binary Ninja

When using Binary Ninja as the backend, the module extracts:
- Function prototypes from MLIL (Medium-Level IL)
- Type information from Binary Ninja's type system
- Control flow including indirect jump targets
- Memory segments and permissions
- Symbol names and addresses
- Call site information with parameter/return locations

For details about the Binary Ninja integration architecture, see [Binary Ninja Integration](#5.5).

Sources: [python/anvill/binja/bnfunction.py:73-451]()

---

## Common Workflows

### Complete Decompilation Pipeline

```mermaid
flowchart TB
    subgraph "Stage 1: Specification"
        COMPILE["Source Code<br/>Compiled with clang"]
        BINARY["Binary Executable"]
        PY_GEN["python3 -m anvill<br/>--bin_in binary<br/>--spec_out spec.json<br/>--entrypoint main"]
        SPEC["spec.json"]
    end
    
    subgraph "Stage 2: Lifting"
        DECOMPILE["anvill-decompile-spec<br/>--spec spec.json<br/>--bc_out lifted.bc<br/>--add_names"]
        BC["lifted.bc"]
    end
    
    subgraph "Stage 3: Recompilation"
        RECOMPILE["clang lifted.bc<br/>-o rebuilt<br/>-Wno-everything"]
        REBUILT["rebuilt binary"]
    end
    
    subgraph "Stage 4: Validation"
        TEST_ORIG["Run original binary<br/>Capture output"]
        TEST_REBUILT["Run rebuilt binary<br/>Capture output"]
        COMPARE["Compare outputs<br/>(stdout, stderr, exitcode)"]
    end
    
    COMPILE --> BINARY
    BINARY --> PY_GEN
    PY_GEN --> SPEC
    SPEC --> DECOMPILE
    DECOMPILE --> BC
    BC --> RECOMPILE
    RECOMPILE --> REBUILT
    BINARY --> TEST_ORIG
    REBUILT --> TEST_REBUILT
    TEST_ORIG --> COMPARE
    TEST_REBUILT --> COMPARE
```

**Roundtrip Testing Workflow**: This is the standard pattern used in Anvill's test suite to validate correctness. The original and rebuilt binaries must produce identical behavior.

Sources: [bin/Decompile/tests/scripts/roundtrip.py:106-142]()

### Selective Function Lifting

When working with large binaries, lift only functions of interest:

**Step 1: Generate full specification**
```bash
python3 -m anvill --bin_in large_binary --spec_out full_spec.json --entrypoint main
```

**Step 2: Identify target function addresses**
```bash
# Example: Functions at 0x401000, 0x402500, 0x403000
```

**Step 3: Lift only target functions**
```bash
anvill-decompile-spec --spec full_spec.json --bc_out partial.bc \
  --lift_list 0x401000,0x402500,0x403000 --add_names
```

This approach:
- Declares all functions (making them available for call targets)
- Lifts only specified functions (reducing compilation time)
- Preserves call graph structure for interprocedural analysis

Sources: [bin/Decompile/Main.cpp:195-226]()

### Debugging Lifted Code

**Generate IR with full diagnostic information:**
```bash
anvill-decompile-spec --spec program.json --ir_out debug.ll \
  --add_names --add_breakpoints --stats_out stats.json
```

**Examine specific instruction origins:**
```llvm
; Look for !pc metadata in debug.ll
%result = add i32 %a, %b, !pc !42
; !42 = !{i64 4198400}  ; Original address: 0x401000
```

**Analyze stack frame layout:**
```llvm
; Look for !stack_offset metadata
%val = load i32, ptr %ptr, !stack_offset !10
; !10 = !{i64 -8}  ; 8 bytes below entry stack pointer
```

**Review optimization statistics:**
```bash
cat stats.json | jq '.["anvill.ConvertAddressesToEntityUses"]'
# View how many address constants were converted to function/variable references
```

Sources: [bin/Decompile/Main.cpp:165-173](), [bin/Decompile/Main.cpp:240-259]()

### Working with Default Callable Specifications

When the specification lacks type information for certain functions, provide defaults:

**Step 1: Create default callable protobuf**
```bash
# This is typically a handcrafted protobuf describing a generic function signature
# Example: default_int_func.pb describes int function(void)
```

**Step 2: Decompile with defaults**
```bash
anvill-decompile-spec --spec program.json --bc_out program.bc \
  --default_callable_spec default_int_func.pb --add_names
```

The `DefaultCallableTypeProvider` wraps the specification's type provider and supplies the default signature when `TryGetFunctionType` fails to find a function's type.

Sources: [bin/Decompile/Main.cpp:126-156]()

---

## Tool Interaction Diagram

```mermaid
flowchart TB
    subgraph "User Commands"
        USER_PY["python3 -m anvill<br/>--bin_in X --spec_out Y"]
        USER_CPP["anvill-decompile-spec<br/>--spec Y --bc_out Z"]
    end
    
    subgraph "Python Layer (Frontend)"
        MAIN_PY["python/anvill/__main__.py"]
        SPEC_CLASS["Specification"]
        BN_PROG["BNProgram"]
        FUNC_VISITOR["Function.visit()"]
        VAR_VISITOR["Variable.visit()"]
        PROTO_GEN["Specification.proto()"]
    end
    
    subgraph "Serialization Boundary"
        JSON_FILE["spec.json<br/>(Protobuf/JSON)"]
    end
    
    subgraph "C++ Layer (Backend)"
        MAIN_CPP["bin/Decompile/Main.cpp"]
        SPEC_DECODE["Specification::DecodeFromPB"]
        PROVIDERS["Provider System<br/>TypeProvider<br/>MemoryProvider<br/>ControlFlowProvider"]
        LIFTER["EntityLifter<br/>FunctionLifter<br/>ValueLifter"]
        OPTIMIZER["OptimizeModule"]
        OUTPUT["remill::StoreModule*"]
    end
    
    subgraph "Output Files"
        BC_FILE["output.bc"]
        IR_FILE["output.ll"]
        STATS_FILE["stats.json"]
    end
    
    USER_PY --> MAIN_PY
    MAIN_PY --> SPEC_CLASS
    SPEC_CLASS --> BN_PROG
    BN_PROG --> FUNC_VISITOR
    BN_PROG --> VAR_VISITOR
    FUNC_VISITOR --> PROTO_GEN
    VAR_VISITOR --> PROTO_GEN
    PROTO_GEN --> JSON_FILE
    
    JSON_FILE --> USER_CPP
    USER_CPP --> MAIN_CPP
    MAIN_CPP --> SPEC_DECODE
    SPEC_DECODE --> PROVIDERS
    PROVIDERS --> LIFTER
    LIFTER --> OPTIMIZER
    OPTIMIZER --> OUTPUT
    OUTPUT --> BC_FILE
    OUTPUT --> IR_FILE
    OUTPUT --> STATS_FILE
```

**Command-Line Tool Architecture**: The Python tool generates specifications that serve as input to the C++ tool. This separation allows specification generation to leverage interactive disassemblers while keeping performance-critical lifting in C++.

Sources: [bin/Decompile/Main.cpp:79-276](), [bin/Decompile/tests/scripts/roundtrip.py:106-142]()

---

## Exit Codes

Both tools follow standard Unix conventions:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success - all operations completed without errors |
| 1 | Failure - errors occurred during processing |

**Common failure scenarios:**
- Specification file not found or unreadable
- Invalid/malformed specification format
- Architecture/OS combination not supported
- LLVM IR/bitcode write failure
- Memory allocation failure during lifting

Check `stderr` output for detailed error messages.

Sources: [bin/Decompile/Main.cpp:246-275]()

---

## Environment Variables

**Logging Control (glog):**
- `GLOG_logtostderr=1` - Log to stderr instead of files
- `GLOG_v=N` - Set verbosity level (0=errors, 1=warnings, 2=info, 3=debug)
- `GLOG_log_dir=PATH` - Directory for log files

**LLVM:**
- `LLVM_PROFILE_FILE=PATH` - Enable LLVM profile-guided optimization data collection

Sources: [bin/Decompile/Main.cpp:84]()

---

## Related Command-Line Utilities

While not primary tools, the following utilities appear in the Anvill codebase:

### ci/switcher.py

Binary Ninja version switcher for CI environments:

```bash
python3 ci/switcher.py stable --version_string 3.2
```

Switches Binary Ninja installation to a specific channel and version. Used in GitHub Actions workflows to test against multiple Binary Ninja versions.

Sources: [ci/switcher.py:1-44]()

---

# Page: Python API Reference

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)
- [setup.py](setup.py)

</details>



This document provides a complete API reference for Anvill's Python layer, which serves as the frontend for specification generation. The Python API enables extraction of program metadata from binary analysis platforms (Binary Ninja, IDA Pro) and serialization into JSON specifications for consumption by the C++ backend.

For information about the specification format produced by this API, see [Specification Format](#4.2). For details on platform-specific integrations, see [Binary Ninja Integration](#5.5) and [IDA Pro Integration](#5.6).

---

## Core API Overview

The Python API consists of several abstract base classes that define the interface for program representation, along with platform-specific concrete implementations. The central class is `Specification`, which aggregates functions, variables, types, and memory information.

```mermaid
graph TB
    subgraph "Core Abstractions"
        Spec["Specification<br/>(program.py:31)"]
        Func["Function<br/>(function.py:18)"]
        Var["Variable<br/>(var.py:15)"]
        Type["Type<br/>(type.py:16)"]
        Arch["Arch<br/>(arch.py:17)"]
        OS["OS<br/>(os.py:22)"]
        Loc["Location<br/>(loc.py:15)"]
        Mem["Memory<br/>(mem.py:12)"]
    end
    
    subgraph "Platform Implementations"
        BNProg["BNProgram<br/>(binja/bnprogram.py)"]
        BNFunc["BNFunction<br/>(binja/bnfunction.py)"]
        BNVar["BNVariable<br/>(binja/bnvariable.py)"]
        IDAProg["IDAProgram<br/>(ida/idaprogram.py)"]
        IDAFunc["IDAFunction<br/>(ida/idafunction.py)"]
        IDAVar["IDAVariable<br/>(ida/idavariable.py)"]
    end
    
    subgraph "Type Hierarchy"
        IntType["IntegerType<br/>(type.py:350)"]
        PtrType["PointerType<br/>(type.py:163)"]
        StructType["StructureType<br/>(type.py:252)"]
        FuncType["FunctionType<br/>(type.py:454)"]
        ArrType["ArrayType<br/>(type.py:212)"]
        VoidType["VoidType<br/>(type.py:143)"]
    end
    
    subgraph "Architecture Implementations"
        AMD64["AMD64Arch<br/>(arch.py:57)"]
        X86["X86Arch<br/>(arch.py:379)"]
        AArch64["AArch64Arch<br/>(arch.py:642)"]
    end
    
    Spec --> Func
    Spec --> Var
    Spec --> Mem
    Spec --> Arch
    Spec --> OS
    Func --> Loc
    Func --> Type
    Var --> Type
    Loc --> Type
    
    BNProg -.->|implements| Spec
    BNFunc -.->|implements| Func
    BNVar -.->|implements| Var
    IDAProg -.->|implements| Spec
    IDAFunc -.->|implements| Func
    IDAVar -.->|implements| Var
    
    Type --> IntType
    Type --> PtrType
    Type --> StructType
    Type --> FuncType
    Type --> ArrType
    Type --> VoidType
    
    Arch --> AMD64
    Arch --> X86
    Arch --> AArch64
```

**Sources:** [python/anvill/program.py:1-286](), [python/anvill/function.py:1-126](), [python/anvill/var.py:1-42](), [python/anvill/type.py:1-598](), [python/anvill/arch.py:1-1055](), [python/anvill/os.py:1-80](), [python/anvill/loc.py:1-104](), [python/anvill/mem.py:1-39]()

---

## Specification Class

The `Specification` class ([program.py:31-286]()) is the central data model that represents an entire program. It manages collections of functions, variables, symbols, memory bytes, and control flow information.

### Class Definition

| Component | Description |
|-----------|-------------|
| **Base Class** | `ABC` (Abstract Base Class) |
| **File Location** | [python/anvill/program.py:31]() |
| **Purpose** | Aggregates all program entities for serialization |

### Constructor

```python
def __init__(self, arch: Arch, os: OS)
```

**Parameters:**
- `arch`: Architecture descriptor (AMD64Arch, X86Arch, AArch64Arch)
- `os`: Operating system descriptor (LinuxOS, MacOS, WindowsOS, SolarisOS)

**Internal State:** [python/anvill/program.py:34-45]()
- `_arch`: Architecture (immutable)
- `_os`: Operating system (immutable)
- `_memory`: Memory object for byte mapping
- `_var_defs`: Dictionary mapping addresses to variable definitions
- `_var_decls`: Dictionary mapping addresses to variable declarations
- `_func_defs`: Dictionary mapping addresses to function definitions
- `_func_decls`: Dictionary mapping addresses to function declarations
- `_control_flow_redirections`: Dictionary mapping source to destination addresses
- `_control_flow_targets`: Dictionary mapping addresses to ControlFlowTargetList
- `_symbols`: DefaultDict mapping addresses to sets of symbol names
- `_call_sites`: Dictionary mapping (function_address, call_site_address) to CallSite

### Key Methods

#### Entity Management

| Method | Signature | Description |
|--------|-----------|-------------|
| `add_function_definition` | `(ea: int, add_refs_as_defs: bool) -> bool` | Adds a function definition at address `ea` |
| `add_function_declaration` | `(ea: int, add_refs_as_defs: bool) -> bool` | Adds a function declaration at address `ea` |
| `add_variable_definition` | `(ea: int, add_refs_as_defs: bool, ignore_no_refs: bool) -> bool` | Adds a variable definition at address `ea` |
| `add_variable_declaration` | `(ea: int, add_refs_as_defs: bool, ignore_no_refs: bool) -> bool` | Adds a variable declaration at address `ea` |
| `get_function` | `(ea: int) -> Optional[Function]` | Retrieves function at address, calls `get_function_impl` if not cached |
| `get_variable` | `(ea: int) -> Optional[Variable]` | Retrieves variable at address, calls `get_variable_impl` if not cached |

**Source:** [python/anvill/program.py:59-219]()

#### Symbol Management

| Method | Signature | Description |
|--------|-----------|-------------|
| `add_symbol` | `(ea: int, name: str)` | Associates a symbol name with an address |
| `get_symbols` | `(ea: int) -> Iterator[str]` | Yields all symbols at address, lazily calls `get_symbols_impl` |

**Source:** [python/anvill/program.py:47-58, 101-103]()

#### Control Flow Management

| Method | Signature | Description |
|--------|-----------|-------------|
| `add_control_flow_redirection` | `(source_ea: int, destination_ea: int)` | Records a control flow redirection (e.g., PLT stub) |
| `set_control_flow_targets` | `(source_ea: int, destination_list: List[int], complete: bool) -> bool` | Records computed jump targets |

**Source:** [python/anvill/program.py:116-185]()

#### Serialization

| Method | Signature | Description |
|--------|-----------|-------------|
| `proto` | `() -> Dict[str, Any]` | Serializes entire specification to dictionary for JSON output |
| `memory` (property) | `-> Memory` | Returns the Memory object containing mapped bytes |

**Source:** [python/anvill/program.py:221-285]()

### Abstract Methods (Platform-Specific)

Platform implementations must override these methods:

| Method | Purpose |
|--------|---------|
| `get_context_assignments_for_addr(ea: int) -> Dict[str, int]` | Returns context register values for address |
| `get_symbols_impl(ea: int) -> Iterator[str]` | Platform-specific symbol lookup |
| `get_function_impl(ea: int) -> Optional[Function]` | Platform-specific function creation |
| `get_variable_impl(ea: int) -> Optional[Variable]` | Platform-specific variable creation |

**Source:** [python/anvill/program.py:85-99]()

### ControlFlowTargetList Dataclass

```python
@dataclass
class ControlFlowTargetList:
    source: int = 0
    destination_list: List[Tuple[int, Dict[str, int]]] = field(default_factory=list)
    complete: bool = False
```

Represents computed control flow targets with context assignments for each destination.

**Source:** [python/anvill/program.py:22-28]()

---

## Type System Classes

The type system provides a hierarchy of classes for representing C/C++ types. All types inherit from the abstract `Type` base class.

```mermaid
graph TB
    Type["Type<br/>(abstract base)"]
    
    VoidType["VoidType<br/>singleton"]
    IntegerType["IntegerType<br/>cached instances"]
    FloatType["FloatingPointType<br/>cached instances"]
    CharType["CharacterType<br/>extends IntegerType"]
    BoolType["BoolType<br/>singleton"]
    MMXType["MMXType"]
    
    PointerType["PointerType<br/>_elem_type"]
    
    SeqType["SequentialType<br/>_elem_type, _num_elems"]
    ArrayType["ArrayType"]
    VectorType["VectorType"]
    PaddingType["PaddingType"]
    
    StructureType["StructureType<br/>_elem_types[]"]
    UnionType["UnionType<br/>_elem_types[]"]
    
    FunctionType["FunctionType<br/>_return_type<br/>_param_types[]<br/>_is_variadic"]
    
    AliasType["AliasType<br/>_underlying_type"]
    EnumType["EnumType"]
    TypedefType["TypedefType"]
    
    Type --> VoidType
    Type --> IntegerType
    Type --> FloatType
    Type --> PointerType
    Type --> SeqType
    Type --> StructureType
    Type --> UnionType
    Type --> FunctionType
    Type --> AliasType
    Type --> MMXType
    
    IntegerType --> CharType
    CharType --> BoolType
    
    SeqType --> ArrayType
    SeqType --> VectorType
    SeqType --> PaddingType
    
    AliasType --> EnumType
    AliasType --> TypedefType
```

**Sources:** [python/anvill/type.py:16-598]()

### Type Base Class

Abstract base class defining the type interface.

| Method | Signature | Description |
|--------|-----------|-------------|
| `size` | `(arch: Arch) -> int` | Returns size in bytes (abstract) |
| `serialize` | `(arch: Arch, ids: Dict[Type, int]) -> str` | Returns ASCII type encoding (abstract) |
| `proto` | `(arch: Arch) -> str` | Public method calling serialize with empty ids dict |
| `flatten` | `(arch: Arch, out_list: List[Type])` | Flattens type into list of atomic types (abstract) |
| `unaliased_type` | `() -> Type` | Returns underlying type (default: self) |
| `extract` | `(arch: Arch, offset: int, size: int) -> Type` | Extracts sub-type at offset with given size |

**Source:** [python/anvill/type.py:16-141]()

### Fundamental Types

#### VoidType

Singleton representing `void` type.

| Property | Value |
|----------|-------|
| **Encoding** | `"v"` |
| **Size** | Raises `UnhandledTypeException` |
| **Source** | [python/anvill/type.py:143-161]() |

#### IntegerType

Represents signed/unsigned integer types with caching.

**Constructor:** `IntegerType(size: int, is_signed: bool)`

| Size | Signed | Unsigned | Encoding |
|------|--------|----------|----------|
| 1 | `b` | `B` | byte/char |
| 2 | `h` | `H` | short |
| 3 | `w` | `W` | 24-bit int |
| 4 | `i` | `I` | int |
| 8 | `l` | `L` | long |
| 16 | `o` | `O` | int128 |

**Methods:**
- `is_signed() -> bool`: Returns signedness

**Source:** [python/anvill/type.py:350-406]()

#### FloatingPointType

Represents floating-point types with caching.

**Constructor:** `FloatingPointType(size: int)`

| Size | Encoding | Type |
|------|----------|------|
| 2 | `e` | half-precision |
| 4 | `f` | single-precision (float) |
| 8 | `F` | double-precision (double) |
| 10 | `d` | 80-bit extended |
| 12 | `D` | 96-bit extended |
| 16 | `Q` | quad-precision |

**Source:** [python/anvill/type.py:408-452]()

#### CharacterType

Special integer type representing `char`, `signed char`, or `unsigned char`.

**Constructor:** `CharacterType(is_signed: Optional[bool] = None)`

| is_signed | Encoding | C Type |
|-----------|----------|--------|
| `None` | `c` | `char` (implementation-defined signedness) |
| `True` | `s` | `signed char` |
| `False` | `S` | `unsigned char` |

**Source:** [python/anvill/type.py:552-566]()

#### BoolType

Singleton representing `bool` type (alias of `IntegerType(1, False)`).

**Encoding:** `"?"`

**Source:** [python/anvill/type.py:582-598]()

#### MMXType

Represents 64-bit MMX register type.

**Encoding:** `"M"`, **Size:** 8 bytes

**Source:** [python/anvill/type.py:568-580]()

### Composite Types

#### PointerType

Represents pointer types.

**Methods:**
- `set_element_type(elem_type: Type)`: Sets pointed-to type
- `size(arch: Arch) -> int`: Returns `arch.pointer_size()`

**Encoding:** `"*"` (element type is not encoded, all pointers are opaque)

**Source:** [python/anvill/type.py:163-183]()

#### SequentialType (Abstract)

Base class for array-like types.

**Common Methods:**
- `set_element_type(elem_type: Type)`: Sets element type
- `set_num_elements(num: int)`: Sets element count
- `size(arch: Arch) -> int`: Returns `element_size * num_elements`

**Source:** [python/anvill/type.py:185-210]()

#### ArrayType

Fixed-size array type.

**Encoding:** `"[<element_type>x<count>]"`
- Example: `[Ix10]` = array of 10 signed 32-bit integers

**Source:** [python/anvill/type.py:212-222]()

#### VectorType

SIMD vector type.

**Encoding:** `"<<element_type>x<count>>"`
- Example: `<fx4>` = vector of 4 floats (SSE)

**Source:** [python/anvill/type.py:224-234]()

#### PaddingType

Represents padding bytes in structures.

**Encoding:** `"p"` repeated N times for N padding bytes
- Example: `ppp` = 3 padding bytes

**Source:** [python/anvill/type.py:236-250]()

#### StructureType

Represents C struct types.

**Methods:**
- `add_element_type(elem_type: Type)`: Appends a field

**Encoding:** `"=<id>{<field1><field2>...}"`
- Recursive structures use `%<id>` to reference by ID
- Empty struct encoded as `={B}` (contains one byte to be addressable)

**Example:** `=0{ILf}` = struct with int, long, float

**Source:** [python/anvill/type.py:252-293]()

#### UnionType

Represents C union types.

**Methods:**
- `add_element_type(elem_type: Type)`: Adds a union member

**Encoding:** Uses largest member type
**Size:** Size of largest member (minimum 1 byte)

**Source:** [python/anvill/type.py:295-348]()

### Function and Alias Types

#### FunctionType

Represents function pointer types.

**Methods:**
- `set_return_type(return_type: Type)`: Sets return type
- `add_parameter_type(param_type: Type)`: Adds a parameter
- `parameter_type(index: int) -> Type`: Gets parameter by index
- `set_is_variadic(is_variadic: bool)`: Sets variadic flag
- `set_num_bytes_popped_off_stack(num: int)`: Sets stack cleanup amount (stdcall)
- `num_bytes_popped_off_stack() -> int`: Gets stack cleanup amount
- `is_variadic() -> bool`: Returns variadic flag

**Encoding:** `"(<param1><param2>...<return_type>)"`
- No parameters: `(v<return>)` or `(&<return>)` for variadic
- Variadic: `(<params>&<return>)`
- Example: `(ILfI)` = `int func(int, long, float)`

**Source:** [python/anvill/type.py:454-519]()

#### AliasType, EnumType, TypedefType

Types that wrap an underlying type.

**Methods:**
- `set_underlying_type(type: Type)`: Sets the wrapped type
- `unaliased_type() -> Type`: Returns the ultimate underlying type

**Encoding:** Serializes as underlying type

**Source:** [python/anvill/type.py:521-550]()

---

## Architecture Classes

Architecture classes define platform-specific details like register families, pointer sizes, and ABI conventions.

### Arch Base Class

Abstract base class defining the architecture interface.

| Method | Signature | Description |
|--------|-----------|-------------|
| `name` | `() -> ArchName` | Returns architecture name string |
| `program_counter_name` | `() -> Register` | Returns PC register name |
| `stack_pointer_name` | `() -> Register` | Returns SP register name |
| `pointer_size` | `() -> int` | Returns pointer size in bytes |
| `stack_offset` | `() -> int` | Returns stack frame offset |
| `return_address_proto` | `() -> Dict` | Returns return address location descriptor |
| `return_stack_pointer_proto` | `(num_bytes_popped: int) -> Dict` | Returns return SP location descriptor |
| `register_family` | `(reg_name: Register) -> Tuple[RegisterBounds, ...]` | Returns all names/sizes for register family |
| `register_name` | `(reg_name: str) -> Register` | Normalizes register name |

**Source:** [python/anvill/arch.py:17-55]()

### AMD64Arch

64-bit x86 architecture (x86-64, AMD64).

| Property | Value |
|----------|-------|
| **Name** | `"amd64"`, `"amd64_avx"`, or `"amd64_avx512"` |
| **PC Register** | `"RIP"` |
| **SP Register** | `"RSP"` |
| **Pointer Size** | 8 bytes |
| **Stack Offset** | 8 bytes |
| **Return Address** | `[RSP+0]` (8-byte integer) |

**Register Families:**

The class maintains comprehensive register family mappings for:
- General purpose: RAX/EAX/AX/AH/AL, RBX, RCX, RDX, RSI, RDI, RBP, RSP, R8-R15
- SIMD: XMM0-XMM31, YMM0-YMM31 (AVX), ZMM0-ZMM31 (AVX-512)
- MMX: MM0-MM7
- FPU: ST0-ST7

**Example Register Family:** [python/anvill/arch.py:63-69]()
```python
_REG_FAMILY_AX = (
    ("RAX", 0, 8),   # 64-bit
    ("EAX", 0, 4),   # 32-bit (low 4 bytes)
    ("AX", 0, 2),    # 16-bit (low 2 bytes)
    ("AH", 1, 1),    # 8-bit high byte
    ("AL", 0, 1),    # 8-bit low byte
)
```

**Source:** [python/anvill/arch.py:57-377]()

### X86Arch

32-bit x86 architecture (IA-32).

| Property | Value |
|----------|-------|
| **Name** | `"x86"`, `"x86_avx"`, or `"x86_avx512"` |
| **PC Register** | `"EIP"` |
| **SP Register** | `"ESP"` |
| **Pointer Size** | 4 bytes |
| **Stack Offset** | 4 bytes |
| **Return Address** | `[ESP+0]` (4-byte integer) |

**Register Families:**
- General purpose: EAX/AX/AH/AL, EBX, ECX, EDX, ESI, EDI, EBP, ESP
- SIMD: XMM0-XMM31, YMM0-YMM31, ZMM0-ZMM31
- MMX: MM0-MM7
- FPU: ST0-ST7

**Source:** [python/anvill/arch.py:379-640]()

### AArch64Arch

64-bit ARM architecture (ARMv8-A).

| Property | Value |
|----------|-------|
| **Name** | `"aarch64"` |
| **PC Register** | `"PC"` |
| **SP Register** | `"SP"` |
| **Pointer Size** | 8 bytes |
| **Stack Offset** | 0 bytes |
| **Return Address** | Stored in link register (LP/X30) |

**Register Families:**
- General purpose: X0-X30/W0-W30 (64-bit/32-bit)
- Special: SP/WSP (stack pointer), XZR/WZR (zero register), LP (link register = X30)
- SIMD: V0-V31, Q0-Q31 (128-bit), D0-D31 (64-bit), S0-S31 (32-bit), H0-H31 (16-bit), B0-B31 (8-bit)

**Example Register Family:** [python/anvill/arch.py:685-692]()
```python
_REG_FAMILY_Vn = lambda l: (
    ("V{}".format(l), 0, 16),   # 128-bit vector
    ("Q{}".format(l), 0, 16),   # 128-bit
    ("D{}".format(l), 0, 8),    # 64-bit
    ("S{}".format(l), 0, 4),    # 32-bit
    ("H{}".format(l), 0, 2),    # 16-bit
    ("B{}".format(l), 0, 1),    # 8-bit
)
```

**Source:** [python/anvill/arch.py:642-1055]()

---

## Function Class

The `Function` class represents a function entity with parameters, return values, and type information.

### Class Definition

Abstract base class for function representation.

| Component | Description |
|-----------|-------------|
| **File Location** | [python/anvill/function.py:18]() |
| **Base Class** | `ABC` |
| **Purpose** | Represents function signatures with parameter/return locations |

### Constructor

```python
def __init__(
    self, arch: Arch, address: int, parameters: List[Location],
    return_values: List[Location], func_type: FunctionType,
    is_entrypoint: bool = False, cc: CC = 0, 
    context_assignments: Dict[str, int] = {}
)
```

**Parameters:**
- `arch`: Architecture descriptor
- `address`: Function entry point address
- `parameters`: List of parameter locations (in order)
- `return_values`: List of return value locations
- `func_type`: FunctionType describing the signature
- `is_entrypoint`: True if this is a program entry point
- `cc`: Calling convention ID (see [os.py:14-19]())
- `context_assignments`: Context register values for this function

**Source:** [python/anvill/function.py:31-70]()

### Instance Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_arch` | `Arch` | Architecture (immutable) |
| `_address` | `int` | Function address (immutable) |
| `_parameters` | `List[Location]` | Parameter locations (immutable) |
| `_return_values` | `List[Location]` | Return value locations (immutable) |
| `_type` | `FunctionType` | Function type (immutable) |
| `_cc` | `CC` | Calling convention ID (immutable) |
| `_is_entrypoint` | `bool` | Entry point flag (immutable) |
| `_context_assignments` | `Dict[str, int]` | Context register values |

**Source:** [python/anvill/function.py:21-44]()

### Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `address` | `() -> int` | Returns function address |
| `type` | `() -> Optional[FunctionType]` | Returns function type |
| `calling_convention` | `() -> CC` | Returns calling convention ID |
| `parameters` | `() -> List[Location]` | Returns copy of parameter list |
| `return_values` | `() -> List[Location]` | Returns copy of return value list |
| `is_variadic` | `() -> bool` | Returns True if variadic |
| `is_noreturn` | `() -> bool` | Returns True if function doesn't return (default: False) |
| `is_external` | `() -> bool` | Returns True if external/imported (default: False) |
| `proto` | `() -> Dict[str, Any]` | Serializes to dictionary for JSON |
| `visit` (abstract) | `(program, is_definition: bool, add_refs_as_defs: bool)` | Platform-specific visitor |

**Source:** [python/anvill/function.py:71-125]()

### Serialization Format

The `proto()` method produces a dictionary with these keys:

| Key | Type | Description |
|-----|------|-------------|
| `address` | `int` | Function entry point address |
| `return_stack_pointer` | `Dict` | Location descriptor for SP after return |
| `return_address` | `Dict` | Location descriptor for return address (omitted for entry points) |
| `is_variadic` | `bool` | True if function is variadic |
| `is_noreturn` | `bool` | True if function doesn't return |
| `calling_convention` | `int` | Calling convention ID |
| `parameters` | `List[Dict]` | List of parameter location descriptors |
| `return_values` | `List[Dict]` | List of return value location descriptors |
| `type` | `str` | Function type encoding (if no parameters/returns) |
| `context_assignments` | `Dict[str, int]` | Context register values (if any) |

**Source:** [python/anvill/function.py:99-125]()

---

## Variable Class

The `Variable` class represents global variables with addresses and types.

### Class Definition

| Component | Description |
|-----------|-------------|
| **File Location** | [python/anvill/var.py:15]() |
| **Base Class** | `object` |
| **Purpose** | Represents global variables in the program |

### Constructor

```python
def __init__(self, arch: Arch, address: int, type_: Type)
```

**Parameters:**
- `arch`: Architecture descriptor
- `address`: Variable address in memory
- `type_`: Type of the variable

**Source:** [python/anvill/var.py:20-23]()

### Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `address` | `() -> int` | Returns variable address |
| `type` | `() -> Type` | Returns variable type |
| `proto` | `() -> Dict[str, Any]` | Serializes to dictionary for JSON |
| `visit` (abstract) | `(program, is_definition: bool, add_refs_as_defs: bool, ignore_no_refs: bool)` | Platform-specific visitor |

**Source:** [python/anvill/var.py:25-41]()

### Serialization Format

The `proto()` method produces:

| Key | Type | Description |
|-----|------|-------------|
| `address` | `int` | Variable address |
| `type` | `str` | Type encoding string (if type is not None) |

**Source:** [python/anvill/var.py:35-41]()

### Platform Implementations

#### BNVariable

Binary Ninja implementation that maps variable memory bytes.

**Additional Behavior:**
- Reads bytes from Binary Ninja's BinaryView
- Maps bytes to Memory object with permission flags
- Handles fake `.extern` section specially
- Optionally ignores variables with no code/data references

**Source:** [python/anvill/binja/bnvariable.py:16-66]()

#### IDAVariable

IDA Pro implementation for variable extraction.

**Additional Behavior:**
- Detects import table segments and forces definition mode
- TODO: Memory mapping not yet implemented

**Source:** [python/anvill/ida/idavariable.py:16-36]()

---

## Location Class

The `Location` class represents the storage location of function parameters and return values.

### Class Definition

| Component | Description |
|-----------|-------------|
| **File Location** | [python/anvill/loc.py:15]() |
| **Purpose** | Describes register or memory locations for values |

### Constructor

```python
def __init__(self)
```

Creates an empty location that must be configured using setter methods.

**Source:** [python/anvill/loc.py:21-26]()

### Instance Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `_register` | `Optional[Register]` | Register name if location is a register |
| `_mem_base_register` | `Optional[Register]` | Base register if location is memory relative |
| `_mem_offset` | `Optional[int]` | Memory offset (absolute or relative) |
| `_name` | `Optional[str]` | Optional parameter/return value name |
| `_type` | `Optional[Type]` | Type of the value at this location |

**Source:** [python/anvill/loc.py:18-26]()

### Configuration Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `set_register` | `(reg_name: Optional[Register])` | Configures as register location |
| `set_memory` | `(base_reg_name: Optional[Register], offset: int)` | Configures as register-relative memory |
| `set_absolute_memory` | `(address: int)` | Configures as absolute memory address |
| `set_name` | `(name: Optional[str])` | Sets optional name |
| `set_type` | `(type_: Type)` | Sets the value type |

**Source:** [python/anvill/loc.py:28-58]()

### Query Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `type` | `() -> Optional[Type]` | Returns the value type |
| `register` | `() -> Optional[Register]` | Returns register name if applicable |
| `proto` | `(arch: Arch) -> Dict[str, Any]` | Serializes to dictionary |

**Source:** [python/anvill/loc.py:59-88]()

### Location Types

```mermaid
graph LR
    Loc["Location"]
    Reg["Register Location<br/>_register: Register"]
    RelMem["Relative Memory<br/>_mem_base_register: Register<br/>_mem_offset: int"]
    AbsMem["Absolute Memory<br/>_mem_offset: int"]
    
    Loc --> Reg
    Loc --> RelMem
    Loc --> AbsMem
    
    style Reg fill:#f9f9f9
    style RelMem fill:#f9f9f9
    style AbsMem fill:#f9f9f9
```

#### Register Location

Represents a value stored in a register.

**Example:** `RAX`, `XMM0`, `R8`

**Serialization:**
```python
{
    "register": "RAX",
    "type": "L",  # 64-bit integer
    "name": "result"  # optional
}
```

#### Relative Memory Location

Represents a value at `[base_register + offset]`.

**Example:** `[RSP+8]`, `[RBP-16]`

**Serialization:**
```python
{
    "memory": {
        "register": "RSP",
        "offset": 8
    },
    "type": "I"  # 32-bit integer
}
```

#### Absolute Memory Location

Represents a value at a fixed memory address.

**Example:** Global variable, PLT entry

**Serialization:**
```python
{
    "memory": {
        "register": "MEMORY",  # Special marker
        "offset": 0x401000
    },
    "type": "*"  # pointer
}
```

**Source:** [python/anvill/loc.py:65-88]()

---

## Memory Class

The `Memory` class manages the program's memory map, storing individual bytes with permission flags.

### Class Definition

| Component | Description |
|-----------|-------------|
| **File Location** | [python/anvill/mem.py:12]() |
| **Purpose** | Stores mapped memory bytes for constants and initialized data |

### Constructor

```python
def __init__(self)
```

Creates an empty memory map.

**Source:** [python/anvill/mem.py:13-14]()

### Methods

| Method | Signature | Description |
|--------|-----------|-------------|
| `map_byte` | `(ea: int, val: int, can_write: bool, can_exec: bool)` | Maps a single byte with permissions |
| `proto` | `() -> List[Dict[str, Any]]` | Serializes to list of contiguous memory regions |

**Source:** [python/anvill/mem.py:16-38]()

### Serialization Format

The `proto()` method produces a list of memory region descriptors, where consecutive bytes with identical permissions are grouped:

```python
[
    {
        "address": 0x1000,
        "is_writeable": False,
        "is_executable": True,
        "data": "554889e5..."  # hex string
    },
    ...
]
```

**Optimization:** Consecutive bytes with the same permissions are merged into a single region to reduce JSON size.

**Source:** [python/anvill/mem.py:19-38]()

---

## OS and Calling Convention

The OS abstraction and calling convention constants define platform-specific ABI details.

### OS Base Class

Abstract base class for operating system descriptors.

| Method | Signature | Description |
|--------|-----------|-------------|
| `name` | `() -> str` | Returns OS name string |
| `default_calling_convention` | `(arch: Arch) -> CC` | Returns default calling convention for architecture |

**Source:** [python/anvill/os.py:22-29]()

### OS Implementations

| Class | Name | x86 Default CC | x86-64 Default CC | Source |
|-------|------|----------------|-------------------|--------|
| `LinuxOS` | `"linux"` | 0 (cdecl) | 78 (X86_64_SysV) | [os.py:32-43]() |
| `MacOS` | `"macos"` | 0 (cdecl) | 78 (X86_64_SysV) | [os.py:46-57]() |
| `WindowsOS` | `"windows"` | 64 (stdcall) | 79 (Win64) | [os.py:60-71]() |
| `SolarisOS` | `"solaris"` | 0 (cdecl) | 0 (cdecl) | [os.py:74-79]() |

### Calling Convention Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `DEFAULT_CC` | 0 | Default/cdecl |
| `X86_CDECL_CC` | 0 | x86 cdecl (caller cleans stack) |
| `X86_STDCALL_CC` | 64 | x86 stdcall (callee cleans stack) |
| `X86_THISCALL_CC` | 70 | x86 thiscall (C++ member functions) |
| `AARCH32_CDECL_CC` | 48 | ARM 32-bit AAPCS |

**Note:** The C++ backend defines the complete mapping of these IDs to calling convention implementations. Additional IDs exist for X86_64_SysV (78), Win64 (79), and other ABIs.

**Source:** [python/anvill/os.py:14-19]()

---

## Module Initialization and Package Structure

### Package Exports

The `anvill` package conditionally imports platform-specific modules based on the runtime environment.

```mermaid
graph TB
    Init["__init__.py"]
    
    IDACheck{"ida_idp<br/>available?"}
    BNCheck{"binaryninja<br/>available?"}
    
    IDAMod["ida/__init__.py<br/>IDAProgram<br/>IDAFunction<br/>IDAVariable"]
    BNMod["binja/__init__.py<br/>BNProgram<br/>BNFunction<br/>BNVariable<br/>get_program()"]
    
    Error["NotImplementedError"]
    
    Init --> IDACheck
    IDACheck -->|Yes| IDAMod
    IDACheck -->|No| BNCheck
    BNCheck -->|Yes| BNMod
    BNCheck -->|No| Error
```

**Import Logic:** [python/anvill/__init__.py:1-22]()

1. Always imports arch module (`from .arch import *`)
2. Attempts to import `ida_idp` (IDA Pro API)
3. If IDA not available, attempts to import `binaryninja`
4. If neither available, raises `NotImplementedError`

### Module Structure

From [setup.py:26-34](), the package exports these modules:

| Module Path | Description |
|-------------|-------------|
| `anvill.__init__` | Package initialization with conditional imports |
| `anvill.__main__` | CLI entry point for Binary Ninja specification generation |
| `anvill.arch` | Architecture abstractions (Arch, AMD64Arch, X86Arch, etc.) |
| `anvill.type` | Type system classes |
| `anvill.function` | Function class |
| `anvill.var` | Variable class |
| `anvill.loc` | Location class |
| `anvill.mem` | Memory class |
| `anvill.os` | OS abstractions and calling conventions |
| `anvill.program` | Specification class |
| `anvill.call` | CallSite class |
| `anvill.exc` | Exception hierarchy |
| `anvill.util` | Utility functions (DEBUG, ERROR, config_logger) |
| `anvill.binja.*` | Binary Ninja integration modules |
| `anvill.ida.*` | IDA Pro integration modules |
| `anvill.imageparser.*` | Binary format parsers |

---

## Complete Type Encoding Reference

The type system uses a compact ASCII encoding scheme for serialization. This table summarizes all type encodings:

| Encoding | Type | Size (bytes) | Notes |
|----------|------|--------------|-------|
| `v` | void | N/A | Cannot compute size |
| `b` | int8_t | 1 | Signed byte |
| `B` | uint8_t | 1 | Unsigned byte |
| `c` | char | 1 | Implementation-defined signedness |
| `s` | signed char | 1 | Explicitly signed |
| `S` | unsigned char | 1 | Explicitly unsigned |
| `?` | bool | 1 | Boolean |
| `h` | int16_t | 2 | Signed short |
| `H` | uint16_t | 2 | Unsigned short |
| `w` | int24_t | 3 | 24-bit signed |
| `W` | uint24_t | 3 | 24-bit unsigned |
| `i` | int32_t | 4 | Signed int |
| `I` | uint32_t | 4 | Unsigned int |
| `l` | int64_t | 8 | Signed long |
| `L` | uint64_t | 8 | Unsigned long |
| `o` | int128_t | 16 | 128-bit signed |
| `O` | uint128_t | 16 | 128-bit unsigned |
| `e` | _Float16 | 2 | Half-precision float |
| `f` | float | 4 | Single-precision |
| `F` | double | 8 | Double-precision |
| `d` | long double | 10 | 80-bit extended (x87) |
| `D` | long double | 12 | 96-bit extended (aligned) |
| `Q` | __float128 | 16 | Quad-precision |
| `M` | __m64 | 8 | MMX type |
| `*` | T* | arch-specific | Pointer (opaque) |
| `[Tx<N>]` | T[N] | `sizeof(T)*N` | Array |
| `<Tx<N>>` | vector T | `sizeof(T)*N` | SIMD vector |
| `p` | padding | 1 per `p` | Padding bytes |
| `=<id>{...}` | struct | sum of fields | Structure (recursive with %id) |
| `%<id>` | struct ref | N/A | Reference to recursive struct |
| `(<args><ret>)` | function | N/A | Function pointer |

**Function Type Details:**
- No parameters: `(v<ret>)` or `(&<ret>)` for variadic
- With parameters: `(<p1><p2>...<ret>)`
- Variadic: `(<p1><p2>...&<ret>)`

**Examples:**
- `int (*)(char, float)` → `(cfI)`
- `struct { int a; long b; }` → `=0{Il}`
- `void (*)(int, ...)` → `(I&v)`
- `uint32_t[10]` → `[Ix10]`
- `__m128` (4 floats) → `<fx4>`

**Sources:** [python/anvill/type.py:1-598]()

---

## Usage Patterns and Examples

### Creating a Specification Programmatically

```python
from anvill import AMD64Arch, LinuxOS, Specification
from anvill import IntegerType, PointerType, FunctionType
from anvill import Location

# Create architecture and OS
arch = AMD64Arch()
os = LinuxOS()

# Create specification
spec = MySpecification(arch, os)  # Your implementation

# Add a function
ea = 0x401000
func = MyFunction(arch, ea, ...)  # Your implementation
spec.add_function_definition(ea, add_refs_as_defs=True)

# Add symbols
spec.add_symbol(0x401000, "main")

# Serialize to JSON
import json
with open("spec.json", "w") as f:
    json.dump(spec.proto(), f, indent=2)
```

### Building Type Objects

```python
# Integer types
i32 = IntegerType(4, True)   # int32_t
u64 = IntegerType(8, False)  # uint64_t

# Pointer
ptr_i32 = PointerType()
ptr_i32.set_element_type(i32)

# Array
arr = ArrayType()
arr.set_element_type(IntegerType(4, False))
arr.set_num_elements(10)  # uint32_t[10]

# Structure
struct = StructureType()
struct.add_element_type(i32)
struct.add_element_type(ptr_i32)

# Function type: int (*)(char*, uint64_t)
func_type = FunctionType()
func_type.set_return_type(i32)
func_type.add_parameter_type(ptr_char)
func_type.add_parameter_type(u64)

# Serialize
print(func_type.proto(arch))  # "(*LI)"
```

### Creating Locations

```python
# Register parameter: first arg in RAX
loc1 = Location()
loc1.set_register("RAX")
loc1.set_type(IntegerType(8, True))
loc1.set_name("arg0")

# Stack parameter: [RSP+8]
loc2 = Location()
loc2.set_memory("RSP", 8)
loc2.set_type(IntegerType(4, True))

# Absolute memory: global variable
loc3 = Location()
loc3.set_absolute_memory(0x404000)
loc3.set_type(IntegerType(8, False))

print(loc1.proto(arch))
# {"register": "RAX", "type": "l", "name": "arg0"}
```

### Register Family Queries

```python
arch = AMD64Arch()

# Get all names for the RAX register family
family = arch.register_family("EAX")
# Returns: (("RAX", 0, 8), ("EAX", 0, 4), ("AX", 0, 2), ("AH", 1, 1), ("AL", 0, 1))

# Each tuple is (register_name, offset_in_parent, size_in_bytes)
for reg_name, offset, size in family:
    print(f"{reg_name}: {size} bytes at offset {offset}")
```

**Sources:** [python/anvill/program.py:225-285](), [python/anvill/type.py:16-598](), [python/anvill/loc.py:65-88](), [python/anvill/arch.py:359-361]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/anvill/Lifters.h](include/anvill/Lifters.h)
- [include/anvill/Passes/ConvertAddressesToEntityUses.h](include/anvill/Passes/ConvertAddressesToEntityUses.h)
- [include/anvill/Providers.h](include/anvill/Providers.h)
- [lib/Declarations.cpp](lib/Declarations.cpp)
- [lib/Lifters/FunctionLifter.cpp](lib/Lifters/FunctionLifter.cpp)
- [lib/Lifters/FunctionLifter.h](lib/Lifters/FunctionLifter.h)
- [lib/Lifters/ValueLifter.cpp](lib/Lifters/ValueLifter.cpp)
- [lib/Optimize.cpp](lib/Optimize.cpp)
- [lib/Passes/ConvertAddressesToEntityUses.cpp](lib/Passes/ConvertAddressesToEntityUses.cpp)
- [lib/Providers/ControlFlowProvider.cpp](lib/Providers/ControlFlowProvider.cpp)
- [lib/Providers/TypeProvider.cpp](lib/Providers/TypeProvider.cpp)

</details>



This page documents the configuration structures and options that control Anvill's lifting, optimization, and analysis behavior. These options are primarily set through the `LifterOptions` class and related structures before invoking lifting operations.

For information about the Provider system architecture that these options configure, see [Provider System](#6.1). For details on the optimization pipeline that uses some of these options, see [LLVM Pass Pipeline](#6.4).

## Purpose and Scope

Configuration options in Anvill control three main aspects of decompilation:

1. **Lifting Behavior** - How binary code is translated to LLVM IR (register initialization, metadata annotation, provenance tracking)
2. **Stack Frame Recovery** - How stack frames are reconstructed and initialized
3. **Provider Setup** - Which implementations provide type information, memory bytes, and control flow overrides

All configuration happens prior to lifting through the `LifterOptions` structure, which is passed to the `EntityLifter` constructor and flows down to `FunctionLifter` and `ValueLifter` implementations.

## Configuration Structure Overview

```mermaid
graph TB
    subgraph "Primary Configuration"
        LO["LifterOptions<br/>(include/anvill/Lifters.h:152)"]
        SFRO["StackFrameRecoveryOptions<br/>(include/anvill/Lifters.h:100)"]
    end
    
    subgraph "Initialization Enums"
        SSIP["StateStructureInitializationProcedure<br/>(include/anvill/Lifters.h:48)"]
        SFSIP["StackFrameStructureInitializationProcedure<br/>(include/anvill/Lifters.h:77)"]
    end
    
    subgraph "Initialization Functions"
        PCI["program_counter_init_procedure<br/>std::function"]
        SPI["stack_pointer_init_procedure<br/>std::function"]
        RAI["return_address_init_procedure<br/>std::function"]
    end
    
    subgraph "Provider Interfaces"
        TP["TypeProvider<br/>(include/anvill/Providers.h:37)"]
        MP["MemoryProvider<br/>(include/anvill/Providers.h:267)"]
        CFP["ControlFlowProvider<br/>(include/anvill/Providers.h:330)"]
    end
    
    LO --> SFRO
    LO --> SSIP
    LO --> PCI
    LO --> SPI
    LO --> RAI
    LO --> TP
    LO --> MP
    LO --> CFP
    SFRO --> SFSIP
    
    subgraph "Consuming Lifters"
        EL["EntityLifter"]
        FL["FunctionLifter"]
        VL["ValueLifter"]
    end
    
    LO --> EL
    EL --> FL
    EL --> VL
```

**Sources:** [include/anvill/Lifters.h:100-286](), [include/anvill/Providers.h:37-365]()

## LifterOptions Structure

The `LifterOptions` class is the primary configuration object passed to `EntityLifter`. It aggregates all settings that control lifting behavior.

### Core Members

| Member | Type | Purpose |
|--------|------|---------|
| `arch` | `const remill::Arch *` | Architecture for lifting (x86, AMD64, AArch64, etc.) |
| `module` | `llvm::Module *` | Target LLVM module where lifted code is placed |
| `type_provider` | `const TypeProvider &` | Provides function/variable type information |
| `control_flow_provider` | `const ControlFlowProvider &` | Provides control flow overrides and jump table targets |
| `memory_provider` | `const MemoryProvider &` | Provides raw bytes from binary memory |
| `state_struct_init_procedure` | `StateStructureInitializationProcedure` | How to initialize the Remill `State` structure |
| `pc_metadata_name` | `const char *` | Metadata key for attaching PC annotations to instructions |

### Initialization Function Pointers

These function pointers allow customization of how registers are initialized on function entry:

| Member | Signature | Default |
|--------|-----------|---------|
| `program_counter_init_procedure` | `std::function<llvm::Value *(IRBuilderBase &, const Register *, uint64_t)>` | `SymbolicProgramCounterInit` |
| `stack_pointer_init_procedure` | `std::function<llvm::Value *(IRBuilderBase &, const Register *, uint64_t)>` | `SymbolicStackPointerInit` |
| `return_address_init_procedure` | `std::function<llvm::Value *(IRBuilderBase &, IntegerType *, uint64_t)>` | `SymbolicReturnAddressInit` |

**Sources:** [include/anvill/Lifters.h:185-205](), [lib/Lifters/FunctionLifter.cpp:155-188]()

### Boolean Flags

| Flag | Default | Purpose |
|------|---------|---------|
| `add_breakpoints` | `false` | Insert calls to `breakpoint_<addr>` functions for debugging |
| `track_provenance` | `false` | Enable data provenance tracking via uninterpreted function calls |
| `stack_pointer_is_signed` | `false` | Treat stack pointer as signed for flag simplification |
| `should_remove_anvill_pc` | `true` | Remove uses of `__anvill_pc` symbol after optimization |

**Sources:** [include/anvill/Lifters.h:269-279]()

### Nested Stack Frame Options

The `stack_frame_recovery_options` member is a `StackFrameRecoveryOptions` structure (see next section).

**Sources:** [include/anvill/Lifters.h:262]()

## StackFrameRecoveryOptions Structure

This structure controls the behavior of stack frame recovery passes, particularly `RecoverBasicStackFrame` and `SplitStackFrameAtReturnAddress`.

### Configuration Members

| Member | Type | Default | Purpose |
|--------|------|---------|---------|
| `stack_frame_struct_init_procedure` | `StackFrameStructureInitializationProcedure` | `kSymbolic` | How to initialize recovered stack frame bytes |
| `stack_frame_lower_padding` | `uint64_t` | `0` | Bytes of padding after stack frame (e.g., red zone size) |
| `stack_frame_higher_padding` | `uint64_t` | `0` | Bytes of padding before stack frame (e.g., caller's frame) |
| `max_stack_frame_size` | `uint64_t` | `8192` | Maximum stack frame size to consider (in bytes) |
| `stack_frame_word_size` | `unsigned` | `0` | Size of stack frame "words" (0 = pointer size) |
| `stack_offset_metadata_name` | `const char *` | `nullptr` | Metadata key for stack offset annotations |
| `stack_grows_down` | `bool` | `true` | Stack growth direction |
| `stack_pointer_is_negative` | `bool` | `false` | Signedness of initial stack pointer value |

**Sources:** [include/anvill/Lifters.h:100-149](), [lib/Optimize.cpp:216-218]()

### Stack Frame Initialization Procedures

```mermaid
graph LR
    SFSIP["StackFrameStructureInitializationProcedure"]
    
    SFSIP --> kNone["kNone<br/>No initialization"]
    SFSIP --> kZeroes["kZeroes<br/>Initialize with zeros"]
    SFSIP --> kUndef["kUndef<br/>Explicitly mark as undef"]
    SFSIP --> kSymbolic["kSymbolic<br/>Use symbolic values per byte"]
    
    kSymbolic -.->|"Used for"| Track["Track stack usage<br/>Communicate dependencies"]
    kZeroes -.->|"Used for"| Safe["Safe/predictable behavior"]
    kUndef -.->|"Used for"| Explicit["Explicit undefined semantics"]
```

**Sources:** [include/anvill/Lifters.h:77-98]()

## State Structure Initialization Options

The `StateStructureInitializationProcedure` enum controls how the Remill `State` structure (containing all registers) is initialized on function entry.

### Initialization Strategies

| Enum Value | Behavior |
|------------|----------|
| `kNone` | No initialization (undefined behavior) |
| `kZeroes` | Store `ConstantAggregateZero` to the `alloca State` |
| `kUndef` | Store `UndefValue` to the `alloca State` |
| `kGlobalRegisterVariables` | Load each register from global variables like `__anvill_reg_RAX` |
| `kGlobalRegisterVariablesAndZeroes` | Global variables + zero initialization |
| `kGlobalRegisterVariablesAndUndef` | Global variables + undef initialization |

The global register variable approach produces code like:

```llvm
%rax = load i64, i64* @__anvill_reg_RAX
%rbx = load i64, i64* @__anvill_reg_RBX
store i64 %rax, i64* %state.rax
store i64 %rbx, i64* %state.rbx
```

This explicitly models unmodelled input dependencies.

**Sources:** [include/anvill/Lifters.h:48-75](), [lib/Lifters/FunctionLifter.cpp:155-188]()

## Initialization Procedure Functions

`LifterOptions` provides several static methods as default initialization procedures, and users can substitute custom implementations.

### Default Implementations

#### SymbolicProgramCounterInit

Creates a symbolic expression: `(add (ptrtoint __anvill_pc), <address>)`

This allows cross-reference analysis passes to track values derived from program counter constants.

**Sources:** [include/anvill/Lifters.h:162-168]()

#### SymbolicStackPointerInit

Creates: `(ptrtoint __anvill_sp)`

Enables stack frame recovery by tracking values derived from the stack pointer.

**Sources:** [include/anvill/Lifters.h:157-160]()

#### SymbolicReturnAddressInit

Creates: `(ptrtoint __anvill_ra)`

Marks the return address as symbolic for provenance tracking.

**Sources:** [include/anvill/Lifters.h:170-175]()

#### ConcreteReturnAddressInit

Uses the LLVM intrinsic: `call @llvm.returnaddress(i32 0)`

Produces concrete return address values when Anvill-lifted code is compiled.

**Sources:** [include/anvill/Lifters.h:177-182]()

### Custom Initialization

Users can override these by assigning custom `std::function` objects to the procedure members:

```cpp
options.program_counter_init_procedure = 
    [](llvm::IRBuilderBase &ir, const remill::Register *pc_reg, 
       uint64_t func_addr) -> llvm::Value * {
      // Custom PC initialization logic
      return ir.CreateConstantInt(pc_reg->type, func_addr);
    };
```

**Sources:** [include/anvill/Lifters.h:238-260]()

## Provider Configuration

While the Provider system architecture is detailed in [Provider System](#6.1), configuration involves selecting and constructing appropriate provider implementations.

### Common Provider Configurations

```mermaid
graph TB
    subgraph "Type Provider Options"
        NTP["NullTypeProvider<br/>No type information"]
        STP["SpecificationTypeProvider<br/>From JSON/Protobuf spec"]
        DCTP["DefaultCallableTypeProvider<br/>With architecture defaults"]
        
        STP --> DCTP
    end
    
    subgraph "Memory Provider Options"
        NMP["NullMemoryProvider<br/>No memory access"]
        SMP["SpecificationMemoryProvider<br/>From spec memory map"]
    end
    
    subgraph "Control Flow Provider Options"
        NCFP["NullControlFlowProvider<br/>No overrides"]
        SCFP["SpecificationControlFlowProvider<br/>From spec control flow"]
    end
    
    subgraph "LifterOptions Construction"
        LO["LifterOptions"]
    end
    
    DCTP --> LO
    SMP --> LO
    SCFP --> LO
```

### Typical Configuration Pattern

```cpp
// Parse specification
Specification spec = ...;

// Create providers from specification
SpecificationTypeProvider type_provider(spec);
SpecificationMemoryProvider memory_provider(spec);
SpecificationControlFlowProvider cf_provider(spec);

// Optionally wrap type provider with defaults
DefaultCallableTypeProvider default_type_provider(
    remill::kArchAMD64, type_provider);
default_type_provider.SetDefault(
    remill::kArchAMD64, default_callable_decl);

// Construct lifter options
LifterOptions options(arch, module, default_type_provider, 
                      cf_provider, memory_provider);

// Configure additional options
options.pc_metadata_name = "anvill.pc";
options.add_breakpoints = true;
options.stack_frame_recovery_options.max_stack_frame_size = 16384;

// Create lifter
EntityLifter lifter(options);
```

**Sources:** [include/anvill/Providers.h:193-244](), [lib/Providers/TypeProvider.cpp:103-141]()

## Usage in Lifting Pipeline

The configuration flows through the lifting pipeline as follows:

```mermaid
graph TB
    User["User Code"] --> LO["LifterOptions<br/>Configuration"]
    LO --> EL["EntityLifter::EntityLifter(options)"]
    EL --> ELImpl["EntityLifterImpl<br/>Stores options"]
    
    subgraph "FunctionLifter Construction"
        ELImpl --> FL["FunctionLifter(options)"]
        FL --> FLMembers["Caches provider references<br/>Caches initialization procedures"]
    end
    
    subgraph "Lifting Operations"
        FLMembers --> Decode["DecodeInstructionInto<br/>Uses memory_provider"]
        FLMembers --> Visit["VisitInstruction<br/>Uses control_flow_provider"]
        FLMembers --> Init["InitializeStateStructure<br/>Uses state_struct_init_procedure"]
        FLMembers --> Call["CallFunction<br/>Uses type_provider"]
    end
    
    subgraph "Optimization"
        ELImpl --> Opt["OptimizeModule(lifter, module)"]
        Opt --> OptAccess["Accesses options.stack_frame_recovery_options<br/>options.pc_metadata_name<br/>options.should_remove_anvill_pc"]
    end
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:155-188](), [lib/Optimize.cpp:105-273]()

## Optimization Configuration Access

The `OptimizeModule` function accesses specific options to configure LLVM passes:

### Stack Frame Recovery Pass Configuration

```cpp
// From OptimizeModule
AddRemoveStackPointerCExprs(fpm, options.stack_frame_recovery_options);
AddRecoverBasicStackFrame(fpm, options.stack_frame_recovery_options);
AddSplitStackFrameAtReturnAddress(fpm, options.stack_frame_recovery_options);
```

**Sources:** [lib/Optimize.cpp:216-218]()

### PC Metadata Propagation

```cpp
std::optional<unsigned> pc_metadata_id;
if (options.pc_metadata_name) {
  auto &context = options.module->getContext();
  pc_metadata_id = context.getMDKindID(options.pc_metadata_name);
}

// Later used by passes
AddConvertAddressesToEntityUses(fpm, xr, pc_metadata_id);
AddSpreadPCMetadata(second_fpm, options);
```

**Sources:** [lib/Optimize.cpp:137-141](), [lib/Optimize.cpp:229](), [lib/Optimize.cpp:247]()

### Symbolic PC Removal

```cpp
if (lifter.Options().should_remove_anvill_pc) {
  if (auto anvill_pc = module.getGlobalVariable(::anvill::kSymbolicPCName)) {
    remill::ReplaceAllUsesOfConstant(
        anvill_pc, llvm::Constant::getNullValue(anvill_pc->getType()),
        &module);
  }
}
```

**Sources:** [lib/Optimize.cpp:257-263]()

## Configuration Examples

### Minimal Configuration (No Type Information)

```cpp
NullTypeProvider type_provider(type_dictionary);
NullMemoryProvider memory_provider;
NullControlFlowProvider cf_provider;

LifterOptions options(arch, module, type_provider, 
                      cf_provider, memory_provider);
```

### Full Specification-Based Configuration

```cpp
Specification spec = Specification::ParseFromFile(spec_path);

SpecificationTypeProvider type_provider(spec);
SpecificationMemoryProvider memory_provider(spec);
SpecificationControlFlowProvider cf_provider(spec);

LifterOptions options(arch, module, type_provider, 
                      cf_provider, memory_provider);

// Enable PC annotation
options.pc_metadata_name = "anvill.pc";

// Configure stack frame recovery
options.stack_frame_recovery_options.stack_frame_struct_init_procedure = 
    StackFrameStructureInitializationProcedure::kZeroes;
options.stack_frame_recovery_options.stack_frame_lower_padding = 128;
options.stack_frame_recovery_options.max_stack_frame_size = 32768;
```

### Debug Configuration

```cpp
LifterOptions options(arch, module, type_provider, 
                      cf_provider, memory_provider);

// Enable breakpoint calls for debugging
options.add_breakpoints = true;

// Enable provenance tracking
options.track_provenance = true;

// Use concrete return addresses
options.return_address_init_procedure = 
    LifterOptions::ConcreteReturnAddressInit;

// Don't remove __anvill_pc for debugging
options.should_remove_anvill_pc = false;
```

**Sources:** [lib/Lifters/FunctionLifter.cpp:155-188](), [include/anvill/Lifters.h:185-279]()

## Summary Table: Configuration Option Locations

| Configuration Aspect | Structure | Key Members | File |
|---------------------|-----------|-------------|------|
| Core lifting setup | `LifterOptions` | `arch`, `module`, providers | [include/anvill/Lifters.h:152-285]() |
| Register initialization | `LifterOptions` | `state_struct_init_procedure`, init function pointers | [include/anvill/Lifters.h:195-260]() |
| Stack frame recovery | `StackFrameRecoveryOptions` | `stack_frame_struct_init_procedure`, padding, max size | [include/anvill/Lifters.h:100-149]() |
| Debugging/instrumentation | `LifterOptions` | `add_breakpoints`, `track_provenance` | [include/anvill/Lifters.h:269-274]() |
| Metadata annotation | `LifterOptions` | `pc_metadata_name` | [include/anvill/Lifters.h:236]() |
| Type information source | Provider selection | `TypeProvider` subclass | [include/anvill/Providers.h:37-244]() |
| Memory access | Provider selection | `MemoryProvider` subclass | [include/anvill/Providers.h:267-328]() |
| Control flow info | Provider selection | `ControlFlowProvider` subclass | [include/anvill/Providers.h:330-364]() |

**Sources:** [include/anvill/Lifters.h:100-286](), [include/anvill/Providers.h:37-365]()