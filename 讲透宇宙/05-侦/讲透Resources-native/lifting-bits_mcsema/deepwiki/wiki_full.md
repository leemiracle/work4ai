# Page: Overview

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

# Page: Getting Started

# Getting Started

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
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)
- [scripts/lift_directory.py](scripts/lift_directory.py)
- [scripts/lift_program.py](scripts/lift_program.py)
- [tools/mcsema_disass/__main__.py](tools/mcsema_disass/__main__.py)

</details>



This document provides installation instructions and basic usage examples for McSema, covering the essential steps to set up the binary lifting framework and perform your first lifting operation. 

For detailed architectural information about McSema's internal systems, see [Architecture](#3). For comprehensive documentation of individual tools, see [Tools and Components](#4).

## Overview

McSema transforms native executable binaries into LLVM bitcode through a two-phase process: control flow recovery using `mcsema-disass`, followed by instruction translation using `mcsema-lift`. The system supports multiple installation methods and provides both containerized and native build options.

## Prerequisites

McSema requires several core dependencies regardless of installation method:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Control flow recovery frontend |
| IDA Pro | 7.5+ | Binary disassembly (primary) |
| LLVM | 9-11 | Bitcode generation backend |
| Remill | 710013a | Instruction semantics library |
| Anvill | bc3183b | Function recovery library |

## Installation Methods

### Docker Installation (Recommended)

Docker provides the most reliable installation method with pre-configured dependencies.

**Installation Workflow**

```mermaid
graph TD
    A["git clone mcsema"] --> B["Add disassembler to Dockerfile"]
    B --> C["docker build with LLVM/Ubuntu params"]
    C --> D["docker run with volume mount"]
    D --> E["Ready: mcsema-disass + mcsema-lift-X.Y"]
    
    style A fill:#f9f9f9
    style E fill:#e8f5e8
```

#### Step 1: Clone Repository
```bash
git clone https://github.com/lifting-bits/mcsema
cd mcsema
```

#### Step 2: Configure Disassembler
Add your IDA Pro installation to the `Dockerfile` (lines 98-104 provide template).

#### Step 3: Build Container
```bash
ARCH=amd64; UBUNTU=20.04; LLVM=11; docker build . \
  -t mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH} \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=${ARCH}
```

#### Step 4: Run Container
```bash
# For lifting operations
docker run --rm -it --ipc=host -v "$(pwd)":/mcsema/local mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}

# For disassembly operations  
docker run --rm -it --entrypoint=mcsema-disass --ipc=host -v "$(pwd)":/mcsema/local mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}
```

Sources: [Dockerfile:1-119](), [README.md:88-119]()

### Native Installation

Native builds provide direct system integration but require manual dependency management.

**Native Build Dependencies Workflow**

```mermaid
graph LR
    A["System packages"] --> B["remill build"]
    B --> C["anvill build"] 
    C --> D["mcsema build"]
    D --> E["mcsema-lift-X.Y + mcsema-disass"]
    
    subgraph "Build Outputs"
        F["mcsema-lift-11.0"]
        G["mcsema-disass"]
        H["libmcsema_rt64-11.0.a"]
    end
    
    E --> F
    E --> G
    E --> H
```

#### Linux Prerequisites (Ubuntu 18.04/20.04)
```bash
sudo apt-get install \
    git curl cmake python3 python3-pip python3-virtualenv \
    wget xz-utils pixz clang rpm build-essential \
    gcc-multilib g++-multilib libtinfo-dev lsb-release \
    zip zlib1g-dev ccache
```

#### Build Process
```bash
# Clone dependencies
git clone https://github.com/lifting-bits/remill.git
git clone https://github.com/lifting-bits/anvill.git
git clone https://github.com/lifting-bits/mcsema.git

# Build remill
cd remill && git checkout -b release_710013a 710013a
./scripts/build.sh --llvm-version 11 --download-dir ./
pushd remill-build && sudo cmake --build . --target install && popd

# Build anvill  
cd ../anvill && git checkout -b release_bc3183b bc3183b
mkdir anvill-build && cd anvill-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../anvill
sudo cmake --build . --target install

# Build mcsema
cd ../mcsema && mkdir mcsema-build && cd mcsema-build  
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../mcsema
sudo cmake --build . --target install
```

Sources: [README.md:121-241](), [CMakeLists.txt:22-276](), [.remill_commit_id:1]()

## Basic Usage Workflow

McSema operates through a two-phase lifting process with distinct tools and file formats.

**End-to-End Lifting Process**

```mermaid
graph TB
    subgraph "Phase 1: Control Flow Recovery"
        A["binary.exe"] --> B["mcsema-disass"]
        B --> C["binary.cfg (CFG.proto)"]
        D["IDA Pro / Binary Ninja"] --> B
    end
    
    subgraph "Phase 2: Instruction Translation"  
        C --> E["mcsema-lift-11.0"]
        E --> F["binary.bc (LLVM bitcode)"]
    end
    
    subgraph "Phase 3: Optional Recompilation"
        F --> G["remill-clang-11.0"]
        H["libmcsema_rt64-11.0.a"] --> G
        G --> I["binary.lifted (executable)"]
    end
    
    style C fill:#f3e5f5
    style F fill:#e8f5e8
    style I fill:#fff3e0
```

### Step 1: Control Flow Recovery
```bash
mcsema-disass \
    --arch amd64 \
    --os linux \
    --binary /path/to/binary \
    --output binary.cfg \
    --entrypoint main \
    --disassembler /path/to/ida64
```

### Step 2: Instruction Translation  
```bash
mcsema-lift-11.0 \
    --arch amd64 \
    --os linux \
    --cfg binary.cfg \
    --output binary.bc
```

### Step 3: Optional Recompilation
```bash
remill-clang-11.0 \
    -rdynamic \
    -o binary.lifted \
    binary.bc \
    /usr/local/lib/libmcsema_rt64-11.0.a \
    -lm
```

Sources: [tools/mcsema_disass/__main__.py:59-199](), [scripts/lift_program.py:222-292](), [tools/mcsema_lift/Lift.cpp:1]()

## Automated Lifting Script

The `lift_program.py` script automates the complete workflow including library resolution and recompilation.

**lift_program.py Workflow**

```mermaid
graph TD
    A["lift_program.py"] --> B["binary_info() analysis"]
    B --> C["Setup workspace dirs"]
    C --> D["Copy binary + libraries"]
    D --> E["mcsema-disass execution"]
    E --> F["mcsema-lift-X.Y execution"] 
    F --> G["remill-clang-X.Y compilation"]
    G --> H["Generate run scripts"]
    
    subgraph "Workspace Structure"
        I["bin/ - executables"]
        J["lib/ - shared libraries"]
        K["cfg/ - control flow graphs"]
        L["bc/ - LLVM bitcode"]
        M["log/ - debug output"]
    end
    
    C --> I
    C --> J  
    C --> K
    C --> L
    C --> M
```

### Usage Example
```bash
python scripts/lift_program.py \
    --llvm_version 11.0 \
    --disassembler /path/to/ida \
    --workspace_dir ./workspace \
    --binary /bin/ls
```

This generates:
- `workspace/bin/ls` - original binary runner
- `workspace/bin/ls.lifted` - lifted binary runner  
- `workspace/bc/hash.bc` - LLVM bitcode
- `workspace/cfg/hash.cfg` - control flow graph

Sources: [scripts/lift_program.py:1-314]()

## Verification

### Installation Verification
```bash
# Check tool installation
mcsema-lift-11.0 --version
mcsema-disass --help

# Test with prebuilt CFG
mcsema-lift-11.0 --arch amd64 --os linux \
    --cfg ./tests/test_suite_generator/generated/prebuilt_cfg/amd64/linux/cfg/hello_world \
    --output hello_world.bc
```

### Integration Testing
McSema includes a comprehensive test suite for validation:

```bash
cd tests/MakingTests.md  # See testing documentation
python3 start.py         # Run integration tests
```

Sources: [.github/workflows/vcpkg_ci.yml:63-71](), [README.md:251-253]()

## Architecture-Specific Considerations

### Supported Platforms

| Architecture | OS Support | Tool Suffix |
|--------------|------------|-------------|
| x86 (32-bit) | Linux, Windows | `mcsema-lift-X.Y` |
| amd64 (64-bit) | Linux, Windows, macOS | `mcsema-lift-X.Y` |
| aarch64 | Linux, macOS | `mcsema-lift-X.Y` |

### Runtime Library Selection

McSema generates architecture-specific runtime libraries:

- `libmcsema_rt32-X.Y.a` - 32-bit runtime
- `libmcsema_rt64-X.Y.a` - 64-bit runtime  

These are automatically generated during build from:
- [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp:1]()
- [mcsema/Arch/X86/Runtime/Runtime.cpp:1]()

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:38-173](), [README.md:26-32]()

## Next Steps

After successful installation and basic usage:

