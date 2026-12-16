# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake.toml](cmake.toml)
- [docs/REWRITE_BASELINE.md](docs/REWRITE_BASELINE.md)
- [docs/SCOPE.md](docs/SCOPE.md)
- [images/graph.png](images/graph.png)
- [images/mergen_dec.png](images/mergen_dec.png)
- [images/mergen_disass.png](images/mergen_disass.png)
- [lifter/semantics/Semantics_Helpers.ipp](lifter/semantics/Semantics_Helpers.ipp)

</details>



This document provides a high-level introduction to Mergen, a binary-to-LLVM-IR lifting tool designed for deobfuscation and devirtualization of x86-64 PE binaries. This page covers the tool's purpose, core architecture, and execution model. For detailed information about specific subsystems, see: [System Architecture](#1.1), [Core Lifting System](#2), [Memory Management System](#3), [Control Flow and Optimization](#4), and [Build and Installation](#1.2).

## Purpose and Scope

Mergen converts obfuscated x86-64 assembly code from PE binary files into optimized LLVM Intermediate Representation (IR). The tool is specifically engineered for:
- **Deobfuscation**: Resolving complex, opaque logic into readable IR [README.md:20]().
- **Devirtualization**: Recovering original control flow from virtual machine-based protectors like VMProtect and Themida [README.md:22](), [docs/SCOPE.md:30-32]().
- **Optimization**: Producing clean, recompilable LLVM IR suitable for downstream analysis or decompilation [README.md:24]().

Mergen performs **symbolic lifting** at the function level, treating instructions and basic blocks contextually rather than in isolation [README.md:28](). It supports x86-64 PE binaries and a wide range of integer, bitwise, and SSE2 instructions [docs/SCOPE.md:11-12]().

**Sources:** [README.md:1-28](), [docs/SCOPE.md:5-16]()

## What is Symbolic Lifting?

Mergen does not perform traditional instruction-by-instruction translation. Instead, it symbolically executes entire functions while maintaining state awareness across basic blocks. This approach allows Mergen to understand control flow that obfuscators hide behind indirect jumps [README.md:28]().

The tool distinguishes between **symbolic memory** (regions that may contain unknown values at runtime, such as writable data sections) and **concrete memory** (regions with known constant values, such as code sections and read-only data). This "concolic" execution model enables aggressive optimization while preserving correctness [lifter/core/LifterApplication.hpp:75-99]().

```mermaid
graph TD
    INPUT["PE Binary File<br/>(Obfuscated x86-64)"]
    ENTRY["main() in Lifter.cpp"]
    APP["LifterApplication::run()"]
    DRIVER["LiftDriver::runLifterPipeline()"]
    LIFTER["lifterClass (CRTP)"]
    OUTPUT1["output_no_opts.ll<br/>(Unoptimized IR)"]
    OUTPUT2["output.ll<br/>(Optimized IR)"]
    
    INPUT --> ENTRY
    ENTRY --> APP
    APP --> DRIVER
    DRIVER --> LIFTER
    LIFTER --> OUTPUT1
    OUTPUT1 --> OUTPUT2
```

**Diagram: Mergen Execution Pipeline**

**Sources:** [lifter/core/Lifter.cpp:192-235](), [lifter/core/LifterApplication.hpp:10-50](), [lifter/core/LiftDriver.hpp:15-45]()

## High-Level Architecture

Mergen's architecture is refactored into distinct subdirectories to separate concerns:

| Subsystem | Directory | Key Components | Purpose |
|-----------|-----------|----------------|---------|
| **Core** | `lifter/core/` | `LifterClass`, `LiftDriver`, `AbiCallContract` | Orchestration, lifting logic, and ABI modeling |
| **Semantics** | `lifter/semantics/` | `Semantics.ipp`, `OperandUtils.ipp` | Instruction-to-IR translation logic |
| **Analysis** | `lifter/analysis/` | `PathSolver`, `CustomPasses` | Control flow resolution and IR optimization |
| **Memory** | `lifter/memory/` | `GEPTracker`, `MemoryPolicy`, `FileReader` | Memory tracking and PE file access |
| **Disasm** | `lifter/disasm/` | `CommonDisassembler`, `IcedDisassembler`, `ZydisDisassembler` | Multi-backend disassembly abstraction |
| **Test** | `lifter/test/` | `Tester`, `TestInstructions` | Unit and integration testing framework |

**Sources:** [CMakeLists.txt:133-140](), [cmake.toml:39-48]()

## System Architecture Overview

```mermaid
graph TB
    subgraph Input["Input: PE Binary"]
        BIN["PE File (x86-64)"]
        ADDR["Function Entry Address"]
    end
    
    subgraph Parsing["Binary Parsing"]
        FR["FileReader"]
        RIC["RuntimeImageContext"]
        PE_HDR["linux-pe Headers"]
    end
    
    subgraph Disasm["Disassembly Backend"]
        CHOICE{"Build Variant?"}
        ZYDIS["ZydisDisassembler"]
        ICED["IcedDisassembler"]
        COMMON["CommonDisassembler<br/>MergenDisassembledInstruction"]
    end
    
    subgraph Lifting["Core Lifting Engine"]
        LIFTER["lifterClassBase (CRTP)"]
        CONCOLIC["lifterConcolic"]
        SYMBOLIC["lifterSymbolic"]
        DRIVER["LiftDriver::runLifterPipeline()"]
    end
    
    subgraph State["State Management"]
        REG["RegisterManager"]
        MEM["GEPTracker"]
        POLICY["MemoryPolicy"]
    end
    
    subgraph Analysis["Control Flow Analysis"]
        PATH["PathSolver::solvePath()"]
        SIGNATURES["FunctionSignatures"]
    end
    
    subgraph Output["Output Generation"]
        UNOPT["output_no_opts.ll"]
        PASSES["CustomPasses.hpp"]
        OPT["output.ll"]
    end
    
    BIN --> FR
    ADDR --> DRIVER
    FR --> RIC
    RIC --> PE_HDR
    
    DRIVER --> LIFTER
    LIFTER --> CONCOLIC
    LIFTER --> SYMBOLIC
    
    LIFTER --> CHOICE
    CHOICE -->|"zydis"| ZYDIS
    CHOICE -->|"iced"| ICED
    ZYDIS --> COMMON
    ICED --> COMMON
    
    COMMON --> LIFTER
    LIFTER --> REG
    LIFTER --> MEM
    MEM --> POLICY
    
    LIFTER --> PATH
    LIFTER --> SIGNATURES
    
    DRIVER --> UNOPT
    UNOPT --> PASSES
    PASSES --> OPT
```

**Diagram: Complete System Architecture with Code Entities**

**Sources:** [lifter/core/LifterClass.hpp:10-100](), [lifter/core/LiftDriver.hpp:1-50](), [lifter/memory/MemoryPolicy.hpp:1-30]()

## Entry Point and Execution Flow

The tool's entry point is `main()` in [lifter/core/Lifter.cpp:192-235](). The execution flow proceeds as follows:

### 1. Initialization Phase
The `main()` function uses `argparser::parseArguments()` to handle CLI inputs [lifter/core/CommandLineHelpers.hpp:10-40](). It then initializes a `LifterApplication` which sets up the `RuntimeImageContext` and configures the `MemoryPolicy` based on PE section characteristics [lifter/core/LifterApplication.hpp:50-80]().

### 2. Lifting Loop
The `LiftDriver` manages the lifting worklist. It processes basic blocks starting from the entry point, using the `lifterClass` to decode instructions via the `CommonDisassembler` and lift them into LLVM IR [lifter/core/LiftDriver.hpp:20-60]().

### 3. Path Solving and Inlining
During lifting, if a branch or call is encountered, the `PathSolver` is invoked to resolve potential targets [lifter/analysis/PathSolver.ipp:10-100](). The `FunctionInlinePolicy` determines if calls should be inlined for deeper analysis [lifter/core/InlinePolicy.hpp:5-30]().

### 4. Optimization and Output
Once lifting is complete, the `MergenPB` (Pass Builder) applies custom optimizations defined in `CustomPasses.hpp`, such as `PromotePseudoStackPass` and `GEPLoadPass`, to produce the final optimized IR [lifter/core/MergenPB.hpp:5-40](), [lifter/analysis/CustomPasses.hpp:10-100]().

## Build and Installation

Mergen supports multiple build configurations:
- **Disassembler Backends**: Choose between `Zydis` or `Iced` (which includes a Rust FFI layer) [CMakeLists.txt:162-173]().
- **Environment**: Supports native Windows builds (MSVC/clang-cl) and Docker-based environments [docs/BUILDING.md:1-50]().
- **Testing**: A comprehensive test suite includes instruction microtests and semantic validation against an oracle [lifter/test/Tester.hpp:5-50](), [docs/REWRITE_BASELINE.md:1-20]().

For details, see [Build and Installation](#1.2).

**Sources:** [CMakeLists.txt:1-180](), [docs/REWRITE_BASELINE.md:1-40]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [lifter/core/LiftDiagnostics.hpp](lifter/core/LiftDiagnostics.hpp)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterPipeline.hpp](lifter/core/LifterPipeline.hpp)
- [lifter/core/LifterPipelineStages.hpp](lifter/core/LifterPipelineStages.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/semantics/Semantics.ipp](lifter/semantics/Semantics.ipp)
- [testcases/rewrite_smoke/calc_sum_to_n.c](testcases/rewrite_smoke/calc_sum_to_n.c)

</details>



## Purpose and Scope

Mergen is a binary-to-LLVM-IR lifting tool designed for deobfuscation and devirtualization of x86-64 binaries. Its architecture is built around a template-based lifter system using the Curiously Recurring Template Pattern (CRTP), allowing for high-performance static dispatch between different lifting strategies (Concolic vs. Symbolic) and disassembler backends (Zydis vs. Iced). The system follows a structured pipeline: PE parsing, signature matching, recursive basic block lifting, and a custom LLVM optimization suite.

**Sources:** [lifter/core/Lifter.cpp:1-20](), [lifter/core/LifterClass.hpp:1-42](), [lifter/core/LifterPipeline.hpp:9-33]()

---

## Architectural Layers

Mergen is organized into several refactored subdirectories, each representing a specific layer of the lifting process.

### High-Level Component Interaction

The following diagram illustrates the flow from a raw PE binary to optimized LLVM IR, mapping architectural concepts to specific code entities.

```mermaid
graph TB
    subgraph "Input & Environment"
        PE["PE Binary (linux-pe)"]
        RIC["RuntimeImageContext"]
        FR["FileReader"]
    end

    subgraph "Disassembly Layer (lifter/disasm/)"
        CD["CommonDisassembler"]
        ZD["ZydisDisassembler"]
        ID["IcedDisassembler"]
        MDI["MergenDisassembledInstruction"]
    end

    subgraph "Core Lifting (lifter/core/)"
        LD["LiftDriver (runLiftWorklist)"]
        LCB["lifterClassBase (CRTP)"]
        LCC["lifterConcolic"]
        LCS["lifterSymbolic"]
        SIG["FunctionSignatures"]
    end

    subgraph "State & Memory (lifter/memory/)"
        GT["GEPTracker"]
        MP["MemoryPolicy"]
        LV["LazyValue (Flags)"]
        RM["RegisterManager"]
    end

    subgraph "Analysis & Optimization (lifter/analysis/)"
        PS["PathSolver (solvePath)"]
        CP["CustomPasses (MergenPB)"]
    end

    PE --> FR
    FR --> RIC
    RIC --> LD
    LD --> CD
    CD --> ZD
    CD --> ID
    ZD --> MDI
    ID --> MDI
    MDI --> LCB
    LCB --> LCC
    LCB --> LCS
    LCC --> SIG
    LCC --> GT
    LCC --> MP
    LCC --> LV
    LCC --> RM
    LCC --> PS
    PS --> CP
    CP --> OUT["Optimized LLVM IR"]
```

**Sources:** [lifter/core/LifterClass.hpp:226-313](), [lifter/core/LifterPipeline.hpp:9-33](), [lifter/disasm/CommonDisassembler.hpp:35-65](), [lifter/core/RuntimeImageContext.hpp:15-40]()

---

## Template-Based Lifter System (CRTP)

The core of Mergen is the `lifterClassBase` template. It uses CRTP to provide a unified interface for instruction lifting while allowing specialized implementations for state management.

### Lifter Hierarchy and Dispatch

```mermaid
classDiagram
    class lifterClassBase {
        <<template>>
        +liftInstruction()
        +liftInstructionSemantics()
        +GetRegisterValue(reg)
        +SetRegisterValue(reg, val)
    }
    class lifterConcolic {
        +GetRegisterValue_impl()
        +SetRegisterValue_impl()
        +branch_backup_impl()
    }
    class lifterSymbolic {
        +GetRegisterValue_impl()
        +SetRegisterValue_impl()
        +branch_backup_impl()
    }
    lifterClassBase <|-- lifterConcolic : CRTP
    lifterClassBase <|-- lifterSymbolic : CRTP
```

### Implementation Variants

| Component | `lifterConcolic` | `lifterSymbolic` |
| :--- | :--- | :--- |
| **State Storage** | `std::array<Value*, REGISTER_COUNT>` | LLVM `StructType*` (Context) |
| **Control Flow** | `ControlFlow::Unflatten` | `ControlFlow::Basic` |
| **Backtracking** | `backup_point` system for non-linear paths | Minimal/None |
| **Use Case** | Complex deobfuscation (e.g., VMP/Themida) | Standard binary lifting |

**Sources:** [lifter/core/LifterClass.hpp:298-313](), [lifter/core/LifterClass_Concolic.hpp:11-30](), [lifter/core/LifterClass_Symbolic.hpp:11-25]()

---

## Disassembler Abstraction

Mergen abstracts disassembly through `CommonDisassembler.hpp`. It supports two primary backends: **Zydis** (C-based) and **Iced** (Rust-based, via `icpped_rust`).

### Disassembler Interface
The `MergenDisassembledInstruction` structure provides a normalized view of x86 instructions regardless of the backend used. It includes:
* `mnemonic`: Unified `Mnemonic` enum [lifter/disasm/CommonMnemonics.h:5-500]().
* `operands`: A fixed-size array of `MergenOperand` [lifter/disasm/CommonDisassembler.hpp:35-45]().
* `length`: Instruction size in bytes.

**Sources:** [lifter/disasm/CommonDisassembler.hpp:1-100](), [lifter/disasm/ZydisDisassembler.hpp:10-50](), [lifter/disasm/IcedDisassembler.hpp:10-50]()

---

## Memory Management and GEPTracker

Memory is managed using a "Byte-Level Reference" system. The `GEPTracker` tracks the origin of values stored in memory to facilitate alias analysis and pointer recovery.

### Memory Operations Flow
1. **MemoryPolicy**: Determines if an address range is `SYMBOLIC` (tracked in IR) or `CONCRETE` (read from binary) [lifter/memory/MemoryPolicy.hpp:15-30]().
2. **ValueByteReference**: Represents a single byte of a multi-byte LLVM `Value` [lifter/memory/GEPTracker.h:15-25]().
3. **GEPTracker**: Maintains a `DenseMap<uint64_t, ValueByteReference>` to store and retrieve values at a byte-granularity [lifter/memory/GEPTracker.h:35-60]().

**Sources:** [lifter/memory/GEPTracker.h:1-80](), [lifter/memory/MemoryPolicy.hpp:1-40](), [lifter/memory/MemoryPolicySetup.hpp:1-50]()

---

## Optimization Pipeline

After lifting, Mergen runs a series of custom LLVM passes to clean up the "noisy" IR generated by binary translation.

### Pipeline Stages (`run_opts`)
The pipeline is orchestrated via `MergenPB` (Pass Builder) [lifter/core/MergenPB.hpp:1-30]().

| Pass Name | File | Purpose |
| :--- | :--- | :--- |
| `PromotePseudoStackPass` | [lifter/analysis/CustomPasses.hpp:15-20]() | Converts manual stack adjustments into standard LLVM `alloca`. |
| `GEPLoadPass` | [lifter/analysis/CustomPasses.hpp:25-30]() | Optimizes `GetElementPtr` sequences for memory access. |
| `PromotePseudoMemory` | [lifter/analysis/CustomPasses.hpp:35-40]() | Lifts memory locations to registers where alias analysis permits. |
| `ResizeAllocatedStackPass`| [lifter/analysis/CustomPasses.hpp:45-50]() | Adjusts stack frame sizes based on actual usage. |

**Sources:** [lifter/core/LifterPipelineStages.hpp:75-82](), [lifter/analysis/CustomPasses.hpp:1-100]()

---

## Control Flow and Path Solving

The `PathSolver` is responsible for resolving indirect jumps and conditional branches.

### Path Resolution Logic
* **`solvePath()`**: Takes a destination `Value*` and attempts to resolve it to a concrete address or a set of possible targets [lifter/analysis/PathSolver.ipp:10-50]().
* **`computePossibleValues()`**: Uses LLVM's `ConstantRange` and `KnownBits` to bound symbolic values [lifter/analysis/PathSolver.ipp:100-150]().
* **Worklist**: Discovered branch targets are added to `unvisitedBlocks` in the `lifterClass` to be processed by the `runLiftWorklist` loop [lifter/core/LiftDriver.hpp:15-40]().

**Sources:** [lifter/analysis/PathSolver.h:1-50](), [lifter/analysis/PathSolver.ipp:1-200](), [lifter/core/LifterClass.hpp:155-190]()

---

## Data Flow: From Binary to IR

The following sequence diagram shows the interaction between major components during the lifting of a single basic block.

```mermaid
sequenceDiagram
    participant LD as LiftDriver
    participant LC as lifterConcolic
    participant DIS as Disassembler
    participant SEM as Semantics (IPP)
    participant PS as PathSolver
    participant GEP as GEPTracker

    LD->>LC: liftBasicBlockFromAddress(addr)
    loop Until Branch/Ret
        LC->>DIS: disassemble(addr)
        DIS-->>LC: MergenDisassembledInstruction
        LC->>SEM: liftInstructionSemantics()
        SEM->>GEP: GetMemoryValue / SetMemoryValue
        SEM->>LC: GetRegisterValue / SetRegisterValue
    end
    SEM->>PS: solvePath(branch_dest)
    PS-->>LD: addUnvisitedAddr(new_targets)
```

**Sources:** [lifter/core/LiftDriver.hpp:9-40](), [lifter/semantics/Semantics.ipp:45-125](), [lifter/core/LifterClass.hpp:358-411]()

---

# Page: Build and Installation

# Build and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/windows-build.yml](.github/workflows/windows-build.yml)
- [Dockerfile](Dockerfile)
- [cmake/FindIced-Wrapper.cmake](cmake/FindIced-Wrapper.cmake)
- [cmake/FindLLVM-Wrapper.cmake](cmake/FindLLVM-Wrapper.cmake)
- [cmake/cmkr.cmake](cmake/cmkr.cmake)
- [docs/BUILDING.md](docs/BUILDING.md)
- [lifter/core/RuntimeImageContext.hpp](lifter/core/RuntimeImageContext.hpp)

</details>



This document provides detailed instructions for building and installing Mergen, a binary lifter that translates x86/x64 assembly to LLVM IR. The page covers Docker-based builds, native installation procedures, and the internal CMake helper modules that manage dependency resolution.

## Overview of Build System

Mergen uses a modern C++ build stack. The project configuration is authored in `cmake.toml`, which is processed by `cmkr` to generate the standard `CMakeLists.txt` file [docs/BUILDING.md:88-91](). The build system depends on LLVM 18 and supports two primary disassembler backend variants.

### Build Variants

1.  **iced variant**: Uses the `iced-x86` disassembler via a Rust FFI layer (`icpped_rust`). This is the preferred development backend [docs/BUILDING.md:5-7](). It requires a Rust toolchain and Cargo [docs/BUILDING.md:13]().
2.  **zydis variant**: Uses the Zydis library. This serves as a fallback or for environments where Rust is not available [docs/BUILDING.md:25-26]().

**Build Configuration Flow Diagram**

```mermaid
flowchart TB
    subgraph "Configuration Stage"
        cmake_toml["cmake.toml"]
        cmkr_cmake["cmake/cmkr.cmake"]
        cmkr_tool["cmkr executable"]
        
        cmake_toml -->|"input to"| cmkr_tool
        cmkr_cmake -->|"bootstraps"| cmkr_tool
        cmkr_tool -->|"generates"| CMakeLists["CMakeLists.txt"]
    end
    
    subgraph "Dependency Resolution"
        CMakeLists -->|"includes"| FindIced["cmake/FindIced-Wrapper.cmake"]
        CMakeLists -->|"includes"| FindLLVM["cmake/FindLLVM-Wrapper.cmake"]
        
        FindIced -->|"check"| CargoCheck{"Cargo found?"}
        CargoCheck -->|"Yes"| IcedTarget["target: iced_x86 (Rust)"]
        CargoCheck -->|"No / Forced"| ZydisFetch["FetchContent: Zydis"]
    end
    
    subgraph "Build Targets"
        IcedTarget --> lifter["executable: lifter"]
        ZydisFetch --> lifter
        FindLLVM -->|"link"| LLVMWrapper["LLVM-Wrapper"]
        LLVMWrapper --> lifter
        lifter --> microtests["executable: rewrite_microtests"]
    end
```

Sources: [cmake/cmkr.cmake:1-172](), [cmake/FindIced-Wrapper.cmake:1-59](), [docs/BUILDING.md:88-91]()

## Prerequisites

### Common Requirements
| Requirement | Version | Notes |
| :--- | :--- | :--- |
| **CMake** | 3.16+ | Required for project configuration |
| **LLVM** | 18.x | Must point `LLVM_DIR` to `LLVMConfig.cmake` [docs/BUILDING.md:52-53]() |
| **C++ Compiler** | Clang 18 | `clang-cl` on Windows, `clang++-18` on Linux [docs/BUILDING.md:6]() |
| **Ninja** | Latest | Recommended build generator [docs/BUILDING.md:9-10]() |

### Variant-Specific Requirements
*   **iced**: Requires Rust/Cargo on `PATH` [docs/BUILDING.md:13]().
*   **zydis**: No extra tools; Zydis is fetched via CMake `FetchContent`.

Sources: [docs/BUILDING.md:8-14](), [Dockerfile:3-17]()

## Docker-based Installation

The provided `Dockerfile` is a multi-stage-capable build environment that can export the final binary to the host system [docs/BUILDING.md:65-66]().

### Building the Image
The build variant is controlled via the `INSTALL_RUST` build argument [Dockerfile:19]().

```bash
# Build with Iced (Default)
docker build --build-arg INSTALL_RUST=true -t mergen:iced .

# Build with Zydis
docker build --build-arg INSTALL_RUST=false -t mergen:zydis .
```

### Extracting the Binary
The default command of the container copies the built `lifter` to an `/output` volume [Dockerfile:41]().

```bash
mkdir -p output
docker run --rm -v "$PWD/output":/output mergen:iced
```

Sources: [Dockerfile:1-42](), [docs/BUILDING.md:65-72]()

## Native Installation

### Windows (Preferred Development Flow)
Mergen is primarily developed on Windows using `clang-cl` [docs/BUILDING.md:5-6](). Helper scripts are provided in `scripts/dev/` to automate configuration.

1.  **Configure**: Run `scripts\dev\configure_iced.cmd` (or `zydis`).
2.  **Build**: Run `scripts\dev\build_iced.cmd` [docs/BUILDING.md:17-18]().

The scripts utilize `cmkr` to generate the build directory and then invoke `cmake --build` [docs/BUILDING.md:80-85]().

### Linux
1.  Install LLVM 18 using the official `llvm.sh` script [Dockerfile:14-16]().
2.  Set environment variables: `CC=clang-18`, `CXX=clang++-18` [Dockerfile:32-33]().
3.  Run CMake:
    ```bash
    cmake -G Ninja -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build -j $(nproc)
    ```

Sources: [docs/BUILDING.md:5-31](), [Dockerfile:28-37]()

## CMake Helper Modules

Mergen uses specialized wrapper modules in the `cmake/` directory to handle complex dependency logic.

### FindIced-Wrapper.cmake
This module manages the selection between Iced and Zydis [cmake/FindIced-Wrapper.cmake:1-3]().
*   **Logic**: It searches for `cargo` [cmake/FindIced-Wrapper.cmake:31](). If found, it uses `Corrosion` to import the Rust crate `icpped_rust` [cmake/FindIced-Wrapper.cmake:53-55]().
*   **Fallback**: If `cargo` is missing or `BUILD_WITH_ZYDIS` is ON, it sets `ICED_NOT_FOUND` and falls back to Zydis [cmake/FindIced-Wrapper.cmake:5-11]().

### FindLLVM-Wrapper.cmake
Creates an `INTERFACE IMPORTED` target named `LLVM-Wrapper` [cmake/FindLLVM-Wrapper.cmake:41]().
*   It handles the differences between linking against a single `LLVM.dylib` vs. individual static libraries [cmake/FindLLVM-Wrapper.cmake:50-54]().
*   It automatically defines `NOMINMAX` on Windows to prevent header conflicts [cmake/FindLLVM-Wrapper.cmake:45-47]().

Sources: [cmake/FindIced-Wrapper.cmake:1-59](), [cmake/FindLLVM-Wrapper.cmake:1-60]()

## Continuous Integration (CI/CD)

The project employs GitHub Actions for automated validation across both backends.

### CI Matrix Strategy
The pipeline runs on `windows-latest` and `ubuntu-latest`, testing both `iced` and `zydis` variants [.github/workflows/windows-build.yml:12-27]().

**CI Pipeline Data Flow**

```mermaid
flowchart LR
    subgraph "CI Triggers"
        push["Push to Main"]
        pr["Pull Request"]
    end
    
    subgraph "Matrix: [iced, zydis]"
        setup["Setup Rust (if iced)"]
        llvm["Resolve LLVM 18"]
        conf["Run scripts/dev/configure_*.cmd"]
        build["Run scripts/dev/build_*.cmd"]
    end
    
    subgraph "Artifacts"
        bin["lifter.exe"]
        test_bin["rewrite_microtests.exe"]
    end
    
    push --> setup
    pr --> setup
    setup --> llvm
    llvm --> conf
    conf --> build
    build --> bin
    build --> test_bin
```

### Verification
After a build, the CI (and developers) should run the validation suite:
*   `python test.py quick`: Runs a fast sanity check [docs/BUILDING.md:37]().
*   `python test.py micro --check-flags`: Validates CPU flag semantics [docs/BUILDING.md:45]().

Sources: [.github/workflows/windows-build.yml:1-136](), [.github/workflows/docker-image.yml:1-48](), [docs/BUILDING.md:33-50]()

---

# Page: Core Lifting System

# Core Lifting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)

</details>



This document describes the core binary lifting process in Mergen: how x86/x86-64 machine code is transformed into LLVM IR. It covers the entry points, lifting loop, instruction processing pipeline, and the template-based lifter architecture.

