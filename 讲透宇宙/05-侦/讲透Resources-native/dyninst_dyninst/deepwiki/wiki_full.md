# Page: Dyninst Overview

# Dyninst Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindLibIberty.cmake](cmake/Modules/FindLibIberty.cmake)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/src/symbolDemangle.c](common/src/symbolDemangle.c)
- [dwarf/CMakeLists.txt](dwarf/CMakeLists.txt)
- [dynC_API/CMakeLists.txt](dynC_API/CMakeLists.txt)
- [dyninstAPI/CMakeLists.txt](dyninstAPI/CMakeLists.txt)
- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)
- [dyninstAPI_RT/CMakeLists.txt](dyninstAPI_RT/CMakeLists.txt)
- [elf/CMakeLists.txt](elf/CMakeLists.txt)
- [instructionAPI/CMakeLists.txt](instructionAPI/CMakeLists.txt)
- [parseAPI/CMakeLists.txt](parseAPI/CMakeLists.txt)
- [patchAPI/CMakeLists.txt](patchAPI/CMakeLists.txt)
- [proccontrol/CMakeLists.txt](proccontrol/CMakeLists.txt)
- [stackwalk/CMakeLists.txt](stackwalk/CMakeLists.txt)
- [symlite/CMakeLists.txt](symlite/CMakeLists.txt)
- [symtabAPI/CMakeLists.txt](symtabAPI/CMakeLists.txt)

</details>



Dyninst is a comprehensive binary instrumentation system that enables the analysis, modification, and instrumentation of compiled executable code and running processes. This page provides a high-level overview of the Dyninst system architecture, core concepts, and key components. For detailed information about using the API, see [API Usage](#7), and for specifics about individual components, refer to [Component Architecture](#1.1).

## Purpose and Capabilities

Dyninst provides a suite of libraries for:

1. **Binary Code Analysis**: Parsing compiled code to generate control flow graphs, identify functions, and analyze instructions
2. **Dynamic Instrumentation**: Modifying running processes by inserting code snippets at specific points
3. **Binary Rewriting**: Statically modifying executable files
4. **Symbol Table Access**: Reading and manipulating debug information and symbols
5. **Process Control**: Creating, attaching to, and manipulating processes

The framework supports multiple platforms and architectures, including x86, x86_64, ARM/AArch64, PowerPC, and AMDGPU.

Sources: [CMakeLists.txt:12-26](), [common/CMakeLists.txt:8-53](), [dyninstAPI/src/BPatch.C:96-182]()

## System Architecture

```mermaid
graph TD
    subgraph "Core Libraries"
        common["common - Core Utilities"]
        instAPI["instructionAPI - Instruction Decoding"]
        symtab["symtabAPI - Symbol Table Access"]
        parse["parseAPI - Binary Code Parsing"]
        pcontrol["proccontrol - Process Control"]
        stack["stackwalk - Stack Analysis"]
        patch["patchAPI - Binary Patching"]
        dynapi["dyninstAPI - Binary Instrumentation"]
        dynrt["dyninstAPI_RT - Runtime Support"]
    end

    common --> instAPI
    common --> symtab
    common --> pcontrol
    common --> stack
    common --> parse
    
    instAPI --> parse
    instAPI --> stack
    instAPI --> patch
    
    symtab --> dynapi
    
    pcontrol --> dynapi
    pcontrol --> stack
    
    parse --> patch
    parse --> dynapi
    
    stack --> dynapi
    
    patch --> dynapi
    
    dynapi -.-> dynrt
```

The Dyninst system is organized as a set of interdependent libraries, each providing specific functionality for binary analysis and instrumentation. The libraries are designed to be layered, with higher-level components building on lower-level ones.

Sources: [CMakeLists.txt:52-66](), [dyninstAPI/CMakeLists.txt:1-9](), [symtabAPI/CMakeLists.txt:1-7](), [parseAPI/CMakeLists.txt:1-28](), [instructionAPI/CMakeLists.txt:1-5]()

## Key Abstractions and Classes

Dyninst provides a set of core abstractions that represent different aspects of binaries and processes:

```mermaid
classDiagram
    class BPatch {
        +createProcess()
        +attachProcess()
        +registerErrorCallback()
        +registerCallback()
    }
    
    class BPatch_addressSpace {
        +findFunction()
        +getImage()
        +insertSnippet()
        +deleteSnippet()
    }
    
    class BPatch_process {
        +continueExecution()
        +stopExecution()
        +getPid()
        +oneTimeCode()
    }
    
    class BPatch_binaryEdit {
        +writeFile()
        +openFile()
    }
    
    class BPatch_image {
        +findFunction()
        +getModules()
        +getProcedures()
        +getVariables()
    }
    
    class BPatch_module {
        +findFunction()
        +getSourceLines()
        +getProcedures()
        +getVariables()
    }
    
    class BPatch_function {
        +findPoint()
        +getModule()
        +getName()
        +getBasicBlocks()
    }
    
    class BPatch_point {
        +getFunction()
        +getAddress()
        +getPointType()
        +getCurrentSnippets()
    }
    
    BPatch --> BPatch_addressSpace
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    BPatch_addressSpace --> BPatch_image
    BPatch_image --> BPatch_module
    BPatch_module --> BPatch_function
    BPatch_function --> BPatch_point
```

### Core Classes:

1. **BPatch**: The top-level class that manages all instrumentation activities
2. **BPatch_addressSpace**: Abstract base class for address spaces that can be instrumented
3. **BPatch_process**: Represents a running process being instrumented
4. **BPatch_binaryEdit**: Represents a binary file being rewritten
5. **BPatch_image**: Represents the executable image being analyzed
6. **BPatch_module**: Represents a binary module (e.g., a library) within the executable
7. **BPatch_function**: Represents a function in the binary
8. **BPatch_point**: Represents a location where instrumentation can be inserted

Sources: [dyninstAPI/h/BPatch.h:100-456](), [dyninstAPI/src/BPatch.C:96-182](), [dyninstAPI/h/BPatch_process.h:30-200](), [dyninstAPI/src/BPatch_process.C:109-233](), [dyninstAPI/h/BPatch_function.h:75-130](), [dyninstAPI/src/BPatch_function.C:83-101](), [dyninstAPI/h/BPatch_point.h:1-100](), [dyninstAPI/src/BPatch_point.C:69-124]()

## Operational Modes

Dyninst operates in two primary modes:

```mermaid
graph LR
    subgraph "Dyninst Operational Modes"
        dynamic["Dynamic Instrumentation"]
        static["Static Binary Rewriting"]
    end
    
    subgraph "Dynamic Instrumentation"
        attach["Process Attachment<br>(BPatch_process)"]
        create["Process Creation<br>(BPatch_process)"]
    end
    
    subgraph "Static Binary Rewriting"
        binary["Binary Editing<br>(BPatch_binaryEdit)"]
    end
    
    dynamic --> attach
    dynamic --> create
    static --> binary
```

### Dynamic Instrumentation

Dynamic instrumentation allows code modification of a running process. A `BPatch_process` object represents the target process, which can be either:

1. **Created** by Dyninst, which launches a new process and places it in a stopped state
2. **Attached** to an existing process, stopping it for instrumentation

```cpp
// Example flow for creating a process
BPatch bpatch;
BPatch_process *proc = bpatch.createProcess("./program", argv);
// ... instrument the process ...
proc->continueExecution();
```

Sources: [dyninstAPI/src/BPatch_process.C:109-233](), [dyninstAPI/src/BPatch_process.C:245-297](), [dyninstAPI/src/BPatch_process.C:417-443]()

### Static Binary Rewriting

Static binary rewriting allows modification of an executable file before execution. A `BPatch_binaryEdit` object represents the target binary:

```cpp
// Example flow for binary rewriting
BPatch bpatch;
BPatch_binaryEdit *binedit = bpatch.openBinary("./program");
// ... instrument the binary ...
binedit->writeFile("./program.instrumented");
```

Sources: [dyninstAPI/src/binaryEdit.C:264-330](), [dyninstAPI/src/binaryEdit.C:294-361](), [dyninstAPI/src/BPatch_binaryEdit.C:1-100]()

## Address Space Management

Dyninst uses the `AddressSpace` class as a foundation for managing code and data in both processes and binary files:

```mermaid
graph TD
    subgraph "Address Space Abstraction"
        addr["AddressSpace"]
        proc["PCProcess"]
        binedit["BinaryEdit"]
    end
    
    subgraph "Memory Management"
        inferior["Inferior Heap"]
        code["Code Management"]
        data["Data Management"]
        reloc["Relocation"]
    end
    
    addr --> proc
    addr --> binedit
    
    addr --> inferior
    addr --> code
    addr --> data
    addr --> reloc
```

The `AddressSpace` class provides common functionality for:

1. **Memory management**: Allocating and accessing memory for code and data
2. **Function, block, and module lookup**: Finding code elements by name or address
3. **Trap handling**: Managing breakpoints and instrumentation points
4. **Code relocation**: Moving code as needed for instrumentation

Sources: [dyninstAPI/src/addressSpace.h:31-102](), [dyninstAPI/src/addressSpace.C:31-190](), [dyninstAPI/src/addressSpace.C:195-470](), [dyninstAPI/src/binaryEdit.C:55-159]()

## Instrumentation Process

The instrumentation process involves several steps:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant BPatch as "BPatch API"
    participant Parser as "ParseAPI"
    participant Symtab as "SymtabAPI"
    participant Codegen as "Code Generator"
    participant Target as "Target Process/Binary"
    
    User->>BPatch: createProcess() or openBinary()
    BPatch->>Symtab: Parse symbols and types
    Symtab-->>BPatch: Symbol information
    BPatch->>Parser: Parse binary code
    Parser-->>BPatch: Control flow graph
    
    User->>BPatch: findFunction()
    BPatch-->>User: BPatch_function objects
    
    User->>BPatch: findPoint()
    BPatch-->>User: BPatch_point objects
    
    User->>BPatch: insertSnippet(point, snippet)
    BPatch->>Codegen: Generate instrumentation code
    Codegen-->>BPatch: Machine code
    BPatch->>Target: Install instrumentation code
    BPatch->>Target: Insert trampoline at instrumentation point
    
    User->>BPatch: finalizeInsertionSet()
    BPatch->>Target: Commit all pending changes
    
    User->>BPatch: continueExecution() or writeFile()
```

### Key Instrumentation Elements:

1. **Instrumentation Points**: Locations where code can be inserted (function entry/exit, calls, specific instructions)
2. **Code Snippets**: User-defined code to be inserted at instrumentation points
3. **Trampolines**: Code that transfers control from the original code to the instrumentation code
4. **Base Tramps**: Low-level mechanism for implementing instrumentation

Sources: [dyninstAPI/src/BPatch_addressSpace.C:73-260](), [dyninstAPI/src/BPatch_point.C:69-124](), [dyninstAPI/src/instPoint.C:63-106](), [dyninstAPI/src/instPoint.C:186-243]()

## Multi-Architecture Support

Dyninst supports multiple instruction architectures through architecture-specific implementations:

```mermaid
graph TD
    subgraph "Architecture Support"
        arch["Base Architecture Classes"]
        x86["x86/x86_64"]
        arm["AArch64"]
        ppc["PowerPC"]
        amdgpu["AMDGPU"]
    end
    
    subgraph "Architecture-Specific Components"
        insDecode["Instruction Decoder"]
        codeGen["Code Generator"]
        stackWalk["Stack Walker"]
        regModel["Register Model"]
    end
    
    arch --> x86
    arch --> arm
    arch --> ppc
    arch --> amdgpu
    
    x86 --> insDecode
    x86 --> codeGen
    x86 --> stackWalk
    x86 --> regModel
    
    arm --> insDecode
    arm --> codeGen
    arm --> stackWalk
    arm --> regModel
    
    ppc --> insDecode
    ppc --> codeGen
    ppc --> stackWalk
    ppc --> regModel
    
    amdgpu --> insDecode
```

Architecture-specific code is organized to allow the upper layers of Dyninst to remain architecture-independent while providing optimized implementations for each supported architecture.

Sources: [common/CMakeLists.txt:26-46](), [parseAPI/CMakeLists.txt:16-21](), [instructionAPI/CMakeLists.txt:1-10]()

## API Usage Overview

The typical workflow for using Dyninst involves:

1. **Creating a BPatch object**: The entry point to the Dyninst API
2. **Creating or attaching to a process, or opening a binary**: Setting up the target for instrumentation
3. **Finding functions and points**: Locating where to insert instrumentation
4. **Creating code snippets**: Defining what code to insert
5. **Inserting snippets at points**: Applying the instrumentation
6. **Finalizing changes**: Committing all pending instrumentation
7. **Continuing execution or writing the binary**: Executing the instrumented code

For detailed information on API usage, see [API Usage](#7).

Sources: [dyninstAPI/src/BPatch.C:96-182](), [dyninstAPI/src/BPatch_process.C:109-233](), [dyninstAPI/src/BPatch_addressSpace.C:73-260]()

## Summary

Dyninst provides a comprehensive framework for binary analysis and instrumentation, supporting both dynamic and static modification of code. Its modular architecture allows for extensibility and cross-platform support. The system abstracts the complexities of binary code analysis and modification, providing a high-level API that can be used for a wide range of applications, including performance analysis, security testing, and debugging.

Sources: [CMakeLists.txt:12-26](), [dyninstAPI/src/BPatch.C:96-182](), [dyninstAPI/src/addressSpace.h:31-116]()

---

# Page: Component Architecture

# Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindLibIberty.cmake](cmake/Modules/FindLibIberty.cmake)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/src/symbolDemangle.c](common/src/symbolDemangle.c)
- [dwarf/CMakeLists.txt](dwarf/CMakeLists.txt)
- [dynC_API/CMakeLists.txt](dynC_API/CMakeLists.txt)
- [dyninstAPI/CMakeLists.txt](dyninstAPI/CMakeLists.txt)
- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)
- [dyninstAPI_RT/CMakeLists.txt](dyninstAPI_RT/CMakeLists.txt)
- [elf/CMakeLists.txt](elf/CMakeLists.txt)
- [instructionAPI/CMakeLists.txt](instructionAPI/CMakeLists.txt)
- [parseAPI/CMakeLists.txt](parseAPI/CMakeLists.txt)
- [patchAPI/CMakeLists.txt](patchAPI/CMakeLists.txt)
- [proccontrol/CMakeLists.txt](proccontrol/CMakeLists.txt)
- [stackwalk/CMakeLists.txt](stackwalk/CMakeLists.txt)
- [symlite/CMakeLists.txt](symlite/CMakeLists.txt)
- [symtabAPI/CMakeLists.txt](symtabAPI/CMakeLists.txt)

</details>



This document describes the foundational component architecture of the Dyninst binary instrumentation system. It outlines the key structural components, their relationships, and how they work together to enable binary instrumentation and analysis. For information about specific APIs and their usage, see [API Usage](#7).

## Overview

Dyninst is designed with a layered architecture that separates user-facing API components from internal implementation details. This separation provides a clean and stable API while allowing internal components to evolve independently.

```mermaid
graph TB
    subgraph "User Applications"
        UserApp["Instrumentation Tools"]
    end
    
    subgraph "API Layer"
        BPatch["BPatch - Main Entry Point"]
        BPatchAS["BPatch_addressSpace - Abstract Base"]
        BPatchProc["BPatch_process - Dynamic Instrumentation"]
        BPatchBE["BPatch_binaryEdit - Static Rewriting"]
        BPatchImg["BPatch_image - Binary Representation"]
        BPatchMod["BPatch_module - Code Container"]
        BPatchFunc["BPatch_function - Function Representation"]
        BPatchPoint["BPatch_point - Instrumentation Location"]
    end
    
    subgraph "Implementation Layer"
        AddressSpace["AddressSpace - Memory Abstraction"]
        PCProcess["PCProcess - Process Control"]
        BinaryEdit["BinaryEdit - Binary Modification"]
        MappedObj["mapped_object - File Representation"]
        FuncInstance["func_instance - Function Implementation"]
        InstPoint["instPoint - Instrumentation Point"]
    end
    
    subgraph "Supporting Libraries"
        SymtabAPI["SymtabAPI - Symbol Analysis"]
        ParseAPI["ParseAPI - Code Parsing"]
        InstructionAPI["InstructionAPI - Instruction Handling"]
        ProcControl["ProcControlAPI - Process Management"]
        PatchAPI["PatchAPI - Code Modification"]
        Stackwalk["StackwalkAPI - Stack Analysis"]
    end
    
    UserApp --> BPatch
    
    BPatch --> BPatchAS
    BPatchAS --> BPatchProc
    BPatchAS --> BPatchBE
    BPatchProc --> BPatchImg
    BPatchBE --> BPatchImg
    BPatchImg --> BPatchMod
    BPatchMod --> BPatchFunc
    BPatchFunc --> BPatchPoint
    
    BPatchProc -.-> PCProcess
    BPatchBE -.-> BinaryEdit
    PCProcess -.-> AddressSpace
    BinaryEdit -.-> AddressSpace
    BPatchFunc -.-> FuncInstance
    BPatchPoint -.-> InstPoint
    BPatchMod -.-> MappedObj
    
    AddressSpace --> SymtabAPI
    AddressSpace --> ParseAPI
    AddressSpace --> InstructionAPI
    AddressSpace --> PatchAPI
    PCProcess --> ProcControl
    FuncInstance --> ParseAPI
    InstPoint --> Stackwalk
```

Sources:
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [CMakeLists.txt](CMakeLists.txt)

## Core Abstractions

The core abstractions in Dyninst revolve around memory spaces, code elements, and instrumentation points.

### Address Space Abstraction

The `AddressSpace` class serves as the central abstraction, representing a binary's address space either in a running process or a static binary file. It provides functionality for:

1. Memory management (allocation, reading, writing)
2. Function and variable lookup
3. Instrumentation point management
4. Code parsing and analysis

```mermaid
classDiagram
    class AddressSpace {
        +mapped_objects: vector
        +inferiorMalloc(size): Address
        +inferiorFree(item): void
        +findFunction(name): func_instance*
        +findObject(addr): mapped_object*
        +getAS(vector): void
    }
    
    class BPatch_addressSpace {
        +findOrCreateBPFunc(): BPatch_function*
        +findOrCreateBPPoint(): BPatch_point*
        +insertSnippet(snippet): BPatchSnippetHandle*
        +deleteSnippet(handle): bool
        +image: BPatch_image*
    }
    
    class PCProcess {
        +continueProcess(): bool
        +stopProcess(): bool
        +getThreads(): vector
        +getPid(): int
    }
    
    class BinaryEdit {
        +writeFile(filename): bool
        +openResolvedLibraryName(): mapped_object*
        +createMemoryBackingStore(): void
    }
    
    AddressSpace <|-- PCProcess
    AddressSpace <|-- BinaryEdit
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    BPatch_process ..> PCProcess: uses
    BPatch_binaryEdit ..> BinaryEdit: uses
```

Sources:
- [dyninstAPI/src/addressSpace.C:72-142](dyninstAPI/src/addressSpace.C:72-142)
- [dyninstAPI/src/addressSpace.h:103-117](dyninstAPI/src/addressSpace.h:103-117)
- [dyninstAPI/src/BPatch_addressSpace.C:73-80](dyninstAPI/src/BPatch_addressSpace.C:73-80)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)

### Dynamic vs. Static Instrumentation

Dyninst supports two primary modes of operation:

1. **Dynamic Instrumentation** (`BPatch_process`/`PCProcess`)
   - Modifies running processes
   - Allows for attaching to or creating new processes
   - Supports interactive instrumentation

2. **Static Binary Rewriting** (`BPatch_binaryEdit`/`BinaryEdit`)
   - Modifies binary files on disk
   - Creates new executable with instrumentation
   - Changes applied before execution

These two approaches share much of the same infrastructure but differ in how they apply changes and manage memory.

```mermaid
graph TB
    subgraph "Dynamic Instrumentation"
        BPprocess["BPatch_process"]
        PCproc["PCProcess"]
        IRPC["Inferior RPC"]
        LiveMemory["Live Memory Modification"]
    end
    
    subgraph "Static Binary Rewriting"
        BPEdit["BPatch_binaryEdit"]
        BinEdit["BinaryEdit"]
        FileIO["File I/O"]
        RelocationInfo["Relocation Information"]
    end
    
    BPprocess --> PCproc
    PCproc --> IRPC
    PCproc --> LiveMemory
    
    BPEdit --> BinEdit
    BinEdit --> FileIO
    BinEdit --> RelocationInfo
    
    AddressSpace["AddressSpace (common base)"]
    PCproc --> AddressSpace
    BinEdit --> AddressSpace
```

Sources:
- [dyninstAPI/src/BPatch_process.C:96-234](dyninstAPI/src/BPatch_process.C:96-234)
- [dyninstAPI/src/binaryEdit.C:46-70](dyninstAPI/src/binaryEdit.C:46-70)
- [dyninstAPI/src/binaryEdit.C:264-362](dyninstAPI/src/binaryEdit.C:264-362)

## Code Organization and Representation

Dyninst organizes code into a hierarchical structure of modules, functions, basic blocks, and instructions.

```mermaid
graph TD
    BPimage["BPatch_image - Complete Binary"]
    BPobject["BPatch_object - Loaded Object"]
    BPmodule["BPatch_module - Code Module"]
    BPfunction["BPatch_function - Function"]
    BPpoint["BPatch_point - Instrumentation Point"]
    BPblock["BPatch_basicBlock - Basic Block"]
    
    BPimage --> BPobject
    BPobject --> BPmodule
    BPmodule --> BPfunction
    BPfunction --> BPpoint
    BPfunction --> BPblock
    BPblock --> BPpoint
    
    mappedObj["mapped_object"]
    mappedMod["mapped_module"]
    funcInst["func_instance"]
    blockInst["block_instance"]
    instPt["instPoint"]
    
    BPobject -.-> mappedObj
    BPmodule -.-> mappedMod
    BPfunction -.-> funcInst
    BPblock -.-> blockInst
    BPpoint -.-> instPt
```

Sources:
- [dyninstAPI/src/BPatch_image.C:67-79](dyninstAPI/src/BPatch_image.C:67-79)
- [dyninstAPI/src/BPatch_module.C:141-180](dyninstAPI/src/BPatch_module.C:141-180)
- [dyninstAPI/src/BPatch_function.C:83-103](dyninstAPI/src/BPatch_function.C:83-103)

### Instrumentation Points

Instrumentation points define locations where code can be inserted. Dyninst supports various types of instrumentation points:

1. Function entry/exit
2. Block entry/exit
3. Call site (pre/post)
4. Edge traversal
5. Instruction (pre/post)
6. Loop entry/exit

```mermaid
classDiagram
    class instPoint {
        +type: Type
        +func(): func_instance*
        +block(): block_instance*
        +edge(): edge_instance*
        +addr(): Address
        +tramp(): baseTramp*
        +static funcEntry(): instPoint*
        +static funcExit(): instPoint*
        +static blockEntry(): instPoint*
        +static preCall(): instPoint*
        +static postCall(): instPoint*
    }
    
    class BPatch_point {
        +pointType: BPatch_procedureLocation
        +getPointType(): BPatch_procedureLocation
        +getFunction(): BPatch_function*
        +getAddress(): void*
        +getCalledFunction(): BPatch_function*
        +usesTrap_NP(): bool
        +isDynamic(): bool
    }
    
    BPatch_point ..> instPoint: references
```

Sources:
- [dyninstAPI/src/instPoint.C:64-106](dyninstAPI/src/instPoint.C:64-106)
- [dyninstAPI/src/instPoint.C:149-182](dyninstAPI/src/instPoint.C:149-182)
- [dyninstAPI/src/BPatch_point.C:69-124](dyninstAPI/src/BPatch_point.C:69-124)

## Instrumentation Workflow

The instrumentation workflow in Dyninst involves several key steps, whether for dynamic or static instrumentation:

```mermaid
sequenceDiagram
    participant App as User Application
    participant BPatch as BPatch
    participant ProcOrEdit as BPatch_process/binaryEdit
    participant Image as BPatch_image
    participant Function as BPatch_function
    participant Point as BPatch_point
    
    App->>BPatch: createProcess() or openBinary()
    BPatch->>ProcOrEdit: construct
    ProcOrEdit->>Image: construct image
    App->>Image: findFunction(name)
    Image->>Function: return function
    App->>Function: findPoint(type)
    Function->>Point: return instrumentation point
    App->>Point: insertSnippet(code)
    Point->>ProcOrEdit: install instrumentation
    
    alt Dynamic Instrumentation
        App->>ProcOrEdit: continueExecution()
    else Static Rewriting
        App->>ProcOrEdit: writeFile(filename)
    end
```

Sources:
- [dyninstAPI/src/BPatch_addressSpace.C:82-121](dyninstAPI/src/BPatch_addressSpace.C:82-121)
- [dyninstAPI/src/BPatch_process.C:736-768](dyninstAPI/src/BPatch_process.C:736-768)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)

## Supporting Libraries

Dyninst relies on several supporting libraries that provide specialized functionality:

```mermaid
graph TB
    subgraph "Dyninst Core"
        DyninstAPI["DyninstAPI - Main API"]
    end
    
    subgraph "Analysis Libraries"
        SymtabAPI["SymtabAPI - Symbol Tables"]
        ParseAPI["ParseAPI - Binary Parsing"]
        InstructionAPI["InstructionAPI - Instruction Decoding"]
        StackwalkAPI["StackwalkAPI - Stack Analysis"]
        ProcControlAPI["ProcControlAPI - Process Control"]
    end
    
    subgraph "Code Modification"
        PatchAPI["PatchAPI - Patching Interface"]
        DynC_API["DynC_API - C-like API"]
    end
    
    DyninstAPI --> SymtabAPI
    DyninstAPI --> ParseAPI
    DyninstAPI --> InstructionAPI
    DyninstAPI --> StackwalkAPI
    DyninstAPI --> ProcControlAPI
    DyninstAPI --> PatchAPI
    DyninstAPI --> DynC_API
    
    ParseAPI --> InstructionAPI
    StackwalkAPI --> SymtabAPI
    PatchAPI --> ParseAPI
```

### Library Roles

1. **SymtabAPI**: Accesses and manipulates symbol tables, debug information, and type information
2. **ParseAPI**: Parses binary code into control flow graphs and functions
3. **InstructionAPI**: Decodes and represents machine instructions
4. **ProcControlAPI**: Controls process execution (attach, detach, stop, continue)
5. **PatchAPI**: Provides an interface for binary code modification
6. **StackwalkAPI**: Analyzes and walks process stacks
7. **DynC_API**: Provides a C-like interface for creating instrumentation code

Sources:
- [CMakeLists.txt:52-66](CMakeLists.txt:52-66)
- [parseAPI/CMakeLists.txt](parseAPI/CMakeLists.txt)
- [instructionAPI/CMakeLists.txt](instructionAPI/CMakeLists.txt)
- [symtabAPI/CMakeLists.txt](symtabAPI/CMakeLists.txt)
- [common/CMakeLists.txt](common/CMakeLists.txt)

## Entry Point and Coordination

The `BPatch` class serves as the main entry point and coordinator for the Dyninst API. It manages:

1. Process creation and binary opening
2. Global settings and configurations
3. Error handling and callbacks
4. Type system initialization

```mermaid
classDiagram
    class BPatch {
        +bpatch: BPatch* (singleton)
        +createProcess(): BPatch_process*
        +openBinary(): BPatch_binaryEdit*
        +registerProcess(): void
        +registerErrorCallback(): BPatchErrorCallback
        +setTypeChecking(): void
        +setDelayedParsing(): void
        +processes: map<int, BPatch_process*>
    }
    
    BPatch --> "0..*" BPatch_process: manages
    BPatch --> "0..*" BPatch_binaryEdit: manages
```

Sources:
- [dyninstAPI/src/BPatch.C:96-183](dyninstAPI/src/BPatch.C:96-183)
- [dyninstAPI/h/BPatch.h:100-127](dyninstAPI/h/BPatch.h:100-127)

## Integration with Runtime System

The Dyninst runtime system (`dyninstAPI_RT`) provides essential runtime support for instrumented applications, including:

1. Trampolines for instrumentation code
2. Signal handling for instrumentation
3. Thread synchronization mechanisms
4. Memory allocation for instrumentation

The runtime is automatically integrated into instrumented applications, either by dynamic loading or static linking.

Sources:
- [dyninstAPI_RT/CMakeLists.txt](dyninstAPI_RT/CMakeLists.txt)
- [dyninstAPI/src/addressSpace.C:935-955](dyninstAPI/src/addressSpace.C:935-955)

## Conclusion

Dyninst's component architecture provides a powerful and flexible framework for binary instrumentation and analysis. The separation between API and implementation layers, along with the supporting libraries, enables sophisticated binary manipulation while maintaining a clean interface for users.

The system's design supports both dynamic instrumentation of running processes and static binary rewriting, sharing much of the same infrastructure while accommodating the different requirements of each approach.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/Modules/FindLibIberty.cmake](cmake/Modules/FindLibIberty.cmake)
- [common/CMakeLists.txt](common/CMakeLists.txt)
- [common/src/symbolDemangle.c](common/src/symbolDemangle.c)
- [dwarf/CMakeLists.txt](dwarf/CMakeLists.txt)
- [dynC_API/CMakeLists.txt](dynC_API/CMakeLists.txt)
- [dyninstAPI/CMakeLists.txt](dyninstAPI/CMakeLists.txt)
- [dyninstAPI/h/BPatch_Vector.h](dyninstAPI/h/BPatch_Vector.h)
- [dyninstAPI/h/BPatch_sourceObj.h](dyninstAPI/h/BPatch_sourceObj.h)
- [dyninstAPI_RT/CMakeLists.txt](dyninstAPI_RT/CMakeLists.txt)
- [elf/CMakeLists.txt](elf/CMakeLists.txt)
- [instructionAPI/CMakeLists.txt](instructionAPI/CMakeLists.txt)
- [parseAPI/CMakeLists.txt](parseAPI/CMakeLists.txt)
- [patchAPI/CMakeLists.txt](patchAPI/CMakeLists.txt)
- [proccontrol/CMakeLists.txt](proccontrol/CMakeLists.txt)
- [stackwalk/CMakeLists.txt](stackwalk/CMakeLists.txt)
- [symlite/CMakeLists.txt](symlite/CMakeLists.txt)
- [symtabAPI/CMakeLists.txt](symtabAPI/CMakeLists.txt)

</details>



The Dyninst build system manages the compilation, linking, and installation of the Dyninst binary instrumentation toolkit. This document explains the structure of the build system, its configuration options, and how to build Dyninst components. For information about the overall component architecture of Dyninst, see [Component Architecture](#1.1).

## Overview

Dyninst uses CMake as its build system, requiring version 3.14.0 or higher. The build system defines how the various Dyninst components are compiled, linked together, and configured for different platforms and architectures.

```mermaid
graph TD
    subgraph "Build System Components"
        root["Root CMakeLists.txt"]
        comp_cmake["Component CMakeLists.txt Files"]
        modules["Custom CMake Modules"]
        library["DyninstLibrary Module"]
        options["DyninstOptions Module"]
        platform["DyninstPlatform Module"]
        install["DyninstInstall Module"]
    end

    root --> comp_cmake
    root --> modules
    modules --> library
    modules --> options
    modules --> platform
    modules --> install
    library --> comp_cmake
```

Sources: [CMakeLists.txt:1-74](), [common/CMakeLists.txt:1-169]()

## Build System Structure

### Root CMakeLists.txt

The root `CMakeLists.txt` file serves as the entry point for the build system. It:
- Sets the minimum required CMake version
- Defines the project version information (currently 13.0.0)
- Includes custom CMake modules
- Configures platform-specific settings
- Finds third-party dependencies
- Adds subdirectories for each component

```mermaid
flowchart TD
    subgraph "Root CMakeLists.txt Flow"
        A["Define Minimum CMake Version"]
        B["Set Project Version"]
        C["Include Library Settings and Options"]
        D["Configure Platform and Architecture"]
        E["Set Language Standards"]
        F["Configure Warnings and Optimization"]
        G["Find Third-Party Dependencies"]
        H["Add Component Subdirectories"]
        I["Handle Tests Configuration"]
        J["Set Installation Options"]
    end

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [CMakeLists.txt:1-74]()

### Component Structure

Each Dyninst component has its own `CMakeLists.txt` file that:
- Includes common library settings via `DyninstLibrary.cmake`
- Defines public and private headers
- Specifies source files
- Declares dependencies on other Dyninst components and external libraries
- Sets platform-specific compilation flags and definitions

The main components built by the system include:

| Component | Purpose | Core Dependencies |
|-----------|---------|-------------------|
| common | Core utilities | Boost, TBB |
| instructionAPI | Instruction decoding | common |
| symtabAPI | Symbol table access | common, dynDwarf, dynElf |
| parseAPI | Binary code parsing | common, instructionAPI |
| proccontrol | Process control | common, symtabAPI/symLite |
| stackwalk | Stack analysis | common, instructionAPI, proccontrol |
| patchAPI | Binary patching | common, instructionAPI, parseAPI |
| dyninstAPI | Binary instrumentation | common, multiple components |
| dyninstAPI_RT | Runtime support | common |

Sources: [common/CMakeLists.txt:1-169](), [instructionAPI/CMakeLists.txt:1-152](), [parseAPI/CMakeLists.txt:1-124]()

### Custom CMake Modules

The build system uses several custom CMake modules to handle cross-platform support, dependency management, and build configuration:

- **DyninstLibrarySettings**: Configures common settings for all libraries
- **DyninstOptions**: Defines build options
- **DyninstPlatform**: Detects and configures platform-specific settings
- **DyninstCapArchDef**: Defines capabilities based on architecture
- **DyninstLanguageStandards**: Sets C/C++ language standards
- **DyninstWarnings**: Configures compiler warnings
- **DyninstOptimization**: Sets optimization flags
- **DyninstInstall**: Handles installation configuration

Each component is built using the `dyninst_library` custom function, which standardizes library creation across the project.

Sources: [CMakeLists.txt:27-39](), [common/CMakeLists.txt:3-169]()

## Component Building

The Dyninst build system uses a custom `dyninst_library` function to create libraries with consistent settings. This function:

1. Accepts parameters for component name, headers, sources, dependencies, and compiler flags
2. Creates both static and shared libraries for the component
3. Sets up include paths and dependencies
4. Configures platform-specific settings
5. Handles installation rules

```mermaid
graph TD
    subgraph "dyninst_library Function"
        input["Input Parameters:<br>- Library name<br>- Headers<br>- Sources<br>- Dependencies<br>- Compiler flags"]
        setup["Setup library targets"]
        config["Configure include paths<br>and dependencies"]
        platform["Apply platform-specific<br>settings"]
        install["Configure installation<br>rules"]
    end

    input --> setup --> config --> platform --> install
```

Sources: [common/CMakeLists.txt:160-169](), [parseAPI/CMakeLists.txt:91-100](), [instructionAPI/CMakeLists.txt:132-141]()

### Platform-Specific Configuration

The build system supports multiple platforms and architectures with platform-specific code:

```mermaid
graph TB
    root["Platform Detection"]
    
    subgraph "Operating Systems"
        unix["Unix-Based"]
        linux["Linux"]
        freebsd["FreeBSD"]
        windows["Windows"]
    end
    
    subgraph "Architectures"
        x86["x86"]
        x86_64["x86_64"]
        ppc64le["PPC64LE"]
        aarch64["AArch64"]
        amdgpu["AMDGPU"]
    end
    
    root --> unix
    unix --> linux
    unix --> freebsd
    root --> windows
    
    root --> x86
    root --> x86_64
    root --> ppc64le
    root --> aarch64
    root --> amdgpu
```

The build system detects the platform and architecture and configures the build accordingly:

- Selects appropriate source files for each platform/architecture
- Sets platform-specific compiler flags and definitions
- Configures platform-specific dependencies

Sources: [CMakeLists.txt:34-36](), [dyninstAPI/CMakeLists.txt:205-268](), [dyninstAPI_RT/CMakeLists.txt:11-54]()

## Third-Party Dependencies

Dyninst requires several third-party libraries, which are detected and configured by the build system:

| Dependency | Purpose | Detection Module |
|------------|---------|------------------|
| Boost | General utilities | DyninstBoost.cmake |
| TBB | Threading Building Blocks | DyninstTBB.cmake |
| Elf Utils | ELF file handling | DyninstElfUtils.cmake |
| LibIberty | Symbol demangling | DyninstLibIberty.cmake |
| Thread_DB | Thread debugging | DyninstThread_DB.cmake |
| Valgrind | Memory debugging | DyninstValgrind.cmake |
| OpenMP | Parallel programming | DyninstOpenMP.cmake |
| PeParse | PE file parsing (Windows) | DyninstPeParse.cmake |

The build system uses CMake's `find_package` mechanism to locate these dependencies, with some custom Find modules for libraries that don't provide CMake configuration files.

Sources: [CMakeLists.txt:42-50](), [cmake/Modules/FindLibIberty.cmake:1-72]()

### The LibIberty Dependency

As an example of dependency management, the build system includes a custom module to find the LibIberty library:

```mermaid
flowchart TD
    A["FindLibIberty.cmake"]
    B["find_path for include directory"]
    C["find_library for library file"]
    D["Create imported target: LibIberty::LibIberty"]
    
    A --> B
    A --> C
    B --> D
    C --> D
```

This module sets variables like `LibIberty_INCLUDE_DIRS` and `LibIberty_LIBRARIES` and creates an imported target `LibIberty::LibIberty` for use in the build system.

Sources: [cmake/Modules/FindLibIberty.cmake:1-72](), [common/src/symbolDemangle.c:1-134]()

## Building Components

The component build process follows a consistent pattern for each component:

1. Define public and private headers
2. Define source files
3. Apply platform-specific additions or modifications
4. Call `dyninst_library` to create the library
5. Apply any additional component-specific settings

For example, the `common` component build process:

```mermaid
flowchart TD
    A["Include guard and library module"]
    B["Configure version header"]
    C["Define public and private headers"]
    D["Define common source files"]
    E["Add platform-specific sources"]
    F["Apply compiler-specific flags"]
    G["Call dyninst_library function"]
    H["Apply platform-specific settings"]
    
    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [common/CMakeLists.txt:1-176]()

Similarly, for the runtime library (dyninstAPI_RT):

```mermaid
flowchart TD
    A["Include guard and library module"]
    B["Define headers and sources"]
    C["Add OS-specific sources"]
    D["Add architecture-specific sources"]
    E["Call dyninst_library function"]
    F["Configure library names"]
    G["Handle 32-bit runtime if enabled"]
    
    A --> B --> C --> D --> E --> F --> G
```

Sources: [dyninstAPI_RT/CMakeLists.txt:1-143]()

## Build Configuration Options

The build system provides several configuration options that can be set when running CMake:

| Option | Purpose | Default |
|--------|---------|---------|
| DYNINST_ENABLE_TESTS | Build test suite | OFF |
| LIGHTWEIGHT_SYMTAB | Use lightweight symtab | OFF |
| BUILD_RTLIB_32 | Build 32-bit runtime library | OFF |
| ENABLE_PARSE_API_GRAPHS | Enable graph functionality in ParseAPI | OFF |
| SW_ANALYSIS_STEPPER | Use ParseAPI for stack analysis | Varies |

These options can be set using the `-D` flag when running CMake, for example:
```
cmake -DDYNINST_ENABLE_TESTS=ON ..
```

Sources: [CMakeLists.txt:67-71](), [dyninstAPI/CMakeLists.txt:1-7](), [dyninstAPI_RT/CMakeLists.txt:85-143]()

## Component Interdependencies

The Dyninst components have complex interdependencies that are managed by the build system:

```mermaid
graph TD
    common["common"]
    elf["dynElf"]
    dwarf["dynDwarf"]
    symLite["symLite"]
    symtab["symtabAPI"]
    instr["instructionAPI"]
    parse["parseAPI"]
    pcontrol["pcontrol"]
    stack["stackwalk"]
    patch["patchAPI"]
    dynAPI["dyninstAPI"]
    dynRT["dyninstAPI_RT"]
    
    common --> instr
    common --> elf
    common --> dwarf
    
    elf --> dwarf
    elf --> symLite
    
    common --> symtab
    dwarf --> symtab
    elf --> symtab
    
    instr --> parse
    common --> parse
    
    common --> pcontrol
    
    common --> stack
    instr --> stack
    pcontrol --> stack
    
    common --> patch
    instr --> patch
    parse --> patch
    
    common --> dynAPI
    instr --> dynAPI
    symtab --> dynAPI
    parse --> dynAPI
    stack --> dynAPI
    pcontrol --> dynAPI
    patch --> dynAPI
    
    common --> dynRT
```

The build system ensures that components are built in the correct order and that the necessary dependencies are linked properly.

Sources: [CMakeLists.txt:52-65](), [common/CMakeLists.txt:160-169](), [parseAPI/CMakeLists.txt:91-100](), [dyninstAPI/CMakeLists.txt:292-301]()

## Conclusion

The Dyninst build system provides a flexible, cross-platform build environment for the Dyninst binary instrumentation toolkit. It handles complex component interdependencies, platform-specific code, and third-party library integration through a modular CMake-based approach.

Key strengths of the build system include:
- Consistent library creation with `dyninst_library`
- Comprehensive platform and architecture support
- Modular organization with clear separation of concerns
- Flexible configuration options

Understanding the build system is essential for developers extending Dyninst or building it on new platforms.

---

# Page: Process Control

# Process Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/linux-x86.C](dyninstAPI/src/linux-x86.C)
- [dyninstAPI/src/linux.C](dyninstAPI/src/linux.C)
- [dyninstAPI/src/linux.h](dyninstAPI/src/linux.h)
- [dyninstAPI/src/pdwinnt.C](dyninstAPI/src/pdwinnt.C)
- [dyninstAPI/src/unix.C](dyninstAPI/src/unix.C)
- [proccontrol/h/Event.h](proccontrol/h/Event.h)
- [proccontrol/h/EventType.h](proccontrol/h/EventType.h)
- [proccontrol/h/PCErrors.h](proccontrol/h/PCErrors.h)
- [proccontrol/h/PCProcess.h](proccontrol/h/PCProcess.h)
- [proccontrol/h/PlatFeatures.h](proccontrol/h/PlatFeatures.h)
- [proccontrol/h/ProcessSet.h](proccontrol/h/ProcessSet.h)
- [proccontrol/src/event.C](proccontrol/src/event.C)
- [proccontrol/src/freebsd.C](proccontrol/src/freebsd.C)
- [proccontrol/src/freebsd.h](proccontrol/src/freebsd.h)
- [proccontrol/src/handler.C](proccontrol/src/handler.C)
- [proccontrol/src/int_event.h](proccontrol/src/int_event.h)
- [proccontrol/src/int_handler.h](proccontrol/src/int_handler.h)
- [proccontrol/src/int_process.h](proccontrol/src/int_process.h)
- [proccontrol/src/int_thread_db.C](proccontrol/src/int_thread_db.C)
- [proccontrol/src/int_thread_db.h](proccontrol/src/int_thread_db.h)
- [proccontrol/src/linux.C](proccontrol/src/linux.C)
- [proccontrol/src/linux.h](proccontrol/src/linux.h)
- [proccontrol/src/pcerrors.C](proccontrol/src/pcerrors.C)
- [proccontrol/src/process.C](proccontrol/src/process.C)
- [proccontrol/src/processplat.C](proccontrol/src/processplat.C)
- [proccontrol/src/procset.C](proccontrol/src/procset.C)
- [proccontrol/src/sysv.C](proccontrol/src/sysv.C)
- [proccontrol/src/sysv.h](proccontrol/src/sysv.h)

</details>



The Process Control subsystem provides the foundation for Dyninst's interaction with target processes across multiple platforms (Linux, Windows, and FreeBSD). It is responsible for creating processes, attaching to existing ones, managing threads, handling events, and controlling execution - all essential capabilities needed for dynamic binary instrumentation.

For information about higher-level instrumentation capabilities, see [Dynamic Instrumentation](#5).

## Architecture Overview

Process Control uses a layered architecture that separates platform-independent logic from platform-specific implementations. This design enables Dyninst to support multiple operating systems while presenting a consistent interface to higher-level components.

### Key Components and Relationships

```mermaid
graph TD
    subgraph "User Interface"
        API["Process API"]
        ProcessSet["ProcessSet"]
        ThreadSet["ThreadSet"]
        Callbacks["Event Callbacks"]
    end
    
    subgraph "Core Components"
        int_process["int_process"]
        int_thread["int_thread"]
        EventSystem["Event System"]
        HandlerPool["HandlerPool"]
        MemoryAccess["Memory Access"]
    end
    
    subgraph "Platform Implementations"
        linux_process["linux_process"]
        windows_process["windows_process"]
        freebsd_process["freebsd_process"]
        
        GeneratorLinux["GeneratorLinux"]
        GeneratorWin["GeneratorWindows"]
        GeneratorBSD["GeneratorFreeBSD"]
    end
    
    API --> int_process
    ProcessSet --> int_process
    ThreadSet --> int_thread
    
    int_process --> linux_process
    int_process --> windows_process
    int_process --> freebsd_process
    
    EventSystem --> GeneratorLinux
    EventSystem --> GeneratorWin
    EventSystem --> GeneratorBSD
    
    HandlerPool --> Callbacks
```

The Process Control subsystem consists of several key components:

1. **Process Management**
   - `Process` class provides the public API for controlling processes
   - `int_process` defines the interface for platform-specific implementations
   - Platform-specific classes (e.g., `linux_process`) implement OS-specific functionality

2. **Thread Management**
   - `Thread` class provides the public API for controlling threads
   - `int_thread` defines the interface for platform-specific implementations
   - Platform-specific thread classes handle OS-specific thread operations

3. **Event System**
   - `Generator` detects OS events (signals, debug events)
   - `Decoder` converts OS events to Process Control events
   - `Event` represents different types of occurrences in target processes
   - `Handler` processes events and updates process/thread state

4. **Memory and Register Access**
   - Memory read/write operations
   - Register access and manipulation
   - Breakpoint management

Sources: [proccontrol/src/int_process.h](), [proccontrol/h/PCProcess.h](), [proccontrol/h/Event.h]()

## Process Creation and Attachment

Process Control provides two primary methods for interacting with target processes:

### Process Creation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ProcSet as "ProcessSet"
    participant IntProc as "int_process"
    participant PlatProc as "Platform Process"
    participant OS as "Operating System"
    
    User->>ProcSet: createProcess(executable, args)
    ProcSet->>IntProc: create()
    IntProc->>PlatProc: plat_create()
    PlatProc->>OS: fork/CreateProcess
    OS-->>PlatProc: Process Created
    PlatProc->>IntProc: waitfor_startup()
    IntProc->>PlatProc: post_create()
    PlatProc-->>IntProc: Ready
    IntProc-->>ProcSet: Process Ready
    ProcSet-->>User: Process::ptr
```

Process creation involves:
1. Initializing a Process object
2. Platform-specific process creation (via `plat_create()`)
3. Setting up the initial thread
4. Waiting for the process to start up (via `waitfor_startup()`)
5. Post-creation setup (via `post_create()`)

The creation flow is implemented in `int_process::create()` [proccontrol/src/process.C:88-171]().

Sources: [proccontrol/src/process.C](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

### Process Attachment

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant ProcSet as "ProcessSet"
    participant IntProc as "int_process"
    participant PlatProc as "Platform Process"
    participant OS as "Operating System"
    
    User->>ProcSet: getProcesses(pid)
    ProcSet->>IntProc: attach()
    IntProc->>PlatProc: plat_attach()
    PlatProc->>OS: ptrace/DebugActiveProcess
    OS-->>PlatProc: Attached
    PlatProc->>IntProc: attachThreads()
    IntProc->>PlatProc: post_attach()
    PlatProc-->>IntProc: Ready
    IntProc-->>ProcSet: Process Ready
    ProcSet-->>User: Process::ptr
```

Process attachment involves:
1. Initializing a Process object for an existing process
2. Platform-specific attachment (via `plat_attach()`)
3. Discovering and attaching to threads (via `attachThreads()`)
4. Waiting for the process to be ready
5. Post-attachment setup (via `post_attach()`)

The attachment flow is implemented in `int_process::attach()` [proccontrol/src/process.C:265-568]().

Sources: [proccontrol/src/process.C](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

## Event Handling

Process Control uses an event-driven architecture to monitor and control target processes.

### Event Flow

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Gen as "Generator"
    participant Dec as "Decoder"
    participant Hand as "HandlerPool"
    participant Proc as "Process/Thread"
    participant User as "User Callback"
    
    OS->>Gen: OS Event (signal, debug event)
    Gen->>Dec: Decode Event
    Dec->>Hand: Process Control Event
    Hand->>Proc: Update State
    Hand->>User: Trigger Callback
    Hand-->>Proc: Control Action
```

1. The **Generator** (`GeneratorLinux`, `GeneratorWindows`, etc.) waits for OS events
2. The **Decoder** (`DecoderLinux`, etc.) converts OS events to Process Control events
3. The **HandlerPool** processes events through appropriate handlers
4. Process and thread states are updated based on the event
5. User callbacks are triggered if registered for the event type

The event handling system is designed to be extensible, with handlers registered for specific event types. The `HandlerPool` class [proccontrol/src/handler.C]() manages handlers and routes events to them.

Sources: [proccontrol/src/handler.C](), [proccontrol/src/event.C](), [proccontrol/src/linux.C]()

### Event Types

Process Control supports various event types across different platforms:

| Event Type | Description | Pre/Post | Platforms |
|------------|-------------|----------|-----------|
| Exit | Process exit | Both | All |
| Crash | Process crash | N/A | All |
| Fork | Process fork | Both | Linux, FreeBSD |
| Exec | Process exec | Both | Linux, FreeBSD |
| ThreadCreate | Thread creation | Both | All |
| ThreadDestroy | Thread destruction | Both | All |
| LibraryLoad | Library loading | Post | All |
| LibraryUnload | Library unloading | Post | All |
| Breakpoint | Breakpoint hit | N/A | All |
| Signal | Signal received | N/A | Linux, FreeBSD |
| RPC | Remote procedure call | N/A | All |

Events can be synchronous (blocking) or asynchronous (non-blocking), and many events have "Pre" and "Post" variants that occur before and after the action, respectively.

Sources: [proccontrol/h/Event.h](), [proccontrol/h/EventType.h]()

## Thread Management

Thread management in Process Control handles the discovery, creation, and control of threads within target processes.

### Thread States and Transitions

```mermaid
stateDiagram-v2
    [*] --> neonatal: create/attach
    neonatal --> running: bootstrap
    running --> stopped: stop
    stopped --> running: continue
    running --> exited: exit
    stopped --> exited: exit
    exited --> [*]
```

Thread states include:
- **neonatal**: Thread is being initialized
- **running**: Thread is executing
- **stopped**: Thread is paused
- **exited**: Thread has terminated

Each thread maintains multiple state trackers:
- Generator state: State in the event generator
- Handler state: State in the event handler
- User state: State exposed to the user

Sources: [proccontrol/src/int_process.h]()

### Thread Operations

Process Control provides operations to:
- Get thread information (ID, LWP, state)
- Control thread execution (stop, continue)
- Access thread registers
- Perform thread-specific memory operations

Platform-specific implementations handle the details:
- Linux: Uses `ptrace` and optionally `thread_db` for thread operations
- Windows: Uses the Windows Debugging API
- FreeBSD: Uses `ptrace` and specialized thread tracking

Sources: [proccontrol/src/int_thread_db.C](), [dyninstAPI/src/unix.C]()

## Memory and Register Access

Process Control provides a unified interface for memory and register access across platforms.

### Memory Access

Memory operations include:
- Reading process memory (`readMem`)
- Writing process memory (`writeMem`)
- Allocating executable memory (`mallocExecMemory`)
- Freeing allocated memory (`freeExecMemory`)

Platform-specific implementations:
- Linux: `/proc/<pid>/mem` or `process_vm_readv`/`process_vm_writev`
- Windows: `ReadProcessMemory`/`WriteProcessMemory`
- FreeBSD: `ptrace` or `/proc/<pid>/mem`

Memory access is implemented through the `readMem` and `writeMem` methods [proccontrol/src/int_process.h:433-434]().

Sources: [proccontrol/src/int_process.h](), [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

### Register Access

Register operations include:
- Getting register values (`getRegister`)
- Setting register values (`setRegister`)
- Accessing special registers (PC, stack pointer)

Platform-specific implementations:
- Linux: `ptrace(PTRACE_GETREGS)`/`ptrace(PTRACE_SETREGS)`
- Windows: `GetThreadContext`/`SetThreadContext`
- FreeBSD: `ptrace(PT_GETREGS)`/`ptrace(PT_SETREGS)`

Register access is implemented through the `getRegister` and `setRegister` methods in the `Thread` class.

Sources: [proccontrol/src/linux.C](), [dyninstAPI/src/pdwinnt.C]()

## Platform-Specific Implementations

Process Control includes platform-specific implementations to handle the unique requirements of each supported operating system.

### Linux Implementation

```mermaid
graph TD
    linux_process["linux_process"]
    linux_thread["linux_thread"]
    GeneratorLinux["GeneratorLinux"]
    DecoderLinux["DecoderLinux"]
    
    subgraph "Linux OS Interfaces"
        ptrace["ptrace"]
        proc_fs["/proc filesystem"]
        thread_db["thread_db library"]
        signals["Signals (SIGSTOP, SIGTRAP)"]
    end
    
    linux_process --> ptrace
    linux_process --> proc_fs
    linux_process --> thread_db
    linux_thread --> ptrace
    linux_thread --> signals
    GeneratorLinux --> ptrace
    DecoderLinux --> signals
```

On Linux, Process Control uses:
- `ptrace` for basic process control (stop, continue, register access)
- `thread_db` library for thread tracking in multithreaded applications
- `/proc` filesystem for process information and memory access
- `SIGTRAP` breakpoints for various events (breakpoints, library loads)

The Linux implementation is primarily in the `linux_process` and `linux_thread` classes.

Key features:
- Thread tracking through `thread_db` or `/proc`
- Library load/unload detection via breakpoints
- Signal handling and forwarding

Sources: [proccontrol/src/linux.C](), [proccontrol/src/linux.h](), [dyninstAPI/src/linux.C]()

### Windows Implementation

```mermaid
graph TD
    windows_process["windows_process"]
    windows_thread["windows_thread"]
    GeneratorWindows["GeneratorWindows"]
    DecoderWindows["DecoderWindows"]
    
    subgraph "Windows OS Interfaces"
        debug_api["Windows Debug API"]
        process_api["Process API"]
        thread_api["Thread API"]
        mem_api["Memory API"]
    end
    
    windows_process --> debug_api
    windows_process --> process_api
    windows_thread --> thread_api
    windows_thread --> debug_api
    GeneratorWindows --> debug_api
    DecoderWindows --> debug_api
    windows_process --> mem_api
```

On Windows, Process Control uses:
- Windows Debugging API (`CreateProcess` with `DEBUG_PROCESS` flag)
- Process and Thread API functions
- Memory API functions (`ReadProcessMemory`, `WriteProcessMemory`)
- Debug registers for hardware breakpoints

The Windows implementation is primarily in the `windows_process` and `windows_thread` classes.

Key features:
- Exception-based debugging model
- DLL load/unload notifications via debugging events
- Thread creation/destruction events

Sources: [dyninstAPI/src/pdwinnt.C]()

### FreeBSD Implementation

The FreeBSD implementation is similar to Linux but with FreeBSD-specific adaptations:
- `ptrace` for basic process control
- Process filesystem for information
- Signal-based event handling
- Workarounds for FreeBSD-specific bugs and behaviors

The FreeBSD implementation is primarily in the `freebsd_process` and `freebsd_thread` classes.

Sources: [proccontrol/src/freebsd.C](), [proccontrol/src/freebsd.h]()

## Internal Design

The internal design of Process Control follows a layered approach with a clear separation of concerns:

```mermaid
classDiagram
    class Process {
        +create()
        +attach()
        +detach()
        +terminate()
        +continueExecution()
        +stopExecution()
    }
    
    class int_process {
        #plat_create()
        #plat_attach()
        #plat_detach()
        #plat_terminate()
        #readMem()
        #writeMem()
    }
    
    class linux_process {
        #plat_create()
        #plat_attach()
        #plat_detach()
        #plat_terminate()
        #readMem()
        #writeMem()
    }
    
    class Thread {
        +getThreadID()
        +getLWP()
        +stopThread()
        +continueThread()
    }
    
    class Event {
        +getEventType()
        +getProcess()
        +getThread()
        +getSyncType()
    }
    
    class Handler {
        +handleEvent()
        +getPriority()
    }
    
    Process --> int_process : implements
    int_process <|-- linux_process : extends
    int_process <|-- windows_process : extends
    int_process <|-- freebsd_process : extends
    
    Process "1" *-- "*" Thread : contains
    Event --> Process : references
    Event --> Thread : references
    Handler --> Event : processes
```

Key interfaces and classes:
- `int_process`: Defines the interface for platform-specific process implementations
- `int_thread`: Defines the interface for platform-specific thread implementations
- `Event`: Base class for all event types
- `Handler`: Base class for event handlers
- `Generator`: Base class for platform-specific event generators
- `Decoder`: Base class for platform-specific event decoders

The design uses several patterns:
- **Strategy Pattern**: Platform-specific classes implement interfaces defined by base classes
- **Observer Pattern**: Event handlers observe and respond to events
- **Factory Pattern**: Process and thread creation is handled by factory methods

Sources: [proccontrol/src/int_process.h](), [proccontrol/h/PCProcess.h]()

## Integration with Other Components

Process Control integrates with other Dyninst components:

1. **DyninstAPI**: Uses Process Control for process management and event handling
2. **SymtabAPI**: Used for symbol resolution and library information
3. **InstructionAPI**: Used for instruction decoding and breakpoint implementation

The Process Control subsystem provides the foundation for higher-level instrumentation capabilities in Dyninst, enabling other components to focus on their specific tasks while relying on Process Control for basic process interaction.

Sources: [dyninstAPI/src/linux.C](), [dyninstAPI/src/unix.C](), [dyninstAPI/src/pdwinnt.C]()

---

# Page: Process Creation and Attachment

# Process Creation and Attachment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/linux-x86.C](dyninstAPI/src/linux-x86.C)
- [dyninstAPI/src/linux.C](dyninstAPI/src/linux.C)
- [dyninstAPI/src/linux.h](dyninstAPI/src/linux.h)
- [dyninstAPI/src/pdwinnt.C](dyninstAPI/src/pdwinnt.C)
- [dyninstAPI/src/unix.C](dyninstAPI/src/unix.C)
- [proccontrol/h/Event.h](proccontrol/h/Event.h)
- [proccontrol/h/EventType.h](proccontrol/h/EventType.h)
- [proccontrol/h/PCErrors.h](proccontrol/h/PCErrors.h)
- [proccontrol/h/PCProcess.h](proccontrol/h/PCProcess.h)
- [proccontrol/h/PlatFeatures.h](proccontrol/h/PlatFeatures.h)
- [proccontrol/h/ProcessSet.h](proccontrol/h/ProcessSet.h)
- [proccontrol/src/event.C](proccontrol/src/event.C)
- [proccontrol/src/freebsd.C](proccontrol/src/freebsd.C)
- [proccontrol/src/freebsd.h](proccontrol/src/freebsd.h)
- [proccontrol/src/handler.C](proccontrol/src/handler.C)
- [proccontrol/src/int_event.h](proccontrol/src/int_event.h)
- [proccontrol/src/int_handler.h](proccontrol/src/int_handler.h)
- [proccontrol/src/int_process.h](proccontrol/src/int_process.h)
- [proccontrol/src/int_thread_db.C](proccontrol/src/int_thread_db.C)
- [proccontrol/src/int_thread_db.h](proccontrol/src/int_thread_db.h)
- [proccontrol/src/linux.C](proccontrol/src/linux.C)
- [proccontrol/src/linux.h](proccontrol/src/linux.h)
- [proccontrol/src/pcerrors.C](proccontrol/src/pcerrors.C)
- [proccontrol/src/process.C](proccontrol/src/process.C)
- [proccontrol/src/processplat.C](proccontrol/src/processplat.C)
- [proccontrol/src/procset.C](proccontrol/src/procset.C)
- [proccontrol/src/sysv.C](proccontrol/src/sysv.C)
- [proccontrol/src/sysv.h](proccontrol/src/sysv.h)

</details>



This document describes how Dyninst creates and attaches to processes for binary instrumentation. It covers both the high-level concepts and the implementation details of the process creation and attachment mechanisms. For information about modifying a process after attachment, see the Dynamic Instrumentation section [Dynamic Instrumentation](#5).

## Overview

Dyninst provides two primary methods to instrument a process:

1. **Process Creation**: Launching a new process under Dyninst's control
2. **Process Attachment**: Attaching to an already running process

Both mechanisms ultimately result in a controlled process with the Dyninst runtime library loaded, allowing for dynamic instrumentation.

```mermaid
flowchart TD
    subgraph "Process Creation & Attachment"
        A["User API\nBPatch"] --> B["Process Creation"]
        A --> C["Process Attachment"]
        B --> D["Process Control"]
        C --> D
        D --> E["Runtime Library\nInjection"]
        E --> F["Instrumentation\nReady"]
    end
```

Sources: [proccontrol/src/process.C:88-171](), [dyninstAPI/src/unix.C:57-99]()

## Core Abstractions

Dyninst uses several layers of abstractions to manage processes:

```mermaid
classDiagram
    class Process {
        +create()
        +attach()
        +detach()
        +terminate()
    }
    
    class int_process {
        -state
        -pid
        -executable
        +plat_create()
        +plat_attach()
        +waitfor_startup()
        +post_create()
        +post_attach()
    }
    
    class linux_process {
        +plat_create()
        +plat_attach()
    }
    
    class freebsd_process {
        +plat_create()
        +plat_attach()
    }
    
    class windows_process {
        +plat_create()
        +plat_attach()
    }
    
    Process --> int_process : implementation
    int_process <|-- linux_process : os-specific
    int_process <|-- freebsd_process : os-specific
    int_process <|-- windows_process : os-specific
```

- **Process**: Public API class exposed to users
- **int_process**: Internal implementation with platform-agnostic logic
- **OS-specific processes**: Platform-specific implementations

Sources: [proccontrol/src/int_process.h:254-416](), [proccontrol/src/linux.h:107-164](), [dyninstAPI/src/pdwinnt.C:63-150]()

## Process States

During creation and attachment, a process transitions through various states:

```mermaid
stateDiagram-v2
    [*] --> neonatal: create/attach
    neonatal --> neonatal_intermediate: initial setup
    neonatal_intermediate --> running: initialization complete
    running --> detached: detach
    running --> exited: exit/crash
    running --> errorstate: error
    neonatal --> errorstate: error
    neonatal_intermediate --> errorstate: error
    errorstate --> [*]
    detached --> [*]
    exited --> [*]
```

States defined in `int_process`:
- **neonatal**: Process just created or attached
- **neonatal_intermediate**: Transitional state
- **running**: Process fully initialized and ready for instrumentation
- **detached**: Process detached from Dyninst control
- **exited**: Process has terminated
- **errorstate**: Error occurred during operation

Sources: [proccontrol/src/int_process.h:325-333](), [proccontrol/src/process.C:116-129]()

## Process Creation

Process creation in Dyninst involves several steps:

```mermaid
sequenceDiagram
    participant User as User Code
    participant BPatch as BPatch API
    participant Creator as Process Creator
    participant OS as Operating System
    participant RT as Runtime Library
    participant Process as Target Process

    User->>BPatch: createProcess(executable, args)
    BPatch->>Creator: create()
    Creator->>OS: Platform-specific process creation
    OS-->>Creator: Child process created
    Creator->>Process: Load Dyninst runtime library
    Process->>RT: Initialize runtime
    RT-->>Process: Ready for instrumentation
    Process-->>Creator: Startup complete
    Creator-->>BPatch: Process ready
    BPatch-->>User: Return Process object
```

Key steps:
1. **Platform-specific creation**: Implemented by each OS-specific process class
2. **Runtime library injection**: Dyninst injects its runtime library into the target process
3. **Initialization**: Sets up data structures and prepares for instrumentation

Sources: [proccontrol/src/process.C:88-171](), [dyninstAPI/src/unix.C:338-432]()

### Runtime Library Management

A critical part of process creation is loading the Dyninst runtime library:

1. The path to the runtime library is determined:
   - Using environment variable `DYNINSTAPI_RT_LIB` if set
   - Using default locations and platform-specific naming conventions otherwise
   
2. For process creation, the library is preloaded using `LD_PRELOAD` on Unix systems

3. For process attachment, the library is dynamically injected

Sources: [dyninstAPI/src/unix.C:311-336](), [dyninstAPI/src/unix.C:338-432](), [dyninstAPI/src/linux-x86.C:190-268]()

## Process Attachment

Process attachment allows instrumenting already running processes:

```mermaid
sequenceDiagram
    participant User as User Code
    participant BPatch as BPatch API
    participant Attacher as Process Attacher
    participant OS as Operating System
    participant Target as Target Process
    participant RT as Runtime Library

    User->>BPatch: attachProcess(pid)
    BPatch->>Attacher: attach()
    Attacher->>OS: Platform-specific attach
    OS-->>Attacher: Process stopped
    Attacher->>Attacher: Discover threads
    loop For each thread
        Attacher->>OS: Attach to thread
    end
    Attacher->>Target: Inject runtime library
    Target->>RT: Initialize runtime
    RT-->>Target: Ready for instrumentation
    Target-->>Attacher: Initialization complete
    Attacher-->>BPatch: Process ready
    BPatch-->>User: Return Process object
```

Key steps:
1. **Platform-specific attachment**: Uses ptrace on Unix systems, debug APIs on Windows
2. **Thread discovery**: Finds and attaches to all threads in the process
3. **Runtime library injection**: Injects the Dyninst runtime library 
4. **Post-attachment processing**: Sets up breakpoints and other mechanisms

Sources: [proccontrol/src/process.C:265-568](), [proccontrol/src/linux.C:461-645]()

### Thread Attachment

Thread discovery and attachment is a key part of the attachment process:

```mermaid
flowchart TD
    A["Process Attachment"] --> B["Main Thread Attached"]
    B --> C["getThreadLWPs()"]
    C --> D["Discover All Threads"]
    D --> E{{"For Each Thread"}}
    E --> F["createThread()"]
    F --> G["plat_attach()"]
    G --> H["Handle Thread State"]
    H --> I["Setup Thread Control"]
```

1. After attaching to the main process, Dyninst discovers all existing threads
2. Each thread is attached to individually on platforms that require it
3. Thread state is captured and managed to ensure consistent behavior

Sources: [proccontrol/src/process.C:203-251](), [proccontrol/src/linux.C:461-535]()

## Platform-Specific Implementations

Dyninst supports multiple platforms with different implementations:

### Linux Implementation

On Linux, process creation and attachment use:
- ptrace for process control
- Thread management via thread_db or direct LWP operations
- LD_PRELOAD for runtime library loading
- Signal handling for synchronization

Sources: [proccontrol/src/linux.C:319-589](), [dyninstAPI/src/linux.C:105-400]()

### FreeBSD Implementation

Similar to Linux but with FreeBSD-specific:
- Thread management approach
- Signal handling differences
- Library loading adaptations

Sources: [proccontrol/src/freebsd.C:192-323](), [dyninstAPI/src/unix.C:57-99]()

### Windows Implementation

Windows uses different mechanisms:
- CreateProcess for creation
- Debug API for attachment
- DLL injection for runtime library loading
- Different thread handling approach

Sources: [dyninstAPI/src/pdwinnt.C:119-221](), [dyninstAPI/src/pdwinnt.C:232-268]()

## Runtime Library Functions

The Dyninst runtime library (`libdyninstAPI_RT.so` on Unix, similar DLL on Windows) provides critical functionality:

```mermaid
flowchart LR
    subgraph "Runtime Library Functions"
        A["Trampoline Management"] --- B["Memory Management"]
        B --- C["Signal Handling"]
        C --- D["Thread Support"]
        D --- E["Instrumentation Support"]
    end
```

The runtime library is injected into the target process and provides:
1. Support for instrumentation trampolines
2. Memory allocation for instrumentation code
3. Signal handling and coordination with the Dyninst controller
4. Thread awareness and synchronization

Sources: [dyninstAPI/src/unix.C:311-432](), [dyninstAPI/src/linux-x86.C:190-268]()

## Error Handling

Process creation and attachment can fail for various reasons:

| Error Type | Description | Common Causes |
|------------|-------------|---------------|
| `err_noproc` | Cannot find or create process | Invalid executable, permissions issues |
| `err_attached` | Already attached to process | Duplicate attachment attempt |
| `err_exited` | Process exited unexpectedly | Process terminated during operation |
| `err_internal` | Internal error | Various implementation issues |

The error information is stored in the Process object and can be retrieved via the API.

Sources: [proccontrol/src/process.C:95-103](), [proccontrol/src/process.C:184-201](), [proccontrol/h/PCErrors.h:1-100]()

## API Usage Examples

### Creating a Process

```cpp
BPatch bpatch;
char *argv[2];
argv[0] = "ls";
argv[1] = NULL;

// Create a new process
BPatch_process *proc = bpatch.processCreate("ls", argv);
if (!proc) {
    fprintf(stderr, "Failed to create process\n");
    return -1;
}
```

### Attaching to a Process

```cpp
BPatch bpatch;

// Attach to an existing process
BPatch_process *proc = bpatch.processAttach(pid);
if (!proc) {
    fprintf(stderr, "Failed to attach to process %d\n", pid);
    return -1;
}
```

Sources: [proccontrol/h/PCProcess.h:616-739]()

## Summary

Dyninst provides robust mechanisms for both creating new processes and attaching to existing ones. The implementation is platform-specific but provides a consistent API across all supported platforms. After a process is created or attached, it's ready for instrumentation operations described in other sections of the documentation.

Key points:
- Process creation launches a new process under Dyninst control
- Process attachment connects to an already running process
- Both mechanisms load the Dyninst runtime library
- Thread management is handled appropriately for each platform
- After creation or attachment, the process is ready for instrumentation

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/linux-x86.C](dyninstAPI/src/linux-x86.C)
- [dyninstAPI/src/linux.C](dyninstAPI/src/linux.C)
- [dyninstAPI/src/linux.h](dyninstAPI/src/linux.h)
- [dyninstAPI/src/pdwinnt.C](dyninstAPI/src/pdwinnt.C)
- [dyninstAPI/src/unix.C](dyninstAPI/src/unix.C)
- [proccontrol/h/Event.h](proccontrol/h/Event.h)
- [proccontrol/h/EventType.h](proccontrol/h/EventType.h)
- [proccontrol/h/PCErrors.h](proccontrol/h/PCErrors.h)
- [proccontrol/h/PCProcess.h](proccontrol/h/PCProcess.h)
- [proccontrol/h/PlatFeatures.h](proccontrol/h/PlatFeatures.h)
- [proccontrol/h/ProcessSet.h](proccontrol/h/ProcessSet.h)
- [proccontrol/src/event.C](proccontrol/src/event.C)
- [proccontrol/src/freebsd.C](proccontrol/src/freebsd.C)
- [proccontrol/src/freebsd.h](proccontrol/src/freebsd.h)
- [proccontrol/src/handler.C](proccontrol/src/handler.C)
- [proccontrol/src/int_event.h](proccontrol/src/int_event.h)
- [proccontrol/src/int_handler.h](proccontrol/src/int_handler.h)
- [proccontrol/src/int_process.h](proccontrol/src/int_process.h)
- [proccontrol/src/int_thread_db.C](proccontrol/src/int_thread_db.C)
- [proccontrol/src/int_thread_db.h](proccontrol/src/int_thread_db.h)
- [proccontrol/src/linux.C](proccontrol/src/linux.C)
- [proccontrol/src/linux.h](proccontrol/src/linux.h)
- [proccontrol/src/pcerrors.C](proccontrol/src/pcerrors.C)
- [proccontrol/src/process.C](proccontrol/src/process.C)
- [proccontrol/src/processplat.C](proccontrol/src/processplat.C)
- [proccontrol/src/procset.C](proccontrol/src/procset.C)
- [proccontrol/src/sysv.C](proccontrol/src/sysv.C)
- [proccontrol/src/sysv.h](proccontrol/src/sysv.h)

</details>



## Purpose and Scope

This document describes the event handling system in Dyninst's ProcControlAPI. The event handling system is responsible for detecting, processing, and responding to various occurrences in target processes, such as thread creation, process termination, breakpoint hits, and signal delivery. Events form the foundation of process control capabilities, enabling tools built on Dyninst to interact with and respond to changes in target processes.

For information about process creation and attachment, see [Process Creation and Attachment](#2.1). For information on dynamic instrumentation, see [Dynamic Instrumentation](#5).

## Event Architecture Overview

The event handling system in ProcControlAPI follows an architecture that separates event generation, decoding, and handling into distinct components. This separation allows the system to efficiently handle platform-specific details while presenting a uniform interface to users.

```mermaid
flowchart TD
    subgraph "Event Flow"
        A["OS Events"] --> B["Generator"]
        B --> C["ArchEvents"]
        C --> D["Decoder"]
        D --> E["Events"]
        E --> F["Handler"]
        F --> G["User Callbacks"]
    end

    subgraph "Component Types"
        H["Platform-specific\nImplementations"] --- I["Common Interface"]
    end

    A -.- H
    B -.- H
    C -.- H
    D -.- H
    E -.- I
    F -.- I
    G -.- I
```

Sources: [proccontrol/src/process.C:119-172](). [proccontrol/src/linux.C:152-201](). [proccontrol/src/handler.C:362-441]().

## Event Generation

Events in ProcControlAPI begin with platform-specific occurrences in the target process. These raw system events are captured and transformed into a standardized event representation.

### Generator Framework

The Generator is responsible for capturing low-level system events. The base Generator class defines the interface, while platform-specific implementations handle the details of interacting with the underlying OS.

```mermaid
classDiagram
    class Generator {
        <<abstract>>
        +getDefaultGenerator() Generator*
        +getEvent(bool block) ArchEvent*
        +initialize() bool
        +canFastHandle() bool
    }
    
    class GeneratorMT {
        +launch()
        -worker_func()
    }
    
    class GeneratorLinux {
        -generator_lwp int
        -generator_pid int
        +initialize() bool
        +getEvent(bool block) ArchEvent*
        +evictFromWaitpid()
    }
    
    class GeneratorFreeBSD {
        +initialize() bool
        +getEvent(bool block) ArchEvent*
    }
    
    Generator <|-- GeneratorMT
    GeneratorMT <|-- GeneratorLinux
    GeneratorMT <|-- GeneratorFreeBSD
```

Sources: [proccontrol/src/linux.C:124-146](). [proccontrol/src/freebsd.C:194-227]().

### Event Decoding

Once a low-level system event is captured, it must be decoded into a higher-level event that represents a meaningful occurrence in the target process. The Decoder is responsible for this transformation.

```mermaid
classDiagram
    class Decoder {
        <<abstract>>
        +getPriority() unsigned
        +decode(ArchEvent* ae, vector<Event::ptr>& events) bool
    }
    
    class DecoderLinux {
        +getPriority() unsigned
        +decode(ArchEvent* ae, vector<Event::ptr>& events) bool
        +adjustTrapAddr(Address addr, Architecture arch) Address
    }

    class DecoderFreeBSD {
        +getPriority() unsigned
        +decode(ArchEvent* ae, vector<Event::ptr>& events) bool
    }
    
    Decoder <|-- DecoderLinux
    Decoder <|-- DecoderFreeBSD
```

Sources: [proccontrol/src/linux.C:264-566](). [proccontrol/src/event.C:30-160]().

### Event Flow Example (Linux)

On Linux, the event generation and decoding process works as follows:

1. `GeneratorLinux::getEvent()` calls `waitpid()` to get notifications about process events
2. Creates an `ArchEventLinux` object from the `waitpid()` result
3. `DecoderLinux::decode()` transforms the `ArchEventLinux` into appropriate `Event` objects
4. Specific event types (e.g., breakpoints, thread creation) are determined based on signal numbers and other context

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Gen as GeneratorLinux
    participant Arch as ArchEventLinux
    participant Dec as DecoderLinux
    participant Evt as Event Objects
    
    OS->>Gen: waitpid() returns
    Gen->>Arch: create(pid, status)
    Arch->>Dec: decode(archEvent)
    Note over Dec: Examine status and context
    Dec->>Evt: create appropriate event(s)
```

Sources: [proccontrol/src/linux.C:156-200](). [proccontrol/src/linux.C:288-545]().

## Event Types

ProcControlAPI supports a rich set of event types, categorized based on their nature and the entity they pertain to.

### Event Hierarchy

```mermaid
classDiagram
    class Event {
        +getEventType() EventType
        +getThread() Thread::const_ptr
        +getProcess() Process::const_ptr
        +getSyncType() SyncType
        +name() string
        +subservientTo() weak_ptr
        +addSubservientEvent(Event::ptr)
    }
    
    class ProcessEvent {
        +getProcess() Process::const_ptr
    }
    
    class ThreadEvent {
        +getThread() Thread::const_ptr
    }
    
    class ExitEvent {
        +getExitCode() int
    }
    
    class CrashEvent {
        +getCrashSignal() int
    }
    
    class BreakpointEvent {
        +getBreakpoint() Breakpoint::const_ptr
        +getAddress() Address
    }
    
    class SignalEvent {
        +getSignal() int
    }
    
    class LibraryEvent {
        +getLibrary() Library::ptr
    }
    
    Event <|-- ProcessEvent
    Event <|-- ThreadEvent
    ProcessEvent <|-- ExitEvent
    ProcessEvent <|-- CrashEvent
    ThreadEvent <|-- BreakpointEvent
    ThreadEvent <|-- SignalEvent
    ProcessEvent <|-- LibraryEvent
```

Sources: [proccontrol/h/Event.h:124-556](). [proccontrol/src/event.C:62-156]().

### Common Event Types

| Event Type | Description | Trigger Mechanism |
|------------|-------------|-------------------|
| Exit | Process exit | Process termination |
| Crash | Process crash | Fatal signal |
| Fork | Process fork | fork() system call |
| Exec | Process image change | exec() system call |
| ThreadCreate | Thread creation | pthread_create() or similar |
| LWPCreate | Lightweight process creation | clone() system call |
| ThreadDestroy | Thread termination | pthread_exit() or similar |
| Breakpoint | Breakpoint hit | Software or hardware breakpoint |
| Signal | Signal delivery | Signal sent to process |
| Library | Library load/unload | Dynamic linker events |
| RPC | Remote procedure call completion | Instrumentation traps |

Sources: [proccontrol/h/EventType.h:43-80](). [proccontrol/src/linux.C:320-545]().

## Event Handling Mechanism

Once events are generated and decoded, they need to be handled appropriately. This is managed by the Handler framework.

### Handler Architecture

```mermaid
classDiagram
    class Handler {
        <<abstract>>
        +getName() string
        +getPriority() int
        +getEventTypesHandled(vector<EventType>&)
        +handleEvent(Event::ptr) bool
        +convertEventForCB(Event::ptr) Event::ptr
    }
    
    class HandlerPool {
        -handlers HandlerMap_t
        -proc int_process*
        +addHandler(Handler*)
        +handleEvent(Event::ptr) bool
        +curEvent() Event::ptr
        +markEventAsyncPending(Event::ptr)
        +clearEventAsync(Event::ptr)
    }
    
    class PCEventHandler {
        +shouldStopForSignal(int) bool
        +isCrashSignal(int) bool
        +isKillSignal(int) bool
        +isValidRTSignal(int, RTBreakpointVal, Address, int) bool
    }
    
    Handler <|-- PCEventHandler
```

Sources: [proccontrol/src/handler.C:56-69](). [proccontrol/src/handler.C:80-180](). [dyninstAPI/src/unix.C:205-271]().

### Event Handling Process

The event handling process involves several steps:

1. Events are passed to the `HandlerPool::handleEvent()` method
2. The pool organizes events and their subservient events
3. It then matches events to handlers that have registered for that event type
4. Handlers are called in priority order
5. If handlers modify process state, appropriate responses are generated
6. User callbacks may be triggered for relevant events

```mermaid
sequenceDiagram
    participant E as Event
    participant HP as HandlerPool
    participant H as Handlers
    participant UCB as User Callbacks
    
    E->>HP: handleEvent(event)
    HP->>HP: collect all subservient events
    loop For each handler
        HP->>H: handleEvent(event)
        H-->>HP: handling result
    end
    alt If callback required
        HP->>UCB: trigger callback
    end
```

Sources: [proccontrol/src/handler.C:362-441](). [proccontrol/src/int_handler.h:150-210]().

## Synchronous vs. Asynchronous Events

Events in ProcControlAPI can be either synchronous or asynchronous, which affects how they are processed and when control returns to the user.

### Synchronous Events

Synchronous events are processed immediately and block the calling thread until they are fully handled. These include:

- Breakpoint hits
- Thread creation/destruction
- Process exit
- Signal delivery

### Asynchronous Events

Asynchronous events are queued for later processing and allow the calling thread to continue execution. This includes events that:

- Have been explicitly marked as asynchronous
- Are triggered by background actions like library loading/unloading
- Result from delayed responses to operations

```mermaid
flowchart TD
    A["Event Occurs"] --> B{"Is Async?"}
    B -->|"Yes"| C["Queue for Later Processing"]
    B -->|"No"| D["Process Immediately"]
    C --> E["User Thread Continues"]
    C --> F["Handler Thread Processes Later"]
    D --> G["Block Until Completely Handled"]
    F --> H["Callback When Complete"]
    G --> I["Return to User"]
```

Sources: [proccontrol/src/handler.C:246-356](). [proccontrol/src/process.C:348-368]().

## The PCEventMuxer

The PCEventMuxer plays a crucial role in determining how events are processed in Dyninst, particularly whether to use breakpoints or callbacks for specific event types.

### Purpose and Function

The PCEventMuxer acts as an intermediary between low-level OS events and the higher-level event handling system. It makes decisions about:

1. Which event delivery mechanism to use for different event types
2. How to translate OS-specific events into the ProcControlAPI event model
3. When to invoke callbacks versus when to use breakpoints

### Breakpoint vs. Callback Decision Making

The PCEventMuxer uses two key methods to make these decisions:

- `useBreakpoint()`: Determines if a breakpoint should be used for an event type
- `useCallback()`: Determines if a callback should be used for an event type

The decision varies by platform and event type.

```mermaid
flowchart TD
    A["Event Type"] --> B{"Platform Check"}
    B -->|"Linux"| C["Linux Rules"]
    B -->|"FreeBSD"| D["FreeBSD Rules"]
    B -->|"Windows"| E["Windows Rules"]
    
    C --> F{"Event Time?"}
    F -->|"Pre"| G["Use Breakpoint for Fork/Exec"]
    F -->|"Post"| H["Use Callback for Fork/Exec/Exit"]
    
    E --> I{"Event Type?"}
    I -->|"Exit"| J["Use Callback if Pre"]
    I -->|"LWPDestroy"| K["Use Callback if Pre"]
```

Sources: [dyninstAPI/src/linux.C:152-181](). [dyninstAPI/src/pdwinnt.C:806-841](). [dyninstAPI/src/unix.C:205-272]().

### Platform-Specific Behavior

The behavior of the PCEventMuxer varies significantly across platforms:

#### Linux/Unix:
- Uses breakpoints for `Pre` events like Fork and Exec
- Uses callbacks for `Post` events and Exit events
- Special handling for SIGSTOP and standard breakpoint signals

#### Windows:
- Uses callbacks primarily
- Special handling for Exit and LWPDestroy events

This platform-specific approach ensures that events are handled in the most efficient way for each operating system while maintaining a consistent API for users.

Sources: [dyninstAPI/src/linux.C:152-181](). [dyninstAPI/src/pdwinnt.C:806-841](). [dyninstAPI/src/unix.C:205-272]().

## Event Handling in Action

To illustrate how all these components work together, let's examine a typical event handling scenario: a breakpoint hit in a Linux process.

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Gen as Generator
    participant Dec as Decoder
    participant Evt as Event Object
    participant HP as Handler Pool
    participant H as Handlers
    participant User as User Code
    
    OS->>Gen: SIGTRAP signal (breakpoint hit)
    Gen->>Gen: waitpid() returns with SIGTRAP
    Gen->>Dec: decode(ArchEvent with SIGTRAP)
    Dec->>Dec: Check PC, confirm breakpoint
    Dec->>Evt: Create BreakpointEvent
    Evt->>HP: Process event
    HP->>H: Find handlers for breakpoint
    loop For each handler
        HP->>H: handleEvent(breakpoint)
        H-->>HP: result
    end
    HP->>User: Callback if registered
```

Sources: [proccontrol/src/linux.C:544-566](). [proccontrol/src/handler.C:362-441]().

## Conclusion

The event handling system in Dyninst's ProcControlAPI provides a powerful and flexible architecture for responding to various occurrences in target processes. By separating event generation, decoding, and handling into distinct components, the system can efficiently manage platform-specific details while presenting a consistent interface to users.

Key features of the event handling system include:

1. Platform-independent event representations with platform-specific generation
2. Support for a wide range of event types, from process lifecycle to thread management
3. Flexible handling mechanisms through the Handler framework
4. Support for both synchronous and asynchronous event processing
5. The PCEventMuxer to optimize event delivery mechanisms

Together, these components form the foundation of Dyninst's process control capabilities, enabling sophisticated binary instrumentation and analysis tools.

Sources: [proccontrol/src/process.C:140-170](). [proccontrol/src/event.C:60-100](). [proccontrol/src/handler.C:360-440]().

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/Parsing.C](dyninstAPI/src/Parsing.C)
- [dyninstAPI/src/Parsing.h](dyninstAPI/src/Parsing.h)
- [parseAPI/h/CFG.h](parseAPI/h/CFG.h)
- [parseAPI/h/CFGFactory.h](parseAPI/h/CFGFactory.h)
- [parseAPI/h/CodeObject.h](parseAPI/h/CodeObject.h)
- [parseAPI/h/InstructionAdapter.h](parseAPI/h/InstructionAdapter.h)
- [parseAPI/h/ParseCallback.h](parseAPI/h/ParseCallback.h)
- [parseAPI/src/Block.C](parseAPI/src/Block.C)
- [parseAPI/src/CFGFactory.C](parseAPI/src/CFGFactory.C)
- [parseAPI/src/CFGModifier.C](parseAPI/src/CFGModifier.C)
- [parseAPI/src/CodeObject.C](parseAPI/src/CodeObject.C)
- [parseAPI/src/Function.C](parseAPI/src/Function.C)
- [parseAPI/src/IA_IAPI.C](parseAPI/src/IA_IAPI.C)
- [parseAPI/src/IA_IAPI.h](parseAPI/src/IA_IAPI.h)
- [parseAPI/src/IA_aarch64.C](parseAPI/src/IA_aarch64.C)
- [parseAPI/src/IA_aarch64.h](parseAPI/src/IA_aarch64.h)
- [parseAPI/src/IA_amdgpu.C](parseAPI/src/IA_amdgpu.C)
- [parseAPI/src/IA_amdgpu.h](parseAPI/src/IA_amdgpu.h)
- [parseAPI/src/IA_power.C](parseAPI/src/IA_power.C)
- [parseAPI/src/IA_power.h](parseAPI/src/IA_power.h)
- [parseAPI/src/IA_x86.C](parseAPI/src/IA_x86.C)
- [parseAPI/src/IA_x86.h](parseAPI/src/IA_x86.h)
- [parseAPI/src/InstructionAdapter.C](parseAPI/src/InstructionAdapter.C)
- [parseAPI/src/ParseCallback.C](parseAPI/src/ParseCallback.C)
- [parseAPI/src/ParseData.C](parseAPI/src/ParseData.C)
- [parseAPI/src/ParseData.h](parseAPI/src/ParseData.h)
- [parseAPI/src/Parser.C](parseAPI/src/Parser.C)
- [parseAPI/src/Parser.h](parseAPI/src/Parser.h)
- [parseAPI/src/ParserDetails.C](parseAPI/src/ParserDetails.C)
- [patchAPI/src/ParseCallback.C](patchAPI/src/ParseCallback.C)
- [symtabAPI/doc/API/Symtab/Symtab.tex](symtabAPI/doc/API/Symtab/Symtab.tex)
- [symtabAPI/h/LineInformation.h](symtabAPI/h/LineInformation.h)
- [symtabAPI/h/Module.h](symtabAPI/h/Module.h)
- [symtabAPI/h/RangeLookup.h](symtabAPI/h/RangeLookup.h)
- [symtabAPI/h/Symbol.h](symtabAPI/h/Symbol.h)
- [symtabAPI/h/Symtab.h](symtabAPI/h/Symtab.h)
- [symtabAPI/src/LineInformation.C](symtabAPI/src/LineInformation.C)
- [symtabAPI/src/Module.C](symtabAPI/src/Module.C)
- [symtabAPI/src/Object-elf.C](symtabAPI/src/Object-elf.C)
- [symtabAPI/src/Object-elf.h](symtabAPI/src/Object-elf.h)
- [symtabAPI/src/Object-nt.C](symtabAPI/src/Object-nt.C)
- [symtabAPI/src/Object-nt.h](symtabAPI/src/Object-nt.h)
- [symtabAPI/src/Object.C](symtabAPI/src/Object.C)
- [symtabAPI/src/Object.h](symtabAPI/src/Object.h)
- [symtabAPI/src/Symbol.C](symtabAPI/src/Symbol.C)
- [symtabAPI/src/Symtab-edit.C](symtabAPI/src/Symtab-edit.C)
- [symtabAPI/src/Symtab-lookup.C](symtabAPI/src/Symtab-lookup.C)
- [symtabAPI/src/Symtab.C](symtabAPI/src/Symtab.C)
- [symtabAPI/src/emitElf.C](symtabAPI/src/emitElf.C)
- [symtabAPI/src/emitElf.h](symtabAPI/src/emitElf.h)

</details>



Binary Analysis in Dyninst refers to the system's core capabilities for extracting, analyzing, and interpreting information from binary executable files. This fundamental subsystem provides the foundation for higher-level operations like instrumentation, modification, and analysis of binaries without requiring source code.

The binary analysis system in Dyninst focuses on parsing binary file formats, extracting symbol information, identifying code regions, building control flow graphs, and analyzing instructions across multiple architectures. For information about applying binary analysis to perform instrumentation, see [Dynamic Instrumentation](#5).

## System Architecture

The binary analysis system consists of three primary interacting components:

```mermaid
graph TD
    subgraph "Binary Analysis System"
        symtab["SymtabAPI
        (Binary Format Parsing)"]
        parse["ParseAPI
        (Control Flow Analysis)"]
        insn["InstructionAPI
        (Instruction Decoding)"]
        
        symtab --> parse
        parse --> insn
        symtab --> insn
    end
    
    subgraph "External Data"
        binary[("Binary Files
        (ELF, PE)")]
        symbols[("Symbol Information")]
        regions[("Code/Data Regions")]
    end
    
    binary --> symtab
    symtab --> symbols
    symtab --> regions
    
    regions --> parse
    symbols --> parse
    
    parse --> cfg[("Control Flow Graphs")]
    insn --> instrs[("Decoded Instructions")]
```

Sources: [symtabAPI/h/Symtab.h:30-562](), [parseAPI/src/Parser.C:30-185](), [symtabAPI/src/Object-elf.C:30-895]()

## Symbol Table Analysis (SymtabAPI)

The SymtabAPI component is responsible for parsing binary files, extracting symbol information, and providing access to the program's structure. It serves as the foundation for binary analysis by identifying code and data regions in the binary.

### Key Classes and Relationships

```mermaid
classDiagram
    class Symtab {
        -Object* obj_private
        -vector~Function*~ everyFunction
        -vector~Variable*~ everyVariable
        +findSymbol()
        +findFunction()
        +findVariable()
        +getAllRegions()
        +getCodeRegions()
        +getDataRegions()
    }
    
    class Object {
        <<abstract>>
        +getArch()
        +isExecutable()
        +isSharedLibrary()
    }
    
    class ObjectELF {
        -Elf_X* elfHdr
        -vector~Region*~ regions_
        +parseFileLineInfo()
        +parseTypeInfo()
    }
    
    class ObjectPE {
        -HANDLE hProc
        +parseFileLineInfo()
        +parseTypeInfo()
    }
    
    class Region {
        -string name_
        -Address dataOffset_
        -unsigned dataSize_
        -RegionType rType_
        +getMemOffset()
        +getMemSize()
    }
    
    class Module {
        -string fileName_
        -supportedLanguages language_
        +findSymbol()
        +getAllSymbols()
    }
    
    Object <|-- ObjectELF
    Object <|-- ObjectPE
    Symtab o-- Object
    Symtab o-- "1..*" Region
    Symtab o-- "1..*" Module
    Module o-- "0..*" Symbol
```

Sources: [symtabAPI/h/Symtab.h:75-560](), [symtabAPI/src/Object-elf.h:158-307](), [symtabAPI/h/Module.h:31-104]()

The `Symtab` class serves as the main interface for binary analysis, providing methods to access symbols, functions, variables, and memory regions within the binary file. It uses format-specific object implementations (`ObjectELF` and `ObjectPE`) to handle different binary formats.

### Binary Format Parsing

The binary parsing system supports multiple file formats:

| Format | Primary Class | Description |
|--------|---------------|-------------|
| ELF    | ObjectELF     | Handles Linux/Unix binaries, parses ELF headers, sections, and symbols |
| PE     | ObjectPE      | Handles Windows binaries, parses PE headers, sections, and symbols |

The parsing process involves:

1. Opening the binary file and mapping it into memory
2. Identifying the file format and creating the appropriate Object implementation
3. Parsing the file headers to locate sections and symbols
4. Building internal representations of regions, symbols, and other structures

```mermaid
flowchart TD
    A["Binary File"] --> B["MappedFile
    (Memory Mapping)"]
    B --> C{"Identify
    Format"}
    C -->|ELF| D["ObjectELF"]
    C -->|PE| E["ObjectPE"]
    
    D --> F["Parse ELF Headers"]
    E --> G["Parse PE Headers"]
    
    F --> H["Extract Sections"]
    G --> H
    
    H --> I["Create Regions"]
    I --> J["Extract Symbols"]
    J --> K["Build Symbol Tables"]
    K --> L["Parse Debug Info
    (if available)"]
```

Sources: [symtabAPI/src/Symtab.C:295-392](), [symtabAPI/src/Object-elf.C:330-895]()

## Binary Code Parsing (ParseAPI)

The ParseAPI component analyzes binary code to identify functions, basic blocks, and control flow relationships. It constructs Control Flow Graphs (CFGs) that represent the program's execution structure.

### ParseAPI Architecture

```mermaid
classDiagram
    class CodeObject {
        +parse()
        +findFunctionsByName()
        +findFunction()
        +cs() CodeSource*
    }
    
    class Parser {
        -CodeObject& _obj
        -ParseData* _parse_data
        +parse()
        +parse_at()
        -parse_frame()
    }
    
    class Function {
        -Address _start
        -string _name
        -vector~Block*~ _bmap
        +blocks()
        +entry()
        +callEdges()
    }
    
    class Block {
        -Address _start
        -Address _end
        -vector~Edge*~ _sources
        -vector~Edge*~ _targets
        +getInsns()
    }
    
    class Edge {
        -Block* _source
        -Block* _target
        -EdgeTypeEnum _type_enum
        +type()
        +src()
        +trg()
    }
    
    class InstructionAdapter {
        <<abstract>>
        +advance()
        +current()
        +isCall()
        +isReturn()
    }
    
    class IA_IAPI {
        +curInsn()
        +getInstruction()
    }
    
    class IA_x86 {
        +isThunk()
        +isTailCall()
    }
    
    CodeObject o-- Parser
    CodeObject o-- "0..*" Function
    Function o-- "1..*" Block
    Block o-- "0..*" Edge
    Edge --> Block
    InstructionAdapter <|-- IA_IAPI
    IA_IAPI <|-- IA_x86
    Parser ..> InstructionAdapter : uses
```

Sources: [parseAPI/h/CFG.h:30-560](), [parseAPI/src/Parser.h:30-102](), [parseAPI/src/IA_IAPI.C:30-175]()

### Parsing Process

The binary code parsing process follows these steps:

1. Identify function entry points (from symbol information or heuristics)
2. For each function, parse instructions and identify control flow
3. Construct basic blocks and connect them with edges to form the CFG
4. Analyze functions for additional properties (leaf functions, stack usage, etc.)

```mermaid
flowchart TD
    A["Identify Entry Points"] --> B["Create Initial Parse Frame"]
    B --> C["Parse Instructions"]
    C --> D{"Identify Control Flow"}
    
    D -->|"Call"| E["Create Call Edge"]
    D -->|"Jump"| F["Create Branch Edge"]
    D -->|"Conditional"| G["Create Conditional Edges"]
    D -->|"Return"| H["Create Return Edge"]
    
    E --> I["Process Next Block"]
    F --> I
    G --> I
    H --> I
    
    I --> J{"More Blocks?"}
    J -->|"Yes"| C
    J -->|"No"| K["Finalize Function CFG"]
```

Sources: [parseAPI/src/Parser.C:165-217](), [parseAPI/src/ParserDetails.C:50-120]()

## Instruction Analysis (InstructionAPI)

The instruction analysis component decodes machine instructions and provides architecture-independent representations for higher-level analysis. It handles details like operand extraction, control flow determination, and instruction semantics.

### Architecture Support

Dyninst supports multiple architectures through specialized instruction adapters:

```mermaid
classDiagram
    class IA_IAPI {
        <<abstract>>
        +curInsn()
        +getInstruction()
        +advance()
        +isCall()
        +isReturn()
    }
    
    class IA_x86 {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_power {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_aarch64 {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    class IA_amdgpu {
        +isThunk()
        +isTailCall()
        +isFrameSetupInsn()
    }
    
    IA_IAPI <|-- IA_x86
    IA_IAPI <|-- IA_power
    IA_IAPI <|-- IA_aarch64
    IA_IAPI <|-- IA_amdgpu
```

Sources: [parseAPI/src/IA_IAPI.C:104-131](), [parseAPI/src/IA_x86.C:58-68](), [parseAPI/src/IA_power.C:30-60]()

## Integration and Workflow

The following diagram illustrates how the different components interact in a typical binary analysis workflow:

```mermaid
sequenceDiagram
    participant Client as Client Code
    participant Symtab as SymtabAPI
    participant ParseAPI as ParseAPI
    participant InsnAPI as InstructionAPI
    
    Client->>Symtab: openFile(binaryPath)
    Symtab->>Symtab: Parse binary format
    Symtab->>Symtab: Extract symbols & regions
    Symtab-->>Client: Symtab object
    
    Client->>ParseAPI: Create CodeObject(symtab)
    Client->>ParseAPI: parse()
    
    ParseAPI->>Symtab: Get function symbols
    Symtab-->>ParseAPI: Function entry points
    
    loop For each function
        ParseAPI->>ParseAPI: Create ParseFrame
        loop Until function fully parsed
            ParseAPI->>InsnAPI: Decode instruction
            InsnAPI-->>ParseAPI: Instruction info
            ParseAPI->>ParseAPI: Identify control flow
            ParseAPI->>ParseAPI: Create blocks & edges
        end
    end
    
    ParseAPI-->>Client: Parsed functions & CFGs
    
    Client->>ParseAPI: Access function CFGs
    Client->>ParseAPI: Analyze program structure
```

Sources: [parseAPI/src/Parser.C:165-268](), [symtabAPI/src/Symtab.C:295-431]()

## Key Features of the Binary Analysis System

### Symbol Table Access and Management

The SymtabAPI provides comprehensive access to symbol information:

```cpp
// Finding symbols by name
std::vector<Symbol *> symbols;
symtab->findSymbol(symbols, "main", Symbol::ST_FUNCTION);

// Finding functions
std::vector<Function *> functions;
symtab->findFunctionsByName(functions, "main");

// Getting code and data regions
std::vector<Region *> regions;
symtab->getCodeRegions(regions);
```

Sources: [symtabAPI/h/Symtab.h:139-146](), [symtabAPI/h/Symtab.h:162-169](), [symtabAPI/h/Symtab.h:194-197]()

### Control Flow Graph Analysis

The ParseAPI provides structures and algorithms for CFG analysis:

```cpp
// Creating a code object
CodeObject *co = new CodeObject(symtab);

// Parsing the code
co->parse();

// Finding functions
Function *main = co->findFunctionByName("main");

// Accessing blocks and edges
std::vector<Block *> blocks = main->blocks();
for (auto block : blocks) {
    // Analyze the block
    std::vector<Edge *> targets = block->targets();
    // ...
}
```

Sources: [parseAPI/h/CFG.h:139-190](), [parseAPI/src/Function.C:138-174]()

### Architecture-Specific Analysis

The InstructionAPI provides architecture-specific instruction analysis:

```cpp
// Getting instructions from a block
InstructionAdapter_t *adapter = InstructionAdapter_t::makeIA_IAPI(
    block->region()->getArch(),
    decoder,
    block->start(),
    block->obj(),
    block->region(),
    block->obj()->cs(),
    block);

// Analyzing instructions
while (adapter->getAddr() < block->end()) {
    Instruction curInsn = adapter->curInsn();
    
    // Check instruction properties
    if (adapter->isCall()) {
        // Handle call instruction
    }
    else if (adapter->isReturn()) {
        // Handle return instruction
    }
    
    adapter->advance();
}
```

Sources: [parseAPI/src/IA_IAPI.C:175-200](), [parseAPI/src/IA_x86.C:212-217]()

## Challenges and Considerations

Binary analysis faces several challenges:

1. **Indirect control flow**: Function pointers and indirect jumps are difficult to resolve statically
2. **Compiler optimizations**: Can obfuscate the original program structure
3. **Mixed code and data**: Distinguishing between code and data can be difficult
4. **Architecture-specific details**: Different calling conventions, instruction sets, etc.

The Dyninst binary analysis system addresses these challenges through:

- Heuristic-based approaches for indirect control flow
- Architecture-specific analyses for identifying function boundaries
- Symbol information and pattern matching for distinguishing code from data
- A modular design that supports multiple architectures and binary formats

Sources: [parseAPI/src/Parser.C:285-307](), [parseAPI/src/IA_x86.C:255-287]()

## Summary

The binary analysis system in Dyninst provides a comprehensive foundation for analyzing binary executable files. It offers:

- Binary format parsing for ELF and PE files
- Symbol table extraction and management
- Control flow graph construction and analysis
- Architecture-independent instruction decoding
- Support for multiple architectures and binary formats

These capabilities enable higher-level operations such as binary instrumentation, code modification, and program analysis without requiring source code access.

---

# Page: Symbol Table API

# Symbol Table API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/function.C](dyninstAPI/src/function.C)
- [dyninstAPI/src/function.h](dyninstAPI/src/function.h)
- [dyninstAPI/src/mapped_object.C](dyninstAPI/src/mapped_object.C)
- [dyninstAPI/src/mapped_object.h](dyninstAPI/src/mapped_object.h)
- [symtabAPI/doc/API/Symtab/Symtab.tex](symtabAPI/doc/API/Symtab/Symtab.tex)
- [symtabAPI/h/LineInformation.h](symtabAPI/h/LineInformation.h)
- [symtabAPI/h/Module.h](symtabAPI/h/Module.h)
- [symtabAPI/h/RangeLookup.h](symtabAPI/h/RangeLookup.h)
- [symtabAPI/h/Symbol.h](symtabAPI/h/Symbol.h)
- [symtabAPI/h/Symtab.h](symtabAPI/h/Symtab.h)
- [symtabAPI/src/LineInformation.C](symtabAPI/src/LineInformation.C)
- [symtabAPI/src/Module.C](symtabAPI/src/Module.C)
- [symtabAPI/src/Object-elf.C](symtabAPI/src/Object-elf.C)
- [symtabAPI/src/Object-elf.h](symtabAPI/src/Object-elf.h)
- [symtabAPI/src/Object-nt.C](symtabAPI/src/Object-nt.C)
- [symtabAPI/src/Object-nt.h](symtabAPI/src/Object-nt.h)
- [symtabAPI/src/Object.C](symtabAPI/src/Object.C)
- [symtabAPI/src/Object.h](symtabAPI/src/Object.h)
- [symtabAPI/src/Symbol.C](symtabAPI/src/Symbol.C)
- [symtabAPI/src/Symtab-edit.C](symtabAPI/src/Symtab-edit.C)
- [symtabAPI/src/Symtab-lookup.C](symtabAPI/src/Symtab-lookup.C)
- [symtabAPI/src/Symtab.C](symtabAPI/src/Symtab.C)
- [symtabAPI/src/emitElf.C](symtabAPI/src/emitElf.C)
- [symtabAPI/src/emitElf.h](symtabAPI/src/emitElf.h)

</details>



The Symbol Table API is a core component of the Dyninst system that provides comprehensive facilities for parsing, analyzing, and manipulating symbol information in binary files (executables, shared libraries, and object files). It serves as the foundation for binary instrumentation and analysis capabilities in Dyninst by providing access to symbols, functions, variables, and other program structures.

For information about binary instrumentation using these symbols, see [Dynamic Instrumentation](#5).

## Overview

The Symbol Table API allows users to:

- Parse binary files to extract symbol information
- Look up symbols, functions, and variables by name or address
- Access source line information for debugging
- Query and manipulate type information
- Modify and emit changed binaries

This API is implemented in the `SymtabAPI` namespace within Dyninst, with its core functionality centered around the `Symtab` class.

## Key Components

### Architecture Diagram

```mermaid
graph TD
    A["Symtab"] --> B["Symbol"]
    A --> C["Function"]
    A --> D["Variable"]
    A --> E["Module"]
    A --> F["Region"]
    E --> G["LineInformation"]
    C --> B
    D --> B
    B --> H["Type"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H component;
```

Sources: [symtabAPI/h/Symtab.h:77-113](), [symtabAPI/h/Symbol.h:36-39](), [symtabAPI/h/Module.h:31-54]()

### Core Classes

#### Symtab

`Symtab` serves as the primary interface to the Symbol Table API. It represents a binary file and provides methods to access all symbols, functions, variables, modules, and regions within that file.

```mermaid
classDiagram
    class Symtab {
        +openFile(string filename, def_t defensive_binary) static bool
        +findSymbol(vector<Symbol*>& ret, string name, ...) bool
        +findFunction(Function*& ret, string name, ...) bool
        +findVariable(Variable*& ret, string name, ...) bool
        +findRegion(Region*& ret, string name) bool
        +getSourceLines(vector<Statement::Ptr>& lines, Offset addr) bool
        +getAllModules(vector<Module*>& ret) bool
        +getAllSymbols(vector<Symbol*>& ret) bool
        +getAllFunctions(vector<Function*>& ret) bool
        +getAllVariables(vector<Variable*>& ret) bool
    }
```

Sources: [symtabAPI/h/Symtab.h:97-127](), [symtabAPI/h/Symtab.h:138-208]()

#### Symbol

`Symbol` represents a symbol in a binary file, which can correspond to functions, variables, or other named entities.

```mermaid
classDiagram
    class Symbol {
        +getMangledName() string
        +getPrettyName() string
        +getOffset() Offset
        +getType() SymbolType
        +getLinkage() SymbolLinkage
        +getVisibility() SymbolVisibility
        +getSize() unsigned
        +getRegion() Region*
        +getModule() Module*
    }
```

Sources: [symtabAPI/h/Symbol.h:50-200]()

#### Module

`Module` represents a compilation unit in the binary, typically corresponding to a source file.

```mermaid
classDiagram
    class Module {
        +fileName() string
        +fullName() string
        +language() supportedLanguages
        +getSourceLines(vector<Statement::Ptr>& lines, Offset addr) bool
        +getAddressRanges(vector<AddressRange>& ranges, string lineSource, unsigned lineNo) bool
        +findLocalVariable(vector<localVar*>& vars, string name) bool
    }
```

Sources: [symtabAPI/h/Module.h:54-90](), [symtabAPI/src/Module.C:63-106]()

#### Function

`Function` represents a function in the binary, providing access to function properties and associated symbols.

```mermaid
classDiagram
    class Function {
        +getName() string
        +getOffset() Offset
        +getSize() unsigned
        +getReturnType() Type*
        +getParams(vector<localVar*>& params) bool
        +getSymbols(vector<Symbol*>& syms) bool
        +getModule() Module*
    }
```

Sources: [symtabAPI/src/Symtab.C:542-555](), [symtabAPI/src/Function.C]()

#### Variable

`Variable` represents a variable in the binary, including global, local, and parameter variables.

```mermaid
classDiagram
    class Variable {
        +getName() string
        +getOffset() Offset
        +getSize() unsigned
        +getType() Type*
        +getSymbols(vector<Symbol*>& syms) bool
        +getModule() Module*
    }
```

Sources: [symtabAPI/src/Symtab.C:647-702]()

#### Region

`Region` represents a section or segment of the binary file.

```mermaid
classDiagram
    class Region {
        +getRegionName() string
        +getMemOffset() Offset
        +getDiskOffset() Offset
        +getMemSize() unsigned
        +getDiskSize() unsigned
        +getRegionType() RegionType
        +getPermissions() perm_t
        +getRegionNumber() unsigned
    }
```

Sources: [symtabAPI/src/Object-elf.C:214-266]()

## Usage Patterns

### Opening and Analyzing a Binary

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Symtab as "Symtab"
    participant Binary as "Binary File"
    
    Client->>Symtab: Symtab::openFile(filename)
    Symtab->>Binary: Read file
    Binary-->>Symtab: Raw binary data
    Symtab->>Symtab: Parse binary structure
    Symtab->>Symtab: Extract symbols and sections
    Symtab->>Symtab: Create symbol tables
    Symtab-->>Client: Symtab object
    Client->>Symtab: findFunction(), findSymbol(), etc.
    Symtab-->>Client: Requested data
```

Sources: [symtabAPI/src/Symtab.C:809-853]()

### Symbol Lookup Process

```mermaid
flowchart TD
    A["Start"] --> B["Specify lookup criteria"]
    B --> C["Call Symtab::findSymbol()"]
    C --> D["Check name type"]
    D -->|Mangled name| E1["Search mangled names"]
    D -->|Pretty name| E2["Search demangled names"]
    D -->|Typed name| E3["Search typed names"]
    E1 --> F["Filter by symbol type"]
    E2 --> F
    E3 --> F
    F --> G["Return matching symbols"]
```

Sources: [symtabAPI/src/Symtab-lookup.C:63-166]()

## Common Tasks

### Finding Functions by Name

```cpp
// Example: Find a function by name
Symtab *obj;
if (Symtab::openFile(obj, "/path/to/binary")) {
    vector<Function *> funcs;
    if (obj->findFunctionsByName(funcs, "main")) {
        // Process functions
    }
}
```

Sources: [symtabAPI/h/Symtab.h:162-166]()

### Working with Symbols

The Symbol Table API provides comprehensive capabilities for accessing various symbol types:

| Symbol Type | Description | Lookup Method |
|-------------|-------------|---------------|
| ST_FUNCTION | Function symbols | `findFunctionsByName()` |
| ST_OBJECT | Data object symbols | `findVariablesByName()` |
| ST_MODULE | Module/file symbols | Used internally |
| ST_SECTION | Section symbols | Used with regions |
| ST_NOTYPE | Symbols without a type | Filtered in search |
| ST_TLS | Thread-local storage | Treated as variables |
| ST_INDIRECT | Indirect function symbols | Found via functions |

Sources: [symtabAPI/src/Symbol.C](), [symtabAPI/h/Symbol.h:50-200]()

### Accessing Line Information

Line information provides a mapping between binary addresses and source code lines:

```cpp
// Get source lines for an address
vector<Statement::Ptr> lines;
obj->getSourceLines(lines, functionAddress);

// Get address ranges for a source line
vector<AddressRange> ranges;
obj->getAddressRanges(ranges, "myfile.cpp", 42);
```

Sources: [symtabAPI/src/Module.C:128-171](), [symtabAPI/h/Symtab.h:244-252]()

## Internal Structure

The Symbol Table API implementation relies on several key internal mechanisms:

### Symbol Information Collection

When a binary is parsed, the system extracts symbols from various sources:
- Symbol tables (.symtab, .dynsym)
- DWARF debug information
- Program headers and section headers

Symbols are then organized into efficient lookup structures for queries.

```mermaid
flowchart TD
    A["Binary File"] --> B["Parse ELF/PE Headers"]
    B --> C["Extract Symbol Tables"]
    B --> D["Parse DWARF (if present)"]
    B --> E["Analyze Sections"]
    C --> F["Create Symbol Objects"]
    D --> F
    E --> G["Create Region Objects"]
    F --> H["Build Lookup Tables"]
    G --> I["Associate Symbols with Regions"]
    H --> J["Final Symtab Object"]
    I --> J
```

Sources: [symtabAPI/src/Object-elf.C:436-895](), [symtabAPI/src/Symtab.C:447-483]()

### Symbol Aggregation

The Symbol Table API aggregates related symbols to form higher-level abstractions:

```mermaid
flowchart LR
    A["Raw Symbols"] --> B["Symbol Filtering"]
    B --> C["Create Aggregates"]
    C --> D1["Function Objects"]
    C --> D2["Variable Objects"]
    D1 --> E["Symbol Mapping Tables"]
    D2 --> E
```

Sources: [symtabAPI/src/Symtab.C:542-702]()

## Advanced Features

### Binary Rewriting

The Symbol Table API supports binary rewriting through:
- Adding new symbols and sections
- Modifying existing symbols
- Emitting updated binaries

Sources: [symtabAPI/src/emitElf.C:215-375](), [symtabAPI/h/Symtab.h:308-332]()

### Type Information

The API provides access to type information from the binary:
- Built-in types (int, char, etc.)
- User-defined types (structs, classes, etc.)
- Type relationships and hierarchies

Sources: [symtabAPI/src/Symtab.C:172-284](), [symtabAPI/h/Symtab.h:253-291]()

## Conclusion

The Symbol Table API provides a comprehensive foundation for binary analysis and instrumentation in Dyninst. Through its various components, it enables detailed inspection and modification of binary files, supporting higher-level instrumentation capabilities.

For applications of this API in binary instrumentation, see [Dynamic Instrumentation](#5) and [Advanced Features](#6).

---

# Page: DWARF Parsing

# DWARF Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [symtabAPI/doc/API/Symtab/Symtab.tex](symtabAPI/doc/API/Symtab/Symtab.tex)
- [symtabAPI/h/Aggregate.h](symtabAPI/h/Aggregate.h)
- [symtabAPI/h/Collections.h](symtabAPI/h/Collections.h)
- [symtabAPI/h/Function.h](symtabAPI/h/Function.h)
- [symtabAPI/h/LineInformation.h](symtabAPI/h/LineInformation.h)
- [symtabAPI/h/Module.h](symtabAPI/h/Module.h)
- [symtabAPI/h/RangeLookup.h](symtabAPI/h/RangeLookup.h)
- [symtabAPI/h/Region.h](symtabAPI/h/Region.h)
- [symtabAPI/h/Symbol.h](symtabAPI/h/Symbol.h)
- [symtabAPI/h/Symtab.h](symtabAPI/h/Symtab.h)
- [symtabAPI/h/Type.h](symtabAPI/h/Type.h)
- [symtabAPI/h/Variable.h](symtabAPI/h/Variable.h)
- [symtabAPI/src/Aggregate.C](symtabAPI/src/Aggregate.C)
- [symtabAPI/src/Collections.C](symtabAPI/src/Collections.C)
- [symtabAPI/src/Function.C](symtabAPI/src/Function.C)
- [symtabAPI/src/LineInformation.C](symtabAPI/src/LineInformation.C)
- [symtabAPI/src/Module.C](symtabAPI/src/Module.C)
- [symtabAPI/src/Object-elf.C](symtabAPI/src/Object-elf.C)
- [symtabAPI/src/Object-elf.h](symtabAPI/src/Object-elf.h)
- [symtabAPI/src/Object-nt.C](symtabAPI/src/Object-nt.C)
- [symtabAPI/src/Object-nt.h](symtabAPI/src/Object-nt.h)
- [symtabAPI/src/Object.C](symtabAPI/src/Object.C)
- [symtabAPI/src/Object.h](symtabAPI/src/Object.h)
- [symtabAPI/src/Region.C](symtabAPI/src/Region.C)
- [symtabAPI/src/Symbol.C](symtabAPI/src/Symbol.C)
- [symtabAPI/src/Symtab-edit.C](symtabAPI/src/Symtab-edit.C)
- [symtabAPI/src/Symtab-lookup.C](symtabAPI/src/Symtab-lookup.C)
- [symtabAPI/src/Symtab.C](symtabAPI/src/Symtab.C)
- [symtabAPI/src/Type.C](symtabAPI/src/Type.C)
- [symtabAPI/src/Variable.C](symtabAPI/src/Variable.C)
- [symtabAPI/src/dwarfWalker.C](symtabAPI/src/dwarfWalker.C)
- [symtabAPI/src/dwarfWalker.h](symtabAPI/src/dwarfWalker.h)
- [symtabAPI/src/emitElf.C](symtabAPI/src/emitElf.C)
- [symtabAPI/src/emitElf.h](symtabAPI/src/emitElf.h)

</details>



DWARF is a debugging data format used in ELF (Executable and Linkable Format) binaries to store information about program structure, types, functions, variables, and source code mappings. The Dyninst SymtabAPI provides comprehensive support for parsing and utilizing DWARF debug information to build a rich program representation that enables sophisticated binary analysis and instrumentation capabilities.

This page explains how Dyninst parses DWARF debug information, the core components involved, and how the parsed information integrates with the rest of the symbol table. For information about symbol table management in general, see [Symtab Overview](#1).

## DWARF Parsing Overview

The DWARF parsing subsystem is responsible for extracting debugging information from binaries and populating Dyninst's internal program representation. This includes:

- Type definitions and relationships
- Function information (names, parameters, return types, addresses)
- Variable information (names, types, locations)
- Source code line number mappings
- Inlined function information

```mermaid
flowchart TD
    subgraph "Input"
        binary["Binary with\nDWARF Debug Info"]
    end
    
    subgraph "DWARF Parsing Process"
        objectElf["ObjectELF"]
        dwarfWalker["DwarfWalker"]
        parseModule["Parse Modules"]
        parseDie["Parse DIEs\n(Debug Info Entries)"]
    end
    
    subgraph "Program Representation"
        modules["Modules"]
        types["Types"]
        functions["Functions"]
        variables["Variables"]
        lineInfo["Line Information"]
    end
    
    binary --> objectElf
    objectElf --> dwarfWalker
    dwarfWalker --> parseModule
    parseModule --> parseDie
    parseDie --> modules
    parseDie --> types
    parseDie --> functions
    parseDie --> variables
    parseDie --> lineInfo
```

Sources: [symtabAPI/src/dwarfWalker.C:110-126](), [symtabAPI/src/Object-elf.C:820-826]()

## Core Components

The DWARF parsing in Dyninst is built around several key components:

### DwarfWalker

The central class responsible for traversing the DWARF debug information and converting it into Dyninst's internal representation.

```mermaid
classDiagram
    class DwarfParseActions {
        +Symtab* symtab_
        +Module* mod_
        +Dwarf* dbg_
        +parse_int()
        +setFunc()
        +setEntry()
        +findType()
    }
    
    class DwarfWalker {
        +parse()
        +parseModule()
        +parseSubprogram()
        +parseVariable()
        +parseBaseType()
        +parseTypedef()
        +parseArray()
        +parseStructUnionClass()
        -name_ : string
        -current_cu_die : Dwarf_Die
        -modLow : Address
        -modHigh : Address
    }
    
    DwarfWalker --|> DwarfParseActions
```

Sources: [symtabAPI/src/dwarfWalker.h:60-95](), [symtabAPI/src/dwarfWalker.h:212-323]()

### Context Management

The DwarfWalker uses a context-based system to track the current state of parsing, including the current function, module, type, and other relevant information.

```mermaid
flowchart TD
    subgraph "Parsing Context"
        context["Context Stack"]
        currentDie["Current DIE"]
        currentFunc["Current Function"]
        currentModule["Current Module"]
        currentEnclosure["Current Type Enclosure"]
    end
    
    subgraph "Context Operations"
        push["push()"]
        pop["pop()"]
        setEntry["setEntry()"]
        setFunc["setFunc()"]
    end
    
    context --> currentDie
    context --> currentFunc
    context --> currentModule
    context --> currentEnclosure
    
    push --> context
    pop --> context
    setEntry --> currentDie
    setFunc --> currentFunc
```

Sources: [symtabAPI/src/dwarfWalker.h:99-169](), [symtabAPI/src/dwarfWalker.C:313-481]()

## DWARF Parsing Process

The DWARF parsing process follows a systematic approach to extracting information from the binary:

### 1. Initialization

When parsing begins, the system:
- Creates a DwarfWalker instance
- Sets up a parsing context
- Initializes type collections

### 2. Module and Compilation Unit Processing

The parser iterates through the compilation units in the DWARF information:

```mermaid
flowchart TD
    start["parse()"] --> findSig8["Find Type Signatures\nby SIG8"]
    findSig8 --> nextUnit["Iterate through\n.debug_types units"]
    nextUnit --> nextCU["Iterate through\n.debug_info units"]
    nextCU --> parseModules["Parse each module"]
    parseModules --> fixUnknowns["Fix unknown types"]
    fixUnknowns --> end["End"]
```

Sources: [symtabAPI/src/dwarfWalker.C:121-223]()

### 3. DIE Parsing

For each Debug Information Entry (DIE), the parser:
1. Identifies the DIE tag
2. Dispatches to the appropriate parsing function
3. Handles child and sibling relationships

```mermaid
flowchart TD
    parseInt["parse_int()"] --> findTag["Find DIE Tag"]
    findTag --> dispatchByTag{"Switch on\nDIE Tag"}
    dispatchByTag -->|"DW_TAG_subprogram"| parseSubprogram["Parse Function"]
    dispatchByTag -->|"DW_TAG_variable"| parseVariable["Parse Variable"]
    dispatchByTag -->|"DW_TAG_base_type"| parseBaseType["Parse Base Type"]
    dispatchByTag -->|"DW_TAG_structure_type\nDW_TAG_union_type\nDW_TAG_class_type"| parseStruct["Parse Struct/Union/Class"]
    dispatchByTag -->|"DW_TAG_typedef"| parseTypedef["Parse Typedef"]
    dispatchByTag -->|"Other tags"| parseOther["Parse Other DIEs"]
    
    parseSubprogram --> checkChildren{"Has Children?"}
    parseVariable --> checkChildren
    parseBaseType --> checkChildren
    parseStruct --> checkChildren
    parseTypedef --> checkChildren
    parseOther --> checkChildren
    
    checkChildren -->|"Yes"| parseChildren["Parse Children"]
    checkChildren -->|"No"| checkSiblings{"Parse Siblings?"}
    parseChildren --> checkSiblings
    
    checkSiblings -->|"Yes"| nextSibling["Get Next Sibling"]
    checkSiblings -->|"No"| endParse["End Parse"]
    
    nextSibling --> parseInt
```

Sources: [symtabAPI/src/dwarfWalker.C:313-481]()

## Type System Integration

DWARF debug information provides detailed type descriptions that Dyninst converts into its internal type system.

### Type Parsing

Different DWARF type tags are handled by specialized parsing functions:

- Base types (integers, floats, etc.)
- Typedef declarations
- Structures, unions, and classes
- Arrays and pointers
- Function types
- Enumerations

```mermaid
flowchart TD
    subgraph "DWARF Type Tags"
        baseType["DW_TAG_base_type"]
        typedef["DW_TAG_typedef"]
        struct["DW_TAG_structure_type"]
        union["DW_TAG_union_type"]
        class["DW_TAG_class_type"]
        array["DW_TAG_array_type"]
        pointer["DW_TAG_pointer_type"]
        enum["DW_TAG_enumeration_type"]
    end
    
    subgraph "Dyninst Type System"
        typeBase["typeScalar"]
        typeTypedef["typeTypedef"]
        typeStruct["typeStruct"]
        typeUnion["typeUnion"]
        typeClass["typeClass"]
        typeArray["typeArray"]
        typePointer["typePointer"]
        typeEnum["typeEnum"]
    end
    
    baseType --> typeBase
    typedef --> typeTypedef
    struct --> typeStruct
    union --> typeUnion
    class --> typeClass
    array --> typeArray
    pointer --> typePointer
    enum --> typeEnum
```

Sources: [symtabAPI/src/dwarfWalker.C:366-407](), [symtabAPI/h/Type.h:1-100]()

### Type Collections

Types are organized into collections associated with modules:

- Each module has a typeCollection
- Types are indexed by name and ID
- Cross-references between types are maintained

```mermaid
flowchart TD
    symtab["Symtab"]
    module["Module"]
    typeCollection["typeCollection"]
    typesByName["Types by Name"]
    typesById["Types by ID"]
    globalVars["Global Variables"]
    
    symtab --> module
    module --> typeCollection
    typeCollection --> typesByName
    typeCollection --> typesById
    typeCollection --> globalVars
```

Sources: [symtabAPI/src/Module.C:203-224](), [symtabAPI/src/dwarfWalker.C:201-223]()

## Function and Variable Information

DWARF provides detailed information about functions and variables, including their locations, types, and relationships.

### Function Parsing

Function information is extracted from subprogram DIEs:

```mermaid
flowchart TD
    parseSubprogram["parseSubprogram()"] --> ranges["Get Function Ranges"]
    ranges --> name["Find Function Name"]
    name --> returnType["Set Return Type"]
    returnType --> frameBase["Get Frame Base"]
    frameBase --> origin["Handle Abstract Origin"]
    origin --> spec["Handle Specification"]
    spec --> funcDone["Complete Function"]
```

Sources: [symtabAPI/src/dwarfWalker.C:605-714]()

### Inlined Functions

DWARF provides information about inlined functions, which Dyninst represents as a special function type:

```mermaid
flowchart TD
    inlined["DW_TAG_inlined_subroutine"] --> createInline["Create InlinedFunction"]
    createInline --> parent["Associate with Parent"]
    parent --> callsite["Parse Callsite Info"]
    callsite --> file["Set Source File"]
    file --> line["Set Line Number"]
```

Sources: [symtabAPI/src/dwarfWalker.C:484-508](), [symtabAPI/src/dwarfWalker.C:537-572]()

### Variable Parsing

Variables are extracted from variable DIEs, including their types and locations:

```mermaid
flowchart TD
    parseVariable["parseVariable()"] --> name["Get Variable Name"]
    name --> type["Find Variable Type"]
    type --> location["Decode Location"]
    location --> static["Check if Static"]
    static --> addVar["Add to Variable Collection"]
```

Sources: [symtabAPI/src/dwarfWalker.C:1-100]() (Note: The exact implementation details for variable parsing would be in this file)

## Line Number Information

DWARF includes mapping between machine code addresses and source code lines, which Dyninst extracts into a LineInformation structure.

### Line Information Parsing

```mermaid
flowchart TD
    buildSrcFiles["buildSrcFiles()"] --> parseLineInfo["parseLineInformation()"]
    parseLineInfo --> lineInfo["LineInformation"]
    lineInfo --> statements["Statement Map"]
    statements --> addr2line["Address to Line Mapping"]
    addr2line --> line2addr["Line to Address Mapping"]
```

Sources: [symtabAPI/src/dwarfWalker.C:285-305](), [symtabAPI/src/Module.C:143-201]()

## Integration with Symtab

The parsed DWARF information is integrated into the Symtab system to provide a comprehensive program representation.

```mermaid
flowchart TD
    symtab["Symtab"]
    objectElf["ObjectELF"]
    dwarfWalker["DwarfWalker"]
    
    subgraph "Program Representation"
        modules["Modules"]
        functions["Functions"]
        variables["Variables"]
        types["Types"]
        lineInfo["Line Information"]
    end
    
    symtab --> objectElf
    objectElf --> dwarfWalker
    dwarfWalker --> modules
    modules --> functions
    modules --> variables
    modules --> types
    modules --> lineInfo
    
    functions --> symtab
    variables --> symtab
    types --> symtab
    lineInfo --> symtab
```

Sources: [symtabAPI/src/Object-elf.C:396-397](), [symtabAPI/src/Module.C:143-201](), [symtabAPI/src/Symtab.C:903-1000]()

## DWARF Detection and Loading

The system first determines if DWARF debug information is present in the binary before attempting to parse it.

```mermaid
flowchart TD
    loaded_elf["loaded_elf()"] --> checkDebugSections{"Check for\n.debug_* sections"}
    checkDebugSections -->|"Present"| setDwarfDebugInfo["Set dwarvenDebugInfo = true"]
    checkDebugSections -->|"Not Present"| useAlt{"Check for\nDebug Link"}
    
    setDwarfDebugInfo --> processDwarf["Process DWARF\nwhen needed"]
    useAlt -->|"Found"| loadDebugFile["Load Separate\nDebug File"]
    useAlt -->|"Not Found"| noDebugInfo["No Debug Info"]
    
    loadDebugFile --> processDwarf
```

Sources: [symtabAPI/src/Object-elf.C:820-826]()

## Conclusion

The DWARF parsing subsystem in Dyninst provides a powerful foundation for extracting detailed program information from debug sections in binary files. This information is essential for enabling the advanced analysis and instrumentation capabilities that Dyninst offers.

The design uses a modular approach with dedicated components for each aspect of DWARF processing, ensuring that debug information is accurately translated into Dyninst's internal program representation. This enables features like binary analysis, instrumentation, stack walking, and type-aware manipulation of program elements.

---

# Page: Control Flow Graph Construction

# Control Flow Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/Parsing.C](dyninstAPI/src/Parsing.C)
- [dyninstAPI/src/Parsing.h](dyninstAPI/src/Parsing.h)
- [parseAPI/h/CFG.h](parseAPI/h/CFG.h)
- [parseAPI/h/CFGFactory.h](parseAPI/h/CFGFactory.h)
- [parseAPI/h/CodeObject.h](parseAPI/h/CodeObject.h)
- [parseAPI/h/InstructionAdapter.h](parseAPI/h/InstructionAdapter.h)
- [parseAPI/h/ParseCallback.h](parseAPI/h/ParseCallback.h)
- [parseAPI/src/Block.C](parseAPI/src/Block.C)
- [parseAPI/src/BoundFactCalculator.C](parseAPI/src/BoundFactCalculator.C)
- [parseAPI/src/BoundFactCalculator.h](parseAPI/src/BoundFactCalculator.h)
- [parseAPI/src/BoundFactData.C](parseAPI/src/BoundFactData.C)
- [parseAPI/src/BoundFactData.h](parseAPI/src/BoundFactData.h)
- [parseAPI/src/CFGFactory.C](parseAPI/src/CFGFactory.C)
- [parseAPI/src/CFGModifier.C](parseAPI/src/CFGModifier.C)
- [parseAPI/src/CodeObject.C](parseAPI/src/CodeObject.C)
- [parseAPI/src/Function.C](parseAPI/src/Function.C)
- [parseAPI/src/IA_IAPI.C](parseAPI/src/IA_IAPI.C)
- [parseAPI/src/IA_IAPI.h](parseAPI/src/IA_IAPI.h)
- [parseAPI/src/IA_aarch64.C](parseAPI/src/IA_aarch64.C)
- [parseAPI/src/IA_aarch64.h](parseAPI/src/IA_aarch64.h)
- [parseAPI/src/IA_amdgpu.C](parseAPI/src/IA_amdgpu.C)
- [parseAPI/src/IA_amdgpu.h](parseAPI/src/IA_amdgpu.h)
- [parseAPI/src/IA_power.C](parseAPI/src/IA_power.C)
- [parseAPI/src/IA_power.h](parseAPI/src/IA_power.h)
- [parseAPI/src/IA_x86.C](parseAPI/src/IA_x86.C)
- [parseAPI/src/IA_x86.h](parseAPI/src/IA_x86.h)
- [parseAPI/src/IndirectASTVisitor.C](parseAPI/src/IndirectASTVisitor.C)
- [parseAPI/src/IndirectASTVisitor.h](parseAPI/src/IndirectASTVisitor.h)
- [parseAPI/src/IndirectAnalyzer.C](parseAPI/src/IndirectAnalyzer.C)
- [parseAPI/src/IndirectAnalyzer.h](parseAPI/src/IndirectAnalyzer.h)
- [parseAPI/src/InstructionAdapter.C](parseAPI/src/InstructionAdapter.C)
- [parseAPI/src/JumpTableFormatPred.C](parseAPI/src/JumpTableFormatPred.C)
- [parseAPI/src/JumpTableFormatPred.h](parseAPI/src/JumpTableFormatPred.h)
- [parseAPI/src/JumpTableIndexPred.C](parseAPI/src/JumpTableIndexPred.C)
- [parseAPI/src/JumpTableIndexPred.h](parseAPI/src/JumpTableIndexPred.h)
- [parseAPI/src/ParseCallback.C](parseAPI/src/ParseCallback.C)
- [parseAPI/src/ParseData.C](parseAPI/src/ParseData.C)
- [parseAPI/src/ParseData.h](parseAPI/src/ParseData.h)
- [parseAPI/src/Parser.C](parseAPI/src/Parser.C)
- [parseAPI/src/Parser.h](parseAPI/src/Parser.h)
- [parseAPI/src/ParserDetails.C](parseAPI/src/ParserDetails.C)
- [parseAPI/src/SymbolicExpression.C](parseAPI/src/SymbolicExpression.C)
- [parseAPI/src/SymbolicExpression.h](parseAPI/src/SymbolicExpression.h)
- [patchAPI/src/ParseCallback.C](patchAPI/src/ParseCallback.C)

</details>



This document explains how ParseAPI constructs control flow graphs (CFGs), which represent the flow of execution in binary code. A CFG consists of basic blocks (linear sequences of instructions) connected by edges that represent possible control transfers between blocks.

For information about analyzing control flow in a previously constructed CFG, see [Advanced Features](#6). For details about direct versus indirect control flow, see [Indirect Control Flow Analysis](#6.2).

## Overview of CFG Construction

ParseAPI constructs control flow graphs incrementally through a process called recursive traversal. The parser starts at function entry points, follows control flow instructions, and builds a representation of all possible execution paths.

```mermaid
flowchart TD
    Start["Function Entry Point"] --> Parse["Parse Instructions"]
    Parse --> DetectCF["Detect Control Flow"]
    DetectCF --> CreateEdge["Create Edge to Target"]
    DetectCF --> End["End Current Block"]
    CreateEdge --> Parse
    End --> ResolveIndirect["Resolve Indirect Jumps"]
    ResolveIndirect --> CreateEdge
```

Sources: [parseAPI/src/Parser.C:165-185](), [parseAPI/src/Parser.C:196-228]()

## Core Components

The CFG structure is built from the following key components:

```mermaid
classDiagram
    class Block {
        +Address start()
        +Address end()
        +Address lastInsnAddr()
        +edgelist sources()
        +edgelist targets()
    }
    
    class Edge {
        +Block* src()
        +Block* trg()
        +EdgeTypeEnum type()
        +bool interproc()
        +bool sinkEdge()
    }
    
    class Function {
        +Address addr()
        +string name()
        +blocklist blocks()
        +Block* entry()
        +FuncReturnStatus retstatus()
    }
    
    Function "1" -- "*" Block: contains
    Block "1" -- "*" Edge: source
    Block "1" -- "*" Edge: target
```

### Block

A `Block` represents a basic block - a sequence of instructions with:
- A single entry point (first instruction)
- A single exit point (last instruction)
- No branch instructions except possibly at the exit

Blocks must not cross function boundaries, but functions can share blocks. Block boundaries are determined by:
- Control flow instructions (jumps, calls, returns)
- Targets of other control flow instructions
- Function entry points

Sources: [parseAPI/h/CFG.h:234-345](), [parseAPI/src/Block.C:45-65]()

### Edge

An `Edge` represents a possible control flow transfer between blocks. Each edge has:
- A source block
- A target block
- A type that indicates the nature of the control flow transfer

Edge types include:
- `CALL`: Function calls
- `CALL_FT`: Fall-through after a call
- `RET`: Function returns
- `COND_TAKEN`/`COND_NOT_TAKEN`: Conditional branch outcomes
- `DIRECT`: Unconditional intraprocedural jumps
- `INDIRECT`: Resolved indirect control flow (e.g., jump tables)
- `FALLTHROUGH`: Sequential flow between blocks
- `CATCH`: Exception handling edges

Sources: [parseAPI/h/CFG.h:75-150]()

### Function

A `Function` is a collection of blocks forming a cohesive unit. Functions possess:
- An entry block
- Return blocks
- Exit blocks
- Return status (returns normally, doesn't return, etc.)

Functions can share blocks with other functions when code is shared.

Sources: [parseAPI/h/CFG.h:379-836]()

## Parsing Process

The CFG construction is handled primarily by the `Parser` class, which follows this general algorithm:

1. Start with known function entry points (from symbols or hints)
2. Create a `ParseFrame` for each function to track parsing state
3. Parse instructions sequentially within each function
4. When control flow instructions are encountered:
   - End the current block
   - Create appropriate edges to target addresses
   - Create new blocks as needed
5. For each discovered block, recursively parse its targets
6. Handle special cases like:
   - Indirect jumps and jump tables
   - Function calls
   - Return instructions
   - Tail calls

Sources: [parseAPI/src/Parser.C:165-287](), [parseAPI/src/ParserDetails.C:396-473]()

### Parse Frames

Each function is parsed within a `ParseFrame`, which maintains:
- Function being parsed
- Current block
- Work queue of edges to process
- Status of the parsing process

Frames can be blocked waiting for other functions to be parsed, particularly when analyzing function return status.

```mermaid
flowchart TD
    subgraph "Parse Function"
        InitFrame["Initialize ParseFrame"] --> ProcessFirst["Process First Block"]
        ProcessFirst --> FetchWork["Get Next Work Element"]
        FetchWork --> CheckEdge{"Edge Type?"}
        CheckEdge -->|"CALL"| HandleCall["Process Call"]
        CheckEdge -->|"RET"| HandleReturn["Process Return"]
        CheckEdge -->|"Other"| HandleEdge["Process Edge"]
        HandleCall --> FetchWork
        HandleReturn --> FetchWork
        HandleEdge --> FetchWork
        FetchWork -->|"No more work"| Finalize["Finalize Function"]
    end
```

Sources: [parseAPI/src/Parser.C:476-636](), [parseAPI/src/ParseData.h:65-197]()

## Edge Creation

Edge creation is a critical part of CFG construction. The process differs based on the instruction type:

### Call Instructions

For call instructions, the parser:
1. Creates a `CALL` edge to the target function
2. Creates a `CALL_FT` edge to the instruction after the call
3. Optionally parses the target function recursively
4. Updates information about function calls and returns

Sources: [parseAPI/src/ParserDetails.C:370-396](), [parseAPI/src/IA_IAPI.C:435-472]()

### Return Instructions

For return instructions, the parser:
1. Creates a `RET` edge to a sink block
2. Later links return edges to appropriate call fallthrough blocks
3. Updates function return status

Sources: [parseAPI/src/ParserDetails.C:347-363](), [parseAPI/src/Function.C:404-449]()

### Conditional Branches

For conditional branches, the parser:
1. Creates a `COND_TAKEN` edge to the target address
2. Creates a `COND_NOT_TAKEN` edge to the next instruction

Sources: [parseAPI/src/IA_IAPI.C:600-626]()

### Indirect Control Flow

Indirect control flow (jumps/calls with dynamic targets) requires sophisticated analysis:

```mermaid
flowchart TD
    Detect["Detect Indirect Jump/Call"] --> Analyze["Analyze Target Expression"]
    Analyze --> JumpTable{"Is Jump Table?"}
    JumpTable -->|"Yes"| Bounds["Determine Index Bounds"]
    JumpTable -->|"No"| Dynamic["Handle as Dynamic Target"]
    Bounds --> ReadTable["Read Jump Table Entries"]
    ReadTable --> CreateEdges["Create Edges to Targets"]
    Dynamic --> CreateSink["Create Edge to Sink Block"]
```

Sources: [parseAPI/src/IndirectAnalyzer.C:64-214](), [parseAPI/src/IA_IAPI.C:477-488]()

## Jump Table Analysis

One of the most complex aspects of CFG construction is analyzing jump tables. ParseAPI employs sophisticated techniques:

1. Symbolic evaluation to determine jump target expressions
2. Pattern recognition for common jump table formats
3. Dataflow analysis to determine index bounds
4. Memory reading to extract table entries

The jump table analyzer performs these steps:
1. Identify thunk calls that get the PC register
2. Build a control-flow aware slice of the code leading to the indirect jump
3. Recognize the jump table format from the slice
4. Identify the index variable and its bounds
5. Extract the jump targets from memory

Sources: [parseAPI/src/IndirectAnalyzer.C:312-359](), [parseAPI/src/BoundFactCalculator.C:12-157]()

## Handling Special Cases

### Tail Calls

Tail calls (jumps to functions) are distinguished from regular jumps using heuristics like:
- Jump to a known function entry
- Jump preceded by stack cleanup
- Jump to an address in a different region
- Jump as the only instruction in a function

Sources: [parseAPI/src/IA_x86.C:289-446](), [parseAPI/src/Function.C:835-936]() 

### Function Return Status

ParseAPI determines whether functions return normally using fixed-point iteration:
1. Trace all paths through the function
2. Mark functions with no return instructions as `NORETURN`
3. Handle cycles in the call graph by resolving dependencies

Sources: [parseAPI/src/Parser.C:699-810](), [parseAPI/src/Function.C:493-532]()

### Stack Tampering

For defensive parsing, ParseAPI analyzes whether functions tamper with the return address on the stack:
1. Slice the code to track stack operations
2. Determine if the return address is modified
3. Flag functions that corrupt the stack as not returning normally

Sources: [parseAPI/src/Function.C:587-707]()

## Implementation Details

### Architecture-Specific Handling

ParseAPI supports multiple architectures through adapter classes:
- `IA_x86` for x86/x86_64
- `IA_power` for PowerPC
- `IA_aarch64` for ARM64/AArch64
- `IA_amdgpu` for AMD GPUs

Each adapter implements architecture-specific analysis like:
- Instruction decoding
- Control flow target determination
- Tail call identification
- Stack frame analysis

Sources: [parseAPI/src/IA_IAPI.C:104-131](), [parseAPI/src/IA_x86.C:58-70]()

### Multi-threading Support

CFG construction leverages multi-threading for performance:
1. Functions can be parsed independently
2. Blocks within a function can be processed in parallel
3. Thread safety is ensured through locking mechanisms

Sources: [parseAPI/src/Parser.C:687-698](), [parseAPI/src/Parser.C:640-686]()

## Integration with CodeObject

The CFG construction is initiated by the `CodeObject` class, which:
1. Creates the parser
2. Provides function hints from symbols or annotations
3. Exposes interfaces for on-demand parsing
4. Manages the resulting CFG elements

Sources: [parseAPI/src/CodeObject.C:65-86](), [parseAPI/src/CodeObject.C:175-201]()

## Summary

ParseAPI's CFG construction is a complex process that involves:
1. Identifying function boundaries
2. Recognizing basic blocks
3. Creating appropriate control flow edges
4. Resolving indirect control flow
5. Handling special cases like tail calls and non-returning functions

This information provides the foundation for program analysis and instrumentation in the Dyninst framework.

Sources: [parseAPI/src/Parser.C:830-998](), [parseAPI/src/Function.C:835-998]()

---

# Page: Instruction Representation

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/h/dyn_regs.h](common/h/dyn_regs.h)
- [common/h/entryIDs.h](common/h/entryIDs.h)
- [common/h/mnemonics/ppc_entryIDs.h](common/h/mnemonics/ppc_entryIDs.h)
- [common/h/mnemonics/x86_entryIDs.h](common/h/mnemonics/x86_entryIDs.h)
- [common/src/arch-power.h](common/src/arch-power.h)
- [common/src/arch-x86.C](common/src/arch-x86.C)
- [common/src/arch-x86.h](common/src/arch-x86.h)
- [common/src/dyn_regs.C](common/src/dyn_regs.C)
- [dataflowAPI/src/RoseInsnFactory.C](dataflowAPI/src/RoseInsnFactory.C)
- [dataflowAPI/src/convertOpcodes.C](dataflowAPI/src/convertOpcodes.C)
- [dyninstAPI/src/BPatch_memoryAccessAdapter.C](dyninstAPI/src/BPatch_memoryAccessAdapter.C)
- [dyninstAPI/src/codegen-x86.C](dyninstAPI/src/codegen-x86.C)
- [instructionAPI/capstone/import_mnemonics.py](instructionAPI/capstone/import_mnemonics.py)
- [instructionAPI/capstone/ppc/mnemonics.py](instructionAPI/capstone/ppc/mnemonics.py)
- [instructionAPI/h/Instruction.h](instructionAPI/h/Instruction.h)
- [instructionAPI/h/InstructionDecoder.h](instructionAPI/h/InstructionDecoder.h)
- [instructionAPI/h/Operand.h](instructionAPI/h/Operand.h)
- [instructionAPI/h/Operation_impl.h](instructionAPI/h/Operation_impl.h)
- [instructionAPI/ppc_manual_parser.pl](instructionAPI/ppc_manual_parser.pl)
- [instructionAPI/src/Instruction.C](instructionAPI/src/Instruction.C)
- [instructionAPI/src/InstructionDecoder-aarch64.C](instructionAPI/src/InstructionDecoder-aarch64.C)
- [instructionAPI/src/InstructionDecoder-aarch64.h](instructionAPI/src/InstructionDecoder-aarch64.h)
- [instructionAPI/src/InstructionDecoder-power.C](instructionAPI/src/InstructionDecoder-power.C)
- [instructionAPI/src/InstructionDecoder-power.h](instructionAPI/src/InstructionDecoder-power.h)
- [instructionAPI/src/InstructionDecoder-x86.C](instructionAPI/src/InstructionDecoder-x86.C)
- [instructionAPI/src/InstructionDecoder.C](instructionAPI/src/InstructionDecoder.C)
- [instructionAPI/src/InstructionDecoderImpl.C](instructionAPI/src/InstructionDecoderImpl.C)
- [instructionAPI/src/InstructionDecoderImpl.h](instructionAPI/src/InstructionDecoderImpl.h)
- [instructionAPI/src/Operation.C](instructionAPI/src/Operation.C)
- [instructionAPI/src/aarch64_opcode_tables.C](instructionAPI/src/aarch64_opcode_tables.C)
- [instructionAPI/src/power_opcode_tables.C](instructionAPI/src/power_opcode_tables.C)
- [instructionAPI/src/test/aarch64.output](instructionAPI/src/test/aarch64.output)
- [instructionAPI/src/test/geninput.sh](instructionAPI/src/test/geninput.sh)
- [instructionAPI/src/test/input](instructionAPI/src/test/input)
- [instructionAPI/src/test/test_aarch64_decoder.C](instructionAPI/src/test/test_aarch64_decoder.C)
- [instructionAPI/src/test/test_aarch64_decoder_table.h](instructionAPI/src/test/test_aarch64_decoder_table.h)

</details>



## Purpose and Scope

The Instruction Representation system in Dyninst provides a comprehensive framework for representing, decoding, and analyzing machine instructions across multiple architectures. This component serves as the foundation for binary analysis, instrumentation, and modification capabilities in the Dyninst toolkit.

This page documents the core abstractions used to represent machine instructions, the architecture-specific decoders, and how these components work together to provide a unified interface for instruction manipulation. For specific architecture handling details, see [x86 Instruction Handling](#4.1) and [AArch64 Instruction Handling](#4.2).

## Core Abstraction Model

The Instruction Representation system is built around several key abstractions that together model machine instructions in a consistent way across different architectures.

```mermaid
classDiagram
    class Instruction {
        -Operation m_InsnOp
        -list~Operand~ m_Operands
        -raw_insn_T m_RawInsn
        -size_t m_size
        -bool m_Valid
        +getOperation() : Operation
        +getAllOperands() : vector~Operand~
        +getReadSet() : set~RegisterAST::Ptr~
        +getWriteSet() : set~RegisterAST::Ptr~
        +readsMemory() : bool
        +writesMemory() : bool
        +getControlFlowTarget() : Expression::Ptr
    }
    
    class Operation {
        -entryID operationID
        -prefixEntryID prefixID
        -Architecture archDecodedFrom
        +getID() : entryID
        +implicitReads() : registerSet
        +implicitWrites() : registerSet
        +format() : string
    }
    
    class Operand {
        -Expression::Ptr m_value
        -bool m_isRead
        -bool m_isWritten
        -bool m_isImplicit
        +getValue() : Expression::Ptr
        +isRead() : bool
        +isWritten() : bool
        +isImplicit() : bool
        +getReadSet() : set~RegisterAST::Ptr~
        +getWriteSet() : set~RegisterAST::Ptr~
    }
    
    class Expression {
        <<abstract>>
        +size() : size_t
        +eval() Result
        +bind() : Expression::Ptr
    }
    
    class InstructionDecoder {
        -InstructionDecoderImpl* m_impl
        +decode() : Instruction
        +getDecoder() : InstructionDecoderImpl*
    }
    
    class InstructionDecoderImpl {
        <<abstract>>
        -Architecture m_Arch
        +decodeOpcode() : void
        +decode() : Instruction
        +doDelayedDecode() : void
    }
    
    Instruction *-- Operation : contains
    Instruction *-- Operand : contains list of
    Operand *-- "1" Expression : contains
    InstructionDecoder *-- InstructionDecoderImpl : delegates to
    Expression <|-- RegisterAST
    Expression <|-- Immediate
    Expression <|-- BinaryFunction
    Expression <|-- Dereference
    InstructionDecoderImpl <|-- InstructionDecoder_x86
    InstructionDecoderImpl <|-- InstructionDecoder_power
    InstructionDecoderImpl <|-- InstructionDecoder_aarch64
```

Sources: [instructionAPI/h/Instruction.h](), [instructionAPI/src/Instruction.C](), [instructionAPI/h/Operation_impl.h](), [instructionAPI/src/Operation.C](), [instructionAPI/h/Operand.h](), [instructionAPI/h/InstructionDecoder.h](), [instructionAPI/src/InstructionDecoderImpl.h]()

### Key Components

1. **Instruction**: Represents a complete machine instruction with its operation, operands, and raw bytes.
   - Contains an `Operation` object representing the instruction's opcode
   - Contains a list of `Operand` objects for each instruction operand
   - Provides methods to query effects (register reads/writes, memory accesses)
   - Stores the raw instruction bytes

2. **Operation**: Represents an instruction's opcode and semantics.
   - Identified by an `entryID` that corresponds to a specific instruction mnemonic
   - Tracks architecture-specific information like instruction prefixes
   - Provides access to implicit register reads and writes

3. **Operand**: Represents a single operand of an instruction.
   - Contains an `Expression` that models the operand's value or effective address
   - Tracks whether the operand is read from, written to, or both
   - Identifies if the operand is explicit or implicit

4. **Expression**: Abstract base class for representing operand values and addressing modes.
   - Concrete subclasses include `RegisterAST`, `Immediate`, `BinaryFunction`, and `Dereference`
   - Provides a recursive structure to model complex expressions like memory addressing

5. **InstructionDecoder**: Factory for creating `Instruction` objects from raw bytes.
   - Architecture-specific implementations handle the decoding logic
   - Uses a factory pattern to create the appropriate decoder for a given architecture

Sources: [instructionAPI/h/Instruction.h](), [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoder.C](), [instructionAPI/h/InstructionDecoder.h]()

## Instruction Decoding Process

The instruction decoding process translates raw bytes from a binary into the structured representation provided by the `Instruction` class. This process is architecture-specific but follows a common overall pattern.

```mermaid
sequenceDiagram
    participant Client
    participant Decoder as InstructionDecoder
    participant ArchDecoder as Architecture-Specific Decoder
    participant Insn as Instruction
    
    Client->>Decoder: create(buffer, size, arch)
    Decoder->>ArchDecoder: create for architecture
    Client->>Decoder: decode()
    Decoder->>ArchDecoder: decode(buffer)
    
    ArchDecoder->>ArchDecoder: decode opcode
    ArchDecoder->>Insn: create instruction with operation
    ArchDecoder->>ArchDecoder: decode operands
    ArchDecoder->>Insn: add operands
    ArchDecoder-->>Decoder: return instruction
    Decoder-->>Client: return instruction
    
    Note over Client,Insn: Lazy operand decoding may occur later
    Client->>Insn: getAllOperands()
    Insn->>Decoder: decodeOperands()
    Decoder->>ArchDecoder: doDelayedDecode()
    ArchDecoder->>Insn: add operands
```

Sources: [instructionAPI/src/InstructionDecoder.C](), [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoderImpl.C]()

### Lazy Operand Decoding

Dyninst uses lazy decoding for instruction operands, meaning operands are not fully decoded until they are requested. This optimization improves performance when analyzing large binaries where not all instruction details are needed.

The decoding process includes:

1. **Initial Decoding**: Decodes only the opcode and instruction size
2. **Lazy Operand Decoding**: Decodes operands only when requested through methods like `getAllOperands()`
3. **Full Analysis**: Detailed information like register and memory access patterns is computed only when needed

Sources: [instructionAPI/src/Instruction.C:133-138](), [instructionAPI/src/InstructionDecoderImpl.C]()

## Architecture-Specific Decoders

The Instruction Representation system includes specialized decoders for different architectures, each implementing the complex logic required to decode that architecture's instruction set.

### x86/x86-64 Instruction Decoding

The x86 instruction decoder handles the complex variable-length instruction format of the x86 architecture family. The decoding process involves:

1. Prefix decoding (REX, VEX, segment overrides, etc.)
2. Opcode decoding through lookup tables
3. ModR/M and SIB byte parsing
4. Operand construction based on addressing modes

```mermaid
flowchart TD
    A["Start x86 Decoding"] --> B["Decode Prefixes"]
    B --> C["Decode Primary Opcode"]
    C --> D{"Has ModR/M?"}
    D -->|"Yes"| E["Decode ModR/M Byte"]
    E --> F{"Has SIB?"}
    F -->|"Yes"| G["Decode SIB Byte"]
    F -->|"No"| H["Create Operands"]
    G --> H
    D -->|"No"| H
    H --> I["Process Immediate Values"]
    I --> J["Apply Prefix Effects"]
    J --> K["Finalize Instruction"]
```

The x86 decoder contains specialized logic for:
- Handling variable-length instructions (1-15 bytes)
- Processing complex addressing modes
- Managing instruction prefixes that modify behavior
- Supporting both 32-bit and 64-bit modes

Sources: [instructionAPI/src/InstructionDecoder-x86.C](), [common/src/arch-x86.C:39-128](), [common/src/arch-x86.h]()

### AArch64 Instruction Decoding

The AArch64 decoder handles the fixed-length (4-byte) instruction format of the ARMv8 architecture. Key aspects include:

1. Field extraction from the 32-bit instruction word
2. Instruction classification based on field patterns
3. Operation identification through decode trees
4. Specialized handling for SIMD/vector instructions

The decoder uses bit field masks to identify instruction types and navigate decoding tables:

```mermaid
flowchart TD
    A["Start AArch64 Decoding"] --> B["Extract Fields from 32-bit Word"]
    B --> C["Identify Instruction Class"]
    C -->|"Branch"| D1["Decode Branch Operands"]
    C -->|"Data Processing"| D2["Decode Data Processing"]
    C -->|"Load/Store"| D3["Decode Memory Operands"]
    C -->|"SIMD/FP"| D4["Decode SIMD Operations"]
    D1 --> E["Create Instruction Object"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Process Operands"]
    F --> G["Finalize Instruction"]
```

Sources: [instructionAPI/src/InstructionDecoder-aarch64.C](), [instructionAPI/src/InstructionDecoder-aarch64.h](), [instructionAPI/src/aarch64_opcode_tables.C]()

### PowerPC Instruction Decoding

The PowerPC decoder handles the fixed-length (4-byte) instruction format of the PowerPC architecture. It includes specialized handling for:

1. Primary and extended opcodes
2. Register field extraction
3. SIMD/vector instruction variants
4. Condition register bit fields

Sources: [instructionAPI/src/InstructionDecoder-power.C](), [instructionAPI/src/InstructionDecoder-power.h](), [instructionAPI/src/power_opcode_tables.C](), [common/src/arch-power.h]()

## Expression Representation

Expressions are a key component of the instruction representation model, providing a way to represent complex operand values and addressing modes.

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +size() : size_t
        +eval() Result
        +bind() : Expression::Ptr
    }
    
    class RegisterAST {
        -MachRegister reg
        -unsigned int low
        -unsigned int high
        +getID() : MachRegister
        +format() : string
    }
    
    class Immediate {
        -Result value
        +getValue() : Result
        +format() : string
    }
    
    class BinaryFunction {
        -BinaryFunc_t func
        -Expression::Ptr lhs
        -Expression::Ptr rhs
        -Result_Type type
        +getLeftExpr() : Expression::Ptr
        +getRightExpr() : Expression::Ptr
        +format() : string
    }
    
    class Dereference {
        -Expression::Ptr addr
        -Result_Type type
        +getAddress() : Expression::Ptr
        +format() : string
    }
    
    Expression <|-- RegisterAST
    Expression <|-- Immediate
    Expression <|-- BinaryFunction
    Expression <|-- Dereference
```

The Expression hierarchy enables representation of:

1. **Registers**: Direct register references (e.g., RAX, XMM0)
2. **Immediate Values**: Constant values (e.g., 0x42)
3. **Memory References**: Dereferences of address expressions
4. **Complex Address Calculations**: Like base + index*scale + displacement

Examples of expressions include:
- `RAX` (RegisterAST)
- `0x1234` (Immediate)
- `[RBX + RCX*4 + 0x8]` (Dereference → BinaryFunction)
- `RAX + 8` (BinaryFunction)

Sources: [instructionAPI/src/Instruction.C](), [instructionAPI/src/InstructionDecoder-x86.C:147-183]()

## Instruction Categories and Properties

Dyninst classifies instructions into categories and provides methods to query their properties. These categories help in analysis by identifying instructions with specific behaviors.

### Key Instruction Properties

The `Instruction` class provides methods to query:

1. **Register Access**: Which registers are read and written
   - `getReadSet()` returns registers read by the instruction
   - `getWriteSet()` returns registers written by the instruction

2. **Memory Access**: Whether and how memory is accessed
   - `readsMemory()` checks if the instruction reads memory
   - `writesMemory()` checks if the instruction writes memory
   - `getMemoryReadOperands()` gets expressions for memory reads
   - `getMemoryWriteOperands()` gets expressions for memory writes

3. **Control Flow**: Information about instruction branching
   - `getControlFlowTarget()` returns the branch target if applicable
   - Categories identify different types of control flow instructions

4. **Instruction Categories**: Classification of instruction types
   - Control flow (jumps, calls, returns)
   - System calls
   - FPU operations
   - SIMD operations

Sources: [instructionAPI/src/Instruction.C:272-402](), [instructionAPI/h/InstructionCategories.h]()

## Integration with Dyninst Components

The Instruction Representation system serves as a foundation for other Dyninst components. It provides the detailed instruction information needed for binary analysis, instrumentation, and modification.

```mermaid
flowchart TD
    subgraph "Instruction Representation"
        IR["InstructionAPI"]
        Decoders["Architecture-Specific Decoders"]
    end
    
    subgraph "Binary Analysis"
        CFG["Control Flow Analysis"]
        DFA["Data Flow Analysis"]
        SA["Static Analysis"]
    end
    
    subgraph "Instrumentation"
        DP["DyninstAPI"]
        PA["PatchAPI"]
    end
    
    IR --- Decoders
    IR --> CFG
    IR --> DFA
    IR --> SA
    CFG --> DP
    DFA --> DP
    SA --> DP
    IR --> DP
    IR --> PA
```

Key integration points include:

1. **Control Flow Analysis**: Uses instruction decoding to identify branch targets and build control flow graphs
2. **Data Flow Analysis**: Uses register and memory access information to track data flows
3. **Instrumentation**: Uses instruction information to safely insert code and modify binaries
4. **Disassembly**: Provides disassembly information for user interfaces and debug output

Sources: [dyninstAPI/src/codegen-x86.C](), [dyninstAPI/src/BPatch_memoryAccessAdapter.C](), [dataflowAPI/src/RoseInsnFactory.C](), [dataflowAPI/src/convertOpcodes.C]()

## Usage Example

Below is a simplified example of how to use the Instruction Representation API to decode and analyze instructions:

```cpp
// Create a decoder for x86-64 architecture
InstructionDecoder decoder(rawBytes, size, Arch_x86_64);

// Decode an instruction
Instruction insn = decoder.decode();

// Check if it's valid
if (insn.isValid()) {
    // Get the operation
    Operation op = insn.getOperation();
    std::cout << "Instruction: " << op.format() << std::endl;
    
    // Get operands
    std::vector<Operand> operands = insn.getAllOperands();
    for (const Operand& operand : operands) {
        std::cout << "  Operand: " << operand.format() << std::endl;
        std::cout << "  Read: " << operand.isRead() << std::endl;
        std::cout << "  Written: " << operand.isWritten() << std::endl;
    }
    
    // Check memory access
    if (insn.readsMemory()) {
        std::set<Expression::Ptr> memReads;
        insn.getMemoryReadOperands(memReads);
        // Process memory reads
    }
    
    // Check register access
    std::set<RegisterAST::Ptr> regsRead, regsWritten;
    insn.getReadSet(regsRead);
    insn.getWriteSet(regsWritten);
    // Process register accesses
}
```

This example demonstrates the core workflow of:
1. Creating a decoder for a specific architecture
2. Decoding an instruction
3. Analyzing the instruction's operations and operands
4. Determining its effects on registers and memory

---

# Page: x86 Instruction Handling

# x86 Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/h/entryIDs.h](common/h/entryIDs.h)
- [common/h/mnemonics/ppc_entryIDs.h](common/h/mnemonics/ppc_entryIDs.h)
- [common/h/mnemonics/x86_entryIDs.h](common/h/mnemonics/x86_entryIDs.h)
- [common/src/arch-power.h](common/src/arch-power.h)
- [common/src/arch-x86.C](common/src/arch-x86.C)
- [common/src/arch-x86.h](common/src/arch-x86.h)
- [dataflowAPI/src/RoseInsnFactory.C](dataflowAPI/src/RoseInsnFactory.C)
- [dataflowAPI/src/convertOpcodes.C](dataflowAPI/src/convertOpcodes.C)
- [dyninstAPI/src/BPatch_memoryAccessAdapter.C](dyninstAPI/src/BPatch_memoryAccessAdapter.C)
- [dyninstAPI/src/codegen-x86.C](dyninstAPI/src/codegen-x86.C)
- [instructionAPI/capstone/import_mnemonics.py](instructionAPI/capstone/import_mnemonics.py)
- [instructionAPI/capstone/ppc/mnemonics.py](instructionAPI/capstone/ppc/mnemonics.py)
- [instructionAPI/h/Instruction.h](instructionAPI/h/Instruction.h)
- [instructionAPI/h/InstructionDecoder.h](instructionAPI/h/InstructionDecoder.h)
- [instructionAPI/h/Operand.h](instructionAPI/h/Operand.h)
- [instructionAPI/h/Operation_impl.h](instructionAPI/h/Operation_impl.h)
- [instructionAPI/ppc_manual_parser.pl](instructionAPI/ppc_manual_parser.pl)
- [instructionAPI/src/Instruction.C](instructionAPI/src/Instruction.C)
- [instructionAPI/src/InstructionDecoder-power.C](instructionAPI/src/InstructionDecoder-power.C)
- [instructionAPI/src/InstructionDecoder-power.h](instructionAPI/src/InstructionDecoder-power.h)
- [instructionAPI/src/InstructionDecoder-x86.C](instructionAPI/src/InstructionDecoder-x86.C)
- [instructionAPI/src/InstructionDecoder.C](instructionAPI/src/InstructionDecoder.C)
- [instructionAPI/src/Operation.C](instructionAPI/src/Operation.C)
- [instructionAPI/src/power_opcode_tables.C](instructionAPI/src/power_opcode_tables.C)

</details>



This document provides a detailed explanation of how Dyninst handles x86 and x86-64 instructions, including the decoding process, internal representation, and analysis capabilities. It covers the architecture-specific implementation for x86 instruction handling within the InstructionAPI component. For information about instruction handling on other architectures, see [AArch64 Instruction Handling](#4.2).

## Overview of x86 Instruction Handling

The x86 instruction handling subsystem is responsible for decoding raw machine code bytes into structured instruction representations that can be analyzed and manipulated by other parts of the Dyninst system. It handles the complexities of the x86 and x86-64 instruction sets, including variable-length instructions, multiple addressing modes, and instruction prefixes.

The primary components of the x86 instruction handling subsystem include:

1. **Instruction Decoder**: Parses raw bytes into structured instruction representations
2. **Instruction Representation**: Data structures that model decoded instructions
3. **Operation Semantics**: Representation of instruction operations and their effects
4. **Operand Handling**: Representation of instruction operands and their addressing modes
5. **Register Representation**: Modeling of registers and their relationships

Sources: [common/src/arch-x86.C:40-128](), [instructionAPI/src/InstructionDecoder-x86.C:30-129]()

## Instruction Decoding Process

The x86 instruction decoding process follows a structured approach to handle the complexity of the x86 instruction set architecture.

### Decoding Process Diagram

```mermaid
flowchart TD
    subgraph "Instruction Decoding Process"
        start["Start Decoding"] --> decode_prefixes["1. Decode Prefixes"]
        decode_prefixes --> decode_opcode["2. Decode Opcode & Find Instruction Entry"]
        decode_opcode --> determine_operands["3. Determine Operand Types"]
        determine_operands --> decode_operands["4. Decode Operands"]
        decode_operands --> create_instruction["5. Create Instruction Object"]
    end

    subgraph "Prefix Handling"
        decode_prefixes -.- handle_rex["Handle REX Prefix (64-bit)"]
        decode_prefixes -.- handle_vex["Handle VEX/EVEX Prefix (AVX)"]
        decode_prefixes -.- handle_size["Handle Size Override"]
        decode_prefixes -.- handle_segment["Handle Segment Override"]
    end

    subgraph "Opcode Tables"
        decode_opcode -.- one_byte["One-byte Opcode Table"]
        decode_opcode -.- two_byte["Two-byte Opcode Table (0F)"]
        decode_opcode -.- three_byte["Three-byte Opcode Table"]
        decode_opcode -.- groups["Opcode Group Tables"]
    end

    subgraph "Operand Decoding"
        decode_operands -.- modrm["Decode ModR/M Byte"]
        modrm --> sib["Decode SIB Byte (if needed)"]
        decode_operands -.- immediate["Decode Immediate Value"]
        decode_operands -.- displacement["Decode Displacement"]
        modrm -.- register["Register Operand"]
        modrm -.- memory["Memory Operand"]
    end
```

The instruction decoding process consists of several key steps:

1. **Decode Prefixes**: Identify and process instruction prefixes such as REX, VEX, segment overrides, and operand size overrides.
2. **Decode Opcode**: Determine the opcode and find the corresponding instruction entry in the opcode tables.
3. **Determine Operand Types**: Based on the instruction entry, determine the types of operands (registers, immediates, memory).
4. **Decode Operands**: Decode each operand, which may involve ModR/M byte, SIB byte, displacements, and immediates.
5. **Create Instruction**: Create an Instruction object with the decoded operation and operands.

Sources: [common/src/arch-x86.C:95-128](), [instructionAPI/src/InstructionDecoder-x86.C:129-182]()

### Prefix Handling

X86 instructions can have various prefixes that modify their behavior:

| Prefix Type | Purpose | Example Values |
|-------------|---------|----------------|
| REX Prefix | 64-bit extensions | 0x40-0x4F |
| VEX Prefix | AVX instructions | 0xC4, 0xC5 |
| EVEX Prefix | AVX-512 instructions | 0x62 |
| Segment Override | Change segment for memory access | 0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65 |
| Operand Size Override | Change operand size | 0x66 |
| Address Size Override | Change address size | 0x67 |
| Repeat Prefix | Repeat string operations | 0xF2, 0xF3 |

In the decoder, prefixes are identified at the beginning of the instruction and modify how subsequent bytes are interpreted.

Sources: [common/src/arch-x86.C:457-545](), [instructionAPI/src/InstructionDecoder-x86.C:143-146]()

### Opcode Tables

Dyninst uses a table-driven approach for decoding x86 instructions. The opcode value is used as an index into various opcode tables:

- **One-byte Opcode Table**: For instructions with a single-byte opcode
- **Two-byte Opcode Table**: For instructions that start with the 0x0F escape byte
- **Three-byte Opcode Table**: For instructions that start with 0x0F followed by 0x38 or 0x3A
- **Group Tables**: For opcodes that specify a group, with the specific instruction determined by the ModR/M byte
- **SSE Tables**: Special tables for SSE instructions

These tables contain `ia32_entry` structures that specify the instruction's properties, including its mnemonic, operand types, and semantic information.

Sources: [common/src/arch-x86.C:171-326]()

### ModR/M and SIB Byte Decoding

The ModR/M byte is a crucial part of many x86 instructions and specifies addressing modes and register operands:

```mermaid
flowchart TD
    modrm["ModR/M Byte"] --> mod["MOD (2 bits)<br>Addressing Mode"]
    modrm --> reg["REG (3 bits)<br>Register Operand"]
    modrm --> rm["R/M (3 bits)<br>Register or Memory"]

    mod --> |"00"| mode0["Base + Displacement (0)"]
    mod --> |"01"| mode1["Base + 8-bit Displacement"]
    mod --> |"10"| mode2["Base + 32-bit Displacement"]
    mod --> |"11"| mode3["Register-only Mode"]

    rm --> |"100 & MOD != 11"| sib["Use SIB Byte"]

    sib --> scale["SCALE (2 bits)<br>Scale Factor (1,2,4,8)"]
    sib --> index["INDEX (3 bits)<br>Index Register"]
    sib --> base["BASE (3 bits)<br>Base Register"]
```

The decoder extracts the ModR/M byte and uses it to determine:
- Whether operands are registers or memory references
- Which registers are used
- What addressing mode is used for memory operands
- Whether an SIB byte is present

The SIB (Scale-Index-Base) byte provides additional addressing flexibility, allowing for expressions like `base + (index * scale) + displacement`.

Sources: [instructionAPI/src/InstructionDecoder-x86.C:147-259]()

## Instruction Representation

After decoding, instructions are represented by a set of related classes that model their components and behavior.

### Class Structure Diagram

```mermaid
classDiagram
    class Instruction {
        -Operation m_InsnOp
        -list~Operand~ m_Operands
        -raw_insn_T m_RawInsn
        -size_t m_size
        -bool m_Valid
        +getOperation(): Operation
        +getAllOperands(): vector~Operand~
        +getReadSet(set~RegisterAST::Ptr~)
        +getWriteSet(set~RegisterAST::Ptr~)
        +readsMemory(): bool
        +writesMemory(): bool
        +getControlFlowTarget(): Expression::Ptr
        +format(Address): string
    }

    class Operation {
        -entryID operationID
        -prefixEntryID prefixID
        -Architecture archDecodedFrom
        -Result_Type addrWidth
        -registerSet otherRead
        -registerSet otherWritten
        +getID(): entryID
        +implicitReads(): registerSet
        +implicitWrites(): registerSet
        +format(): string
    }

    class Operand {
        -Expression::Ptr op_value
        -bool m_isRead
        -bool m_isWritten
        -bool m_isImplicit
        +getValue(): Expression::Ptr
        +isRead(): bool
        +isWritten(): bool
        +readsMemory(): bool
        +writesMemory(): bool
    }

    class Expression {
        <<abstract>>
        +getID(): ExpressionType
        +eval(): Result
        +bind(Expression::Ptr, Expression::Ptr): bool
        +getChildren(): vector~Expression::Ptr~
    }

    class RegisterAST {
        -MachRegister reg
        -unsigned int low
        -unsigned int high
        +getID(): ExpressionType
        +getRegister(): MachRegister
    }

    class Immediate {
        -Result val
        +getID(): ExpressionType
        +eval(): Result
    }

    class Dereference {
        -Expression::Ptr addr
        -Result_Type size
        +getID(): ExpressionType
        +getAddressExpression(): Expression::Ptr
    }

    class BinaryFunction {
        -Expression::Ptr lhs
        -Expression::Ptr rhs
        -binaryOperation_t op
        +getID(): ExpressionType
        +getLeftExpr(): Expression::Ptr
        +getRightExpr(): Expression::Ptr
    }

    Instruction "1" --> "1" Operation : contains
    Instruction "1" --> "0..*" Operand : contains
    Operand "1" --> "1" Expression : contains value
    Expression <|-- RegisterAST
    Expression <|-- Immediate
    Expression <|-- Dereference
    Expression <|-- BinaryFunction
    Dereference "1" --> "1" Expression : contains address
    BinaryFunction "1" --> "2" Expression : contains operands
```

The `Instruction` class is the central representation of a decoded instruction. It contains:
- An `Operation` that represents the instruction's operation (e.g., add, mov, jmp)
- A list of `Operand` objects representing the instruction's operands
- Raw bytes and size information
- Methods for analyzing the instruction's properties

Sources: [instructionAPI/h/Instruction.h:50-177](), [instructionAPI/src/Instruction.C:104-320]()

### Instruction Properties

The `Instruction` class provides various methods to analyze an instruction's properties:

1. **Register Read/Write Sets**: Determine which registers are read or written by the instruction
2. **Memory Access Analysis**: Determine if and how the instruction accesses memory
3. **Control Flow Analysis**: Determine if the instruction affects control flow and where it might transfer control to
4. **Operand Access Analysis**: Analyze how operands are accessed (read, written, both)

Example methods include:
- `getReadSet()` / `getWriteSet()`: Get sets of registers read or written
- `readsMemory()` / `writesMemory()`: Check if instruction accesses memory
- `getControlFlowTarget()`: Get the target of control flow instructions (jmp, call)
- `allowsFallThrough()`: Determine if execution can continue to the next instruction

Sources: [instructionAPI/src/Instruction.C:272-362](), [instructionAPI/src/Instruction.C:426-477]()

## Operand Handling

X86 instructions can have various types of operands, each with different addressing modes and properties.

### Operand Types and Addressing Modes

```mermaid
flowchart TD
    operand["X86 Operand"] --> register["Register Operand"]
    operand --> memory["Memory Operand"]
    operand --> immediate["Immediate Operand"]
    
    register --> gpr["General Purpose Register<br>(AL, EAX, RAX, etc.)"]
    register --> xmm["SIMD Register<br>(XMM0-XMM31)"]
    register --> segment["Segment Register<br>(CS, DS, SS, etc.)"]
    register --> control["Control Register<br>(CR0-CR7)"]
    
    memory --> direct["Direct Memory<br>[address]"]
    memory --> base["Base Register<br>[RAX]"]
    memory --> base_disp["Base+Displacement<br>[RAX+disp]"]
    memory --> sib["SIB Addressing<br>[RAX+RCX*scale+disp]"]
    memory --> rip["RIP-relative<br>[RIP+disp]"]
    
    immediate --> imm8["8-bit Immediate"]
    immediate --> imm16["16-bit Immediate"]
    immediate --> imm32["32-bit Immediate"]
    immediate --> imm64["64-bit Immediate"]
```

The `Operand` class represents an instruction operand with:
- An `Expression` representing the operand's value
- Flags indicating whether the operand is read, written, or both
- Methods for analyzing the operand's properties

Sources: [instructionAPI/h/Operand.h:46-109](), [common/src/arch-x86.h:579-589]()

### Expression Hierarchy

Operand values are represented by a hierarchy of Expression classes:

- **RegisterAST**: Represents a register operand
- **Immediate**: Represents an immediate (constant) value
- **Dereference**: Represents a memory dereference (address to be accessed)
- **BinaryFunction**: Represents a binary operation (e.g., addition, multiplication) on two expressions

This hierarchy allows for representing complex addressing modes like `[base + index*scale + displacement]` by composing expressions.

Sources: [instructionAPI/src/InstructionDecoder-x86.C:147-259]()

### ModR/M and SIB Expressions

The decoder constructs expression trees to represent complex addressing modes. For example, a memory operand using SIB addressing might be represented as:

```
Dereference
    |
BinaryFunction (PLUS)
    |
    |-- RegisterAST (base)
    |
    +-- BinaryFunction (MULTIPLY)
            |
            |-- RegisterAST (index)
            |
            +-- Immediate (scale)
```

The `makeModRMExpression()` and `makeSIBExpression()` methods in `InstructionDecoder_x86` handle the construction of these expression trees.

Sources: [instructionAPI/src/InstructionDecoder-x86.C:147-259]()

## Register Representation

X86 registers are represented by the `MachRegister` class, with specific register values defined in namespace hierarchies.

### Register Hierarchy

```mermaid
flowchart TD
    machReg["MachRegister"]
    
    machReg --> x86["x86 Registers"]
    machReg --> x86_64["x86_64 Registers"]
    
    x86 --> gpr32["32-bit GPRs<br>(eax, ebx, ecx, etc.)"]
    x86 --> gpr16["16-bit GPRs<br>(ax, bx, cx, etc.)"]
    x86 --> gpr8["8-bit GPRs<br>(al, bl, cl, etc.)"]
    x86 --> mm["MMX Registers<br>(mm0-mm7)"]
    x86 --> xmm32["XMM Registers<br>(xmm0-xmm7)"]
    
    x86_64 --> gpr64["64-bit GPRs<br>(rax, rbx, rcx, etc.)"]
    x86_64 --> extra_gprs["Extended GPRs<br>(r8-r15)"]
    x86_64 --> gpr32_64["32-bit GPRs<br>(eax, ebx, ecx, etc.)"]
    x86_64 --> gpr16_64["16-bit GPRs<br>(ax, bx, cx, etc.)"]
    x86_64 --> gpr8_64["8-bit GPRs<br>(al, bl, cl, etc.)"]
    x86_64 --> xmm64["XMM Registers<br>(xmm0-xmm15)"]
    x86_64 --> ymm["YMM Registers<br>(ymm0-ymm15)"]
    x86_64 --> zmm["ZMM Registers<br>(zmm0-zmm31)"]
```

Dyninst maintains separate namespaces for 32-bit (x86) and 64-bit (x86_64) registers, while also handling the relationships between different sizes of the same register (e.g., RAX, EAX, AX, AL all refer to parts of the same register).

Sources: [instructionAPI/src/InstructionDecoder-x86.C:405-535](), [common/src/arch-x86.h:438-533]()

### Register Tables

The decoder uses register tables to map register indices to actual register objects:

```
IntelRegTable[bank][index]
```

Where:
- `bank` identifies the register bank (e.g., 8-bit, 16-bit, 32-bit, 64-bit, XMM, YMM, etc.)
- `index` is the register index within that bank (0-7 for general-purpose registers)

REX prefixes in 64-bit mode can modify the register index and bank, allowing access to extended registers (R8-R15) and additional 8-bit registers.

Sources: [instructionAPI/src/InstructionDecoder-x86.C:438-562]()

## Integration with Dyninst System

The x86 instruction handling subsystem integrates with other components of Dyninst to provide comprehensive binary analysis and instrumentation capabilities.

### System Integration Diagram

```mermaid
flowchart TD
    insnAPI["InstructionAPI"]
    parseAPI["ParseAPI"]
    dyninstAPI["DyninstAPI"]
    symtabAPI["SymtabAPI"]
    
    insnAPI --> parseAPI
    insnAPI --> dyninstAPI
    
    subgraph "InstructionAPI Components"
        decoder["InstructionDecoder"]
        insn["Instruction"]
        op["Operation"]
        operand["Operand"]
        expr["Expression Classes"]
    end
    
    decoder --> insn
    insn --> op
    insn --> operand
    operand --> expr
    
    subgraph "ParseAPI Usage"
        cfgBuilder["Control Flow Graph Builder"]
        basicBlock["Basic Block Construction"]
        funcAnalysis["Function Boundary Analysis"]
    end
    
    insnAPI --> cfgBuilder
    decoder --> basicBlock
    insn --> funcAnalysis
    
    subgraph "DyninstAPI Usage"
        instrumentation["Instrumentation Point Selection"]
        codeGen["Code Generation"]
        analysis["Binary Analysis"]
    end
    
    insn --> instrumentation
    insn --> codeGen
    insn --> analysis
```

The x86 instruction handling in InstructionAPI is used by:

1. **ParseAPI**: For building control flow graphs and identifying function boundaries
2. **DyninstAPI**: For selecting instrumentation points and generating instrumentation code
3. **DataflowAPI**: For dataflow analysis based on instruction semantics

Sources: [dyninstAPI/src/codegen-x86.C:193-362](), [dataflowAPI/src/RoseInsnFactory.C:112-153]()

## Usage Examples

### Decoding an Instruction

```cpp
// Create a decoder for x86-64 architecture
InstructionDecoder decoder(codeBytes, codeSize, Arch_x86_64);

// Decode an instruction
Instruction insn = decoder.decode();

// Check if decoding was successful
if (insn.isValid()) {
    // Print the instruction
    std::cout << insn.format() << std::endl;
    
    // Get the operation
    Operation op = insn.getOperation();
    
    // Get operands
    std::vector<Operand> operands = insn.getAllOperands();
}
```

### Analyzing Instruction Properties

```cpp
// Check if instruction is a control flow instruction
if (insn.getCategory() == c_BranchInsn) {
    // Get control flow target
    Expression::Ptr target = insn.getControlFlowTarget();
    
    // Check if it's a conditional branch
    bool isConditional = !insn.allowsFallThrough();
}

// Check memory access
if (insn.readsMemory()) {
    // Get memory read operands
    std::set<Expression::Ptr> memReads;
    insn.getMemoryReadOperands(memReads);
}
```

### Examining Register Usage

```cpp
// Get registers read by the instruction
std::set<RegisterAST::Ptr> regsRead;
insn.getReadSet(regsRead);

// Get registers written by the instruction
std::set<RegisterAST::Ptr> regsWritten;
insn.getWriteSet(regsWritten);

// Print register names
for (const auto& reg : regsWritten) {
    std::cout << reg->getRegister().name() << std::endl;
}
```

Sources: [instructionAPI/src/Instruction.C:104-193](), [instructionAPI/src/Instruction.C:272-362]()

## Conclusion

The x86 instruction handling subsystem in Dyninst provides a comprehensive framework for decoding, representing, and analyzing x86 and x86-64 instructions. It handles the complex x86 instruction encoding, including prefixes, variable-length instructions, and multiple addressing modes, providing a clean, object-oriented representation that can be used by other components of the Dyninst system.

Key features include:
- Support for both 32-bit and 64-bit x86 instructions
- Handling of AVX and AVX-512 vector instructions
- Detailed operand and addressing mode analysis
- Register read/write set analysis
- Memory access analysis
- Control flow analysis

This subsystem is fundamental to Dyninst's ability to analyze and instrument x86 binaries, enabling a wide range of binary analysis and modification tasks.

---

# Page: AArch64 Instruction Handling

# AArch64 Instruction Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/h/dyn_regs.h](common/h/dyn_regs.h)
- [common/src/arch-aarch64.C](common/src/arch-aarch64.C)
- [common/src/arch-aarch64.h](common/src/arch-aarch64.h)
- [common/src/dyn_regs.C](common/src/dyn_regs.C)
- [dyninstAPI/src/RegisterConversion-aarch64.C](dyninstAPI/src/RegisterConversion-aarch64.C)
- [dyninstAPI/src/codegen-aarch64.C](dyninstAPI/src/codegen-aarch64.C)
- [dyninstAPI/src/codegen-aarch64.h](dyninstAPI/src/codegen-aarch64.h)
- [dyninstAPI/src/codegen-power.C](dyninstAPI/src/codegen-power.C)
- [dyninstAPI/src/codegen-power.h](dyninstAPI/src/codegen-power.h)
- [dyninstAPI/src/codegen-x86.h](dyninstAPI/src/codegen-x86.h)
- [dyninstAPI/src/emit-aarch64.C](dyninstAPI/src/emit-aarch64.C)
- [dyninstAPI/src/emit-aarch64.h](dyninstAPI/src/emit-aarch64.h)
- [dyninstAPI/src/inst-aarch64.C](dyninstAPI/src/inst-aarch64.C)
- [dyninstAPI/src/inst-aarch64.h](dyninstAPI/src/inst-aarch64.h)
- [dyninstAPI/src/registerSpace.C](dyninstAPI/src/registerSpace.C)
- [dyninstAPI/src/registerSpace.h](dyninstAPI/src/registerSpace.h)
- [instructionAPI/src/InstructionDecoder-aarch64.C](instructionAPI/src/InstructionDecoder-aarch64.C)
- [instructionAPI/src/InstructionDecoder-aarch64.h](instructionAPI/src/InstructionDecoder-aarch64.h)
- [instructionAPI/src/InstructionDecoderImpl.C](instructionAPI/src/InstructionDecoderImpl.C)
- [instructionAPI/src/InstructionDecoderImpl.h](instructionAPI/src/InstructionDecoderImpl.h)
- [instructionAPI/src/aarch64_opcode_tables.C](instructionAPI/src/aarch64_opcode_tables.C)
- [instructionAPI/src/test/aarch64.output](instructionAPI/src/test/aarch64.output)
- [instructionAPI/src/test/geninput.sh](instructionAPI/src/test/geninput.sh)
- [instructionAPI/src/test/input](instructionAPI/src/test/input)
- [instructionAPI/src/test/test_aarch64_decoder.C](instructionAPI/src/test/test_aarch64_decoder.C)
- [instructionAPI/src/test/test_aarch64_decoder_table.h](instructionAPI/src/test/test_aarch64_decoder_table.h)
- [proccontrol/src/arm_process.C](proccontrol/src/arm_process.C)
- [proccontrol/src/arm_process.h](proccontrol/src/arm_process.h)
- [proccontrol/src/loadLibrary/codegen-aarch64.C](proccontrol/src/loadLibrary/codegen-aarch64.C)
- [proccontrol/src/mmapalloc.C](proccontrol/src/mmapalloc.C)

</details>



This document provides a detailed overview of how the Dyninst system handles AArch64 instructions, specifically focusing on decoding, representation, and manipulation of AArch64 machine code. It covers the internal mechanisms that allow Dyninst to parse, analyze, and generate AArch64 instructions for binary analysis and instrumentation purposes.

## Architecture Overview

The AArch64 instruction handling in Dyninst consists of several interconnected components responsible for different aspects of instruction processing:

```mermaid
graph TD
    A["InstructionDecoder_aarch64"] --> B["Decoding Raw Instructions"]
    C["insnCodeGen"] --> D["Generating Machine Code"]
    E["EmitterAARCH64"] --> F["High-level Code Emission"]
    G["registerSpace"] --> H["Register Management"]
    
    B --> I["Instruction Object"]
    D --> J["Machine Code"]
    F --> D
    H --> F
    H --> D
```

Sources:
- [instructionAPI/src/InstructionDecoder-aarch64.h]()
- [instructionAPI/src/InstructionDecoder-aarch64.C]()
- [dyninstAPI/src/codegen-aarch64.h]()

## Instruction Representation and Decoding

AArch64 instructions in Dyninst are represented as 32-bit values. The `InstructionDecoder_aarch64` class is responsible for decoding these raw instruction bytes into meaningful instruction objects.

### Decoding Process

```mermaid
graph TD
    A["Raw Instruction Bytes"] --> B["InstructionDecoder_aarch64::decode()"]
    B --> C["Extract 32-bit Instruction Word"]
    C --> D["Identify Instruction Type via Bit Patterns"]
    D --> E["Extract Operands"]
    E --> F["Create Instruction Object"]
    F --> G["Return Decoded Instruction"]
```

The instruction decoder uses a pattern-matching approach with predefined macros to identify different instruction types:

```
#define IS_INSN_LOGICAL_SHIFT(I) (field<24, 28>(I) == 0x0A)
#define IS_INSN_ADDSUB_EXT(I) (field<24, 28>(I) == 0x0B && field<21, 21>(I) == 1)
#define IS_INSN_ADDSUB_SHIFT(I) (field<24, 28>(I) == 0x0B && field<21, 21>(I) == 0)
#define IS_INSN_ADDSUB_IMM(I) (field<24, 28>(I) == 0x11)
```

The `field<start, end>` template function extracts specific bit fields from the instruction word:

```cpp
template <int start, int end> int field(unsigned int raw) {
  return (raw >> (start) & (0xFFFFFFFF >> (31 - (end - start))));
}
```

Sources:
- [instructionAPI/src/InstructionDecoder-aarch64.C:31-247]()
- [instructionAPI/src/InstructionDecoder-aarch64.C:252-296]()

### Key Instruction Types

The decoder handles various instruction categories including:

| Category | Description | Identification Pattern |
|----------|-------------|------------------------|
| Arithmetic | Add, Subtract, Multiply, Divide | `IS_INSN_ADDSUB_IMM`, `IS_INSN_ADDSUB_SHIFT` |
| Logical | AND, OR, XOR, Bitfield operations | `IS_INSN_LOGICAL_SHIFT`, `IS_INSN_BITFIELD` |
| Branch | Conditional/Unconditional branches | `IS_INSN_B_UNCOND`, `IS_INSN_B_COND` |
| Memory | Load/Store instructions | `IS_INSN_LDST`, `IS_INSN_LD_LITERAL` |
| SIMD/FP | Vector and floating-point operations | `IS_INSN_SIMD_3SAME`, `IS_INSN_FP_DATAPROC_ONESRC` |

Sources:
- [instructionAPI/src/InstructionDecoder-aarch64.C:46-167]()
- [instructionAPI/src/aarch64_opcode_tables.C:33-223]()

## Code Generation

The code generation for AArch64 instructions is handled by the `insnCodeGen` class, which provides static methods for generating various types of machine code.

### Code Generation Flow

```mermaid
graph TD
    A["High-Level Operation Request"] --> B["Select Instruction Type"]
    B --> C["Create instruction Object"]
    C --> D["Set Opcode & Operand Bits"]
    D --> E["Generate Final Instruction"]
    E --> F["Write to Memory Buffer"]
```

For example, the process of generating a branch instruction involves:

```cpp
void insnCodeGen::generateBranch(codeGen &gen, long disp, bool link) {
    instruction insn;
    INSN_SET(insn, 26, 30, BOp);            // Set branch opcode
    INSN_SET(insn, 0, 25, disp >> 2);       // Set branch offset
    INSN_SET(insn, 31, 31, link ? 1 : 0);   // Set link bit if needed
    insnCodeGen::generate(gen, insn);       // Generate the instruction
}
```

Sources:
- [dyninstAPI/src/codegen-aarch64.C:61-84]()
- [dyninstAPI/src/codegen-aarch64.C:220-247]()
- [common/src/arch-aarch64.h:113-115]()

### Supported Instruction Generators

The `insnCodeGen` class provides generators for a wide range of instructions:

| Generator Method | Description |
|------------------|-------------|
| `generateBranch` | Creates branch instructions (B/BL) |
| `generateLongBranch` | Creates branches beyond the standard branch range |
| `generateAddSubShifted` | Creates add/subtract with shifted register |
| `generateAddSubImmediate` | Creates add/subtract with immediate |
| `generateMul` | Creates multiply instructions |
| `generateDiv` | Creates divide instructions |
| `generateBitwiseOpShifted` | Creates logical operations (AND, OR, XOR) |
| `generateMemAccess` | Creates load/store instructions |
| `generateMoveSP` | Creates SP-relative move operations |

Sources:
- [dyninstAPI/src/codegen-aarch64.C:86-123]()
- [dyninstAPI/src/codegen-aarch64.C:249-291]()
- [dyninstAPI/src/codegen-aarch64.C:467-540]()

## Register Management

Dyninst's `registerSpace` class manages AArch64 registers for code generation and analysis. For AArch64, it initializes and tracks:

```mermaid
graph TD
    A["AArch64 Register Space"] --> B["General Purpose Registers"]
    B --> B1["r0-r28: General Use GPRs"]
    B --> B2["r29: Frame Pointer (FP)"]
    B --> B3["r30: Link Register (LR)"]
    
    A --> C["Special Purpose Registers"]
    C --> C1["sp: Stack Pointer"]
    C --> C2["nzcv: Status Flags"]
    C --> C3["fpcr/fpsr: FP Control/Status"]
    
    A --> D["Floating-Point Registers"]
    D --> D1["fpr0-fpr31: FP/SIMD Registers"]
```

The register initialization happens in `registerSpace::initialize64()`:

```cpp
void registerSpace::initialize64() {
    // Initialize general-purpose registers (r0-r28)
    for (unsigned idx = r0; idx <= r28; idx++) {
        registers.push_back(new registerSlot(idx,
                                           /* name */ ...,
                                           /* off-limits */ false,
                                           registerSlot::liveAlways,
                                           registerSlot::GPR));
    }
    
    // Mark frame pointer and link register as reserved
    registers.push_back(new registerSlot(r29, "r29", true, ...));
    registers.push_back(new registerSlot(r30, "r30", true, ...));
    
    // Initialize special and FP registers
    // ...
}
```

Sources:
- [dyninstAPI/src/registerSpace.C:80-125]()
- [dyninstAPI/src/inst-aarch64.h:31-57]()

### Register Allocation

The register allocator provides methods for obtaining registers during code generation:

| Method | Purpose |
|--------|---------|
| `getScratchRegister` | Obtains a temporary register |
| `allocateRegister` | Reserves a register for longer-term use |
| `trySpecificRegister` | Attempts to allocate a specific register |
| `freeRegister` | Returns a register to the allocator |

Sources:
- [dyninstAPI/src/registerSpace.C:349-461]()

## Instruction Emission

The `EmitterAARCH64` class provides a high-level interface for emitting instructions, translating between higher-level operations and the actual machine code generation.

```mermaid
graph TD
    A["High-Level Emitter Call"] --> B["Select Operands"]
    B --> C["Call Low-Level Code Generator"]
    C --> D["Generate Machine Code"]
    D --> E["Insert into Code Stream"]
```

For example, to load a constant into a register:

```cpp
void EmitterAARCH64::emitLoadConst(Register dest, Address imm, codeGen &gen) {
    insnCodeGen::loadImmIntoReg(gen, dest, imm);
}
```

And to generate a conditional branch:

```cpp
codeBufIndex_t EmitterAARCH64::emitIf(Register expr_reg, 
                                      Register target, 
                                      RegControl /*rc*/, 
                                      codeGen &gen) {
    instruction insn;
    // Set up CBZ (Compare and Branch if Zero) instruction
    INSN_SET(insn, 0, 4, expr_reg);
    INSN_SET(insn, 5, 23, (target+4)/4);
    INSN_SET(insn, 25, 30, 0x1a);
    INSN_SET(insn, 31, 31, 1);
    
    insnCodeGen::generate(gen, insn);
    return gen.getIndex();
}
```

Sources:
- [dyninstAPI/src/emit-aarch64.C:61-79]()
- [dyninstAPI/src/emit-aarch64.C:81-84]()
- [dyninstAPI/src/inst-aarch64.C:594-709]()

## Practical Applications and Examples

### Instruction Decoding Example

When decoding an AArch64 instruction like `add x0, x1, x2`, the process looks like:

1. Read 32-bit instruction word
2. Identify as add instruction using bit patterns
3. Extract destination register (x0) from bits 0-4
4. Extract first source register (x1) from bits 5-9
5. Extract second source register (x2) from bits 16-20
6. Create an Instruction object with these components

### Code Generation Example

To generate a branch instruction with target offset of 100 bytes:

```cpp
void generateBranchExample(codeGen &gen) {
    // Generate branch with 100-byte offset (25 instructions)
    insnCodeGen::generateBranch(gen, 100, false);
    
    // For longer branches beyond ±128MB
    if (targetIsFar) {
        insnCodeGen::generateLongBranch(gen, currentAddr, targetAddr, false);
    }
}
```

### Register Usage in Instrumentation

When instrumenting AArch64 code, special care is needed for register preservation:

```cpp
bool baseTramp::generateSaves(codeGen &gen, registerSpace *) {
    // Create stack frame
    pushStack(gen);
    
    // Save general purpose registers
    EmitterAARCH64SaveRegs saveRegs;
    saveRegs.saveGPRegisters(gen, gen.rs(), TRAMP_GPR_OFFSET(width));
    
    // Set up frame pointer
    insnCodeGen::generateMoveSP(gen, REG_SP, REG_FP, true);
    
    // Save floating point registers if needed
    if(saveFPRs) 
        saveRegs.saveFPRegisters(gen, gen.rs(), TRAMP_FPR_OFFSET(width));
    
    // Save special registers
    saveRegs.saveSPRegisters(gen, gen.rs(), TRAMP_SPR_OFFSET(width), false);
    
    return true;
}
```

Sources:
- [dyninstAPI/src/inst-aarch64.C:405-442]()
- [dyninstAPI/src/inst-aarch64.C:135-247]()

## Limitations and Special Considerations

When working with AArch64 instruction handling in Dyninst, be aware of:

1. **Branch Range Limitations**: AArch64 branches have a maximum range of ±128MB
2. **Register Preservation**: Code needs to preserve callee-saved registers (x19-x28, FP, LR)
3. **Stack Alignment**: The stack must maintain 16-byte alignment
4. **PC-Relative Addressing**: AArch64 uses PC-relative addressing for data access
5. **SIMD/FP Handling**: SIMD and FP instructions require special handling

Sources:
- [common/src/arch-aarch64.h:118-120]()
- [dyninstAPI/src/inst-aarch64.C:80-125]()

## Summary

Dyninst's AArch64 instruction handling system provides a comprehensive framework for decoding, analyzing, and generating AArch64 machine code. The system is built around:

1. The `InstructionDecoder_aarch64` class for decoding raw instructions
2. The `insnCodeGen` class for generating machine code
3. The `EmitterAARCH64` class for high-level code emission
4. The `registerSpace` class for register management

Together, these components enable Dyninst to perform binary analysis and instrumentation on AArch64 systems.

Sources:
- [instructionAPI/src/InstructionDecoder-aarch64.h]()
- [dyninstAPI/src/codegen-aarch64.h]()
- [dyninstAPI/src/emit-aarch64.h]()
- [dyninstAPI/src/registerSpace.h]()

---

# Page: Dynamic Instrumentation

# Dynamic Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_snippet.h](dyninstAPI/h/BPatch_snippet.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_snippet.C](dyninstAPI/src/BPatch_snippet.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C)
- [dyninstAPI/src/ast.h](dyninstAPI/src/ast.h)
- [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)
- [dyninstAPI/src/baseTramp.h](dyninstAPI/src/baseTramp.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/emit-power.h](dyninstAPI/src/emit-power.h)
- [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)
- [dyninstAPI/src/emit-x86.h](dyninstAPI/src/emit-x86.h)
- [dyninstAPI/src/emitter.h](dyninstAPI/src/emitter.h)
- [dyninstAPI/src/inst-power.C](dyninstAPI/src/inst-power.C)
- [dyninstAPI/src/inst-x86.C](dyninstAPI/src/inst-x86.C)
- [dyninstAPI/src/inst-x86.h](dyninstAPI/src/inst-x86.h)
- [dyninstAPI/src/inst.C](dyninstAPI/src/inst.C)
- [dyninstAPI/src/inst.h](dyninstAPI/src/inst.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



Dynamic instrumentation is a core capability of the Dyninst library that enables the insertion of code into running programs without requiring recompilation. This page describes the architecture and implementation of Dyninst's dynamic instrumentation system, explaining how it modifies executables at runtime, manages program state, and ensures correct execution flow. For information about related topics like binary analysis, see [Binary Analysis](#3) or stack analysis, see [Stack Analysis](#5.4).

## Overview of Dynamic Instrumentation

Dynamic instrumentation in Dyninst enables users to insert arbitrary code (called "snippets") at specific points in a target program's execution. This is accomplished through a sophisticated system that:

1. Identifies locations in the code where instrumentation can be inserted
2. Generates machine code for the instrumentation
3. Creates trampolines to redirect execution flow
4. Manages program state (registers, stack, etc.) during instrumentation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant BPatch as "Dyninst API"
    participant Parser as "Binary Parser"
    participant Codegen as "Code Generator"
    participant Target as "Target Process"
    
    User->>BPatch: findFunction()
    BPatch->>Parser: parse binary code
    Parser-->>BPatch: function & points
    User->>BPatch: insertSnippet(point, snippet)
    BPatch->>Codegen: generateCode(snippet)
    Codegen-->>BPatch: machine code
    BPatch->>Target: insert trampoline
    BPatch->>Target: write instrumentation code
    Target-->>BPatch: execution results
    BPatch-->>User: instrumentation completed
```

Sources: [dyninstAPI/src/inst.C](dyninstAPI/src/inst.C), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)

## Architecture Components

The dynamic instrumentation system consists of several interrelated components:

```mermaid
classDiagram
    class BPatch_snippet {
        +AST wrapper
        +getType()
    }
    class AstNode {
        +generateCode()
        +setUseCount()
    }
    class baseTramp {
        +generateSaves()
        +generateRestores()
        +initialize()
    }
    class instPoint {
        +address
        +function
        +getPointType()
    }
    class RegisterSpace {
        +allocateRegister()
        +freeRegister()
        +initialize()
    }
    class AddressSpace {
        +inferiorMalloc()
        +writeTextSpace()
    }
    
    BPatch_snippet --> AstNode: contains
    AstNode --> baseTramp: generates code for
    instPoint --> baseTramp: has
    baseTramp --> RegisterSpace: uses
    baseTramp --> AddressSpace: modifies
```

Sources: [dyninstAPI/src/ast.h](dyninstAPI/src/ast.h), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

### Instrumentation Points

Instrumentation points are locations in the code where snippets can be inserted. Dyninst identifies several types of instrumentation points:

- **Function Entry**: The beginning of a function
- **Function Exit**: Any return point in a function
- **Call Sites**: Locations where functions are called
- **Arbitrary Points**: Specific instructions within a function

Each instrumentation point is represented by an `instPoint` object, which contains information about the location, including the address, the function it belongs to, and the type of point.

Sources: [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C), [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)

### Snippets and AST Representation

Snippets are represented internally using an Abstract Syntax Tree (AST). The AST system provides a way to represent code in a platform-independent manner. It includes nodes for:

- Arithmetic operations
- Memory accesses
- Function calls
- Control flow constructs
- Constants and variables

The AST is then used to generate platform-specific machine code that can be inserted into the target process.

```mermaid
flowchart TD
    A["BPatch_snippet"] --> B["AstNode"]
    B --> C["AstOperatorNode\n(operations)"]
    B --> D["AstOperandNode\n(values)"]
    B --> E["AstCallNode\n(function calls)"]
    B --> F["AstSequenceNode\n(statements)"]
    B --> G["AstMemoryNode\n(memory access)"]
```

Sources: [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C), [dyninstAPI/src/BPatch_snippet.C](dyninstAPI/src/BPatch_snippet.C)

### Code Generation

The AST is converted to machine code through a code generation process. The code generation involves:

1. Setting use counts for AST nodes to identify shared subexpressions
2. Allocating registers for variables and intermediate results
3. Generating architecture-specific instructions
4. Handling architecture-specific details such as calling conventions

The code generator produces a sequence of machine instructions that implement the functionality specified by the snippet.

Sources: [dyninstAPI/src/ast.C:564-565](dyninstAPI/src/ast.C:564-565), [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)

## Trampolines and Control Flow

At the heart of Dyninst's dynamic instrumentation is the trampoline mechanism. A trampoline is a piece of code that:

1. Redirects execution from the original code to the instrumentation code
2. Saves the program state (registers, flags, etc.)
3. Executes the instrumentation code
4. Restores the program state
5. Returns to the original code

This mechanism ensures that the instrumentation code can execute without interfering with the normal operation of the target program.

```mermaid
flowchart LR
    A["Original Code"] -->|"Jump to\ntrampoline"| B["Base Trampoline"]
    B -->|"Save\nregisters"| C["Register\nSaving"]
    C -->|"Execute\nsnippet"| D["Instrumentation\nCode"]
    D -->|"Restore\nregisters"| E["Register\nRestoration"]
    E -->|"Return to\noriginal code"| F["Original Code\nContinuation"]
```

Sources: [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/inst-x86.C:588-595](dyninstAPI/src/inst-x86.C:588-595)

### Base Trampoline Structure

The base trampoline is responsible for:

- Saving registers that might be modified by the instrumentation code
- Setting up the execution environment for the instrumentation code
- Executing the instrumentation code
- Restoring the saved registers
- Returning to the original code

The `baseTramp` class handles the creation and management of trampolines. It includes methods for generating register saves and restores, and for initializing the trampoline environment.

Sources: [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/inst-x86.C:588-595](dyninstAPI/src/inst-x86.C:588-595)

## Register Management

Register management is a critical aspect of dynamic instrumentation. The instrumentation code needs to use registers without interfering with the target program's register usage. Dyninst handles this through:

1. **Register Analysis**: Determining which registers are live at the instrumentation point
2. **Register Allocation**: Allocating registers for the instrumentation code
3. **Register Spilling**: Saving and restoring registers as needed

The `registerSpace` class manages register allocation and usage. It maintains information about register states (live, dead, etc.) and provides methods for allocating and freeing registers.

```mermaid
flowchart TD
    A["Instrumentation Point"] --> B["Register Analysis"]
    B --> C{"Register Live?"}
    C -->|"Yes"| D["Save Register"]
    C -->|"No"| E["Use Register\nDirectly"]
    D --> F["Execute\nInstrumentation"]
    E --> F
    F --> G["Restore Saved\nRegisters"]
    G --> H["Return to\nOriginal Code"]
```

Sources: [dyninstAPI/src/inst-x86.C:92-196](dyninstAPI/src/inst-x86.C:92-196), [dyninstAPI/src/registerSpace.h](dyninstAPI/src/registerSpace.h)

## Memory Access and Address Space

Dynamic instrumentation requires the ability to read from and write to the target process's memory. The `AddressSpace` class provides this functionality, enabling Dyninst to:

1. Allocate memory in the target process
2. Write code to the allocated memory
3. Modify existing code to install trampolines
4. Read memory to analyze code and data

For memory allocation, Dyninst uses the `inferiorMalloc` system, which manages memory allocations in the target process.

Sources: [dyninstAPI/src/addressSpace.C:279-469](dyninstAPI/src/addressSpace.C:279-469), [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)

## Architecture-Specific Implementation

Dyninst supports multiple architectures, including x86, x86_64, PowerPC, and AArch64. Each architecture has specific implementations for:

- Instruction encoding and decoding
- Register saving and restoring
- Stack frame management
- Calling conventions

The architecture-specific code is encapsulated in files like `inst-x86.C`, `inst-power.C`, etc. These files provide implementations of the common interfaces defined by the higher-level components.

| Architecture | Register Initialization | Trampoline Handling |
|--------------|------------------------|---------------------|
| x86          | registerSpace::initialize32() | EmitterIA32::emitBTSaves/emitBTRestores |
| x86_64       | registerSpace::initialize64() | EmitterAMD64::emitBTSaves/emitBTRestores |
| PowerPC      | registerSpace::initialize()   | saveSPR/restoreSPR |
| AArch64      | registerSpace::initialize()   | Architecture-specific implementation |

Sources: [dyninstAPI/src/inst-x86.C](dyninstAPI/src/inst-x86.C), [dyninstAPI/src/inst-power.C](dyninstAPI/src/inst-power.C), [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)

## Dynamic Instrumentation Process Flow

The complete dynamic instrumentation process involves several steps, coordinated across multiple components:

```mermaid
flowchart TD
    A["User creates snippet"] --> B["User inserts snippet at point"]
    B --> C["Snippet converted to AST"]
    C --> D["AST analyzed for shared subexpressions"]
    D --> E["Machine code generated from AST"]
    E --> F["Memory allocated in target process"]
    F --> G["Trampoline code generated"]
    G --> H["Original code modified with jump"]
    H --> I["Target process executes modified code"]
    I --> J["Execution jumps to trampoline"]
    J --> K["Trampoline saves program state"]
    K --> L["Instrumentation code executes"]
    L --> M["Trampoline restores program state"]
    M --> N["Execution returns to original code"]
```

Sources: [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C), [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)

## API Usage

The Dyninst API provides a relatively simple interface for dynamic instrumentation, hiding much of the complexity described above. Here's a simple example of how to use the API:

```cpp
// Create a BPatch object
BPatch bpatch;

// Attach to a running process
BPatch_process *proc = bpatch.attachProcess("target_program");

// Get the image of the target process
BPatch_image *image = proc->getImage();

// Find a function to instrument
BPatch_function *func = image->findFunction("target_function");

// Find the entry point of the function
BPatch_point *entryPoint = func->findPoint(BPatch_entry);

// Create a snippet to insert
BPatch_snippet *snippet = createSnippet(); // User-defined function

// Insert the snippet at the entry point
proc->insertSnippet(snippet, entryPoint);
```

This simple API hides the complex machinery that handles AST creation, code generation, trampolines, register management, and memory allocation.

Sources: [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h), [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h), [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)

## Conclusion

Dynamic instrumentation in Dyninst is a sophisticated system that enables the insertion of code into running programs. It involves complex mechanisms for code analysis, generation, and insertion, but provides a relatively simple API for users. The system handles the details of register management, control flow, and architecture-specific considerations, allowing users to focus on the instrumentation logic.

This document has provided an overview of the key components and processes involved in dynamic instrumentation in Dyninst. For more detailed information on specific aspects, refer to the related pages on Binary Analysis, Stack Analysis, and other components of the Dyninst system.

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/arch-aarch64.C](common/src/arch-aarch64.C)
- [common/src/arch-aarch64.h](common/src/arch-aarch64.h)
- [dyninstAPI/h/BPatch_snippet.h](dyninstAPI/h/BPatch_snippet.h)
- [dyninstAPI/src/BPatch_snippet.C](dyninstAPI/src/BPatch_snippet.C)
- [dyninstAPI/src/RegisterConversion-aarch64.C](dyninstAPI/src/RegisterConversion-aarch64.C)
- [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C)
- [dyninstAPI/src/ast.h](dyninstAPI/src/ast.h)
- [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)
- [dyninstAPI/src/baseTramp.h](dyninstAPI/src/baseTramp.h)
- [dyninstAPI/src/codegen-aarch64.C](dyninstAPI/src/codegen-aarch64.C)
- [dyninstAPI/src/codegen-aarch64.h](dyninstAPI/src/codegen-aarch64.h)
- [dyninstAPI/src/codegen-power.C](dyninstAPI/src/codegen-power.C)
- [dyninstAPI/src/codegen-power.h](dyninstAPI/src/codegen-power.h)
- [dyninstAPI/src/codegen-x86.h](dyninstAPI/src/codegen-x86.h)
- [dyninstAPI/src/emit-aarch64.C](dyninstAPI/src/emit-aarch64.C)
- [dyninstAPI/src/emit-aarch64.h](dyninstAPI/src/emit-aarch64.h)
- [dyninstAPI/src/emit-power.h](dyninstAPI/src/emit-power.h)
- [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)
- [dyninstAPI/src/emit-x86.h](dyninstAPI/src/emit-x86.h)
- [dyninstAPI/src/emitter.h](dyninstAPI/src/emitter.h)
- [dyninstAPI/src/inst-aarch64.C](dyninstAPI/src/inst-aarch64.C)
- [dyninstAPI/src/inst-aarch64.h](dyninstAPI/src/inst-aarch64.h)
- [dyninstAPI/src/inst-power.C](dyninstAPI/src/inst-power.C)
- [dyninstAPI/src/inst-x86.C](dyninstAPI/src/inst-x86.C)
- [dyninstAPI/src/inst-x86.h](dyninstAPI/src/inst-x86.h)
- [dyninstAPI/src/inst.C](dyninstAPI/src/inst.C)
- [dyninstAPI/src/inst.h](dyninstAPI/src/inst.h)
- [dyninstAPI/src/registerSpace.C](dyninstAPI/src/registerSpace.C)
- [dyninstAPI/src/registerSpace.h](dyninstAPI/src/registerSpace.h)
- [proccontrol/src/arm_process.C](proccontrol/src/arm_process.C)
- [proccontrol/src/arm_process.h](proccontrol/src/arm_process.h)
- [proccontrol/src/loadLibrary/codegen-aarch64.C](proccontrol/src/loadLibrary/codegen-aarch64.C)
- [proccontrol/src/mmapalloc.C](proccontrol/src/mmapalloc.C)

</details>



This document covers the code generation system in Dyninst, which translates abstract syntax trees (ASTs) into executable machine code for various architectures. This system is a crucial component of Dyninst's binary instrumentation capabilities, enabling the runtime generation of code snippets for program analysis and modification.

## Overview of Code Generation in Dyninst

The code generation system converts high-level representations of code (AST nodes) into architecture-specific machine instructions. This process involves register allocation, instruction selection, and architecture-specific optimizations.

```mermaid
graph TD
    subgraph "Code Generation System"
        AST["AstNode Hierarchy"] --> CodeGen["codeGen"]
        CodeGen --> RegSpace["registerSpace"]
        CodeGen --> Emitter["Architecture-specific Emitters"]
        CodeGen --> BT["baseTramp (Trampoline Generator)"]
        RegSpace --> EmitterSaves["Architecture-specific Register Saves"]
        RegSpace --> EmitterRestores["Architecture-specific Register Restores"]
    end
    
    subgraph "External Components"
        OrigBinary["Original Binary Code"]
        InstPoint["Instrumentation Points"]
        InstBinary["Instrumented Binary"]
    end
    
    InstPoint --> BT
    AST --> BT
    BT --> InstBinary
    OrigBinary --> InstBinary
```

The code generation system consists of the following key components:

1. **AST (Abstract Syntax Tree)**: Hierarchical representation of code snippets to be inserted
2. **codeGen**: Central class that manages the code generation process
3. **registerSpace**: Handles register allocation and management
4. **Architecture-specific Emitters**: Generate machine code for different architectures
5. **baseTramp**: Creates trampolines that preserve program state during instrumentation

Sources:
- [dyninstAPI/src/ast.h]()
- [dyninstAPI/src/ast.C]()
- [dyninstAPI/src/codegen.h]()
- [dyninstAPI/src/baseTramp.h]()
- [dyninstAPI/src/baseTramp.C]()

## AST to Machine Code: The Generation Process

The code generation process begins with an AST and transforms it into machine code through several stages:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant AST as "AstNode"
    participant CG as "codeGen"
    participant RS as "registerSpace"
    participant EM as "Emitter"
    participant BT as "baseTramp"
    
    User->>AST: Create code snippet
    User->>BT: Request instrumentation
    BT->>AST: generateCode()
    AST->>AST: cleanUseCount()
    AST->>AST: setUseCount()
    AST->>AST: setVariableAST()
    AST->>CG: setRegTracker()
    AST->>AST: generateCode_phase2()
    
    loop For each AST node
        AST->>RS: allocateRegister()
        RS-->>AST: Register assigned
        AST->>EM: emitInstruction()
        AST->>AST: decUseCount()
    end
    
    AST-->>BT: Machine code generated
    BT-->>User: Instrumentation complete
```

### AST Code Generation

The `AstNode::generateCode` method is the entry point for code generation. It follows these steps:

1. Clean and set use counts with `cleanUseCount()` and `setUseCount()`
2. Set up a register tracker with `setRegTracker()`
3. Generate code using `generateCode_phase2()`
4. Clean up and return

Each type of AST node implements `generateCode_phase2()` to emit the appropriate instructions.

```
bool AstNode::generateCode(codeGen &gen, bool noCost) {
    Address unused = ADDR_NULL;
    Dyninst::Register unusedReg = Dyninst::Null_Register;
    bool ret = generateCode(gen, noCost, unused, unusedReg);
    gen.rs()->freeRegister(unusedReg);
    return ret;
}
```

Sources:
- [dyninstAPI/src/ast.C:672-736]()
- [dyninstAPI/src/ast.C:588-626]() - `setUseCount()`
- [dyninstAPI/src/ast.C:747-784]() - `generateCode_phase2()`

### Register Allocation and Management

Register allocation is a critical part of code generation. The `registerSpace` class maintains information about available registers, their state, and handles allocation and deallocation.

```mermaid
graph TD
    subgraph "Register Management"
        AllocReq["Register Allocation Request"]
        CheckAvail["Check Available Registers"]
        FindReg["Find Best Register"]
        Spill["Spill Register to Memory"]
        Allocate["Allocate Register"]
        UseReg["Use Register in Code"]
        Free["Free Register"]
    end
    
    AllocReq --> CheckAvail
    CheckAvail -- "Registers available" --> FindReg
    CheckAvail -- "No registers available" --> Spill
    Spill --> Allocate
    FindReg --> Allocate
    Allocate --> UseReg
    UseReg --> Free
```

Registers have different states during code generation:
- **Live**: Used in the current context and must be preserved
- **Dead**: Not used in the current context and can be freely allocated
- **Spilled**: Temporarily stored in memory to free the register

Different architectures have different register models, so Dyninst initializes the appropriate register spaces for each supported architecture (x86, x86_64, PowerPC, AArch64).

Sources:
- [dyninstAPI/src/registerSpace.h:307-356]()
- [dyninstAPI/src/registerSpace.C:1169-1243]() - `allocateRegister()`
- [dyninstAPI/src/inst-x86.C:93-196]() - x86 register initialization
- [dyninstAPI/src/inst-power.C:87-107]() - PowerPC register initialization
- [dyninstAPI/src/inst-aarch64.C:80-125]() - AArch64 register initialization

## Architecture-Specific Code Generation

Dyninst supports multiple architectures through architecture-specific emitters that translate operations into machine code.

### Instruction Emitters

Each architecture has specialized emitter classes that generate machine code instructions:

| Architecture | Emitter Classes                      | Key Files                         |
|--------------|--------------------------------------|-----------------------------------|
| x86/x86_64   | EmitterIA32, EmitterAMD64           | emit-x86.C, inst-x86.C            |
| PowerPC      | EmitterPOWER                        | emit-power.C, inst-power.C        |
| AArch64      | EmitterAARCH64SaveRegs, insnCodeGen | emit-aarch64.C, inst-aarch64.C    |

These emitters provide methods for generating common instructions like:
- Register-to-register moves
- Memory loads and stores
- Arithmetic operations
- Branch and call instructions
- Register saving and restoring

Example of emitting a move instruction on x86:

```
void EmitterIA32::emitMoveRegToReg(Register src, Register dest, codeGen &gen) {
   RealRegister src_r = gen.rs()->loadVirtual(src, gen);
   RealRegister dest_r = gen.rs()->loadVirtualForWrite(dest, gen);
   emitMovRegToReg(dest_r, src_r, gen);
   return true;
}
```

Sources:
- [dyninstAPI/src/emit-x86.C:116-121]()
- [dyninstAPI/src/emit-power.C]()
- [dyninstAPI/src/emit-aarch64.C]()
- [dyninstAPI/src/codegen-aarch64.C:41-620]() - AArch64 instruction generation

### Register Set Differences

Different architectures have different register sets, which affects how code is generated:

```mermaid
graph LR
    subgraph "Architecture-Specific Register Sets"
        X86[x86/x86_64]
        PPC[PowerPC]
        ARM[AArch64]
    end
    
    X86 --- x86regs["General: EAX, ECX, EDX, EBX, ESP, EBP, ESI, EDI
                    64-bit: RAX, RCX, RDX, RBX, RSP, RBP, RSI, RDI, R8-R15
                    XMM0-XMM15"]
                    
    PPC --- ppcregs["General: r0-r31
                   Floating: fpr0-fpr31
                   Special: LR, CTR, XER"]
                   
    ARM --- armregs["General: r0-r30
                   Floating: fpr0-fpr31
                   Special: SP, LR, NZCV"]
```

Sources:
- [dyninstAPI/src/inst-x86.C:93-525]() - x86/x86_64 register initialization
- [dyninstAPI/src/inst-power.C:87-214]() - PowerPC register initialization
- [dyninstAPI/src/inst-aarch64.C:80-125]() - AArch64 register initialization

## Trampolines for Instrumentation

Trampolines are code sequences that facilitate instrumentation by saving program state, executing instrumentation code, and restoring program state.

```mermaid
graph TD
    subgraph "Trampoline Structure"
        SaveState["Save Registers & Flags"]
        Guard["Trampoline Guard Check (MT)"]
        InstrCode["Instrumentation Code"]
        RestoreState["Restore Registers & Flags"]
        ReturnToApp["Return to Application"]
    end
    
    SaveState --> Guard
    Guard -- "Guard Acquired" --> InstrCode
    Guard -- "Guard Not Acquired" --> RestoreState
    InstrCode --> RestoreState
    RestoreState --> ReturnToApp
```

The `baseTramp` class is responsible for generating trampolines:

1. **Register Saving**: The `generateSaves()` method emits code to save registers used during instrumentation
2. **Instrumentation Code**: The trampoline then executes the instrumentation code defined by AST nodes
3. **Register Restoring**: The `generateRestores()` method emits code to restore the saved registers
4. **Threading Support**: Multi-threaded applications require additional guards to prevent race conditions

Sources:
- [dyninstAPI/src/baseTramp.C:262-376]() - `generateCodeInlined()`
- [dyninstAPI/src/baseTramp.C:588-595]() - `generateSaves()`
- [dyninstAPI/src/baseTramp.C:592-595]() - `generateRestores()`

### Register Saving Strategy

Dyninst uses different register saving strategies for different architectures:

| Architecture | Register Saving Approach                               | Implementation                               |
|--------------|-------------------------------------------------------|--------------------------------------------|
| x86          | Save selected registers to stack                      | EmitterIA32::emitBTSaves()                 |
| x86_64       | Save registers to stack with red zone consideration   | EmitterAMD64::emitBTSaves()                |
| PowerPC      | Save registers in dedicated save areas                | saveRegister()                             |
| AArch64      | Save registers using explicit store instructions      | EmitterAARCH64SaveRegs::saveGPRegisters()  |

Architecture-specific register preservation is critical for maintaining program correctness during instrumentation.

Sources:
- [dyninstAPI/src/emit-x86.C:595-820]() - x86/x86_64 register saving
- [dyninstAPI/src/inst-power.C:679-760]() - PowerPC register saving
- [dyninstAPI/src/inst-aarch64.C:171-209]() - AArch64 register saving

## Code Generation Optimization

Dyninst employs several optimizations during code generation:

1. **Common Subexpression Elimination**: Using `setUseCount()` to identify and reuse computed values
2. **Register Allocation Optimization**: Using liveness analysis to minimize register usage
3. **Trampoline Optimization**: Avoiding unnecessary guards or register saves based on analysis

The `AstNode::setUseCount()` method marks nodes that are used multiple times to avoid redundant computations:

```
void AstNode::setUseCount() {
    if (useCount) {
        useCount++;
        return;
    }
    if (canBeKept()) {
        useCount++;
    }
    std::vector<AstNodePtr> children;
    getChildren(children);
    for (unsigned i=0; i<children.size(); i++) {
        children[i]->setUseCount();
    }
}
```

The `registerSpace::shouldRegenBaseTramp()` method determines if a trampoline should be regenerated with a more optimized register saving strategy.

Sources:
- [dyninstAPI/src/ast.C:588-626]() - `setUseCount()`
- [dyninstAPI/src/baseTramp.C:123-187]() - `shouldRegenBaseTramp()`

## Summary

The Dyninst code generation system transforms AST representations into executable machine code through several stages:

1. **AST Nodes** define the code structure and operations to be inserted
2. **Register Management** allocates and tracks registers during code generation
3. **Instruction Emission** translates operations into architecture-specific instructions
4. **Trampolines** provide the infrastructure to save/restore program state

This architecture supports multiple processor architectures and includes optimizations to generate efficient code for instrumentation.

---

# Page: Address Space Management

# Address Space Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



The Dyninst Address Space Management subsystem provides a unified abstraction for memory management across both dynamic instrumentation of running processes and static binary rewriting. This document covers the central `AddressSpace` class and its implementations, which serve as the foundation for Dyninst's ability to modify code in different contexts.

For information about Dynamic Instrumentation, see [Dynamic Instrumentation](#5). For details on Runtime Support, see [Runtime Support Library](#5.3).

## Overview

The address space abstraction in Dyninst provides a consistent interface for managing memory in targets being modified, whether they are running processes or static binaries. This abstraction allows the instrumentation and code generation components to work without concern for the underlying memory access mechanism.

```mermaid
classDiagram
    class AddressSpace {
        <<abstract>>
        +inferiorMalloc()
        +inferiorFree()
        +inferiorRealloc()
        +findFunction()
        +findModule()
        +readTextSpace()
        +writeTextSpace()
        +getAddressWidth()
        +isValidAddress()
        #trapMapping
    }
    
    class PCProcess {
        +isStopped()
        +continueProcess()
        +terminateProcess()
    }
    
    class BinaryEdit {
        +isDirty()
        +openFile()
        +writeFile()
        +memoryTracker_
    }
    
    AddressSpace <|-- PCProcess
    AddressSpace <|-- BinaryEdit
    
    class BPatch_addressSpace {
        +findOrCreateBPFunc()
        +findOrCreateBPPoint()
        +getAddressSpace()
        +getType()
    }
    
    class BPatch_process {
        +getPid()
        +continueExecution()
        +stopExecution()
    }
    
    class BPatch_binaryEdit {
        +writeFile()
        +openFile()
    }
    
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    
    BPatch_process --> PCProcess : wraps
    BPatch_binaryEdit --> BinaryEdit : wraps
```

Sources: [dyninstAPI/src/addressSpace.h:100-118](), [dyninstAPI/h/BPatch_addressSpace.h:72-100](), [dyninstAPI/h/BPatch_process.h:76-100](), [dyninstAPI/h/BPatch_binaryEdit.h:40-60]()

## Core Address Space Features

The `AddressSpace` class provides several key capabilities:

1. **Memory Allocation**: Allocating memory in the target program's address space
2. **Memory Access**: Reading and writing memory in the target program
3. **Code and Data Management**: Tracking and modifying code and data regions
4. **Symbol and Function Management**: Finding and manipulating functions
5. **Module Management**: Working with loaded libraries and modules
6. **Trap Handling**: Managing trap-based instrumentation mechanisms

Sources: [dyninstAPI/src/addressSpace.h:117-280](), [dyninstAPI/src/addressSpace.C:73-104]()

## Memory Allocation in Target Address Space

Dyninst provides a complete memory allocation system for target processes or binaries through an "inferior heap" mechanism. This system allows Dyninst to allocate memory for instrumentation, trampolines, and other code within the target program.

### Inferior Heap Structure

```mermaid
classDiagram
    class heapItem {
        +Address addr
        +unsigned length
        +int type
        +bool dynamic
        +heapStatus status
    }
    
    class inferiorHeapType {
        <<enumeration>>
        anyHeap
        dataHeap
        codeHeap
        heapType
    }
    
    class inferiorHeap {
        +std::vector~heapItem*~ bufferPool
        +std::vector~heapItem*~ heapFree
        +std::map~Address, heapItem*~ heapActive
        +std::vector~heapItem*~ disabledList
        +unsigned totalFreeMemAvailable
        +unsigned disabledListTotalMem
        +unsigned freed
    }
    
    AddressSpace --> inferiorHeap : manages
    inferiorHeap --> heapItem : contains
    heapItem --> inferiorHeapType : has type
```

Sources: [dyninstAPI/src/addressSpace.C:270-325](), [dyninstAPI/src/addressSpace.C:335-472]()

### Memory Allocation Flow

The memory allocation system provides the following API:

1. **`inferiorMalloc`**: Allocates memory in the target address space
   - Can specify type (code vs data)
   - Can specify address constraints (near a particular address)
   - Handles alignment automatically
   
2. **`inferiorFree`**: Frees previously allocated memory

3. **`inferiorRealloc`**: Resizes a previously allocated memory block
   - Can expand into adjacent free blocks if available
   - Can shrink and return excess memory to the free pool

The allocation system uses a best-fit algorithm to find appropriate blocks of free memory:

```mermaid
flowchart TD
    A["inferiorMalloc(size, type, near)"] --> B["inferiorMallocAlign(size)"]
    B --> C{"findFreeIndex(size, type, lo, hi)"}
    C -->|"Block found"| D["Allocate from free block"]
    C -->|"No suitable block"| E["Try compacting free blocks"]
    E --> F{"findFreeIndex(size, type, lo, hi)"}
    F -->|"Block found"| D
    F -->|"No suitable block"| G["inferiorMallocStatic(size)"]
    G --> H{"findFreeIndex(size, type, lo, hi)"}
    H -->|"Block found"| D
    H -->|"No suitable block"| I["Return failure (0)"]
    D --> J["Update heap tracking structures"]
    J --> K["Return address"]
```

Sources: [dyninstAPI/src/addressSpace.C:399-440](), [dyninstAPI/src/addressSpace.C:442-469](), [dyninstAPI/src/addressSpace.C:482-503]()

## Memory Access Methods

Dyninst provides a consistent interface for reading and writing memory in the target address space, regardless of whether it's a live process or a static binary.

### Process Memory Access

For live processes (`PCProcess`), memory access translates to:
- Reading target memory using process control APIs
- Writing target memory using process control APIs
- Real-time validation of memory access permissions

### Binary Memory Access

For static binary editing (`BinaryEdit`), memory access is simulated:
- Memory "reads" access the in-memory representation of the binary
- Memory "writes" modify the in-memory representation
- Changes are tracked but not committed until explicitly written to disk

```mermaid
flowchart TD
    subgraph "AddressSpace Interface"
        read["readTextSpace() / readDataSpace()"]
        write["writeTextSpace() / writeDataSpace()"]
    end
    
    subgraph "Process Implementation"
        proc_read["Read process memory via OS APIs"]
        proc_write["Write process memory via OS APIs"]
    end
    
    subgraph "Binary Implementation"
        bin_read["Look up in memoryTracker"]
        bin_write["Update in-memory representation\nMark as dirty"]
    end
    
    read --> isProc{"is PCProcess?"}
    isProc -->|"Yes"| proc_read
    isProc -->|"No"| bin_read
    
    write --> isProc2{"is PCProcess?"}
    isProc2 -->|"Yes"| proc_write
    isProc2 -->|"No"| bin_write
```

Sources: [dyninstAPI/src/binaryEdit.C:55-159](), [dyninstAPI/src/addressSpace.h:452-530]()

## Address Space Implementations

### PCProcess (Dynamic Instrumentation)

The `PCProcess` implementation represents a live running process. Key characteristics include:

- Real-time memory access to the target process
- Process control capabilities (stop, continue, terminate)
- Event-based interaction with the target
- Thread awareness and management
- Signal handling
- Dynamic library loading/unloading

### BinaryEdit (Static Binary Rewriting)

The `BinaryEdit` implementation represents a static binary being modified. Key characteristics include:

- In-memory representation of the target binary
- Tracking of modified regions (dirty state)
- Writing changes back to a new binary file
- Library resolution for static linking
- Creation of new binary sections for instrumentation

Sources: [dyninstAPI/src/binaryEdit.h:33-100](), [dyninstAPI/src/binaryEdit.C:294-362]()

## Memory Mapping and Tracking

One of the key challenges in address space management is tracking the relationship between addresses in the target program and their corresponding locations in the instrumentation system.

### Memory Tracker

The `BinaryEdit` class uses a memory tracker to maintain this mapping:

```mermaid
classDiagram
    class codeRange {
        +Address get_address()
        +unsigned get_size()
        +void* get_local_ptr()
    }
    
    class memoryTracker {
        +Address addr
        +unsigned size
        +void* buffer
        +bool alloced
        +bool dirty
        +memoryTracker(Address, unsigned)
        +void realloc(unsigned)
    }
    
    codeRange <|-- memoryTracker
    
    class IntervalTree~T~ {
        +insert(T*)
        +remove(Address)
        +find(Address, T*&)
    }
    
    class BinaryEdit {
        -IntervalTree~codeRange~ memoryTracker_
        -Address highWaterMark_
        -Address lowWaterMark_
        -bool isDirty_
    }
    
    BinaryEdit --> IntervalTree : contains
    IntervalTree --> codeRange : stores
```

Each memory area is represented by a `memoryTracker` object, which maintains:
- The address in the target space
- The size of the memory area
- A pointer to the local buffer (in the instrumentation process)
- Allocation and dirty state flags

Sources: [dyninstAPI/src/binaryEdit.C:55-159](), [dyninstAPI/src/binaryEdit.h:120-140]()

## Function and Module Management

The `AddressSpace` provides methods for locating functions and modules:

### Function Lookup Methods

- `findFuncsByAll`: Find functions by both mangled and demangled names
- `findFuncsByPretty`: Find functions by demangled name
- `findFuncsByMangled`: Find functions by mangled name
- `findOnlyOneFunction`: Find a single function matching criteria
- `findFunction`: Find a function by internal representation
- `findBlock`: Find a block by internal representation
- `findEdge`: Find an edge by internal representation

### Module and Object Lookup

- `findModule`: Find a module by name
- `findObject`: Find an object by name or descriptor

Sources: [dyninstAPI/src/addressSpace.C:639-712](), [dyninstAPI/src/addressSpace.C:727-760](), [dyninstAPI/src/addressSpace.C:859-920]()

## Trap Mapping System

Dyninst uses a trampoline trap mapping system to handle certain instrumentation mechanisms. This system maps addresses in the target program to trampolines (snippets of code that handle instrumentation).

The `trampTrapMappings` class manages these mappings:

```mermaid
classDiagram
    class tramp_mapping_t {
        +Address from_addr
        +Address to_addr
        +bool written
        +int cur_index
        +bool mutatee_side
    }
    
    class trampTrapMappings {
        +bool needs_updating
        +std::map~Address, tramp_mapping_t~ mapping
        +set~tramp_mapping_t*~ updated_mappings
        +void addTrapMapping(Address from, Address to, bool write_to_mutatee)
        +bool definesTrapMapping(Address from)
        +Address getTrapMapping(Address from)
        +void flush()
    }
    
    AddressSpace --> trampTrapMappings : contains
    trampTrapMappings --> tramp_mapping_t : manages
```

The trap mapping system enables:
- Signal-based trampolines (using SIGTRAP or SIGILL)
- Address translation for trampolines
- Efficient lookups during instrumentation execution
- Synchronization between the mutator and mutatee

Sources: [dyninstAPI/src/addressSpace.C:956-1049](), [dyninstAPI/src/addressSpace.C:1077-1102](), [dyninstAPI/src/addressSpace.C:1102-1126]()

## Address Validity and Classification

The `AddressSpace` provides methods to classify and validate addresses:

- `isCode`: Determines if an address points to executable code
- `isData`: Determines if an address points to data
- `isReadOnly`: Determines if an address points to read-only memory
- `isValidAddress`: Determines if an address is valid in this address space

These methods are primarily used during instrumentation to ensure that modifications are applied to the appropriate locations.

Sources: [dyninstAPI/src/addressSpace.C:779-814]()

## Conclusion

The Address Space Management system in Dyninst provides a unified abstraction for accessing and modifying memory in both running processes and static binaries. This abstraction is essential for Dyninst's ability to perform binary instrumentation and modification across different contexts.

Key features include memory allocation, memory access, code and data tracking, function and module management, and trap mapping for instrumentation. By providing a consistent interface, the Address Space Management system allows higher-level components of Dyninst to work with memory in a target-agnostic way.

---

# Page: Runtime Support Library

# Runtime Support Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/h/unaligned_memory_access.h](common/h/unaligned_memory_access.h)
- [dyninstAPI_RT/h/dyninstAPI_RT.h](dyninstAPI_RT/h/dyninstAPI_RT.h)
- [dyninstAPI_RT/h/dyninstRTExport.h](dyninstAPI_RT/h/dyninstRTExport.h)
- [dyninstAPI_RT/src/RTcommon.c](dyninstAPI_RT/src/RTcommon.c)
- [dyninstAPI_RT/src/RTcommon.h](dyninstAPI_RT/src/RTcommon.h)
- [dyninstAPI_RT/src/RTfreebsd.c](dyninstAPI_RT/src/RTfreebsd.c)
- [dyninstAPI_RT/src/RTheap-freebsd.c](dyninstAPI_RT/src/RTheap-freebsd.c)
- [dyninstAPI_RT/src/RTheap-linux.c](dyninstAPI_RT/src/RTheap-linux.c)
- [dyninstAPI_RT/src/RTheap.c](dyninstAPI_RT/src/RTheap.c)
- [dyninstAPI_RT/src/RTheap.h](dyninstAPI_RT/src/RTheap.h)
- [dyninstAPI_RT/src/RTlinux.c](dyninstAPI_RT/src/RTlinux.c)
- [dyninstAPI_RT/src/RTposix.c](dyninstAPI_RT/src/RTposix.c)
- [dyninstAPI_RT/src/RTsignal.c](dyninstAPI_RT/src/RTsignal.c)
- [dyninstAPI_RT/src/RTthread-x86-64.c](dyninstAPI_RT/src/RTthread-x86-64.c)
- [dyninstAPI_RT/src/RTthread-x86.c](dyninstAPI_RT/src/RTthread-x86.c)
- [dyninstAPI_RT/src/RTthread.c](dyninstAPI_RT/src/RTthread.c)
- [dyninstAPI_RT/src/RTthread.h](dyninstAPI_RT/src/RTthread.h)
- [dyninstAPI_RT/src/RTwinnt.c](dyninstAPI_RT/src/RTwinnt.c)

</details>



The Runtime Support Library (dyninstAPI_RT) is a critical component in the Dyninst binary instrumentation framework. It provides the necessary runtime infrastructure for instrumented programs (mutatees) to execute correctly. This library is injected into target applications and handles various low-level operations needed by instrumentation code, including memory management, synchronization, event handling, and communication between the instrumented program and the Dyninst mutator.

## Overview and Core Functionality

The Runtime Support Library serves as the foundation for all dynamic instrumentation activities. When Dyninst instruments a program, it injects code that depends on this library to:

1. Provide memory for instrumentation code and data
2. Enable communication between the mutator and mutatee
3. Support synchronization for instrumentation events
4. Handle thread-related operations safely
5. Manage platform-specific behavior differences

### Key Modes of Operation

The library operates in two primary modes controlled by the global variable `DYNINSTstaticMode`:

```
DLLEXPORT int DYNINSTstaticMode = 1;
```

- **Static Mode** (default): Used for binary rewriting, where instrumentation is done before execution
- **Dynamic Mode**: Used for runtime instrumentation of running processes

Sources: [dyninstAPI_RT/src/RTcommon.c:49]()

### Architecture Overview

```mermaid
graph TD
    subgraph "Runtime Support Library Components"
        core["Core Components <br/>(RTcommon.c)"]
        threadMgmt["Thread Management <br/>(RTthread.c)"]
        heapMgmt["Heap Management <br/>(RTheap.c)"]
        signalHandling["Signal Handling <br/>(RTsignal.c)"]
        
        subgraph "Platform-Specific Implementation"
            linux["Linux Support <br/>(RTlinux.c)"]
            windows["Windows Support <br/>(RTwinnt.c)"]
            freebsd["FreeBSD Support <br/>(RTfreebsd.c)"]
        end
        
        subgraph "Architecture-Specific Implementation"
            x86["x86 Support <br/>(RTthread-x86.c)"]
            x86_64["x86-64 Support <br/>(RTthread-x86-64.c)"]
        end
    end
    
    core --> threadMgmt
    core --> heapMgmt
    core --> signalHandling
    core --> linux
    core --> windows
    core --> freebsd
    threadMgmt --> x86
    threadMgmt --> x86_64
```

Sources: [dyninstAPI_RT/src/RTcommon.c](), [dyninstAPI_RT/src/RTthread.c](), [dyninstAPI_RT/src/RTheap.c](), [dyninstAPI_RT/src/RTlinux.c](), [dyninstAPI_RT/src/RTwinnt.c](), [dyninstAPI_RT/src/RTfreebsd.c](), [dyninstAPI_RT/src/RTthread-x86.c](), [dyninstAPI_RT/src/RTthread-x86-64.c]()

## Initialization Process

The Runtime Support Library initialization happens through several mechanisms, depending on the platform and instrumentation mode.

### Dynamic Mode Initialization

In dynamic mode, initialization typically happens via:

1. Platform-specific entry points like `libdyninstAPI_RT_init` (POSIX) or `DllMain` (Windows)
2. These call `DYNINSTinit()` to perform common initialization tasks

```mermaid
sequenceDiagram
    participant Loader as "System Loader"
    participant RTLib as "Runtime Library"
    participant MutateeApp as "Mutatee Application"
    
    Loader->>RTLib: Load library
    alt POSIX Systems
        Loader->>RTLib: Call libdyninstAPI_RT_init
    else Windows Systems
        Loader->>RTLib: Call DllMain
    end
    RTLib->>RTLib: DYNINSTinit()
    RTLib->>RTLib: Initialize heaps
    RTLib->>RTLib: Initialize locks
    RTLib->>RTLib: Mark heaps executable
    RTLib->>MutateeApp: Continue execution
```

The `DYNINSTinit()` function performs several critical tasks:

```c
void DYNINSTinit(void)
{
   initFPU();
   mark_heaps_exec();
   tc_lock_init(&DYNINST_trace_lock);
   DYNINSThasInitialized = 1;
   
   /* sanity check */
   assert(sizeof(int64_t) == 8);
   assert(sizeof(int32_t) == 4);
   
   /* defensive stuff */
   memset(DYNINST_target_cache, 0, sizeof(void*) * TARGET_CACHE_WIDTH * TARGET_CACHE_WAYS);
   memset(cacheLRUflags, 1, sizeof(char)*TARGET_CACHE_WIDTH);
}
```

Sources: [dyninstAPI_RT/src/RTcommon.c:188-211](), [dyninstAPI_RT/src/RTposix.c:82-94](), [dyninstAPI_RT/src/RTwinnt.c:94-112]()

### Static Mode Initialization

For static binary rewriting, initialization happens via `DYNINSTBaseInit()`:

```c
void DYNINSTBaseInit(void)
{
#if defined(cap_mutatee_traps)
   DYNINSTinitializeTrapHandler();
#endif
   DYNINST_unlock_tramp_guard();
   DYNINSThasInitialized = 1;
}
```

Sources: [dyninstAPI_RT/src/RTcommon.c:167-174](), [dyninstAPI_RT/src/RTlinux.c:654-661]()

## Memory Management

The Runtime Support Library manages several memory regions for instrumentation code and data.

### Static Heaps

Pre-allocated heaps are set up to provide memory for instrumentation:

```c
HEAP_LOCAL HEAP_TYPE DYNINSTglobalData[SYN_INST_BUF_SIZE/sizeof(HEAP_TYPE)] ALIGN_ATTRIB;

#if !defined(target_smallmem)
HEAP_LOCAL HEAP_TYPE DYNINSTstaticHeap_512K_lowmemHeap_1[512*1024/sizeof(HEAP_TYPE)] ALIGN_ATTRIB;
HEAP_LOCAL HEAP_TYPE DYNINSTstaticHeap_16M_anyHeap_1[16*1024*1024/sizeof(HEAP_TYPE)] ALIGN_ATTRIB;
#else
HEAP_LOCAL HEAP_TYPE DYNINSTstaticHeap_8K_lowmemHeap_1[8*1024/sizeof(HEAP_TYPE)] ALIGN_ATTRIB;
HEAP_LOCAL HEAP_TYPE DYNINSTstaticHeap_32K_anyHeap_1[32*1024/sizeof(HEAP_TYPE)] ALIGN_ATTRIB;
#endif
```

Sources: [dyninstAPI_RT/src/RTcommon.c:66-80]()

### Memory Layout

```mermaid
graph TD
    subgraph "Runtime Library Memory Regions"
        direction TB
        globalData["DYNINSTglobalData <br/>(SYN_INST_BUF_SIZE)"]
        lowHeap["DYNINSTstaticHeap_512K_lowmemHeap_1 <br/>(512KB)"]
        anyHeap["DYNINSTstaticHeap_16M_anyHeap_1 <br/>(16MB)"]
    end
    
    subgraph "Dynamic Allocation"
        heapManager["DYNINSTos_malloc()"]
        mmapRegion["map_region()"]
    end
    
    globalData --> heapManager
    lowHeap --> heapManager
    anyHeap --> heapManager
    heapManager --> mmapRegion
```

These heaps must be marked as executable to allow instrumentation code to run:

```c
void mark_heaps_exec() {
    /* Grab the page size, to align the heap pointer. */
    long int pageSize = sysconf(_SC_PAGESIZE);
    
    /* Align and protect the anyHeap */
    unsigned long int alignedHeapPointer = (unsigned long int) DYNINSTstaticHeap_16M_anyHeap_1;
    alignedHeapPointer = (alignedHeapPointer) & ~(pageSize - 1);
    unsigned long int adjustedSize = (unsigned long int) DYNINSTstaticHeap_16M_anyHeap_1 
                                    - alignedHeapPointer + sizeOfAnyHeap1;
    
    /* Make the heap's page executable */
    mprotect((void *) alignedHeapPointer, (size_t) adjustedSize, PROT_READ | PROT_WRITE | PROT_EXEC);
    
    /* Also mark the lowmem heap executable */
    /* ... similar code for the lowmem heap ... */
}
```

Sources: [dyninstAPI_RT/src/RTlinux.c:135-169](), [dyninstAPI_RT/src/RTheap.c:108-216]()

### Memory Allocation Functions

The Runtime Library provides the `DYNINSTos_malloc` function for allocating memory that can be used for instrumentation code:

```c
void *DYNINSTos_malloc(size_t nbytes, void *lo_addr, void *hi_addr)
```

This function either uses the system `malloc` or a custom `mmap`-based allocation depending on constraints:

* For targeted memory ranges, it uses `mmap` with appropriate platform-specific flags
* For general allocation, it can use `malloc` when appropriate

Sources: [dyninstAPI_RT/src/RTheap.c:108-177](), [dyninstAPI_RT/src/RTheap-linux.c:57-76]()

## Synchronization and Communication

The Runtime Library includes several mechanisms for synchronization between the mutatee and the mutator, and for internal synchronization within the instrumented program.

### Breakpoint Mechanism

The most important synchronization mechanism is the breakpoint system:

```c
void DYNINSTbreakPoint(void)
{
   if (DYNINSTstaticMode)
      return;
   // Call into a function that contains a 
   // trap instruction. 
   DYNINSTtrapFunction();
}
```

This function is used to stop the mutatee and transfer control to the mutator when important events occur.

Sources: [dyninstAPI_RT/src/RTlinux.c:109-116](), [dyninstAPI_RT/src/RTwinnt.c:72-77]()

### Event Notification System

The Runtime Library defines an event system to communicate various events to the mutator:

```c
typedef enum {
    DSE_undefined, 
    DSE_forkEntry, 
    DSE_forkExit, 
    DSE_execEntry, 
    DSE_execExit, 
    DSE_exitEntry, 
    DSE_loadLibrary, 
    DSE_lwpExit, 
    DSE_snippetBreakpoint, 
    DSE_stopThread,
    DSE_userMessage, 
    DSE_dynFuncCall 
} DYNINST_synch_event_t;
```

This is used with global variables to communicate event information:

```c
DLLEXPORT DYNINST_synch_event_t DYNINST_synch_event_id = DSE_undefined;
DLLEXPORT void *DYNINST_synch_event_arg1;
DLLEXPORT void *DYNINST_synch_event_arg2 = NULL;
DLLEXPORT void *DYNINST_synch_event_arg3 = NULL;
```

Sources: [dyninstAPI_RT/h/dyninstAPI_RT.h:80-81](), [dyninstAPI_RT/src/RTcommon.c:87-94]()

### Threading Support and Locks

The Runtime Library provides thread-safe operations through lock mechanisms:

```c
typedef struct {
   volatile int mutex;
   dyntid_t tid;
} dyninst_lock_t;
```

With platform-specific implementations like:

```c
int tc_lock_lock(tc_lock_t *tc)
{
   dyntid_t me;

   me = dyn_pthread_self();
   if (me == tc->tid)
      return DYNINST_DEAD_LOCK;

   while (!atomic_set(&tc->mutex));

   tc->tid = me;
   return 0;
}
```

Sources: [dyninstAPI_RT/h/dyninstRTExport.h:81-84](), [dyninstAPI_RT/src/RTthread-x86.c:77-89]()

### Thread Guard Mechanism

To prevent infinite recursion in instrumentation code, especially with thread instrumentation, a thread guard mechanism is used:

```c
static TLS_VAR short DYNINST_tls_tramp_guard = 1;

DLLEXPORT int DYNINST_lock_tramp_guard(void)
{
  if(!DYNINST_tls_tramp_guard) return 0;
  DYNINST_tls_tramp_guard = 0;
  return 1;
}

DLLEXPORT void DYNINST_unlock_tramp_guard(void)
{
  DYNINST_tls_tramp_guard = 1;
}
```

Sources: [dyninstAPI_RT/src/RTcommon.c:135-146]()

## Instrumentation Support Features

The Runtime Library provides various features specifically designed to support instrumentation code.

### StopThread Mechanism

One of the key instrumentation mechanisms is the `DYNINST_stopThread` function:

```c
void DYNINST_stopThread(void *pointAddr, void *callBackID,
                       void *flags, void *calculation)
```

This is used to interrupt execution at instrumentation points and provide information back to the mutator. It includes optimizations like a cache to reduce overhead:

```c
RT_Boolean cacheLookup(void *calculation)
{
    int index = ((unsigned long) calculation) % TARGET_CACHE_WIDTH;
    if (DYNINST_target_cache[index][0] == calculation) {
        cacheLRUflags[index] = 0;
        return RT_TRUE;
    } else if (DYNINST_target_cache[index][1] == calculation) {
        cacheLRUflags[index] = 1;
        return RT_TRUE;
    } else { //miss
        // ... cache insertion logic ...
        return RT_FALSE;
    }
}
```

Sources: [dyninstAPI_RT/src/RTcommon.c:381-400](), [dyninstAPI_RT/src/RTcommon.c:416-477]()

### Trap-Based Instrumentation

For static binary rewriting, trap-based instrumentation is used:

```mermaid
sequenceDiagram
    participant App as "Mutatee Application"
    participant TrapHandler as "dyninstTrapHandler"
    participant RTLib as "Runtime Library"
    
    App->>TrapHandler: Trap triggered at instrumentation point
    TrapHandler->>RTLib: Find trap mapping entry
    RTLib->>TrapHandler: Return target address
    TrapHandler->>App: Jump to instrumentation code
```

The trap mapping table maps original trap addresses to target instrumentation code:

```c
struct trap_mapping_header {
   uint32_t signature;
   uint32_t num_entries;
   int32_t pos;
   uint32_t padding;
   uint64_t low_entry;
   uint64_t high_entry;
   trapMapping_t traps[];
};
```

Sources: [dyninstAPI_RT/h/dyninstAPI_RT.h:174-182](), [dyninstAPI_RT/src/RTlinux.c:374-405](), [dyninstAPI_RT/src/RTwinnt.c:392-438]()

### User Communication Interface

The runtime library provides a way for instrumented applications to send custom messages back to the mutator:

```c
int DYNINSTuserMessage(void *msg, unsigned int msg_size) {
    unsigned long msg_size_long = (unsigned long)msg_size;
    if (DYNINSTstaticMode)
        return 0;

    tc_lock_lock(&DYNINST_trace_lock);

    /* Set the state so the mutator knows what's up */
    DYNINST_synch_event_id = DSE_userMessage;
    DYNINST_synch_event_arg1 = msg;
    DYNINST_synch_event_arg2 = (void *)msg_size_long;
    /* Stop ourselves */
    DYNINSTbreakPoint();
    /* Once the stop completes, clean up */
    DYNINST_synch_event_id = DSE_undefined;
    DYNINST_synch_event_arg1 = NULL;
    DYNINST_synch_event_arg2 = NULL;

    tc_lock_unlock(&DYNINST_trace_lock);

    return 0;
}
```

Sources: [dyninstAPI_RT/src/RTcommon.c:561-585]()

## Platform-Specific Implementations

The Runtime Library provides platform-specific implementations for various operations.

### Linux-Specific Features

Linux implementation includes:
- System call-based thread identification
- Shared library loading support
- SIGTRAP-based breakpoint mechanism
- Memory protection for executable heaps

Sources: [dyninstAPI_RT/src/RTlinux.c]()

### Windows-Specific Features

Windows implementation includes:
- DllMain-based initialization
- Exception-based breakpoint mechanism
- LoadLibrary-based dynamic loading
- TLS (Thread Local Storage) for thread management

Sources: [dyninstAPI_RT/src/RTwinnt.c]()

### FreeBSD-Specific Features

FreeBSD implementation offers similar features to Linux with appropriate adjustments for FreeBSD's system calls and behaviors.

Sources: [dyninstAPI_RT/src/RTfreebsd.c]()

## Key Exported Functions

The Runtime Library exports several key functions for use by instrumentation code and the mutator:

| Function | Description |
|----------|-------------|
| `DYNINSTinit()` | Initializes the runtime library |
| `DYNINSTbreakPoint()` | Stops execution and transfers control to the mutator |
| `DYNINSTsafeBreakPoint()` | Safer version of breakpoint for certain contexts |
| `DYNINST_stopThread()` | Handles instrumentation points with callback information |
| `DYNINSTos_malloc()` | Allocates memory for instrumentation |
| `DYNINSTuserMessage()` | Sends custom messages to the mutator |
| `DYNINST_lock_tramp_guard()` | Prevents instrumentation recursion |
| `dyninst_lock()` / `dyninst_unlock()` | Thread synchronization primitives |

Sources: [dyninstAPI_RT/h/dyninstRTExport.h:93-108]()

## Summary

The Runtime Support Library serves as the essential bridge between instrumented code and the Dyninst system. It provides the necessary infrastructure for instrumentation code to execute correctly while enabling communication and synchronization with the mutator. Through carefully designed interfaces and platform-specific implementations, it handles the complex low-level details that make dynamic instrumentation possible across different operating systems and architectures.

This library is a critical component in the overall Dyninst architecture as shown in the system architecture diagram (see [Component Architecture](#1.1)), providing the runtime foundation upon which instrumentation can be built.

---

# Page: Stack Analysis

# Stack Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dataflowAPI/h/Absloc.h](dataflowAPI/h/Absloc.h)
- [dataflowAPI/h/AbslocInterface.h](dataflowAPI/h/AbslocInterface.h)
- [dataflowAPI/h/SymEval.h](dataflowAPI/h/SymEval.h)
- [dataflowAPI/h/slicing.h](dataflowAPI/h/slicing.h)
- [dataflowAPI/h/stackanalysis.h](dataflowAPI/h/stackanalysis.h)
- [dataflowAPI/src/Absloc.C](dataflowAPI/src/Absloc.C)
- [dataflowAPI/src/AbslocInterface.C](dataflowAPI/src/AbslocInterface.C)
- [dataflowAPI/src/SymEval.C](dataflowAPI/src/SymEval.C)
- [dataflowAPI/src/SymEvalVisitors.h](dataflowAPI/src/SymEvalVisitors.h)
- [dataflowAPI/src/Visitors.C](dataflowAPI/src/Visitors.C)
- [dataflowAPI/src/debug_dataflow.C](dataflowAPI/src/debug_dataflow.C)
- [dataflowAPI/src/debug_dataflow.h](dataflowAPI/src/debug_dataflow.h)
- [dataflowAPI/src/slicing.C](dataflowAPI/src/slicing.C)
- [dataflowAPI/src/stackanalysis.C](dataflowAPI/src/stackanalysis.C)
- [dyninstAPI/src/Relocation/Transformers/Movement-adhoc.C](dyninstAPI/src/Relocation/Transformers/Movement-adhoc.C)
- [dyninstAPI/src/Relocation/Transformers/Movement-adhoc.h](dyninstAPI/src/Relocation/Transformers/Movement-adhoc.h)
- [dyninstAPI/src/Relocation/Widgets/StackModWidget.C](dyninstAPI/src/Relocation/Widgets/StackModWidget.C)
- [dyninstAPI/src/StackMod/StackAccess.C](dyninstAPI/src/StackMod/StackAccess.C)
- [instructionAPI/src/MultiRegister.C](instructionAPI/src/MultiRegister.C)
- [instructionAPI/src/Ternary.C](instructionAPI/src/Ternary.C)
- [parseAPI/src/StackTamperVisitor.C](parseAPI/src/StackTamperVisitor.C)
- [parseAPI/src/StackTamperVisitor.h](parseAPI/src/StackTamperVisitor.h)

</details>



The Stack Analysis system provides detailed tracking and analysis of how the stack is manipulated during program execution. It enables Dyninst to precisely determine the value of the stack pointer and frame pointer at any point in a function, track access to stack-allocated variables, and ensure stack-related modifications do not break program semantics during instrumentation. Stack Analysis is an essential foundation for many higher-level analyses, including program slicing, symbolic evaluation, and code relocation.

## Core Concepts

Stack Analysis revolves around tracking three key measurements:

1. **Stack Height**: The offset of the stack pointer from its value at function entry (calculated as `cur_stack_ptr - func_start_stack_ptr`).

2. **Stack Delta**: The change in stack pointer value across a region of code, typically a basic block (calculated as `block_end_stack_ptr - block_start_stack_ptr`).

3. **Stack Clean**: The amount a callee function adjusts the stack pointer before returning. This is particularly important in x86 calling conventions, where the caller pushes arguments onto the stack, but some callees may clean up these arguments themselves.

Sources: [dataflowAPI/src/stackanalysis.C:95-108]()

## Key Classes and Architecture

The Stack Analysis system is built around several interconnected classes:

```mermaid
classDiagram
    class StackAnalysis {
        -Function* func
        -BlockEffects* blockEffects
        -InstructionEffects* insnEffects
        -CallEffects* callEffects
        -Intervals* intervals_
        +find(Block*, Address, Absloc)
        +findSP(Block*, Address)
        +findFP(Block*, Address)
        -analyze()
        -genInsnEffects()
        -fixpoint()
        -summarize()
    }
    
    class Height {
        +static Height top
        +static Height bottom
        -Height_t height_
        -Type type_
        +isTop()
        +isBottom()
        +static Height meet(Height, Height)
    }
    
    class TransferFunc {
        -Absloc from
        -Absloc target
        -long delta
        -long abs
        +apply(AbslocState&)
        +static TransferFunc meet(TransferFunc, TransferFunc)
    }
    
    class SummaryFunc {
        -TransferSet accumFuncs
        +apply(Block*, AbslocState&, AbslocState&)
        +add(TransferFuncs&)
    }
    
    class Definition {
        -Address addr
        -Block* block
        -Absloc origLoc
        -Type type
    }
    
    class DefHeight {
        -Definition def
        -Height height
    }
    
    class DefHeightSet {
        -set~DefHeight~ defHeights
        +isTopSet()
        +isBottomSet()
        +getHeightSet()
    }
    
    StackAnalysis --> Height : uses
    StackAnalysis --> TransferFunc : creates
    StackAnalysis --> SummaryFunc : creates
    StackAnalysis --> DefHeightSet : queries
    DefHeightSet o-- DefHeight : contains
    DefHeight *-- Definition : references
    DefHeight *-- Height : references
    SummaryFunc o-- TransferFunc : accumulates
```

**Diagram: Stack Analysis Class Structure**

Sources: [dataflowAPI/h/stackanalysis.h:77-642]()

### Height Class

The `Height` class represents stack pointer offsets with three possible states:
- Concrete value: A specific numerical offset
- TOP: Unknown/uninitialized value
- BOTTOM: Conflicting values from different execution paths

The `meet` operation combines heights from different paths, using rules similar to those in lattice-based data flow analysis.

Sources: [dataflowAPI/h/stackanalysis.h:135-231]()

### Definition and DefHeight

- `Definition`: Tracks where a stack value is defined, including the block, address, and original location.
- `DefHeight`: Associates a `Definition` with a `Height` value.
- `DefHeightSet`: Manages sets of `DefHeight` objects, enabling tracking of multiple possible values.

Sources: [dataflowAPI/h/stackanalysis.h:85-134](), [dataflowAPI/h/stackanalysis.h:244-331]()

### Transfer Functions

`TransferFunc` models how instructions modify stack heights:
- Delta functions: Add/subtract a constant (e.g., push/pop instructions)
- Absolute functions: Set to a specific value (e.g., leave instruction)
- Copy functions: Copy from another register
- SIB functions: Scale-index-base addressing effects

`SummaryFunc` accumulates transfer functions to represent the effect of entire blocks or functions.

Sources: [dataflowAPI/h/stackanalysis.h:356-470]()

## Analysis Workflow

The Stack Analysis system follows an iterative data flow analysis approach:

```mermaid
flowchart TD
    A["Initialize Analysis\n(StackAnalysis constructor)"] --> B["Generate Instruction Effects\n(genInsnEffects)"]
    B --> C["Summarize Block Effects\n(summarizeBlocks)"]
    C --> D["Perform Fixpoint Analysis\n(fixpoint)"]
    D --> E["Create Stack Height Intervals\n(summarize)"]
    E --> F["Query Results\n(find/findSP/findFP)"]
    
    subgraph "Instruction Effect Generation"
        B1["Decode Instructions"] --> B2["Classify Instructions"]
        B2 --> B3["Create Transfer Functions"]
    end
    
    subgraph "Fixpoint Analysis"
        D1["Initialize Block Inputs"] --> D2["Apply Block Transfer Functions"]
        D2 --> D3["Propagate to Successors"]
        D3 --> D4["Check for Convergence"]
        D4 -- "Not Converged" --> D2
    end
    
    B -.-> B1
    D -.-> D1
```

**Diagram: Stack Analysis Workflow**

Sources: [dataflowAPI/src/stackanalysis.C:110-129](), [dataflowAPI/src/stackanalysis.C:132-179](), [dataflowAPI/src/stackanalysis.C:226-283](), [dataflowAPI/src/stackanalysis.C:285-361](), [dataflowAPI/src/stackanalysis.C:518-624]()

### Analysis Steps

1. **Initialization**: Create a `StackAnalysis` object for a function.
2. **Instruction Effect Generation**: Analyze each instruction to determine its effect on the stack.
3. **Block Summarization**: Combine instruction effects to create transfer functions for each basic block.
4. **Fixpoint Analysis**: Iteratively propagate stack heights through the control flow graph until a fixed point is reached.
5. **Interval Creation**: Create a mapping from program addresses to stack heights.
6. **Querying**: Access results with methods like `find()`, `findSP()`, or `findFP()`.

Sources: [dataflowAPI/src/stackanalysis.C:110-129]()

### Instruction Classification

The system handles different instruction types with specialized methods:

| Instruction Type | Handler Method | Effect on Stack |
|------------------|----------------|----------------|
| Push/Pop | `handlePushPop` | Decrements/increments SP by operand size |
| Add/Sub | `handleAddSub` | Directly modifies SP by a constant |
| Move | `handleMov` | Copies SP value to another register |
| Leave | `handleLeave` | Sets SP from FP, then pops FP |
| Call | `handleNormalCall` | Pushes return address and may allocate frame |
| Return | `handleReturn` | Pops return address and may clean arguments |

Sources: [dataflowAPI/src/stackanalysis.C:626-740]()

## Integration with Other Components

Stack Analysis provides critical information to several other Dyninst components:

```mermaid
graph TD
    SA["Stack Analysis"]
    
    SA --> SL["Slicing\n(dataflowAPI/src/slicing.C)"]
    SA --> SE["Symbolic Evaluation\n(dataflowAPI/src/SymEval.C)"]
    SA --> SM["Stack Modification\n(dyninstAPI/src/StackMod)"]
    SA --> RA["Region Analysis\n(dataflowAPI/src/AbslocInterface.C)"]
    
    SL --> DFG["Data Flow Graph"]
    SE --> AST["Symbolic ASTs"]
    SM --> CM["Code Modification"]
    RA --> VL["Variable Location"]
```

**Diagram: Stack Analysis Integration with Other Components**

Sources: [dataflowAPI/src/slicing.C:65-82](), [dataflowAPI/src/SymEval.C:70-111](), [dyninstAPI/src/Relocation/Transformers/Movement-adhoc.C:56-240]()

### Usage in Program Slicing

The program slicing system uses stack analysis to track data dependencies through stack variables:
- Maps stack offsets to abstract regions
- Identifies when memory accesses refer to the same stack location
- Handles stack pointer propagation through function calls

Sources: [dataflowAPI/src/slicing.C:283-318]()

### Usage in Symbolic Evaluation

The symbolic evaluation system uses stack analysis to:
- Replace stack pointer expressions with concrete offsets
- Simplify symbolic expressions involving stack-based variables
- Accurately model the effects of function calls on the stack

Sources: [dataflowAPI/src/SymEval.C:46-54](), [dataflowAPI/src/SymEvalVisitors.h:46-64]()

### Usage in Code Modification

Stack Analysis helps ensure correct instrumentation when modifying code:
- Identifies instructions that are sensitive to stack layout changes
- Ensures stack frame integrity during code relocation
- Adjusts displaced code to maintain correct stack access

Sources: [dyninstAPI/src/Relocation/Transformers/Movement-adhoc.C:68-237]()

## Using Stack Analysis

### Initializing Stack Analysis

```cpp
// Create a stack analysis object for a function
StackAnalysis sA(func);

// For functions with complex calling patterns:
StackAnalysis sA(func, callResolutionMap, functionSummaries);
```

Sources: [dataflowAPI/h/stackanalysis.h:498-503]()

### Querying Stack Heights

```cpp
// Find the height of the stack pointer at a specific address
StackAnalysis::Height spHeight = sA.findSP(block, addr);

// Find the height of the frame pointer
StackAnalysis::Height fpHeight = sA.findFP(block, addr);

// Find the height of any register that may contain a stack pointer value
StackAnalysis::Height regHeight = sA.find(block, addr, Absloc(reg));
```

Sources: [dataflowAPI/h/stackanalysis.h:508-517]()

### Interpreting Results

```cpp
// Check if the height is known
if (height.isTop()) {
    // Unknown height
} else if (height.isBottom()) {
    // Conflicting height values from different paths
} else {
    // Concrete height value
    long offset = height.height();
}
```

Sources: [dataflowAPI/h/stackanalysis.h:196-202]()

### Getting All Stack Heights at an Address

```cpp
// Get all defined heights at a specific address
std::vector<std::pair<Absloc, StackAnalysis::Height>> heights;
sA.findDefinedHeights(block, addr, heights);

// Get all definitions with their heights
std::vector<std::pair<Absloc, StackAnalysis::DefHeightSet>> defHeights;
sA.findDefHeightPairs(block, addr, defHeights);
```

Sources: [dataflowAPI/h/stackanalysis.h:513-517]()

## Architecture Support

Stack Analysis handles architecture-specific details through abstraction layers:

- **Register Identification**: Uses `MachRegister` classes to identify stack and frame pointers for each architecture
- **Instruction Semantics**: Different handlers for architecture-specific instructions
- **Calling Conventions**: Accommodates different stack adjustment patterns

Supported architectures include:
- x86
- x86-64
- PowerPC (32/64-bit)
- AArch64 (ARM 64-bit)

Sources: [dataflowAPI/src/stackanalysis.C:793-813]()

## Summary

The Stack Analysis system provides a robust foundation for understanding and reasoning about stack behavior in binary programs. Through data flow analysis techniques, it accurately tracks stack pointer and frame pointer values throughout a function's execution. This capability is essential for many higher-level analyses in Dyninst, including program slicing, symbolic evaluation, and binary instrumentation.

By precisely modeling stack behavior, Stack Analysis enables Dyninst to perform complex program transformations while maintaining the correctness of stack operations, a critical requirement for robust binary instrumentation and analysis.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/hybridAnalysis.h](dyninstAPI/src/hybridAnalysis.h)
- [dyninstAPI/src/hybridCallbacks.C](dyninstAPI/src/hybridCallbacks.C)
- [dyninstAPI/src/hybridInstrumentation.C](dyninstAPI/src/hybridInstrumentation.C)
- [dyninstAPI/src/hybridOverwrites.C](dyninstAPI/src/hybridOverwrites.C)
- [parseAPI/src/BoundFactCalculator.C](parseAPI/src/BoundFactCalculator.C)
- [parseAPI/src/BoundFactCalculator.h](parseAPI/src/BoundFactCalculator.h)
- [parseAPI/src/BoundFactData.C](parseAPI/src/BoundFactData.C)
- [parseAPI/src/BoundFactData.h](parseAPI/src/BoundFactData.h)
- [parseAPI/src/IndirectASTVisitor.C](parseAPI/src/IndirectASTVisitor.C)
- [parseAPI/src/IndirectASTVisitor.h](parseAPI/src/IndirectASTVisitor.h)
- [parseAPI/src/IndirectAnalyzer.C](parseAPI/src/IndirectAnalyzer.C)
- [parseAPI/src/IndirectAnalyzer.h](parseAPI/src/IndirectAnalyzer.h)
- [parseAPI/src/JumpTableFormatPred.C](parseAPI/src/JumpTableFormatPred.C)
- [parseAPI/src/JumpTableFormatPred.h](parseAPI/src/JumpTableFormatPred.h)
- [parseAPI/src/JumpTableIndexPred.C](parseAPI/src/JumpTableIndexPred.C)
- [parseAPI/src/JumpTableIndexPred.h](parseAPI/src/JumpTableIndexPred.h)
- [parseAPI/src/SymbolicExpression.C](parseAPI/src/SymbolicExpression.C)
- [parseAPI/src/SymbolicExpression.h](parseAPI/src/SymbolicExpression.h)

</details>



This page documents the advanced capabilities in Dyninst that extend beyond basic binary instrumentation functionality. These features provide sophisticated mechanisms for security, complex control flow analysis, and program transformation.

For information about basic instrumentation APIs, see [API Usage](#7).
For information on core binary analysis, see [Binary Analysis](#3).

## Overview of Advanced Features

Dyninst's advanced features provide enhanced analysis and instrumentation capabilities:

```mermaid
graph TD
    subgraph "Dyninst Advanced Features"
        HI["Hybrid Instrumentation"]
        ICFA["Indirect Control Flow Analysis"]
        BFC["Bound Fact Calculation"]
        SE["Symbolic Expression Handling"]
    end
    
    HI -->|"uses results from"| ICFA
    ICFA -->|"relies on"| BFC
    BFC -->|"utilizes"| SE
```

## Hybrid Instrumentation

Hybrid Instrumentation is a security-focused instrumentation approach that protects analyzed code from being overwritten during execution. It provides mechanisms for dynamically detecting code modifications and enables secure instrumentation of self-modifying code.

### Operation Modes

Hybrid Instrumentation operates in two primary modes:

- **Defensive Mode** (`BPatch_defensiveMode`) - Protects analyzed code through memory page protection and shadows. Any attempted modification to instrumented code is detected.
- **Exploratory Mode** (`BPatch_exploratoryMode`) - Allows for more extensive analysis without the strict security mechanisms of defensive mode.

```mermaid
classDiagram
    class HybridAnalysis {
        -BPatch_hybridMode mode_
        -BPatch_process* proc_
        -HybridAnalysisOW* hybridow_
        +init() bool
        +instrumentFunction() bool
        +instrumentModule() bool
        +removeInstrumentation() void
        +badTransferCB() void
        +abruptEndCB() void
        +signalHandlerCB() void
    }
    
    class HybridAnalysisOW {
        -HybridAnalysis* hybrid_
        -std::set~owLoop*~ loops
        +overwriteAnalysis() void
        +deleteLoop() bool
        +instrumentOverwriteLoop() void
    }
    
    class owLoop {
        -int loopID_
        -HybridAnalysisOW* hybridow_
        -Address writeTarget_
        -bool activeStatus_
        -bool writesOwnPage_
        -std::set~BPatch_basicBlock*~ blocks
        +instrumentOverwriteLoop() void
    }
    
    HybridAnalysis --> "1" HybridAnalysisOW
    HybridAnalysisOW --> "*" owLoop
```

### Protection Mechanisms

Hybrid Instrumentation protects code through several mechanisms:

1. **Control Flow Monitoring**: Instruments code to detect unexpected control transfers
2. **Shadow Copies**: Maintains clean copies of original code to detect modifications
3. **Code Overwrite Detection**: Identifies loops that modify code and instruments them
4. **Signal Handler Management**: Tracks and instruments signal handlers to prevent exploits

### Self-Modifying Code Handling

The `HybridAnalysisOW` class provides specialized handling for self-modifying code:

1. Identifies loops that modify code in memory
2. Creates "overwrite loops" (`owLoop` objects) to track these modifications
3. Instruments these loops to monitor when and how code is modified
4. Synchronizes shadow copies with the original code when modifications occur

Sources: [dyninstAPI/src/hybridInstrumentation.C:101-285](), [dyninstAPI/src/hybridOverwrites.C:70-164](), [dyninstAPI/src/hybridCallbacks.C:53-96]()

## Indirect Control Flow Analysis

Indirect Control Flow Analysis resolves indirect jumps and calls, which is essential for creating accurate control flow graphs. This subsystem provides sophisticated analysis for determining the targets of indirect control transfers, with particular emphasis on jump tables.

### Architecture

```mermaid
classDiagram
    class IndirectControlFlowAnalyzer {
        -Function* func
        -Block* block
        -std::set~Block*~ reachable
        -ThunkData thunks
        +NewJumpTableAnalysis() bool
        -GetAllReachableBlock() void
        -FindAllThunks() void
        -ReadTable() void
    }
    
    class JumpTableFormatPred {
        -ParseAPI::Function* func
        -ParseAPI::Block* block
        -bool jumpTableFormat
        -bool findIndex
        -AbsRegion index
        -Assignment::Ptr indexLoc
        -AST::Ptr jumpTargetExpr
        +modifyCurrentFrame() bool
    }
    
    class JumpTableIndexPred {
        -ParseAPI::Function* func
        -ParseAPI::Block* block
        -AbsRegion index
        -bool findBound
        -StridedInterval bound
        +modifyCurrentFrame() bool
        +IsIndexBounded() bool
    }
    
    IndirectControlFlowAnalyzer ..> JumpTableFormatPred: uses
    IndirectControlFlowAnalyzer ..> JumpTableIndexPred: uses
```

### Jump Table Analysis Process

The `NewJumpTableAnalysis` method in `IndirectControlFlowAnalyzer` processes indirect jumps through these steps:

1. **Reachability Analysis**: Identifies all blocks that can reach the block containing the indirect jump
2. **Thunk Detection**: Identifies compiler-generated thunks that assist with addressing
3. **Jump Table Format Analysis**: Determines the structure of the jump table (base address + index * stride)
4. **Index Bound Analysis**: Calculates the lower and upper bounds of the index variable
5. **Table Reading**: Reads each entry in the jump table to identify potential targets

```mermaid
graph TD
    start[Indirect Jump Encountered] --> reach["GetAllReachableBlock()"]
    reach --> thunks["FindAllThunks()"]
    thunks --> format["Determine Jump Table Format"]
    format --> bounds["Calculate Index Bounds"]
    bounds --> read["Read Jump Table Entries"]
    read --> edges["Add Control Flow Edges"]
    
    format --> jump_format["JumpTableFormatPred"]
    bounds --> index_bounds["JumpTableIndexPred"]
    index_bounds --> bound_calc["BoundFactCalculator"]
```

### Thunk Analysis

Thunks are small code sequences generated by compilers to help with position-independent code and addressing. The `FindAllThunks` method analyzes instructions to identify thunks:

1. Scans all blocks that can reach the indirect jump
2. Identifies call instructions that have particular thunk patterns
3. Records register values stored by the thunk (often return addresses)
4. Uses this information during jump table analysis

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/IndirectAnalyzer.C:265-310](), [parseAPI/src/JumpTableFormatPred.C:16-67]()

## Bound Fact Calculation

Bound Fact Calculation is a data flow analysis framework that calculates possible value ranges for variables. This is crucial for determining the bounds of jump table indices and other indirect control flow constructs.

### Key Components

```mermaid
classDiagram
    class StridedInterval {
        +int64_t stride
        +int64_t low
        +int64_t high
        +Join() void
        +Add() void
        +Mul() void
        +And() void
        +Or() void
        +Intersect() void
    }
    
    class BoundFact {
        +map~AST::Ptr, StridedInterval*~ fact
        +vector~Relation*~ relation
        +Meet() void
        +GenFact() void
        +KillFact() void
        +ConditionalJumpBound() bool
    }
    
    class BoundFactsCalculator {
        -Function* func
        -GraphPtr slice
        -map~Node::Ptr, BoundFact*~ boundFactsIn
        -map~Node::Ptr, BoundFact*~ boundFactsOut
        +CalculateBoundedFacts() bool
        -DetermineAnalysisOrder() void
        -Meet() BoundFact*
        -CalcTransferFunction() void
    }
    
    BoundFactsCalculator --> BoundFact: uses
    BoundFact --> StridedInterval: contains
```

### Strided Intervals

The `StridedInterval` class represents a range of values with a specified stride:

- `stride`: The step between consecutive values
- `low`: The lower bound of the interval
- `high`: The upper bound of the interval

For example, the interval 2[0,8] represents the values {0, 2, 4, 6, 8}.

Special cases:
- `stride = 0`: Represents a single constant value
- `stride < 0`: Represents the empty set (bottom)

### Data Flow Analysis

The `BoundFactsCalculator` performs data flow analysis to calculate bounds:

1. **Analysis Order**: Determines the order of analysis by finding strongly connected components (SCCs)
2. **Meet Operation**: Combines facts from different paths by joining intervals
3. **Transfer Function**: Calculates how instructions affect bounds
4. **Fixed Point Iteration**: Iterates until a fixed point is reached

```mermaid
graph TD
    subgraph "BoundFactsCalculator::CalculateBoundedFacts()"
        determine["DetermineAnalysisOrder()"]
        analyze[["For each SCC in topological order"]]
        workList["Initialize worklist with SCC nodes"]
        
        subgraph "Fixed Point Iteration"
            node["Take node from worklist"]
            meet["Meet(node) - Combine incoming facts"]
            transfer["CalcTransferFunction() - Apply transfer function"]
            update["Update boundFactsOut"]
            add["Add successors to worklist"]
        end
        
        determine --> analyze
        analyze --> workList
        workList --> node
        node --> meet
        meet --> transfer
        transfer --> update
        update --> add
        add --"If changed"--> node
    end
```

Sources: [parseAPI/src/BoundFactCalculator.C:143-258](), [parseAPI/src/BoundFactData.C:19-61](), [parseAPI/src/BoundFactData.C:98-192]()

## Symbolic Expression Handling

Symbolic Expression Handling provides utilities for manipulating and analyzing symbolic expressions represented as abstract syntax trees (ASTs). This is essential for understanding program semantics during analysis.

### Abstract Syntax Trees

The system uses three main types of AST nodes:

- `VariableAST`: Represents variables like registers and memory locations
- `ConstantAST`: Represents constant values
- `RoseAST`: Represents operations (addition, multiplication, etc.)

```mermaid
classDiagram
    class AST {
        +getID()
        +numChildren()
        +format()
    }
    
    class VariableAST {
        +Variable val
    }
    
    class ConstantAST {
        +Constant val
    }
    
    class RoseAST {
        +ROSEOperation val
        +child(unsigned)
        +setChild(unsigned, AST::Ptr)
    }
    
    AST <|-- VariableAST
    AST <|-- ConstantAST
    AST <|-- RoseAST
```

### Key Operations

The `SymbolicExpression` class provides key operations for manipulating ASTs:

- `SimplifyAnAST`: Simplifies ASTs by folding constants and eliminating redundant operations
- `SubstituteAnAST`: Substitutes variables in ASTs
- `DeepCopyAnAST`: Creates deep copies of ASTs
- `ExpandAssignment`: Expands assignments into symbolic expressions

### AST Visitors

Various visitor classes traverse and analyze ASTs:

- `SimplifyVisitor`: Simplifies ASTs
- `BoundCalcVisitor`: Calculates bounds for expressions
- `JumpTableFormatVisitor`: Identifies jump table formats
- `JumpTableReadVisitor`: Reads jump table entries

```mermaid
classDiagram
    class ASTVisitor {
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
        +visit(ConstantAST*) AST::Ptr
    }
    
    class SimplifyVisitor {
        +visit(RoseAST*) AST::Ptr
    }
    
    class BoundCalcVisitor {
        +map~AST*, StridedInterval*~ bound
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
        +visit(ConstantAST*) AST::Ptr
        +IsResultBounded() bool
        +GetResultBound() StridedInterval*
    }
    
    class JumpTableFormatVisitor {
        +visit(RoseAST*) AST::Ptr
        +visit(VariableAST*) AST::Ptr
    }
    
    ASTVisitor <|-- SimplifyVisitor
    ASTVisitor <|-- BoundCalcVisitor
    ASTVisitor <|-- JumpTableFormatVisitor
```

Sources: [parseAPI/src/IndirectASTVisitor.C:8-96](), [parseAPI/src/IndirectASTVisitor.C:234-291](), [parseAPI/src/SymbolicExpression.C:14-46]()

## Feature Integration Example

The following example demonstrates how these advanced features work together to analyze an indirect jump:

1. **Hybrid Instrumentation** detects an indirect jump through the `badTransferCB` callback
2. The callback triggers **Indirect Control Flow Analysis** to analyze the jump
3. `IndirectControlFlowAnalyzer::NewJumpTableAnalysis` is called to analyze the jump table
4. The analyzer uses **Jump Table Format Analysis** to determine the structure of the jump table
5. **Bound Fact Calculation** is used to determine the bounds of the jump table index
6. **Symbolic Expression Handling** represents and analyzes the expressions involved
7. The analyzer reads the jump table entries to determine the potential targets
8. Control flow edges are added to the CFG for each target
9. **Hybrid Instrumentation** uses these edges to protect the code from being overwritten

```mermaid
sequenceDiagram
    participant HI as HybridAnalysis
    participant ICFA as IndirectControlFlowAnalyzer
    participant JTF as JumpTableFormatPred
    participant JTI as JumpTableIndexPred
    participant BFC as BoundFactsCalculator
    participant SE as SymbolicExpression
    
    HI->>HI: badTransferCB(point, target)
    HI->>ICFA: NewJumpTableAnalysis()
    ICFA->>ICFA: GetAllReachableBlock()
    ICFA->>ICFA: FindAllThunks()
    ICFA->>JTF: Format analysis
    JTF->>SE: Simplify expressions
    JTF-->>ICFA: Format information
    ICFA->>JTI: Index bound analysis
    JTI->>BFC: CalculateBoundedFacts()
    BFC->>SE: Symbolic evaluation
    BFC-->>JTI: Bound information
    JTI-->>ICFA: Index bounds
    ICFA->>ICFA: ReadTable()
    ICFA-->>HI: Target edges
    HI->>HI: Add edges to CFG
```

## Hybrid Instrumentation and Code Overwrite Protection

Hybrid Instrumentation provides additional capabilities specifically for detecting and handling code overwrites:

### Overwrite Loops

The `HybridAnalysisOW` class identifies and instruments loops that modify code:

1. Identifies loops that write to memory pages containing code
2. Creates `owLoop` objects to track these loops
3. Instruments the loops to monitor their behavior
4. Handles code modifications when they occur

```mermaid
graph TD
    subgraph "Code Overwrite Handling"
        detect["Detect write to code page"]
        analyze["overwriteAnalysis()"]
        create["Create owLoop"]
        instrument["instrumentOverwriteLoop()"]
        monitor["Monitor execution"]
        handle["Handle modification when detected"]
    end
    
    detect --> analyze
    analyze --> create
    create --> instrument
    instrument --> monitor
    monitor --> handle
```

### Shadow Synchronization

When code is modified, Hybrid Instrumentation can:

1. Synchronize shadow copies with modified code
2. Re-analyze the modified code to discover new functions
3. Re-instrument the new functions
4. Protect the new code from further modifications

Sources: [dyninstAPI/src/hybridOverwrites.C:70-209](), [dyninstAPI/src/hybridOverwrites.C:330-363]()

## Conclusion

Dyninst's advanced features provide sophisticated capabilities for binary analysis and instrumentation:

1. **Hybrid Instrumentation** provides secure instrumentation with code overwrite protection
2. **Indirect Control Flow Analysis** resolves complex control flow like jump tables
3. **Bound Fact Calculation** determines variable value ranges through data flow analysis
4. **Symbolic Expression Handling** manipulates and analyzes program expressions

These features work together to handle challenging binary analysis scenarios, making Dyninst a powerful tool for program analysis, instrumentation, and transformation.

---

# Page: Hybrid Instrumentation

# Hybrid Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/src/hybridAnalysis.h](dyninstAPI/src/hybridAnalysis.h)
- [dyninstAPI/src/hybridCallbacks.C](dyninstAPI/src/hybridCallbacks.C)
- [dyninstAPI/src/hybridInstrumentation.C](dyninstAPI/src/hybridInstrumentation.C)
- [dyninstAPI/src/hybridOverwrites.C](dyninstAPI/src/hybridOverwrites.C)

</details>



## Purpose and Scope

Hybrid Instrumentation in Dyninst provides a mechanism to safely analyze and instrument binaries that may employ anti-analysis techniques such as self-modifying code, dynamic code generation, or unpredictable control flow. It combines defensive monitoring with exploratory analysis to handle security-sensitive scenarios, particularly for malware analysis.

This document explains the architecture and operation of Dyninst's hybrid instrumentation system, focusing on how it detects and handles code overwrites, discovers new code through execution, and manages dynamic control transfers. For information about standard dynamic instrumentation, see [Dynamic Instrumentation](#5).

Sources: [dyninstAPI/src/hybridAnalysis.h:1-40]()

## Hybrid Analysis Modes

Dyninst supports three primary instrumentation modes:

| Mode | Description | Use Case |
|------|-------------|----------|
| `BPatch_defensiveMode` | Protects analyzed code and detects modifications | Analyzing potentially hostile code |
| `BPatch_exploratoryMode` | Actively discovers and instruments code during execution | Code with dynamic generation patterns |
| `BPatch_normalMode` | Standard instrumentation without special security measures | Trusted, static binaries |

The hybrid instrumentation system primarily operates in defensive or exploratory mode.

Sources: [dyninstAPI/src/hybridInstrumentation.C:100-120](), [dyninstAPI/src/hybridAnalysis.h:60-70]()

## Architecture

```mermaid
graph TD
    subgraph "Hybrid Instrumentation System"
        HA["HybridAnalysis"] --> HOW["HybridAnalysisOW"]
        HA --> BAD["badTransferCB"]
        HA --> SIG["signalHandlerCB"]
        HA --> INSTR["instrumentFunction"]
        HA --> PARSE["parseNewEdgeInFunction"]
        
        HOW --> OWL["owLoop"]
        HOW --> OWCB["overwriteSignalCB"]
        HOW --> OWANAL["overwriteAnalysis"]
    end
    
    subgraph "Dyninst Core"
        PROC["BPatch_process"]
        FUNC["BPatch_function"]
        MOD["BPatch_module"]
        POINT["BPatch_point"]
    end
    
    PROC --> HA
    HA --> PROC
    HA --> FUNC
    HA --> MOD
    HA --> POINT
    HOW --> PROC
```

The Hybrid Instrumentation system consists of two main components:

1. **HybridAnalysis**: The main controller that manages instrumentation strategies and callbacks for code discovery.
2. **HybridAnalysisOW**: A specialized component that handles code overwrites (OW) and maintains shadow pages.

These components work with Dyninst's core abstractions like processes, functions, modules, and instrumentation points.

Sources: [dyninstAPI/src/hybridAnalysis.h:62-70](), [dyninstAPI/src/hybridAnalysis.h:233-245]()

## Initialization and Setup

When hybrid analysis is initialized, it:

1. Instruments target modules with control-transfer detection
2. Sets up protection for analyzed code (in defensive mode)
3. Registers callbacks for monitoring execution

```mermaid
sequenceDiagram
    participant App as "User Code"
    participant Proc as "BPatch_process"
    participant HA as "HybridAnalysis"
    participant Mods as "Modules"
    
    App->>Proc: getHybridAnalysis()
    App->>HA: init()
    HA->>Mods: instrumentModule(mod, true)
    loop For each function
        HA->>HA: instrumentFunction(func, useInsertionSet)
    end
    alt BPatch_defensiveMode
        HA->>Proc: protectAnalyzedCode()
    end
    HA-->>App: true/false (success)
```

Initial instrumentation identifies points such as:
- Unresolved control transfers
- Function exits
- Abrupt ends of code regions

Each of these points is instrumented with appropriate callbacks to detect and respond to execution events.

Sources: [dyninstAPI/src/hybridInstrumentation.C:117-202]()

## Control Flow Discovery

One of the key features of hybrid instrumentation is its ability to discover and parse new code paths as they are executed.

```mermaid
flowchart TD
    A["Execution Reaches\nUnresolved Control Transfer"]
    B["badTransferCB Called"]
    C{"Control Transfer Type?"}
    D["Parse at Call Target"]
    E["Parse After Call\n(Return Path)"]
    F["Add Indirect Edge"]
    G["Instrument New Code"]
    
    A --> B
    B --> C
    C -->|"Call"| D
    C -->|"Return"| E
    C -->|"Jump"| F
    D --> G
    E --> G
    F --> G
```

### Handling Different Control Transfer Types

1. **Function Calls**: When an instrumented call instruction executes:
   - The target address is captured
   - New code at the target is parsed if necessary
   - If the function returns, the fallthrough path is also parsed

2. **Returns**: When a function returns:
   - The return address is captured
   - The fallthrough code after the original call is parsed
   - Appropriate instrumentation is added for the new code path

3. **Indirect Jumps**: When an indirect jump executes:
   - The target address is captured
   - An edge is added to the control flow graph
   - The target code is parsed and instrumented if necessary

This approach allows progressive discovery of code paths that might not be visible to static analysis.

Sources: [dyninstAPI/src/hybridCallbacks.C:631-911](), [dyninstAPI/src/hybridInstrumentation.C:725-790]()

## Code Overwrite Protection

The hybrid instrumentation system provides special handling for self-modifying code through the `HybridAnalysisOW` class.

```mermaid
graph TD
    A["Memory Write to\nProtected Page"] --> B["overwriteSignalCB\nTriggered"]
    B --> C{"Is write part of\nexisting loop?"}
    C -->|"Yes"| D["Add page to\nexisting shadow map"]
    C -->|"No"| E["Create new owLoop"]
    E --> F{"Can identify\nwrite loop?"}
    F -->|"Yes"| G["Instrument loop exits"]
    F -->|"No"| H["Instrument after\nwrite instruction"]
    G --> I["Make shadow copy\nof modified page"]
    H --> I
    D --> I
    I --> J["Allow write\nto proceed"]
    J --> K["Monitor for\ncontrol transfers\nout of loop"]
```

### Shadow Page Management

When code is about to be overwritten:

1. A shadow copy of the original code page is created
2. Write permissions are restored to the original page
3. The write operation is allowed to proceed
4. Control transfers out of the modified region are monitored
5. When execution leaves the region, the modified code is analyzed

This approach allows safe analysis of self-modifying code without interfering with its behavior.

### Loop Identification

The system attempts to identify loops containing code-modifying instructions:

1. Find a basic block loop containing the write instruction
2. Ensure the loop has no unresolved control flow
3. Instrument all exit points from the loop
4. When the loop exits, analyze the modified code

If a suitable loop cannot be identified, instrumentation is placed immediately after the write instruction.

Sources: [dyninstAPI/src/hybridOverwrites.C:1368-1474](), [dyninstAPI/src/hybridOverwrites.C:1150-1324]()

## Overwrite Analysis Process

When instrumentation detects the end of a code-modifying sequence:

```mermaid
sequenceDiagram
    participant Loop as "owLoop"
    participant OW as "HybridAnalysisOW"
    participant Proc as "BPatch_process"
    participant HA as "HybridAnalysis"
    participant CB as "User Callbacks"
    
    Loop->>OW: overwriteAnalysis(point, loopID)
    OW->>Proc: overwriteAnalysisUpdate(shadowMap, ...)
    Proc-->>OW: deadBlocks, modifiedFunctions
    OW->>HA: removeInstrumentation(func)
    OW->>HA: instrumentModule(mod)
    OW->>CB: bpatchEndCB(deadBlocks, ...)
    OW->>OW: deleteLoop(loop)
    OW->>Proc: protectAnalyzedCode()
```

1. Shadow pages are compared with current memory to identify changes
2. Modified code regions are parsed and analyzed
3. Instrumentation is removed from modified functions
4. New code is discovered and instrumented
5. User callbacks are notified of code changes
6. The overwrite loop tracking structure is cleaned up
7. Code protection is restored

This process ensures that modified code is properly analyzed while maintaining the integrity of the analysis infrastructure.

Sources: [dyninstAPI/src/hybridOverwrites.C:1150-1324]()

## Signal Handler Management

Hybrid instrumentation provides special handling for signal and exception handlers:

1. When a signal occurs, the system captures information about the handler
2. Handler entry points are instrumented to track context information
3. Handler exit points are monitored to capture where execution will resume
4. If execution resumes at a new location, that code is parsed and instrumented

This approach helps analyze binaries that use structured exception handling or other signal-based control flow mechanisms.

Sources: [dyninstAPI/src/hybridCallbacks.C:166-242](), [dyninstAPI/src/hybridCallbacks.C:380-417]()

## Key Data Structures

### HybridAnalysis Class

The main controller class contains:

- Instrumentation state tracking
- Callback handlers for various events
- Parsers for new code regions
- Mode management

### owLoop Class

Represents a potential code overwrite sequence:

| Member | Purpose |
|--------|---------|
| `blocks` | Basic blocks in the overwrite loop |
| `snippets` | Instrumentation snippets at exit points |
| `shadowMap` | Original copies of modified pages |
| `writeInsns` | Addresses of write instructions |
| `unresExits_` | Unresolved exit points from the loop |

This structure helps track and manage the lifecycle of a code-modifying sequence.

Sources: [dyninstAPI/src/hybridAnalysis.h:240-302]()

## Callback Integration

The hybrid instrumentation system provides callback mechanisms for user code to respond to discoveries and modifications:

```mermaid
graph LR
    subgraph "User Code"
        UCB["User Callbacks"]
    end
    
    subgraph "Hybrid System"
        HA["HybridAnalysis"]
        HOW["HybridAnalysisOW"]
    end
    
    HA -->|"registerCodeDiscoveryCallback"| UCB
    HOW -->|"registerCodeOverwriteCallbacks"| UCB
    UCB -->|"codeDiscoveryCB"| HA
    UCB -->|"beginOverwriteCB/endOverwriteCB"| HOW
```

Available callbacks include:

1. **Code Discovery**: Notifies when new code regions are discovered
2. **Signal Handler Detection**: Reports when signal handlers are identified
3. **Overwrite Begin/End**: Signals the start and end of code modification sequences

These callbacks allow integration with higher-level analysis tools or visualization systems.

Sources: [dyninstAPI/src/hybridCallbacks.C:130-160](), [dyninstAPI/src/hybridAnalysis.h:149-152]()

## Example Usage Flow

A typical usage flow for hybrid instrumentation:

1. Initialize the process with the desired hybrid mode
2. Register callbacks for code discovery and overwrites
3. Begin execution and let the hybrid system monitor behavior
4. Respond to callbacks as needed to track program activity
5. Analyze discovered code and modifications

The hybrid instrumentation system handles the complexities of dynamic code behavior while presenting a clean interface to higher-level analysis tools.

Sources: [dyninstAPI/src/hybridInstrumentation.C:100-202]()

## Limitations and Considerations

When using hybrid instrumentation, consider the following:

1. **Performance Impact**: The additional monitoring and code protection introduces overhead
2. **Memory Usage**: Shadow copies of modified pages consume additional memory
3. **Mode Transitions**: Changing between defensive and exploratory modes after analysis has started is not supported
4. **Inter-Module Control Flow**: Special handling may be required for transfers between different modules

These considerations should guide the choice of analysis mode and configuration settings for specific use cases.

Sources: [dyninstAPI/src/hybridInstrumentation.C:211-228]()

---

# Page: Indirect Control Flow Analysis

# Indirect Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [parseAPI/src/BoundFactCalculator.C](parseAPI/src/BoundFactCalculator.C)
- [parseAPI/src/BoundFactCalculator.h](parseAPI/src/BoundFactCalculator.h)
- [parseAPI/src/BoundFactData.C](parseAPI/src/BoundFactData.C)
- [parseAPI/src/BoundFactData.h](parseAPI/src/BoundFactData.h)
- [parseAPI/src/IndirectASTVisitor.C](parseAPI/src/IndirectASTVisitor.C)
- [parseAPI/src/IndirectASTVisitor.h](parseAPI/src/IndirectASTVisitor.h)
- [parseAPI/src/IndirectAnalyzer.C](parseAPI/src/IndirectAnalyzer.C)
- [parseAPI/src/IndirectAnalyzer.h](parseAPI/src/IndirectAnalyzer.h)
- [parseAPI/src/JumpTableFormatPred.C](parseAPI/src/JumpTableFormatPred.C)
- [parseAPI/src/JumpTableFormatPred.h](parseAPI/src/JumpTableFormatPred.h)
- [parseAPI/src/JumpTableIndexPred.C](parseAPI/src/JumpTableIndexPred.C)
- [parseAPI/src/JumpTableIndexPred.h](parseAPI/src/JumpTableIndexPred.h)
- [parseAPI/src/SymbolicExpression.C](parseAPI/src/SymbolicExpression.C)
- [parseAPI/src/SymbolicExpression.h](parseAPI/src/SymbolicExpression.h)

</details>



## Purpose and Scope

This document explains how Dyninst analyzes and resolves indirect control flow instructions in binary programs. Indirect control flow occurs when the target address of a jump or call is not directly encoded in the instruction but is computed at runtime. Examples include jump tables (generated from switch statements), virtual method calls, and function pointers.

The Indirect Control Flow Analysis system identifies possible targets of indirect jumps and calls, which is essential for constructing accurate control flow graphs and enabling effective binary instrumentation. This analysis focuses primarily on resolving jump tables, which are the most common form of indirect control flow in compiled code.

For information about hybrid instrumentation that provides additional security for patching indirect control transfers, see section 6.1.

Sources: [parseAPI/src/IndirectAnalyzer.h:1-47](), [parseAPI/src/IndirectAnalyzer.C:65-214]()

## System Architecture

The indirect control flow analysis in Dyninst consists of several interacting components that work together to identify and resolve the targets of indirect jumps and calls:

```mermaid
flowchart TD
    subgraph "Indirect Control Flow Analysis"
        ICFA["IndirectControlFlowAnalyzer"]
        TA["Thunk Analysis"]
        JFA["Jump Table Format Analysis"]
        IBA["Index Bound Analysis"]
        TR["Table Reading"]
    end

    ICFA --> TA
    ICFA --> JFA
    ICFA --> IBA
    ICFA --> TR

    subgraph "Supporting Components"
        BFC["BoundFactCalculator"]
        SV["Strided Intervals"]
        SE["Symbolic Expression"]
        SL["Slicer"]
    end

    IBA --> BFC
    BFC --> SV
    JFA --> SE
    IBA --> SL
    
    CFG["Control Flow Graph"] --> ICFA
    ICFA --> Edges["New CFG Edges"]
```

The analysis is initiated from the `IndirectControlFlowAnalyzer` class, which orchestrates the entire process. The workflow consists of several key steps:

1. **Reachability Analysis**: Identify all blocks that can reach the block containing the indirect jump
2. **Thunk Detection**: Locate special code patterns ("thunks") that compute addresses used in position-independent code
3. **Jump Table Format Analysis**: Identify the format of potential jump tables
4. **Index Bound Analysis**: Determine the range of possible indices into the jump table
5. **Table Reading**: Read the actual jump table targets from memory based on the determined format and bounds

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/IndirectAnalyzer.h:15-43]()

## Jump Table Analysis

The analysis of jump tables is the primary focus of the indirect control flow resolver. Jump tables are typically generated by compilers from switch statements and consist of an array of addresses that are indexed by a computed value.

### Jump Table Components and Analysis Steps

```mermaid
flowchart TD
    subgraph "Jump Table Components"
        JT["Jump Table in Memory"]
        BASE["Table Base Address"]
        IDX["Index Value/Register"]
        SCALE["Index Scaling"]
        TARGET["Target Address Computation"]
    end

    subgraph "Analysis Steps"
        FORMAT["1. Identify Jump Table Format"]
        BOUND["2. Determine Index Bounds"]
        READ["3. Read Table Entries"]
        EDGES["4. Create CFG Edges"]
    end

    JT --- FORMAT
    BASE --- FORMAT
    IDX --- FORMAT
    SCALE --- FORMAT
    TARGET --- FORMAT

    FORMAT --> BOUND
    BOUND --> READ
    READ --> EDGES
```

The jump table analysis follows these steps:

1. **Format Analysis**: Determine the computation pattern used to access the jump table. This includes identifying:
   - The index register
   - The table base address
   - The scaling factor for the index
   - The memory read size and pattern

2. **Index Bound Analysis**: Calculate the upper and lower bounds of the index to avoid reading past the end of the table.

3. **Table Reading**: Use the format information and bounds to read the actual jump table entries from memory.

4. **Edge Creation**: Create control flow edges from the indirect jump to each resolved target.

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/JumpTableFormatPred.C:16-356]()

### Jump Table Format Recognition

The `JumpTableFormatPred` class analyzes the computation leading to an indirect jump to determine if it matches a jump table pattern. Common patterns include:

```
target = *(table_base + index * scale)
```

Or more complex patterns like:

```
temp = (index & mask) * scale
target = *(table_base + temp)
```

The analysis builds a symbolic representation of the computation and checks if it matches known patterns.

Sources: [parseAPI/src/JumpTableFormatPred.C:16-356](), [parseAPI/src/JumpTableFormatPred.h:1-58]()

### Index Bound Analysis

Determining the bounds of the index is crucial for safely reading the jump table. The `JumpTableIndexPred` and `BoundFactCalculator` classes perform this analysis by:

1. Building a program slice focusing on the computation of the index value
2. Performing dataflow analysis to determine possible value ranges
3. Tracking bounds through comparisons, masking operations, and other constraints

The bound information is represented using "strided intervals" which capture the range and stride of possible values.

Sources: [parseAPI/src/JumpTableIndexPred.C:1-324](), [parseAPI/src/BoundFactCalculator.C:1-534]()

### Table Reading

Once the format and bounds are determined, the system reads the actual jump table from memory:

```cpp
void IndirectControlFlowAnalyzer::ReadTable(AST::Ptr jumpTargetExpr,
                                            AbsRegion index,
                                            StridedInterval &indexBound,
                                            int memoryReadSize,
                                            bool isZeroExtend,
                                            set<Address> &constAddr,
                                            std::vector<std::pair<Address, EdgeTypeEnum> > &targetEdges,
                                            Address &minReadAddress,
                                            Address &maxReadAddress,
                                            int &indexStride,
                                            std::map<Address, Address>& entries) {
    // ...
}
```

This method:
1. Iterates through the range of possible index values
2. Uses the jump table format expression to compute the address for each index
3. Reads the target address from memory
4. Validates that the target is a valid code address
5. Adds the target to the list of outgoing edges

Sources: [parseAPI/src/IndirectAnalyzer.C:312-359]()

## Thunk Analysis

Thunks are small code sequences used to compute addresses, often seen in position-independent code. They play an important role in resolving indirect control flow.

### Thunk Detection

```mermaid
flowchart TD
    subgraph "Thunk Detection"
        SCAN["Scan Reachable Blocks"]
        CALL["Identify Call Instructions"]
        THUNK["Check If Target Is Thunk"]
        REG["Identify Register Written By Thunk"]
        VALUE["Extract PC Value + Adjustment"]
    end

    SCAN --> CALL
    CALL --> THUNK
    THUNK --> REG
    THUNK --> VALUE
    
    subgraph "Thunk Usage"
        STORE["Stored Thunk Data"]
        RESOLVE["Resolve Register Values During Analysis"]
    end
    
    REG --> STORE
    VALUE --> STORE
    STORE --> RESOLVE
```

The system detects thunks by:

1. Scanning all blocks reachable from the block containing the indirect jump
2. Identifying call instructions that might be calls to thunks
3. Analyzing the target of the call to determine if it's a thunk (by checking if it immediately writes to a register)
4. Recording the register and the value stored (typically the return address plus an adjustment)

This information is later used during jump table analysis to resolve register values that come from thunks.

Sources: [parseAPI/src/IndirectAnalyzer.C:264-310]()

## Bound Fact Analysis

The bound fact analysis is a sophisticated dataflow analysis that determines possible value ranges for variables used in indirect control flow.

### Strided Intervals

The core data structure for representing value bounds is the `StridedInterval`, which represents a set of values with a stride:

```
stride[low, high]
```

Where:
- `stride` is the step between consecutive values (e.g., 4 for word-aligned values)
- `low` is the minimum value
- `high` is the maximum value

For example, `4[0,28]` represents the set {0, 4, 8, 12, 16, 20, 24, 28}.

Special cases:
- `0[x,x]` represents a constant value x
- `-1[0,0]` represents the empty set (bottom)
- `1[min,max]` with min and max at their limits represents any value (top)

Sources: [parseAPI/src/BoundFactData.h:22-75](), [parseAPI/src/BoundFactData.C:1-359]()

### Dataflow Analysis

The `BoundFactCalculator` implements an iterative dataflow analysis to determine bounds:

```mermaid
flowchart TD
    subgraph "Dataflow Analysis"
        SCCs["1. Identify Strongly Connected Components"]
        ORDER["2. Determine Analysis Order"]
        ITERATE["3. Iterative Analysis Within SCCs"]
        MEET["4. Meet Operation (Join Facts)"]
        TRANSFER["5. Transfer Functions (Update Facts)"]
    end

    SCCs --> ORDER
    ORDER --> ITERATE
    ITERATE --> MEET
    MEET --> TRANSFER
    TRANSFER -->|"Until Fixed Point"| ITERATE
    
    subgraph "Transfer Functions"
        ADD["Addition"]
        MUL["Multiplication"]
        AND["Bitwise AND"]
        DEREF["Memory Read"]
        COMPARE["Comparisons"]
    end
    
    TRANSFER --> ADD
    TRANSFER --> MUL
    TRANSFER --> AND
    TRANSFER --> DEREF
    TRANSFER --> COMPARE
```

The analysis:

1. Constructs a control flow graph of the relevant program slice
2. Identifies strongly connected components (SCCs) in the graph
3. Analyzes the components in topological order, with iterative analysis within SCCs
4. For each node, computes the meet of incoming facts and applies transfer functions
5. Continues until a fixed point is reached

The result is a bound fact for each program point, indicating the possible value ranges of variables.

Sources: [parseAPI/src/BoundFactCalculator.C:143-258](), [parseAPI/src/BoundFactCalculator.h:1-56]()

### Transfer Functions

The system implements transfer functions for various operations, modeling how they affect value bounds:

| Operation | Effect on Bounds |
|-----------|-----------------|
| Addition | Adds the bounds of operands |
| Multiplication | Multiplies bounds when one operand is constant |
| Bitwise AND | Typically produces [0, mask] where mask is the constant operand |
| Shift Left | Multiplies by 2^shift amount when shift is constant |
| Memory Read | Typically produces conservative bounds based on size |
| Comparison | Constrains bounds based on branch conditions |

The transfer functions are implemented in the `CalcTransferFunction` method and handle special cases like bitwise operations, flag settings, and register swaps.

Sources: [parseAPI/src/BoundFactCalculator.C:343-506](), [parseAPI/src/BoundFactData.C:97-245]()

## Example Workflows

### Jump Table Resolution

Here's a typical workflow for resolving a jump table:

1. **Identify the indirect jump instruction**:
   ```assembly
   jmp [rax*4 + 0x406000]
   ```

2. **Track the computation of the index register (rax)**:
   - Follow backward slice to find constraints on rax
   - Identify bounds checks like `cmp rax, 10` followed by conditional jumps
   - Determine that rax is bounded to [0, 10]

3. **Determine the jump table format**:
   - Base address: 0x406000
   - Index register: rax
   - Scale factor: 4
   - Memory read size: 4 or 8 bytes

4. **Read the jump table**:
   - Read addresses at 0x406000, 0x406004, 0x406008, ..., 0x406028
   - Validate that each address points to valid code

5. **Create edges in the CFG**:
   - Add edges from the indirect jump to each target address
   - Annotate edges as INDIRECT type

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/JumpTableFormatPred.C:16-356]()

### Architecture-Specific Patterns

The analysis handles various architecture-specific patterns:

| Architecture | Common Jump Table Pattern |
|--------------|---------------------------|
| x86/x86-64   | `jmp [base + index*scale]` |
| ARM/AArch64  | Load table base to register, add index, load target, jump |
| PowerPC      | Load from TOC, add index, load target, jump |
| AMDGPU       | Special handling for `S_SETPC_B64` instructions |

The system includes special handling for TOC-based (Table of Contents) access patterns common in PowerPC binaries and specialized GPU instructions.

Sources: [parseAPI/src/IndirectAnalyzer.C:99-133](), [parseAPI/src/JumpTableFormatPred.C:67-77]()

## Limitations and Special Cases

The analysis has several limitations and special cases it handles:

1. **Variable argument functions**: Special pattern detection for functions with variable numbers of arguments

2. **Incomplete bounds**: When precise bounds cannot be determined, conservative defaults are used (typically assuming at most 256 table entries)

3. **Invalid entries**: The analysis stops reading the table if it encounters invalid addresses

4. **Architecture-specific behaviors**: Special handling for different calling conventions and register usage patterns

5. **Memory spills**: Tracking values through memory stores and loads requires additional analysis

Sources: [parseAPI/src/IndirectAnalyzer.C:148-155](), [parseAPI/src/JumpTableFormatPred.C:98-132]()

## Integration with ParseAPI

The indirect control flow analysis is integrated with the broader ParseAPI system:

```mermaid
flowchart TD
    subgraph "ParseAPI"
        CO["CodeObject"]
        FN["Function"]
        BL["Block"]
        PRS["Parser"]
    end
    
    subgraph "Indirect Analysis"
        ICFA["IndirectControlFlowAnalyzer"]
        JT["Jump Table Analysis"]
    end
    
    CO -->|"contains"| FN
    FN -->|"contains"| BL
    BL -->|"has unresolved control flow"| ICFA
    ICFA -->|"creates"| EDGES["New CFG Edges"]
    EDGES -->|"adds to"| FN
    PRS -->|"invokes"| ICFA
    ICFA -->|"performs"| JT
```

When ParseAPI encounters an indirect jump while building a function's control flow graph, it invokes the indirect control flow analyzer to resolve possible targets. The resulting edges are added to the function's CFG, enabling more complete analysis and instrumentation.

Sources: [parseAPI/src/IndirectAnalyzer.C:65-214](), [parseAPI/src/IndirectAnalyzer.h:41-43]()

---

# Page: API Usage

# API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_instruction.h](dyninstAPI/h/BPatch_instruction.h)
- [dyninstAPI/h/BPatch_memoryAccess_NP.h](dyninstAPI/h/BPatch_memoryAccess_NP.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_edge.C](dyninstAPI/src/BPatch_edge.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_instruction.C](dyninstAPI/src/BPatch_instruction.C)
- [dyninstAPI/src/BPatch_memoryAccess.C](dyninstAPI/src/BPatch_memoryAccess.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



This page provides an overview of how to use the Dyninst API for binary instrumentation and analysis. The Dyninst API enables programmatic modification of binary programs for debugging, performance analysis, security testing, and other applications. This document covers the core concepts, classes, and typical usage patterns needed to get started with Dyninst.

For information about the underlying components and architecture of Dyninst, see [Dyninst Overview](#1). For implementation details about process control, see [Process Control](#2).

## Core Concepts and Classes

Dyninst provides a structured API for binary program analysis and modification:

```mermaid
classDiagram
    direction TB
    class BPatch["BPatch"] {
        +createProcess()
        +attachProcess()
        +registerCallback()
        +getProcesses()
    }
    
    class BPatch_addressSpace["BPatch_addressSpace"] {
        +findFunction()
        +insertSnippet()
        +findOrCreateBPFunc()
        +malloc()
    }
    
    class BPatch_process["BPatch_process"] {
        +continueExecution()
        +stopExecution()
        +oneTimeCode()
        +getImage()
    }
    
    class BPatch_binaryEdit["BPatch_binaryEdit"] {
        +openFile()
        +writeFile()
    }
    
    class BPatch_image["BPatch_image"] {
        +findFunction()
        +getModules()
        +getProcedures()
    }
    
    class BPatch_module["BPatch_module"] {
        +findFunction()
        +getName()
        +getSourceObj()
    }
    
    class BPatch_function["BPatch_function"] {
        +findPoint()
        +getModule()
        +getCFG()
    }
    
    class BPatch_point["BPatch_point"] {
        +getFunction()
        +getAddress()
        +getPointType()
    }
    
    class BPatch_snippet["BPatch_snippet"] {
        +BPatch_arithExpr
        +BPatch_boolExpr
        +BPatch_funcCallExpr
    }
    
    BPatch --> BPatch_addressSpace
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    BPatch_addressSpace --> BPatch_image
    BPatch_image --> BPatch_module
    BPatch_module --> BPatch_function
    BPatch_function --> BPatch_point
    BPatch_addressSpace ..> BPatch_snippet
```

Sources: [dyninstAPI/h/BPatch.h](), [dyninstAPI/h/BPatch_addressSpace.h](), [dyninstAPI/h/BPatch_process.h](), [dyninstAPI/h/BPatch_binaryEdit.h](), [dyninstAPI/h/BPatch_function.h](), [dyninstAPI/h/BPatch_module.h](), [dyninstAPI/h/BPatch_point.h]()

## Getting Started with Dyninst

### Initializing the API

To use Dyninst, you first need to create a `BPatch` object, which serves as the entry point to the API:

```cpp
BPatch bpatch;
```

The `BPatch` object is a singleton that manages the overall Dyninst environment and provides access to processes and binaries.

Sources: [dyninstAPI/src/BPatch.C:96-183]()

### Process Instrumentation vs. Binary Rewriting

Dyninst supports two main modes of operation:

```mermaid
graph TB
    subgraph "Process Instrumentation"
        createProcess["createProcess()\nor\nattachProcess()"]
        run["Run & Instrument\nProcess"]
        running["Dynamic Instrumentation\nOn Running Process"]
        createProcess --> run
        run --> running
    end
    
    subgraph "Binary Rewriting"
        openBinary["BPatch_binaryEdit::openFile()"]
        modifyBinary["Modify Binary"]
        writeBinary["writeFile()"]
        openBinary --> modifyBinary
        modifyBinary --> writeBinary
    end
```

Sources: [dyninstAPI/src/BPatch_process.C:109-234](), [dyninstAPI/src/binaryEdit.C](), [dyninstAPI/src/BPatch_binaryEdit.C]()

## Working with Processes

### Creating a Process

To create a new process for instrumentation:

```cpp
const char *argv[] = {"program_name", "arg1", "arg2", NULL};
BPatch_process *proc = bpatch.createProcess("path/to/executable", argv);
```

Sources: [dyninstAPI/src/BPatch_process.C:109-234]()

### Attaching to an Existing Process

To attach to a running process:

```cpp
BPatch_process *proc = bpatch.attachProcess("path/to/executable", pid);
```

Sources: [dyninstAPI/src/BPatch_process.C:245-297]()

### Process Control

```cpp
// Start or continue a process
proc->continueExecution();

// Stop a process
proc->stopExecution();

// Terminate a process
proc->terminateExecution();

// Check process state
if (proc->isStopped()) {
    // Process is stopped
}

// Detach from a process
proc->detach(true);  // true to continue execution after detach
```

Sources: [dyninstAPI/src/BPatch_process.C:416-585]()

## Working with Binaries

### Opening a Binary for Modification

```cpp
BPatch_binaryEdit *binedit = BPatch_binaryEdit::openFile("path/to/binary");
```

Sources: [dyninstAPI/src/binaryEdit.C:294-361]()

### Saving a Modified Binary

```cpp
binedit->writeFile("path/to/output_binary");
```

Sources: [dyninstAPI/src/BPatch_binaryEdit.C]()

## Program Discovery and Navigation

### Accessing Program Structure

The program structure is represented as a hierarchy:

```mermaid
graph TB
    BPatch_addressSpace["BPatch_addressSpace\n(proc or binedit)"] --> BPatch_image["BPatch_image"]
    BPatch_image --> BPatch_module["BPatch_module\n(e.g., library)"]
    BPatch_module --> BPatch_function["BPatch_function"]
    BPatch_function --> BPatch_point["BPatch_point\n(instrumentation points)"]
```

Sources: [dyninstAPI/src/BPatch_image.C](), [dyninstAPI/src/BPatch_module.C](), [dyninstAPI/src/BPatch_function.C]()

### Finding Modules

```cpp
// Get the program image
BPatch_image *image = proc->getImage();

// Get all modules
BPatch_Vector<BPatch_module*> *modules = image->getModules();

// Find a specific module
BPatch_module *module = image->findModule("module_name");
```

Sources: [dyninstAPI/src/BPatch_image.C:298-313]()

### Finding Functions

```cpp
// Find a function by name
BPatch_Vector<BPatch_function*> functions;
image->findFunction("function_name", functions);

// Find a function in a specific module
module->findFunction("function_name", functions);

// Find a function by address
image->findFunctionByAddress(address, functions);
```

Sources: [dyninstAPI/src/BPatch_module.C:377-516](), [dyninstAPI/src/BPatch_module.C:518-552]()

### Finding Variables

```cpp
// Find a global variable
BPatch_variableExpr *var = image->findVariable("variable_name");

// Get all global variables
BPatch_Vector<BPatch_variableExpr*> *vars = image->getGlobalVariables();

// Find a variable in a specific module
BPatch_variableExpr *var = module->findVariable("variable_name");
```

Sources: [dyninstAPI/src/BPatch_image.C:235-270](), [dyninstAPI/src/BPatch_module.C:624-659]()

## Instrumentation

### Types of Instrumentation Points

Dyninst provides various types of instrumentation points:

| Point Type | Description | Access Method |
|------------|-------------|---------------|
| Entry | Function entry | `function->findPoint(BPatch_entry)` |
| Exit | Function exit | `function->findPoint(BPatch_exit)` |
| Call | Function call site | `function->findPoint(BPatch_subroutine)` |
| Pre-instruction | Before a specific instruction | `function->findPoint(BPatch_instruction)` |
| Post-instruction | After a specific instruction | Special case of instruction point |
| Loop | Loop entry/exit | `function->findPoint(BPatch_loop)` |

Sources: [dyninstAPI/src/BPatch_function.C:464-527]()

### Creating Code Snippets

Code snippets are used to define the instrumentation code:

```cpp
// Create a constant expression
BPatch_constExpr cexpr(42);

// Create a variable expression
BPatch_variableExpr *vexpr = proc->malloc(*image->findType("int"));

// Create an assignment expression
BPatch_arithExpr assign(BPatch_assign, *vexpr, cexpr);

// Create a function call expression
BPatch_Vector<BPatch_snippet*> args;
args.push_back(&cexpr);
BPatch_function *func = ...;  // Get a function
BPatch_funcCallExpr call(*func, args);
```

Sources: [dyninstAPI/h/BPatch_snippet.h]()

### Inserting Instrumentation

```cpp
// Find instrumentation points
BPatch_Vector<BPatch_point*> *points = function->findPoint(BPatch_entry);

// Insert instrumentation at points
BPatchSnippetHandle *handle = proc->insertSnippet(snippet, *points);
```

Sources: [dyninstAPI/src/BPatch_addressSpace.C]()

### Batch Instrumentation

For efficiency when inserting multiple snippets:

```cpp
// Begin batch insertion
proc->beginInsertionSet();

// Insert multiple snippets
proc->insertSnippet(snippet1, *points1);
proc->insertSnippet(snippet2, *points2);
// ...

// Finalize and apply all changes
proc->finalizeInsertionSet();
```

Sources: [dyninstAPI/src/BPatch_process.C:716-769]()

## Dynamic Code Execution

### One-Time Code

Execute code in the target process once:

```cpp
// Create a snippet to execute
BPatch_snippet snippet = ...;

// Execute synchronously (wait for completion)
void *result = proc->oneTimeCode(snippet);

// Execute asynchronously
proc->oneTimeCodeAsync(snippet, userData, callback);
```

Sources: [dyninstAPI/src/BPatch_process.C:784-924](), [dyninstAPI/src/BPatch_thread.C:162-197]()

## Memory Operations

### Creating and Accessing Variables

```cpp
// Allocate memory in the target process
BPatch_variableExpr *var = proc->malloc(*image->findType("int"));

// Write to the variable
int value = 42;
var->writeValue(&value);

// Read from the variable
int readValue;
var->readValue(&readValue);
```

Sources: [dyninstAPI/src/addressSpace.C:399-475]()

### Memory Model

The memory model for process instrumentation vs. binary rewriting:

```mermaid
graph TB
    subgraph "Process Memory"
        procMem["Process Virtual Memory"]
        procAlloc["inferiorMalloc()"]
        procRead["readDataSpace()"]
        procWrite["writeDataSpace()"]
        procMem --> procAlloc
        procMem --> procRead
        procMem --> procWrite
    end
    
    subgraph "Binary Memory"
        binMem["Memory Emulation"]
        binAlloc["inferiorMalloc()"]
        binRead["readDataSpace()"]
        binWrite["writeDataSpace()"]
        binMem --> binAlloc
        binMem --> binRead
        binMem --> binWrite
    end
```

Sources: [dyninstAPI/src/addressSpace.C:302-475](), [dyninstAPI/src/binaryEdit.C:55-159]()

## Function Replacement and Call Redirection

### Replacing Function Calls

```cpp
// Find the original function
BPatch_Vector<BPatch_function*> funcs;
image->findFunction("original_function", funcs);
BPatch_function *origFunc = funcs[0];

// Find the replacement function
BPatch_Vector<BPatch_function*> replacements;
image->findFunction("replacement_function", replacements);
BPatch_function *replaceFunc = replacements[0];

// Replace all calls to original with replacement
proc->replaceFunction(*origFunc, *replaceFunc);
```

Sources: [dyninstAPI/src/BPatch_addressSpace.C]()

## Event Handling

### Registering Callbacks

```cpp
// Error callback
bpatch.registerErrorCallback(errorHandler);

// Thread creation callback
bpatch.registerThreadEventCallback(BPatch_threadCreateEvent, threadCreateCallback);

// Dynamic library callback
bpatch.registerDynLibraryCallback(libraryCallback);

// Exit callback
bpatch.registerExitCallback(exitCallback);
```

Sources: [dyninstAPI/src/BPatch.C:345-461]()

## Workflow Example

Typical workflow for instrumenting a program:

```mermaid
sequenceDiagram
    participant User as User Code
    participant BPatch as BPatch
    participant Process as BPatch_process
    participant Image as BPatch_image
    participant Function as BPatch_function
    participant Point as BPatch_point
    
    User->>BPatch: BPatch bpatch
    User->>BPatch: createProcess(binary, args)
    BPatch-->>User: BPatch_process* proc
    User->>Process: getImage()
    Process-->>User: BPatch_image* img
    User->>Image: findFunction(name)
    Image-->>User: BPatch_function* func
    User->>Function: findPoint(BPatch_entry)
    Function-->>User: BPatch_Vector<BPatch_point*>* points
    User->>User: Create BPatch_snippet
    User->>Process: insertSnippet(snippet, points)
    User->>Process: continueExecution()
    Process-->>User: Instrumented process runs
```

Sources: [dyninstAPI/h/BPatch.h](), [dyninstAPI/h/BPatch_process.h](), [dyninstAPI/h/BPatch_function.h](), [dyninstAPI/h/BPatch_point.h]()

## Platform-Specific Considerations

Dyninst supports multiple platforms and architectures, with some platform-specific differences:

| Platform | Special Considerations |
|----------|------------------------|
| Linux | Full support for process control and binary rewriting |
| Windows | Some limitations in process control features |
| x86/x86_64 | Full instruction support |
| ARM | Growing support, some limitations |
| Power | Supported with some specific considerations |

Sources: [dyninstAPI/src/binaryEdit.C:364-372]()

## Common Use Cases

### Performance Analysis

```cpp
// Insert timing code around function execution
BPatch_function *timerStart = findFunction("timer_start");
BPatch_function *timerStop = findFunction("timer_stop");

// Create function call snippets
BPatch_Vector<BPatch_snippet*> noArgs;
BPatch_funcCallExpr startCall(*timerStart, noArgs);
BPatch_funcCallExpr stopCall(*timerStop, noArgs);

// Find entry and exit points
BPatch_Vector<BPatch_point*> *entries = function->findPoint(BPatch_entry);
BPatch_Vector<BPatch_point*> *exits = function->findPoint(BPatch_exit);

// Insert the snippets
proc->insertSnippet(startCall, *entries);
proc->insertSnippet(stopCall, *exits);
```

### Bug Detection

```cpp
// Insert memory access checking code
BPatch_Vector<BPatch_point*> *memoryAccesses = function->findPoint(BPatch_memoryAccess);
BPatch_function *checkMemory = findFunction("check_memory_access");

// Create function call for each memory access
for (unsigned i = 0; i < memoryAccesses->size(); i++) {
    BPatch_Vector<BPatch_snippet*> args;
    // Add address and size information
    // ...
    BPatch_funcCallExpr checkCall(*checkMemory, args);
    proc->insertSnippet(checkCall, *(*memoryAccesses)[i]);
}
```

Sources: [dyninstAPI/h/BPatch_memoryAccess_NP.h]()

## Error Handling

Dyninst provides mechanisms for error handling and reporting:

```cpp
// Register an error callback
bpatch.registerErrorCallback(errorHandlerFunction);

// Error handler function
void errorHandlerFunction(BPatchErrorLevel level, int number, const char* const* params) {
    if (level == BPatchSerious || level == BPatchFatal) {
        // Handle serious or fatal errors
    }
}
```

Sources: [dyninstAPI/src/BPatch.C:486-504]()

## Best Practices

1. **Process Control**: Always check if a process is running or stopped before performing operations.
2. **Error Handling**: Register error callbacks to catch and handle Dyninst errors.
3. **Memory Management**: Clean up allocated resources, especially for long-running applications.
4. **Batch Instrumentation**: Use batch insertion for multiple instrumentation points for better performance.
5. **Platform Awareness**: Consider platform-specific differences in your instrumentation code.

Sources: [dyninstAPI/src/BPatch_process.C](), [dyninstAPI/src/BPatch.C]()

---

# Page: Core API Classes

# Core API Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_Vector.h](dyninstAPI/h/BPatch_Vector.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_sourceObj.h](dyninstAPI/h/BPatch_sourceObj.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



The Dyninst Core API Classes form the foundation of the Dyninst binary instrumentation system, providing the primary interfaces for users to analyze and modify executable code. These classes facilitate operations such as creating processes, attaching to running processes, analyzing program structures, and inserting new code into binaries.

This page focuses on the primary user-facing classes in the Dyninst API and their relationships. For information about dynamic instrumentation specifically, see [Dynamic Instrumentation](#5). For examples of how to use these classes, see [Instrumentation Examples](#7.2).

## Class Hierarchy Overview

```mermaid
graph TD
    BPatch["BPatch (Singleton)"]
    
    BPatch --> BPatchAS["BPatch_addressSpace"]
    BPatchAS --> BPatchProc["BPatch_process"]
    BPatchAS --> BPatchBinEdit["BPatch_binaryEdit"]
    
    BPatchAS --> BPatchImg["BPatch_image"]
    BPatchImg --> BPatchMod["BPatch_module"]
    BPatchMod --> BPatchFunc["BPatch_function"]
    BPatchFunc --> BPatchPoint["BPatch_point"]
    
    BPatchProc --> BPatchThread["BPatch_thread"]
    
    BPatchSnip["BPatch_snippet"]
    BPatchPoint -.-> BPatchSnip
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [dyninstAPI/h/BPatch.h:100-315](), [dyninstAPI/h/BPatch_addressSpace.h:115-389](), [dyninstAPI/h/BPatch_process.h:99-387](), [dyninstAPI/h/BPatch_image.h:93-222](), [dyninstAPI/h/BPatch_module.h:75-185](), [dyninstAPI/h/BPatch_function.h:75-139](), [dyninstAPI/h/BPatch_point.h:91-230]()

The diagram above shows the main class hierarchy of the Dyninst Core API. Users typically begin with the `BPatch` singleton and work down through the hierarchy to manipulate processes, modules, functions, and instrumentation points.

## BPatch - The Main Entry Point

The `BPatch` class serves as the entry point to the Dyninst API. It's a singleton class that manages global state and provides methods for creating and attaching to processes, registering callbacks, and configuring global settings.

Key functionalities of `BPatch`:

1. **Process Management**: Creating and attaching to processes
2. **Callback Registration**: For events like process creation, exit, fork, etc.
3. **Global Settings**: Configuration for type checking, instrumentation behavior, etc.

```mermaid
classDiagram
    class BPatch {
        +BPatch()
        +~BPatch()
        +BPatch_process* createProcess(char* path, char* argv[])
        +BPatch_process* attachProcess(char* path, int pid)
        +registerErrorCallback(BPatchErrorCallback)
        +registerExitCallback(BPatchExitCallback)
        +registerDynLibraryCallback(BPatchDynLibraryCallback)
        +registerThreadEventCallback(BPatchAsyncThreadEventCallback)
        +setTypeChecking(bool)
        +getLivenessAnalysis() bool
        +setLivenessAnalysis(bool)
        +getDelayedParsing() bool
        +setDelayedParsing(bool)
        -BPatch_libInfo* info
        -callbacks
        -settings
    }
```

Sources: [dyninstAPI/src/BPatch.C:96-234](), [dyninstAPI/h/BPatch.h:100-315]()

## Address Spaces

The Dyninst API abstracts over both dynamic instrumentation (of running processes) and static binary rewriting through the `BPatch_addressSpace` abstract class and its two concrete implementations: `BPatch_process` and `BPatch_binaryEdit`.

```mermaid
classDiagram
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    
    class BPatch_addressSpace {
        +BPatch_image* getImage()
        +bool loadLibrary(const char* libname)
        +bool removeLibrary(const char* libname)
        +bool isStaticExecutable()
        +bool findPoints(Address, BPatch_Vector<BPatch_point*>*)
        +BPatch_snippet* createInstExpression()
        +BPatchSnippetHandle* insertSnippet()
        +bool deleteSnippet(BPatchSnippetHandle*)
        +bool removeFunctionCall(BPatch_point*)
    }
    
    class BPatch_process {
        +BPatch_process(const char* path, char* argv[])
        +BPatch_process(const char* path, int pid)
        +continueExecution()
        +stopExecution()
        +terminateExecution()
        +BPatch_thread* getThread(unsigned threadID)
        +bool isStopped()
        +oneTimeCode(BPatch_snippet&, bool* err)
        +oneTimeCodeAsync(BPatch_snippet&, void* userData, BPatchCallback)
        +BPatch_thread* createThread(void* arg)
    }
    
    class BPatch_binaryEdit {
        +BPatch_binaryEdit(const char* path)
        +bool writeFile(const char* outFile)
        +void loadLibrary(const char* libname)
    }
```

Sources: [dyninstAPI/src/BPatch_addressSpace.C:73-83](), [dyninstAPI/src/BPatch_process.C:109-234](), [dyninstAPI/src/BPatch_binaryEdit.C]()

### BPatch_process

The `BPatch_process` class represents a running process being dynamically instrumented. It provides methods for process control (continue, stop, terminate), thread management, and executing code in the context of the process.

Key functionalities:

1. **Process Creation/Attachment**: Creating new processes or attaching to existing ones
2. **Process Control**: Starting, stopping, and terminating the process
3. **Runtime Code Execution**: Running arbitrary code in the process context
4. **Library Management**: Loading and unloading shared libraries

Sources: [dyninstAPI/src/BPatch_process.C:109-234](), [dyninstAPI/src/BPatch_process.C:245-297](), [dyninstAPI/h/BPatch_process.h:99-387]()

### BPatch_binaryEdit

The `BPatch_binaryEdit` class represents a binary file being statically rewritten. Unlike `BPatch_process`, it operates on a file rather than a running process.

Key functionalities:

1. **Binary Loading**: Opening binary files for editing
2. **Binary Rewriting**: Modifying the binary with new code
3. **Output Generation**: Writing the modified binary to a new file

Sources: [dyninstAPI/src/BPatch_binaryEdit.C](), [dyninstAPI/src/binaryEdit.C:265-297](), [dyninstAPI/h/BPatch_binaryEdit.h]()

## Executable Representation

The Dyninst API represents executable code through a hierarchy of classes: `BPatch_image`, `BPatch_module`, and `BPatch_function`.

```mermaid
graph TD
    BPatchImg["BPatch_image"]
    BPatchMod["BPatch_module"]
    BPatchFunc["BPatch_function"]
    
    BPatchImg --"contains 1..*"--> BPatchMod
    BPatchMod --"contains 1..*"--> BPatchFunc
    
    BPatchImg --"methods"--> GetModules["getModules()"]
    BPatchImg --"methods"--> FindFunction["findFunction()"]
    BPatchImg --"methods"--> FindVariable["findVariable()"]
    
    BPatchMod --"methods"--> GetFunctions["getProcedures()"]
    BPatchMod --"methods"--> FindModFunction["findFunction()"]
    BPatchMod --"methods"--> GetVariables["getVariables()"]
    
    BPatchFunc --"methods"--> GetPoints["findPoint()"]
    BPatchFunc --"methods"--> GetCFG["getCFG()"]
    BPatchFunc --"methods"--> GetParams["getParams()"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [dyninstAPI/src/BPatch_image.C:74-136](), [dyninstAPI/src/BPatch_module.C:141-153](), [dyninstAPI/src/BPatch_function.C:83-103]()

### BPatch_image

The `BPatch_image` class represents the executable image within an address space. It provides methods for accessing modules, functions, and variables.

Key functionalities:

1. **Module Access**: Finding and iterating over modules
2. **Function Lookup**: Finding functions by name or address
3. **Variable Lookup**: Finding global variables

Sources: [dyninstAPI/src/BPatch_image.C:74-136](), [dyninstAPI/h/BPatch_image.h:93-222]()

### BPatch_module

The `BPatch_module` class represents a module (typically a shared library or the main executable) within an image. It provides methods for accessing functions, types, and variables within the module.

Key functionalities:

1. **Function Access**: Finding and iterating over functions
2. **Type Information**: Accessing type information
3. **Variable Access**: Finding and iterating over variables
4. **Source Code Information**: Accessing source code information

```mermaid
classDiagram
    class BPatch_module {
        +BPatch_module(AddressSpace*, mapped_module*, BPatch_image*)
        +getSourceObj(BPatch_Vector<BPatch_sourceObj*>&)
        +BPatch_object* getObject()
        +std::string getName()
        +char* getName(char* buffer, int length)
        +const char* libraryName()
        +char* getFullName(char* buffer, int length)
        +BPatch_Vector<BPatch_function*>* getProcedures(bool incUninstrumentable)
        +BPatch_Vector<BPatch_function*>* findFunction(const char* name, BPatch_Vector<BPatch_function*>&)
        +BPatch_function* findFunctionByMangled(const char* name)
        +BPatch_Vector<BPatch_variableExpr*>* getVariables()
        +BPatch_variableExpr* findVariable(const char* name)
        +bool getAddresses(void*& start, void*& end)
        +void getSourceLines(BPatch_Vector<BPatch_statement>&)
        +bool isValid()
    }
```

Sources: [dyninstAPI/src/BPatch_module.C:141-153](), [dyninstAPI/h/BPatch_module.h:75-185]()

### BPatch_function

The `BPatch_function` class represents a function within a module. It provides methods for accessing function properties, parameters, and instrumentation points.

Key functionalities:

1. **Function Information**: Accessing function names, addresses, and symbols
2. **Parameter Information**: Accessing function parameters and return types
3. **Instrumentation Points**: Finding points for instrumentation
4. **Control Flow Graph**: Accessing the function's control flow graph

```mermaid
classDiagram
    class BPatch_function {
        +BPatch_function(AddressSpace*, func_instance*, BPatch_module*)
        +std::string getName()
        +std::string getMangledName()
        +std::string getDemangledName()
        +std::string getTypedName()
        +void* getBaseAddr()
        +BPatch_type* getReturnType()
        +BPatch_Vector<BPatch_localVar*>* getParams()
        +BPatch_Vector<BPatch_localVar*>* getVars()
        +BPatch_Vector<BPatch_point*>* findPoint(BPatch_procedureLocation)
        +bool getSourceLines(std::vector<BPatch_statement>&)
        +BPatch_flowGraph* getCFG()
        +BPatch_Module* getModule()
        +bool isInstrumentable()
        +bool isSharedLib()
        +BPatch_Vector<BPatch_point*>* findPoint(const std::set<BPatch_opCode>&, bool)
    }
```

Sources: [dyninstAPI/src/BPatch_function.C:83-103](), [dyninstAPI/h/BPatch_function.h:75-139]()

## Instrumentation Points and Snippets

Instrumentation in Dyninst is primarily accomplished through `BPatch_point` and `BPatch_snippet` classes.

```mermaid
graph TD
    BPatchPoint["BPatch_point"]
    BPatchSnippet["BPatch_snippet"]
    BPatchSnippetHandle["BPatchSnippetHandle"]
    
    BPatchPoint --"used to insert"--> BPatchSnippet
    BPatchSnippet --"results in"--> BPatchSnippetHandle
    
    BPatchPoint --"types"--> LocEntry["BPatch_locEntry"]
    BPatchPoint --"types"--> LocExit["BPatch_locExit"]
    BPatchPoint --"types"--> LocSubroutine["BPatch_locSubroutine"]
    BPatchPoint --"types"--> LocInstruction["BPatch_locInstruction"]
    
    BPatchSnippet --"subclasses"--> ExprAssign["BPatch_arithExpr"]
    BPatchSnippet --"subclasses"--> ExprFunc["BPatch_funcCallExpr"]
    BPatchSnippet --"subclasses"--> ExprVar["BPatch_variableExpr"]
    BPatchSnippet --"subclasses"--> ExprConst["BPatch_constExpr"]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [dyninstAPI/src/BPatch_point.C:69-124](), [dyninstAPI/h/BPatch_point.h:91-230](), [dyninstAPI/h/BPatch_snippet.h]()

### BPatch_point

The `BPatch_point` class represents a point in a function where instrumentation can be inserted. Points can be at function entry/exit, call sites, or arbitrary instructions.

Key functionalities:

1. **Point Location**: Function entry, exit, call sites, etc.
2. **Instrumentation**: Inserting code snippets
3. **Dynamic Information**: Accessing information about the point at runtime

```mermaid
classDiagram
    class BPatch_point {
        +BPatch_point(AddressSpace*, BPatch_function*, instPoint*, instPoint*, LocationType)
        +BPatch_procedureLocation getPointType()
        +BPatch_function* getFunction()
        +BPatch_function* getCalledFunction()
        +void* getAddress()
        +BPatch_Vector<BPatchSnippetHandle*> getCurrentSnippets()
        +BPatch_basicBlockLoop* getLoop()
        +bool usesTrap()
        +BPatch_addressSpace* getAddressSpace()
        +BPatch_process* getProcess()
        +BPatch_edge* getEdge()
        +BPatch_basicBlock* getBlock()
        +BPatch_memoryAccess* getMemoryAccess()
    }
```

Sources: [dyninstAPI/src/BPatch_point.C:69-124](), [dyninstAPI/h/BPatch_point.h:91-230]()

### BPatch_snippet

The `BPatch_snippet` class represents code to be inserted at a point. It's an abstract base class with various concrete implementations for different types of code snippets.

Key subclasses:

1. **BPatch_arithExpr**: Arithmetic expressions
2. **BPatch_funcCallExpr**: Function calls
3. **BPatch_variableExpr**: Variable access
4. **BPatch_constExpr**: Constant values

Sources: [dyninstAPI/h/BPatch_snippet.h]()

## Thread Management

For multi-threaded applications, Dyninst provides the `BPatch_thread` class to represent individual threads.

```mermaid
classDiagram
    BPatch_process "1" --> "*" BPatch_thread : contains
    
    class BPatch_thread {
        +BPatch_thread(BPatch_process*, PCThread*)
        +BPatch_process* getProcess()
        +unsigned getBPatchID()
        +Dyninst::LWP getLWP()
        +dynthread_t getTid()
        +BPatch_function* getInitialFunc()
        +unsigned long getStackTopAddr()
        +bool getCallStack(BPatch_Vector<BPatch_frame>&)
        +void* oneTimeCode(const BPatch_snippet&, bool*) 
        +bool oneTimeCodeAsync(const BPatch_snippet&, void*, BPatchCallback)
        +bool isDeadOnArrival()
    }
```

Sources: [dyninstAPI/src/BPatch_thread.C:104-208](), [dyninstAPI/h/BPatch_thread.h:88-144]()

The `BPatch_thread` class provides methods for accessing thread information, executing code in the context of a specific thread, and examining the thread's call stack.

Key functionalities:

1. **Thread Information**: ID, LWP, TID
2. **Stack Information**: Call stack, stack address
3. **Thread-Specific Code Execution**: Running code in the context of the thread

## Internal Architecture

While the user-facing API classes provide a high-level interface, they are built on top of a more complex internal architecture. The following diagram illustrates the relationship between the API classes and their internal implementations:

```mermaid
graph TD
    subgraph "API Layer"
        BPatch["BPatch"]
        BPatchAS["BPatch_addressSpace"]
        BPatchProc["BPatch_process"]
        BPatchBinEdit["BPatch_binaryEdit"]
        BPatchImg["BPatch_image"]
        BPatchMod["BPatch_module"]
        BPatchFunc["BPatch_function"]
        BPatchPoint["BPatch_point"]
    end
    
    subgraph "Internal Layer"
        AddressSpace["AddressSpace"]
        PCProcess["PCProcess"]
        BinaryEdit["BinaryEdit"]
        mapped_object["mapped_object"]
        mapped_module["mapped_module"]
        func_instance["func_instance"]
        instPoint["instPoint"]
    end
    
    BPatchAS --> AddressSpace
    BPatchProc --> PCProcess
    BPatchBinEdit --> BinaryEdit
    BPatchImg -.-> mapped_object
    BPatchMod --> mapped_module
    BPatchFunc --> func_instance
    BPatchPoint --> instPoint
    
    PCProcess --> AddressSpace
    BinaryEdit --> AddressSpace
    mapped_object --> AddressSpace
    mapped_module --> mapped_object
    func_instance --> mapped_module
    instPoint --> func_instance

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [dyninstAPI/src/addressSpace.h:117-1004](), [dyninstAPI/src/binaryEdit.h:33-125](), [dyninstAPI/src/instPoint.h](), [dyninstAPI/src/BPatch_addressSpace.C:73-83](), [dyninstAPI/src/BPatch_function.C:83-103](), [dyninstAPI/src/BPatch_point.C:69-124]()

The internal architecture provides a more granular implementation of the concepts presented in the API layer. Each API class typically wraps one or more internal classes, providing a simplified interface while delegating the actual implementation to the internal classes.

## Usage Pattern Examples

Here are some common usage patterns for the Dyninst Core API:

### Creating a Process and Instrumenting a Function Entry

```cpp
// Create a BPatch instance (singleton)
BPatch bpatch;

// Create a process
char *argv[2] = { "program", NULL };
BPatch_process *proc = bpatch.createProcess("program", argv);

// Get the program image
BPatch_image *image = proc->getImage();

// Find the function to instrument
BPatch_Vector<BPatch_function*> functions;
image->findFunction("targetFunction", functions);
if (functions.size() == 0) {
    fprintf(stderr, "Could not find function\n");
    return 1;
}
BPatch_function *function = functions[0];

// Find the function entry point
BPatch_Vector<BPatch_point*> *points = function->findPoint(BPatch_entry);

// Create a snippet (a function call in this case)
BPatch_function *printfFunc;
image->findFunction("printf", printfFunc);
BPatch_Vector<BPatch_snippet*> args;
BPatch_constExpr messageExpr("Function entry reached\n");
args.push_back(&messageExpr);
BPatch_funcCallExpr callExpr(*printfFunc, args);

// Insert the snippet at the entry point
proc->insertSnippet(callExpr, *points);

// Start the process
proc->continueExecution();
```

### Binary Rewriting Example

```cpp
// Create a BPatch instance (singleton)
BPatch bpatch;

// Open a binary for editing
BPatch_binaryEdit *binedit = bpatch.openBinary("program");

// Get the program image
BPatch_image *image = binedit->getImage();

// Find the function to instrument
BPatch_Vector<BPatch_function*> functions;
image->findFunction("targetFunction", functions);
if (functions.size() == 0) {
    fprintf(stderr, "Could not find function\n");
    return 1;
}
BPatch_function *function = functions[0];

// Find the function entry point
BPatch_Vector<BPatch_point*> *points = function->findPoint(BPatch_entry);

// Create a snippet (a function call in this case)
BPatch_function *printfFunc;
image->findFunction("printf", printfFunc);
BPatch_Vector<BPatch_snippet*> args;
BPatch_constExpr messageExpr("Function entry reached\n");
args.push_back(&messageExpr);
BPatch_funcCallExpr callExpr(*printfFunc, args);

// Insert the snippet at the entry point
binedit->insertSnippet(callExpr, *points);

// Write the modified binary to a new file
binedit->writeFile("program.instrumented");
```

## Summary

The Dyninst Core API Classes provide a comprehensive framework for binary instrumentation, supporting both dynamic instrumentation of running processes and static binary rewriting. The API is structured in a hierarchical manner, reflecting the structure of executables and providing intuitive interfaces for analyzing and modifying binary code.

Key classes include:
- `BPatch`: The entry point to the API
- `BPatch_addressSpace`, `BPatch_process`, `BPatch_binaryEdit`: Address space abstractions
- `BPatch_image`, `BPatch_module`, `BPatch_function`: Program structure representation
- `BPatch_point`, `BPatch_snippet`: Instrumentation mechanisms
- `BPatch_thread`: Thread management

These classes work together to provide a powerful and flexible binary instrumentation system, capable of supporting a wide range of applications from performance analysis to security enforcement.

---

# Page: Instrumentation Examples

# Instrumentation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch_instruction.h](dyninstAPI/h/BPatch_instruction.h)
- [dyninstAPI/h/BPatch_memoryAccess_NP.h](dyninstAPI/h/BPatch_memoryAccess_NP.h)
- [dyninstAPI/src/BPatch_edge.C](dyninstAPI/src/BPatch_edge.C)
- [dyninstAPI/src/BPatch_instruction.C](dyninstAPI/src/BPatch_instruction.C)
- [dyninstAPI/src/BPatch_memoryAccess.C](dyninstAPI/src/BPatch_memoryAccess.C)

</details>



## Purpose and Scope

This document provides practical examples of how to use Dyninst's instrumentation capabilities to modify binary programs. It demonstrates common instrumentation patterns including function, basic block, edge, and memory access instrumentation. For information about the core API classes used in these examples, see [Core API Classes](#7.1). For details on the underlying dynamic instrumentation mechanisms, see [Dynamic Instrumentation](#5).

## Instrumentation Points Overview

Dyninst provides multiple points where code can be inserted into a binary. These points are represented by the `BPatch_point` class and can be obtained from various program structures.

```mermaid
graph TD
    subgraph "Instrumentation Point Types"
        funcEntry["Function Entry Points"]
        funcExit["Function Exit Points"]
        callSite["Call Sites"]
        blockEntry["Basic Block Entry"]
        edge["Control Flow Edges"]
        instruction["Individual Instructions"]
        memAccess["Memory Access Operations"]
    end
    
    subgraph "Program Structures"
        func["BPatch_function"]
        block["BPatch_basicBlock"]
        cfgEdge["BPatch_edge"]
        instr["BPatch_instruction"]
        memOp["BPatch_memoryAccess"]
    end
    
    func --> funcEntry
    func --> funcExit
    func --> callSite
    block --> blockEntry
    cfgEdge --> edge
    instr --> instruction
    memOp --> memAccess
```

Sources: [dyninstAPI/h/BPatch_instruction.h:74-102](). [dyninstAPI/src/BPatch_edge.C:114-133]()

## Function Instrumentation Examples

Function instrumentation involves inserting code at function entries, exits, or call sites.

### Function Entry and Exit

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant BPatch as "BPatch_addressSpace"
    participant Function as "BPatch_function"
    participant Point as "BPatch_point"
    participant Snippet as "BPatch_snippet"
    
    App->>BPatch: findFunction("targetFunc")
    BPatch-->>App: BPatch_function object
    App->>Function: findPoint(BPatch_entry)
    Function-->>App: vector of entry points
    App->>Function: findPoint(BPatch_exit)
    Function-->>App: vector of exit points
    App->>Snippet: create instrumentation code
    App->>Point: insertSnippet(snippet)
```

Example of function entry and exit instrumentation:

1. Find the target function:
   ```cpp
   BPatch_function *func = appProcess->findFunction("targetFunction");
   ```

2. Get entry and exit points:
   ```cpp
   BPatch_Vector<BPatch_point *> *entries = func->findPoint(BPatch_entry);
   BPatch_Vector<BPatch_point *> *exits = func->findPoint(BPatch_exit);
   ```

3. Create and insert instrumentation:
   ```cpp
   BPatch_snippet *countSnippet = createCounterIncrement();
   entries->at(0)->insertSnippet(countSnippet, BPatch_callBefore);
   exits->at(0)->insertSnippet(countSnippet, BPatch_callBefore);
   ```

Sources: [dyninstAPI/src/BPatch_edge.C:124-133]()

## Basic Block Instrumentation Examples

Basic blocks are sequences of instructions with a single entry point and a single exit point. Instrumenting at the block level allows for more fine-grained control than function-level instrumentation.

### Obtaining and Instrumenting Basic Blocks

```mermaid
graph TD
    subgraph "Control Flow Graph Traversal"
        func["BPatch_function"]
        cfg["BPatch_flowGraph"]
        blocks["BPatch_Vector<BPatch_basicBlock*>"]
        block["BPatch_basicBlock"]
        point["BPatch_point"]
        snippet["BPatch_snippet"]
    end
    
    func -- "getCFG()" --> cfg
    cfg -- "getNodes()" --> blocks
    blocks -- "iterate" --> block
    block -- "findEntryPoint()" --> point
    point -- "insertSnippet()" --> snippet
```

Example of basic block instrumentation:

1. Get the control flow graph for a function:
   ```cpp
   BPatch_flowGraph *cfg = func->getCFG();
   ```

2. Get all basic blocks in the function:
   ```cpp
   BPatch_Vector<BPatch_basicBlock *> blocks;
   cfg->getAllBasicBlocks(blocks);
   ```

3. Instrument the entry of each block:
   ```cpp
   for (size_t i = 0; i < blocks.size(); i++) {
       BPatch_point *entryPoint = blocks[i]->findEntryPoint();
       if (entryPoint) {
           entryPoint->insertSnippet(countSnippet, BPatch_callBefore);
       }
   }
   ```

Sources: [dyninstAPI/src/BPatch_instruction.C:91-106]()

## Edge Instrumentation Examples

Edge instrumentation allows code to be executed when control flows between basic blocks. This is particularly useful for tracking execution paths and conditional branches.

```mermaid
graph LR
    subgraph "Control Flow Edge Types"
        condTrue["CondJumpTaken"]
        condFalse["CondJumpNottaken"]
        uncond["UncondJump"]
        nonJump["NonJump"]
    end
    
    subgraph "Edge Access API"
        cfg["BPatch_flowGraph"]
        edges["BPatch_Vector<BPatch_edge*>"]
        edge["BPatch_edge"]
        point["BPatch_point"]
    end
    
    cfg -- "getEdges()" --> edges
    edges -- "iterate" --> edge
    edge -- "getPoint()" --> point
    edge -- "getType()" --> condTrue
    edge -- "getType()" --> condFalse
    edge -- "getType()" --> uncond
    edge -- "getType()" --> nonJump
```

Example of edge instrumentation:

1. Get all edges from the control flow graph:
   ```cpp
   BPatch_Vector<BPatch_edge *> edges;
   cfg->getAllEdges(edges);
   ```

2. Instrument conditional branches:
   ```cpp
   for (size_t i = 0; i < edges.size(); i++) {
       BPatch_edgeType type = edges[i]->getType();
       if (type == CondJumpTaken || type == CondJumpNottaken) {
           BPatch_point *edgePoint = edges[i]->getPoint();
           edgePoint->insertSnippet(branchSnippet, BPatch_callBefore);
       }
   }
   ```

Sources: [dyninstAPI/src/BPatch_edge.C:60-75](). [dyninstAPI/src/BPatch_edge.C:114-133]()

## Memory Access Instrumentation Examples

Memory access instrumentation targets specific load or store operations in the program, allowing inspection or modification of memory accesses.

```mermaid
graph TD
    subgraph "Memory Access Detection"
        block["BPatch_basicBlock"]
        instrs["BPatch_Vector<BPatch_instruction*>"]
        memAccess["BPatch_memoryAccess"]
        addrSpec["BPatch_addrSpec_NP"]
        countSpec["BPatch_countSpec_NP"]
    end
    
    block -- "getInstructions()" --> instrs
    instrs -- "filter" --> memAccess
    memAccess -- "getStartAddr()" --> addrSpec
    memAccess -- "getByteCount()" --> countSpec
    memAccess -- "isALoad()" --> loadCheck["Check if load"]
    memAccess -- "isAStore()" --> storeCheck["Check if store"]
```

Example of memory access instrumentation:

1. Get instructions from a basic block:
   ```cpp
   BPatch_Vector<BPatch_instruction *> instructions;
   block->getInstructions(instructions);
   ```

2. Filter memory access instructions:
   ```cpp
   for (size_t i = 0; i < instructions.size(); i++) {
       BPatch_instruction *insn = instructions[i];
       if (insn->hasALoad() || insn->hasAStore()) {
           // This is a memory access instruction
           BPatch_memoryAccess *memAccess = dynamic_cast<BPatch_memoryAccess *>(insn);
           if (memAccess) {
               BPatch_point *instrPoint = insn->getInstPoint();
               instrPoint->insertSnippet(memAccessSnippet, BPatch_callBefore);
           }
       }
   }
   ```

3. For more complex filtering, use the memory access properties:
   ```cpp
   if (memAccess->isALoad(0)) {
       // This is a load operation
       const BPatch_addrSpec_NP *addrSpec = memAccess->getStartAddr(0);
       // Process load operations
   }
   ```

Sources: [dyninstAPI/h/BPatch_memoryAccess_NP.h:96-103](). [dyninstAPI/src/BPatch_memoryAccess.C:92-100]()

## Complete Instrumentation Workflow

The following diagram illustrates a complete instrumentation workflow, from locating instrumentation points to executing the instrumented program:

```mermaid
flowchart TD
    subgraph "Instrumentation Process"
        start["Start Application"]
        attach["Attach to Process or Open Binary"]
        discover["Discover Program Structure"]
        locate["Locate Instrumentation Points"]
        create["Create Instrumentation Snippets"]
        insert["Insert Snippets at Points"]
        continue["Continue Execution"]
        results["Collect Instrumentation Results"]
    end
    
    subgraph "Dyninst API Classes"
        bpatch["BPatch"]
        process["BPatch_process"]
        image["BPatch_image"]
        functions["BPatch_Vector<BPatch_function*>"]
        points["BPatch_Vector<BPatch_point*>"]
        snippet["BPatch_snippet"]
    end
    
    start --> attach
    attach --> bpatch
    bpatch --> process
    process --> image
    discover --> image
    image --> functions
    locate --> functions
    functions --> points
    create --> snippet
    snippet --> insert
    insert --> points
    points --> continue
    continue --> process
    process --> results
```

Sources: [dyninstAPI/src/BPatch_instruction.C:91-106](). [dyninstAPI/src/BPatch_edge.C:114-133]()

## Memory Access Pattern Examples

Memory access instrumentation can be complex due to the variety of access patterns. The table below shows common memory access patterns and their representation in Dyninst:

| Access Type | Detection Method | Address Expression | Count Expression |
|-------------|------------------|-------------------|------------------|
| Simple Load | `isALoad()` | `getStartAddr()` | `getByteCount()` |
| Simple Store | `isAStore()` | `getStartAddr()` | `getByteCount()` |
| Prefetch | `isAPrefetch_NP()` | `getStartAddr()` | N/A |
| Conditional | `isConditional_NP()` | `getStartAddr()` | `getByteCount()` |
| Multiple Accesses | `getNumberOfAccesses() > 1` | `getStartAddr(i)` | `getByteCount(i)` |

Example of filtering points with multiple memory accesses:

```cpp
BPatch_Vector<BPatch_point*> *points = func->findPoint(BPatch_memoryAccess);
BPatch_Vector<BPatch_point*> *multiAccessPoints = 
    BPatch_memoryAccess::filterPoints(*points, 2);
```

Sources: [dyninstAPI/h/BPatch_memoryAccess_NP.h:90-103](). [dyninstAPI/src/BPatch_memoryAccess.C:77-90]()

## Edge Type Handling Example

When instrumenting control flow edges, different edge types might require different handling:

```mermaid
graph TD
    subgraph "Edge Type Handling"
        edge["BPatch_edge"]
        getType["getType()"]
        
        condTaken["CondJumpTaken"]
        condNotTaken["CondJumpNottaken"]
        uncond["UncondJump"]
        nonJump["NonJump"]
        
        instrTaken["Branch Taken Counter"]
        instrNotTaken["Branch Not Taken Counter"]
        instrJump["Jump Target Analysis"]
        instrFall["Fall-through Analysis"]
    end
    
    edge --> getType
    getType --> condTaken
    getType --> condNotTaken
    getType --> uncond
    getType --> nonJump
    
    condTaken --> instrTaken
    condNotTaken --> instrNotTaken
    uncond --> instrJump
    nonJump --> instrFall
```

Example code to handle different edge types:

```cpp
void instrumentEdgeByType(BPatch_edge *edge, BPatch_snippet *takenSnippet, 
                          BPatch_snippet *notTakenSnippet, BPatch_snippet *jumpSnippet) {
    BPatch_point *point = edge->getPoint();
    
    switch(edge->getType()) {
        case CondJumpTaken:
            point->insertSnippet(takenSnippet, BPatch_callBefore);
            break;
        case CondJumpNottaken:
            point->insertSnippet(notTakenSnippet, BPatch_callBefore);
            break;
        case UncondJump:
            point->insertSnippet(jumpSnippet, BPatch_callBefore);
            break;
        default:
            // Handle other cases
            break;
    }
}
```

Sources: [dyninstAPI/src/BPatch_edge.C:46-57](). [dyninstAPI/src/BPatch_edge.C:60-75]()

## Conclusion

This document has provided examples of common instrumentation patterns using the Dyninst API. By combining these techniques, you can create powerful tools for program analysis, debugging, and performance monitoring. For more information about the API itself, refer to the [Core API Classes](#7.1) page.