1. **Explore Examples**: Review the [Maze KLEE integration](examples/Maze/README.md) for symbolic execution workflows
2. **Study Architecture**: Read [Architecture](#3) for deeper understanding of McSema's design
3. **Tool Documentation**: Consult [Tools and Components](#4) for detailed command references
4. **Debugging**: Reference [Debugging and Troubleshooting](#8) for common issues

For advanced use cases including libFuzzer integration and ABI libraries, see the respective documentation sections.

Sources: [README.md:366-398](), [examples/Maze/README.md:1]()

---

# Page: Architecture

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

# Page: Two-Phase Lifting Process

# Two-Phase Lifting Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcsema/Arch/X86/Runtime/Registers.h](mcsema/Arch/X86/Runtime/Registers.h)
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
- [mcsema/CFG/CFG.proto](mcsema/CFG/CFG.proto)
- [tools/mcsema_disass/defs/linux.txt](tools/mcsema_disass/defs/linux.txt)
- [tools/mcsema_disass/ida7/arm_util.py](tools/mcsema_disass/ida7/arm_util.py)
- [tools/mcsema_disass/ida7/flow.py](tools/mcsema_disass/ida7/flow.py)
- [tools/mcsema_disass/ida7/get_cfg.py](tools/mcsema_disass/ida7/get_cfg.py)
- [tools/mcsema_disass/ida7/refs.py](tools/mcsema_disass/ida7/refs.py)
- [tools/mcsema_disass/ida7/segment.py](tools/mcsema_disass/ida7/segment.py)
- [tools/mcsema_disass/ida7/table.py](tools/mcsema_disass/ida7/table.py)
- [tools/mcsema_disass/ida7/util.py](tools/mcsema_disass/ida7/util.py)
- [tools/mcsema_disass/ida7/x86_util.py](tools/mcsema_disass/ida7/x86_util.py)
- [tools/mcsema_lift/Lift.cpp](tools/mcsema_lift/Lift.cpp)
- [tools/setup.py](tools/setup.py)

</details>



This document describes McSema's core two-phase binary lifting architecture, which transforms native binary executables into LLVM bitcode through control flow recovery and instruction translation phases. For information about the runtime system and state management, see [Runtime System](#3.3). For details about the CFG data format and internal representations, see [Data Models and Representations](#3.2).

## Overview

McSema employs a two-phase approach to binary lifting that separates structural analysis from semantic translation. This design enables the use of mature commercial disassemblers for control flow recovery while leveraging remill's precise instruction semantics for LLVM IR generation.

```mermaid
graph TD
    subgraph "Phase 1: Control Flow Recovery"
        A[Native Binary] --> B[mcsema-disass]
        B --> C[External Disassembler]
        C --> D[CFG.proto File]
    end
    
    subgraph "Phase 2: Instruction Translation"
        D --> E[mcsema-lift]
        E --> F[remill Semantics]
        E --> G[anvill Functions]
        E --> H[LLVM Bitcode]
    end
    
    subgraph "External Tools"
        I[IDA Pro]
        J[Binary Ninja]
    end
    
    C -.-> I
    C -.-> J
    
    style A fill:#f9f9f9
    style D fill:#e8f4fd
    style H fill:#e8f5e8
```

**McSema Two-Phase Lifting Architecture**

Sources: [Overall McSema Architecture diagram from system analysis](#system-analysis), [mcsema/CFG/CFG.proto:17-32](), [tools/mcsema_lift/Lift.cpp:1-75]()

## Phase 1: Control Flow Recovery

The first phase extracts structural information from native binaries using external disassemblers to produce a machine-readable control flow graph representation.

### Input Processing

The control flow recovery phase begins with `mcsema-disass`, a Python frontend that coordinates with external disassemblers to analyze binary structure.

```mermaid
graph LR
    subgraph "Binary Formats"
        A[ELF]
        B[PE]
        C[Mach-O]
    end
    
    subgraph "mcsema-disass Frontend"
        D[Binary Analysis]
        E[Disassembler Integration]
    end
    
    subgraph "External Disassemblers"
        F[IDA Pro Backend]
        G[Binary Ninja Backend]
        H[DynInst Experimental]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    E --> G
    E --> H
    
    style D fill:#f9f9f9
    style F fill:#e8f4fd
    style G fill:#e8f4fd
```

**Control Flow Recovery Tool Chain**

The primary disassembly logic resides in `get_cfg.py`, which interfaces with IDA Pro to extract comprehensive program information including functions, basic blocks, instructions, cross-references, and exception handling metadata.

Sources: [tools/mcsema_disass/ida7/get_cfg.py:1-100](), [tools/mcsema_disass/ida7/util.py:1-50](), [tools/mcsema_disass/ida7/flow.py:1-50]()

### CFG Data Extraction

The disassembly process systematically extracts multiple types of program information:

| Information Type | IDA Module | CFG Proto Message |
|------------------|------------|-------------------|
| Functions | `get_cfg.py` | `Function` |
| Basic Blocks | `flow.py` | `Block` |
| Instructions | `get_cfg.py` | `Instruction` |
| Cross-References | `refs.py` | `CodeReference` |
| Data Segments | `segment.py` | `Segment` |
| Jump Tables | `table.py` | `Table` |
| Exception Handling | `exception.py` | `ExceptionFrame` |

Key extraction functions include:

- `recover_function()` - Analyzes function boundaries and calling conventions
- `recover_basic_blocks()` - Identifies basic block structure and successors  
- `recover_instruction_info()` - Extracts instruction operands and cross-references
- `recover_segment_cross_references()` - Identifies data-to-code and data-to-data references

Sources: [tools/mcsema_disass/ida7/get_cfg.py:100-500](), [tools/mcsema_disass/ida7/flow.py:1-200](), [tools/mcsema_disass/ida7/refs.py:1-300]()

### CFG Protocol Buffer Output

The control flow recovery phase produces a structured representation using Google Protocol Buffers defined in `CFG.proto`. This format captures:

```mermaid
graph TD
    subgraph "CFG Proto Structure"
        A[Module] --> B[Functions]
        A --> C[Segments]
        A --> D[ExternalFunctions]
        A --> E[ExternalVariables]
        
        B --> F[Blocks]
        F --> G[Instructions]
        G --> H[CodeReferences]
        
        C --> I[Variables]
        C --> J[CrossReferences]
    end
    
    subgraph "Reference Types"
        K[ImmediateOperand]
        L[MemoryOperand]
        M[ControlFlowOperand]
        N[OffsetTable]
    end
    
    H -.-> K
    H -.-> L
    H -.-> M
    H -.-> N
    
    style A fill:#f9f9f9
    style H fill:#e8f4fd
```

**CFG Protocol Buffer Data Model**

The `Module` message serves as the root container, organizing all program entities with their relationships and metadata preserved for the lifting phase.

Sources: [mcsema/CFG/CFG.proto:32-100](), [mcsema/CFG/CFG.proto:150-200](), [mcsema/CFG/CFG.proto:250-300]()

## Phase 2: Instruction Translation

The second phase transforms the structural CFG representation into executable LLVM bitcode using remill's instruction semantics and anvill's function analysis.

### CFG Parsing and Module Construction

The instruction translation phase begins by parsing the CFG protocol buffer and constructing an in-memory representation through `NativeModule`.

```mermaid
graph TD
    subgraph "CFG Loading"
        A[CFG.proto File] --> B[ReadProtoBuf]
        B --> C[NativeModule]
    end
    
    subgraph "Entity Construction"
        C --> D[NativeFunction]
        C --> E[NativeSegment]
        C --> F[NativeVariable]
        C --> G[NativeExternalFunction]
    end
    
    subgraph "Cross-Reference Resolution"
        H[NativeXref] --> I[ResolveReference]
        I --> J[Target Resolution]
    end
    
    D -.-> H
    E -.-> H
    F -.-> H
    
    style A fill:#f9f9f9
    style C fill:#e8f4fd
    style H fill:#e8f5e8
```

**CFG Parsing and Entity Construction**

The `ReadProtoBuf` function in `CFG.cpp` deserializes the protocol buffer and creates native object representations, resolving cross-references and building the internal module structure.

Sources: [mcsema/CFG/CFG.cpp:449-600](), [mcsema/CFG/CFG.cpp:138-220](), [mcsema/CFG/CFG.h:87-180]()

### Function Lifting Architecture

Function lifting transforms control flow graphs into LLVM functions through the `TranslationContext` and specialized lifters.

```mermaid
graph TD
    subgraph "Function Lifting Pipeline"
        A[NativeFunction] --> B[LiftFuncIntoModule]
        B --> C[TranslationContext]
        C --> D[InstructionLifter]
        C --> E[BasicBlock Creation]
    end
    
    subgraph "Instruction Processing"
        D --> F[remill::InstructionLifter]
        F --> G[Instruction Semantics]
        G --> H[LLVM IR Generation]
    end
    
    subgraph "Control Flow Handling"
        E --> I[Direct Jumps]
        E --> J[Indirect Jumps]
        E --> K[Function Calls]
        E --> L[Exception Handling]
    end
    
    style C fill:#f9f9f9
    style F fill:#e8f4fd
    style H fill:#e8f5e8
```

**Function Lifting Pipeline**

The `LiftFuncIntoModule` function coordinates the translation process, creating LLVM basic blocks and utilizing `InstructionLifter` to handle individual instruction semantics.

Sources: [mcsema/BC/Function.cpp:1000-1200](), [mcsema/BC/Function.cpp:1500-1700](), [mcsema/BC/Instruction.cpp:50-100]()

### Cross-Reference Resolution

Cross-reference handling bridges the gap between symbolic references in the CFG and concrete LLVM values.

```mermaid
graph LR
    subgraph "Cross-Reference Types"
        A[ImmediateOperand] --> D[LiftImmediateOperand]
        B[MemoryOperand] --> E[LiftAddressOperand]  
        C[ControlFlowOperand] --> F[Control Flow Handling]
    end
    
    subgraph "Target Resolution"
        D --> G[LiftXrefInCode]
        E --> H[LiftXrefInData]
        F --> I[Function Calls]
    end
    
    subgraph "LLVM Value Generation"
        G --> J[Constant Generation]
        H --> K[GEP Instructions]
        I --> L[Call Instructions]
    end
    
    style G fill:#f9f9f9
    style H fill:#e8f4fd
    style I fill:#e8f5e8
```

**Cross-Reference Resolution Pipeline**

The `InstructionLifter` class extends remill's base lifter to handle McSema-specific cross-reference resolution, ensuring that symbolic references are properly converted to LLVM values.

Sources: [mcsema/BC/Instruction.cpp:110-230](), [mcsema/BC/Util.cpp:64-120](), [mcsema/BC/Function.cpp:800-1000]()

### Data Segment Lifting

Data segment lifting translates binary data sections into LLVM global variables with proper initialization and cross-reference handling.

```mermaid
graph TD
    subgraph "Segment Processing"
        A[NativeSegment] --> B[GetSegmentType]
        B --> C[StructType Creation]
        C --> D[FillDataSegment]
    end
    
    subgraph "Data Handling"
        D --> E[Blob Data]
        D --> F[Cross-References]
        F --> G[LazyInitXRef]
        E --> H[ConstantDataArray]
    end
    
    subgraph "LLVM Global Creation"
        H --> I[GlobalVariable]
        G --> J[Constructor Functions]
        I --> K[Address Calculation]
    end
    
    style A fill:#f9f9f9
    style C fill:#e8f4fd
    style I fill:#e8f5e8
```

**Data Segment Lifting Process**

The segment lifting process creates structured LLVM types that preserve the original memory layout while enabling proper cross-reference resolution through lazy initialization mechanisms.

Sources: [mcsema/BC/Segment.cpp:100-300](), [mcsema/BC/Segment.cpp:334-500](), [mcsema/BC/Segment.cpp:600-800]()

## Integration with External Libraries

The lifting process integrates with multiple external libraries to provide comprehensive instruction semantics and function analysis capabilities.

```mermaid
graph TD
    subgraph "McSema Core"
        A[TranslationContext] --> B[InstructionLifter]
        A --> C[FunctionLifter]
    end
    
    subgraph "Remill Integration"
        B --> D[remill::InstructionLifter]
        D --> E[Instruction Semantics]
        E --> F[Architecture Models]
    end
    
    subgraph "Anvill Integration"
        C --> G[anvill::FunctionDecl]
        G --> H[Calling Conventions]
        H --> I[Parameter Analysis]
    end
    
    subgraph "LLVM Infrastructure"
        F --> J[LLVM IR]
        I --> K[Function Types]
        J --> L[Module Construction]
        K --> L
    end
    
    style A fill:#f9f9f9
    style E fill:#e8f4fd
    style L fill:#e8f5e8
```

**External Library Integration Architecture**

The integration architecture allows McSema to leverage remill's precise instruction semantics while using anvill for function-level analysis and type recovery.

Sources: [mcsema/BC/Function.cpp:50-100](), [mcsema/BC/Instruction.cpp:50-80](), [mcsema/CFG/CFG.cpp:293-435]()

## Phase Coordination and Tool Chain

The two-phase process is coordinated through the `mcsema-disass` and `mcsema-lift` command-line tools, which manage the pipeline from binary input to LLVM bitcode output.

```mermaid
graph LR
    subgraph "Command Line Interface"
        A[mcsema-disass] --> B[CFG Generation]
        C[mcsema-lift] --> D[LLVM Generation]
    end
    
    subgraph "Configuration Management"
        E[Architecture Selection] --> F[OS Configuration]
        F --> G[Lifting Options]
    end
    
    subgraph "Output Management"
        B --> H[CFG.proto]
        D --> I[Bitcode.bc]
        I --> J[Analysis Tools]
    end
    
    A -.-> E
    C -.-> G
    H --> C
    
    style A fill:#f9f9f9
    style C fill:#e8f4fd
    style I fill:#e8f5e8
```

**Tool Chain Coordination**

The command-line tools provide a unified interface to the two-phase process while supporting various configuration options for different architectures, operating systems, and lifting strategies.

Sources: [tools/mcsema_lift/Lift.cpp:561-650](), [tools/mcsema_disass/ida7/get_cfg.py:50-100](), [tools/setup.py:25-40]()

---

# Page: Data Models and Representations

# Data Models and Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [mcsema/CFG/CFG.proto](mcsema/CFG/CFG.proto)
- [tools/mcsema_disass/defs/linux.txt](tools/mcsema_disass/defs/linux.txt)
- [tools/mcsema_lift/Lift.cpp](tools/mcsema_lift/Lift.cpp)

</details>



This document describes the core data models and intermediate representations used throughout McSema's binary lifting process. It covers the CFG protobuf format used for serialized control flow graphs, the native C++ data structures used during processing, and the LLVM IR representations generated as output.

For information about the two-phase lifting process that operates on these data models, see [Two-Phase Lifting Process](#3.1). For details about the runtime system components, see [Runtime System](#3.3).

## CFG Protobuf Schema

McSema uses Protocol Buffers to serialize control flow graphs extracted from binary analysis tools. The schema defines the structure for representing disassembled binaries in a platform-independent format.

```mermaid
classDiagram
    class Module {
        +string name
        +repeated Function funcs
        +repeated ExternalFunction external_funcs
        +repeated ExternalVariable external_vars
        +repeated Segment segments
    }
    
    class Function {
        +int64 ea
        +repeated Block blocks
        +bool is_entrypoint
        +string name
        +repeated ExceptionFrame eh_frame
        +FunctionDecl decl
    }
    
    class Block {
        +int64 ea
        +repeated Instruction instructions
        +repeated int64 successor_eas
        +bool is_referenced_by_data
    }
    
    class Instruction {
        +int64 ea
        +repeated CodeReference xrefs
        +uint64 lp_ea
    }
    
    class CodeReference {
        +OperandType operand_type
        +int64 ea
        +int64 mask
    }
    
    class Segment {
        +int64 ea
        +string data
        +bool read_only
        +bool is_external
        +bool is_exported
        +repeated Variable vars
    }
    
    Module ||--o{ Function : contains
    Module ||--o{ Segment : contains
    Function ||--o{ Block : contains
    Block ||--o{ Instruction : contains
    Instruction ||--o{ CodeReference : contains
    Segment ||--o{ Variable : contains
```

The protobuf schema includes several key message types:

**Core Structural Elements:**
- `Module`: Top-level container representing the entire binary
- `Function`: Code functions with basic blocks and metadata
- `Block`: Basic blocks containing sequential instructions
- `Instruction`: Individual assembly instructions with cross-references

**Reference and Type System:**
- `CodeReference`: Cross-references between instructions and targets
- `ValueDecl`: Type and location information for function parameters/returns
- `FunctionDecl`: Complete function signatures with calling conventions

**Data Representation:**
- `Segment`: Data sections with variables and cross-references
- `Variable`: Named data entities within segments
- `ExternalFunction`/`ExternalVariable`: External symbol declarations

Sources: [mcsema/CFG/CFG.proto:1-220]()

## Native C++ Data Structures

The CFG protobuf data is deserialized into native C++ objects that provide efficient access during the lifting process. These structures mirror the protobuf schema but add runtime state and cross-reference resolution.

```mermaid
classDiagram
    class NativeModule {
        +unordered_map~uint64_t, NativeFunction*~ ea_to_func
        +unordered_map~uint64_t, NativeVariable*~ ea_to_var
        +unordered_map~uint64_t, NativeSegment*~ ea_to_seg
        +vector~unique_ptr~NativeFunction~~ functions
        +vector~unique_ptr~NativeSegment~~ segments
        +TryGetFunction(uint64_t ea)
        +TryGetVariable(uint64_t ea)
        +TryGetSegment(uint64_t ea)
    }
    
    class NativeObject {
        +NativeModule* module
        +NativeObject* forward
        +uint64_t ea
        +uint64_t padding
        +string name
        +string lifted_name
        +bool is_external
        +bool is_exported
        +bool is_thread_local
        +ForwardTo(NativeObject* dest)
        +Pointer() Constant*
        +Address() Constant*
    }
    
    class NativeFunction {
        +SmallVector~unique_ptr~NativeExceptionFrame~~ eh_frame
        +const anvill::FunctionDecl* decl
        +Function* function
        +Function* lifted_function
        +Function* callable_lifted_function
        +vector~const NativeBlock*~ blocks
        +IsNoReturn() bool
    }
    
    class NativeVariable {
        +const NativeSegment* segment
    }
    
    class NativeSegment {
        +map~uint64_t, Entry~ entries
        +uint64_t size
        +bool is_read_only
        +NativeExternalVariable* as_extern_var
    }
    
    class NativeXref {
        +uint64_t ea
        +uint64_t target_ea
        +const NativeSegment* segment
        +const NativeSegment* target_segment
        +const NativeFunction* func
        +const NativeVariable* var
        +FixupKind fixup_kind
        +uint64_t width
    }
    
    NativeObject <|-- NativeFunction
    NativeObject <|-- NativeVariable
    NativeObject <|-- NativeSegment
    NativeModule ||--o{ NativeFunction : contains
    NativeModule ||--o{ NativeVariable : contains
    NativeModule ||--o{ NativeSegment : contains
    NativeSegment ||--o{ NativeXref : contains
```

**Key Design Features:**

**Forwarding Pointers:** The `NativeObject::forward` mechanism handles duplicate resolution during CFG loading. When multiple protobuf entries refer to the same entity, one becomes canonical and others forward to it.

**Lazy Resolution:** Cross-references are resolved incrementally as `NativeXref` objects that can point to functions, variables, or memory locations. The resolution happens in multiple passes during CFG loading.

**LLVM Integration:** Each native object can generate corresponding LLVM constants through `Pointer()` and `Address()` methods, bridging the gap to LLVM IR generation.

Sources: [mcsema/CFG/CFG.h:87-332](), [mcsema/CFG/CFG.cpp:220-256]()

## LLVM IR Representations

The final output of McSema's lifting process consists of LLVM IR constructs that represent the original binary's behavior. The translation from native structures to LLVM IR happens through several specialized systems.

### Function Representations

```mermaid
graph TD
    A["NativeFunction"] --> B["llvm::Function (lifted_function)"]
    A --> C["llvm::Function (function - callback)"]
    A --> D["llvm::Function (callable_lifted_function)"]
    
    B --> E["Basic Blocks"]
    E --> F["Remill Instruction Semantics"]
    E --> G["State Management Code"]
    E --> H["Cross-reference Resolution"]
    
    C --> I["Native-to-Lifted Thunks"]
    C --> J["Argument Marshaling"]
    
    D --> K["Explicit Args Wrappers"]
    D --> L["ABI-Compliant Interface"]
    
    style B fill:#e1f5fe
    style C fill:#f3e5f5
    style D fill:#e8f5e8
```

Each `NativeFunction` can generate up to three different LLVM function representations:

**Lifted Function (`lifted_function`):** Contains the core lifted semantics using Remill's instruction lifting framework. These functions take a state pointer, memory pointer, and program counter as arguments.

**Callback Function (`function`):** Provides native-to-lifted transition points using inline assembly thunks. These handle the marshaling between native calling conventions and lifted function interfaces.

**Callable Lifted Function (`callable_lifted_function`):** Wraps lifted functions with explicit argument handling for integration with analysis tools or native compilation.

Sources: [mcsema/BC/Function.cpp:472-484](), [mcsema/BC/Callback.cpp:113-262]()

### Data Segment Representations

Data segments are represented as LLVM global variables with packed struct types that accommodate both raw data and cross-references.

```mermaid
graph LR
    A["NativeSegment"] --> B["llvm::StructType (packed)"]
    B --> C["Array Elements (raw data)"]
    B --> D["Pointer Elements (xrefs)"]
    
    A --> E["llvm::GlobalVariable"]
    E --> F["Constant Initializer"]
    F --> G["ConstantArray (bytes)"]
    F --> H["ConstantExpr (addresses)"]
    
    I["Lazy Initialization"] --> J["__mcsema_constructor"]
    J --> K["Runtime Xref Resolution"]
    
    style E fill:#fff3e0
    style J fill:#ffebee
```

The segment type construction algorithm creates packed structs where:
- Raw byte sequences become `ArrayType` elements
- Cross-references become pointer or integer elements of appropriate width
- External references use lazy initialization when `FLAGS_force_embed_data_refs` is false

Sources: [mcsema/BC/Segment.cpp:98-153](), [mcsema/BC/Segment.cpp:334-461]()

## Cross-Reference System

McSema's cross-reference system handles the complex relationships between code and data throughout the binary. Cross-references are represented at multiple levels with different semantics.

### Instruction-Level Cross-References

```mermaid
graph TD
    A["CodeReference (protobuf)"] --> B["NativeInstructionXref"]
    B --> C["InstructionLifter"]
    C --> D["LLVM Values"]
    
    E["OperandType"] --> F["ImmediateOperand"]
    E --> G["MemoryOperand"]
    E --> H["MemoryDisplacementOperand"]
    E --> I["ControlFlowOperand"]
    E --> J["OffsetTable"]
    
    F --> K["LiftImmediateOperand()"]
    G --> L["LiftAddressOperand()"]
    H --> L
    I --> M["Flow Target Resolution"]
    J --> N["Jump Table Handling"]
    
    style C fill:#e1f5fe
    style K fill:#e8f5e8
    style L fill:#e8f5e8
```

The instruction lifter resolves cross-references during semantic lifting:

**Immediate References:** Direct constant values that reference code or data addresses
**Memory References:** Absolute memory accesses to global data or code
**Displacement References:** Register-relative accesses with constant offsets
**Control Flow References:** Direct and indirect jumps, calls, and branches
**Offset Tables:** Jump table base addresses for switch statement implementations

Sources: [mcsema/BC/Instruction.cpp:110-230](), [mcsema/CFG/CFG.proto:52-79]()

### Data-Level Cross-References

Data segments contain `NativeXref` objects that represent pointers between data entities and to code.

```mermaid
graph TD
    A["DataReference (protobuf)"] --> B["NativeXref"]
    B --> C["Target Resolution"]
    C --> D["NativeFunction*"]
    C --> E["NativeVariable*"] 
    C --> F["NativeSegment offset"]
    
    G["Fixup Processing"] --> H["AbsoluteFixup"]
    G --> I["ThreadLocalOffsetFixup"]
    
    H --> J["Direct Pointer Values"]
    I --> K["TLS-relative Offsets"]
    
    L["Lazy Initialization"] --> M["__mcsema_constructor"]
    M --> N["Runtime Store Instructions"]
    
    style C fill:#fff3e0
    style M fill:#ffebee
```

Cross-reference resolution handles several fixup types:
- **Absolute Fixups:** Direct pointers to global addresses
- **Thread-Local Fixups:** Offsets relative to thread-local storage base
- **Lazy Initialization:** Runtime resolution for external and thread-local references

Sources: [mcsema/BC/Segment.cpp:271-332](), [mcsema/CFG/CFG.cpp:138-160]()

## Translation Context

The `TranslationContext` structure maintains state during the lifting of individual functions, providing the bridge between CFG data and LLVM IR generation.

```mermaid
graph TD
    A["TranslationContext"] --> B["CFG Context"]
    A --> C["LLVM Context"]
    A --> D["Remill Context"]
    
    B --> E["cfg_module: NativeModule*"]
    B --> F["cfg_func: NativeFunction*"]
    B --> G["cfg_block: NativeBlock*"]
    B --> H["cfg_inst: NativeInstruction*"]
    
    C --> I["lifted_func: llvm::Function*"]
    C --> J["state_ptr: llvm::Value*"]
    C --> K["ea_to_block: map"]
    
    D --> L["inst: remill::Instruction"]
    D --> M["delayed_inst: remill::Instruction"]
    D --> N["lifter: InstructionLifter*"]
    
    O["Exception Handling"] --> P["lp_to_block: map"]
    O --> Q["stack_ptr_var: llvm::Value*"]
    O --> R["frame_ptr_var: llvm::Value*"]
    
    style A fill:#e1f5fe
    style E fill:#f3e5f5
    style I fill:#e8f5e8
```

The translation context serves several critical functions:

**CFG Navigation:** Maintains pointers to current CFG entities being processed
**LLVM State:** Tracks the current LLVM function and basic block being generated  
**Instruction State:** Holds Remill instruction objects for semantic lifting
**Exception Support:** Manages landing pad creation and stack frame handling
**Cross-Reference Tracking:** Links CFG cross-references to LLVM values during lifting

Sources: [mcsema/BC/Function.cpp:116-149](), [mcsema/BC/Instruction.cpp:54-82]()

## Data Flow Through Representations

The complete McSema lifting process involves several transformation stages, each operating on different data representations.

### Overall Transformation Pipeline

```mermaid
graph TD
    A["Binary Analysis Tool<br/>(IDA Pro, Binary Ninja)"] --> B["CFG Protobuf<br/>(Module message)"]
    B --> C["ReadProtoBuf()"]
    C --> D["NativeModule<br/>(C++ objects)"]
    
    D --> E["LiftFunctions()"]
    D --> F["DefineDataSegments()"]
    
    E --> G["TranslationContext<br/>(per function)"]
    G --> H["InstructionLifter"]
    H --> I["LLVM Functions<br/>(lifted semantics)"]
    
    F --> J["Segment Type Generation"]
    J --> K["LLVM GlobalVariables<br/>(data segments)"]
    
    I --> L["Callback Generation"]
    L --> M["Native-to-Lifted Thunks"]
    
    I --> N["Optimization Passes"]
    K --> N
    M --> N
    N --> O["Final LLVM Module"]
    
    style B fill:#e1f5fe
    style D fill:#f3e5f5
    style I fill:#e8f5e8
    style K fill:#fff3e0
    style O fill:#ffebee
```

**Phase 1 - CFG Deserialization:**
1. Protobuf messages are parsed into native C++ objects
2. Cross-references are resolved and duplicate entities are merged
3. Function and variable type information is recovered from declarations

**Phase 2 - LLVM IR Generation:**
1. Each function is lifted using Remill's instruction semantics
2. Data segments are converted to LLVM global variables with appropriate types
3. Cross-references are resolved to LLVM constants or lazy initialization code

**Phase 3 - Integration and Optimization:**
1. Callback functions provide native-to-lifted transition points
2. Optimization passes remove unnecessary lifting artifacts
3. External functions and variables are properly declared

Sources: [mcsema/CFG/CFG.cpp:449-461](), [mcsema/BC/Lift.cpp:76-108](), [tools/mcsema_lift/Lift.cpp:561-665]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcsema/Arch/X86/Runtime/Runtime.cpp](mcsema/Arch/X86/Runtime/Runtime.cpp)
- [mcsema/Arch/X86/Runtime/print_ELF_32_linux.cpp](mcsema/Arch/X86/Runtime/print_ELF_32_linux.cpp)
- [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp](mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp)
- [mcsema/Arch/X86/Runtime/print_PE_32_windows.cpp](mcsema/Arch/X86/Runtime/print_PE_32_windows.cpp)
- [mcsema/Arch/X86/Runtime/print_PE_64_windows.cpp](mcsema/Arch/X86/Runtime/print_PE_64_windows.cpp)
- [mcsema/BC/Callback.h](mcsema/BC/Callback.h)
- [mcsema/BC/Legacy.cpp](mcsema/BC/Legacy.cpp)
- [tools/diff_traces.py](tools/diff_traces.py)
- [tools/regtrace/Trace.cpp](tools/regtrace/Trace.cpp)

</details>



The Runtime System provides the execution environment and state management infrastructure that enables lifted code to execute correctly while maintaining compatibility with native code. This system handles transitions between native and lifted execution contexts, manages processor state, and provides memory access intrinsics.

For information about the lifting process that produces code requiring this runtime support, see [Two-Phase Lifting Process](#3.1). For details about the data structures used to represent program state, see [Data Models and Representations](#3.2).

## State Management Architecture

The runtime system centers around the `State` structure from remill, which maintains a complete snapshot of processor state including general-purpose registers, flags, and extended registers. This state serves as the interface between native and lifted execution contexts.

```mermaid
graph TB
    subgraph "Thread-Local Storage"
        A["__mcsema_reg_state<br/>(State Structure)"]
        B["__mcsema_stack<br/>(1MB Lifted Stack)"]
        C["__mcsema_stack_args<br/>(Argument Buffer)"]
        D["__mcsema_stack_mark<br/>(Stack Markers)"]
    end
    
    subgraph "Native Context"
        E["Native Registers"]
        F["Native Stack"]
        G["Native Code"]
    end
    
    subgraph "Lifted Context"
        H["Lifted Registers"]
        I["Lifted Stack"]
        J["Lifted Code"]
    end
    
    A --> E
    A --> H
    B --> I
    C --> F
    D --> F
    
    G --> J
    J --> G
```

**State Management Components**

The runtime maintains several thread-local data structures that enable context switching between native and lifted execution:

| Component | Purpose | Size |
|-----------|---------|------|
| `__mcsema_reg_state` | Complete processor state snapshot | `sizeof(State)` |
| `__mcsema_stack` | Dedicated stack for lifted code | 1 MiB |
| `__mcsema_stack_args` | Buffer for stack-passed arguments | 256-264 bytes |
| `__mcsema_stack_mark` | Stack position markers for cleanup | 4-8 bytes |

Sources: [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp:148-164](), [mcsema/Arch/X86/Runtime/print_PE_32_windows.cpp:48-77]()

## Native/Lifted Code Transitions

The runtime system implements bidirectional transitions between native and lifted execution contexts through a set of assembly functions that marshal processor state and manage stack contexts.

```mermaid
graph LR
    subgraph "Native to Lifted Transitions"
        A["__mcsema_attach_call"] --> B["Save Native State"]
        B --> C["Switch to Lifted Stack"]
        C --> D["Jump to Lifted Code"]
    end
    
    subgraph "Lifted to Native Transitions"
        E["__mcsema_detach_ret"] --> F["Restore Native State"]
        F --> G["Switch to Native Stack"]
        G --> H["Return to Native Code"]
    end
    
    subgraph "Function Call Transitions"
        I["__remill_function_call"] --> J["Generic Native Call"]
        K["__mcsema_attach_ret"] --> L["Return from Native"]
    end
    
    D -.-> E
    H -.-> A
    J -.-> K
```

**Core Transition Functions**

The runtime implements several specialized transition functions for different calling scenarios:

- `__mcsema_attach_call`: Entry point from native code into lifted functions
- `__mcsema_detach_ret`: Exit point from lifted code back to native callers  
- `__remill_function_call`: Generic mechanism for lifted code to call native functions
- `__mcsema_attach_ret`: Re-entry point after native function calls return

These functions handle complex register marshaling, including preservation of calling convention requirements and proper flag handling through `PrintLoadFlags` and `PrintStoreFlags` helper functions.

Sources: [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp:175-312](), [mcsema/BC/Callback.h:28-37]()

## Memory and I/O Intrinsics

The runtime provides a comprehensive set of memory access functions that lifted code uses to interact with system memory. These intrinsics abstract away platform-specific memory access patterns while maintaining semantic equivalence with native instructions.

```mermaid
graph TB
    subgraph "Memory Access Layer"
        A["__remill_read_memory_8/16/32/64"]
        B["__remill_write_memory_8/16/32/64"]
        C["__remill_read_memory_f32/f64/f80"]
        D["__remill_write_memory_f32/f64/f80"]
    end
    
    subgraph "Atomic Operations"
        E["__remill_compare_exchange_memory_*"]
        F["__remill_fetch_and_add/sub/or/and/xor_*"]
        G["__remill_atomic_begin/end"]
    end
    
    subgraph "Memory Barriers"
        H["__remill_barrier_load_load"]
        I["__remill_barrier_load_store"]
        J["__remill_barrier_store_load"]
        K["__remill_barrier_store_store"]
    end
    
    subgraph "I/O Operations"
        L["__remill_read_io_port_8/16/32"]
        M["__remill_write_io_port_8/16/32"]
    end
    
    A --> |"Direct Memory Access"| N["System Memory"]
    B --> N
    C --> N
    D --> N
    E --> N
    F --> N
    L --> |"Port I/O"| O["Hardware Ports"]
    M --> O
```

**Special Instruction Handling**

The runtime includes `__remill_sync_hyper_call` for handling privileged or complex instructions that require special emulation:

- `kX86CPUID`: CPU identification instruction emulation
- `kX86ReadTSC`: Timestamp counter reading  
- `kX86ReadTSCP`: Timestamp counter with processor ID

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:88-128](), [mcsema/Arch/X86/Runtime/Runtime.cpp:179-242]()

## Platform-Specific Runtime Generation

The runtime system uses a code generation approach to create platform and architecture-specific assembly implementations. Each target platform has a dedicated C++ program that generates the appropriate assembly code.

```mermaid
graph TB
    subgraph "Code Generators"
        A["print_ELF_64_linux.cpp"]
        B["print_ELF_32_linux.cpp"] 
        C["print_PE_64_windows.cpp"]
        D["print_PE_32_windows.cpp"]
    end
    
    subgraph "Generated Runtime Files"
        E["runtime_64.S"]
        F["runtime_32.S"]
        G["runtime_64.asm"]
        H["runtime_32.asm"]
    end
    
    subgraph "Platform Features"
        I["Thread-Local Storage<br/>(TLS/TBSS)"]
        J["Calling Conventions<br/>(AMD64/CDECL/STDCALL)"]
        K["Register Layouts<br/>(x86/x86-64/AArch64)"]
        L["Stack Management<br/>(Platform ABI)"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    E --> I
    E --> J
    F --> I
    F --> J
    G --> I
    G --> J
    H --> I
    H --> J
    
    I --> K
    J --> L
```

**Platform-Specific Considerations**

Each platform generator handles unique requirements:

- **Linux ELF**: Uses `fs:` or `gs:` segment registers for TLS access, implements SYSV ABI
- **Windows PE**: Uses structured exception handling, implements Microsoft x64 calling convention
- **32-bit vs 64-bit**: Different register sets, stack alignment, and calling conventions

The generators use `__builtin_offsetof` to compute structure member offsets, ensuring binary compatibility with the remill `State` structure layout.

Sources: [mcsema/Arch/X86/Runtime/print_ELF_64_linux.cpp:139-155](), [mcsema/Arch/X86/Runtime/print_PE_32_windows.cpp:30-44]()

## Debugging and Tracing Support

The runtime system includes comprehensive debugging and tracing capabilities for validating lifted code execution and diagnosing issues.

```mermaid
graph LR
    subgraph "Tracing Infrastructure"
        A["__mcsema_reg_tracer"]
        B["PIN-based Tracer"]
        C["GDB Integration"]
    end
    
    subgraph "Debug Functions"
        D["__mcsema_debug_get_reg_state"]
        E["__mcsema_get_stack_pointer"]
        F["__mcsema_get_frame_pointer"]
    end
    
    subgraph "Trace Analysis"
        G["diff_traces.py"]
        H["Register State Diff"]
        I["Execution Comparison"]
    end
    
    A --> |"Runtime Tracing"| J["Execution Trace"]
    B --> |"Native Tracing"| K["Reference Trace"]
    D --> |"State Inspection"| C
    E --> C
    F --> C
    
    J --> G
    K --> G
    G --> H
    H --> I
```

**Tracing Capabilities**

The runtime provides multiple levels of execution tracing:

- `__mcsema_reg_tracer`: Built-in register state logging at each instruction
- PIN-based tracer: Independent native execution tracing for comparison
- Debug accessor functions: GDB-compatible state inspection during debugging

The tracing system outputs register states in a structured format that enables automated comparison between lifted and native execution traces.

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:130-152](), [tools/regtrace/Trace.cpp:80-108](), [tools/diff_traces.py:98-121]()

---

# Page: Tools and Components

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

# Page: mcsema-disass (Control Flow Recovery)

# mcsema-disass (Control Flow Recovery)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcsema/Arch/X86/Runtime/Registers.h](mcsema/Arch/X86/Runtime/Registers.h)
- [mcsema/CFG/CFG.proto](mcsema/CFG/CFG.proto)
- [tools/mcsema_disass/defs/linux.txt](tools/mcsema_disass/defs/linux.txt)
- [tools/mcsema_disass/ida7/arm_util.py](tools/mcsema_disass/ida7/arm_util.py)
- [tools/mcsema_disass/ida7/flow.py](tools/mcsema_disass/ida7/flow.py)
- [tools/mcsema_disass/ida7/get_cfg.py](tools/mcsema_disass/ida7/get_cfg.py)
- [tools/mcsema_disass/ida7/refs.py](tools/mcsema_disass/ida7/refs.py)
- [tools/mcsema_disass/ida7/segment.py](tools/mcsema_disass/ida7/segment.py)
- [tools/mcsema_disass/ida7/table.py](tools/mcsema_disass/ida7/table.py)
- [tools/mcsema_disass/ida7/util.py](tools/mcsema_disass/ida7/util.py)
- [tools/mcsema_disass/ida7/x86_util.py](tools/mcsema_disass/ida7/x86_util.py)
- [tools/setup.py](tools/setup.py)

</details>



## Purpose and Scope

The `mcsema-disass` tool performs the first phase of McSema's binary lifting process: control flow recovery. It analyzes native binaries (ELF, PE, Mach-O) using disassemblers like IDA Pro to extract structural information including functions, basic blocks, instructions, and cross-references. The tool outputs this information as a Control Flow Graph (CFG) in protobuf format, which serves as input to the instruction translation phase. For information about the instruction translation phase, see [mcsema-lift (Instruction Translation)](#4.2).

## Tool Architecture and Workflow

The `mcsema-disass` tool follows a plugin-based architecture that integrates with external disassemblers to perform comprehensive binary analysis.

### High-Level Workflow

```mermaid
graph TD
    A["Native Binary<br/>(ELF/PE/Mach-O)"] --> B["mcsema-disass"]
    B --> C["IDA Pro Integration<br/>get_cfg.py"]
    C --> D["Binary Analysis<br/>Functions, Blocks, Instructions"]
    D --> E["Cross-Reference Analysis<br/>Data/Code References"]
    E --> F["Jump Table Detection<br/>Switch Statement Recovery"]
    F --> G["External Symbol Resolution<br/>Library Function Mapping"]
    G --> H["CFG.proto Generation<br/>Structured Output"]
    H --> I["CFG File<br/>(.cfg)"]
    
    J["External Definitions<br/>linux.txt, windows.txt"] --> G
    K["Anvill Integration<br/>Function Specifications"] --> G
```

Sources: [tools/mcsema_disass/ida7/get_cfg.py:1-50](), [tools/setup.py:25-42]()

### Tool Entry Points

The tool provides multiple entry points through its setup configuration:

| Entry Point | Description |
|-------------|-------------|
| `mcsema-disass` | Main command-line interface |
| `mcsema-disass-3` | Python 3 specific version |
| `mcsema-disass-3.x` | Version-specific entry point |

Sources: [tools/setup.py:36-42]()

## IDA Pro Integration Architecture

The core analysis functionality is implemented through IDA Pro scripting, with the main orchestration handled by `get_cfg.py`.

### Analysis Component Structure

```mermaid
graph TB
    subgraph "Main Orchestration"
        A["get_cfg.py<br/>Main Analysis Controller"]
    end
    
    subgraph "Segment Analysis"
        B["segment.py<br/>Memory Segment Processing"]
        C["find_missing_strings_in_segment()"]
        D["find_missing_xrefs_in_segment()"]
    end
    
    subgraph "Control Flow Analysis"
        E["flow.py<br/>Function and Block Analysis"]
        F["analyse_subroutine()"]
        G["analyse_block()"]
        H["get_static_successors()"]
    end
    
    subgraph "Reference Analysis"
        I["refs.py<br/>Cross-Reference Detection"]
        J["get_instruction_references()"]
        K["Reference.IMMEDIATE/DISPLACEMENT/MEMORY/CODE"]
    end
    
    subgraph "Jump Table Detection"
        L["table.py<br/>Switch Statement Analysis"]
        M["JumpTableBuilder"]
        N["get_jump_table()"]
    end
    
    subgraph "Architecture Support"
        O["util.py<br/>Common Utilities"]
        P["x86_util.py<br/>x86 Specifics"]
        Q["arm_util.py<br/>ARM Specifics"]
    end
    
    A --> B
    A --> E
    A --> I
    A --> L
    B --> O
    E --> O
    I --> O
    L --> O
    O --> P
    O --> Q
```

Sources: [tools/mcsema_disass/ida7/get_cfg.py:32-44](), [tools/mcsema_disass/ida7/segment.py:1-20](), [tools/mcsema_disass/ida7/flow.py:1-20]()

### Key Analysis Functions

The main analysis orchestration is handled by several key functions in `get_cfg.py`:

- `recover_function()` - Analyzes individual functions and their basic blocks
- `recover_basic_block()` - Extracts instructions and successors for blocks  
- `recover_instruction()` - Processes individual instructions and references
- `recover_external_functions()` - Handles external library function mapping
- `recover_globals()` - Processes global variables and data segments

Sources: [tools/mcsema_disass/ida7/get_cfg.py:792-850]()

## CFG Data Model and Protobuf Format

The tool outputs analysis results in a structured protobuf format defined in `CFG.proto`.

### Core CFG Structure

```mermaid
graph TD
    A["Module<br/>Root Container"] --> B["Function[]<br/>Internal Functions"]
    A --> C["Segment[]<br/>Memory Segments"]
    A --> D["ExternalFunction[]<br/>Library Functions"]
    A --> E["ExternalVariable[]<br/>Library Variables"]
    A --> F["GlobalVariable[]<br/>Program Variables"]
    
    B --> G["Block[]<br/>Basic Blocks"]
    G --> H["Instruction[]<br/>Individual Instructions"]
    H --> I["CodeReference[]<br/>Cross-References"]
    
    C --> J["DataReference[]<br/>Data Cross-References"]
    C --> K["Variable[]<br/>Named Variables"]
    
    D --> L["FunctionDecl<br/>Calling Convention"]
    L --> M["ValueDecl[]<br/>Parameters/Returns"]
```

Sources: [mcsema/CFG/CFG.proto:300-319]()

### Reference Types and Operands

The CFG format captures detailed cross-reference information through the `CodeReference` message:

| Operand Type | Description | Example |
|--------------|-------------|---------|
| `ImmediateOperand` | Direct immediate values | `mov $0x617400,%r8d` |
| `MemoryOperand` | Absolute/PC-relative access | `movzwl 0x2151b9(%rip),%edx` |
| `MemoryDisplacementOperand` | Indexed memory access | `jmpq *0x413d20(,%rcx,8)` |
| `ControlFlowOperand` | Function call targets | `callq 406000 <__sprintf_chk@plt>` |
| `OffsetTable` | Jump table references | Switch statement tables |

Sources: [mcsema/CFG/CFG.proto:52-71]()

## Binary Analysis Components

### Segment Processing

The segment analysis component handles memory layout and cross-reference discovery:

```mermaid
graph LR
    A["Binary Segments"] --> B["segment.py"]
    B --> C["String Discovery<br/>find_missing_strings_in_segment()"]
    B --> D["Cross-Reference Discovery<br/>find_missing_xrefs_in_segment()"]
    B --> E["Code Segment Analysis<br/>find_missing_xrefs_in_code_segment()"]
    
    C --> F["String Variables"]
    D --> G["Data References"]
    E --> H["Code References"]
    
    F --> I["CFG Variables"]
    G --> I
    H --> I
```

The segment processor identifies different segment types and applies appropriate analysis:

- **Code segments**: Instruction decoding and jump table detection
- **Data segments**: String discovery and cross-reference identification  
- **Read-only segments**: Constant data and string literal processing

Sources: [tools/mcsema_disass/ida7/segment.py:406-449]()

### Flow Analysis

Control flow analysis identifies function boundaries and basic block structure:

- `find_default_block_heads()` - Discovers initial block entry points using IDA's analysis
- `analyse_subroutine()` - Performs iterative block discovery within functions
- `get_static_successors()` - Determines basic block successor relationships

Sources: [tools/mcsema_disass/ida7/flow.py:256-318]()

### Jump Table Detection

The jump table detection system handles complex control flow patterns:

```mermaid
graph TD
    A["Indirect Jump Instruction"] --> B["JumpTableBuilder"]
    B --> C["IDA Switch Info<br/>get_ida_jump_table_reader()"]
    B --> D["Manual Detection<br/>try_get_simple_jump_table_reader()"]
    
    C --> E["Table Entry Validation"]
    D --> E
    E --> F["Entry Count Determination<br/>get_num_jump_table_entries()"]
    F --> G["JumpTable Object"]
    G --> H["CFG OffsetTable References"]
```

The system supports multiple jump table formats:
- **Absolute address tables**: Direct function pointers
- **Offset-based tables**: Base address + offset calculations  
- **Mixed formats**: Architecture-specific variations

Sources: [tools/mcsema_disass/ida7/table.py:25-67]()

## External Function Handling

The tool manages external library function integration through definition files and runtime detection.

### Definition File Format

External functions are defined in OS-specific files like `linux.txt`:

```
function_name argument_count calling_convention return_type [signature]
DATA: variable_name size_in_bytes
```

Example entries:
- `printf 16 C N` - Variable argument function, caller cleanup, no return
- `DATA: stderr PTR` - Pointer-sized external variable

Sources: [tools/mcsema_disass/defs/linux.txt:1-50]()

### External Symbol Resolution

```mermaid
graph TD
    A["Binary External References"] --> B["get_true_external_name()"]
    B --> C["Symbol Name Normalization<br/>Strip @@GLIBC_ suffixes"]
    C --> D["Definition Lookup<br/>EMAP/EMAP_DATA"]
    D --> E["Thunk Detection<br/>try_get_thunk_name()"]
    E --> F["External Function/Variable<br/>CFG Generation"]
    
    G["Definition Files<br/>linux.txt, windows.txt"] --> D
    H["Anvill Specifications"] --> F
```

The resolution process handles:
- **Symbol name mangling**: Strips version suffixes and decorations
- **Thunk detection**: Identifies PLT entries and GOT indirections
- **Weak symbols**: Handles optional external dependencies
- **Calling conventions**: Maps to CFG calling convention enums

Sources: [tools/mcsema_disass/ida7/get_cfg.py:156-196](), [tools/mcsema_disass/ida7/get_cfg.py:219-306]()

## Output Format and Integration

The tool produces a binary protobuf file (`.cfg`) containing the complete control flow graph. This file serves as the interface between the control flow recovery phase and the instruction translation phase performed by `mcsema-lift`.

### CFG File Contents

The output CFG contains:
- **Complete function definitions** with basic blocks and instructions
- **Cross-reference mappings** for all code and data references  
- **External symbol specifications** with calling conventions
- **Memory segment layout** with embedded data and variables
- **Exception handling information** (when enabled)

Sources: [mcsema/CFG/CFG.proto:300-319]()

The structured nature of this output enables the instruction translation phase to accurately recreate the program's control flow and data access patterns in LLVM bitcode while maintaining semantic equivalence with the original binary.

---

# Page: mcsema-lift (Instruction Translation)

# mcsema-lift (Instruction Translation)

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
- [tools/mcsema_lift/Lift.cpp](tools/mcsema_lift/Lift.cpp)

</details>



This document covers the `mcsema-lift` tool, which performs the second phase of McSema's binary lifting process: translating native machine instructions into LLVM bitcode. For information about the first phase (control flow recovery), see [mcsema-disass (Control Flow Recovery)](#4.1). For overall architecture details, see [Two-Phase Lifting Process](#3.1).

## Purpose and Scope

`mcsema-lift` transforms a Control Flow Graph (CFG) protobuf file produced by `mcsema-disass` into LLVM bitcode that semantically preserves the behavior of the original binary. The tool handles instruction-level translation, cross-reference resolution, data segment lifting, and integration with external libraries through the Remill instruction semantics framework and Anvill function recovery system.

## Tool Architecture and Data Flow

The lifting process follows a structured pipeline that transforms CFG protobuf data through several intermediate representations before producing optimized LLVM bitcode.

### High-Level Data Flow

```mermaid
graph TD
    A["CFG Protobuf File"] --> B["ReadProtoBuf()"]
    B --> C["NativeModule"]
    C --> D["LiftCodeIntoModule()"]
    D --> E["DeclareLiftedFunctions()"]
    E --> F["DefineLiftedFunctions()"]
    F --> G["OptimizeModule()"]
    G --> H["DefineDataSegments()"]
    H --> I["CleanUpModule()"]
    I --> J["ExportFunctions()"]
    J --> K["LLVM Bitcode Module"]
    
    L["ABI Libraries"] --> D
    M["Remill Semantics"] --> F
    N["Anvill Function Decls"] --> E
```

Sources: [tools/mcsema_lift/Lift.cpp:561-647](), [mcsema/BC/Lift.cpp:216-260](), [mcsema/CFG/CFG.cpp:449-461]()

### Core Data Structures

The lifting process operates on several key data structures that represent different aspects of the native binary:

```mermaid
graph TB
    A["NativeModule"] --> B["NativeFunction"]
    A --> C["NativeSegment"] 
    A --> D["NativeVariable"]
    A --> E["NativeExternalFunction"]
    A --> F["NativeExternalVariable"]
    
    B --> G["NativeBlock"]
    G --> H["NativeInstruction"]
    H --> I["NativeInstructionXref"]
    
    C --> J["NativeXref"]
    C --> K["NativeBlob"]
    
    L["TranslationContext"] --> B
    L --> G
    L --> H
    L --> M["InstructionLifter"]
```

Sources: [mcsema/CFG/CFG.h:41-324](), [mcsema/BC/Lift.h:47-70]()

## Main Entry Point and Configuration

The `mcsema-lift` tool entry point handles command-line argument processing and orchestrates the entire lifting pipeline.

### Command Line Interface

| Flag | Purpose |
|------|---------|
| `--cfg` | Path to input CFG protobuf file |
| `--output` | Output LLVM bitcode file path |
| `--arch` | Target architecture (x86, amd64, aarch64) |
| `--os` | Target operating system (linux, windows, macos) |
| `--abi_libraries` | External function/variable type information |
| `--explicit_args` | Generate explicit argument passing functions |
| `--legacy_mode` | Compatibility with original McSema |

Sources: [tools/mcsema_lift/Lift.cpp:57-82]()

### Initialization Sequence

```mermaid
graph TD
    A["main()"] --> B["SetVersion()"]
    B --> C["InitArch()"]
    C --> D["InitBaselineDecls()"]
    D --> E["ABILibsLoader::Load()"]
    E --> F["ReadProtoBuf()"]
    F --> G["LiftCodeIntoModule()"]
    G --> H["StoreModuleToFile()"]
```

Sources: [tools/mcsema_lift/Lift.cpp:561-647](), [mcsema/Arch/Arch.cpp:54-72]()

## CFG Protobuf Processing

The tool begins by deserializing the CFG protobuf file into an in-memory `NativeModule` representation that can be efficiently processed during lifting.

### Protobuf to Native Module Conversion

```mermaid
graph LR
    A["Module Protobuf"] --> B["ReadProtoBuf()"]
    B --> C["NativeModule::ea_to_func"]
    B --> D["NativeModule::ea_to_var"] 
    B --> E["NativeModule::segments"]
    B --> F["NativeModule::exported_vars"]
    
    G["Function Protobuf"] --> H["NativeFunction"]
    I["Variable Protobuf"] --> J["NativeVariable"]
    K["Segment Protobuf"] --> L["NativeSegment"]
    
    H --> C
    J --> D
    L --> E
```

The conversion process handles deduplication, cross-reference resolution, and type information recovery from both the CFG data and existing LLVM module functions.

Sources: [mcsema/CFG/CFG.cpp:449-1475]()

## Instruction Translation Pipeline

The core lifting process transforms native instructions into LLVM IR through a multi-phase pipeline that preserves semantic behavior while enabling optimization.

### Function Lifting Phases

```mermaid
graph TD
    A["DeclareLiftedFunctions()"] --> B["DefineLiftedFunctions()"]
    B --> C["OptimizeModule()"]
    
    B1["Create Function Declarations"] --> B2["Set Function Attributes"]
    B2 --> B3["Handle Exception Frames"]
    A --> B1
    
    C1["LiftFuncIntoModule()"] --> C2["Process Basic Blocks"]
    C2 --> C3["Lift Instructions"]
    C3 --> C4["Handle Control Flow"]
    B --> C1
    
    D1["Replace Memory Intrinsics"] --> D2["Optimize IR"]
    D2 --> D3["Remove Dead Code"]
    C --> D1
```

Sources: [mcsema/BC/Function.cpp:1438-1580](), [mcsema/BC/Lift.cpp:216-260]()

### Instruction Lifting Context

Each instruction is lifted within a `TranslationContext` that maintains state and provides access to cross-reference information:

```mermaid
graph TB
    A["TranslationContext"] --> B["lifter: InstructionLifter"]
    A --> C["cfg_module: NativeModule"]
    A --> D["cfg_func: NativeFunction"]
    A --> E["cfg_block: NativeBlock"]
    A --> F["cfg_inst: NativeInstruction"]
    A --> G["ea_to_block: BasicBlock map"]
    A --> H["inst: remill::Instruction"]
    
    B --> I["LiftIntoBlock()"]
    F --> J["mem/imm/disp xrefs"]
    I --> K["Remill Semantics"]
    J --> L["Cross-reference Resolution"]
```

Sources: [mcsema/BC/Lift.h:47-70](), [mcsema/BC/Instruction.cpp:54-108]()

## Cross-Reference Resolution

Cross-references connect instructions to functions, variables, and data segments. The `InstructionLifter` resolves these during instruction translation.

### Cross-Reference Types and Handling

| Xref Type | Source | Resolution Method |
|-----------|--------|-------------------|
| `mem` | Memory operand | `GetAddress()` → `LiftXrefInCode()` |
| `imm` | Immediate operand | Direct constant replacement |
| `disp` | Displacement operand | Added to computed address |
| `flow` | Control flow target | Function/block address lookup |

```mermaid
graph TD
    A["NativeInstructionXref"] --> B["target_ea"]
    A --> C["mask"]
    
    D["InstructionLifter"] --> E["GetAddress()"]
    E --> F["LiftXrefInCode()"]
    F --> G["ConstantExpr::getAdd()"]
    
    H["LiftImmediateOperand()"] --> I["Check imm_ref"]
    I --> J["Apply to operand"]
    
    K["LiftAddressOperand()"] --> L["Check mem_ref/disp_ref"]
    L --> M["Resolve dynamic addressing"]
```

Sources: [mcsema/BC/Instruction.cpp:110-230](), [mcsema/BC/Util.cpp:65-68]()

## Integration with Remill and Anvill

`mcsema-lift` leverages two key external libraries for instruction semantics and function type information.

### Remill Integration

```mermaid
graph TD
    A["remill::InstructionLifter"] --> B["InstructionLifter"]
    B --> C["LiftIntoBlock()"]
    C --> D["remill::Arch"]
    D --> E["Instruction Semantics"]
    
    F["remill::IntrinsicTable"] --> G["Memory Operations"]
    G --> H["__remill_read_memory_*"]
    G --> I["__remill_write_memory_*"]
    
    J["State Structure"] --> K["Register Emulation"]
    K --> L["Program Counter"]
    K --> M["Flags/Condition Codes"]
```

Sources: [mcsema/BC/Instruction.cpp:54-57](), [mcsema/BC/Function.cpp:45-56]()

### Anvill Integration

```mermaid
graph TD
    A["anvill::FunctionDecl"] --> B["Function Type Recovery"]
    B --> C["Parameter Types"]
    B --> D["Return Types"]
    B --> E["Calling Convention"]
    
    F["CFG FunctionDecl"] --> G["RecoverFunctionDecl()"]
    G --> H["Parameter Mapping"]
    H --> I["Register Allocation"]
    H --> J["Stack Arguments"]
    
    K["LLVM Function"] --> L["anvill::FunctionDecl::Create()"]
    L --> M["Type Inference"]
```

Sources: [mcsema/CFG/CFG.cpp:293-435](), [mcsema/BC/Callback.cpp:571-604]()

## Data Segment and Variable Lifting

Beyond code, `mcsema-lift` also processes data segments and global variables, handling cross-references and initialization.

### Segment Processing Pipeline

```mermaid
graph TD
    A["NativeSegment"] --> B["GetSegmentType()"]
    B --> C["llvm::StructType"]
    C --> D["FillDataSegment()"]
    
    E["Blob Entries"] --> F["ConstantDataArray"]
    G["Xref Entries"] --> H["Cross-reference Resolution"]
    H --> I["LazyInitXRef()"]
    
    D --> J["llvm::GlobalVariable"]
    J --> K["Section Placement"]
    K --> L["Linkage Configuration"]
```

Sources: [mcsema/BC/Segment.cpp:101-153](), [mcsema/BC/Segment.cpp:335-462]()

## Output Generation and Optimization

The final phase produces optimized LLVM bitcode suitable for analysis, compilation, or further transformation.

### Optimization and Cleanup Pipeline

```mermaid
graph TD
    A["OptimizeModule()"] --> B["Remove Undef Intrinsics"]
    B --> C["Replace Memory Intrinsics"]
    C --> D["Dead Code Elimination"]
    D --> E["Function Inlining"]
    
    F["CleanUpModule()"] --> G["Lower Memory Operations"]
    G --> H["Remove Remill Artifacts"]
    H --> I["Finalize Linkage"]
    
    J["ExportFunctions()"] --> K["Set External Linkage"]
    K --> L["Update Visibility"]
    L --> M["Remove Unused Functions"]
```

Sources: [mcsema/BC/Optimize.cpp:126-142](), [mcsema/BC/Lift.cpp:216-260]()

The resulting LLVM bitcode preserves the semantic behavior of the original binary while providing a platform for advanced analysis, symbolic execution, and recompilation workflows.

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.gitignore](.gitignore)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This page documents McSema's integrations with external tools, build systems, and deployment infrastructure. It covers containerization with Docker, continuous integration pipelines, dependency management, and integrations with analysis tools. For information about the core disassembly tools like `mcsema-disass`, see [mcsema-disass (Control Flow Recovery)](#4.1). For build system configuration details, see [Build System](#5.1).

## Docker Containerization

McSema provides comprehensive Docker integration for reproducible builds and deployments across different environments. The containerization system supports multiple LLVM versions, Ubuntu distributions, and architectures.

### Docker Architecture

**Docker Build System Architecture**
```mermaid
graph TB
    subgraph "Base Images"
        A["ubuntu:18.04/20.04<br/>BUILD_BASE"]
        B["trailofbits/cxx-common-vcpkg-builder<br/>Build Dependencies"]
    end
    
    subgraph "Build Stages"
        C["base<br/>Runtime Dependencies"]
        D["deps<br/>Build Dependencies + Tools"]
        E["build<br/>McSema Compilation"]
        F["dist<br/>Final Distribution"]
    end
    
    subgraph "External Dependencies"
        G["remill<br/>release_710013a"]
        H["anvill<br/>release_bc3183b"]
        I["vcpkg<br/>Package Manager"]
    end
    
    subgraph "Docker Commands"
        J["docker build<br/>Multi-stage Build"]
        K["docker run --rm -it<br/>mcsema-lift"]
        L["docker run --entrypoint=mcsema-disass<br/>Disassembler"]
    end
    
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    
    G --> D
    H --> D
    I --> D
    
    J --> F
    F --> K
    F --> L
```

The Docker system uses a multi-stage build process defined in [Dockerfile:1-105](). The build process includes:

- **Base Stage**: Installs runtime dependencies like Python3 and core libraries
- **Deps Stage**: Builds remill and anvill dependencies with specific commit versions
- **Build Stage**: Compiles McSema with all dependencies
- **Dist Stage**: Creates the final lightweight distribution image

### Docker Entrypoint System

**Docker Entrypoint Version Selection**
```mermaid
graph LR
    subgraph "Entrypoint Logic"
        A["docker-lifter-entrypoint.sh"]
        B["LLVM_VERSION Environment Variable"]
        C["Version Mapping Logic"]
        D["mcsema-lift-X.Y Execution"]
    end
    
    subgraph "Supported Versions"
        E["llvm9 → mcsema-lift-9.0"]
        F["llvm10 → mcsema-lift-10.0"]
        G["llvm11 → mcsema-lift-11.0"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

The entrypoint script [scripts/docker-lifter-entrypoint.sh:1-69]() handles LLVM version detection and automatically selects the appropriate `mcsema-lift` binary version based on the container's `LLVM_VERSION` environment variable.

**Sources**: [Dockerfile:1-105](), [scripts/docker-lifter-entrypoint.sh:1-69]()

## CI/CD Pipeline Integration

McSema uses GitHub Actions for continuous integration across multiple platforms and LLVM versions. The pipeline validates builds on Ubuntu 18.04/20.04 and macOS with LLVM versions 9, 10, and 11.

### GitHub Actions Workflow

**CI/CD Pipeline Architecture**
```mermaid
graph TB
    subgraph "Trigger Events"
        A["Push to master"]
        B["Pull Request"]
        C["Daily Cron Job<br/>0 6 * * *"]
    end
    
    subgraph "Build Matrix"
        D["Linux Jobs<br/>ubuntu-20.04 container"]
        E["macOS Jobs<br/>macos-10.15"]
        F["LLVM Versions<br/>9, 10, 11"]
        G["Ubuntu Versions<br/>18.04, 20.04"]
    end
    
    subgraph "Build Steps"
        H["Checkout Code<br/>actions/checkout@v2"]
        I["Build remill<br/>release_710013a"]
        J["Build anvill<br/>release_bc3183b"]
        K["Build mcsema<br/>cmake --build"]
        L["Smoke Tests<br/>mcsema-lift --version"]
    end
    
    A --> D
    B --> D
    C --> D
    A --> E
    B --> E
    C --> E
    
    D --> F
    D --> G
    E --> F
    
    H --> I
    I --> J
    J --> K
    K --> L
```

The CI configuration in [.github/workflows/vcpkg_ci.yml:1-119]() defines a comprehensive test matrix that builds McSema against multiple configurations and runs smoke tests to validate functionality.

### Container-based CI Environment

The Linux CI jobs use the `ghcr.io/lifting-bits/cxx-common/vcpkg-builder` container image with GitHub Container Registry authentication. This ensures consistent build environments and proper dependency management through vcpkg.

**Sources**: [.github/workflows/vcpkg_ci.yml:1-119]()

## Build System Integrations

McSema integrates with several build systems and package managers to handle complex dependency chains and cross-platform compilation requirements.

### vcpkg Integration

**vcpkg Dependency Management**
```mermaid
graph LR
    subgraph "vcpkg Configuration"
        A["cmake/vcpkg_helper.cmake"]
        B["VCPKG_ROOT Detection"]
        C["Triplet Selection Logic"]
        D["CMAKE_TOOLCHAIN_FILE"]
    end
    
    subgraph "Supported Triplets"
        E["x64-linux-rel"]
        F["x64-osx-rel"]
        G["x64-windows-static-md-rel"]
        H["arm64-linux-rel"]
    end
    
    subgraph "Dependencies"
        I["remill"]
        J["anvill"]
        K["protobuf"]
        L["LLVM"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
    C --> H
    
    D --> I
    D --> J
    D --> K
    D --> L
```

The vcpkg helper system in [cmake/vcpkg_helper.cmake:1-58]() automatically detects system architecture and selects appropriate release-optimized library triplets. It supports the `USE_SYSTEM_DEPENDENCIES` option for environments that prefer system-installed packages over vcpkg.

### ccache Integration

McSema includes ccache integration for build acceleration through [cmake/ccache.cmake:1-40](). The system automatically detects ccache availability and configures compiler launchers to use it when available, significantly reducing rebuild times during development.

**Sources**: [cmake/vcpkg_helper.cmake:1-58](), [cmake/ccache.cmake:1-40](), [CMakeLists.txt:20-34]()

## Disassembler Integrations

McSema supports multiple disassembler backends for control flow recovery, with IDA Pro as the primary supported frontend and experimental support for other disassemblers.

### IDA Pro Integration

**IDA Pro Frontend Architecture**
```mermaid
graph TB
    subgraph "Python Frontend"
        A["tools/mcsema_disass/__main__.py"]
        B["tools/mcsema_disass/ida7/"]
        C["CFG_pb2.py<br/>Protobuf Bindings"]
    end
    
    subgraph "IDA Pro Components"
        D["ida7/disass.py<br/>Main Disassembly Logic"]
        E["ida7/flow.py<br/>Control Flow Analysis"]
        F["ida7/segment.py<br/>Segment Processing"]
        G["ida7/table.py<br/>Jump Table Recovery"]
    end
    
    subgraph "Output Format"
        H["CFG.proto<br/>Control Flow Graph"]
        I["Binary Metadata"]
        J["Cross-references"]
    end
    
    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    D --> G
    
    D --> H
    E --> H
    F --> I
    G --> J
```

The IDA Pro integration consists of Python modules in [tools/mcsema_disass/ida7/:160-172]() that interface with IDA Pro's API to extract control flow information and generate CFG protobuf files.

### Experimental DynInst Support

McSema includes experimental support for DynInst as an alternative disassembler backend. This integration is controlled by the `BUILD_MCSEMA_DYNINST_DISASS` CMake option in [CMakeLists.txt:253-257]() and provides an example of how to implement third-party disassembler frontends.

**Sources**: [CMakeLists.txt:156-173](), [CMakeLists.txt:253-257](), [README.md:84-389]()

## LLVM Toolchain Integration

McSema deeply integrates with the LLVM toolchain for bitcode generation, optimization, and recompilation capabilities.

### LLVM Version Management

**LLVM Multi-Version Support**
```mermaid
graph TB
    subgraph "Version Detection"
        A["remill LLVM_VERSION"]
        B["MCSEMA_LIFT Binary Naming"]
        C["Runtime Library Versioning"]
    end
    
    subgraph "Supported Versions"
        D["LLVM 9"]
        E["LLVM 10"]  
        F["LLVM 11"]
    end
    
    subgraph "Generated Binaries"
        G["mcsema-lift-9.0"]
        H["mcsema-lift-10.0"]
        I["mcsema-lift-11.0"]
    end
    
    subgraph "Runtime Libraries"
        J["mcsema_rt64-9.0"]
        K["mcsema_rt64-10.0"]
        L["mcsema_rt64-11.0"]
    end
    
    A --> B
    B --> C
    D --> G
    E --> H
    F --> I
    
    D --> J
    E --> K
    F --> L
```

The LLVM integration allows multiple versions to coexist, with versioned binaries and runtime libraries. The version is determined from remill's LLVM configuration and used throughout the build system in [CMakeLists.txt:106-107]().

### Runtime Generation Integration

McSema generates architecture-specific runtime libraries through C++ programs that output assembly code. The process integrates with LLVM's clang compiler for cross-platform runtime generation in [mcsema/Arch/X86/Runtime/CMakeLists.txt:1-173]().

**Sources**: [CMakeLists.txt:106-107](), [mcsema/Arch/X86/Runtime/CMakeLists.txt:99-125](), [README.md:240-249]()

## Analysis Tool Integrations

McSema provides integration examples and infrastructure for connecting with various analysis tools, particularly symbolic execution engines and fuzzers.

### KLEE Integration Example

**KLEE Build and Integration Pipeline**
```mermaid
graph TB
    subgraph "KLEE Dependencies"
        A["cxx-common vcpkg Libraries"]
        B["klee-uclibc Runtime"]
        C["Z3 Solver Backend"]
        D["Google Test Framework"]
    end
    
    subgraph "Build Process"
        E["examples/Maze/scripts/build_klee.sh"]
        F["LLVM Version Selection"]
        G["Cross-compilation Setup"]
        H["System Dependencies"]
    end
    
    subgraph "KLEE Configuration"
        I["CMAKE Configuration"]
        J["ENABLE_POSIX_RUNTIME=ON"]
        K["ENABLE_SOLVER_Z3=ON"]
        L["Symbolic Execution Ready"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    F --> I
    G --> J
    H --> K
    I --> L
    J --> L
    K --> L
```

The KLEE integration script in [examples/Maze/scripts/build_klee.sh:1-267]() demonstrates how to build and configure KLEE for use with McSema-lifted bitcode. It handles dependency management, cross-compilation setup, and KLEE configuration for symbolic execution workflows.

### ABI Library Generation

McSema includes automated ABI library generation that integrates with clang's Python bindings for parsing system headers and generating wrapper libraries. The system in [mcsema/OS/Linux/generate_abi_wrapper.py:1-277]() uses clang's AST to extract function signatures and generate appropriate wrapper code.

**ABI Generation Integration**
```mermaid
graph LR
    subgraph "Input Processing"
        A["System Headers<br/>ABI_libc.pph"]
        B["clang Python Bindings"]
        C["AST Parsing"]
    end
    
    subgraph "Code Generation"
        D["Function Signature Extraction"]
        E["Wrapper Code Generation"]
        F["ABI_libc.c Output"]
    end
    
    subgraph "Build Integration"
        G["CMake Custom Commands"]
        H["Runtime Library Compilation"]
        I["Installation Targets"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    F --> G
    G --> H
    H --> I
```

**Sources**: [examples/Maze/scripts/build_klee.sh:1-267](), [mcsema/OS/Linux/generate_abi_wrapper.py:1-277](), [mcsema/OS/Linux/X86/CMakeLists.txt:59-64]()

---

# Page: Development and Building

# Development and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.gitignore](.gitignore)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/BCCompiler.cmake](cmake/BCCompiler.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/git_watcher.cmake](cmake/git_watcher.cmake)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [mcsema/Version/CMakeLists.txt](mcsema/Version/CMakeLists.txt)
- [mcsema/Version/Version.cpp.in](mcsema/Version/Version.cpp.in)
- [mcsema/Version/Version.h](mcsema/Version/Version.h)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This page covers building McSema from source, setting up development environments, and understanding the build system architecture. It focuses on the technical aspects of compiling, linking, and packaging McSema components.

For information about using the pre-built McSema tools, see [Getting Started](#2). For details about the internal architecture and design principles, see [Architecture](#3).

## Build System Overview

McSema uses a modern CMake-based build system with vcpkg for dependency management and multi-platform support. The build process generates both the core lifting tools and supporting runtime libraries.

### Build System Architecture

```mermaid
graph TB
    subgraph "Build Configuration"
        A["CMakeLists.txt<br/>Main Build Script"]
        B["cmake/vcpkg_helper.cmake<br/>Dependency Management"]
        C["cmake/BCCompiler.cmake<br/>Bitcode Compiler Setup"]
        D["cmake/git_watcher.cmake<br/>Version Tracking"]
        E["cmake/ccache.cmake<br/>Build Acceleration"]
    end
    
    subgraph "Dependencies"
        F["remill CONFIG<br/>Instruction Semantics"]
        G["anvill CONFIG<br/>Function Recovery"]
        H["protobuf<br/>CFG Format"]
        I["Python3<br/>mcsema-disass"]
    end
    
    subgraph "Build Targets"
        J["mcsema-lift-X.Y<br/>Main Lifter Binary"]
        K["protobuf_python_module_ida<br/>Python CFG Support"]
        L["build_mcsema_disass_python3<br/>Python Tools"]
        M["McSemaVersion<br/>Version Library"]
        N["Runtime Libraries<br/>ABI Support"]
    end
    
    subgraph "Generated Assets"
        O["CFG_pb2.py<br/>Python Protobuf"]
        P["Version.cpp<br/>Git Version Info"]
        Q["runtime_64.S<br/>Assembly Runtime"]
        R["ABI_*.bc<br/>Bitcode Libraries"]
    end
    
    A --> F
    A --> G
    A --> H
    A --> I
    B --> F
    C --> Q
    D --> P
    
    F --> J
    G --> J
    H --> K
    I --> L
    
    J --> O
    K --> O
    L --> O
    M --> P
    N --> Q
    N --> R
```

Sources: [CMakeLists.txt:1-276](), [cmake/vcpkg_helper.cmake:1-58](), [cmake/BCCompiler.cmake:1-195](), [cmake/git_watcher.cmake:1-376]()

### Version Management System

McSema implements automatic version tracking that integrates Git repository state into the build process:

```mermaid
graph LR
    subgraph "Git Repository State"
        A["Git Working Directory"]
        B["Commit Hash"]
        C["Branch Name"]
        D["Dirty State"]
        E["VERSION File"]
    end
    
    subgraph "Version Generation"
        F["git_watcher.cmake<br/>State Monitor"]
        G["Version.cpp.in<br/>Template"]
        H["Version.cpp<br/>Generated Source"]
    end
    
    subgraph "Build Integration"
        I["check_git_mcsema<br/>CMake Target"]
        J["McSemaVersion<br/>Static Library"]
        K["mcsema-lift-X.Y<br/>Linked Binary"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

Sources: [cmake/git_watcher.cmake:147-372](), [mcsema/Version/Version.cpp.in:1-68](), [mcsema/Version/CMakeLists.txt:1-20]()

## Dependencies and Environment

### Core Dependencies

McSema requires several key dependencies that must be built in a specific order:

| Dependency | Version | Purpose |
|------------|---------|---------|
| LLVM | 9-11 | Compiler infrastructure |
| Remill | 710013a | Instruction semantics |
| Anvill | bc3183b | Function recovery |
| Python | 3.8+ | Disassembly frontend |
| Protobuf | 3.2.0+ | CFG serialization |

Sources: [README.md:67-84](), [.remill_commit_id:1-2]()

### vcpkg Integration

The build system uses vcpkg for cross-platform dependency management:

```mermaid
graph TD
    subgraph "vcpkg Configuration"
        A["VCPKG_ROOT<br/>Dependency Root"]
        B["vcpkg_helper.cmake<br/>Auto-detection"]
        C["VCPKG_TARGET_TRIPLET<br/>Platform Specific"]
    end
    
    subgraph "Platform Triplets"
        D["x64-linux-rel<br/>Linux Release"]
        E["x64-osx-rel<br/>macOS Release"]
        F["x64-windows-static-md-rel<br/>Windows Release"]
    end
    
    subgraph "Generated Paths"
        G["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        H["Package Configs<br/>Find Modules"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    G --> H
```

Sources: [cmake/vcpkg_helper.cmake:1-58]()

## Build Processes

### Docker Containerized Build

McSema provides a multi-stage Docker build for reproducible environments:

```mermaid
graph TB
    subgraph "Multi-Stage Docker Build"
        A["ubuntu:20.04<br/>base"]
        B["cxx-common-vcpkg-builder<br/>deps"]
        C["Source + Dependencies<br/>build"]
        D["Runtime Distribution<br/>dist"]
    end
    
    subgraph "Build Steps"
        E["Install System Packages<br/>apt-get install"]
        F["Build Remill<br/>scripts/build.sh"]
        G["Build Anvill<br/>cmake + make"]
        H["Build McSema<br/>cmake + ninja"]
        I["Install Python Tools<br/>setup.py"]
    end
    
    subgraph "Build Artifacts"
        J["mcsema-lift-X.Y<br/>Binary"]
        K["mcsema-disass<br/>Python Tool"]
        L["Runtime Libraries<br/>ABI Support"]
        M["Python Packages<br/>site-packages"]
    end
    
    A --> B
    B --> C
    C --> D
    
    E --> F
    F --> G
    G --> H
    H --> I
    
    H --> J
    I --> K
    H --> L
    I --> M
```

Sources: [Dockerfile:1-105](), [scripts/docker-lifter-entrypoint.sh:1-69]()

### Native Build Process

The native build supports Linux, macOS, and Windows with platform-specific configurations:

```mermaid
graph LR
    subgraph "Platform Detection"
        A["CMAKE_HOST_SYSTEM_PROCESSOR"]
        B["Operating System"]
        C["Compiler Detection"]
    end
    
    subgraph "Build Configuration"
        D["FindAndSelectClangCompiler<br/>Bitcode Support"]
        E["configureCcache<br/>Build Acceleration"]
        F["PROJECT_CXXFLAGS<br/>Compiler Options"]
    end
    
    subgraph "Target Generation"
        G["mcsema-lift-${REMILL_LLVM_VERSION}<br/>Main Binary"]
        H["Python Tool Build<br/>setup.py build"]
        I["Runtime Generation<br/>Architecture Specific"]
        J["ABI Library Build<br/>Bitcode Libraries"]
    end
    
    A --> D
    B --> F
    C --> D
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    G --> I
    G --> J
```

Sources: [CMakeLists.txt:28-35](), [cmake/BCCompiler.cmake:24-44](), [cmake/ccache.cmake:17-39]()

## Development Workflow

### Continuous Integration Pipeline

The CI system validates builds across multiple platform and LLVM version combinations:

```mermaid
graph TB
    subgraph "CI Matrix Configuration"
        A["Ubuntu 18.04/20.04<br/>Base Images"]
        B["LLVM 9/10/11<br/>Version Matrix"]
        C["ghcr.io/lifting-bits/cxx-common<br/>Container Registry"]
    end
    
    subgraph "Build Stages"
        D["actions/checkout@v2<br/>Source Retrieval"]
        E["Build Remill<br/>710013a Commit"]
        F["Build Anvill<br/>bc3183b Commit"]
        G["Build McSema<br/>CMAKE_VERBOSE_MAKEFILE=ON"]
        H["Smoke Test<br/>Version + Help + CFG Test"]
    end
    
    subgraph "Test Validation"
        I["mcsema-lift-X.Y --version<br/>Binary Test"]
        J["mcsema-disass --help<br/>Python Tool Test"]
        K["Prebuilt CFG Lifting<br/>Integration Test"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    G --> H
    
    H --> I
    H --> J
    H --> K
```

Sources: [.github/workflows/vcpkg_ci.yml:1-119]()

### Runtime Generation System

McSema generates platform-specific runtime libraries for lifted code execution:

```mermaid
graph TD
    subgraph "Runtime Source Generation"
        A["print_ELF_64_linux.cpp<br/>Linux Generator"]
        B["print_PE_64_windows.cpp<br/>Windows Generator"]
        C["Runtime.cpp<br/>Base Runtime"]
    end
    
    subgraph "Generated Assembly"
        D["runtime_64.S<br/>Linux Assembly"]
        E["runtime_64.asm<br/>Windows Assembly"]
        F["runtime_64.o<br/>Object File"]
    end
    
    subgraph "Runtime Libraries"
        G["mcsema_rt64-X.Y<br/>Static Library"]
        H["runtime_amd64.bc<br/>Bitcode Runtime"]
    end
    
    A --> D
    B --> E
    C --> F
    
    D --> G
    E --> G
    F --> G
    F --> H
```

Sources: [mcsema/Arch/X86/Runtime/CMakeLists.txt:1-173]()

### ABI Library Generation

The system automatically generates ABI wrapper libraries for system calls:

```mermaid
graph LR
    subgraph "ABI Generation Pipeline"
        A["generate_abi_wrapper.py<br/>Python Script"]
        B["ABI_libc.pph<br/>Preprocessed Headers"]
        C["clang AST Parser<br/>Function Extraction"]
    end
    
    subgraph "Generated Libraries"
        D["ABI_libc.c<br/>C Wrapper Source"]
        E["ABI_libc.h<br/>Header Declarations"]
        F["ABI_*.bc<br/>Bitcode Libraries"]
    end
    
    subgraph "Architecture Support"
        G["ABI_libc_x86<br/>32-bit Target"]
        H["ABI_libc_amd64<br/>64-bit Target"]
        I["ABI_exceptions_*<br/>C++ Exception Support"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    
    D --> F
    E --> F
    
    F --> G
    F --> H
    F --> I
```

Sources: [mcsema/OS/Linux/generate_abi_wrapper.py:1-277](), [mcsema/OS/Linux/X86/CMakeLists.txt:1-96]()

## Build Commands and Usage

### Docker Build Commands

```bash
# Build McSema container
ARCH=amd64; UBUNTU=18.04; LLVM=9; docker build . \
  -t mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH} \
  -f Dockerfile \
  --build-arg UBUNTU_VERSION=${UBUNTU} \
  --build-arg LLVM_VERSION=${LLVM} \
  --build-arg ARCH=${ARCH}

# Run lifter container
docker run --rm -it --ipc=host -v "$(pwd)":/mcsema/local \
  mcsema:llvm${LLVM}-ubuntu${UBUNTU}-${ARCH}
```

### Native Build Commands

```bash
# Build dependencies
./remill/scripts/build.sh --llvm-version 11 --download-dir ./
pushd remill-build && sudo cmake --build . --target install && popd

# Build Anvill
mkdir anvill-build && pushd anvill-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../anvill
sudo cmake --build . --target install && popd

# Build McSema
mkdir mcsema-build && pushd mcsema-build
cmake -DVCPKG_ROOT=$(pwd)/../vcpkg_ubuntu-20.04_llvm-11_amd64 ../mcsema
sudo cmake --build . --target install
```

Sources: [README.md:86-238]()

The build system provides comprehensive support for development across multiple platforms while maintaining consistent behavior through containerization and automated testing.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [cmake/BCCompiler.cmake](cmake/BCCompiler.cmake)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/git_watcher.cmake](cmake/git_watcher.cmake)
- [mcsema/Version/CMakeLists.txt](mcsema/Version/CMakeLists.txt)
- [mcsema/Version/Version.cpp.in](mcsema/Version/Version.cpp.in)
- [mcsema/Version/Version.h](mcsema/Version/Version.h)

</details>



This document covers McSema's CMake-based build system, including version tracking, bitcode runtime compilation, and build acceleration features. The system manages complex dependencies between native C++ tools and LLVM bitcode runtime libraries that enable lifted code execution.

For information about setting up the development environment and installing dependencies, see [Dependencies and Environment](#5.2). For details about the testing infrastructure built on top of this system, see [Testing and Validation](#6).

## Overview

McSema's build system serves multiple purposes beyond standard C++ compilation:

- **Version Management**: Automatically tracks git state and generates version information
- **Bitcode Runtime Generation**: Compiles runtime libraries to LLVM bitcode for lifted code execution  
- **Multi-Architecture Support**: Handles compilation for x86, x86-64, and AArch64 targets
- **Build Acceleration**: Integrates ccache for faster incremental builds
- **Dependency Management**: Coordinates complex relationships between tools and runtime libraries

```mermaid
graph TB
    subgraph "CMake Build System"
        A["CMakeLists.txt<br/>(Root)"]
        B["cmake/git_watcher.cmake<br/>Version Tracking"]
        C["cmake/BCCompiler.cmake<br/>Bitcode Compilation"]
        D["cmake/ccache.cmake<br/>Build Acceleration"]
    end
    
    subgraph "Generated Artifacts"
        E["McSemaVersion<br/>Static Library"]
        F["Version.cpp<br/>Generated Source"]
        G["*.bc Files<br/>Runtime Bitcode"]
        H["mcsema-disass<br/>Python Tool"]
        I["mcsema-lift-*<br/>C++ Tools"]
    end
    
    subgraph "Build Inputs"
        J["Version.cpp.in<br/>Template"]
        K["Git Repository<br/>State"]
        L["Runtime Sources<br/>C++ Code"]
    end
    
    A --> B
    A --> C  
    A --> D
    B --> E
    B --> F
    C --> G
    J --> F
    K --> F
    L --> G
    E --> I
    G --> I
    
    style A fill:#f9f9f9
    style E fill:#e8f5e8
    style F fill:#fff3e0
    style G fill:#e1f5fe
```

**Build System Architecture**

Sources: [cmake/git_watcher.cmake](), [cmake/BCCompiler.cmake](), [cmake/ccache.cmake](), [mcsema/Version/CMakeLists.txt]()

## Version Tracking System

McSema implements automatic version tracking that monitors git repository state and generates version information at build time. This system ensures that built binaries contain accurate version metadata.

### Git State Monitoring

The `git_watcher.cmake` module creates a custom CMake target that checks git state before every build:

```mermaid
graph LR
    subgraph "Git State Variables"
        A["GIT_HEAD_SHA1"]
        B["GIT_IS_DIRTY"] 
        C["GIT_AUTHOR_NAME"]
        D["GIT_COMMIT_DATE_ISO8601"]
        E["GIT_DESCRIBE"]
        F["GIT_BRANCH"]
        G["VERSION_STRING"]
    end
    
    subgraph "Build Process"
        H["check_git_${PROJECT_NAME}<br/>Custom Target"]
        I["GetGitState()<br/>Function"]
        J["HashGitState()<br/>Function"]
        K["git-state-hash<br/>Cache File"]
    end
    
    subgraph "Generated Code"
        L["Version.cpp.in<br/>Template"]
        M["Version.cpp<br/>Generated"]
        N["McSemaVersion<br/>Library"]
    end
    
    I --> A
    I --> B
    I --> C
    I --> D
    I --> E
    I --> F
    I --> G
    H --> I
    I --> J
    J --> K
    L --> M
    A --> M
    B --> M
    C --> M
    D --> M
    E --> M
    F --> M
    G --> M
    M --> N
```

**Version Tracking Workflow**

The system extracts git information through these key functions defined in [cmake/git_watcher.cmake:147-259]():

- `GetGitState()`: Executes git commands to retrieve repository state
- `HashGitState()`: Computes SHA256 hash of all version variables  
- `CheckGit()`: Compares current state against cached hash
- `GitStateChangedAction()`: Regenerates `Version.cpp` when state changes

### Version Code Generation

The build system configures [mcsema/Version/Version.cpp.in:1-68]() into a generated C++ source file containing version functions:

| Function | Purpose | Git Source |
|----------|---------|------------|
| `HasVersionData()` | Indicates if version data is available | `GIT_RETRIEVED_STATE` |
| `HasUncommittedChanges()` | Detects dirty working tree | `GIT_IS_DIRTY` |
| `GetCommitHash()` | Returns current commit SHA1 | `GIT_HEAD_SHA1` |
| `GetCommitDate()` | Returns commit timestamp | `GIT_COMMIT_DATE_ISO8601` |
| `GetVersionString()` | Returns content of VERSION file | `VERSION_STRING` |

Sources: [cmake/git_watcher.cmake:97-112](), [mcsema/Version/Version.cpp.in:31-65](), [mcsema/Version/Version.h:34-42]()

## Bitcode Runtime Compilation

McSema requires runtime libraries compiled to LLVM bitcode to support lifted code execution. The `BCCompiler.cmake` module provides specialized compilation functions for this purpose.

### Bitcode Compiler Detection

The system locates and validates a suitable clang compiler for bitcode generation:

```mermaid
graph TB
    subgraph "Compiler Detection Process"
        A["find_package(Clang CONFIG REQUIRED)"]
        B["get_target_property(CLANG_PATH clang LOCATION)"]
        C["get_target_property(LLVMLINK_PATH llvm-link LOCATION)"]
        D["Test Compilation<br/>emitllvm.test.cpp"]
    end
    
    subgraph "Validation Results"
        E["CMAKE_BC_COMPILER<br/>Cache Variable"]
        F["CMAKE_BC_LINKER<br/>Cache Variable"]
        G["DEFAULT_BC_COMPILER_FLAGS<br/>List"]
    end
    
    subgraph "Compilation Flags"
        H["-emit-llvm"]
        I["-ffreestanding"]
        J["-fno-builtin"]
        K["-fno-exceptions"]
        L["-fno-rtti"]
        M["-std=c++14"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
```

**Bitcode Compiler Configuration**

### Runtime Generation Function

The `add_runtime()` function defined in [cmake/BCCompiler.cmake:53-194]() creates custom CMake targets for bitcode compilation:

**Function Parameters:**
- `SOURCES`: List of C++ source files to compile
- `ADDRESS_SIZE`: Target architecture bit width (32 or 64)  
- `DEFINITIONS`: Preprocessor definitions (`-D` flags)
- `BCFLAGS`: Additional compiler flags for bitcode generation
- `LINKERFLAGS`: Flags passed to `llvm-link`
- `INCLUDEDIRECTORIES`: Include paths (`-I` flags)
- `INSTALLDESTINATION`: Installation directory for generated `.bc` files
- `DEPENDENCIES`: Build dependencies

The function generates individual `.bc` object files for each source, then links them into a final runtime bitcode library using `llvm-link`.

Sources: [cmake/BCCompiler.cmake:24-44](), [cmake/BCCompiler.cmake:9-22](), [cmake/BCCompiler.cmake:167-184]()

## Build Acceleration

McSema integrates ccache to accelerate incremental builds by caching compilation results.

### Ccache Configuration

The `configureCcache()` macro in [cmake/ccache.cmake:17-39]() automatically detects and configures ccache:

```mermaid
graph LR
    subgraph "Platform Check"
        A["CMAKE_SYSTEM_NAME"]
        B["Linux Support"]
        C["Darwin Support"]
    end
    
    subgraph "Ccache Detection"
        D["find_program(ccache_path ccache)"]
        E["CMAKE_C_COMPILER_LAUNCHER"]
        F["CMAKE_CXX_COMPILER_LAUNCHER"]
    end
    
    subgraph "Cache Configuration"
        G["CCACHE_DIR Environment"]
        H["$HOME/.ccache Default"]
        I["Status Messages"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D  
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
    H --> I
```

**Ccache Integration Process**

The system sets compiler launchers to intercept compilation commands and cache results based on input file hashes and compiler flags.

Sources: [cmake/ccache.cmake:17-39]()

## Generated Files and Artifacts

The build system produces several categories of generated files that must be managed carefully:

### Git-Ignored Build Artifacts

The [.gitignore:47-86]() file excludes generated content from version control:

| Pattern | Purpose | Example Files |
|---------|---------|---------------|
| `build/` | CMake build directories | `build/Debug/`, `build/Release/` |
| `generated/` | Generated source code | Runtime assembly files |
| `third_party/` | External dependencies | Downloaded packages |
| `tools/build/` | Tool build artifacts | Python package builds |
| `VERSION` | Generated version file | Version string content |
| `*.bc` | Generated bitcode | Runtime libraries |

### Version File Management

The system can optionally read version information from a `VERSION` file in the repository root. The git watcher checks for this file and includes its content in the version data:

```cpp
// From cmake/git_watcher.cmake:251-257
if(EXISTS "${GIT_WORKING_DIR}/VERSION")
    file(READ "${GIT_WORKING_DIR}/VERSION" version_output_raw)
    string(STRIP "${version_output_raw}" version_output)
    set(ENV{VERSION_STRING} "${version_output}")
else()
    set(ENV{VERSION_STRING} "")
endif()
```

Sources: [.gitignore:47-86](), [cmake/git_watcher.cmake:251-257]()

## Build Target Dependencies

McSema's build system creates complex dependency relationships between different types of targets:

```mermaid
graph TB
    subgraph "Version Targets"
        A["check_git_${PROJECT_NAME}<br/>Custom Target"]
        B["McSemaVersion<br/>Static Library"]
        C["Version.cpp<br/>Generated Source"]
    end
    
    subgraph "Runtime Targets"  
        D["add_runtime()<br/>Generated Targets"]
        E["*.bc Objects<br/>Intermediate Files"]
        F["runtime.bc<br/>Linked Libraries"]
    end
    
    subgraph "Tool Targets"
        G["mcsema-lift<br/>Executable"]
        H["mcsema-disass<br/>Python Package"]
        I["External Dependencies<br/>remill, anvill"]
    end
    
    A --> C
    C --> B
    B --> G
    D --> E
    E --> F
    F --> G
    I --> G
    I --> H
    
    style A fill:#f9f9f9
    style B fill:#e8f5e8
    style F fill:#e1f5fe
    style G fill:#fff3e0
```

**Build Target Dependency Graph**

The dependency structure ensures that:
- Version information is always current before building tools
- Runtime bitcode libraries are available for linking into lifted executables
- External dependencies are resolved before building McSema components

Sources: [mcsema/Version/CMakeLists.txt:14-19](), [cmake/BCCompiler.cmake:188-189]()

---

# Page: Dependencies and Environment

# Dependencies and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/vcpkg_ci.yml](.github/workflows/vcpkg_ci.yml)
- [.gitignore](.gitignore)
- [.remill_commit_id](.remill_commit_id)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/vcpkg_helper.cmake](cmake/vcpkg_helper.cmake)
- [examples/Maze/scripts/build_klee.sh](examples/Maze/scripts/build_klee.sh)
- [mcsema/Arch/X86/Runtime/CMakeLists.txt](mcsema/Arch/X86/Runtime/CMakeLists.txt)
- [mcsema/OS/Linux/X86/CMakeLists.txt](mcsema/OS/Linux/X86/CMakeLists.txt)
- [mcsema/OS/Linux/generate_abi_wrapper.py](mcsema/OS/Linux/generate_abi_wrapper.py)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



This page provides comprehensive information about the dependencies required to build, install, and run McSema, along with environment setup instructions for different platforms. This covers both build-time and runtime dependencies, environment variables, and platform-specific configuration requirements.

For information about the actual build process and CMake configuration, see [Build System](#5.1). For Docker-based development environments, see [External Integrations](#4.3).

## Overview

McSema has complex dependency requirements spanning multiple categories: core lifting libraries, LLVM toolchain components, Python packages, system libraries, and build tools. The dependency chain is carefully versioned to ensure compatibility across the lifting pipeline.

```mermaid
graph TB
    subgraph "Build Dependencies"
        cmake["CMake 3.14+"]
        vcpkg["vcpkg (Package Manager)"]
        git["Git"]
        compiler["C++ Compiler (Clang)"]
        python3["Python 3.8+"]
    end
    
    subgraph "Core McSema Dependencies"
        remill["Remill (710013a)"]
        anvill["Anvill (bc3183b)"]
        protobuf["Protobuf 3.2.0+"]
        llvm["LLVM 9-11"]
    end
    
    subgraph "Python Dependencies"
        protobuf_py["python-protobuf 3.2.0"]
        clang_py["python-clang 3.5.0"]
        ccsyspath["ccsyspath 1.1.0"]
        setuptools["setuptools"]
    end
    
    subgraph "External Tools"
        ida["IDA Pro 7.5+"]
        dyninst["DynInst (Optional)"]
    end
    
    cmake --> vcpkg
    vcpkg --> remill
    vcpkg --> anvill
    vcpkg --> protobuf
    vcpkg --> llvm
    remill --> llvm
    anvill --> remill
    python3 --> protobuf_py
    python3 --> clang_py
    python3 --> ccsyspath
```

**Sources:** [README.md:67-83](), [CMakeLists.txt:40-70](), [Dockerfile:31-35]()

## Core Dependencies

### LLVM Ecosystem

McSema requires a specific LLVM version range and associated tools:

| Component | Version | Purpose |
|-----------|---------|---------|
| LLVM | 9, 10, or 11 | Core compiler infrastructure |
| Clang | Matching LLVM version | C/C++ compiler for bitcode generation |
| Remill | commit 710013a | Instruction semantics library |
| Anvill | commit bc3183b | Function recovery and analysis |

The version relationships are strictly enforced through the build system:

```mermaid
graph LR
    llvm_ver["LLVM_VERSION"]
    mcsema_lift["mcsema-lift-X.Y"]
    remill_ver["remill (710013a)"]
    anvill_ver["anvill (bc3183b)"]
    
    llvm_ver --> mcsema_lift
    remill_ver --> mcsema_lift
    anvill_ver --> mcsema_lift
    remill_ver --> anvill_ver
    
    llvm_ver -.-> |"version suffix"| mcsema_lift
```

**Sources:** [README.md:73-74](), [CMakeLists.txt:61-62](), [CMakeLists.txt:151-152]()

### Protocol Buffers

McSema uses Protocol Buffers for the CFG (Control Flow Graph) intermediate representation:

- **C++ protobuf**: Core library for CFG parsing and generation
- **Python protobuf**: Required for `mcsema-disass` frontend
- **Generated code**: `CFG_pb2.py` automatically generated during build

```mermaid
graph TB
    proto_def["mcsema/CFG/CFG.proto"]
    cpp_gen["Generated C++ Headers"]
    py_gen["CFG_pb2.py"]
    
    proto_def --> cpp_gen
    proto_def --> py_gen
    
    cpp_gen --> mcsema_lift["mcsema-lift"]
    py_gen --> mcsema_disass["mcsema-disass"]
    
    protobuf_cpp["protobuf C++ library"] --> cpp_gen
    protobuf_py["python-protobuf"] --> py_gen
```

**Sources:** [CMakeLists.txt:65-87](), [CMakeLists.txt:133-137]()

## Platform-Specific Requirements

### Linux (Ubuntu 18.04/20.04)

System package dependencies for native builds:

```bash
# Essential build tools
git curl cmake python3 python3-pip python3-virtualenv
wget xz-utils pixz clang rpm build-essential

# Multi-arch support
gcc-multilib g++-multilib

# Development libraries  
libtinfo-dev lsb-release zlib1g-dev ccache
```

**Sources:** [README.md:128-148](), [Dockerfile:32-33]()

### macOS

Requires Xcode and Homebrew with specific tools:

```bash
# Xcode command line tools
xcode-select --install

# Homebrew packages
brew install coreutils ccache

# Python requirements
pip3 install requests
```

**Sources:** [README.md:150-164]()

### Windows (Experimental)

Windows builds require Visual Studio Build Tools and specific LLVM integration:

- Visual Studio 2019 Build Tools with MSVC v142
- LLVM 9 (x64) installer without PATH modification
- LLVM Visual Studio extension for toolchain integration

**Sources:** [README.md:255-335]()

## Environment Configuration

### vcpkg Package Manager

McSema uses vcpkg for dependency management with architecture-specific triplets:

```mermaid
graph TB
    vcpkg_root["VCPKG_ROOT"]
    vcpkg_triplet["VCPKG_TARGET_TRIPLET"]
    
    subgraph "Triplet Selection"
        x64_linux["x64-linux-rel"]
        x64_osx["x64-osx-rel"] 
        x64_windows["x64-windows-static-md-rel"]
        arm64_linux["arm64-linux-rel"]
    end
    
    vcpkg_root --> vcpkg_triplet
    vcpkg_triplet --> x64_linux
    vcpkg_triplet --> x64_osx
    vcpkg_triplet --> x64_windows
    vcpkg_triplet --> arm64_linux
    
    cmake_toolchain["CMAKE_TOOLCHAIN_FILE"] --> vcpkg_root
```

The build system automatically detects the appropriate triplet based on platform and architecture.

**Sources:** [cmake/vcpkg_helper.cmake:1-57]()

### Python Environment Setup

McSema supports both system-wide and virtual environment Python installations:

```mermaid
graph TB
    python_setup["Python Environment"]
    
    subgraph "Installation Options"
        system_install["System Installation"]
        venv_install["Virtual Environment"]
    end
    
    subgraph "Python Dependencies"
        mcsema_disass["mcsema-disass package"]
        protobuf_dep["protobuf 3.2.0"]
        clang_dep["clang 3.5.0"]
        ccsyspath_dep["ccsyspath 1.1.0"]
    end
    
    python_setup --> system_install
    python_setup --> venv_install
    
    system_install --> mcsema_disass
    venv_install --> mcsema_disass
    
    mcsema_disass --> protobuf_dep
    mcsema_disass --> clang_dep
    mcsema_disass --> ccsyspath_dep
```

**Sources:** [README.md:176-185](), [CMakeLists.txt:175-190]()

## Version Compatibility Matrix

### LLVM Version Support

| McSema Version | LLVM 9 | LLVM 10 | LLVM 11 | LLVM 12+ |
|---------------|---------|---------|---------|----------|
| Current | ✓ | ✓ | ✓ | Limited |
| Docker | ✓ | ✓ | ✓ | ✗ |
| CI Testing | ✓ | ✓ | ✓ | ✗ |

### Platform Matrix

| Platform | Native Build | Docker | CI Testing |
|----------|-------------|---------|-------------|
| Ubuntu 18.04 | ✓ | ✓ | ✓ |
| Ubuntu 20.04 | ✓ | ✓ | ✓ |
| macOS 10.15+ | ✓ | ✗ | ✓ |
| Windows 10 | Experimental | ✗ | ✗ |

**Sources:** [.github/workflows/vcpkg_ci.yml:16-24](), [README.md:125-126]()

## Runtime Environment Variables

### Build Configuration

Key environment variables that affect the build and runtime behavior:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `VCPKG_ROOT` | vcpkg installation directory | None | Yes (unless system deps) |
| `CMAKE_TOOLCHAIN_FILE` | CMake toolchain for vcpkg | Auto-detected | No |
| `PYTHONPATH` | Python module search path | Auto-configured | No |
| `CLANG_EXE` | Clang executable path | `clang` | ABI generation only |

### Docker Environment

Docker containers set up a complete environment with predefined paths:

```bash
LLVM_VERSION=llvm${LLVM_VERSION}
PATH="${LIBRARIES}/bin:${PATH}"
PYTHONPATH="${LIBRARIES}/lib/python3/site-packages"
```

**Sources:** [Dockerfile:92-94](), [mcsema/OS/Linux/generate_abi_wrapper.py:23-24]()

## Dependency Resolution Process

### Build-Time Resolution

```mermaid
flowchart TD
    start["Build Start"]
    vcpkg_check["Check VCPKG_ROOT"]
    system_deps["USE_SYSTEM_DEPENDENCIES?"]
    
    find_remill["find_package(remill)"]
    find_anvill["find_package(anvill)"]
    find_protobuf["find_package(Protobuf)"]
    
    build_success["Build Success"]
    build_fail["Build Failure"]
    
    start --> vcpkg_check
    vcpkg_check --> |"Not set"| system_deps
    vcpkg_check --> |"Set"| find_remill
    system_deps --> |"ON"| find_remill
    system_deps --> |"OFF"| build_fail
    
    find_remill --> find_anvill
    find_anvill --> find_protobuf
    find_protobuf --> build_success
    
    find_remill --> |"Not found"| build_fail
    find_anvill --> |"Not found"| build_fail
    find_protobuf --> |"Not found"| build_fail
```

The build system performs strict dependency checking and version validation before proceeding with compilation.

**Sources:** [cmake/vcpkg_helper.cmake:3-18](), [CMakeLists.txt:16-18]()

## ABI Library Dependencies

### Code Generation Requirements

McSema generates architecture-specific ABI libraries that require additional dependencies:

| Dependency | Purpose | Architecture Support |
|------------|---------|---------------------|
| `ccsyspath` | System include path detection | All |
| `python-clang` | Clang Python bindings | All |
| Multi-arch GCC | Cross-compilation support | x86 + amd64 |

### Generation Process

```mermaid
graph TB
    clang_exe["CLANG_EXE environment variable"]
    ccsyspath_lib["ccsyspath Python package"]
    gen_script["generate_abi_wrapper.py"]
    
    input_headers["ABI_libc.pph"]
    output_lib["ABI_libc.c"]
    
    clang_exe --> gen_script
    ccsyspath_lib --> gen_script
    gen_script --> input_headers
    input_headers --> output_lib
    
    cmake_build["CMake Build System"] --> gen_script
```

**Sources:** [mcsema/OS/Linux/generate_abi_wrapper.py:23-35](), [mcsema/OS/Linux/X86/CMakeLists.txt:56-64]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/MakingTests.md](tests/MakingTests.md)
- [tests/test_suite_generator/CMakeLists.txt](tests/test_suite_generator/CMakeLists.txt)
- [tests/test_suite_generator/src/start.py](tests/test_suite_generator/src/start.py)

</details>



This document describes McSema's comprehensive testing and validation framework, which provides automated end-to-end testing of the binary lifting process across multiple architectures and platforms. The testing system validates the complete pipeline from control flow recovery through instruction translation to executable recompilation.

For information about the build system and development environment setup, see [Development and Building](#5). For debugging lifted binaries and troubleshooting issues, see [Debugging and Troubleshooting](#8).

## Test Suite Architecture

McSema's testing framework consists of two main components: a CMake-based test suite generator that creates test cases and artifacts, and a Python-based test runner that executes the complete lifting and validation workflow.

### Test Suite Generator

The test suite generator uses CMake to automatically build test binaries and generate associated artifacts for multiple target architectures and platforms.

```mermaid
graph TB
    subgraph "Test Suite Generator"
        A["CMakeLists.txt"] --> B["GenerateTest()"]
        A --> C["AddBinaryTest()"]
        B --> D["Source Files<br/>.c/.cpp/.adb"]
        C --> E["Pre-built Binaries"]
    end
    
    subgraph "Build Process"
        D --> F["clang/clang++<br/>Compilation"]
        E --> G["Binary Analysis"]
        F --> H["Test Binaries"]
        G --> H
    end
    
    subgraph "Artifact Generation"
        H --> I["GenerateBinaryOutput()"]
        H --> J["ExportCFG()"]
        I --> K["Expected stdout"]
        J --> L["CFG Files"]
        L --> M["mcsema-lift<br/>Bitcode Generation"]
        M --> N["LLVM Bitcode"]
    end
    
    subgraph "Test Data Structure"
        K --> O["test_suite/<br/>Architecture/Platform"]
        N --> O
        L --> O
        H --> O
    end
```

**Test Suite Generation Workflow**

Sources: [tests/test_suite_generator/CMakeLists.txt:251-345](), [tests/test_suite_generator/CMakeLists.txt:170-249]()

### Test Data Organization

The testing framework organizes test artifacts in a structured directory hierarchy that supports multiple architectures and platforms.

```mermaid
graph TB
    subgraph "Test Suite Directory Structure"
        A["test_suite/"] --> B["x86/"]
        A --> C["amd64/"]
        A --> D["aarch64/"]
        
        B --> E["linux/"]
        B --> F["windows/"]
        C --> G["linux/"]
        C --> H["windows/"]
        C --> I["macos/"]
        
        E --> J["bin/<br/>Test Binaries"]
        E --> K["cfg/<br/>Control Flow Graphs"]
        E --> L["bc/<br/>LLVM Bitcode"]
        E --> M["stdout/<br/>Expected Output"]
        E --> N["docs/<br/>Test Descriptions"]
        E --> O["cppflags/<br/>Compiler Flags"]
        E --> P["linkerflags/<br/>Linker Flags"]
        E --> Q["input/<br/>Test Input Data"]
    end
```

**Test Data Directory Structure**

Sources: [tests/test_suite_generator/src/start.py:34-84](), [tests/test_suite_generator/CMakeLists.txt:239-248]()

## Test Execution Pipeline

The `start.py` script orchestrates the complete testing workflow, performing lifting, recompilation, and output validation for each test case.

### Test Runner Architecture

```mermaid
graph TB
    subgraph "Test Class"
        A["Test.__init__()"] --> B["Load Test Metadata"]
        B --> C["cfg_path"]
        B --> D["bitcode_path"]
        B --> E["binary_path"]
        B --> F["expected_output"]
        B --> G["cpp_flags"]
        B --> H["linker_flags"]
    end
    
    subgraph "Toolset Acquisition"
        I["acquire_toolset()"] --> J["TRAILOFBITS_LIBRARIES<br/>Environment Check"]
        J --> K["mcsema-lift-X.Y"]
        J --> L["mcsema-disass"]
        J --> M["clang/clang++"]
        J --> N["libmcsema_rt32/64"]
        J --> O["ABI Libraries"]
    end
    
    subgraph "Test Execution"
        P["execute_tests()"] --> Q["lift_test_cfg()"]
        Q --> R["compile_lifted_code()"]
        R --> S["execute_compiled_bitcode()"]
        S --> T["compare_output()"]
    end
    
    A --> P
    I --> P
```

**Test Execution Architecture**

Sources: [tests/test_suite_generator/src/start.py:27-118](), [tests/test_suite_generator/src/start.py:157-265]()

### Three-Phase Validation Process

The test runner performs a comprehensive three-phase validation of the lifting process:

```mermaid
graph TB
    subgraph "Phase 1: Lifting Validation"
        A["Test CFG"] --> B["mcsema-lift"]
        B --> C["--arch architecture"]
        B --> D["--os platform"]
        B --> E["--cfg cfg_path"]
        B --> F["--abi_libraries ABI_libs"]
        B --> G["LLVM Bitcode Output"]
    end
    
    subgraph "Phase 2: Recompilation Validation"
        G --> H["clang++"]
        H --> I["libmcsema_rt32/64"]
        H --> J["Custom CXX Flags"]
        H --> K["Custom Linker Flags"]
        H --> L["Executable Binary"]
    end
    
    subgraph "Phase 3: Execution Validation"
        L --> M["execute_with_timeout()"]
        M --> N["Test Input Data"]
        M --> O["Actual Output"]
        O --> P["compare_output()"]
        P --> Q["Frequency-based<br/>Output Comparison"]
        Q --> R["Test Result"]
    end
```

**Three-Phase Validation Pipeline**

Sources: [tests/test_suite_generator/src/start.py:367-399](), [tests/test_suite_generator/src/start.py:401-445](), [tests/test_suite_generator/src/start.py:447-481]()

## Test Types and Coverage

### Architecture and Platform Support

The testing framework supports comprehensive coverage across multiple architectures and operating systems:

| Architecture | Linux | Windows | macOS | Status |
|--------------|-------|---------|-------|--------|
| x86 (32-bit) | ✓ | ✓ | - | Full Support |
| amd64 (64-bit) | ✓ | ✓ | ✓ | Full Support |
| aarch64 | ✓ | - | ✓ | Lifting Only* |

*Note: Recompilation testing is currently limited to amd64 architecture due to runtime library availability.

Sources: [tests/test_suite_generator/src/start.py:525-526](), [tests/test_suite_generator/src/start.py:317-319]()

### Test Categories

The framework supports two primary categories of tests:

**Generated Tests** - Built from source code using `GenerateTest()`:
- C/C++ source files compiled for multiple architectures
- Support for custom compiler and linker flags
- Automatic generation of expected outputs
- Ada language support (64-bit architectures only)

**Binary Tests** - Pre-built binaries using `AddBinaryTest()`:
- Integration with external binary files
- Custom metadata and documentation
- Platform-specific binary format support

Sources: [tests/test_suite_generator/CMakeLists.txt:251-345](), [tests/test_suite_generator/CMakeLists.txt:170-249]()

## Output Validation Mechanisms

### Flexible Output Comparison

The test framework implements a sophisticated output validation system that accounts for non-deterministic program behavior:

```mermaid
graph TB
    subgraph "Output Validation Process"
        A["Actual Program Output"] --> B["compare_output()"]
        C["Expected Output"] --> B
        B --> D["Exact String Match"]
        D --> E{"Match?"}
        E -->|Yes| F["Test Pass"]
        E -->|No| G["Frequency Count Analysis"]
        G --> H["Character Frequency Table"]
        H --> I{"Frequency Match?"}
        I -->|Yes| J["Test Pass<br/>(Multithreaded Safe)"]
        I -->|No| K["Test Fail"]
    end
```

**Output Validation Logic**

This approach handles multithreaded applications that may produce output in different orders across executions while maintaining validation accuracy.

Sources: [tests/test_suite_generator/src/start.py:119-142]()

### Timeout and Error Handling

The test execution system includes comprehensive timeout and error handling:

- **Execution Timeout**: 60 seconds for compilation, 1200 seconds for lifting
- **Process Management**: Automatic cleanup of long-running processes
- **Error Categorization**: Detailed error reporting with exit codes and output streams
- **Failure Analysis**: Preservation of intermediate files for debugging

Sources: [tests/test_suite_generator/src/start.py:483-520]()

## Building and Running Tests

### Prerequisites

The testing system requires specific environment configuration:

```bash
# Required environment variables
export TRAILOFBITS_LIBRARIES=<path_to_remill_libraries>
export IDAT64_PATH=<path_to_idat64>  # Optional with prebuilt CFGs
export CMAKE_PROGRAM_PATH=$(dirname ${IDAT64_PATH})
```

### Build Process

```bash
cd tests/test_suite_generator
mkdir build && cd build
cmake ..
make
make install  # Installs to ../test_suite
```

### Test Execution

```bash
cd test_suite_generator/test_suite
python2 start.py
```

The test runner will automatically:
1. Validate the required toolset availability
2. Enumerate available test cases
3. Execute the three-phase validation pipeline
4. Generate comprehensive success/failure reports

Sources: [tests/MakingTests.md:6-35]()

## Integration with CI/CD

The testing framework integrates with McSema's broader development workflow through:

- **Automated Test Generation**: CMake integration ensures tests are rebuilt when source changes
- **Multi-Platform Support**: Tests execute across different operating systems and architectures  
- **Toolchain Validation**: Automatic detection and validation of required tools and libraries
- **Artifact Preservation**: Test results and intermediate files are preserved for debugging

The `start.py` script returns appropriate exit codes for integration with continuous integration systems, enabling automated validation of McSema functionality across the supported platform matrix.

Sources: [tests/test_suite_generator/src/start.py:572-576](), [tests/test_suite_generator/CMakeLists.txt:347-407]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Maze/.gitignore](examples/Maze/.gitignore)
- [examples/Maze/README.md](examples/Maze/README.md)
- [examples/Maze/bin/maze.aarch64](examples/Maze/bin/maze.aarch64)
- [examples/Maze/bin/maze.amd64](examples/Maze/bin/maze.amd64)
- [examples/Maze/bin/maze.x86](examples/Maze/bin/maze.x86)
- [examples/Maze/cfg/maze.aarch64.cfg](examples/Maze/cfg/maze.aarch64.cfg)
- [examples/Maze/cfg/maze.amd64.cfg](examples/Maze/cfg/maze.amd64.cfg)
- [examples/Maze/cfg/maze.x86.cfg](examples/Maze/cfg/maze.x86.cfg)
- [examples/Maze/scripts/00-ret-void.patch](examples/Maze/scripts/00-ret-void.patch)
- [examples/Maze/scripts/01-skip-Z3_get_error_msg-check.patch](examples/Maze/scripts/01-skip-Z3_get_error_msg-check.patch)
- [examples/Maze/scripts/disass.sh](examples/Maze/scripts/disass.sh)
- [examples/Maze/scripts/lift.sh](examples/Maze/scripts/lift.sh)
- [scripts/lift_directory.py](scripts/lift_directory.py)
- [scripts/lift_program.py](scripts/lift_program.py)
- [tools/mcsema_disass/__main__.py](tools/mcsema_disass/__main__.py)

</details>



This document provides practical examples and step-by-step tutorials for using McSema to lift binaries and integrate with analysis tools. The primary focus is on the comprehensive Maze example that demonstrates KLEE symbolic execution integration, along with automation scripts for production workflows.

For information about the core lifting process and tool usage, see [Tools and Components](#4). For debugging techniques during example execution, see [Debugging and Troubleshooting](#8).

## Overview

The examples demonstrate three key McSema capabilities:

- **End-to-end binary lifting workflows** using the Maze tutorial
- **Cross-architecture support** with x86, amd64, and AArch64 binaries  
- **Integration with analysis tools** like KLEE symbolic execution engine
- **Automation scripts** for production lifting workflows

## The Maze Tutorial

The Maze example in [examples/Maze/](examples/Maze/) provides a complete tutorial demonstrating McSema's integration with KLEE symbolic execution. The tutorial shows how KLEE can automatically solve a maze puzzle by analyzing lifted bitcode from native binaries compiled for different architectures.

### Tutorial Workflow

```mermaid
flowchart TD
    A["maze.c Source"] --> B["Cross-compilation"]
    B --> C["maze.x86 Binary"]
    B --> D["maze.amd64 Binary"] 
    B --> E["maze.aarch64 Binary"]
    
    C --> F["mcsema-disass"]
    D --> F
    E --> F
    
    F --> G["maze.*.cfg Files"]
    G --> H["mcsema-lift-X.Y"]
    H --> I["maze.*.bc Bitcode"]
    
    I --> J["KLEE Symbolic Execution"]
    J --> K["Solution Discovery"]
    K --> L["ssssddddwwaawwddddssssddwwww"]
```

Sources: [examples/Maze/README.md:1-203](), [examples/Maze/scripts/lift.sh:73-100](), [examples/Maze/scripts/disass.sh:69-96]()

### Maze Program Structure

The maze program presents a navigation challenge where users input directional commands (`w`, `s`, `a`, `d`) to guide a player character (`X`) through a maze to reach the goal (`#`). The winning solution is `ssssddddwwaawwddddssssddwwww`.

| File | Purpose | Architecture |
|------|---------|-------------|
| `bin/maze.x86` | 32-bit x86 binary | x86 |
| `bin/maze.amd64` | 64-bit x86-64 binary | amd64 |
| `bin/maze.aarch64` | 64-bit ARM binary | aarch64 |
| `cfg/maze.*.cfg` | Control flow graphs | All |
| `bc/maze.*.bc` | LLVM bitcode files | All |

Sources: [examples/Maze/README.md:13-66](), [examples/Maze/bin/maze.x86:1](), [examples/Maze/bin/maze.amd64:1](), [examples/Maze/bin/maze.aarch64:1]()

### Step-by-Step Tutorial Execution

#### Step 1: Binary Disassembly

The disassembly script automates CFG extraction from binaries:

```mermaid
flowchart LR
    A["disass.sh"] --> B["mcsema-disass"]
    B --> C["IDA Pro / Binary Ninja"]
    C --> D["CFG Files"]
    
    E["Architecture Detection"] --> B
    F["PIE Mode Detection"] --> B
    G["Entry Point: main"] --> B
```

The `disass.sh` script ([examples/Maze/scripts/disass.sh:69-96]()) handles:
- Architecture detection for x86, amd64, and aarch64
- PIE (Position Independent Executable) mode detection
- Disassembler path configuration for IDA Pro

Sources: [examples/Maze/scripts/disass.sh:69-96](), [examples/Maze/README.md:97-110]()

#### Step 2: Bitcode Lifting

The lifting script converts CFG files to LLVM bitcode:

```mermaid
flowchart LR
    A["lift.sh"] --> B["mcsema-lift-10.0"]
    B --> C["LLVM Bitcode"]
    
    D["CFG Input"] --> B
    E["--explicit_args"] --> B
    F["--arch ARCH"] --> B
    G["--os linux"] --> B
```

The `lift.sh` script ([examples/Maze/scripts/lift.sh:73-92]()) processes each CFG file with `mcsema-lift-10.0`, generating bitcode files in the `bc/` directory.

Sources: [examples/Maze/scripts/lift.sh:73-92](), [examples/Maze/README.md:112-119]()

#### Step 3: KLEE Symbolic Execution

KLEE analyzes the lifted bitcode to find input sequences that solve the maze:

```bash
klee --simplify-sym-indices \
     --solver-backend=z3 \
     --external-calls=all \
     --posix-runtime \
     ./bc/maze.amd64.bc --sym-stdin 28
```

The execution generates test cases including the solution: `ssssddddwwaawwddddssssddwwww`.

Sources: [examples/Maze/README.md:121-203]()

## Automation Scripts

McSema provides automation scripts for production workflows that handle multiple binaries and complex lifting scenarios.

### lift_program.py - Complete Binary Lifting

The `lift_program.py` script ([scripts/lift_program.py:1-314]()) provides end-to-end automation for lifting single binaries:

```mermaid
flowchart TD
    A["Binary Input"] --> B["binary_info()"]
    B --> C["Architecture Detection"]
    B --> D["PIE Detection"] 
    B --> E["Address Size Detection"]
    
    C --> F["Workspace Setup"]
    D --> F
    E --> F
    
    F --> G["Binary Copy to obj/"]
    F --> H["Library Discovery"]
    H --> I["Library Copy & Symlinks"]
    
    G --> J["mcsema-disass"]
    I --> J
    J --> K["mcsema-lift-X.Y"]
    K --> L["remill-clang Compilation"]
    L --> M["Executable Scripts"]
```

#### Key Functions

| Function | Purpose | Lines |
|----------|---------|-------|
| `binary_info()` | Detect architecture, PIE mode, address size | [30-45]() |
| `binary_libraries()` | Extract shared library dependencies | [47-64]() |
| `make_executable()` | Set executable permissions | [66-68]() |
| `hash_file()` | Generate MD5 hash for file naming | [70-75]() |

Sources: [scripts/lift_program.py:30-314]()

### lift_directory.py - Batch Processing

The `lift_directory.py` script ([scripts/lift_directory.py:1-144]()) handles batch lifting of multiple ELF binaries:

```mermaid
flowchart TD
    A["Binary Directory"] --> B["ELF Detection"]
    B --> C["Executable Filter"]
    C --> D["Multiprocessing Pool"]
    
    D --> E["Worker 1: lift_binary()"]
    D --> F["Worker 2: lift_binary()"] 
    D --> G["Worker N: lift_binary()"]
    
    E --> H["Results Collection"]
    F --> H
    G --> H
    
    H --> I["Error Reporting"]
```

The script uses `multiprocessing.Pool` for parallel execution and includes error handling for failed lifts.

Sources: [scripts/lift_directory.py:23-144]()

### mcsema-disass Integration

The `mcsema-disass` tool ([tools/mcsema_disass/__main__.py:1-199]()) provides the frontend for binary disassembly:

```mermaid
flowchart TD
    A["__main__.py"] --> B["Argument Parsing"]
    B --> C["Disassembler Detection"]
    
    C --> D["IDA Pro Backend"]
    C --> E["Binary Ninja Backend"] 
    C --> F["DynInst Backend"]
    
    D --> G["ida7.disass.execute()"]
    E --> H["Binary Ninja API"]
    F --> I["mcsema-dyninst-disass"]
    
    G --> J["CFG Output Validation"]
    H --> J
    I --> J
```

#### Supported Disassemblers

| Backend | Detection | Configuration |
|---------|-----------|---------------|
| IDA Pro | `'ida' in args.disassembler` | Path to `idat64`/`idal` |
| Binary Ninja | `'binja' in path` or import detection | API installation |
| DynInst | `'dyninst' in args.disassembler` | Binary in PATH |

Sources: [tools/mcsema_disass/__main__.py:159-190]()

## Cross-Architecture Examples

The Maze tutorial demonstrates McSema's cross-architecture capabilities with identical functionality across different instruction sets:

### Architecture-Specific Files

```mermaid
flowchart TD
    A["Source: Maze.c"] --> B["Cross Compilation"]
    
    B --> C["x86 (32-bit)"]
    B --> D["amd64 (64-bit)"] 
    B --> E["aarch64 (ARM64)"]
    
    C --> F["maze.x86.cfg"]
    D --> G["maze.amd64.cfg"]
    E --> H["maze.aarch64.cfg"]
    
    F --> I["maze.x86.bc"]
    G --> J["maze.amd64.bc"] 
    H --> K["maze.aarch64.bc"]
    
    I --> L["KLEE Analysis"]
    J --> L
    K --> L
    
    L --> M["Identical Solutions"]
```

Each architecture produces functionally equivalent bitcode that generates the same solution when analyzed by KLEE, demonstrating McSema's consistent lifting behavior across platforms.

Sources: [examples/Maze/cfg/maze.x86.cfg:1](), [examples/Maze/cfg/maze.amd64.cfg:1](), [examples/Maze/cfg/maze.aarch64.cfg:1]()

## Integration Patterns

### KLEE Integration Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant MS as mcsema-disass
    participant ML as mcsema-lift
    participant K as KLEE
    participant KT as ktest-tool
    
    U->>MS: Binary + IDA/Binja path
    MS->>MS: Extract CFG
    MS->>U: CFG file
    
    U->>ML: CFG + architecture
    ML->>ML: Generate bitcode  
    ML->>U: LLVM bitcode
    
    U->>K: Bitcode + symbolic input
    K->>K: Symbolic execution
    K->>U: Test cases (.ktest)
    
    U->>KT: Test case files
    KT->>U: Solution extraction
```

### Workspace Organization

The automation scripts create structured workspaces for organizing lifting artifacts:

| Directory | Contents | Purpose |
|-----------|----------|---------|
| `bin/` | Executable scripts | Running original/lifted binaries |
| `lib/` | Symbolic links to libraries | Runtime dependencies |
| `obj/` | Binary copies with hash names | Source binaries and libraries |
| `lifted_obj/` | Lifted executable binaries | Recompiled lifted code |
| `cfg/` | Control flow graph files | Disassembly output |
| `bc/` | LLVM bitcode files | Lifting output |
| `log/` | Log files | Debugging information |

Sources: [scripts/lift_program.py:134-160]()

---

# Page: Debugging and Troubleshooting

# Debugging and Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/CommonErrors.md](docs/CommonErrors.md)
- [docs/DebuggingTips.md](docs/DebuggingTips.md)
- [docs/LifeOfAnInstruction.md](docs/LifeOfAnInstruction.md)
- [docs/Limitations.md](docs/Limitations.md)
- [docs/McSemaWalkthrough.md](docs/McSemaWalkthrough.md)
- [docs/NavigatingTheCode.md](docs/NavigatingTheCode.md)
- [docs/UsingLibFuzzer.md](docs/UsingLibFuzzer.md)
- [mcsema/Arch/X86/Runtime/Runtime.cpp](mcsema/Arch/X86/Runtime/Runtime.cpp)
- [tools/diff_traces.py](tools/diff_traces.py)
- [tools/regtrace/Trace.cpp](tools/regtrace/Trace.cpp)

</details>



This document provides comprehensive debugging techniques, troubleshooting workflows, and diagnostic tools for McSema lifted bitcode. It covers instrumentation options, trace collection, execution comparison, and common issue resolution. For information about common errors during disassembly and lifting, see the [CommonErrors.md](docs/CommonErrors.md) documentation.

## Debugging Infrastructure Overview

McSema provides several built-in debugging capabilities through instrumentation options and runtime support. The debugging infrastructure operates at both the lifting phase and runtime execution phase.

### Debugging Instrumentation Flow

```mermaid
graph TD
    A["mcsema-lift"] --> B["--add_breakpoints"]
    A --> C["--add_reg_tracer"]
    B --> D["Breakpoint Functions"]
    C --> E["Register Tracing"]
    D --> F["GDB Debugging"]
    E --> G["Execution Traces"]
    F --> H["State Inspection"]
    G --> I["Trace Comparison"]
    H --> J["Issue Resolution"]
    I --> J
```

**Built-in Instrumentation Pipeline**

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:130-152](), [docs/DebuggingTips.md:49-63]()

## Breakpoint-Based Debugging

### Breakpoint Function Generation

The `--add_breakpoints` flag to `mcsema-lift` generates serialization points that correspond to original instruction addresses. These functions provide consistent state inspection points where the `State` structure matches the original binary's register state.

```mermaid
graph LR
    A["Original Binary"] --> B["0x402a00: mov rax, rbx"]
    A --> C["0x402a02: push rcx"]
    D["Lifted Bitcode"] --> E["breakpoint_402a00()"]
    D --> F["MOV instruction semantics"]
    D --> G["breakpoint_402a02()"]
    D --> H["PUSH instruction semantics"]
    E --> F
    F --> G
    G --> H
```

**Breakpoint Function Injection**

### GDB Integration Commands

McSema provides specialized GDB commands for state inspection:

| Command | Architecture | Purpose |
|---------|-------------|---------|
| `print-reg-state-amd64` | x86-64 | Display register state comparison |
| `print-reg-state-x86` | x86 | Display register state comparison |
| `print-reg-state-aarch64` | ARM64 | Display register state comparison |
| `print-flags-amd64` | x86-64 | Display EFLAGS state |
| `addr-of-rdi` | x86-64 | Get address of register in State |

Sources: [docs/DebuggingTips.md:67-109](), [docs/DebuggingTips.md:147-149]()

### Debugging Workflow Example

```mermaid
sequenceDiagram
    participant G as GDB
    participant B as Breakpoint Function
    participant S as State Structure
    participant C as Comparison
    
    G->>B: Set breakpoint at breakpoint_402a00
    B->>S: State structure accessible
    G->>S: print-reg-state-amd64
    S->>C: Compare emulated vs native registers
    C->>G: Display register differences
    G->>S: Set watchpoint on register
    S->>G: Track register modifications
```

**State Inspection Workflow**

Sources: [docs/DebuggingTips.md:66-109]()

## Register Tracing System

### Trace Generation Infrastructure

The `--add_reg_tracer` flag injects calls to `__mcsema_reg_tracer` before every lifted instruction, producing detailed execution traces.

```mermaid
graph TD
    A["__mcsema_reg_tracer"] --> B["State Structure"]
    B --> C["Register Values"]
    C --> D["fprintf to stderr"]
    D --> E["Execution Trace"]
    E --> F["RIP=addr RAX=val RBX=val ..."]
    
    G["Native Execution"] --> H["PIN Tool"]
    H --> I["Trace.cpp"]
    I --> J["Native Trace"]
    J --> K["RIP=addr RAX=val RBX=val ..."]
    
    F --> L["Trace Comparison"]
    K --> L
```

**Trace Collection Architecture**

### PIN Tool Integration

The `regtrace` PIN tool collects native execution traces for comparison with lifted execution traces.

```mermaid
graph LR
    A["PIN Tool"] --> B["Trace.cpp"]
    B --> C["InstrumentInstruction"]
    C --> D["PrintRegState"]
    D --> E["gGprs Array"]
    E --> F["Register Values"]
    F --> G["Native Trace Output"]
    
    H["PIN_GetContextReg"] --> E
    I["Entrypoint Detection"] --> C
    J["REP Instruction Handling"] --> C
```

**PIN Tool Instrumentation Flow**

Sources: [tools/regtrace/Trace.cpp:80-131](), [tools/regtrace/Trace.cpp:45-66]()

## Trace Analysis and Comparison

### Trace Divergence Detection

Trace comparison identifies the first point where lifted and native execution diverge, enabling focused debugging.

```mermaid
graph TD
    A["Lifted Trace"] --> B["Extract Program Counters"]
    C["Native Trace"] --> D["Extract Program Counters"]
    B --> E["grep -oP '^[ER]IP[^ ]+'"]
    D --> F["grep -oP '^[ER]IP[^ ]+'"]
    E --> G["PC Sequence Comparison"]
    F --> G
    G --> H["First Divergence Point"]
    H --> I["Control Flow Analysis"]
    I --> J["Flag State Inspection"]
    J --> K["Root Cause Analysis"]
```

**Trace Comparison Pipeline**

### Common Trace Gotchas

1. **External Calls**: Native traces include stub function instructions absent in lifted code
2. **Spurious Differences**: Library returns may have different register states
3. **REP Instructions**: Single lifted instruction vs. multiple native iterations
4. **Huge Traces**: Requires focused analysis on program counter sequences

Sources: [docs/DebuggingTips.md:258-275](), [docs/DebuggingTips.md:281-295]()

## Runtime Debugging Support

### Memory Access Intrinsics

The runtime provides memory access intrinsics for debugging memory operations:

```mermaid
graph LR
    A["__remill_read_memory_8/16/32/64"] --> B["Direct Memory Access"]
    C["__remill_write_memory_8/16/32/64"] --> B
    D["__remill_read_memory_f32/f64/f80"] --> E["Floating Point Memory"]
    F["__remill_write_memory_f32/f64/f80"] --> E
    G["Memory Debugging"] --> A
    G --> C
    G --> D
    G --> F
```

**Memory Access Intrinsics**

### Hyper Call Support

The runtime includes hyper call support for special instruction handling:

```mermaid
graph TD
    A["__remill_sync_hyper_call"] --> B["SyncHyperCall::Name"]
    B --> C["kX86CPUID"]
    B --> D["kX86ReadTSC"]
    B --> E["kX86ReadTSCP"]
    C --> F["asm volatile cpuid"]
    D --> G["asm volatile rdtsc"]
    E --> H["asm volatile rdtscp"]
    F --> I["State Register Update"]
    G --> I
    H --> I
```

**Hyper Call Handling**

Sources: [mcsema/Arch/X86/Runtime/Runtime.cpp:88-128](), [mcsema/Arch/X86/Runtime/Runtime.cpp:179-242]()

## Advanced Debugging Techniques

### Reverse Debugging Workflow

Using time-travelling debuggers (UndoDB, Mozilla rr) for advanced analysis:

```mermaid
sequenceDiagram
    participant D as Debugger
    participant W as Watchpoint
    participant S as State Structure
    participant A as Analysis
    
    D->>S: addr-of-rdi (get register address)
    D->>W: Set hardware watchpoint
    D->>W: reverse-continue
    W->>S: Register modification detected
    S->>A: Identify modification source
    A->>D: Root cause analysis
```

**Reverse Debugging Sequence**

### Trace Comparison Tools

The `diff_traces.py` utility provides HTML-based trace comparison:

```mermaid
graph LR
    A["Lifted Trace"] --> B["BufferredLineIter"]
    C["Native Trace"] --> D["BufferredLineIter"]
    B --> E["diff_line Function"]
    D --> E
    E --> F["HTML Table Output"]
    F --> G["Register Differences"]
    G --> H["Hyperlinked Values"]
```

**Trace Comparison Tool**

Sources: [tools/diff_traces.py:98-121](), [tools/diff_traces.py:21-63]()

## Troubleshooting Common Issues

### Control Flow Divergence

When lifted execution follows different paths than native execution:

1. **Flag State Analysis**: Use `print-flags-amd64` to compare EFLAGS
2. **Instruction Semantics**: Verify instruction implementation correctness
3. **Register State**: Track register modifications using watchpoints
4. **Memory State**: Inspect memory access patterns

### Semantic Implementation Bugs

Process for identifying instruction semantic errors:

```mermaid
graph TD
    A["Execution Divergence"] --> B["Identify Divergent Instruction"]
    B --> C["Compare Register States"]
    C --> D["Instruction Semantics Bug"]
    D --> E["Remill Implementation"]
    E --> F["Fix Semantic Function"]
    F --> G["Rebuild McSema"]
    G --> H["Re-lift Binary"]
    H --> I["Verify Fix"]
```

**Semantic Bug Resolution**

Sources: [docs/DebuggingTips.md:500-525](), [docs/DebuggingTips.md:538-573]()

### Debug Setup Configuration

Essential GDB configuration for McSema debugging:

```bash
set history filename ~/.gdb_history
set history save
set history size 4096
set pagination off
set auto-load safe-path /
set disassembly-flavor intel
set language c++
```

Sources: [docs/DebuggingTips.md:15-34]()