For information about the lifter entry points and orchestration, see [Lifter Entry Points](#2.1). For details on the template-based architecture and state management, see [lifterClass Architecture](#2.2). For specific instruction semantics, see [Instruction Semantics](#2.3). For disassembler backend details, see [Disassembler Backends](#2.4). For binary file parsing and PE integration, see [Binary File Parsing](#2.5).

## Overview

The core lifting system orchestrates the conversion of binary instructions into LLVM IR through a multi-stage pipeline:

```mermaid
graph TD
    MAIN["main()"]
    APP["LifterApplication::run()"]
    PIPE["runLifterPipeline()"]
    LIFTBB["liftBasicBlockFromAddress()"]
    LIFTADDR["liftAddress()"]
    DISASM["runDisassembler()"]
    LIFTSEM["liftInstructionSemantics()"]
    IR["LLVM IR"]
    
    MAIN --> |"instantiates"| APP
    APP --> PIPE
    PIPE --> |"for each unvisited block"| LIFTBB
    LIFTBB --> |"while !finished"| LIFTADDR
    LIFTADDR --> DISASM
    DISASM --> |"MergenDisassembledInstruction"| LIFTSEM
    LIFTSEM --> |"generates"| IR
    
    PIPE --> |"configures"| POLICY["MemoryPolicy"]
    PIPE --> |"loads"| FILE["FileReader"]
    
    style MAIN fill:#f9f9f9
    style LIFTSEM fill:#f9f9f9
    style IR fill:#f9f9f9
```

**Diagram: Core Lifting Pipeline**

The pipeline begins with `main()`, which initializes the `LifterApplication` and invokes the lifting pipeline. The pipeline processes each basic block by iteratively lifting instructions until control flow changes. Each instruction is disassembled, semantically lifted to LLVM IR, and architectural state is updated accordingly.

Sources: [lifter/core/Lifter.cpp:21-48](), [lifter/core/LifterApplication.hpp:51-95](), [lifter/core/LifterPipeline.hpp:14-55]()

## Entry Points

### Lifter Orchestration

The system entry point is located in `lifter/core/Lifter.cpp`, which utilizes `LifterApplication` to handle command-line argument parsing and execution flow.

| Component | File | Responsibility |
|-----------|------|----------------|
| **main()** | [lifter/core/Lifter.cpp:21-48]() | Entry point, initializes `LifterApplication`. |
| **LifterApplication** | [lifter/core/LifterApplication.hpp:20-100]() | Orchestrates the lifter execution, manages global state, and handles CLI. |
| **runLifterPipeline** | [lifter/core/LifterPipeline.hpp:14-55]() | The primary driver function that executes the lifting stages. |

For details, see [Lifter Entry Points](#2.1).

## Lifter Class Architecture

### Template-Based Design

Mergen uses a CRTP (Curiously Recurring Template Pattern) for its lifter implementation to achieve compile-time polymorphism without virtual function overhead.

```mermaid
graph TD
    BASE["lifterClassBase&lt;Derived, Mnemonic, Register, DisassemblerBase&gt;"]
    CON["lifterConcolic&lt;&gt;"]
    SYM["lifterSymbolic&lt;&gt;"]
    
    CONCEPT["lifterConcept"]
    
    BASE --> |"CRTP inheritance"| CON
    BASE --> |"CRTP inheritance"| SYM
    CONCEPT -.-> |"validates"| BASE
    
    DISASM1["ZydisDisassembler"]
    DISASM2["IcedDisassembler"]
    
    BASE --> |"template param"| DISASM1
    BASE --> |"template param"| DISASM2
    
    style BASE fill:#f9f9f9
```

**Diagram: Lifter Class Hierarchy**

The base class `lifterClassBase` [lifter/core/LifterClass.hpp:227-260]() defines the common interface, while `lifterConcolic` and `lifterSymbolic` provide specific implementations for state management and control flow exploration.

For details, see [lifterClass Architecture](#2.2).

## Instruction Processing

### Semantic Lifting

Instructions are decoded into a `MergenDisassembledInstruction` format and then dispatched to semantic lifting functions. Mergen supports over 140 x86-64 opcodes, organized by category:

- **Arithmetic**: `add`, `sub`, `mul`, `div` [lifter/semantics/Semantics_Arithmetic.ipp:1-200]()
- **Bitwise**: `and`, `or`, `xor`, `shl`, `shr` [lifter/semantics/Semantics_Bitwise.ipp:1-150]()
- **Control Flow**: `jmp`, `call`, `ret`, `jcc` [lifter/semantics/Semantics_ControlFlow.ipp:1-300]()

The dispatch mechanism uses the `x86_64_opcodes.x` macro system to map mnemonics to `lift_` functions [lifter/core/Semantics.h:1-50]().

For details, see [Instruction Semantics](#2.3).

## Disassembler Backends

Mergen abstracts the underlying disassembly engine through the `CommonDisassembler` interface [lifter/disasm/CommonDisassembler.hpp:10-45](). It supports two primary backends:

1. **Zydis**: High-performance x86/x86-64 disassembler [lifter/disasm/ZydisDisassembler.hpp:15-80]().
2. **Iced**: Modern x86/x86-64 disassembler, integrated via a Rust FFI layer (`icpped_rust`) [lifter/disasm/IcedDisassembler.hpp:12-75]().

For details, see [Disassembler Backends](#2.4).

## Binary File Parsing

Binary analysis begins with parsing the input PE file. Mergen uses the `linux-pe` library to navigate headers and sections.

- **FileReader**: Handles raw file I/O and RVA-to-offset mapping [lifter/memory/FileReader.hpp:10-60]().
- **RuntimeImageContext**: Manages the virtual memory layout of the loaded image [lifter/core/RuntimeImageContext.hpp:15-55]().
- **Auto-Outlining**: PE exports and `.pdata` exception directories are parsed to automatically configure the function inlining policy [lifter/core/LifterStages.hpp:35-147]().

For details, see [Binary File Parsing](#2.5).

Sources: [lifter/core/LifterClass.hpp:227-260](), [lifter/core/LifterStages.hpp:35-147](), [lifter/core/LifterPipeline.hpp:14-55](), [lifter/disasm/CommonDisassembler.hpp:10-45](), [lifter/memory/FileReader.hpp:10-60]()

---

# Page: Lifter Entry Points

# Lifter Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/LiftDiagnostics.hpp](lifter/core/LiftDiagnostics.hpp)
- [lifter/core/LiftDriver.hpp](lifter/core/LiftDriver.hpp)
- [lifter/core/Lifter.cpp](lifter/core/Lifter.cpp)
- [lifter/core/LifterApplication.hpp](lifter/core/LifterApplication.hpp)
- [lifter/core/LifterPipeline.hpp](lifter/core/LifterPipeline.hpp)
- [lifter/core/LifterPipelineStages.hpp](lifter/core/LifterPipelineStages.hpp)
- [lifter/core/Utils.cpp](lifter/core/Utils.cpp)
- [lifter/core/Utils.h](lifter/core/Utils.h)
- [lifter/semantics/Semantics.ipp](lifter/semantics/Semantics.ipp)
- [lifter/semantics/Semantics_ControlFlow.ipp](lifter/semantics/Semantics_ControlFlow.ipp)
- [testcases/rewrite_smoke/calc_sum_to_n.c](testcases/rewrite_smoke/calc_sum_to_n.c)

</details>



This page documents the main entry points and orchestration logic of the Mergen lifter. It covers the transition from command-line execution to the core lifting pipeline, including the initialization of the LLVM environment, binary analysis, and the worklist-driven basic block lifting loop.

## Overview of Orchestration

The lifting process is organized into a hierarchical structure that separates CLI handling, application logic, and the core lifting pipeline.

```mermaid
graph TD
    subgraph "CLI Layer"
        Main["main() [Lifter.cpp]"]
        ArgParse["argparser::parseArguments()"]
    end

    subgraph "Application Layer"
        App["runLifterApplication() [LifterApplication.hpp]"]
        Init["InitFunction_and_LiftInstructions() [Lifter.cpp]"]
    end

    subgraph "Pipeline Layer"
        Pipe["runLifterPipeline() [LifterPipeline.hpp]"]
        Worklist["runLiftWorklist() [LiftDriver.hpp]"]
    end

    Main --> ArgParse
    Main --> App
    App --> Init
    Init --> Pipe
    Pipe --> Worklist
```

Sources: [lifter/core/Lifter.cpp:55-124](), [lifter/core/LifterApplication.hpp:12-45](), [lifter/core/LifterPipeline.hpp:9-33]()

## Program Entry Point

The `main()` function in `Lifter.cpp` is the primary entry point. Its responsibilities include:

1.  **Argument Parsing**: Invokes `argparser::parseArguments` to handle flags like `--enable-debug`, `--outline`, and positional arguments for the binary path and start address [lifter/core/Lifter.cpp:62-70]().
2.  **Global Initialization**: Starts the global performance timer and enables debugging streams if requested [lifter/core/Lifter.cpp:77-89]().
3.  **Application Dispatch**: Forwards execution to `runLifterApplication`, passing a lambda that encapsulates the initialization and lifting logic [lifter/core/Lifter.cpp:119-123]().

### Lifter Application Orchestration
Defined in `LifterApplication.hpp`, `runLifterApplication` manages the high-level lifecycle:
*   Validates the presence of required arguments (binary path and start address) [lifter/core/LifterApplication.hpp:15-18]().
*   Reads the target binary into a `std::vector<uint8_t>` [lifter/core/LifterApplication.hpp:28-30]().
*   Executes the provided `liftEntry` function (usually `InitFunction_and_LiftInstructions`) [lifter/core/LifterApplication.hpp:32-33]().
*   Reports total execution time upon completion [lifter/core/LifterApplication.hpp:37-43]().

Sources: [lifter/core/Lifter.cpp:55-124](), [lifter/core/LifterApplication.hpp:1-46]()

## Initialization and Pipeline Setup

The function `InitFunction_and_LiftInstructions` bridges the application logic to the technical lifting pipeline.

1.  **Context Preparation**: Calls `prepareLifterStageContext` to initialize the `lifterConcolic` instance, LLVM Module, and `RuntimeImageContext` [lifter/core/Lifter.cpp:38-39]().
2.  **Policy Configuration**: Configures the `inlinePolicy` with any user-provided outline addresses [lifter/core/Lifter.cpp:45-47]().
3.  **Pipeline Execution**: Invokes `runLifterPipeline` to begin the multi-stage transformation process [lifter/core/Lifter.cpp:49-50]().

### The Lifter Pipeline
The `runLifterPipeline` function in `LifterPipeline.hpp` defines the sequence of operations:
*   **PE Setup**: Prepares runtime paged memory based on image headers [lifter/core/LifterPipeline.hpp:13-16]().
*   **Signature Search**: Executes `runSignatureStage` to identify known library functions via Aho-Corasick patterns [lifter/core/LifterPipeline.hpp:18-20]().
*   **Core Lift**: Invokes `runLiftWorklist` to perform the actual disassembly and IR generation [lifter/core/LifterPipeline.hpp:25-27]().
*   **Output Generation**: Calls `emitLiftOutputs` to finalize the LLVM function, run optimization passes, and write `.ll` and `.json` diagnostics [lifter/core/LifterPipelineStages.hpp:64-103]().

Sources: [lifter/core/Lifter.cpp:34-52](), [lifter/core/LifterPipeline.hpp:9-33](), [lifter/core/LifterPipelineStages.hpp:1-103]()

## Basic Block Worklist Loop

The core of the lifting process is the worklist loop in `runLiftWorklist` (defined in `LiftDriver.hpp`). Unlike a simple linear disassembler, Mergen uses a worklist to explore all reachable code paths discovered during lifting.

```mermaid
flowchart TD
    Start["runLiftWorklist()"] --> GetAddr{"getUnvisitedAddr()"}
    GetAddr -- "Empty" --> End["Lifting Complete"]
    GetAddr -- "Next BB" --> LoadState["Load BB State (Backup)"]
    
    LoadState --> SpecCheck{"Is Speculative Bailout?"}
    SpecCheck -- "Yes" --> EmitOpaque["Emit Opaque Call + ABI Effects"]
    SpecCheck -- "No" --> SetInsert["Set LLVM Insert Point"]
    
    EmitOpaque --> SetInsert
    SetInsert --> LiftBB["liftBasicBlockFromAddress()"]
    LiftBB --> GetAddr
```

### Worklist Logic
*   **Discovery**: As `liftBasicBlockFromAddress` encounters branches or calls, new addresses are added to the lifter's internal worklist [lifter/core/LiftDriver.hpp:11]().
*   **State Restoration**: Before lifting a block, the lifter restores the symbolic state (registers/flags) associated with that block's entry point using `load_backup` or `load_generalized_backup` [lifter/core/LiftDriver.hpp:18-22]().
*   **Speculative Bailout Handling**: If a speculative inline attempt exceeded its budget, the worklist handler detects the `bailedOut` state. It emits an opaque `CreateCall` to represent the callee and applies ABI effects before continuing the return path [lifter/core/LiftDriver.hpp:30-56]().
*   **Execution**: `liftBasicBlockFromAddress` iterates through instructions in the block until a terminating instruction (jump, return, or exception) is reached [lifter/core/LiftDriver.hpp:66]().

Sources: [lifter/core/LiftDriver.hpp:7-88](), [lifter/semantics/Semantics.ipp:126-223]()

## Component Interactions

The following diagram associates system roles with specific code entities involved in the entry and orchestration flow.

```mermaid
classDiagram
    class main {
        <<Function>>
        Lifter.cpp
    }
    class runLifterApplication {
        <<Template Function>>
        LifterApplication.hpp
    }
    class lifterConcolic {
        <<Class>>
        LifterClass_Concolic.hpp
    }
    class runLiftWorklist {
        <<Inline Function>>
        LiftDriver.hpp
    }
    class liftBasicBlockFromAddress {
        <<Method>>
        LifterClass.hpp
    }

    main ..> runLifterApplication : calls
    runLifterApplication ..> runLifterPipeline : triggers
    runLifterPipeline ..> runLiftWorklist : executes
    runLiftWorklist ..> lifterConcolic : manipulates state
    runLiftWorklist ..> liftBasicBlockFromAddress : processes instructions
```

Sources: [lifter/core/Lifter.cpp:55-124](), [lifter/core/LifterApplication.hpp:12-45](), [lifter/core/LiftDriver.hpp:7-67](), [lifter/core/LifterPipeline.hpp:9-33]()

---

# Page: lifterClass Architecture

# lifterClass Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [cmake.toml](cmake.toml)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)

</details>



## Purpose and Overview

The `lifterClass` is the core component of Mergen's binary lifting system, responsible for translating x86/x64 assembly instructions into LLVM IR. It handles instruction semantics, register management, flag manipulation, and memory operations during the lifting process. This class acts as the bridge between the disassembled machine code and high-level LLVM IR representation.

Mergen utilizes a template-based architecture centered around the **Curiously Recurring Template Pattern (CRTP)** to provide specialized lifting strategies (Concolic vs. Symbolic) while sharing a massive common semantic codebase.

Sources: [lifter/core/LifterClass.hpp:236-260](), [lifter/core/LifterClass_Concolic.hpp:12-25]()

## CRTP and Template Architecture

The lifting engine is split into a base class template and specialized implementations. This allows the compiler to devirtualize calls to state-management functions, significantly improving performance during the lifting of millions of instructions.

```mermaid
graph TD
    subgraph "Template Hierarchy"
        Base["lifterClassBase&lt;Derived, Mnemonic, Register, DisassemblerBase&gt;"]
        Concolic["lifterConcolic&lt;Mnemonic, Register, DisassemblerBase&gt;"]
        Symbolic["lifterSymbolic&lt;Mnemonic, Register, DisassemblerBase&gt;"]
    end

    subgraph "Code Entities"
        Semantics["Semantics.ipp (Shared Logic)"]
        RegMgr["RegisterManager.hpp"]
        ABI["AbiCallContract.hpp"]
    end

    Concolic -- "Inherits (CRTP)" --> Base
    Symbolic -- "Inherits (CRTP)" --> Base
    Base -- "Includes" --> Semantics
    Base -- "Uses" --> RegMgr
    Base -- "Uses" --> ABI
```

### Specialized Implementations
1.  **lifterConcolic**: The primary implementation used for deobfuscation. It maintains a concrete execution state alongside symbolic IR generation, allowing it to resolve opaque predicates and indirect branches using a `PathSolver`. [lifter/core/LifterClass_Concolic.hpp:12-40]()
2.  **lifterSymbolic**: A pure symbolic lifter used for static analysis where concrete values are unavailable or unnecessary. [lifter/core/LifterClass_Symbolic.hpp:10-25]()

Sources: [lifter/core/LifterClass.hpp:236-265](), [lifter/core/LifterClass_Concolic.hpp:12-15](), [lifter/core/LifterClass_Symbolic.hpp:10-12]()

## Core Components and State Management

The `lifterClassBase` maintains the architectural state of the virtual CPU and the LLVM environment.

| Component | Type | Purpose |
|-----------|------|---------|
| `builder` | `IRBuilder<InstSimplifyFolder>&` | LLVM IR builder with an integrated simplification folder for on-the-fly optimization. [lifter/core/LifterClass.hpp:278]() |
| `Registers` | `RegisterManager<Register>` | Manages CPU register state and sub-register aliasing (e.g., RAX vs EAX). [lifter/core/LifterClass.hpp:283]() |
| `FlagList` | `flagManager` | Manages CPU EFLAGS using a `LazyValue` system. [lifter/core/LifterClass.hpp:284]() |
| `instruction` | `MergenDisassembledInstruction` | The currently decoded instruction being lifted. [lifter/core/LifterClass.hpp:276]() |
| `cache` | `InstructionCache` | Deduplicates identical LLVM IR sequences within a block. [lifter/core/LifterClass.hpp:292]() |
| `inlinePolicy` | `FunctionInlinePolicy` | Determines if a `CALL` should be inlined or treated as an external call. [lifter/core/LifterClass.hpp:286]() |

Sources: [lifter/core/LifterClass.hpp:273-300]()

## LazyValue Flag System

To avoid generating heavy IR for x86 flags that are rarely consumed (e.g., Parity Flag), Mergen uses a `LazyValue` system. Instead of calculating every flag for every instruction, the lifter stores a `std::function` (the "calculation") in the `FlagList`.

```mermaid
sequenceDiagram
    participant S as Semantics (ADD)
    participant F as FlagList
    participant L as LazyValue (ZF)
    participant B as LLVM Builder

    S->>F: setFlag(ZF, computeZeroFlag(Result))
    Note over F,L: Stores lambda, no IR generated yet.
    
    ... Next Instruction (JZ) ...
    
    S->>F: getFlag(ZF)
    F->>L: get()
    L->>B: Execute Lambda (Create ICMP EQ 0)
    B-->>L: Return llvm::Value*
    L-->>F: Return llvm::Value*
    F-->>S: Use for Branch
```

- **`LazyValue::get()`**: Triggers the calculation if the value is missing. [lifter/core/LifterClass.hpp:206-213]()
- **`LazyValue::set()`**: Overwrites the lazy calculation with a concrete `llvm::Value*`. [lifter/core/LifterClass.hpp:216-219]()

Sources: [lifter/core/LifterClass.hpp:192-224](), [lifter/core/LifterClass.hpp:411-419]()

## InstructionCache

The `InstructionCache` is a `SmallDenseMap` based deduplication layer. It prevents the lifter from emitting redundant IR instructions for identical operations (e.g., multiple `MOV RAX, 0` or identical GEP calculations) within the same context.

- **`InstructionKey`**: A composite key containing operands and destination types. [lifter/core/LifterClass.hpp:54-99]()
- **`opcodeCaches`**: An array of maps indexed by LLVM opcode to allow fast lookups. [lifter/core/LifterClass.hpp:106]()

Sources: [lifter/core/LifterClass.hpp:101-152]()

## ABI Call Contract Framework

The lifter handles function calls through a formal ABI contract system defined in `AbiCallContract.hpp`. This system manages register clobbering and stack cleanup based on the detected calling convention.

### CallModelMode
- **`Compat`**: Preserves legacy behavior where volatile registers are not clobbered. Used for initial lifting of unknown code. [lifter/core/AbiCallContract.hpp:26]()
- **`Strict`**: Enforces ABI rules. Volatile registers (like `RAX`, `RCX`, `RDX` in Win64) are set to `undef` after a call, and memory is marked as potentially modified. [lifter/core/AbiCallContract.hpp:27]()

### SpeculativeCallInfo
When the lifter encounters a `CALL` to a constant address, it uses `SpeculativeCallInfo` to track the inlining budget and recursion depth. If the `inlinePolicy` allows, the lifter will "speculatively" inline the target function to resolve complex obfuscation patterns.

Sources: [lifter/core/AbiCallContract.hpp:13-51](), [lifter/core/LifterClass.hpp:330-345](), [lifter/core/LifterStages.hpp:33-57]()

## Data Flow: Lifting an Instruction

The `liftInstruction()` method in `lifterClassBase` orchestrates the flow from raw bytes to IR.

```mermaid
flowchart LR
    subgraph "Step 1: Decode"
        Bytes["Raw Bytes"] --> Disasm["CommonDisassembler"]
        Disasm --> Inst["MergenDisassembledInstruction"]
    end

    subgraph "Step 2: Semantics"
        Inst --> Dispatch["liftInstructionSemantics()"]
        Dispatch --> Macro["x86_64_opcodes.x"]
        Macro --> Specific["lift_ADD() / lift_MOV() / ..."]
    end

    subgraph "Step 3: State Update"
        Specific --> Regs["SetRegisterValue"]
        Specific --> Flags["setFlag (Lazy)"]
        Specific --> Mem["SetMemoryValue (GEPTracker)"]
    end
```

1.  **`runDisassembler()`**: Populates the `instruction` member using the configured backend (Zydis or Iced). [lifter/core/LifterClass.hpp:398-399]()
2.  **`liftInstructionSemantics()`**: Uses a large switch-case (often generated via macros) to call the specific `lift_` function. [lifter/core/LifterClass.hpp:639-783]()
3.  **Operand Resolution**: `GetOperandValue()` resolves registers, immediates, or memory displacements into `llvm::Value*`. [lifter/core/LifterClass.hpp:421-437]()

Sources: [lifter/core/LifterClass.hpp:398-405](), [lifter/core/LifterClass.hpp:639-784](), [lifter/semantics/Semantics.ipp:1-100]()

---

# Page: Instruction Semantics

# Instruction Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/LiftDriver.hpp](lifter/core/LiftDriver.hpp)
- [lifter/semantics/Semantics_ControlFlow.ipp](lifter/semantics/Semantics_ControlFlow.ipp)
- [lifter/semantics/Semantics_Misc.ipp](lifter/semantics/Semantics_Misc.ipp)
- [lifter/semantics/x86_64_opcodes.x](lifter/semantics/x86_64_opcodes.x)
- [lifter/test/test_vectors/oracle_vectors.json](lifter/test/test_vectors/oracle_vectors.json)
- [lifter/test/test_vectors/oracle_vectors_full_handlers.json](lifter/test/test_vectors/oracle_vectors_full_handlers.json)
- [scripts/rewrite/oracle_seed_vectors.json](scripts/rewrite/oracle_seed_vectors.json)

</details>



This page documents how x86-64 machine instructions are lifted into LLVM IR. It covers the instruction dispatch system, operand resolution, flag computation helpers, and the semantic lifting functions that translate individual instruction types. For information about the overall lifter architecture that invokes these semantics, see [2.2 Lifter Architecture](). For details on how disassembled instructions reach this layer, see [2.4 Disassembler Backends]().

## Instruction Dispatch System

Mergen uses a macro-based dispatch system to map instruction mnemonics to their corresponding lifting functions. The `x86_64_opcodes.x` file defines all supported instructions using the `OPCODE` macro.

Title: Instruction Dispatch Flow
```mermaid
graph TB
    MACRO["x86_64_opcodes.x<br/>OPCODE macro definitions"]
    EXPAND["Macro Expansion<br/>in liftInstructionSemantics"]
    DISPATCH["switch(instruction.mnemonic)"]
    
    LIFT_MOV["lift_mov()<br/>MOV, MOVZX, MOVSX, MOVSXD"]
    LIFT_ADD["lift_add_sub()<br/>ADD, SUB"]
    LIFT_JMP["lift_jmp()<br/>JMP"]
    LIFT_CALL["lift_call()<br/>CALL"]
    LIFT_RET["lift_ret()<br/>RET"]
    
    MACRO --> EXPAND
    EXPAND --> DISPATCH
    DISPATCH --> LIFT_MOV
    DISPATCH --> LIFT_ADD
    DISPATCH --> LIFT_JMP
    DISPATCH --> LIFT_CALL
    DISPATCH --> LIFT_RET
    
    LIFT_MOV --> OPERANDS["Operand Resolution<br/>GetIndexValue/SetIndexValue"]
    LIFT_ADD --> FLAGS["Flag Computation<br/>computeParityFlag, etc."]
```

**Macro Definition Format**

The `OPCODE` macro maps a function name to one or more mnemonics. Each line in [lifter/semantics/x86_64_opcodes.x:1-155]() follows the pattern:

```cpp
OPCODE(function_name, MNEMONIC1, MNEMONIC2, ...)
```

Examples:
- `OPCODE(mov, MOVZX, MOVSX, MOVSXD, MOV)`: All variants handled by `lift_mov()` [lifter/semantics/x86_64_opcodes.x:8]().
- `OPCODE(add_sub, ADD, SUB)`: Both ADD and SUB handled by `lift_add_sub()` [lifter/semantics/x86_64_opcodes.x:70]().
- `OPCODE(call, CALL)`: Handled by `lift_call()` [lifter/semantics/x86_64_opcodes.x:35]().

**Sources:** [lifter/semantics/x86_64_opcodes.x:1-155]().

## Operand Resolution

Before lifting semantics can execute, operands must be resolved from the disassembled instruction format into LLVM `Value*` objects. The lifter provides `GetIndexValue()` and `SetIndexValue()` methods that handle this abstraction.

Title: Operand Resolution Mapping
```mermaid
graph TB
    INST["MergenDisassembledInstruction<br/>instruction.types[]<br/>instruction.regs[]"]
    
    GET["GetIndexValue(index)<br/>Read operand at index"]
    SET["SetIndexValue(index, value)<br/>Write operand at index"]
    
    TYPE_CHECK{"Operand Type"}
    
    REG_READ["GetRegisterValue(reg)<br/>Read from register state"]
    MEM_READ["GetMemoryValue(addr, size)<br/>Read from memory tracker"]
    IMM_READ["ConstantInt::get(value)<br/>Create constant"]
    
    INST --> GET
    INST --> SET
    
    GET --> TYPE_CHECK
    
    TYPE_CHECK -->|"Register8/16/32/64"| REG_READ
    TYPE_CHECK -->|"Memory8/16/32/64"| MEM_READ
    TYPE_CHECK -->|"Immediate8/16/32/64"| IMM_READ
```

**Operand Type Mapping**

The `OperandType` enum defines how operands are interpreted. Semantic functions typically follow this pattern:

```cpp
// Read source operand (index 1)
auto Rvalue = GetIndexValue(1); // [lifter/semantics/Semantics_ControlFlow.ipp:7]()

// Apply transformations (e.g., sign extension for MOVSX)
if (instruction.mnemonic == Mnemonic::MOVSX) {
    Rvalue = createSExtFolder(Rvalue, targetType); // [lifter/semantics/Semantics_ControlFlow.ipp:13]()
}

// Write to destination (index 0)
SetIndexValue(0, Rvalue); // [lifter/semantics/Semantics_ControlFlow.ipp:51]()
```

**Sources:** [lifter/semantics/Semantics_ControlFlow.ipp:2-52]().

## Flag Computation

x86-64 instructions set CPU flags (CF, ZF, SF, OF, PF, DF) based on operation results. Mergen provides dedicated flag computation functions.

| Function | Purpose | Implementation Detail | Source |
|----------|---------|-----------------------|--------|
| `getFlag(FLAG_ZF)` | Retrieve Zero Flag | Returns `Value*` representing ZF | [lifter/semantics/Semantics_ControlFlow.ipp:59]() |
| `setFlag(FLAG_ZF, val)` | Update Zero Flag | Sets symbolic value for ZF | [lifter/semantics/Semantics_Misc.ipp:48]() |
| `computeParityFlag(res)` | Compute Parity | Generates IR for low-byte parity | [lifter/semantics/Semantics_Misc.ipp:52]() |

**Conditional Move (CMOVcc) Logic**
The `lift_cmovcc()` function implements complex flag combinations to determine if a move should occur [lifter/semantics/Semantics_ControlFlow.ipp:53-134]():
- **CMOVBE**: `CF | ZF` [lifter/semantics/Semantics_ControlFlow.ipp:74]().
- **CMOVL**: `SF ^ OF` [lifter/semantics/Semantics_ControlFlow.ipp:82]().
- **CMOVNLE**: `!(SF ^ OF) & !ZF` [lifter/semantics/Semantics_ControlFlow.ipp:95-97]().

**Sources:** [lifter/semantics/Semantics_ControlFlow.ipp:53-134](), [lifter/semantics/Semantics_Misc.ipp:48-53]().

## Semantic Lifting Categories

### Control Flow (Semantics_ControlFlow.ipp)

This category handles instructions that modify the instruction pointer or perform conditional data movement.

- **`lift_mov()`**: Handles standard moves, `MOVZX` (zero extension), and `MOVSX`/`MOVSXD` (sign extension) [lifter/semantics/Semantics_ControlFlow.ipp:2-52]().
- **`lift_call()`**: 
    - Fast path for IAT calls: Detects `call [rip+disp]` and resolves the import name [lifter/semantics/Semantics_ControlFlow.ipp:155-179]().
    - Indirect/Unknown calls: Emits an external `CreateCall` with ABI effects [lifter/semantics/Semantics_ControlFlow.ipp:203-219]().
    - Stack adjustment: Subtracts 4 or 8 from `RSP` based on architecture mode [lifter/semantics/Semantics_ControlFlow.ipp:142-145]().
- **`lift_cmovcc()`**: Uses `createSelectFolder` to choose between `src` and `dest` based on flag conditions [lifter/semantics/Semantics_ControlFlow.ipp:131]().

**Sources:** [lifter/semantics/Semantics_ControlFlow.ipp:1-220]().

### Miscellaneous and System (Semantics_Misc.ipp)

- **`lift_bextr()`**: Bit Field Extract (BMI1). Implements complex range clamping and masking to extract bits from a source [lifter/semantics/Semantics_Misc.ipp:2-53]().
- **`lift_movs_X()`**: String moves (`MOVSB/W/D/Q`).
    - Handles `REP` prefix by emitting a `createMemcpy` call [lifter/semantics/Semantics_Misc.ipp:100-109]().
    - Updates `RSI` and `RDI` based on the Direction Flag (`DF`) [lifter/semantics/Semantics_Misc.ipp:90-97]().
- **`lift_movdqa()` / `lift_movq()`**: Basic SSE/AVX data movement for XMM registers [lifter/semantics/Semantics_Misc.ipp:134-185]().

**Sources:** [lifter/semantics/Semantics_Misc.ipp:1-185]().

## Testing with Oracle Vectors

Mergen uses "Oracle Vectors" to validate that the lifted IR matches actual CPU behavior. These vectors are stored in JSON format and contain initial states and expected outcomes.

Title: Semantic Validation Data Flow
```mermaid
graph LR
    SEED["oracle_seed_vectors.json<br/>Initial Regs/Flags"]
    UNICORN["Unicorn Engine<br/>(CPU Emulator)"]
    FULL_VEC["oracle_vectors_full_handlers.json"]
    LIFTER["Mergen Lifter<br/>Semantic Handlers"]
    
    SEED --> UNICORN
    UNICORN --> FULL_VEC
    FULL_VEC --> LIFTER
    LIFTER --> VALIDATE["Compare LLVM Result<br/>vs Oracle Expected"]
```

**Oracle Case Example**
A typical test case for `add rax, rcx` [lifter/test/test_vectors/oracle_vectors.json:8-52]():
- **Initial**: `RAX=0x5`, `RCX=0x7`.
- **Expected**: `RAX=0xc`, `FLAG_PF=1`, `FLAG_ZF=0`.

This infrastructure ensures that arithmetic carry/overflow logic and parity computation are bit-accurate compared to hardware.

**Sources:** [lifter/test/test_vectors/oracle_vectors.json:1-324](), [scripts/rewrite/oracle_seed_vectors.json:1-315]().

## State Management during Lifting

The `LiftDriver` orchestrates the semantic handlers and manages the lifting worklist.

- **Speculative Bail-out**: If a call target cannot be inlined (e.g., budget exceeded), the driver emits an opaque call to `0xBA11ED` and continues lifting from the return address [lifter/core/LiftDriver.hpp:30-56]().
- **Block Restoration**: Uses `load_backup` or `load_generalized_backup` to restore register/flag states before lifting a new basic block [lifter/core/LiftDriver.hpp:18-22]().

**Sources:** [lifter/core/LiftDriver.hpp:1-88]().

---

# Page: Disassembler Backends

# Disassembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/cmkr.cmake;](cmake/cmkr.cmake;)
- [icpped_rust/.gitignore](icpped_rust/.gitignore)
- [icpped_rust/Cargo.lock](icpped_rust/Cargo.lock)
- [icpped_rust/Cargo.toml](icpped_rust/Cargo.toml)
- [icpped_rust/build.rs](icpped_rust/build.rs)
- [icpped_rust/src/lib.rs](icpped_rust/src/lib.rs)
- [lifter/core/LifterClass_Concolic.hpp](lifter/core/LifterClass_Concolic.hpp)
- [lifter/disasm/CommonDisassembler.hpp](lifter/disasm/CommonDisassembler.hpp)
- [lifter/disasm/IcedDisassembler.hpp](lifter/disasm/IcedDisassembler.hpp)
- [lifter/disasm/ZydisDisassembler.hpp](lifter/disasm/ZydisDisassembler.hpp)
- [lifter/test/TestInstructions.cpp](lifter/test/TestInstructions.cpp)

</details>



This page documents the disassembler abstraction layer and backend implementations in Mergen. The system provides a unified interface for instruction disassembly that can be backed by either the Zydis or Iced disassembler libraries, allowing compile-time selection of the disassembly engine while maintaining a consistent instruction representation throughout the lifter.

For information about how disassembled instructions are lifted to LLVM IR, see [Instruction Semantics](2.3). For binary file parsing that feeds raw bytes to the disassembler, see [Binary File Parsing](2.5).

---

## Architecture Overview

The disassembler backend system uses a three-layer architecture to decouple the lifting logic from specific disassembly libraries:

Title: Disassembler Backend Layers
```mermaid
graph TB
    subgraph "Lifter Layer"
        LIFTER["lifterClassBase<Derived, Mnemonic, Register>"]
        SEM["Semantics<br/>liftInstructionSemantics()"]
    end
    
    subgraph "Abstraction Layer"
        COMMON["CommonDisassembler.hpp"]
        INSTRUCT["MergenDisassembledInstructionBase"]
        CONCEPT["Disassembler Concept<br/>C++20 concept validation"]
        RUN["runDisassembler()"]
    end
    
    subgraph "Unified Types"
        MNEM_INT["CommonMnemonics.h"]
        REG_INT["CommonRegisters.h"]
        OPTYPE["OperandType enum"]
        PREFIX["InstructionPrefix enum"]
    end
    
    subgraph "Backend Specific"
        ZYDIS_IMPL["ZydisDisassembler"]
        ICED_IMPL["icedDisassembler"]
        
        ZYDIS_MNEM["ZydisMnemonic"]
        ICED_MNEM["IcedMnemonics"]
        
        ZYDIS_REG["ZydisRegister"]
        ICED_REG["IcedRegister"]
    end
    
    subgraph "External Libraries"
        ZYDIS_LIB["Zydis 4.1.0<br/>C Library"]
        ICED_LIB["Iced-x86<br/>Rust Library + C FFI"]
    end
    
    LIFTER --> RUN
    SEM --> RUN
    
    RUN --> CONCEPT
    CONCEPT --> INSTRUCT
    
    ZYDIS_IMPL --> INSTRUCT
    ICED_IMPL --> INSTRUCT
    
    INSTRUCT --> MNEM_INT
    INSTRUCT --> REG_INT
    INSTRUCT --> OPTYPE
    INSTRUCT --> PREFIX
    
    ZYDIS_IMPL --> ZYDIS_MNEM
    ZYDIS_IMPL --> ZYDIS_REG
    ICED_IMPL --> ICED_MNEM
    ICED_IMPL --> ICED_REG
    
    ZYDIS_IMPL --> ZYDIS_LIB
    ICED_IMPL --> ICED_LIB
```

**Purpose**: This architecture enables compile-time selection between Zydis (C-only) and Iced (requires Rust) while presenting a uniform `MergenDisassembledInstructionBase` format to the lifter. The abstraction eliminates disassembler-specific code from semantic lifting functions.

**Sources**: [lifter/disasm/CommonDisassembler.hpp:473-488](), [lifter/disasm/ZydisDisassembler.hpp:1-12](), [lifter/disasm/IcedDisassembler.hpp:1-15]()

---

## MergenDisassembledInstruction Format

The `MergenDisassembledInstructionBase` template struct (and its C-compatible counterpart `icedObj` or `MergenDisassembledInstructionBase` in Rust) provides a normalized representation of disassembled x86-64 instructions.

Title: Mergen Instruction Data Structure
```mermaid
graph LR
    subgraph "MergenDisassembledInstructionBase"
        direction TB
        
        MNEM["mnemonic: Mnemonic<br/>Instruction operation"]
        
        subgraph "Memory Operand"
            MEM_BASE["mem_base: uint8_t"]
            MEM_INDEX["mem_index: uint8_t"]
            MEM_SCALE["mem_scale: uint8_t"]
            MEM_DISP["mem_disp: uint64_t"]
        end
        
        subgraph "Operands (up to 4)"
            REGS["regs[4]: uint8_t<br/>Register IDs"]
            TYPES["types[4]: uint8_t<br/>OperandType IDs"]
        end
        
        IMM["immediate: uint64_t"]
        
        ATTR["attributes: uint8_t<br/>Prefixes (REP/LOCK)"]
        LEN["length: uint8_t<br/>Byte count"]
        COUNT["operand_count_visible: uint8_t"]
        STACK["stack_growth: uint8_t"]
    end
```

**Key Design Decisions**:
- **Memory operand simplification**: X86 allows only one explicit memory operand per instruction, so memory components are stored as scalars [lifter/disasm/IcedDisassembler.hpp:22-26]().
- **C/Rust ABI Compatibility**: The struct layout is strictly validated using `static_assert` in C++ [lifter/disasm/IcedDisassembler.hpp:48-60]() and `assert!(offset_of!...)` in Rust [icpped_rust/src/lib.rs:71-83]() to ensure zero-copy FFI.
- **Fixed operand array**: Maximum 4 operands with parallel `regs` and `types` arrays for efficient access [lifter/disasm/IcedDisassembler.hpp:30-31]().

**Sources**: [lifter/disasm/CommonDisassembler.hpp:432-469](), [lifter/disasm/IcedDisassembler.hpp:17-46](), [icpped_rust/src/lib.rs:41-67]()

### Operand Type Encoding

The `OperandType` enum distinguishes operand categories and sizes:

| OperandType | Size (bits) | Description |
|------------|-------------|-------------|
| `Invalid` | - | Uninitialized or error |
| `Register8` | 8 | 8-bit register (AL, BL, etc.) |
| `Register16` | 16 | 16-bit register (AX, BX, etc.) |
| `Register32` | 32 | 32-bit register (EAX, EBX, etc.) |
| `Register64` | 64 | 64-bit register (RAX, RBX, etc.) |
| `Memory8` | 8 | 8-bit memory reference |
| `Memory16` | 16 | 16-bit memory reference |
| `Memory32` | 32 | 32-bit memory reference |
| `Memory64` | 64 | 64-bit memory reference |
| `Immediate8` | 8 | 8-bit immediate value |
| `Immediate16` | 16 | 16-bit immediate value |
| `Immediate32` | 32 | 32-bit immediate value |
| `Immediate64` | 64 | 64-bit immediate value |

The `GetTypeSize()` helper function extracts bit width from `OperandType` values for use in IR generation [lifter/disasm/CommonDisassembler.hpp:35-67]().

---

## Backend Implementations

### Zydis Backend

The Zydis backend wraps the Zydis C library. It provides mapping functions to convert Zydis-specific enums to Mergen's common types.

- **Type Mapping**: `zydisTypeToMergenType` converts `ZydisOperandType` and size to the internal `OperandType` [lifter/disasm/ZydisDisassembler.hpp:20-74]().
- **Mnemonic Mapping**: `ConvertZydisToMergen2` maps the massive Zydis mnemonic enum to `Mergen::CommonMnemonics` [lifter/disasm/ZydisDisassembler.hpp:75-1433]().

**Sources**: [lifter/disasm/ZydisDisassembler.hpp:1-1433]()

### Iced Backend (Rust FFI)

The Iced backend utilizes a Rust-based wrapper (`icpped_rust`) to provide high-performance disassembly via the `iced-x86` crate.

Title: Iced Rust FFI Data Flow
```mermaid
graph LR
    subgraph "C++ (IcedDisassembler.hpp)"
        CPP_CALL["disas() FFI Call"]
        CPP_OBJ["icedObj (Buffer)"]
    end
    
    subgraph "Rust (icpped_rust/src/lib.rs)"
        RUST_ENTRY["pub extern C fn disas"]
        DECODER["iced_x86::Decoder"]
        MAPPER["convert_type_to_mergen()"]
        FILL["Populate MergenDisassembledInstructionBase"]
    end
    
    CPP_CALL --> RUST_ENTRY
    RUST_ENTRY --> DECODER
    DECODER --> MAPPER
    MAPPER --> FILL
    FILL --> CPP_OBJ
```

**FFI Implementation**:
- **Decoder**: The Rust `disas` function creates a `Decoder` with `DecoderOptions::NONE` and 64-bit mode [icpped_rust/src/lib.rs:206-210]().
- **Operand Conversion**: The `convert_type_to_mergen` function in Rust maps `iced_x86::OpKind` and `iced_x86::Register` sizes to the `OperandType` enum [icpped_rust/src/lib.rs:120-178]().
- **Jump Detection**: Helper functions like `is_relative_jump` and `has_near_branch` are used to categorize control flow instructions during disassembly [icpped_rust/src/lib.rs:95-118]().

**Sources**: [icpped_rust/src/lib.rs:1-250](), [lifter/disasm/IcedDisassembler.hpp:62-65]()

---

## Mnemonic and Register Normalization

Mergen uses a set of common headers to ensure that regardless of the backend, the lifter logic sees the same constants.

### Common Register Type

The `RegisterInternal` enum (and its aliases like `Mergen::IcedRegister` or `Mergen::ZydisRegister`) provides a normalized register namespace. Helper functions in `CommonDisassembler.hpp` provide logic for register aliasing:

- **`getBiggestEncoding`**: Resolves sub-registers (e.g., `EAX`, `AX`, `AL`) to their 64-bit parent (`RAX`) [lifter/disasm/CommonDisassembler.hpp:69-189]().
- **`getRegOfSize`**: Performs the inverse, finding the specific sub-register for a given bit size [lifter/disasm/CommonDisassembler.hpp:191-331]().
- **`getRegisterSize`**: Returns the bit-width of a specific register enum value [lifter/disasm/CommonDisassembler.hpp:333-418]().

**Sources**: [lifter/disasm/CommonDisassembler.hpp:69-418](), [lifter/core/LifterClass_Concolic.hpp:36-72]()

### InstructionPrefix Enumeration

The `InstructionPrefix` enum captures instruction prefixes that modify semantics:

| Prefix | Value | Semantics |
|--------|-------|-----------|
| `PREFIX_NONE` | 0 | No prefix |
| `PREFIX_REP` | 1 | Repeat (REP/REPE) |
| `PREFIX_REPNE` | 2 | Repeat Not Equal |
| `PREFIX_LOCK` | 3 | Atomic Bus Lock |

**Sources**: [icpped_rust/src/lib.rs:10-15](), [lifter/disasm/CommonDisassembler.hpp:420-427]()

---

## Build and Selection Logic

The choice of backend is controlled via CMake and C++ templates.

- **Conditional Compilation**: `LifterClass_Concolic.hpp` uses `#ifdef ICED_FOUND` to select between `Mergen::IcedRegister`/`Mnemonic` and `Mergen::ZydisRegister`/`Mnemonic` [lifter/core/LifterClass_Concolic.hpp:12-24]().
- **Rust Integration**: The `icpped_rust` crate uses `cbindgen` in its `build.rs` to generate the C header `iced_wrapper.h`, which is then consumed by the C++ Iced backend [icpped_rust/build.rs:10-16]().

**Sources**: [lifter/core/LifterClass_Concolic.hpp:11-31](), [icpped_rust/build.rs:1-22](), [icpped_rust/Cargo.toml:1-14]()

---

# Page: Binary File Parsing

# Binary File Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/FindIced-Wrapper.cmake](cmake/FindIced-Wrapper.cmake)
- [icpped_rust/src/lib.rs](icpped_rust/src/lib.rs)
- [lifter/core/RuntimeImageContext.hpp](lifter/core/RuntimeImageContext.hpp)
- [lifter/memory/FileReader.hpp](lifter/memory/FileReader.hpp)
- [scripts/review/run_review.py](scripts/review/run_review.py)
- [scripts/review/verify_plan.py](scripts/review/verify_plan.py)

</details>



## Purpose and Scope

This document describes the binary file parsing system in Mergen, which extracts structural information from PE (Portable Executable) files to support the lifting process. The system utilizes `FileReader.hpp` for core parsing logic, `RuntimeImageContext.hpp` for safe initialization and RVA mapping, and the `linux-pe` library for NT header definitions. These components provide address translation services between runtime addresses, Relative Virtual Addresses (RVAs), and file offsets, while also configuring the memory policy based on section characteristics.

For information about how parsed file data is used during instruction lifting, see [Lifter Entry Points](2.1). For details on how section characteristics determine memory policy configuration, see [Memory Policy System](3.2).

## Architecture Overview

The file parsing system uses a CRTP (Curiously Recurring Template Pattern) architecture to provide a unified interface for different PE file formats while enabling compile-time polymorphism. The system supports both 32-bit (x86) and 64-bit (x86-64) PE files.

```mermaid
graph TB
    subgraph "Template Base"
        BASE["FileReader&lt;Derived&gt;<br/>lifter/memory/FileReader.hpp"]
        CONCEPT["FileRead Concept<br/>Compile-time validation"]
    end
    
    subgraph "Concrete Implementations"
        X86["x86FileReader<br/>32-bit PE files"]
        X64["x86_64FileReader<br/>64-bit PE files"]
    end
    
    subgraph "Interface Methods"
        INIT["init(fileBase)<br/>Initialize from file buffer"]
        MODE["getMode()<br/>Returns X86 or X64"]
        ADDR["address_to_mapped_address(rva)<br/>RVA to file offset"]
        READ["readMemory(addr, count, out)<br/>Read from mapped address"]
    end
    
    subgraph "PE Structures (linux-pe)"
        DOS["win::dos_header_t<br/>DOS header"]
        NT["win::nt_headers_t&lt;mode&gt;<br/>NT headers"]
        SEC["win::section_header_t<br/>Section headers"]
    end
    
    CONCEPT -.->|validates| BASE
    BASE --> X86
    BASE --> X64
    
    X86 --> INIT
    X86 --> MODE
    X86 --> ADDR
    X86 --> READ
    
    X64 --> INIT
    X64 --> MODE
    X64 --> ADDR
    X64 --> READ
    
    X86 --> DOS
    X86 --> NT
    X86 --> SEC
    
    X64 --> DOS
    X64 --> NT
    X64 --> SEC
```

**Diagram: FileReader Class Hierarchy and Dependencies**

Sources: [lifter/memory/FileReader.hpp:12-22](), [lifter/memory/FileReader.hpp:35-41](), [lifter/memory/FileReader.hpp:43-68](), [lifter/memory/FileReader.hpp:70-124]()

### FileRead Concept

The `FileRead` concept enforces compile-time interface requirements for all `FileReader` implementations, ensuring that derived classes implement the necessary logic for initialization and address mapping.

```cpp
template <typename T>
concept FileRead = requires(T t) {
  { t.init_impl(std::declval<uint8_t*>()) } -> std::same_as<bool>;
  {
    t.address_to_mapped_address_impl(std::declval<uint64_t>())
  } -> std::same_as<uint64_t>;
};
```

Sources: [lifter/memory/FileReader.hpp:35-41]()

## Runtime Image Context

The `RuntimeImageContext` structure and its associated helper functions provide a robust way to validate a PE file before full parsing begins. This layer handles bounds checking and initial opcode extraction.

| Field | Type | Description |
|-------|------|-------------|
| `mode` | `arch_mode` | X86 (0) or X64 (1) [lifter/memory/FileReader.hpp:12]() |
| `imageBase` | `uint64_t` | Base address from Optional Header |
| `imageSize` | `uint64_t` | Size of image in memory |
| `rva` | `uint64_t` | Target RVA for the entry point |
| `fileOffset` | `uint64_t` | Resolved file offset for the entry point |
| `firstOpcodeByte` | `uint8_t` | First byte at the entry point (used for quick validation) |

Sources: [lifter/core/RuntimeImageContext.hpp:9-17]()

### Safe Context Creation

The `createRuntimeImageContext` function performs extensive validation of the PE structure, including DOS magic, NT signature, and section table bounds.

1. **DOS Validation**: Verifies `win::DOS_HDR_MAGIC` (MZ) [lifter/core/RuntimeImageContext.hpp:142-145]().
2. **NT Validation**: Verifies `win::NT_HDR_MAGIC` (PE\0\0) and checks for 32-bit vs 64-bit magic [lifter/core/RuntimeImageContext.hpp:164-177]().
3. **Section Bounds**: Uses `validateSectionTableBounds` to ensure the section table does not extend beyond the input buffer [lifter/core/RuntimeImageContext.hpp:75-95]().
4. **RVA Mapping**: Resolves the initial `runtimeAddress` to a file offset using `mapRvaToFileOffset` [lifter/core/RuntimeImageContext.hpp:98-132]().

## PE File Structure and Parsing

PE files are parsed using the `linux-pe` library headers. The `FileReader` implementations store a sorted vector of section headers to optimize RVA lookups.

```mermaid
graph TB
    subgraph "PE File Layout"
        DOS_HDR["DOS Header<br/>win::dos_header_t<br/>e_lfanew → NT headers"]
        NT_HDR["NT Headers<br/>win::nt_headers_t&lt;mode&gt;"]
        SEC_HDRS["Section Headers<br/>Array of win::section_header_t"]
    end
    
    subgraph "Section Header Fields"
        VIRT_SIZE["virtual_size<br/>Size in memory"]
        VIRT_ADDR["virtual_address<br/>RVA of section"]
        RAW_SIZE["size_raw_data<br/>Size on disk"]
        RAW_PTR["ptr_raw_data<br/>File offset"]
    end
    
    DOS_HDR -->|"e_lfanew"| NT_HDR
    NT_HDR -->|"get_sections()"| SEC_HDRS
    SEC_HDRS --> VIRT_SIZE
    SEC_HDRS --> VIRT_ADDR
    SEC_HDRS --> RAW_SIZE
    SEC_HDRS --> RAW_PTR
```

**Diagram: PE Structure Mapping**

Sources: [lifter/memory/FileReader.hpp:84-96](), [lifter/core/RuntimeImageContext.hpp:79-86]()

### Address Translation Logic

Address translation is central to the lifting process, mapping between runtime addresses, RVAs, and file offsets.

**RvaToFileOffset Algorithm:**
1. Use `std::upper_bound` on the `sections` vector to find the first section with a `virtual_address` greater than the target RVA [lifter/memory/FileReader.hpp:128-132]().
2. Decrement the iterator to get the candidate section [lifter/memory/FileReader.hpp:137]().
3. Verify the RVA falls within the section's `virtual_size` [lifter/memory/FileReader.hpp:138]().
4. Calculate the offset: `(rva - section.virtual_address) + section.ptr_raw_data` [lifter/memory/FileReader.hpp:139-142]().
5. Handle BSS: If the offset exceeds `size_raw_data`, the region is zero-filled and returns 0 or a null mapping [lifter/memory/FileReader.hpp:140-141]().

## Memory Reading and Wide Loads

The `readMemory_impl` function provides safe access to the underlying file buffer. It includes a specific guard against wide vector loads (SSE/AVX) that might exceed the capacity of a standard 64-bit integer return value.

```cpp
bool readMemory_impl(uint64_t addr, unsigned byteSize, uint64_t& value) {
  if (byteSize > sizeof(uint64_t)) {
    fprintf(stderr, "readMemory: wide load rejected (byteSize=%u > 8)\n", byteSize);
    return 0;
  }
  // ... mapping and memcpy logic ...
}
```

Sources: [lifter/memory/FileReader.hpp:155-162]()

## Integration with Inline Policy

The parsing of PE exports, imports, and `.pdata` (exception directory) is used to configure the `FunctionInlinePolicy`. 

- **Imports**: Identified via the Import Directory; calls to these are typically treated as external thunks and may be outlined or replaced with symbolic stubs.
- **Exports**: Used to identify potential entry points for the lifter worklist.
- **.pdata (X64)**: The Exception Directory contains `RUNTIME_FUNCTION` entries. These are parsed to determine function boundaries, which is critical for the "Outline" policy to decide where a function ends and whether a call target is an internal or external branch.

Sources: [lifter/memory/FileReader.hpp:13-22](), [lifter/core/RuntimeImageContext.hpp:117-128]()

## Summary of Key Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `FileReader<Derived>` | `lifter/memory/FileReader.hpp` | CRTP base for PE parsing and RVA translation [lifter/memory/FileReader.hpp:43]() |
| `x86FileReader` | `lifter/memory/FileReader.hpp` | Concrete implementation for 32-bit PE files [lifter/memory/FileReader.hpp:70]() |
| `RuntimeImageContext` | `lifter/core/RuntimeImageContext.hpp` | Validated snapshot of a PE file at a specific entry point [lifter/core/RuntimeImageContext.hpp:9]() |

Sources: [lifter/memory/FileReader.hpp:43](), [lifter/memory/FileReader.hpp:70](), [lifter/core/RuntimeImageContext.hpp:9]()

---

# Page: Memory Management System

# Memory Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/PathSolver.ipp](lifter/analysis/PathSolver.ipp)
- [lifter/memory/GEPTracker.ipp](lifter/memory/GEPTracker.ipp)
- [lifter/semantics/OperandUtils.ipp](lifter/semantics/OperandUtils.ipp)

</details>



## Purpose and Scope

The Memory Management System provides byte-level tracking of memory state and implements policies for distinguishing between symbolic (unknown) and concrete (known) memory regions. This system enables concolic execution by maintaining precise memory state information and optimizing memory operations through value reference tracking.

This document covers the overall architecture and integration of the memory management components. For implementation details of specific subsystems, see:
- [GEPTracker](#3.1) — Document GEPTracker's byte-level memory tracking: ValueByteReference, buffer management, addValueReference, retrieveCombinedValue, and solveLoad optimization in both the legacy lifter/GEPTracker.cpp and the refactored lifter/memory/GEPTracker.ipp
- [Memory Policy System](#3.2) — Explain MemoryPolicy architecture in lifter/memory/MemoryPolicy.hpp and MemoryPolicySetup.hpp, SYMBOLIC vs CONCRETE access modes, range configuration, and integration with PE section characteristics
- [Memory Operations](#3.3) — Document memory access patterns: GetMemoryValue, SetMemoryValue, LoadValueFromMemByBytes, StoreValueToMemByBytes, and createMemcpy as implemented in the lifterClass

## Overview

The memory management system consists of two primary components that work together to track and optimize memory accesses during binary lifting:

1.  **MemoryPolicy**: Defines which memory regions should be treated as symbolic (unknown values requiring symbolic execution) versus concrete (known values enabling constant propagation).
2.  **GEPTracker**: Maintains byte-level references to LLVM values, enabling reconstruction of values from partially overlapping stores and optimization of load operations.

These components integrate with the `lifterClass` to provide efficient memory state tracking while supporting both symbolic and concrete execution modes.

**Sources:** [lifter/memory/MemoryPolicy.hpp:1-245](), [lifter/memory/GEPTracker.ipp:1-190]()

## System Architecture

```mermaid
graph TB
    subgraph "Lifter Integration [LifterClass.hpp]"
        LIFTER["lifterClassBase&lt;Derived&gt;"]
        GETMEM["GetMemoryValue()"]
        SETMEM["SetMemoryValue()"]
        LOAD["LoadValueFromMemByBytes()"]
        STORE["StoreValueToMemByBytes()"]
    end
    
    subgraph "Memory Policy Layer [MemoryPolicy.hpp]"
        MP_BASE["MemoryPolicyBase&lt;Derived&gt;"]
        MP_DYN["MemoryPolicyDynamic"]
        MP_SYM["MemoryPolicyFullySymbolic"]
        MP_CON["MemoryPolicyFullyConcrete"]
        
        MP_BASE --> MP_DYN
        MP_BASE --> MP_SYM
        MP_BASE --> MP_CON
    end
    
    subgraph "Memory Access Control"
        MODE["MemoryAccessMode<br/>SYMBOLIC | CONCRETE"]
        RANGE["MemoryRange"]
        
        GET_MODE["getAccessMode(address)"]
        IS_RANGE["isRangeFullyCovered(start, end, mode)"]
    end
    
    subgraph "GEP Tracking Layer [GEPTracker.ipp]"
        TRACKER["GEPTracker logic"]
        BUFFER["buffer: DenseMap&lt;uint64_t, ValueByteReference&gt;"]
    end
    
    subgraph "Value Reference System"
        VBR["ValueByteReference<br/>value: Value*<br/>byteOffset: uint8_t"]
        VBRR["ValueByteReferenceRange"]
    end
    
    subgraph "Core Operations"
        ADD_REF["addValueReference(value, address)"]
        RETRIEVE["retrieveCombinedValue(address, byteCount)"]
        SOLVE["solveLoad(load, ptr, size)"]
        MEMCPY["createMemcpy(src, dest, size)"]
    end
    
    LIFTER --> MP_DYN
    LIFTER --> TRACKER
    
    GETMEM --> SOLVE
    SETMEM --> ADD_REF
    LOAD --> RETRIEVE
    STORE --> ADD_REF
    
    MP_DYN --> MODE
    MP_DYN --> RANGE
    
    BUFFER --> VBR
    RETRIEVE --> VBRR
    
    ADD_REF --> BUFFER
    RETRIEVE --> BUFFER
    RETRIEVE --> GET_MODE
    SOLVE --> RETRIEVE
    MEMCPY --> BUFFER
```

**Diagram: Memory Management System Architecture**

This diagram shows how the memory policy and GEP tracking layers integrate with the lifter. The `MemoryPolicyBase` uses CRTP to provide implementations, with `MemoryPolicyDynamic` being the primary variant. The `GEPTracker` logic maintains byte-level references in the `buffer` and uses the `MemoryPolicy` to determine optimization strategies.

**Sources:** [lifter/memory/MemoryPolicy.hpp:41-74](), [lifter/memory/MemoryPolicy.hpp:77-179](), [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:78-143]()

## Memory Access Modes

The system defines two fundamental memory access modes that determine how memory regions are handled during lifting:

| Mode | Enum Value | Purpose | Optimization Behavior |
| :--- | :--- | :--- | :--- |
| **SYMBOLIC** | `MemoryAccessMode::SYMBOLIC` | Represents unknown memory values (user input, runtime data) | Creates symbolic loads; no constant propagation |
| **CONCRETE** | `MemoryAccessMode::CONCRETE` | Represents known memory values (code sections, initialized data) | Enables constant folding; reads from file data |

These modes are defined in [lifter/memory/MemoryPolicy.hpp:14]() and control the behavior of memory operations throughout the lifting process.

### Default Mode Configuration

The `MemoryPolicyDynamic` class maintains a `defaultMode` field [lifter/memory/MemoryPolicy.hpp:80]() that determines the access mode for memory regions not explicitly configured. Typically set to `SYMBOLIC` for safety, allowing specific regions to be marked as `CONCRETE`.

### Range-Based Configuration

Memory regions are configured through the `MemoryRange` structure [lifter/memory/MemoryPolicy.hpp:16-20]():

```cpp
struct MemoryRange {
  uint64_t start, end;
  MemoryAccessMode mode;
};
```

The `addRange_impl` method [lifter/memory/MemoryPolicy.hpp:97-128]() handles range insertion with automatic overlap resolution. This allows precise control over which memory regions should be treated symbolically versus concretely based on PE section characteristics.

**Sources:** [lifter/memory/MemoryPolicy.hpp:14-20](), [lifter/memory/MemoryPolicy.hpp:77-179]()

## Value Reference System

The `GEPTracker` maintains byte-level references to LLVM values, enabling precise tracking of memory modifications and reconstruction of values from overlapping stores.

### Core Data Structures

#### ValueByteReference

This structure tracks a single byte of an LLVM value:
- `value`: Points to the LLVM `Value*` that contains this byte.
- `byteOffset`: The offset (0-based) of this byte within the value.

For example, storing an `i32` value at address `0x1000` creates four `ValueByteReference` entries in the `buffer` [lifter/memory/GEPTracker.ipp:19-28]().

#### ValueByteReferenceRange

Represented during value reconstruction, this structure tracks contiguous byte ranges. It uses a union to store either a `ValueByteReference` (for tracked values) or a `uint64_t` memory address (for untracked concrete memory) [lifter/memory/GEPTracker.ipp:100-141]().

**Sources:** [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:100-141]()

## Memory Operation Flow

```mermaid
sequenceDiagram
    participant Lifter as "lifterClass"
    participant Policy as "MemoryPolicy"
    participant Tracker as "GEPTracker buffer"
    
    Note over Lifter: Store Operation
    Lifter->>Lifter: SetMemoryValue(ptr, value)
    Lifter->>Tracker: addValueReference(value, address)
    Note over Tracker: buffer[address+i] = {value, i}
    
    Note over Lifter: Load Operation
    Lifter->>Lifter: GetMemoryValue(ptr, size)
    Lifter->>Tracker: retrieveCombinedValue(address, size)
    
    Tracker->>Policy: getAccessMode(address)
    alt SYMBOLIC Range
        Tracker-->>Lifter: Return original symbolic load
    else CONCRETE Range
        loop For each byte
            alt Byte in buffer
                Tracker->>Tracker: Extract from tracked Value*
            else Byte not in buffer
                Tracker->>Tracker: Read from file/image
            end
        end
        Tracker-->>Lifter: Combined optimized Value*
    end
```

**Diagram: Memory Operation Sequence**

This diagram illustrates the complete flow of store and load operations. Store operations populate the `buffer` with byte-level references [lifter/memory/GEPTracker.ipp:19-28](), while load operations attempt to reconstruct values from tracked references or concrete file data [lifter/memory/GEPTracker.ipp:78-189]().

**Sources:** [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:78-189]()

## Value Reconstruction Process

The `retrieveCombinedValue` function [lifter/memory/GEPTracker.ipp:78-189]() reconstructs multi-byte values from the buffer:

1.  **Early Exit**: If the entire range is `SYMBOLIC` and no concrete mapping is proven, it returns the original symbolic load [lifter/memory/GEPTracker.ipp:82-91]().
2.  **Segmentation**: Iterates through bytes, grouping contiguous references with the same source or access mode [lifter/memory/GEPTracker.ipp:103-141]().
3.  **Extraction**: For each segment, it extracts bytes from either a tracked `Value*` or reads from the binary file [lifter/memory/GEPTracker.ipp:151-175]().
4.  **Combination**: Uses `createShlFolder` and `createOrFolder` to combine extracted segments into a single LLVM `Value*` [lifter/memory/GEPTracker.ipp:179-183]().

The system also handles `memcpy` operations [lifter/memory/GEPTracker.ipp:32-75](). If the source, destination, and size are constant and within concrete regions, it performs a byte-by-byte copy within the `buffer` to maintain tracking without emitting IR [lifter/memory/GEPTracker.ipp:64-74]().

**Sources:** [lifter/memory/GEPTracker.ipp:32-75](), [lifter/memory/GEPTracker.ipp:78-189]()

## Performance Optimizations

The memory management system includes several optimizations to keep the generated IR clean:

-   **Range Coalescing**: `retrieveCombinedValue` coalesces contiguous byte references into larger segments to minimize the number of `extract` and `or` operations [lifter/memory/GEPTracker.ipp:138-141]().
-   **Pattern Matching**: The lifter uses `doPatternMatching` [lifter/semantics/OperandUtils.ipp:105-212]() to simplify complex bitwise memory patterns (e.g., `(~A & B) | (A & C)`) into `select` instructions.
-   **Lazy Loading**: The system uses `LazyValue` to defer symbolic load generation until it is certain that a concrete value cannot be resolved [lifter/memory/GEPTracker.ipp:79]().

**Sources:** [lifter/memory/GEPTracker.ipp:78-141](), [lifter/semantics/OperandUtils.ipp:105-212]()

---

# Page: GEPTracker

# GEPTracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/PathSolver.ipp](lifter/analysis/PathSolver.ipp)
- [lifter/memory/GEPTracker.ipp](lifter/memory/GEPTracker.ipp)
- [lifter/semantics/OperandUtils.ipp](lifter/semantics/OperandUtils.ipp)

</details>



## Purpose and Scope

GEPTracker is Mergen's byte-level memory tracking system that enables sophisticated optimizations during binary-to-LLVM-IR lifting. The system tracks individual byte references within memory values, allowing it to reconstruct values from partial writes, resolve loads from known addresses, and perform constant propagation across memory operations.

GEPTracker operates as a component of the lifter templates ([lifterClass Architecture](#2.2)) and integrates closely with the [Memory Policy System](#3.2) to determine which memory regions should be tracked. For information about higher-level memory operations and access patterns, see [Memory Operations](#3.3). For details about control flow analysis that uses GEPTracker's symbolic value analysis capabilities, see [PathSolver](#4.1).

**Sources:** [lifter/memory/GEPTracker.ipp:1-947]()

## Core Data Structures

GEPTracker uses several specialized data structures to track memory at byte granularity:

### ValueByteReference

The `ValueByteReference` class represents a single byte within an LLVM value. It stores a pointer to the value and an offset indicating which byte within that value is being referenced.

Title: GEPTracker Memory Entities
```mermaid
classDiagram
    class ValueByteReference {
        +Value* value
        +uint8_t byteOffset
        +ValueByteReference()
        +ValueByteReference(Value* val, short offset)
    }
    
    class ValueByteReferenceRange {
        +union ref_or_addr
        +uint8_t start
        +uint8_t end
        +bool isRef
        +ValueByteReferenceRange(ValueByteReference vref, uint8_t startv, uint8_t endv)
        +ValueByteReferenceRange(uint64_t addr, uint8_t startv, uint8_t endv)
    }
    
    class APIntComparator {
        +operator()(APInt lhs, APInt rhs) bool
    }
    
    ValueByteReferenceRange --> ValueByteReference : contains
```

| Class | Purpose | Key Members |
|-------|---------|-------------|
| `ValueByteReference` | Single byte reference | `value`: LLVM Value pointer<br>`byteOffset`: Byte position (0-N) |
| `ValueByteReferenceRange` | Contiguous byte range | `ref`/`memoryAddress`: Union for reference or direct address<br>`start`/`end`: Byte range within value<br>`isRef`: Discriminator flag |
| `APIntComparator` | APInt comparison | Comparator for `std::set<APInt>` operations |

**Sources:** [lifter/memory/GEPTracker.ipp:100-115]()

### Memory Paging Enums

GEPTracker defines enumerations to track memory characteristics:

```cpp
enum Assumption { Real, Assumed };
enum isPaged { MEMORY_PAGED, MEMORY_MIGHT_BE_PAGED, MEMORY_NOT_PAGED };
```

The `isPaged` enum distinguishes between memory regions that are tracked in the `pageMap` structure versus external memory. This is used to optimize load resolution by avoiding unnecessary symbolic operations for known-concrete memory.

**Sources:** [lifter/memory/GEPTracker.ipp:235-240]()

## Memory Tracking System Architecture

GEPTracker maintains a byte-level buffer that maps memory addresses to value byte references. This buffer enables reconstruction of values from partial or overlapping writes.

Title: GEPTracker Architecture and Data Flow
```mermaid
graph TB
    subgraph "GEPTracker Buffer System"
        BUFFER["buffer<br/>DenseMap&lt;uint64_t, ValueByteReference&gt;"]
        PAGEMAP["pageMap<br/>map&lt;uint64_t, uint64_t&gt;<br/>start → end"]
    end
    
    subgraph "Tracking Operations"
        ADD["addValueReference()<br/>Store byte references"]
        RETRIEVE["retrieveCombinedValue()<br/>Reconstruct from bytes"]
        SOLVE["solveLoad()<br/>Resolve load operations"]
    end
    
    subgraph "Analysis Components"
        SCCP["SCCPSimplifier<br/>SCCP solver wrapper"]
        KB["analyzeValueKnownBits()<br/>KnownBits analysis"]
        POSSIBLE["computePossibleValues()<br/>Symbolic enumeration"]
    end
    
    subgraph "Integration Points"
        POLICY["MemoryPolicy<br/>SYMBOLIC vs CONCRETE"]
        LIFTER["lifterClass template<br/>insertMemoryOp/loadMemoryOp"]
    end
    
    LIFTER -->|"store instruction"| ADD
    ADD -->|"writes"| BUFFER
    
    LIFTER -->|"load instruction"| SOLVE
    SOLVE -->|"reads"| BUFFER
    SOLVE -->|"queries"| RETRIEVE
    
    RETRIEVE -->|"checks"| POLICY
    RETRIEVE -->|"reads file"| LIFTER
    
    SOLVE -->|"uses"| POSSIBLE
    POSSIBLE -->|"queries"| KB
    POSSIBLE -->|"queries"| SCCP
    
    SOLVE -->|"checks paging"| PAGEMAP
```

**Sources:** [lifter/memory/GEPTracker.ipp:19-28](), [lifter/memory/GEPTracker.ipp:78-91](), [lifter/memory/GEPTracker.ipp:701-779]()

### Buffer Management

The core tracking structure is a `DenseMap` that maps memory addresses to `ValueByteReference` objects. When a store instruction writes an N-byte value to address A, GEPTracker creates N entries in the buffer:

- `buffer[A+0]` -> `ValueByteReference(value, 0)`
- `buffer[A+1]` -> `ValueByteReference(value, 1)`
- ...
- `buffer[A+N-1]` -> `ValueByteReference(value, N-1)`

This byte-level granularity enables handling of overlapping writes and partial loads.

**Sources:** [lifter/memory/GEPTracker.ipp:19-28]()

## Memory Operations

### addValueReference

The `addValueReference` function stores byte-level references for a value at a given address:

```cpp
void addValueReference(Value* value, uint64_t address)
```

This function iterates over the byte width of the value and creates a `ValueByteReference` entry for each byte. It is called by `insertMemoryOp` when processing store instructions.

**Implementation details:**
- Extracts bit width: `value->getType()->getIntegerBitWidth() / 8` [lifter/memory/GEPTracker.ipp:21-21]()
- Creates buffer entries: `buffer[address + i] = ValueByteReference(value, i)` [lifter/memory/GEPTracker.ipp:24-24]()

**Sources:** [lifter/memory/GEPTracker.ipp:19-28]()

### createMemcpy

The `createMemcpy` function handles memory copy operations by duplicating buffer entries:

```cpp
void createMemcpy(Value* src, Value* dest, Value* size)
```

This function:
1. Validates that all operands are constant integers [lifter/memory/GEPTracker.ipp:34-35]()
2. Checks memory policy for source and destination [lifter/memory/GEPTracker.ipp:54-54]()
3. Copies buffer entries from source range to destination range [lifter/memory/GEPTracker.ipp:64-74]()
4. Handles missing source data by creating empty references [lifter/memory/GEPTracker.ipp:69-69]()

**Sources:** [lifter/memory/GEPTracker.ipp:32-75]()

### insertMemoryOp

The `insertMemoryOp` function is the primary integration point for store instruction tracking:

Title: insertMemoryOp Logic Flow
```mermaid
graph TB
    STORE["StoreInst*<br/>store instruction"]
    
    CHECK_GEP{"Is pointer<br/>GetElementPtrInst?"}
    CHECK_PTR{"Is GEP base<br/>memoryAlloc?"}
    
    GET_OFFSET["gepOffset = GEP operand[1]"]
    
    PAGED_CHECK["pagedCheck(gepOffset, inst)"]
    
    CHECK_CONST{"Is offset<br/>ConstantInt?"}
    
    DIRECT_ADD["addValueReference(<br/>valueOperand,<br/>offset.getZExtValue())"]
    
    CHECK_SELECT{"Is offset<br/>SelectInst?"}
    
    HANDLE_SELECT["Handle conditional:<br/>createSelectFolder with<br/>retrieveCombinedValue"]
    
    DONE["Return"]
    
    STORE --> CHECK_GEP
    CHECK_GEP -->|"No"| DONE
    CHECK_GEP -->|"Yes"| CHECK_PTR
    CHECK_PTR -->|"No"| DONE
    CHECK_PTR -->|"Yes"| GET_OFFSET
    
    GET_OFFSET --> PAGED_CHECK
    PAGED_CHECK --> CHECK_CONST
    
    CHECK_CONST -->|"Yes"| DIRECT_ADD
    CHECK_CONST -->|"No"| CHECK_SELECT
    
    CHECK_SELECT -->|"Yes"| HANDLE_SELECT
    CHECK_SELECT -->|"No"| DONE
    
    DIRECT_ADD --> DONE
    HANDLE_SELECT --> DONE
```

**Key functionality:**
- Filters for GEP instructions with `memoryAlloc` as base pointer [lifter/memory/GEPTracker.ipp:306-310]()
- Performs paged memory validation via `pagedCheck` [lifter/memory/GEPTracker.ipp:315-315]()
- Handles constant offset stores directly via `addValueReference` [lifter/memory/GEPTracker.ipp:322-322]()
- Handles conditional stores (SelectInst) by creating select operations that combine old and new values [lifter/memory/GEPTracker.ipp:332-348]()

**Sources:** [lifter/memory/GEPTracker.ipp:304-353]()

## Load Resolution with retrieveCombinedValue

The `retrieveCombinedValue` function is the core optimization mechanism that reconstructs values from tracked byte references:

```cpp
Value* retrieveCombinedValue(uint64_t startAddress, uint8_t byteCount, LazyValue orgLoad)
```

### Algorithm Overview

Title: retrieveCombinedValue Reconstruction Logic
```mermaid
graph TB
    START["retrieveCombinedValue(<br/>startAddress, byteCount, orgLoad)"]
    
    CHECK_SYMBOLIC{"Is range fully<br/>SYMBOLIC?"}
    EARLY_EXIT["Return orgLoad.get()"]
    
    BUILD_RANGES["Build SmallVector of<br/>ValueByteReferenceRange"]
    
    LOOP_BYTES["For each byte i in [0, byteCount)"]
    
    CHECK_MODE{"currentAccessMode ==<br/>lastAccessMode?"}
    CHECK_DISCONTINUOUS{"Same value &&<br/>contiguous offset?"}
    
    CREATE_NEW["Create new<br/>ValueByteReferenceRange"]
    EXTEND_LAST["Extend last range:<br/>++values.back().end"]
    
    COMBINE["result = 0"]
    LOOP_RANGES["For each range in values"]
    
    EXTRACT_BYTES["byteValue = extractBytes(<br/>ref.value or from file or orgLoad)"]
    SHIFT_COMBINE["Shift and OR into result"]
    
    RETURN["Return combined result"]
    
    START --> CHECK_SYMBOLIC
    CHECK_SYMBOLIC -->|"Yes"| EARLY_EXIT
    CHECK_SYMBOLIC -->|"No"| BUILD_RANGES
    
    BUILD_RANGES --> LOOP_BYTES
    LOOP_BYTES --> CHECK_MODE
    
    CHECK_MODE -->|"Different"| CREATE_NEW
    CHECK_MODE -->|"Same"| CHECK_DISCONTINUOUS
    
    CHECK_DISCONTINUOUS -->|"No"| CREATE_NEW
    CHECK_DISCONTINUOUS -->|"Yes"| EXTEND_LAST
    
    CREATE_NEW --> LOOP_BYTES
    EXTEND_LAST --> LOOP_BYTES
    
    LOOP_BYTES -->|"Done"| COMBINE
    COMBINE --> LOOP_RANGES
    
    LOOP_RANGES --> EXTRACT_BYTES
    EXTRACT_BYTES --> SHIFT_COMBINE
    SHIFT_COMBINE --> LOOP_RANGES
    
    LOOP_RANGES -->|"Done"| RETURN
```

### Range Building Strategy

The function builds contiguous ranges by:

1. **Early symbolic exit:** If the entire range is marked SYMBOLIC by MemoryPolicy, returns the original load immediately [lifter/memory/GEPTracker.ipp:82-91]()

2. **Range consolidation:** Groups consecutive bytes with the same characteristics:
   - Same value reference with contiguous byte offsets [lifter/memory/GEPTracker.ipp:112-114]()
   - Same memory access mode (SYMBOLIC vs CONCRETE) [lifter/memory/GEPTracker.ipp:120-128]()
   
3. **Three byte sources:**
   - **Reference bytes:** From tracked `ValueByteReference` (CONCRETE mode) [lifter/memory/GEPTracker.ipp:151-154]()
   - **File bytes:** Direct read from PE file via `file.readMemory()` [lifter/memory/GEPTracker.ipp:158-158]()
   - **Symbolic bytes:** From original load operation (SYMBOLIC mode fallback) [lifter/memory/GEPTracker.ipp:167-167]()

### Value Reconstruction

The reconstruction phase combines byte ranges into a single value using shifts and bitwise ORs [lifter/memory/GEPTracker.ipp:179-183]().

**Sources:** [lifter/memory/GEPTracker.ipp:78-189]()

### extractBytes Helper

The `extractBytes` function extracts a byte range from a value:

```cpp
Value* extractBytes(Value* value, uint8_t startOffset, uint8_t endOffset)
```

**Implementation:**
1. Logical right shift by `startOffset * 8` bits [lifter/memory/GEPTracker.ipp:195-195]()
2. Truncate or zero-extend to `(endOffset - startOffset) * 8` bits [lifter/memory/GEPTracker.ipp:197-197]()

**Sources:** [lifter/memory/GEPTracker.ipp:191-199]()

## Load Optimization with solveLoad

The `solveLoad` function resolves load operations by leveraging tracked memory state:

```cpp
Value* solveLoad(LazyValue load, Value* ptr, uint8_t size)
```

### Resolution Strategy

Title: solveLoad Optimization Path
```mermaid
graph TB
    INPUT["solveLoad(<br/>load, ptr, size)"]
    
    EXTRACT_GEP["Extract GEP offset<br/>from pointer"]
    
    CHECK_CONST{"Is offset<br/>ConstantInt?"}
    
    RETRIEVE_CONST["Return retrieveCombinedValue(<br/>offset.value, size/8, load)"]
    
    CHECK_SELECT{"Is offset<br/>SelectInst?"}
    
    HANDLE_SELECT["Create select between<br/>retrieveCombinedValue for<br/>true and false branches"]
    
    CHECK_UNFLATTEN{"ControlFlow ==<br/>Unflatten?"}
    
    COMPUTE_VALUES["possibleValues =<br/>computePossibleValues(offset, 0)"]
    
    BUILD_SELECT_CHAIN["selectedValue = nullptr<br/>For each possibleValue"]
    
    CHECK_PAGED{"isMemPaged(<br/>possibleValue)?"}
    
    GET_VALUE["value = retrieveCombinedValue(<br/>possibleValue, size/8, load)"]
    
    CREATE_COMPARE["comparison = ICMP_EQ<br/>offset == possibleValue"]
    
    CREATE_SELECT["selectedValue = select<br/>comparison ? value : selectedValue"]
    
    RETURN_SELECTED["Return selectedValue"]
    RETURN_NULL["Return nullptr"]
    
    INPUT --> EXTRACT_GEP
    EXTRACT_GEP --> CHECK_CONST
    
    CHECK_CONST -->|"Yes"| RETRIEVE_CONST
    CHECK_CONST -->|"No"| CHECK_SELECT
    
    CHECK_SELECT -->|"Yes"| HANDLE_SELECT
    CHECK_SELECT -->|"No"| CHECK_UNFLATTEN
    
    CHECK_UNFLATTEN -->|"No"| RETURN_NULL
    CHECK_UNFLATTEN -->|"Yes"| COMPUTE_VALUES
    
    COMPUTE_VALUES --> BUILD_SELECT_CHAIN
    BUILD_SELECT_CHAIN --> CHECK_PAGED
    
    CHECK_PAGED -->|"No"| BUILD_SELECT_CHAIN
    CHECK_PAGED -->|"Yes"| GET_VALUE
    
    GET_VALUE --> CREATE_COMPARE
    CREATE_COMPARE --> CREATE_SELECT
    CREATE_SELECT --> BUILD_SELECT_CHAIN
    
    BUILD_SELECT_CHAIN -->|"Done"| RETURN_SELECTED
    
    RETRIEVE_CONST --> RETURN_NULL
    HANDLE_SELECT --> RETURN_NULL
```

**Sources:** [lifter/memory/GEPTracker.ipp:701-779]()

## Symbolic Value Analysis

### computePossibleValues

The `computePossibleValues` function recursively analyzes LLVM values to enumerate possible concrete values [lifter/memory/GEPTracker.ipp:595-699]().

| Value Type | Analysis Strategy |
|------------|------------------|
| `ConstantInt` | Return the constant value [lifter/memory/GEPTracker.ipp:602-604]() |
| `SelectInst` | Recurse on reachable branches based on condition [lifter/memory/GEPTracker.ipp:612-632]() |
| Binary operations | Recurse on both operands and apply operation to Cartesian product [lifter/memory/GEPTracker.ipp:649-696]() |

**Sources:** [lifter/memory/GEPTracker.ipp:595-699]()

### calculatePossibleValues

Applies binary operations to pairs of values from two sets [lifter/memory/GEPTracker.ipp:466-593]().

**Supported operations:**
- Arithmetic: `Add`, `Sub`, `Mul`, `UDiv`, `URem`, `SDiv`, `SRem` [lifter/memory/GEPTracker.ipp:486-525]()
- Bitwise: `And`, `Or`, `Xor`, `Shl`, `LShr`, `AShr` [lifter/memory/GEPTracker.ipp:526-560]()
- Comparison: All `ICmp` predicates [lifter/memory/GEPTracker.ipp:561-591]()

**Sources:** [lifter/memory/GEPTracker.ipp:466-593]()

## Integration with SCCP Solver

GEPTracker integrates LLVM's Sparse Conditional Constant Propagation (SCCP) solver for enhanced constant analysis.

Title: SCCPSimplifier Lifecycle
```mermaid
graph LR
    INIT["SCCPSimplifier::init(<br/>Function*)"]
    SOLVER["unique_ptr&lt;SCCPSolver&gt;<br/>solver"]
    GET["SCCPSimplifier::get()"]
    CLEANUP["SCCPSimplifier::cleanup()"]
    
    USAGE["analyzeValueKnownBits()<br/>computePossibleValues()"]
    
    INIT -->|"Creates"| SOLVER
    SOLVER -->|"Returns"| GET
    GET -->|"Used by"| USAGE
    CLEANUP -->|"Resets"| SOLVER
```

**Sources:** [lifter/memory/GEPTracker.ipp:201-230]()

---

# Page: Memory Policy System

# Memory Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icpped_rust/src/lib.rs](icpped_rust/src/lib.rs)
- [lifter/analysis/PathSolver.cpp](lifter/analysis/PathSolver.cpp)
- [lifter/analysis/PathSolver.h](lifter/analysis/PathSolver.h)
- [lifter/core/CommandLineHelpers.hpp](lifter/core/CommandLineHelpers.hpp)
- [lifter/core/Includes.h](lifter/core/Includes.h)
- [lifter/core/InlinePolicy.hpp](lifter/core/InlinePolicy.hpp)
- [lifter/memory/MemoryPolicySetup.hpp](lifter/memory/MemoryPolicySetup.hpp)

</details>



## Purpose and Scope

The Memory Policy System determines how different memory regions are treated during binary lifting: as **symbolic** (unknown values requiring symbolic execution) or **concrete** (known values enabling constant propagation). This distinction is fundamental to Mergen's concolic execution model, where symbolic and concrete regions coexist to balance analysis depth and performance.

This system configures memory access modes based on PE file section characteristics and provides runtime queries during memory operations. For information about the byte-level memory tracking that works alongside this system, see [GEPTracker](3.1).

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:7-30](), [lifter/analysis/PathSolver.h:2-10]()

---

## Architecture Overview

The Memory Policy System uses the Curiously Recurring Template Pattern (CRTP) to provide a compile-time polymorphic interface. While the core logic resides in `lifter/memory/MemoryPolicy.hpp`, the configuration is orchestrated in `lifter/memory/MemoryPolicySetup.hpp`.

### Component Diagram

```mermaid
graph TB
    subgraph "Policy Interface [lifter/memory/MemoryPolicy.hpp]"
        BASE["MemoryPolicyBase&lt;Derived&gt;<br/>CRTP Base Class"]
        CONCEPT["MemoryPolicyConcept<br/>Interface Validation"]
    end
    
    subgraph "Concrete Implementations"
        DYNAMIC["MemoryPolicyDynamic<br/>Range-based Configuration<br/>std::set&lt;MemoryRange&gt;"]
        SYMBOLIC["MemoryPolicyFullySymbolic<br/>All Memory Symbolic"]
        CONCRETE["MemoryPolicyFullyConcrete<br/>All Memory Concrete"]
    end
    
    subgraph "Configuration [lifter/memory/MemoryPolicySetup.hpp]"
        SETUP["configureDefaultMemoryPolicy()<br/>PE Section Integration"]
    end
    
    subgraph "Core Operations"
        SET_DEFAULT["setDefaultMode()<br/>Set fallback mode"]
        ADD_RANGE["addRange()<br/>Configure specific ranges"]
        GET_MODE["getAccessMode()<br/>Query address mode"]
    end
    
    CONCEPT -.->|"validates"| BASE
    BASE --> DYNAMIC
    BASE --> SYMBOLIC
    BASE --> CONCRETE
    
    SETUP -->|"configures"| DYNAMIC
    
    BASE --> SET_DEFAULT
    BASE --> ADD_RANGE
    BASE --> GET_MODE
```

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:1-30]()

---

## Memory Access Modes

Two fundamental modes control how memory regions are interpreted:

| Mode | Enum Value | Purpose | Optimization Impact |
|------|-----------|---------|---------------------|
| **SYMBOLIC** | `MemoryAccessMode::SYMBOLIC` | Memory contains unknown values (user input, uninitialized data) | Enables symbolic execution, prevents unsafe constant folding |
| **CONCRETE** | `MemoryAccessMode::CONCRETE` | Memory contains known values (code, initialized data) | Enables constant propagation, value retrieval from file |

The distinction allows the lifter to:
- **Symbolic regions**: Generate load instructions that preserve symbolic values for solvers like `PathSolver`.
- **Concrete regions**: Replace loads with constant values read directly from the binary image.

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:9-19](), [lifter/analysis/PathSolver.h:6-13]()

---

## MemoryPolicyDynamic: Range-Based Configuration

The primary implementation uses sorted ranges to partition the address space into symbolic and concrete regions.

### Data Structure

```mermaid
graph LR
    subgraph "MemoryPolicyDynamic State"
        RANGE_SET["range<br/>std::set&lt;MemoryRange&gt;<br/>Sorted by start address"]
        DEFAULT["defaultMode<br/>MemoryAccessMode<br/>Fallback for unmapped addresses"]
    end
    
    subgraph "MemoryRange Structure"
        START["start: uint64_t"]
        END["end: uint64_t"]
        MODE["mode: MemoryAccessMode"]
    end
    
    RANGE_SET --> START
    RANGE_SET --> END
    RANGE_SET --> MODE
```

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:7-20]()

---

## PE Section Configuration

The `configureDefaultMemoryPolicy` function in `lifter/memory/MemoryPolicySetup.hpp` initializes the memory policy based on the characteristics of the loaded PE file.

### Configuration Logic

```mermaid
graph TB
    subgraph "configureDefaultMemoryPolicy [lifter/memory/MemoryPolicySetup.hpp]"
        INIT["Start Configuration"]
        SET_DEFAULT["setDefaultMode(SYMBOLIC)"]
        ITERATE["Iterate lifter->file.sections_v"]
    end
    
    subgraph "PE Integration"
        CALC_ADDR["Calc sectionStart & sectionEnd<br/>using imageBase"]
        ADD_CONCRETE["addRange(start, end, CONCRETE)"]
    end
    
    subgraph "Stack Configuration"
        CLAMP["Clamp stackReserve<br/>(0x1000 to 0x100000)"]
        SET_STACK["addRange(STACKP_VALUE ± reserve, CONCRETE)"]
    end
    
    INIT --> SET_DEFAULT
    SET_DEFAULT --> ITERATE
    ITERATE --> CALC_ADDR
    CALC_ADDR --> ADD_CONCRETE
    ADD_CONCRETE --> ITERATE
    ITERATE -->|Done| CLAMP
    CLAMP --> SET_STACK
```

1. **Default Mode**: The policy is initialized with `MemoryAccessMode::SYMBOLIC` as the fallback for any unmapped address [lifter/memory/MemoryPolicySetup.hpp:9]().
2. **PE Sections**: All sections defined in the PE header are marked as `MemoryAccessMode::CONCRETE` [lifter/memory/MemoryPolicySetup.hpp:11-20](). This is because initial values are known from the file. The concolic buffer in the lifter tracks subsequent stores, so reads without prior stores correctly return the file's initial bytes.
3. **Stack Region**: A specific range around the hardcoded `STACKP_VALUE` (defined in `lifter/core/Includes.h` as `0x00000000014FEA0`) is marked as `CONCRETE`. The size is clamped between 4KB and 1MB [lifter/memory/MemoryPolicySetup.hpp:22-29]().

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:7-30](), [lifter/core/Includes.h:48]()

---

## Integration with Path Solving

The memory policy directly influences how `PathSolver` resolves symbolic branches. When the lifter encounters a memory load from a region marked as `CONCRETE`, it can attempt to fold the value.

### Path Resolution Flow

```mermaid
graph LR
    subgraph "PathSolver [lifter/analysis/PathSolver.cpp]"
        SOLVE["solvePath()"]
        GET_VAL["getConstraintVal()"]
        FOLD["ConstantFoldInstruction()"]
        SIMP["simplifyInstruction()"]
    end
    
    SOLVE --> GET_VAL
    GET_VAL --> FOLD
    GET_VAL --> SIMP
    
    subgraph "Outcome"
        SUCCESS["PATH_solved<br/>(Concrete Address)"]
        FAIL["PATH_unsolved<br/>(Symbolic/Unknown)"]
    end
    
    FOLD --> SUCCESS
    SIMP --> SUCCESS
    GET_VAL --> FAIL
```

The `getConstraintVal` function attempts to resolve a symbolic branch target to a concrete address by using LLVM's `ConstantFoldInstruction` and `simplifyInstruction` [lifter/analysis/PathSolver.cpp:24-60](). If the memory policy allows these values to be treated as constants (Concrete), the solver can successfully determine the next jump target (`PATH_solved`).

**Sources:** [lifter/analysis/PathSolver.cpp:18-60](), [lifter/analysis/PathSolver.h:6-17]()

---

## API Reference

### Configuration Methods

| Function | Parameters | Description |
|--------|-----------|-------------|
| `configureDefaultMemoryPolicy` | `lifterConcolic*`, `uint64_t stackReserve` | Primary entry point for setting up PE-based policies [lifter/memory/MemoryPolicySetup.hpp:7]() |
| `setDefaultMode` | `MemoryAccessMode` | Sets the fallback mode for unmapped memory [lifter/memory/MemoryPolicySetup.hpp:9]() |
| `addRange` | `start`, `end`, `mode` | Adds a specific memory range to the policy [lifter/memory/MemoryPolicySetup.hpp:18]() |

### Core Access Modes

| Mode | Usage |
|------|-------|
| `SYMBOLIC` | Used for unmapped regions or volatile data. |
| `CONCRETE` | Used for PE sections and the stack to enable constant propagation. |

**Sources:** [lifter/memory/MemoryPolicySetup.hpp:1-30](), [lifter/analysis/PathSolver.h:1-13]()

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)

</details>



## Purpose and Scope

This document describes the memory access operations implemented in Mergen's lifting system. These operations provide the interface for reading from and writing to the virtual memory representation during the binary-to-LLVM-IR translation process. Memory operations integrate with the `GEPTracker` system (see [3.1]()) and respect `MemoryPolicy` configurations (see [3.2]()) to handle both symbolic and concrete memory regions.

The operations documented here include:
- High-level memory read/write functions (`GetMemoryValue`, `SetMemoryValue`)
- Byte-level memory access templates (`LoadValueFromMemByBytes`, `StoreValueToMemByBytes`)
- Memory copy operations (`createMemcpy`)
- Pointer generation and operation tracking

For instruction-level semantics that use these operations, see [2.3](). For the underlying byte-level tracking mechanisms, see [3.1]().

## Memory Operation Architecture

The memory operation system is implemented as part of the `lifterClassBase` template class and provides a unified interface for memory access regardless of the underlying disassembler or lifter implementation variant.

### Code Entity Mapping: Memory Access Flow
The following diagram maps high-level memory concepts to the specific C++ functions and classes in the `lifterClass` and `GEPTracker`.

```mermaid
graph TB
    subgraph "lifterClassBase (LifterClass.hpp)"
        GMV["GetMemoryValue"]
        SMV["SetMemoryValue"]
        LVFMBB["LoadValueFromMemByBytes"]
        SVTMBB["StoreValueToMemByBytes"]
        GP["getPointer"]
    end
    
    subgraph "GEPTracker (GEPTracker.ipp)"
        SL["solveLoad"]
        IMO["insertMemoryOp"]
        LMO["loadMemoryOp"]
        RCV["retrieveCombinedValue"]
        CMC["createMemcpy"]
        AVR["addValueReference"]
    end
    
    subgraph "Data Structures"
        GTB["GEPTracker::buffer"]
        MA["lifterClassBase::memoryAlloc"]
        MP["MemoryPolicy"]
    end
    
    GMV --> LVFMBB
    SMV --> SVTMBB
    
    LVFMBB --> GP
    LVFMBB --> SL
    SVTMBB --> GP
    SVTMBB --> IMO
    
    GP --> LMO
    GP --> MA
    
    SL --> RCV
    RCV --> MP
    RCV --> GTB
    
    IMO --> AVR
    AVR --> GTB
    
    CMC --> GTB
    CMC --> MP
```
**Sources:** [lifter/core/LifterClass.hpp:638-851](), [lifter/memory/GEPTracker.ipp:19-779]()

## Memory Read Operations

### GetMemoryValue

The `GetMemoryValue` function provides a high-level interface for reading memory values of arbitrary sizes. It delegates to `LoadValueFromMemByBytes` to perform the actual byte-level reading.

**Declaration:** [lifter/core/LifterClass.hpp:638]()

**Signature:**
```cpp
llvm::Value* GetMemoryValue(llvm::Value* address, uint8_t size)
```

**Parameters:**
- `address`: The LLVM Value representing the memory address to read from.
- `size`: Size in bits (e.g., 8, 16, 32, 64) to read.

### LoadValueFromMemByBytes Template

The `LoadValueFromMemByBytes` template performs byte-by-byte memory reads with configurable endianness. This template is the core implementation for all memory read operations.

**Implementation:** [lifter/core/LifterClass.hpp:652-704]()

```mermaid
graph TD
    START["LoadValueFromMemByBytes&lt;count, little_endian&gt;"] --> INIT["Initialize returnv = 0"]
    INIT --> LOOP["Loop i = 0 to count-1"]
    LOOP --> GET_PTR["getPointer(address + i)"]
    GET_PTR --> TRACK["loadMemoryOp(pointer)"]
    TRACK --> LAZY["Create LazyValue for LoadInst"]
    LAZY --> SOLVE["solveLoad(lazyValue, pointer, 8)"]
    SOLVE --> CHECK{{"solveLoad returned value?"}}
    
    CHECK -->|Yes| SHIFT["Shift & Extend solvedLoad"]
    CHECK -->|No| FALLBACK["Use lazyValue.get() (LoadInst)"]
    
    SHIFT --> COMBINE["OR with returnv"]
    FALLBACK --> COMBINE
    
    COMBINE --> NEXT["Next Byte"]
    NEXT --> LOOP
    LOOP -->|Done| RETURN["Return returnv"]
```

**Key Features:**
1. **Byte-by-byte reading:** The template reads memory one byte at a time in a loop from `i=0` to `count-1` [lifter/core/LifterClass.hpp:656]().
2. **Endianness handling:** The `little_endian` template parameter controls byte ordering. When `true`, bytes are shifted by `i * 8` bits [lifter/core/LifterClass.hpp:679]().
3. **Lazy evaluation:** Each byte load is wrapped in a `LazyValue` that defers actual IR generation until needed [lifter/core/LifterClass.hpp:663-667]().
4. **Load optimization:** The `solveLoad` function attempts to resolve loads from concrete addresses using the `GEPTracker` buffer [lifter/core/LifterClass.hpp:669]().
5. **Pattern matching:** Special optimization for `ZExt(Trunc(value))` patterns when the solved load is a constant zero [lifter/core/LifterClass.hpp:687-694]().

**Sources:** [lifter/core/LifterClass.hpp:651-704]()

### solveLoad Function

The `solveLoad` function is the core optimization mechanism for memory reads. It attempts to resolve load operations by checking if the address is known at lift-time.

**Implementation:** [lifter/memory/GEPTracker.ipp:701-779]()

**Process Flow:**
- **Constant Address:** If the load offset is a `ConstantInt`, it calls `retrieveCombinedValue` with the constant address [lifter/memory/GEPTracker.ipp:708-710]().
- **Conditional Address:** If the load offset is a `SelectInst` with constant operands, it creates a conditional select between two `retrieveCombinedValue` calls [lifter/memory/GEPTracker.ipp:712-736]().
- **Unflatten Mode:** If control flow is in `Unflatten` mode, it uses the `PathSolver` to compute possible values and creates a select chain for each possibility [lifter/memory/GEPTracker.ipp:744-774]().

**Sources:** [lifter/memory/GEPTracker.ipp:701-779]()

## Memory Write Operations

### SetMemoryValue

The `SetMemoryValue` function provides a high-level interface for writing memory values. It delegates to `StoreValueToMemByBytes` to perform byte-level writes.

**Declaration:** [lifter/core/LifterClass.hpp:729]()

**Signature:**
```cpp
void SetMemoryValue(llvm::Value* address, llvm::Value* value)
```

### StoreValueToMemByBytes Template

The `StoreValueToMemByBytes` template performs byte-by-byte memory writes with configurable endianness.

**Implementation:** [lifter/core/LifterClass.hpp:706-727]()

```mermaid
graph TD
    START["StoreValueToMemByBytes&lt;count, little_endian&gt;"] --> LOOP["Loop i = 0 to count-1"]
    LOOP --> GET_PTR["getPointer(address + i)"]
    GET_PTR --> EXTRACT["Extract Byte (LShr + Trunc)"]
    EXTRACT --> STORE["CreateStore(byte, pointer)"]
    STORE --> TRACK["insertMemoryOp(store)"]
    TRACK --> NEXT["Next Byte"]
    NEXT --> LOOP
    LOOP -->|Done| COMPLETE["Complete"]
```

**Key Features:**
1. **Byte extraction:** Each byte is extracted from the source value using shift (`LShr`) and truncate (`Trunc`) operations [lifter/core/LifterClass.hpp:714-722]().
2. **Store creation:** Each byte is stored individually using LLVM's `IRBuilder::CreateStore` [lifter/core/LifterClass.hpp:724]().
3. **Tracking:** Each store instruction is tracked via `insertMemoryOp` for later optimization and byte-reference tracking [lifter/core/LifterClass.hpp:725]().

**Sources:** [lifter/core/LifterClass.hpp:706-727]()

### insertMemoryOp Function

The `insertMemoryOp` function tracks store instructions for byte-level reference tracking in the `GEPTracker`.

**Implementation:** [lifter/memory/GEPTracker.ipp:304-353]()

**Process:**
1. **Validation:** Ensures the store pointer is a `GetElementPtrInst` pointing to `memoryAlloc` [lifter/memory/GEPTracker.ipp:306-313]().
2. **Paged check:** Validates the memory region using `pagedCheck` [lifter/memory/GEPTracker.ipp:317]().
3. **Offset handling:**
   - **Constant offset:** Directly calls `addValueReference` with the stored value and address [lifter/memory/GEPTracker.ipp:349-351]().
   - **Select offset:** Creates conditional value references for both branches of a `SelectInst` [lifter/memory/GEPTracker.ipp:321-345]().

**Sources:** [lifter/memory/GEPTracker.ipp:304-353]()

## Memory Copy Operations

### createMemcpy Function

The `createMemcpy` function performs memory-to-memory copies at the byte-reference level rather than generating LLVM `memcpy` instructions. This allows the lifter to maintain tracking of values as they move through memory.

**Implementation:** [lifter/memory/GEPTracker.ipp:32-69]()

**Behavior:**
- **Constant Arguments:** Requires source, destination, and size to be `ConstantInt`. If not, it currently performs no operation [lifter/memory/GEPTracker.ipp:34-40]().
- **Symbolic Check:** If either the source or destination region is marked as `SYMBOLIC` in the `MemoryPolicy`, it returns early [lifter/memory/GEPTracker.ipp:52-56]().
- **Buffer Copy:** Iterates through the size, copying the `ValueByteReference` from the source address in the `buffer` to the destination address [lifter/memory/GEPTracker.ipp:58-68]().

**Sources:** [lifter/memory/GEPTracker.ipp:32-69]()

## Pointer and Operation Tracking

### getPointer Function

The `getPointer` function converts a memory address value into a typed pointer suitable for load/store operations.

**Declaration:** [lifter/core/LifterClass.hpp:788]()

It creates a `GetElementPtrInst` using `memoryAlloc` (the virtual memory array) as the base pointer and the provided address as the offset [lifter/core/LifterClass.hpp:792-794]().

### loadMemoryOp Function

The `loadMemoryOp` function performs validation and tracking for memory load operations.

**Implementation:** [lifter/memory/GEPTracker.ipp:288-301]()

It validates that the pointer is a `GetElementPtrInst` [lifter/memory/GEPTracker.ipp:289-290]() and that its base is `memoryAlloc` [lifter/memory/GEPTracker.ipp:293-295](). It also triggers a `pagedCheck` to ensure the access is within a valid memory page [lifter/memory/GEPTracker.ipp:299]().

**Sources:** [lifter/memory/GEPTracker.ipp:288-301](), [lifter/core/LifterClass.hpp:788-796]()

## Memory Operation Integration

The memory operations integrate with the broader lifting system through several key mechanisms:

### System Integration: From Opcode to Memory
This diagram illustrates how an x86 instruction like `MOV [RAX], RBX` flows through the lifter into the memory subsystem.

```mermaid
graph LR
    subgraph "Instruction Lifting"
        INST["lift_MOV"]
        SEM["Instruction Semantics"]
    end
    
    subgraph "Memory API"
        SMV["SetMemoryValue"]
        SVTMBB["StoreValueToMemByBytes"]
    end
    
    subgraph "Tracking Layer"
        GP["getPointer"]
        IMO["insertMemoryOp"]
        AVR["addValueReference"]
    end
    
    subgraph "Storage"
        MA["memoryAlloc (LLVM IR)"]
        GTB["GEPTracker::buffer (Meta)"]
    end
    
    INST --> SEM
    SEM --> SMV
    SMV --> SVTMBB
    SVTMBB --> GP
    SVTMBB --> IMO
    GP --> MA
    IMO --> AVR
    AVR --> GTB
```

**Key Integration Points:**
1. **Instruction semantics** call `GetMemoryValue` or `SetMemoryValue` to implement x86-64 memory access instructions [lifter/core/LifterClass.hpp:609-610]().
2. **Memory operations** delegate to byte-level templates for actual implementation.
3. **Byte-level operations** use `getPointer` to generate GEP instructions and call tracking functions (`loadMemoryOp`/`insertMemoryOp`).
4. **Tracking functions** interact with the `GEPTracker` buffer and `MemoryPolicy` to optimize and track memory accesses.

**Sources:** [lifter/core/LifterClass.hpp:609-851](), [lifter/memory/GEPTracker.ipp:19-779]()

---

# Page: Control Flow and Optimization

# Control Flow and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/CustomPasses.hpp](lifter/analysis/CustomPasses.hpp)
- [lifter/core/MergenPB.hpp](lifter/core/MergenPB.hpp)

</details>



The Control Flow and Optimization system in Mergen handles two critical aspects of binary lifting: resolving control flow decisions during lifting and optimizing the generated LLVM IR. This system consists of the `PathSolver` component for control flow analysis and a suite of custom LLVM optimization passes designed specifically for binary lifting patterns.

During lifting, the `PathSolver` analyzes branch targets and resolves control flow by computing possible destination addresses using constraint solving and symbolic analysis. After lifting completes, custom optimization passes transform the raw LLVM IR into efficient code by promoting memory accesses, folding constants, and simplifying stack operations.

For details on how the memory system interacts with these components, see [Memory Management System](#3). For information about the core instruction lifting process, see [Core Lifting System](#2).

## System Architecture

The control flow and optimization system operates in two distinct phases: control flow resolution during lifting and IR optimization after lifting.

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "Control Flow Phase (PathSolver.ipp)"
        LIFT["lifterClass::lift"]
        BRANCH["Branch/Jump Instruction"]
        PS["PathSolver::solvePath"]
        COMP["computePossibleValues"]
        CONST["getConstraintVal"]
        
        LIFT --> BRANCH
        BRANCH --> PS
        PS --> COMP
        PS --> CONST
        COMP --> BBINFO["BBInfo Management"]
        BBINFO --> BACKUP["branch_backup"]
    end
    
    subgraph "Optimization Phase (MergenPB.hpp)"
        RAW["output_no_opts.ll"]
        RUN["run_opts()"]
        
        subgraph "CustomPasses.hpp"
            PSTACK["PromotePseudoStackPass"]
            GEPLOAD["GEPLoadPass"]
            PMEM["PromotePseudoMemory"]
            RESIZE["ResizeAllocatedStackPass"]
            TRUNC["ReplaceTruncWithLoadPass"]
        end
        
        LLVMOPT["LLVM O1/O2 Pipelines"]
        OPT["output.ll"]
    end
    
    BACKUP --> RAW
    RAW --> RUN
    RUN --> LLVMOPT
    RUN --> PSTACK
    RUN --> GEPLOAD
    RUN --> PMEM
    RUN --> RESIZE
    RUN --> TRUNC
    PSTACK --> OPT
    GEPLOAD --> OPT
    PMEM --> OPT
    RESIZE --> OPT
    TRUNC --> OPT
    LLVMOPT --> OPT
```

Sources: [lifter/core/MergenPB.hpp:21-104](), [lifter/analysis/CustomPasses.hpp:95-391]()

## Control Flow Resolution

During the lifting process, when a branch or jump instruction is encountered, the `PathSolver` analyzes the branch target to determine where execution may continue. This involves constraint solving and symbolic analysis to compute all possible destination addresses.

### Path Resolution Process

The `solvePath()` function is the entry point for resolving control flow. It attempts to determine if a target operand (often a register or memory location) resolves to a constant or a set of possible basic block addresses.

**Path Resolution Flow Diagram**

```mermaid
graph TD
    BRANCH["Branch/Jump Instruction"]
    SOLVE["PathSolver::solvePath"]
    
    BRANCH --> SOLVE
    
    SOLVE --> CHECK1{"Is target<br/>ConstantInt?"}
    CHECK1 -->|Yes| DIRECT["Create direct branch"]
    CHECK1 -->|No| TRY_SOLVE
    
    TRY_SOLVE["getConstraintVal"]
    TRY_SOLVE --> CHECK2{"Constraint<br/>solved?"}
    CHECK2 -->|Yes| DIRECT
    CHECK2 -->|No| COMPUTE
    
    COMPUTE["computePossibleValues"]
    COMPUTE --> CHECK3{"How many<br/>values?"}
    
    CHECK3 -->|1| SINGLE["Single target:<br/>CreateBr"]
    CHECK3 -->|2| COND["Conditional branch:<br/>CreateCondBr<br/>branch_backup"]
    CHECK3 -->|">2"| ERROR["UNREACHABLE"]
```

The PathSolver handles three main cases:

| Case | Target Type | Action |
|------|-------------|--------|
| **Constant** | `ConstantInt` | Direct branch to fixed address. |
| **Single Value** | One possible value from symbolic analysis | Direct branch to computed address. |
| **Two Values** | Binary choice (e.g., `jnz`) | Conditional branch with state backup via `branch_backup`. |
| **Multiple Values** | More than two targets | Currently triggers `llvm_unreachable`. |

For details, see [PathSolver](#4.1).

## Optimization Pipeline

After lifting completes, the `run_opts()` function in `MergenPB.hpp` orchestrates the transformation of raw LLVM IR into clean, optimized code. This process uses a fixpoint loop that interleaves standard LLVM passes with custom Mergen passes.

### Iterative Optimization (O1 Level)
The pipeline first runs a loop that applies LLVM `O1` optimizations alongside:
*   `GEPLoadPass`: Folds loads from concrete binary addresses into constants.
*   `ReplaceTruncWithLoadPass`: Optimizes `load` + `trunc` patterns.
*   `PromotePseudoStackPass`: Identifies stack-relative GEPs and promotes them to dedicated stack allocations.
*   `PromotePseudoMemory`: Converts pseudo-memory GEPs to standard pointer arithmetic.

The loop continues as long as the instruction count changes, ensuring all constant propagation opportunities are exhausted.

### Final Optimization (O2 Level)
Once the fixpoint is reached, a final `O2` pipeline is executed to perform more aggressive global optimizations. Post-optimization passes like `SwitchNormalizationPass` and `DeadArgumentEliminationPass` are applied to clean up the function signatures and control flow structures.

For details, see [Custom LLVM Passes](#4.2) and [IR Generation and Caching](#4.3).

Sources: [lifter/core/MergenPB.hpp:49-104]()

## Custom Optimization Passes Overview

Mergen implements several custom LLVM passes targeting patterns specific to lifted binary code. These passes bridge the gap between the flat memory model used during lifting and the structured memory model LLVM expects.

| Pass | Purpose | Key Logic |
|------|---------|-----------|
| `PromotePseudoStackPass` | Segregates stack memory from global memory. | Rewrites GEPs with offsets within `stackLower` and `stackUpper` to use a local stack `alloca`. [lifter/analysis/CustomPasses.hpp:95-167]() |
| `GEPLoadPass` | Constant propagation from binary data. | Uses `FileReader` to read bytes from the original binary when a `load` target is a constant address. [lifter/analysis/CustomPasses.hpp:170-220]() |
| `PromotePseudoMemory` | Simplifies memory addressing. | Converts `getelementptr` on the global memory object into `inttoptr` for better LLVM alias analysis. [lifter/analysis/CustomPasses.hpp:273-309]() |
| `ResizeAllocatedStackPass` | Minimizes stack allocation size. | Analyzes all stack accesses to find the true minimum/maximum offsets and shrinks the `alloca` accordingly. [lifter/analysis/CustomPasses.hpp:310-391]() |
| `ReplaceTruncWithLoadPass` | Optimizes type conversions. | Replaces a wide load followed by a truncation with a narrower direct load. [lifter/analysis/CustomPasses.hpp:222-264]() |

For detailed documentation of each pass, see [Custom LLVM Passes](#4.2).

## Inline and Outline Policy

Mergen employs a sophisticated inlining strategy to handle complex control flow, such as obfuscated jumps and virtual machine loops. 

*   **Speculative Inlining**: The `SpeculativeCallInfo` and `maxCallInlineBudget` systems allow the lifter to inline function calls even when they aren't explicitly marked, which is essential for devirtualization.
*   **Outlining**: Uses `.pdata` (exception handling data) to identify function boundaries and determine when to stop inlining and create an "outline" (a call to a separate lifted function).
*   **Import Thunks**: Detects calls to external DLLs (imports) and prevents inlining, instead generating a standard call to the external symbol.

For details, see [Inline and Outline Policy](#4.4).

## Diagnostics and IR Output

The system produces structured diagnostics via `LiftDiagnostics` and generates two stages of IR:
1.  **Unoptimized (`output_no_opts.ll`)**: The raw output of the lifter, preserving all pseudo-memory accesses and explicit flag updates.
2.  **Optimized (`output.ll`)**: The final result after the `MergenPB` pipeline, suitable for analysis or recompilation.

For details, see [IR Generation and Caching](#4.3).

---

# Page: PathSolver

# PathSolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/PathSolver.cpp](lifter/analysis/PathSolver.cpp)
- [lifter/analysis/PathSolver.h](lifter/analysis/PathSolver.h)
- [lifter/analysis/PathSolver.ipp](lifter/analysis/PathSolver.ipp)
- [lifter/core/CommandLineHelpers.hpp](lifter/core/CommandLineHelpers.hpp)
- [lifter/core/Includes.h](lifter/core/Includes.h)
- [lifter/core/InlinePolicy.hpp](lifter/core/InlinePolicy.hpp)
- [lifter/memory/GEPTracker.ipp](lifter/memory/GEPTracker.ipp)
- [lifter/memory/MemoryPolicySetup.hpp](lifter/memory/MemoryPolicySetup.hpp)
- [lifter/semantics/OperandUtils.ipp](lifter/semantics/OperandUtils.ipp)

</details>



## Purpose and Scope

The `PathSolver` subsystem is responsible for analyzing and resolving control flow during binary lifting. When the lifter encounters branch instructions (jumps, calls, conditional branches), `PathSolver` determines the target addresses and generates appropriate LLVM IR control flow structures. It handles constant targets, conditional branches with symbolic conditions, and integrates with symbolic analysis to compute possible branch destinations.

This subsystem manages `BBInfo` (Basic Block Information), handles loop generalization for back-edges, and coordinates state backups when multiple execution paths must be explored.

---

## Overview

`PathSolver` operates at the intersection of disassembly and IR generation. When a control flow instruction is lifted, the target address may be:

1.  **Constant**: A direct jump to a known address.
2.  **Solvable**: A symbolic expression that can be reduced to a constant via LLVM simplification.
3.  **Conditional**: An expression with two possible values (binary branch).
4.  **Multi-valued**: An expression with more than two possible values (currently results in `UNREACHABLE`).

**Diagram: PathSolver Logic Flow**

```mermaid
graph TB
    subgraph "Instruction Semantics"
        LIFT["liftInstructionSemantics()"]
        TARGET["Target Value<br/>(llvm::Value*)"]
    end
    
    subgraph "PathSolver Core"
        SOLVE["solvePath()"]
        CONST{"Is Constant?"}
        CONSTRAINT["getConstraintVal()"]
        POSSIBLE["computePossibleValues()"]
    end
    
    subgraph "Target Resolution"
        RES_BLOCK["resolveTargetBlock()"]
        GEN_LOOP{"Generalize Loop?"}
        BACK_EDGE{"Reused Back-edge?"}
    end
    
    subgraph "IR Generation"
        DIRECT["CreateBr()"]
        COND["CreateCondBr()"]
    end
    
    LIFT --> TARGET
    TARGET --> SOLVE
    
    SOLVE --> CONST
    CONST -- "Yes" --> RES_BLOCK
    CONST -- "No" --> CONSTRAINT
    
    CONSTRAINT -- "Solved" --> RES_BLOCK
    CONSTRAINT -- "Unsolved" --> POSSIBLE
    
    POSSIBLE -- "1 Value" --> RES_BLOCK
    POSSIBLE -- "2 Values" --> COND
    
    RES_BLOCK --> GEN_LOOP
    GEN_LOOP --> BACK_EDGE
    BACK_EDGE --> DIRECT
    
    style SOLVE fill:#ffffff
    style RES_BLOCK fill:#ffffff
```
Sources: [lifter/analysis/PathSolver.ipp:21-22](), [lifter/analysis/PathSolver.ipp:100-117](), [lifter/analysis/PathSolver.ipp:119-138]()

---

## Core Functions

### solvePath()

The `solvePath()` function is the primary entry point for control flow resolution. It is a template method defined in the lifter class. It utilizes a `pv_cache` (possible values cache) which is cleared at the start of each invocation to ensure assumptions from different branch paths do not conflict [lifter/analysis/PathSolver.ipp:28-28]().

**Signature:**
[lifter/analysis/PathSolver.ipp:21-22]()
```cpp
MERGEN_LIFTER_DEFINITION_TEMPLATES(PATH_info)::solvePath(
    llvm::Function* function, uint64_t& dest, Value* simplifyValue)
```

**Address Normalization:**
The function includes a `normalizeTargetAddress` lambda that handles image base widening for 32-bit targets on 64-bit systems, ensuring the target RVA is correctly mapped to the paged memory space [lifter/analysis/PathSolver.ipp:29-44]().

**Target Block Resolution:**
The `resolveTargetBlock` lambda manages basic block creation and retrieval:
*   **Back-edge Reuse**: Checks `getLiftedBackedgeBB(target)` to identify loops [lifter/analysis/PathSolver.ipp:54-56]().
*   **Loop Generalization**: If a backward jump is detected and generalization is allowed, it may replace the target with a generalized loop block to prevent infinite unrolling [lifter/analysis/PathSolver.ipp:64-84]().

### getConstraintVal()

`getConstraintVal()` attempts to solve a symbolic constraint to a concrete address using LLVM's analysis passes.

**Logic:**
1.  **Constant Check**: Returns immediately if the value is already a `ConstantInt` [lifter/analysis/PathSolver.cpp:29-32]().
2.  **Constant Folding**: Uses `ConstantFoldInstruction` to reduce expressions with constant operands [lifter/analysis/PathSolver.cpp:41-47]().
3.  **Instruction Simplification**: Uses `simplifyInstruction` with a `SimplifyQuery` to handle identities and known-bits analysis [lifter/analysis/PathSolver.cpp:50-57]().

Sources: [lifter/analysis/PathSolver.cpp:24-60]()

---

## Branch Handling Strategies

### Constant or Single Target
If `computePossibleValues()` returns exactly one value, or if the value is a constant, the solver:
1.  Calls `resolveTargetBlock` to get the destination `BasicBlock` [lifter/analysis/PathSolver.ipp:106-106]().
2.  Emits an unconditional branch: `builder->CreateBr(resolved.block)` [lifter/analysis/PathSolver.ipp:108-108]().
3.  Updates `blockInfo` and pushes it to `unvisitedBlocks` [lifter/analysis/PathSolver.ipp:110-112]().

### Conditional Branch (Two Targets)
When two possible values are identified, `PathSolver` attempts to reconstruct the high-level condition:

1.  **Condition Extraction**: It tries to extract the condition from a `SelectInst` if the `simplifyValue` matches the `SelectInst`'s true/false values [lifter/analysis/PathSolver.ipp:170-181]().
2.  **Fallback Comparison**: If extraction fails, it creates an explicit `ICMP_EQ` comparison between the `simplifyValue` and the first possible target [lifter/analysis/PathSolver.ipp:206-209]().
3.  **State Backup**: It calls `branch_backup()` for both the true and false paths, allowing the lifter's worklist algorithm to explore both branches independently [lifter/analysis/PathSolver.ipp:90-95]().

Sources: [lifter/analysis/PathSolver.ipp:143-210]()

---

## Memory and GEP Integration

PathSolver relies on the memory system to resolve targets loaded from memory. The `GEPTracker` (implemented in `GEPTracker.ipp`) provides the underlying byte-level tracking.

**Combined Value Retrieval:**
`retrieveCombinedValue` is used to reconstruct a value from the concolic buffer. If the memory policy defines a range as `SYMBOLIC`, the tracker preserves the symbolic fallback from the original load [lifter/memory/GEPTracker.ipp:78-91]().

**Diagram: Memory to PathSolver Data Flow**

```mermaid
graph LR
    subgraph "Memory System"
        BUFFER["Concolic Buffer<br/>(ValueByteReference)"]
        POLICY["MemoryPolicy<br/>(CONCRETE/SYMBOLIC)"]
        GEP["retrieveCombinedValue()"]
    end
    
    subgraph "Analysis"
        S_VAL["simplifyValue<br/>(llvm::Value*)"]
        PS["PathSolver::solvePath()"]
    end
    
    BUFFER --> GEP
    POLICY --> GEP
    GEP --> S_VAL
    S_VAL --> PS
```
Sources: [lifter/memory/GEPTracker.ipp:78-102](), [lifter/memory/MemoryPolicySetup.hpp:9-20]()

---

## BBInfo Management

The `BBInfo` structure tracks the state of basic blocks within the lifter's worklist.

| Field / Action | Implementation Detail |
| :--- | :--- |
| **Address Tracking** | Maps a concrete binary address to an LLVM `BasicBlock*` [lifter/analysis/PathSolver.ipp:110-110](). |
| **Worklist Integration** | New blocks are pushed to `unvisitedBlocks` for subsequent processing [lifter/analysis/PathSolver.ipp:112-112](). |
| **Back-edge Detection** | Uses `visitedAddresses` and address comparison to detect potential loops [lifter/analysis/PathSolver.ipp:58-60](). |
| **Backup Mechanism** | `backupQueuedTarget` ensures the lifter state (registers/memory) is saved before switching paths [lifter/analysis/PathSolver.ipp:90-95](). |

Sources: [lifter/analysis/PathSolver.ipp:110-114](), [lifter/analysis/PathSolver.ipp:58-68]()

---

## Summary of PATH_info

The `PATH_info` enum (defined in `PathSolver.h`) categorizes the result of a path resolution attempt:

*   `PATH_unsolved` (0): No concrete target could be determined [lifter/analysis/PathSolver.h:7-7]().
*   `PATH_solved` (1): A single concrete target was successfully resolved [lifter/analysis/PathSolver.h:8-8]().
*   `PATH_multi_solved` (2): Multiple targets resolved (e.g., via a Switch instruction) [lifter/analysis/PathSolver.h:9-9]().

Sources: [lifter/analysis/PathSolver.h:6-10]()

---

# Page: Custom LLVM Passes

# Custom LLVM Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/CustomPasses.hpp](lifter/analysis/CustomPasses.hpp)
- [lifter/core/MergenPB.hpp](lifter/core/MergenPB.hpp)

</details>



This document describes the custom LLVM optimization passes implemented in Mergen. These passes are specialized transformations designed to optimize and normalize the LLVM IR produced during the binary lifting process. They are primarily defined in [lifter/analysis/CustomPasses.hpp]() and integrated into the optimization pipeline via `MergenPB.hpp`.

## 1. Overview

Mergen implements several custom LLVM passes to handle binary-specific transformations that standard LLVM optimization passes cannot address. These passes operate on the LLVM IR and are orchestrated by the `run_opts()` function in [lifter/core/MergenPB.hpp:21-104]().

The custom passes perform the following transformations:

| Pass Class | Primary Transformation |
|------------|------------------------|
| `GEPLoadPass` | Replaces `getelementptr` + `load` sequences with constant values when memory content is known from the binary file (e.g., `.text` or `.rdata` sections). |
| `ReplaceTruncWithLoadPass` | Replaces `load i64` + `trunc i32` sequences with direct `load i32` operations to simplify the IR. |
| `PromotePseudoStackPass` | Segregates stack accesses from general memory by redirecting GEP instructions with offsets within the stack reserve range to a dedicated stack allocation. |
| `PromotePseudoMemory` | Converts `getelementptr` instructions on the main memory object to simpler `inttoptr` instructions after stack promotion. |
| `ResizeAllocatedStackPass` | Reduces stack allocation size by analyzing minimum offset usage and adjusting all dependent GEP instructions. |
| `BasicBlockDotGraphPass` | Generates DOT graph visualizations of control flow for debugging. |

**Diagram: Pass Orchestration in MergenPB**

```mermaid
flowchart TD
    subgraph "MergenPB::run_opts()"
        Start["Start run_opts"]
        O0["buildPerModuleDefaultPipeline(O0)"]
        
        subgraph FixpointLoop["Iterative Fixpoint Loop"]
            O1["buildPerModuleDefaultPipeline(O1)"]
            GLP["GEPLoadPass"]
            RTWLP["ReplaceTruncWithLoadPass"]
            PPSP["PromotePseudoStackPass"]
            PPM["PromotePseudoMemory"]
            Check{"Instruction Count Changed?"}
            
            O1 --> GLP
            GLP --> RTWLP
            RTWLP --> PPSP
            PPSP --> PPM
            PPM --> Check
            Check -- "Yes" --> O1
        end

        O2["buildPerModuleDefaultPipeline(O2)"]
        Post["Post-Optimization Passes<br/>(SwitchNormalization, DeadArgElim, CanonicalNaming)"]
        
        Start --> O0
        O0 --> FixpointLoop
        Check -- "No" --> O2
        O2 --> Post
    end
```
Sources: [lifter/core/MergenPB.hpp:21-104](), [lifter/analysis/CustomPasses.hpp:1-22]()

## 2. Pass Orchestration (MergenPB)

The `run_opts()` function in [lifter/core/MergenPB.hpp:21-104]() orchestrates the custom passes using LLVM's modern `PassBuilder` and `PassManager` infrastructure.

### 2.1 Iterative Optimization Strategy
Mergen uses a fixpoint iteration strategy (lines 49-74). It repeatedly runs a sequence of passes until the module's instruction count stabilizes:
1. **O1 Pipeline**: Standard LLVM O1 optimizations [lifter/core/MergenPB.hpp:54-55]().
2. **Custom Passes**: `GEPLoadPass`, `ReplaceTruncWithLoadPass`, `PromotePseudoStackPass`, and `PromotePseudoMemory` [lifter/core/MergenPB.hpp:63-67]().
3. **Change Detection**: Compares `module->getInstructionCount()` before and after the run [lifter/core/MergenPB.hpp:52, 71-73]().

### 2.2 Finalization
Once the fixpoint is reached, Mergen runs a final **O2 Pipeline** [lifter/core/MergenPB.hpp:93-94]() followed by normalization passes:
- `SwitchNormalizationPass` [lifter/core/MergenPB.hpp:100]()
- `DeadArgumentEliminationPass` [lifter/core/MergenPB.hpp:101]()
- `CanonicalNamingPass` [lifter/core/MergenPB.hpp:102]()

Sources: [lifter/core/MergenPB.hpp:21-104]()

## 3. Custom Pass Implementations

### 3.1 GEPLoadPass
The `GEPLoadPass` [lifter/analysis/CustomPasses.hpp:233-286]() performs constant folding for memory loads. It checks if a `LoadInst` targets a constant offset in a memory region that is considered "concrete" (non-symbolic) according to the `MemoryPolicy`.

- **Logic**: It iterates through `GetElementPtrInst` users [lifter/analysis/CustomPasses.hpp:244](). If the offset is a `ConstantInt` and the address is not symbolic [lifter/analysis/CustomPasses.hpp:248-251](), it attempts to read the bytes directly from the binary file using `file.readMemory` [lifter/analysis/CustomPasses.hpp:264]().
- **Result**: Replaces the `LoadInst` with a `ConstantInt` [lifter/analysis/CustomPasses.hpp:271]().

Sources: [lifter/analysis/CustomPasses.hpp:233-286]()

### 3.2 PromotePseudoStackPass
This pass [lifter/analysis/CustomPasses.hpp:95-231]() identifies memory accesses that fall within the stack range and redirects them to a true LLVM `alloca`.

- **Stack Bounds**: Derived from the PE header's stack reserve [lifter/analysis/CustomPasses.hpp:101-107]().
- **Analysis**: It scans GEPs for offsets between `stackLower` and `stackUpper` [lifter/analysis/CustomPasses.hpp:168](). It uses `KnownBits` analysis to handle non-constant offsets that are guaranteed to stay within stack bounds [lifter/analysis/CustomPasses.hpp:179-184]().
- **Transformation**: Creates a `stackmemory` alloca in the entry block [lifter/analysis/CustomPasses.hpp:211-218]() and updates GEP operands to point to this new allocation [lifter/analysis/CustomPasses.hpp:223]().

**Diagram: Stack Promotion Data Flow**

```mermaid
flowchart LR
    subgraph "Before: Pseudo Memory"
        MemArg["%memory (Argument)"]
        GEP1["GEP %memory, Offset(0x14FF00)"]
        Load1["Load %GEP1"]
        MemArg --> GEP1 --> Load1
    end

    subgraph "After: PromotePseudoStackPass"
        StackAlloc["%stackmemory (Alloca)"]
        GEP2["GEP %stackmemory, Offset(0x14FF00)"]
        Load2["Load %GEP2"]
        StackAlloc --> GEP2 --> Load2
    end

    Note["Offset 0x14FF00 is within<br/>[stackLower, stackUpper]"]
```
Sources: [lifter/analysis/CustomPasses.hpp:95-231]()

### 3.3 PromotePseudoMemory
The `PromotePseudoMemory` pass [lifter/analysis/CustomPasses.hpp:343-379]() simplifies the remaining memory GEPs (those not promoted to the stack).

- **Logic**: It finds GEPs where the pointer operand is the main memory allocation [lifter/analysis/CustomPasses.hpp:357-358]().
- **Transformation**: It replaces the GEP with an `IntToPtr` instruction using the GEP's offset operand [lifter/analysis/CustomPasses.hpp:359-360](). This converts the "pseudo-memory" object model into a standard flat memory pointer model.

Sources: [lifter/analysis/CustomPasses.hpp:343-379]()

### 3.4 ReplaceTruncWithLoadPass
This pass [lifter/analysis/CustomPasses.hpp:288-334]() optimizes a specific pattern often seen in lifted code: an `i64` load followed immediately by a truncation to `i32`.

- **Logic**: It looks for `TruncInst` where the source is a `LoadInst` [lifter/analysis/CustomPasses.hpp:307-310]().
- **Transformation**: It creates a new `LoadInst` of the target type (`i32`) from the same pointer [lifter/analysis/CustomPasses.hpp:313-315](), allowing LLVM to optimize the memory access width.

Sources: [lifter/analysis/CustomPasses.hpp:288-334]()

### 3.5 ResizeAllocatedStackPass
The `ResizeAllocatedStackPass` [lifter/analysis/CustomPasses.hpp:381-462]() optimizes the size of the `alloca` created by `PromotePseudoStackPass`.

- **Logic**: It performs a "chain look" [lifter/analysis/CustomPasses.hpp:387-399]() on all users of the stack allocation to find the minimum offset actually accessed.
- **Transformation**: It creates a new, smaller `alloca` [lifter/analysis/CustomPasses.hpp:444-445]() and subtracts the minimum offset from all GEP instructions [lifter/analysis/CustomPasses.hpp:453](). This effectively "shrinks" the stack frame to its minimum required size.

Sources: [lifter/analysis/CustomPasses.hpp:381-462]()

### 3.6 BasicBlockDotGraphPass
A utility pass [lifter/analysis/CustomPasses.hpp:25-93]() that generates a `.dot` file representing the Control Flow Graph (CFG) of the module. It sanitizes basic block names to be compatible with Graphviz [lifter/analysis/CustomPasses.hpp:44-69]().

Sources: [lifter/analysis/CustomPasses.hpp:25-93]()

---

# Page: IR Generation and Caching

# IR Generation and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/LiftDiagnostics.hpp](lifter/core/LiftDiagnostics.hpp)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterPipeline.hpp](lifter/core/LifterPipeline.hpp)
- [lifter/core/LifterPipelineStages.hpp](lifter/core/LifterPipelineStages.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/semantics/Semantics.ipp](lifter/semantics/Semantics.ipp)
- [testcases/rewrite_smoke/calc_sum_to_n.c](testcases/rewrite_smoke/calc_sum_to_n.c)

</details>



This page describes the LLVM IR generation pipeline in Mergen, focusing on the mechanisms used to ensure efficient instruction lifting, redundant operation elimination via caching, and the structured output of both unoptimized and optimized IR.

## IR Generation Pipeline

The IR generation process is orchestrated within the `lifterClass` and its concolic implementation. The pipeline transforms disassembled x86-64 instructions into LLVM IR through a series of stages involving operand resolution, semantic lifting, and immediate simplification.

```mermaid
graph TD
    subgraph "IR Generation Flow"
        A["liftInstruction()"] --> B["Operand Resolution"]
        B --> C["liftInstructionSemantics()"]
        C --> D["Mnemonic Dispatch (switch)"]
        D --> E["Semantic Helpers (Semantics_*.ipp)"]
        E --> F["InstSimplifyFolder / IRBuilder"]
        F --> G["InstructionCache Lookup/Insert"]
    end
    
    subgraph "Code Entities"
        C_func["lifterClass::liftInstructionSemantics"]
        D_macro["x86_64_opcodes.x"]
        F_folder["llvm::InstSimplifyFolder"]
        G_cache["InstructionCache"]
    end

    C --- C_func
    D --- D_macro
    F --- F_folder
    G --- G_cache
```
Sources: [lifter/semantics/Semantics.ipp:45-124](), [lifter/core/LifterClass.hpp:101-152]()

### InstSimplifyFolder and Pattern Matching
Mergen utilizes `llvm::InstSimplifyFolder` [lifter/core/LifterClass.hpp:28]() to perform on-the-fly simplification during IR construction. When the `IRBuilder` creates instructions, the folder attempts to fold constants or simplify expressions (e.g., `add x, 0` to `x`) before they are even inserted into the basic block. Additionally, `llvm::PatternMatch` [lifter/core/LifterClass.hpp:36]() is used within semantic handlers to identify existing IR patterns that can be optimized or combined, reducing the noise in the generated code.

## Instruction Caching

To prevent the generation of redundant LLVM instructions for identical x86 operations within the same context, Mergen implements an `InstructionCache`.

### InstructionKey and Cache Map
The cache uses an `InstructionKey` [lifter/core/LifterClass.hpp:54-99]() to uniquely identify an operation based on its operands or destination type.
- **Operand1/Operand2**: The LLVM `Value*` inputs to the instruction.
- **DestType**: Used for operations like conversions where the output type defines the uniqueness.

The `InstructionCache` [lifter/core/LifterClass.hpp:101-152]() maintains an array of `SmallDenseMap` objects, indexed by the instruction opcode. This allows $O(1)$ lookup for common arithmetic and logical operations.

| Component | Implementation Detail |
| :--- | :--- |
| **Storage** | `std::array<CacheMap, 100> opcodeCaches` [lifter/core/LifterClass.hpp:106]() |
| **Key Hash** | `llvm::hash_combine(key.operand1, key.operand2)` [lifter/core/LifterClass.hpp:77]() |
| **Insertion** | `insert(uint8_t opcode, const InstructionKey& key, Value* value)` [lifter/core/LifterClass.hpp:109]() |
| **Lookup** | `lookup(uint8_t opcode, const InstructionKey& key)` [lifter/core/LifterClass.hpp:114]() |

Sources: [lifter/core/LifterClass.hpp:54-152]()

## GEP Caching and Memory Tracking

Memory accesses are handled through the `GEPTracker`. This component caches `GetElementPtr` (GEP) instructions to ensure that multiple accesses to the same symbolic or concrete memory offset reuse the same pointer calculation.

- **GEP Caching**: When a memory operand is resolved, the lifter checks the `GEPTracker` for an existing pointer to that address/offset.
- **Value Mapping**: It tracks `ValueByteReference` objects to link LLVM values back to their original memory bytes.

Sources: [lifter/core/LifterClass.hpp:6](), [lifter/core/LifterClass.hpp:350-355]()

## LiftDiagnostics Structured Output

The `LiftDiagnostics` class [lifter/core/LiftDiagnostics.hpp:69]() provides a structured way to capture events, warnings, and errors during the IR generation pipeline.

### Diagnostic Categories
Diagnostics are categorized by `DiagCode` [lifter/core/LiftDiagnostics.hpp:22-51]():
- **Instruction (1xx)**: Unimplemented or unsupported opcodes.
- **Control Flow (2xx)**: Unresolved indirect jumps or switches.
- **Call (3xx)**: Decisions regarding inlining vs. outlining (e.g., `CallOutlinedPdata`).
- **Pipeline (5xx)**: Completion status and budget exhaustion.

### JSON Serialization
At the end of the lifting process, `emitLiftOutputs` calls `diagnostics.toJson()` [lifter/core/LifterPipelineStages.hpp:86]() to produce `output_diagnostics.json`. This file includes:
1. **Diagnostics**: An array of `DiagnosticEntry` objects with severity and addresses.
2. **Profile**: Timing data for each pipeline stage (e.g., `lift`, `optimization`).
3. **Lift Stats**: Counters for instructions lifted and blocks completed [lifter/core/LiftDiagnostics.hpp:61-67]().

Sources: [lifter/core/LiftDiagnostics.hpp:1-211](), [lifter/core/LifterPipelineStages.hpp:83-102]()

## Two-Stage Output (Unoptimized vs. Optimized)

The Mergen pipeline explicitly produces two versions of the LLVM IR to assist in debugging and to preserve the "raw" lifting results before aggressive LLVM passes alter the structure.

```mermaid
sequenceDiagram
    participant LD as LiftDriver
    participant LC as LifterClass
    participant LPS as LifterPipelineStages
    
    LD->>LC: lift() / runLiftWorklist()
    LC->>LC: finalizeIncompleteBlocks()
    LPS->>LC: writeFunctionToFile("output_no_opts.ll")
    Note over LC: Unoptimized IR Stage
    LPS->>LC: run_opts()
    Note over LC: CustomPasses + O2 Pipeline
    LPS->>LC: writeFunctionToFile("output.ll")
    Note over LC: Optimized IR Stage
```

1. **Unoptimized IR (`output_no_opts.ll`)**: Generated immediately after the worklist loop completes. It contains the direct translation of x86 instructions, including all redundant flag updates and stack operations that haven't been elided yet [lifter/core/LifterPipelineStages.hpp:67]().
2. **Optimized IR (`output.ll`)**: Generated after `run_opts()` [lifter/core/LifterPipelineStages.hpp:76-80](). This version has undergone custom passes (like `PromotePseudoStackPass`) and standard LLVM optimizations (O2), resulting in cleaner, decompilation-ready code.

Sources: [lifter/core/LifterPipelineStages.hpp:64-82](), [lifter/core/LifterPipeline.hpp:32]()

---

# Page: Inline and Outline Policy

# Inline and Outline Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SPECULATIVE_INLINE_ISSUE.md](.github/SPECULATIVE_INLINE_ISSUE.md)
- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)

</details>



The Inline and Outline Policy determines whether the lifter should follow a `call` instruction and merge the callee's semantics into the current function (**Inlining**) or treat the call as an external black-box function by emitting a `CreateCall` instruction and applying ABI effects (**Outlining**). This decision is critical for deobfuscation, as obfuscators like VMP and Themida use `call` as a control-flow gadget that must be inlined, while standard library calls (e.g., `printf`, `operator<<`) must be outlined to prevent the lifter from becoming lost in complex, unrelated code [ .github/SPECULATIVE_INLINE_ISSUE.md:3-13 ]().

## Function Inline Policy Design

The policy is implemented using a CRTP (Curiously Recurring Template Pattern) through the `FunctionInlinePolicyBase` class, allowing for specialized policy implementations in different lifter variants [ lifter/core/InlinePolicy.hpp:24-26 ]().

### Key Components

*   **`FunctionInlinePolicy`**: The default implementation that manages a set of addresses explicitly marked for outlining [ lifter/core/InlinePolicy.hpp:45-47 ]().
*   **Address-Based Outlining**: The policy maintains a `std::set<uint64_t>` of addresses. If a `call` target exists in this set, it is outlined [ lifter/core/InlinePolicy.hpp:49-59 ]().
*   **Inclusion Logic**: The `shouldInline(uint64_t address)` method returns `false` if the address is present in the outline set, signaling the lifter to perform a `CreateCall` instead of descending into the target [ lifter/core/InlinePolicy.hpp:56-59 ]().

**Sources:** [ lifter/core/InlinePolicy.hpp:24-59 ]()

## Speculative Call Inlining

Mergen employs a speculative mechanism to handle calls where the intent (obfuscation gadget vs. real function) is not immediately clear.

### `SpeculativeCallInfo`
The lifter tracks the state of inlined calls using the `SpeculativeCallInfo` structure [ lifter/core/LifterClass.hpp:271-276 ]().
*   **`callDepth`**: Tracks nesting levels. The root function starts at depth 0.
*   **`instructionCount`**: Tracks how many instructions have been lifted within the current speculative scope.
*   **`maxCallInlineBudget`**: A configurable threshold (e.g., 14,000 for VMP) that limits how many instructions the lifter will process before bailing out of an inlined call [ .github/SPECULATIVE_INLINE_ISSUE.md:20-21 ]().

### Implementation Logic
1.  **Direct Constant Calls**: If the target is a constant address and not in the `inlinePolicy` set, the lifter attempts to inline [ lifter/core/LifterClass_Concolic.hpp:1440-1450 ]().
2.  **Budget Enforcement**: If `maxCallInlineBudget` is exceeded, the lifter stops inlining and treats the call as a terminal point or outlines it [ .github/SPECULATIVE_INLINE_ISSUE.md:20-21 ]().
3.  **Indirect Calls**: Calls to registers or memory (e.g., `call r9`) are automatically outlined as `UnknownIndirect` targets [ .github/SPECULATIVE_INLINE_ISSUE.md:19-19 ](), [ lifter/core/AbiCallContract.hpp:50-50 ]().

**Sources:** [ lifter/core/LifterClass.hpp:271-276 ](), [ lifter/core/LifterClass_Concolic.hpp:1440-1450 ](), [ .github/SPECULATIVE_INLINE_ISSUE.md:15-25 ]()

## Automatic Outlining Mechanisms

Mergen automatically populates the `inlinePolicy` outline set by analyzing PE metadata during the lifter setup phase in `createConfiguredLifterForRuntime` [ lifter/core/LifterStages.hpp:19-22 ]().

### Import Thunk Detection
The lifter identifies and outlines calls to external APIs by detecting Import Address Table (IAT) thunks.
*   **Mechanism**: It scans the PE Import Directory [ lifter/core/LifterStages.hpp:62-69 ]().
*   **IAT Mapping**: It maps IAT slot Virtual Addresses (VAs) to function names (e.g., `Kernel32!GetSystemTimeAsFileTime`) [ lifter/core/LifterStages.hpp:85-102 ]().
*   **Thunk Pattern**: Common thunks like `jmp [rip+disp32]` (FF 25) that point to external memory are auto-outlined [ .github/SPECULATIVE_INLINE_ISSUE.md:18-18 ]().

### .pdata-Based Outlining
The `.pdata` section (Exception Directory) contains `RUNTIME_FUNCTION` entries defining valid function boundaries for exception handling.
*   **Validation**: The lifter iterates through `.pdata` entries, validating `BeginAddress` and `EndAddress` [ lifter/core/LifterStages.hpp:113-130 ]().
*   **Policy Update**: Every valid function start found in `.pdata` (excluding the root entry point) is added to the `inlinePolicy` outline set [ lifter/core/LifterStages.hpp:132-134 ]().
*   **Impact**: This prevents the lifter from inlining standard functions that have proper unwind info, which is typical for non-obfuscated code but often missing for VM handlers [ .github/SPECULATIVE_INLINE_ISSUE.md:50-52 ]().

### PE Export Outlining
Functions exported via the PE Export Directory are treated as independent entry points and are automatically added to the outline set to prevent recursive or deep inlining of public API surfaces [ lifter/core/LifterStages.hpp:35-53 ]().

**Sources:** [ lifter/core/LifterStages.hpp:19-147 ](), [ .github/SPECULATIVE_INLINE_ISSUE.md:18-52 ]()

## Data Flow: Call Handling Decision

The following diagram illustrates how the lifter decides between inlining and outlining during the lifting of a `call` instruction.

### Call Decision Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction: CALL 0x140001000"]
        B["Is this an API or a VM Gadget?"]
    end

    subgraph "Code Entity Space"
        A --> C["lifterClass::lift_call()"]
        C --> D{"isConstantTarget?"}
        D -- "No (Indirect)" --> E["applyPostCallEffects()"]
        E --> F["CreateCall (Outline)"]
        
        D -- "Yes" --> G{"inlinePolicy.shouldInline(addr)?"}
        G -- "No (In Outline Set)" --> F
        
        G -- "Yes" --> H{"Speculative Budget Exceeded?"}
        H -- "Yes" --> F
        H -- "No" --> I["lifterClass::inlineCall()"]
        I --> J["Push Worklist (Inline)"]
    end
```
**Sources:** [ lifter/core/LifterClass_Concolic.hpp:1440-1460 ](), [ lifter/core/InlinePolicy.hpp:56-59 ](), [ .github/SPECULATIVE_INLINE_ISSUE.md:28-36 ]()

## Design Tradeoffs and Challenges

The policy design balances deobfuscation depth against analysis stability, as documented in `SPECULATIVE_INLINE_ISSUE.md`.

| Scenario | Preferred Action | Detection Strategy | Tradeoff |
| :--- | :--- | :--- | :--- |
| **VMP VM Entry** | Inline | Must inline to deobfuscate | Requires massive budget (>10k instructions) [ .github/SPECULATIVE_INLINE_ISSUE.md:30-30 ]() |
| **Import Thunks** | Outline | IAT/`.idata` lookup | Reliable for DLLs; fails for static linking [ .github/SPECULATIVE_INLINE_ISSUE.md:32-32 ]() |
| **Static Library** | Outline | `.pdata` boundaries | Relies on metadata which obfuscators might strip [ .github/SPECULATIVE_INLINE_ISSUE.md:34-34 ]() |
| **Symbolic Calls** | Outline | Non-constant operand | Always safe; loses some deobfuscation if target is resolvable [ .github/SPECULATIVE_INLINE_ISSUE.md:33-33 ]() |

### Implementation of Hybrid Policy
Mergen currently uses a layered approach:
1.  **Layer 1**: Auto-outline imports via `.idata` [ lifter/core/LifterStages.hpp:62-106 ]().
2.  **Layer 2**: Auto-outline function boundaries via `.pdata` [ lifter/core/LifterStages.hpp:113-147 ]().
3.  **Layer 3**: Manual override via `--outline` CLI flag, feeding into `inlinePolicy.addAddress()` [ .github/SPECULATIVE_INLINE_ISSUE.md:62-65 ]().

**Sources:** [ .github/SPECULATIVE_INLINE_ISSUE.md:28-67 ](), [ lifter/core/LifterStages.hpp:19-147 ]()

## Code Entity Association

This diagram bridges the high-level policy concepts to the specific classes and data structures in the codebase.

### Policy Component Mapping
```mermaid
classDiagram
    class "FunctionInlinePolicyBase<FunctionInlinePolicy>" {
        +shouldInline(address) bool
    }
    class "FunctionInlinePolicy" {
        -outlineAddresses std::set
        +addAddress(address)
    }
    class "lifterConcolic" {
        +inlinePolicy FunctionInlinePolicy
        +speculativeCallInfo SpeculativeCallInfo
        +importMap std::map
    }
    class "LifterStages" {
        <<Namespace>>
        +createConfiguredLifterForRuntime()
    }

    "LifterStages" ..> "FunctionInlinePolicy" : "Populates via .pdata/.idata"
    "lifterConcolic" *-- "FunctionInlinePolicy" : "Uses for call decisions"
    "FunctionInlinePolicyBase<FunctionInlinePolicy>" <|-- "FunctionInlinePolicy" : "CRTP Implementation"
```
**Sources:** [ lifter/core/InlinePolicy.hpp:24-47 ](), [ lifter/core/LifterClass.hpp:271-276 ](), [ lifter/core/LifterStages.hpp:19-22 ]()

---

# Page: Common Definitions

# Common Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/disasm/CommonMnemonics.h](lifter/disasm/CommonMnemonics.h)

</details>



## Purpose and Scope

This page documents the central definitions in [lifter/core/Includes.h](), which serves as the primary header file included by all components of Mergen. This file establishes LLVM type aliases for IR manipulation, platform-specific preprocessor directives, custom enumerations for control flow analysis, and data structures for register management. Additionally, this page covers the global register and mnemonic definitions found in [lifter/disasm/CommonRegisters.h]() and [lifter/disasm/CommonMnemonics.h]().

---

## File Structure Overview

The `Includes.h` file is organized into distinct sections that provide the foundational types and definitions for the entire Mergen codebase.

**Diagram: Organization of Includes.h**

```mermaid
graph TB
    INCLUDES["Includes.h"]
    
    PREPROC["Preprocessor Directives"]
    PLATFORM["Platform Configuration"]
    LLVM_INCLUDE["LLVM Headers"]
    ALIASES["Type Aliases"]
    MAPS["Register Maps"]
    ENUMS["Control Flow Enums"]
    CONST["Constants"]
    
    INCLUDES --> PREPROC
    INCLUDES --> PLATFORM
    INCLUDES --> LLVM_INCLUDE
    INCLUDES --> ALIASES
    INCLUDES --> MAPS
    INCLUDES --> ENUMS
    INCLUDES --> CONST
    
    PREPROC --> CRT["_CRT_SECURE_NO_WARNINGS"]
    PREPROC --> SILENCE["_SILENCE_ALL_CXX20_DEPRECATION_WARNINGS"]
    PREPROC --> ZYDIS["ZYDIS_STATIC_BUILD"]
    
    PLATFORM --> WIN32["_WIN32 / NOMINMAX"]
    PLATFORM --> WARNINGS["#pragma warning(disable)"]
    PLATFORM --> LLVM_VER["LLVM_VERSION_MAJOR"]
    
    ALIASES --> VALUE["Value"]
    ALIASES --> INST["Instruction"]
    ALIASES --> TYPE["Type"]
    ALIASES --> BB["BasicBlock"]
    
    MAPS --> REGMAP["RegisterMap"]
    MAPS --> REVMAP["ReverseRegisterMap"]
    
    ENUMS --> OPAQUE["opaque_info"]
    ENUMS --> ROP["ROP_info"]
    ENUMS --> JMP["JMP_info"]
    
    CONST --> STACKP["STACKP_VALUE"]
```

**Sources:** [lifter/core/Includes.h:1-71]()

---

## Preprocessor Directives

The file begins with several preprocessor directives that configure the build environment and ensure compatibility across platforms and compilers.

### Security and Deprecation Warnings

| Macro | Purpose | Line |
|-------|---------|------|
| `_CRT_SECURE_NO_WARNINGS` | Disables CRT security warnings on Windows | 4 |
| `_SILENCE_ALL_CXX20_DEPRECATION_WARNINGS` | Suppresses C++20 deprecation warnings | 6 |
| `_SILENCE_ALL_CXX23_DEPRECATION_WARNINGS` | Suppresses C++23 deprecation warnings | 7 |

These macros ensure clean compilation on Visual Studio and other Windows compilers that emit warnings for standard C library functions [lifter/core/Includes.h:4-7]().

### Build Configuration

```cpp
#ifndef ZYDIS_STATIC_BUILD
#define ZYDIS_STATIC_BUILD
#endif
```

The `ZYDIS_STATIC_BUILD` macro [lifter/core/Includes.h:8-10]() ensures that Zydis is linked statically rather than dynamically. This is critical for the Zydis build variant.

### Platform-Specific Configuration

On Windows platforms [lifter/core/Includes.h:17-22](), the `NOMINMAX` macro prevents the Windows headers from defining `min` and `max` macros, which would conflict with `std::min` and `std::max`.

### Compiler Warning Suppression

These pragmas [lifter/core/Includes.h:14-15]() disable specific MSVC warnings:
- **4996**: Deprecated function warnings
- **4146**: Unary minus operator applied to unsigned type

### LLVM Version Compatibility

A compatibility shim [lifter/core/Includes.h:44-50]() provides a stream operator for `llvm::KnownBits` on LLVM versions prior to 17, ensuring that debugging code works across LLVM versions.

**Sources:** [lifter/core/Includes.h:3-22](), [lifter/core/Includes.h:44-50]()

---

## LLVM Type Aliases

To simplify IR generation code and improve readability, `Includes.h` defines shorthand aliases for frequently-used LLVM types.

**Diagram: LLVM Type Alias Mapping**

```mermaid
graph LR
    subgraph "Type Aliases in Mergen"
        VALUE["Value"]
        INSTRUCTION["Instruction"]
        TYPE_ALIAS["Type"]
        TWINE["Twine"]
        CONST_INT["ConstantInt"]
        CONSTANT["Constant"]
        APINT["APInt"]
        BASICBLOCK["BasicBlock"]
        SELECT["SelectInst"]
    end
    
    subgraph "LLVM Namespace"
        LLVM_VALUE["llvm::Value"]
        LLVM_INST["llvm::Instruction"]
        LLVM_TYPE["llvm::Type"]
        LLVM_TWINE["llvm::Twine"]
        LLVM_CINT["llvm::ConstantInt"]
        LLVM_CONST["llvm::Constant"]
        LLVM_API["llvm::APInt"]
        LLVM_BB["llvm::BasicBlock"]
        LLVM_SELECT["llvm::SelectInst"]
    end
    
    VALUE --> LLVM_VALUE
    INSTRUCTION --> LLVM_INST
    TYPE_ALIAS --> LLVM_TYPE
    TWINE --> LLVM_TWINE
    CONST_INT --> LLVM_CINT
    CONSTANT --> LLVM_CONST
    APINT --> LLVM_API
    BASICBLOCK --> LLVM_BB
    SELECT --> LLVM_SELECT
```

### Core Type Aliases

| Alias | LLVM Type | Usage | Line |
|-------|-----------|-------|------|
| `Value` | `llvm::Value` | Base class for all IR values | 34 |
| `Instruction` | `llvm::Instruction` | Represents a single IR instruction | 35 |
| `Type` | `llvm::Type` | Represents LLVM types (i32, i64, etc.) | 36 |
| `Twine` | `llvm::Twine` | Efficient string concatenation for names | 37 |
| `ConstantInt` | `llvm::ConstantInt` | Integer constants in IR | 38 |
| `Constant` | `llvm::Constant` | Base class for constants | 39 |
| `APInt` | `llvm::APInt` | Arbitrary-precision integers | 40 |
| `BasicBlock` | `llvm::BasicBlock` | Basic block container | 41 |
| `SelectInst` | `llvm::SelectInst` | Select instruction (ternary operator) | 42 |

These aliases are used extensively throughout the lifter implementation, particularly in [Instruction Semantics](#2.3) and [PathSolver](#4.1).

**Sources:** [lifter/core/Includes.h:34-42]()

---

## Register and Mnemonic Enums

Mergen uses unified enumerations to represent x86-64 registers and mnemonics, abstracting away the differences between disassembler backends (Zydis vs. Iced).

### RegisterInternal

Defined in [lifter/disasm/CommonRegisters.h:5](), `RegisterInternal` is a `uint16_t` enum class containing all supported x86 registers.
- **Range**: Includes GPRs (RAX, RBX, etc.), segment registers (CS, DS, etc.), control registers (CR0-CR15), and SIMD registers (XMM, YMM, ZMM).
- **Special Values**: `Invalid = 0` [lifter/disasm/CommonRegisters.h:6](), `None = 1` [lifter/disasm/CommonRegisters.h:7](), and `RIP = 192` [lifter/disasm/CommonRegisters.h:198]().

### MnemonicInternal

Defined in [lifter/disasm/CommonMnemonics.h:5](), `MnemonicInternal` is a `uint16_t` enum class containing all supported x86 instructions.
- **Range**: Covers standard arithmetic (ADD, SUB), control flow (JMP, CALL, RET), and specialized extensions (AES, AVX-512).
- **Special Values**: `Invalid = 0` [lifter/disasm/CommonMnemonics.h:6]().

**Sources:** [lifter/disasm/CommonRegisters.h:5-243](), [lifter/disasm/CommonMnemonics.h:5-1440]()

---

## Register Management Types

Mergen maintains bidirectional mappings between internal register IDs and their corresponding LLVM IR values.

### RegisterMap

```cpp
using RegisterMap = llvm::DenseMap<int, llvm::Value*>;
```

The `RegisterMap` type [lifter/core/Includes.h:56-58]() maps integer register identifiers (from `RegisterInternal`) to their current LLVM IR `Value*` representations.

### ReverseRegisterMap

```cpp
using ReverseRegisterMap = llvm::DenseMap<llvm::Value*, int>;
```

The `ReverseRegisterMap` type [lifter/core/Includes.h:55]() provides the inverse mapping, used for identifying which register a value originated from during optimization or debugging.

**Sources:** [lifter/core/Includes.h:55-58]()

---

## Control Flow Enumerations

Three enumerations encode information about control flow behavior, used by the [PathSolver](#4.1) during branch analysis.

### opaque_info

```cpp
enum opaque_info { NOT_OPAQUE = 0, OPAQUE_TRUE = 1, OPAQUE_FALSE = 2 };
```

Classifies conditional branches [lifter/core/Includes.h:60]():
- `NOT_OPAQUE`: Standard branch.
- `OPAQUE_TRUE`: Branch is statically determined to be always taken.
- `OPAQUE_FALSE`: Branch is statically determined to be never taken.

### ROP_info

```cpp
enum ROP_info { ROP_return = 0, REAL_return = 1 };
```

Distinguishes between return types [lifter/core/Includes.h:62-65]():
- `ROP_return`: `ret` used for ROP-style control flow (obfuscation).
- `REAL_return`: Standard function return.

### JMP_info

```cpp
enum JMP_info { JOP_jmp = 0, JOP_jmp_unsolved = 1 };
```

Tracks jump resolution [lifter/core/Includes.h:67-70]():
- `JOP_jmp`: Resolved target.
- `JOP_jmp_unsolved`: Indirect jump requiring symbolic analysis.

**Sources:** [lifter/core/Includes.h:60-70]()

---

## Constants

### STACKP_VALUE

```cpp
#define STACKP_VALUE 0x00000000014FEA0
```

The `STACKP_VALUE` constant [lifter/core/Includes.h:52-53]() defines the initial stack pointer (RSP) value.
- **Purpose**: Provides a concrete base for stack-relative memory addressing.
- **Integration**: The memory policy system treats the region around this value as `CONCRETE` memory, allowing the `GEPTracker` to resolve stack loads and stores during lifting.

**Sources:** [lifter/core/Includes.h:52-53]()

---

# Page: Debugging and Timing

# Debugging and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/Lifter.cpp](lifter/core/Lifter.cpp)
- [lifter/core/LifterApplication.hpp](lifter/core/LifterApplication.hpp)
- [lifter/core/Utils.cpp](lifter/core/Utils.cpp)
- [lifter/core/Utils.h](lifter/core/Utils.h)

</details>



This page documents the debugging and performance measurement infrastructure within Mergen. These utilities provide mechanisms for conditional logging, LLVM IR inspection, execution timing, and structured diagnostic output used throughout the lifting pipeline.

## 1. Debugging System Architecture

The debugging system is contained within the `debugging` namespace. It is designed to be lightweight, using a global toggle (`shouldDebug`) and a configurable output stream (`debugStream`) to minimize overhead when disabled.

### Code-to-System Mapping
The following diagram maps high-level debugging concepts to their specific implementations in the `lifter/core/` directory.

```mermaid
graph TD
    subgraph "Logic & Control"
        SD["shouldDebug (bool)"]
        DS["debugStream (llvm::raw_ostream*)"]
        ED["enableDebug()"]
        DID["doIfDebug()"]
    end

    subgraph "Output Macros"
        PV1["printvalue(x)"]
        PV2["printvalue2(x)"]
        PVF["printvalueforce(x)"]
    end

    subgraph "Implementation Entities"
        U_CPP["lifter/core/Utils.cpp"]
        U_H["lifter/core/Utils.h"]
    end

    ED -- "Sets" --> SD
    ED -- "Initializes" --> DS
    DID -- "Checks" --> SD
    PV1 -- "Calls" --> PLLVM["printLLVMValue()"]
    PV2 -- "Calls" --> PVAL["printValue()"]
    
    PLLVM -- "Defined in" --> U_H
    PVAL -- "Defined in" --> U_H
    ED -- "Defined in" --> U_CPP
    SD -- "Defined in" --> U_CPP
    DS -- "Defined in" --> U_CPP
```
Sources: [lifter/core/Utils.cpp:79-83](), [lifter/core/Utils.h:23-37](), [lifter/core/Utils.h:54-61]()

### 1.1 Core Components
*   **`shouldDebug`**: A global boolean flag that guards all non-forced debug operations [lifter/core/Utils.cpp:82]().
*   **`debugStream`**: A pointer to an `llvm::raw_ostream`. By default, `enableDebug` points this to a file (`debug.txt`) or `llvm::outs()` [lifter/core/Utils.cpp:86-103]().
*   **`increaseInstCounter`**: Increments a global counter `ic`, used to track the number of instructions processed during a lift session [lifter/core/Utils.cpp:80-81]().

## 2. Debugging Macros and Functions

Mergen utilizes a set of macros to simplify IR inspection. These macros handle the boilerplate of checking the debug state and formatting labels.

| Macro | Function Called | Description |
| :--- | :--- | :--- |
| `printvalue(x)` | `printLLVMValue` | Prints an LLVM `Value*` or `Instruction*` using its native `print` method if `shouldDebug` is true [lifter/core/Utils.h:24-27](). |
| `printvalue2(x)` | `printValue` | Prints standard C++ types (int, string, etc.) if `shouldDebug` is true [lifter/core/Utils.h:30-33](). |
| `printvalueforce(x)`| N/A | Unconditionally prints an LLVM value to `outs()`, bypassing the `shouldDebug` check [lifter/core/Utils.h:39-45](). |
| `UNREACHABLE(msg)` | `llvm_unreachable_internal` | Aborts execution with a message, file, and line number [lifter/core/Utils.h:14-20](). |

### 2.1 Conditional Execution
The `doIfDebug` function accepts a `std::function<void(void)>` (usually a lambda). This is used for expensive debugging logic that should only run when the `-d` flag is active [lifter/core/Utils.cpp:108-112]().

Example usage in `LifterApplication.hpp`:
[lifter/core/LifterApplication.hpp:38-43]()

## 3. Timing and Profiling

The `timer` namespace provides a high-resolution interface for measuring the performance of the lifting and optimization pipeline.

### Timing Data Flow
```mermaid
sequenceDiagram
    participant M as main()
    participant T as timer namespace
    participant LA as LifterApplication
    
    M->>T: startTimer()
    Note over T: Captures high_resolution_clock::now()
    M->>LA: runLifterApplication()
    LA->>T: stopTimer()
    T-->>LA: returns double (milliseconds)
    LA->>M: return status
```
Sources: [lifter/core/Lifter.cpp:89](), [lifter/core/LifterApplication.hpp:37](), [lifter/core/Utils.cpp:210-240]()

### 3.1 Key Functions
*   **`startTimer()`**: Captures the current time point using `std::chrono::high_resolution_clock` and sets the `running` state to true [lifter/core/Utils.cpp:218-221]().
*   **`stopTimer()`**: Calculates the duration since `startTime`, sets `running` to false, and returns the result in milliseconds [lifter/core/Utils.cpp:231-238]().
*   **`getTimer()`**: Returns the elapsed time without stopping the clock [lifter/core/Utils.cpp:223-229]().

## 4. Diagnostics and Error Reporting

While `debugging` is for developer inspection, `LiftDiagnostics` (part of the `lifter` class) provides structured feedback on the success or failure of the lifting process.

*   **Error Detection**: The `InitFunction_and_LiftInstructions` function checks `stageContext->lifter->diagnostics.hasErrors()` to determine if the pipeline succeeded [lifter/core/Lifter.cpp:51]().
*   **JSON Output**: Diagnostics are designed to be output as structured data for integration with external tools (e.g., `test.py` or web interfaces).

## 5. Command Line Integration

The debugging system is initialized early in the `main` function based on CLI arguments parsed by `argparser::parseArguments` [lifter/core/Lifter.cpp:62]().

*   **Enabling**: If `parseResult.enableDebug` is true, `debugging::enableDebug("debug.txt")` is called [lifter/core/Lifter.cpp:77-79]().
*   **Help**: `argparser::printHelp()` documents the `-d` / `--enable-debug` flags [lifter/core/Utils.cpp:123-131]().

Sources: [lifter/core/Lifter.cpp:55-80](), [lifter/core/Utils.cpp:123-131]()

---

# Page: Argument Parsing

# Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/analysis/PathSolver.cpp](lifter/analysis/PathSolver.cpp)
- [lifter/analysis/PathSolver.h](lifter/analysis/PathSolver.h)
- [lifter/core/CommandLineHelpers.hpp](lifter/core/CommandLineHelpers.hpp)
- [lifter/core/Includes.h](lifter/core/Includes.h)
- [lifter/core/InlinePolicy.hpp](lifter/core/InlinePolicy.hpp)
- [lifter/core/Lifter.cpp](lifter/core/Lifter.cpp)
- [lifter/core/LifterApplication.hpp](lifter/core/LifterApplication.hpp)
- [lifter/core/Utils.cpp](lifter/core/Utils.cpp)
- [lifter/core/Utils.h](lifter/core/Utils.h)
- [lifter/memory/MemoryPolicySetup.hpp](lifter/memory/MemoryPolicySetup.hpp)

</details>



## Purpose and Scope

This document describes the command-line argument parsing system in Mergen, implemented in the `argparser` namespace within `CommandLineHelpers.hpp` and `Utils.cpp`. The argument parser processes command-line options before the main lifting process begins, enabling features such as debugging mode, manual outlining of specific addresses, and test suite execution. The system uses a structured `ParseResult` to feed configuration into the `LifterApplication` and the underlying lifter pipeline.

For information about the debugging features enabled by these arguments, see [Debugging and Timing](5.2). For the main entry point that uses this parser, see [Lifter Entry Points](2.1).

---

## Overview

The argument parsing system provides a robust mechanism for separating option flags (beginning with `-`) from positional arguments (such as file paths and addresses). Unlike simpler callback-based systems, the current implementation populates a `ParseResult` struct, which is then used to configure the `lifterClass` and its associated policies (e.g., `InlinePolicy`).

Sources: [lifter/core/Utils.h:90-105](), [lifter/core/Utils.cpp:133-206]()

---

## Architecture

```mermaid
graph TB
    subgraph "Main Entry"
        START["main(argc, argv)"]
        VEC["std::vector&lt;string&gt; rawArgs"]
    end
    
    subgraph "argparser Namespace"
        PARSE["parseArguments()"]
        STRUCT["struct ParseResult"]
        HELP["printHelp()"]
    end
    
    subgraph "Configuration Flow"
        DEBUG["debugging::enableDebug()"]
        POLICY["InlinePolicy::addAddress()"]
        APP["runLifterApplication()"]
    end
    
    START --> VEC
    VEC --> PARSE
    PARSE --> STRUCT
    
    STRUCT -- "enableDebug == true" --> DEBUG
    STRUCT -- "outlineAddresses" --> POLICY
    STRUCT -- "positionalArgs" --> APP
    
    PARSE -. "errors != empty" .-> HELP
```

**Diagram: Argument Parsing and Configuration Flow**

The `argparser` namespace encapsulates all parsing functionality. The `parseArguments()` function iterates through the raw argument vector and populates a `ParseResult` object. This object acts as a configuration DTO (Data Transfer Object) that dictates how the `LifterApplication` and the `lifterClass` instance are initialized.

Sources: [lifter/core/Lifter.cpp:55-124](), [lifter/core/Utils.cpp:133-206]()

---

## Core Components

### ParseResult Structure

The `ParseResult` struct captures the state of the command line after processing:

| Field | Type | Description |
|-------|------|-------------|
| `positionalArgs` | `std::vector<std::string>` | Arguments not identified as options (e.g., filename, start address). |
| `showHelp` | `bool` | Set if `-h` or `--help` is encountered. |
| `enableDebug` | `bool` | Set if `-d` or `--enable-debug` is encountered. |
| `concretizeUnsafeReads` | `bool` | Set if `--concretize-unsafe-reads` is encountered. |
| `outlineAddresses` | `std::vector<uint64_t>` | List of addresses parsed from the `--outline` flag. |
| `errors` | `std::vector<std::string>` | List of parsing error messages. |

Sources: [lifter/core/Utils.h:91-100]()

### parseArguments Function

The `parseArguments` function implements a stateful loop to process flags and positional arguments. It supports a `--` delimiter to stop option parsing and treat all subsequent tokens as positional.

```mermaid
flowchart TD
    START["parseArguments(args, allowUnknown)"] --> INIT["result.positionalArgs.push(args[0])"]
    INIT --> LOOP{"For index = 1 to args.size()"}
    LOOP -- "arg == '--'" --> STOP_OPT["parsingOptions = false"]
    LOOP -- "parsingOptions == true" --> OPT_MATCH{Match Flag}
    
    OPT_MATCH -- "-h / --help" --> SET_HELP["showHelp = true"]
    OPT_MATCH -- "-d / --enable-debug" --> SET_DEBUG["enableDebug = true"]
    OPT_MATCH -- "--outline" --> PARSE_ADDR["Parse comma-separated uint64_t"]
    OPT_MATCH -- "Unknown & !allowUnknown" --> ADD_ERR["Add to result.errors"]
    
    OPT_MATCH -- "Not a flag" --> PUSH_POS["Add to positionalArgs"]
    STOP_OPT --> PUSH_POS
    
    PUSH_POS --> NEXT["index++"]
    NEXT --> LOOP
    LOOP -- "End" --> RETURN["Return result"]
```

**Diagram: parseArguments() Internal Logic**

Key logic at [lifter/core/Utils.cpp:144-203]():
1. **Positional Preservation**: The first argument (program name) is always preserved at [lifter/core/Utils.cpp:141]().
2. **Flag Parsing**: Recognizes short (`-d`) and long (`--enable-debug`) forms.
3. **Parameter Handling**: The `--outline` flag can take a value via `--outline <addr>` or `--outline=<addr>` [lifter/core/Utils.cpp:165-178]().
4. **Error Collection**: Invalid addresses or unknown options (when `allowUnknownOptions` is false) are collected into the `errors` vector rather than throwing exceptions [lifter/core/Utils.cpp:196]().

Sources: [lifter/core/Utils.cpp:133-206]()

---

## CLI Options and Pipeline Feed

The parsed options directly influence the lifter pipeline and execution environment:

### Debugging and Logging
If `parseResult.enableDebug` is true, `main()` calls `debugging::enableDebug("debug.txt")` [lifter/core/Lifter.cpp:77-79](). This initializes the global `debugStream` used by `printvalue` macros throughout the lifting process.

### Outline Policy
The `--outline` flag allows users to manually specify addresses that should be lifted as external function calls (outlining) rather than being inlined into the current LLVM function. These addresses are extracted into `parseResult.outlineAddresses` and then registered with the `InlinePolicy` inside `InitFunction_and_LiftInstructions`:

```cpp
for (const auto addr : outlineAddresses) {
  stageContext->lifter->inlinePolicy.addAddress(addr);
}
```
Sources: [lifter/core/Lifter.cpp:45-47](), [lifter/core/InlinePolicy.hpp:36-38]()

### Test Mode Integration
When Mergen is compiled with `MERGEN_TEST`, `parseArguments` is called with `allowUnknownOptions = true` [lifter/core/Lifter.cpp:62](). This allows the test runner to pass specific test filters or oracle generation flags (like `build-full-seed`) which are then handled in the test-specific logic of `main()` [lifter/core/Lifter.cpp:92-116]().

---

## Usage Pattern

The standard CLI usage for the lifter is:
`mergen-lifter <filename> <startAddr> [options]`

| Option | Description |
|--------|-------------|
| `-d`, `--enable-debug` | Enables verbose debug output to `debug.txt`. |
| `-h`, `--help` | Displays usage and available options. |
| `--outline <addrs>` | Comma-separated hex/decimal addresses to treat as separate functions (e.g., `--outline 0x140001000,0x140002000`). |
| `--concretize-unsafe-reads` | (Recognized but not yet implemented) |

Sources: [lifter/core/Utils.cpp:123-131](), [lifter/core/CommandLineHelpers.hpp:9-12]()

---

## Namespace API Reference

### Functions

#### parseArguments
```cpp
ParseResult parseArguments(const std::vector<std::string>& args, bool allowUnknownOptions = false);
```
Processes the input string vector and returns a populated `ParseResult`.
- **Location**: [lifter/core/Utils.cpp:133-206]()

#### printHelp
```cpp
void printHelp();
```
Prints the formatted options list to `std::cerr`.
- **Location**: [lifter/core/Utils.cpp:123-131]()

#### parseStartAddressArg
```cpp
bool parseStartAddressArg(const std::string& rawStartAddress, uint64_t& outStartAddress);
```
Helper in `CommandLineHelpers.hpp` used by `LifterApplication` to convert the positional start address string to a `uint64_t`.
- **Location**: [lifter/core/CommandLineHelpers.hpp:14-25]()

### File Organization

| File | Purpose |
|------|---------|
| `lifter/core/Utils.h` | Defines `ParseResult` struct and `argparser` namespace declarations. |
| `lifter/core/Utils.cpp` | Implementation of `parseArguments` and `printHelp`. |
| `lifter/core/CommandLineHelpers.hpp` | High-level helpers for file reading and positional argument parsing. |
| `lifter/core/Lifter.cpp` | Main entry point that orchestrates the parsing and application of results. |

Sources: [lifter/core/Utils.h:90-105](), [lifter/core/CommandLineHelpers.hpp:1-50]()

---

# Page: Function Signatures

# Function Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)

</details>



## Purpose and Scope

The Function Signatures system provides pattern-based function identification and calling convention resolution for binary code analysis. This system uses Aho-Corasick pattern matching to identify known functions from their byte signatures and stores metadata about function arguments, types, and ABI contracts. The system is primarily used during binary lifting to recognize library functions and their parameter passing conventions, integrating directly with the `AbiCallContract` framework.

**Sources:** [lifter/core/FunctionSignatures.hpp:1-247](), [lifter/core/AbiCallContract.hpp:1-150]()

---

## System Architecture

The Function Signatures system consists of three major components: a signature database storing byte patterns and function metadata, an Aho-Corasick automaton for efficient multi-pattern matching, and lookup mechanisms for retrieving function information by address or name.

### Component Overview

```mermaid
graph TB
    subgraph "Signature Database [FunctionSignatures.hpp]"
        SIGLOOKUP["kBinarySignatureSpecs<br/>array&lt;SignatureSpec&gt;"]
        FUNCTIONS["functions<br/>unordered_map<br/>uint64_t → functioninfo"]
        BYNAME["functionsByName<br/>unordered_map<br/>string → functioninfo"]
    end
    
    subgraph "Pattern Matching Engine"
        AHOCORASICK["AhoCorasick<br/>Pattern matching automaton"]
        TRIE["trie<br/>vector&lt;Node&gt;<br/>State machine"]
        NODE["Node<br/>children map<br/>fail link<br/>output list"]
    end
    
    subgraph "Function Metadata & ABI"
        FUNCINFO["functioninfo<br/>name: string<br/>args: funcArgInfos<br/>abiKind: AbiKind<br/>stackCleanup: StackCleanup"]
        FUNCARGINFO["funcArgInfo<br/>reg: Register<br/>argtype: argTypeInfo"]
        ABICONTRACT["AbiCallContract.hpp<br/>AbiKind, CallModelMode<br/>CallEffects"]
    end
    
    subgraph "Integration Points"
        FILEREADER["FileReader.hpp<br/>RVA resolution"]
        SEARCH["search_signatures<br/>Scan binary data"]
        GETINFO["getFunctionInfo<br/>Lookup by address/name"]
    end
    
    SIGLOOKUP --> AHOCORASICK
    AHOCORASICK --> TRIE
    TRIE --> NODE
    
    SIGLOOKUP --> FUNCINFO
    FUNCINFO --> FUNCARGINFO
    FUNCINFO --> ABICONTRACT
    
    SEARCH --> AHOCORASICK
    SEARCH --> FILEREADER
    
    FUNCTIONS --> GETINFO
    BYNAME --> GETINFO
```

**Sources:** [lifter/core/FunctionSignatures.hpp:14-164](), [lifter/core/AbiCallContract.hpp:12-51]()

---

## Data Structures

### ArgType Enumeration

The `ArgType` enumeration defines the size categories for function arguments, representing common integer widths used in x86-64 calling conventions.

| Enum Value | Numeric Value | Bit Width | Description |
|------------|---------------|-----------|-------------|
| `NONE` | 0 | N/A | No type specified |
| `I8` | 1 | 8 bits | Byte-sized argument |
| `I16` | 2 | 16 bits | Word-sized argument |
| `I32` | 3 | 32 bits | Double word argument |
| `I64` | 4 | 64 bits | Quad word argument |
| `I128` | 5 | 128 bits | XMM/SIMD argument |

**Sources:** [lifter/core/FunctionSignatures.hpp:15]()

### funcArgInfo Structure

The `funcArgInfo` structure represents a single function argument, capturing the register used for passing the argument and type information about its size and pointer status.

```mermaid
graph LR
    subgraph "funcArgInfo Structure [lifter/core/FunctionSignatures.hpp]"
        FUNCARG["funcArgInfo"]
        REG["reg<br/>Register<br/>Template parameter"]
        ARGTYPEINFO["argtype<br/>argTypeInfo"]
        SIZE["size: 4 bits<br/>ArgType value"]
        ISPTR["isPtr: 1 bit<br/>Pointer flag"]
    end
    
    FUNCARG --> REG
    FUNCARG --> ARGTYPEINFO
    ARGTYPEINFO --> SIZE
    ARGTYPEINFO --> ISPTR
```

The nested `argTypeInfo` structure uses bit fields for compact storage:
- **size** (4 bits): Stores the `ArgType` enumeration value [lifter/core/FunctionSignatures.hpp:23]().
- **isPtr** (1 bit): Indicates whether the argument is a pointer [lifter/core/FunctionSignatures.hpp:24]().

**Sources:** [lifter/core/FunctionSignatures.hpp:19-31]()

### functioninfo Structure

The `functioninfo` structure represents complete metadata for a recognized function, including its name, argument specifications, and ABI characteristics.

| Field | Type | Description |
|-------|------|-------------|
| `name` | `std::string` | Function name (mangled or demangled) |
| `args` | `funcArgInfos` (vector) | Ordered list of function arguments with register assignments |
| `abiKind` | `AbiKind` | ABI identifier (e.g., `X64_MSVC`, `X86_CDECL`) |
| `stackCleanup` | `StackCleanup` | Specifies if Caller or Callee cleans the stack |

The default `args` initialization provides a comprehensive register set covering the Windows x64 calling convention: `RAX`, `RCX`, `RDX`, `RBX`, `RSP`, `RBP`, `RSI`, `RDI`, `R8` through `R15`, and `DS` (representing memory) [lifter/core/FunctionSignatures.hpp:43-52]().

**Sources:** [lifter/core/FunctionSignatures.hpp:34-64](), [lifter/core/AbiCallContract.hpp:13-36]()

---

## Aho-Corasick Pattern Matching

The `AhoCorasick` class implements an efficient multi-pattern matching automaton for identifying multiple byte signatures simultaneously.

### Trie Construction and Search Flow

```mermaid
graph TB
    subgraph "Initialization [AhoCorasick::AhoCorasick]"
        SPECS["SignatureSpec array"]
        CONSTRUCTOR["Constructor"]
        BUILD_TRIE["Build trie from bytes"]
        BUILD_FAIL["build() - Construct fail links"]
    end
    
    subgraph "Trie Structure [AhoCorasick::Node]"
        ROOT["Root Node<br/>trie[0]"]
        NODE["Node<br/>children: map<br/>fail: int<br/>output: vector"]
    end
    
    subgraph "Search Process [AhoCorasick::search]"
        TEXT["Input text<br/>vector&lt;unsigned char&gt;"]
        SEARCH_LOOP["Search loop<br/>for each byte"]
        TRANSITION["Follow children<br/>or fail links"]
        RESULTS["results<br/>vector&lt;pair&lt;offset, id&gt;&gt;"]
    end
    
    SPECS --> CONSTRUCTOR
    CONSTRUCTOR --> BUILD_TRIE
    BUILD_TRIE --> BUILD_FAIL
    BUILD_FAIL --> ROOT
    ROOT --> NODE
    
    TEXT --> SEARCH_LOOP
    SEARCH_LOOP --> TRANSITION
    TRANSITION --> NODE
    NODE --> RESULTS
```

### Trie Node Structure

Each node in the Aho-Corasick automaton contains:

| Field | Type | Purpose |
|-------|------|---------|
| `children` | `map<unsigned char, int>` | Maps byte values to child node indices [lifter/core/FunctionSignatures.hpp:127](). |
| `fail` | `int` | Failure link for mismatch recovery (suffix link) [lifter/core/FunctionSignatures.hpp:128](). |
| `output` | `vector<size_t>` | Indices of patterns that end at this node [lifter/core/FunctionSignatures.hpp:129](). |

The failure links enable efficient backtracking when a mismatch occurs, allowing the automaton to continue matching without rescanning text [lifter/core/FunctionSignatures.hpp:135-163]().

**Sources:** [lifter/core/FunctionSignatures.hpp:75-164]()

---

## Signature Database

The signature database maintains hardcoded function signatures. Signatures are defined as `SignatureSpec` structures containing the name, byte pattern, and argument information.

### Static Signature Definitions

The `kBinarySignatureSpecs` array contains predefined function signatures.

```mermaid
graph TB
    subgraph "std::ostream operator&lt;&lt;"
        SIG1["kOstreamBytes<br/>55 48 81 EC A0 00 00 00..."]
        INFO1["SignatureSpec<br/>Name: mangled std::ostream..."]
    end
    
    subgraph "swprintf_s"
        SIG2["kSwprintfBytes<br/>4C 8B DC 4D 89 43 18..."]
        INFO2["SignatureSpec<br/>Name: swprintf_s"]
        ARGS2["kSwprintfArgs<br/>RCX: I64 ptr, RDX: I64,<br/>R8: I64 ptr, R9: I64"]
    end
    
    SIG1 --> INFO1
    SIG2 --> INFO2
    INFO2 --> ARGS2
```

**Sources:** [lifter/core/FunctionSignatures.hpp:166-186]()

---

## ABI Call Contract Integration

The `FunctionSignatures` system works in tandem with `AbiCallContract.hpp` to define the behavior of calls during lifting.

### Call Target Classification

Call targets are classified using the `CallTargetClass` enum:
- `KnownByName`: Resolved via `getFunctionInfo(name)` [lifter/core/AbiCallContract.hpp:46]().
- `KnownByAddress`: Resolved via `getFunctionInfo(addr)` [lifter/core/AbiCallContract.hpp:47]().
- `KnownBySig`: Resolved via byte-pattern signature match [lifter/core/AbiCallContract.hpp:48]().

### Call Effects Generation

When a function is recognized, the lifter uses `buildUnknownCallEffects` as a baseline and then overrides specific fields (like `argRegs` and `retRegs`) based on the `functioninfo` metadata [lifter/core/AbiCallContract.hpp:150-213]().

The `CallModelMode` determines the strictness:
- **Compat**: Preserves legacy behavior; no register clobbering or memory side-effects [lifter/core/AbiCallContract.hpp:26, 170-172]().
- **Strict**: Applies volatile register clobbers and marks memory as `MayReadWrite` [lifter/core/AbiCallContract.hpp:27, 166-169]().

**Sources:** [lifter/core/AbiCallContract.hpp:1-213](), [lifter/test/Tester.hpp:180-210]()

---

## Function Lookup Mechanisms

The system provides two primary lookup mechanisms for retrieving function information during binary analysis.

### Lookup Maps

1. **Address Lookup**: `functions` map (`unordered_map<uint64_t, functioninfo>`) [lifter/core/FunctionSignatures.hpp:207]().
2. **Name Lookup**: `functionsByName` map (`unordered_map<string, functioninfo>`) [lifter/core/FunctionSignatures.hpp:208]().

### getFunctionInfo Overloads

Two static methods provide function information retrieval:

**By Address:**
```cpp
static functioninfo* getFunctionInfo(uint64_t addr)
```
- Returns pointer to `functioninfo` if the address matches a known RVA [lifter/core/FunctionSignatures.hpp:233-238]().

**By Name:**
```cpp
static functioninfo* getFunctionInfo(const std::string& name)
```
- Returns pointer to `functioninfo` if the name exists in the database [lifter/core/FunctionSignatures.hpp:239-243]().

**Sources:** [lifter/core/FunctionSignatures.hpp:207-243]()

---

## Integration with File Reader

The `search_signatures` method uses `FileReader` to resolve file offsets to RVAs during the scanning process.

1. **Scan**: The `AhoCorasick::search` method returns a list of file offsets where patterns matched [lifter/core/FunctionSignatures.hpp:102-124]().
2. **Convert**: For each match, `fileOffsetToRVA` is called to translate the file position into a Relative Virtual Address [lifter/core/FunctionSignatures.hpp:214]().
3. **Register**: The resulting RVA is associated with the `functioninfo` in the `functions` map [lifter/core/FunctionSignatures.hpp:215]().

**Sources:** [lifter/core/FunctionSignatures.hpp:205-218](), [lifter/core/FileReader.hpp:1-50]()

---

# Page: Helper Utilities

# Helper Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/core/RegisterManager.hpp](lifter/core/RegisterManager.hpp)

</details>



This page documents smaller utility classes and functions used throughout the Mergen lifting system. These utilities support the core lifting operations but are not large enough to warrant dedicated subsystems. They include instruction ordering helpers, sub-register access management, preprocessor macros, and data structures for tracking basic block and GEP information.

---

## Overview of Helper Utilities

The Mergen codebase includes several utility classes and functions that facilitate efficient lifting operations. These utilities fall into several categories:

| Utility | Purpose | Location |
|---------|---------|----------|
| `comesBefore` | Determines instruction ordering using dominance analysis | [lifter/OperandUtils.h:8-20]() |
| `RegisterManager` | Manages register and flag state with sub-register access | [lifter/core/RegisterManager.hpp:123-220]() |
| `InstructionCache` | Caches LLVM instructions to avoid redundant creation | [lifter/lifterClass.hpp:93-152]() |
| `InstructionKey` | Key structure for instruction cache lookups | [lifter/lifterClass.hpp:50-91]() |
| `LazyValue` | Deferred LLVM value computation wrapper | [lifter/lifterClass.hpp:242-274]() |
| `BBInfo` | Basic block metadata (address and block pointer) | [lifter/lifterClass.hpp:205-240]() |
| `GEPinfo` | GEP (GetElementPtr) instruction caching metadata | [lifter/lifterClass.hpp:474-516]() |
| `pp_macros.hpp` | Preprocessor helpers for repetitive code generation | [lifter/semantics/pp_macros.hpp:1-12]() |

**Sources:** [lifter/lifterClass.hpp:1-935](), [lifter/OperandUtils.h:1-21](), [lifter/core/RegisterManager.hpp:1-220]()

---

## Register Management: RegisterManager

The `RegisterManager` system provides a structured way to access and modify CPU registers and flags. It uses the Curiously Recurring Template Pattern (CRTP) to allow different lifting strategies (e.g., concolic vs symbolic) while maintaining a consistent interface.

### RegisterManager Architecture

```mermaid
graph TD
    subgraph "Register Management System"
        BASE["RegisterManagerBase&lt;Derived, Register&gt;"]
        CONC["RegisterManagerConcolic"]
        CONCEPT["RegisterManagerConcept"]
        
        BASE -.->|"Validates via"| CONCEPT
        CONC --|>|"Inherits"| BASE
        
        subgraph "Storage"
            VEC["vec: array&lt;Value*, REGISTER_COUNT&gt;"]
            VECFLAG["vecflag: array&lt;Value*, FLAGS_END&gt;"]
        end
        
        CONC --> VEC
        CONC --> VECFLAG
    end
    
    subgraph "Functionality"
        GET["get(Register) / get(Flag)"]
        SET["set(Register, Value*) / set(Flag, Value*)"]
        IDX["getRegisterIndex(Register)"]
    end
    
    BASE --> GET
    BASE --> SET
    CONC --> IDX
```

### Implementation Details

The `RegisterManagerConcolic` class at [lifter/core/RegisterManager.hpp:123-220]() manages a fixed set of x86-64 registers.

**Key Components:**
- **RegisterIndex**: An enumeration mapping registers to array indices (RAX=0, RCX=1, ..., RFLAGS=17) [lifter/core/RegisterManager.hpp:126-146]().
- **getRegisterIndex**: Converts a `Register` enum value into a numerical index for internal storage [lifter/core/RegisterManager.hpp:171-188]().
- **Flag Enum**: Defines standard x86 EFLAGS offsets (CF=0, PF=2, AF=4, ZF=6, etc.) [lifter/core/RegisterManager.hpp:12-65]().

**Methods:**
- `get_impl(Register key)`: Retrieves the LLVM `Value*` associated with a register [lifter/core/RegisterManager.hpp:190-194]().
- `set_impl(Register key, Value* val)`: Updates the LLVM `Value*` for a register [lifter/core/RegisterManager.hpp:196-199]().
- `get_flag_impl(Flag key)`: Retrieves a specific EFLAGS bit [lifter/core/RegisterManager.hpp:208-210]().

**Sources:** [lifter/core/RegisterManager.hpp:1-220]()

---

## Instruction Ordering: comesBefore

The `comesBefore` function determines if one LLVM instruction comes before another in program execution order, considering both intra-block and inter-block relationships.

### Implementation Details

The function at [lifter/OperandUtils.h:8-20]() implements a two-phase check:

1. **Intra-block check**: If instructions `a` and `b` are in the same basic block, use LLVM's native `Instruction::comesBefore` method.
2. **Inter-block check**: If in different blocks, check if `a`'s block properly dominates `b`'s block using `DominatorTree`.

**Function Signature:**
```cpp
bool comesBefore(llvm::Instruction* a, llvm::Instruction* b, 
                 llvm::DominatorTree& DT)
```

**Sources:** [lifter/OperandUtils.h:8-20]()

---

## Preprocessor Helpers: pp_macros.hpp

The `pp_macros.hpp` file provides macros to reduce boilerplate when defining instruction semantic handlers.

### Macro Definitions

At [lifter/semantics/pp_macros.hpp:1-12](), the following macros are defined:

- **`DECLARE_SEMANTIC(name)`**: Declares a semantic lifting function for a specific mnemonic.
- **`SEMANTIC_CONTEXT`**: Defines the standard parameter list for semantic functions, typically including the instruction object and the lifter instance.

These macros ensure that all semantic handlers follow the same signature, making it easier to maintain the large dispatch table used in the instruction lifter.

**Sources:** [lifter/semantics/pp_macros.hpp:1-12]()

---

## Instruction Caching System

The instruction caching system prevents redundant creation of identical LLVM instructions, improving both performance and IR quality by maximizing value reuse.

### InstructionKey and InstructionCache

The `InstructionKey` at [lifter/lifterClass.hpp:50-91]() provides a composite key for caching, while `InstructionCache` at [lifter/lifterClass.hpp:93-152]() organizes cached instructions by opcode.

**Data Structure:**
```cpp
std::array<CacheMap, 100> opcodeCaches;
```

Each opcode (0-99) has its own `SmallDenseMap` mapping `InstructionKey` to `Value*`. This structure provides O(1) average-case lookup within an opcode category.

**Sources:** [lifter/lifterClass.hpp:50-152]()

---

## LazyValue: Deferred Computation

The `LazyValue` class at [lifter/lifterClass.hpp:242-274]() implements lazy evaluation for LLVM values, deferring computation until the value is actually needed.

### Fields and Logic

**At [lifter/lifterClass.hpp:246-248]():**
- `value`: `std::optional<llvm::Value*>` - Cached computed value.
- `computeFunc`: `std::function<llvm::Value*()>` - Function to compute value on demand.

**`get()` method [lifter/lifterClass.hpp:256-263]():**
Returns the value, computing it if necessary. This is extensively used for CPU flags, which are often set by an instruction but never read by subsequent code.

**Sources:** [lifter/lifterClass.hpp:242-274]()

---

## Basic Block Information: BBInfo

The `BBInfo` structure at [lifter/lifterClass.hpp:205-240]() associates runtime memory addresses with LLVM basic blocks during lifting.

### Usage in Lifter

The `lifterClassBase` maintains several collections using `BBInfo`:

| Collection | Type | Purpose |
|------------|------|---------|
| `unvisitedBlocks` | `std::vector<BBInfo>` | Work queue of blocks to lift |
| `visitedAddresses` | `std::set<uint64_t>` | Tracks already-lifted addresses |
| `addrToBB` | `DenseMap<uint64_t, BasicBlock*>` | Maps addresses to blocks |

**Sources:** [lifter/lifterClass.hpp:205-240](), [lifter/lifterClass.hpp:413-442]()

---

## GEP Caching: GEPinfo

The `GEPinfo` structure at [lifter/lifterClass.hpp:474-516]() caches `GetElementPtr` instructions to avoid redundant pointer arithmetic operations.

### Cache Implementation

The lifter maintains a `GEPcache` at [lifter/lifterClass.hpp:517]():
```cpp
llvm::DenseMap<GEPinfo, Value*, typename GEPinfo::GEPinfoKeyInfo> GEPcache;
```

This cache maps `GEPinfo` keys to already-created GEP values, preventing duplicate pointer computations for the same address, type, and TEB (Thread Environment Block) flag combination.

**Sources:** [lifter/lifterClass.hpp:474-517]()

---

## Summary of Integration

The following diagram illustrates how these utilities interact within the lifting pipeline:

```mermaid
graph LR
    subgraph "Lifting Loop"
        BB["BBInfo Management"]
        SEM["Semantic Lifting"]
    end
    
    subgraph "Utilities"
        REG["RegisterManager"]
        CACHE["InstructionCache"]
        LAZY["LazyValue (Flags)"]
        MACRO["pp_macros.hpp"]
    end
    
    BB -->|"Uses"| BB
    SEM -->|"Uses"| MACRO
    SEM -->|"Accesses state via"| REG
    SEM -->|"Optimizes via"| CACHE
    REG -->|"Manages flags via"| LAZY
```

**Sources:** [lifter/lifterClass.hpp:1-935](), [lifter/core/RegisterManager.hpp:1-220](), [lifter/semantics/pp_macros.hpp:1-12]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [lifter/test/test_vectors/golden_ir_hashes.json](lifter/test/test_vectors/golden_ir_hashes.json)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)
- [scripts/rewrite/instruction_microtests.json](scripts/rewrite/instruction_microtests.json)
- [test.py](test.py)

</details>



Mergen employs a multi-tiered testing and validation infrastructure to ensure the correctness of lifted LLVM IR. This ranges from low-level instruction microtests that verify individual opcode semantics against a ground-truth oracle, to high-level semantic validation of complex code shapes (loops, branches, and VM dispatchers) using symbolic execution and concrete emulation.

### Testing Architecture Overview

The testing framework is orchestrated primarily through `test.py`, which provides a unified interface for running various test suites and maintaining regression baselines [test.py:1-20]().

| Test Tier | Scope | Mechanism |
| :--- | :--- | :--- |
| **Instruction Microtests** | Individual x86-64 opcodes | C++ `Tester.hpp` framework comparing `lifterConcolic` output against expected states [lifter/test/Tester.hpp:19-41](). |
| **Semantic Validation** | Full functions and control flow | Python-based validation of lifted IR against oracle vectors generated from a Sleigh-based ground truth [test.py:20-21](). |
| **Golden IR Hashes** | Regression testing | SHA-256 fingerprinting of generated `.ll` files to detect unintended changes in lifting logic [test.py:124-135](). |
| **VMP / Smoke Samples** | Integration testing | Lifting complex protected binaries and verifying block completion and diagnostic health [VMP_TESTING_NOTES.md:1-15](). |

#### System Component Mapping
The following diagram illustrates how the testing scripts bridge the gap between high-level validation logic and the core C++ lifting entities.

```mermaid
graph TD
    subgraph "Natural Language Space (Validation Concepts)"
        A["Instruction Correctness"]
        B["Control Flow Integrity"]
        C["Regression Baseline"]
    end

    subgraph "Code Entity Space (Implementation)"
        D["test.py (Orchestrator)"]
        E["Tester.hpp / TestInstructions.cpp"]
        F["lifterConcolic class"]
        G["check_semantic.py"]
        H["golden_ir_hashes.json"]
        I["instruction_microtests.json"]
    end

    A --> E
    E --> F
    B --> G
    G --> I
    C --> H
    D --> E
    D --> G
    D --> H
```
Sources: [test.py:14-21](), [lifter/test/Tester.hpp:19-41](), [scripts/rewrite/instruction_microtests.json:1-10]()

---

## 6.1 Test Infrastructure and Tester Framework
The core C++ testing logic resides in the `Tester.hpp` framework. It utilizes the `lifterConcolic` class to lift specific byte sequences and compares the resulting LLVM constants or instructions against `InstructionTestCase` definitions [lifter/test/Tester.hpp:19-41]().

The framework supports:
*   **Register State Verification**: Asserting that registers contain specific `APInt` values after lifting [lifter/test/Tester.hpp:23-26]().
*   **Flag Status Verification**: Validating CPU flags (CF, ZF, etc.) if `checkFlags` is enabled [lifter/test/Tester.hpp:28-31]().
*   **ABI Contract Tests**: Ensuring that volatile registers are correctly handled (clobbered or preserved) based on the `CallModelMode` (Strict vs. Compat) [lifter/test/Tester.hpp:180-205]().

For details, see [Test Infrastructure and Tester Framework](#6.1).
Sources: [lifter/test/Tester.hpp:19-41](), [lifter/test/Tester.hpp:180-205](), [lifter/core/AbiCallContract.hpp:21-28]()

---

## 6.2 Oracle Vectors and Semantic Validation
Semantic validation ensures that the "meaning" of the lifted IR matches the original binary. This is achieved by comparing the IR execution (via LLVM interpretation or analysis) against **Oracle Vectors**.

*   **Generation**: Vectors are derived from ground-truth sources like Ghidra's Sleigh engine or concrete emulation.
*   **Microtest Patterns**: The `instruction_microtests.json` file defines patterns (e.g., `mul i32`, `select i1`) and expected semantic outcomes for various input sets (e.g., `RCX=5`) [scripts/rewrite/instruction_microtests.json:1-18]().
*   **Validation**: The `check_semantic.py` script executes these tests, feeding inputs into the lifted IR and verifying the outputs [test.py:20-21]().

For details, see [Oracle Vectors and Semantic Validation](#6.2).
Sources: [scripts/rewrite/instruction_microtests.json:1-18](), [test.py:20-21]()

---

## 6.3 Golden IR Hashes and Coverage Reporting
To prevent regressions, Mergen maintains a `golden_ir_hashes.json` file. This file contains SHA-256 hashes of the optimized and unoptimized IR for a set of stable test cases [lifter/test/test_vectors/golden_ir_hashes.json:1-10]().

*   **Determinism**: The system enforces that lifting the same binary must produce the exact same IR hash, excluding toolchain-dependent samples like C-compiled code [test.py:37-49]().
*   **Workflow**: Developers use `python test.py update-golden` to update the baseline when intentional changes are made to the lifter's output [test.py:176-184]().
*   **Strict Gate**: The CI pipeline runs `check_determinism` to ensure no PR introduces unexpected IR changes [test.py:137-150]().

For details, see [Golden IR Hashes and Coverage Reporting](#6.3).
Sources: [lifter/test/test_vectors/golden_ir_hashes.json:1-44](), [test.py:124-150](), [test.py:176-190]()

---

## 6.4 Test Cases and Smoke Samples
The `testcases/` directory contains a variety of samples used for integration testing:
*   **Assembly Samples**: Hand-written assembly (e.g., `branch`, `bitchain`) that targets specific lifter features like jump table resolution or bitwise chains [scripts/rewrite/instruction_microtests.json:4-168]().
*   **VMP Samples**: Protected binaries (VMP 3.8.x) used to validate the lifter's performance and ability to handle complex virtualized code [VMP_TESTING_NOTES.md:7-12]().
*   **Diagnostics**: The `profile_simple_vmp.ps1` script tracks metrics such as `blocks_completed` vs `blocks_attempted` to ensure high coverage on complex targets [scripts/dev/profile_simple_vmp.ps1:140-151]().

The following diagram maps the smoke test samples to the validation scripts.

```mermaid
graph LR
    subgraph "Test Data"
        TC1["rewrite_smoke/*.c"]
        TC2["protected381/*.exe"]
        TC3["instruction_microtests.json"]
    end

    subgraph "Validation Scripts"
        S1["test.py (baseline)"]
        S2["profile_simple_vmp.ps1"]
        S3["check_semantic.py"]
    end

    TC1 --> S1
    TC2 --> S2
    TC3 --> S3
    S1 -->|"Verifies"| H["golden_ir_hashes.json"]
    S2 -->|"Reports"| D["output_diagnostics.json"]
```

For details, see [Test Cases and Smoke Samples](#6.4).
Sources: [scripts/rewrite/instruction_microtests.json:1-170](), [VMP_TESTING_NOTES.md:7-12](), [scripts/dev/profile_simple_vmp.ps1:140-151]()

---

# Page: Test Infrastructure and Tester Framework

# Test Infrastructure and Tester Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [lifter/test/test_vectors/golden_ir_hashes.json](lifter/test/test_vectors/golden_ir_hashes.json)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)
- [scripts/rewrite/build_full_handler_seed.py](scripts/rewrite/build_full_handler_seed.py)
- [scripts/rewrite/instruction_microtests.json](scripts/rewrite/instruction_microtests.json)
- [scripts/rewrite/report_coverage.py](scripts/rewrite/report_coverage.py)
- [test.py](test.py)
- [testcases/rewrite_smoke/calc_jumptable.c](testcases/rewrite_smoke/calc_jumptable.c)
- [testcases/rewrite_smoke/jumptable_basic.asm](testcases/rewrite_smoke/jumptable_basic.asm)
- [testcases/rewrite_smoke/jumptable_dense.asm](testcases/rewrite_smoke/jumptable_dense.asm)

</details>



The Mergen test infrastructure provides a multi-tiered validation suite ranging from low-level instruction microtests to full semantic validation of lifted LLVM IR against a ground-truth oracle. The framework ensures that the lifter's translation of x86-64 machine code to LLVM IR remains correct and deterministic across changes to the lifting pipeline or optimization passes.

## Tester.hpp Framework

The C++ testing framework is centered around the `InstructionTester` class, which provides a controlled environment for executing instruction-level microtests. It utilizes `lifterConcolic` to perform symbolic lifting and then validates the resulting IR state against expected values.

### Key Components

| Entity | Role |
| :--- | :--- |
| `lifterConcolic` | The primary lifter class used for testing, providing symbolic execution and known-bits analysis. |
| `InstructionTestCase` | A struct defining a single test: input bytes, initial register/flag state, and expected results. |
| `InstructionTester` | Orchestrates test execution, state initialization, and result comparison. |
| `RegisterState` / `FlagStatus` | Containers for specifying the value of registers and CPU flags during test setup and validation. |

### Test Execution Flow

1.  **Initialization**: The tester initializes a `LifterUnderTest` (alias for `lifterConcolic<>`) [lifter/test/Tester.hpp:19-21]().
2.  **State Seeding**: Initial register values and flags are injected into the lifter state using `SetRegisterValue` and `SetFlagValue_impl` [lifter/test/Tester.hpp:119-122]().
3.  **Lifting**: The raw instruction bytes are disassembled and lifted into LLVM IR.
4.  **Validation**: The tester extracts values from the lifter's register/flag maps and compares them against the `expected` values defined in the test case [lifter/test/Tester.hpp:38-40]().

### ABI and KnownBits Testing
Beyond simple instructions, the framework validates complex lifter behaviors:
*   **ABI Contracts**: Verifies that `CallModelMode::Strict` correctly clobbers volatile registers (e.g., R10) while `CallModelMode::Compat` preserves them [lifter/test/Tester.hpp:180-204]().
*   **KnownBits Analysis**: Ensures the lifter can statically determine constant bits for optimization purposes [lifter/test/Tester.hpp:127-146]().

Sources: [lifter/test/Tester.hpp:1-204]()

## Test Orchestration (test.py)

The `test.py` script is the central entry point for all testing activities. It abstracts complex CLI invocations into high-level sub-commands.

### Sub-commands and Workflows

| Sub-command | Purpose |
| :--- | :--- |
| `baseline` | Runs the full regression suite and checks IR determinism against golden hashes. |
| `micro` | Executes C++ instruction microtests (via `rewrite_microtests.exe`). |
| `semantic` | Validates lifted IR by comparing its execution results against an oracle. |
| `coverage` | Generates a report of which x86-64 opcodes have test coverage. |
| `update-golden` | Updates the `golden_ir_hashes.json` with the current IR outputs. |
| `negative` | Verifies that the lifter correctly fails and emits errors for unsupported patterns. |

### Determinism and Golden Hashes
Mergen enforces IR determinism using SHA-256 hashes of the generated `.ll` files [test.py:124-134]().
*   **Eligibility**: Hand-written assembly samples are tracked in `golden_ir_hashes.json` [lifter/test/test_vectors/golden_ir_hashes.json:1-44]().
*   **Exclusions**: C-compiled samples (e.g., `calc_jumptable.c`) are excluded from golden tracking because their IR is toolchain-dependent (e.g., varying addresses/metadata); they are instead validated via semantic tests [test.py:37-49]().

Sources: [test.py:1-195](), [lifter/test/test_vectors/golden_ir_hashes.json:1-44]()

## Regression Work Directory Layout

The testing process generates a standard directory structure for artifacts, typically located in a sibling directory to the repository root.

```mermaid
graph TD
    subgraph "Mergen Repository"
        ROOT["/"]
        SCRIPTS["/scripts/rewrite/"]
        TEST_VECTORS["/lifter/test/test_vectors/"]
    end

    subgraph "Regression Workspace"
        WORK["/rewrite-regression-work/"]
        IR_OUT["ir_outputs/"]
        SEMANTIC_OUT["semantic_results/"]
    end

    ROOT --> WORK
    WORK --> IR_OUT
    WORK --> SEMANTIC_OUT
    
    IR_OUT --> LL_FILES["*.ll (Lifted IR)"]
    SEMANTIC_OUT --> JSON_RES["*.json (Semantic Results)"]
    
    TEST_VECTORS --> GOLDEN["golden_ir_hashes.json"]
    SCRIPTS --> SEMANTIC_PY["check_semantic.py"]
```
Sources: [test.py:14-20](), [.gitignore:30-31]()

## Semantic Validation and Oracle Vectors

Semantic validation ensures the "meaning" of the lifted IR matches the original binary. This is achieved by comparing the output of the lifted LLVM IR (compiled to a DLL and executed) against an "oracle" generated by a reference emulator (e.g., Unicorn/Capstone).

### Oracle Generation
1.  **Seed Files**: JSON files like `instruction_microtests.json` define inputs and expected outputs for specific symbols [scripts/rewrite/instruction_microtests.json:1-19]().
2.  **Vector Generation**: `build_full_handler_seed.py` creates comprehensive test cases for x86-64 handlers, including edge cases for flags and registers [scripts/rewrite/build_full_handler_seed.py:42-130]().
3.  **Execution**: `check_semantic.py` runs the lifted IR with the provided inputs and compares the results to the oracle's "expected" values [test.py:20]().

### Coverage Reporting
The `report_coverage.py` script cross-references the `x86_64_opcodes.x` definition file with the available oracle vectors to identify untested instructions [scripts/rewrite/report_coverage.py:35-45]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        OP_X["x86_64_opcodes.x"]
        LIFTER["lifterConcolic"]
    end

    subgraph "Natural Language / Data Space"
        VECTORS["oracle_vectors.json"]
        REPORT["Coverage Report"]
    end

    OP_X -- "Defines Handlers" --> LIFTER
    VECTORS -- "Validates" --> LIFTER
    OP_X -- "Scanned by" --> REPORT
    VECTORS -- "Scanned by" --> REPORT
```

Sources: [scripts/rewrite/report_coverage.py:1-116](), [scripts/rewrite/build_full_handler_seed.py:1-200](), [scripts/rewrite/instruction_microtests.json:1-100]()

## Performance and VMP Testing

Mergen includes specific infrastructure for testing against VirtualProtect (VMP) protected binaries.

*   **Targets**: The `profile_simple_vmp.ps1` script targets specific VMP 3.8.1 and 3.6 samples to measure lifting performance and block completion rates [scripts/dev/profile_simple_vmp.ps1:41-46]().
*   **Diagnostics**: Validation requires `blocks_completed > 0` and zero errors in the `output_diagnostics.json` summary [scripts/dev/profile_simple_vmp.ps1:124-132]().
*   **VMP 3.6 Complexity**: Notes indicate that older VMP versions rely on exception-mediated control flow (e.g., `INT 2`), which requires specialized dispatcher handling beyond simple instruction semantics [VMP_TESTING_NOTES.md:32-42]().

Sources: [scripts/dev/profile_simple_vmp.ps1:1-186](), [VMP_TESTING_NOTES.md:1-83]()

---

# Page: Oracle Vectors and Semantic Validation

# Oracle Vectors and Semantic Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lifter/semantics/Semantics_Misc.ipp](lifter/semantics/Semantics_Misc.ipp)
- [lifter/semantics/x86_64_opcodes.x](lifter/semantics/x86_64_opcodes.x)
- [lifter/test/TestInstructions.h](lifter/test/TestInstructions.h)
- [lifter/test/test_vectors/oracle_vectors.json](lifter/test/test_vectors/oracle_vectors.json)
- [lifter/test/test_vectors/oracle_vectors_full_handlers.json](lifter/test/test_vectors/oracle_vectors_full_handlers.json)
- [scripts/rewrite/enrich_seed.py](scripts/rewrite/enrich_seed.py)
- [scripts/rewrite/generate_flag_stress_vectors.py](scripts/rewrite/generate_flag_stress_vectors.py)
- [scripts/rewrite/generate_oracle_vectors.py](scripts/rewrite/generate_oracle_vectors.py)
- [scripts/rewrite/oracle_seed_full_handlers.json](scripts/rewrite/oracle_seed_full_handlers.json)
- [scripts/rewrite/oracle_seed_full_handlers_enriched.json](scripts/rewrite/oracle_seed_full_handlers_enriched.json)
- [scripts/rewrite/oracle_seed_vectors.json](scripts/rewrite/oracle_seed_vectors.json)
- [scripts/rewrite/sleigh_oracle.py](scripts/rewrite/sleigh_oracle.py)

</details>



The Oracle Vector system provides a mechanism for ground-truth validation of x86-64 instruction semantics lifted by Mergen. By comparing the execution state of lifted LLVM IR against independent emulators (oracles), the system ensures that the symbolic and concolic lifters maintain functional equivalence with physical hardware.

## Oracle Architecture and Data Flow

The validation pipeline transitions from high-level instruction definitions to concrete execution traces. This process involves seed generation, enrichment, emulation, and finally semantic comparison within the `Tester` framework.

### From Natural Language Space to Code Entity Space

The following diagram maps the conceptual validation workflow to the specific scripts and data structures in the codebase.

**Validation Workflow Mapping**
```mermaid
graph TD
    subgraph "Conceptual Specification"
        A["Instruction Semantics"] 
        B["x86-64 Manuals"]
    end

    subgraph "Seed Generation (Code Space)"
        C["x86_64_opcodes.x"] -- "Defines Handlers" --> D["buildFullHandlerSeed()"]
        D -- "Randomized Generation" --> E["oracle_seed_vectors.json"]
        F["enrich_seed.py"] -- "Capstone Analysis" --> G["oracle_seed_full_handlers_enriched.json"]
    end

    subgraph "Oracle Execution (Code Space)"
        H["generate_oracle_vectors.py"] -- "Uses" --> I["UnicornOracleProvider"]
        H -- "Uses" --> J["sleigh_oracle.py"]
        I -- "Emulation" --> K["oracle_vectors.json"]
        J -- "P-Code Emulation" --> K
    end

    subgraph "Validation (Code Space)"
        K -- "Input" --> L["Tester.hpp"]
        M["lifterClass"] -- "Generates IR" --> L
        L -- "Compare Results" --> N["Semantic Success/Failure"]
    end

    style C fill:none,stroke-dasharray: 5 5
    style I fill:none,stroke-dasharray: 5 5
    style J fill:none,stroke-dasharray: 5 5
```
Sources: `lifter/test/TestInstructions.h:7-10`(), `scripts/rewrite/generate_oracle_vectors.py:82-83`(), `scripts/rewrite/sleigh_oracle.py:2-7`(), `scripts/rewrite/enrich_seed.py:2-11`()

## Oracle Seed Generation and Enrichment

The foundation of semantic validation is the **Oracle Seed**. Seeds contain instruction bytes and initial register/flag states but lack the final "expected" results.

### buildFullHandlerSeed
The `buildFullHandlerSeed` function [lifter/test/TestInstructions.h:7-10]() parses `lifter/semantics/x86_64_opcodes.x` to identify all supported instruction handlers. It generates randomized test cases for each handler to ensure broad coverage of the instruction set.

### enrich_seed.py
This utility [scripts/rewrite/enrich_seed.py:2-12]() uses the Capstone disassembly engine to perform static analysis on seed instructions.
- **Operand Detection**: Identifies which registers are read or written [scripts/rewrite/enrich_seed.py:28-50]().
- **Flag Relevance**: Determines which EFLAGS (CF, ZF, etc.) are affected by the specific instruction [scripts/rewrite/enrich_seed.py:53-54]().
- **Computed Assertions**: For control-flow instructions like `PUSH`, `POP`, or `JMP`, it provides mathematical assertions (e.g., `RSP - 8`) to validate side effects without requiring full emulation [scripts/rewrite/enrich_seed.py:134-168]().

Sources: `lifter/test/TestInstructions.h:7-10`(), `scripts/rewrite/enrich_seed.py:28-54`(), `scripts/rewrite/enrich_seed.py:134-168`()

## Oracle Providers

Mergen utilizes two primary providers to generate ground-truth vectors.

### Unicorn Provider
The `UnicornOracleProvider` [scripts/rewrite/generate_oracle_vectors.py:82-166]() leverages the Unicorn Engine (based on QEMU).
- **Setup**: Maps memory regions for code (`DEFAULT_CODE_ADDRESS`) and stack (`DEFAULT_STACK_ADDRESS`) [scripts/rewrite/generate_oracle_vectors.py:119-121]().
- **Execution**: Writes instruction bytes and starts emulation for exactly one instruction [scripts/rewrite/generate_oracle_vectors.py:147]().
- **Observation**: Reads back the modified registers and EFLAGS to populate the `expected` block [scripts/rewrite/generate_oracle_vectors.py:153-166]().

### Sleigh/P-Code Provider
The `SleighOracle` [scripts/rewrite/sleigh_oracle.py:2-7]() provides an independent validation path using Ghidra's SLEIGH engine via `pypcode`.
- **Implementation**: Translates x86 instructions into P-code micro-operations and executes them using a custom `PcodeEmulator` [scripts/rewrite/sleigh_oracle.py:126-160]().
- **State Management**: Uses `PcodeEmulatorState` to track a flat, byte-addressable register and memory space [scripts/rewrite/sleigh_oracle.py:50-60]().

Sources: `scripts/rewrite/generate_oracle_vectors.py:82-166`(), `scripts/rewrite/sleigh_oracle.py:50-160`()

## Flag Stress Vectors

To prevent regressions in complex flag-setting logic (e.g., parity or auxiliary carry), Mergen uses `generate_flag_stress_vectors.py`.

**Flag Stress Logic**
```mermaid
graph LR
    subgraph "Flag State Generation"
        P1["Empty Flags"]
        P2["CF=1"]
        P3["ZF/SF/OF=1"]
        P4["PF/AF/DF=1"]
    end

    A["Handler Semantic Body"] -- "Regex Search" --> B["setFlag() calls"]
    B -- "Identifies" --> C["Target Flags"]
    C -- "Combines with" --> P1 & P2 & P3 & P4
    D["UnicornOracle"] -- "Emulates Combinations" --> E["oracle_vectors_flagstress.json"]
```
The script `parse_flag_writing_handlers` [scripts/rewrite/generate_flag_stress_vectors.py:179-206]() scans the C++ semantic source files (e.g., `lifter/semantics/Semantics_Misc.ipp`) for `setFlag` calls to determine which flags a specific handler actually manipulates. It then generates vectors that test these flags in various boundary conditions [scripts/rewrite/generate_flag_stress_vectors.py:77-82]().

Sources: `scripts/rewrite/generate_flag_stress_vectors.py:77-82`(), `scripts/rewrite/generate_flag_stress_vectors.py:179-206`()

## Data Contract and Schema

All oracle files adhere to a versioned JSON contract to ensure compatibility between the Python generation scripts and the C++ `Tester` framework.

### Oracle Schema (v1)
| Field | Description |
| :--- | :--- |
| `schema` | Must be `mergen-oracle-v1` [lifter/test/test_vectors/oracle_vectors.json:2]() |
| `cases` | Array of test objects |
| `instruction_bytes` | Decimal array of raw machine code [lifter/test/test_vectors/oracle_vectors.json:12-16]() |
| `initial` | Dictionary of starting `registers` and `flags` |
| `expected` | Dictionary of result `registers` and `flags` [lifter/test/test_vectors/oracle_vectors.json:24-36]() |
| `oracle_observations` | Raw output from specific providers (e.g., `unicorn`) [lifter/test/test_vectors/oracle_vectors.json:37-51]() |

### Implementation Example: `bextr`
The semantic implementation in `lifter/semantics/Semantics_Misc.ipp` [lifter/semantics/Semantics_Misc.ipp:2-53]() demonstrates the logic that these vectors validate. The `lift_bextr` function calculates the bit extraction, sets the `FLAG_ZF` based on the result, and explicitly clears `FLAG_CF` and `FLAG_OF` [lifter/semantics/Semantics_Misc.ipp:48-51](). The oracle vectors verify that these exact flag transitions occur for various bit-field inputs.

Sources: `lifter/test/test_vectors/oracle_vectors.json:2-51`(), `lifter/semantics/Semantics_Misc.ipp:2-53`()

---

# Page: Golden IR Hashes and Coverage Reporting

# Golden IR Hashes and Coverage Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rewrite-strict-gate.yml](.github/workflows/rewrite-strict-gate.yml)
- [lifter/test/test_vectors/golden_ir_hashes.json](lifter/test/test_vectors/golden_ir_hashes.json)
- [scripts/rewrite/build_samples.cmd](scripts/rewrite/build_samples.cmd)
- [scripts/rewrite/check_semantic.py](scripts/rewrite/check_semantic.py)
- [scripts/rewrite/collect_instruction_tests.py](scripts/rewrite/collect_instruction_tests.py)
- [scripts/rewrite/instruction_microtests.json](scripts/rewrite/instruction_microtests.json)
- [scripts/rewrite/manifest_validation.ps1](scripts/rewrite/manifest_validation.ps1)
- [scripts/rewrite/run.ps1](scripts/rewrite/run.ps1)
- [scripts/rewrite/verify.ps1](scripts/rewrite/verify.ps1)
- [test.py](test.py)
- [testcases/rewrite_smoke/bitchain.asm](testcases/rewrite_smoke/bitchain.asm)
- [testcases/rewrite_smoke/calc_cout.cpp](testcases/rewrite_smoke/calc_cout.cpp)
- [testcases/rewrite_smoke/calc_fib.c](testcases/rewrite_smoke/calc_fib.c)
- [testcases/rewrite_smoke/calc_grade.c](testcases/rewrite_smoke/calc_grade.c)
- [testcases/rewrite_smoke/switch_sparse.asm](testcases/rewrite_smoke/switch_sparse.asm)

</details>



Mergen employs a multi-tiered validation strategy to ensure the correctness and determinism of the lifted LLVM IR. This system combines exact hash matching for assembly-based microtests with semantic execution for toolchain-dependent C/C++ samples.

## Golden IR Hash Determinism

The golden hash system ensures that changes to the lifter core do not cause unexpected regressions in the generated IR. It tracks the SHA-256 digests of lifted `.ll` files for a set of stable assembly samples.

### Golden Hash Tracking
The system maintains a mapping of filenames to SHA-256 digests in `golden_ir_hashes.json` [lifter/test/test_vectors/golden_ir_hashes.json:1-44](). During a regression run, the `check_determinism` function in `test.py` computes the hashes of newly generated IR and compares them against this "golden" reference [test.py:137-175]().

### C-Compiled Sample Exclusion
Samples compiled from C/C++ sources (e.g., `calc_fib.c`, `calc_cout.cpp`) are explicitly excluded from golden hash checks [test.py:22-49](). This is because C compilers may emit different instruction sequences or addresses based on the toolchain version or build environment, making exact IR string matching brittle for these cases. Instead, these samples are validated via **Semantic Regression**.

### Update Workflow
When a deliberate change to the lifter (such as an optimization improvement) changes the output IR, the golden set must be updated using the `update-golden` command [test.py:176-191]().
*   **Command**: `python test.py update-golden`
*   **Logic**: Iterates through `ir_outputs`, filters out C-compiled samples using `_is_golden_eligible`, and writes the new hashes to the JSON store [test.py:181-189]().

## Coverage Reporting

Mergen tracks instruction coverage by cross-referencing the implemented semantics in `x86_64_opcodes.x` with the existing test suite.

### Collection Logic
The script `collect_instruction_tests.py` parses the opcode macro table to identify all defined handlers [scripts/rewrite/collect_instruction_tests.py:15-35](). It then aggregates "signals" from:
1.  **Oracle Vectors**: Handlers exercised by the symbolic execution oracle [scripts/rewrite/collect_instruction_tests.py:38-118]().
2.  **Legacy Tests**: Handlers mentioned in manual test assembly comments [scripts/rewrite/collect_instruction_tests.py:121-146]().
3.  **Microtests**: Handlers corresponding to names in `instruction_microtests.json` [scripts/rewrite/collect_instruction_tests.py:159-161]().

### Coverage Data Flow
The following diagram illustrates how coverage metrics are synthesized from the codebase and test artifacts.

**Coverage Synthesis Data Flow**
```mermaid
graph TD
    subgraph "Source Analysis"
        OP["x86_64_opcodes.x"] -->|"parse_opcode_table()"| ALL_H["Total Handlers List"]
    end

    subgraph "Test Artifacts"
        VEC["oracle_vectors.json"] -->|"parse_vector_signals()"| V_COV["Vector Coverage"]
        MIC["instruction_microtests.json"] -->|"Get-ValidatedRewriteManifestSamples"| M_COV["Microtest Coverage"]
        LEG["Legacy Tester.hpp"] -->|"parse_legacy_test_signals()"| L_COV["Legacy Coverage"]
    end

    V_COV --> COV_PROC["compute_coverage()"]
    M_COV --> COV_PROC
    L_COV --> COV_PROC
    ALL_H --> COV_PROC

    COV_PROC -->|"build_report()"| REP["Coverage Report (.txt / Console)"]
    REP -->|"report_coverage.py"| CI["CI Status Gate"]
```
Sources: [scripts/rewrite/collect_instruction_tests.py:149-184](), [scripts/rewrite/instruction_microtests.json:1-191]()

## Semantic Regression

For samples where exact IR matching is impossible, Mergen uses `check_semantic.py` to verify that the lifted IR behaves correctly at runtime.

### Execution Pipeline
1.  **IR Preparation**: The script reads the lifted `.ll` file and strips instructions that would cause `lli` (LLVM JIT) to crash, specifically `store` operations to concrete binary addresses (e.g., `inttoptr` targets) [scripts/rewrite/check_semantic.py:155-166]().
2.  **Wrapper Generation**: It generates a temporary LLVM IR module that calls the lifted `@main` function with specific inputs defined in the `semantic` field of the manifest [scripts/rewrite/check_semantic.py:174-188]().
3.  **Verification**: The wrapper is executed via `lli`. The return value is captured and compared against the `expected` value in the manifest [scripts/rewrite/check_semantic.py:208-220]().

### Manifest Structure
The `instruction_microtests.json` file defines the expected behavior [scripts/rewrite/instruction_microtests.json:1-191]().

| Field | Description |
| :--- | :--- |
| `name` | The sample base name (e.g., `branch`). |
| `symbol` | The entry point symbol to lift (e.g., `branch_target`). |
| `patterns` | Required LLVM IR substrings to verify optimization quality. |
| `semantic` | Array of `{inputs, expected, label}` objects for execution testing. |

Sources: [scripts/rewrite/check_semantic.py:11-51](), [scripts/rewrite/instruction_microtests.json:3-19]()

## CI Workflow: Rewrite Strict Gate

The `rewrite-strict-gate.yml` workflow acts as the final quality barrier for Pull Requests.

### Gate Implementation
The workflow executes `python test.py all`, which triggers the full suite:
1.  **Sample Build**: `build_samples.cmd` compiles `.asm`, `.c`, and `.cpp` files into binaries using `nasm` and `clang-cl` [scripts/rewrite/build_samples.cmd:53-115]().
2.  **Lifting**: `run.ps1` invokes `lifter.exe` on every sample defined in the manifest [scripts/rewrite/run.ps1:71-127]().
3.  **Pattern Verification**: `verify.ps1` checks the IR for required patterns (e.g., ensuring a branch was optimized into a `select`) [scripts/rewrite/verify.ps1:42-142]().
4.  **Determinism Check**: Compares generated IR hashes against `golden_ir_hashes.json` [test.py:137-175]().
5.  **Semantic Check**: Executes the IR via `lli` to verify runtime correctness [scripts/rewrite/check_semantic.py:1-20]().

### CI Logic Diagram
The diagram below maps the CI steps to the specific script entities responsible for them.

**Rewrite Strict Gate Logic**
```mermaid
graph TD
    PR["Pull Request"] -->|"GitHub Action"| GATE[".github/workflows/rewrite-strict-gate.yml"]
    
    subgraph "test.py all"
        GATE -->|"run.ps1"| BUILD["build_samples.cmd"]
        BUILD -->|"lifter.exe"| LIFT["Lifting Loop"]
        LIFT -->|"verify.ps1"| PATTERN["Pattern Matcher"]
        PATTERN -->|"test.py"| DET["check_determinism()"]
        DET -->|"check_semantic.py"| SEM["lli Execution"]
    end

    DET -->|"FAIL"| REJ["Reject PR"]
    SEM -->|"FAIL"| REJ
    PATTERN -->|"FAIL"| REJ
    SEM -->|"PASS"| ACC["Merge PR"]
```
Sources: [.github/workflows/rewrite-strict-gate.yml:1-86](), [test.py:192-195](), [scripts/rewrite/run.ps1:1-138]()

---

# Page: Test Cases and Smoke Samples

# Test Cases and Smoke Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/rewrite-strict-gate.yml](.github/workflows/rewrite-strict-gate.yml)
- [scripts/rewrite/build_samples.cmd](scripts/rewrite/build_samples.cmd)
- [testcases/bench_add.asm](testcases/bench_add.asm)
- [testcases/bench_add_concretized.asm](testcases/bench_add_concretized.asm)
- [testcases/bench_add_mem.asm](testcases/bench_add_mem.asm)
- [testcases/bench_add_mem_concretized.asm](testcases/bench_add_mem_concretized.asm)
- [testcases/rewrite_smoke/bitchain.asm](testcases/rewrite_smoke/bitchain.asm)
- [testcases/rewrite_smoke/calc_cout.cpp](testcases/rewrite_smoke/calc_cout.cpp)
- [testcases/rewrite_smoke/calc_fib.c](testcases/rewrite_smoke/calc_fib.c)
- [testcases/rewrite_smoke/calc_grade.c](testcases/rewrite_smoke/calc_grade.c)
- [testcases/rewrite_smoke/calc_jumptable_large.c](testcases/rewrite_smoke/calc_jumptable_large.c)
- [testcases/rewrite_smoke/jumptable_computation.asm](testcases/rewrite_smoke/jumptable_computation.asm)
- [testcases/rewrite_smoke/jumptable_rel32.asm](testcases/rewrite_smoke/jumptable_rel32.asm)
- [testcases/rewrite_smoke/jumptable_shared_targets.asm](testcases/rewrite_smoke/jumptable_shared_targets.asm)
- [testcases/rewrite_smoke/jumptable_shifted.asm](testcases/rewrite_smoke/jumptable_shifted.asm)
- [testcases/rewrite_smoke/switch_sparse.asm](testcases/rewrite_smoke/switch_sparse.asm)
- [testcases/test_branch_mem.asm](testcases/test_branch_mem.asm)
- [testcases/test_branch_sf.asm](testcases/test_branch_sf.asm)
- [testcases/test_branch_zf.asm](testcases/test_branch_zf.asm)
- [testcases/test_indirect_mem.asm](testcases/test_indirect_mem.asm)
- [testcases/test_indirect_mem2.asm](testcases/test_indirect_mem2.asm)
- [testcases/test_invalid_mem.asm](testcases/test_invalid_mem.asm)

</details>



The `testcases/` directory serves as the primary validation suite for Mergen. It contains a diverse set of assembly and C/C++ samples designed to exercise the lifter's ability to handle complex control flow, symbolic memory operations, and compiler-generated patterns. These samples are used by the `test.py` orchestration framework to ensure semantic correctness and regression safety.

## Sample Build System

The `build_samples.cmd` script automates the compilation of all smoke tests into Windows PE executables. It handles different toolchains based on the source file type:

*   **Assembly (`.asm`)**: Compiled using `nasm` with `-f win64` and linked via `clang-cl` [scripts/rewrite/build_samples.cmd:54-65]().
*   **C/C++ (`.c`, `.cpp`)**: Compiled using `clang-cl`. The script applies specific optimization flags based on the test intent:
    *   **Standard C/C++**: Compiled with `/Od` (optimization disabled) and `/GS-` to simplify IR analysis [scripts/rewrite/build_samples.cmd:78-82]().
    *   **Jump Tables**: Files containing `_jumptable` in their name are compiled with `/O2` to force the compiler to generate real jump table dispatch logic [scripts/rewrite/build_samples.cmd:89-100]().

The build process outputs `.exe`, `.obj`, and `.map` files into a dedicated regression directory (defaulting to `rewrite-regression-work`) [scripts/rewrite/build_samples.cmd:6-14]().

### Sample Compilation Flow
The following diagram illustrates how source samples are transformed into liftable binaries.

**Figure 1: Sample Compilation Pipeline**
```mermaid
graph TD
    subgraph "Source Space"
        A[".asm files"]
        B[".c files"]
        C[".cpp files"]
    end

    subgraph "Build Logic (build_samples.cmd)"
        NASM["NASM (-f win64)"]
        CLANG_OD["clang-cl (/Od /GS-)"]
        CLANG_O2["clang-cl (/O2 /GS-)"]
    end

    subgraph "Output Space (rewrite-regression-work)"
        OBJ[".obj"]
        EXE[".exe"]
        MAP[".map"]
    end

    A --> NASM
    B -- "Standard" --> CLANG_OD
    B -- "contains _jumptable" --> CLANG_O2
    C --> CLANG_OD
    
    NASM --> OBJ
    CLANG_OD --> OBJ
    CLANG_O2 --> OBJ
    
    OBJ --> LINK["Linker (kernel32.lib)"]
    LINK --> EXE
    LINK --> MAP
```
**Sources:** [scripts/rewrite/build_samples.cmd:1-133]()

---

## Smoke Samples (`rewrite_smoke/`)

The `rewrite_smoke/` directory contains modern test cases used for "Strict Gate" validation in CI [github/workflows/rewrite-strict-gate.yml:15-17](). These focus on specific lifting challenges:

### Jump Table Variations
Mergen provides extensive coverage for switch-case patterns generated by compilers:
*   **`jumptable_rel32.asm`**: Implements the RIP-relative 32-bit signed offset pattern commonly generated by MSVC for x64. It uses a base-relative table: `add rax, rdx` where `rdx` is the table base [testcases/rewrite_smoke/jumptable_rel32.asm:9-28]().
*   **`jumptable_shifted.asm`**: Tests cases that do not start at zero (e.g., 10-14). It validates the lifter's handling of the `sub eax, 10` normalization step before the indirect jump [testcases/rewrite_smoke/jumptable_shifted.asm:9-21]().
*   **`jumptable_shared_targets.asm`**: Validates that the lifter correctly identifies and merges different indices that point to the same basic block [testcases/rewrite_smoke/jumptable_shared_targets.asm:9-34]().
*   **`jumptable_computation.asm`**: Ensures symbolic state (like `r8d`) is preserved across the indirect jump into the case bodies [testcases/rewrite_smoke/jumptable_computation.asm:9-47]().
*   **`calc_jumptable_large.c`**: A dense 16-case switch compiled with `/O2` to verify large-scale dispatch logic [testcases/rewrite_smoke/calc_jumptable_large.c:1-35]().

### Algorithmic and C/C++ Samples
*   **`calc_fib.c`**: Standard Fibonacci sequence to test recursion and basic arithmetic.
*   **`calc_grade.c`**: Conditional branch chains (if-else if-else).
*   **`calc_cout.cpp`**: Tests lifting of code involving the C++ Standard Library (STL) and `iostream` [testcases/rewrite_smoke/calc_cout.cpp]().
*   **`bitchain.asm`**: Complex bitwise operation sequences.

---

## Legacy and Micro Test Cases

The root `testcases/` directory contains targeted assembly snippets for testing specific lifter features:

### Branch and Flag Analysis
These tests verify how the lifter handles x86 flags and conditional execution:
*   **`test_branch_zf.asm`**: Specifically tests Zero Flag (ZF) logic. It documents the lifter's assumption that if a branch is taken after `cmp rax, 1`, the value of `rax` can be treated as `1` within that block [testcases/test_branch_zf.asm:4-15]().
*   **`test_branch_sf.asm`**: Tests Sign Flag (SF) transitions.

### Memory and Concretization
*   **`test_indirect_mem.asm` / `test_indirect_mem2.asm`**: Exercises the `GEPTracker` with multi-level pointer resolution.
*   **`bench_add_mem.asm`**: A loop that performs memory-resident additions (`add [rsp], rax`) to test symbolic stack updates [testcases/bench_add_mem.asm:8-12]().
*   **Concretized Variants**: Samples like `bench_add_concretized.asm` use immediate or known values to test the lifter's constant folding and optimization passes [testcases/bench_add_concretized.asm:7-11]().

### Performance Benchmarks
*   **`bench_add.asm`**: A simple loop executing 1000 iterations of `add rax, rax` to measure lifting and optimization throughput [testcases/bench_add.asm:6-10]().

---

## Data Flow in Test Execution

The following diagram maps the relationship between the test scripts and the code entities they exercise during a validation run.

**Figure 2: Test Execution and Code Entity Mapping**
```mermaid
graph LR
    subgraph "Test Orchestration (Python)"
        TPY["test.py"]
        OV["generate_oracle_vectors.py"]
    end

    subgraph "Mergen Core (C++)"
        LDR["LiftDriver"]
        PS["PathSolver"]
        GEP["GEPTracker"]
        SEM["Instruction Semantics"]
    end

    subgraph "Test Inputs"
        SMOKE["rewrite_smoke/*.exe"]
        MICRO["test_branch_*.asm"]
    end

    TPY -- "invokes" --> LDR
    LDR -- "resolves branches" --> PS
    LDR -- "tracks memory" --> GEP
    LDR -- "translates" --> SEM
    
    SMOKE -- "input to" --> LDR
    MICRO -- "input to" --> LDR
    
    OV -- "validates" --> SEM
```

**Sources:** [.github/workflows/rewrite-strict-gate.yml:17](), [scripts/rewrite/build_samples.cmd:54-115](), [testcases/test_branch_zf.asm:1-25]()

## Summary of Key Test Files

| File | Category | Primary Feature Tested |
| :--- | :--- | :--- |
| `calc_fib.c` | Functional | Recursion and stack frame management. |
| `jumptable_rel32.asm` | Control Flow | RIP-relative indirect jump resolution. |
| `test_branch_zf.asm` | Analysis | Flag-based value specialization (Constraint solving). |
| `bench_add_mem.asm` | Memory | Symbolic memory writes to the stack. |
| `calc_cout.cpp` | Compatibility | Lifting code with CRT/STL dependencies. |

**Sources:** [testcases/rewrite_smoke/calc_fib.c](), [testcases/rewrite_smoke/jumptable_rel32.asm:1-18](), [testcases/test_branch_zf.asm:1-9](), [testcases/bench_add_mem.asm:1-15]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [Dockerfile](Dockerfile)
- [docs/REVIEWER_RULES.md](docs/REVIEWER_RULES.md)
- [scripts/review/format_comment.py](scripts/review/format_comment.py)
- [scripts/review/invariant_guard.py](scripts/review/invariant_guard.py)
- [scripts/review/review_buckets.py](scripts/review/review_buckets.py)
- [scripts/review/risk_map.py](scripts/review/risk_map.py)
- [scripts/review/shard_pr.py](scripts/review/shard_pr.py)

</details>



This document provides information for developers working on Mergen, covering the build system, development workflows, output formats, and the PR review process. For instructions on building Mergen for end users, see the build documentation at [docs/BUILDING.md]().

## Build Variants

Mergen supports two primary disassembler backend variants: **iced** (requiring Rust) and **zydis** (C-only). The build system uses conditional compilation to select the backend at compile time.

*   **Iced Variant**: Uses the `iced-x86` disassembler. This requires a Rust toolchain to build the `icpped_rust` FFI wrapper.
*   **Zydis Variant**: Uses the `Zydis` disassembler (v4.1.0). This is a C-only dependency and does not require Rust.

### Build Configuration Workflow

```mermaid
graph TB
    subgraph "Configuration Scripts"
        CI["configure_iced.cmd"]
        CZ["configure_zydis.cmd"]
    end

    subgraph "Build System"
        CMAKE["CMakeLists.txt"]
        FIND_ICED["FindIced-Wrapper.cmake"]
    end

    subgraph "Backend Selection"
        ICED_LANE["ICED_FOUND=TRUE<br/>Links: icpped_rust"]
        ZYDIS_LANE["ICED_NOT_FOUND=TRUE<br/>Links: Zydis"]
    end

    CI -->|"Sets ICED_*"| CMAKE
    CZ -->|"-UICED_* -DBUILD_WITH_ZYDIS=ON"| CMAKE
    CMAKE --> FIND_ICED
    FIND_ICED -->|"If BUILD_WITH_ZYDIS"| ZYDIS_LANE
    FIND_ICED -->|"Else"| ICED_LANE
```

For details on configuration scripts and GitHub Actions matrix builds, see [Build Variants](#7.1).

**Sources:** [scripts/review/invariant_guard.py:77-132](), [.github/workflows/docker-image.yml:12-32]()

## Output Examples

Mergen generates LLVM IR output that represents the lifted binary code. Developers should familiarize themselves with the patterns found in `output.ll` and `output_no_opts.ll`.

### Common IR Patterns
*   **Stack Allocation**: Large `alloca` instructions represent the virtualized stack.
*   **GEP Memory Access**: Memory operations are transformed into `getelementptr` instructions against a base `%memory` pointer.
*   **Lazy Flag Evaluation**: The lifter often produces verbose flag computations that are simplified by custom optimization passes.

For annotated examples and a deep dive into the generated IR for protectors like Themida and VMP, see [Output Examples](#7.2).

**Sources:** [docs/themida_output.ll:1-20](), [docs/themida_output_lazy_fix.ll:1-20]()

## PR Review Process

Mergen maintains strict review rules to prevent semantic regressions and ensure the correctness of the lifting logic. The process is partially automated using scripts in `scripts/review/`.

### Review Severity Rubric
*   **P0**: Silent miscompiles, memory corruption, or security bugs.
*   **P1**: Incorrect semantics, broken build lanes, or false-green test gates.
*   **P2**: Reliability regressions or brittle tooling contracts.
*   **P3**: Documentation drift or non-blocking maintainability concerns.

### Review Automation
The following scripts help automate the review workflow:
*   `risk_map.py`: Generates a risk profile for the PR diff.
*   `shard_pr.py`: Splits large PRs into logical review buckets (e.g., core, disasm, semantics).
*   `invariant_guard.py`: Checks for violations of repo-specific invariants (e.g., backend selection hygiene).

For the full review contract and verification matrix, see [PR Review Process](#7.3).

**Sources:** [docs/REVIEWER_RULES.md:28-35](), [scripts/review/risk_map.py:49-100](), [scripts/review/invariant_guard.py:31-50]()

## Profiling and Benchmarking

Performance is critical for lifting large obfuscated functions. Mergen includes several PowerShell scripts for profiling and performance analysis.

### Profiling Tools
*   `bench_both.ps1`: Compares performance between iced and zydis backends.
*   `profile_samples.ps1`: Runs the lifter under a profiler for specific samples.
*   `compare_signature_perf.ps1`: Analyzes the efficiency of the Aho-Corasick function signature matching.

For details on how to run these benchmarks and interpret the results, see [Profiling and Benchmarking](#7.4).

## Docker Development Environment

The `Dockerfile` provides a standardized environment for both development and CI.

```mermaid
graph TB
    BASE["ubuntu:22.04"]
    DEPS["LLVM 18 + CMake + Git"]
    
    subgraph "Conditional Setup"
        RUST["Rust Toolchain<br/>(if INSTALL_RUST=true)"]
    end
    
    BUILD["cmake .. && cmake --build ."]
    
    BASE --> DEPS
    DEPS --> RUST
    RUST --> BUILD
```

**Sources:** [Dockerfile:1-42]()

### Compiler and Language Standards
Mergen requires a C++20 compliant compiler. Clang 18 is the primary supported compiler used in the Docker environment and CI.

| Entity | Requirement | File Reference |
|---|---|---|
| Language | C++20 | [.clang-format:8]() |
| Compiler | Clang 18 | [Dockerfile:28-33]() |
| Formatting | LLVM Style | [.clang-format:1]() |
| Indentation | 2 Spaces | [.editorconfig:5]() |

**Sources:** [Dockerfile:28-33](), [.clang-format:1-9](), [.editorconfig:1-10]()

---

# Page: Build Variants

# Build Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.editorconfig](.editorconfig)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [Dockerfile](Dockerfile)
- [cmake/FindLLVM-Wrapper.cmake](cmake/FindLLVM-Wrapper.cmake)
- [cmake/cmkr.cmake](cmake/cmkr.cmake)
- [cmake/cmkr.cmake;](cmake/cmkr.cmake;)
- [docs/BUILDING.md](docs/BUILDING.md)
- [icpped_rust/.gitignore](icpped_rust/.gitignore)
- [icpped_rust/Cargo.lock](icpped_rust/Cargo.lock)
- [icpped_rust/Cargo.toml](icpped_rust/Cargo.toml)
- [icpped_rust/build.rs](icpped_rust/build.rs)
- [scripts/dev/build_iced.cmd](scripts/dev/build_iced.cmd)
- [scripts/dev/build_zydis.cmd](scripts/dev/build_zydis.cmd)
- [scripts/dev/configure_iced.cmd](scripts/dev/configure_iced.cmd)
- [scripts/dev/configure_zydis.cmd](scripts/dev/configure_zydis.cmd)
- [scripts/rewrite/run_microtests.cmd](scripts/rewrite/run_microtests.cmd)

</details>



## Purpose and Scope

This document explains the two disassembler backend variants supported by Mergen: the **iced variant** (using the Iced disassembler with Rust dependencies) and the **zydis variant** (using the Zydis disassembler with C-only dependencies). This page covers the build system configuration, conditional dependency resolution, template parameter selection at compile time, and the CI/CD pipeline that produces variant-specific binary artifacts.

For information about how the disassembler backends integrate with the lifting system, see [Disassembler Backends](2.4. Disassembler Backends). For general build instructions, see [Build and Installation](1.2. Build and Installation).

---

## Variant Overview

Mergen's architecture supports two interchangeable disassembler backends through compile-time template parameters. The build system provides specific scripts and configurations to target either the modern Rust-based Iced backend or the lightweight C-based Zydis backend.

| Variant | Disassembler | Language | Rust Required | Primary Use Case |
|---------|-------------|----------|---------------|------------------|
| **iced** | Iced-x86 via `icpped_rust` | Rust (wrapped) | Yes | Default feature set, modern API |
| **zydis** | Zydis 4.1.0 | C | No | Fallback lane, C-only environments |

Both variants produce functionally equivalent LLVM IR output. The choice between them is primarily a matter of build environment constraints and dependency preferences.

**Sources:** [docs/BUILDING.md:15-32](), [.github/workflows/docker-image.yml:12-14](), [icpped_rust/Cargo.toml:1-14]()

---

## Build System Architecture

### Configuration and Build Scripts

Mergen provides dedicated batch scripts for Windows development to ensure clean separation between build variants. These scripts automate the CMake configuration and Ninja build process.

#### Iced Variant Scripts
- `configure_iced.cmd`: Configures the project in `build_iced/`. It checks for Rust/Cargo and ensures `BUILD_WITH_ZYDIS` is OFF.
- `build_iced.cmd`: Executes the build using Ninja in the `build_iced/` directory.

#### Zydis Variant Scripts
- `configure_zydis.cmd`: Configures the project in `build_zydis/`. It explicitly sets `-DBUILD_WITH_ZYDIS=ON` and clears existing backend cache keys to prevent "stale backend contamination" [scripts/dev/configure_zydis.cmd:41-48]().
- `build_zydis.cmd`: Verifies the cache is in Zydis mode by checking for `ICED_NOT_FOUND:BOOL=TRUE` before proceeding with the build [scripts/dev/build_zydis.cmd:25-30]().

**Sources:** [docs/BUILDING.md:15-32](), [scripts/dev/configure_zydis.cmd:32-48](), [scripts/dev/build_zydis.cmd:17-34]()

### Conditional Rust Installation (`icpped_rust`)

The `iced` variant relies on a Rust-to-C++ wrapper located in `icpped_rust/`. This component uses `cbindgen` to generate C headers for the Rust-based Iced disassembler.

```mermaid
graph TD
    subgraph "icpped_rust Build Process"
        CARGO["Cargo.toml"]
        BUILD_RS["build.rs"]
        CBINDGEN["cbindgen::Builder"]
        HEADER["iced_wrapper.h"]
    end

    subgraph "Rust Dependencies"
        ICED_X86["iced-x86 v1.21"]
        MEMOFFSET["memoffset"]
    end

    CARGO --> ICED_X86
    CARGO --> MEMOFFSET
    BUILD_RS --> CBINDGEN
    CBINDGEN -->|Generates| HEADER
    HEADER -->|Included by| CPP_BACKEND["icedDisassembler.cpp"]
```
**Diagram: Rust Wrapper Build Flow**

The `build.rs` script in the Rust crate is responsible for generating the `iced_wrapper.h` file in the `OUT_DIR` and linking against system libraries like `userenv` and `ntdll` on Windows [icpped_rust/build.rs:5-16]().

**Sources:** [icpped_rust/Cargo.toml:9-14](), [icpped_rust/build.rs:1-22]()

---

## Template Parameter Selection

The lifter system uses C++20 templates to achieve compile-time polymorphism. The selection mechanism operates through template instantiation in the lifter entry point.

```mermaid
graph TB
    subgraph "Template Base Class"
        BASE["lifterClassBase&lt;Derived, Mnemonic, Register, DisassemblerBase&gt;"]
    end
    
    subgraph "Iced Backend Entities"
        ICED_DISASM["icedDisassembler"]
        ICED_MNEM["IcedMnemonics"]
        ICED_REG["IcedRegister"]
    end
    
    subgraph "Zydis Backend Entities"
        ZYDIS_DISASM["ZydisDisassembler"]
        ZYDIS_MNEM["ZydisMnemonic"]
        ZYDIS_REG["ZydisRegister"]
    end
    
    subgraph "Build Variant Selection"
        IF_ICED["BUILD_WITH_ZYDIS == OFF"]
        IF_ZYDIS["BUILD_WITH_ZYDIS == ON"]
        INST_ICED["lifterConcolic&lt;IcedMnemonics, IcedRegister, icedDisassembler&gt;"]
        INST_ZYDIS["lifterConcolic&lt;ZydisMnemonic, ZydisRegister, ZydisDisassembler&gt;"]
    end
    
    BASE --> INST_ICED
    BASE --> INST_ZYDIS
    
    IF_ICED --> INST_ICED
    IF_ZYDIS --> INST_ZYDIS
    
    INST_ICED -.-> ICED_DISASM
    INST_ZYDIS -.-> ZYDIS_DISASM
```
**Diagram: Template Instantiation by Build Variant**

The lifter is instantiated with specific types depending on the build configuration. The `Mnemonic` and `Register` types are mapped to backend-specific enumerations, ensuring that the entire pipeline is type-safe for the chosen disassembler.

**Sources:** [scripts/dev/configure_zydis.cmd:48](), [docs/BUILDING.md:25-32]()

---

## Docker and GitHub Actions Matrix

### Dockerfile Conditional Build
The `Dockerfile` supports both variants via the `INSTALL_RUST` build argument [Dockerfile:19]().
- If `INSTALL_RUST=true`, the Rust toolchain is installed via `rustup` [Dockerfile:21-23]().
- The `cmake ..` command then detects the presence of Rust to decide the backend [Dockerfile:37]().

### GitHub Actions CI
The CI pipeline uses a matrix strategy to build and export both variants simultaneously.

```yaml
strategy:
  matrix:
    variant: [iced, zydis]
```
[.github/workflows/docker-image.yml:12-14]()

For each matrix entry, the workflow:
1. Sets `RUST_ARG` to `true` or `false` based on the variant [`.github/workflows/docker-image.yml:23-27`]().
2. Builds the Docker image with the corresponding `--build-arg INSTALL_RUST=$RUST_ARG` [`.github/workflows/docker-image.yml:28-32`]().
3. Extracts the resulting `lifter` binary and uploads it as a variant-named artifact (e.g., `lifter-iced`) [`.github/workflows/docker-image.yml:34-48`]().

**Sources:** [Dockerfile:19-37](), [.github/workflows/docker-image.yml:12-48]()

---

## Build Variant Comparison Summary

| Feature | Iced Variant | Zydis Variant |
| :--- | :--- | :--- |
| **Config Script** | `configure_iced.cmd` | `configure_z_ydis.cmd` |
| **Build Directory** | `build_iced/` | `build_zydis/` |
| **Rust Wrapper** | `icpped_rust` (Enabled) | Disabled |
| **CMake Flag** | `BUILD_WITH_ZYDIS=OFF` | `BUILD_WITH_ZYDIS=ON` |
| **Primary Advantage** | Modern instruction set support | No Rust toolchain dependency |

**Sources:** [docs/BUILDING.md:15-32](), [scripts/dev/configure_zydis.cmd:48](), [scripts/dev/build_zydis.cmd:25-30]()

---

# Page: Output Examples

# Output Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VMP_TESTING_NOTES.md](VMP_TESTING_NOTES.md)
- [docs/themida_output.ll](docs/themida_output.ll)
- [docs/themida_output_lazy_fix.ll](docs/themida_output_lazy_fix.ll)
- [images/vmp_settings2.png](images/vmp_settings2.png)
- [lifter/core/AbiCallContract.hpp](lifter/core/AbiCallContract.hpp)
- [lifter/core/FunctionSignatures.hpp](lifter/core/FunctionSignatures.hpp)
- [lifter/test/Tester.hpp](lifter/test/Tester.hpp)
- [scripts/dev/profile_simple_vmp.ps1](scripts/dev/profile_simple_vmp.ps1)

</details>



This page provides annotated examples of the LLVM IR generated by Mergen's lifting process. It explains common patterns in the generated IR, demonstrates the differences between unoptimized and optimized output, and provides notes on VMP testing.

---

## Output File Organization

Mergen produces two primary LLVM IR files during the lifting process:

| File | Description | Generation Point |
|------|-------------|-----------------|
| `output_no_opts.ll` | Unoptimized IR containing all lifted instructions and state management. | After basic block lifting worklist completes. |
| `output.ll` | Optimized IR after custom analysis and LLVM optimization passes. | After `run_opts()` pipeline execution. |

The diagnostics and performance metrics are captured in `output_diagnostics.json`, which is used by profiling scripts like `profile_simple_vmp.ps1` [scripts/dev/profile_simple_vmp.ps1:11-121]().

Sources: [scripts/dev/profile_simple_vmp.ps1:11-13]()

---

## Lifted Function Structure

### Function Signature Pattern

Every lifted function follows a standardized signature that exposes the x86-64 architectural state as parameters. This allows the lifter to treat registers as SSA values and memory as a symbolic region.

```llvm
define i64 @main(
    i64 %rax, i64 %rcx, i64 %rdx, i64 %rbx, 
    i64 %rsp, i64 %rbp, i64 %rsi, i64 %rdi, 
    i64 %r8, i64 %r9, i64 %r10, i64 %r11, 
    i64 %r12, i64 %r13, i64 %r14, i64 %r15, 
    ptr writeonly %memory
) local_unnamed_addr #0
```

**Signature Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| First 16 parameters | `i64` | General-purpose registers (RAX through R15). |
| Last parameter | `ptr writeonly` | Pointer to the symbolic memory region (often mapped to the `memory` namespace). |
| Return value | `i64` | Typically the final value of the RAX register at the function exit. |

```mermaid
graph TB
    subgraph "Natural Language Space"
        REG_STATE["CPU Registers"]
        MEM_REGION["System Memory"]
    end

    subgraph "Code Entity Space (LLVM IR)"
        PARAMS["Function Parameters"]
        REGS["%rax, %rcx, ... %r15"]
        MEM_PTR["ptr %memory"]
        GEP["getelementptr i8, ptr %memory"]
    end

    REG_STATE -.-> REGS
    MEM_REGION -.-> MEM_PTR
    PARAMS --> REGS
    PARAMS --> MEM_PTR
    MEM_PTR --> GEP
```

Sources: [docs/themida_output.ll:6]()

---

## Common IR Patterns

### Stack Memory Allocation
The entry block typically allocates a large "pseudo-stack" to simulate the binary's stack frame without interfering with the host's actual stack.

```llvm
entry:
  %stackmemory = alloca i128, i128 13758960, align 8
```
This allocation is later targeted by the `PromotePseudoStackPass` to identify and isolate stack-relative memory accesses [docs/themida_output.ll:8]().

### Register Truncation and Sub-registers
Since x86-64 allows 32-bit, 16-bit, and 8-bit access to 64-bit registers, the IR frequently uses `trunc` instructions.

```llvm
%trunc = trunc i64 %r8 to i32
%trunc1 = trunc i64 %rdx to i32
```
This pattern is generated by the `RegisterManager` logic which handles sub-register offsets and sizes [docs/themida_output.ll:9-10]().

### Memory Access via GEP
All memory operations are performed via `getelementptr` (GEP) against the `%memory` pointer. Mergen uses a naming convention to aid in debugging:

```llvm
%GEPLoadxd--328 = getelementptr i8, ptr %memory, i64 5368834253
store i32 1, ptr %GEPLoadxd--328, align 4
```
The naming `GEPLoadxd` or `GEPSTORE` combined with a numeric ID allows the `GEPTracker` to cache and optimize redundant address calculations [docs/themida_output.ll:12-13]().

---

## Optimization Effects

### Unoptimized vs. Optimized Output
The difference between `output_no_opts.ll` and `output.ll` is significant, especially in obfuscated code where "dead stores" are used to confuse static analysis.

**Themida Unoptimized (`docs/themida_output.ll`):**
```llvm
  %GEPLoadxd--472 = getelementptr i8, ptr %memory, i64 5370995040
  store i64 5369127880, ptr %GEPLoadxd--472, align 4
```

**Themida Optimized (`docs/themida_output_lazy_fix.ll`):**
In the optimized version, many of these stores are commented out or removed if the value is never read (dead store elimination) or if the `LazyValue` system determines the store is redundant.
```llvm
  ;store i64 5369127880, ptr %GEPLoadxd--472, align 4
```

Sources: [docs/themida_output.ll:25-26](), [docs/themida_output_lazy_fix.ll:25-26]()

### Flag Computation Pattern
The lifter generates explicit logic for EFLAGS (ZF, CF, PF, etc.). In optimized output, if a flag is not consumed by a subsequent conditional jump or move, the entire computation block is pruned.

```llvm
%realadd-5369684430- = add i32 %trunc1, %trunc2
%zeroflag98276 = icmp eq i32 %realadd-5369684430-, 0
; ... (parity and carry logic) ...
```

Sources: [docs/themida_output.ll:781-852]()

---

## VMP Testing Notes

When lifting VM-protected code (like VMProtect 3.x), the output reflects the dispatcher-loop structure.

### Key Findings from VMP Testing
*   **Dispatcher Flow**: Direct fallthrough after certain instructions (like `INT 2`) is often incorrect in VMP 3.6+; the continuation usually relies on exception-mediated control flow [VMP_TESTING_NOTES.md:32-41]().
*   **Performance Bottlenecks**: Profiling shows that `lift_semantics` and specifically `folderBinOps` are the hottest paths during the lifting of VMP-protected samples [VMP_TESTING_NOTES.md:53-61]().
*   **Instruction Support**: Support for `SCASB/W/D/Q` was implemented specifically to handle VMP protection layers, though `REP` prefixes require complex loop modeling [VMP_TESTING_NOTES.md:43-52]().

```mermaid
graph TD
    subgraph "VMP Execution Logic"
        V_ENTRY["VM Entry"]
        DISPATCH["Dispatcher Loop"]
        HANDLER["Instruction Handler"]
        V_EXIT["VM Exit"]
    end

    subgraph "Mergen Code Entities"
        LIFTER["lifterConcolic"]
        SEMANTICS["Instruction Semantics"]
        FOLDER["folderBinOps"]
        DIAGS["LiftDiagnostics"]
    end

    V_ENTRY --> DISPATCH
    DISPATCH --> HANDLER
    HANDLER --> DISPATCH
    DISPATCH --> V_EXIT

    HANDLER -.-> SEMANTICS
    SEMANTICS -.-> FOLDER
    LIFTER --> SEMANTICS
    LIFTER --> DIAGS
```

Sources: [VMP_TESTING_NOTES.md:1-83](), [scripts/dev/profile_simple_vmp.ps1:41-46]()

---

## ABI and Signature Detection

Mergen uses `AhoCorasick` pattern matching to identify known library functions and apply the correct `AbiCallContract`.

### Signature Matcher
The `FunctionSignatures` system matches byte patterns (like `kOstreamBytes`) to function names and argument counts.

```cpp
static inline constexpr std::array<unsigned char, 16> kOstreamBytes = {
    0x55, 0x48, 0x81, 0xEC, 0xA0, 0x00, 0x00, 0x00,
    0x48, 0x8D, 0xAC, 0x24, 0x80, 0x00, 0x00, 0x00};
```

When a signature matches, the lifter applies `CallEffects`, which defines which registers are volatile (destroyed) and how the stack is cleaned up [lifter/core/AbiCallContract.hpp:85-105]().

Sources: [lifter/core/FunctionSignatures.hpp:166-186](), [lifter/core/AbiCallContract.hpp:12-51]()

---

# Page: PR Review Process

# PR Review Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/REVIEWER_RULES.md](docs/REVIEWER_RULES.md)
- [scripts/review/format_comment.py](scripts/review/format_comment.py)
- [scripts/review/invariant_guard.py](scripts/review/invariant_guard.py)
- [scripts/review/review_buckets.py](scripts/review/review_buckets.py)
- [scripts/review/risk_map.py](scripts/review/risk_map.py)
- [scripts/review/shard_pr.py](scripts/review/shard_pr.py)
- [scripts/rewrite/check_semantic.py](scripts/rewrite/check_semantic.py)
- [scripts/rewrite/collect_instruction_tests.py](scripts/rewrite/collect_instruction_tests.py)
- [scripts/rewrite/manifest_validation.ps1](scripts/rewrite/manifest_validation.ps1)
- [scripts/rewrite/run.ps1](scripts/rewrite/run.ps1)
- [scripts/rewrite/verify.ps1](scripts/rewrite/verify.ps1)

</details>



The Mergen PR review process is designed to prevent semantic regressions and maintain the integrity of binary lifting across multiple disassembler backends. It enforces a strict "Review Contract" supported by automated risk mapping, invariant checking, and a tiered verification matrix.

## 1. Review Contract and Severity Rubric

Reviewers are required to follow a structured workflow to ensure that changes to the lifter do not introduce silent miscompiles or break the cross-language operand models.

### Severity Rubric
Reviewers categorize findings based on the following rubric:
*   **P0**: Silent miscompiles/mislifts, memory corruption, or security-sensitive path traversal.
*   **P1**: Incorrect semantics, wrong oracle outcomes, false-green gates, or broken build lanes.
*   **P2**: Deterministic/reliability regressions or brittle tooling contracts.
*   **P3**: Documentation drift or maintainability concerns.

Any **P0** or **P1** finding requires a "Request Changes" verdict [docs/REVIEWER_RULES.md:28-35]().

### Required Workflow
1.  **Map the Change**: Use `git diff --name-status` to identify affected files [docs/REVIEWER_RULES.md:15-16]().
2.  **Bucket Review**: Review by subsystem (core, disasm, semantics, etc.) [docs/REVIEWER_RULES.md:17]().
3.  **Targeted Verification**: Execute the minimum verification suite required for the changed buckets [docs/REVIEWER_RULES.md:80-88]().
4.  **Evidence-Based Reporting**: Findings must include file paths, line ranges, failure conditions, and impact [docs/REVIEWER_RULES.md:92-101]().

Sources: [docs/REVIEWER_RULES.md:1-101]()

---

## 2. Repo-Specific Invariants

Mergen maintains several technical invariants that must be verified during every review.

### Backend and Toolchain Selection
*   **Exclusive Backends**: Exactly one backend state must be active (`ICED_FOUND` xor `ICED_NOT_FOUND`) [docs/REVIEWER_RULES.md:41]().
*   **Cache Hygiene**: Reconfigure scripts must prevent stale `CMakeCache.txt` contamination between Iced and Zydis lanes [docs/REVIEWER_RULES.md:43]().
*   **Toolchain Overrides**: Explicit overrides like `CARGO_EXECUTABLE` must be preserved [docs/REVIEWER_RULES.md:42]().

### Operand Model Consistency
The `OperandType` and register widths must remain consistent across the Rust FFI layer and the C++ lifter:
*   `icpped_rust/src/lib.rs`
*   `lifter/disasm/CommonDisassembler.hpp`
*   `lifter/semantics/OperandUtils.ipp`

New register widths (e.g., 128-bit XMM) must be wired through size helpers and operand readers/writers [docs/REVIEWER_RULES.md:52-57]().

### Oracle and Manifest Safety
*   **XMM Snapshots**: Must be fixed-width 128-bit hex (32 hex digits after `0x`) [docs/REVIEWER_RULES.md:70]().
*   **Manifest Parity**: `run.ps1` must enforce parity between the `rewrite_smoke` source files and the `instruction_microtests.json` manifest [scripts/rewrite/run.ps1:52-60]().

Sources: [docs/REVIEWER_RULES.md:37-79](), [scripts/rewrite/run.ps1:52-60]()

---

## 3. Review Automation Scripts

The `scripts/review/` directory contains tools to automate the mapping and validation of PRs.

### Risk Mapping and Sharding
The `risk_map.py` script categorizes changed files into buckets and assigns a risk level. `shard_pr.py` uses this data to split large PRs into manageable review units.

**PR Analysis Data Flow**
The following diagram illustrates how the automation scripts process a PR diff into a review plan.

Title: PR Review Automation Flow
```mermaid
graph TD
    subgraph "Git Space"
        "git_diff"["git diff --name-status"]
    end

    subgraph "Automation Space"
        "review_buckets.py"["review_buckets.py"]
        "risk_map.py"["risk_map.py"]
        "shard_pr.py"["shard_pr.py"]
        "invariant_guard.py"["invariant_guard.py"]
    end

    "git_diff" --> |"file list"| "review_buckets.py"
    "review_buckets.py" --> |"BUCKET_SPECS"| "risk_map.py"
    "review_buckets.py" --> |"CHECKS_BY_ID"| "shard_pr.py"
    
    "risk_map.py" --> |"overall_risk"| "Comment"["Markdown Comment"]
    "shard_pr.py" --> |"shards.json"| "Comment"
    "invariant_guard.py" --> |"CheckResult"| "Comment"
```
Sources: [scripts/review/risk_map.py:49-101](), [scripts/review/shard_pr.py:37-61](), [scripts/review/review_buckets.py:98-208]()

### Invariant Guard (`invariant_guard.py`)
This script performs static analysis on the PR to ensure critical rules are not violated. Key functions include:
*   `_check_backend_invariants`: Validates that `cmake/FindIced-Wrapper.cmake` and `scripts/dev/configure_zydis.cmd` contain required hygiene tokens like `-UICED_*` and `CARGO_EXECUTABLE` guards [scripts/review/invariant_guard.py:76-132]().
*   `_validate_register_value`: Ensures XMM registers in JSON test vectors follow the 128-bit hex format [scripts/review/invariant_guard.py:149-166]().

Sources: [scripts/review/invariant_guard.py:1-210]()

---

## 4. Verification Matrix

Reviewers must run specific test suites based on the files modified.

| Changed Area | Minimum Verification Command |
| :--- | :--- |
| `lifter/semantics/**` | `python test.py micro --check-flags` |
| `scripts/rewrite/**` | `python test.py negative` and `python test.py baseline` |
| `lifter/semantics/x86_64_opcodes.x` | `python test.py coverage --full` |
| `cmake/**` | `scripts/dev/configure_iced.cmd` + `build_iced.cmd` |

### Semantic Verification (`check_semantic.py`)
For changes affecting the lifting logic, `check_semantic.py` performs a runtime validation. It parses the lifted IR, identifies the `@main` entry point, and uses `lli` (LLVM Interpreter) to execute the IR against expected oracle values [scripts/rewrite/check_semantic.py:108-148]().

**Semantic Check Implementation**
Title: Semantic Validation Logic
```mermaid
graph LR
    subgraph "Input Space"
        "manifest"["instruction_microtests.json"]
        "ir_file"["ir_outputs/*.ll"]
    end

    subgraph "Execution Space"
        "parse"["_parse_params_from_ir"]
        "strip"["_strip_inttoptr_stores"]
        "lli"["LLVM lli"]
    end

    "ir_file" --> "parse"
    "ir_file" --> "strip"
    "manifest" --> |"inputs/outputs"| "lli"
    "parse" --> "lli"
    "strip" --> "lli"
    "lli" --> |"Return Code"| "Result"["PASS/FAIL"]
```
Sources: [scripts/rewrite/check_semantic.py:54-88](), [scripts/rewrite/check_semantic.py:155-166](), [scripts/rewrite/check_semantic.py:204-240]()

### Rewrite Regression (`run.ps1` and `verify.ps1`)
The rewrite pipeline ensures that complex samples (e.g., jump tables, loops) lift to IR that contains specific expected tokens.
*   `run.ps1`: Orchestrates the building of `testcases/rewrite_smoke` samples and runs the lifter on them [scripts/rewrite/run.ps1:71-126]().
*   `verify.ps1`: Uses regex patterns defined in the manifest to check the generated `.ll` files for required LLVM instructions or metadata [scripts/rewrite/verify.ps1:42-142]().

Sources: [scripts/rewrite/run.ps1:1-138](), [scripts/rewrite/verify.ps1:1-149]()

---

# Page: Profiling and Benchmarking

# Profiling and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/dev/bench_both.ps1](scripts/dev/bench_both.ps1)
- [scripts/dev/compare_signature_perf.ps1](scripts/dev/compare_signature_perf.ps1)
- [scripts/dev/profile_manifest_samples.ps1](scripts/dev/profile_manifest_samples.ps1)
- [scripts/dev/profile_samples.ps1](scripts/dev/profile_samples.ps1)

</details>



Mergen provides a suite of PowerShell-based development scripts designed to measure, compare, and analyze the performance of the lifting pipeline. These tools facilitate data-driven decisions regarding disassembler backend selection, optimization pass efficiency, and signature matching performance.

## Overview of Profiling Infrastructure

The profiling infrastructure relies on the `output_diagnostics.json` file generated by the lifter during execution. This JSON file contains structured timing data (in milliseconds) for various stages of the lifting process, as well as statistics on the complexity of the lifted code.

### Data Flow for Performance Analysis

The following diagram illustrates how performance data flows from the lifter's internal timers to the developer's analysis scripts.

**Performance Data Extraction Flow**

```mermaid
graph TD
    subgraph "Lifter Execution"
        A["lifter::main()"] --> B["LiftDriver::runLifterPipeline()"]
        B --> C["Timer/Profiler Namespace"]
        C --> D["LiftDiagnostics Object"]
    end

    subgraph "Output Layer"
        D --> E["output_diagnostics.json"]
    end

    subgraph "Dev Scripts (Natural Language to Code)"
        E --> F["bench_both.ps1"]
        E --> G["profile_manifest_samples.ps1"]
        E --> H["compare_signature_perf.ps1"]
        
        F --> F1["Measure-Command { & lifter.exe }"]
        G --> G1["ConvertFrom-Json ($json.profile)"]
        H --> H1["$json.profile.signature_search"]
    end
```

**Sources:** [scripts/dev/profile_manifest_samples.ps1:48-55](), [scripts/dev/compare_signature_perf.ps1:40-48]()

---

## Benchmarking Disassembler Backends

The script `bench_both.ps1` is used to compare the performance of the two supported disassembler variants: **Iced** and **Zydis**. It executes both the `lifter.exe` and `rewrite_microtests.exe` binaries across multiple iterations to calculate average execution times and deltas.

### Execution Logic
1.  **Environment Check**: Verifies that both `build_iced` and `build_zydis` directories contain the necessary executables [scripts/dev/bench_both.ps1:5-12]().
2.  **Iteration Loop**: Runs 10 iterations by default [scripts/dev/bench_both.ps1:14-20]().
3.  **Measurement**: Uses the PowerShell `Measure-Command` utility to capture total wall-clock time for:
    *   Microtests (Instruction-level validation) [scripts/dev/bench_both.ps1:24-28]().
    *   Baseline tests (Standard sample suite via `run.ps1`) [scripts/dev/bench_both.ps1:31-39]().
4.  **Aggregation**: Computes Average, Minimum, and Maximum times to provide a statistical summary [scripts/dev/bench_both.ps1:45-71]().

**Sources:** [scripts/dev/bench_both.ps1:1-72]()

---

## Sample-Based Profiling

For deep analysis of specific bottlenecks, `profile_manifest_samples.ps1` and `profile_samples.ps1` automate the profiling of various test cases defined in the project manifest.

### Manifest-Driven Profiling
The `profile_manifest_samples.ps1` script parses `instruction_microtests.json` to identify active test samples. It performs the following steps for each sample:
1.  **Symbol Resolution**: Parses the `.map` file associated with the sample to find the exact virtual address of the target symbol [scripts/dev/profile_manifest_samples.ps1:24-41]().
2.  **Execution**: Runs the Zydis-based lifter against the target address [scripts/dev/profile_manifest_samples.ps1:44]().
3.  **Metric Collection**: Extracts stage-specific timings from `output_diagnostics.json`, including:
    *   `pe_setup`: Time spent parsing the PE headers [scripts/dev/profile_manifest_samples.ps1:65]().
    *   `signature_search`: Time spent in `FunctionSignatures` Aho-Corasick matching [scripts/dev/profile_manifest_samples.ps1:66]().
    *   `lift`: Time spent in the core lifting loop (instruction disassembly to IR) [scripts/dev/profile_manifest_samples.ps1:67]().
    *   `optimization`: Time spent in LLVM's optimization passes and `CustomPasses.hpp` [scripts/dev/profile_manifest_samples.ps1:69]().

### Reporting and Bottleneck Identification
The script generates several summary tables to help developers identify regressions:
*   **Stage Totals**: Cumulative time spent in each pipeline stage across all samples [scripts/dev/profile_manifest_samples.ps1:77-83]().
*   **Slowest Samples**: Identifies which binaries result in the highest total latency [scripts/dev/profile_manifest_samples.ps1:95-99]().
*   **Cost Analysis**: Specifically highlights samples with high `Optimization` or `Lift` costs relative to the number of instructions lifted [scripts/dev/profile_manifest_samples.ps1:102-113]().

**Sources:** [scripts/dev/profile_manifest_samples.ps1:1-114](), [scripts/dev/profile_samples.ps1:1-16]()

---

## Signature Performance Analysis

The `compare_signature_perf.ps1` script is specialized for evaluating changes to the `FunctionSignatures` system. It compares a "current" build against a "head" (baseline) build to detect performance regressions in pattern matching.

### Comparison Metrics
The script focuses on three primary metrics extracted from the diagnostics JSON:
*   **Wall Time**: Total execution time measured by the shell [scripts/dev/compare_signature_perf.ps1:61]().
*   **Signature Time**: Time recorded by the lifter specifically for signature searching (`$json.profile.signature_search`) [scripts/dev/compare_signature_perf.ps1:42-44]().
*   **Total Internal Time**: The `total_ms` field reported by the lifter's internal timer [scripts/dev/compare_signature_perf.ps1:45-47]().

**Signature Profiling Logic**

```mermaid
graph LR
    subgraph "FunctionSignatures::match()"
        S1["Aho-Corasick Search"] --> S2["Signature Lookup"]
    end
    
    subgraph "Profiling Script"
        P1["compare_signature_perf.ps1"] --> P2["Measure-Command"]
        P2 --> P3["Extract $json.profile.signature_search"]
        P3 --> P4["Calculate Delta (Current - Head)"]
    end

    S2 -.->|"Writes to"| P3
```

**Sources:** [scripts/dev/compare_signature_perf.ps1:1-93]()

---

## Summary of Profiling Scripts

| Script | Primary Use Case | Key Code Entities Measured |
| :--- | :--- | :--- |
| `bench_both.ps1` | Comparing Iced vs Zydis performance | `CommonDisassembler`, `LifterApplication` |
| `profile_manifest_samples.ps1` | Pipeline stage breakdown across all tests | `LiftDriver`, `CustomPasses`, `lifterClass` |
| `profile_samples.ps1` | Quick check of specific complex samples | `output_diagnostics.json` |
| `compare_signature_perf.ps1` | Regression testing for pattern matching | `FunctionSignatures`, `signature_search` |
| `profile_simple_vmp.ps1` | Analyzing Virtual Machine Protector samples | `lift_stats`, `blocks_attempted` |

**Sources:** [scripts/dev/bench_both.ps1:10-18](), [scripts/dev/profile_manifest_samples.ps1:62-73](), [scripts/dev/compare_signature_perf.ps1:3-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake.toml](cmake.toml)
- [docs/REWRITE_BASELINE.md](docs/REWRITE_BASELINE.md)
- [docs/SCOPE.md](docs/SCOPE.md)
- [icpped_rust/src/lib.rs](icpped_rust/src/lib.rs)
- [lifter/core/LifterClass.hpp](lifter/core/LifterClass.hpp)
- [lifter/core/LifterStages.hpp](lifter/core/LifterStages.hpp)
- [lifter/semantics/Semantics_Helpers.ipp](lifter/semantics/Semantics_Helpers.ipp)

</details>



This page provides definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the Mergen lifting engine. It serves as a technical reference for onboarding engineers to understand the mapping between binary analysis theory and the specific implementation in Mergen.

## System Abstractions

### Lifter (Concolic vs. Symbolic)
The **Lifter** is the primary engine responsible for converting x86-64 machine code into LLVM IR. Mergen utilizes a template-based architecture to support different lifting strategies.

*   **lifterConcolic**: The standard lifting implementation used for most deobfuscation tasks. It combines concrete execution state (where known) with symbolic lifting of instructions [lifter/core/LifterClass_Concolic.hpp:1-10]().
*   **lifterSymbolic**: A variant designed for pure symbolic execution and path exploration [lifter/core/LifterClass_Symbolic.hpp:1-10]().
*   **lifterClassBase**: The CRTP (Curiously Recurring Template Pattern) base class that defines the lifting interface and common logic [lifter/core/LifterClass.hpp:226-235]().

### Instruction Semantics
The logic defining how an x86 instruction maps to LLVM IR. These are implemented as "handlers" within the `lifterClass`.
*   **Opcodes Macro System**: Mergen uses a macro-based definition file `x86_64_opcodes.x` to register handlers and link them to the disassembler mnemonics [lifter/core/Semantics.h:1-20]().
*   **Semantic Helpers**: Common operations like flag computation (Carry, Overflow, etc.) are abstracted into helper functions to ensure consistency across different arithmetic instructions [lifter/semantics/Semantics_Helpers.ipp:182-185]().

### Memory Model
Mergen uses a byte-level memory tracking system to handle the complexities of obfuscated code, such as overlapping memory writes or partial reads.
*   **GEPTracker**: A utility that tracks `GetElementPtr` (GEP) instructions and associates them with specific memory offsets to optimize redundant loads and stores [lifter/memory/GEPTracker.h:1-20]().
*   **Memory Policy**: A configuration set that determines whether a specific memory range (e.g., `.text` section vs. `.data` section) should be treated as **CONCRETE** (read-only, fixed values) or **SYMBOLIC** (mutable, tracked via IR) [lifter/memory/MemoryPolicy.hpp:1-15]().

## Domain Specific Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Lifting** | The process of translating low-level binary instructions into a higher-level intermediate representation (LLVM IR). | [lifter/core/Lifter.cpp:1-50]() |
| **PData** | Windows PE Exception Directory (`.pdata`). Mergen uses this to identify function boundaries and configure the **Outline Policy**. | [lifter/core/LifterStages.hpp:108-115]() |
| **LazyValue** | A wrapper class used to defer the computation of LLVM values (like CPU flags) until they are actually consumed by a subsequent instruction, reducing IR bloat. | [lifter/core/LifterClass.hpp:192-210]() |
| **Speculative Inlining** | A mechanism where the lifter attempts to inline function calls even when the target is not explicitly known, based on heuristics or path solving. | [lifter/core/LifterClass.hpp:7-10]() |
| **Oracle Vector** | A JSON-based test fixture containing instruction bytes, initial register state, and the expected resulting state (including flags) used for semantic validation. | [docs/REWRITE_BASELINE.md:26-30]() |

## Technical Concepts Mapping

The following diagram bridges the gap between high-level deobfuscation concepts and the specific classes/files in the Mergen codebase.

### Data Flow: Binary to IR
"This diagram shows how a raw byte stream from a PE file is transformed into an optimized LLVM Module."

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Binary File (PE)"]
        B["Instruction Stream"]
        C["Semantic Logic"]
        D["Optimized IR"]
    end

    subgraph "Code Entity Space"
        A1["FileReader.hpp"]
        A2["RuntimeImageContext.hpp"]
        B1["CommonDisassembler.hpp"]
        B2["MergenDisassembledInstruction"]
        C1["lifterClassBase"]
        C2["Semantics.ipp"]
        D1["MergenPB.hpp"]
        D2["CustomPasses.hpp"]
    end

    A -- "Parsed by" --> A1
    A1 -- "Contextualized by" --> A2
    A2 -- "Feeds" --> B1
    B1 -- "Produces" --> B2
    B2 -- "Lifted by" --> C1
    C1 -- "Uses" --> C2
    C2 -- "Emits to" --> D1
    D1 -- "Refined by" --> D2
    D2 -- "Result" --> D
```
**Sources:** [lifter/core/LifterStages.hpp:14-17](), [lifter/core/LifterClass.hpp:226-235](), [lifter/disasm/CommonDisassembler.hpp:1-20](), [lifter/core/MergenPB.hpp:1-10]().

### Control Flow Resolution
"This diagram illustrates how Mergen resolves branches and handles unvisited blocks during the lifting process."

```mermaid
graph TD
    subgraph "Control Flow Concepts"
        Start["Entry Point"]
        Work["Worklist"]
        Solver["Path Solver"]
        Block["Basic Block"]
    end

    subgraph "Code Entities"
        E1["LifterApplication::run"]
        E2["lifter->unvisitedBlocks"]
        E3["PathSolver::solvePath"]
        E4["BBInfo"]
        E5["lifter->bb"]
    end

    Start --> E1
    E1 -- "Maintains" --> E2
    E2 -- "Pops" --> E4
    E4 -- "Initializes" --> E5
    E5 -- "Analyzed by" --> E3
    E3 -- "Discovers new" --> E4
    E4 -- "Pushed to" --> E2
```
**Sources:** [lifter/core/LifterClass.hpp:155-162](), [lifter/core/LifterStages.hpp:149-151](), [lifter/analysis/PathSolver.h:1-20](), [lifter/core/LifterApplication.hpp:1-30]().

## Abbreviations

*   **ABI**: Application Binary Interface. Handled by `AbiCallContract.hpp` [lifter/core/AbiCallContract.hpp:1-10]().
*   **CRTP**: Curiously Recurring Template Pattern. Used in `lifterClassBase` [lifter/core/LifterClass.hpp:226]().
*   **GPR**: General Purpose Register. Canonical ordering defined in `Semantics_Helpers.ipp` [lifter/semantics/Semantics_Helpers.ipp:7-12]().
*   **GEP**: GetElementPtr (LLVM Instruction). Tracked by `GEPTracker` [lifter/memory/GEPTracker.h:1-5]().
*   **IAT**: Import Address Table. Parsed during lifter initialization to map calls to named functions [lifter/core/LifterStages.hpp:59-65]().
*   **RVA**: Relative Virtual Address. Converted to file offsets via `linux-pe` [lifter/core/LifterStages.hpp:38-40]().
*   **VMP**: VMProtect. A target protector for which Mergen has specific lifting logic [docs/SCOPE.md:31-39]().

**Sources:** [lifter/core/LifterClass.hpp:226-235](), [lifter/core/LifterStages.hpp:1-152](), [lifter/semantics/Semantics_Helpers.ipp:1-15](), [docs/SCOPE.md:1-44]().