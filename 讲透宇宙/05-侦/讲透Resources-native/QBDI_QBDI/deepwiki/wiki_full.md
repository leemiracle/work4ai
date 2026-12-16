# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [docs/source/intro.rst](docs/source/intro.rst)
- [package/Readme.txt](package/Readme.txt)

</details>



This document provides an overview of QBDI (QuarkslaB Dynamic binary Instrumentation), a modular, cross-platform and cross-architecture DBI framework. It covers the core architecture, supported platforms, language bindings, and key capabilities of the framework.

For detailed information about specific APIs, see [C++ API](#3.1), [C API](#3.2), [Python API](#3.3), and [Frida JavaScript API](#3.4). For build instructions, see [Build System](#5).

## What is QBDI

QBDI is a dynamic binary instrumentation framework that enables runtime analysis and modification of binary programs without requiring source code access. Unlike traditional debuggers that rely on kernel mediation, QBDI injects instrumentation code directly into the target process, providing significantly better performance for automated analysis tools.

The framework uses Just-In-Time (JIT) recompilation to intercept and instrument program execution at the basic block level. This approach allows users to insert custom analysis code before, after, or around any instruction in the target program.

Sources: [README.rst:18-22](), [docs/source/intro.rst:37-44]()

## Core Architecture

### DBI Engine Components

The following diagram shows the core components of QBDI's dynamic binary instrumentation engine:

```mermaid
graph TB
    subgraph "QBDI Core Engine"
        VM["QBDI::VM<br/>Public API Interface"] 
        Engine["QBDI::Engine<br/>Core DBI Engine"]
        EBM["ExecBlockManager<br/>Code Cache Management"]
        EB["ExecBlock<br/>JIT Code Container"]
    end
    
    subgraph "LLVM Backend"
        Disasm["LLVM Disassembler"]
        CodeGen["LLVM Code Generator"] 
        InstInfo["Architecture InstInfo"]
    end
    
    subgraph "Instrumentation System"
        InstRules["Instrumentation Rules"]
        Callbacks["Callback System"]
        MemAccess["Memory Access Monitoring"]
        PatchGen["Patch Generation"]
    end
    
    VM --> Engine
    Engine --> EBM
    Engine --> InstRules
    Engine --> Disasm
    EBM --> EB
    
    Disasm --> CodeGen
    CodeGen --> PatchGen
    
    InstRules --> Callbacks
    InstRules --> MemAccess
    
    Engine --> InstInfo
```

The `QBDI::VM` class serves as the primary interface for users, providing methods for state management, instrumentation range configuration, and callback registration. The `QBDI::Engine` handles the core JIT loop, reading original program code and generating instrumented basic blocks through the `ExecBlockManager`.

Sources: [docs/source/api_cpp.rst:12-16](), [docs/source/intro.rst:55-62]()

### Execution Flow

QBDI operates by intercepting program execution and recompiling basic blocks with instrumentation:

1. **Host/Guest Separation**: The DBI engine (host) and target program (guest) share the same process but maintain separate execution contexts
2. **Basic Block Processing**: Each iteration of the JIT loop processes one basic block - a sequence of instructions ending with a branch
3. **Code Cache**: Instrumented basic blocks are stored in a code cache (`ExecBlock`) to avoid recompilation
4. **Callback Execution**: User-defined callbacks are triggered at specified instrumentation points

Sources: [docs/source/intro.rst:39-62]()

## Language Bindings Architecture

QBDI provides multiple language interfaces built on top of the core C++ implementation:

```mermaid
graph TB
    subgraph "Core Implementation"
        CoreCpp["QBDI::VM + Engine<br/>(C++ Classes)"]
    end
    
    subgraph "API Layers"
        CppAPI["C++ API<br/>QBDI::VM direct access"]
        CAPI["C API<br/>qbdi_* functions<br/>VMInstanceRef"]
        PyAPI["Python API<br/>pyqbdi.VM class"]
        JSAPI["JavaScript API<br/>VM class (Frida)"]
    end
    
    subgraph "Integration Tools"
        QBDIPreload["QBDIPreload<br/>LD_PRELOAD injection"]
        PyPreload["PyQBDIPreload<br/>Python process injection"]
        FridaInt["frida-qbdi.js<br/>Frida integration"]
    end
    
    CoreCpp --> CppAPI
    CoreCpp --> CAPI
    CoreCpp --> PyAPI
    CoreCpp --> JSAPI
    
    CAPI --> QBDIPreload
    PyAPI --> PyPreload
    JSAPI --> FridaInt
```

The C API (`qbdi_*` functions) provides a bridge between the C++ implementation and other language bindings. Each binding maintains the same core functionality while adapting to language-specific conventions.

Sources: [docs/source/api_c.rst:9-11](), [docs/source/api_pyqbdi.rst:9-11](), [docs/source/api_js.rst:9-15]()

## Platform and Architecture Support

QBDI targets multiple operating systems and CPU architectures with varying levels of maturity:

| Architecture | Operating Systems | Execution Support | Memory Access Info |
|--------------|-------------------|-------------------|-------------------|
| x86-64 | Android, Linux, macOS, Windows | Full Support | Full Support |
| x86 | Android, Linux, macOS, Windows | Full Support | Full Support |
| ARM | Android, Linux | Early Support | Early Support |
| AArch64 | Android, Linux, macOS | Early Support | Early Support |

The x86/x86-64 support is mature and production-ready, while ARM/AArch64 support is functional but may have stability issues. Each architecture has specific implementation details in the `src/` directory structure.

Sources: [README.rst:43-52](), [docs/source/architecture_support.rst:21-49]()

## Key Features

### Instrumentation Capabilities

- **Instruction-level Callbacks**: Register callbacks to execute before (`PREINST`) or after (`POSTINST`) specific instructions
- **Memory Access Monitoring**: Track read/write operations with detailed access information
- **Mnemonic-based Instrumentation**: Target specific instruction types across all occurrences  
- **Range-based Instrumentation**: Limit instrumentation to specific address ranges or modules

### Analysis Features

- **Instruction Analysis**: Detailed instruction metadata through `InstAnalysis` structures
- **Memory Access Analysis**: Complete memory operation details via `MemoryAccess` objects
- **VM Event Tracking**: Monitor basic block entry/exit, sequence boundaries, and execution transfers
- **Symbol Resolution**: Module and symbol name resolution for instrumented addresses

Sources: [docs/source/api_cpp.rst:69-196]()

## Current Limitations

QBDI has several important limitations that users must consider:

- **No Signal Handling**: Signal processing is not supported in instrumented code
- **Single-threaded**: Does not handle thread creation or multi-threaded execution
- **No C++ Exceptions**: Exception handling mechanisms are not supported
- **Shared Process Space**: Host and guest share the same process, requiring careful handling of non-reentrant code
- **Loader Restrictions**: Cannot instrument the dynamic loader itself

These limitations are by design to maintain the framework's modularity and performance characteristics. Future versions may address some of these restrictions through additional abstraction layers.

Sources: [README.rst:30-33](), [docs/source/intro.rst:66-84]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_description.rst](docs/source/api_description.rst)
- [docs/source/get_started-c.rst](docs/source/get_started-c.rst)
- [docs/source/get_started-cpp.rst](docs/source/get_started-cpp.rst)
- [docs/source/get_started.rst](docs/source/get_started.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/installation_and_integration.rst](docs/source/installation_and_integration.rst)
- [docs/source/tutorial.rst](docs/source/tutorial.rst)
- [docs/source/tutorial_ExecBrokerEvent.rst](docs/source/tutorial_ExecBrokerEvent.rst)
- [src/Engine/Engine.cpp](src/Engine/Engine.cpp)
- [src/Engine/Engine.h](src/Engine/Engine.h)
- [src/Engine/VM.cpp](src/Engine/VM.cpp)
- [src/ExecBlock/ExecBlock.cpp](src/ExecBlock/ExecBlock.cpp)
- [src/ExecBlock/ExecBlock.h](src/ExecBlock/ExecBlock.h)
- [src/ExecBlock/ExecBlockManager.cpp](src/ExecBlock/ExecBlockManager.cpp)
- [src/ExecBlock/ExecBlockManager.h](src/ExecBlock/ExecBlockManager.h)
- [test/API/VMTest.cpp](test/API/VMTest.cpp)

</details>



This document provides a high-level overview of QBDI's core architecture, focusing on the main components and their interactions during dynamic binary instrumentation. It covers the VM interface, Engine orchestration, code caching system, and instrumentation pipeline.

For details about specific instrumentation mechanisms, see [Callback System](#2.2). For memory access tracking implementation, see [Memory Access Instrumentation](#2.3). For platform-specific implementations, see [Architecture-Specific Implementation](#2.5).

## Core Components

QBDI's architecture is built around four primary components that work together to provide dynamic binary instrumentation:

### VM and Engine Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        VM["VM<br/>Public Interface<br/>src/Engine/VM.cpp"]
    end
    
    subgraph "Core Engine Layer"
        Engine["Engine<br/>Orchestration<br/>src/Engine/Engine.cpp"]
        PatchRuleAssembly["PatchRuleAssembly<br/>Patch Generation"]
        InstrRules["InstrRule[]<br/>Instrumentation Rules"]
    end
    
    subgraph "Execution Management"
        ExecBlockManager["ExecBlockManager<br/>Cache Management<br/>src/ExecBlock/ExecBlockManager.cpp"]
        ExecBroker["ExecBroker<br/>Native/Instrumented Transitions"]
    end
    
    subgraph "Code Generation"
        ExecBlock["ExecBlock<br/>JIT Container<br/>src/ExecBlock/ExecBlock.cpp"]
        LLVMCPUs["LLVMCPUs<br/>LLVM Backend"]
    end
    
    VM --> Engine
    Engine --> ExecBlockManager
    Engine --> PatchRuleAssembly
    Engine --> InstrRules
    ExecBlockManager --> ExecBroker
    ExecBlockManager --> ExecBlock
    Engine --> LLVMCPUs
    ExecBlock --> LLVMCPUs
```

**Sources:** [src/Engine/VM.cpp:155-167](), [src/Engine/Engine.cpp:51-73](), [src/ExecBlock/ExecBlockManager.cpp:50-64]()

### Execution Block Cache System

The code cache is organized as a hierarchical system managing instrumented code:

```mermaid
graph TB
    subgraph "ExecBlockManager"
        EBM["ExecBlockManager<br/>regions: vector&lt;ExecRegion&gt;"]
        RegionSearch["searchRegion()<br/>findRegion()"]
    end
    
    subgraph "ExecRegion Structure"
        ER["ExecRegion<br/>covered: Range&lt;rword&gt;<br/>blocks: vector&lt;ExecBlock&gt;"]
        SeqCache["sequenceCache<br/>map&lt;rword, SeqLoc&gt;"]
        InstCache["instCache<br/>map&lt;rword, InstLoc&gt;"]
    end
    
    subgraph "ExecBlock Structure"
        EB["ExecBlock<br/>codeBlock: MemoryBlock<br/>dataBlock: MemoryBlock"]
        InstMetadata["instMetadata: vector&lt;InstMetadata&gt;"]
        InstRegistry["instRegistry: vector&lt;InstInfo&gt;"]
        SeqRegistry["seqRegistry: vector&lt;SeqInfo&gt;"]
    end
    
    EBM --> ER
    EBM --> RegionSearch
    ER --> SeqCache
    ER --> InstCache
    ER --> EB
    EB --> InstMetadata
    EB --> InstRegistry
    EB --> SeqRegistry
```

**Sources:** [src/ExecBlock/ExecBlockManager.h:55-73](), [src/ExecBlock/ExecBlock.h:59-76](), [src/ExecBlock/ExecBlock.h:118-121]()

## Instrumentation Pipeline

The core instrumentation process follows a well-defined pipeline from original code to instrumented execution:

### Code Processing Flow

```mermaid
graph LR
    subgraph "Input Processing"
        OC["Original Code<br/>rword address"]
        Disasm["LLVM Disassembler<br/>llvmcpu.getInstruction()"]
    end
    
    subgraph "Patch Generation"
        PRA["PatchRuleAssembly<br/>generate()"]
        Patch["Patch<br/>metadata + RelocatableInst[]"]
    end
    
    subgraph "Instrumentation"
        IR["InstrRule::tryInstrument()"]
        InstPatch["Instrumented Patch"]
    end
    
    subgraph "JIT Compilation"
        EB["ExecBlock<br/>writeSequence()"]
        JITCode["JIT Code<br/>codeBlock memory"]
    end
    
    OC --> Disasm
    Disasm --> PRA
    PRA --> Patch
    Patch --> IR
    IR --> InstPatch
    InstPatch --> EB
    EB --> JITCode
```

**Sources:** [src/Engine/Engine.cpp:250-322](), [src/Engine/Engine.cpp:324-345](), [src/ExecBlock/ExecBlock.cpp:343-481]()

### Main Execution Loop

The Engine orchestrates execution through a sophisticated loop that handles both instrumented and native code:

```mermaid
graph TB
    subgraph "Engine::run() Flow"
        Start["run(start, stop)"]
        CheckInst["execBroker->isInstrumented()"]
        
        subgraph "Native Execution Path"
            Transfer["execBroker->transferExecution()"]
            TransferCB["signalEvent(EXEC_TRANSFER_*)"]
        end
        
        subgraph "Instrumented Execution Path"
            GetBlock["blockManager->getProgrammedExecBlock()"]
            CacheMiss["handleNewBasicBlock()"]
            Execute["curExecBlock->execute()"]
            VMEvents["signalEvent(SEQUENCE_*, BASIC_BLOCK_*)"]
        end
        
        Continue["PC = QBDI_GPR_GET(REG_PC)"]
        Stop["PC == stop?"]
    end
    
    Start --> CheckInst
    CheckInst -->|false| Transfer
    CheckInst -->|true| GetBlock
    Transfer --> TransferCB
    TransferCB --> Continue
    GetBlock -->|null| CacheMiss
    GetBlock -->|found| Execute
    CacheMiss --> Execute
    Execute --> VMEvents
    VMEvents --> Continue
    Continue --> Stop
    Stop -->|false| CheckInst
    Stop -->|true| Start
```

**Sources:** [src/Engine/Engine.cpp:379-552](), [src/Engine/Engine.cpp:347-356]()

## Memory Management

QBDI uses a sophisticated memory management system for both code and data:

### ExecBlock Memory Layout

```mermaid
graph TB
    subgraph "ExecBlock Memory Structure"
        subgraph "Code Block (Page 1)"
            Prologue["Prologue<br/>ExecBlock entry point"]
            JITCode["JIT Instrumented Code<br/>Sequences of patches"]
            Epilogue["Epilogue<br/>ExecBlock exit point"]
        end
        
        subgraph "Data Block (Page 2)"
            Context["Context<br/>GPRState + FPRState + HostState"]
            Shadows["Shadow Values<br/>rword shadows[]"]
            Metadata["Runtime Metadata"]
        end
    end
    
    subgraph "Management"
        MemProt["Memory Protection<br/>RW ↔ RX transitions"]
        Allocation["Memory Allocation<br/>2 × pageSize aligned"]
    end
    
    Prologue --> JITCode
    JITCode --> Epilogue
    Context --> Shadows
    Shadows --> Metadata
    MemProt --> Code
    MemProt --> Data
    Allocation --> Code
    Allocation --> Data
```

**Sources:** [src/ExecBlock/ExecBlock.cpp:57-130](), [src/ExecBlock/ExecBlock.cpp:289-304](), [src/ExecBlock/ExecBlock.h:108-117]()

## Key Interfaces

### Engine to ExecBlockManager Interface

The Engine communicates with the ExecBlockManager through several key methods:

| Method | Purpose | Return |
|--------|---------|---------|
| `getProgrammedExecBlock()` | Retrieve cached block for execution | `ExecBlock*` or `nullptr` |
| `preWriteBasicBlock()` | Reserve cache space and detect cached instructions | `size_t` (uncached instruction count) |
| `writeBasicBlock()` | Write instrumented sequence to cache | `void` |
| `clearCache()` | Invalidate cached blocks in range | `void` |

**Sources:** [src/ExecBlock/ExecBlockManager.cpp:114-173](), [src/ExecBlock/ExecBlockManager.cpp:199-220](), [src/ExecBlock/ExecBlockManager.cpp:222-324]()

### VM to Engine Interface

The VM class provides the public API while delegating core functionality to the Engine:

| VM Method | Engine Method | Purpose |
|-----------|---------------|---------|
| `run()` | `run()` | Execute instrumented code |
| `addCodeCB()` | `addInstrRule()` | Register instruction callback |
| `addVMEventCB()` | `addVMEventCB()` | Register VM event callback |
| `getInstAnalysis()` | `getInstAnalysis()` | Get instruction analysis |

**Sources:** [src/Engine/VM.cpp:425-431](), [src/Engine/VM.cpp:554-572](), [src/Engine/VM.cpp:587-593]()

## State Management

QBDI maintains execution state through multiple interconnected structures:

### State Structures

```mermaid
graph LR
    subgraph "Register State"
        GPRState["GPRState<br/>General Purpose Registers"]
        FPRState["FPRState<br/>Floating Point Registers"]
    end
    
    subgraph "Execution Context"
        Context["Context<br/>gprState + fprState + hostState"]
        HostState["HostState<br/>selector + callback + data + origin"]
    end
    
    subgraph "Analysis Cache"
        InstAnalysis["InstAnalysis<br/>address + disassembly + operands"]
        InstMetadata["InstMetadata<br/>inst + cpuMode + analysis"]
    end
    
    GPRState --> Context
    FPRState --> Context
    Context --> HostState
    InstMetadata --> InstAnalysis
```

**Sources:** [src/ExecBlock/Context.h](), [src/ExecBlock/ExecBlock.h:118-119](), [src/Patch/InstMetadata.h]()

This architecture enables QBDI to efficiently instrument binary code while maintaining performance through aggressive caching and optimized execution paths. The modular design allows for easy extension and platform-specific customization while providing a consistent API across all supported architectures.

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [cmake/QBDIConfig.cmake](cmake/QBDIConfig.cmake)
- [docker/archlinux/PKGBUILD.X86](docker/archlinux/PKGBUILD.X86)
- [docker/archlinux/PKGBUILD.X86_64](docker/archlinux/PKGBUILD.X86_64)
- [docker/common.sh](docker/common.sh)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [package/Readme.txt](package/Readme.txt)
- [setup.cfg](setup.cfg)

</details>



This document describes QBDI's cross-platform capabilities, including supported operating systems, CPU architectures, and the mechanisms used to detect and configure builds for different platforms. For information about architecture-specific instruction support and limitations, see Architecture Support documentation.

## Supported Platforms and Architectures

QBDI provides dynamic binary instrumentation across multiple operating systems and CPU architectures, with varying levels of maturity and feature completeness.

### Platform Support Matrix

```mermaid
graph TB
    subgraph "Operating Systems"
        Linux["Linux"]
        macOS["macOS"]
        Windows["Windows"]
        Android["Android"]
        iOS["iOS"]
    end
    
    subgraph "CPU Architectures"
        X86["x86 (32-bit)"]
        X86_64["x86_64 (64-bit)"]
        ARM["ARM (32-bit)"]
        AARCH64["AArch64 (64-bit)"]
    end
    
    subgraph "Support Levels"
        Mature["🟢 Mature Support"]
        Early["🟡 Early Support"]
        Limited["🔴 Limited Support"]
    end
    
    Linux --> X86
    Linux --> X86_64
    Linux --> ARM
    Linux --> AARCH64
    
    macOS --> X86
    macOS --> X86_64
    macOS --> AARCH64
    
    Windows --> X86
    Windows --> X86_64
    
    Android --> X86
    Android --> X86_64
    Android --> ARM
    Android --> AARCH64
    
    iOS --> ARM
    iOS --> AARCH64
    
    X86 --> Mature
    X86_64 --> Mature
    ARM --> Early
    AARCH64 --> Early
```

Sources: [README.rst:43-50](), [README-pypi.rst:42-51](), [cmake/QBDIConfig.cmake:66-68]()

### Current Support Status

| Architecture | Operating Systems | Execution Support | Memory Access Support | Notes |
|--------------|-------------------|-------------------|----------------------|-------|
| **x86-64** | Linux, macOS, Windows, Android | ✅ Full | ✅ Full | Stable and mature |
| **x86** | Linux, macOS, Windows, Android | ✅ Full | ✅ Full | Stable and mature |
| **ARM** | Linux, Android | ⚠️ Early | ⚠️ Early | Young support, may be unstable |
| **AArch64** | Linux, macOS, Android, iOS | ⚠️ Early | ⚠️ Early | Young support, may be unstable |

Sources: [README.rst:43-52](), [docs/source/changelog.rst:30-31](), [package/Readme.txt:5-6]()

## Platform Detection and Configuration

The build system uses CMake-based platform detection to configure QBDI for different target environments.

### Platform Configuration Flow

```mermaid
flowchart TD
    Start["Build Configuration Start"] --> CheckPlatform["Check QBDI_PLATFORM"]
    CheckPlatform --> ValidatePlatform{"Platform Valid?"}
    ValidatePlatform -->|No| Error["FATAL_ERROR: Unsupported platform"]
    ValidatePlatform -->|Yes| CheckArch["Check QBDI_ARCH"]
    
    CheckArch --> ValidateArch{"Architecture Valid?"}
    ValidateArch -->|No| ArchError["FATAL_ERROR: Unsupported architecture"]
    ValidateArch -->|Yes| ValidateCombo{"Platform + Arch Valid?"}
    
    ValidateCombo -->|No| ComboError["FATAL_ERROR: Invalid combination"]
    ValidateCombo -->|Yes| SetFlags["Set Platform Flags"]
    
    SetFlags --> SetArchFlags["Set Architecture Flags"]
    SetArchFlags --> ConfigureBuild["Configure Build System"]
    
    subgraph "Platform Detection"
        SetFlags --> WindowsFlag["QBDI_PLATFORM_WINDOWS"]
        SetFlags --> LinuxFlag["QBDI_PLATFORM_LINUX"]
        SetFlags --> AndroidFlag["QBDI_PLATFORM_ANDROID"]
        SetFlags --> OSXFlag["QBDI_PLATFORM_OSX"]
        SetFlags --> IOSFlag["QBDI_PLATFORM_IOS"]
    end
    
    subgraph "Architecture Detection"
        SetArchFlags --> X86Flag["QBDI_ARCH_X86"]
        SetArchFlags --> X86_64Flag["QBDI_ARCH_X86_64"]
        SetArchFlags --> ARMFlag["QBDI_ARCH_ARM"]
        SetArchFlags --> AARCH64Flag["QBDI_ARCH_AARCH64"]
    end
```

Sources: [cmake/QBDIConfig.cmake:84-137](), [cmake/QBDIConfig.cmake:139-159]()

### Platform-Specific Constraints

The build system enforces platform-architecture compatibility rules:

- **Windows**: Only supports `X86` and `X86_64` architectures
- **macOS**: Supports `X86`, `X86_64`, and `AARCH64` architectures  
- **iOS**: Only supports `ARM` and `AARCH64` architectures
- **Linux/Android**: Support all architectures (`X86`, `X86_64`, `ARM`, `AARCH64`)

Sources: [cmake/QBDIConfig.cmake:139-159]()

## Architecture-Specific Components

QBDI's architecture support is implemented through a modular system that handles platform-specific details.

### Architecture Abstraction Layer

```mermaid
graph TB
    subgraph "QBDI Core"
        VM["QBDI::VM"]
        Engine["QBDI::Engine"]
    end
    
    subgraph "Architecture Layer"
        X86Impl["X86 Implementation"]
        X86_64Impl["X86_64 Implementation"]
        ARMImpl["ARM Implementation"]
        AARCH64Impl["AArch64 Implementation"]
    end
    
    subgraph "Platform-Specific State"
        X86State["X86/State.h<br/>GPRState, FPRState"]
        X86_64State["X86_64/State.h<br/>GPRState, FPRState"]
        ARMState["ARM/State.h<br/>GPRState, FPRState"]
        AARCH64State["AARCH64/State.h<br/>GPRState, FPRState"]
    end
    
    subgraph "LLVM Backend"
        X86LLVM["X86 LLVM Target"]
        ARMLLVM["ARM LLVM Target"]
        AARCH64LLVM["AArch64 LLVM Target"]
    end
    
    VM --> Engine
    Engine --> X86Impl
    Engine --> X86_64Impl
    Engine --> ARMImpl
    Engine --> AARCH64Impl
    
    X86Impl --> X86State
    X86_64Impl --> X86_64State
    ARMImpl --> ARMState
    AARCH64Impl --> AARCH64State
    
    X86Impl --> X86LLVM
    X86_64Impl --> X86LLVM
    ARMImpl --> ARMLLVM
    AARCH64Impl --> AARCH64LLVM
```

Sources: [docs/source/api_cpp.rst:216-274](), [cmake/QBDIConfig.cmake:115-131]()

### Register State Definitions

Each architecture defines its own register context structures:

- **X86**: 32-bit GPR and FPR states in `include/QBDI/arch/X86/State.h`
- **X86_64**: 64-bit GPR and FPR states in `include/QBDI/arch/X86_64/State.h`  
- **ARM**: 32-bit ARM GPR and FPR states in `include/QBDI/arch/ARM/State.h`
- **AArch64**: 64-bit ARM GPR and FPR states in `include/QBDI/arch/AARCH64/State.h`

The `rword` type automatically adjusts to the architecture's register width:
- 32-bit for X86 and ARM (`uint32_t`)
- 64-bit for X86_64 and AArch64 (`uint64_t`)

Sources: [docs/source/api_cpp.rst:205-274](), [docs/source/api_c.rst:237-306]()

## Language Binding Support

QBDI's cross-platform support extends across all language bindings with platform-specific considerations.

### Multi-Language Platform Matrix

```mermaid
graph TB
    subgraph "Core QBDI (C++)"
        CoreLib["libQBDI<br/>Native Implementation"]
    end
    
    subgraph "Language Bindings"
        CAPI["C API<br/>qbdi_* functions"]
        PyAPI["Python API<br/>PyQBDI"]
        JSAPI["JavaScript API<br/>frida-qbdi.js"]
    end
    
    subgraph "Integration Tools"
        QBDIPreload["QBDIPreload<br/>LD_PRELOAD injection"]
        PyPreload["PyQBDIPreload<br/>Python injection"]
        FridaInt["Frida Integration"]
    end
    
    subgraph "Target Platforms"
        LinuxPlat["Linux (all arches)"]
        macOSPlat["macOS (x86/x64/arm64)"]
        WindowsPlat["Windows (x86/x64)"]
        AndroidPlat["Android (all arches)"]
        iOSPlat["iOS (ARM/AArch64)"]
    end
    
    CoreLib --> CAPI
    CoreLib --> PyAPI
    CoreLib --> JSAPI
    
    CAPI --> QBDIPreload
    PyAPI --> PyPreload
    JSAPI --> FridaInt
    
    QBDIPreload --> LinuxPlat
    QBDIPreload --> macOSPlat
    PyPreload --> LinuxPlat
    PyPreload --> macOSPlat
    PyPreload --> WindowsPlat
    FridaInt --> LinuxPlat
    FridaInt --> macOSPlat
    FridaInt --> WindowsPlat
    FridaInt --> AndroidPlat
    FridaInt --> iOSPlat
```

Sources: [docs/source/api_cpp.rst:9](), [docs/source/api_c.rst:11](), [docs/source/api_pyqbdi.rst:11]()

### Python Binding Constraints

PyQBDI has specific platform requirements:

- **Architecture Matching**: 32-bit Python required for X86 targets, 64-bit Python for X86_64 targets
- **Single VM Limitation**: Only one `VM` instance supported per process
- **Runtime Isolation**: Cannot instrument Python processes due to runtime conflicts

Sources: [docs/source/api_pyqbdi.rst:13-18](), [README.rst:223]()

## Build System Integration

QBDI uses a CMake-based build system with platform-specific configuration scripts and Docker-based packaging.

### Platform Configuration Scripts

Each supported platform has dedicated configuration scripts:

- **Linux**: `cmake/config/config-linux-X86_64.sh`, `cmake/config/config-linux-X86.sh`
- **macOS**: `cmake/config/config-macOS-X86_64.sh`
- **Windows**: `cmake/config/config-win-X86_64.py`
- **Android**: `cmake/config/config-android-*.sh` (requires NDK/SDK)

Sources: [README.rst:131-210]()

### Docker Packaging Infrastructure

QBDI provides Docker-based packaging for consistent cross-platform builds:

```mermaid
graph LR
    subgraph "Build Environments"
        DebianEnv["debian:bookworm"]
        UbuntuEnv["ubuntu:24.04"]
        ArchEnv["archlinux"]
    end
    
    subgraph "Package Types"
        DebPkg[".deb packages"]
        PkgTar[".pkg.tar.zst"]
        MSIPkg[".msi/.exe"]
        PKGPkg[".pkg"]
    end
    
    subgraph "Docker Registry"
        DockerHub["qbdi/qbdi images"]
    end
    
    DebianEnv --> DebPkg
    UbuntuEnv --> DebPkg
    ArchEnv --> PkgTar
    
    DebPkg --> DockerHub
    PkgTar --> DockerHub
    MSIPkg --> DockerHub
    PKGPkg --> DockerHub
```

Sources: [docker/common.sh:2-8](), [docker/archlinux/PKGBUILD.X86_64:4-5](), [docker/archlinux/PKGBUILD.X86:4-5]()

## Platform Evolution and Version History

QBDI's cross-platform support has evolved significantly over time:

### Key Platform Milestones

- **v0.7.0**: Added x86 architecture support and Android platforms (android-X86, android-X86_64)
- **v0.8.0**: Dropped early ARM support due to lack of testing
- **v0.10.0**: Re-introduced ARMv7 and AArch64 architecture support with CI integration
- **v0.11.0**: Updated to LLVM 17, improved ARM instrumentation

Sources: [docs/source/changelog.rst:216-217](), [docs/source/changelog.rst:129](), [docs/source/changelog.rst:30-31](), [docs/source/changelog.rst:20]()

### Current Development Status

- **Stable**: x86 and x86_64 on Linux, macOS, Windows, Android
- **Early Support**: ARM and AArch64 on Linux, Android, macOS (AArch64), iOS
- **Active Development**: Continuous improvement of ARM/AArch64 support

Sources: [README.rst:52](), [docs/source/changelog.rst:30-31]()

## Limitations and Known Issues

### Platform-Specific Limitations

- **Windows**: ARM/AArch64 architectures not supported
- **iOS**: Limited to ARM and AArch64 architectures only
- **ARM/AArch64**: Newer support with potential stability issues
- **All Platforms**: No support for signals, multithreading, or C++ exceptions

Sources: [cmake/QBDIConfig.cmake:139-159](), [README.rst:30-33](), [package/Readme.txt:5-6]()

### Architecture-Specific Constraints

Each architecture has specific feature limitations and unsupported instruction sets detailed in the Architecture Support documentation. Cross-compilation requirements and toolchain dependencies vary by target platform.

Sources: [docs/source/architecture_support.rst:27-33](), [README.rst:194-210]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Engine/Engine.cpp](src/Engine/Engine.cpp)
- [src/Engine/Engine.h](src/Engine/Engine.h)
- [src/Engine/VM.cpp](src/Engine/VM.cpp)
- [src/ExecBlock/ExecBlock.cpp](src/ExecBlock/ExecBlock.cpp)
- [src/ExecBlock/ExecBlock.h](src/ExecBlock/ExecBlock.h)
- [src/ExecBlock/ExecBlockManager.cpp](src/ExecBlock/ExecBlockManager.cpp)
- [src/ExecBlock/ExecBlockManager.h](src/ExecBlock/ExecBlockManager.h)
- [test/API/VMTest.cpp](test/API/VMTest.cpp)

</details>



The Core Engine is the heart of QBDI's dynamic binary instrumentation framework. It orchestrates the entire DBI process from disassembly and patching to JIT compilation and execution of instrumented code. This system transforms native machine code into instrumented sequences that can be monitored and modified at runtime.

The Core Engine is responsible for managing the execution lifecycle, code caching, instrumentation rules, and callback systems. For information about the public API that wraps this engine, see [API Reference](#3). For details about specific instrumentation capabilities, see [Memory Access Instrumentation](#2.3) and [Instruction Analysis](#2.4).

## Architecture Overview

The Core Engine follows a layered architecture where the `Engine` class serves as the central coordinator, managing code translation through the `ExecBlockManager` and executing instrumented code via `ExecBlock` instances.

### Core Engine Components

```mermaid
graph TB
    subgraph "Public Interface"
        VM["VM<br/>Public API"]
    end
    
    subgraph "Core Engine"
        Engine["Engine<br/>Central Orchestrator"]
        EBM["ExecBlockManager<br/>Code Cache Manager"]
        EB["ExecBlock<br/>JIT Code Container"]
        Broker["ExecBroker<br/>Execution Transfer"]
    end
    
    subgraph "LLVM Integration"
        LLVMCPUs["LLVMCPUs<br/>Multi-arch Support"]
        PatchRules["PatchRuleAssembly<br/>Instruction Patching"]
    end
    
    subgraph "State Management"
        GPRState["GPRState<br/>General Purpose Registers"]
        FPRState["FPRState<br/>Floating Point Registers"]
        Context["Context<br/>Execution Context"]
    end
    
    VM --> Engine
    Engine --> EBM
    Engine --> Broker
    Engine --> LLVMCPUs
    Engine --> PatchRules
    Engine --> GPRState
    Engine --> FPRState
    EBM --> EB
    EB --> Context
    
    style Engine fill:#e1f5fe
    style EBM fill:#fff3e0
    style EB fill:#e8f5e8
```

**Sources:** [src/Engine/Engine.h:52-85](), [src/Engine/VM.cpp:155-167](), [src/ExecBlock/ExecBlockManager.h:75-91](), [src/ExecBlock/ExecBlock.h:101-127]()

## Execution Flow

The Core Engine implements a sophisticated execution model that alternates between native execution and instrumented execution based on configured address ranges.

### Basic Block Execution Lifecycle

```mermaid
graph TD
    Start["run(start, stop)"]
    CheckRange{"isInstrumented(pc)?"}
    
    subgraph "DBI Execution Path"
        CheckCache{"ExecBlock in cache?"}
        PatchBB["patch(pc)<br/>Disassemble & Create Patches"]
        Instrument["instrument()<br/>Apply InstrRules"]
        WriteEB["writeBasicBlock()<br/>JIT to ExecBlock"]
        Execute["ExecBlock.execute()<br/>Run Instrumented Code"]
    end
    
    subgraph "Native Execution Path"
        Transfer["execBroker.transferExecution()<br/>Run Native Code"]
    end
    
    GetPC["Get next PC from GPRState"]
    CheckStop{"PC == stop?"}
    
    Start --> CheckRange
    CheckRange -->|Yes| CheckCache
    CheckRange -->|No| Transfer
    
    CheckCache -->|Hit| Execute
    CheckCache -->|Miss| PatchBB
    PatchBB --> Instrument
    Instrument --> WriteEB
    WriteEB --> Execute
    
    Execute --> GetPC
    Transfer --> GetPC
    GetPC --> CheckStop
    CheckStop -->|No| CheckRange
    CheckStop -->|Yes| End["Return"]
    
    style PatchBB fill:#e8f5e8
    style Instrument fill:#fff3e0
    style Execute fill:#e1f5fe
```

**Sources:** [src/Engine/Engine.cpp:379-552](), [src/Engine/Engine.cpp:250-322](), [src/Engine/Engine.cpp:324-356]()

## Key Components

### Engine Class

The `Engine` class is the central orchestrator that coordinates all DBI operations. It maintains the execution state and manages the interaction between different subsystems.

**Primary Responsibilities:**
- **Execution Control**: Implements the main execution loop in `run()`
- **State Management**: Maintains current GPR/FPR state and execution context
- **Instrumentation**: Manages `InstrRule` instances and applies them during patching
- **Event Handling**: Processes VM events and triggers callbacks

**Key Members:**
- `llvmCPUs`: Multi-architecture LLVM backend support
- `blockManager`: Manages the cache of compiled `ExecBlock` instances
- `execBroker`: Handles transitions between instrumented and native code
- `instrRules`: Vector of instrumentation rules applied to patches
- `vmCallbacks`: VM-level event callbacks

**Sources:** [src/Engine/Engine.h:52-85](), [src/Engine/Engine.cpp:51-73]()

### ExecBlockManager

The `ExecBlockManager` implements a sophisticated caching system for compiled basic blocks, organized into memory regions for efficient lookup and management.

**Cache Architecture:**
- **Regions**: Contiguous address ranges that contain multiple `ExecBlock` instances
- **Sequence Cache**: Maps addresses to specific execution sequences within blocks
- **Instruction Cache**: Maps individual instruction addresses to their locations

```mermaid
graph TB
    subgraph "ExecBlockManager Cache Structure"
        EBM["ExecBlockManager"]
        
        subgraph "Region 1"
            R1["ExecRegion<br/>Range: [0x1000-0x2000]<br/>sequenceCache<br/>instCache"]
            EB1["ExecBlock 1"]
            EB2["ExecBlock 2"]
        end
        
        subgraph "Region 2"
            R2["ExecRegion<br/>Range: [0x3000-0x4000]<br/>sequenceCache<br/>instCache"]
            EB3["ExecBlock 3"]
        end
        
        EBM --> R1
        EBM --> R2
        R1 --> EB1
        R1 --> EB2
        R2 --> EB3
    end
    
    subgraph "Lookup Process"
        Addr["Address 0x1500"]
        SearchRegion["searchRegion()"]
        CheckCache["sequenceCache.find()"]
        GetBlock["Return ExecBlock"]
    end
    
    Addr --> SearchRegion
    SearchRegion --> CheckCache  
    CheckCache --> GetBlock
```

**Sources:** [src/ExecBlock/ExecBlockManager.h:55-73](), [src/ExecBlock/ExecBlockManager.cpp:114-173]()

### ExecBlock

An `ExecBlock` represents a JIT-compiled basic block with associated instrumentation. It manages both code and data in separate memory pages for security and performance.

**Memory Layout:**
- **Code Block**: RWX memory containing JIT-compiled instrumented instructions
- **Data Block**: RW memory containing execution context and shadow storage
- **Sequences**: Multiple execution sequences can exist within a single block

**Key Features:**
- **Memory Protection**: Alternates between RW (during compilation) and RX (during execution)
- **Shadow Storage**: Runtime data storage for instrumentation
- **Context Management**: Maintains CPU state during execution
- **Callback Integration**: Handles instruction-level callback invocation

**Sources:** [src/ExecBlock/ExecBlock.h:101-127](), [src/ExecBlock/ExecBlock.cpp:57-130]()

## Code Structure Mapping

The following table maps the core engine concepts to their primary implementation files:

| Component | Header File | Implementation | Key Classes |
|-----------|-------------|----------------|-------------|
| Main Engine | `src/Engine/Engine.h` | `src/Engine/Engine.cpp` | `Engine` |
| Code Cache | `src/ExecBlock/ExecBlockManager.h` | `src/ExecBlock/ExecBlockManager.cpp` | `ExecBlockManager`, `ExecRegion` |
| JIT Blocks | `src/ExecBlock/ExecBlock.h` | `src/ExecBlock/ExecBlock.cpp` | `ExecBlock` |
| Public API | `QBDI/VM.h` | `src/Engine/VM.cpp` | `VM` |

## Integration Points

The Core Engine integrates with several other QBDI subsystems:

- **Patch System**: Uses `PatchRuleAssembly` to generate instrumentation patches
- **LLVM Backend**: Leverages `LLVMCPUs` for disassembly and code generation  
- **Memory Management**: Interfaces with OS memory management for executable pages
- **Callback System**: Provides hooks for instruction and VM-level events

**Sources:** [src/Engine/Engine.cpp:51-73](), [src/ExecBlock/ExecBlockManager.cpp:50-64](), [src/ExecBlock/ExecBlock.cpp:57-130]()

---

# Page: Engine and ExecBlockManager

# Engine and ExecBlockManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Engine/Engine.cpp](src/Engine/Engine.cpp)
- [src/Engine/Engine.h](src/Engine/Engine.h)
- [src/Engine/VM.cpp](src/Engine/VM.cpp)
- [src/ExecBlock/ExecBlock.cpp](src/ExecBlock/ExecBlock.cpp)
- [src/ExecBlock/ExecBlock.h](src/ExecBlock/ExecBlock.h)
- [src/ExecBlock/ExecBlockManager.cpp](src/ExecBlock/ExecBlockManager.cpp)
- [src/ExecBlock/ExecBlockManager.h](src/ExecBlock/ExecBlockManager.h)
- [test/API/VMTest.cpp](test/API/VMTest.cpp)

</details>



This page documents the core components of QBDI's dynamic binary instrumentation engine: the `Engine` class and the `ExecBlockManager` class. These components work together to manage the execution of instrumented code, handle code patching, and maintain the code cache system.

## Purpose

The `Engine` class serves as the central orchestrator of QBDI's instrumentation process. It manages instrumented memory ranges through the `execBroker`, handles disassembly via `llvmCPUs`, applies `instrRules` for code patching, and controls execution flow. The `ExecBlockManager` class provides an efficient code caching system that organizes instrumented code into `ExecRegion` containers holding `ExecBlock` instances.

For information about instrumentation rules, see page 2.2. For memory access tracking, see page 2.3.

## Engine Architecture

Engine Class Structure

```mermaid
classDiagram
    class Engine {
        -VMInstanceRef vminstance
        -unique_ptr~LLVMCPUs~ llvmCPUs
        -unique_ptr~ExecBlockManager~ blockManager
        -ExecBroker* execBroker
        -unique_ptr~PatchRuleAssembly~ patchRuleAssembly
        -vector~pair~uint32_t,unique_ptr~InstrRule~~~ instrRules
        -vector~pair~uint32_t,CallbackRegistration~~ vmCallbacks
        -unique_ptr~GPRState~ gprState
        -unique_ptr~FPRState~ fprState
        -GPRState* curGPRState
        -FPRState* curFPRState
        -ExecBlock* curExecBlock
        -CPUMode curCPUMode
        +run(rword start, rword stop)
        +patch(rword start)
        +instrument(vector~Patch~ basicBlock, size_t patchEnd)
        +addInstrRule(unique_ptr~InstrRule~ rule)
        +addVMEventCB(VMEvent mask, VMCallback cbk, void* data)
        +clearCache(rword start, rword end)
        +handleNewBasicBlock(rword pc)
        +precacheBasicBlock(rword pc)
    }

    class PatchRuleAssembly {
        +generate(MCInst inst, rword address, uint32_t instSize, LLVMCPU llvmcpu, vector~Patch~ basicBlock)
        +earlyEnd(LLVMCPU llvmcpu, vector~Patch~ basicBlock)
    }

    class InstrRule {
        +tryInstrument(Patch patch, LLVMCPU llvmcpu)
        +changeVMInstanceRef(VMInstanceRef vminstance)
        +affectedRange()
        +getPriority()
    }

    class ExecBroker {
        +isInstrumented(rword address)
        +canTransferExecution(GPRState* gprState)
        +transferExecution(rword currentPC, GPRState* gprState, FPRState* fprState)
        +addInstrumentedRange(Range~rword~ range)
        +getInstrumentedRange()
    }

    Engine --> PatchRuleAssembly : "uses"
    Engine --> InstrRule : "applies"
    Engine --> ExecBlockManager : "manages"
    Engine --> ExecBroker : "executes through"
```

Sources: [src/Engine/Engine.h:52-337](), [src/Engine/Engine.cpp:51-733]()

### Core Responsibilities

1. **Code Analysis and Patching**: The `Engine::patch()` method disassembles machine code using `llvmCPUs->getCPU()` and creates `Patch` objects via `patchRuleAssembly->generate()`.

2. **Instrumentation Management**: The `instrRules` vector stores `InstrRule` objects that are applied through `InstrRule::tryInstrument()` during `Engine::instrument()`.

3. **Execution Control**: The `Engine::run()` method executes instrumented code through `ExecBlock::execute()` and handles `VMAction` responses from callbacks.

4. **Range and Module Management**: The `execBroker` tracks instrumented ranges via methods like `addInstrumentedRange()` and `isInstrumented()`.

5. **State Management**: The `curGPRState` and `curFPRState` pointers manage processor state during execution, switching between local `gprState`/`fprState` and `ExecBlock` context states.

Sources: [src/Engine/Engine.cpp:250-322](), [src/Engine/Engine.cpp:324-345](), [src/Engine/Engine.cpp:379-552]()

## ExecBlockManager

ExecBlockManager Class Hierarchy

```mermaid
classDiagram
    class ExecBlockManager {
        -unique_ptr~ExecBroker~ execBroker
        -vector~ExecRegion~ regions
        -map~rword,ExecBlock*~ codeBlockMap
        -MovableDoubleLinkedList~ExecRegion~ regionsReduceList
        -rword total_translated_size
        -rword total_translation_size
        -bool needFlush
        -VMInstanceRef vminstance
        -LLVMCPUs llvmCPUs
        -uint32_t epilogueSize
        +getProgrammedExecBlock(rword address, CPUMode cpumode, SeqLoc* programmedSeqLock)
        +getExecBlock(rword address, CPUMode cpumode)
        +preWriteBasicBlock(vector~Patch~ basicBlock)
        +writeBasicBlock(vector~Patch~ basicBlock, size_t patchEnd)
        +searchRegion(rword address)
        +findRegion(Range~rword~ codeRange)
        +clearCache(Range~rword~ range)
        +flushCommit()
        +reduceCacheTo(uint32_t nb)
    }

    class ExecRegion {
        +Range~rword~ covered
        +unsigned translated
        +unsigned available
        +vector~unique_ptr~ExecBlock~~ blocks
        +map~rword,SeqLoc~ sequenceCache
        +map~rword,InstLoc~ instCache
        +bool toFlush
        +vector~unique_ptr~InstCbLambda~~ userInstCB
    }

    class ExecBlock {
        -VMInstanceRef vminstance
        -MemoryBlock codeBlock
        -MemoryBlock dataBlock
        -unsigned codeBlockPosition
        -unsigned codeBlockMaxSize
        -LLVMCPUs llvmCPUs
        -Context* context
        -rword* shadows
        -vector~InstMetadata~ instMetadata
        -vector~InstInfo~ instRegistry
        -vector~SeqInfo~ seqRegistry
        +VMAction execute()
        +SeqWriteResult writeSequence(vector~Patch~::const_iterator seqStart, vector~Patch~::const_iterator seqEnd)
        +uint16_t splitSequence(uint16_t instID)
        +uint16_t getInstID(rword address, CPUMode cpuMode)
        +getInstAnalysis(uint16_t instID, AnalysisType type)
    }

    class SeqLoc {
        +uint16_t blockIdx
        +uint16_t seqID
        +rword bbEnd
        +rword seqStart
        +rword seqEnd
    }

    class InstLoc {
        +uint16_t blockIdx
        +uint16_t instID
    }

    ExecBlockManager "1" --> "many" ExecRegion : "regions"
    ExecRegion "1" --> "many" ExecBlock : "blocks"
    ExecBlockManager --> SeqLoc : "uses"
    ExecBlockManager --> InstLoc : "uses"
```

Sources: [src/ExecBlock/ExecBlockManager.h:75-147](), [src/ExecBlock/ExecBlockManager.cpp:50-599]()

### Cache Structure

The `ExecBlockManager` organizes cached code into a three-level hierarchical structure:

1. **ExecRegion**: Address ranges (`Range<rword> covered`) containing related code with `sequenceCache` and `instCache` maps for fast lookup.
2. **ExecBlock**: Memory blocks containing instrumented code, each with `codeBlock` and `dataBlock` memory sections.
3. **Sequences**: Series of instructions within an `ExecBlock`, tracked by `SeqInfo` and accessible via `SeqLoc`.

| Structure | Key Method | Purpose |
|-----------|------------|---------|
| `ExecRegion` | `searchRegion()` | Binary search for address ranges |
| `ExecBlock` | `writeSequence()` | Store instrumented instruction sequences |
| `SeqLoc` | `getProgrammedExecBlock()` | Fast sequence lookup and execution |

Sources: [src/ExecBlock/ExecBlockManager.cpp:114-173](), [src/ExecBlock/ExecBlockManager.cpp:222-324](), [src/ExecBlock/ExecBlockManager.cpp:326-349]()

## ExecBlock Design

ExecBlock Memory Layout

```mermaid
graph TB
    subgraph "ExecBlock Memory Layout"
        direction TB
        subgraph "codeBlock (MemoryBlock)"
            direction TB
            execBlockPrologue["execBlockPrologue<br/>(RelocatableInst vector)"]
            instrumentedCode["Instrumented Code<br/>(written by writeSequence)"]
            jmpEpilogue["JmpEpilogue<br/>(generated by JmpEpilogue().genReloc)"]
            execBlockEpilogue["execBlockEpilogue<br/>(RelocatableInst vector)"]
        end
        
        subgraph "dataBlock (MemoryBlock)"
            direction TB
            context["Context*<br/>(GPRState + FPRState + hostState)"]
            shadows["rword* shadows<br/>(shadowIdx elements)"]
        end
        
        subgraph "Metadata Vectors"
            direction TB
            instMetadata["vector&lt;InstMetadata&gt;<br/>(instruction analysis)"]
            instRegistry["vector&lt;InstInfo&gt;<br/>(seqID, offset, shadows)"]
            seqRegistry["vector&lt;SeqInfo&gt;<br/>(startInstID, endInstID, flags)"]
        end
    end
    
    execBlockPrologue --> instrumentedCode
    instrumentedCode --> jmpEpilogue
    jmpEpilogue --> execBlockEpilogue
    context --> shadows
```

Each `ExecBlock` consists of:

1. **codeBlock**: Contains instrumented code with RX permissions, managed by `codeBlockPosition` and `codeBlockMaxSize`.
2. **dataBlock**: Contains execution `Context` and `shadows` array with RW permissions.
3. **Metadata**: Vectors tracking `InstMetadata`, `InstInfo`, and `SeqInfo` for execution management.

Sources: [src/ExecBlock/ExecBlock.h:101-526](), [src/ExecBlock/ExecBlock.cpp:57-130]()

The `ExecBlock` constructor allocates two contiguous memory pages using `allocateMappedMemory()`, splits them into `codeBlock` and `dataBlock`, then writes the prologue and epilogue using `applyRelocatedInst()`. The `epilogueSize` is calculated from the provided `execBlockEpilogue` vector if not specified.

Sources: [src/ExecBlock/ExecBlock.cpp:57-130](), [src/ExecBlock/ExecBlock.cpp:190-287]()

## Code Caching Workflow

Code Caching Sequence

```mermaid
sequenceDiagram
    participant Engine
    participant ExecBlockManager
    participant ExecRegion
    participant ExecBlock
    
    Engine->>Engine: "run(start, stop)"
    Engine->>ExecBlockManager: "getProgrammedExecBlock(currentPC, curCPUMode, &currentSequence)"
    
    alt Cache Hit
        ExecBlockManager->>ExecRegion: "searchRegion(address)"
        ExecRegion->>ExecBlockManager: "return region index"
        ExecBlockManager->>ExecRegion: "sequenceCache.find(target)"
        ExecRegion->>ExecBlockManager: "return SeqLoc"
        ExecBlockManager->>ExecBlock: "selectSeq(seqID)"
        ExecBlock->>ExecBlockManager: "return this"
        ExecBlockManager->>Engine: "return ExecBlock*"
    else Cache Miss
        ExecBlockManager->>Engine: "return nullptr"
        Engine->>Engine: "handleNewBasicBlock(currentPC)"
        Engine->>Engine: "patch(pc)"
        Note over Engine: "llvmcpu.getInstruction() + patchRuleAssembly->generate()"
        Engine->>ExecBlockManager: "preWriteBasicBlock(basicBlock)"
        ExecBlockManager->>Engine: "return patchEnd"
        Engine->>Engine: "instrument(basicBlock, patchEnd)"
        Note over Engine: "rule->tryInstrument() for each InstrRule"
        Engine->>ExecBlockManager: "writeBasicBlock(move(basicBlock), patchEnd)"
        ExecBlockManager->>ExecRegion: "findRegion(bbRange)"
        ExecRegion->>ExecBlock: "writeSequence(basicBlock.begin() + patchIdx, basicBlock.begin() + patchEnd)"
        ExecBlock->>ExecRegion: "return SeqWriteResult"
        ExecBlockManager->>Engine: "cached for future use"
    end
    
    Engine->>ExecBlock: "execute()"
    ExecBlock->>Engine: "return VMAction"
```

Sources: [src/Engine/Engine.cpp:471-487](), [src/ExecBlock/ExecBlockManager.cpp:114-173](), [src/ExecBlock/ExecBlockManager.cpp:222-324]()

## Basic Block Management

The `Engine` and `ExecBlockManager` coordinate to handle basic block processing:

### Patching Process

The `Engine::patch()` method at [src/Engine/Engine.cpp:250-322]() performs:

1. **Disassembly**: Uses `llvmcpu.getInstruction()` to disassemble each instruction
2. **Patch Generation**: Calls `patchRuleAssembly->generate()` to create `Patch` objects  
3. **Basic Block Termination**: Stops at control flow changes or range boundaries
4. **Error Handling**: Uses `patchRuleAssembly->earlyEnd()` for invalid instructions

### Instrumentation Process

The `Engine::instrument()` method at [src/Engine/Engine.cpp:324-345]() applies instrumentation:

```cpp
for (size_t i = 0; i < patchEnd; i++) {
    Patch &patch = basicBlock[i];
    for (const auto &item : instrRules) {
        const InstrRule *rule = item.second.get();
        if (rule->tryInstrument(patch, llvmcpu)) {
            // Rule applied successfully
        }
    }
    patch.finalizeInstsPatch();
}
```

### Caching Process

The `ExecBlockManager::writeBasicBlock()` method at [src/ExecBlock/ExecBlockManager.cpp:222-324]() handles:

1. **Region Management**: Uses `findRegion()` to locate or create appropriate `ExecRegion`
2. **Cache Deduplication**: Checks `instCache` to avoid duplicate instruction caching
3. **Sequence Writing**: Calls `ExecBlock::writeSequence()` to store instrumented code
4. **Metadata Updates**: Updates `sequenceCache` and `instCache` for fast lookup

Sources: [src/Engine/Engine.cpp:250-322](), [src/Engine/Engine.cpp:324-345](), [src/ExecBlock/ExecBlockManager.cpp:222-324]()

## Execution Process

Engine Execution Flow

```mermaid
flowchart TD
    Start["Engine::run(start, stop)"] --> SetRunning["running = true"]
    SetRunning --> CheckInstrumented["execBroker->isInstrumented(currentPC)"]
    
    CheckInstrumented -- "false" --> CheckTransfer["execBroker->canTransferExecution(curGPRState)"]
    CheckInstrumented -- "true" --> CheckFlush["blockManager->isFlushPending()"]
    
    CheckTransfer -- "true" --> TransferCall["signalEvent(EXEC_TRANSFER_CALL, ...)"]
    CheckTransfer -- "false" --> GetNext["currentPC = QBDI_GPR_GET(curGPRState, REG_PC)"]
    
    TransferCall --> ExecBroker["execBroker->transferExecution(currentPC, curGPRState, curFPRState)"]
    ExecBroker --> TransferReturn["signalEvent(EXEC_TRANSFER_RETURN, ...)"]
    TransferReturn --> GetNext
    
    CheckFlush -- "true" --> FlushCommit["blockManager->flushCommit()"]
    CheckFlush -- "false" --> GetProgrammed["blockManager->getProgrammedExecBlock(currentPC, curCPUMode, &currentSequence)"]
    FlushCommit --> GetProgrammed
    
    GetProgrammed -- "nullptr" --> HandleNew["handleNewBasicBlock(currentPC)"]
    GetProgrammed -- "ExecBlock*" --> SetContext["curExecBlock->getContext()->gprState = *curGPRState"]
    
    HandleNew --> BasicBlockNew["event |= BASIC_BLOCK_NEW"]
    BasicBlockNew --> SetContext
    
    SetContext --> SignalEntry["signalEvent(event, currentPC, &currentSequence, ...)"]
    SignalEntry --> CheckAction{"action == CONTINUE"}
    
    CheckAction -- "true" --> ExecuteBlock["curExecBlock->execute()"]
    CheckAction -- "false" --> GetNext
    
    ExecuteBlock --> CheckExitAction{"action == CONTINUE"}
    CheckExitAction -- "true" --> SignalExit["signalEvent(SEQUENCE_EXIT | BASIC_BLOCK_EXIT, ...)"]
    CheckExitAction -- "false" --> GetNext
    
    SignalExit --> GetNext
    GetNext --> CheckStop["currentPC != stop"]
    CheckStop -- "true" --> CheckInstrumented
    CheckStop -- "false" --> EndRun["running = false"]
    EndRun --> Return["return hasRan"]
```

Sources: [src/Engine/Engine.cpp:379-552]()

The execution process involves several key decision points:

1. **Instrumentation Check**: `execBroker->isInstrumented()` determines whether to use DBI or transfer execution
2. **Cache Lookup**: `blockManager->getProgrammedExecBlock()` searches for cached instrumented code
3. **JIT Compilation**: On cache miss, `handleNewBasicBlock()` triggers patch generation and instrumentation
4. **Event Signaling**: `signalEvent()` fires `VMEvent` callbacks with appropriate event masks
5. **State Management**: Context switching between `Engine` state and `ExecBlock` context occurs during execution

Sources: [src/Engine/Engine.cpp:379-552](), [src/ExecBlock/ExecBlock.cpp:190-287]()

## Cache Management

The `ExecBlockManager` provides cache management through delayed operations:

### Cache Clearing Operations

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `clearCache(Range<rword> range)` | Mark overlapping regions for flush | Sets `toFlush = true`, `needFlush = true` |
| `clearCache(RangeSet<rword> rangeSet)` | Clear multiple ranges | Iterates through ranges, resets translation counters |
| `clearCache(bool flushNow)` | Clear entire cache | Either immediate clear or mark all for flush |

### Flush Management

The `flushCommit()` method at [src/ExecBlock/ExecBlockManager.cpp:534-553]() performs delayed deletion:

```cpp
void ExecBlockManager::flushCommit() {
    if (needFlush) {
        auto delFunc = [&](const ExecRegion &r) -> bool {
            if (r.toFlush) {
                for (const auto &block : r.blocks) {
                    codeBlockMap.erase(block->getBaseCodeBlock());
                }
            }
            return r.toFlush;
        };
        regions.erase(std::remove_if(regions.begin(), regions.end(), delFunc), regions.end());
        needFlush = false;
    }
}
```

### Cache Optimization

The `reduceCacheTo()` method at [src/ExecBlock/ExecBlockManager.cpp:581-597]() uses `regionsReduceList` (a `MovableDoubleLinkedList`) to implement LRU-style cache reduction by marking the oldest regions for removal.

Sources: [src/ExecBlock/ExecBlockManager.cpp:534-553](), [src/ExecBlock/ExecBlockManager.cpp:555-579](), [src/ExecBlock/ExecBlockManager.cpp:581-597]()

## Performance Considerations

### Cache Efficiency Mechanisms

1. **Region-Based Organization**: `ExecRegion` objects use `Range<rword> covered` to group spatially-related code, reducing memory fragmentation.

2. **Fast Lookup Tables**: Each `ExecRegion` maintains `sequenceCache` and `instCache` maps for O(log n) address resolution.

3. **Binary Search**: `searchRegion()` at [src/ExecBlock/ExecBlockManager.cpp:326-349]() uses binary search on sorted regions.

### Memory Management

The `ExecBlockManager` tracks expansion ratios and occupation statistics:

```cpp
float ExecBlockManager::getExpansionRatio() const {
    return static_cast<float>(total_translation_size) / 
           static_cast<float>(total_translated_size);
}
```

The `updateRegionStat()` method at [src/ExecBlock/ExecBlockManager.cpp:503-522]() calculates available space:

```cpp
unsigned reserved = static_cast<unsigned>(
    (static_cast<float>(regions[r].covered.size() - regions[r].translated)) *
    getExpansionRatio());
regions[r].available = (reserved > regions[r].available) ? 0 : 
                       (regions[r].available - reserved);
```

### Dynamic Region Management

The `findRegion()` method at [src/ExecBlock/ExecBlockManager.cpp:387-501]() implements intelligent region selection:

1. **Containment Check**: Returns immediately if code fits in existing region
2. **Overlap Handling**: Extends regions when code spans boundaries via `mergeRegion()`
3. **Cost-Based Selection**: Chooses regions based on expansion cost and available space
4. **Automatic Creation**: Creates new regions when no suitable candidate exists

Sources: [src/ExecBlock/ExecBlockManager.cpp:81-85](), [src/ExecBlock/ExecBlockManager.cpp:326-349](), [src/ExecBlock/ExecBlockManager.cpp:387-501](), [src/ExecBlock/ExecBlockManager.cpp:503-522]()

## Conclusion

The Engine and ExecBlockManager form the core of QBDI's dynamic binary instrumentation system. The Engine orchestrates the instrumentation process, while the ExecBlockManager efficiently caches and manages the instrumented code. Together, they provide a robust foundation for code analysis and instrumentation.

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/QBDI/Callback.h](include/QBDI/Callback.h)
- [include/QBDI/VM.h](include/QBDI/VM.h)
- [include/QBDI/VM_C.h](include/QBDI/VM_C.h)
- [src/Engine/VM_C.cpp](src/Engine/VM_C.cpp)
- [tools/pyqbdi/binding/Callback.cpp](tools/pyqbdi/binding/Callback.cpp)
- [tools/pyqbdi/binding/Errors.cpp](tools/pyqbdi/binding/Errors.cpp)
- [tools/pyqbdi/binding/Logs.cpp](tools/pyqbdi/binding/Logs.cpp)
- [tools/pyqbdi/binding/Memory.cpp](tools/pyqbdi/binding/Memory.cpp)
- [tools/pyqbdi/binding/Range.cpp](tools/pyqbdi/binding/Range.cpp)
- [tools/pyqbdi/binding/VM.cpp](tools/pyqbdi/binding/VM.cpp)
- [tools/pyqbdi/binding/callback_python.h](tools/pyqbdi/binding/callback_python.h)

</details>



The QBDI Callback System enables users to register callback functions that are executed at specific points during instrumented code execution. The system provides three main callback types (`InstCallback`, `VMCallback`, `InstrRuleCallback`) that can be registered through the `VM` class to monitor and modify program execution.

This page documents the callback system architecture and API. For memory access specific callbacks, see [Memory Access Instrumentation](#2.3).

## Overview

The callback system is implemented through the `VM` class which provides registration methods that internally create `InstrRule` objects managed by the `Engine`. During execution, the `ExecBlock` invokes callbacks at instrumentation points and processes their `VMAction` return values.

**Core Callback Flow**
```mermaid
flowchart TB
    VM[VM::addXXXCB]
    Engine[Engine::addInstrRule]
    InstrRule[InstrRule objects]
    ExecBlock[ExecBlock::execute]
    Callbacks[User Callbacks]
    
    VM -->|"Create instrumentation"| Engine
    Engine -->|"Store rules"| InstrRule
    InstrRule -->|"Generate instrumentation"| ExecBlock
    ExecBlock -->|"Invoke at runtime"| Callbacks
    Callbacks -->|"Return VMAction"| ExecBlock
```

Sources: [include/QBDI/VM.h:47-70](), [include/QBDI/Callback.h:34-68](), [include/QBDI/Callback.h:94-95]()

## Callback Types

QBDI provides four callback function types, each with different signatures and use cases:

**Callback Type Hierarchy**
```mermaid
classDiagram
    class InstCallback {
        +VMInstanceRef vm
        +GPRState* gprState  
        +FPRState* fprState
        +void* data
        +VMAction return
    }
    
    class VMCallback {
        +VMInstanceRef vm
        +VMState* vmState
        +GPRState* gprState
        +FPRState* fprState  
        +void* data
        +VMAction return
    }
    
    class InstrRuleCallback {
        +VMInstanceRef vm
        +InstAnalysis* inst
        +void* data
        +"vector<InstrRuleDataCBK>" return
    }
    
    class InstrRuleCallbackC {
        +VMInstanceRef vm
        +InstAnalysis* inst
        +InstrRuleDataVec cbks
        +void* data
        +void return
    }
```

### InstCallback
Function pointer called before (`PREINST`) or after (`POSTINST`) instruction execution:
```cpp
typedef VMAction (*InstCallback)(VMInstanceRef vm, GPRState *gprState,
                                 FPRState *fprState, void *data);
```

### VMCallback  
Function pointer called on VM events like basic block entry/exit:
```cpp
typedef VMAction (*VMCallback)(VMInstanceRef vm, const VMState *vmState,
                               GPRState *gprState, FPRState *fprState,
                               void *data);
```

### InstrRuleCallback
C++ callback that returns multiple instruction callbacks for custom instrumentation:
```cpp
typedef std::vector<InstrRuleDataCBK> (*InstrRuleCallback)(
    VMInstanceRef vm, const InstAnalysis *inst, void *data);
```

### InstrRuleCallbackC
C API version that populates a callback vector instead of returning one:
```cpp
typedef void (*InstrRuleCallbackC)(VMInstanceRef vm, const InstAnalysis *inst,
                                   InstrRuleDataVec cbks, void *data);
```

Sources: [include/QBDI/Callback.h:94-95](), [include/QBDI/Callback.h:219-221](), [include/QBDI/Callback.h:342-343](), [include/QBDI/Callback.h:328-329]()

## Registration Methods

The `VM` class provides callback registration methods that return a unique `uint32_t` ID for later removal:

| Registration Method | Target | VM Class Methods |
|---------------------|--------|------------------|
| **All Instructions** | Every executed instruction | `addCodeCB(InstPosition, InstCallback, void*, int)` |
| **Specific Address** | Single instruction address | `addCodeAddrCB(rword, InstPosition, InstCallback, void*, int)` |
| **Address Range** | Instruction address range | `addCodeRangeCB(rword, rword, InstPosition, InstCallback, void*, int)` |
| **Mnemonic Match** | Instructions matching mnemonic | `addMnemonicCB(const char*, InstPosition, InstCallback, void*, int)` |
| **VM Events** | Basic block/sequence events | `addVMEventCB(VMEvent, VMCallback, void*)` |
| **Memory Access** | Memory read/write operations | `addMemAccessCB(MemoryAccessType, InstCallback, void*, int)` |
| **Memory Address** | Memory access at specific address | `addMemAddrCB(rword, MemoryAccessType, InstCallback, void*)` |
| **Memory Range** | Memory access in address range | `addMemRangeCB(rword, rword, MemoryAccessType, InstCallback, void*)` |
| **Custom Rules** | Advanced instrumentation logic | `addInstrRule(InstrRuleCallback, AnalysisType, void*)` |
| **Custom Rules Range** | Custom rules for address range | `addInstrRuleRange(rword, rword, InstrRuleCallback, AnalysisType, void*)` |

**Callback Management**
```mermaid
flowchart LR
    Registration[VM::addXXXCB]
    ID[uint32_t ID]
    Removal[VM::deleteInstrumentation]
    
    Registration -->|"returns"| ID
    ID -->|"used by"| Removal
    
    Registration --> VM_deleteAllInstrumentations[VM::deleteAllInstrumentations]
```

All callbacks can be removed using `deleteInstrumentation(uint32_t id)` or `deleteAllInstrumentations()`.

Sources: [include/QBDI/VM.h:504-725](), [include/QBDI/VM.h:733-738]()

## Callback Execution Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant VM as VM
    participant Engine as Engine
    participant ExecBlock as ExecBlock
    participant CB as Callbacks
    
    User->>VM: Register callback
    VM->>Engine: Store callback
    User->>VM: call() or run()
    VM->>Engine: run()
    
    loop For each basic block
        Engine->>ExecBlock: Execute block
        
        loop For each instruction
            alt PREINST Callbacks
                ExecBlock->>CB: Execute PREINST callbacks
                CB-->>ExecBlock: Return action
                
                alt If SKIP_INST
                    ExecBlock->>ExecBlock: Skip instruction
                else If SKIP_PATCH
                    ExecBlock->>ExecBlock: Skip to next instruction
                else If BREAK_TO_VM
                    ExecBlock-->>Engine: Return to Engine
                else If STOP
                    ExecBlock-->>Engine: Stop execution
                end
            end
            
            ExecBlock->>ExecBlock: Execute instruction
            
            alt POSTINST Callbacks
                ExecBlock->>CB: Execute POSTINST callbacks
                CB-->>ExecBlock: Return action
                
                alt If BREAK_TO_VM
                    ExecBlock-->>Engine: Return to Engine
                else If STOP
                    ExecBlock-->>Engine: Stop execution
                end
            end
            
            alt VM Events
                Engine->>CB: Signal VM events
                CB-->>Engine: Return action
            end
        end
    end
    
    Engine-->>VM: Return result
    VM-->>User: Return result
```

The callback execution flow in QBDI follows these key steps:

1. User registers callbacks with the VM
2. When execution begins via `run()` or `call()`, the Engine takes control
3. For each instruction:
   - PREINST callbacks execute before the instruction
   - The instruction executes (unless skipped)
   - POSTINST callbacks execute after the instruction
   - VM events may trigger VM callbacks
4. Callback return values (VMAction) determine the flow of execution

Sources: [src/ExecBlock/ExecBlock.cpp:190-287]()|[src/Engine/Engine.cpp:379-552]()

## VMAction Return Values

`InstCallback` and `VMCallback` functions return a `VMAction` enum value that controls execution flow:

| VMAction Value | Enum Value | Behavior | Restrictions |
|----------------|------------|----------|--------------|
| **CONTINUE** | 0 | Continue normal execution | None |
| **SKIP_INST** | 1 | Skip current instruction and remaining PREINST callbacks | PREINST callbacks only |
| **SKIP_PATCH** | 2 | Skip current instruction and all callbacks (PRE/POST) | May break MemoryAccess recording |
| **BREAK_TO_VM** | 3 | Return control to VM for state reevaluation | Required for PC modifications |
| **STOP** | 4 | Stop execution and return from `run()` | None |

**VMAction Flow Control**
```mermaid
flowchart TD
    Callback[Callback Execution]
    CONTINUE[CONTINUE]
    SKIP_INST[SKIP_INST] 
    SKIP_PATCH[SKIP_PATCH]
    BREAK_TO_VM[BREAK_TO_VM]
    STOP[STOP]
    
    NextInst[Next Instruction]
    SkipToPost[Skip to POSTINST]
    SkipInstruction[Skip Entire Instruction]
    ReturnVM[Return to VM]
    EndExecution[End Execution]
    
    Callback --> CONTINUE
    Callback --> SKIP_INST
    Callback --> SKIP_PATCH
    Callback --> BREAK_TO_VM
    Callback --> STOP
    
    CONTINUE --> NextInst
    SKIP_INST --> SkipToPost
    SKIP_PATCH --> SkipInstruction
    BREAK_TO_VM --> ReturnVM
    STOP --> EndExecution
```

The `ExecBlock` processes these return values to control instruction execution flow within the instrumented basic block.

Sources: [include/QBDI/Callback.h:34-68]()

## VM Events

`VMCallback` functions are triggered by `VMEvent` flags that represent execution state changes:

**VMEvent Bitmask Values**
```mermaid
graph TD
    VMEvent[VMEvent Bitmask]
    
    VMEvent --> SEQUENCE_ENTRY["SEQUENCE_ENTRY (1)<br/>Execution enters sequence"]
    VMEvent --> SEQUENCE_EXIT["SEQUENCE_EXIT (1<<1)<br/>Execution exits sequence"] 
    VMEvent --> BASIC_BLOCK_ENTRY["BASIC_BLOCK_ENTRY (1<<2)<br/>Execution enters basic block"]
    VMEvent --> BASIC_BLOCK_EXIT["BASIC_BLOCK_EXIT (1<<3)<br/>Execution exits basic block"]
    VMEvent --> BASIC_BLOCK_NEW["BASIC_BLOCK_NEW (1<<4)<br/>Execution enters new basic block"]
    VMEvent --> EXEC_TRANSFER_CALL["EXEC_TRANSFER_CALL (1<<5)<br/>ExecBroker executes transfer"]
    VMEvent --> EXEC_TRANSFER_RETURN["EXEC_TRANSFER_RETURN (1<<6)<br/>ExecBroker returns from transfer"]
    VMEvent --> SYSCALL_ENTRY["SYSCALL_ENTRY (1<<7)<br/>Not implemented"]
    VMEvent --> SYSCALL_EXIT["SYSCALL_EXIT (1<<8)<br/>Not implemented"]
    VMEvent --> SIGNAL["SIGNAL (1<<9)<br/>Not implemented"]
```

**VMState Structure**
VM callbacks receive a `VMState` pointer containing current execution context:
```cpp
typedef struct {
  VMEvent event;           // Event(s) that triggered callback
  rword basicBlockStart;   // Current basic block start address
  rword basicBlockEnd;     // Current basic block end address  
  rword sequenceStart;     // Current sequence start address
  rword sequenceEnd;       // Current sequence end address
  rword lastSignal;        // Not implemented
} VMState;
```

VM events are signaled by the `Engine` and callbacks are invoked based on their registered event mask.

Sources: [include/QBDI/Callback.h:147-176](), [include/QBDI/Callback.h:183-201]()

## Callback Priority System

QBDI implements a priority-based system for callbacks, allowing control over the execution order:

```mermaid
flowchart LR
    subgraph "Priorities"
        direction TB
        High["Higher Priority (e.g., 100)"]
        Default["Default Priority (0)"]
        Low["Lower Priority (e.g., -100)"]
    end
    
    subgraph "Execution Order"
        direction TB
        First["1. Low Priority Callbacks"]
        Second["2. Default Priority Callbacks"]
        Third["3. High Priority Callbacks"]
    end
    
    High --> Third
    Default --> Second
    Low --> First
    
    class High,Default,Low,First,Second,Third nocolor;
```

Callbacks with **higher priority values** are executed **first**. This ordering is critical when:
- Multiple callbacks are registered for the same instruction/position
- Some callbacks need to run before others modify CPU state
- Memory access instrumentation is used (requires priority ≤ PRIORITY_MEMACCESS_LIMIT)

The callback execution order follows these rules:
1. PREINST callbacks execute before the instruction
2. POSTINST callbacks execute after the instruction  
3. Within each position, callbacks execute in descending priority order (highest priority first)

**Priority Constants**
```cpp
typedef enum {
  PRIORITY_DEFAULT = 0,           // Default callback priority
  PRIORITY_MEMACCESS_LIMIT = 0x1000000  // Max priority for getInstMemoryAccess users
} CallbackPriority;
```

Sources: [src/Engine/Engine.cpp:554-570]()|[include/QBDI/Callback.h:140-145]()|[test/API/VMTest.cpp:591-774]()

## Internal Implementation

The callback system is implemented through several key components that transform user registrations into executable instrumentation:

**Callback Implementation Architecture**
```mermaid
flowchart TD
    VM_addXXXCB[VM::addXXXCB methods]
    InstrRuleBasicCBK[InstrRuleBasicCBK]
    InstrRuleUser[InstrRuleUser] 
    Engine_addInstrRule[Engine::addInstrRule]
    InstrRuleVec[std::vector InstrRule]
    PatchGenerator[PatchGenerator]
    ExecBlock[ExecBlock]
    
    VM_addXXXCB -->|"creates"| InstrRuleBasicCBK
    VM_addXXXCB -->|"creates"| InstrRuleUser
    InstrRuleBasicCBK -->|"added via"| Engine_addInstrRule
    InstrRuleUser -->|"added via"| Engine_addInstrRule
    Engine_addInstrRule -->|"stores in"| InstrRuleVec
    InstrRuleVec -->|"used by"| PatchGenerator
    PatchGenerator -->|"generates code for"| ExecBlock
```

### Core Classes

**InstrRuleBasicCBK**: Handles simple instruction callbacks
- Stores `InstCallback` function pointer and user data
- Contains `PatchCondition` for targeting specific instructions
- Supports `InstPosition` (PREINST/POSTINST) and priority

**InstrRuleUser**: Handles custom instrumentation rules  
- Stores `InstrRuleCallback` that can generate multiple callbacks
- Contains `AnalysisType` requirements and address ranges
- Returns `std::vector<InstrRuleDataCBK>` with dynamic callback sets

**VM Private Members**: 
The `VM` class maintains callback state in private members:
```cpp
std::unique_ptr<std::vector<std::pair<uint32_t, MemCBInfo>>> memCBInfos;
std::forward_list<std::pair<uint32_t, VMCbLambda>> vmCBData;
std::forward_list<std::pair<uint32_t, InstCbLambda>> instCBData;
```

### Execution Flow
1. User calls `VM::addXXXCB()` methods
2. VM creates appropriate `InstrRule` subclass
3. Rule is added to `Engine` instrumentation rule list
4. During code generation, rules instrument `Patch` objects
5. `ExecBlock` execution triggers instrumented callback code

Sources: [include/QBDI/VM.h:48-62](), [include/QBDI/Callback.h:285-311]()

## Callback Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Registered: addXXXCB()
    Registered --> Called: Execution reaches target
    Called --> Handling: Return Action
    
    state Handling {
        [*] --> CONTINUE
        [*] --> SKIP_INST
        [*] --> SKIP_PATCH
        [*] --> BREAK_TO_VM
        [*] --> STOP
        
        CONTINUE --> [*]: Continue execution
        SKIP_INST --> [*]: Skip instruction
        SKIP_PATCH --> [*]: Skip to next instruction
        BREAK_TO_VM --> [*]: Return to VM
        STOP --> [*]: Stop execution
    }
    
    Handling --> Called: Next instruction
    Registered --> Removed: deleteInstrumentation()
    Removed --> [*]
```

The lifecycle of a callback in QBDI follows these stages:

1. **Registration**: Callback is registered using one of the `addXXXCB()` functions
2. **Storage**: Callback is stored in the Engine as an instrumentation rule
3. **Execution**: When execution reaches the target (instruction/event), the callback is invoked
4. **Action Handling**: The return value from the callback determines what happens next
5. **Removal**: Callback can be removed with `deleteInstrumentation()` or `deleteAllInstrumentations()`

Sources: [src/Engine/Engine.cpp:672-704]()|[src/Engine/VM.cpp:600-750]()

## Memory Access Callbacks

QBDI provides specialized callbacks for intercepting memory read/write operations:

**Memory Callback Registration**
| Method | Target | Parameters |
|--------|--------|------------|
| `addMemAccessCB()` | All memory accesses | `MemoryAccessType`, `InstCallback`, `void*`, `int priority` |
| `addMemAddrCB()` | Specific memory address | `rword address`, `MemoryAccessType`, `InstCallback`, `void*` |
| `addMemRangeCB()` | Memory address range | `rword start`, `rword end`, `MemoryAccessType`, `InstCallback`, `void*` |

**MemoryAccessType Values**
```cpp
typedef enum {
  MEMORY_READ = 1,           // Memory read access
  MEMORY_WRITE = 1 << 1,     // Memory write access  
  MEMORY_READ_WRITE = 3      // Both read and write access
} MemoryAccessType;
```

**MemoryAccess Structure**
Memory callbacks can retrieve access details using `getInstMemoryAccess()`:
```cpp
typedef struct {
  rword instAddress;         // Address of instruction making access
  rword accessAddress;       // Address of accessed memory
  rword value;              // Value read from / written to memory
  uint16_t size;            // Size of memory access (in bytes)
  MemoryAccessType type;    // Memory access type (READ/WRITE)
  MemoryAccessFlags flags;  // Additional access flags
} MemoryAccess;
```

### Virtual Callbacks
`addMemAddrCB()` and `addMemRangeCB()` create virtual callbacks that are dispatched through gate callbacks (`memReadGate`/`memWriteGate`). This implementation has high performance cost but enables precise memory address filtering.

The underlying memory access detection requires instrumentation rules that track all memory operations. See [Memory Access Instrumentation](#2.3) for implementation details.

Sources: [include/QBDI/VM.h:604-703](), [include/QBDI/Callback.h:246-282]()

## Best Practices

### Callback Type Selection
- **InstCallback**: Use for instruction-level monitoring and modification
- **VMCallback**: Use for basic block/sequence boundary analysis  
- **InstrRuleCallback**: Use for dynamic callback generation based on instruction analysis
- **InstrRuleCallbackC**: Use in C API when returning multiple callbacks

### Priority Management
- **Higher priority values execute first** (e.g., priority 100 runs before priority 0)
- Use `PRIORITY_DEFAULT` (0) for standard callbacks
- Use priority ≤ `PRIORITY_MEMACCESS_LIMIT` (0x1000000) when calling `getInstMemoryAccess()`
- Order callbacks when some need to observe/modify state before others

### VMAction Usage
- Return `CONTINUE` for normal execution flow
- Return `SKIP_INST` from PREINST callbacks to bypass instruction execution
- Return `SKIP_PATCH` carefully as it may break memory access recording
- Return `BREAK_TO_VM` when modifying CPU state (especially PC register)
- Return `STOP` to terminate execution and return from `VM::run()`

### Performance Considerations
- Target callbacks precisely using address/range/mnemonic filters rather than `addCodeCB()`
- Memory address callbacks (`addMemAddrCB`/`addMemRangeCB`) have high overhead
- Use VM event callbacks for coarse-grained analysis instead of per-instruction callbacks
- Remove unused callbacks with `deleteInstrumentation()` to reduce overhead

### Memory Access Integration
- Call `recordMemoryAccess()` before using `getInstMemoryAccess()` in callbacks
- Memory access data is only available during the execution of the instruction that performed the access
- Use callback priority ≤ `PRIORITY_MEMACCESS_LIMIT` when accessing memory information

Sources: [include/QBDI/Callback.h:34-68](), [include/QBDI/Callback.h:140-145](), [include/QBDI/VM.h:801-815]()

## Example Callback Flow

Let's examine a practical example of how callbacks flow during execution:

```mermaid
sequenceDiagram
    participant User as User Code
    participant VM as VM
    participant Engine as Engine
    participant ExecBlock as ExecBlock
    participant CB1 as Callback 1 (PREINST)
    participant CB2 as Callback 2 (POSTINST)
    
    User->>VM: call(&retval, function_addr)
    VM->>Engine: run(function_addr, fake_ret_addr)
    Engine->>ExecBlock: Get/create ExecBlock
    ExecBlock->>CB1: Execute PREINST callback
    CB1-->>ExecBlock: Return CONTINUE
    ExecBlock->>ExecBlock: Execute instruction
    ExecBlock->>CB2: Execute POSTINST callback
    CB2-->>ExecBlock: Return CONTINUE
    ExecBlock->>ExecBlock: Move to next instruction
    
    loop Until function returns
        ExecBlock->>CB1: Execute PREINST callback
        alt Callback decides to skip
            CB1-->>ExecBlock: Return SKIP_INST
            ExecBlock->>ExecBlock: Skip to next instruction
        else Callback continues
            CB1-->>ExecBlock: Return CONTINUE
            ExecBlock->>ExecBlock: Execute instruction
            ExecBlock->>CB2: Execute POSTINST callback
            CB2-->>ExecBlock: Return CONTINUE
        end
    end
    
    ExecBlock-->>Engine: Return when reaching fake_ret_addr
    Engine-->>VM: Return execution status
    VM-->>User: Return with retval set
```

This sequence demonstrates:
1. How user calls flow to the VM and Engine
2. How ExecBlock executes callbacks before and after instructions
3. How callback return values affect execution flow
4. How execution returns to the user when complete

Sources: [src/Engine/Engine.cpp:379-552]()|[src/ExecBlock/ExecBlock.cpp:190-287]()

---

# Page: Memory Access Instrumentation

# Memory Access Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/QBDI/Platform.h](include/QBDI/Platform.h)
- [src/Patch/InstInfo.h](src/Patch/InstInfo.h)
- [src/Patch/X86_64/InstInfo_X86_64.cpp](src/Patch/X86_64/InstInfo_X86_64.cpp)
- [src/Patch/X86_64/InstInfo_X86_64.h](src/Patch/X86_64/InstInfo_X86_64.h)
- [src/Patch/X86_64/MemoryAccess_X86_64.cpp](src/Patch/X86_64/MemoryAccess_X86_64.cpp)
- [src/Patch/X86_64/PatchGenerator_X86_64.cpp](src/Patch/X86_64/PatchGenerator_X86_64.cpp)

</details>



This document covers QBDI's memory access instrumentation system, which monitors and captures memory read/write operations during dynamic binary instrumentation. The system provides detailed information about memory accesses including addresses, values, and sizes across different instruction types and addressing modes.

For information about the broader callback system that delivers this memory access data to users, see [Callback System](#2.2). For details about instruction analysis capabilities, see [Instruction Analysis](#2.4).

## Overview

The memory access instrumentation system operates by injecting code patches around instructions that perform memory operations. It captures both the addresses being accessed and the values being read or written, storing this information in shadow memory for later analysis.

```mermaid
graph TB
    subgraph "Memory Access Flow"
        InstDecode["Instruction Decode<br/>llvm::MCInst"]
        Classification["Memory Access Classification<br/>getReadSize(), getWriteSize()"]
        PatchGen["Patch Generation<br/>GetReadAddress, GetWriteAddress"]
        Instrumentation["Instrumented Execution<br/>With Shadow Storage"]
        Analysis["Memory Access Analysis<br/>analyseMemoryAccess()"]
        UserCallback["User Memory Callbacks<br/>MemoryAccess structures"]
    end
    
    InstDecode --> Classification
    Classification --> PatchGen
    PatchGen --> Instrumentation
    Instrumentation --> Analysis
    Analysis --> UserCallback
```

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:1-421](), [src/Patch/X86_64/PatchGenerator_X86_64.cpp:1-455]()

## Instruction Classification System

QBDI categorizes x86/x64 instructions based on their memory access patterns. The classification system uses extensive lookup tables to determine access sizes and behaviors.

### Memory Access Size Detection

The system maintains categorized lists of instruction opcodes organized by access size:

| Access Size | Array Name | Example Instructions |
|-------------|------------|---------------------|
| 8-bit | `READ_8` | `MOV8rm`, `ADD8mi`, `CMP8mr` |
| 16-bit | `READ_16` | `MOV16rm`, `ADD16mi`, `CMP16mr` |
| 32-bit | `READ_32` | `MOV32rm`, `ADD32mi`, `CMP32mr` |
| 64-bit | `READ_64` | `MOV64rm`, `ADD64mi`, `CMP64mr` |

```mermaid
graph LR
    subgraph "Classification Functions"
        getReadSize["getReadSize()"]
        getWriteSize["getWriteSize()"]
        isStackRead["isStackRead()"]
        isStackWrite["isStackWrite()"]
        hasREPPrefix["hasREPPrefix()"]
        isDoubleRead["isDoubleRead()"]
    end
    
    MCInst["llvm::MCInst"] --> getReadSize
    MCInst --> getWriteSize
    MCInst --> isStackRead
    MCInst --> isStackWrite
    MCInst --> hasREPPrefix
    MCInst --> isDoubleRead
```

**Sources:** [src/Patch/X86_64/InstInfo_X86_64.cpp:41-322](), [src/Patch/InstInfo.h:31-36](), [src/Patch/X86_64/InstInfo_X86_64.h:28-46]()

### Special Addressing Modes

The system handles various x86 addressing modes with specialized detection:

- **Stack Operations**: Instructions using RSP/ESP as base register
- **String Operations**: Instructions with implicit RSI/RDI access
- **Memory Offsets**: Direct memory addressing (`RawFrmMemOffs`)
- **REP Prefixed**: Repeated string operations with variable access sizes

**Sources:** [src/Patch/X86_64/PatchGenerator_X86_64.cpp:139-175](), [src/Patch/X86_64/InstInfo_X86_64.h:28-46]()

## Patch Generation Architecture

The memory access instrumentation uses a patch generator system to create code that extracts memory access information during execution.

### Core Patch Generators

```mermaid
graph TB
    subgraph "Address Extraction"
        GetReadAddress["GetReadAddress<br/>Extract read target address"]
        GetWriteAddress["GetWriteAddress<br/>Extract write target address"]
    end
    
    subgraph "Value Extraction"
        GetReadValue["GetReadValue<br/>Extract value being read"]
        GetWriteValue["GetWriteValue<br/>Extract value being written"]
    end
    
    subgraph "Shadow Storage"
        WriteTemp["WriteTemp<br/>Store to shadow memory"]
        ReadTemp["ReadTemp<br/>Read from shadow memory"]
    end
    
    GetReadAddress --> WriteTemp
    GetWriteAddress --> WriteTemp
    GetReadValue --> WriteTemp
    GetWriteValue --> WriteTemp
    ReadTemp --> GetReadValue
    ReadTemp --> GetWriteValue
```

**Sources:** [src/Patch/X86_64/PatchGenerator_X86_64.cpp:125-324](), [src/Patch/X86_64/PatchGenerator_X86_64.cpp:329-452]()

### Address Calculation Logic

The `GetReadAddress` and `GetWriteAddress` generators handle different addressing modes:

1. **LEA-based addressing**: Most memory references use LEA instruction semantics
2. **Stack operations**: Direct register copy for RSP-based accesses
3. **String operations**: Direct register copy for RSI/RDI implicit accesses
4. **PC-relative**: Substitution of program counter with calculated absolute address

**Sources:** [src/Patch/X86_64/PatchGenerator_X86_64.cpp:184-218](), [src/Patch/X86_64/PatchGenerator_X86_64.cpp:286-319]()

## Shadow Memory System

Memory access information is stored using a tag-based shadow memory system during instrumentation execution.

### Memory Tags

```mermaid
graph LR
    subgraph "Address Tags"
        MEM_READ_ADDRESS_TAG["MEM_READ_ADDRESS_TAG<br/>Single read address"]
        MEM_WRITE_ADDRESS_TAG["MEM_WRITE_ADDRESS_TAG<br/>Single write address"]
        MEM_READ_0_BEGIN_ADDRESS_TAG["MEM_READ_0_BEGIN_ADDRESS_TAG<br/>Range start (first read)"]
        MEM_READ_1_BEGIN_ADDRESS_TAG["MEM_READ_1_BEGIN_ADDRESS_TAG<br/>Range start (second read)"]
        MEM_WRITE_BEGIN_ADDRESS_TAG["MEM_WRITE_BEGIN_ADDRESS_TAG<br/>Range start (write)"]
    end
    
    subgraph "Value Tags"
        MEM_READ_VALUE_TAG["MEM_READ_VALUE_TAG<br/>Value being read"]
        MEM_WRITE_VALUE_TAG["MEM_WRITE_VALUE_TAG<br/>Value being written"]
    end
    
    subgraph "Range End Tags"
        MEM_READ_0_END_ADDRESS_TAG["MEM_READ_0_END_ADDRESS_TAG<br/>Range end (first read)"]
        MEM_READ_1_END_ADDRESS_TAG["MEM_READ_1_END_ADDRESS_TAG<br/>Range end (second read)"]
        MEM_WRITE_END_ADDRESS_TAG["MEM_WRITE_END_ADDRESS_TAG<br/>Range end (write)"]
    end
```

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:54-68]()

### Instrumentation Phases

Memory access instrumentation occurs in multiple phases around instruction execution:

| Phase | Purpose | Generated Patches |
|-------|---------|------------------|
| Pre-Read | Capture read addresses before execution | `GetReadAddress` → `WriteTemp(MEM_READ_ADDRESS_TAG)` |
| Post-Read | Capture range end addresses for REP instructions | `GetReadAddress` → `WriteTemp(MEM_READ_*_END_ADDRESS_TAG)` |
| Pre-Write | Capture write addresses for self-modifying instructions | `GetWriteAddress` → `WriteTemp(MEM_WRITE_ADDRESS_TAG)` |
| Post-Write | Capture write addresses and values after execution | `GetWriteAddress`, `GetWriteValue` → Shadow storage |

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:249-399]()

## Memory Access Analysis

After instruction execution, the shadow memory contents are analyzed to reconstruct complete memory access information.

### Analysis Functions

```mermaid
graph TB
    subgraph "Analysis Entry Point"
        analyseMemoryAccess["analyseMemoryAccess()<br/>Main analysis function"]
    end
    
    subgraph "Analysis Types"
        analyseMemoryAccessAddrValue["analyseMemoryAccessAddrValue()<br/>Address + Value pairs"]
        analyseMemoryAccessAddrRange["analyseMemoryAccessAddrRange()<br/>Address ranges (REP)"]
    end
    
    subgraph "Output"
        MemoryAccess["MemoryAccess<br/>Complete access info"]
    end
    
    analyseMemoryAccess --> analyseMemoryAccessAddrValue
    analyseMemoryAccess --> analyseMemoryAccessAddrRange
    analyseMemoryAccessAddrValue --> MemoryAccess
    analyseMemoryAccessAddrRange --> MemoryAccess
```

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:70-131](), [src/Patch/X86_64/MemoryAccess_X86_64.cpp:133-210](), [src/Patch/X86_64/MemoryAccess_X86_64.cpp:212-247]()

### MemoryAccess Structure Population

The analysis functions populate `MemoryAccess` structures with:

- `accessAddress`: Starting address of the memory access
- `size`: Number of bytes accessed
- `value`: Value read or written (if available)
- `type`: `MEMORY_READ` or `MEMORY_WRITE`
- `flags`: Additional metadata (`MEMORY_UNKNOWN_VALUE`, `MEMORY_MINIMUM_SIZE`, etc.)
- `instAddress`: Address of the instruction that caused the access

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:78-130]()

## Special Case Handling

### REP-Prefixed Instructions

String instructions with REP prefixes receive special handling for variable-length memory accesses:

1. **Begin Address Capture**: Store starting address before execution
2. **End Address Capture**: Store ending address after execution  
3. **Range Calculation**: Calculate total bytes accessed from address difference
4. **Direction Flag Handling**: Account for forward/backward string operations

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:194-209](), [src/Patch/X86_64/MemoryAccess_X86_64.cpp:252-266]()

### Double Read Instructions

Instructions that read from two memory locations (e.g., string comparison operations) generate separate shadow entries for each read:

- First read: `MEM_READ_0_BEGIN_ADDRESS_TAG` → `MEM_READ_0_END_ADDRESS_TAG`
- Second read: `MEM_READ_1_BEGIN_ADDRESS_TAG` → `MEM_READ_1_END_ADDRESS_TAG`

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:254-266](), [src/Patch/X86_64/MemoryAccess_X86_64.cpp:268-289]()

### Value Extraction Limitations

The system handles cases where memory values cannot be extracted:

- **Large accesses**: Values larger than register size (`> sizeof(rword)`) are marked as unknown
- **Disabled feature**: `OPT_DISABLE_MEMORYACCESS_VALUE` option bypasses value extraction
- **Complex operations**: Some instruction types don't support value extraction

**Sources:** [src/Patch/X86_64/PatchGenerator_X86_64.cpp:339-345](), [src/Patch/X86_64/MemoryAccess_X86_64.cpp:107-113]()

## Integration with Instrumentation Rules

The memory access system integrates with QBDI's rule-based instrumentation through specialized `InstrRule` implementations:

```mermaid
graph LR
    subgraph "Instrumentation Rules"
        getInstrRuleMemAccessRead["getInstrRuleMemAccessRead()<br/>Read access rules"]
        getInstrRuleMemAccessWrite["getInstrRuleMemAccessWrite()<br/>Write access rules"]
    end
    
    subgraph "Conditions"
        DoesReadAccess["DoesReadAccess<br/>Condition check"]
        DoesWriteAccess["DoesWriteAccess<br/>Condition check"]
    end
    
    subgraph "Patch Generators"
        generatePreReadInstrumentPatch["generatePreReadInstrumentPatch"]
        generatePostReadInstrumentPatch["generatePostReadInstrumentPatch"]
        generatePreWriteInstrumentPatch["generatePreWriteInstrumentPatch"]
        generatePostWriteInstrumentPatch["generatePostWriteInstrumentPatch"]
    end
    
    getInstrRuleMemAccessRead --> DoesReadAccess
    getInstrRuleMemAccessWrite --> DoesWriteAccess
    DoesReadAccess --> generatePreReadInstrumentPatch
    DoesReadAccess --> generatePostReadInstrumentPatch
    DoesWriteAccess --> generatePreWriteInstrumentPatch
    DoesWriteAccess --> generatePostWriteInstrumentPatch
```

**Sources:** [src/Patch/X86_64/MemoryAccess_X86_64.cpp:401-419]()

---

# Page: Instruction Analysis

# Instruction Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/QBDI/InstAnalysis.h](include/QBDI/InstAnalysis.h)
- [src/Patch/InstrRule.cpp](src/Patch/InstrRule.cpp)
- [src/Patch/InstrRule.h](src/Patch/InstrRule.h)
- [src/Utility/InstAnalysis.cpp](src/Utility/InstAnalysis.cpp)
- [src/Utility/InstAnalysis_prive.h](src/Utility/InstAnalysis_prive.h)
- [src/fridaStubs.cpp](src/fridaStubs.cpp)
- [tools/frida-qbdi.js](tools/frida-qbdi.js)
- [tools/pyqbdi/binding/InstAnalysis.cpp](tools/pyqbdi/binding/InstAnalysis.cpp)

</details>



The Instruction Analysis system provides comprehensive analysis capabilities for individual instructions during dynamic binary instrumentation. This system extracts detailed information about instructions including their operands, memory access patterns, control flow effects, and architectural details. The analysis results are used throughout QBDI for instrumentation decisions, callback implementations, and providing rich information to users.

For information about memory access tracking specifically, see [Memory Access Instrumentation](#2.3). For details about the callback system that consumes analysis results, see [Callback System](#2.2).

## Core Data Structures

The instruction analysis system is built around two primary data structures that capture comprehensive information about instructions and their operands.

### InstAnalysis Structure

The `InstAnalysis` structure serves as the main container for all instruction analysis results. It contains multiple categories of information that can be selectively populated based on the requested analysis type.

```mermaid
graph TB
    subgraph "InstAnalysis Structure"
        IA["InstAnalysis"]
        
        subgraph "ANALYSIS_INSTRUCTION"
            BasicInfo["mnemonic<br/>address<br/>instSize<br/>cpuMode"]
            ControlFlow["affectControlFlow<br/>isBranch<br/>isCall<br/>isReturn"]
            Properties["isCompare<br/>isPredicable<br/>isMoveImm"]
            MemoryInfo["mayLoad<br/>mayStore<br/>loadSize<br/>storeSize"]
            Condition["condition"]
        end
        
        subgraph "ANALYSIS_DISASSEMBLY"
            Disasm["disassembly"]
        end
        
        subgraph "ANALYSIS_OPERANDS"
            OpInfo["flagsAccess<br/>numOperands<br/>operands[]"]
        end
        
        subgraph "ANALYSIS_SYMBOL"
            SymInfo["symbolName<br/>symbolOffset<br/>moduleName"]
        end
        
        subgraph "ANALYSIS_JIT"
            JITInfo["patchAddress<br/>patchSize<br/>patchInstOffset<br/>patchInstSize"]
        end
    end
    
    IA --> BasicInfo
    IA --> ControlFlow
    IA --> Properties
    IA --> MemoryInfo
    IA --> Condition
    IA --> Disasm
    IA --> OpInfo
    IA --> SymInfo
    IA --> JITInfo
```

**InstAnalysis Data Categories**
- Basic instruction information (address, size, mnemonic)
- Control flow properties (branch, call, return behavior)
- Memory access characteristics (load/store detection and sizes)
- Conditional execution information
- Human-readable disassembly
- Detailed operand analysis
- Symbol and module information
- JIT compilation details

Sources: [include/QBDI/InstAnalysis.h:129-196]()

### OperandAnalysis Structure

Each instruction operand gets its own `OperandAnalysis` structure containing detailed information about the operand's type, value, and register usage patterns.

```mermaid
graph TB
    subgraph "OperandAnalysis Structure"
        OA["OperandAnalysis"]
        
        subgraph "Common Fields"
            Type["type: OperandType<br/>(INVALID/IMM/GPR/PRED/FPR/SEG)"]
            Flag["flag: OperandFlag<br/>(ADDR/PCREL/UNDEFINED_EFFECT/IMPLICIT)"]
            Value["value: sword<br/>(immediate value or register ID)"]
            Size["size: uint8_t<br/>(operand size in bytes)"]
        end
        
        subgraph "Register-Specific Fields"
            RegOff["regOff: uint8_t<br/>(sub-register offset in bits)"]
            RegCtxIdx["regCtxIdx: int16_t<br/>(index in VM state)"]
            RegName["regName: const char*<br/>(register name string)"]
            RegAccess["regAccess: RegisterAccessType<br/>(READ/WRITE/READ_WRITE)"]
        end
    end
    
    OA --> Type
    OA --> Flag
    OA --> Value
    OA --> Size
    OA --> RegOff
    OA --> RegCtxIdx
    OA --> RegName
    OA --> RegAccess
```

**Operand Categories**
- **OPERAND_IMM**: Immediate values embedded in the instruction
- **OPERAND_GPR**: General-purpose register operands
- **OPERAND_FPR**: Floating-point register operands
- **OPERAND_PRED**: Predicate operands (ARM conditional execution)
- **OPERAND_SEG**: Segment registers or unsupported register types
- **OPERAND_INVALID**: Invalid or unrecognized operands

Sources: [include/QBDI/InstAnalysis.h:100-111](), [include/QBDI/InstAnalysis.h:70-79]()

## Analysis Types and Capabilities

The instruction analysis system supports different levels of analysis that can be requested individually or in combination using the `AnalysisType` bitmask.

### Analysis Type Hierarchy

```mermaid
graph TB
    subgraph "AnalysisType Flags"
        AT["AnalysisType (Bitmask)"]
        
        INST["ANALYSIS_INSTRUCTION<br/>(0x1)<br/>Basic instruction properties"]
        DISASM["ANALYSIS_DISASSEMBLY<br/>(0x2)<br/>Human-readable assembly"]
        OPERANDS["ANALYSIS_OPERANDS<br/>(0x4)<br/>Detailed operand analysis"]
        SYMBOL["ANALYSIS_SYMBOL<br/>(0x8)<br/>Symbol resolution"]
        JIT["ANALYSIS_JIT<br/>(0x10)<br/>JIT compilation info"]
        
        AT --> INST
        AT --> DISASM
        AT --> OPERANDS
        AT --> SYMBOL
        AT --> JIT
    end
    
    subgraph "Implementation"
        Main["analyzeInstMetadata()"]
        Cached["getCachedInstAnalysis()"]
        JITFunc["getJITInstAnalysis()"]
    end
    
    INST --> Main
    DISASM --> Main
    OPERANDS --> Main
    SYMBOL --> Main
    JIT --> JITFunc
```

**Analysis Workflow**
1. **Request Analysis**: Specify desired analysis types via bitmask
2. **Check Cache**: Existing analysis results are cached and reused
3. **Generate Missing**: Only compute analysis types not already available
4. **Populate Results**: Fill `InstAnalysis` structure with requested information

Sources: [include/QBDI/InstAnalysis.h:115-123](), [src/Utility/InstAnalysis.cpp:471-578]()

### Operand Analysis Process

The operand analysis subsystem performs detailed examination of each instruction operand, handling architecture-specific quirks and register mappings.

```mermaid
graph TB
    subgraph "Operand Analysis Pipeline"
        Start["Instruction Operands"]
        
        subgraph "Per-Operand Analysis"
            CheckType["Check Operand Type<br/>(Register/Immediate)"]
            RegAnalysis["analyseRegister()<br/>Map to VM context"]
            ImmAnalysis["Process Immediate<br/>Extract value & size"]
            FlagCheck["Check Flag Operands<br/>(Architecture-specific)"]
        end
        
        subgraph "Register Processing"
            GPRMap["Map to GPR context<br/>getGPRPosition()"]
            FPRMap["Map to FPR context<br/>FPR_ID lookup"]
            SegMap["Handle segment registers<br/>SEG_ID array"]
            PackedReg["Handle packed registers<br/>breakPackedRegister()"]
        end
        
        subgraph "Implicit Analysis"
            ImplicitDefs["Analyze implicit defs<br/>(desc.implicit_defs)"]
            ImplicitUses["Analyze implicit uses<br/>(desc.implicit_uses)"]
            FlagAccess["Determine flag access<br/>isFlagRegister()"]
            Merge["tryMergeCurrentRegister()<br/>Combine duplicate operands"]
        end
        
        Result["OperandAnalysis[]<br/>Complete operand information"]
    end
    
    Start --> CheckType
    CheckType --> RegAnalysis
    CheckType --> ImmAnalysis
    RegAnalysis --> GPRMap
    RegAnalysis --> FPRMap
    RegAnalysis --> SegMap
    RegAnalysis --> PackedReg
    RegAnalysis --> FlagCheck
    
    GPRMap --> ImplicitDefs
    FPRMap --> ImplicitDefs
    ImplicitDefs --> ImplicitUses
    ImplicitUses --> FlagAccess
    FlagAccess --> Merge
    Merge --> Result
```

**Key Analysis Functions**
- `analyseOperands()`: Main operand analysis entry point
- `analyseRegister()`: Maps LLVM register IDs to QBDI context
- `analyseImplicitRegisters()`: Handles implicit register usage
- `breakPackedRegister()`: Splits packed registers into components

Sources: [src/Utility/InstAnalysis.cpp:264-453](), [src/Utility/InstAnalysis.cpp:71-149]()

## API and Usage Patterns

The instruction analysis system provides multiple API entry points for different use cases, from basic cached lookups to comprehensive on-demand analysis.

### VM API Methods

```mermaid
graph LR
    subgraph "VM Analysis API"
        VM["QBDI::VM"]
        
        GetInst["getInstAnalysis()<br/>Current instruction analysis"]
        GetCached["getCachedInstAnalysis()<br/>Lookup by address"]
        GetJIT["getJITInstAnalysis()<br/>Include JIT information"]
        
        VM --> GetInst
        VM --> GetCached
        VM --> GetJIT
    end
    
    subgraph "C API Bindings"
        CAPI["qbdi_* functions"]
        
        CGetInst["qbdi_getInstAnalysis()"]
        CGetCached["qbdi_getCachedInstAnalysis()"]
        CGetJIT["qbdi_getJITInstAnalysis()"]
        
        CAPI --> CGetInst
        CAPI --> CGetCached
        CAPI --> CGetJIT
    end
    
    subgraph "Language Bindings"
        Python["PyQBDI"]
        JavaScript["Frida-QBDI"]
        
        Python --> CAPI
        JavaScript --> CAPI
    end
    
    GetInst -.-> CGetInst
    GetCached -.-> CGetCached
    GetJIT -.-> CGetJIT
```

**API Usage Patterns**
- **Current Instruction**: `getInstAnalysis()` during callback execution
- **Address Lookup**: `getCachedInstAnalysis()` for specific addresses
- **JIT Information**: `getJITInstAnalysis()` includes patch details
- **Cross-Language**: All APIs available through C, Python, and JavaScript bindings

Sources: [tools/frida-qbdi.js:318-320](), [src/fridaStubs.cpp:87-122]()

### InstrRule Integration

The instruction analysis system integrates deeply with the instrumentation rule system, providing analysis results for rule decision-making and callback implementation.

```mermaid
graph TB
    subgraph "InstrRule Analysis Integration"
        Rule["InstrRuleUser"]
        Meta["InstMetadata"]
        Analysis["analyzeInstMetadata()"]
        Result["InstAnalysis*"]
        
        subgraph "Callback Generation"
            CBK["InstrRuleCallback"]
            DataCBK["InstrRuleDataCBK[]"]
            Generator["getCallbackGenerator()"]
        end
        
        subgraph "Usage Context"
            PreInst["PREINST callbacks"]
            PostInst["POSTINST callbacks"]
            Priority["Priority-based ordering"]
        end
    end
    
    Rule --> Meta
    Meta --> Analysis
    Analysis --> Result
    Result --> CBK
    CBK --> DataCBK
    DataCBK --> Generator
    Generator --> PreInst
    Generator --> PostInst
    PreInst --> Priority
    PostInst --> Priority
```

**InstrRule Analysis Flow**
1. `InstrRuleUser` receives `InstMetadata` for current instruction
2. `analyzeInstMetadata()` generates requested analysis types
3. User callback receives `InstAnalysis*` with results
4. Callback returns `InstrRuleDataCBK[]` for instrumentation
5. Generated callbacks execute with analysis context

Sources: [src/Patch/InstrRule.cpp:221-262](), [src/Patch/InstrRule.h:219-246]()

## Architecture-Specific Handling

The instruction analysis system handles architecture-specific details through a plugin-based approach, with common functionality in the base system and architecture-specific extensions.

### Register Mapping System

```mermaid
graph TB
    subgraph "Architecture-Specific Register Handling"
        LLVMReg["LLVM Register ID<br/>(RegLLVM)"]
        
        subgraph "GPR Mapping"
            GPRPos["getGPRPosition()<br/>Find GPR array index"]
            GPRArray["GPR_ID[]<br/>Architecture register array"]
            SubReg["Sub-register handling<br/>getRegisterBaseOffset()"]
        end
        
        subgraph "FPR Mapping"
            FPRMap["FPR_ID map<br/>LLVM ID → Context index"]
            FPRSize["getRegisterSize()<br/>Register size calculation"]
        end
        
        subgraph "Special Registers"
            FlagReg["isFlagRegister()<br/>Flag register detection"]
            SegReg["SEG_ID[]<br/>Segment registers"]
            PackedReg["Packed register support<br/>getRegisterPacked()"]
        end
        
        ContextIdx["regCtxIdx<br/>VM context index"]
    end
    
    LLVMReg --> GPRPos
    LLVMReg --> FPRMap
    LLVMReg --> FlagReg
    LLVMReg --> SegReg
    
    GPRPos --> GPRArray
    GPRArray --> SubReg
    SubReg --> ContextIdx
    
    FPRMap --> FPRSize
    FPRSize --> ContextIdx
    
    FlagReg --> ContextIdx
    SegReg --> ContextIdx
    PackedReg --> ContextIdx
```

**Architecture-Specific Components**
- **Register Arrays**: `GPR_ID[]`, `FPR_ID`, `SEG_ID[]` define register mappings
- **Flag Handling**: `isFlagRegister()` identifies flag register usage
- **Packed Registers**: Support for multi-component register operands
- **Sub-registers**: Handling of partial register access (e.g., AL, AH, AX, EAX, RAX)

Sources: [src/Utility/InstAnalysis.cpp:56-69](), [src/Utility/InstAnalysis.cpp:87-107]()

### Condition Analysis

Architecture-specific condition code analysis provides unified condition representation across different instruction sets.

```mermaid
graph LR
    subgraph "Condition Analysis"
        LLVMCond["LLVM Condition Code"]
        Analyze["analyseCondition()"]
        QBDICond["QBDI ConditionType"]
        
        subgraph "Condition Types"
            None["CONDITION_NONE<br/>Unconditional"]
            Equality["CONDITION_EQUALS<br/>CONDITION_NOT_EQUALS"]
            Comparison["CONDITION_ABOVE<br/>CONDITION_BELOW<br/>CONDITION_GREAT<br/>CONDITION_LESS"]
            Arithmetic["CONDITION_OVERFLOW<br/>CONDITION_SIGN<br/>CONDITION_EVEN"]
        end
        
        LLVMCond --> Analyze
        Analyze --> QBDICond
        QBDICond --> None
        QBDICond --> Equality
        QBDICond --> Comparison
        QBDICond --> Arithmetic
    end
```

**Condition Processing**
- Converts architecture-specific condition codes to unified `ConditionType`
- Handles conditional execution (ARM) and conditional branches (x86)
- Provides consistent condition representation across architectures

Sources: [src/Utility/InstAnalysis_prive.h:58-59]()

## Language Bindings and Structure Access

The instruction analysis system provides comprehensive language bindings that expose the full analysis capabilities across C++, C, Python, and JavaScript environments.

### Structure Description System

```mermaid
graph TB
    subgraph "Cross-Language Structure Access"
        CStruct["C Structures<br/>InstAnalysis<br/>OperandAnalysis"]
        
        subgraph "Structure Descriptors"
            InstDesc["qbdi_getInstAnalysisStructDesc()<br/>Field offsets and sizes"]
            OpDesc["qbdi_getOperandAnalysisStructDesc()<br/>Operand structure layout"]
            MemDesc["qbdi_getMemoryAccessStructDesc()<br/>Memory access layout"]
            VMDesc["qbdi_getVMStateStructDesc()<br/>VM state layout"]
        end
        
        subgraph "Language Bindings"
            Python["Python: pyqbdi<br/>Property-based access"]
            JavaScript["JavaScript: frida-qbdi<br/>Dynamic structure parsing"]
            CWrapper["C API: qbdi_*<br/>Direct structure access"]
        end
    end
    
    CStruct --> InstDesc
    CStruct --> OpDesc
    CStruct --> MemDesc
    CStruct --> VMDesc
    
    InstDesc --> Python
    InstDesc --> JavaScript
    InstDesc --> CWrapper
    
    OpDesc --> Python
    OpDesc --> JavaScript
    
    MemDesc --> JavaScript
    VMDesc --> JavaScript
```

**Cross-Language Access Patterns**
- **C++**: Direct structure member access
- **C API**: Structure pointers with accessor functions
- **Python**: Property-based access with automatic type conversion
- **JavaScript**: Dynamic structure parsing using offset descriptors

Sources: [src/fridaStubs.cpp:34-122](), [tools/pyqbdi/binding/InstAnalysis.cpp:25-44](), [tools/frida-qbdi.js:1094-1100]()

### Python Integration

The Python bindings provide a clean object-oriented interface with automatic handling of analysis type dependencies and optional field access.

```python
# Example Python usage patterns
analysis = vm.getInstAnalysis(ANALYSIS_INSTRUCTION | ANALYSIS_OPERANDS)

if analysis.mnemonic:  # Only available if ANALYSIS_INSTRUCTION requested
    print(f"Instruction: {analysis.mnemonic}")

if analysis.operands:  # Only available if ANALYSIS_OPERANDS requested
    for op in analysis.operands:
        if op.type == OPERAND_GPR:
            print(f"Register: {op.regName} (access: {op.regAccess})")
```

Sources: [tools/pyqbdi/binding/InstAnalysis.cpp:156-376]()

### JavaScript Integration

The JavaScript bindings provide comprehensive structure parsing and type conversion for use within Frida instrumentation scripts.

```javascript
// Example JavaScript usage patterns
var analysis = vm.getInstAnalysis(AnalysisType.ANALYSIS_INSTRUCTION | AnalysisType.ANALYSIS_OPERANDS);

if (analysis.mnemonic) {
    console.log("Instruction: " + analysis.mnemonic);
}

if (analysis.operands) {
    for (var i = 0; i < analysis.operands.length; i++) {
        var op = analysis.operands[i];
        if (op.type === OperandType.OPERAND_GPR) {
            console.log("Register: " + op.regName + " (access: " + op.regAccess + ")");
        }
    }
}
```

Sources: [tools/frida-qbdi.js:770-791](), [tools/frida-qbdi.js:1094-1143]()

---

# Page: Architecture-Specific Implementation

# Architecture-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Patch/AARCH64/PatchGenerator_AARCH64.cpp](src/Patch/AARCH64/PatchGenerator_AARCH64.cpp)
- [src/Patch/AARCH64/PatchRuleAssembly_AARCH64.cpp](src/Patch/AARCH64/PatchRuleAssembly_AARCH64.cpp)
- [src/Patch/ARM/PatchGenerator_ARM.cpp](src/Patch/ARM/PatchGenerator_ARM.cpp)
- [src/Patch/ARM/PatchRuleAssembly_ARM.cpp](src/Patch/ARM/PatchRuleAssembly_ARM.cpp)
- [src/Patch/X86_64/Layer2_X86_64.cpp](src/Patch/X86_64/Layer2_X86_64.cpp)
- [src/Patch/X86_64/Layer2_X86_64.h](src/Patch/X86_64/Layer2_X86_64.h)
- [src/Patch/X86_64/RelocatableInst_X86_64.h](src/Patch/X86_64/RelocatableInst_X86_64.h)
- [test/API/AARCH64/VMTest_AARCH64_LocalMonitor.cpp](test/API/AARCH64/VMTest_AARCH64_LocalMonitor.cpp)
- [test/Patch/ARM/ComparedExecutor_ARM.cpp](test/Patch/ARM/ComparedExecutor_ARM.cpp)
- [test/Patch/ARM/ComparedExecutor_Thumb.cpp](test/Patch/ARM/ComparedExecutor_Thumb.cpp)

</details>



This document covers QBDI's architecture-specific implementation components that enable dynamic binary instrumentation across different CPU architectures. It focuses on the low-level platform-specific code that handles instruction patching, code generation, and execution control for x86/x64, ARM, and AArch64 platforms.

For information about the high-level Engine and ExecBlockManager components that coordinate with these architecture-specific implementations, see [Engine and ExecBlockManager](#2.1). For details about the callback system that these implementations support, see [Callback System](#2.2).

## Architecture Abstraction Layer

QBDI provides a unified interface for dynamic binary instrumentation while supporting multiple CPU architectures through a well-defined abstraction layer. Each architecture implements a set of core components that handle the specifics of instruction analysis, patch generation, and code execution.

### Core Architecture Components

```mermaid
graph TB
    subgraph "Architecture-Independent Layer"
        Engine["Engine<br/>Core DBI Logic"]
        Patch["Patch<br/>Instrumentation Unit"]
        TempManager["TempManager<br/>Register Allocation"]
    end
    
    subgraph "Architecture-Specific Layer"
        PatchGen["PatchGenerator<br/>Instruction Patching"]
        Layer2["Layer2 Functions<br/>Low-level Instructions"]
        RelocInst["RelocatableInst<br/>Relocatable Code"]
        InstInfo["InstInfo<br/>Instruction Analysis"]
        MemAccess["MemoryAccess<br/>Memory Operation Analysis"]
    end
    
    subgraph "X86/X64 Implementation"
        X86PatchGen["PatchGenerator_X86_64"]
        X86Layer2["Layer2_X86_64"]
        X86Reloc["RelocatableInst_X86_64"]
        X86InstInfo["InstInfo_X86_64"]
    end
    
    subgraph "ARM Implementation"
        ARMPatchGen["PatchGenerator_ARM"]
        ARMLayer2["Layer2_ARM"]
        ARMReloc["RelocatableInst_ARM"]
        ARMInstInfo["InstInfo_ARM"]
    end
    
    subgraph "AArch64 Implementation"
        AArch64PatchGen["PatchGenerator_AARCH64"]
        AArch64Layer2["Layer2_AARCH64"]
        AArch64Reloc["RelocatableInst_AARCH64"]
        AArch64InstInfo["InstInfo_AARCH64"]
    end
    
    Engine --> Patch
    Patch --> PatchGen
    Patch --> TempManager
    
    PatchGen --> Layer2
    PatchGen --> RelocInst
    PatchGen --> InstInfo
    PatchGen --> MemAccess
    
    PatchGen -.-> X86PatchGen
    PatchGen -.-> ARMPatchGen
    PatchGen -.-> AArch64PatchGen
    
    Layer2 -.-> X86Layer2
    Layer2 -.-> ARMLayer2
    Layer2 -.-> AArch64Layer2
    
    RelocInst -.-> X86Reloc
    RelocInst -.-> ARMReloc
    RelocInst -.-> AArch64Reloc
    
    InstInfo -.-> X86InstInfo
    InstInfo -.-> ARMInstInfo
    InstInfo -.-> AArch64InstInfo
    
    style Engine fill:#e1f5fe
    style PatchGen fill:#fff3e0
    style X86PatchGen fill:#e8f5e8
    style ARMPatchGen fill:#e8f5e8
    style AArch64PatchGen fill:#e8f5e8
```

Sources: [src/Patch/X86_64/Layer2_X86_64.h:1-194](), [src/Patch/ARM/PatchGenerator_ARM.cpp:1-100](), [src/Patch/AARCH64/PatchGenerator_AARCH64.cpp:1-100]()

## Architecture-Specific Component Types

Each supported architecture implements five core component types that handle different aspects of dynamic instrumentation:

| Component | Purpose | X86/X64 | ARM | AArch64 |
|-----------|---------|---------|-----|---------|
| **PatchGenerator** | Generates instruction patches for specific CPU features | `PatchGenerator_X86_64` | `PatchGenerator_ARM` | `PatchGenerator_AARCH64` |
| **Layer2** | Low-level instruction generation functions | `Layer2_X86_64` | `Layer2_ARM` | `Layer2_AARCH64` |
| **RelocatableInst** | Platform-specific relocatable instruction types | `RelocatableInst_X86_64` | `RelocatableInst_ARM` | `RelocatableInst_AARCH64` |
| **InstInfo** | Instruction analysis and metadata | `InstInfo_X86_64` | `InstInfo_ARM` | `InstInfo_AARCH64` |
| **MemoryAccess** | Memory operation analysis | `MemoryAccess_X86_64` | `MemoryAccess_ARM` | `MemoryAccess_AARCH64` |

### Patch Generation Flow

```mermaid
graph TD
    InstAnalysis["Instruction Analysis<br/>LLVM MCInst"]
    PatchRule["PatchRule<br/>Architecture Rules"]
    PatchGen["PatchGenerator<br/>Architecture-Specific"]
    
    InstAnalysis --> PatchRule
    PatchRule --> PatchGen
    
    subgraph "Architecture-Specific Generation"
        PatchGen --> TempMgr["TempManager<br/>Register Allocation"]
        PatchGen --> Layer2Gen["Layer2 Functions<br/>Instruction Generation"]
        Layer2Gen --> RelocInst["RelocatableInst<br/>Relocatable Code"]
    end
    
    subgraph "Code Output"
        RelocInst --> ExecBlock["ExecBlock<br/>JIT Code Container"]
        ExecBlock --> NativeCode["Native Machine Code"]
    end
    
    TempMgr --> Layer2Gen
    
    style InstAnalysis fill:#e1f5fe
    style PatchGen fill:#fff3e0
    style ExecBlock fill:#e8f5e8
```

Sources: [src/Patch/ARM/PatchGenerator_ARM.cpp:41-100](), [src/Patch/AARCH64/PatchGenerator_AARCH64.cpp:40-100]()

## X86/X64 Implementation

The x86/x64 implementation provides comprehensive support for both 32-bit and 64-bit x86 architectures, handling complex addressing modes, segment registers, and architecture-specific features.

### X86/X64 Layer2 Functions

The `Layer2_X86_64` component provides low-level instruction generation functions that create LLVM `MCInst` objects for x86/x64 instructions:

```cpp
// Register-to-register moves
llvm::MCInst mov32rr(RegLLVM dst, RegLLVM src);
llvm::MCInst mov64rr(RegLLVM dst, RegLLVM src);

// Memory operations with complex addressing
llvm::MCInst mov64rm(RegLLVM dst, RegLLVM base, rword scale, 
                     RegLLVM offset, rword displacement, RegLLVM seg);

// Stack operations
llvm::MCInst push64r(RegLLVM reg);
llvm::MCInst pop64r(RegLLVM reg);
```

The implementation includes high-level wrapper functions that handle instruction size calculation and relocation:

- `Pushr()` and `Popr()` - Stack manipulation with size awareness
- `Fxsave()` and `Fxrstor()` - FPU state management
- `JmpM()` - Indirect jumps with proper relocation

Sources: [src/Patch/X86_64/Layer2_X86_64.cpp:32-757](), [src/Patch/X86_64/Layer2_X86_64.h:35-194]()

### X86/X64 Relocatable Instructions

The x86/x64 architecture defines several specialized relocatable instruction types:

- **`NoRelocSized`** - Instructions with known size that need no relocation
- **`EpilogueJump`** - Jumps to epilogue code with address resolution
- **`DataBlockRel`** - PC-relative data block access (x64 mode)
- **`DataBlockAbsRel`** - Absolute data block access (x86 mode)

```cpp
class DataBlockRel : public AutoClone<RelocatableInst, DataBlockRel> {
  llvm::MCInst inst;
  unsigned int opn;  // Operand number to patch
  rword offset;      // Offset into data block
  int size;          // Instruction size
};
```

Sources: [src/Patch/X86_64/RelocatableInst_X86_64.h:35-111]()

## ARM Implementation

The ARM implementation supports both ARM and Thumb instruction sets, handling mode switching, conditional execution, and ARM-specific features like exclusive memory operations.

### ARM Patch Generation

ARM patch generation handles complex scenarios like conditional execution and mode switching. Key generators include:

- **`WritePC`** - Handles PC writes with proper mode bit handling for different ARM versions
- **`SetExchange`** - Manages ARM/Thumb mode transitions
- **`GetPCOffset`** - Calculates PC-relative addresses with alignment considerations
- **`LDMPatchGen`** - Specialized handling for Load Multiple instructions with PC

```cpp
RelocatableInst::UniquePtrVec
WritePC::generate(const Patch &patch, TempManager &temp_manager) const {
  CPUMode cpumode = patch.llvmcpu->getCPUMode();
  bool forceThumb = false;
  bool forceARM = false;
  
  switch (patch.metadata.inst.getOpcode()) {
    case llvm::ARM::LDMIA:
    case llvm::ARM::LDRi12:
      if (patch.llvmcpu->hasOptions(Options::OPT_ARMv4_bit)) {
        // Handle ARMv4 mode bit requirements
      }
      break;
  }
}
```

Sources: [src/Patch/ARM/PatchGenerator_ARM.cpp:104-280]()

### ARM Instruction Analysis

ARM instruction analysis must handle the complexity of conditional execution, where most instructions can be conditionally executed based on processor flags:

```cpp
const Or PCInst1OpDest(conv_unique<PatchCondition>(
    OpIs::unique(llvm::ARM::LDR_PRE_IMM),
    OpIs::unique(llvm::ARM::LDR_POST_IMM),
    OpIs::unique(llvm::ARM::MOVi)
));
```

Sources: [src/Patch/ARM/PatchRuleAssembly_ARM.cpp:42-100]()

## AArch64 Implementation

The AArch64 implementation provides support for the 64-bit ARM architecture, including advanced features like pointer authentication, branch target identification, and exclusive memory operations.

### AArch64 Patch Generation

AArch64 patch generation includes specialized handling for modern ARM features:

- **`SimulateLink`** - Handles link register setup for function calls
- **`GetPCOffset`** - PC-relative address calculation with page alignment for `ADRP`
- **`GetAddrAuth`** - Pointer authentication handling with bypass options
- **`CondExclusifLoad`** - Local monitor simulation for exclusive operations

```cpp
RelocatableInst::UniquePtrVec
GetPCOffset::generate(const Patch &patch, TempManager &temp_manager) const {
  switch (inst.getOpcode()) {
    case llvm::AArch64::ADRP:
      imm = imm * 0x1000;  // Page-aligned addressing
      real_addr = patch.metadata.address & ~(0xFFFllu);
      break;
    case llvm::AArch64::B:
    case llvm::AArch64::BL:
      imm = imm * 4;  // Instruction-aligned branches
      break;
  }
}
```

Sources: [src/Patch/AARCH64/PatchGenerator_AARCH64.cpp:101-185]()

### AArch64 Exclusive Memory Operations

AArch64 implements a sophisticated local monitor simulation for exclusive memory operations, which is crucial for proper synchronization primitive handling:

```cpp
RelocatableInst::UniquePtrVec
CondExclusifLoad::generate(const Patch &patch, TempManager &temp_manager) const {
  static constexpr int JUMP_OFFSET = 12;
  
  // Load enable flag from local monitor
  p.push_back(Ldr(tmpReg, Offset(offsetof(Context, gprState.localMonitor.enable))));
  
  // Conditional jump if monitor not in exclusive mode
  p.push_back(Cbz(tmpReg, Constant(JUMP_OFFSET)));
  
  // Perform exclusive load simulation
  p.push_back(Ldr(tmpReg, Offset(offsetof(Context, gprState.localMonitor.addr))));
  p.push_back(Ldxrb(tmpReg, tmpReg));
}
```

Sources: [src/Patch/AARCH64/PatchGenerator_AARCH64.cpp:200-226]()

## Architecture Testing Framework

QBDI includes comprehensive testing for architecture-specific implementations through compared execution testing, where instrumented and native execution results are validated.

### Compared Execution Testing

Each architecture implements a `ComparedExecutor` that can execute the same code both natively and through QBDI instrumentation:

```mermaid
graph LR
    TestCode["Test Assembly Code"]
    
    TestCode --> NativeExec["Native Execution<br/>realExec()"]
    TestCode --> InstrExec["Instrumented Execution<br/>jitExec()"]
    
    NativeExec --> NativeState["Native CPU State"]
    InstrExec --> InstrState["Instrumented CPU State"]
    
    NativeState --> Compare["State Comparison<br/>Validation"]
    InstrState --> Compare
    
    Compare --> Result["Test Result<br/>Pass/Fail"]
    
    style TestCode fill:#e1f5fe
    style Compare fill:#fff3e0
    style Result fill:#e8f5e8
```

### Architecture-Specific Test Cases

The testing framework includes architecture-specific test cases that validate proper handling of:

**ARM Tests:**
- Register shuffling and stack operations
- Conditional branching and execution
- Load/Store Multiple (LDM/STM) instructions
- Exclusive memory operations (LDREX/STREX)

**AArch64 Tests:**
- Local monitor exclusive operations
- Pointer authentication bypass
- Branch target identification
- System call handling

**X86/X64 Tests:**
- Complex addressing modes
- Segment register handling
- FPU state management
- Architecture-specific instruction variants

Sources: [test/Patch/ARM/ComparedExecutor_ARM.cpp:26-157](), [test/Patch/ARM/ComparedExecutor_Thumb.cpp:26-127](), [test/API/AARCH64/VMTest_AARCH64_LocalMonitor.cpp:25-127]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [package/Readme.txt](package/Readme.txt)

</details>



This page provides an overview of the QuarkslaB Dynamic binary Instrumentation (QBDI) API across different language bindings. QBDI provides a unified API for dynamic binary instrumentation with implementations in C++, C, Python, and JavaScript (via Frida).

For specific implementation details in each language, see:
- [C++ API](#3.1)
- [C API](#3.2)
- [Python API (PyQBDI)](#3.3)
- [Frida JavaScript API](#3.4)

## API Architecture

QBDI follows a layered API approach where the C++ API serves as the foundation, with other language bindings built on top of it.

**QBDI API Architecture**

```mermaid
flowchart TD
    subgraph "Core Implementation"
        QBDI_VM["QBDI::VM"]
        QBDI_Engine["QBDI::Engine"]
    end
    
    subgraph "Language Bindings"
        C_API["C API (qbdi_*)"]
        PyQBDI_VM["pyqbdi.VM"]
        Frida_VM["VM (Frida)"]
    end
    
    QBDI_VM --> C_API
    QBDI_VM --> PyQBDI_VM
    QBDI_VM --> Frida_VM
    
    subgraph "Core Methods"
        getGPRState["getGPRState()"]
        addInstrumentedRange["addInstrumentedRange()"]
        addCodeCB["addCodeCB()"]
        getInstAnalysis["getInstAnalysis()"]
        run["run()"]
    end
    
    C_API -.-> getGPRState
    C_API -.-> addInstrumentedRange
    C_API -.-> addCodeCB
    C_API -.-> getInstAnalysis
    C_API -.-> run
    
    PyQBDI_VM -.-> getGPRState
    PyQBDI_VM -.-> addInstrumentedRange
    PyQBDI_VM -.-> addCodeCB
    PyQBDI_VM -.-> getInstAnalysis
    PyQBDI_VM -.-> run
    
    Frida_VM -.-> getGPRState
    Frida_VM -.-> addInstrumentedRange
    Frida_VM -.-> addCodeCB
    Frida_VM -.-> getInstAnalysis
    Frida_VM -.-> run
```

Sources: [docs/source/api_cpp.rst:12-16](). [docs/source/api_c.rst:8-32](). [docs/source/api_js.rst:18-32](). [docs/source/api_pyqbdi.rst:20-32]().

## Common API Components

All language bindings share the following core components:

### VM (Virtual Machine)

The VM is the central component of QBDI, managing the instrumentation state and execution flow.

```mermaid
classDiagram
    class VM {
        +getGPRState()
        +getFPRState()
        +setGPRState()
        +setFPRState()
        +addInstrumentedRange()
        +removeInstrumentedRange()
        +run()
        +call()
        +addCodeCB()
        +addMemAccessCB()
        +getInstAnalysis()
    }
```

Sources: [docs/source/api_cpp.rst:12-16]().

Each language binding provides access to the VM, but with syntax appropriate to the language:

| API | VM Initialization |
|-----|------------------|
| C++ | `QBDI::VM vm;` |
| C | `VMInstanceRef vm; qbdi_initVM(&vm, NULL, NULL);` |
| Python | `vm = pyqbdi.VM()` |
| JavaScript | `var vm = new VM();` |

Sources: [docs/source/api_cpp.rst:12-16](). [docs/source/api_c.rst:23-32](). [docs/source/api_js.rst:18-25](). [docs/source/api_pyqbdi.rst:20-32]().

### State Management

QBDI provides access to the CPU state through two structures:

1. `GPRState` - General Purpose Registers
2. `FPRState` - Floating Point Registers

```mermaid
flowchart LR
    subgraph "VM State"
        GPR["GPRState\n(General Purpose Registers)"]
        FPR["FPRState\n(Floating Point Registers)"]
    end
    
    subgraph "Access Methods"
        GetGPR["getGPRState()"]
        SetGPR["setGPRState()"]
        GetFPR["getFPRState()"]
        SetFPR["setFPRState()"]
    end
    
    GetGPR --> GPR
    GPR --> SetGPR
    GetFPR --> FPR
    FPR --> SetFPR
```

Sources: [docs/source/api_cpp.rst:25-40](). [docs/source/api_c.rst:42-63](). [docs/source/api_js.rst:33-56](). [docs/source/api_pyqbdi.rst:33-48]().

### Instrumentation Range Management

Methods to define which code ranges should be instrumented:

| Function | Description |
|----------|-------------|
| `addInstrumentedRange` | Add specific address range to instrument |
| `addInstrumentedModule` | Add all executable code in a module |
| `addInstrumentedModuleFromAddr` | Add module containing a specific address |
| `instrumentAllExecutableMaps` | Instrument all executable memory regions |
| `removeInstrumentedRange` | Remove a previously added range |
| `removeAllInstrumentedRanges` | Clear all instrumentation ranges |

Sources: [docs/source/api_cpp.rst:42-68](). [docs/source/api_c.rst:65-99](). [docs/source/api_js.rst:58-83](). [docs/source/api_pyqbdi.rst:50-75]().

### Callback System

Callbacks are the primary mechanism for instrumenting code. QBDI provides several types of callbacks:

**QBDI Callback System**

```mermaid
flowchart TD
    subgraph "Callback Types"
        InstCallback["InstCallback"]
        VMCallback["VMCallback"]
        InstrRuleCallback["InstrRuleCallback"]
    end
    
    subgraph "InstCallback Registration"
        addCodeCB["addCodeCB()"]
        addCodeAddrCB["addCodeAddrCB()"]
        addCodeRangeCB["addCodeRangeCB()"]
        addMnemonicCB["addMnemonicCB()"]
        addMemAccessCB["addMemAccessCB()"]
        addMemAddrCB["addMemAddrCB()"]
        addMemRangeCB["addMemRangeCB()"]
    end
    
    subgraph "Other Callback Registration"
        addVMEventCB["addVMEventCB()"]
        addInstrRule["addInstrRule()"]
        addInstrRuleRange["addInstrRuleRange()"]
    end
    
    subgraph "Callback Positions"
        PREINST["InstPosition.PREINST"]
        POSTINST["InstPosition.POSTINST"]
    end
    
    addCodeCB --> InstCallback
    addCodeAddrCB --> InstCallback
    addCodeRangeCB --> InstCallback
    addMnemonicCB --> InstCallback
    addMemAccessCB --> InstCallback
    addMemAddrCB --> InstCallback
    addMemRangeCB --> InstCallback
    
    addVMEventCB --> VMCallback
    addInstrRule --> InstrRuleCallback
    addInstrRuleRange --> InstrRuleCallback
    
    InstCallback -.-> PREINST
    InstCallback -.-> POSTINST
```

Sources: [docs/source/api_cpp.rst:72-146](). [docs/source/api_c.rst:103-161](). [docs/source/api_js.rst:87-142](). [docs/source/api_pyqbdi.rst:80-126]().

### Instruction Analysis

QBDI provides facilities to analyze instructions:

```mermaid
flowchart LR
    subgraph "Analysis Types"
        INST["ANALYSIS_INSTRUCTION\n(Basic Information)"]
        DISASM["ANALYSIS_DISASSEMBLY\n(Instruction Text)"]
        OP["ANALYSIS_OPERANDS\n(Operand Details)"]
        SYM["ANALYSIS_SYMBOL\n(Symbol Information)"]
    end
    
    subgraph "Access Methods"
        getInst["getInstAnalysis()"]
        getCached["getCachedInstAnalysis()"]
        getJIT["getJITInstAnalysis()"]
    end
    
    getInst --> INST
    getInst --> DISASM
    getInst --> OP
    getInst --> SYM
    getCached --> INST
    getCached --> DISASM
    getCached --> OP
    getCached --> SYM
    getJIT --> INST
```

Sources: [docs/source/api_cpp.rst:165-176](). [docs/source/api_c.rst:186-199](). [docs/source/api_js.rst:173-184](). [docs/source/api_pyqbdi.rst:134-145]().

### Memory Access Tracking

QBDI can track memory accesses made by instructions:

```mermaid
flowchart TD
    subgraph "Memory Access Types"
        READ["MEMORY_READ"]
        WRITE["MEMORY_WRITE"]
    end
    
    subgraph "Tracking Methods"
        recordMem["recordMemoryAccess()"]
        getInstMem["getInstMemoryAccess()"]
        getBBMem["getBBMemoryAccess()"]
    end
    
    recordMem --> READ
    recordMem --> WRITE
    READ --> getInstMem
    WRITE --> getInstMem
    READ --> getBBMem
    WRITE --> getBBMem
```

Sources: [docs/source/api_cpp.rst:177-185](). [docs/source/api_c.rst:200-213](). [docs/source/api_js.rst:185-194](). [docs/source/api_pyqbdi.rst:147-155]().

## Language Binding Details

### C++ API

The C++ API is the primary and most feature-rich interface to QBDI. It provides a modern C++ interface with:

- Object-oriented design with the `VM` class
- Method chaining
- STL container integration
- Lambda support for callbacks

Example usage pattern:

```cpp
// Initialize VM
QBDI::VM vm;
QBDI::GPRState* state = vm.getGPRState();

// Set up instrumentation
vm.addInstrumentedModule("mymodule");

// Add a callback for all instructions
vm.addCodeCB(QBDI::PREINST, [](QBDI::VMInstanceRef vm, QBDI::GPRState* gprState, QBDI::FPRState* fprState) {
    const QBDI::InstAnalysis* analysis = vm->getInstAnalysis(QBDI::ANALYSIS_INSTRUCTION | QBDI::ANALYSIS_DISASSEMBLY);
    printf("Executing 0x%" PRIRWORD ": %s\n", analysis->address, analysis->disassembly);
    return QBDI::VMAction::CONTINUE;
});

// Run the code
vm.run(startAddress, stopAddress);
```

Sources: [docs/source/api_cpp.rst:1-520]().

### C API

The C API provides a procedural interface to the same functionality with explicit VM instance parameters:

```c
// Initialize VM
VMInstanceRef vm;
qbdi_initVM(&vm, NULL, NULL);
GPRState* state = qbdi_getGPRState(vm);

// Set up instrumentation
qbdi_addInstrumentedModule(vm, "mymodule");

// Add a callback for all instructions
qbdi_addCodeCB(vm, QBDI_PREINST, myCallback, userData, QBDI_PRIORITY_DEFAULT);

// Run the code
qbdi_run(vm, startAddress, stopAddress);
```

Sources: [docs/source/api_c.rst:1-576]().

### Python API (PyQBDI)

PyQBDI provides Python bindings with Pythonic interfaces:

```python
# Initialize VM
vm = pyqbdi.VM()
state = vm.getGPRState()

# Set up instrumentation
vm.addInstrumentedModule("mymodule")

# Add a callback for all instructions
def myCallback(vm, gpr, fpr, data):
    analysis = vm.getInstAnalysis(pyqbdi.ANALYSIS_INSTRUCTION | pyqbdi.ANALYSIS_DISASSEMBLY)
    print(f"Executing 0x{analysis.address:x}: {analysis.disassembly}")
    return pyqbdi.VMAction.CONTINUE

vm.addCodeCB(pyqbdi.PREINST, myCallback, None)

# Run the code
vm.run(startAddress, stopAddress)
```

Sources: [docs/source/api_pyqbdi.rst:1-386]().

### JavaScript API (Frida)

The JavaScript API via Frida provides similar functionality for mobile platforms:

```javascript
// Initialize VM
var vm = new VM();
var state = vm.getGPRState();

// Set up instrumentation
vm.addInstrumentedModule("mymodule");

// Add a callback for all instructions
var mycb = vm.newInstCallback(function(vm, gpr, fpr, data) {
    var analysis = vm.getInstAnalysis(AnalysisType.ANALYSIS_INSTRUCTION | AnalysisType.ANALYSIS_DISASSEMBLY);
    console.log("Executing " + analysis.address.toString(16) + ": " + analysis.disassembly);
    return VMAction.CONTINUE;
});
vm.addCodeCB(InstPosition.PREINST, mycb);

// Run the code
vm.run(startAddress, stopAddress);
```

Sources: [docs/source/api_js.rst:1-640]().

## VM Execution Methods

All API bindings provide methods to execute code under instrumentation:

| Method | Description |
|--------|-------------|
| `run` | Run from a start address until a stop address is reached |
| `call` | Call a function with arguments under instrumentation |
| `callA` | Call with arguments as an array |
| `callV` | Call with a variable argument list |
| `switchStackAndCall` | Call a function with a new stack |

Sources: [docs/source/api_cpp.rst:148-163](). [docs/source/api_c.rst:162-184](). [docs/source/api_js.rst:162-172](). [docs/source/api_pyqbdi.rst:127-133]().

## Callback Contexts

QBDI callbacks are executed in one of two contexts:

```mermaid
flowchart LR
    subgraph "Callback Contexts"
        PREINST["PREINST\n(Before Instruction)"]
        POSTINST["POSTINST\n(After Instruction)"]
    end
    
    subgraph "VM Execution"
        EXEC["Instruction\nExecution"]
    end
    
    PREINST --> EXEC --> POSTINST
```

Sources: [docs/source/api_cpp.rst:320-325](). [docs/source/api_c.rst:354-361]().

## API Options and Configuration

All APIs provide access to configuration options:

| Option | Description |
|--------|-------------|
| `NO_OPT` | Default value with no optimizations |
| `OPT_DISABLE_FPR` | Disable floating-point register operations |
| `OPT_DISABLE_OPTIONAL_FPR` | Disable FPR context switch optimization |
| `OPT_DISABLE_MEMORY_ACCESS_VALUE` | Don't load memory access values |
| `OPT_DISABLE_ERRNO_BACKUP` | Don't save and restore errno |
| `OPT_ATT_SYNTAX` | Use AT&T syntax for disassembly (x86/x86_64) |
| `OPT_ENABLE_FS_GS` | Enable FS/GS segment backup/restore (x86_64) |

Architecture-specific options also exist for ARM, AArch64, and X86/X86_64.

Sources: [docs/source/api_cpp.rst:404-483](). [docs/source/api_c.rst:467-546](). [docs/source/api_js.rst:592-601]().

## Cross-Platform Support

The QBDI API is designed to work across multiple architectures and platforms:

```mermaid
flowchart TD
    subgraph "Common API Interface"
        API["QBDI API"]
    end
    
    subgraph "Architectures"
        X86["X86"]
        X86_64["X86_64"]
        ARM["ARM"]
        AARCH64["AArch64"]
    end
    
    subgraph "Platforms"
        LINUX["Linux"]
        WINDOWS["Windows"]
        MACOS["macOS"]
        ANDROID["Android"]
        IOS["iOS"]
    end
    
    API --> X86
    API --> X86_64
    API --> ARM
    API --> AARCH64
    
    X86 -.-> LINUX
    X86 -.-> WINDOWS
    X86 -.-> MACOS
    
    X86_64 -.-> LINUX
    X86_64 -.-> WINDOWS
    X86_64 -.-> MACOS
    
    ARM -.-> LINUX
    ARM -.-> ANDROID
    
    AARCH64 -.-> LINUX
    AARCH64 -.-> ANDROID
    AARCH64 -.-> IOS
```

Sources: [docs/source/api_cpp.rst:204-242](). [docs/source/api_c.rst:236-276]().

## Register State Structure

The structure of `GPRState` and `FPRState` varies by architecture, but each API provides similar access methods. For example, on X86_64:

```mermaid
classDiagram
    class GPRState {
        +rax
        +rbx
        +rcx
        +rdx
        +rsi
        +rdi
        +r8-r15
        +rbp
        +rsp
        +rip
        +eflags
        +fs_base
        +gs_base
    }
    
    class FPRState {
        +ymm0-ymm15
        +stmm0-stmm7
        +fctrl
        +fstat
    }
```

Sources: [docs/source/api_cpp.rst:203-295](). [docs/source/api_c.rst:234-331](). [docs/source/api_js.rst:208-220](). [docs/source/api_pyqbdi.rst:171-186]().

## Memory Management Utilities

All APIs provide memory management utilities for stack allocation and manipulation:

| Function | Description |
|----------|-------------|
| `alignedAlloc` | Allocate aligned memory |
| `alignedFree` | Free aligned memory |
| `allocateVirtualStack` | Allocate a stack for instrumentation |
| `simulateCall` | Simulate a call on a virtual stack |

Sources: [docs/source/api_cpp.rst:372-386](). [docs/source/api_c.rst:421-441](). [docs/source/api_js.rst:144-171](). [docs/source/api_pyqbdi.rst:296-306]().

## Conclusion

The QBDI API provides a consistent instrumentation interface across multiple languages and platforms. The C++ API forms the foundation, with C, Python, and JavaScript bindings providing the same functionality with language-appropriate idioms. This design allows developers to use QBDI in a variety of contexts while maintaining a familiar conceptual model.

For detailed information on each API, refer to the specific language binding documentation:
- [C++ API](#3.1)
- [C API](#3.2)
- [Python API (PyQBDI)](#3.3)
- [Frida JavaScript API](#3.4)

---

# Page: C++ API

# C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [include/QBDI/Callback.h](include/QBDI/Callback.h)
- [include/QBDI/VM.h](include/QBDI/VM.h)
- [include/QBDI/VM_C.h](include/QBDI/VM_C.h)
- [package/Readme.txt](package/Readme.txt)
- [src/Engine/VM_C.cpp](src/Engine/VM_C.cpp)

</details>



The C++ API is the primary interface for the QBDI dynamic binary instrumentation framework. This page documents the `QBDI::VM` class and related components that provide instrumentation capabilities, callback mechanisms, and execution control. For information about other language bindings, see pages [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4).

## Overview

The QBDI C++ API centers around the `QBDI::VM` class, which encapsulates the instrumentation engine. The API supports cross-platform and cross-architecture instrumentation with support for x86, x86_64, ARM, and AArch64 architectures. The design emphasizes performance, flexibility, and precise control over the instrumentation process.

**Core QBDI C++ API Components**
```mermaid
graph TD
    subgraph "QBDI C++ API Architecture"
        VM["QBDI::VM"] --> StateManagement["State Management"]
        VM --> InstrumentationRange["Instrumentation Ranges"]  
        VM --> CallbackSystem["Callback System"]
        VM --> ExecutionControl["Execution Control"]
        VM --> InstructionAnalysis["Instruction Analysis"]
        VM --> MemoryAccess["Memory Access Tracking"]
        VM --> CacheManagement["Cache Management"]
        
        StateManagement --> GPRState["GPRState/FPRState"]
        CallbackSystem --> InstCallback["InstCallback"]
        CallbackSystem --> VMCallback["VMCallback"]
        CallbackSystem --> InstrRuleCallback["InstrRuleCallback"]
        InstructionAnalysis --> InstAnalysis["InstAnalysis"]
        MemoryAccess --> MemoryAccessStruct["MemoryAccess"]
    end
```

Sources: [include/QBDI/VM.h:47-669](), [include/QBDI/Callback.h:33-359](), [docs/source/api_cpp.rst:1-520]()

## VM Class

The `QBDI::VM` class is the main interface for dynamic binary instrumentation. It manages the internal `Engine` and provides all instrumentation capabilities through a comprehensive API. The class supports both copy and move semantics, with appropriate cache and callback management.

**QBDI::VM Class Interface**
```mermaid
classDiagram
    class VM {
        +VM(cpu, mattrs, opts)
        +VM(VM&& vm)
        +VM(const VM& vm)
        +operator=(VM&& vm)
        +operator=(const VM& vm)
        +GPRState* getGPRState()
        +FPRState* getFPRState()
        +uint32_t getErrno()
        +setGPRState(GPRState*)
        +setFPRState(FPRState*)
        +setErrno(uint32_t)
        +Options getOptions()
        +setOptions(Options)
        +addInstrumentedRange(rword, rword)
        +addInstrumentedModule(string)
        +addInstrumentedModuleFromAddr(rword)
        +instrumentAllExecutableMaps()
        +removeInstrumentedRange(rword, rword)
        +removeAllInstrumentedRanges()
        +run(rword, rword)
        +call(rword*, rword, vector~rword~)
        +callA(rword*, rword, uint32_t, rword*)
        +callV(rword*, rword, uint32_t, va_list)
        +switchStackAndCall(rword*, rword, vector~rword~, uint32_t)
        +addCodeCB(InstPosition, InstCallback, void*, int)
        +addCodeAddrCB(rword, InstPosition, InstCallback, void*, int)
        +addCodeRangeCB(rword, rword, InstPosition, InstCallback, void*, int)
        +addMnemonicCB(const char*, InstPosition, InstCallback, void*, int)
        +addVMEventCB(VMEvent, VMCallback, void*)
        +addMemAccessCB(MemoryAccessType, InstCallback, void*, int)
        +addMemAddrCB(rword, MemoryAccessType, InstCallback, void*)
        +addMemRangeCB(rword, rword, MemoryAccessType, InstCallback, void*)
        +addInstrRule(InstrRuleCallback, AnalysisType, void*)
        +addInstrRuleRange(rword, rword, InstrRuleCallback, AnalysisType, void*)
        +deleteInstrumentation(uint32_t)
        +deleteAllInstrumentations()
        +getInstAnalysis(AnalysisType)
        +getCachedInstAnalysis(rword, AnalysisType)
        +getJITInstAnalysis(rword, AnalysisType)
        +getInstMemoryAccess()
        +getBBMemoryAccess()
        +recordMemoryAccess(MemoryAccessType)
        +precacheBasicBlock(rword)
        +clearCache(rword, rword)
        +clearAllCache()
        +getNbExecBlock()
        +reduceCacheTo(uint32_t)
    }
```

Sources: [include/QBDI/VM.h:47-669](), [docs/source/api_cpp.rst:12-199]()

### Initialization

The `QBDI::VM` constructor accepts optional CPU configuration and options:

```cpp
VM(const std::string &cpu = "", const std::vector<std::string> &mattrs = {}, Options opts = Options::NO_OPT);
```

The VM class provides full copy and move semantics. Move operations preserve cache and callbacks, while copy operations create a new VM with the same configuration but empty cache:

```cpp
VM(VM &&vm);                  // Move constructor - preserves cache
VM &operator=(VM &&vm);       // Move assignment - preserves cache  
VM(const VM &vm);             // Copy constructor - empty cache
VM &operator=(const VM &vm);  // Copy assignment - empty cache
```

Sources: [include/QBDI/VM.h:66-114]()

## State Management

QBDI manages processor state through `GPRState` (General Purpose Registers) and `FPRState` (Floating Point Registers) structures. The VM also handles errno backup when the `OPT_DISABLE_ERRNO_BACKUP` option is not set.

**Register State Management Flow**
```mermaid
graph TD
    subgraph "QBDI State Management"
        VM["QBDI::VM"] --> GetGPR["getGPRState()"]
        VM --> GetFPR["getFPRState()"]
        VM --> GetErrno["getErrno()"]
        VM --> SetGPR["setGPRState(GPRState*)"]
        VM --> SetFPR["setFPRState(FPRState*)"]
        VM --> SetErrno["setErrno(uint32_t)"]
        
        GetGPR --> GPRState["GPRState*"]
        GetFPR --> FPRState["FPRState*"]
        GetErrno --> ErrnoValue["uint32_t"]
        
        SetGPR --> GPRState
        SetFPR --> FPRState
        SetErrno --> ErrnoValue
    end
```

The exact structure of `GPRState` and `FPRState` is architecture-specific. Common register constants are provided:

| Constant | Purpose |
|----------|---------|
| `REG_RETURN` | Register used for return values |
| `REG_BP` | Base pointer register |
| `REG_SP` | Stack pointer register |
| `REG_PC` | Program counter register |
| `NUM_GPR` | Total number of general purpose registers |

Sources: [include/QBDI/VM.h:116-154](), [docs/source/api_cpp.rst:27-41](), [docs/source/api_cpp.rst:202-297]()

### Architecture-Specific Register Structures

The `GPRState` and `FPRState` structures contain different fields depending on the target architecture:

**X86_64**: 64-bit general purpose registers (RAX, RBX, RCX, etc.) and AVX/SSE floating point registers
**X86**: 32-bit general purpose registers (EAX, EBX, ECX, etc.) and x87/SSE floating point registers  
**ARM**: 32-bit ARM registers (R0-R15) and VFP floating point registers
**AArch64**: 64-bit ARM registers (X0-X30) and NEON floating point registers

Additional structures include `MMSTReg` for x87 registers, `FPControl` for floating point control, and `FPStatus` for floating point status.

Sources: [docs/source/api_cpp.rst:218-297]()

## Instrumentation Range Management

Before instrumenting code, you need to specify which memory ranges should be instrumented. The API provides several methods for this purpose.

```mermaid
graph TD
    subgraph "Instrumentation Range Management"
        Add["Add Range"] --> AddRange["addInstrumentedRange(start, end)"]
        Add --> AddModule["addInstrumentedModule(name)"]
        Add --> AddAddrModule["addInstrumentedModuleFromAddr(addr)"]
        Add --> AddAllMaps["instrumentAllExecutableMaps()"]

        Remove["Remove Range"] --> RemoveRange["removeInstrumentedRange(start, end)"]
        Remove --> RemoveModule["removeInstrumentedModule(name)"]
        Remove --> RemoveAddrModule["removeInstrumentedModuleFromAddr(addr)"]
        Remove --> RemoveAll["removeAllInstrumentedRanges()"]
    end
```

Sources: [include/QBDI/VM.h:375-421](), [src/Engine/VM.cpp:373-421](), [src/Engine/Engine.cpp:218-248]()

## Callback System

The QBDI callback system enables custom code execution at specific instrumentation points. The system supports four callback types with different triggering conditions and function signatures.

**QBDI Callback Architecture**
```mermaid
graph TD
    subgraph "QBDI Callback System"
        VM["QBDI::VM"] --> InstCallbacks["Instruction Callbacks"]
        VM --> VMCallbacks["VM Event Callbacks"]
        VM --> MemCallbacks["Memory Access Callbacks"]
        VM --> RuleCallbacks["Instrumentation Rule Callbacks"]
        
        InstCallbacks --> addCodeCB["addCodeCB()"]
        InstCallbacks --> addCodeAddrCB["addCodeAddrCB()"]
        InstCallbacks --> addCodeRangeCB["addCodeRangeCB()"]
        InstCallbacks --> addMnemonicCB["addMnemonicCB()"]
        
        VMCallbacks --> addVMEventCB["addVMEventCB()"]
        
        MemCallbacks --> addMemAccessCB["addMemAccessCB()"]
        MemCallbacks --> addMemAddrCB["addMemAddrCB()"]
        MemCallbacks --> addMemRangeCB["addMemRangeCB()"]
        
        RuleCallbacks --> addInstrRule["addInstrRule()"]
        RuleCallbacks --> addInstrRuleRange["addInstrRuleRange()"]
        RuleCallbacks --> addInstrRuleRangeSet["addInstrRuleRangeSet()"]
    end
```

Sources: [include/QBDI/VM.h:459-667](), [include/QBDI/Callback.h:33-359](), [docs/source/api_cpp.rst:69-147]()

### Instruction Callbacks

Instruction callbacks execute at specific positions relative to instruction execution, controlled by `InstPosition`:

- `PREINST`: Before instruction execution
- `POSTINST`: After instruction execution

**InstCallback Function Signature:**
```cpp
typedef VMAction (*InstCallback)(VMInstanceRef vm, GPRState *gprState, FPRState *fprState, void *data);
```

The callback can also be registered as a lambda using `InstCbLambda`:
```cpp
typedef std::function<VMAction(VMInstanceRef vm, GPRState *gprState, FPRState *fprState)> InstCbLambda;
```

**VMAction Return Values:**

| VMAction | Description | Availability |
|----------|-------------|--------------|
| `CONTINUE` | Continue normal execution | All callbacks |
| `SKIP_INST` | Skip current instruction, continue with POSTINST | PREINST only |
| `SKIP_PATCH` | Skip current instruction and remaining callbacks | All callbacks |
| `BREAK_TO_VM` | Break to VM for state reevaluation | All callbacks |
| `STOP` | Stop execution entirely | All callbacks |

Callbacks have configurable priority levels, with higher priority callbacks executed first. The `PRIORITY_MEMACCESS_LIMIT` constant defines the maximum priority for callbacks using memory access APIs.

Sources: [include/QBDI/Callback.h:79-145](), [include/QBDI/VM.h:459-520](), [docs/source/api_cpp.rst:72-91]()

### VM Event Callbacks

VM Event callbacks respond to execution state changes in the virtual machine. They use a different signature that includes `VMState` information.

**VMCallback Function Signature:**
```cpp
typedef VMAction (*VMCallback)(VMInstanceRef vm, const VMState *vmState, GPRState *gprState, FPRState *fprState, void *data);
```

**VM Events:**

| VMEvent | Description |
|---------|-------------|
| `SEQUENCE_ENTRY` | Execution enters a sequence |
| `SEQUENCE_EXIT` | Execution exits a sequence |
| `BASIC_BLOCK_ENTRY` | Execution enters a basic block |
| `BASIC_BLOCK_EXIT` | Execution exits a basic block |
| `BASIC_BLOCK_NEW` | Execution enters an unknown basic block |
| `EXEC_TRANSFER_CALL` | ExecBroker executes a transfer |
| `EXEC_TRANSFER_RETURN` | ExecBroker returns from transfer |

The `VMState` structure provides context about the current execution state including basic block boundaries and sequence information.

Sources: [include/QBDI/Callback.h:147-202](), [include/QBDI/VM.h:586-592](), [docs/source/api_cpp.rst:94-101]()

### Memory Access Callbacks

Memory Access callbacks trigger on memory operations performed by instrumented instructions. They use the same `InstCallback` signature but are filtered by memory access type.

**Memory Access Types:**

| MemoryAccessType | Description |
|------------------|-------------|
| `MEMORY_READ` | Memory read operations |
| `MEMORY_WRITE` | Memory write operations |
| `MEMORY_READ_WRITE` | Both read and write operations |

Memory callbacks can be registered globally (`addMemAccessCB`), for specific addresses (`addMemAddrCB`), or for address ranges (`addMemRangeCB`). Virtual callbacks (address and range-specific) use gate callbacks for forwarding, which impacts performance.

Memory access information is available through `getInstMemoryAccess()` and `getBBMemoryAccess()` methods, returning `MemoryAccess` structures with details about address, size, type, and value.

Sources: [include/QBDI/VM.h:592-664](), [include/QBDI/Callback.h:246-282](), [docs/source/api_cpp.rst:104-120]()

### Instrumentation Rule Callbacks

Instrumentation Rule callbacks provide dynamic instrumentation control, allowing custom callback registration based on instruction analysis. They return vectors of `InstrRuleDataCBK` structures that specify which callbacks to apply.

**InstrRuleCallback Function Signature:**
```cpp
typedef std::vector<InstrRuleDataCBK> (*InstrRuleCallback)(VMInstanceRef vm, const InstAnalysis *inst, void *data);
```

**InstrRuleDataCBK Structure:**
```cpp
struct InstrRuleDataCBK {
    InstPosition position;    // PREINST or POSTINST
    InstCallback cbk;         // Callback function
    void *data;              // User data
    InstCbLambda lambdaCbk;  // Alternative lambda callback
    int priority;            // Callback priority
};
```

Rule callbacks are registered with `addInstrRule()`, `addInstrRuleRange()`, or `addInstrRuleRangeSet()` and require an `AnalysisType` parameter to specify the level of instruction analysis needed.

Sources: [include/QBDI/VM.h:358-457](), [include/QBDI/Callback.h:318-355](), [docs/source/api_cpp.rst:123-138]()

## Execution Control

The API provides methods to execute instrumented code:

```mermaid
graph TD
    subgraph "Execution Methods"
        VM["VM"] --> Run["run(start, stop)"]
        VM --> Call["call(retval, function, args)"]
        VM --> CallA["callA(retval, function, argNum, args)"]
        VM --> CallV["callV(retval, function, argNum, ap)"]
        VM --> SwitchCall["switchStackAndCall(retval, function, args)"]
        VM --> SwitchCallA["switchStackAndCallA(retval, function, argNum, args)"]
        VM --> SwitchCallV["switchStackAndCallV(retval, function, argNum, ap)"]
    end
```

- `run(start, stop)`: Execute from start address until stop address is reached
- `call(retval, function, args)`: Call a function with arguments
- `switchStackAndCall(retval, function, args)`: Call a function with a dedicated stack

Sources: [include/QBDI/VM.h:425-509](), [src/Engine/VM.cpp:425-524](), [src/Engine/Engine.cpp:379-552]()

## Instruction Analysis

QBDI provides comprehensive instruction analysis through the `InstAnalysis` structure. Analysis can be performed on the current instruction, cached instructions, or JIT-compiled instructions.

**Instruction Analysis Methods**
```mermaid
graph TD
    subgraph "QBDI Instruction Analysis"
        VM["QBDI::VM"] --> getInstAnalysis["getInstAnalysis(AnalysisType)"]
        VM --> getCachedInstAnalysis["getCachedInstAnalysis(rword, AnalysisType)"]  
        VM --> getJITInstAnalysis["getJITInstAnalysis(rword, AnalysisType)"]
        
        getInstAnalysis --> InstAnalysis["const InstAnalysis*"]
        getCachedInstAnalysis --> InstAnalysis
        getJITInstAnalysis --> InstAnalysis
        
        InstAnalysis --> address["address"]
        InstAnalysis --> mnemonic["mnemonic"]
        InstAnalysis --> disassembly["disassembly"]
        InstAnalysis --> instSize["instSize"]
        InstAnalysis --> operands["operands[]"]
        InstAnalysis --> flagsAccess["flagsAccess"]
        InstAnalysis --> isBranch["isBranch"]
        InstAnalysis --> isCall["isCall"]
        InstAnalysis --> isReturn["isReturn"]
        InstAnalysis --> mayLoad["mayLoad"]
        InstAnalysis --> mayStore["mayStore"]
    end
```

**AnalysisType Flags:**

| AnalysisType | Description |
|--------------|-------------|
| `ANALYSIS_INSTRUCTION` | Basic instruction information |
| `ANALYSIS_DISASSEMBLY` | Add disassembly string |
| `ANALYSIS_OPERANDS` | Add detailed operand analysis |
| `ANALYSIS_SYMBOL` | Add symbol resolution information |

The `InstAnalysis` structure contains comprehensive instruction metadata including control flow properties, memory access patterns, operand details, and symbol information when available.

Sources: [include/QBDI/VM.h:827-835](), [include/QBDI/InstAnalysis.h:35-125](), [docs/source/api_cpp.rst:165-175]()

## Memory Access Tracking

QBDI tracks memory operations performed by instrumented code, providing detailed information about memory accesses including addresses, sizes, values, and access types.

**Memory Access Tracking Flow**
```mermaid
graph TD
    subgraph "QBDI Memory Access Tracking"
        VM["QBDI::VM"] --> recordMemoryAccess["recordMemoryAccess(MemoryAccessType)"]
        VM --> getInstMemoryAccess["getInstMemoryAccess()"]
        VM --> getBBMemoryAccess["getBBMemoryAccess()"]
        
        recordMemoryAccess --> EnableTracking["Enable Tracking"]
        getInstMemoryAccess --> MemoryAccessVector["std::vector<MemoryAccess>"]
        getBBMemoryAccess --> MemoryAccessVector
        
        MemoryAccessVector --> instAddress["instAddress"]
        MemoryAccessVector --> accessAddress["accessAddress"]
        MemoryAccessVector --> value["value"]
        MemoryAccessVector --> size["size"]
        MemoryAccessVector --> type["type"]
        MemoryAccessVector --> flags["flags"]
    end
```

**MemoryAccess Structure Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `instAddress` | `rword` | Address of instruction making access |
| `accessAddress` | `rword` | Address of accessed memory |
| `value` | `rword` | Value read from or written to memory |
| `size` | `uint16_t` | Size of memory access in bytes |
| `type` | `MemoryAccessType` | Read, write, or read-write |
| `flags` | `MemoryAccessFlags` | Additional access metadata |

Memory access tracking must be explicitly enabled using `recordMemoryAccess()` before access information becomes available through the getter methods.

Sources: [include/QBDI/VM.h:836-848](), [include/QBDI/Callback.h:273-282](), [docs/source/api_cpp.rst:176-186]()

## Cache Management

QBDI maintains an execution block cache to store instrumented code. The cache management API provides control over cache preloading, clearing, and size management for performance optimization.

**Cache Management Operations**
```mermaid
graph TD
    subgraph "QBDI Cache Management"
        VM["QBDI::VM"] --> precacheBasicBlock["precacheBasicBlock(rword pc)"]
        VM --> clearCache["clearCache(rword start, rword end)"]
        VM --> clearAllCache["clearAllCache()"]
        VM --> getNbExecBlock["getNbExecBlock()"]
        VM --> reduceCacheTo["reduceCacheTo(uint32_t nb)"]
        
        precacheBasicBlock --> CacheBlock["Cache Single Block"]
        clearCache --> ClearRange["Clear Address Range"]
        clearAllCache --> ClearAll["Clear Entire Cache"]
        getNbExecBlock --> BlockCount["uint32_t count"]
        reduceCacheTo --> ReduceSize["Reduce to N blocks"]
    end
```

**Cache Management Methods:**

| Method | Purpose |
|--------|---------|
| `precacheBasicBlock(pc)` | Pre-compile basic block at address |
| `clearCache(start, end)` | Clear cached blocks in range |
| `clearAllCache()` | Clear entire execution cache |
| `getNbExecBlock()` | Get current cache block count |
| `reduceCacheTo(nb)` | Reduce cache to specified size |

Cache management is important for memory usage control and ensuring fresh instrumentation when code or callbacks change.

Sources: [include/QBDI/VM.h:849-869](), [docs/source/api_cpp.rst:187-199]()

## Execution Flow

The following diagram illustrates the overall execution flow when using the QBDI C++ API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant VM as "VM Class"
    participant Engine as "Engine"
    participant ExecBlock as "ExecBlockManager"
    participant Callbacks as "Callbacks"
    
    App->>VM: Create VM
    App->>VM: addInstrumentedRange()
    App->>VM: Add callbacks
    App->>VM: run() or call()
    
    VM->>Engine: run()
    
    loop For each basic block
        Engine->>ExecBlock: getProgrammedExecBlock()
        alt Block in cache
            ExecBlock-->>Engine: Return cached block
        else Block not in cache
            Engine->>Engine: patch()
            Engine->>Engine: instrument()
            Engine->>ExecBlock: writeBasicBlock()
            ExecBlock-->>Engine: Return new block
        end
        
        Engine->>Callbacks: Signal SEQUENCE_ENTRY
        
        loop For each instruction
            Engine->>Callbacks: Execute PREINST callbacks
            Engine->>ExecBlock: Execute instruction
            Engine->>Callbacks: Execute POSTINST callbacks
        end
        
        Engine->>Callbacks: Signal SEQUENCE_EXIT
    end
    
    Engine-->>VM: Return execution status
    VM-->>App: Return result
```

Sources: [src/Engine/Engine.cpp:379-552](), [src/ExecBlock/ExecBlockManager.cpp:114-173](), [src/ExecBlock/ExecBlock.cpp:190-287]()

## Internal Architecture

The C++ API is built on top of a layered internal architecture:

```mermaid
graph TD
    subgraph "Public API"
        VM["VM Class"]
    end
    
    subgraph "Core Engine"
        Engine["Engine"]
        BlockManager["ExecBlockManager"]
        ExecBlock["ExecBlock"]
        InstrRule["InstrRule"]
    end
    
    subgraph "Instrumentation"
        PatchRule["PatchRuleAssembly"]
        Patch["Patch"]
        RelocInst["RelocatableInst"]
    end
    
    VM --> Engine
    Engine --> BlockManager
    BlockManager --> ExecBlock
    Engine --> PatchRule
    Engine --> InstrRule
    InstrRule --> Patch
    Patch --> RelocInst
    ExecBlock --> RelocInst
```

Sources: [src/Engine/Engine.h:52-72](), [src/ExecBlock/ExecBlockManager.h:75-100](), [src/ExecBlock/ExecBlock.h:100-127](), [src/Patch/InstrRule.h:43-91]()

## Usage Example

Here's a simplified usage example of the C++ API:

1. Create a VM instance
2. Specify ranges to instrument
3. Register callbacks
4. Execute code
5. Analyze results

```cpp
// Create VM
QBDI::VM vm;

// Add instrumentation range
vm.addInstrumentedModule("target_module");

// Register a callback to be called before each instruction
vm.addCodeCB(QBDI::PREINST, [](QBDI::VMInstanceRef vm, QBDI::GPRState* gprState, QBDI::FPRState* fprState) {
    // Get instruction analysis
    const QBDI::InstAnalysis* analysis = vm->getInstAnalysis(QBDI::ANALYSIS_INSTRUCTION | QBDI::ANALYSIS_DISASSEMBLY);
    printf("Executing: %s\n", analysis->disassembly);
    return QBDI::CONTINUE;
});

// Execute function
QBDI::rword retval;
vm.call(&retval, functionAddress, {arg1, arg2, arg3});
```

Sources: [docs/source/api_cpp.rst](), [test/API/VMTest.cpp:97-134]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [include/QBDI/Callback.h](include/QBDI/Callback.h)
- [include/QBDI/VM.h](include/QBDI/VM.h)
- [include/QBDI/VM_C.h](include/QBDI/VM_C.h)
- [package/Readme.txt](package/Readme.txt)
- [src/Engine/VM_C.cpp](src/Engine/VM_C.cpp)

</details>



The C API provides a complete wrapper around QBDI's native C++ functionality, enabling instrumentation from C programs and language bindings. It offers the same core capabilities as the C++ API through a set of C functions prefixed with `qbdi_*` that operate on an opaque `VMInstanceRef` handle.

For information about the native C++ interface, see [C++ API](#3.1). For Python bindings built on this C API, see [Python API (PyQBDI)](#3.3).

## Architecture Overview

The C API acts as a thin wrapper layer over the C++ VM class, providing a C-compatible interface while preserving all functionality.

```mermaid
graph TB
    subgraph "C Application Layer"
        CApp["C Application Code"]
        CHeaders["QBDI C Headers<br/>VM_C.h, Callback.h"]
    end
    
    subgraph "C API Layer"
        VMRef["VMInstanceRef<br/>(Opaque Handle)"]
        CInit["qbdi_initVM()"]
        CRun["qbdi_run()"]
        CCallback["qbdi_addCodeCB()"]
        CState["qbdi_getGPRState()"]
        CTerminate["qbdi_terminateVM()"]
    end
    
    subgraph "C++ Implementation Layer"
        VMCpp["VM Class<br/>(C++ Object)"]
        EngineCore["Engine Core<br/>ExecBlockManager"]
        LLVMBackend["LLVM Backend"]
    end
    
    CApp --> CHeaders
    CApp --> VMRef
    CApp --> CInit
    CApp --> CRun
    CApp --> CCallback
    CApp --> CState
    CApp --> CTerminate
    
    VMRef -.-> VMCpp
    CInit --> VMCpp
    CRun --> VMCpp
    CCallback --> VMCpp
    CState --> VMCpp
    CTerminate --> VMCpp
    
    VMCpp --> EngineCore
    EngineCore --> LLVMBackend
```

Sources: [include/QBDI/VM_C.h:1-49](), [src/Engine/VM_C.cpp:33-59](), [include/QBDI/Callback.h:70-77]()

## VM Lifecycle Management

The C API manages VM instances through opaque handles and explicit lifecycle functions.

```mermaid
graph LR
    Init["qbdi_initVM()<br/>VMInstanceRef* instance<br/>const char* cpu<br/>const char** mattrs<br/>Options opts"]
    
    Active["Active VM<br/>VMInstanceRef instance"]
    
    Term["qbdi_terminateVM()<br/>VMInstanceRef instance"]
    
    Init --> Active
    Active --> Term
    
    subgraph "Implementation"
        NewVM["new VM(cpu, mattrs, opts)"]
        DeleteVM["delete static_cast<VM*>(instance)"]
    end
    
    Init -.-> NewVM
    Term -.-> DeleteVM
```

### Core Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `qbdi_initVM` | Create VM instance | Allocates new C++ VM object |
| `qbdi_terminateVM` | Destroy VM instance | Deletes C++ VM object |

Sources: [include/QBDI/VM_C.h:37-56](), [src/Engine/VM_C.cpp:35-59]()

## State Management

The C API provides direct access to register states and VM configuration through the opaque VM handle.

### Register State Access

```mermaid
graph TB
    VMRef["VMInstanceRef instance"]
    
    subgraph "GPR Management"
        GetGPR["qbdi_getGPRState()<br/>→ GPRState*"]
        SetGPR["qbdi_setGPRState()<br/>GPRState* gprState"]
    end
    
    subgraph "FPR Management"
        GetFPR["qbdi_getFPRState()<br/>→ FPRState*"]
        SetFPR["qbdi_setFPRState()<br/>FPRState* fprState"]
    end
    
    subgraph "Options Management"
        GetOpts["qbdi_getOptions()<br/>→ Options"]
        SetOpts["qbdi_setOptions()<br/>Options options"]
    end
    
    VMRef --> GetGPR
    VMRef --> SetGPR
    VMRef --> GetFPR
    VMRef --> SetFPR
    VMRef --> GetOpts
    VMRef --> SetOpts
```

### State Functions

| Function | Return Type | Purpose |
|----------|-------------|---------|
| `qbdi_getGPRState` | `GPRState*` | Get general purpose registers |
| `qbdi_setGPRState` | `void` | Set general purpose registers |
| `qbdi_getFPRState` | `FPRState*` | Get floating point registers |
| `qbdi_setFPRState` | `void` | Set floating point registers |
| `qbdi_getOptions` | `Options` | Get current VM options |
| `qbdi_setOptions` | `void` | Set VM options |

Sources: [include/QBDI/VM_C.h:271-333](), [src/Engine/VM_C.cpp:158-196]()

## Instrumentation Range Management

The C API provides functions to control which memory ranges are instrumented by the VM.

### Range Management Functions

```mermaid
graph TB
    subgraph "Add Ranges"
        AddRange["qbdi_addInstrumentedRange<br/>(start, end)"]
        AddModule["qbdi_addInstrumentedModule<br/>(name)"]
        AddModuleAddr["qbdi_addInstrumentedModuleFromAddr<br/>(addr)"]
        AddAll["qbdi_instrumentAllExecutableMaps()"]
    end
    
    subgraph "Remove Ranges"
        RemRange["qbdi_removeInstrumentedRange<br/>(start, end)"]
        RemModule["qbdi_removeInstrumentedModule<br/>(name)"]
        RemModuleAddr["qbdi_removeInstrumentedModuleFromAddr<br/>(addr)"]
        RemAll["qbdi_removeAllInstrumentedRanges()"]
    end
    
    subgraph "VM Range Set"
        RangeSet["Instrumented Address Ranges"]
    end
    
    AddRange --> RangeSet
    AddModule --> RangeSet
    AddModuleAddr --> RangeSet
    AddAll --> RangeSet
    
    RangeSet --> RemRange
    RangeSet --> RemModule
    RangeSet --> RemModuleAddr
    RangeSet --> RemAll
```

Sources: [include/QBDI/VM_C.h:58-132](), [src/Engine/VM_C.cpp:61-101]()

## Callback Management

The C API supports all callback types from the C++ API through function pointers and the `InstrRuleDataVec` mechanism.

### Callback Registration Architecture

```mermaid
graph TB
    subgraph "Callback Types"
        InstCB["InstCallback<br/>qbdi_addCodeCB<br/>qbdi_addCodeAddrCB<br/>qbdi_addMnemonicCB"]
        
        MemCB["Memory Callbacks<br/>qbdi_addMemAccessCB<br/>qbdi_addMemAddrCB<br/>qbdi_addMemRangeCB"]
        
        VMCB["VMCallback<br/>qbdi_addVMEventCB"]
        
        RuleCB["InstrRuleCallbackC<br/>qbdi_addInstrRule<br/>qbdi_addInstrRuleRange"]
    end
    
    subgraph "Implementation Bridge"
        CWrappers["C Function Wrappers<br/>static_cast<VM*>(instance)->method()"]
    end
    
    subgraph "C++ VM Core"
        CppCallbacks["C++ Callback System<br/>VM::addCodeCB<br/>VM::addMemAccessCB<br/>VM::addVMEventCB"]
    end
    
    InstCB --> CWrappers
    MemCB --> CWrappers
    VMCB --> CWrappers
    RuleCB --> CWrappers
    
    CWrappers --> CppCallbacks
```

### Instruction Rule Callback System

The C API provides a special mechanism for instruction rule callbacks using `InstrRuleDataVec`:

```mermaid
graph LR
    RuleReg["qbdi_addInstrRule<br/>(cbk, type, data)"]
    
    subgraph "Callback Execution"
        RuleCall["InstrRuleCallbackC<br/>(vm, inst, cbks, data)"]
        AddData["qbdi_addInstrRuleData<br/>(cbks, pos, cbk, data, priority)"]
        DataVec["InstrRuleDataVec<br/>(std::vector<InstrRuleDataCBK>*)"]
    end
    
    RuleReg --> RuleCall
    RuleCall --> AddData
    AddData --> DataVec
```

Sources: [include/QBDI/VM_C.h:335-379](), [src/Engine/VM_C.cpp:198-369](), [include/QBDI/Callback.h:318-329]()

## Execution Control

The C API provides multiple execution methods with different parameter passing mechanisms.

### Execution Function Variants

```mermaid
graph TB
    subgraph "Basic Execution"
        Run["qbdi_run<br/>(start, stop)"]
    end
    
    subgraph "Function Calls"
        Call["qbdi_call<br/>(retval, function, argNum, ...)"]
        CallV["qbdi_callV<br/>(retval, function, argNum, va_list)"]
        CallA["qbdi_callA<br/>(retval, function, argNum, args[])"]
    end
    
    subgraph "Stack Switching Calls"
        SwitchCall["qbdi_switchStackAndCall<br/>(retval, function, stackSize, argNum, ...)"]
        SwitchCallV["qbdi_switchStackAndCallV<br/>(retval, function, stackSize, argNum, va_list)"]
        SwitchCallA["qbdi_switchStackAndCallA<br/>(retval, function, stackSize, argNum, args[])"]
    end
    
    subgraph "VM Execution Engine"
        Engine["VM::run()<br/>VM::call()<br/>VM::switchStackAndCall()"]
    end
    
    Run --> Engine
    Call --> Engine
    CallV --> Engine
    CallA --> Engine
    SwitchCall --> Engine
    SwitchCallV --> Engine
    SwitchCallA --> Engine
```

### Parameter Passing Mechanisms

| Function Family | Parameter Method | Use Case |
|----------------|------------------|-----------|
| `qbdi_call` | Variadic arguments | Simple function calls |
| `qbdi_callV` | `va_list` | Wrapper functions |
| `qbdi_callA` | Argument array | Dynamic argument lists |

Sources: [include/QBDI/VM_C.h:145-269](), [src/Engine/VM_C.cpp:103-156]()

## Analysis and Memory Access

The C API provides analysis and memory access tracking with C-compatible data structures.

### Analysis Functions

```mermaid
graph TB
    subgraph "Analysis Retrieval"
        GetInst["qbdi_getInstAnalysis<br/>(type) → InstAnalysis*"]
        GetCached["qbdi_getCachedInstAnalysis<br/>(address, type) → InstAnalysis*"]
        GetJIT["qbdi_getJITInstAnalysis<br/>(address, type) → InstAnalysis*"]
    end
    
    subgraph "Memory Access"
        Record["qbdi_recordMemoryAccess<br/>(type) → bool"]
        GetInstMem["qbdi_getInstMemoryAccess<br/>(size) → MemoryAccess*"]
        GetBBMem["qbdi_getBBMemoryAccess<br/>(size) → MemoryAccess*"]
    end
    
    subgraph "C Memory Management"
        Malloc["malloc(size * sizeof(MemoryAccess))"]
        CopyData["Copy from std::vector<MemoryAccess>"]
    end
    
    GetInstMem --> Malloc
    GetBBMem --> Malloc
    Malloc --> CopyData
```

### Memory Access Array Allocation

The C API handles the conversion from C++ `std::vector<MemoryAccess>` to C arrays:

```c
MemoryAccess *qbdi_getInstMemoryAccess(VMInstanceRef instance, size_t *size);
```

Implementation allocates and copies data: [src/Engine/VM_C.cpp:290-308]()

Sources: [include/QBDI/VM_C.h:488-558](), [src/Engine/VM_C.cpp:265-328]()

## Cache Management

The C API exposes cache control functions for performance optimization.

### Cache Control Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `qbdi_precacheBasicBlock` | Pre-compile basic block | `rword pc` |
| `qbdi_clearCache` | Clear cache for range | `rword start, rword end` |
| `qbdi_clearAllCache` | Clear entire cache | None |
| `qbdi_getNbExecBlock` | Get cache block count | None |
| `qbdi_reduceCacheTo` | Reduce cache to size | `uint32_t nb` |

Sources: [include/QBDI/VM_C.h:590-637](), [src/Engine/VM_C.cpp:330-349]()

## Error Handling

The C API uses return values and special constants for error handling, unlike the C++ API which may use exceptions.

### Error Conventions

- Functions returning IDs use `VMError::INVALID_EVENTID` for failure
- Boolean functions return `false` for failure
- Pointer functions return `nullptr` for failure
- All functions validate `VMInstanceRef` with `QBDI_REQUIRE_ACTION`

Sources: [src/Engine/VM_C.cpp:37-371](), [include/QBDI/Errors.h]()

---

# Page: Python API (PyQBDI)

# Python API (PyQBDI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [package/Readme.txt](package/Readme.txt)
- [tools/pyqbdi/binding/Callback.cpp](tools/pyqbdi/binding/Callback.cpp)
- [tools/pyqbdi/binding/Errors.cpp](tools/pyqbdi/binding/Errors.cpp)
- [tools/pyqbdi/binding/Logs.cpp](tools/pyqbdi/binding/Logs.cpp)
- [tools/pyqbdi/binding/Memory.cpp](tools/pyqbdi/binding/Memory.cpp)
- [tools/pyqbdi/binding/Range.cpp](tools/pyqbdi/binding/Range.cpp)
- [tools/pyqbdi/binding/VM.cpp](tools/pyqbdi/binding/VM.cpp)
- [tools/pyqbdi/binding/callback_python.h](tools/pyqbdi/binding/callback_python.h)

</details>



This page documents PyQBDI, the Python bindings for the QBDI dynamic binary instrumentation framework. PyQBDI provides a complete Python interface to QBDI's core functionality, enabling Python developers to perform dynamic binary analysis and instrumentation. For information about the underlying C++ implementation, see [C++ API](#3.1). For information about using PyQBDI with process injection, see [PyQBDI Preload](#4.2).

## Overview

PyQBDI is a Python package that wraps QBDI's C++ API using pybind11, providing pythonic access to dynamic binary instrumentation capabilities. The bindings expose nearly all functionality available in the C++ API while adding Python-specific conveniences like automatic memory management and exception handling.

**PyQBDI Architecture Integration**

```mermaid
graph TB
    subgraph "Python Application Layer"
        PyApp["Python Application"]
        PyCallbacks["Python Callbacks"]
    end
    
    subgraph "PyQBDI Bindings Layer"
        PyVM["pyqbdi.VM"]
        PyTramp["Python Trampolines"]
        PyBindings["pybind11 Bindings"]
    end
    
    subgraph "QBDI Core (C++)"
        CppVM["QBDI::VM"]
        CppEngine["QBDI::Engine"]
        CppCallbacks["C++ Callbacks"]
    end
    
    subgraph "Target Process"
        TargetCode["Target Binary"]
        JITCode["JIT Instrumented Code"]
    end
    
    PyApp --> PyVM
    PyApp --> PyCallbacks
    PyVM --> PyBindings
    PyCallbacks --> PyTramp
    PyTramp --> PyBindings
    PyBindings --> CppVM
    CppVM --> CppEngine
    CppEngine --> CppCallbacks
    CppCallbacks --> PyTramp
    
    CppEngine --> JITCode
    JITCode --> TargetCode
```

Sources: [tools/pyqbdi/binding/VM.cpp:22-438](), [README.rst:94-101](), [docs/source/api_pyqbdi.rst:1-386]()

## Installation and Distribution

PyQBDI is distributed as a self-contained Python wheel package through PyPI, requiring no separate installation of QBDI's C++ components.

### Installation Methods

**Via PyPI (Recommended):**
```bash
pip install PyQBDI
```

**Development Installation:**
Build from source using the CMake option `-DQBDI_TOOLS_PYQBDI=ON` or build wheel packages directly.

### Architecture Requirements

- **32-bit targets**: Requires 32-bit Python and PyQBDI
- **64-bit targets**: Requires 64-bit Python and PyQBDI  
- **Cross-architecture**: Not supported - must match target architecture

Sources: [README.rst:94-101](), [README-pypi.rst:53-84](), [docs/source/api_pyqbdi.rst:13-18]()

## Core Components

### VM Class

The `pyqbdi.VM` class serves as the primary interface to QBDI's instrumentation engine, providing methods for execution control, callback management, and analysis.

**VM Class Structure**

```mermaid
graph TB
    subgraph "pyqbdi.VM Interface"
        VMInit["__init__(cpu, mattrs, options)"]
        VMState["State Management"]
        VMInstr["Instrumentation Range"]
        VMCallback["Callback Management"]
        VMExec["Execution Control"]
        VMAnalysis["Analysis Methods"]
        VMCache["Cache Management"]
    end
    
    subgraph "State Management"
        GPRState["getGPRState() / setGPRState()"]
        FPRState["getFPRState() / setFPRState()"]
        Errno["getErrno() / setErrno()"]
    end
    
    subgraph "Callback Types"
        InstCB["InstCallback"]
        VMCB["VMCallback"] 
        InstrRuleCB["InstrRuleCallback"]
    end
    
    subgraph "Analysis Results"
        InstAnalysis["InstAnalysis"]
        MemAccess["MemoryAccess"]
        VMStateObj["VMState"]
    end
    
    VMState --> GPRState
    VMState --> FPRState
    VMState --> Errno
    
    VMCallback --> InstCB
    VMCallback --> VMCB
    VMCallback --> InstrRuleCB
    
    VMAnalysis --> InstAnalysis
    VMAnalysis --> MemAccess
    VMAnalysis --> VMStateObj
```

Sources: [tools/pyqbdi/binding/VM.cpp:143-435](), [docs/source/api_pyqbdi.rst:20-167]()

### Callback System

PyQBDI implements a sophisticated callback system that bridges Python functions with QBDI's C++ callback infrastructure through trampolines.

**Python Callback Flow**

```mermaid
graph LR
    subgraph "Python Space"
        PyFunc["Python Callback Function"]
        PyData["Python Data Object"]
    end
    
    subgraph "Trampoline Layer" 
        TrampData["TrampData<PyInstCallback>"]
        Trampoline["trampoline_InstCallback"]
        CallbackMaps["Global Callback Maps"]
    end
    
    subgraph "QBDI Core"
        CppCallback["C++ InstCallback"]
        Engine["QBDI::Engine"]
        JITCode["JIT Instrumented Code"]
    end
    
    PyFunc --> TrampData
    PyData --> TrampData
    TrampData --> Trampoline
    Trampoline --> CppCallback
    CppCallback --> Engine
    Engine --> JITCode
    JITCode --> Trampoline
    Trampoline --> PyFunc
    
    CallbackMaps --> TrampData
```

**Callback Types:**

- **`InstCallback`**: Triggered before/after instruction execution
- **`VMCallback`**: Triggered on VM events (basic block entry/exit, etc.)
- **`InstrRuleCallback`**: Custom instrumentation rule definition

Sources: [tools/pyqbdi/binding/VM.cpp:25-136](), [tools/pyqbdi/binding/Callback.cpp:26-214](), [tools/pyqbdi/binding/callback_python.h:26-47]()

### Register State Management

PyQBDI provides access to CPU register state through architecture-specific classes that mirror the C++ API structures.

**Register State Classes:**

- **`GPRState`**: General-purpose registers with array-like access
- **`FPRState`**: Floating-point registers and control structures  
- **Constants**: `REG_PC`, `REG_SP`, `REG_RETURN`, `REG_BP`, `NUM_GPR`

```python
# Example register access
gpr = vm.getGPRState()
gpr[pyqbdi.REG_PC] = target_address  # Set program counter
vm.setGPRState(gpr)
```

Sources: [docs/source/api_pyqbdi.rst:169-196](), [docs/source/api_cpp.rst:200-297]()

### Memory and Analysis APIs

PyQBDI provides comprehensive memory analysis and management capabilities.

**Memory Analysis Components:**

```mermaid
graph TB
    subgraph "Memory Analysis"
        MemAccess["MemoryAccess"]
        MemType["MemoryAccessType"]
        MemFlags["MemoryAccessFlags"]
    end
    
    subgraph "Instruction Analysis"
        InstAnalysis["InstAnalysis"]
        OperandAnalysis["OperandAnalysis"]
        AnalysisType["AnalysisType"]
    end
    
    subgraph "Memory Management"
        MemMap["MemoryMap"]
        Permission["Permission"]
        Allocation["alignedAlloc/alignedFree"]
    end
    
    subgraph "VM Methods"
        GetInstMem["getInstMemoryAccess()"]
        GetBBMem["getBBMemoryAccess()"]
        GetInstAnalysis["getInstAnalysis()"]
        RecordMem["recordMemoryAccess()"]
    end
    
    GetInstMem --> MemAccess
    GetBBMem --> MemAccess
    GetInstAnalysis --> InstAnalysis
    RecordMem --> MemType
```

Sources: [tools/pyqbdi/binding/Memory.cpp:25-117](), [docs/source/api_pyqbdi.rst:273-320]()

## Key Differences from C++ API

### Memory Management

- **Automatic cleanup**: Python garbage collection handles callback lifetime
- **Reference management**: `py::return_value_policy::reference_internal` for state objects
- **Exception safety**: Python exceptions replace C++ error codes in many cases

### Callback Registration

Python callbacks use function objects instead of function pointers:

```python
def my_callback(vm, gpr, fpr, data):
    # Process instruction
    return pyqbdi.VMAction.CONTINUE

# Register callback with user data
id = vm.addCodeCB(pyqbdi.InstPosition.PREINST, my_callback, user_data)
```

### Data Structures

Python bindings add convenience methods like `__repr__`, `__copy__`, and pickle support for serialization.

Sources: [tools/pyqbdi/binding/VM.cpp:193-435](), [tools/pyqbdi/binding/Callback.cpp:130-143]()

## Limitations and Considerations

### Single VM Constraint

PyQBDI can only handle one `VM` instance at a time due to global callback mapping storage.

### Python Runtime Conflicts

Cannot instrument Python processes since both host and target would use the Python runtime simultaneously.

### Architecture Matching

Must use matching architecture versions:
- 32-bit PyQBDI for 32-bit targets
- 64-bit PyQBDI for 64-bit targets

### Atexit Restrictions  

The `VM` object must not be used within `atexit` handlers due to cleanup order dependencies.

Sources: [docs/source/api_pyqbdi.rst:13-18](), [tools/pyqbdi/binding/VM.cpp:66-71]()

## Error Handling

PyQBDI provides Python-friendly error handling through:

- **`VMError` enum**: Error constants like `INVALID_EVENTID`
- **Exception conversion**: C++ exceptions converted to Python exceptions
- **Return value handling**: Invalid IDs returned as error constants rather than exceptions

Sources: [tools/pyqbdi/binding/Errors.cpp:24-30](), [tools/pyqbdi/binding/VM.cpp:48-52]()

---

# Page: Frida JavaScript API

# Frida JavaScript API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [include/QBDI/InstAnalysis.h](include/QBDI/InstAnalysis.h)
- [package/Readme.txt](package/Readme.txt)
- [src/Utility/InstAnalysis.cpp](src/Utility/InstAnalysis.cpp)
- [src/Utility/InstAnalysis_prive.h](src/Utility/InstAnalysis_prive.h)
- [src/fridaStubs.cpp](src/fridaStubs.cpp)
- [tools/frida-qbdi.js](tools/frida-qbdi.js)
- [tools/pyqbdi/binding/InstAnalysis.cpp](tools/pyqbdi/binding/InstAnalysis.cpp)

</details>



## Purpose and Overview

The Frida JavaScript API provides JavaScript bindings for QBDI (QuarkslaB Dynamic binary Instrumentation), allowing developers to perform dynamic binary instrumentation using the Frida instrumentation toolkit. This API enables runtime analysis, monitoring, and modification of binary applications from JavaScript, particularly useful for mobile application security testing, reverse engineering, and runtime behavior analysis.

For information about Python bindings, see [Python API (PyQBDI)](#3.3).

Sources: [tools/frida-qbdi.js:18-24]()

## Architecture

The QBDI Frida JavaScript API is built as a bridge between Frida's JavaScript engine and QBDI's core instrumentation capabilities. It consists of a JavaScript wrapper that interfaces with the native QBDI library through Frida's native function interface.

```mermaid
flowchart TB
    subgraph "Frida Framework"
        FridaJS["Frida JavaScript Runtime"]
        NativeInterface["Native Function Interface"]
    end
    
    subgraph "QBDI JS API"
        QBDIBinder["QBDIBinder\nLibrary Loader"]
        FridaBindings["JavaScript Bindings\nfrida-qbdi.js"]
        classVM["VM Class"]
        classGPR["GPRState Class"]
        classFPR["FPRState Class"]
        Enums["Enumerations\nVMAction, InstPosition, etc."]
        Helpers["Helper Functions"]
    end
    
    subgraph "QBDI Native"
        QBDIC["QBDI C API"]
        CoreEngine["QBDI Core Engine"]
    end
    
    FridaJS --> FridaBindings
    FridaBindings --> NativeInterface
    NativeInterface --> QBDIC
    QBDIBinder --> NativeInterface
    FridaBindings --> classVM
    FridaBindings --> classGPR
    FridaBindings --> classFPR
    FridaBindings --> Enums
    FridaBindings --> Helpers
    QBDIC --> CoreEngine
```

Sources: [tools/frida-qbdi.js:25-185]()

## Library Loading and Platform Compatibility

The API automatically handles loading the QBDI native library based on the platform being instrumented.

### Supported Platforms

The JS API adapts to different platforms, automatically selecting the appropriate library name and search paths:

```mermaid
flowchart TB
    Start["Determine Platform"] --> Platform{"Process.platform?"}
    Platform -->|Linux| Linux["libQBDI.so"]
    Platform -->|macOS/iOS| MacOS["libQBDI.dylib"]
    Platform -->|Windows| Windows["QBDI.dll"]
    
    Linux --> SearchPaths
    MacOS --> SearchPaths
    Windows --> SearchPaths
    
    SearchPaths["Search in standard paths:\n- System directories\n- /data/local/tmp/ (Android)\n- Current directory\n- Windows Program Files"]
    
    SearchPaths --> LoadLib["Load QBDI library"]
    LoadLib --> BindAPI["Bind to exported functions"]
```

Sources: [tools/frida-qbdi.js:108-146]()

## Core Classes

The Frida JavaScript API provides three main classes that serve as the foundation for instrumentation:

### VM Class

The primary interface for instrumentation, allowing execution control and callback registration.

Key methods:
- `addInstrumentedRange()` - Add memory range to instrument
- `addInstrumentedModule()` - Instrument all code in a module
- `call()` - Call a function with instrumentation
- `run()` - Start execution with instrumentation
- `addMemAccessCB()` - Register memory access callbacks
- `addCodeCB()` - Register instruction execution callbacks
- `getInstAnalysis()` - Get detailed instruction analysis

Sources: [tools/frida-qbdi.js:1071-2186]()

### GPRState Class

Represents the General Purpose Register state, providing methods to access and modify register values.

Key methods:
- `getRegister()` - Get register value
- `setRegister()` - Set register value
- `getRegisters()` - Get all registers
- `synchronizeContext()` - Sync registers between Frida and QBDI

Sources: [tools/frida-qbdi.js:913-1058]()

### FPRState Class

Manages Floating Point Register state, similar to GPRState but for floating point operations.

Sources: [tools/frida-qbdi.js:1060-1069]()

```mermaid
classDiagram
    class VM {
        +ptr
        +version
        +addInstrumentedRange(start, end)
        +addInstrumentedModule(name)
        +instrumentAllExecutableMaps()
        +run(start, stop)
        +call(function, args)
        +getGPRState()
        +getFPRState()
        +addMemAccessCB(type, callback)
        +addCodeCB(position, callback)
        +getInstAnalysis(instruction)
    }
    
    class State {
        +ptr
        +toRword()
        +toString()
    }
    
    class GPRState {
        +getRegister(rid)
        +setRegister(rid, value)
        +getRegisters()
        +synchronizeRegister(FridaCtx, rid, direction)
        +synchronizeContext(FridaCtx, direction)
        +pp(color)
        +dump(color)
    }
    
    class FPRState {
    }
    
    State <|-- GPRState
    State <|-- FPRState
```

Sources: [tools/frida-qbdi.js:889-1069]()

## Key Enumerations and Constants

The API defines several enumerations to support various operations:

| Enumeration | Purpose | Example Values |
|-------------|---------|----------------|
| `VMAction` | Result of callbacks | `CONTINUE`, `BREAK_TO_VM`, `STOP` |
| `InstPosition` | Position relative to instruction | `PREINST`, `POSTINST` |
| `CallbackPriority` | Priority of callbacks | `PRIORITY_DEFAULT`, `PRIORITY_MEMACCESS_LIMIT` |
| `MemoryAccessType` | Type of memory access | `MEMORY_READ`, `MEMORY_WRITE` |
| `OperandType` | Type of instruction operand | `OPERAND_IMM`, `OPERAND_GPR` |
| `ConditionType` | Instruction conditions | `CONDITION_EQUALS`, `CONDITION_ABOVE` |
| `Options` | VM options | `OPT_DISABLE_FPR`, `OPT_ATT_SYNTAX` |

Additionally, the API provides architecture-specific register information:
- `GPR_NAMES`: Array of register names
- `REG_RETURN`: Register for function return values
- `REG_PC`: Program counter register
- `REG_SP`: Stack pointer register

Sources: [tools/frida-qbdi.js:394-870]()

## Instruction Analysis

The API provides comprehensive instruction analysis capabilities through the `InstAnalysis` structure, allowing detailed examination of instructions during instrumentation.

### Analysis Types

The `AnalysisType` enumeration defines what information to retrieve:

- `ANALYSIS_INSTRUCTION`: Basic instruction information (address, mnemonic)
- `ANALYSIS_DISASSEMBLY`: Instruction disassembly
- `ANALYSIS_OPERANDS`: Detailed operand analysis
- `ANALYSIS_SYMBOL`: Symbol information (function name, module)
- `ANALYSIS_JIT`: JIT compilation details

### Instruction Analysis Structure

The `InstAnalysis` structure contains fields for:

- Instruction properties: address, size, mnemonic, etc.
- Control flow information: isBranch, isCall, isReturn
- Memory access: mayLoad, mayStore, loadSize, storeSize
- Operand analysis: registers, immediates, access types
- Symbol information: function name, module

```mermaid
flowchart TB
    IA["InstAnalysis"] --> Basic["Basic Info\n- address\n- instSize\n- mnemonic"]
    IA --> Flow["Control Flow\n- affectControlFlow\n- isBranch\n- isCall\n- isReturn"]
    IA --> MemAccess["Memory Access\n- mayLoad\n- mayStore\n- loadSize\n- storeSize"]
    IA --> Disasm["Disassembly\n- disassembly"]
    IA --> OpAnalysis["Operand Analysis\n- numOperands\n- operands[]"]
    IA --> Symbol["Symbol Info\n- symbolName\n- moduleName\n- symbolOffset"]
    
    OpAnalysis --> OperandDetails["OperandAnalysis\n- type\n- value\n- size\n- regName\n- regAccess"]
```

Sources: [include/QBDI/InstAnalysis.h:18-202](), [src/Utility/InstAnalysis.cpp:456-580](), [src/fridaStubs.cpp:87-122]()

## Memory Access Tracking

The API provides the ability to track and analyze memory accesses during execution through memory access callbacks.

### Memory Access Types

- `MEMORY_READ`: Track memory reads
- `MEMORY_WRITE`: Track memory writes
- `MEMORY_READ_WRITE`: Track both reads and writes

### Memory Access Flags

- `MEMORY_NO_FLAGS`: No special flags
- `MEMORY_UNKNOWN_SIZE`: Size of access isn't known
- `MEMORY_MINIMUM_SIZE`: Given size is a minimum
- `MEMORY_UNKNOWN_VALUE`: Value of access is unknown

Sources: [tools/frida-qbdi.js:555-593]()

## Basic Usage Pattern

The typical usage pattern for the QBDI Frida JavaScript API involves:

1. Creating a VM instance
2. Specifying memory ranges to instrument
3. Registering callbacks for events
4. Starting execution with instrumentation

```javascript
// Example usage pattern (pseudocode)
const vm = new QBDI.VM();
const state = vm.allocateVirtualStack(process.getCurrentThreadRwxStackAddr(), 0x1000);

// Instrument a module or range
vm.addInstrumentedModule("target.so");
// or
vm.addInstrumentedRange(moduleStart, moduleEnd);

// Register a callback for instruction execution
const instId = vm.addCodeCB(QBDI.PREINST, function(vm, gpr, fpr, data) {
    const instAnalysis = vm.getInstAnalysis();
    console.log(instAnalysis.disassembly);
    return QBDI.CONTINUE;
});

// Register a memory access callback
const memId = vm.addMemAccessCB(QBDI.MEMORY_READ_WRITE, function(vm, gpr, fpr, data) {
    const memAccess = vm.getInstMemoryAccess();
    console.log(`Memory ${memAccess.type == QBDI.MEMORY_READ ? "read" : "write"} at 0x${memAccess.accessAddress.toString(16)}`);
    return QBDI.CONTINUE;
});

// Run instrumentation from a start address
vm.run(targetAddress, stopAddress);
```

Sources: [tools/frida-qbdi.js:20-24]()

## Synchronization with Frida Context

The API provides mechanisms to synchronize register state between Frida and QBDI contexts, allowing seamless integration between the two frameworks.

### Synchronization Directions

- `FRIDA_TO_QBDI`: Transfer Frida's context to QBDI (supported)
- `QBDI_TO_FRIDA`: Transfer QBDI's context to Frida (experimental/limited)

```mermaid
sequenceDiagram
    participant Frida as "Frida Context"
    participant QBDI as "QBDI Context"
    participant Target as "Target Process"
    
    Frida->>+Target: Attach to process
    Target-->>-Frida: Return process context
    
    Frida->>+QBDI: Create VM
    Frida->>QBDI: synchronizeContext(FridaCtx, FRIDA_TO_QBDI)
    
    QBDI->>+Target: Run instrumented code
    Target-->>-QBDI: Return execution results
    
    Note over QBDI,Frida: QBDI_TO_FRIDA direction is experimental
```

Sources: [tools/frida-qbdi.js:994-1014]()

## Advanced Features

### Custom Instruction Rules

The API supports defining custom instruction rules through the `InstrRuleDataCBK` class, allowing fine-grained control over instrumentation.

```javascript
// Example of custom instruction rule (pseudocode)
const rule = new QBDI.InstrRuleDataCBK(
    QBDI.PREINST,             // Position
    callbackFunction,         // Callback function
    userData,                 // User data
    QBDI.PRIORITY_DEFAULT     // Priority
);

vm.addInstrRuleData(ruleId, rule);
```

Sources: [tools/frida-qbdi.js:872-887]()

### Version Compatibility

The API includes version checking to ensure compatibility between the JavaScript bindings and the QBDI library.

```javascript
// Minimum version requirements
const QBDI_MINIMUM_VERSION = (QBDI_MAJOR << 16) | (QBDI_MINOR << 8) | QBDI_PATCH;

// Version check in constructor
if (this.version.integer < QBDI_MINIMUM_VERSION) {
    throw new Error('Invalid QBDI version!');
}
```

Sources: [tools/frida-qbdi.js:25-31](), [tools/frida-qbdi.js:1086-1090]()

## Cross-Platform Considerations

The API adapts to different architectures and platforms:

| Architecture | Register Sets | Special Considerations |
|--------------|--------------|------------------------|
| x86_64 | RAX, RBX, etc. | Optional FS/GS backup, AT&T syntax |
| x86 | EAX, EBX, etc. | AT&T syntax option |
| ARM | R0-R15, CPSR | Local monitor, ARMv4/v5T/v6/v7 modes |
| AArch64 | X0-X30, PC, etc. | Pointer authentication, BTI support |

Sources: [tools/frida-qbdi.js:348-368](), [tools/frida-qbdi.js:824-868]()

## Integration with Frida

The QBDI Frida JavaScript API can be used in Frida scripts to add powerful binary instrumentation capabilities to Frida's existing hooking and inspection features.

```mermaid
flowchart TB
    subgraph "Frida"
        FridaScript["Frida Script"]
        FridaAPI["Frida API\n- Memory\n- Process\n- Module"]
        Hook["Function Hooking"]
    end
    
    subgraph "QBDI JS API"
        VM["QBDI.VM"]
        Instrument["Instrumentation"]
        Analysis["Instruction Analysis"]
        MemTrack["Memory Tracking"]
    end
    
    subgraph "Target Application"
        NativeCode["Native Code"]
        Memory["Memory"]
    end
    
    FridaScript --> FridaAPI
    FridaScript --> VM
    FridaAPI --> NativeCode
    FridaAPI --> Memory
    VM --> Instrument
    Instrument --> NativeCode
    VM --> Analysis
    VM --> MemTrack
    MemTrack --> Memory
    Hook --> NativeCode
```

Sources: [tools/frida-qbdi.js:20-24]()

## Performance Considerations

The API includes warning messages for performance-sensitive configurations, such as using the Duktape runtime without JIT:

```javascript
// Performance warning for Duktape runtime
if (typeof Duktape === 'object') {
    // Warn about duktape runtime (except on iOS...)
    if (Process.platform !== 'darwin' || Process.arch.indexOf("arm") !== 0) {
        console.warn("[!] Warning: using duktape runtime is much slower...");
        console.warn("    => Frida --enable-jit option should be used");
    }
}
```

The VM also provides options to optimize performance:
- `OPT_DISABLE_FPR`: Disable FPU operations
- `OPT_DISABLE_OPTIONAL_FPR`: Disable FPR context switch optimization
- `OPT_DISABLE_MEMORYACCESS_VALUE`: Don't load values for memory access

Sources: [tools/frida-qbdi.js:33-39](), [tools/frida-qbdi.js:799-822]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/llvm/rename_object.py](cmake/llvm/rename_object.py)
- [templates/qbdi_preload_template/qbdi_preload_template.c](templates/qbdi_preload_template/qbdi_preload_template.c)
- [templates/qbdi_template/qbdi_template.c](templates/qbdi_template/qbdi_template.c)
- [tools/QBDIPreload/CMakeLists.txt](tools/QBDIPreload/CMakeLists.txt)
- [tools/QBDIPreload/include/QBDIPreload.h](tools/QBDIPreload/include/QBDIPreload.h)
- [tools/QBDIPreload/src/darwin_preload.c](tools/QBDIPreload/src/darwin_preload.c)
- [tools/QBDIPreload/src/linux_preload.c](tools/QBDIPreload/src/linux_preload.c)
- [tools/validator/CMakeLists.txt](tools/validator/CMakeLists.txt)

</details>



This document provides an overview of the tools and utilities provided with QBDI for dynamic binary instrumentation. These tools facilitate process injection, validation, and development workflows across different platforms.

For detailed information about specific tools, see [QBDIPreload](#4.1), [PyQBDI Preload](#4.2), and [Validator](#4.3). For information about building these tools, see [Build System](#5).

## QBDIPreload System

The QBDIPreload system provides early process injection capabilities for instrumenting applications from startup. It uses platform-specific mechanisms to hook into process initialization and redirect execution to instrumented code.

### QBDIPreload Callback Flow

```mermaid
graph TB
    subgraph "Process Startup"
        ProcessStart["Process Start"]
        LibcStart["__libc_start_main()"]
        DyldInit["DYLD_INSERT_LIBRARIES"]
    end
    
    subgraph "QBDIPreload Callbacks"
        OnStart["qbdipreload_on_start()"]
        OnPremain["qbdipreload_on_premain()"]
        OnMain["qbdipreload_on_main()"]
        OnRun["qbdipreload_on_run()"]
        OnExit["qbdipreload_on_exit()"]
    end
    
    subgraph "Internal Functions"
        HookMain["qbdipreload_hook_main()"]
        SetBreakpoint["setEntryBreakpoint()"]
        CatchEntry["catchEntrypoint()"]
        RedirectExec["redirectExec()"]
    end
    
    subgraph "QBDI Integration"
        InitVM["qbdi_initVM()"]
        AddCallbacks["qbdi_addCodeCB()"]
        RunVM["qbdi_run()"]
    end
    
    ProcessStart --> LibcStart
    ProcessStart --> DyldInit
    LibcStart --> OnStart
    DyldInit --> OnStart
    OnStart --> HookMain
    HookMain --> SetBreakpoint
    SetBreakpoint --> RedirectExec
    RedirectExec --> OnPremain
    OnPremain --> CatchEntry
    CatchEntry --> OnMain
    OnMain --> OnRun
    OnRun --> InitVM
    InitVM --> AddCallbacks
    AddCallbacks --> RunVM
    RunVM --> OnExit
```

Sources: [tools/QBDIPreload/include/QBDIPreload.h:124-158](), [tools/QBDIPreload/src/linux_preload.c:108-138](), [tools/QBDIPreload/src/darwin_preload.c:329-375]()

### Platform-Specific Implementation

QBDIPreload uses different mechanisms for process injection depending on the target platform:

| Platform | Mechanism | Key Components |
|----------|-----------|----------------|
| Linux | `LD_PRELOAD` | `__libc_start_main` interception, signal handling |
| macOS | `DYLD_INSERT_LIBRARIES` | Mach exception handling, `DYLD_INTERPOSE` |
| Windows | DLL injection | `DllMain` constructor |

The core callback interface remains consistent across platforms, with platform-specific implementations handling the underlying injection mechanisms.

Sources: [tools/QBDIPreload/src/linux_preload.c:207-231](), [tools/QBDIPreload/src/darwin_preload.c:481-494]()

## Validator System

The Validator provides a comparison framework that runs the same code both natively and under QBDI instrumentation to verify correctness. It uses a multi-process architecture with pipes for communication between the instrumented and native execution contexts.

### Validator Architecture

```mermaid
graph TB
    subgraph "Validator Components"
        ValidatorLib["validator (shared library)"]
        MasterProcess["master.cpp"]
        InstrumentedProcess["instrumented.cpp"]
        ValidatorEngine["validatorengine.cpp"]
        PipesComm["pipes.cpp"]
    end
    
    subgraph "Platform Support"
        LinuxValidator["linux_validator.cpp"]
        LinuxProcess["linux_process.cpp"]
        DarwinValidator["darwin_validator.cpp"]
        DarwinProcess["darwin_process.cpp"]
    end
    
    subgraph "Architecture Support"
        X86Validator["X86/validator_X86.cpp"]
        X86_64Validator["X86_64/validator_X86_64.cpp"]
        ARMValidator["ARM/validator_ARM.cpp"]
        AArch64Validator["AARCH64/validator_AARCH64.cpp"]
    end
    
    subgraph "Dependencies"
        QBDIPreloadDep["QBDIPreload"]
        QBDIStatic["QBDI_static"]
        SpdlogDep["spdlog"]
    end
    
    ValidatorLib --> MasterProcess
    ValidatorLib --> InstrumentedProcess
    ValidatorLib --> ValidatorEngine
    ValidatorLib --> PipesComm
    
    ValidatorLib --> LinuxValidator
    ValidatorLib --> DarwinValidator
    LinuxValidator --> LinuxProcess
    DarwinValidator --> DarwinProcess
    
    ValidatorLib --> X86Validator
    ValidatorLib --> X86_64Validator
    ValidatorLib --> ARMValidator
    ValidatorLib --> AArch64Validator
    
    ValidatorLib --> QBDIPreloadDep
    ValidatorLib --> QBDIStatic
    ValidatorLib --> SpdlogDep
```

Sources: [tools/validator/CMakeLists.txt:1-45]()

## Code Templates

QBDI provides template projects that demonstrate proper usage patterns and serve as starting points for instrumentation projects.

### QBDI Template

The basic QBDI template ([templates/qbdi_template/qbdi_template.c]()) demonstrates:
- VM initialization with `qbdi_initVM()`
- Virtual stack allocation with `qbdi_allocateVirtualStack()`
- Callback registration with `qbdi_addCodeRangeCB()`
- Module instrumentation with `qbdi_addInstrumentedModuleFromAddr()`
- Function execution with `qbdi_call()`

### QBDIPreload Template

The QBDIPreload template ([templates/qbdi_preload_template/qbdi_preload_template.c]()) shows:
- Required callback implementations
- `QBDIPRELOAD_INIT` macro usage
- Instruction analysis with `qbdi_getInstAnalysis()`
- Callback registration patterns
- Return code handling

Sources: [templates/qbdi_template/qbdi_template.c:1-62](), [templates/qbdi_preload_template/qbdi_preload_template.c:1-43]()

## Build Utilities

### Object Renaming Script

The `rename_object.py` script provides functionality for modifying static libraries, particularly for handling universal binaries on macOS. Key capabilities include:

- Universal binary manipulation with `lipo`
- Object file extraction and archiving
- Symbol renaming for conflict resolution
- Multi-architecture support

The script is used during the LLVM integration build process to resolve symbol conflicts when linking multiple versions of LLVM objects.

Sources: [cmake/llvm/rename_object.py:1-167]()

## Integration Patterns

### Callback Return Codes

All QBDIPreload callbacks use a consistent return code system:

| Code | Constant | Meaning |
|------|----------|---------|
| 0 | `QBDIPRELOAD_NO_ERROR` | Operation completed successfully |
| 1 | `QBDIPRELOAD_NOT_HANDLED` | Step not handled, use default behavior |
| 2 | `QBDIPRELOAD_ERR_STARTUP_FAILED` | Error in startup process |

### Context Conversion

Platform-specific context structures are converted to QBDI states using:
- `qbdipreload_threadCtxToGPRState()` for general-purpose registers
- `qbdipreload_floatCtxToFPRState()` for floating-point registers

These functions abstract platform differences in register state representation.

Sources: [tools/QBDIPreload/include/QBDIPreload.h:32-37](), [tools/QBDIPreload/include/QBDIPreload.h:84-94]()

---

# Page: QBDIPreload

# QBDIPreload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/llvm/rename_object.py](cmake/llvm/rename_object.py)
- [templates/qbdi_preload_template/qbdi_preload_template.c](templates/qbdi_preload_template/qbdi_preload_template.c)
- [templates/qbdi_template/qbdi_template.c](templates/qbdi_template/qbdi_template.c)
- [tools/QBDIPreload/CMakeLists.txt](tools/QBDIPreload/CMakeLists.txt)
- [tools/QBDIPreload/include/QBDIPreload.h](tools/QBDIPreload/include/QBDIPreload.h)
- [tools/QBDIPreload/src/darwin_preload.c](tools/QBDIPreload/src/darwin_preload.c)
- [tools/QBDIPreload/src/linux_preload.c](tools/QBDIPreload/src/linux_preload.c)
- [tools/validator/CMakeLists.txt](tools/validator/CMakeLists.txt)

</details>



QBDIPreload is a static library providing early process injection capabilities for QBDI instrumentation. It implements platform-specific preloading mechanisms that intercept process startup before the main function executes, enabling transparent binary instrumentation without source code modification.

For direct QBDI usage without preloading, see the [Core Engine](#2) and [API Reference](#3) sections.

## Overview

QBDIPreload implements process injection through platform-specific shared library preloading mechanisms:

- **Linux**: `LD_PRELOAD` with `__libc_start_main` interception
- **macOS**: `DYLD_INSERT_LIBRARIES` with Mach exception handling

The library exposes a callback-based API allowing users to hook into critical execution phases from process startup to termination.

**QBDIPreload Component Architecture**

```mermaid
graph TB
    subgraph "Target Process"
        main_func["main()"]
        libc_start["__libc_start_main"]
        exit_func["exit()/_exit()"]
    end

    subgraph "QBDIPreload Static Library"
        qbdipreload_hook_init["qbdipreload_hook_init()"]
        setEntryBreakpoint["setEntryBreakpoint()"]
        redirectExec["redirectExec()"]
        catchEntrypoint["catchEntrypoint()"]
    end

    subgraph "User Implementation"
        QBDIPRELOAD_INIT["QBDIPRELOAD_INIT macro"]
        qbdipreload_on_start["qbdipreload_on_start()"]
        qbdipreload_on_main["qbdipreload_on_main()"]
        qbdipreload_on_run["qbdipreload_on_run()"]
    end

    subgraph "QBDI Core"
        VMInstanceRef["VMInstanceRef"]
        qbdi_initVM["qbdi_initVM()"]
        qbdi_run["qbdi_run()"]
    end

    QBDIPRELOAD_INIT --> qbdipreload_hook_init
    qbdipreload_hook_init --> setEntryBreakpoint
    libc_start --> redirectExec
    redirectExec --> catchEntrypoint
    catchEntrypoint --> qbdipreload_on_start
    qbdipreload_on_start --> qbdipreload_on_main
    qbdipreload_on_main --> qbdipreload_on_run
    qbdipreload_on_run --> qbdi_initVM
    qbdi_initVM --> VMInstanceRef
    VMInstanceRef --> qbdi_run
    exit_func --> qbdipreload_on_exit["qbdipreload_on_exit()"]
```

Sources: [tools/QBDIPreload/src/linux_preload.c:207-231](), [tools/QBDIPreload/src/darwin_preload.c:481-494](), [tools/QBDIPreload/include/QBDIPreload.h:117-158]()

## Injection Implementation

QBDIPreload implements platform-specific injection mechanisms through function interception and breakpoint insertion.

### Function Interception

| Platform | Hook Function | Implementation |
|----------|---------------|----------------|
| Linux | `__libc_start_main` | [linux_preload.c:207-231]() |
| macOS | `qbdipreload_hook_init` constructor | [darwin_preload.c:481-494]() |

### Execution Control Flow

**QBDIPreload Execution Sequence**

```mermaid
sequenceDiagram
    participant LD as "LD_PRELOAD/DYLD_INSERT_LIBRARIES"
    participant constructor as "qbdipreload_hook_init()"
    participant hook_main as "qbdipreload_hook_main()"
    participant setBreak as "setEntryBreakpoint()"
    participant signal as "redirectExec()"
    participant catch as "catchEntrypoint()"
    participant callbacks as "User Callbacks"
    participant vm as "QBDI::VM"

    LD->>constructor: "Load preload library"
    constructor->>hook_main: "qbdipreload_on_start() == NOT_HANDLED"
    hook_main->>setBreak: "Set breakpoint at main()"
    setBreak->>signal: "Configure signal/exception handler"
    
    Note over signal: Process starts, hits breakpoint
    
    signal->>catch: "redirectExec() -> catchEntrypoint()"
    catch->>callbacks: "qbdipreload_on_premain()"
    catch->>callbacks: "qbdipreload_on_main()"
    
    alt Default Handler
        catch->>vm: "qbdi_initVM()"
        catch->>vm: "qbdi_instrumentAllExecutableMaps()"
        catch->>callbacks: "qbdipreload_on_run(vm, start, stop)"
        callbacks->>vm: "qbdi_run()"
    else Custom Handler
        callbacks->>vm: "Custom VM setup"
    end
```

Sources: [tools/QBDIPreload/src/linux_preload.c:140-160](), [tools/QBDIPreload/src/darwin_preload.c:378-446]()

### Breakpoint Mechanism

QBDIPreload uses architecture-specific breakpoints to intercept execution:

- **Linux**: Signal-based breakpoint handling with `SIGBRK` and `redirectExec`
- **macOS**: Mach exception handling with `EXC_MASK_BREAKPOINT`

**Breakpoint Implementation Details**

```mermaid
graph LR
    subgraph "Linux Implementation"
        setEntryBreakpoint_linux["setEntryBreakpoint()"]
        SIGBRK["SIGBRK signal"]
        redirectExec_linux["redirectExec()"]
    end
    
    subgraph "macOS Implementation"  
        setEntryBreakpoint_darwin["setEntryBreakpoint()"]
        mach_exception["Mach Exception"]
        redirectExec_darwin["redirectExec()"]
    end
    
    subgraph "Common"
        catchEntrypoint["catchEntrypoint()"]
        unsetEntryBreakpoint["unsetEntryBreakpoint()"]
    end
    
    setEntryBreakpoint_linux --> SIGBRK
    SIGBRK --> redirectExec_linux
    setEntryBreakpoint_darwin --> mach_exception  
    mach_exception --> redirectExec_darwin
    redirectExec_linux --> catchEntrypoint
    redirectExec_darwin --> catchEntrypoint
    catchEntrypoint --> unsetEntryBreakpoint
```

Sources: [tools/QBDIPreload/src/linux_preload.c:58-106](), [tools/QBDIPreload/src/darwin_preload.c:130-219]()

## Callback API

QBDIPreload defines five mandatory callback functions that users must implement. These callbacks are declared as external functions in [QBDIPreload.h:117-158]() and provide hooks into the injection process.

### Callback Function Signatures

| Function | Parameters | Purpose |
|----------|------------|---------|
| `qbdipreload_on_start` | `void *main` | Called during process initialization with main function address |
| `qbdipreload_on_premain` | `void *gprCtx, void *fpuCtx` | Called when breakpoint triggers, provides platform thread contexts |
| `qbdipreload_on_main` | `int argc, char **argv` | Called when execution is redirected to `catchEntrypoint` |
| `qbdipreload_on_run` | `VMInstanceRef vm, rword start, rword stop` | Called with initialized QBDI VM ready for execution |
| `qbdipreload_on_exit` | `int status` | Called during process termination |

### Return Value Handling

All callbacks return integer status codes:

- `QBDIPRELOAD_NO_ERROR` (0): Callback handled the event
- `QBDIPRELOAD_NOT_HANDLED` (1): Use default behavior
- `QBDIPRELOAD_ERR_STARTUP_FAILED` (2): Fatal startup error

**Callback Decision Flow**

```mermaid
flowchart TD
    qbdipreload_on_start["qbdipreload_on_start(main)"] 
    decision1{Return Value}
    qbdipreload_hook_main["qbdipreload_hook_main(main)"]
    setEntryBreakpoint["setEntryBreakpoint()"]
    
    qbdipreload_on_premain["qbdipreload_on_premain(gprCtx, fpuCtx)"]
    qbdipreload_on_main["qbdipreload_on_main(argc, argv)"]
    decision2{Return Value}
    
    default_handler["Default Handler:<br/>qbdi_initVM()<br/>qbdi_instrumentAllExecutableMaps()"]
    qbdipreload_on_run["qbdipreload_on_run(vm, start, stop)"]
    
    custom_handler["Custom Handler<br/>(user implementation)"]
    
    exit_intercept["exit() interception"]
    qbdipreload_on_exit["qbdipreload_on_exit(status)"]
    
    qbdipreload_on_start --> decision1
    decision1 -->|QBDIPRELOAD_NOT_HANDLED| qbdipreload_hook_main
    decision1 -->|QBDIPRELOAD_NO_ERROR| custom_handler
    qbdipreload_hook_main --> setEntryBreakpoint
    setEntryBreakpoint --> qbdipreload_on_premain
    qbdipreload_on_premain --> qbdipreload_on_main
    qbdipreload_on_main --> decision2
    decision2 -->|QBDIPRELOAD_NOT_HANDLED| default_handler
    decision2 -->|QBDIPRELOAD_NO_ERROR| custom_handler
    default_handler --> qbdipreload_on_run
    custom_handler --> exit_intercept
    qbdipreload_on_run --> exit_intercept
    exit_intercept --> qbdipreload_on_exit
```

Sources: [tools/QBDIPreload/include/QBDIPreload.h:32-37](), [tools/QBDIPreload/src/linux_preload.c:108-138]()

### Context Conversion Functions

QBDIPreload provides platform-agnostic context conversion utilities:

| Function | Purpose | Usage Context |
|----------|---------|---------------|
| `qbdipreload_threadCtxToGPRState` | Convert platform thread context to `GPRState` | `qbdipreload_on_premain` |
| `qbdipreload_floatCtxToFPRState` | Convert platform float context to `FPRState` | `qbdipreload_on_premain` |

These functions handle platform differences between Linux `ucontext_t` and macOS `THREAD_STATE` structures.

Sources: [tools/QBDIPreload/include/QBDIPreload.h:84-94](), [tools/QBDIPreload/src/linux_preload.c:148-149]()

## Platform Implementations

QBDIPreload provides separate implementations for Linux and macOS with fundamentally different injection approaches.

### Linux Implementation

**Linux Injection Mechanism**

```mermaid
graph TB
    LD_PRELOAD["LD_PRELOAD environment"]
    libc_start_main["__libc_start_main() override"]
    qbdipreload_hook_main["qbdipreload_hook_main()"]
    setEntryBreakpoint["setEntryBreakpoint()"]
    correctAddress["correctAddress()"]
    mprotect["mprotect() calls"]
    SIGBRK["SIGBRK signal"]
    redirectExec["redirectExec()"]
    dlsym_exit["dlsym(RTLD_NEXT, exit)"]
    
    LD_PRELOAD --> libc_start_main
    libc_start_main --> qbdipreload_hook_main
    qbdipreload_hook_main --> setEntryBreakpoint
    setEntryBreakpoint --> correctAddress
    setEntryBreakpoint --> mprotect
    mprotect --> SIGBRK
    SIGBRK --> redirectExec
    libc_start_main --> dlsym_exit
```

**Key Linux Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `__libc_start_main` | [linux_preload.c:207-231]() | Intercepts libc startup |
| `setEntryBreakpoint` | [linux_preload.c:58-78]() | Inserts architecture-specific breakpoint |
| `redirectExec` | [linux_preload.c:140-160]() | Signal handler for breakpoint |
| `correctAddress` | Architecture-specific headers | Handles architecture breakpoint encoding |

**Linux Exit Interception:**
- `exit()` and `_exit()` are overridden using `dlsym(RTLD_NEXT, "exit")`
- Original functions called after `qbdipreload_on_exit` callback

Sources: [tools/QBDIPreload/src/linux_preload.c:185-201]()

### macOS Implementation

**macOS Injection Mechanism**

```mermaid
graph TB
    DYLD_INSERT["DYLD_INSERT_LIBRARIES"]
    constructor["__attribute__((constructor))"]
    qbdipreload_hook_init["qbdipreload_hook_init()"]
    getEntrypointAddress["getEntrypointAddress()"]
    _dyld_get_image_header["_dyld_get_image_header()"]
    setEntryBreakpoint_darwin["setEntryBreakpoint()"]
    writeCode["writeCode()"]
    mach_vm_remap["mach_vm_remap()"]
    setupExceptionHandler["setupExceptionHandler()"]
    EXC_MASK_BREAKPOINT["EXC_MASK_BREAKPOINT"]
    redirectExec_darwin["redirectExec()"]
    DYLD_INTERPOSE["DYLD_INTERPOSE macro"]
    
    DYLD_INSERT --> constructor
    constructor --> qbdipreload_hook_init
    qbdipreload_hook_init --> getEntrypointAddress
    getEntrypointAddress --> _dyld_get_image_header
    qbdipreload_hook_init --> setEntryBreakpoint_darwin
    setEntryBreakpoint_darwin --> writeCode
    writeCode --> mach_vm_remap
    qbdipreload_hook_init --> setupExceptionHandler
    setupExceptionHandler --> EXC_MASK_BREAKPOINT
    EXC_MASK_BREAKPOINT --> redirectExec_darwin
    constructor --> DYLD_INTERPOSE
```

**Key macOS Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `getEntrypointAddress` | [darwin_preload.c:221-327]() | Parses Mach-O headers for entry point |
| `writeCode` | [darwin_preload.c:68-122]() | Safely modifies executable memory |
| `setupExceptionHandler` | darwin_exceptd.h | Sets up Mach exception handling |
| `DYLD_INTERPOSE` | [darwin_preload.c:470-479]() | Interposes exit functions |

**macOS Entry Point Detection:**
- Analyzes Mach-O `LC_MAIN` and `LC_UNIXTHREAD` load commands
- Handles both modern and legacy entry point formats
- Uses `_dyld_get_image_vmaddr_slide()` for ASLR adjustment

Sources: [tools/QBDIPreload/src/darwin_preload.c:481-494](), [tools/QBDIPreload/src/darwin_preload.c:286-326]()

### Architecture Support

Both platforms support multiple architectures through conditional compilation:

| Architecture | Linux Support | macOS Support |
|--------------|---------------|---------------|
| X86 | [X86/linux_X86.h]() | [X86/osx_X86.h]() |
| X86_64 | [X86_64/linux_X86_64.h]() | [X86_64/osx_X86_64.h]() |
| ARM | [ARM/linux_ARM.h]() | Not supported |
| AArch64 | [AARCH64/linux_AARCH64.h]() | [AARCH64/osx_AARCH64.h]() |

Sources: [tools/QBDIPreload/src/linux_preload.c:31-41](), [tools/QBDIPreload/src/darwin_preload.c:40-48]()

## Usage Implementation

### Library Setup

QBDIPreload requires users to create a shared library implementing the callback interface. The setup process involves:

1. **Include required headers**: `#include "QBDIPreload.h"`
2. **Use initialization macro**: `QBDIPRELOAD_INIT;` - expands to platform-specific constructor
3. **Implement callback functions**: All five callbacks must be defined
4. **Link against QBDIPreload**: Static library provides platform implementation

### Template Analysis

The provided template [templates/qbdi_preload_template/qbdi_preload_template.c]() demonstrates typical usage patterns:

**Template Structure Breakdown**

```mermaid
graph TB
    include["#include \"QBDIPreload.h\""]
    init_macro["QBDIPRELOAD_INIT;"]
    callback_onInstruction["onInstruction() callback"]
    callback_on_start["qbdipreload_on_start()"]
    callback_on_premain["qbdipreload_on_premain()"] 
    callback_on_main["qbdipreload_on_main()"]
    callback_on_run["qbdipreload_on_run()"]
    callback_on_exit["qbdipreload_on_exit()"]
    qbdi_getInstAnalysis["qbdi_getInstAnalysis()"]
    qbdi_addCodeCB["qbdi_addCodeCB()"]
    qbdi_run["qbdi_run()"]
    
    include --> init_macro
    init_macro --> callback_on_start
    callback_on_start --> callback_on_premain
    callback_on_premain --> callback_on_main
    callback_on_main --> callback_on_run
    callback_on_run --> qbdi_addCodeCB
    qbdi_addCodeCB --> callback_onInstruction
    callback_onInstruction --> qbdi_getInstAnalysis
    callback_on_run --> qbdi_run
    callback_on_run --> callback_on_exit
```

**Key Template Components:**

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `QBDIPRELOAD_INIT` | Platform-specific constructor macro | Calls `qbdipreload_hook_init()` |
| `onInstruction` | `VMAction` callback | Custom instruction processing |
| `qbdi_getInstAnalysis` | QBDI API call | Retrieves instruction analysis data |
| `QBDI_ANALYSIS_SYMBOL` | Analysis flag | Enables symbol name resolution |

Sources: [templates/qbdi_preload_template/qbdi_preload_template.c:4](), [templates/qbdi_preload_template/qbdi_preload_template.c:36-40]()

### Runtime Execution

**Environment Variable Usage:**

| Platform | Environment Variable | Example |
|----------|---------------------|---------|
| Linux | `LD_PRELOAD` | `LD_PRELOAD=./libpreload.so ./target` |
| macOS | `DYLD_INSERT_LIBRARIES` | `DYLD_INSERT_LIBRARIES=./libpreload.dylib ./target` |

**Preload Detection:**
- Linux: Checks `getenv("LD_PRELOAD")` in `__libc_start_main`
- macOS: Checks `getenv("DYLD_INSERT_LIBRARIES")` in `qbdipreload_hook_init`

Sources: [tools/QBDIPreload/src/linux_preload.c:217](), [tools/QBDIPreload/src/darwin_preload.c:483]()

### Default Handler Behavior

When callbacks return `QBDIPRELOAD_NOT_HANDLED`, the default handler executes:

**Default Handler Implementation**

```mermaid
graph LR
    not_handled["QBDIPRELOAD_NOT_HANDLED"]
    qbdi_initVM["qbdi_initVM(&vm, NULL, NULL, 0)"]
    qbdi_instrumentAllExecutableMaps["qbdi_instrumentAllExecutableMaps(vm)"]
    removeConflictModule["removeConflictModule()"]
    qbdi_setGPRState["qbdi_setGPRState(vm, &ENTRY_GPR)"]
    qbdi_setFPRState["qbdi_setFPRState(vm, &ENTRY_FPR)"]
    qbdipreload_on_run["qbdipreload_on_run(vm, start, stop)"]
    
    not_handled --> qbdi_initVM
    qbdi_initVM --> qbdi_instrumentAllExecutableMaps
    qbdi_instrumentAllExecutableMaps --> removeConflictModule
    removeConflictModule --> qbdi_setGPRState
    qbdi_setGPRState --> qbdi_setFPRState
    qbdi_setFPRState --> qbdipreload_on_run
```

The default handler initializes a QBDI VM, instruments all executable memory mappings, and restores the original thread state.

Sources: [tools/QBDIPreload/src/linux_preload.c:115-137](), [tools/QBDIPreload/src/darwin_preload.c:345-374]()

## Advanced Implementation Details

### Module Conflict Handling

QBDIPreload implements conflict avoidance to prevent instrumentation of incompatible modules:

**Linux Conflict Resolution:**
- `qbdi_removeInstrumentedModuleFromAddr(vm, (rword)&catchEntrypoint)`
- `removeConflictModule(vm, modules, size)` - filters problematic modules

**macOS Conflict Resolution:**
- Excludes modules containing "libsystem" substring
- Uses `qbdi_removeInstrumentedModule(vm, modules[i])`

Sources: [tools/QBDIPreload/src/linux_preload.c:124-127](), [tools/QBDIPreload/src/darwin_preload.c:357-360]()

### Architecture-Specific Implementations

**Architecture Support Matrix**

```mermaid
graph TB
    subgraph "Architecture Headers"
        X86_linux["X86/linux_X86.h"]
        X86_64_linux["X86_64/linux_X86_64.h"] 
        ARM_linux["ARM/linux_ARM.h"]
        AARCH64_linux["AARCH64/linux_AARCH64.h"]
        X86_osx["X86/osx_X86.h"]
        X86_64_osx["X86_64/osx_X86_64.h"]
        AARCH64_osx["AARCH64/osx_AARCH64.h"]
    end
    
    subgraph "Common Functions"
        correctAddress["correctAddress()"]
        prepareStack["prepareStack()"]
        setPC["setPC()"]
        getReturnAddress["getReturnAddress()"]
        qbdipreload_threadCtxToGPRState["qbdipreload_threadCtxToGPRState()"]
        qbdipreload_floatCtxToFPRState["qbdipreload_floatCtxToFPRState()"]
    end
    
    X86_linux --> correctAddress
    X86_64_linux --> prepareStack
    ARM_linux --> setPC
    AARCH64_linux --> getReturnAddress
    X86_osx --> qbdipreload_threadCtxToGPRState
    X86_64_osx --> qbdipreload_floatCtxToFPRState
    AARCH64_osx --> setPC
```

Each architecture header provides platform and architecture-specific implementations for:

| Function | Purpose | Platform Variance |
|----------|---------|-------------------|
| `correctAddress` | Breakpoint instruction encoding | Different opcodes per architecture |
| `prepareStack` | Stack setup for redirected execution | ABI-specific calling conventions |
| `setPC` | Program counter manipulation | Register name differences |
| `getReturnAddress` | Extract return address from stack | Stack layout differences |

Sources: [tools/QBDIPreload/src/linux_preload.c:31-41](), [tools/QBDIPreload/src/darwin_preload.c:40-48]()

### Memory Management

**Linux Memory Protection:**
- Uses `mprotect()` to modify memory protection for breakpoint insertion
- Handles page boundary spanning with two-page modification
- Restores original protection after modification

**macOS Memory Management:**
- Uses `mach_vm_remap()` for safe memory modification
- Creates temporary page copies for modification
- Leverages Mach VM subsystem for memory manipulation

**Stack Allocation:**
- Both platforms allocate `STACK_SIZE` (8388608 bytes) for fake stack
- Linux uses `mmap(MAP_PRIVATE | MAP_ANONYMOUS)`
- macOS uses `mach_vm_map()` with appropriate protections

Sources: [tools/QBDIPreload/src/linux_preload.c:58-78](), [tools/QBDIPreload/src/darwin_preload.c:68-122]()

## 7. Integration with QBDI Validator

QBDIPreload is also used by the QBDI Validator system, which verifies the correctness of QBDI's instrumentation by comparing execution with and without instrumentation.

```mermaid
flowchart LR
    subgraph "Validator System"
        Master["Master Process"]
        Instrumented["Instrumented Process"]
        ValidatorEngine["Validator Engine"]
    end
    
    QBDIPreload["QBDIPreload Library"] --> Instrumented
    ValidatorEngine <--> Master
    ValidatorEngine <--> Instrumented
```

The Validator uses QBDIPreload to inject instrumentation into test processes and compare their behavior with non-instrumented versions.

Sources: [tools/validator/CMakeLists.txt:37]()

## 8. Limitations and Considerations

- **Dynamic library dependencies**: Target applications must use dynamic linking; statically linked binaries cannot be instrumented with QBDIPreload
- **System libraries**: QBDIPreload typically avoids instrumenting system libraries to prevent conflicts
- **Permissions**: On some platforms, system security features may prevent preloading (e.g., SIP on macOS, SELinux on Linux)
- **Performance**: The instrumentation process adds overhead to the target application
- **Platform-specific behavior**: Some features may work differently across platforms due to the underlying injection mechanisms

Sources: [tools/QBDIPreload/src/linux_preload.c:123-127](), [tools/QBDIPreload/src/darwin_preload.c:354-365]()

---

# Page: PyQBDI Preload

# PyQBDI Preload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pyqbdi/coverage.py](examples/pyqbdi/coverage.py)
- [examples/pyqbdi/trace_sin.py](examples/pyqbdi/trace_sin.py)
- [tools/pyqbdi/fix_preload_lib_osx.py](tools/pyqbdi/fix_preload_lib_osx.py)
- [tools/pyqbdi/preload.cpp](tools/pyqbdi/preload.cpp)
- [tools/pyqbdi/pyqbdi_module.cpp](tools/pyqbdi/pyqbdi_module.cpp)
- [tools/pyqbdi/pyqbdipreload.py](tools/pyqbdi/pyqbdipreload.py)

</details>



## Purpose and Scope

PyQBDI Preload is a command-line utility and library that enables dynamic binary instrumentation of target programs using Python scripts. It provides a mechanism to inject the QBDI framework into a running program and control the instrumentation through Python. This page covers the architecture, usage, and implementation details of the PyQBDI Preload system.

For information about the general Python bindings of QBDI, see [Python API (PyQBDI)](#3.3). For details on the C/C++ preload mechanism, see [QBDIPreload](#4.1).

## Architecture Overview

PyQBDI Preload bridges the gap between Python scripting and binary instrumentation by combining the QBDI engine with Python's flexibility. The system consists of several components that work together to enable Python-based instrumentation of binary programs.

### PyQBDI Preload Architecture Diagram

```mermaid
flowchart TB
    subgraph "User Components"
        PythonScript["Python Script\n(PYQBDI_TOOL)"]
        TargetBinary["Target Binary"]
    end
    
    subgraph "PyQBDI Preload System"
        PyQBDIPreload["pyqbdipreload.py\n(Command-line launcher)"]
        PreloadLib["PyQBDI Preload Library\n(pyqbdipreloadlib)"]
        PythonInterpreter["Embedded Python\nInterpreter"]
        QBDIEngine["QBDI Engine"]
    end
    
    User["User"] -->|"Invokes"| PyQBDIPreload
    PyQBDIPreload -->|"1. Sets env vars\n(LD_PRELOAD/DYLD_INSERT_LIBRARIES)"| PreloadLib
    PyQBDIPreload -->|"2. Executes with args"| TargetBinary
    PyQBDIPreload -->|"3. Sets PYQBDI_TOOL env var"| PythonScript
    
    PreloadLib -->|"1. Initializes"| PythonInterpreter
    PreloadLib -->|"2. Initializes"| QBDIEngine
    PreloadLib -->|"3. Loads"| PythonScript
    PythonScript -->|"4. Calls pyqbdipreload_on_run()"| QBDIEngine
    QBDIEngine -->|"Instruments"| TargetBinary
```

Sources: [tools/pyqbdi/pyqbdipreload.py:87-147](), [tools/pyqbdi/preload.cpp:57-133]()

### Component Flow Diagram

```mermaid
sequenceDiagram
    participant User as User
    participant PyLoader as pyqbdipreload.py
    participant TargetBin as Target Binary
    participant PreloadLib as PyQBDI Preload Library
    participant Python as Python Interpreter
    participant Script as User Python Script
    participant QBDI as QBDI Engine

    User->>PyLoader: Execute with script and target args
    PyLoader->>PyLoader: Identify platform and preload library
    PyLoader->>PyLoader: Set up environment variables
    PyLoader->>TargetBin: Execute target binary
    
    TargetBin->>PreloadLib: Load preload library (via OS loader)
    PreloadLib->>Python: Initialize Python interpreter
    PreloadLib->>Python: Import modules and setup environment
    PreloadLib->>Script: Load script (from PYQBDI_TOOL env var)
    
    Script->>Script: Initialize instrumentation
    PreloadLib->>QBDI: Initialize QBDI VM
    PreloadLib->>Script: Call pyqbdipreload_on_run(vm, start, stop)
    Script->>QBDI: Register callbacks and memory tracking
    Script->>QBDI: Run VM from start to stop address
    
    QBDI->>TargetBin: Execute and instrument target code
    QBDI->>Script: Trigger callbacks during execution
    
    PreloadLib->>Python: Clean up Python (on exit)
    PreloadLib->>TargetBin: Return to normal execution
```

Sources: [tools/pyqbdi/pyqbdipreload.py:88-146](), [tools/pyqbdi/preload.cpp:72-133]()

## Using PyQBDI Preload

The PyQBDI Preload system is designed to be simple to use while providing powerful instrumentation capabilities.

### Command Line Usage

The basic command syntax for PyQBDI Preload is:

```
python -m pyqbdi.pyqbdipreload <instrumentation_script.py> <target_program> [program_args...]
```

Where:
- `<instrumentation_script.py>` is your Python script that defines the instrumentation
- `<target_program>` is the program to instrument
- `[program_args...]` are the arguments to pass to the target program

Sources: [tools/pyqbdi/pyqbdipreload.py:90-96]()

### Platform-Specific Considerations

PyQBDI Preload works differently depending on the platform:

| Platform | Mechanism | Environment Variables | Notes |
|----------|-----------|------------------------|-------|
| Linux | LD_PRELOAD | `LD_PRELOAD`, `LD_BIND_NOW=1` | Needs to find Python library |
| macOS | DYLD_INSERT_LIBRARIES | `DYLD_INSERT_LIBRARIES`, `DYLD_BIND_AT_LAUNCH=1` | Requires special handling for dynamic libraries |
| Windows | Injection | Uses a separate injector binary | Finds injector binary in path or QBDI directory |

Sources: [tools/pyqbdi/pyqbdipreload.py:106-131](), [tools/pyqbdi/fix_preload_lib_osx.py:7-92]()

## Writing Instrumentation Scripts

The PyQBDI Preload system expects your Python script to define a specific function that will be called when the target program is ready for instrumentation.

### Required Function

Your script must define this function:

```python
def pyqbdipreload_on_run(vm, start, stop):
    # vm: QBDI VM instance
    # start: Start address for instrumentation
    # stop: Stop address for instrumentation
    
    # Your instrumentation code here
    
    # Run the instrumented program
    vm.run(start, stop)
```

This function is called when the target program is ready to be executed under QBDI's control.

Sources: [tools/pyqbdi/preload.cpp:112-122]()

### Instrumentation Patterns

There are several common patterns for instrumentation:

1. **Basic Block Tracking**: Register callbacks for basic block events to track execution flow.
2. **Memory Access Analysis**: Track memory reads and writes.
3. **Function Tracing**: Instrument specific functions.
4. **Code Coverage**: Record which parts of the code are executed.

Sources: [examples/pyqbdi/coverage.py:8-93]()

## Implementation Details

### PyQBDI Preload Command Line Utility

The `pyqbdipreload.py` script handles:

1. Parsing command line arguments
2. Finding the appropriate preload library for the current platform
3. Setting up the necessary environment variables
4. Executing the target program with the preload library

Sources: [tools/pyqbdi/pyqbdipreload.py:27-146]()

### PyQBDI Preload Library

The preload library (implemented in `preload.cpp`) is the bridge between the QBDI instrumentation engine and the Python script:

```mermaid
flowchart LR
    subgraph "Preload Library Implementation"
        QBDIPRELOAD_INIT["QBDIPRELOAD_INIT\nMacro"]
        qbdipreload_on_start["qbdipreload_on_start()"]
        qbdipreload_on_premain["qbdipreload_on_premain()"]
        qbdipreload_on_main["qbdipreload_on_main()"]
        qbdipreload_on_run["qbdipreload_on_run()"]
        qbdipreload_on_exit["qbdipreload_on_exit()"]
    end
    
    QBDIPRELOAD_INIT -->|"Init sequence"| qbdipreload_on_start
    qbdipreload_on_start -->|"Early setup"| qbdipreload_on_premain
    qbdipreload_on_premain -->|"Main entry"| qbdipreload_on_main
    qbdipreload_on_main -->|"Python init"| qbdipreload_on_run
    qbdipreload_on_run -->|"Call user script"| UserScript["User's pyqbdipreload_on_run()"]
    UserScript -->|"Program exit"| qbdipreload_on_exit
    qbdipreload_on_exit -->|"Python cleanup"| End["End"]
```

The key steps in the preload library are:

1. **Initialization**: The library initializes the QBDI preload system.
2. **Python Setup**: The embedded Python interpreter is initialized.
3. **Script Loading**: The script specified in the `PYQBDI_TOOL` environment variable is loaded.
4. **VM Initialization**: A QBDI VM instance is created for the target process.
5. **Script Execution**: The `pyqbdipreload_on_run` function in the user's script is called.
6. **Cleanup**: The Python interpreter is cleaned up on program exit.

Sources: [tools/pyqbdi/preload.cpp:57-133]()

### Python Environment Setup

The preload library embeds a Python interpreter and sets up the environment:

1. The Python interpreter is initialized
2. Command line arguments are passed to the Python `sys.argv`
3. Potentially problematic environment variables are removed to avoid recursive preloading
4. The script specified in `PYQBDI_TOOL` is loaded
5. The `pyqbdipreload_on_run` function is called when the program is ready to run

Sources: [tools/pyqbdi/preload.cpp:71-110]()

## Example: Code Coverage Tool

Here's an example of a code coverage tool implemented using PyQBDI Preload:

```mermaid
flowchart TD
    subgraph "Coverage Tool Implementation"
        CovInit["Initialize statistics\n- addrs: set()\n- sizes: dict()"]
        RegisterCallback["Register BASIC_BLOCK_ENTRY callback"]
        AtexitRegister["Register writeCoverage with atexit"]
        VMRun["Run VM"]
        
        BBCallback["vmCB function\n- Record basic block address\n- Record basic block size"]
        WriteCoverage["writeCoverage function\n- Get all executable modules\n- Map addresses to modules\n- Write in DRCov format"]
    end
    
    CovInit --> RegisterCallback
    RegisterCallback --> AtexitRegister
    AtexitRegister --> VMRun
    
    VMRun -->|"Execution triggers"| BBCallback
    BBCallback -->|"Updates"| Stats["Coverage Statistics"]
    
    VMRun -->|"Program exit"| WriteCoverage
    Stats -->|"Input to"| WriteCoverage
    WriteCoverage -->|"Writes"| CovFile["Coverage File (a.cov)"]
```

This example demonstrates:

1. Setting up statistics tracking for code coverage
2. Registering a callback on basic block entry events
3. Recording the address and size of each executed basic block
4. Writing the coverage data to a file in DRCov format at program exit

Sources: [examples/pyqbdi/coverage.py:8-93]()

## Example: Function Tracing

Another example shows how to trace a specific function (in this case, the `sin()` function from the math library):

```mermaid
flowchart TD
    subgraph "Function Trace Implementation"
        GetFuncPtr["Get sin() function pointer"]
        InitVM["Initialize QBDI VM"]
        AllocStack["Allocate virtual stack"]
        InstrumentModule["Instrument module containing sin()"]
        RecordMemAccess["Set up memory access recording"]
        AddCallback["Add instruction callback"]
        SetArg["Set function argument (1.0)"]
        SimulateCall["Simulate function call"]
        RunVM["Run VM on sin() function"]
        GetResult["Get function result"]
    end
    
    GetFuncPtr --> InitVM
    InitVM --> AllocStack
    AllocStack --> InstrumentModule
    InstrumentModule --> RecordMemAccess
    RecordMemAccess --> AddCallback
    AddCallback --> SetArg
    SetArg --> SimulateCall
    SimulateCall --> RunVM
    RunVM -->|"Executes with callback"| InsnCB["insnCB()\n- Print disassembly"]
    RunVM --> GetResult
    GetResult --> Compare["Compare with Python's math.sin()"]
```

This example shows:

1. Finding the address of a target function
2. Setting up a QBDI VM to instrument that function
3. Adding a callback to print each instruction as it executes
4. Setting up the function arguments
5. Running the function under instrumentation
6. Retrieving the result and comparing it with the expected value

Sources: [examples/pyqbdi/trace_sin.py:1-61]()

## Conclusion

PyQBDI Preload is a powerful tool that combines Python's flexibility with QBDI's dynamic binary instrumentation capabilities. It provides an easy way to write complex instrumentation logic in Python and apply it to any binary program. By leveraging the preload mechanism, it seamlessly integrates into the target program's execution flow, allowing for detailed analysis without modifying the original binary.

---

# Page: Validator

# Validator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tools/validation_runner/RunOrchestrator.py](tools/validation_runner/RunOrchestrator.py)
- [tools/validator/darwin_process.cpp](tools/validator/darwin_process.cpp)
- [tools/validator/darwin_process.h](tools/validator/darwin_process.h)
- [tools/validator/darwin_validator.cpp](tools/validator/darwin_validator.cpp)
- [tools/validator/instrumented.cpp](tools/validator/instrumented.cpp)
- [tools/validator/instrumented.h](tools/validator/instrumented.h)
- [tools/validator/linux_validator.cpp](tools/validator/linux_validator.cpp)
- [tools/validator/master.cpp](tools/validator/master.cpp)
- [tools/validator/master.h](tools/validator/master.h)
- [tools/validator/validatorengine.cpp](tools/validator/validatorengine.cpp)
- [tools/validator/validatorengine.h](tools/validator/validatorengine.h)

</details>



The QBDI Validator is a critical component in QBDI's testing and quality assurance framework. It serves as a verification system that ensures the Dynamic Binary Instrumentation engine's correctness by comparing the execution behavior of a program with and without instrumentation.

## Purpose and Scope

The Validator is designed to:
- Detect discrepancies between instrumented and native program execution
- Identify memory access inconsistencies
- Track error cascades to find root causes of issues
- Generate coverage statistics for QBDI's instruction handling
- Validate that QBDI's instrumentation does not alter program semantics

The Validator operates at the binary execution level, providing detailed insights into potential issues that might occur during instrumentation. It is primarily a development and QA tool rather than an end-user component.

Sources: [tools/validator/validatorengine.h:18-187](), [tools/validator/master.cpp:18-176]()

## Architecture Overview

The Validator employs a multi-process architecture with sophisticated inter-process communication to compare instrumented and non-instrumented execution:

```mermaid
flowchart TD
    subgraph "Validator System"
        Master["Master Process"]
        VEngine["Validator Engine"]
        CovLog["Coverage Logger"]
        
        subgraph "Target Processes"
            Instrumented["Instrumented Process"]
            Debugged["Debugged Process"]
        end
        
        subgraph "Communication"
            CtrlPipe["Control Pipe"]
            DataPipe["Data Pipe"]
            OutputPipes["Output Pipes"]
        end
    end
    
    Master --> VEngine
    VEngine --> CovLog
    
    Master -- "Controls" --> Instrumented
    Master -- "Debugs" --> Debugged
    
    Instrumented -- "Sends events" --> DataPipe
    DataPipe -- "Forwards events" --> Master
    Master -- "Sends commands" --> CtrlPipe
    CtrlPipe -- "Commands" --> Instrumented
    
    Instrumented -- "stdout" --> OutputPipes
    Debugged -- "stdout" --> OutputPipes
    OutputPipes -- "Compare output" --> VEngine
```

The Validator consists of three main processes:
1. **Master Process**: Orchestrates the validation, analyzes results, and reports errors
2. **Instrumented Process**: The target program running with QBDI instrumentation  
3. **Debugged Process**: The same target program running natively (without instrumentation)

The processes communicate via pipes, with the Master coordinating execution and gathering data for comparison.

Sources: [tools/validator/linux_validator.cpp:18-181](), [tools/validator/darwin_validator.cpp:18-200](), [tools/validator/master.cpp:18-176]()

## Working Principle

The Validator works by performing lock-step execution between instrumented and non-instrumented versions of the same program, comparing their states at each instruction:

```mermaid
sequenceDiagram
    participant Master as Master Process
    participant Debugged as Debugged Process
    participant Instrumented as Instrumented Process
    participant VEngine as Validator Engine
    
    Master->>Instrumented: Start execution
    Master->>Debugged: Start execution
    
    loop For each instruction
        Instrumented->>Master: Instruction event (address, mnemonic, registers)
        Master->>Debugged: Set breakpoint at instruction address
        Master->>Debugged: Continue execution
        Master->>Master: Wait for breakpoint hit
        Debugged->>Master: Breakpoint hit (state ready)
        Master->>VEngine: Compare registers/memory states
        VEngine->>Master: Report differences (if any)
        Master->>Instrumented: Continue to next instruction
    end
    
    Master->>VEngine: Analyze results
    VEngine->>Master: Output statistics and error cascades
```

This step-by-step comparison allows the Validator to detect any differences in program behavior when running under QBDI instrumentation versus native execution.

Sources: [tools/validator/instrumented.cpp:18-347](), [tools/validator/master.cpp:31-175]()

## Key Components

### 1. ValidatorEngine

The ValidatorEngine is the core component responsible for comparing execution states and tracking differences:

```mermaid
classDiagram
    class ValidatorEngine {
        -LogEntry* lastLogEntry
        -LogEntry* curLogEntry
        -vector~DiffMap~ diffMaps
        -vector~DiffError~ errors
        -map~string,uint64_t~ coverage
        +signalNewState()
        +signalAccessError()
        +signalExecTransfer()
        +signalCriticalState()
        +flushLastLog()
        +logCascades()
        +logCoverage()
    }
    
    class LogEntry {
        +uint64_t execID
        +rword address
        +string disassembly
        +string mnemonic
        +rword transfer
        +vector~ssize_t~ errorIDs
    }
    
    class DiffError {
        +char* regName
        +rword real
        +rword qbdi
        +ErrorSeverity severity
        +uint64_t cascadeID
    }
    
    ValidatorEngine -- LogEntry : manages
    ValidatorEngine -- DiffError : tracks
```

The ValidatorEngine tracks and analyzes:
- Register state differences between processes
- Memory access discrepancies
- Error cascades (chains of related errors)
- Instruction coverage statistics

Sources: [tools/validator/validatorengine.cpp:25-600](), [tools/validator/validatorengine.h:102-185]()

### 2. Process Management

The Validator manages two separate instances of the target program:

```mermaid
flowchart LR
    subgraph "Process Management"
        ForkInit["Fork Target Process"]
        
        subgraph "Process Monitoring"
            Debug["Process Debugging API"]
            Ptrace["ptrace (Linux)"]
            Mach["Mach API (macOS)"]
        end
    end
    
    ForkInit --> |"Fork #1"| Instrumented["Instrumented Process"]
    ForkInit --> |"Fork #2"| Debugged["Debugged Process"]
    
    Debugged --> Debug
    Debug --> Ptrace
    Debug --> Mach
```

Platform-specific implementations handle process debugging:
- Linux uses `ptrace` for process control
- macOS uses the Mach debugging APIs

Sources: [tools/validator/linux_validator.cpp:107-181](), [tools/validator/darwin_validator.cpp:141-200](), [tools/validator/darwin_process.cpp:93-315]()

### 3. Communication Protocol

The Validator uses a pipe-based communication protocol between processes:

```mermaid
flowchart TD
    subgraph "Instrumented Process"
        SendInst["Send Instruction Event"]
        SendMem["Send Memory Access Event"]
        SendTransfer["Send Transfer Event"]
        RecvCmd["Receive Command"]
    end
    
    subgraph "Master Process"
        ReadEvent["Read Event"]
        ProcessEvent["Process Event"]
        SendCmd["Send Command"]
    end
    
    subgraph "Events"
        EVENT_INSTRUCTION["INSTRUCTION"]
        EVENT_MISSMATCHMEMACCESS["MISSMATCHMEMACCESS"]
        EVENT_EXEC_TRANSFER["EXEC_TRANSFER"]
        EVENT_EXIT["EXIT"]
    end
    
    subgraph "Commands"
        CMD_CONTINUE["CONTINUE"]
        CMD_STOP["STOP"]
    end
    
    SendInst --> EVENT_INSTRUCTION
    SendMem --> EVENT_MISSMATCHMEMACCESS
    SendTransfer --> EVENT_EXEC_TRANSFER
    
    EVENT_INSTRUCTION --> ReadEvent
    EVENT_MISSMATCHMEMACCESS --> ReadEvent
    EVENT_EXEC_TRANSFER --> ReadEvent
    EVENT_EXIT --> ReadEvent
    
    ReadEvent --> ProcessEvent
    ProcessEvent --> SendCmd
    
    SendCmd --> CMD_CONTINUE
    SendCmd --> CMD_STOP
    
    CMD_CONTINUE --> RecvCmd
    CMD_STOP --> RecvCmd
```

This protocol allows for synchronized execution control and data exchange between the master and instrumented processes.

Sources: [tools/validator/master.cpp:76-166](), [tools/validator/instrumented.cpp:45-255]()

## Error Detection and Analysis

The Validator identifies several types of errors:

1. **Register State Differences**: Discrepancies in register values between instrumented and native execution
2. **Memory Access Inconsistencies**: Differences in memory read/write patterns
3. **Execution Flow Differences**: Changes in instruction execution order or control flow

Errors are classified by severity:
- **No Impact**: Differences that don't affect program flow
- **Non-Critical**: Differences that cascade but don't cause crashes
- **Critical**: Differences that lead to program crashes or significant behavior changes

The Validator also tracks error "cascades" - chains of related errors stemming from a common root cause.

Sources: [tools/validator/validatorengine.cpp:134-186](), [tools/validator/validatorengine.cpp:370-532](), [tools/validator/validatorengine.h:34-38]()

## Coverage Analysis

The Validator generates instruction coverage information that helps measure how thoroughly QBDI's instrumentation capabilities have been tested:

```mermaid
flowchart LR
    subgraph "Coverage Analysis"
        InstExec["Instruction Execution"]
        CovMap["Coverage Map"]
        CovFile["Coverage File"]
    end
    
    InstExec --> |"Record mnemonic"| CovMap
    CovMap --> |"Write statistics"| CovFile
```

Coverage data includes:
- The number of unique instructions executed
- Frequency counts for each instruction mnemonic
- Memory access patterns by instruction type

Sources: [tools/validator/validatorengine.cpp:317-319](), [tools/validator/validatorengine.cpp:534-548]()

## Validation Runner

The Validator is typically used with the validation runner, which orchestrates multiple validation tests:

```mermaid
flowchart TD
    subgraph "Validation Runner"
        RunOrch["Run Orchestrator"]
        TestPool["Test Thread Pool"]
        EnvSetup["Environment Setup"]
        Results["Result Collection"]
    end
    
    RunOrch --> EnvSetup
    EnvSetup --> TestPool
    TestPool --> |"Run tests in parallel"| ValidatorExec["Validator Execution"]
    ValidatorExec --> Results
    Results --> |"Generate reports"| Summary["Test Summary"]
```

The validation runner supports:
- Parallel test execution
- Environment configuration
- Result aggregation and reporting

Sources: [tools/validation_runner/RunOrchestrator.py:18-77]()

## Usage

The Validator is primarily used in two ways:

1. **Direct Invocation**: Running the Validator directly on a target program

```
LD_PRELOAD=/path/to/libvalidator.so VALIDATOR_VERBOSITY=Detail /path/to/target_program [args]
```

2. **Via Validation Runner**: Using the validation runner script to execute multiple tests

```
python tools/validation_runner/run_validator.py --tests test_config.json
```

### Environment Variables

The Validator's behavior can be customized through environment variables:

| Variable | Purpose | Values |
|----------|---------|--------|
| VALIDATOR_VERBOSITY | Controls detail level of logs | Stat, Summary, Detail, Full |
| VALIDATOR_COVERAGE | Path to output coverage file | File path |
| QBDI_DEBUG | Enables debug output | Any non-null value |

Sources: [tools/validator/master.cpp:57-70](), [tools/validation_runner/RunOrchestrator.py:71-72]()

## Implementation Details

The Validator employs several platform-specific implementations to handle debugging and process control:

1. **Linux Implementation**:
   - Uses `ptrace` for process control and debugging
   - Handles Linux-specific signals and system calls

2. **macOS Implementation**:
   - Uses Mach APIs for process control
   - Implements task and thread state management
   - Handles Darwin-specific process debugging

The Validator also includes special handling for architecture-specific instructions and memory access patterns for:
- x86/x86_64
- ARM/AArch64

Sources: [tools/validator/linux_validator.cpp:18-181](), [tools/validator/darwin_validator.cpp:18-200](), [tools/validator/instrumented.cpp:135-236]()

## Relationship to Other QBDI Components

The Validator integrates with other QBDI components:

```mermaid
flowchart TD
    Validator["Validator"]
    QBDIPreload["QBDIPreload"]
    Core["QBDI Core"]
    PyQBDI["PyQBDI"]
    CI["CI/CD System"]
    
    Validator --> |"Uses for injection"| QBDIPreload
    Validator --> |"Validates"| Core
    Validator --> |"Can test"| PyQBDI
    CI --> |"Executes"| Validator
```

The Validator is a crucial part of QBDI's quality assurance process, ensuring that new features and bug fixes don't introduce regressions in instrumentation behavior.

Sources: [tools/validator/linux_validator.cpp:22-22](), [tools/validator/instrumented.cpp:30-30]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake_format.conf.py](.cmake_format.conf.py)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/QBDIDependencies.cmake](cmake/QBDIDependencies.cmake)
- [cmake/llvm/QBDI_llvm.cmake](cmake/llvm/QBDI_llvm.cmake)
- [cmake/llvm/QBDI_llvm_tblgen.cmake](cmake/llvm/QBDI_llvm_tblgen.cmake)
- [test/Benchmark/CMakeLists.txt](test/Benchmark/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document explains QBDI's CMake-based build system, covering the configuration modules, dependency management, build targets, and platform-specific settings. The build system supports multiple platforms (Linux, Windows, macOS, Android, iOS) and architectures (x86, x86_64, ARM, AArch64).

For information about the CI/CD workflows that automate the build process, see [CI/CD and Packaging](#6). For details about CMake-specific configuration options, see [CMake Configuration](#5.1).

## Build System Architecture

The QBDI build system is organized around a modular CMake structure with specialized modules for different concerns:

```mermaid
graph TB
    subgraph "Main Build Configuration"
        MainCMake["CMakeLists.txt<br/>Main build orchestration"]
        QBDIConfig["QBDIConfig.cmake<br/>Platform & Architecture Detection"]
        QBDIOptions["QBDIOptions.cmake<br/>Build Options & Flags"]
    end
    
    subgraph "Dependency Management"
        QBDIDeps["QBDIDependencies.cmake<br/>Third-party Dependencies"]
        QBDILlvm["QBDI_llvm.cmake<br/>LLVM Integration"]
        QBDITblgen["QBDI_llvm_tblgen.cmake<br/>Cross-compilation Support"]
    end
    
    subgraph "Build Targets"
        QBDIStatic["QBDI_static<br/>Static Library Target"]
        QBDIShared["QBDI<br/>Shared Library Target"]
        QBDITest["QBDITest<br/>Test Executable"]
        QBDIBench["QBDIBenchmark<br/>Benchmark Executable"]
        Tools["Tools Subdirectory<br/>Utilities & Preload"]
    end
    
    subgraph "Dependencies"
        LLVM["LLVM 19.1.5<br/>Core Dependency"]
        spdlog["spdlog 1.15.0<br/>Logging Framework"]
        Catch2["Catch2 3.3.1<br/>Testing Framework"]
        pybind11["pybind11 2.13.6<br/>Python Bindings"]
    end
    
    MainCMake --> QBDIConfig
    MainCMake --> QBDIOptions
    MainCMake --> QBDIDeps
    QBDIDeps --> QBDILlvm
    QBDILlvm --> QBDITblgen
    
    MainCMake --> QBDIStatic
    MainCMake --> QBDIShared
    MainCMake --> QBDITest
    MainCMake --> QBDIBench
    MainCMake --> Tools
    
    QBDIDeps --> LLVM
    QBDIDeps --> spdlog
    QBDIDeps --> Catch2
    QBDIDeps --> pybind11
    
    QBDIStatic --> LLVM
    QBDIStatic --> spdlog
    QBDIShared --> LLVM
    QBDITest --> Catch2
```

Sources: [CMakeLists.txt:1-581](), [cmake/QBDIDependencies.cmake:1-163](), [cmake/llvm/QBDI_llvm.cmake:1-324]()

## CMake Module Structure

The build system uses several specialized CMake modules to organize configuration:

```mermaid
graph LR
    subgraph "Configuration Modules"
        QBDIConfig["QBDIConfig.cmake<br/>QBDI_PLATFORM_*<br/>QBDI_ARCH_*"]
        QBDIOptions["QBDIOptions.cmake<br/>QBDI_STATIC_LIBRARY<br/>QBDI_SHARED_LIBRARY<br/>QBDI_TOOLS_*"]
        MergeArchives["merge_archives.cmake<br/>merge_static_libs()"]
    end
    
    subgraph "Dependency Modules"
        QBDIDeps["QBDIDependencies.cmake<br/>FetchContent Management<br/>PREPARE_PACKAGE()"]
        QBDILlvm["QBDI_llvm.cmake<br/>LLVM Configuration<br/>add_llvm_lib()"]
    end
    
    subgraph "Build Utilities"
        FindBinUtils["CMakeFindBinUtils<br/>Strip & AS_BINARY"]
        ASMConfig["Assembly Configuration<br/>ASM-ATT, ASM_MASM"]
    end
    
    QBDIConfig --> QBDIDeps
    QBDIOptions --> QBDIDeps
    MergeArchives --> QBDILlvm
    QBDIDeps --> QBDILlvm
```

| Module | Purpose | Key Variables/Functions |
|--------|---------|------------------------|
| `QBDIConfig.cmake` | Platform and architecture detection | `QBDI_PLATFORM_*`, `QBDI_ARCH_*` |
| `QBDIOptions.cmake` | Build configuration options | `QBDI_STATIC_LIBRARY`, `QBDI_TOOLS_*` |
| `QBDIDependencies.cmake` | Third-party dependency management | `PREPARE_PACKAGE()`, `DOWNLOAD_PACKAGE()` |
| `QBDI_llvm.cmake` | LLVM integration and configuration | `add_llvm_lib()`, `QBDI_LLVM_TARGET_LIBRARY` |
| `merge_archives.cmake` | Static library merging utility | `merge_static_libs()` |

Sources: [CMakeLists.txt:6-20](), [cmake/QBDIDependencies.cmake:17-48](), [cmake/llvm/QBDI_llvm.cmake:222-245]()

## Dependency Management

QBDI uses CMake's `FetchContent` with custom wrappers to manage dependencies while supporting download caching:

```mermaid
graph TB
    subgraph "FetchContent Workflow"
        PreparePackage["PREPARE_PACKAGE()<br/>URL + URL_HASH"]
        DownloadPackage["DOWNLOAD_PACKAGE()<br/>QBDI_THIRD_PARTY_DIRECTORY"]
        FetchDeclare["FetchContent_Declare<br/>SOURCE_DIR configuration"]
        MakeAvailable["FetchContent_MakeAvailable<br/>qbdi_deps list"]
    end
    
    subgraph "Core Dependencies"
        SpdlogDep["spdlog v1.15.0<br/>SPDLOG_NO_EXCEPTIONS<br/>SPDLOG_NO_TLS"]
        Catch2Dep["Catch2 v3.3.1<br/>Testing framework<br/>if QBDI_TEST"]
        Pybind11Dep["pybind11 v2.13.6<br/>Python bindings<br/>if QBDI_TOOLS_PYQBDI"]
    end
    
    subgraph "LLVM Integration"
        LLVMFetch["LLVM 19.1.5<br/>FetchContent_Populate"]
        LLVMConfig["LLVM Configuration<br/>LLVM_TARGETS_TO_BUILD<br/>LLVM_DEFAULT_TARGET_TRIPLE"]
        LLVMBuild["add_subdirectory()<br/>EXCLUDE_FROM_ALL"]
    end
    
    PreparePackage --> DownloadPackage
    DownloadPackage --> FetchDeclare
    FetchDeclare --> MakeAvailable
    
    MakeAvailable --> SpdlogDep
    MakeAvailable --> Catch2Dep
    MakeAvailable --> Pybind11Dep
    
    LLVMFetch --> LLVMConfig
    LLVMConfig --> LLVMBuild
```

### Dependency Versions and Configuration

| Dependency | Version | Key Configuration | Conditional |
|------------|---------|------------------|-------------|
| **LLVM** | 19.1.5 | `LLVM_TARGETS_TO_BUILD=${QBDI_LLVM_ARCH}` | Always |
| **spdlog** | 1.15.0 | `SPDLOG_NO_EXCEPTIONS=ON`, `SPDLOG_NO_TLS=ON` | Always |
| **Catch2** | 3.3.1 | `EXCLUDE_FROM_ALL` | `QBDI_TEST` or `QBDI_BENCHMARK` |
| **pybind11** | 2.13.6 | `PYBIND11_FINDPYTHON=ON` | `QBDI_TOOLS_PYQBDI` |

Sources: [cmake/QBDIDependencies.cmake:50-163](), [cmake/llvm/QBDI_llvm.cmake:8-43]()

## Build Targets and Libraries

The build system creates several targets with different purposes and configurations:

```mermaid
graph TB
    subgraph "Interface Targets"
        QBDISrc["QBDI_src<br/>INTERFACE library<br/>Common compile options"]
        QBDISharedSrc["QBDI_shared_src<br/>INTERFACE library<br/>Shared-specific includes"]
    end
    
    subgraph "Core Libraries"
        QBDIObj["QBDI_obj<br/>STATIC object library<br/>if QBDI_STATIC_LIBRARY"]
        QBDIStatic["QBDI_static<br/>Merged static library<br/>merge_static_libs()"]
        QBDIShared["QBDI<br/>Shared library<br/>if QBDI_SHARED_LIBRARY"]
    end
    
    subgraph "Test & Benchmark"
        QBDITest["QBDITest<br/>Test executable<br/>if QBDI_TEST"]
        QBDIBench["QBDIBenchmark<br/>Benchmark executable<br/>if QBDI_BENCHMARK"]
    end
    
    subgraph "Dependencies"
        QBDILlvmLib["qbdi-llvm<br/>Merged LLVM libraries<br/>merge_static_libs()"]
        SpdlogLib["spdlog<br/>Logging library"]
        Catch2Lib["Catch2::Catch2<br/>Testing framework"]
    end
    
    QBDISrc --> QBDIObj
    QBDISrc --> QBDIShared
    QBDISharedSrc --> QBDIShared
    
    QBDIObj --> QBDIStatic
    QBDILlvmLib --> QBDIStatic
    SpdlogLib --> QBDIStatic
    
    QBDILlvmLib --> QBDIShared
    
    QBDIStatic --> QBDITest
    QBDILlvmLib --> QBDITest
    Catch2Lib --> QBDITest
    
    QBDIStatic --> QBDIBench
    Catch2Lib --> QBDIBench
```

### Target Configuration Details

The build system configures targets with specific compile options and definitions:

| Target | Type | Key Properties | Dependencies |
|--------|------|----------------|--------------|
| `QBDI_src` | INTERFACE | `QBDI_COMMON_C_FLAGS`, `QBDI_COMMON_CXX_FLAGS` | `qbdi-llvm`, `spdlog` |
| `QBDI_static` | STATIC | `merge_static_libs(QBDI_static QBDI ${qbdi_static_libs})` | `QBDI_obj`, `qbdi-llvm`, `spdlog` |
| `QBDI` | SHARED | `OUTPUT_NAME QBDI`, strip in release builds | `QBDI_src`, `qbdi-llvm` |
| `QBDITest` | EXECUTABLE | `CXX_STANDARD 17` | `QBDI_static`, `Catch2::Catch2` |

Sources: [CMakeLists.txt:272-388](), [test/CMakeLists.txt:2-53]()

## Platform-Specific Configuration

The build system handles platform differences through conditional compilation flags and target-specific settings:

```mermaid
graph TB
    subgraph "Platform Detection"
        PlatformVars["QBDI_PLATFORM_WINDOWS<br/>QBDI_PLATFORM_OSX<br/>QBDI_PLATFORM_LINUX<br/>QBDI_PLATFORM_ANDROID<br/>QBDI_PLATFORM_IOS"]
        ArchVars["QBDI_ARCH_X86<br/>QBDI_ARCH_X86_64<br/>QBDI_ARCH_ARM<br/>QBDI_ARCH_AARCH64"]
    end
    
    subgraph "Windows Configuration"
        WindowsFlags["MSVC Flags<br/>/W3 /MP /permissive-<br/>-D_CRT_SECURE_NO_WARNINGS"]
        ASMMasm["ASM_MASM<br/>enable_language(ASM_MASM)"]
    end
    
    subgraph "Unix Configuration"
        UnixFlags["GCC/Clang Flags<br/>-Wall -fPIC<br/>-fvisibility=hidden"]
        ASMAtt["ASM-ATT<br/>enable_language(ASM-ATT)"]
        Stripping["Symbol Stripping<br/>CMAKE_STRIP"]
    end
    
    subgraph "Architecture Handling"
        X86Force32["32-bit Compilation<br/>-m32 (Linux)<br/>-arch i386 (macOS)"]
        ARMThumb["ARM Configuration<br/>-mthumb-interwork<br/>Disable thumb mode"]
        LLVMTriple["LLVM Target Triple<br/>LLVM_DEFAULT_TARGET_TRIPLE"]
    end
    
    PlatformVars --> WindowsFlags
    PlatformVars --> UnixFlags
    WindowsFlags --> ASMMasm
    UnixFlags --> ASMAtt
    UnixFlags --> Stripping
    
    ArchVars --> X86Force32
    ArchVars --> ARMThumb
    ArchVars --> LLVMTriple
```

### Platform-Specific Compiler Flags

| Platform | C Flags | CXX Flags | Special Handling |
|----------|---------|-----------|-----------------|
| **Windows** | `/W3 /MP -D_CRT_SECURE_NO_WARNINGS` | Same + `/permissive-` | ASM_MASM, no symbol stripping |
| **Unix** | `-Wall -fPIC -fvisibility=hidden` | Same + `-fno-rtti` | Symbol stripping, ASM-ATT |
| **macOS x86** | Unix flags + `-arch i386` | Same | Special RPATH configuration |
| **Android** | Unix flags | Same | No `_GNU_SOURCE`, special linking |

Sources: [CMakeLists.txt:113-245](), [cmake/llvm/QBDI_llvm.cmake:105-147]()

## LLVM Integration

LLVM integration is handled through a specialized module that manages version compatibility and architecture-specific configuration:

```mermaid
graph TB
    subgraph "LLVM Download & Build"
        LLVMFetch["FetchContent_Populate<br/>LLVM 19.1.5 source"]
        LLVMCMake["LLVM CMake Configuration<br/>Disable tools, tests, examples"]
        LLVMBuild["add_subdirectory<br/>EXCLUDE_FROM_ALL"]
    end
    
    subgraph "LLVM Configuration"
        LLVMTargets["LLVM_TARGETS_TO_BUILD<br/>${QBDI_LLVM_ARCH}"]
        LLVMTriple["LLVM_DEFAULT_TARGET_TRIPLE<br/>Platform-specific"]
        LLVMTableGen["LLVM_TABLEGEN<br/>Native or cross-compile"]
    end
    
    subgraph "LLVM Library Selection"
        CoreLibs["Core Libraries<br/>LLVMSupport, LLVMMC<br/>LLVMCore, LLVMObject"]
        ArchLibs["Architecture Libraries<br/>LLVMX86*, LLVMARM*<br/>LLVMAArch64*"]
        LibMerge["merge_static_libs<br/>qbdi-llvm target"]
    end
    
    subgraph "Platform Fixes"
        MacOSFix["macOS Symbol Fixes<br/>rename_object.py<br/>Memory.cpp.o, Error.cpp.o"]
        LinkLibs["Platform Link Libraries<br/>-lc++ (macOS)<br/>-lstdc++ (Linux)"]
    end
    
    LLVMFetch --> LLVMCMake
    LLVMCMake --> LLVMTargets
    LLVMCMake --> LLVMTriple
    LLVMCMake --> LLVMTableGen
    LLVMCMake --> LLVMBuild
    
    LLVMBuild --> CoreLibs
    LLVMBuild --> ArchLibs
    CoreLibs --> LibMerge
    ArchLibs --> LibMerge
    
    LibMerge --> MacOSFix
    LibMerge --> LinkLibs
```

### LLVM Library Dependencies by Architecture

| Architecture | Required LLVM Libraries |
|-------------|------------------------|
| **X86/X86_64** | `LLVMX86AsmParser`, `LLVMX86Disassembler`, `LLVMX86Desc`, `LLVMX86Info` |
| **ARM** | `LLVMARMAsmParser`, `LLVMARMDisassembler`, `LLVMARMDesc`, `LLVMARMInfo`, `LLVMARMUtils` |
| **AArch64** | `LLVMAArch64AsmParser`, `LLVMAArch64Desc`, `LLVMAArch64Disassembler`, `LLVMAArch64Info`, `LLVMAArch64Utils` |
| **All** | `LLVMBinaryFormat`, `LLVMMCDisassembler`, `LLVMMCParser`, `LLVMMC`, `LLVMSupport`, `LLVMObject`, `LLVMCore` |

Sources: [cmake/llvm/QBDI_llvm.cmake:247-324](), [cmake/llvm/QBDI_llvm_tblgen.cmake:1-34]()

## Development Build Options

The build system provides various options for development and debugging:

| Option | Default | Purpose | Effect |
|--------|---------|---------|--------|
| `QBDI_CCACHE` | OFF | Enable build caching | Uses `ccache` or `sccache` |
| `QBDI_ASAN` | OFF | Address Sanitizer | Adds `-fsanitize=address` |
| `QBDI_LOG_DEBUG` | OFF | Debug logging | Sets `SPDLOG_LEVEL_DEBUG` |
| `QBDI_DISABLE_AVX` | OFF | Disable AVX instructions | Defines `_QBDI_FORCE_DISABLE_AVX` |
| `QBDI_STATIC_LIBRARY` | ON | Build static library | Creates `QBDI_static` target |
| `QBDI_SHARED_LIBRARY` | ON | Build shared library | Creates `QBDI` target |
| `QBDI_TEST` | OFF | Build tests | Creates `QBDITest` executable |
| `QBDI_BENCHMARK` | OFF | Build benchmarks | Creates `QBDIBenchmark` executable |

Sources: [CMakeLists.txt:22-61](), [CMakeLists.txt:106-111](), [CMakeLists.txt:217-221](), [cmake/QBDIDependencies.cmake:73-77]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake_format.conf.py](.cmake_format.conf.py)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/QBDIConfig.cmake](cmake/QBDIConfig.cmake)
- [cmake/QBDIDependencies.cmake](cmake/QBDIDependencies.cmake)
- [cmake/llvm/QBDI_llvm.cmake](cmake/llvm/QBDI_llvm.cmake)
- [cmake/llvm/QBDI_llvm_tblgen.cmake](cmake/llvm/QBDI_llvm_tblgen.cmake)
- [docker/archlinux/PKGBUILD.X86](docker/archlinux/PKGBUILD.X86)
- [docker/archlinux/PKGBUILD.X86_64](docker/archlinux/PKGBUILD.X86_64)
- [docker/common.sh](docker/common.sh)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [setup.cfg](setup.cfg)
- [test/Benchmark/CMakeLists.txt](test/Benchmark/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document describes the CMake build system used in QBDI (QuarkslaB Dynamic binary Instrumentation). It covers the configuration options, platform and architecture support, dependency management, and build targets. For information about Python package building, see [Python Package Building](#5.3).

## Overview

QBDI uses CMake as its primary build system to provide cross-platform build support for multiple architectures. The build system handles platform-specific configurations, manages external dependencies like LLVM, and configures various build options.

**CMake Module Structure**
```mermaid
flowchart TD
    MainCMake["CMakeLists.txt"]
    
    subgraph "Core Configuration Modules"
        QBDIConfig["QBDIConfig.cmake<br/>Platform & Architecture"]
        QBDIOptions["QBDIOptions.cmake<br/>Build Options"]
        QBDIDeps["QBDIDependencies.cmake<br/>Dependency Management"]
    end
    
    subgraph "LLVM Integration"
        QBDIllvm["QBDI_llvm.cmake<br/>LLVM Build Configuration"]
        QBDItblgen["QBDI_llvm_tblgen.cmake<br/>Cross-compile Support"]
    end
    
    subgraph "Utility Modules"
        MergeArchives["merge_archives.cmake<br/>Static Library Merging"]
        CMakeFindBinUtils["CMakeFindBinUtils<br/>System Tools"]
    end

    MainCMake --> QBDIConfig
    MainCMake --> QBDIOptions
    MainCMake --> QBDIDeps
    MainCMake --> MergeArchives
    MainCMake --> CMakeFindBinUtils
    
    QBDIDeps --> QBDIllvm
    QBDIllvm --> QBDItblgen

    subgraph "Build Targets"
        QBDI_src["QBDI_src<br/>Core Interface Library"]
        QBDI_static["QBDI_static<br/>Static Library Target"]
        QBDI_shared["QBDI<br/>Shared Library Target"]
        qbdi_llvm["qbdi-llvm<br/>Merged LLVM Libraries"]
    end

    MainCMake --> QBDI_src
    MainCMake --> QBDI_static
    MainCMake --> QBDI_shared
    QBDIllvm --> qbdi_llvm
```

Sources: [CMakeLists.txt:1-21](), [CMakeLists.txt:272-277](), [cmake/QBDIConfig.cmake:1-10](), [cmake/QBDIDependencies.cmake:1-10](), [cmake/llvm/QBDI_llvm.cmake:1-10]()

## Required CMake Version and Initial Setup

QBDI requires CMake version 3.28 or higher and sets up several essential components at the beginning of the configuration:

```cmake
cmake_minimum_required(VERSION 3.28)
project(QBDI)

include(GNUInstallDirs)
list(APPEND CMAKE_MODULE_PATH "${CMAKE_CURRENT_SOURCE_DIR}/cmake/")

# Avoid warning about DOWNLOAD_EXTRACT_TIMESTAMP in CMake 3.24:
cmake_policy(SET CMP0135 NEW)

# Config platform & arch
include(QBDIConfig)
# Option
include(QBDIOptions)
```

The main `CMakeLists.txt` includes the following essential modules:
- `GNUInstallDirs`: Standard installation directories for cross-platform support
- `QBDIConfig`: Platform and architecture detection and configuration
- `QBDIOptions`: Build option definitions and defaults
- `merge_archives`: Custom macro for merging static libraries
- `CMakeFindBinUtils`: System binary utilities detection

Sources: [CMakeLists.txt:1-21]()

## Platform and Architecture Configuration

QBDI supports multiple platforms and architectures, which must be specified during configuration:

**Platform and Architecture Support Matrix**
```mermaid
graph TD
    QBDIConfig["QBDIConfig.cmake"]
    
    subgraph "Supported Platforms"
        QBDI_PLATFORM_LINUX["QBDI_PLATFORM_LINUX"]
        QBDI_PLATFORM_WINDOWS["QBDI_PLATFORM_WINDOWS"]
        QBDI_PLATFORM_OSX["QBDI_PLATFORM_OSX"]
        QBDI_PLATFORM_ANDROID["QBDI_PLATFORM_ANDROID"]
        QBDI_PLATFORM_IOS["QBDI_PLATFORM_IOS"]
    end

    subgraph "Supported Architectures"
        QBDI_ARCH_X86_64["QBDI_ARCH_X86_64<br/>64-bit Intel/AMD"]
        QBDI_ARCH_X86["QBDI_ARCH_X86<br/>32-bit Intel/AMD"]
        QBDI_ARCH_ARM["QBDI_ARCH_ARM<br/>32-bit ARM"]
        QBDI_ARCH_AARCH64["QBDI_ARCH_AARCH64<br/>64-bit ARM"]
    end

    QBDIConfig --> QBDI_PLATFORM_LINUX
    QBDIConfig --> QBDI_PLATFORM_WINDOWS
    QBDIConfig --> QBDI_PLATFORM_OSX
    QBDIConfig --> QBDI_PLATFORM_ANDROID
    QBDIConfig --> QBDI_PLATFORM_IOS

    QBDIConfig --> QBDI_ARCH_X86_64
    QBDIConfig --> QBDI_ARCH_X86
    QBDIConfig --> QBDI_ARCH_ARM
    QBDIConfig --> QBDI_ARCH_AARCH64

    subgraph "Platform Constraints"
        WindowsConstraint["Windows: X86, X86_64 only"]
        OSXConstraint["macOS: X86, X86_64, AARCH64"]
        IOSConstraint["iOS: ARM, AARCH64 only"]
        AndroidAll["Android: All architectures"]
        LinuxAll["Linux: All architectures"]
    end
```

The platform and architecture must be specified when configuring CMake:

```bash
cmake -DQBDI_PLATFORM=linux -DQBDI_ARCH=X86_64 [other options]
```

These settings define internal variables used throughout the build system:

| Variable | Purpose |
|----------|---------|
| `QBDI_PLATFORM_*` | Enable platform-specific code and configurations |
| `QBDI_ARCH_*` | Enable architecture-specific implementations |
| `QBDI_BITS_32`/`QBDI_BITS_64` | Control word size configurations |
| `QBDI_LLVM_ARCH` | Map QBDI architecture to LLVM target architecture |
| `QBDI_BASE_ARCH` | Define base architecture family for code organization |

Platform constraints are enforced at configuration time to prevent invalid combinations.

Sources: [cmake/QBDIConfig.cmake:66-188](), [docker/archlinux/PKGBUILD.X86_64:21-25](), [docker/archlinux/PKGBUILD.X86:21-25]()

## Build Options

QBDI provides several build options that can be enabled or disabled. The QBDIOptions.cmake module defines these options and their defaults.

**Core Build Options**
| Option | Description | Default |
|--------|-------------|---------|
| `QBDI_STATIC_LIBRARY` | Build static library target | ON |
| `QBDI_SHARED_LIBRARY` | Build shared library target | ON |
| `QBDI_INSTALL` | Enable installation targets | ON |

**Tool and Binding Options**
| Option | Description | Default |
|--------|-------------|---------|
| `QBDI_TOOLS_QBDIPRELOAD` | Build QBDIPreload tool | Platform-dependent |
| `QBDI_TOOLS_PYQBDI` | Build Python bindings (PyQBDI) | OFF |
| `QBDI_TOOLS_FRIDAQBDI` | Build Frida JavaScript bindings | OFF |

**Development and Testing Options**
| Option | Description | Default |
|--------|-------------|---------|
| `QBDI_EXAMPLES` | Build example programs | OFF |
| `QBDI_TEST` | Build test suite (QBDITest) | OFF |
| `QBDI_BENCHMARK` | Build benchmark suite (QBDIBenchmark) | OFF |
| `QBDI_INCLUDE_DOCS` | Build documentation | OFF |
| `QBDI_INCLUDE_PACKAGE` | Include packaging targets | OFF |

**Optimization and Debug Options**
| Option | Description | Default |
|--------|-------------|---------|
| `QBDI_CCACHE` | Enable ccache/sccache for faster builds | ON |
| `QBDI_ASAN` | Enable AddressSanitizer | OFF |
| `QBDI_LOG_DEBUG` | Enable debug logging | OFF |
| `QBDI_DISABLE_AVX` | Force disable AVX instructions | OFF |

These options should be passed to CMake with the `-D` prefix:

```bash
cmake -DQBDI_PLATFORM=linux -DQBDI_ARCH=X86_64 -DQBDI_TEST=ON -DQBDI_TOOLS_PYQBDI=ON [other options]
```

Sources: [CMakeLists.txt:24-46](), [CMakeLists.txt:108-111](), [CMakeLists.txt:218-221](), [CMakeLists.txt:559-580]()

## Dependencies Management

QBDI manages its dependencies through CMake's `FetchContent` module, which automatically downloads and configures the required libraries:

**Dependency Management System**
```mermaid
flowchart TD
    QBDIDeps["QBDIDependencies.cmake"]
    
    subgraph "Custom FetchContent Functions"
        DownloadPackage["DOWNLOAD_PACKAGE()<br/>Cache-aware downloading"]
        PreparePackage["PREPARE_PACKAGE()<br/>URL and hash validation"]
    end
    
    subgraph "External Dependencies"
        spdlog["spdlog v1.15.0<br/>Logging Framework"]
        Catch2["Catch2 v3.3.1<br/>Test Framework"]
        pybind11["pybind11 v2.13.6<br/>Python Bindings"]
        LLVM["LLVM v19.1.5<br/>Core Backend"]
    end
    
    subgraph "Dependency Configuration"
        SpdlogConfig["spdlog configuration<br/>SPDLOG_NO_EXCEPTIONS<br/>SPDLOG_NO_TLS"]
        LLVMConfig["QBDI_llvm.cmake<br/>Custom LLVM build"]
        TestConfig["Catch2::Catch2 target"]
        PythonConfig["Python3 detection<br/>pybind11 setup"]
    end
    
    QBDIDeps --> DownloadPackage
    QBDIDeps --> PreparePackage
    
    PreparePackage --> spdlog
    PreparePackage --> Catch2
    PreparePackage --> pybind11
    QBDIDeps --> LLVM
    
    spdlog --> SpdlogConfig
    LLVM --> LLVMConfig
    Catch2 --> TestConfig
    pybind11 --> PythonConfig
    
    subgraph "Build Integration"
        QBDIsrc["QBDI_src target"]
        QBDITest["QBDITest target"]
        PyQBDI["PyQBDI module"]
        qbdillvm["qbdi-llvm merged library"]
    end
    
    SpdlogConfig --> QBDIsrc
    TestConfig --> QBDITest
    PythonConfig --> PyQBDI
    LLVMConfig --> qbdillvm
```

The dependency management system uses CMake's `FetchContent` with custom functions for caching:

**Key Features:**
- **Cache-aware downloading**: Uses `QBDI_THIRD_PARTY_DIRECTORY` for persistent caching during CI
- **Conditional dependencies**: Only downloads what's needed based on build options
- **Version pinning**: All dependencies use specific versions with SHA256 verification
- **Custom configuration**: Each dependency is configured with QBDI-specific options

**Core Dependencies:**
- **spdlog**: Configured with `SPDLOG_NO_EXCEPTIONS`, `SPDLOG_NO_TLS`, `SPDLOG_NO_THREAD_ID`
- **Catch2**: Used only when `QBDI_TEST` or `QBDI_BENCHMARK` is enabled
- **pybind11**: Used only when `QBDI_TOOLS_PYQBDI` is enabled, with Python3 detection
- **LLVM**: Custom build configuration via dedicated cmake module

Sources: [cmake/QBDIDependencies.cmake:1-163](), [cmake/llvm/QBDI_llvm.cmake:1-40]()

## LLVM Integration

LLVM is a critical dependency for QBDI, providing the instruction analysis and code generation capabilities. QBDI uses a specific version of LLVM (19.1.5) and customizes its configuration:

**LLVM Integration Architecture**
```mermaid
flowchart TD
    QBDI_llvm["QBDI_llvm.cmake"]
    
    subgraph "LLVM Source Management"
        FetchContent["FetchContent_Populate"]
        LLVM_URL["LLVM v19.1.5 source<br/>llvm-19.1.5.src.tar.xz"]
        LLVM_CMAKE["LLVM CMake modules<br/>cmake-19.1.5.src.tar.xz"]
    end
    
    subgraph "LLVM Build Configuration"
        DisableComponents["Disable unnecessary components<br/>LLVM_BUILD_TOOLS=OFF<br/>LLVM_INCLUDE_TESTS=OFF"]
        ArchConfig["Architecture configuration<br/>LLVM_TARGETS_TO_BUILD<br/>LLVM_DEFAULT_TARGET_TRIPLE"]
        OptConfig["Optimization settings<br/>LLVM_ENABLE_RTTI=OFF<br/>CMAKE_CXX_VISIBILITY_PRESET=hidden"]
    end
    
    subgraph "Required LLVM Components"
        CoreLibs["Core Libraries<br/>LLVMBinaryFormat<br/>LLVMMCDisassembler<br/>LLVMMCParser<br/>LLVMMC<br/>LLVMSupport"]
        ArchLibs["Architecture-specific<br/>LLVMX86* (X86/X86_64)<br/>LLVMARM* (ARM)<br/>LLVMAArch64* (AArch64)"]
        PlatformLibs["Platform-specific<br/>LLVMDemangle (macOS/iOS)<br/>Platform linking libs"]
    end
    
    subgraph "Cross-compilation Support"
        TblGen["llvm-tblgen detection"]
        NativeTblGen["QBDI_llvm_tblgen.cmake<br/>Native tablegen build"]
        CrossChain["QBDI_LLVM_TABLEN_TOOLSCHAIN<br/>Toolchain for native build"]
    end
    
    subgraph "Final Integration"
        MergeLibs["merge_static_libs macro"]
        qbdi_llvm["qbdi-llvm target<br/>Merged static library"]
        Includes["Include directories<br/>Source and binary dirs"]
    end
    
    QBDI_llvm --> FetchContent
    FetchContent --> LLVM_URL
    FetchContent --> LLVM_CMAKE
    
    QBDI_llvm --> DisableComponents
    QBDI_llvm --> ArchConfig
    QBDI_llvm --> OptConfig
    
    LLVM_URL --> CoreLibs
    LLVM_URL --> ArchLibs
    LLVM_URL --> PlatformLibs
    
    QBDI_llvm --> TblGen
    TblGen --> NativeTblGen
    NativeTblGen --> CrossChain
    
    CoreLibs --> MergeLibs
    ArchLibs --> MergeLibs
    PlatformLibs --> MergeLibs
    MergeLibs --> qbdi_llvm
    qbdi_llvm --> Includes
```

**LLVM Integration Details:**

The LLVM integration system performs several key functions:

1. **Minimal LLVM Build**: Disables unnecessary components to reduce build time and binary size
2. **Architecture Targeting**: Configures LLVM for specific target architectures (`QBDI_LLVM_ARCH`)
3. **Cross-compilation Support**: Handles native `llvm-tblgen` when cross-compiling
4. **Static Library Merging**: Combines required LLVM libraries into single `qbdi-llvm` target
5. **Platform-specific Fixes**: Applies symbol renaming fixes for macOS to avoid conflicts

**Key Configuration Variables:**
- `QBDI_LLVM_VERSION`: Set to 19.1.5
- `QBDI_LLVM_ARCH`: Maps to LLVM target architecture (X86, ARM, AArch64)
- `QBDI_LLVM_TRIPLE`: Platform-specific target triple for cross-compilation

Sources: [cmake/llvm/QBDI_llvm.cmake:1-324](), [cmake/llvm/QBDI_llvm_tblgen.cmake:1-34]()

## Build Targets and Outputs

QBDI creates different build targets based on configuration options. The build system uses interface libraries and proper dependency management.

**Core Build Target Structure**
```mermaid
flowchart TD
    subgraph "Interface Libraries"
        QBDI_src["QBDI_src<br/>INTERFACE library<br/>Core source files"]
        QBDI_shared_src["QBDI_shared_src<br/>INTERFACE library<br/>Shared library headers"]
    end
    
    subgraph "Dependency Libraries" 
        qbdi_llvm["qbdi-llvm<br/>Merged LLVM static library"]
        spdlog["spdlog<br/>Logging library"]
    end
    
    subgraph "Primary Targets"
        QBDI_obj["QBDI_obj<br/>STATIC intermediate<br/>Core object library"]
        QBDI_static["QBDI_static<br/>Final static library"]
        QBDI["QBDI<br/>Shared library (.so/.dylib/.dll)"]
    end
    
    subgraph "Tool Targets"
        QBDIPreload["QBDIPreload<br/>Process injection tool"]
        PyQBDI["pyqbdi<br/>Python module"]
        FridaQBDI["frida-qbdi.js<br/>Frida bindings"]
    end
    
    subgraph "Development Targets"
        QBDITest["QBDITest<br/>Test executable"]
        QBDIBenchmark["QBDIBenchmark<br/>Benchmark executable"]
        Examples["Example programs"]
    end
    
    QBDI_src --> qbdi_llvm
    QBDI_src --> spdlog
    QBDI_src --> QBDI_obj
    
    QBDI_obj --> QBDI_static
    QBDI_src --> QBDI
    QBDI_shared_src --> QBDI
    qbdi_llvm --> QBDI
    
    QBDI_static --> QBDITest
    QBDI_static --> QBDIBenchmark
    QBDI_static --> Examples
    
    QBDI --> QBDIPreload
    QBDI_src --> PyQBDI
    QBDI --> FridaQBDI
```

**Target Details:**

| Target | Type | Condition | Purpose |
|--------|------|-----------|---------|
| `QBDI_src` | INTERFACE | Always | Core source files and compile definitions |
| `QBDI_shared_src` | INTERFACE | Always | Headers for shared library builds |
| `QBDI_obj` | STATIC | `QBDI_STATIC_LIBRARY=ON` | Intermediate object library |
| `QBDI_static` | STATIC | `QBDI_STATIC_LIBRARY=ON` | Final static library with merged dependencies |
| `QBDI` | SHARED | `QBDI_SHARED_LIBRARY=ON` | Shared library with symbol export |
| `QBDITest` | EXECUTABLE | `QBDI_TEST=ON` | Test suite executable |
| `QBDIBenchmark` | EXECUTABLE | `QBDI_BENCHMARK=ON` | Benchmark suite executable |

**Special Target Features:**
- **Static Library Merging**: `QBDI_static` merges QBDI_obj, qbdi-llvm, and spdlog using `merge_static_libs` macro
- **Symbol Stripping**: Shared library is automatically stripped in non-debug builds
- **Code Signing**: iOS builds automatically add code signing post-build
- **Alias Targets**: `QBDI::QBDI_static` and `QBDI::QBDI` aliases for external consumption

Sources: [CMakeLists.txt:272-388](), [CMakeLists.txt:536-556](), [test/CMakeLists.txt:1-54]()

## Installation Configuration

QBDI's CMake system configures installation targets for libraries, headers, and auxiliary files:

```mermaid
flowchart TD
    Installation["Installation Configuration"]
    
    subgraph "Installation Components"
        Libraries["Libraries\n(Static and Shared)"]
        Headers["Headers"]
        CMakeConfig["CMake Configuration Files"]
        Templates["Project Templates"]
        Docs["Documentation"]
    end
    
    Installation --> Libraries
    Installation --> Headers
    Installation --> CMakeConfig
    Installation --> Templates
    Installation --> Docs
    
    subgraph "Installation Paths"
        Lib["{CMAKE_INSTALL_LIBDIR}"]
        Include["{CMAKE_INSTALL_INCLUDEDIR}"]
        Bin["{CMAKE_INSTALL_BINDIR}"]
        Data["{CMAKE_INSTALL_DATADIR}"]
    end
    
    Libraries --> Lib
    Headers --> Include
    CMakeConfig --> Data
    Templates --> Data
```

The installation process is configured to:
1. Install libraries to the appropriate directory (`lib` on Unix-like systems)
2. Install headers to the include directory
3. Install CMake configuration files for easy integration with other projects
4. Install project templates for quick start
5. Install documentation when enabled

Sources: [CMakeLists.txt:321-386](), [CMakeLists.txt:390-534]()

## Platform-Specific Configurations

QBDI adapts its build configuration based on the target platform:

### Windows

For Windows targets, specific compiler flags are set:
- Disables various warnings
- Sets MSVC-specific compiler options
- Handles Windows-specific linking

### macOS/iOS

For Apple platforms:
- Configures RPATH for proper library loading
- Sets up code signing for iOS builds
- Configures architecture-specific settings

### Linux/Android

For Linux-based platforms:
- Sets appropriate compiler flags
- Configures platform-specific libraries
- Handles Android-specific settings

Sources: [CMakeLists.txt:63-87](), [CMakeLists.txt:113-244](), [CMakeLists.txt:536-556]()

## CCACHE Support

QBDI supports CCACHE to accelerate builds, which is enabled by default:

```mermaid
flowchart TD
    CCACHE["QBDI_CCACHE Option"]
    
    CCACHE -- "Windows" --> SCCACHE["Find sccache"]
    CCACHE -- "Other Platforms" --> CCACHETool["Find ccache"]
    
    SCCACHE -- "Found" --> EnableSCCACHE["Enable sccache for\nC/C++ compilation"]
    SCCACHE -- "Not Found" --> DisableCCACHE["Disable CCACHE"]
    
    CCACHETool -- "Found" --> EnableCCACHE["Enable ccache for\nrules execution"]
    CCACHETool -- "Not Found" --> DisableCCACHE["Disable CCACHE"]
    
    EnableSCCACHE --> LLVMCCACHE["Enable CCACHE for LLVM"]
    EnableCCACHE --> LLVMCCACHE["Enable CCACHE for LLVM"]
```

CCACHE support significantly reduces build times for repeated builds by caching previously compiled object files. On Windows, the system looks for `sccache` instead of `ccache`.

Sources: [CMakeLists.txt:22-46](), [cmake/llvm/QBDI_llvm.cmake:185-193]()

## Common Compilation Flags

QBDI defines platform-specific compilation flags to ensure proper building:

| Platform | Key Flags |
|----------|-----------|
| Windows | `/DWIN32`, `/D_WINDOWS`, `/W3`, `/MP`, `/permissive-` |
| Others | `-Wall`, `-ffunction-sections`, `-fdata-sections`, `-fvisibility-inlines-hidden`, `-fvisibility=hidden`, `-fPIC` |

Specific flags are also set for 32-bit builds and for different architectures:

```
# Force 32bit on macOS/X86
if(QBDI_PLATFORM_OSX AND QBDI_ARCH_X86)
  set(CMAKE_C_FLAGS "-arch i386 ${CMAKE_C_FLAGS}")
  set(CMAKE_CXX_FLAGS "-arch i386 ${CMAKE_CXX_FLAGS}")
# Force 32bit on Linux/Android/X86
elseif((QBDI_PLATFORM_LINUX OR QBDI_PLATFORM_ANDROID) AND QBDI_ARCH_X86)
  set(CMAKE_C_FLAGS "-m32 ${CMAKE_C_FLAGS}")
  set(CMAKE_CXX_FLAGS "-m32 ${CMAKE_CXX_FLAGS}")
endif()
```

Sources: [CMakeLists.txt:113-244]()

## Building with CMake

To build QBDI with CMake, follow these general steps:

1. Create a build directory and navigate to it:
   ```
   mkdir build && cd build
   ```

2. Configure with CMake:
   ```
   cmake -DCMAKE_BUILD_TYPE=Release \
         -DQBDI_PLATFORM=linux \
         -DQBDI_ARCH=X86_64 \
         -DCMAKE_INSTALL_PREFIX=/usr/local \
         [other options] \
         /path/to/qbdi/source
   ```

3. Build:
   ```
   cmake --build .
   ```

4. Install (optional):
   ```
   cmake --build . --target install
   ```

Examples of platform-specific configurations can be found in the PKGBUILD files for Arch Linux.

Sources: [docker/archlinux/PKGBUILD.X86_64:21-31](), [docker/archlinux/PKGBUILD.X86:21-31]()

## Common Issues and Troubleshooting

### Architecture-Specific Issues

- **ARM support**: For ARM builds, the system automatically disables thumb mode until properly supported.
- **AVX support**: AVX support can be explicitly disabled using `QBDI_DISABLE_AVX=ON`.

### Cross-Compilation

For cross-compilation scenarios:
- Set `CMAKE_CROSSCOMPILING=TRUE`
- Configure with appropriate toolchain file
- For LLVM tablegen, use `QBDI_LLVM_TABLEN_TOOLSCHAIN` to point to a suitable toolchain

### Debug Logging

Enable debug logging with:
```
cmake -DQBDI_LOG_DEBUG=ON [other options]
```

This enables more verbose logging which is useful for troubleshooting build issues.

Sources: [CMakeLists.txt:106-111](), [CMakeLists.txt:217-221](), [src/Utility/LogSys.cpp:1-164](), [src/Utility/LogSys.h:1-98]()

## Version Configuration

QBDI's version information is centrally managed in `QBDIConfig.cmake` and synchronized across multiple files:

```cmake
set(QBDI_VERSION_MAJOR 0)
set(QBDI_VERSION_MINOR 11)
set(QBDI_VERSION_PATCH 1)
set(QBDI_VERSION_DEV 1)

set(QBDI_VERSION_STRING
    "${QBDI_VERSION_MAJOR}.${QBDI_VERSION_MINOR}.${QBDI_VERSION_PATCH}")
if(QBDI_VERSION_DEV)
  set(QBDI_VERSION_STRING "${QBDI_VERSION_STRING}-devel")
  # Git commit hash detection for development builds
  if(EXISTS "${CMAKE_CURRENT_SOURCE_DIR}/.git")
    find_package(Git REQUIRED)
    execute_process(
      COMMAND ${GIT_EXECUTABLE} rev-parse --short HEAD
      OUTPUT_VARIABLE COMMIT_HASH
      OUTPUT_STRIP_TRAILING_WHITESPACE)
    set(QBDI_VERSION_FULL_STRING "${QBDI_VERSION_STRING}-${COMMIT_HASH}")
  endif()
endif()
```

**Version Synchronization Requirements:**
The version must be manually updated in multiple files:
- `cmake/QBDIConfig.cmake`: CMake build system
- `docker/common.sh`: Docker packaging (QBDI_VERSION="0.11.1-devel")
- `setup.cfg`: Python package metadata (version = 0.11.1a1)
- `docker/archlinux/PKGBUILD.*`: Arch Linux packages (pkgver=0.11.1_devel)
- `tools/frida-qbdi.js`: Frida bindings version

**Generated Files:**
Version information is used to generate:
- `include/QBDI/Version.h`: C++ header with version constants
- `src/Utility/Version_commit.h`: Internal version tracking with commit hash

Sources: [cmake/QBDIConfig.cmake:26-61](), [docker/common.sh:2](), [setup.cfg:3](), [docker/archlinux/PKGBUILD.X86_64:5]()

## CMake Exported Targets

QBDI exports CMake targets for easy integration with other projects:

```mermaid
flowchart TD
    Export["CMake Export Targets"]
    
    subgraph "Exported Targets"
        QBDI["QBDI::QBDI"]
        QBDIStatic["QBDI::QBDI_static"]
        ArchSpecific["QBDI::${QBDI_ARCH}::QBDI"]
    end
    
    Export --> QBDI
    Export --> QBDIStatic
    Export --> ArchSpecific
    
    subgraph "Configuration Files"
        QBDIConfig["QBDIConfig.cmake"]
        ArchConfig["QBDI${QBDI_ARCH}Config.cmake"]
    end
    
    Export --> QBDIConfig
    Export --> ArchConfig
```

These exported targets can be used in other CMake projects to find and use QBDI:

```
find_package(QBDI REQUIRED)
target_link_libraries(your_target QBDI::QBDI)
```

Sources: [CMakeLists.txt:402-437](), [CMakeLists.txt:503-512]()

---

# Page: LLVM Integration

# LLVM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cmake_format.conf.py](.cmake_format.conf.py)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/QBDIDependencies.cmake](cmake/QBDIDependencies.cmake)
- [cmake/llvm/QBDI_llvm.cmake](cmake/llvm/QBDI_llvm.cmake)
- [cmake/llvm/QBDI_llvm_tblgen.cmake](cmake/llvm/QBDI_llvm_tblgen.cmake)
- [test/Benchmark/CMakeLists.txt](test/Benchmark/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



This document explains how QBDI integrates with the LLVM compiler infrastructure for disassembly and code generation capabilities. It covers the build system configuration, LLVM library selection, and architecture-specific components used by QBDI's dynamic binary instrumentation engine.

For information about the overall build system configuration, see [CMake Configuration](#5.1). For details about Python package building which also uses LLVM, see [Python Package Building](#5.3).

## LLVM Version and Source Management

QBDI uses LLVM version 19.1.5 as its core dependency for disassembly and code generation. The LLVM integration is managed through a dedicated CMake module that handles downloading, configuring, and building LLVM from source.

```mermaid
graph TB
    subgraph "Source Management"
        FetchContent["FetchContent"]
        LLVMDownload["LLVM 19.1.5 Source<br/>llvm-19.1.5.src.tar.xz"]
        CMakeModules["LLVM CMake Modules<br/>cmake-19.1.5.src.tar.xz"]
    end
    
    subgraph "Build Configuration"
        QBDILLVMCmake["QBDI_llvm.cmake"]
        LLVMConfig["LLVM Build Options"]
        TargetTriple["Target Triple Setup"]
    end
    
    subgraph "Output"
        QBDILLVMLib["qbdi-llvm<br/>Merged Static Library"]
    end
    
    FetchContent --> LLVMDownload
    FetchContent --> CMakeModules
    QBDILLVMCmake --> LLVMConfig
    QBDILLVMCmake --> TargetTriple
    LLVMDownload --> QBDILLVMLib
    LLVMConfig --> QBDILLVMLib
    TargetTriple --> QBDILLVMLib
```

The LLVM source is downloaded using CMake's `FetchContent` mechanism and cached in the `third-party` directory to avoid repeated downloads during CI builds.

Sources: [cmake/llvm/QBDI_llvm.cmake:9-42]()

## Build Configuration

QBDI configures LLVM with minimal components to reduce build time and binary size. The configuration disables most LLVM tools, utilities, tests, and examples, keeping only the essential libraries needed for disassembly and code generation.

| Configuration Option | Value | Purpose |
|---------------------|-------|---------|
| `LLVM_BUILD_TOOLS` | OFF | Disable command-line tools |
| `LLVM_BUILD_TESTS` | OFF | Disable test suite |
| `LLVM_ENABLE_RTTI` | OFF | Match QBDI's no-RTTI policy |
| `LLVM_TARGETS_TO_BUILD` | Architecture-specific | Only build target architecture |
| `LLVM_DEFAULT_TARGET_TRIPLE` | Platform-specific | Set target triple |

```mermaid
graph LR
    subgraph "LLVM Configuration"
        BuildOpts["Build Options<br/>- No tools<br/>- No tests<br/>- No RTTI"]
        TargetArch["Target Architecture<br/>- ARM<br/>- AArch64<br/>- X86/X86_64"]
        TargetTriple["Target Triple<br/>- armv7-linux-gnu<br/>- aarch64-linux-gnu<br/>- i386-pc-linux<br/>- x86_64-pc-linux-gnu"]
    end
    
    subgraph "Platform Detection"
        QBDIArch["QBDI_ARCH"]
        QBDIPlatform["QBDI_PLATFORM"]
    end
    
    QBDIArch --> TargetArch
    QBDIPlatform --> TargetTriple
    BuildOpts --> LLVMBuild["LLVM Build"]
    TargetArch --> LLVMBuild
    TargetTriple --> LLVMBuild
```

Sources: [cmake/llvm/QBDI_llvm.cmake:47-146]()

## Architecture-Specific Components

QBDI builds different sets of LLVM libraries depending on the target architecture. Each architecture requires its own disassembler, parser, and information components.

```mermaid
graph TB
    subgraph "Common LLVM Libraries"
        CommonLibs["LLVMBinaryFormat<br/>LLVMMCDisassembler<br/>LLVMMCParser<br/>LLVMMC<br/>LLVMSupport<br/>LLVMObject<br/>LLVMCore"]
    end
    
    subgraph "Architecture-Specific Libraries"
        ARMLibs["ARM Libraries<br/>LLVMARMAsmParser<br/>LLVMARMDisassembler<br/>LLVMARMDesc<br/>LLVMARMInfo<br/>LLVMARMUtils"]
        AArch64Libs["AArch64 Libraries<br/>LLVMAArch64AsmParser<br/>LLVMAArch64Disassembler<br/>LLVMAArch64Desc<br/>LLVMAArch64Info<br/>LLVMAArch64Utils"]
        X86Libs["X86 Libraries<br/>LLVMX86AsmParser<br/>LLVMX86Disassembler<br/>LLVMX86Desc<br/>LLVMX86Info"]
    end
    
    subgraph "Architecture Selection"
        QBDIArchARM["QBDI_ARCH_ARM"]
        QBDIArchAArch64["QBDI_ARCH_AARCH64"]
        QBDIArchX86["QBDI_ARCH_X86/X86_64"]
    end
    
    QBDIArchARM --> ARMLibs
    QBDIArchAArch64 --> AArch64Libs
    QBDIArchX86 --> X86Libs
    
    CommonLibs --> MergedLib["qbdi-llvm<br/>Merged Library"]
    ARMLibs --> MergedLib
    AArch64Libs --> MergedLib
    X86Libs --> MergedLib
```

Sources: [cmake/llvm/QBDI_llvm.cmake:264-274]()

## Library Selection and Merging

QBDI uses a custom macro `add_llvm_lib` to recursively discover and collect all required LLVM libraries and their dependencies. The selected libraries are then merged into a single static library called `qbdi-llvm`.

```mermaid
graph TB
    subgraph "Library Discovery Process"
        AddLLVMLib["add_llvm_lib() macro"]
        LibraryList["QBDI_LLVM_TARGET_LIBRARY"]
        LinkLibList["QBDI_LLVM_LINK_LIBRARY"]
    end
    
    subgraph "Platform-Specific Fixes"
        MacOSFix["macOS Library Fixes<br/>LLVMSupportFix.a<br/>LLVMObjectFix.a"]
        LinuxLink["Linux Linking<br/>-lstdc++"]
        MacOSLink["macOS Linking<br/>-lc++"]
    end
    
    subgraph "Final Output"
        MergedLib["qbdi-llvm<br/>merge_static_libs()"]
        Includes["Include Directories<br/>llvm/include<br/>llvm/lib/Target"]
    end
    
    AddLLVMLib --> LibraryList
    AddLLVMLib --> LinkLibList
    
    LibraryList --> MacOSFix
    LibraryList --> MergedLib
    LinkLibList --> LinuxLink
    LinkLibList --> MacOSLink
    
    MacOSFix --> MergedLib
    LinuxLink --> MergedLib
    MacOSLink --> MergedLib
    
    MergedLib --> Includes
```

The library merging process includes platform-specific fixes, particularly for macOS where certain object files need to be renamed to avoid conflicts with system libraries.

Sources: [cmake/llvm/QBDI_llvm.cmake:222-324]()

## Cross-Compilation Support

For cross-compilation scenarios, QBDI provides support for building a native `llvm-tblgen` tool when the host and target architectures differ. This is handled through the `QBDI_llvm_tblgen.cmake` module.

```mermaid
graph LR
    subgraph "Cross-Compilation Setup"
        HostArch["Host Architecture"]
        TargetArch["Target Architecture"]
        NeedNativeTblgen["Need Native llvm-tblgen?"]
    end
    
    subgraph "Native Tool Build"
        ExternalProject["ExternalProject_Add<br/>llvm_tblgen"]
        NativeBuild["Native LLVM Build<br/>Release Mode"]
        NativeTblgen["llvm-tblgen<br/>Native Binary"]
    end
    
    subgraph "Target Build"
        LLVMTablegen["LLVM_TABLEGEN<br/>Cache Variable"]
        TargetLLVMBuild["Target LLVM Build"]
    end
    
    HostArch --> NeedNativeTblgen
    TargetArch --> NeedNativeTblgen
    NeedNativeTblgen -->|Yes| ExternalProject
    ExternalProject --> NativeBuild
    NativeBuild --> NativeTblgen
    NativeTblgen --> LLVMTablegen
    LLVMTablegen --> TargetLLVMBuild
```

Sources: [cmake/llvm/QBDI_llvm_tblgen.cmake:1-34]()

## Integration with QBDI Build System

The LLVM integration is seamlessly incorporated into QBDI's main build system through the dependencies management system. The `qbdi-llvm` target is linked by both static and shared QBDI libraries.

```mermaid
graph TB
    subgraph "Dependency Management"
        QBDIDeps["QBDIDependencies.cmake"]
        QBDILLVMInclude["include(QBDI_llvm)"]
    end
    
    subgraph "QBDI Targets"
        QBDISrc["QBDI_src Interface"]
        QBDIStatic["QBDI_static Library"]
        QBDIShared["QBDI Shared Library"]
    end
    
    subgraph "Final Linking"
        QBDILLVMTarget["qbdi-llvm Target"]
        LLVMLinkLibs["QBDI_LLVM_LINK_LIBRARY"]
    end
    
    QBDIDeps --> QBDILLVMInclude
    QBDILLVMInclude --> QBDILLVMTarget
    
    QBDILLVMTarget --> QBDISrc
    QBDISrc --> QBDIStatic
    QBDISrc --> QBDIShared
    
    LLVMLinkLibs --> QBDIStatic
```

The integration provides QBDI with all necessary LLVM include directories and ensures proper linking of platform-specific libraries like `libstdc++` on Linux and `libc++` on macOS.

Sources: [cmake/QBDIDependencies.cmake:127-131](), [CMakeLists.txt:275-314]()

---

# Page: Python Package Building

# Python Package Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/ci_python_linux/Dockerfile](docker/ci_python_linux/Dockerfile)
- [docker/ci_python_linux/build_whl.sh](docker/ci_python_linux/build_whl.sh)
- [docker/ci_python_linux/whl_build.sh](docker/ci_python_linux/whl_build.sh)
- [setup.py](setup.py)
- [tools/pyqbdi/CMakeLists.txt](tools/pyqbdi/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents how the PyQBDI (Python QBDI binding) package is built and distributed for various platforms, architectures, and Python versions. It covers the build system architecture, automated CI/CD build processes, and local build instructions. For information about using the Python API itself, see [Python API (PyQBDI)](#3.3).

## Build System Architecture

The PyQBDI package build system integrates Python's setuptools with CMake to produce wheel packages compatible with different platforms and Python versions.

### Key Components

```mermaid
graph TD
    subgraph "PyQBDI Build System"
        setup["setup.py"]
        cmake["CMake Configuration"]
        pybind["PyBind11 Binding"]
        qbdi_static["QBDI_static Library"]
    end

    subgraph "Build Classes"
        cmakeext["CMakeExtension Class"]
        cmakebuild["CMakeBuild Class"]
    end

    subgraph "Platform Detection"
        detect["detect_QBDI_platform()"]
        arch["Architecture Detection"]
        os["OS Detection"]
    end

    subgraph "Output"
        pyqbdi_module["pyqbdi Module (.so/.pyd)"]
        preload_lib["pyqbdipreloadlib (Optional)"]
    end

    setup --> detect
    detect --> arch
    detect --> os
    setup --> cmakeext
    cmakeext --> cmakebuild
    cmakebuild --> cmake
    cmake --> pybind
    cmake --> qbdi_static
    cmake --> pyqbdi_module
    cmake --> preload_lib
```

Sources: [setup.py:1-148](), [tools/pyqbdi/CMakeLists.txt:1-181]()

The build process centers around two main files:

1. **setup.py**: Entry point for Python's build system that:
   - Detects target platform and architecture
   - Creates a CMake extension
   - Configures the build with appropriate options
   - Invokes CMake to build the extension

2. **tools/pyqbdi/CMakeLists.txt**: CMake configuration that:
   - Finds the correct Python version and libraries
   - Verifies compatibility between Python bitness and QBDI architecture
   - Sets up PyBind11 for generating bindings
   - Creates the Python module and optional preloader library

### Platform Detection

The function `detect_QBDI_platform()` in setup.py determines the appropriate target platform and architecture for QBDI:

```mermaid
flowchart TD
    start["detect_QBDI_platform()"]
    
    subgraph "OS Detection"
        os_check{"Check base_os"}
        darwin["Set current_os = 'osx'"]
        windows["Set current_os = 'windows'"]
        linux["Set current_os = 'linux'"]
    end
    
    subgraph "Architecture Detection"
        arch_check{"Check base_arch"}
        bitness{"Check if 64-bit Python?"}
        x86_64["Set arch = 'X86_64'"]
        x86["Set arch = 'X86'"]
        aarch64["Set arch = 'AARCH64'"]
        arm["Set arch = 'ARM'"]
    end
    
    start --> os_check
    os_check -- "darwin" --> darwin
    os_check -- "windows" --> windows
    os_check -- "linux" --> linux
    
    os_check --> arch_check
    arch_check -- "x86_64, amd64, etc." --> bitness
    bitness -- "Yes" --> x86_64
    bitness -- "No" --> x86
    
    arch_check -- "aarch64, arm64, etc." --> aarch64
    arch_check -- "arm, armv7, etc." --> arm
    
    darwin --> return["Return (current_os, arch)"]
    windows --> return
    linux --> return
    x86_64 --> return
    x86 --> return
    aarch64 --> return
    arm --> return
```

Sources: [setup.py:35-81]()

## CMake Build Process

The CMake build process involves several key steps:

### 1. Setting Up the Build Environment

The `CMakeExtension` class defines a Python extension to be built with CMake, while `CMakeBuild` class handles the actual build process.

Sources: [setup.py:84-142]()

### 2. Configuring CMake Options

When building the package, several important CMake options are set:

```
-DQBDI_PLATFORM={platform}
-DQBDI_ARCH={arch}
-DCMAKE_BUILD_TYPE=Release
-DQBDI_STATIC_LIBRARY=OFF
-DQBDI_TOOLS_PYQBDI=ON
-DQBDI_TOOLS_PYQBDI_TARGET_PYTHON_VERSION={version}
```

Sources: [setup.py:95-111]()

### 3. Python Compatibility Verification

The CMake configuration verifies that the Python installation is compatible with the target QBDI architecture:

```mermaid
flowchart TD
    start["CMake Configuration"]
    find_py["Find Python3"]
    bit_check{"Check Python bitness"}
    arch_check{"Is compatible with QBDI_ARCH?"}
    error["FATAL_ERROR: Architecture mismatch"]
    continue["Continue build"]
    
    start --> find_py
    find_py --> bit_check
    bit_check -- "64-bit Python" --> arch_check
    bit_check -- "32-bit Python" --> arch_check
    
    arch_check -- "No" --> error
    arch_check -- "Yes" --> continue
```

Sources: [tools/pyqbdi/CMakeLists.txt:35-59]()

### 4. Building the Python Module

The Python module is built using PyBind11:

```mermaid
graph TD
    subgraph "PyQBDI Module Build"
        pybind_module["pybind11_add_module(pyqbdi)"]
        target_include["Set Include Directories"]
        target_link["Link against QBDI_static"]
        set_properties["Set C++ Standard, Prefix, etc."]
    end
    
    pybind_module --> target_include
    target_include --> target_link
    target_link --> set_properties
```

Sources: [tools/pyqbdi/CMakeLists.txt:81-100]()

### 5. Optional Preloader Library

If `QBDI_TOOLS_QBDIPRELOAD` is enabled, an additional preloader library is built that allows Python scripts to instrument applications.

Sources: [tools/pyqbdi/CMakeLists.txt:102-147]()

## Supported Platforms and Python Versions

PyQBDI builds support multiple platforms, architectures, and Python versions:

| Platform | Architectures | Python Versions |
|----------|--------------|----------------|
| Linux    | X86, X86_64  | 3.8 - 3.13     |
| Windows  | X86, X86_64  | 3.8 - 3.13     |
| macOS    | X86_64       | 3.8 - 3.13     |
| macOS    | AARCH64      | 3.10 - 3.13    |

Sources: [.github/workflows/python_linux.yml:9-14](), [.github/workflows/python_windows.yml:9-18](), [.github/workflows/python_osx.yml:9-13](), [.github/workflows/python_osx.yml:61-66]()

## CI/CD Pipeline

The PyQBDI package is automatically built using GitHub Actions workflows for each supported platform.

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        linux["python_linux.yml"]
        windows["python_windows.yml"]
        osx["python_osx.yml"]
    end
    
    subgraph "Build Matrix"
        py_versions["Python Versions: 3.8-3.13"]
        architectures["Architectures: X86, X86_64, AARCH64"]
    end
    
    subgraph "Build Process"
        checkout["Checkout Code"]
        cache["Setup Cache (ccache/sccache)"]
        deps["Install Dependencies"]
        build["Build Wheel (python -m build -w)"]
        upload["Upload Artifact"]
    end
    
    linux --> py_versions
    linux --> architectures
    windows --> py_versions
    windows --> architectures
    osx --> py_versions
    osx --> architectures
    
    py_versions --> checkout
    architectures --> checkout
    checkout --> cache
    cache --> deps
    deps --> build
    build --> upload
```

Sources: [.github/workflows/python_linux.yml:1-52](), [.github/workflows/python_windows.yml:1-80](), [.github/workflows/python_osx.yml:1-112]()

### Linux Workflow

The Linux workflow builds PyQBDI packages inside Docker containers for both X86 and X86_64 architectures:

1. Creates a build image with all dependencies
2. Uses Docker to isolate the build environment
3. Builds wheels for Python 3.8 through 3.13
4. Uploads artifacts for each Python version and architecture

Sources: [.github/workflows/python_linux.yml:8-51]()

### Windows Workflow

The Windows workflow builds on native Windows runners:

1. Sets up MSVC environment based on target architecture
2. Uses sccache for build caching
3. Builds wheels with the `.pyd` extension
4. Uploads artifacts for each Python version and architecture

Sources: [.github/workflows/python_windows.yml:8-79]()

### macOS Workflow

The macOS workflow runs on two types of runners:

1. Intel (X86_64) runners for Python 3.8-3.13
2. Apple Silicon (AARCH64) runners for Python 3.10-3.13
3. Sets specific deployment targets and architecture flags
4. Uses ccache for build caching

For X86_64:
```
MACOSX_DEPLOYMENT_TARGET=10.14
_PYTHON_HOST_PLATFORM=macosx-10.14-x86_64
ARCHFLAGS=-arch x86_64
```

For AARCH64:
```
MACOSX_DEPLOYMENT_TARGET=11.0
_PYTHON_HOST_PLATFORM=macosx-11.0-arm64
ARCHFLAGS=-arch arm64
```

Sources: [.github/workflows/python_osx.yml:8-112]()

## Building Locally

To build PyQBDI packages locally:

### Prerequisites

1. Python 3.8 or newer
2. CMake 3.12 or newer
3. Ninja build system
4. C++ compiler compatible with your platform

### Build Commands

1. Install build dependencies:
   ```
   python -m pip install setuptools wheel build ninja
   ```

2. Build the wheel package:
   ```
   python -m build -w
   ```

3. For specific platforms or architectures, set environment variables:
   ```
   QBDI_ARCH=X86_64 QBDI_PLATFORM=linux python -m build -w
   ```

Sources: [setup.py:31-148]()

## Special Considerations

### Platform-Specific Requirements

1. **Linux**:
   - Builds use Docker containers for compatibility
   - Both 32-bit and 64-bit versions are supported

2. **Windows**:
   - MSVC environment must be set up correctly
   - Python modules use the `.pyd` extension

3. **macOS**:
   - Special deployment target settings for compatibility
   - For ARM64 builds, Python 3.10 or newer is required
   - Special fixups are needed for preload libraries

Sources: [tools/pyqbdi/CMakeLists.txt:92-146]()

### RTD Documentation Support

A special script is provided in `docs/rtd_pyqbdi_artifact/setup.py` that can download and install the appropriate PyQBDI wheel from GitHub Actions artifacts, used for automatically building documentation.

Sources: [docs/rtd_pyqbdi_artifact/setup.py:1-212]()

## Example Usage

After installation, PyQBDI can be used in Python scripts for binary instrumentation:

```python
import pyqbdi

def callback(vm, gpr, fpr, data):
    inst = vm.getInstAnalysis()
    print("0x{:x}: {}".format(inst.address, inst.disassembly))
    return pyqbdi.CONTINUE
```

Sources: [examples/pyqbdi/trace_preload.py:1-15]()

---

# Page: CI/CD and Packaging

# CI/CD and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/clang_format.yml](.github/workflows/clang_format.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python_linux.yml](.github/workflows/python_linux.yml)
- [.github/workflows/python_osx.yml](.github/workflows/python_osx.yml)
- [.github/workflows/python_windows.yml](.github/workflows/python_windows.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)

</details>



This document covers QBDI's continuous integration, continuous deployment, and packaging systems. It explains how the project builds, tests, and distributes packages across multiple platforms and architectures through automated GitHub Actions workflows and Docker-based packaging systems.

For information about the underlying build system configuration, see [Build System](#5). For details about specific build options and CMake configuration, see [CMake Configuration](#5.1).

## CI/CD Pipeline Overview

QBDI uses GitHub Actions to automate building, testing, and packaging across multiple platforms. The system produces both native QBDI packages and Python wheels (PyQBDI) for distribution.

### Workflow Architecture

```mermaid
graph TB
    subgraph "Source Control"
        Git["Git Repository"]
        Master["master branch"]
        DevNext["dev-next branch"]
        PR["Pull Requests"]
    end
    
    subgraph "GitHub Actions Triggers"
        PushTrigger["Push Events"]
        PRTrigger["PR Events"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "Build Workflows"
        NativeLinux[".github/workflows/linux.yml"]
        NativeWindows[".github/workflows/windows.yml"]
        NativeOSX[".github/workflows/osx.yml"]
        AndroidBuild[".github/workflows/android.yml"]
        PythonLinux[".github/workflows/python_linux.yml"]
        PythonWindows[".github/workflows/python_windows.yml"]
        PythonOSX[".github/workflows/python_osx.yml"]
        FormatCheck[".github/workflows/clang_format.yml"]
    end
    
    subgraph "Build Outputs"
        NativePackages["Native Packages<br/>.tar.gz, .pkg, .exe"]
        PythonWheels["Python Wheels<br/>.whl files"]
        DockerImages["Docker Images"]
        TestResults["Test Results"]
    end
    
    Git --> PushTrigger
    Git --> PRTrigger
    Git --> ManualTrigger
    
    PushTrigger --> NativeLinux
    PushTrigger --> NativeWindows
    PushTrigger --> NativeOSX
    PushTrigger --> AndroidBuild
    
    PRTrigger --> NativeLinux
    PRTrigger --> NativeWindows
    PRTrigger --> NativeOSX
    PRTrigger --> FormatCheck
    
    ManualTrigger --> PythonLinux
    ManualTrigger --> PythonWindows
    ManualTrigger --> PythonOSX
    
    NativeLinux --> NativePackages
    NativeWindows --> NativePackages
    NativeOSX --> NativePackages
    AndroidBuild --> NativePackages
    
    PythonLinux --> PythonWheels
    PythonWindows --> PythonWheels
    PythonOSX --> PythonWheels
    
    NativeLinux --> TestResults
    NativeWindows --> TestResults
    NativeOSX --> TestResults
```

**Sources:** [.github/workflows/linux.yml:1-122](), [.github/workflows/windows.yml:1-82](), [.github/workflows/osx.yml:1-129](), [.github/workflows/android.yml:1-91](), [.github/workflows/python_linux.yml:1-53](), [.github/workflows/python_windows.yml:1-81](), [.github/workflows/python_osx.yml:1-113](), [.github/workflows/clang_format.yml:1-25]()

## GitHub Actions Workflows

### Native Package Workflows

The native package workflows build and test QBDI for each target platform using CMake and CPack.

#### Linux Workflow Architecture

```mermaid
graph TB
    subgraph "linux.yml Workflow"
        LinuxTrigger["Push/PR to master/dev-next"]
        LinuxMatrix["Build Matrix<br/>QBDI_ARCH: X86_64, X86"]
        ARMMatrix["ARM Matrix<br/>QBDI_ARCH: AARCH64, ARM"]
    end
    
    subgraph "Docker Infrastructure"
        DockerLogin["docker/login-action"]
        ImgBuild["docker/ci_linux/img_build.sh"]
        QBDIBuild["docker/ci_linux/qbdi.sh"]
        ARMImgBuild["docker/ci_linux_arm/images/img_build.sh"]
        ARMQBDIBuild["docker/ci_linux_arm/build_qbdi_linux.sh"]
    end
    
    subgraph "Caching Strategy"
        CcacheCache["ccache Cache<br/>~/.ccache"]
        ThirdPartyCache["Third-party Cache<br/>third-party/"]
        TestCache["Test Cache<br/>tools/validation_runner/travis_db"]
    end
    
    subgraph "Build Outputs"
        X86Package["QBDI-*-linux-X86.tar.gz"]
        X64Package["QBDI-*-linux-X86_64.tar.gz"]
        ARMPackage["QBDI-*-linux-ARM.tar.gz"]
        AArch64Package["QBDI-*-linux-AARCH64.tar.gz"]
    end
    
    LinuxTrigger --> LinuxMatrix
    LinuxTrigger --> ARMMatrix
    
    LinuxMatrix --> DockerLogin
    LinuxMatrix --> ImgBuild
    LinuxMatrix --> QBDIBuild
    
    ARMMatrix --> ARMImgBuild
    ARMMatrix --> ARMQBDIBuild
    
    DockerLogin --> ImgBuild
    
    LinuxMatrix --> CcacheCache
    LinuxMatrix --> ThirdPartyCache
    LinuxMatrix --> TestCache
    
    QBDIBuild --> X86Package
    QBDIBuild --> X64Package
    ARMQBDIBuild --> ARMPackage
    ARMQBDIBuild --> AArch64Package
```

**Sources:** [.github/workflows/linux.yml:11-66](), [.github/workflows/linux.yml:67-122]()

#### Platform-Specific Build Configurations

| Platform | Runner | Architectures | Package Format | Test Execution |
|----------|---------|---------------|----------------|----------------|
| Linux | ubuntu-latest | X86, X86_64, ARM, AARCH64 | .tar.gz | Docker-based |
| Windows | windows-latest | X86, X86_64 | .exe | Native |
| macOS | macos-13/macos-14 | X86_64, AARCH64 | .pkg | Native |
| Android | ubuntu-22.04 | X86, X86_64, ARM, AARCH64 | .tar.gz | Cross-compile only |

**Sources:** [.github/workflows/linux.yml:13-16](), [.github/workflows/windows.yml:13-21](), [.github/workflows/osx.yml:12-16](), [.github/workflows/android.yml:11-24]()

### Python Package Workflows

The Python workflows build PyQBDI wheels using the Python `build` module and platform-specific toolchains.

#### Python Build Matrix

```mermaid
graph TB
    subgraph "Python Version Matrix"
        Py38["Python 3.8"]
        Py39["Python 3.9"]
        Py310["Python 3.10"]
        Py311["Python 3.11"]
        Py312["Python 3.12"]
        Py313["Python 3.13"]
    end
    
    subgraph "Platform Workflows"
        LinuxPy["python_linux.yml<br/>Docker-based"]
        WindowsPy["python_windows.yml<br/>Native MSVC"]
        OSXPy["python_osx.yml<br/>Native Brew"]
    end
    
    subgraph "Architecture Support"
        LinuxArch["Linux: X86, X86_64"]
        WinArch["Windows: X86, X86_64"]
        OSXArch["macOS: X86_64, AARCH64"]
    end
    
    subgraph "Build Tools"
        PythonBuild["python -m build -w"]
        SetupTools["setuptools, wheel"]
        DockerBuild["docker/ci_python_linux/"]
        MSVC["MSVC + sccache"]
        Brew["Homebrew + ccache"]
    end
    
    Py38 --> LinuxPy
    Py39 --> LinuxPy
    Py310 --> LinuxPy
    Py311 --> LinuxPy
    Py312 --> LinuxPy
    Py313 --> LinuxPy
    
    Py38 --> WindowsPy
    Py39 --> WindowsPy
    Py310 --> WindowsPy
    Py311 --> WindowsPy
    Py312 --> WindowsPy
    Py313 --> WindowsPy
    
    Py310 --> OSXPy
    Py311 --> OSXPy
    Py312 --> OSXPy
    Py313 --> OSXPy
    
    LinuxPy --> LinuxArch
    WindowsPy --> WinArch
    OSXPy --> OSXArch
    
    LinuxPy --> DockerBuild
    WindowsPy --> MSVC
    OSXPy --> Brew
    
    DockerBuild --> PythonBuild
    MSVC --> PythonBuild
    Brew --> PythonBuild
```

**Sources:** [.github/workflows/python_linux.yml:10-14](), [.github/workflows/python_windows.yml:10-19](), [.github/workflows/python_osx.yml:10-16]()

## Docker-Based Packaging System

Linux builds use Docker containers to ensure consistent build environments and enable cross-compilation for ARM architectures.

### Docker Build Infrastructure

```mermaid
graph TB
    subgraph "Docker Scripts"
        ImgBuildScript["docker/ci_linux/img_build.sh"]
        QBDIScript["docker/ci_linux/qbdi.sh"]
        PyImgScript["docker/ci_python_linux/img_build.sh"]
        PyWhlScript["docker/ci_python_linux/whl_build.sh"]
        ARMImgScript["docker/ci_linux_arm/images/img_build.sh"]
        ARMBuildScript["docker/ci_linux_arm/build_qbdi_linux.sh"]
    end
    
    subgraph "Build Environments"
        X86Container["ci_linux Container<br/>X86/X86_64"]
        ARMContainer["ci_linux_arm Container<br/>ARM/AARCH64"]
        PythonContainer["ci_python_linux Container<br/>Python wheels"]
    end
    
    subgraph "Build Process"
        CMakeConfig["CMake Configuration"]
        NinjaBuild["Ninja Build"]
        CPackPackage["CPack Packaging"]
        PythonBuild["Python Wheel Build"]
    end
    
    subgraph "Outputs"
        LinuxTarGz["QBDI-*-linux-*.tar.gz"]
        PythonWheel["PyQBDI-*.whl"]
    end
    
    ImgBuildScript --> X86Container
    PyImgScript --> PythonContainer
    ARMImgScript --> ARMContainer
    
    QBDIScript --> X86Container
    PyWhlScript --> PythonContainer
    ARMBuildScript --> ARMContainer
    
    X86Container --> CMakeConfig
    ARMContainer --> CMakeConfig
    PythonContainer --> PythonBuild
    
    CMakeConfig --> NinjaBuild
    NinjaBuild --> CPackPackage
    CPackPackage --> LinuxTarGz
    
    PythonBuild --> PythonWheel
```

**Sources:** [.github/workflows/linux.yml:56-60](), [.github/workflows/python_linux.yml:42-46](), [.github/workflows/linux.yml:110-113]()

## Caching Strategy

The CI system implements comprehensive caching to reduce build times and resource usage.

### Cache Types and Keys

| Cache Type | Platforms | Key Pattern | Purpose |
|------------|-----------|-------------|---------|
| ccache | Linux, macOS | `ccache-{platform}-{arch}-{config_hash}-{run_number}` | C++ compilation cache |
| sccache | Windows | `sccache-win-{arch}-{config_hash}-{python_version}-{run_number}` | MSVC compilation cache |
| third-party | All | `QBDI-third-party-{cmake_hash}` | Dependencies cache |
| test-cache | Linux | `test-linux-{arch}` | Validation test results |

### Cache Configuration

```mermaid
graph LR
    subgraph "Cache Actions"
        CacheAction["actions/cache@v4"]
        CacheKey["Cache Key Generation"]
        RestoreKeys["Restore Key Fallbacks"]
    end
    
    subgraph "Cache Paths"
        CcachePath["~/.ccache"]
        SccachePath["C:\\Users\\runner\\AppData\\Local\\Mozilla\\sccache"]
        ThirdPartyPath["third-party/"]
        TestPath["tools/validation_runner/travis_db"]
    end
    
    subgraph "Cache Configuration Files"
        CcacheConf[".github/workflows/ccache.conf"]
        CMakeFiles["**/CMakeLists.txt"]
        CMakeScripts["**/*.cmake"]
    end
    
    CacheAction --> CacheKey
    CacheKey --> RestoreKeys
    
    CacheKey --> CcachePath
    CacheKey --> SccachePath
    CacheKey --> ThirdPartyPath
    CacheKey --> TestPath
    
    CcacheConf --> CacheKey
    CMakeFiles --> CacheKey
    CMakeScripts --> CacheKey
```

**Sources:** [.github/workflows/linux.yml:28-36](), [.github/workflows/windows.yml:32-40](), [.github/workflows/osx.yml:29-37](), [.github/workflows/python_linux.yml:20-28]()

## Build Environment Configuration

### Environment Variables by Platform

**Linux Builds:**
- `QBDI_PLATFORM=linux`
- `QBDI_ARCH={X86_64|X86|ARM|AARCH64}`

**Windows Builds:**
- `QBDI_PLATFORM=windows`
- `SCCACHE_CACHE_SIZE=1G`
- `SCCACHE_DIR=C:\Users\runner\AppData\Local\Mozilla\sccache`

**macOS Builds:**
- `QBDI_PLATFORM=osx`
- `MACOSX_DEPLOYMENT_TARGET={10.14|11.0}`
- `_PYTHON_HOST_PLATFORM=macosx-{version}-{arch}`
- `ARCHFLAGS=-arch {x86_64|arm64}`

**Android Builds:**
- `QBDI_PLATFORM=android`
- `NDK_VERSION=r26c`
- `ANDROID_PLATFORM=23`

**Sources:** [.github/workflows/linux.yml:18-19](), [.github/workflows/windows.yml:22-25](), [.github/workflows/osx.yml:14-17](), [.github/workflows/android.yml:25-28]()

## Artifact Management

### Artifact Naming Convention

The workflows upload build artifacts using standardized naming patterns:

| Artifact Type | Naming Pattern | Example |
|---------------|----------------|---------|
| Native Linux | `package_linux_{ARCH}` | `package_linux_X86_64` |
| Native Windows | `package_Windows_{ARCH}` | `package_Windows_x64` |
| Native macOS | `package_OSX_{ARCH}` | `package_OSX_AARCH64` |
| Native Android | `package_android_{ARCH}` | `package_android_ARM` |
| Python Linux | `PyQBDI_linux_{ARCH}_python_{VERSION}` | `PyQBDI_linux_X86_64_python_3.12` |
| Python Windows | `PyQBDI_windows_{ARCH}_python_{VERSION}` | `PyQBDI_windows_X86_64_python_3.12` |
| Python macOS | `PyQBDI_OSX_{ARCH}_{VERSION}` | `PyQBDI_OSX_X86_64_3.12` |

### Artifact Upload Process

```mermaid
graph TB
    subgraph "Build Completion"
        BuildSuccess["Successful Build"]
        TestSuccess["Test Completion"]
        PackageCreation["Package Creation"]
    end
    
    subgraph "Artifact Upload"
        UploadAction["actions/upload-artifact@v4"]
        ArtifactNaming["Artifact Naming"]
        PathSpecification["Path Specification"]
    end
    
    subgraph "Storage Locations"
        GitHubArtifacts["GitHub Actions Artifacts"]
        BuildDir["build/ Directory"]
        DistDir["dist/ Directory"]
        OutWheelDir["outwheel/ Directory"]
    end
    
    BuildSuccess --> UploadAction
    TestSuccess --> UploadAction
    PackageCreation --> UploadAction
    
    UploadAction --> ArtifactNaming
    UploadAction --> PathSpecification
    
    ArtifactNaming --> GitHubArtifacts
    PathSpecification --> BuildDir
    PathSpecification --> DistDir
    PathSpecification --> OutWheelDir
```

**Sources:** [.github/workflows/linux.yml:61-65](), [.github/workflows/windows.yml:74-78](), [.github/workflows/python_linux.yml:47-51](), [.github/workflows/python_osx.yml:55-59]()

## Code Quality and Validation

The `clang_format.yml` workflow enforces code formatting standards across the codebase.

### Format Checking Process

```mermaid
graph TB
    subgraph "Format Check Workflow"
        FormatTrigger["Push/PR Events"]
        UbuntuRunner["ubuntu-22.04 Runner"]
        ClangVersion["CLANG_FORMAT_VERSION=15"]
    end
    
    subgraph "Dependencies"
        PythonSetup["Python 3.12 Setup"]
        ClangInstall["clang-format-15 Install"]
        CMakeLangInstall["cmakelang Install"]
    end
    
    subgraph "Format Validation"
        FormatScript[".github/format_check.sh"]
        ClangFormat["clang-format Validation"]
        CMakeFormat["CMake Format Validation"]
    end
    
    FormatTrigger --> UbuntuRunner
    UbuntuRunner --> ClangVersion
    
    UbuntuRunner --> PythonSetup
    UbuntuRunner --> ClangInstall
    UbuntuRunner --> CMakeLangInstall
    
    ClangInstall --> FormatScript
    CMakeLangInstall --> FormatScript
    
    FormatScript --> ClangFormat
    FormatScript --> CMakeFormat
```

**Sources:** [.github/workflows/clang_format.yml:5-22]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/clang_format.yml](.github/workflows/clang_format.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python_linux.yml](.github/workflows/python_linux.yml)
- [.github/workflows/python_osx.yml](.github/workflows/python_osx.yml)
- [.github/workflows/python_windows.yml](.github/workflows/python_windows.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)

</details>



This document describes the automated CI/CD pipeline implemented through GitHub Actions workflows that build, test, and package QBDI across multiple platforms and architectures. The workflows handle both native QBDI packages and Python bindings (PyQBDI) with comprehensive platform coverage including Linux, Windows, macOS, and Android.

For information about the Docker-based packaging system used by these workflows, see [Docker Packaging](#6.2). For details about the CMake build configuration that the workflows invoke, see [CMake Configuration](#5.1).

## Workflow Architecture Overview

The CI/CD system consists of eight main workflows that can be categorized into three types: native package building, Python package building, and code quality checks.

### Workflow Trigger Architecture

```mermaid
graph TB
    subgraph "Repository Events"
        Push[Push to master/dev-next]
        PR[Pull Request]
        Manual[workflow_dispatch]
        Call[workflow_call]
    end
    
    subgraph "Native Package Workflows"
        Linux[".github/workflows/linux.yml"]
        Windows[".github/workflows/windows.yml"] 
        OSX[".github/workflows/osx.yml"]
        Android[".github/workflows/android.yml"]
    end
    
    subgraph "Python Package Workflows"
        PyLinux[".github/workflows/python_linux.yml"]
        PyWindows[".github/workflows/python_windows.yml"]
        PyOSX[".github/workflows/python_osx.yml"]
    end
    
    subgraph "Quality Workflows"
        Format[".github/workflows/clang_format.yml"]
    end
    
    Push --> Linux
    Push --> Windows
    Push --> OSX
    Push --> Android
    PR --> Linux
    PR --> Windows
    PR --> OSX
    PR --> Format
    Manual --> Linux
    Manual --> Windows
    Manual --> OSX
    Manual --> Android
    Call --> PyLinux
    Call --> PyWindows
    Call --> PyOSX
    Push --> Format
```

Sources: [.github/workflows/linux.yml:4-9](), [.github/workflows/windows.yml:4-9](), [.github/workflows/osx.yml:4-9](), [.github/workflows/android.yml:4-8](), [.github/workflows/python_linux.yml:3-5](), [.github/workflows/python_windows.yml:3-5](), [.github/workflows/python_osx.yml:3-5](), [.github/workflows/clang_format.yml:3]()

## Platform and Architecture Matrix

The workflows provide comprehensive coverage across multiple platforms and architectures through matrix build strategies.

### Build Matrix Coverage

```mermaid
graph TB
    subgraph "Linux Builds"
        LinuxX64["linux.yml: X86_64"]
        LinuxX86["linux.yml: X86"]
        LinuxARM["linux.yml: ARM"]
        LinuxAARCH64["linux.yml: AARCH64"]
    end
    
    subgraph "Windows Builds"
        WinX64["windows.yml: X86_64"]
        WinX86["windows.yml: X86"]
    end
    
    subgraph "macOS Builds"
        OSXIntel["osx.yml: X86_64 (macos-13)"]
        OSXARM["osx.yml: AARCH64 (macos-14)"]
    end
    
    subgraph "Android Cross-Compilation"
        AndroidX64["android.yml: X86_64 (x86_64)"]
        AndroidX86["android.yml: X86 (x86)"]
        AndroidARM64["android.yml: AARCH64 (arm64-v8a)"]
        AndroidARM["android.yml: ARM (armeabi-v7a)"]
    end
    
    subgraph "Python Package Matrix"
        PyVersions["Python 3.8-3.13"]
        PyPlatforms["Linux X86/X64, Windows X86/X64, macOS Intel/ARM"]
    end
    
    PyVersions --> PyPlatforms
```

Sources: [.github/workflows/linux.yml:14-16](), [.github/workflows/windows.yml:14-20](), [.github/workflows/osx.yml:12-76](), [.github/workflows/android.yml:14-23](), [.github/workflows/python_linux.yml:10-13](), [.github/workflows/python_windows.yml:10-18](), [.github/workflows/python_osx.yml:10-65]()

## Native Package Workflows

### Linux Native Builds

The `linux.yml` workflow handles both x86/x64 and ARM/AArch64 architectures using Docker containers for consistent build environments.

**Job Structure:**
- `build`: Handles X86_64 and X86 architectures on `ubuntu-latest`
- `build_ARM_AARCH64`: Cross-compiles for AARCH64 and ARM architectures

**Key Features:**
- Docker-based builds using scripts in `docker/ci_linux/` and `docker/ci_linux_arm/`
- ccache caching for faster rebuilds
- Test execution with validation runner
- Artifact export as `.tar.gz` packages

Sources: [.github/workflows/linux.yml:11-122]()

### Windows Native Builds

The `windows.yml` workflow builds for both x86 and x64 architectures using Visual Studio toolchain.

**Build Configuration:**
- Uses `sccache` for compilation caching instead of ccache
- Matrix builds for X86_64 and X86 with corresponding Windows architectures
- CMake with Ninja generator for fast builds
- MSVC development environment setup via `ilammy/msvc-dev-cmd@v1`

Sources: [.github/workflows/windows.yml:11-82]()

### macOS Native Builds

The `osx.yml` workflow provides separate jobs for Intel and Apple Silicon architectures.

**Architecture Handling:**
- `build-x86`: Runs on `macos-13` for X86_64 builds with deployment target 10.14
- `build-aarch64`: Runs on `macos-14` for AArch64 native builds
- Uses Homebrew for system dependencies (`cmake`, `ninja`, `ccache`)
- Outputs `.pkg` installer packages

Sources: [.github/workflows/osx.yml:11-129]()

### Android Cross-Compilation

The `android.yml` workflow performs cross-compilation for all Android architectures using the Android NDK.

**NDK Configuration:**
- NDK version `r26c` with Android API level 23
- Maps QBDI architectures to Android ABIs:
  - X86_64 → x86_64
  - X86 → x86  
  - AARCH64 → arm64-v8a
  - ARM → armeabi-v7a
- Uses Android NDK CMake toolchain file for cross-compilation

Sources: [.github/workflows/android.yml:11-91]()

## Python Package Workflows

### PyQBDI Build Architecture

The Python package workflows create wheels for PyQBDI across multiple Python versions and platforms using a consistent structure.

```mermaid
graph TB
    subgraph "Python Workflow Structure"
        LinuxPy["python_linux.yml"]
        WindowsPy["python_windows.yml"]
        OSXPy["python_osx.yml"]
    end
    
    subgraph "Build Process"
        Setup["Python Setup (3.8-3.13)"]
        Deps["Install Dependencies"]
        Build["python -m build -w"]
        Export["Upload Artifacts"]
    end
    
    subgraph "Platform-Specific Tools"
        LinuxDocker["Docker + ccache"]
        WinSccache["sccache + MSVC"]
        OSXBrew["Homebrew + ccache"]
    end
    
    LinuxPy --> LinuxDocker
    WindowsPy --> WinSccache
    OSXPy --> OSXBrew
    
    LinuxDocker --> Setup
    WinSccache --> Setup
    OSXBrew --> Setup
    
    Setup --> Deps
    Deps --> Build
    Build --> Export
```

Sources: [.github/workflows/python_linux.yml:8-52](), [.github/workflows/python_windows.yml:8-81](), [.github/workflows/python_osx.yml:8-113]()

### Linux Python Builds

Uses Docker containers defined in `docker/ci_python_linux/` for reproducible builds across Python versions.

**Process Flow:**
1. Creates build image via `docker/ci_python_linux/img_build.sh`
2. Builds wheels via `docker/ci_python_linux/whl_build.sh`
3. Outputs wheels to `outwheel/` directory

Sources: [.github/workflows/python_linux.yml:39-46]()

### Windows Python Builds

Direct builds on Windows runners with `sccache` for compilation caching.

**Configuration:**
- Uses `actions/setup-python@v5` with architecture-specific Python installations
- MSVC development environment via `ilammy/msvc-dev-cmd@v1`
- Environment variables for platform detection (`QBDI_PLATFORM: 'windows'`)

Sources: [.github/workflows/python_windows.yml:60-71]()

### macOS Python Builds

Separate jobs for Intel and Apple Silicon with different deployment targets.

**Architecture-Specific Settings:**
- Intel (macos-13): `MACOSX_DEPLOYMENT_TARGET: '10.14'`, `_PYTHON_HOST_PLATFORM: "macosx-10.14-x86_64"`
- Apple Silicon (macos-14): `MACOSX_DEPLOYMENT_TARGET: '11.0'`, `_PYTHON_HOST_PLATFORM: "macosx-11.0-arm64"`

Sources: [.github/workflows/python_osx.yml:8-60](), [.github/workflows/python_osx.yml:61-113]()

## Caching Strategy

All workflows implement comprehensive caching to reduce build times and resource usage.

### Cache Types and Keys

```mermaid
graph TB
    subgraph "Cache Categories"
        CompCache["Compilation Cache"]
        DepCache["Dependencies Cache"]
        TestCache["Test Results Cache"]
    end
    
    subgraph "Compilation Cache"
        ccache["ccache (Linux/macOS)"]
        sccache["sccache (Windows)"]
    end
    
    subgraph "Dependency Cache"
        ThirdParty["third-party/ (LLVM, etc.)"]
        NDK["Android NDK"]
    end
    
    subgraph "Test Cache"
        TravisDB["tools/validation_runner/travis_db"]
    end
    
    CompCache --> ccache
    CompCache --> sccache
    DepCache --> ThirdParty
    DepCache --> NDK
    TestCache --> TravisDB
```

**Cache Key Patterns:**
- Compilation cache: `ccache-{platform}-{arch}-{config_hash}-{run_number}`
- Third-party dependencies: `QBDI-third-party-{cmake_files_hash}`
- Android NDK: `ndk-{version}-linux`

Sources: [.github/workflows/linux.yml:28-46](), [.github/workflows/windows.yml:30-39](), [.github/workflows/android.yml:45-57]()

## Code Quality Workflows

### Format Validation

The `clang_format.yml` workflow ensures code consistency across the codebase.

**Tools Used:**
- `clang-format-15` for C++ code formatting
- `cmakelang` for CMake file formatting
- Custom format checking script at `.github/format_check.sh`

**Trigger Conditions:**
- Runs on all pushes and pull requests
- Uses Ubuntu 22.04 with Python 3.12

Sources: [.github/workflows/clang_format.yml:1-25]()

## Artifact Distribution

The workflows produce various artifacts for different distribution channels.

### Artifact Naming Convention

```mermaid
graph TB
    subgraph "Native Packages"
        LinuxPkg["QBDI-*-linux-{ARCH}.tar.gz"]
        WinPkg["QBDI-*.exe/.msi"]
        OSXPkg["QBDI-*.pkg"]
        AndroidPkg["QBDI-*-android-{ARCH}.tar.gz"]
    end
    
    subgraph "Python Packages"
        PyWheels["PyQBDI-*.whl"]
        WheelNaming["Platform: linux/windows/osx + Architecture + Python Version"]
    end
    
    subgraph "Upload Artifacts"
        GHArtifacts["GitHub Actions Artifacts"]
        ArtifactNaming["package_{platform}_{arch} / PyQBDI_{platform}_{arch}_python_{version}"]
    end
    
    LinuxPkg --> GHArtifacts
    WinPkg --> GHArtifacts
    OSXPkg --> GHArtifacts
    AndroidPkg --> GHArtifacts
    PyWheels --> GHArtifacts
    WheelNaming --> PyWheels
    ArtifactNaming --> GHArtifacts
```

Sources: [.github/workflows/linux.yml:61-65](), [.github/workflows/windows.yml:74-78](), [.github/workflows/osx.yml:65-69](), [.github/workflows/android.yml:83-87](), [.github/workflows/python_linux.yml:47-51]()

---

# Page: Docker Packaging

# Docker Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/release.sh](docker/release.sh)
- [docker/ubuntu_debian/Dockerfile](docker/ubuntu_debian/Dockerfile)
- [docker/ubuntu_debian/build.sh](docker/ubuntu_debian/build.sh)
- [docker/ubuntu_debian_devel/Dockerfile](docker/ubuntu_debian_devel/Dockerfile)
- [package/launch_docker_packager.sh](package/launch_docker_packager.sh)

</details>



This document covers QBDI's Docker-based packaging system that creates distribution-specific packages for multiple Linux distributions and CPU architectures. The system uses Docker containers to provide reproducible build environments and generate native packages (.deb, .tar.gz, .pkg.tar.zst) that can be distributed to end users.

For information about the broader CI/CD system that orchestrates these Docker builds, see [GitHub Actions Workflows](#6.1). For details about the CMake build configuration used within the Docker containers, see [CMake Configuration](#5.1).

## Docker Packaging Architecture

The Docker packaging system consists of several components that work together to create packages across different distributions and architectures:

```mermaid
graph TB
    subgraph "Entry Points"
        LaunchScript["launch_docker_packager.sh<br/>Main packaging orchestrator"]
        ReleaseScript["docker/release.sh<br/>Docker Hub release manager"]
    end
    
    subgraph "Build Scripts"
        UbuntuBuild["docker/ubuntu_debian/build.sh<br/>Ubuntu/Debian image builder"]
        CommonScript["docker/common.sh<br/>Shared configuration"]
    end
    
    subgraph "Docker Images"
        ProdDockerfile["docker/ubuntu_debian/Dockerfile<br/>Production image"]
        DevDockerfile["docker/ubuntu_debian_devel/Dockerfile<br/>Development image"]
        ArchDockerfile["docker/archlinux/Dockerfile.*<br/>Arch Linux images"]
    end
    
    subgraph "Generated Artifacts"
        DebPackages["*.deb packages<br/>Debian/Ubuntu packages"]
        TarPackages["*.tar.gz packages<br/>Generic Linux packages"]
        ArchPackages["*.pkg.tar.zst packages<br/>Arch Linux packages"]
        DockerImages["qbdi/qbdi:*<br/>Docker Hub images"]
    end
    
    LaunchScript --> UbuntuBuild
    LaunchScript --> CommonScript
    ReleaseScript --> UbuntuBuild
    
    UbuntuBuild --> ProdDockerfile
    UbuntuBuild --> DevDockerfile
    LaunchScript --> ArchDockerfile
    
    ProdDockerfile --> DebPackages
    ProdDockerfile --> TarPackages
    ArchDockerfile --> ArchPackages
    ReleaseScript --> DockerImages
    
    CommonScript --> ProdDockerfile
    CommonScript --> DevDockerfile
    CommonScript --> ArchDockerfile
```

Sources: [package/launch_docker_packager.sh:1-115](), [docker/release.sh:1-107](), [docker/ubuntu_debian/build.sh:1-54]()

## Package Generation Process

The main packaging workflow is orchestrated by the `launch_docker_packager.sh` script, which builds packages for multiple distributions and architectures:

```mermaid
graph TB
    subgraph "Initialization"
        PrepArchive["prepare_archive()<br/>Create source archive"]
        SetupEnv["Setup environment<br/>QBDI_VERSION, paths"]
    end
    
    subgraph "Ubuntu/Debian Builds"
        DebianBuild["build_ubuntu_debian()<br/>Debian 12 builds"]
        UbuntuLTSBuild["build_ubuntu_debian()<br/>Ubuntu LTS builds"]  
        UbuntuLatestBuild["build_ubuntu_debian()<br/>Ubuntu latest builds"]
    end
    
    subgraph "Arch Linux Builds"
        ArchBuild["build_archlinux()<br/>Arch Linux builds"]
    end
    
    subgraph "Docker Operations"
        DockerBuild["docker build<br/>Create build container"]
        DockerRun["docker run cpack<br/>Generate packages"]
        DockerCp["docker cp<br/>Extract packages"]
        DockerCleanup["docker rm<br/>Cleanup containers"]
    end
    
    subgraph "Output"
        PackageDir["package-${QBDI_VERSION}/<br/>Collected packages"]
        DeleteArchive["delete_archive()<br/>Cleanup"]
    end
    
    PrepArchive --> SetupEnv
    SetupEnv --> DebianBuild
    SetupEnv --> UbuntuLTSBuild
    SetupEnv --> UbuntuLatestBuild
    SetupEnv --> ArchBuild
    
    DebianBuild --> DockerBuild
    UbuntuLTSBuild --> DockerBuild
    UbuntuLatestBuild --> DockerBuild
    ArchBuild --> DockerBuild
    
    DockerBuild --> DockerRun
    DockerRun --> DockerCp
    DockerCp --> DockerCleanup
    DockerCleanup --> PackageDir
    
    PackageDir --> DeleteArchive
```

The process follows these steps:

1. **Archive Preparation**: The `prepare_archive` function creates a source archive from the Git repository
2. **Multi-Distribution Builds**: For each supported distribution and architecture combination, the script:
   - Builds a Docker image with the appropriate base image and build tools
   - Runs CMake configuration with distribution-specific settings
   - Compiles QBDI using Ninja build system
   - Executes tests to validate the build
   - Generates packages using CPack
3. **Package Extraction**: Packages are copied from containers to the host filesystem
4. **Cleanup**: Temporary containers and archives are removed

Sources: [package/launch_docker_packager.sh:74-114](), [package/launch_docker_packager.sh:14-54](), [package/launch_docker_packager.sh:56-72]()

## Docker Image Types

QBDI provides two types of Docker images with different purposes:

### Production Images

The production Dockerfile uses multi-stage builds to create minimal runtime images:

```mermaid
graph TB
    subgraph "Build Stage"
        BaseImage["$DOCKER_IMG base image<br/>(ubuntu/debian)"]
        BuildTools["Build dependencies<br/>cmake, ninja, g++"]
        SourceCode["qbdi.tar.gz<br/>Source archive"]
        CMakeBuild["CMake configuration<br/>Release build"]
        NinjaBuild["ninja build<br/>Compilation"]
        QBDITest["./test/QBDITest<br/>Test execution"]
        CPackDeb["cpack -G DEB<br/>Package generation"]
    end
    
    subgraph "Runtime Stage"
        RuntimeBase["$DOCKER_IMG base image<br/>(clean runtime)"]
        DebPackage["QBDI-*.deb<br/>From build stage"]
        AptInstall["apt-get install<br/>Package installation"]
        FinalImage["qbdi/qbdi:*<br/>Deployable image"]
    end
    
    BaseImage --> BuildTools
    BuildTools --> SourceCode
    SourceCode --> CMakeBuild
    CMakeBuild --> NinjaBuild
    NinjaBuild --> QBDITest
    QBDITest --> CPackDeb
    
    CPackDeb --> DebPackage
    RuntimeBase --> AptInstall
    DebPackage --> AptInstall
    AptInstall --> FinalImage
```

The production images [docker/ubuntu_debian/Dockerfile:74-84]() use a two-stage build where the first stage builds and packages QBDI, and the second stage installs only the generated package into a clean runtime environment.

### Development Images

Development images [docker/ubuntu_debian_devel/Dockerfile:1-90]() include additional tools for debugging and development:

- **Additional packages**: `sudo`, `imagemagick`, `zip`, `less`, `file`, `xxd`
- **User privileges**: Development user added to sudoers group
- **Build configuration**: Includes examples, Python tools, and validator
- **Interactive shell**: Configured for development workflows

Sources: [docker/ubuntu_debian/Dockerfile:1-85](), [docker/ubuntu_debian_devel/Dockerfile:1-90](), [docker/ubuntu_debian/Dockerfile:3-4]()

## Multi-Architecture Support

The Docker packaging system supports multiple CPU architectures through Docker's multi-platform capabilities:

```mermaid
graph TB
    subgraph "Architecture Configuration"
        X86Config["X86 Configuration<br/>DOCKER_IMG=i386/*<br/>DOCKER_PLATFORM=linux/386"]
        ARMConfig["ARM Configuration<br/>DOCKER_IMG=arm32v7/*<br/>DOCKER_PLATFORM=linux/arm/v7"] 
        AArch64Config["AARCH64 Configuration<br/>DOCKER_IMG=arm64v8/*<br/>DOCKER_PLATFORM=linux/arm64/v8"]
        X86_64Config["X86_64 Configuration<br/>DOCKER_IMG=*<br/>DOCKER_PLATFORM=linux/amd64"]
    end
    
    subgraph "Build Process"
        ArchDetection["Architecture Detection<br/>$TARGET_ARCH parameter"]
        DockerBuild["docker build --platform<br/>Multi-arch build"]
        CMakeCross["CMAKE configuration<br/>QBDI_ARCH=$TARGET"]
    end
    
    subgraph "Package Output"
        X86Packages["QBDI-*-X86.deb<br/>32-bit packages"]
        ARMPackages["QBDI-*-ARM.deb<br/>ARM v7 packages"]
        AArch64Packages["QBDI-*-AARCH64.deb<br/>ARM64 packages"]
        X86_64Packages["QBDI-*-X86_64.deb<br/>64-bit packages"]
    end
    
    ArchDetection --> X86Config
    ArchDetection --> ARMConfig
    ArchDetection --> AArch64Config
    ArchDetection --> X86_64Config
    
    X86Config --> DockerBuild
    ARMConfig --> DockerBuild
    AArch64Config --> DockerBuild
    X86_64Config --> DockerBuild
    
    DockerBuild --> CMakeCross
    
    CMakeCross --> X86Packages
    CMakeCross --> ARMPackages
    CMakeCross --> AArch64Packages
    CMakeCross --> X86_64Packages
```

The architecture selection is handled through:

1. **Base Image Selection**: Different Docker base images for each architecture [package/launch_docker_packager.sh:26-37]()
2. **Platform Specification**: Docker `--platform` flag ensures correct emulation [package/launch_docker_packager.sh:42]()
3. **CMake Configuration**: `QBDI_ARCH` parameter configures the build for target architecture [docker/ubuntu_debian/Dockerfile:60-64]()
4. **Selective Building**: Optional `TARGET_ARCH` parameter allows building specific architectures only [package/launch_docker_packager.sh:22-24]()

Sources: [package/launch_docker_packager.sh:26-37](), [docker/ubuntu_debian/build.sh:21-33](), [package/launch_docker_packager.sh:41-47]()

## Distribution Support

QBDI's Docker packaging supports multiple Linux distributions with distribution-specific build configurations:

| Distribution | Versions | Package Format | Dockerfile Location |
|-------------|----------|----------------|-------------------|
| **Debian** | 12 (bookworm) | `.deb` | [docker/ubuntu_debian/Dockerfile]() |
| **Ubuntu** | LTS + Latest | `.deb` | [docker/ubuntu_debian/Dockerfile]() |
| **Arch Linux** | Rolling | `.pkg.tar.zst` | [docker/archlinux/Dockerfile.*]() |

### Ubuntu/Debian Build Process

The `build_ubuntu_debian` function [package/launch_docker_packager.sh:14-54]() handles builds for Debian and Ubuntu:

1. **Version Selection**: Uses `DEBIAN_TARGET` and `UBUNTU_LTS_TARGET` variables from `common.sh`
2. **Package Generation**: Creates both `.deb` and `.tar.gz` formats using CPack
3. **Multi-Architecture**: Supports all four target architectures (X86, X86_64, ARM, AARCH64)
4. **Naming Convention**: Packages include OS, version, and architecture in filename

### Arch Linux Build Process

The `build_archlinux` function [package/launch_docker_packager.sh:56-72]() creates Arch Linux packages:

1. **Architecture-Specific Dockerfiles**: Separate Dockerfile for each architecture
2. **Package Format**: Generates `.pkg.tar.zst` files using Arch packaging tools
3. **Naming Convention**: Follows Arch Linux package naming with version and date

### Docker Hub Release Process

The `docker/release.sh` script manages Docker Hub image releases:

1. **Image Tagging**: Creates multiple tags per image (latest, versioned, architecture-specific)
2. **Multi-Platform Push**: Handles pushing images for all supported architectures
3. **Hash Generation**: Creates hash file for image verification
4. **Automated Workflow**: Integrates with CI/CD for automated releases

Sources: [package/launch_docker_packager.sh:76-105](), [package/launch_docker_packager.sh:106-111](), [docker/release.sh:33-44](), [docker/release.sh:78-93]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.readthedocs.condaenv.yml](.readthedocs.condaenv.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [cmake/config/config-android-armv7.sh](cmake/config/config-android-armv7.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/rtd_pyqbdi_artifact/setup.py](docs/rtd_pyqbdi_artifact/setup.py)
- [docs/source/conf.py](docs/source/conf.py)

</details>



## Purpose and Scope

The QBDI Documentation System is an automated documentation generation and deployment pipeline that produces comprehensive API documentation for all QBDI components. The system integrates multiple documentation tools to generate unified documentation from C++, C, Python, and JavaScript sources, and automatically deploys it to Read the Docs.

For information about build system configuration, see [Build System](#5). For CI/CD workflows that trigger documentation builds, see [GitHub Actions Workflows](#6.1).

## Architecture Overview

The documentation system combines several tools and services to create a unified documentation experience:

```mermaid
graph TB
    subgraph "Source Code"
        CppSrc["C++ Sources"]
        CSrc["C Sources"] 
        PySrc["Python Sources"]
        JSSrc["JavaScript Sources"]
        RstSrc["RST Documentation"]
    end
    
    subgraph "Documentation Tools"
        Doxygen["Doxygen<br/>C/C++ API Extraction"]
        Sphinx["Sphinx<br/>Documentation Generator"]
        Breathe["Breathe<br/>Doxygen-Sphinx Bridge"]
        SphinxJS["sphinx-js<br/>JavaScript API Docs"]
        JSDoc["JSDoc<br/>JS Documentation"]
    end
    
    subgraph "GitHub Actions"
        PyWorkflow["PyQBDI package<br/>Workflow"]
        RTDTrigger["RTD Trigger<br/>Step"]
        Artifacts["PyQBDI Artifacts<br/>Wheels"]
    end
    
    subgraph "Read the Docs"
        RTDSetup["RTD PyQBDI Artifact<br/>Installation"]
        RTDBuild["RTD Build Process"]
        RTDDeploy["Documentation Deployment"]
    end
    
    CppSrc --> Doxygen
    CSrc --> Doxygen
    JSSrc --> JSDoc
    JSDoc --> SphinxJS
    
    Doxygen --> Breathe
    Breathe --> Sphinx
    SphinxJS --> Sphinx
    RstSrc --> Sphinx
    PySrc --> Sphinx
    
    PyWorkflow --> Artifacts
    PyWorkflow --> RTDTrigger
    RTDTrigger --> RTDBuild
    Artifacts --> RTDSetup
    RTDSetup --> RTDBuild
    
    Sphinx --> RTDBuild
    RTDBuild --> RTDDeploy
```

Sources: [.readthedocs.yml:1-28](), [docs/source/conf.py:99-367](), [.github/workflows/python.yml:23-34]()

## Sphinx Configuration System

The core documentation generator is configured through `conf.py`, which handles version extraction, multi-tool integration, and platform-specific builds:

```mermaid
graph TB
    subgraph "Version Management"
        CMakeConfig["QBDIConfig.cmake<br/>Version Definitions"]
        VersionExtract["extract_version()<br/>Function"]
        VersionVars["VERSION_MAJOR<br/>VERSION_MINOR<br/>VERSION_PATCH<br/>VERSION_DEV"]
    end
    
    subgraph "Sphinx Extensions"
        Breathe["breathe<br/>Doxygen Integration"]
        Autodoc["sphinx.ext.autodoc<br/>Python API Docs"]
        SphinxJS["sphinx_js<br/>JS API Docs"]
    end
    
    subgraph "Build Environment Detection"
        RTDCheck["read_the_docs_build<br/>Environment Check"]
        DoxygenDirs["doxygen_dirs<br/>Path Configuration"]
        SubprocessCalls["Doxygen Build<br/>Commands"]
    end
    
    subgraph "Breathe Projects"
        QBDICPP["QBDI_CPP<br/>doxygen_cpp/xml"]
        QBDIC["QBDI_C<br/>doxygen_c/xml"] 
        QBDIPreload["QBDIPRELOAD<br/>doxygen_qbdipreload/xml"]
    end
    
    CMakeConfig --> VersionExtract
    VersionExtract --> VersionVars
    
    RTDCheck --> DoxygenDirs
    RTDCheck --> SubprocessCalls
    
    Breathe --> QBDICPP
    Breathe --> QBDIC
    Breathe --> QBDIPreload
```

Sources: [docs/source/conf.py:21-82](), [docs/source/conf.py:356-367]()

## PyQBDI Artifact Integration

The documentation system includes a sophisticated artifact retrieval system that downloads PyQBDI wheels from GitHub Actions to enable Python API documentation:

```mermaid
graph TB
    subgraph "GitHub API Integration"
        GitHubAPI["GitHub API<br/>base_url"]
        WorkflowID["get_workflow_id()<br/>PyQBDI package"]
        RunSearch["get_last_workflow_run()<br/>Artifact Search"]
        ArtifactGet["get_artifact()<br/>Download Logic"]
    end
    
    subgraph "Build Context Detection"
        GitRepo["Repository<br/>pygit2.Repository"]
        BranchDetect["current_branch<br/>READTHEDOCS_VERSION"]
        CommitHash["current_hash<br/>git.head.target"]
        ArchDetect["Architecture Detection<br/>platform.machine()"]
    end
    
    subgraph "Artifact Processing"
        WheelDownload["download_wheel()<br/>ZIP Processing"]
        WheelInstall["install_wheel()<br/>pip install"]
        InstallCheck["check_installation()<br/>Import Test"]
    end
    
    subgraph "Search Strategy"
        CommitMatch["Exact Commit Match"]
        BranchMatch["Branch Match"]
        DevNextFallback["dev-next Fallback"]
    end
    
    GitHubAPI --> WorkflowID
    WorkflowID --> RunSearch
    RunSearch --> ArtifactGet
    
    GitRepo --> BranchDetect
    GitRepo --> CommitHash
    BranchDetect --> RunSearch
    CommitHash --> RunSearch
    ArchDetect --> RunSearch
    
    RunSearch --> CommitMatch
    CommitMatch --> BranchMatch
    BranchMatch --> DevNextFallback
    
    ArtifactGet --> WheelDownload
    WheelDownload --> WheelInstall
    WheelInstall --> InstallCheck
```

Sources: [docs/rtd_pyqbdi_artifact/setup.py:42-211]()

## Read the Docs Configuration

The RTD build environment is configured through YAML files that specify the build tools, dependencies, and Python environment:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `.readthedocs.yml` | Main RTD config | Ubuntu 24.04, Python miniconda3-4.7, Node.js 20 |
| `.readthedocs.condaenv.yml` | Conda environment | Python 3.11, Doxygen 1.9.8, Sphinx dependencies |
| `docs/requirements.txt` | Pip dependencies | Sphinx 5.3.0, breathe 4.35.0, sphinx-js 3.2.1 |

The build process follows these steps:
1. **Environment Setup**: Install conda environment with Doxygen and Python dependencies
2. **Node.js Tools**: Install JSDoc globally for JavaScript documentation
3. **PyQBDI Installation**: Run `docs/rtd_pyqbdi_artifact/setup.py` to download artifacts
4. **Documentation Build**: Execute Sphinx with configured extensions
5. **Format Generation**: Produce HTML and PDF outputs

Sources: [.readthedocs.yml:1-28](), [.readthedocs.condaenv.yml:1-19](), [docs/requirements.txt:1-10]()

## Automated Build Triggers

Documentation builds are automatically triggered through GitHub Actions integration:

```mermaid
graph TB
    subgraph "GitHub Events"
        PushEvent["Push to master/dev-next"]
        TagEvent["Tag creation (v*)"]
        ManualTrigger["workflow_dispatch"]
    end
    
    subgraph "PyQBDI Workflow"
        LinuxBuild["build_pyqbdi_linux"]
        OSXBuild["build_pyqbdi_osx"] 
        WindowsBuild["build_pyqbdi_windows"]
        RTDTrigger["trigger-rtd<br/>Job"]
    end
    
    subgraph "RTD Integration"
        WebhookCall["RTD Webhook<br/>API Call"]
        RTDBuild["Read the Docs<br/>Build Process"]
        DocDeployment["Documentation<br/>Deployment"]
    end
    
    PushEvent --> LinuxBuild
    TagEvent --> LinuxBuild
    ManualTrigger --> LinuxBuild
    
    LinuxBuild --> RTDTrigger
    OSXBuild --> RTDTrigger
    WindowsBuild --> RTDTrigger
    
    RTDTrigger --> WebhookCall
    WebhookCall --> RTDBuild
    RTDBuild --> DocDeployment
```

The trigger mechanism uses a webhook to notify Read the Docs when new PyQBDI packages are available, ensuring documentation stays synchronized with code changes.

Sources: [.github/workflows/python.yml:23-34]()

## Doxygen Integration

The system generates API documentation from C/C++ sources using multiple Doxygen configurations:

| Project | Configuration File | XML Output Directory | Coverage |
|---------|-------------------|---------------------|----------|
| `QBDI_CPP` | `qbdi_cpp.doxygen` | `doxygen_cpp/xml` | C++ API classes and functions |
| `QBDI_C` | `qbdi_c.doxygen` | `doxygen_c/xml` | C API wrapper functions |
| `QBDIPRELOAD` | `qbdipreload.doxygen` | `doxygen_qbdipreload/xml` | Preload library interface |

During RTD builds, the configuration files are dynamically generated by substituting CMake variables with sed commands, then Doxygen processes the sources to generate XML that Breathe integrates into Sphinx.

Sources: [docs/source/conf.py:56-83](), [docs/source/conf.py:356-362]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [cmake/QBDIOptions.cmake](cmake/QBDIOptions.cmake)
- [examples/pyqbdi/trace_preload.py](examples/pyqbdi/trace_preload.py)
- [package/CMakeLists.txt](package/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This page provides a comprehensive guide for contributors to the QBDI project, covering build system configuration, development workflows, testing procedures, and packaging processes. It focuses on the technical aspects of setting up a development environment and understanding the build infrastructure.

For information about the overall build system architecture, see [Build System](#5). For details about specific tools and utilities, see [Tools and Utilities](#4). For CI/CD pipeline information, see [CI/CD and Packaging](#6).

## Development Environment Setup

QBDI uses CMake as its primary build system with extensive configuration options to support development across multiple platforms and architectures. Contributors need to understand the build option system defined in the CMake configuration files.

### Build Configuration Options

The build system provides numerous configuration options through CMake variables defined in [cmake/QBDIOptions.cmake:1-151](). These options control which components are built and how they are configured:

#### Core Library Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_STATIC_LIBRARY` | ON | Build the static library |
| `QBDI_SHARED_LIBRARY` | ON | Build the shared library |
| `QBDI_CCACHE` | ON | Enable CCACHE or SCCACHE |
| `QBDI_ASAN` | OFF | Enable AddressSanitizer for debugging |
| `QBDI_LOG_DEBUG` | OFF | Enable Debug log level |

#### Development and Testing Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_TEST` | ON | Compile tests |
| `QBDI_BENCHMARK` | OFF | Compile benchmark |
| `QBDI_EXAMPLES` | OFF | Compile examples |

#### Tools and Bindings Options

| Option | Default | Purpose |
|--------|---------|---------|
| `QBDI_TOOLS_QBDIPRELOAD` | ON | Compile QBDIPreload |
| `QBDI_TOOLS_VALIDATOR` | OFF | Compile the validator |
| `QBDI_TOOLS_PYQBDI` | ON | Compile Python binding |
| `QBDI_TOOLS_FRIDAQBDI` | ON | Install frida-qbdi |

Sources: [cmake/QBDIOptions.cmake:1-151]()

### Build System Dependencies

The CMake configuration enforces several dependency relationships between build options as defined in [cmake/QBDIOptions.cmake:86-115]():

```mermaid
graph TB
    StaticLib["QBDI_STATIC_LIBRARY"]
    SharedLib["QBDI_SHARED_LIBRARY"]
    Test["QBDI_TEST"]
    Benchmark["QBDI_BENCHMARK"]
    PyQBDI["QBDI_TOOLS_PYQBDI"]
    QBDIPreload["QBDI_TOOLS_QBDIPRELOAD"]
    Validator["QBDI_TOOLS_VALIDATOR"]
    Examples["QBDI_EXAMPLES"]
    
    StaticLib --> Test
    StaticLib --> Benchmark
    StaticLib --> PyQBDI
    StaticLib --> QBDIPreload
    StaticLib --> Validator
    SharedLib --> Examples
    QBDIPreload --> Validator
    
    StaticLib -.->|"FATAL_ERROR if missing"| Test
    StaticLib -.->|"FATAL_ERROR if missing"| Benchmark
    StaticLib -.->|"FATAL_ERROR if missing"| PyQBDI
    StaticLib -.->|"FATAL_ERROR if missing"| QBDIPreload
    StaticLib -.->|"FATAL_ERROR if missing"| Validator
    SharedLib -.->|"FATAL_ERROR if missing"| Examples
    QBDIPreload -.->|"FATAL_ERROR if missing"| Validator
```

**Build System Dependencies and Requirements**

Sources: [cmake/QBDIOptions.cmake:86-115]()

## Development Workflow

### Setting Up the Build Environment

Contributors should configure their build environment using the CMake options system. The recommended development configuration includes:

```bash
cmake -DQBDI_TEST=ON \
      -DQBDI_EXAMPLES=ON \
      -DQBDI_LOG_DEBUG=ON \
      -DQBDI_CCACHE=ON \
      -DCMAKE_BUILD_TYPE=Debug \
      <source_directory>
```

### Tool Development Workflow

The tools subsystem includes several components that contributors may need to work with, as defined in [tools/CMakeLists.txt:1-21]():

```mermaid
graph TB
    subgraph "Core Tools"
        QBDIPreload["QBDIPreload"]
        Validator["validator"]
        WinPreloader["QBDIWinPreloader"]
    end
    
    subgraph "Language Bindings"
        PyQBDI["pyqbdi"]
    end
    
    subgraph "Build Conditions"
        PreloadFlag["QBDI_TOOLS_QBDIPRELOAD=ON"]
        ValidatorFlag["QBDI_TOOLS_VALIDATOR=ON"]
        PyFlag["QBDI_TOOLS_PYQBDI=ON"]
        WindowsPlatform["QBDI_PLATFORM_WINDOWS"]
    end
    
    PreloadFlag --> QBDIPreload
    ValidatorFlag --> Validator
    WindowsPlatform --> WinPreloader
    PyFlag --> PyQBDI
    
    QBDIPreload --> Validator
    QBDIPreload --> WinPreloader
```

**Tools Build Configuration Flow**

Sources: [tools/CMakeLists.txt:1-21]()

### Testing and Validation

The build system includes comprehensive testing capabilities through the `QBDI_TEST` option. Contributors working on core functionality should ensure tests pass. The validator tool, enabled with `QBDI_TOOLS_VALIDATOR`, provides execution comparison between instrumented and native code.

For Python development, contributors can reference examples like [examples/pyqbdi/trace_preload.py:1-15]() which demonstrates the PyQBDI preload functionality with callback registration.

## Packaging and Distribution

### Package Components

The packaging system defines several components for distribution as specified in [package/CMakeLists.txt:23-30]():

- `QBDI`: Core library and headers
- `QBDITemplate`: Template files 
- `QBDIFridaTemplate`: Frida integration templates

### Python Package Development

Python contributors should be aware of the manifest configuration in [MANIFEST.in:1-20]() which defines what gets included in Python packages:

- CMake files and build system
- Tools including `pyqbdi` and `QBDIPreload`
- Source code and headers
- Documentation files

### Platform-Specific Packaging

The packaging system supports multiple output formats based on the target platform:

| Platform | Generator | Package Format |
|----------|-----------|----------------|
| Windows x86_64 | NSIS64 | .exe installer |
| Windows x86 | NSIS | .exe installer |
| macOS | productbuild | .pkg |
| Linux/Other | TGZ | .tar.gz |

Sources: [package/CMakeLists.txt:10-21]()

## Architecture-Specific Considerations

### AVX Support Configuration

For x86/x86_64 development, contributors should be aware of the AVX configuration option `QBDI_DISABLE_AVX` which allows forcing AVX disable if dynamic detection is problematic [cmake/QBDIOptions.cmake:10-17]().

### Platform Limitations

Certain tools have platform restrictions:
- `QBDI_TOOLS_VALIDATOR` is disabled on Windows [cmake/QBDIOptions.cmake:60-66]()
- `QBDI_TOOLS_QBDIPRELOAD` and `QBDI_TOOLS_VALIDATOR` are disabled on iOS and Android [cmake/QBDIOptions.cmake:56-70]()
- `QBDI_TOOLS_PYQBDI` is only available on 64-bit Windows, Linux, and macOS [cmake/QBDIOptions.cmake:72-80]()

## Debug and Development Features

### Logging Configuration

Debug logging is automatically enabled when `CMAKE_BUILD_TYPE=Debug` [cmake/QBDIOptions.cmake:126-133](). Contributors can also manually enable it with `QBDI_LOG_DEBUG=ON`.

### AddressSanitizer Support

The build system provides AddressSanitizer support through `QBDI_ASAN=ON` for memory debugging, though this may significantly slow down execution [cmake/QBDIOptions.cmake:19-21]().

Sources: [cmake/QBDIOptions.cmake:19-24](), [cmake/QBDIOptions.cmake:126-133]()