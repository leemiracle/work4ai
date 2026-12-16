<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 1 Dyninst Overview · fetched 2026-11-16 -->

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

