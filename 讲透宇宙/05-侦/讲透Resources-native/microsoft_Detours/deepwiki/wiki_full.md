# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [README.md](README.md)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/traceapi/_win32.cpp](samples/traceapi/_win32.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document provides a comprehensive introduction to Microsoft Detours, a library for monitoring and instrumenting API calls on Windows systems. It covers the core concepts, architecture, and components of the library, establishing a foundation for understanding how Detours intercepts and modifies function calls at runtime.

For detailed API reference information, see [Core API](#2), and for implementation details of specific subsystems, see [Core Components](#3).

## What is Detours?

Microsoft Detours is a software library that enables the interception, monitoring, and modification of API calls in Windows applications. It allows developers to attach custom code (detours) to existing functions, creating powerful tools for:

- API call tracing and logging
- Application debugging and profiling
- Runtime patching and behavior modification
- Security monitoring and enforcement
- Application compatibility solutions

Detours works by rewriting the in-memory code of target functions at runtime, redirecting execution to user-provided detour functions that can execute custom logic before and/or after calling the original function.

Sources: [README.md:3-11]()

## Core Concepts

### Function Interception

At its heart, Detours intercepts function calls by modifying the target function's machine code in memory. This process, often called "hooking", involves replacing the beginning of a function with a jump instruction that redirects execution to a user-provided detour function.

### Trampolines

For each intercepted function, Detours creates a "trampoline" - a specially crafted code sequence that preserves the original function's behavior. The trampoline contains:

1. The original instructions from the target function that were overwritten by the jump
2. A jump to the remainder of the original function

This allows detour functions to call the original functionality when needed, creating a clean interception mechanism.

### Transactions

Detours uses an atomic transaction system to ensure that function interception is performed safely, especially in multi-threaded environments. A transaction encompasses all detour operations (attaching/detaching) and ensures they're applied as a single atomic unit.

Diagram: Function Interception Process

```mermaid
flowchart TD
    subgraph "Before Interception"
        A1["Application Code"] --> B1["Original Function"]
        B1 --> C1["Function Logic"]
    end
    
    subgraph "Detours Process"
        D["DetourTransactionBegin()"] --> E["DetourUpdateThread()"]
        E --> F["DetourAttach()"]
        F --> G["DetourTransactionCommit()"]
        
        H["Create Trampoline"] --> I["Save Original Prologue"]
        I --> J["Insert Jump to Detour"]
        
        F -.-> H
    end
    
    subgraph "After Interception"
        A2["Application Code"] --> B2["Original Function\n(with jump)"] 
        B2 -->|"Jump"| D2["Detour Function"]
        D2 -->|"Optional"| T["Trampoline"]
        T --> C2["Original Function\n(remainder)"]
        D2 --> E2["Return to Caller"]
    end
    
    classDef process fill:#f9f,stroke:#333,stroke-width:2px;
```

Sources: [src/detours.h:562-581]()

## Architecture Overview

Detours is organized into several key subsystems that work together to enable function interception:

Diagram: Detours Architecture Components

```mermaid
graph TD
    subgraph "Core Functionality"
        A["Core API\n(detours.h)"] --> B["Function Interception\n(detours.cpp)"]
        B --> C1["Disassembly Engine"]
        B --> C2["Module Management"]
        B --> C3["Import Table Manipulation"]
        B --> C4["Process & DLL Injection"]
    end
    
    subgraph "Platform-Specific Code"
        C1 --> D1["x86 Disassembler\n(disolx86.cpp)"]
        C1 --> D2["x64 Disassembler\n(disolx64.cpp)"]
        C1 --> D3["ARM Disassembler\n(disolarm.cpp)"]
        C1 --> D4["ARM64 Disassembler\n(disolarm64.cpp)"]
        C1 --> D5["IA64 Disassembler\n(disolia64.cpp)"]
    end
    
    subgraph "User Application"
        E["Application Code"] --> |"Uses"| A
    end
```

Sources: [src/detours.h:10-13]()

## Key Components

### Core API

The Core API provides the primary interface for using Detours, defined in `detours.h`. Key functions include:

| Function | Purpose |
|----------|---------|
| `DetourTransactionBegin()` | Starts a new detour transaction |
| `DetourUpdateThread()` | Ensures a thread's context is included in the transaction |
| `DetourAttach()` | Attaches a detour function to a target function |
| `DetourDetach()` | Removes a previously attached detour |
| `DetourTransactionCommit()` | Atomically applies all pending detour operations |

Sources: [src/detours.h:562-583]()

### Disassembly Engine

The disassembly engine analyzes the machine code of target functions to safely modify them. It includes platform-specific disassemblers for different CPU architectures (x86, x64, ARM, ARM64, IA64).

### Module Management

This subsystem handles operations related to loaded modules:

| Function | Purpose |
|----------|---------|
| `DetourEnumerateModules()` | Lists all modules loaded in the process |
| `DetourGetContainingModule()` | Finds which module contains a given address |
| `DetourGetEntryPoint()` | Retrieves the entry point of a module |
| `DetourFindFunction()` | Locates a function by name in a module |

Sources: [src/detours.h:606-637](), [tests/test_module_api.cpp:127-330]()

### Process & DLL Injection

Provides mechanisms to create new processes with DLLs injected or to inject DLLs into existing processes:

| Function | Purpose |
|----------|---------|
| `DetourCreateProcessWithDll()` | Creates a new process with a DLL injected |
| `DetourUpdateProcessWithDll()` | Injects a DLL into an existing process |
| `DetourProcessViaHelper()` | Injects a DLL using a helper process |

Sources: [src/detours.h:677-861]()

Diagram: Function Interception API Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Detours API"
    participant Target as "Target Function"
    participant Detour as "Detour Function"
    
    App->>API: DetourTransactionBegin()
    App->>API: DetourUpdateThread(GetCurrentThread())
    App->>API: DetourAttach(&Target, Detour)
    App->>API: DetourTransactionCommit()
    
    Note over API,Target: Target function now redirects to detour
    
    App->>Target: Call target function
    Target->>Detour: Jump to detour function
    
    opt Call original implementation
        Detour->>Target: Call trampoline
        Target-->>Detour: Return from trampoline
    end
    
    Detour-->>App: Return to caller
```

Sources: [samples/tryman/tstman.cpp:294-300]()

## Sample Usage Pattern

The typical pattern for using Detours follows these steps:

1. Begin a transaction
2. Update threads that might be affected
3. Attach detour functions to target functions
4. Commit the transaction

```
// Sample pattern for hooking functions
DetourTransactionBegin();
DetourUpdateThread(GetCurrentThread());
DetourAttach(&(PVOID&)TargetFunction, MyDetourFunction);
LONG error = DetourTransactionCommit();
```

When your detour function executes, it can:
1. Perform pre-processing logic
2. Call the original function via its trampoline
3. Perform post-processing logic
4. Return to the caller

Sources: [samples/tryman/tstman.cpp:294-314]()

## Cross-Platform Support

Detours supports multiple processor architectures, allowing function interception across various Windows platforms:

| Architecture | Description | Support |
|--------------|-------------|---------|
| x86 (32-bit) | Intel/AMD 32-bit processors | Full support |
| x64 (64-bit) | Intel/AMD 64-bit processors | Full support |
| ARM | 32-bit ARM processors | Full support |
| ARM64 | 64-bit ARM processors | Full support |
| IA64 | Intel Itanium processors | Legacy support |

The library includes platform-specific disassemblers and code generation for each supported architecture.

Sources: [src/detours.h:90-110](), [.github/workflows/main.yml:29]()

## Build and Integration

Detours is built using a custom build system that supports various architectures and configurations:

| Configuration | Description |
|---------------|-------------|
| Debug | Includes additional checks and validation |
| Release | Optimized for performance |

The continuous integration pipeline ensures that the library works correctly across all supported platforms and configurations.

Sources: [.github/workflows/main.yml:22-31]()

## Key Limitations

- Cannot be used by Windows Store apps due to API restrictions
- Some system-protected functions may be difficult to intercept due to security mechanisms
- Care must be taken when intercepting functions in multi-threaded environments

Sources: [README.md:8-12]()

---

# Page: Introduction to Detours

# Introduction to Detours

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



Microsoft Detours is a library that enables the interception, monitoring, and manipulation of Win32 API calls in Windows applications. This document introduces the core concepts of Detours, its primary capabilities, and the fundamental mechanisms it uses to intercept function calls. For a detailed architectural overview, see [Architecture Overview](#1.2).

## What is Detours?

Detours is a software package developed by Microsoft Research that provides functionality for intercepting function calls (also known as "detouring") at runtime. It works by modifying the in-memory code of target functions to redirect their execution flow to user-provided detour functions, while preserving the ability to execute the original function code.

Detours is designed specifically for the Windows operating system and supports various processor architectures including x86, x64, ARM, and ARM64. It cannot be used by Windows Store apps as it requires APIs not available to those applications.

Sources: [README.md:3-11]()

## Key Features

Detours provides several key capabilities:

- **Function Interception**: Redirect API calls to custom functions
- **Process Injection**: Create new processes with DLLs injected or inject DLLs into existing processes
- **Transaction System**: Apply multiple detours atomically
- **Cross-Architecture Support**: Works across x86, x64, ARM, ARM64, and IA64 architectures
- **Module Management**: Enumerate and inspect loaded modules
- **Binary Payload Management**: Store and retrieve data within module binaries

Sources: [src/detours.h:562-581](), [src/detours.h:677-720]()

## How Detours Works

Detours operates by modifying the in-memory binary code of target functions, redirecting execution to detour functions while preserving the ability to call the original implementation.

```mermaid
flowchart TD
    subgraph "Before Detouring"
        A["Application Code"] --> B["Target Function"]
        B --> C["Original Function Code"]
    end
    
    subgraph "After Detouring"
        D["Application Code"] --> E["Target Function"]
        E --> F["Jump to Detour"]
        F --> G["Detour Function"]
        G --> H{"Call Original?"}
        H -->|"Yes"| I["Trampoline"]
        I --> J["Original Function Code"]
        J --> K["Return to Detour"]
        H -->|"No"| K
        K --> L["Return to Application"]
    end
```

The function interception process preserves all original functionality while providing the opportunity to extend or modify behavior.

Sources: [src/detours.h:562-581]()

## Function Interception Process

Detours intercepts function calls using a carefully orchestrated sequence of steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant Target as Target Function
    participant Detour as Detour Function
    participant Trampoline as Trampoline
    
    Note over App,Trampoline: Setup Phase
    App->>Target: DetourTransactionBegin()
    App->>Target: DetourUpdateThread()
    App->>Target: DetourAttach(&Target, Detour)
    App->>Target: DetourTransactionCommit()
    
    Note over App,Trampoline: Runtime Phase  
    App->>Target: Call function
    Target->>Detour: Jump to detour
    Detour->>Trampoline: Call original (optional)
    Trampoline->>Trampoline: Execute original code
    Trampoline->>Detour: Return to detour
    Detour->>App: Return to caller
```

The transaction system ensures that all function interceptions are applied atomically, preventing partial application that could lead to instability.

Sources: [src/detours.h:562-566]()

## Core Components

Detours consists of several key components that work together:

| Component | Purpose |
|-----------|---------|
| Transaction System | Enables atomic application of multiple detours |
| Function Interception | Redirects function calls to custom implementations |
| Process Injection | Creates processes with DLLs injected or injects DLLs into existing processes |
| Module Management | Enumerates and inspects loaded modules |
| Disassembly Engine | Safely analyzes and modifies machine code instructions |
| Import Table Manipulation | Redirects function calls via module import tables |

Each component plays a specific role in the overall function interception process.

Sources: [src/detours.h:563-566](), [src/detours.h:568-581](), [src/detours.h:707-860]()

## Basic Usage Example

The following diagram illustrates the basic steps for using Detours to intercept a function:

```mermaid
graph LR
    subgraph "Basic Detours Usage"
        A["1. Setup Target + Detour"] --> B["2. Begin Transaction"]
        B --> C["3. Update Thread State"]
        C --> D["4. Attach Detour"]
        D --> E["5. Commit Transaction"]
        E --> F["6. Function Called"]
        F --> G["7. Detour Executed"]
        G --> H["8. Original Function Called"]
    end
```

The typical workflow involves:

1. Define a target function to intercept and a detour function with matching signature
2. Use the transaction API to begin a detouring transaction
3. Update thread state for affected threads
4. Attach the detour function to the target
5. Commit the transaction to apply the changes

Sources: [tests/test_module_api.cpp:295-300](), [samples/tryman/tstman.cpp:295-300]()

## Common Use Cases

Detours is frequently used for:

- **API Monitoring**: Tracking API calls for diagnostic or security purposes
- **API Extension**: Adding functionality before or after API calls
- **Function Hooking**: Intercepting internal function calls for debugging or analysis
- **Application Instrumentation**: Adding telemetry or performance measurements
- **Security Testing**: Analyzing application behavior and monitoring API usage
- **Compatibility Layers**: Fixing or enhancing application behavior by intercepting calls

The sample applications in the Detours repository demonstrate many of these use cases.

Sources: [samples/tryman/tstman.cpp:53-112](), [samples/syelog/syelog.cpp:19-47]()

## Core API Overview

The Detours API is designed around a transactional model with key functions:

| Function | Purpose |
|----------|---------|
| `DetourTransactionBegin()` | Start a detouring transaction |
| `DetourUpdateThread()` | Update thread state for a thread |
| `DetourAttach()` | Attach a detour function to a target |
| `DetourDetach()` | Remove a previously attached detour |
| `DetourTransactionCommit()` | Apply all detours in the transaction |
| `DetourCreateProcessWithDll()` | Create a new process with DLLs injected |

All detouring operations should be performed within transactions to ensure system stability.

Sources: [src/detours.h:563-581](), [src/detours.h:707-828]()

## Function Interception Mechanism

Detours intercepts functions by modifying the first few instructions of the target function to jump to the detour function. The original instructions are preserved in a "trampoline" function that can be called by the detour to execute the original behavior.

```mermaid
graph TB
    subgraph "Function Interception Mechanism"
        Target["Target Function Memory"]
        Detour["Detour Function"]
        Trampoline["Trampoline"]
        
        Target -->|"Before Detouring"| OriginalCode["Original Instructions"]
        Target -->|"After Detouring"| JumpCode["JMP to Detour Function"]
        JumpCode --> Detour
        Detour -->|"Optional"| Trampoline
        Trampoline --> SavedCode["Saved Original Instructions"]
        SavedCode --> OriginalRemaining["Jump to Remainder of Original"]
    end
```

This approach allows Detours to intercept nearly any function in the system, including internal Windows API functions.

Sources: [src/detours.h:588-603]()

## Getting Started

To use Detours in your project:

1. Include the Detours header file
2. Link against the Detours library
3. Define your detour functions with the same signature as the target functions
4. Use the transaction API to apply your detours

For injecting DLLs into processes, use the process creation and DLL injection APIs provided by Detours.

Sources: [README.md:14-16](), [src/detours.h:377-390]()

## Conclusion

Microsoft Detours provides a powerful mechanism for intercepting and instrumenting function calls in Windows applications. By understanding the core concepts of function interception, transactions, and trampolines, developers can effectively use Detours to monitor, extend, and modify application behavior without changing source code.

For more detailed information about the architecture and components of Detours, refer to [Architecture Overview](#1.2) and [Key Concepts](#1.3).

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CREDITS.md](CREDITS.md)
- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)
- [vc/Detours.vcxproj.filters](vc/Detours.vcxproj.filters)

</details>



This document provides a high-level overview of the architecture and component relationships within the Microsoft Detours library. It explains the fundamental design, core components, and how they interact to enable function interception in Windows applications.

For a basic introduction to what Detours is and its primary use cases, see [Introduction to Detours](#1.1). For details about specific implementation concepts, see [Key Concepts](#1.3).

## Core Architecture

Microsoft Detours is built around a sophisticated architecture designed to safely modify compiled binary code at runtime. The library is structured to support multiple processor architectures while maintaining a consistent API.

```mermaid
graph TD
    subgraph "Core Components"
        API["API Layer<br>(detours.h)"]
        Core["Core Implementation<br>(detours.cpp)"]
        Disasm["Disassembly Engine<br>(disasm.cpp)"]
        Modules["Module Management<br>(modules.cpp)"]
        UImports["Import Table<br>(uimports.cpp)"]
        Process["Process Creation<br>(creatwth.cpp)"]
        
        API --> Core
        Core --> Disasm
        Core --> Modules
        Core --> UImports
        Core --> Process
    end

    subgraph "Architecture-Specific"
        X86["x86 Disassembler<br>(disolx86.cpp)"]
        X64["x64 Disassembler<br>(disolx64.cpp)"]
        ARM["ARM Disassembler<br>(disolarm.cpp)"]
        ARM64["ARM64 Disassembler<br>(disolarm64.cpp)"]
        IA64["IA64 Disassembler<br>(disolia64.cpp)"]
        
        Disasm --> X86
        Disasm --> X64
        Disasm --> ARM
        Disasm --> ARM64
        Disasm --> IA64
    end

    subgraph "Applications"
        Client["Client Application"]
        Sample["Sample Applications"]
    end

    API --> Client
    Sample --> API
```

Sources: [src/detours.cpp](), [src/detours.h](), [vc/Detours.vcxproj.filters:108-140]()

The core architecture consists of several key components:

1. **API Layer (detours.h)**: Provides the public interface for applications to use Detours
2. **Core Implementation (detours.cpp)**: Implements the main function interception logic
3. **Disassembly Engine (disasm.cpp)**: Parses and understands machine code instructions
4. **Module Management (modules.cpp)**: Handles module enumeration and manipulation
5. **Import Table Manipulation (uimports.cpp)**: Enables redirection of imported functions
6. **Process Creation (creatwth.cpp)**: Allows creating processes with DLL injection
7. **Architecture-Specific Disassemblers**: Provide platform-specific instruction parsing

## Function Interception Mechanism

At the heart of Detours is its function interception mechanism. This process involves redirecting function calls to detour functions while preserving the ability to call original functions.

```mermaid
flowchart TD
    subgraph "Before Detouring"
        A1["Application"] --> B1["Target Function"]
    end

    subgraph "Detouring Process"
        D["DetourTransactionBegin"]
        E["DetourUpdateThread"]
        F["DetourAttach"]
        G["DetourTransactionCommit"]
        
        H["Create Trampoline"]
        I["Save Original Prologue"]
        J["Create Jump to Detour"]
        K["Replace Original With Jump"]
        
        D --> E --> F --> G
        F --> H --> I --> J --> K
    end
    
    subgraph "After Detouring"
        A2["Application"] --> B2["Target Function<br>(with jump)"] 
        B2 -->|"Jump"| C["Detour Function"]
        C -->|"Optional"| T["Trampoline"]
        T --> B3["Original Function<br>(remaining code)"]
        B3 --> C
        C --> A2
    end
```

Sources: [src/detours.cpp:5-29](), [src/detours.h:562-586]()

The function interception process works as follows:

1. **Transaction System**: Ensures atomic application of detours using `DetourTransactionBegin`, `DetourUpdateThread`, `DetourAttach`, and `DetourTransactionCommit`
2. **Trampoline Creation**: Saves the original function prologue and creates a trampoline to execute it
3. **Code Modification**: Replaces the original function's first few bytes with a jump to the detour function
4. **Control Flow**: When the target function is called, execution jumps to the detour function, which can then call the original function via the trampoline if needed

## Trampoline Structure

A trampoline is a small memory region that preserves the original function behavior. Its structure varies by platform but follows a similar pattern.

```mermaid
classDiagram
    class DETOUR_TRAMPOLINE {
        <<struct>>
        rbCode[]: Target code + jump
        cbCode: Size of moved code
        rbRestore[]: Original target code
        cbRestore: Size of original code
        rAlign[]: Instruction alignment
        pbRemain: First instruction after moved code
        pbDetour: First instruction of detour
    }

    class X86_TRAMPOLINE {
        rbCode[30]: Target code + jump
        cbCode: Size of moved code
        rbRestore[22]: Original code
        cbRestore: Size of original code
        rAlign[8]: Instruction alignment
        pbRemain: Remaining target code
        pbDetour: Detour function
    }

    class X64_TRAMPOLINE {
        rbCode[30]: Target code + jump
        cbCode: Size of moved code
        rbRestore[30]: Original code
        cbRestore: Size of original code
        rAlign[8]: Instruction alignment
        pbRemain: Remaining target code
        pbDetour: Detour function
        rbCodeIn[8]: Jump to detour
    }

    DETOUR_TRAMPOLINE <|-- X86_TRAMPOLINE
    DETOUR_TRAMPOLINE <|-- X64_TRAMPOLINE
```

Sources: [src/detours.cpp:114-126](), [src/detours.cpp:343-357]()

The trampoline structure:

1. Contains a copy of the original function's first few instructions (enough to be replaced by a jump)
2. Includes a jump to the remainder of the original function (after the modified part)
3. Maintains information about the size of moved code and the detour function
4. Is architecture-specific to handle different instruction sets and alignment requirements

## Disassembly Engine

Detours includes a sophisticated disassembly engine that can understand machine code for multiple processor architectures. This is critical for safely modifying code at runtime.

```mermaid
graph TD
    subgraph "Disassembly Engine"
        DI["DetourCopyInstruction"]
        DF["detour_does_code_end_function"]
        DC["detour_is_code_filler"]
        DS["detour_skip_jmp"]
        
        DI --> PX86["Parse x86 Instructions"]
        DI --> PX64["Parse x64 Instructions"]
        DI --> PARM["Parse ARM Instructions"]
        DI --> PARM64["Parse ARM64 Instructions"]
        DI --> PIA64["Parse IA64 Instructions"]
    end
    
    subgraph "Instruction Handling"
        CJ["Create Jump Instructions"]
        RI["Relocate Instructions"]
        CI["Copy Instructions"]
        
        CJ --> JI["Jump Immediate"]
        CJ --> JIN["Jump Indirect"]
        
        RI --> RR["Relative References"]
        RI --> AR["Absolute References"]
    end
    
    DI --> CI
    CI --> RI
    CI --> CJ
```

Sources: [src/detours.cpp:133-335](), [src/detours.cpp:360-577]()

The disassembly engine:

1. **Parses Instructions**: Understands the structure of machine code instructions for all supported architectures
2. **Analyzes Code**: Determines instruction boundaries, function endings, and special cases
3. **Relocates Instructions**: Adjusts memory references when instructions are moved to trampolines
4. **Generates Jumps**: Creates appropriate jump instructions for different architectures

## Transaction System

Detours uses a transaction system to ensure that multiple function interceptions are applied atomically, preserving application stability.

```mermaid
sequenceDiagram
    participant App as Application
    participant DT as Detours Transaction
    participant Target as Target Function
    participant Detour as Detour Function
    
    App->>DT: DetourTransactionBegin()
    Note over DT: Start transaction
    
    App->>DT: DetourUpdateThread(thread)
    Note over DT: Suspend thread
    
    App->>DT: DetourAttach(&target, detour)
    Note over DT: Prepare detour
    
    App->>DT: DetourTransactionCommit()
    DT->>Target: Modify code to jump to detour
    DT->>App: Return success/failure
    
    Note over DT: If failure occurs, all changes are rolled back
    
    App->>Target: Call function
    Target->>Detour: Jump to detour
    Detour->>Target: Call original via trampoline
    Target->>Detour: Return to detour
    Detour->>App: Return to application
```

Sources: [src/detours.h:562-567]()

The transaction system:

1. **Begin Transaction**: `DetourTransactionBegin` starts a new transaction
2. **Update Threads**: `DetourUpdateThread` ensures threads are in a safe state for code modification
3. **Attach/Detach**: `DetourAttach` and `DetourDetach` specify which functions to intercept
4. **Commit**: `DetourTransactionCommit` applies all changes atomically
5. **Rollback**: If any step fails, all changes are rolled back, leaving the application in a consistent state

## Architecture-Specific Implementation

Detours supports multiple processor architectures, each with its own implementation details due to differences in instruction sets and calling conventions.

```mermaid
graph TD
    subgraph "Common API"
        API["Detours API (detours.h)"]
    end
    
    subgraph "Architecture-Specific Logic"
        X86["X86 Implementation<br>(#ifdef DETOURS_X86)"]
        X64["X64 Implementation<br>(#ifdef DETOURS_X64)"]
        ARM["ARM Implementation<br>(#ifdef DETOURS_ARM)"]
        ARM64["ARM64 Implementation<br>(#ifdef DETOURS_ARM64)"]
        IA64["IA64 Implementation<br>(#ifdef DETOURS_IA64)"]
    end
    
    API --> X86
    API --> X64
    API --> ARM
    API --> ARM64
    API --> IA64
    
    subgraph "Architecture-Specific Functions"
        CF["detour_gen_jmp_immediate()"]
        CI["detour_gen_jmp_indirect()"]
        GB["detour_gen_brk()"]
        SJ["detour_skip_jmp()"]
        FB["detour_find_jmp_bounds()"]
        DF["detour_does_code_end_function()"]
        DC["detour_is_code_filler()"]
    end
    
    X86 --> CF
    X86 --> CI
    X86 --> GB
    X86 --> SJ
    X86 --> FB
    X86 --> DF
    X86 --> DC
```

Sources: [src/detours.cpp:110-336](), [src/detours.cpp:339-578](), [src/detours.cpp:758-916](), [src/detours.cpp:918-1076]()

Each architecture implementation provides:

1. **Custom Trampoline Structure**: Tailored to the instruction set's requirements
2. **Jump Generation**: Functions to create architecture-specific jump instructions
3. **Instruction Analysis**: Architecture-specific code to identify instruction boundaries and behaviors
4. **Disassemblers**: Custom disassemblers for each instruction set

## Module Management and Process Creation

Detours provides capabilities for enumerating and manipulating modules in a process, as well as creating processes with injected DLLs.

```mermaid
graph TD
    subgraph "Module Management"
        EM["DetourEnumerateModules"]
        GM["DetourGetContainingModule"]
        GE["DetourGetEntryPoint"]
        GS["DetourGetModuleSize"]
        EE["DetourEnumerateExports"]
        EI["DetourEnumerateImports"]
        FF["DetourFindFunction"]
    end
    
    subgraph "Process Creation"
        CP["DetourCreateProcessWithDll"]
        CX["DetourCreateProcessWithDllEx"]
        CS["DetourCreateProcessWithDlls"]
        PH["DetourProcessViaHelper"]
        UP["DetourUpdateProcessWithDll"]
    end
    
    subgraph "Payloads"
        FP["DetourFindPayload"]
        FPE["DetourFindPayloadEx"]
        FRP["DetourFindRemotePayload"]
        GSP["DetourGetSizeOfPayloads"]
    end
    
    FF --> EM
    CP --> UP
    CS --> CP
    FPE --> FP
    FRP --> FP
```

Sources: [src/detours.h:606-638](), [src/detours.h:677-841](), [tests/test_module_api.cpp:128-817]()

The module management and process creation systems provide:

1. **Module Enumeration**: Functions to list and inspect loaded modules
2. **Export/Import Enumeration**: Capability to enumerate exported and imported functions
3. **Function Finding**: Locating functions by name in modules
4. **Process Creation with DLL Injection**: Creating new processes with DLLs injected at startup
5. **Payload Management**: Storing and retrieving binary payloads within modules

## Import Table Manipulation

Import table manipulation allows Detours to redirect imported functions without modifying the original function code.

```mermaid
graph TD
    subgraph "Import Table Manipulation"
        DIF["DetourIsFunctionImported"]
        BRI["DetourBinaryResetImports"]
        BEI["DetourBinaryEditImports"]
    end
    
    subgraph "Import Table Structure"
        PE["PE Header"]
        IAT["Import Address Table"]
        INT["Import Name Table"]
        HT["Hint/Name Table"]
        
        PE --> IAT
        PE --> INT
        INT --> HT
    end
    
    subgraph "Redirection Process"
        OA["Original Import Address"]
        NA["New Import Address"]
        
        OA -->|"Modify IAT entry"| NA
    end
    
    DIF --> IAT
    BRI --> IAT
    BEI --> IAT
```

Sources: [src/detours.cpp:61-94](), [src/detours.h:636-674](), [tests/test_module_api.cpp:828-858]()

The import table manipulation system:

1. **Detects Imported Functions**: Determines if a function is imported from another module
2. **Modifies Import Tables**: Changes import table entries to point to different targets
3. **Preserves Original Structure**: Maintains the integrity of the PE format
4. **Provides Binary Editing**: Allows manipulation of imports in binary files

## Build and Integration

Detours is designed to be easy to integrate into existing projects with a clear build system.

```mermaid
graph TD
    subgraph "Build Components"
        MF["Makefile"]
        SM["system.mak"]
        CM["common.mak"]
        
        MF --> SM
        MF --> CM
    end
    
    subgraph "Output Artifacts"
        DL["detours.lib"]
        DH["detours.h"]
        SA["Sample Applications"]
    end
    
    subgraph "Integration Options"
        ST["Static Linking"]
        RT["Runtime Interception"]
        PI["Process Injection"]
        
        ST --> DL
        RT --> DH
        PI --> DL
        PI --> DH
    end
    
    MF --> DL
    MF --> DH
    CM --> SA
```

Sources: [vc/Detours.vcxproj.filters:1-608](), [.gitignore](), [CREDITS.md]()

The build and integration system:

1. **Simple Build Process**: Makefile-based build system for all supported platforms
2. **Library and Header**: Produces detours.lib and detours.h for integration
3. **Sample Applications**: Includes numerous example applications demonstrating usage
4. **Integration Options**: Supports static linking, runtime interception, and process injection

## Summary

Microsoft Detours provides a comprehensive architecture for function interception across multiple Windows platforms and processor architectures. Its modular design separates core functionality from architecture-specific implementations, ensuring portability while maintaining high performance. The transaction system ensures stability by guaranteeing atomic operations, while the sophisticated disassembly engine enables safe code modification at runtime.

The library's components work together to provide a powerful yet easy-to-use API for API hooking, instrumentation, and monitoring, making it a valuable tool for debugging, testing, and extending Windows applications.

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)
- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document explains the fundamental concepts behind Microsoft Detours, focusing on how the library achieves function interception, the role of trampolines in preserving original functionality, and the transaction system that ensures atomic application of detours. For a broader understanding of the library's architecture, see [Architecture Overview](#1.2), and for detailed API information, see [Detours API Reference](#2.1).

## Function Interception Mechanism

Function interception is the primary capability of Detours, allowing developers to redirect calls from an original target function to a user-defined detour function. This redirection is achieved by modifying the machine code of the target function in memory.

### How Function Interception Works

Detours replaces the first few bytes at the beginning of the target function with an unconditional jump to the detour function. This process is often called "hot patching" because it modifies code that is potentially already loaded and running.

```mermaid
flowchart LR
    subgraph "Before Detouring"
        A1["Application Code"] --> B1["Target Function"]
        B1 --> C1["Target Function Body"]
        C1 --> D1["Return to Application"]
    end

    subgraph "After Detouring"
        A2["Application Code"] --> B2["Target Function"]
        B2 -->|"JMP instruction"| E2["Detour Function"]
        E2 -->|"Optional"| F2["Call Trampoline"]
        F2 --> G2["Original Function\nBody (preserved)"]
        G2 --> H2["Return to Detour"]
        E2 --> I2["Return to Application"]
    end
```

Sources: [src/detours.cpp:114-125](), [src/detours.h:570-580]()

The function interception process involves several steps:

1. **Analyze Target Function**: Detours examines the beginning of the target function to determine how many bytes need to be overwritten with the jump instruction.
2. **Create Trampoline**: A trampoline is created that contains the original bytes from the target function, followed by a jump to the remainder of the target function.
3. **Install Detour**: The beginning of the target function is overwritten with a jump to the detour function.

This process is managed through the transaction system to ensure thread safety and atomicity.

### Jump Implementation

Detours uses architecture-specific methods to generate the jumps. On x86/x64, this typically involves a 5-byte `JMP` instruction:

```mermaid
flowchart TB
    subgraph "x86/x64 Jump Implementation"
        A["Target Function Start"] -->|"E9 xx xx xx xx\n(JMP rel32)"| B["Detour Function"]
    end
```

Sources: [src/detours.cpp:133-139](), [src/detours.cpp:365-371]()

## Trampolines

Trampolines are a crucial concept in Detours that enable the original functionality to be preserved even after interception. A trampoline is a specially constructed piece of code that allows the detour function to call the original target function.

### Trampoline Structure

```mermaid
flowchart TB
    subgraph "Trampoline Structure"
        A["Original Function\nPrologue (saved bytes)"] --> B["Jump to Remainder\nof Original Function"]
    end

    subgraph "Memory Layout"
        C["Trampoline Data Structure\n_DETOUR_TRAMPOLINE"] --> D["rbCode: Target Code + Jump"]
        C --> E["rbRestore: Original Target Code"]
        C --> F["pbRemain: Pointer to Remainder"]
        C --> G["pbDetour: Pointer to Detour"]
    end
```

Sources: [src/detours.cpp:114-125](), [src/detours.cpp:343-357]()

The `_DETOUR_TRAMPOLINE` structure varies slightly by architecture but typically contains:

| Field | Purpose |
|-------|---------|
| `rbCode` | Contains copied instructions from target function + jump to remainder |
| `cbCode` | Size of moved target code |
| `rbRestore` | Original bytes from target function (for restoration) |
| `pbRemain` | Points to first instruction after the moved code |
| `pbDetour` | Points to the detour function |

The trampoline works by:
1. Executing the original instructions that were overwritten in the target function
2. Jumping to the remainder of the original function (the part after the overwritten bytes)

This allows the detour function to call the original function's code by invoking the trampoline.

## Transaction System

Detours uses a transaction system to ensure that all modifications to function code are applied atomically. This is critical for thread safety, especially in multi-threaded applications.

### Transaction Workflow

```mermaid
sequenceDiagram
    participant App as Application
    participant DT as Detours Transaction
    participant Threads as Thread Management
    participant Target as Target Function
    participant Tramp as Trampoline

    App->>DT: DetourTransactionBegin()
    Note over DT: Transaction Started
    
    App->>Threads: DetourUpdateThread()
    Note over Threads: Suspend Threads
    
    App->>DT: DetourAttach(&Target, Detour)
    DT->>Tramp: Create Trampoline
    DT->>Target: Prepare Code Modifications
    
    App->>DT: DetourTransactionCommit()
    DT->>Target: Apply Code Modifications
    DT->>Threads: Resume Threads
    Note over DT: Transaction Completed
```

Sources: [src/detours.h:562-566](), [src/detours.h:570-580]()

The transaction process involves:

1. **Begin Transaction**: `DetourTransactionBegin()` starts a new transaction
2. **Update Threads**: `DetourUpdateThread()` ensures thread safety by properly handling threads
3. **Attach Detours**: `DetourAttach()` prepares the detour but doesn't apply it yet
4. **Commit Transaction**: `DetourTransactionCommit()` applies all changes atomically

If any step fails, the transaction can be aborted with `DetourTransactionAbort()`, which cancels all pending changes.

### Key Transaction API Functions

| Function | Purpose |
|----------|---------|
| `DetourTransactionBegin()` | Starts a new transaction |
| `DetourUpdateThread()` | Updates a thread's context in the transaction |
| `DetourAttach()` | Prepares to attach a detour to a target function |
| `DetourDetach()` | Prepares to remove a detour from a target function |
| `DetourTransactionCommit()` | Applies all changes atomically |
| `DetourTransactionAbort()` | Cancels pending changes |

## Function Types

Understanding the different function types in Detours is essential for using the library effectively.

### Target, Detour, and Trampoline Functions

```mermaid
flowchart LR
    A["Target Function\n(Original API)"] -->|"Detoured to"| B["Detour Function\n(Your Code)"]
    B -->|"Can call"| C["Trampoline\n(Preserves Original)"]
    C -->|"Executes remainder of"| A
```

Sources: [src/detours.h:570-580](), [src/detours.cpp:114-125]()

- **Target Function**: The original function that you want to intercept. After detouring, its entry point contains a jump to the detour function.
- **Detour Function**: Your replacement function that gets called instead of the target. It typically has the same signature as the target function.
- **Trampoline**: An automatically generated function that allows the detour function to call the original target function's code.

### Code Example

When setting up a detour, you typically:

1. Declare a function pointer for the original function
2. Create your detour function with the same signature
3. Use the transaction API to set up the detour

Here's a conceptual example of the pattern used in many Detours applications:

```c
// Function pointer to the original (will point to trampoline after detouring)
BOOL (WINAPI *Real_MessageBoxW)(HWND, LPCWSTR, LPCWSTR, UINT) = MessageBoxW;

// Detour function - our replacement
BOOL WINAPI Mine_MessageBoxW(HWND hWnd, LPCWSTR lpText, LPCWSTR lpCaption, UINT uType)
{
    // Pre-processing code here
    
    // Call original function through trampoline
    BOOL result = Real_MessageBoxW(hWnd, lpText, lpCaption, uType);
    
    // Post-processing code here
    
    return result;
}

// Setting up the detour
void InstallHooks()
{
    DetourTransactionBegin();
    DetourUpdateThread(GetCurrentThread());
    DetourAttach(&(PVOID&)Real_MessageBoxW, Mine_MessageBoxW);
    DetourTransactionCommit();
}
```

Sources: [samples/tryman/tstman.cpp:295-300](), [samples/tryman/tstman.cpp:318-323]()

## Architecture Support

Detours supports multiple CPU architectures, with architecture-specific implementations for trampolines and code manipulation.

| Architecture | Description |
|--------------|-------------|
| x86 (32-bit) | Full support |
| x64 (64-bit) | Full support |
| ARM | Full support |
| ARM64 | Full support |
| IA64 (Itanium) | Legacy support |

Each architecture requires different handling due to varying instruction sets and calling conventions. Detours manages this through architecture-specific code sections in the implementation.

Sources: [src/detours.h:77-110](), [src/detours.cpp:112-578]()

## Limitations and Considerations

When using Detours, there are important limitations to consider:

1. **Minimal Function Size**: The target function must be large enough to accommodate the jump instruction (typically 5 bytes on x86/x64).
2. **Import Table Functions**: Special handling is needed for functions called through import tables.
3. **Thread Safety**: All active threads must be updated during the transaction.
4. **Platform Restrictions**: Cannot be used in Windows Store apps due to API limitations.
5. **Code Analysis**: Detours must understand the target function's code to correctly create trampolines.

Sources: [README.md:7-11](), [src/detours.cpp:249-276]()

These key concepts form the foundation of understanding how Detours works and how to use it effectively for API interception and instrumentation.

---

# Page: Core API

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



The Core API of Microsoft Detours provides the fundamental functionality for intercepting and instrumenting API calls on Windows systems. This document describes the key components and functions of the Core API, which serve as the foundation for the library's function hooking capabilities.

For detailed information about specific implementation details, see [Function Interception Mechanism](#2.2) and [Transaction System](#2.3).

## Overview

Microsoft Detours intercepts function calls by rewriting the target function's machine code in memory to redirect execution to detour functions. The Core API provides a transaction-based system to ensure that these modifications are applied atomically and safely.

```mermaid
flowchart LR
    subgraph "Core API"
        trx["Transaction Management"]
        hook["Function Hooking"]
        code["Code Manipulation"]
    end
    
    trx -->|"enables atomic"| hook
    hook -->|"uses"| code
    
    trx -.-|"DetourTransactionBegin()\nDetourTransactionCommit()\nDetourTransactionAbort()"| trxImpl
    hook -.-|"DetourAttach()\nDetourDetach()"| hookImpl
    code -.-|"DetourCodeFromPointer()\nDetourCopyInstruction()"| codeImpl
    
    subgraph "Implementation"
        trxImpl["Transaction Implementation"]
        hookImpl["Hooking Implementation"]
        codeImpl["Code Analysis/Generation"]
    end
```

Sources: [src/detours.h:563-582](), [src/detours.cpp:1637-1739]()

## Key Functions

The Core API consists of three main functional groups:

### 1. Transaction Management

Transactions ensure that all hooking operations either succeed completely or fail completely, maintaining system stability.

| Function | Description |
|----------|-------------|
| `DetourTransactionBegin()` | Starts a new hooking transaction |
| `DetourUpdateThread()` | Adds a thread to the transaction |
| `DetourTransactionCommit()` | Applies all pending changes |
| `DetourTransactionAbort()` | Cancels all pending changes |

### 2. Function Interception

These functions perform the actual function hooking operations.

| Function | Description |
|----------|-------------|
| `DetourAttach()` | Hooks a function by replacing it with a jump to a detour function |
| `DetourAttachEx()` | Extended version that provides additional information |
| `DetourDetach()` | Removes a previously installed hook |

### 3. Code Manipulation

Utility functions for examining and manipulating code.

| Function | Description |
|----------|-------------|
| `DetourCodeFromPointer()` | Skips over jumps to find actual function code |
| `DetourCopyInstruction()` | Safely copies CPU instructions |
| `DetourFindFunction()` | Locates exported functions by name |

Sources: [src/detours.h:563-603]()

## Transaction System

The transaction system ensures that function hooking operations are atomic, meaning they either succeed completely or fail without any partial application.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "Detours Core API"
    participant Tx as "Transaction System"
    participant Mem as "Memory Management"
    
    App->>API: DetourTransactionBegin()
    API->>Tx: Create new transaction
    App->>API: DetourUpdateThread(thread1)
    API->>Tx: Add thread to transaction
    App->>API: DetourAttach(&target, detour)
    API->>Tx: Add operation to pending list
    App->>API: DetourAttach(&target2, detour2)
    API->>Tx: Add operation to pending list
    App->>API: DetourTransactionCommit()
    Tx->>Mem: Make trampoline pages writable
    Tx->>Mem: Suspend all threads
    Tx->>Mem: Apply all pending changes
    Tx->>Mem: Make trampoline pages executable
    Tx->>Mem: Resume all threads
    API->>App: Return success/failure
```

The transaction flow:

1. `DetourTransactionBegin()` initializes a new transaction
2. `DetourUpdateThread()` adds threads to be suspended during the transaction
3. `DetourAttach()`/`DetourDetach()` adds operations to the pending list
4. `DetourTransactionCommit()` applies all changes atomically

If `DetourTransactionCommit()` fails, it automatically calls `DetourTransactionAbort()` to revert any partial changes.

Sources: [src/detours.cpp:1637-1775]()

## Function Interception Mechanism

The Core API's function interception is implemented using a technique called "trampolines."

### The Trampoline Structure

```mermaid
flowchart TD
    subgraph "Before Detour"
        targetOrig["Target Function\nOriginal Code"]
    end
    
    subgraph "After Detour"
        targetMod["Target Function\n(Modified)"]
        trampoline["Trampoline\n1. Original Instructions\n2. Jump to Remainder"]
        detour["Detour Function"]
        
        targetMod -->|"JMP to detour"| detour
        detour -->|"Optional call to original"| trampoline
        trampoline -->|"Jump to remainder"| remainder["Remainder of\nTarget Function"]
    end
```

Each trampoline contains:
1. A copy of the original function's first few instructions
2. A jump to the remainder of the original function
3. The address of the detour function
4. Additional architecture-specific information

Sources: [src/detours.cpp:114-126](), [src/detours.cpp:343-357](), [src/detours.cpp:586-649](), [src/detours.cpp:920-955]()

### Interception Process

```mermaid
flowchart LR
    A["1. Analyze Target Function"] --> B["2. Create Trampoline"]
    B --> C["3. Copy Initial Instructions"]
    C --> D["4. Save Original Code"]
    D --> E["5. Replace with Jump to Detour"]
    
    subgraph "Target Function Memory"
        original["Original Code"] -.- modified["Jump to Detour"]
    end
    
    subgraph "Trampoline Memory"
        savedCode["Copy of Original Code"] -.- jumpToRemainder["Jump to Remainder"]
    end
    
    E --> original
    C --> savedCode
```

The steps for hooking a function:
1. The target function is analyzed to determine how many bytes need to be replaced
2. A trampoline structure is allocated in memory
3. The necessary instructions from the target function are copied to the trampoline
4. The original bytes are saved for later restoration
5. The target function is modified with a jump to the detour function

Sources: [src/detours.cpp:4224-4317]()

## Architecture Support

The Core API supports multiple processor architectures with architecture-specific implementation details.

```mermaid
flowchart TD
    coreAPI["Core API\n(Architecture-Neutral Interface)"]
    
    coreAPI --> x86["x86 Implementation"]
    coreAPI --> x64["x64 Implementation"]
    coreAPI --> ARM["ARM Implementation"]
    coreAPI --> ARM64["ARM64 Implementation"]
    coreAPI --> IA64["IA64 Implementation"]
    
    x86 --- x86_gen["JMP Generation\nInstruction Analysis"]
    x64 --- x64_gen["JMP Generation\nInstruction Analysis"]
    ARM --- ARM_gen["JMP Generation\nInstruction Analysis"]
    ARM64 --- ARM64_gen["JMP Generation\nInstruction Analysis"]
    IA64 --- IA64_gen["JMP Generation\nInstruction Analysis"]
```

Each architecture implementation provides:
1. Architecture-specific trampoline structures
2. Functions for generating jump instructions
3. Code analysis routines
4. Instruction copying mechanisms

The Core API automatically selects the appropriate implementation based on the target architecture.

Sources: [src/detours.h:77-124](), [src/detours.cpp:110-578]()

## Example Usage

Below is a typical usage pattern of the Core API for hooking a function:

```cpp
// Target function to hook
LONG (WINAPI *TrueFunction)(LONG parameter);

// Detour function that will intercept calls
LONG WINAPI DetourFunction(LONG parameter) 
{
    // Do something before the original function
    
    // Call original function
    LONG result = TrueFunction(parameter);
    
    // Do something after the original function
    
    return result;
}

// Code to install the hook
BOOL InstallHook() 
{
    // Start a transaction
    LONG error = DetourTransactionBegin();
    if (error != NO_ERROR) return FALSE;
    
    // Include current thread in transaction
    error = DetourUpdateThread(GetCurrentThread());
    if (error != NO_ERROR) {
        DetourTransactionAbort();
        return FALSE;
    }
    
    // Attach the detour
    error = DetourAttach(&(PVOID&)TrueFunction, DetourFunction);
    if (error != NO_ERROR) {
        DetourTransactionAbort();
        return FALSE;
    }
    
    // Commit the transaction
    error = DetourTransactionCommit();
    if (error != NO_ERROR) {
        return FALSE;
    }
    
    return TRUE;
}
```

Sources: [src/detours.h:563-582](), [src/detours.h:570-577]()

## Configuration Functions

The Core API offers several configuration functions to customize its behavior:

| Function | Description |
|----------|-------------|
| `DetourSetIgnoreTooSmall()` | Configures whether to ignore functions that are too small to detour |
| `DetourSetRetainRegions()` | Configures whether to keep trampoline memory regions after they're no longer needed |
| `DetourSetSystemRegionLowerBound()` | Sets the lower boundary of the region reserved for system DLLs |
| `DetourSetSystemRegionUpperBound()` | Sets the upper boundary of the region reserved for system DLLs |

Sources: [src/detours.h:582-585](), [src/detours.cpp:1639-1665]()

## Error Handling

The Core API functions follow a common error handling pattern:

1. Functions return `LONG` error codes (typically Windows error codes)
2. `NO_ERROR` (0) indicates success
3. Transaction functions abort automatically on failure
4. Applications should check return values and handle errors appropriately

Common error codes:
- `ERROR_INVALID_OPERATION`: A transaction is already in progress
- `ERROR_INVALID_HANDLE`: An invalid handle was provided
- `ERROR_INVALID_PARAMETER`: An invalid parameter was provided
- `ERROR_NOT_ENOUGH_MEMORY`: Unable to allocate necessary memory

Sources: [src/detours.cpp:1637-1775]()

---

# Page: Detours API Reference

# Detours API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document provides a comprehensive reference for the public API functions offered by the Microsoft Detours library. It catalogs all available functions, their parameters, return values, and purposes. For information about the underlying mechanisms of Detours, see [Function Interception Mechanism](#2.2) and [Transaction System](#2.3).

## Overview of the Detours API

The Microsoft Detours API is organized into several functional categories:

1. **Transaction Functions** - Operations for atomic application of multiple detours
2. **Function Interception** - Core functions for attaching and detaching detours
3. **Utility Functions** - Support for code navigation and analysis
4. **Module Management** - Functions for working with loaded modules
5. **Process and DLL Manipulation** - Tools for process creation and DLL injection
6. **Binary Payload Operations** - Functions for handling binary payloads

## Function Interception Flow

Below is a diagram showing the typical flow of operations when using Detours:

```mermaid
flowchart TD
    A["Begin Transaction\nDetourTransactionBegin()"] --> B["Update Affected Threads\nDetourUpdateThread(hThread)"]
    B --> C["Attach Detour\nDetourAttach(&pTarget, MyDetour)"]
    C --> D["Commit Transaction\nDetourTransactionCommit()"]
    
    E["Begin Transaction\nDetourTransactionBegin()"] --> F["Update Affected Threads\nDetourUpdateThread(hThread)"]
    F --> G["Detach Detour\nDetourDetach(&pTarget, MyDetour)"]
    G --> H["Commit Transaction\nDetourTransactionCommit()"]
    
    subgraph "Attaching a Detour"
    A --> B --> C --> D
    end
    
    subgraph "Detaching a Detour"
    E --> F --> G --> H
    end
```

Sources: [src/detours.h:563-581](), [src/detours.cpp:1637-1775]()

## Transaction Functions

These functions provide atomic operations for applying multiple detours.

| Function | Description |
|----------|-------------|
| `DetourTransactionBegin()` | Starts a new detour transaction |
| `DetourTransactionCommit()` | Applies all detour operations in the transaction |
| `DetourTransactionCommitEx()` | Commits transaction with failure information |
| `DetourTransactionAbort()` | Abandons all operations in the current transaction |
| `DetourUpdateThread()` | Updates a thread's context during a transaction |

```c
LONG WINAPI DetourTransactionBegin(VOID);
LONG WINAPI DetourTransactionCommit(VOID);
LONG WINAPI DetourTransactionCommitEx(_Out_opt_ PVOID **pppFailedPointer);
LONG WINAPI DetourTransactionAbort(VOID);
LONG WINAPI DetourUpdateThread(_In_ HANDLE hThread);
```

Each transaction function returns `NO_ERROR` on success or an error code on failure.

Sources: [src/detours.h:563-569](), [src/detours.cpp:1667-1775]()

## Memory Management Architecture

The diagram below shows how Detours manages memory regions for trampolines:

```mermaid
graph TD
    subgraph "Memory Layout"
        Original["Original Function\nMemory Region"]
        Trampoline["Trampoline Region\n(Allocated by Detours)"]
        Detour["Detour Function\n(User-defined)"]
    end
    
    subgraph "Function Call Flow"
        Call["Application\nFunction Call"] --> JMP["JMP Instruction\n(Inserted by Detours)"]
        JMP --> Detour
        Detour --> TrampolineCall["Call to Trampoline\n(Optional)"]
        TrampolineCall --> Trampoline
        Trampoline --> OriginalCode["Original Function Body"]
        OriginalCode --> ReturnToDetour["Return to Detour"]
        ReturnToDetour --> ReturnToApp["Return to Application"]
    end
    
    Original --> JMP
    Trampoline -- "Contains original prologue\n+ jump to remainder" --> OriginalCode
```

Sources: [src/detours.cpp:1251-1601]()

## Function Interception APIs

These core functions are used to attach and detach detours.

### DetourAttach and DetourDetach

```c
LONG WINAPI DetourAttach(_Inout_ PVOID *ppPointer, _In_ PVOID pDetour);
LONG WINAPI DetourDetach(_Inout_ PVOID *ppPointer, _In_ PVOID pDetour);
```

- `ppPointer`: Pointer to the target function pointer (modified to point to trampoline)
- `pDetour`: Pointer to the detour function

Example usage:

```c
// Target function to be detoured
VOID WINAPI TargetFunction(DWORD dwParam) { /* ... */ }

// Detour function that replaces the target
VOID WINAPI DetourFunction(DWORD dwParam) {
    // Custom code before call to original
    
    // Call original function through trampoline
    TargetFunction(dwParam);
    
    // Custom code after call to original
}

// Applying the detour
PVOID pTargetFunc = TargetFunction;
DetourTransactionBegin();
DetourUpdateThread(GetCurrentThread());
DetourAttach(&(PVOID&)pTargetFunc, DetourFunction);
DetourTransactionCommit();
```

Sources: [src/detours.h:570-581](), [src/detours.cpp:1783-5003]()

### DetourAttachEx

```c
LONG WINAPI DetourAttachEx(_Inout_ PVOID *ppPointer,
                          _In_ PVOID pDetour,
                          _Out_opt_ PDETOUR_TRAMPOLINE *ppRealTrampoline,
                          _Out_opt_ PVOID *ppRealTarget,
                          _Out_opt_ PVOID *ppRealDetour);
```

Extended version of `DetourAttach` that provides additional information about the created trampoline and resolved function addresses.

Sources: [src/detours.h:573-577](), [src/detours.cpp:3133-3213]()

## Utility Functions

### Code Analysis and Manipulation

```c
PVOID WINAPI DetourFindFunction(_In_ LPCSTR pszModule, _In_ LPCSTR pszFunction);
PVOID WINAPI DetourCodeFromPointer(_In_ PVOID pPointer, _Out_opt_ PVOID *ppGlobals);
PVOID WINAPI DetourCopyInstruction(_In_opt_ PVOID pDst,
                                   _Inout_opt_ PVOID *ppDstPool,
                                   _In_ PVOID pSrc,
                                   _Out_opt_ PVOID *ppTarget,
                                   _Out_opt_ LONG *plExtra);
```

`DetourFindFunction` locates a function by name in a module.
`DetourCodeFromPointer` resolves a function pointer to actual code, bypassing import thunks.
`DetourCopyInstruction` copies a single instruction, handling relocations as needed.

### Configuration Options

```c
BOOL WINAPI DetourSetIgnoreTooSmall(_In_ BOOL fIgnore);
BOOL WINAPI DetourSetRetainRegions(_In_ BOOL fRetain);
PVOID WINAPI DetourSetSystemRegionLowerBound(_In_ PVOID pSystemRegionLowerBound);
PVOID WINAPI DetourSetSystemRegionUpperBound(_In_ PVOID pSystemRegionUpperBound);
```

These functions configure how Detours handles various edge cases during function hooking.

Sources: [src/detours.h:587-603](), [src/detours.cpp:1631-1665]()

## Module Management

These functions help work with loaded modules in the process.

```c
HMODULE WINAPI DetourGetContainingModule(_In_ PVOID pvAddr);
HMODULE WINAPI DetourEnumerateModules(_In_opt_ HMODULE hModuleLast);
PVOID WINAPI DetourGetEntryPoint(_In_opt_ HMODULE hModule);
ULONG WINAPI DetourGetModuleSize(_In_opt_ HMODULE hModule);
BOOL WINAPI DetourEnumerateExports(_In_ HMODULE hModule,
                                   _In_opt_ PVOID pContext,
                                   _In_ PF_DETOUR_ENUMERATE_EXPORT_CALLBACK pfExport);
BOOL WINAPI DetourEnumerateImports(_In_opt_ HMODULE hModule,
                                   _In_opt_ PVOID pContext,
                                   _In_opt_ PF_DETOUR_IMPORT_FILE_CALLBACK pfImportFile,
                                   _In_opt_ PF_DETOUR_IMPORT_FUNC_CALLBACK pfImportFunc);
```

Sources: [src/detours.h:607-622](), [tests/test_module_api.cpp:128-478]()

## Module Management Relationships

```mermaid
graph TD
    subgraph "Module Enumeration Functions"
        EnumMods["DetourEnumerateModules()"]
        GetContaining["DetourGetContainingModule()"]
        GetEntry["DetourGetEntryPoint()"]
        GetSize["DetourGetModuleSize()"]
    end
    
    subgraph "Import/Export Enumeration"
        EnumExports["DetourEnumerateExports()"]
        EnumImports["DetourEnumerateImports()"]
        EnumImportsEx["DetourEnumerateImportsEx()"]
    end
    
    subgraph "Common Module Tasks"
        Find["Finding a module containing an address"]
        Enumerate["Enumerating all loaded modules"]
        Inspect["Inspecting module properties"]
        AnalyzeExports["Analyzing module exports"]
        AnalyzeImports["Analyzing module imports"]
    end
    
    Find --> GetContaining
    Enumerate --> EnumMods
    Inspect --> GetEntry
    Inspect --> GetSize
    AnalyzeExports --> EnumExports
    AnalyzeImports --> EnumImports
    AnalyzeImports --> EnumImportsEx
```

Sources: [src/detours.h:607-622](), [tests/test_module_api.cpp:128-478]()

## Binary Payload Functions

Detours provides a mechanism to store and retrieve binary payloads in modules:

```c
PVOID WINAPI DetourFindPayload(_In_opt_ HMODULE hModule,
                               _In_ REFGUID rguid,
                               _Out_opt_ DWORD *pcbData);

PVOID WINAPI DetourFindPayloadEx(_In_ REFGUID rguid,
                                _Out_opt_ DWORD *pcbData);

DWORD WINAPI DetourGetSizeOfPayloads(_In_opt_ HMODULE hModule);
```

These functions allow you to embed and retrieve arbitrary data within modules using GUIDs as identifiers.

Sources: [src/detours.h:624-639](), [tests/test_module_api.cpp:651-816]()

## Process Creation and DLL Injection

Detours provides powerful capabilities for creating processes with DLLs injected or injecting DLLs into existing processes:

```c
BOOL WINAPI DetourCreateProcessWithDll(...);  // Create process with single DLL
BOOL WINAPI DetourCreateProcessWithDlls(...); // Create process with multiple DLLs
BOOL WINAPI DetourProcessViaHelper(...);      // Inject DLL via helper process
BOOL WINAPI DetourUpdateProcessWithDll(...);  // Inject DLLs into running process
```

Sources: [src/detours.h:677-845]()

## Process and DLL Operations Flow

```mermaid
flowchart TD
    subgraph "Process Creation"
        A1["DetourCreateProcessWithDll\nCreate process with a single DLL"] --> A2["Process starts with DLL loaded"]
        B1["DetourCreateProcessWithDlls\nCreate process with multiple DLLs"] --> B2["Process starts with multiple DLLs loaded"]
    end
    
    subgraph "DLL Injection"
        C1["DetourProcessViaHelper\nInject DLL using helper process"] --> C2["Target process loads DLL"]
        D1["DetourUpdateProcessWithDll\nInject DLLs into running process"] --> D2["Running process loads DLLs"]
    end
    
    subgraph "Payload Management"
        E1["DetourCopyPayloadToProcess\nCopy data to a process"] --> E2["Payload available in target process"]
        F1["DetourFindRemotePayload\nFind payload in another process"] --> F2["Access payload data from target"]
    end
```

Sources: [src/detours.h:677-861]()

## Persistent Binary Manipulation

These functions allow for manipulation of on-disk binary files:

```c
PDETOUR_BINARY WINAPI DetourBinaryOpen(_In_ HANDLE hFile);
PVOID WINAPI DetourBinaryEnumeratePayloads(_In_ PDETOUR_BINARY pBinary, ...);
PVOID WINAPI DetourBinaryFindPayload(_In_ PDETOUR_BINARY pBinary, ...);
PVOID WINAPI DetourBinarySetPayload(_In_ PDETOUR_BINARY pBinary, ...);
BOOL WINAPI DetourBinaryDeletePayload(_In_ PDETOUR_BINARY pBinary, _In_ REFGUID rguid);
BOOL WINAPI DetourBinaryPurgePayloads(_In_ PDETOUR_BINARY pBinary);
BOOL WINAPI DetourBinaryEditImports(_In_ PDETOUR_BINARY pBinary, ...);
BOOL WINAPI DetourBinaryWrite(_In_ PDETOUR_BINARY pBinary, _In_ HANDLE hFile);
BOOL WINAPI DetourBinaryClose(_In_ PDETOUR_BINARY pBinary);
```

These functions allow you to modify binaries on disk, including:
- Adding or removing payload data
- Editing import tables to redirect functions
- Writing modified binaries back to disk

Sources: [src/detours.h:642-674]()

## Cross-Platform Support

Detours supports multiple processor architectures with architecture-specific implementation details:

```c
// Architecture detection macros
#if defined(_X86_)
#define DETOURS_X86
#elif defined(_AMD64_) || defined(_ARM64EC_)
#define DETOURS_X64
#elif defined(_IA64_)
#define DETOURS_IA64
#elif defined(_ARM_)
#define DETOURS_ARM
#elif defined(_ARM64_)
#define DETOURS_ARM64
#endif
```

Each architecture has specific trampoline structures and code generation routines optimized for the target platform.

Sources: [src/detours.h:77-110](), [src/detours.cpp:110-1249]()

## C++ Type-Safe Overloads

For C++ users, Detours provides type-safe template overloads for function interception:

```cpp
template<typename T>
LONG DetourAttach(_Inout_ T *ppPointer, _In_ T pDetour) noexcept;

template<typename T>
LONG DetourAttachEx(_Inout_ T *ppPointer,
                    _In_ T pDetour,
                    _Out_opt_ PDETOUR_TRAMPOLINE *ppRealTrampoline,
                    _Out_opt_ T *ppRealTarget,
                    _Out_opt_ T *ppRealDetour) noexcept;

template<typename T>
LONG DetourDetach(_Inout_ T *ppPointer, _In_ T pDetour) noexcept;
```

These templates ensure proper type checking when detouring typed function pointers.

Sources: [src/detours.h:872-922]()

## Error Handling

Most Detours functions return either a Windows error code (`LONG`) or a boolean success indicator. When an error occurs, detailed information can be obtained through:

- Return values indicating specific errors
- `GetLastError()` for additional system error details
- Using `DetourTransactionCommitEx()` to identify which specific operation caused a transaction to fail

Sources: [src/detours.h:563-567](), [src/detours.cpp:1760-1775]()

## Additional Resources

For comprehensive examples of how to use the Detours API, refer to the sample applications included in the repository:

- `samples/traceapi` - Demonstrates API call tracing
- `samples/tracebld` - Shows how to instrument application builds
- `samples/tracemem` - Illustrates memory allocation tracking
- `samples/tracereg` - Demonstrates registry access monitoring
- `samples/tracetcp` - Shows network communication tracing

---

# Page: Function Interception Mechanism

# Function Interception Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/disas/disas.cpp](samples/disas/disas.cpp)
- [src/detours.cpp](src/detours.cpp)
- [src/disasm.cpp](src/disasm.cpp)

</details>



The Function Interception Mechanism is the core component of the Microsoft Detours library that enables runtime function hooking. This document explains how Detours modifies target functions in memory to redirect execution to detour functions while preserving the ability to call the original functionality. For information about the transaction system that ensures atomic application of detours, see [Transaction System](#2.3).

## Overview of Function Interception

At its core, Detours works by rewriting the binary code of target functions in memory. When a function is detoured, Detours saves the initial instructions of the target function to a "trampoline" and then overwrites the beginning of the target function with a jump to the detour function. This allows the detour function to execute before, after, or even instead of the original function logic.

```mermaid
flowchart TB
    subgraph "Before Detouring"
        A1["Application Code"] --> B1["Function Call"]
        B1 --> C1["Original Function"]
    end
    
    subgraph "After Detouring"
        A2["Application Code"] --> B2["Function Call"]
        B2 --> D2["JMP Instruction"]
        D2 --> E2["Detour Function"]
        E2 --> F2["Custom Logic"]
        F2 --> G2{"Call Original?"}
        G2 -->|"Yes"| H2["JMP to Trampoline"]
        H2 --> I2["Saved Function Prologue"]
        I2 --> J2["JMP to Original Body"]
        J2 --> K2["Original Function Body"]
        K2 --> L2["Return to Detour"]
        G2 -->|"No"| L2
        L2 --> M2["Return to Application"]
    end
```

Sources: [src/detours.cpp:114-125](), [src/detours.cpp:343-358]()

## Key Components

### Trampoline Structure

The trampoline is a critical structure that facilitates function interception. It stores:

1. A copy of the original function's first few instructions (that were overwritten by the jump)
2. A jump to the remainder of the original function (after the overwritten part)
3. Metadata about the interception

The trampoline structure varies by architecture to accommodate different instruction sets:

```mermaid
classDiagram
    class _DETOUR_TRAMPOLINE {
        <<Architecture-specific>>
        +BYTE rbCode[]
        +BYTE cbCode
        +BYTE rbRestore[]
        +BYTE cbRestore
        +_DETOUR_ALIGN rAlign[]
        +PBYTE pbRemain
        +PBYTE pbDetour
    }
    
    class X86_Trampoline {
        +BYTE rbCode[30]
        +BYTE rbRestore[22]
    }
    
    class X64_Trampoline {
        +BYTE rbCode[30]
        +BYTE rbRestore[30]
        +BYTE rbCodeIn[8]
    }
    
    class ARM_Trampoline {
        +BYTE rbCode[62]
        +BYTE rbRestore[22]
    }
    
    class ARM64_Trampoline {
        +BYTE rbCode[128]
        +BYTE rbRestore[24]
    }
    
    _DETOUR_TRAMPOLINE <|-- X86_Trampoline
    _DETOUR_TRAMPOLINE <|-- X64_Trampoline
    _DETOUR_TRAMPOLINE <|-- ARM_Trampoline
    _DETOUR_TRAMPOLINE <|-- ARM64_Trampoline
```

Sources: [src/detours.cpp:114-125](), [src/detours.cpp:343-358](), [src/detours.cpp:762-774](), [src/detours.cpp:920-955]()

### Trampoline Memory Management

Detours manages trampolines in memory regions called "DETOUR_REGION". These regions are allocated within a specific range from the target function to ensure that jumps (which may have limited range) can reach their destinations.

```mermaid
flowchart TD
    subgraph "Memory Management"
        A["detour_alloc_trampoline"] --> B["Find Bounds"]
        B --> C{"Region Available?"}
        C -->|"Yes"| D["Use Existing Region"]
        C -->|"No"| E["Allocate New Region"]
        E --> F["detour_alloc_region_from_lo/hi"]
        F --> G["VirtualAlloc"]
        D --> H["Return Trampoline"]
        G --> H
    end
```

Each region contains multiple trampolines, and regions are managed in a linked list:

```
struct DETOUR_REGION {
    ULONG              dwSignature;
    DETOUR_REGION*     pNext;
    DETOUR_TRAMPOLINE* pFree;
};
```

Sources: [src/detours.cpp:1251-1264](), [src/detours.cpp:1478-1547]()

## Function Interception Process

The function interception process consists of the following key steps:

### 1. Target Analysis 

Before modifying a function, Detours analyzes its instructions to determine:
- How many bytes need to be copied to the trampoline
- If any instructions need special handling (e.g., relocating relative jumps)
- Whether interception is possible for the given function

This is done through the disassembly engine which can decode instructions for various architectures.

Sources: [src/disasm.cpp:89-145](), [src/detours.cpp:249-276](), [src/detours.cpp:492-519]()

### 2. Trampoline Creation

```mermaid
flowchart TD
    A["DetourAttach"] --> B["Create Trampoline"]
    B --> C["Allocate Memory Region"]
    C --> D["Copy Target Function Prologue"]
    D --> E["Adjust Relative Instructions"]
    E --> F["Add Jump to Remainder"]
    
    subgraph "Trampoline Structure"
        G["Original Instructions"] 
        H["Jump to Original+N"] 
        I["Metadata"]
    end
    
    F --> G
```

Sources: [src/detours.cpp:1478-1547](), [src/detours.cpp:2064-2176]()

### 3. Target Function Modification

```mermaid
flowchart TD
    A["DetourTransactionCommit"] --> B["Prepare Target Memory"]
    B --> C["Make Target Writable"]
    C --> D["Replace Prologue with JMP"]
    D --> E["Restore Memory Protection"]
    
    subgraph "Target Function After"
        F["JMP to Detour Function"]
        G["Original Code (now unreachable)"]
    end
    
    D --> F
```

Sources: [src/detours.cpp:1760-2063]()

### 4. Control Flow During Execution

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Target as "Target Function (Modified)"
    participant Detour as "Detour Function"
    participant Tramp as "Trampoline"
    participant OrigR as "Original Function Remainder"
    
    App->>Target: Call Target Function
    Target->>Detour: Jump to Detour
    Detour->>Detour: Execute Custom Logic
    
    alt Call Original Function
        Detour->>Tramp: Call Trampoline
        Tramp->>Tramp: Execute Original Prologue
        Tramp->>OrigR: Jump to Remainder
        OrigR->>Tramp: Return to Trampoline
        Tramp->>Detour: Return to Detour
    end
    
    Detour->>App: Return to Application
```

Sources: [src/detours.cpp:1760-2063](), [src/detours.cpp:114-125](), [src/detours.cpp:343-358]()

## Architecture-Specific Implementation Details

Detours supports multiple CPU architectures with architecture-specific code for:

1. Instruction copying and relocation
2. Jump generation
3. Trampoline structure

### Jump Implementation

The method for generating jumps to the detour function varies by architecture:

| Architecture | Jump Method | Size | Implementation |
|--------------|------------|------|----------------|
| x86 | `jmp` with relative offset | 5 bytes | `detour_gen_jmp_immediate` |
| x64 | `jmp` with relative offset | 5 bytes | `detour_gen_jmp_immediate` |
| ARM | `LDR PC,[PC+n]` | 8 bytes | `detour_gen_jmp_immediate` |
| ARM64 | `adrp/ldr/br` sequence | 12 bytes | `detour_gen_jmp_indirect` |

Sources: [src/detours.cpp:133-139](), [src/detours.cpp:365-371](), [src/detours.cpp:803-826](), [src/detours.cpp:1012-1045]()

### Instruction Copying and Relocation

When copying instructions to the trampoline, Detours must handle instructions that contain relative offsets, such as relative jumps or calls. The `DetourCopyInstruction` function is responsible for:

1. Copying instructions from the target function to the trampoline
2. Adjusting any relative offsets to account for the new location
3. Identifying any branch targets for further analysis

```mermaid
flowchart TD
    A["DetourCopyInstruction"] --> B["CDetourDis::CopyInstruction"]
    B --> C["Determine Instruction Size"]
    C --> D["Copy the Instruction"]
    D --> E{"Relative Reference?"}
    E -->|"Yes"| F["Adjust Target Address"]
    E -->|"No"| G["Simply Copy Bytes"]
    F --> H["Return Next Instruction"]
    G --> H
```

Sources: [src/disasm.cpp:312-322](), [src/disasm.cpp:342-358](), [src/disasm.cpp:361-438]()

## Edge Cases and Special Handling

### Skip Jmp Pattern

Detours includes mechanisms to "skip" over certain patterns in code that might interfere with proper detouring:

1. Import table jumps - jumps that go through an import address table
2. Short-to-long jumps - a short jump that immediately jumps to a longer jump
3. OS patches - system-applied patches that have a specific pattern

```mermaid
flowchart TD
    A["detour_skip_jmp"] --> B{"Import Jump?"}
    B -->|"Yes"| C["Follow Import Jump"]
    B -->|"No"| D{"Patch Jump?"}
    D -->|"Yes"| E["Skip Patch Jump"]
    D -->|"No"| F["Return Original Code"]
    C --> F
    E --> G{"OS Patch?"}
    G -->|"Yes"| H["Reset to Long Jump"]
    G -->|"No"| F
    H --> F
```

This skipping helps ensure that Detours places its modifications at the actual function entry point rather than at a redirection.

Sources: [src/detours.cpp:157-221](), [src/detours.cpp:390-452]()

### Memory Protection

To modify code in memory, Detours must handle memory protection:

1. During transaction preparation, it makes trampoline regions writable
2. When attaching a detour, it makes the target function writable
3. After committing, it restores original memory protection settings

```mermaid
flowchart TD
    A["DetourTransactionBegin"] --> B["detour_writable_trampoline_regions"]
    C["DetourTransactionCommit"] --> D["For each operation"]
    D --> E["Make target writable"]
    E --> F["Modify code"]
    F --> G["Restore protection"]
    G --> H["detour_runnable_trampoline_regions"]
```

Sources: [src/detours.cpp:1268-1290](), [src/detours.cpp:1667-1689](), [src/detours.cpp:1760-2176]()

## Conclusion

The Function Interception Mechanism is the core of the Detours library, providing a robust, architecture-specific system for redirecting function calls at runtime. By carefully managing memory, analyzing instructions, and creating trampolines, Detours enables powerful hooking capabilities while preserving the ability to execute original function code.

The mechanism is implemented with careful attention to:
- Cross-architecture support
- Memory safety
- Atomic modifications (via the transaction system)
- Performance impact minimization
- Handling edge cases in real-world code

For more information on how to use these internal mechanisms through the public API, refer to [Detours API Reference](#2.1).

---

# Page: Transaction System

# Transaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



The Detours Transaction System provides an atomic way to apply multiple function interception operations as a single unit. This ensures that a series of detours either all succeed or all fail together, preventing inconsistent states that could crash applications. Transactions are the core mechanism used to safely intercept and modify functions in the Detours library.

For information about the function interception mechanism itself, see [Function Interception Mechanism](#2.2).

## Overview

The Transaction System implements an ACID-like model (Atomicity, Consistency, Isolation, Durability) for function hooking operations. It allows grouping multiple `DetourAttach()` and `DetourDetach()` operations into a single transaction that is either fully applied or fully rolled back.

```mermaid
flowchart TD
    subgraph "Transaction Lifecycle"
        Begin["DetourTransactionBegin()"]
        Update["DetourUpdateThread()"]
        Attach["DetourAttach() / DetourDetach()"]
        Commit["DetourTransactionCommit()"]
        Abort["DetourTransactionAbort()"]
        
        Begin --> Update
        Update --> Attach
        Attach --> |Repeat for multiple functions| Attach
        Attach --> Commit
        Commit --> |Success| End["Transaction Complete"]
        Commit --> |Failure| Abort
        Abort --> End
    end
```

Sources: [src/detours.cpp:1637-1775](), [src/detours.h:563-566]()

## Transaction Components

The Detours Transaction System consists of several internal structures and global state variables that track pending operations:

```mermaid
classDiagram
    class DetourOperation {
        DetourOperation* pNext
        BOOL fIsRemove
        PBYTE* ppbPointer
        PBYTE pbTarget
        PDETOUR_TRAMPOLINE pTrampoline
        ULONG dwPerm
    }
    
    class DetourThread {
        DetourThread* pNext
        HANDLE hThread
    }
    
    class TransactionState {
        LONG s_nPendingThreadId
        LONG s_nPendingError
        PVOID* s_ppPendingError
        DetourThread* s_pPendingThreads
        DetourOperation* s_pPendingOperations
    }
    
    TransactionState "1" -- "*" DetourOperation: contains
    TransactionState "1" -- "*" DetourThread: manages
```

Sources: [src/detours.cpp:1602-1628]()

### Key Transaction Structures

1. **DetourOperation**: Represents a single detour operation (attach or detach)
   - `fIsRemove`: Flag indicating whether this is an attach or detach operation
   - `ppbPointer`: Pointer to the function pointer being detoured
   - `pbTarget`: Target function code address
   - `pTrampoline`: Trampoline structure for this detour

2. **DetourThread**: Tracks threads that need to be suspended during the transaction
   - `hThread`: Handle to the thread
   - `pNext`: Linked list pointer to the next thread

3. **Global State Variables**:
   - `s_nPendingThreadId`: Thread ID that owns the current transaction
   - `s_nPendingError`: Error code if any operation fails
   - `s_ppPendingError`: Pointer to the failing operation
   - `s_pPendingThreads`: List of threads that are suspended during the transaction
   - `s_pPendingOperations`: List of operations to be performed

Sources: [src/detours.cpp:1604-1627]()

## Transaction API

The Transaction API consists of the following public functions:

| Function | Description |
|----------|-------------|
| `DetourTransactionBegin()` | Starts a new detour transaction |
| `DetourUpdateThread(hThread)` | Ensures a thread is suspended during the transaction |
| `DetourAttach(ppPointer, pDetour)` | Adds a detour operation to the transaction |
| `DetourDetach(ppPointer, pDetour)` | Adds a detour removal operation to the transaction |
| `DetourTransactionCommit()` | Attempts to commit all pending operations |
| `DetourTransactionCommitEx(pppFailedPointer)` | Commits with additional error information |
| `DetourTransactionAbort()` | Rolls back all pending operations |

Sources: [src/detours.h:563-580]()

### Transaction Begin

The `DetourTransactionBegin()` function starts a new transaction and initializes the internal state:

```mermaid
flowchart TD
    A["DetourTransactionBegin()"] --> B{"Is another\ntransaction\nactive?"}
    B -->|Yes| C["Return ERROR_INVALID_OPERATION"]
    B -->|No| D["Set s_nPendingThreadId\nto current thread ID"]
    D --> E["Initialize transaction\ndata structures"]
    E --> F["Make trampoline\npages writable"]
    F --> G["Return s_nPendingError"]
```

Key points about transaction initiation:
- Only one transaction can be active at a time
- The thread that begins a transaction must also commit or abort it
- The function makes trampoline memory pages writable in preparation for modifications

Sources: [src/detours.cpp:1667-1689]()

### Thread Management

The `DetourUpdateThread()` function suspends a thread during the transaction to ensure it doesn't execute partially modified code:

```mermaid
flowchart TD
    A["DetourUpdateThread(hThread)"] --> B{"Is transaction\nactive?"}
    B -->|No| C["Return ERROR_INVALID_OPERATION"]
    B -->|Yes| D["Suspend thread"]
    D --> E["Add thread to\ns_pPendingThreads list"]
    E --> F["Return NO_ERROR"]
```

This function ensures that no thread will execute code that is being modified during the transaction.

Sources: [src/detours.h:568]()

### Adding Detour Operations

The `DetourAttach()` and `DetourDetach()` functions add operations to the pending list:

```mermaid
flowchart TD
    A["DetourAttach(ppPointer, pDetour)"] --> B{"Is transaction\nactive?"}
    B -->|No| C["Return ERROR_INVALID_OPERATION"]
    B -->|Yes| D["Create new DetourOperation"]
    D --> E["Set fIsRemove = FALSE"]
    E --> F["Add to s_pPendingOperations"]
    F --> G["Return NO_ERROR"]

    H["DetourDetach(ppPointer, pDetour)"] --> I{"Is transaction\nactive?"}
    I -->|No| J["Return ERROR_INVALID_OPERATION"]
    I -->|Yes| K["Create new DetourOperation"]
    K --> L["Set fIsRemove = TRUE"]
    L --> M["Add to s_pPendingOperations"]
    M --> N["Return NO_ERROR"]
```

These functions queue up the operations to be performed when the transaction is committed.

Sources: [src/detours.h:570-580]()

### Transaction Commit

The `DetourTransactionCommit()` and `DetourTransactionCommitEx()` functions apply all pending operations:

```mermaid
flowchart TD
    A["DetourTransactionCommit()"] --> B["Call DetourTransactionCommitEx(NULL)"]
    
    C["DetourTransactionCommitEx(pppFailedPointer)"] --> D{"Is transaction\nowned by current\nthread?"}
    D -->|No| E["Return ERROR_INVALID_OPERATION"]
    D -->|Yes| F{"Any pending\nerrors?"}
    F -->|Yes| G["Call DetourTransactionAbort()"]
    G --> H["Return s_nPendingError"]
    F -->|No| I["Process each operation\nin s_pPendingOperations"]
    I --> J["Make trampolines\nnon-writable"]
    J --> K["Resume all threads\nin s_pPendingThreads"]
    K --> L["Clear transaction state"]
    L --> M["Return NO_ERROR"]
```

The commit process:
1. Verifies the transaction is valid
2. Applies each pending operation (creating or removing detours)
3. Makes trampolines executable but not writable
4. Resumes all suspended threads
5. Clears the transaction state

Sources: [src/detours.cpp:1735-2211]()

### Transaction Abort

The `DetourTransactionAbort()` function rolls back all pending operations:

```mermaid
flowchart TD
    A["DetourTransactionAbort()"] --> B{"Is transaction\nowned by current\nthread?"}
    B -->|No| C["Return ERROR_INVALID_OPERATION"]
    B -->|Yes| D["Restore page\npermissions"]
    D --> E["Free trampolines\nfor non-remove operations"]
    E --> F["Make trampolines\nnon-writable"]
    F --> G["Resume all threads\nin s_pPendingThreads"]
    G --> H["Clear transaction state"]
    H --> I["Return NO_ERROR"]
```

The abort process:
1. Restores original page permissions
2. Frees any trampolines allocated for operations that aren't removing detours
3. Makes trampolines executable but not writable
4. Resumes all suspended threads
5. Clears the transaction state

Sources: [src/detours.cpp:1690-1733]()

## Transaction Atomicity Implementation

The Transaction System ensures atomicity by:

1. Suspending all threads that might be executing modified code
2. Grouping all operations into a single transaction
3. Verifying all operations can succeed before applying any
4. Rolling back on any failure
5. Using a single thread to manage the entire transaction

This approach prevents scenarios where a partially applied set of detours could cause application crashes or unpredictable behavior.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant API as "Detours API"
    participant Trans as "Transaction System"
    participant Mem as "Memory Management"
    participant Threads as "Thread Management"
    
    App->>API: DetourTransactionBegin()
    API->>Trans: Initialize transaction
    Trans->>Mem: Make trampolines writable
    App->>API: DetourUpdateThread(thread1)
    API->>Threads: Suspend thread1
    App->>API: DetourAttach(&func1, detour1)
    API->>Trans: Add Operation1
    App->>API: DetourAttach(&func2, detour2)
    API->>Trans: Add Operation2
    App->>API: DetourTransactionCommit()
    Trans->>Trans: Verify all operations
    Trans->>Mem: Apply Operation1
    Trans->>Mem: Apply Operation2
    Trans->>Mem: Make trampolines non-writable
    Trans->>Threads: Resume thread1
    Trans->>API: Return success
    API->>App: Transaction complete
```

Sources: [src/detours.cpp:1690-2211]()

## Best Practices for Using Transactions

1. **Always complete transactions**
   - Every `DetourTransactionBegin()` must be paired with either `DetourTransactionCommit()` or `DetourTransactionAbort()`
   - Failing to complete a transaction will leave threads suspended

2. **Thread ownership**
   - The thread that begins a transaction must be the same thread that commits or aborts it

3. **Suspending the right threads**
   - Call `DetourUpdateThread()` for any thread that might be executing code being modified
   - For system-wide changes, you might need to suspend all threads except the current one

4. **Error handling**
   - Use `DetourTransactionCommitEx()` to get information about which operation failed
   - Be prepared to handle transaction failures appropriately

5. **Performance considerations**
   - Transactions suspend threads, which impacts application performance
   - Group related detours into a single transaction to minimize the performance impact

Sources: [src/detours.cpp:1637-2211](), [src/detours.h:563-580]()

## Example Usage

The following pseudocode demonstrates how to properly use the Transaction System:

```c
// Begin a transaction
LONG error = DetourTransactionBegin();
if (error != NO_ERROR) {
    // Handle error
    return error;
}

// Update threads
error = DetourUpdateThread(GetCurrentThread());
if (error != NO_ERROR) {
    DetourTransactionAbort();
    return error;
}

// Add operations to the transaction
error = DetourAttach(&(PVOID&)TargetFunction, MyHookFunction);
if (error != NO_ERROR) {
    DetourTransactionAbort();
    return error;
}

error = DetourAttach(&(PVOID&)AnotherFunction, MyOtherHook);
if (error != NO_ERROR) {
    DetourTransactionAbort();
    return error;
}

// Commit the transaction
error = DetourTransactionCommit();
if (error != NO_ERROR) {
    // Transaction was automatically aborted
    return error;
}

// Transaction succeeded, both hooks are now active
```

Sources: [src/detours.h:563-580](), [src/detours.cpp:1637-2211]()

## Conclusion

The Detours Transaction System provides a robust mechanism for ensuring that function interception operations are applied atomically. It protects application stability by preventing partial application of detours and by managing thread execution during the hooking process. Understanding the transaction model is essential for safely applying detours in complex applications.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/creatwth.cpp](src/creatwth.cpp)
- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [src/modules.cpp](src/modules.cpp)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This page provides an overview of the primary subsystems that make up the Microsoft Detours library. These core components work together to enable the interception and instrumentation of API calls on Windows systems.

*For detailed API reference, see [Core API](#2). For information about specific function interception mechanisms, see [Function Interception Mechanism](#2.2).*

## Overview of Core Components

Microsoft Detours consists of several key subsystems that collectively enable function interception:

1. **Transaction System**: Ensures atomic application of multiple hooks through a transaction API
2. **Trampoline Mechanism**: Preserves original function behavior while enabling redirection
3. **Instruction Disassembly Engine**: Analyzes and modifies machine code with architecture-specific implementations
4. **Module Management**: Enumerates and interrogates loaded modules
5. **Import Table Manipulation**: Modifies DLL import tables to redirect function calls
6. **Process Creation and DLL Injection**: Enables cross-process function interception

## Component Relationship Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Trans["Transaction System"]
        Tramp["Trampoline Mechanism"]
        Disasm["Instruction Disassembly Engine"]
        Module["Module Management"]
        Import["Import Table Manipulation"]
        Process["Process Creation & DLL Injection"]
    end
    
    Trans --> Disasm
    Trans --> Tramp
    Trans --> Module
    Process --> Import
    Tramp --> Disasm
    
    subgraph "API Layer"
        TransAPI["Transaction API<br>DetourTransactionBegin/Commit"]
        AttachAPI["Attach/Detach API<br>DetourAttach/Detach"]
        ProcAPI["Process API<br>DetourCreateProcessWithDll"]
        ModAPI["Module API<br>DetourEnumerateModules"]
    end
    
    TransAPI --> Trans
    AttachAPI --> Trans
    ProcAPI --> Process
    ModAPI --> Module
    
    subgraph "Application"
        App["Application Code"]
    end
    
    App --> TransAPI
    App --> AttachAPI
    App --> ProcAPI
    App --> ModAPI
```

Sources: [src/detours.cpp](), [src/detours.h]()

## Transaction System

The Transaction System ensures atomic application of multiple function hooks, preventing issues with partially applied detours. It consists of functions for beginning transactions, updating threads, attaching/detaching functions, and committing changes.

Key functions:
- `DetourTransactionBegin()`: Starts a hooking transaction
- `DetourUpdateThread()`: Adds a thread to the transaction
- `DetourAttach()`/`DetourDetach()`: Adds/removes function hooks
- `DetourTransactionCommit()`: Applies all changes atomically

This ensures that all hooks are applied at once, keeping the target program in a consistent state.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trans as "Transaction System"
    participant Target as "Target Functions"
    
    App->>Trans: DetourTransactionBegin()
    App->>Trans: DetourUpdateThread(thread1)
    App->>Trans: DetourUpdateThread(thread2)
    App->>Trans: DetourAttach(&func1, detour1)
    App->>Trans: DetourAttach(&func2, detour2)
    App->>Trans: DetourTransactionCommit()
    
    Trans->>Target: Apply all hooks atomically
    Target-->>Trans: Hooks applied
    Trans-->>App: Return success/failure
```

Sources: [src/detours.h:562-584](), [src/detours.cpp]()

## Trampoline Mechanism

The trampoline mechanism is central to Detours' function interception capability. The `_DETOUR_TRAMPOLINE` structure preserves the original function behavior while enabling redirection to the detour function.

Key components of the trampoline:
- Space for relocated target code (`rbCode`)
- Original target code backup (`rbRestore`)
- Information about code size and alignment
- Pointers to the remaining code (`pbRemain`) and detour function (`pbDetour`)

```mermaid
graph TD
    subgraph "Trampoline Structure (_DETOUR_TRAMPOLINE)"
        rbCode["rbCode - Relocated target code"]
        cbCode["cbCode - Size of moved code"]
        rbRestore["rbRestore - Original code backup"]
        cbRestore["cbRestore - Size of original code"]
        rAlign["rAlign - Instruction alignment"]
        pbRemain["pbRemain - Pointer to remainder of target"]
        pbDetour["pbDetour - Pointer to detour function"]
    end
    
    subgraph "Execution Flow"
        Target["Target Function"]
        Jump["JMP instruction to Detour"]
        Detour["Detour Function"]
        Original["Call to Original Behavior"]
        Trampoline["Trampoline"]
    end
    
    Target --> Jump
    Jump --> Detour
    Detour --> Original
    Original --> Trampoline
    Trampoline --> pbRemain
```

The trampoline structure varies by architecture and is implemented differently for x86, x64, ARM, ARM64, and IA64.

Sources: [src/detours.cpp:114-127]() for x86, [src/detours.cpp:343-357]() for x64, [src/detours.cpp:762-774]() for ARM, [src/detours.cpp:920-955]() for ARM64, [src/detours.cpp:586-659]() for IA64

## Instruction Disassembly Engine

The Instruction Disassembly Engine analyzes and modifies machine code to safely intercept functions. It has architecture-specific implementations for each supported processor architecture.

Key functions:
- `DetourCopyInstruction()`: Copies and relocates a single instruction
- `detour_skip_jmp()`: Skips over jump instructions to find the actual code
- `detour_find_jmp_bounds()`: Determines viable regions for trampolines
- `detour_does_code_end_function()`: Checks if an instruction ends a function
- `detour_gen_jmp_immediate()`/`detour_gen_jmp_indirect()`: Generates jump instructions

```mermaid
graph TD
    subgraph "Disassembly Engine"
        CopyInst["DetourCopyInstruction"]
        SkipJmp["detour_skip_jmp"]
        FindBounds["detour_find_jmp_bounds"]
        EndFunc["detour_does_code_end_function"]
        GenJmp["detour_gen_jmp_immediate/indirect"]
    end
    
    subgraph "Architecture-Specific Implementations"
        X86["X86 (detours.cpp)"]
        X64["X64 (detours.cpp)"]
        ARM["ARM (detours.cpp)"]
        ARM64["ARM64 (detours.cpp)"]
        IA64["IA64 (detours.cpp)"]
    end
    
    CopyInst --> X86
    CopyInst --> X64
    CopyInst --> ARM
    CopyInst --> ARM64
    CopyInst --> IA64
    
    SkipJmp --> X86
    SkipJmp --> X64
    SkipJmp --> ARM
    SkipJmp --> ARM64
    SkipJmp --> IA64
```

Sources: [src/detours.cpp:110-335]() for x86, [src/detours.cpp:339-578]() for x64, [src/detours.cpp:582-755]() for IA64, [src/detours.cpp:759-913]() for ARM, [src/detours.cpp:918-1076]() for ARM64

## Module Management

The Module Management subsystem handles the enumeration, inspection, and manipulation of loaded modules. It provides functionality for finding modules, locating functions, and managing data payloads.

Key functions:
- `DetourEnumerateModules()`: Finds loaded modules in the process
- `DetourGetContainingModule()`: Determines which module contains a given address
- `DetourGetEntryPoint()`: Retrieves a module's entry point
- `DetourGetModuleSize()`: Gets the size of a loaded module
- `DetourFindFunction()`: Locates a function by name in a module
- `DetourFindPayload()`/`DetourFindPayloadEx()`: Finds data stored in a module's ".detour" section

```mermaid
graph TD
    subgraph "Module Management Functions"
        EnumMod["DetourEnumerateModules"]
        GetCont["DetourGetContainingModule"]
        GetEntry["DetourGetEntryPoint"]
        GetSize["DetourGetModuleSize"]
        FindFunc["DetourFindFunction"]
        FindPayload["DetourFindPayload"]
        FindPayloadEx["DetourFindPayloadEx"]
    end
    
    subgraph "Internal Structures"
        SectionHdr["DETOUR_SECTION_HEADER"]
        SectionRec["DETOUR_SECTION_RECORD"]
        ExeRestore["DETOUR_EXE_RESTORE"]
        CLRHeader["DETOUR_CLR_HEADER"]
    end
    
    EnumMod --> GetCont
    FindFunc --> EnumMod
    FindPayload --> SectionHdr
    SectionHdr --> SectionRec
    FindPayloadEx --> FindPayload
```

Sources: [src/modules.cpp:249-296](), [src/modules.cpp:297-368](), [src/modules.cpp:370-403](), [src/modules.cpp:405-450](), [src/modules.cpp:777-826]()

## Import Table Manipulation

The Import Table Manipulation subsystem modifies the import tables of executable modules to redirect imported functions. This enables interception of calls between modules without modifying the target function code.

Key operations:
- Locating import tables in PE headers
- Creating replacement import tables
- Updating import address tables (IAT)
- Handling both 32-bit and 64-bit modules

```mermaid
graph TD
    subgraph "Import Table Functions"
        UpdateProc["DetourUpdateProcessWithDll"]
        UpdateImports32["UpdateImports32"]
        UpdateImports64["UpdateImports64"]
        FindAlloc["FindAndAllocateNearBase"]
        RecordExe["RecordExeRestore"]
    end
    
    subgraph "PE Structures Manipulated"
        DosHdr["IMAGE_DOS_HEADER"]
        NtHdr["IMAGE_NT_HEADERS"]
        ImportDir["IMAGE_IMPORT_DESCRIPTOR"]
        ThunkData["IMAGE_THUNK_DATA"]
        IAT["Import Address Table"]
    end
    
    UpdateProc --> UpdateImports32
    UpdateProc --> UpdateImports64
    UpdateImports32 --> FindAlloc
    UpdateImports64 --> FindAlloc
    UpdateProc --> RecordExe
    
    UpdateImports32 --> DosHdr
    UpdateImports32 --> NtHdr
    UpdateImports32 --> ImportDir
    UpdateImports32 --> ThunkData
    UpdateImports32 --> IAT
```

Sources: [src/creatwth.cpp:270-346](), [src/creatwth.cpp:458-493](), [src/uimports.cpp]() (included from creatwth.cpp)

## Process Creation and DLL Injection

This subsystem enables the creation of new processes with DLLs already injected, or the injection of DLLs into existing processes. This facilitates function interception across process boundaries.

Key functions:
- `DetourCreateProcessWithDll()`: Creates a new process with DLLs injected
- `DetourUpdateProcessWithDll()`: Injects DLLs into an existing process
- `DetourCopyPayloadToProcess()`: Copies data to a target process
- `DetourFindRemotePayload()`: Locates data in a remote process

```mermaid
graph TD
    subgraph "Process & DLL Injection API"
        CreateProc["DetourCreateProcessWithDll"]
        UpdateProc["DetourUpdateProcessWithDll"]
        CopyPayload["DetourCopyPayloadToProcess"]
        FindRemotePayload["DetourFindRemotePayload"]
        ProcessViaHelper["DetourProcessViaHelper"]
    end
    
    subgraph "Internal Functions"
        LoadNtHeader["LoadNtHeaderFromProcess"]
        EnumMod["EnumerateModulesInProcess"]
        FindDetourSection["FindDetourSectionInRemoteModule"]
        FindPayloadInSection["FindPayloadInRemoteDetourSection"]
    end
    
    CreateProc --> UpdateProc
    UpdateProc --> EnumMod
    UpdateProc --> LoadNtHeader
    FindRemotePayload --> EnumMod
    FindRemotePayload --> FindDetourSection
    FindRemotePayload --> FindPayloadInSection
```

Sources: [src/creatwth.cpp:34-266](), [src/creatwth.cpp:675-895](), [src/creatwth.cpp:897-954](), [src/creatwth.cpp:956-1015]()

## Function Interception Process

The following diagram illustrates how these components work together during the function interception process:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trans as "Transaction System"
    participant Disasm as "Disassembly Engine"
    participant Tramp as "Trampoline"
    participant Target as "Target Function"
    participant Detour as "Detour Function"
    
    App->>Trans: DetourTransactionBegin()
    App->>Trans: DetourUpdateThread(threads...)
    App->>Trans: DetourAttach(&TargetPtr, DetourFunc)
    Trans->>Disasm: Analyze target function
    Note over Disasm: detour_skip_jmp, detour_find_jmp_bounds
    Disasm-->>Trans: Function analysis
    Trans->>Tramp: Create _DETOUR_TRAMPOLINE
    Tramp->>Target: Copy function prologue (rbCode)
    Trans->>Target: Replace prologue with jump to detour
    App->>Trans: DetourTransactionCommit()
    Trans->>App: Success/failure result
    
    Note over App,Detour: After interception
    App->>Target: Call original function
    Target->>Detour: Jump to detour function (pbDetour)
    Detour->>Tramp: Call original via trampoline
    Tramp->>Target: Execute original code (after prologue)
    Target-->>Tramp: Return to trampoline
    Tramp-->>Detour: Return to detour
    Detour-->>App: Return to application
```

Sources: [src/detours.cpp](), [src/detours.h]()

## Table of Core Components and Key Functions

| Component | Key Structures | Key Functions | Source Files |
|-----------|----------------|---------------|-------------|
| Transaction System | N/A | `DetourTransactionBegin`, `DetourTransactionCommit`, `DetourAttach`, `DetourDetach` | detours.cpp, detours.h |
| Trampoline Mechanism | `_DETOUR_TRAMPOLINE` | Architecture-specific jump generation functions | detours.cpp (varies by architecture) |
| Instruction Disassembly | N/A | `DetourCopyInstruction`, `detour_skip_jmp`, `detour_find_jmp_bounds` | detours.cpp |
| Module Management | `DETOUR_SECTION_HEADER`, `DETOUR_SECTION_RECORD` | `DetourEnumerateModules`, `DetourGetEntryPoint`, `DetourFindFunction` | modules.cpp |
| Import Table Manipulation | N/A | `UpdateImports32`, `UpdateImports64`, `FindAndAllocateNearBase` | creatwth.cpp, uimports.cpp |
| Process Creation & DLL Injection | `DETOUR_EXE_RESTORE` | `DetourCreateProcessWithDll`, `DetourUpdateProcessWithDll` | creatwth.cpp |

Sources: [src/detours.h](), [src/detours.cpp](), [src/modules.cpp](), [src/creatwth.cpp]()

## Additional Resources

For more detailed information about specific components, see:
- [Process Creation and DLL Injection](#3.1)
- [Module Management](#3.2)
- [Import Table Manipulation](#3.3)
- [Instruction Disassembly](#3.4)
- [PE Image Manipulation](#3.5)

---

# Page: Process Creation and DLL Injection

# Process Creation and DLL Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/creatwth.cpp](src/creatwth.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This section documents Detours' capabilities for launching new processes with DLLs automatically injected and for injecting DLLs into existing processes. These functionalities form a core part of Detours' cross-process instrumentation capabilities, enabling you to modify and monitor other processes on the system.

For information about function interception mechanisms within a process, see [Function Interception Mechanism](#2.2).

## Overview

Detours provides two primary mechanisms for cross-process instrumentation:

1. **Process Creation with DLL Injection**: Create a new process with one or more DLLs automatically injected
2. **DLL Injection into Existing Processes**: Inject one or more DLLs into a process that is already running

Both approaches modify the target process's import tables to load and execute your custom DLLs before the application code runs.

```mermaid
flowchart TD
    subgraph "Process Creation with DLL Injection"
        A["DetourCreateProcessWithDll"] --> B["Create Suspended Process"]
        B --> C["Inject DLLs"]
        C --> D["Resume Process"]
    end

    subgraph "DLL Injection into Existing Processes"
        E["DetourUpdateProcessWithDll"] --> F["Open Target Process"]
        F --> G["Modify Import Tables"]
        
        H["DetourProcessViaHelper"] --> I["Create Helper Process"]
        I --> J["Helper Performs Injection"]
    end
```

Sources: [src/creatwth.cpp:897-1011](), [src/creatwth.cpp:677-895](), [src/creatwth.cpp:1307-1431]()

## Process Creation with DLL Injection

The process creation API allows you to launch a new process with one or more DLLs already injected. These functions are wrappers around the standard Windows `CreateProcess` function, adding the DLL injection capability.

### Key Functions

| Function | Description |
|----------|-------------|
| `DetourCreateProcessWithDll` | Creates a process with a single DLL injected |
| `DetourCreateProcessWithDllEx` | Extended version that offers more control over the injection process |
| `DetourCreateProcessWithDlls` | Creates a process with multiple DLLs injected |

```mermaid
sequenceDiagram
    participant Caller
    participant "DetourCreateProcessWithDll"
    participant "CreateProcess API"
    participant "Target Process"
    participant "DetourUpdateProcessWithDll"

    Caller->>+"DetourCreateProcessWithDll": Call with EXE path & DLL path
    "DetourCreateProcessWithDll"->>+"CreateProcess API": Create suspended process
    "CreateProcess API"-->>-"DetourCreateProcessWithDll": Return process handle
    "DetourCreateProcessWithDll"->>+"DetourUpdateProcessWithDll": Update process with DLL
    "DetourUpdateProcessWithDll"->>+"Target Process": Modify import tables
    "DetourUpdateProcessWithDll"-->>-"DetourCreateProcessWithDll": Return success/failure
    "DetourCreateProcessWithDll"->>+"Target Process": Resume main thread
    "DetourCreateProcessWithDll"-->>-Caller: Return success/failure
```

Sources: [src/creatwth.cpp:897-1011](), [src/creatwth.cpp:1538-1658](), [src/creatwth.cpp:1660-1760]()

### How It Works

1. Calls the Windows `CreateProcess` function with the `CREATE_SUSPENDED` flag to create the process in a suspended state
2. Uses either `DetourUpdateProcessWithDll` or `DetourProcessViaHelper` to inject the specified DLL(s)
3. If DLL injection is successful and the original call didn't specify `CREATE_SUSPENDED`, resumes the process's main thread
4. Returns `TRUE` if the process was created and the DLL was successfully injected, `FALSE` otherwise

### Usage Example

```c
STARTUPINFO si = { sizeof(si) };
PROCESS_INFORMATION pi;
BOOL success = DetourCreateProcessWithDll(
    "C:\\path\\to\\application.exe",  // Application path
    NULL,                             // Command line arguments
    NULL,                             // Process attributes
    NULL,                             // Thread attributes
    FALSE,                            // Inherit handles
    0,                                // Creation flags
    NULL,                             // Environment
    NULL,                             // Current directory
    &si,                              // Startup info
    &pi,                              // Process information
    "C:\\path\\to\\my_detour.dll",    // DLL to inject
    NULL                              // Optional custom CreateProcess function
);
```

Sources: [src/creatwth.cpp:897-954](), [src/detours.h:707-718]()

## DLL Injection into Existing Processes

Detours provides several mechanisms to inject DLLs into already running processes.

### Direct Injection via Import Table Modification

`DetourUpdateProcessWithDll` directly modifies the import table of the target process. 

```mermaid
flowchart TD
    A["DetourUpdateProcessWithDll"] --> B["Find EXE module in target process"]
    B --> C["Identify process bitness (32-bit vs 64-bit)"]
    C --> D["Call UpdateImports32/64"]
    D --> E["Update CLR header if needed"]
    E --> F["Save restoration data"]
```

Sources: [src/creatwth.cpp:677-895]()

#### Process Bitness Handling

The function carefully handles the bitness (32-bit vs. 64-bit) of both the current process and the target process:

1. Determines if the operating system is 64-bit
2. Determines if the target process is running under WOW64 (32-bit process on 64-bit OS)
3. Uses the appropriate import table update function (32-bit or 64-bit) based on these determinations

It implements compatibility safeguards to prevent attempting to inject 32-bit DLLs into 64-bit processes or vice versa.

Sources: [src/creatwth.cpp:683-748]()

### Injection via Helper Process

For scenarios where direct modification might not be possible (e.g., due to permission issues), Detours provides an alternative mechanism using a helper process:

```mermaid
sequenceDiagram
    participant Caller
    participant "DetourProcessViaHelper"
    participant "Helper Process (rundll32.exe)"
    participant "Target Process"

    Caller->>+"DetourProcessViaHelper": Call with PID & DLL path
    "DetourProcessViaHelper"->>+"Helper Process (rundll32.exe)": Launch with DLL info
    "DetourProcessViaHelper"->>+"Helper Process (rundll32.exe)": Copy payload with target info
    "Helper Process (rundll32.exe)"->>+"Target Process": Open process handle
    "Helper Process (rundll32.exe)"->>+"Target Process": Inject DLL
    "Helper Process (rundll32.exe)"-->>-"DetourProcessViaHelper": Return exit code
    "DetourProcessViaHelper"-->>-Caller: Return success/failure
```

Sources: [src/creatwth.cpp:1307-1431](), [src/creatwth.cpp:1127-1194]()

#### Key Functions

| Function | Description |
|----------|-------------|
| `DetourUpdateProcessWithDll` | Updates a process by injecting DLLs through import table modification |
| `DetourUpdateProcessWithDllEx` | Extended version that takes additional parameters |
| `DetourProcessViaHelper` | Injects a DLL using a helper process (rundll32.exe) |
| `DetourProcessViaHelperDlls` | Injects multiple DLLs using a helper process |

### How Helper Process Injection Works

1. The helper process approach uses `rundll32.exe` as an intermediate helper
2. It creates a data structure containing information about the target process and the DLLs to inject
3. Launches `rundll32.exe` and passes the DLL name as a parameter
4. Copies the helper data structure to the `rundll32.exe` process using `DetourCopyPayloadToProcess`
5. The helper process opens the target process and calls `DetourUpdateProcessWithDll` to inject the DLLs
6. The caller waits for the helper process to complete and checks its exit code

Sources: [src/creatwth.cpp:1307-1431](), [src/creatwth.cpp:1127-1194]()

## Import Table Manipulation

The core of Detours' DLL injection capability is its ability to modify the target process's import tables. This functionality is implemented in the included `uimports.cpp` file.

```mermaid
flowchart TD
    A["UpdateImports32/64"] --> B["Find space for new import table"]
    B --> C["Copy original import table"]
    C --> D["Add new DLLs to import table"]
    D --> E["Update IAT pointers"]
    E --> F["Mark DLL as modified"]
```

Sources: [src/creatwth.cpp:467-493]()

The process involves:

1. Finding a suitable memory region in the target process for the new import table
2. Copying the original import table and modifying it to include the new DLLs
3. Updating the Import Address Table (IAT) to point to the new import table
4. Setting appropriate flags in the PE header to indicate that the module has been modified

This operation preserves the functionality of all existing imports while adding the new DLLs to be loaded when the process starts or resumes.

## Payload Mechanism

Detours includes a payload mechanism that allows data to be embedded in executables and DLLs. This is used internally for storing restoration data and for communication between processes.

### Key Functions

| Function | Description |
|----------|-------------|
| `DetourCopyPayloadToProcess` | Copies a payload to a target process |
| `DetourCopyPayloadToProcessEx` | Extended version that returns the address of the copied payload |
| `DetourFindRemotePayload` | Finds a payload in a remote process by GUID |

```mermaid
flowchart LR
    subgraph "Payload Management"
        A["DetourCopyPayloadToProcess"] --> B["Allocate memory in target"]
        B --> C["Create payload structure"]
        C --> D["Write to target process"]

        E["DetourFindRemotePayload"] --> F["Enumerate modules"]
        F --> G["Find .detour section"]
        G --> H["Find payload by GUID"]
    end
```

Sources: [src/creatwth.cpp:1013-1126](), [src/creatwth.cpp:243-266]()

### How It Works

1. `DetourCopyPayloadToProcess` creates a memory-only PE image in the target process
2. This PE image contains a `.detour` section with the payload data
3. The payload is identified by a GUID
4. `DetourFindRemotePayload` can later locate this payload by searching for the GUID

This mechanism is used by the helper process injection method to pass information between the parent process and the helper process.

Sources: [src/creatwth.cpp:1013-1126](), [src/creatwth.cpp:144-186](), [src/creatwth.cpp:188-240]()

## Integration with Common Language Runtime (CLR)

Detours includes special handling for .NET applications by modifying the CLR header to ensure that the injected native DLLs work correctly with managed code.

```mermaid
flowchart TD
    A["Update CLR Header"] --> B["Read CLR Header"]
    B --> C["Clear IL_ONLY Flag"]
    C --> D["Write Modified Header"]
```

When injecting DLLs into processes that host the CLR, Detours:

1. Detects the presence of the CLR by checking for the COM descriptor directory in the PE header
2. Reads the existing CLR header
3. Clears the `COMIMAGE_FLAGS_ILONLY` flag to indicate that the process now contains native code
4. Writes the modified header back to the process

Sources: [src/creatwth.cpp:853-886]()

## Restoration Mechanism

To support scenarios where the modifications need to be reversed, Detours stores restoration data in the target process.

```mermaid
flowchart TD
    A["RecordExeRestore"] --> B["Save DOS Header"]
    B --> C["Save NT Headers"]
    C --> D["Save CLR Header if present"]
    D --> E["Store in process payload"]
```

The `DETOUR_EXE_RESTORE` structure contains copies of the original headers, which can be used to restore the process to its original state if needed.

Sources: [src/creatwth.cpp:380-457](), [src/detours.h:443-471]()

## Error Handling and Diagnostics

Detours uses the standard Windows error reporting mechanism through `SetLastError` and `GetLastError`. The functions set appropriate error codes to indicate the reason for failure:

| Error Code | Description |
|------------|-------------|
| `ERROR_INVALID_HANDLE` | An invalid process handle was provided |
| `ERROR_INVALID_PARAMETER` | Invalid parameters were provided |
| `ERROR_BAD_EXE_FORMAT` | The target process has an invalid executable format |
| `ERROR_INVALID_EXE_SIGNATURE` | The target process has an invalid PE signature |
| `ERROR_MOD_NOT_FOUND` | A required module could not be found |

Sources: [src/creatwth.cpp:141](), [src/creatwth.cpp:183-184](), [src/creatwth.cpp:264]()

## Architecture-specific Considerations

Detours handles the complexities of different processor architectures and operating system bitness combinations:

```mermaid
flowchart TD
    A["Architecture Detection"] --> B{"OS Bitness?"}
    B -->|"64-bit OS"| C{"Target Process?"}
    B -->|"32-bit OS"| D["32-bit only"]
    
    C -->|"Under WOW64"| E["32-bit Process"]
    C -->|"Native"| F["64-bit Process"]
    
    E --> G["Use 32-bit Import Updates"]
    F --> H["Use 64-bit Import Updates"]
    D --> G
```

Sources: [src/creatwth.cpp:712-748](), [src/creatwth.cpp:820-851]()

The library specifically handles:

1. 32-bit injection into 32-bit processes
2. 64-bit injection into 64-bit processes
3. Managed (.NET) applications, including converting 32-bit managed processes to 64-bit on 64-bit systems

It includes safeguards to prevent invalid operations such as:
1. Injecting 32-bit code into 64-bit processes
2. Injecting 64-bit code into 32-bit processes

Sources: [src/creatwth.cpp:790-851]()

## Limitations and Considerations

When using the process creation and DLL injection functions, consider these limitations:

1. **Security Contexts**: The injecting process must have appropriate permissions to modify the target process
2. **Bitness Compatibility**: The DLL to be injected must match the target process's architecture (32-bit or 64-bit)
3. **Timing**: Injected DLLs are loaded very early in the process lifecycle, before application code runs
4. **Managed Code**: For .NET applications, the injected DLL must be compatible with the runtime version

Additionally, be aware that the DLL injection mechanism modifies the target process's import tables, which may impact compatibility with some applications or system integrity monitoring tools.

---

# Page: Module Management

# Module Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.h](src/detours.h)
- [src/modules.cpp](src/modules.cpp)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



The Module Management system in Microsoft Detours provides functionality for enumerating loaded modules, retrieving module information, finding functions, and managing custom payloads embedded within modules. This system enables Detours to locate target functions for hooking, inspect loaded libraries, and store/retrieve custom data that assists with the function interception process.

Sources: [src/detours.h:606-640](), [src/modules.cpp:1-10]()

## Module Management Overview

The module management system provides several core capabilities:

1. **Module Enumeration**: Finding and iterating through all loaded modules in a process
2. **Module Information**: Retrieving metadata about modules (size, entry point)
3. **Function Resolution**: Finding functions by name and enumerating exports/imports
4. **Payload Management**: Storing and retrieving custom data in modules

These capabilities form a critical foundation for Detours' core function interception mechanisms.

### Module Management Architecture

```mermaid
graph TD
    subgraph "Module Management API"
        EnumModules["DetourEnumerateModules"]
        ContainModule["DetourGetContainingModule"]
        EntryPoint["DetourGetEntryPoint"]
        ModuleSize["DetourGetModuleSize"]
        FindFunc["DetourFindFunction"]
        EnumExports["DetourEnumerateExports"]
        EnumImports["DetourEnumerateImports"]
        FindPayload["DetourFindPayload"]
        FindPayloadEx["DetourFindPayloadEx"]
        GetPayloadSize["DetourGetSizeOfPayloads"]
    end
    
    subgraph "Module Information Flow"
        EnumModules --> EntryPoint
        EnumModules --> ModuleSize
        EnumModules --> EnumExports
        EnumModules --> EnumImports
        EnumModules --> FindPayload
        FindPayload --> FindPayloadEx
        ContainModule --> FindFunc
    end
    
    subgraph "Internal Implementation"
        PEParser["PE Header Parsing"]
        VirtQuery["VirtualQuery API"]
        ImageHlp["ImageHlp (Symbol Resolution)"]
    end
    
    EnumModules --> VirtQuery
    EntryPoint --> PEParser
    ModuleSize --> PEParser
    EnumExports --> PEParser
    EnumImports --> PEParser
    FindFunc --> ImageHlp
    FindPayload --> PEParser
```

Sources: [src/modules.cpp:249-295](), [src/modules.cpp:297-368](), [src/modules.cpp:370-403](), [src/modules.cpp:405-450](), [src/modules.cpp:461-541](), [src/modules.cpp:543-642](), [src/modules.cpp:778-826](), [src/modules.cpp:831-844]()

## Module Enumeration

The module enumeration functionality allows applications to discover and iterate through all loaded modules in a process.

### DetourEnumerateModules

The `DetourEnumerateModules` function iterates through all loaded modules in the current process:

```c
HMODULE WINAPI DetourEnumerateModules(_In_opt_ HMODULE hModuleLast);
```

- When called with `NULL`, it returns the first module.
- When called with a previously returned module handle, it returns the next module.
- Returns `NULL` when there are no more modules to enumerate.

This function is typically used in a loop to walk through all loaded modules:

```c
for (HMODULE hMod = NULL; (hMod = DetourEnumerateModules(hMod)) != NULL;) {
    // Process each module
}
```

### DetourGetContainingModule

The `DetourGetContainingModule` function determines which module contains a specific memory address:

```c
HMODULE WINAPI DetourGetContainingModule(_In_ PVOID pvAddr);
```

This is particularly useful for finding which DLL contains a specific function pointer.

### Module Enumeration Process

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Enum as "DetourEnumerateModules"
    participant VM as "VirtualQuery API"
    participant PE as "PE Header Validator"
    
    App->>Enum: Call with NULL
    Note over Enum: Start at low memory address
    loop For each memory region
        Enum->>VM: Query memory region
        VM-->>Enum: Memory information
        Enum->>PE: Validate PE headers
        alt Valid PE Module
            PE-->>Enum: Confirmation
            Enum-->>App: Return HMODULE
        else Invalid PE Format
            PE-->>Enum: Failure
            Enum->>VM: Query next region
        end
    end
    
    App->>Enum: Call with previous HMODULE
    Note over Enum: Continue from after previous module
    loop For remaining memory regions
        Enum->>VM: Query memory region
        VM-->>Enum: Memory information
        Enum->>PE: Validate PE headers
        alt Valid PE Module
            PE-->>Enum: Confirmation
            Enum-->>App: Return next HMODULE
        else Invalid PE Format
            PE-->>Enum: Failure
            Enum->>VM: Query next region
        end
    end
    
    App->>Enum: Call with last HMODULE
    Note over Enum: No more modules found
    Enum-->>App: Return NULL
```

Sources: [src/modules.cpp:249-295](), [src/modules.cpp:405-450]()

## Module Information Retrieval

Once a module handle is obtained, Detours provides functions to retrieve information about the module.

### DetourGetEntryPoint

The `DetourGetEntryPoint` function retrieves the entry point of a module:

```c
PVOID WINAPI DetourGetEntryPoint(_In_opt_ HMODULE hModule);
```

- If `hModule` is `NULL`, it uses the current process's executable.
- Returns the memory address where execution begins when the module is loaded.
- For .NET assemblies, it returns the address of `_CorExeMain`.

### DetourGetModuleSize

The `DetourGetModuleSize` function retrieves the size of a module in memory:

```c
ULONG WINAPI DetourGetModuleSize(_In_opt_ HMODULE hModule);
```

- If `hModule` is `NULL`, it uses the current process's executable.
- Returns the total size of the module as specified in the PE header.

Sources: [src/modules.cpp:297-368](), [src/modules.cpp:370-403]()

## Function Finding and Enumeration

Detours provides mechanisms to find functions and enumerate exports/imports.

### DetourFindFunction

The `DetourFindFunction` function locates a function by name within a specified module:

```c
PVOID WINAPI DetourFindFunction(_In_ LPCSTR pszModule, _In_ LPCSTR pszFunction);
```

This function tries two methods to find the function:
1. First attempts `GetProcAddress` for direct API access
2. If that fails, it uses debug symbol information via DbgHelp API (if available)

### Export and Import Enumeration

Detours provides functions to enumerate all exports and imports of modules:

```c
BOOL WINAPI DetourEnumerateExports(_In_ HMODULE hModule,
                                  _In_opt_ PVOID pContext,
                                  _In_ PF_DETOUR_ENUMERATE_EXPORT_CALLBACK pfExport);

BOOL WINAPI DetourEnumerateImports(_In_opt_ HMODULE hModule,
                                  _In_opt_ PVOID pContext,
                                  _In_opt_ PF_DETOUR_IMPORT_FILE_CALLBACK pfImportFile,
                                  _In_opt_ PF_DETOUR_IMPORT_FUNC_CALLBACK pfImportFunc);
```

These functions use callback mechanisms to process each export or import found. The extended version `DetourEnumerateImportsEx` provides more control over import processing with additional callback parameters.

Sources: [src/modules.cpp:142-244](), [src/modules.cpp:461-541](), [src/modules.cpp:543-642](), [src/modules.cpp:667-683]()

## Payload System

The payload system is a unique feature of Detours that allows storing and retrieving custom data within modules. This system is used internally for maintaining state information and can be leveraged by applications for their own data storage needs.

### Payload Structure

Payloads are stored in a special `.detour` section within PE files. Each payload is identified by a unique GUID and consists of arbitrary binary data.

```mermaid
graph TD
    Module["Module (PE File)"] --> Sections["PE Sections"]
    Sections --> DetourSection[".detour Section"]
    DetourSection --> SectionHeader["DETOUR_SECTION_HEADER<br/>- Signature: 0x00727444<br/>- DataOffset<br/>- DataSize"]
    SectionHeader --> Records["Records Array"]
    Records --> Record1["DETOUR_SECTION_RECORD<br/>- GUID: Unique Identifier<br/>- cbBytes: Size of Record"]
    Records --> Record2["DETOUR_SECTION_RECORD<br/>- GUID: Different Identifier<br/>- cbBytes: Size of Record"]
    Record1 --> Data1["Payload Data 1"]
    Record2 --> Data2["Payload Data 2"]
```

### Payload API Functions

The payload system is accessed through the following functions:

#### DetourFindPayload

```c
PVOID WINAPI DetourFindPayload(_In_opt_ HMODULE hModule,
                              _In_ REFGUID rguid,
                              _Out_opt_ DWORD *pcbData);
```

This function locates a payload with the specified GUID within a module. If `hModule` is `NULL`, it searches in the current executable.

#### DetourFindPayloadEx

```c
PVOID WINAPI DetourFindPayloadEx(_In_ REFGUID rguid,
                                _Out_opt_ DWORD *pcbData);
```

This function scans all loaded modules for a payload with the specified GUID, returning the first match found.

#### DetourGetSizeOfPayloads

```c
DWORD WINAPI DetourGetSizeOfPayloads(_In_opt_ HMODULE hModule);
```

This function returns the total size of all payloads stored in a module.

### Common Uses of Payloads

1. **State Preservation**: Storing original code bytes before hooking
2. **Configuration Storage**: Maintaining hook configuration data
3. **Custom Data**: Application-specific data that needs to persist with the module

Sources: [src/modules.cpp:685-747](), [src/modules.cpp:749-773](), [src/modules.cpp:778-826](), [src/modules.cpp:831-844]()

## PE File Format and Module Analysis

Detours' module management heavily relies on understanding and parsing the Windows Portable Executable (PE) file format. The module analysis process follows these steps:

1. **Locate PE Header**: Find the DOS header and verify its signature (`MZ`)
2. **Parse NT Headers**: Navigate to NT headers using the e_lfanew field and verify signature
3. **Access Directories**: Use data directories to locate exports, imports, and other information
4. **Process Sections**: Find and process specific sections such as `.detour`

### Technical Details

The module functions handle various edge cases:
- Pure resource DLLs (no entry point)
- CLR/.NET assemblies (redirects to _CorExeMain)
- Error conditions (invalid PE headers, access violations)
- Memory protection issues

The implementation is defensive, using structured exception handling to prevent crashes when examining potentially invalid memory regions.

Sources: [src/modules.cpp:249-295](), [src/modules.cpp:452-459]()

## Example: Module Enumeration and Inspection

Here's a typical usage pattern for the module management API:

```c
// Enumerate all modules
for (HMODULE hMod = NULL; (hMod = DetourEnumerateModules(hMod)) != NULL;) {
    // Get module information
    PVOID pEntryPoint = DetourGetEntryPoint(hMod);
    ULONG nSize = DetourGetModuleSize(hMod);
    
    // Check for specific payload
    DWORD cbData = 0;
    PVOID pData = DetourFindPayload(hMod, MY_GUID, &cbData);
    if (pData != NULL) {
        // Process payload data
    }
    
    // Find a specific function
    PVOID pFunc = DetourFindFunction("user32.dll", "MessageBoxA");
    if (pFunc != NULL) {
        // Function found, can be used for hooking
    }
}
```

This pattern demonstrates how the module management API serves as a foundation for function interception by providing the mechanisms to locate and inspect modules and their functions.

Sources: [tests/test_module_api.cpp:145-226](), [tests/test_module_api.cpp:329-354](), [tests/test_module_api.cpp:472-478]()

## Related Components

The Module Management system integrates with other Detours components:

| Component | Relationship |
|-----------|--------------|
| [Function Interception Mechanism](#2.2) | Uses module management to locate target functions |
| [Transaction System](#2.3) | Relies on module information during transaction commits |
| [Process Creation and DLL Injection](#3.1) | Injects DLLs into target modules |
| [Import Table Manipulation](#3.3) | Modifies imports in located modules |
| [Instruction Disassembly](#3.4) | Disassembles code from target modules |

The Module Management system provides the foundation for these higher-level operations by enabling Detours to locate, analyze, and modify loaded modules and their functions.

Sources: [src/detours.h:606-640](), [src/modules.cpp:31-140]()

---

# Page: Import Table Manipulation

# Import Table Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.h](src/detours.h)
- [src/uimports.cpp](src/uimports.cpp)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document provides a technical overview of how Microsoft Detours manipulates Windows Portable Executable (PE) file import tables. The import table manipulation system enables Detours to add new DLLs to a process's import tables, enumerate existing imports, and verify if specific functions are imported. These capabilities are fundamental to Detours' DLL injection and function interception functionality.

For information about process creation with DLL injection, see [Process Creation and DLL Injection](#3.1). For details on module enumeration, see [Module Management](#3.2).

## Import Tables in Windows PE Files

Windows PE files contain an Import Directory and Import Address Table (IAT) that specify which external functions the executable requires from DLLs. The import table manipulation system in Detours provides functionality to:

1. Read and parse existing import tables
2. Add new DLL dependencies to a module
3. Modify import tables to redirect function calls
4. Enumerate imported modules and functions

```mermaid
flowchart TD
    subgraph "PE File Structure"
        DOS_Header["DOS Header"]
        NT_Headers["NT Headers"]
        Section_Headers["Section Headers"]
        
        Import_Directory["Import Directory"]
        IAT["Import Address Table (IAT)"]
        
        DOS_Header --> NT_Headers
        NT_Headers --> Section_Headers
        NT_Headers -.-> Import_Directory
        NT_Headers -.-> IAT
        
        subgraph "Import Directory Entry"
            ImpDir["IMAGE_IMPORT_DESCRIPTOR"]
            ImpDir --> OriginalFirstThunk["OriginalFirstThunk"]
            ImpDir --> TimeDateStamp["TimeDateStamp"]
            ImpDir --> ForwarderChain["ForwarderChain"]
            ImpDir --> Name["DLL Name"]
            ImpDir --> FirstThunk["FirstThunk (points to IAT)"]
        end
        
        subgraph "Import Lookup Table"
            ILT["IMAGE_THUNK_DATA Array"]
            ILT --> FunctionName["Function Name/Ordinal"]
        end
        
        subgraph "Import Address Table"
            IAT_Entry["IMAGE_THUNK_DATA Array"]
            IAT_Entry --> FunctionPtr["Function Pointers"]
        end
        
        Import_Directory --> ImpDir
        OriginalFirstThunk --> ILT
        FirstThunk --> IAT_Entry
    end
```

Sources: [src/uimports.cpp:22-66](), [src/detours.h:393-492]()

## Core Modification Process

When adding new DLLs to a module's import table, Detours follows this process:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Detours as "Detours API"
    participant Module as "Target Module"
    participant Memory as "Process Memory"
    
    Client->>Detours: Call DetourUpdateProcessWithDll(hProcess, rlpDlls, nDlls)
    Detours->>Module: Read DOS header and NT headers
    Module-->>Detours: Return headers
    
    Detours->>Detours: Validate PE format
    Note over Detours: Zero out bound table
    Detours->>Detours: Calculate new import directory size
    
    Detours->>Memory: Allocate memory for new import directory
    Memory-->>Detours: Return allocated memory address
    
    Detours->>Detours: Build new import directory with original + new DLLs
    
    Detours->>Module: Write new import directory
    Detours->>Module: Update PE headers to point to new directory
    
    Detours-->>Client: Return success/failure
```

Sources: [src/uimports.cpp:18-333]()

## API Functions

The Detours library provides several functions for import table manipulation:

| Function | Description |
|----------|-------------|
| `DetourUpdateProcessWithDll` | Adds one or more DLLs to a target process |
| `DetourUpdateProcessWithDllEx` | Extended version with additional options |
| `DetourEnumerateImports` | Enumerates imports from a module using callbacks |
| `DetourEnumerateImportsEx` | Extended version with improved callback signature |
| `DetourIsFunctionImported` | Checks if a function is imported by a module |

Sources: [src/detours.h:837-840](), [src/detours.h:602-603](), [src/detours.h:614-622]()

### Adding DLLs to a Process

The primary function for adding DLLs to a process's import tables is `DetourUpdateProcessWithDll`:

```mermaid
classDiagram
    class DetourUpdateProcessWithDll {
        +BOOL WINAPI DetourUpdateProcessWithDll(HANDLE hProcess, LPCSTR *rlpDlls, DWORD nDlls)
        +BOOL WINAPI DetourUpdateProcessWithDllEx(HANDLE hProcess, HMODULE hImage, BOOL bIs32Bit, LPCSTR *rlpDlls, DWORD nDlls)
    }
    
    class UPDATE_IMPORTS_XX {
        -BOOL UPDATE_IMPORTS_XX(HANDLE hProcess, HMODULE hModule, LPCSTR *plpDlls, DWORD nDlls)
    }
    
    DetourUpdateProcessWithDll --> UPDATE_IMPORTS_XX: Calls architecture-specific implementation
```

This function:
1. Takes a handle to the target process
2. Takes an array of DLL paths to add to the import table
3. Reads and validates the PE headers
4. Allocates memory for the new import directory
5. Builds the new import directory with the original imports plus the new DLLs
6. Updates the PE headers to point to the new import directory

Sources: [src/uimports.cpp:18-333](), [src/detours.h:837-845]()

### Import Enumeration

Detours provides functions for enumerating imports from a module:

```mermaid
classDiagram
    class DetourEnumerateImports {
        +BOOL WINAPI DetourEnumerateImports(HMODULE hModule, PVOID pContext, PF_DETOUR_IMPORT_FILE_CALLBACK pfImportFile, PF_DETOUR_IMPORT_FUNC_CALLBACK pfImportFunc)
        +BOOL WINAPI DetourEnumerateImportsEx(HMODULE hModule, PVOID pContext, PF_DETOUR_IMPORT_FILE_CALLBACK pfImportFile, PF_DETOUR_IMPORT_FUNC_CALLBACK_EX pfImportFuncEx)
    }
    
    class Callbacks {
        +typedef BOOL (CALLBACK *PF_DETOUR_IMPORT_FILE_CALLBACK)(PVOID pContext, HMODULE hModule, LPCSTR pszFile)
        +typedef BOOL (CALLBACK *PF_DETOUR_IMPORT_FUNC_CALLBACK)(PVOID pContext, DWORD nOrdinal, LPCSTR pszFunc, PVOID pvFunc)
        +typedef BOOL (CALLBACK *PF_DETOUR_IMPORT_FUNC_CALLBACK_EX)(PVOID pContext, DWORD nOrdinal, LPCSTR pszFunc, PVOID* ppvFunc)
    }
    
    DetourEnumerateImports --> Callbacks: Uses callback interfaces
```

These functions:
1. Walk through the module's import directory
2. Call the file callback for each imported DLL
3. Call the function callback for each imported function
4. Allow custom context data to be passed to callbacks

Sources: [src/detours.h:543-556](), [src/tests/test_module_api.cpp:500-531]()

### Function Import Verification

Detours also provides a function to check if a specific function is imported by a module:

```
BOOL WINAPI DetourIsFunctionImported(PBYTE pbCode, PBYTE pbAddress)
```

This function:
1. Takes a pointer to the module's code base
2. Takes a pointer to the IAT entry to check
3. Returns TRUE if the function is imported, FALSE otherwise

Sources: [src/detours.h:602-603](), [src/tests/test_module_api.cpp:841-857]()

## Implementation Details

### PE Header Modifications

When adding new DLLs to a module's import table, Detours modifies several fields in the PE headers:

```mermaid
flowchart TD
    subgraph "PE Header Modifications"
        NT_Headers["NT Headers"]
        
        IMPORT_DIR["IMPORT_DIRECTORY"]
        IAT_DIR["IAT_DIRECTORY"]
        BOUND_DIR["BOUND_DIRECTORY"]
        
        NT_Headers --> IMPORT_DIR
        NT_Headers --> IAT_DIR
        NT_Headers --> BOUND_DIR
        
        IMPORT_DIR --> |"Modified to point to new import directory"| New_Import_Dir["New Import Directory"]
        IAT_DIR --> |"Modified if not originally set"| New_IAT["New IAT"]
        BOUND_DIR --> |"Zeroed out"| Zero["0"]
    end
```

Key header modifications include:
1. Setting BOUND_DIRECTORY fields to zero to prevent the loader from using bound imports
2. Updating IMPORT_DIRECTORY.VirtualAddress to point to the new import directory
3. Updating IMPORT_DIRECTORY.Size to reflect the new size
4. Setting IAT_DIRECTORY if it wasn't explicitly provided in the original PE file
5. Setting the OptionalHeader.CheckSum to 0

Sources: [src/uimports.cpp:68-70](), [src/uimports.cpp:293-299](), [src/uimports.cpp:309]()

### Import Directory Structure

When building the new import directory, Detours creates:

```mermaid
flowchart LR
    subgraph "New Import Directory"
        direction TB
        New_IIDs["New IMAGE_IMPORT_DESCRIPTORs"]
        Existing_IIDs["Existing IMAGE_IMPORT_DESCRIPTORs"]
        
        Thunks["IMAGE_THUNK_DATA Arrays"]
        DLL_Names["DLL Name Strings"]
        
        New_IIDs --> Thunks
        New_IIDs --> DLL_Names
        Existing_IIDs --> |"Copied from original import directory"| Original_Thunks["Original Thunks"]
    end
```

For each new DLL, Detours creates:
1. An IMAGE_IMPORT_DESCRIPTOR entry
2. Two IMAGE_THUNK_DATA arrays (for OriginalFirstThunk and FirstThunk)
3. A string containing the DLL name

Sources: [src/uimports.cpp:205-261]()

### Memory Allocation

Detours allocates memory for the new import directory using the `FindAndAllocateNearBase` function:

```mermaid
flowchart LR
    subgraph "Memory Allocation Process"
        Calculate["Calculate required size"]
        Find["Find memory near module base"]
        Allocate["Allocate memory in target process"]
        Copy["Copy new import directory"]
        
        Calculate --> Find
        Find --> Allocate
        Allocate --> Copy
    end
```

The memory must be allocated near the module base to ensure that relative addresses in the import directory work correctly.

Sources: [src/uimports.cpp:174-184](), [src/uimports.cpp:199](), [src/uimports.cpp:279-282]()

## Use Cases and Considerations

### Common Use Cases

The import table manipulation functionality is primarily used for:

1. DLL injection to add monitoring or instrumentation capabilities
2. Adding dependency DLLs to a process without restarting it
3. Analyzing the imports of a module for security or compatibility purposes
4. Verifying if a specific function is imported by a module

### Technical Considerations

When using the import table manipulation functionality, consider:

1. **Process Access Rights**: The target process must be opened with appropriate access rights (PROCESS_VM_OPERATION, PROCESS_VM_READ, PROCESS_VM_WRITE)
2. **Memory Layout**: Memory must be allocated near the module base to ensure proper addressing
3. **PE Header Validation**: The target module must have valid PE headers
4. **DLL Path Resolution**: The added DLLs must be accessible to the target process
5. **Protected Processes**: Import table manipulation may not work with protected processes
6. **Bitness Compatibility**: The DLLs must match the bitness (32-bit or 64-bit) of the target process

Sources: [src/uimports.cpp:61-66](), [src/uimports.cpp:199-203]()

## Error Handling

The import table manipulation functions use the standard Windows error handling mechanism:

1. They return TRUE for success, FALSE for failure
2. They set the last error code using SetLastError()
3. Common error codes include:
   - ERROR_INVALID_PARAMETER: Invalid function parameters
   - ERROR_BAD_EXE_FORMAT: Invalid PE format
   - ERROR_INVALID_EXE_SIGNATURE: Invalid PE signature
   - ERROR_INVALID_BLOCK: Wrong architecture (32-bit vs 64-bit)

Sources: [src/uimports.cpp:38-46](), [src/uimports.cpp:53-58](), [src/uimports.cpp:62-66]()

## Related Functionality

The import table manipulation system works in conjunction with other Detours subsystems:

1. **Process Creation**: Detours can create processes with modified import tables using `DetourCreateProcessWithDll`
2. **Module Management**: Detours provides functions to enumerate and manage modules in a process
3. **Function Interception**: Import table manipulation is often used as part of the function interception process

For information about these related systems, see the corresponding wiki pages: [Process Creation and DLL Injection](#3.1) and [Module Management](#3.2).

---

# Page: Instruction Disassembly

# Instruction Disassembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/disas/disas.cpp](samples/disas/disas.cpp)
- [src/disasm.cpp](src/disasm.cpp)

</details>



The Instruction Disassembly subsystem is a critical component of the Microsoft Detours library, responsible for safely analyzing and copying machine code instructions during function interception. It enables Detours to parse, modify, and relocate machine code while preserving the original functionality and handling architecture-specific instruction formats.

For information about using the disassembly engine in your code, see [Core API](#2.1) and [Function Interception Mechanism](#2.2).

## Architecture Overview

The Detours disassembly engine is built to support multiple processor architectures (x86, x64, ARM, ARM64, and IA64) through a unified API while handling the architecture-specific details internally.

```mermaid
graph TD
    subgraph "Public API"
        DCI["DetourCopyInstruction()"]
    end

    subgraph "Architecture Detection"
        DCI --> X86X64["X86/X64 Engine"]
        DCI --> ARM["ARM Engine"]
        DCI --> ARM64["ARM64 Engine"]
        DCI --> IA64["IA64 Engine"]
    end

    subgraph "X86/X64 Implementation"
        X86X64 --> CDetourDis["CDetourDis Class"]
        CDetourDis --> CopyBytes["CopyBytes()"]
        CDetourDis --> AdjustTarget["AdjustTarget()"]
        CDetourDis --> InstrTables["Instruction Tables"]
    end

    subgraph "Processor-Specific Implementations"
        ARM --> disolarm["disolarm.cpp"]
        ARM64 --> disolarm64["disolarm64.cpp"]
        IA64 --> disolia64["disolia64.cpp"]
    end
```

Sources: [src/disasm.cpp:87-145](), [src/disasm.cpp:312-322]()

## Key Components

### DetourCopyInstruction

The primary interface function that abstracts the disassembly engine. When called, it:

1. Creates an instance of the appropriate disassembler for the target architecture
2. Copies a single instruction from source to destination
3. Resolves branch targets and adjusts relative offsets
4. Returns information about instruction length and necessary adjustments

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant DCI as "DetourCopyInstruction"
    participant Disasm as "CDetourDis"
    participant Tables as "Instruction Tables"
    
    Client->>DCI: Copy instruction(pDst, ppDstPool, pSrc, ppTarget, plExtra)
    DCI->>Disasm: Create disassembler(ppTarget, plExtra)
    Disasm->>Disasm: CopyInstruction(pDst, pSrc)
    
    Disasm->>Tables: Look up instruction in tables
    Tables-->>Disasm: Return instruction metadata
    
    Disasm->>Disasm: Process instruction
    Disasm->>Disasm: Adjust relative offsets if needed
    Disasm->>Disasm: Identify branch targets
    
    Disasm-->>DCI: Return next instruction pointer
    DCI-->>Client: Return next instruction pointer
```

Sources: [src/disasm.cpp:312-322](), [src/disasm.cpp:342-359]()

### The CDetourDis Class

The core disassembler class for x86/x64 architectures. It implements the logic for parsing and analyzing instructions, determining their size, identifying branch targets, and adjusting relative offsets.

Key functionalities:
- Tracking instruction state (prefixes, operand sizes)
- Using instruction tables to determine instruction handling
- Copying instructions while adjusting addresses
- Identifying branch targets for control flow analysis

Sources: [src/disasm.cpp:156-309](), [src/disasm.cpp:324-340]()

### Instruction Metadata and Tables

The disassembler uses comprehensive instruction tables to determine how to handle each instruction. The core data structure is the `COPYENTRY` struct:

```
struct COPYENTRY {
    ULONG       nFixedSize      : 4;    // Fixed size of opcode
    ULONG       nFixedSize16    : 4;    // Fixed size when 16 bit operand
    ULONG       nModOffset      : 4;    // Offset to mod/rm byte (0=none)
    ULONG       nRelOffset      : 4;    // Offset to relative target.
    ULONG       nFlagBits       : 4;    // Flags for DYNAMIC, etc.
    COPYFUNC    pfCopy;                 // Function pointer.
};
```

This structure encodes crucial information for each instruction:
- Size information for 16/32/64-bit modes
- Location of ModR/M byte (if present)
- Offset to relative address fields
- Special handling flags
- Pointer to specialized handling function

Sources: [src/disasm.cpp:187-196](), [src/disasm.cpp:200-254]()

## Instruction Copying Process

### Main Flow

The instruction copying process follows these steps:

1. Determine the instruction's size and format using instruction tables
2. Copy the instruction bytes to the destination
3. If the instruction contains a relative target (like a jump), adjust the target address
4. Return information about the target address (if any) and any necessary size adjustments

Sources: [src/disasm.cpp:361-440](), [src/disasm.cpp:496-574]()

### Handling Relative Offsets

One of the most critical functions of the disassembler is adjusting relative offsets in instructions (like jumps and calls) when they are moved to a new location:

```mermaid
graph TD
    Start["CopyBytes() called for instruction"] --> CheckRel["Check if instruction has relative offset"]
    CheckRel -- "Yes" --> GetOldOffset["Extract old relative offset"]
    CheckRel -- "No" --> CopyOnly["Copy instruction bytes only"]
    
    GetOldOffset --> ComputeTarget["Calculate absolute target address"]
    ComputeTarget --> ComputeNewOffset["Calculate new relative offset"]
    ComputeNewOffset --> CheckRange["Check if offset fits in original size"]
    
    CheckRange -- "Fits" --> UpdateOffset["Update instruction with new offset"]
    CheckRange -- "Too large" --> SetExtra["Set plExtra to indicate size change needed"]
    
    UpdateOffset --> ReturnTarget["Set ppTarget to point to target"]
    SetExtra --> ReturnTarget
    
    CopyOnly --> Finish["Return pointer to next instruction"]
    ReturnTarget --> Finish
```

Sources: [src/disasm.cpp:496-574](), [src/disasm.cpp:361-440]()

## Architecture-Specific Handling

### X86/X64 Instructions

The x86/x64 instruction set is handled by the `CDetourDis` class with specific handling for:

- Instruction prefixes (operand size, address size, segment)
- ModR/M and SIB bytes 
- RIP-relative addressing (x64)
- VEX/EVEX prefixes for SIMD instructions
- Specialized opcodes like jumps, calls, and branches

Sources: [src/disasm.cpp:156-309](), [src/disasm.cpp:361-440](), [src/disasm.cpp:584-919]()

### ModR/M and SIB Handling

The disassembler contains special logic for handling ModR/M and SIB bytes, which affect the size and addressing modes of instructions:

```mermaid
graph TD
    CheckModRm["Check if instruction has ModR/M byte"] --> HasModRm{ModOffset > 0?}
    HasModRm -- "Yes" --> GetModRm["Get ModR/M byte"]
    HasModRm -- "No" --> NoModRm["No ModR/M handling needed"]
    
    GetModRm --> CheckForSIB["Check if SIB byte is present"]
    CheckForSIB -- "Has SIB" --> GetSIB["Process SIB byte"]
    CheckForSIB -- "No SIB" --> CheckForRip["Check for RIP-relative addressing"]
    
    GetSIB --> AdjustForDisplacement["Adjust size based on displacement"]
    CheckForRip -- "RIP-relative" --> CalculateOffset["Calculate RIP-relative offset"]
    CheckForRip -- "Not RIP-relative" --> Complete["Complete ModR/M handling"]
    
    AdjustForDisplacement --> Complete
    CalculateOffset --> Complete
    NoModRm --> Finish["Finish instruction processing"]
    Complete --> Finish
```

Sources: [src/disasm.cpp:392-421](), [src/disasm.cpp:942-959]()

### ARM, ARM64, and IA64 Support

While ARM, ARM64, and IA64 architectures use separate implementation files, they integrate with the same API:

- ARM: Uses conditional branch analysis and thumb mode detection
- ARM64: Handles wider instructions and different register encodings
- IA64: Uses bundle-based instruction groups with specialized handling

The disassembly logic for these architectures is similar in purpose but differs significantly in implementation details due to the fundamental differences in instruction set architecture.

Sources: [src/disasm.cpp:60-84](), [samples/disas/disas.cpp:15-93](), [src/disasm.cpp:1610-2318]()

## Global Instruction Tables

The disassembler uses two main instruction tables:

1. `s_rceCopyTable`: The primary instruction table indexed by the first byte of the instruction (192 entries)
2. `s_rceCopyTable0F`: A secondary table for two-byte instructions starting with 0F (192 entries)

Each entry in these tables specifies how to handle a particular instruction type, including:
- Size information 
- Offset to ModR/M byte
- Offset to relative address fields
- Special handling functions for complex instructions

The tables provide a comprehensive mapping for the entire x86/x64 instruction set, enabling efficient parsing and processing of all valid instructions.

Sources: [src/disasm.cpp:961-1306](), [src/disasm.cpp:1308-1600]()

## Usage in Function Interception

The disassembly engine serves as a critical component in the function interception process:

```mermaid
flowchart TD
    subgraph "Function Interception"
        Start["DetourAttach() called"] --> AllocTrampoline["Allocate trampoline buffer"]
        AllocTrampoline --> CopyInstructions["Copy enough instructions to trampoline"]
        CopyInstructions --> FixTargets["Fix any relative targets"]
        FixTargets --> AddJump["Add jump back to original function"]
        AddJump --> ReplaceOriginal["Replace original function start with jump to detour"]
    end
    
    subgraph "Disassembly Engine Role"
        CopyInstructions --> DetourCopyInstr["DetourCopyInstruction() analyzes each instruction"]
        DetourCopyInstr --> CheckRelTargets["Check for relative targets"]
        CheckRelTargets --> AdjustRelOffsets["Adjust relative offsets if needed"]
        AdjustRelOffsets --> ReturnSize["Return instruction size and target info"]
    end
```

The disassembler allows Detours to:
1. Determine how many bytes to copy from the original function to create a valid entry point
2. Ensure that all relative addresses are properly adjusted when instructions are moved
3. Identify branch targets that might need special handling
4. Generate correct trampolines that preserve the original function's behavior

Sources: [src/disasm.cpp:87-145](), [src/disasm.cpp:312-322]()

## Module Boundary Protection

The disassembler includes a safety mechanism to prevent accessing memory outside module boundaries when analyzing instructions that reference memory through pointers:

```cpp
BOOL CDetourDis::SetCodeModule(PBYTE pbBeg, PBYTE pbEnd, BOOL fLimitReferencesToModule)
```

This function configures the disassembler to:
1. Validate targets against module boundaries
2. Safely handle instructions that might reference memory outside the module
3. Mark targets as dynamic when they can't be statically determined

Sources: [src/disasm.cpp:921-938](), [src/disasm.cpp:696-745]()

## Summary

The Instruction Disassembly subsystem provides Detours with the ability to safely analyze, copy, and modify machine code instructions across multiple architectures. Its key responsibilities include:

1. Accurately determining instruction boundaries and sizes
2. Identifying and adjusting relative offsets when relocating instructions
3. Finding branch targets for control flow analysis
4. Supporting multiple processor architectures through a unified API

This subsystem enables the core function interception capabilities of Detours by allowing precise manipulation of native machine code while preserving original program behavior.

---

# Page: PE Image Manipulation

# PE Image Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.h](src/detours.h)
- [src/detver.h](src/detver.h)
- [src/image.cpp](src/image.cpp)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



## Purpose and Scope

This page documents how Microsoft Detours manipulates Portable Executable (PE) image files. PE image manipulation is a core capability that enables Detours to modify executables and DLLs, store custom data payloads, and modify import tables. This functionality is essential for DLL injection, function detours, and supporting the transformation of binaries.

For information about process creation and DLL injection which uses these capabilities, see [Process Creation and DLL Injection](#3.1). For details on import table manipulation specifically, see [Import Table Manipulation](#3.3).

## PE Format and Detours Modifications

The PE file format is the standard executable format used by Windows. Detours needs to manipulate several key components of PE files:

```mermaid
flowchart TD
    subgraph "PE File Structure"
        dos["DOS Header"]
        nt["NT Headers"]
        section["Section Headers"]
        
        sections1["Code Sections (.text)"]
        sections2["Data Sections (.data, .rdata)"]
        sections3[".detour Section (Added by Detours)"]
        
        imports["Import Directory"]
        resources["Resource Directory"]
        debug["Debug Directory"]
        
        dos --> nt
        nt --> section
        section --> sections1
        section --> sections2
        section --> sections3
        section --> imports
        section --> resources
        section --> debug
    end
    
    subgraph "Detours Modifications"
        detourSection["Add .detour Section"]
        modifyImports["Modify Import Tables"]
        addPayloads["Store Custom Payloads"]
        preserveOriginal["Preserve Original Headers"]
    end
    
    modifyImports --> imports
    detourSection --> sections3
    addPayloads --> sections3
    preserveOriginal --> dos
    preserveOriginal --> nt
```

Sources: [src/image.cpp:1096-1120](), [src/image.cpp:1702-1908]()

## Core Components

Detours implements PE image manipulation through several interrelated classes in the `Detour` namespace:

```mermaid
classDiagram
    class CImage {
        +Read(handle)
        +Write(handle)
        +DataFind()
        +DataSet()
        +DataEnum()
        +DataPurge()
        +EditImports()
    }
    
    class CImageData {
        +Find()
        +Set()
        +Enumerate()
        +Delete()
        +Purge()
    }
    
    class CImageImportFile {
        +m_pszName
        +m_rvaFirstThunk
        +m_fByway
    }
    
    class CImageImportName {
        +m_nOrdinal
        +m_pszName
        +m_pszOrig
    }
    
    class CImageThunks {
        +Allocate()
        +Current()
    }
    
    class CImageChars {
        +Allocate()
    }
    
    CImage "1" --* "1" CImageData : contains
    CImage "1" --* "0..*" CImageImportFile : contains
    CImageImportFile "1" --* "0..*" CImageImportName : contains
    CImage ..> CImageThunks : creates
    CImage ..> CImageChars : creates
```

Sources: [src/image.cpp:121-147](), [src/image.cpp:151-191](), [src/image.cpp:193-288](), [src/image.cpp:616-666](), [src/image.cpp:669-745]()

### Class Responsibilities

- **CImage**: The main class representing a PE file. It handles reading and writing PE files, managing sections, and coordinating modifications.
  
- **CImageData**: Manages custom payload data that can be stored in PE files, providing methods for finding, adding, and enumerating payload data.
  
- **CImageImportFile**: Represents an imported DLL in the import table, tracking both original and modified names and functions.
  
- **CImageImportName**: Represents an individual imported function, tracking names and ordinals for both original and modified imports.
  
- **CImageThunks**: Utility class for creating and managing import thunks (function pointers).
  
- **CImageChars**: Utility class for managing string data in the import table.

Sources: [src/image.cpp:200-216](), [src/image.cpp:126-137](), [src/image.cpp:156-163](), [src/image.cpp:181-190]()

## Public API

Detours exposes PE image manipulation through a set of functions in the public API:

| Function | Description |
|----------|-------------|
| `DetourBinaryOpen` | Opens a PE file for reading and modification |
| `DetourBinaryWrite` | Writes modified PE data back to a file |
| `DetourBinaryEnumeratePayloads` | Enumerates payload data in a PE file |
| `DetourBinaryFindPayload` | Finds a specific payload by GUID |
| `DetourBinarySetPayload` | Adds or modifies a payload |
| `DetourBinaryDeletePayload` | Removes a specific payload |
| `DetourBinaryPurgePayloads` | Removes all payloads |
| `DetourBinaryEditImports` | Modifies import tables |
| `DetourBinaryResetImports` | Resets import table modifications |
| `DetourBinaryClose` | Closes a binary opened with `DetourBinaryOpen` |

Sources: [src/detours.h:643-674](), [src/image.cpp:2032-2090]()

## Payload Management

Detours allows storing arbitrary data in PE files using a GUID-based mechanism. This is used internally by Detours and can be used by applications to store application-specific data.

```mermaid
flowchart LR
    subgraph "Payload Operations"
        direction TB
        find["DetourBinaryFindPayload()"]
        set["DetourBinarySetPayload()"]
        enum["DetourBinaryEnumeratePayloads()"]
        delete["DetourBinaryDeletePayload()"]
        purge["DetourBinaryPurgePayloads()"]
    end
    
    subgraph "PE File with Detour Section"
        direction TB
        dtrSection[".detour Section"]
        payloads["Payload Storage"]
        records["DETOUR_SECTION_RECORD Entries"]
        
        dtrSection --> records
        records --> payloads
    end
    
    find --> records
    set --> records
    enum --> records
    delete --> records
    purge --> records
```

Sources: [src/image.cpp:410-612](), [src/detours.h:396-427]()

### Payload Structure

Payloads are stored in the `.detour` section of the PE file. Each payload consists of:

1. A `DETOUR_SECTION_RECORD` header containing:
   - `cbBytes`: Total size of the record
   - `nReserved`: Reserved field, must be zero
   - `guid`: GUID uniquely identifying the payload

2. The actual payload data following the header

The `.detour` section may contain multiple payload records, each identified by its GUID.

Sources: [src/detours.h:422-427](), [src/image.cpp:476-521]()

### Finding and Setting Payloads

The API provides functions to:

- Find a payload by GUID using `DetourBinaryFindPayload`
- Add or update a payload using `DetourBinarySetPayload`
- Enumerate all payloads using `DetourBinaryEnumeratePayloads`
- Delete a specific payload using `DetourBinaryDeletePayload`
- Remove all payloads using `DetourBinaryPurgePayloads`

Sources: [src/image.cpp:523-612](), [src/image.cpp:2063-2089]()

## Import Table Manipulation

Detours can modify the import tables of PE files to redirect imported functions. This is a key capability used for function hooking and DLL injection.

```mermaid
flowchart TB
    subgraph "Import Table Editing"
        direction LR
        edit["DetourBinaryEditImports()"]
        pfByway["PF_DETOUR_BINARY_BYWAY_CALLBACK"]
        pfFile["PF_DETOUR_BINARY_FILE_CALLBACK"]
        pfSymbol["PF_DETOUR_BINARY_SYMBOL_CALLBACK"]
        pfCommit["PF_DETOUR_BINARY_COMMIT_CALLBACK"]
        
        edit --> pfByway
        edit --> pfFile
        edit --> pfSymbol
        edit --> pfCommit
    end
    
    subgraph "Import Table Structure"
        importTable["IMAGE_IMPORT_DESCRIPTOR Array"]
        dllName["DLL Name Strings"]
        thunkTable["Thunk Tables"]
        funcNames["Function Name Strings"]
        
        importTable --> dllName
        importTable --> thunkTable
        thunkTable --> funcNames
    end
    
    pfByway --> importTable
    pfFile --> dllName
    pfSymbol --> funcNames
    pfCommit --> importTable
```

Sources: [src/image.cpp:1431-1595](), [src/detours.h:513-536]()

### Editing Import Tables

The `DetourBinaryEditImports` function allows comprehensive modification of import tables using four callback functions:

1. `PF_DETOUR_BINARY_BYWAY_CALLBACK`: For adding "byway" imports (additional imports not in the original binary)
2. `PF_DETOUR_BINARY_FILE_CALLBACK`: For modifying imported DLL names
3. `PF_DETOUR_BINARY_SYMBOL_CALLBACK`: For modifying imported function names or ordinals
4. `PF_DETOUR_BINARY_COMMIT_CALLBACK`: Called after all modifications are complete

Sources: [src/detours.h:513-536](), [src/image.cpp:1431-1595]()

### Implementation Details

When modifying imports, Detours tracks both the original and modified import information to allow for future restoration. When writing the modified PE file, Detours:

1. Creates new import tables with the modified imports
2. Updates all required pointers and addresses
3. Preserves the original import information in the `.detour` section
4. Updates the PE headers to point to the new import tables

Sources: [src/image.cpp:1702-1908](), [src/image.cpp:1343-1394]()

## The .detour Section

When modifying a PE file, Detours typically adds a new section named `.detour` to store:

1. Original import table information
2. Custom payload data
3. Original PE header information
4. Other metadata needed for future restoration

The `.detour` section is structured with a `DETOUR_SECTION_HEADER` followed by the original PE headers and payload data.

```mermaid
flowchart TD
    subgraph ".detour Section Structure"
        direction TB
        hdr["DETOUR_SECTION_HEADER"]
        prePE["Original PE Headers"]
        payloads["Payload Data"]
        
        hdr --> prePE
        hdr --> payloads
    end
    
    subgraph "DETOUR_SECTION_HEADER Fields"
        sig["nSignature: 0x00727444 ('Dtr\\0')"]
        importVA["nOriginalImportVirtualAddress"]
        importSize["nOriginalImportSize"]
        iatVA["nOriginalIatVirtualAddress"]
        iatSize["nOriginalIatSize"]
        sizeOfImage["nOriginalSizeOfImage"]
        preSize["cbPrePE"]
    end
    
    hdr --> sig
    hdr --> importVA
    hdr --> importSize
    hdr --> iatVA
    hdr --> iatSize
    hdr --> sizeOfImage
    hdr --> preSize
```

Sources: [src/detours.h:396-420](), [src/image.cpp:1702-1818]()

### Section Header Fields

The `DETOUR_SECTION_HEADER` contains important information to allow restoration of the original PE file:

- **nOriginalImportVirtualAddress** and **nOriginalImportSize**: Location and size of the original import directory
- **nOriginalIatVirtualAddress** and **nOriginalIatSize**: Location and size of the original Import Address Table
- **nOriginalSizeOfImage**: Original size of the image in memory
- **cbPrePE**: Size of original PE headers preserved in the section

Sources: [src/detours.h:397-417](), [src/image.cpp:1712-1735]()

## PE Reading and Writing Process

Reading and writing PE files in Detours involves several steps:

### Reading a PE File

1. Memory-map the file using `CreateFileMapping` and `MapViewOfFile`
2. Parse the DOS header, NT headers, and section headers
3. Locate and parse the import directory
4. Check for an existing `.detour` section and load its data if present
5. Create internal structures representing the PE file content

Sources: [src/image.cpp:1022-1331]()

### Writing a Modified PE File

1. Determine if a `.detour` section is needed based on modifications
2. Write the modified DOS and NT headers
3. Copy each section's data to the output file
4. If needed, create a new `.detour` section containing:
   - The original PE header information
   - Payload data
   - Original import information
5. Update all offsets and addresses in headers
6. Finalize the file by writing updated headers

Sources: [src/image.cpp:1597-2026]()

## Integration with Other Detours Components

PE image manipulation is a foundational capability used by other Detours components:

- **Process Creation and DLL Injection**: Uses PE manipulation to add DLLs to target processes
- **Import Table Manipulation**: Directly uses the PE manipulation functionality
- **Payload Mechanism**: Enables storage of data in executables and DLLs
- **Function Interception**: May use import table modifications as one interception technique

Sources: [src/detours.h:642-674](), [src/detours.h:677-864]()

## API Usage Example

To illustrate how the PE image manipulation API is typically used, here's a conceptual workflow:

1. Open a binary for modification:
   ```c
   HANDLE hFile = CreateFile(...);
   PDETOUR_BINARY pBinary = DetourBinaryOpen(hFile);
   ```

2. Modify the binary (e.g., add a payload):
   ```c
   GUID myPayloadGuid = {...};
   DetourBinarySetPayload(pBinary, myPayloadGuid, myData, cbData);
   ```

3. Write the modified binary back to disk:
   ```c
   DetourBinaryWrite(pBinary, hFile);
   DetourBinaryClose(pBinary);
   ```

Sources: [src/image.cpp:2032-2047](), [src/image.cpp:2049-2058](), [src/image.cpp:2091-2100]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/disas/Makefile](samples/disas/Makefile)
- [src/Makefile](src/Makefile)
- [system.mak](system.mak)
- [vc/Detours.sln](vc/Detours.sln)
- [vc/Detours.vcxproj](vc/Detours.vcxproj)

</details>



The Microsoft Detours build system provides a robust framework for compiling the Detours library and its sample applications across multiple processor architectures and configurations. This page documents the build system structure, configuration options, and build processes.

## Overview

The Detours build system is primarily makefile-based using Microsoft NMAKE, with additional Visual Studio project integration. It supports building for multiple target architectures (x86, x64, ARM, ARM64, ARM64EC) in both debug and release configurations.

Sources: [system.mak:1-147](), [src/Makefile:1-127]()

## Build System Architecture

The build system consists of hierarchically organized makefiles and supporting Visual Studio project files:

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        rootMake["Root Makefile"]
        vcProj["vc/Detours.vcxproj\n(Visual Studio Entry Point)"]
    end
    
    subgraph "Configuration Files"
        systemMak["system.mak\n(Processor/Environment Configuration)"]
        commonMak["samples/common.mak\n(Shared Sample Build Rules)"]
    end
    
    subgraph "Component Makefiles"
        srcMake["src/Makefile\n(Core Library Build)"]
        samplesMake["samples/Makefile\n(Samples Root)"]
        sampleMakes["Individual Sample Makefiles"]
    end
    
    rootMake --> systemMak
    rootMake --> srcMake
    rootMake --> samplesMake
    
    vcProj --> rootMake
    
    srcMake --> systemMak
    samplesMake --> systemMak
    samplesMake --> sampleMakes
    sampleMakes --> commonMak
    
    commonMak --> systemMak
```

The build system uses a two-tier configuration approach:
1. **Platform and environment configuration** in `system.mak`
2. **Component-specific build rules** in individual makefiles

Sources: [system.mak:1-147](), [src/Makefile:10-11](), [vc/Detours.vcxproj:148-267]()

## Build Configuration

### Target Processor Selection

The build system automatically detects and configures the appropriate target processor architecture based on environment variables:

```mermaid
flowchart TD
    start["Target Processor Selection"]
    
    check1{"DETOURS_TARGET_PROCESSOR\ndefined?"}
    check2{"VSCMD_ARG_TGT_ARCH\ndefined?"}
    check3{"PROCESSOR_ARCHITEW6432\ndefined?"}
    
    useVS["Use Visual Studio\nTarget Architecture"]
    useWOW64["Use X86\n(Running in WOW64)"]
    useProc["Use PROCESSOR_ARCHITECTURE"]
    
    normalize["Normalize to Uppercase"]
    
    mapWin32["Map WIN32 to X86"]
    mapAMD64["Map AMD64 to X64"]
    
    checkValid{"Is Valid\nProcessor?"}
    
    error["Error: Unknown\nProcessor"]
    
    finish["Processor Selected:\nX86, X64, IA64, ARM,\nARM64, or ARM64EC"]
    
    start --> check1
    check1 -->|Yes| normalize
    check1 -->|No| check2
    check2 -->|Yes| useVS --> normalize
    check2 -->|No| check3
    check3 -->|Yes| useWOW64 --> normalize
    check3 -->|No| useProc --> normalize
    
    normalize --> mapWin32 --> mapAMD64 --> checkValid
    
    checkValid -->|Yes| finish
    checkValid -->|No| error
```

The system supports the following target processors:
- X86 (32-bit)
- X64 (64-bit)
- IA64 (Itanium)
- ARM (32-bit)
- ARM64 (64-bit)
- ARM64EC (ARM64 Emulation Compatible)

Sources: [system.mak:10-105]()

### Build Directories Structure

The build system organizes output files into architecture and configuration-specific directories:

| Directory Pattern | Description |
|-------------------|-------------|
| `lib.{PROCESSOR}{CONFIG}` | Library output (.lib files) |
| `bin.{PROCESSOR}{CONFIG}` | Binary output (.exe, .dll files) |
| `obj.{PROCESSOR}{CONFIG}` | Object files (.obj) |
| `include` | Public header files |

For example, building for X64 in Debug configuration would produce:
- `lib.X64Debug/detours.lib`
- `bin.X64Debug/` (for sample applications)
- `obj.X64Debug/` (for intermediate files)

Sources: [system.mak:115-145]()

## Build Methods

### Building with NMAKE

The primary build method uses Microsoft NMAKE:

```
nmake [target]
```

Common targets include:
- `all` (default): Builds the library and headers
- `clean`: Removes build artifacts for the current processor
- `realclean`: Removes all build artifacts
- `test`: Builds and runs basic tests

To specify a target processor, set the `DETOURS_TARGET_PROCESSOR` environment variable:

```
set DETOURS_TARGET_PROCESSOR=X64
nmake
```

Sources: [src/Makefile:73-79](), [src/Makefile:83-89](), [src/Makefile:122-125]()

### Building with Visual Studio

The Visual Studio project file (`vc/Detours.sln`) provides an alternative build entry point:

1. Open `vc/Detours.sln` in Visual Studio
2. Select the desired configuration (DebugMDd or ReleaseMD) and platform
3. Build the solution

The Visual Studio project is configured as a makefile project type that invokes NMAKE with the appropriate target processor setting.

Sources: [vc/Detours.vcxproj:53-111](), [vc/Detours.vcxproj:148-267](), [vc/Detours.sln:1-48]()

## Build Process Flow

The build process follows these general steps:

```mermaid
flowchart TD
    start["nmake or Visual Studio Build"]
    
    config["1. Configure Build Environment\n- Target Processor\n- Debug/Release Mode\n- Output Directories"]
    
    dirs["2. Create Directory Structure\n- include\n- lib.{PROCESSOR}{CONFIG}\n- bin.{PROCESSOR}{CONFIG}\n- obj.{PROCESSOR}{CONFIG}"]
    
    compile["3. Compile Source Files\n- detours.cpp\n- modules.cpp\n- disasm.cpp\n- etc."]
    
    lib["4. Create Library\n- detours.lib"]
    
    headers["5. Copy Headers\n- detours.h\n- detver.h"]
    
    samples["6. Build Sample Applications\n(if requested)"]
    
    test["7. Run Tests\n(if requested)"]
    
    start --> config --> dirs --> compile --> lib --> headers
    headers --> samples --> test
```

Sources: [src/Makefile:73-79](), [src/Makefile:93-97](), [src/Makefile:102-109]()

## Compiler and Linker Configuration

The build system uses specific compiler and linker flags to ensure consistent behavior across builds:

| Category | Flags | Purpose |
|----------|-------|---------|
| **Compiler** | `/nologo /W4 /WX /we4777 /we4800 /Zi /MT /Gy /Gm- /Zl /Od` | Warning level 4, warnings as errors, debug info, static CRT |
| **Debug** | `/DDETOUR_DEBUG=1` | Enable debug features |
| **Release** | `/DDETOUR_DEBUG=0` | Disable debug features |
| **ARM64EC** | `/arm64EC` | Enable ARM64 Emulation Compatible build |
| **Linker** | `/lib /nologo` | Library creation flags |

Sources: [src/Makefile:18-39](), [src/Makefile:41-45]()

## Platform-Specific Considerations

The build system includes special handling for different processor architectures:

### Cross-Architecture Support

For certain processor combinations, the build system configures additional options to support cross-architecture execution:

```mermaid
flowchart TD
    start["Detect DETOURS_TARGET_PROCESSOR"]
    
    x64["X64"]
    ia64["IA64"]
    x86["X86"] 
    arm["ARM"]
    arm64["ARM64"]
    arm64ec["ARM64EC"]
    
    x64_opt["Set DETOURS_OPTION_PROCESSOR=X86\nSet DETOURS_OPTION_BITS=32"]
    ia64_opt["Set DETOURS_OPTION_PROCESSOR=X86\nSet DETOURS_OPTION_BITS=32"]
    x86_opt["Set DETOURS_OPTION_BITS=64"]
    
    start --> x64 --> x64_opt
    start --> ia64 --> ia64_opt
    start --> x86 --> x86_opt
    start --> arm
    start --> arm64
    start --> arm64ec
```

This enables scenarios like:
- 32-bit X86 code running on X64 processors
- 32-bit X86 code running on IA64 processors
- Potential 64-bit code on 32-bit X86 (preparation only)

Sources: [system.mak:72-105]()

## Sample Applications Build

Sample applications follow a common build pattern defined in `samples/common.mak`:

1. Include the common build settings
2. Define sample-specific libraries and flags
3. Specify the targets to build
4. Define rules for building each target

Each sample has its own makefile that can be built individually or as part of the full build.

Sources: [samples/disas/Makefile:1-76]()

## CI/CD Integration

The build system is designed to work with continuous integration pipelines, supporting automated builds across all supported architectures and configurations. Build options can be controlled through environment variables, making it easy to integrate with CI/CD systems.

Typical CI build matrix includes:
- All supported processors (X86, X64, ARM, ARM64, ARM64EC)
- Debug and Release configurations
- Test execution for validation

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CREDITS.md](CREDITS.md)
- [vc/Detours.sln](vc/Detours.sln)
- [vc/Detours.vcxproj](vc/Detours.vcxproj)
- [vc/Detours.vcxproj.filters](vc/Detours.vcxproj.filters)

</details>



This document provides a comprehensive overview of the Microsoft Detours repository structure, including the organization of source code, build system components, and sample applications. For information about building the library, see [Build Configuration](#4.2).

## Repository Overview

The Microsoft Detours codebase is organized into a structured directory hierarchy designed to separate core functionality from samples and build configuration.

```mermaid
graph TD
    root["Root Directory"]
    src["src/ - Core Library Source"]
    samples["samples/ - Example Applications"]
    vc["vc/ - Visual Studio Project Files"]
    system_mak["system.mak - Build System Configuration"]
    makefile["Makefile - Main Build Script"]
    
    root --> src
    root --> samples
    root --> vc
    root --> system_mak
    root --> makefile
    
    build_output["Build Output Directories"]
    bin["bin.ARCH.TYPE/ - Binary Output"]
    lib["lib.ARCH.TYPE/ - Libraries"]
    include["include/ - Generated Headers"]
    
    root --> build_output
    build_output --> bin
    build_output --> lib
    build_output --> include
```

Sources: [vc/Detours.vcxproj:1-708](), [.gitignore:1-42]()

## Core Source Code Structure

The `src` directory contains the core implementation of the Detours library. These files represent the fundamental components needed for function interception and instrumentation.

```mermaid
graph TD
    subgraph "Core API"
        detours_h["detours.h - Public API"]
        detours_cpp["detours.cpp - Core Implementation"]
        detver_h["detver.h - Version Information"]
    end
    
    subgraph "Function Manipulation"
        modules["modules.cpp - Module Management"]
        disasm["disasm.cpp - Instruction Parser"]
        image["image.cpp - PE Image Handling"]
        creatwth["creatwth.cpp - Process Creation"]
        uimports["uimports.cpp - Import Table Manipulation"]
    end
    
    subgraph "Architecture-Specific Disassemblers"
        disolx86["disolx86.cpp - x86"]
        disolx64["disolx64.cpp - x64"]
        disolarm["disolarm.cpp - ARM"]
        disolarm64["disolarm64.cpp - ARM64"]
        disolia64["disolia64.cpp - IA64"]
    end
    
    detours_h --- detours_cpp
    detours_cpp --> modules
    detours_cpp --> disasm
    detours_cpp --> image
    detours_cpp --> creatwth
    detours_cpp --> uimports
    
    disasm --> disolx86
    disasm --> disolx64
    disasm --> disolarm
    disasm --> disolarm64
    disasm --> disolia64
```

Sources: [vc/Detours.vcxproj:596-607](), [vc/Detours.vcxproj.filters:108-140]()

### Key Source Files

The core functionality is implemented in these primary source files:

| File | Purpose |
|------|---------|
| `detours.h` | Public API definitions for the Detours library |
| `detours.cpp` | Main implementation of the function interception mechanism |
| `disasm.cpp` | Generic instruction disassembly engine |
| `modules.cpp` | Module enumeration and management functions |
| `creatwth.cpp` | Process creation with DLL injection capabilities |
| `image.cpp` | PE image parsing and manipulation |
| `disolXXX.cpp` | Architecture-specific disassemblers |

Sources: [vc/Detours.vcxproj:596-607]()

## Sample Applications

The `samples` directory contains numerous example applications demonstrating various use cases for Detours. Each sample typically includes its own Makefile and source files.

```mermaid
flowchart TD
    samples["samples/"]
    common["common.mak - Shared Build Rules"]
    
    subgraph "Basic Examples"
        simple["simple/ - Basic Function Hooking"]
        sleep5["simple/sleep5.cpp - Target DLL"]
        slept["slept/ - Advanced Sleep Interception"]
        dynamic_alloc["dynamic_alloc/ - Dynamic Memory Allocation"]
    end
    
    subgraph "API Tracing Examples"
        traceapi["traceapi/ - API Call Tracing"]
        tracelnk["tracelnk/ - Dynamic Linking Tracing"]
        tracemem["tracemem/ - Memory API Tracing"]
        tracereg["tracereg/ - Registry API Tracing"]
        traceser["traceser/ - Serial Port API Tracing"]
        tracessl["tracessl/ - SSL API Tracing"]
        tracetcp["tracetcp/ - TCP API Tracing"]
    end
    
    subgraph "Utility Samples"
        withdll["withdll/ - Process Creation with DLL"]
        findfunc["findfunc/ - Function Finding"]
        setdll["setdll/ - DLL Redirection"]
    end
    
    samples --> common
    samples --> simple
    simple --> sleep5
    samples --> slept
    samples --> dynamic_alloc
    samples --> traceapi
    samples --> tracelnk
    samples --> tracemem
    samples --> tracereg
    samples --> traceser
    samples --> tracessl
    samples --> tracetcp
    samples --> withdll
    samples --> findfunc
    samples --> setdll
```

Sources: [vc/Detours.vcxproj:526-596](), [vc/Detours.vcxproj.filters:141-350]()

### Sample Categories

The samples are organized into several functional categories:

1. **Basic Examples** - Demonstrate fundamental Detours concepts:
   - `simple` - Basic function interception
   - `simple_safe` - Thread-safe function interception
   - `slept` - Advanced sleep function interception

2. **API Tracing** - Examples of tracing various Windows APIs:
   - `traceapi` - General API tracing
   - `tracetcp` - TCP/IP functions
   - `tracessl` - SSL functions
   - `tracereg` - Registry functions

3. **Utility Samples** - Tools for working with Detours:
   - `withdll` - Process creation with DLL injection
   - `findfunc` - Function finding and symbol testing
   - `setdll` - DLL redirection utility

Sources: [vc/Detours.vcxproj:526-596]()

## Build System Organization

Detours employs a dual build system approach, using both traditional Makefiles and Visual Studio project files.

```mermaid
graph TD
    subgraph "Makefile-Based Build"
        root_make["Makefile - Root Build Script"]
        system_mak["system.mak - System Configuration"]
        samples_make["samples/Makefile - Samples Build"]
        common_mak["samples/common.mak - Common Rules"]
    end
    
    subgraph "Visual Studio Integration"
        detours_sln["vc/Detours.sln - Solution File"]
        detours_vcxproj["vc/Detours.vcxproj - Project File"]
        filters["vc/Detours.vcxproj.filters - File Organization"]
    end
    
    root_make --> system_mak
    root_make --> samples_make
    samples_make --> common_mak
    
    detours_sln --> detours_vcxproj
    detours_vcxproj --> root_make
    detours_vcxproj --> filters
    
    subgraph "Build Configurations"
        arch["Architectures: x86, x64, ARM, ARM64, ARM64EC"]
        config["Configurations: Debug, Release"]
        runtime["Runtime: MD (Multithreaded DLL), MDd (Debug)"]
    end
    
    detours_vcxproj --> arch
    detours_vcxproj --> config
    detours_vcxproj --> runtime
```

Sources: [vc/Detours.vcxproj:1-47](), [vc/Detours.sln:1-47]()

### Primary Build Components

1. **Makefile System**:
   - `Makefile` - Root makefile that orchestrates the build process
   - `system.mak` - Defines system-specific variables and configurations
   - `samples/common.mak` - Common definitions for building samples

2. **Visual Studio Integration**:
   - `vc/Detours.sln` - Solution file for Visual Studio
   - `vc/Detours.vcxproj` - Project file that defines build configurations
   - `vc/Detours.vcxproj.filters` - Organizes files into logical groups

The Visual Studio project serves as a wrapper around the Makefile system. The project is configured as a Makefile project type, which sets environment variables and invokes the root Makefile:

```
SET DETOURS_TARGET_PROCESSOR=$(Platform)
cd ..
nmake
```

Sources: [vc/Detours.vcxproj:148-159](), [vc/Detours.vcxproj:233-243]()

## Build Output Structure

When built, Detours generates the following output directories:

| Directory | Contents |
|-----------|----------|
| `bin.ARCH.TYPE/` | Compiled executable files and DLLs |
| `lib.ARCH.TYPE/` | Static libraries (.lib files) |
| `include/` | Public header files |
| `obj.ARCH.TYPE/` | Intermediate object files |

Where:
- `ARCH` is the target architecture (X86, X64, ARM, ARM64, ARM64EC)
- `TYPE` is the build configuration (Debug, Release, DebugMDd, ReleaseMD)

The output structure is designed to support building for multiple architectures and configurations without conflicts.

Sources: [.gitignore:25-39](), [vc/Detours.vcxproj:3-43]()

## Platform Support

Detours supports multiple CPU architectures through architecture-specific disassemblers and build configurations:

| Architecture | Disassembler | Build Configuration |
|--------------|--------------|---------------------|
| x86 (32-bit) | disolx86.cpp | X86 |
| x64 (64-bit) | disolx64.cpp | X64 |
| ARM | disolarm.cpp | ARM |
| ARM64 | disolarm64.cpp | ARM64 |
| ARM64EC | (Uses ARM64) | ARM64EC |
| IA64 (Itanium) | disolia64.cpp | IA64 (legacy) |

Each architecture has dedicated disassembler code to handle the specific instruction set nuances required for function interception.

Sources: [vc/Detours.vcxproj:599-603](), [vc/Detours.vcxproj:4-43]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/common.mak](samples/common.mak)
- [samples/disas/Makefile](samples/disas/Makefile)
- [src/Makefile](src/Makefile)
- [system.mak](system.mak)

</details>



## Purpose and Overview

This document details the build configuration system used in the Microsoft Detours library. It covers the build options, architecture support, compiler flags, and output directory structure used by the Detours build system. For information about the overall project structure, see [Project Structure](#4.1), and for details on the CI/CD pipeline, see [CI/CD Pipeline](#4.3).

The Detours build system uses makefiles with a hierarchical configuration approach to support multiple processor architectures and build options while maintaining consistent compiler and linker settings across the codebase.

## Build System Architecture

The Detours build system is organized as a hierarchical structure of makefiles with inheritance through the `!include` directive. The system is designed to centralize configuration options while allowing component-specific customization.

```mermaid
flowchart TD
    A["system.mak"] --> B["src/Makefile"]
    A --> C["samples/common.mak"]
    C --> D["samples/*/Makefile"]
    
    subgraph "Core Configuration"
        A
    end
    
    subgraph "Library Build"
        B
    end
    
    subgraph "Samples"
        C
        D
    end
```

**Key roles of each file:**

- **system.mak**: Establishes target processor, debug configuration, and directory structure
- **src/Makefile**: Compiles the Detours library itself
- **samples/common.mak**: Provides common build settings for all samples
- **Individual sample makefiles**: Build specific sample applications

Sources: [system.mak:1-146](), [src/Makefile:1-128](), [samples/common.mak:1-98]()

## Processor Architecture Configuration

Detours supports multiple processor architectures through a sophisticated detection and configuration system. The build system first attempts to detect the target architecture from environment variables, then configures architecture-specific options.

```mermaid
flowchart TD
    A["Architecture Detection"] --> B{"DETOURS_TARGET_PROCESSOR\nspecified?"}
    B -->|"Yes"| D["Use specified value"]
    B -->|"No"| C{"VSCMD_ARG_TGT_ARCH\navailable?"}
    C -->|"Yes"| E["Use Visual Studio\ntarget architecture"]
    C -->|"No"| F{"Check PROCESSOR_ARCHITEW6432\nand PROCESSOR_ARCHITECTURE"}
    F --> G["Normalize to uppercase"]
    G --> H{"Map WIN32→X86\nAMD64→X64"}
    
    H --> I["Set DETOURS_BITS\n(32 or 64)"]
    I --> J["Configure architecture-specific\ncompiler and linker flags"]
```

### Supported Architectures

| Architecture | Description                                     | Bit Size | Special Compiler Flags                    |
|-------------|-------------------------------------------------|----------|------------------------------------------|
| X86         | 32-bit x86 (Intel/AMD)                          | 32       | -                                        |
| X64         | 64-bit x86-64 (Intel/AMD)                       | 64       | -                                        |
| IA64        | 64-bit Itanium                                  | 64       | `/wd4163`                                |
| ARM         | 32-bit ARM                                      | 32       | `/D_ARM_WINAPI_PARTITION_DESKTOP_SDK_AVAILABLE` |
| ARM64       | 64-bit ARM                                      | 64       | -                                        |
| ARM64EC     | ARM64 Emulation Compatible                      | 64       | `/arm64EC`, `/machine:arm64x`            |

Sources: [system.mak:10-105](), [samples/common.mak:41-75]()

## Build Options

The Detours build system supports several configuration options that affect how the library is compiled.

### Debug Configuration

The build system supports Debug and Release configurations controlled by the `DETOURS_CONFIG` variable. When set to "Debug", it enables debug information and symbols.

```
!IF "$(DETOURS_CONFIG)" == "Debug"
DETOURS_DEBUG=1
!ELSE
DETOURS_DEBUG=0
!ENDIF
```

### Source Browsing

The `DETOURS_SOURCE_BROWSING` option enables source browsing information during compilation. When enabled, it generates .bsc files and adds `/FR` to the compiler flags.

```mermaid
flowchart TD
    A["DETOURS_SOURCE_BROWSING"] -->|"1"| B["Enable source browsing\n/FR flag"]
    A -->|"0"| C["Disable source browsing\nStandard include paths"]
```

### Windows API Targeting

For legacy Windows 7 support with newer compilers, the build system adds the `/D_USING_V110_SDK71_` flag when `DETOURS_WIN_7` and `DETOURS_CL_17_OR_NEWER` are defined.

Sources: [system.mak:108-113](), [src/Makefile:15-25](), [samples/common.mak:15-32]()

## Output Directory Structure

The build system creates architecture and configuration-specific directories for output files to keep builds for different architectures separated.

```mermaid
flowchart TD
    A["ROOT Directory"] --> B["include/\nHeader Files"]
    A --> C["lib.{ARCH}{CONFIG}/\nLibrary Files"]
    A --> D["bin.{ARCH}{CONFIG}/\nBinary Files"]
    A --> E["obj.{ARCH}{CONFIG}/\nObject Files"]
    
    subgraph "Architecture-specific Directories"
        F["lib.x86 / bin.x86 / obj.x86"]
        G["lib.x64 / bin.x64 / obj.x64"]
        H["lib.arm / bin.arm / obj.arm"]
        I["lib.arm64 / bin.arm64 / obj.arm64"]
        J["lib.ia64 / bin.ia64 / obj.ia64"]
    end
```

The directory name structure follows this pattern:
- `lib.{architecture}{configuration}` - Library output
- `bin.{architecture}{configuration}` - Binary executables
- `obj.{architecture}{configuration}` - Object files

For example, a 64-bit x86 debug build would use:
- `lib.x64Debug` - For library files
- `bin.x64Debug` - For executables
- `obj.x64Debug` - For object files

Sources: [system.mak:115-145]()

## Compiler and Linker Configuration

The build system defines specific compiler and linker flags based on the target architecture and build options.

### Common Compiler Flags

| Category | Flags | Description |
|----------|-------|-------------|
| Core Flags | `/nologo /W4 /WX /Zi /MT` | Disable logo, enable warnings, treat warnings as errors, enable debugging information, use static runtime |
| Warning Options | `/we4777 /we4800` | Treat specific warnings as errors |
| Optimization | `/Od` | Disable optimizations (for debugging) |
| Debugging | `/DDETOUR_DEBUG=$(DETOURS_DEBUG)` | Set debug level macro |
| Code Generation | `/Gy /Gm- /Zl` | Enable function-level linking, disable minimal rebuild, remove default library name |

### Architecture-Specific Flags

The build system sets specific compiler and linker flags for each supported architecture:

```mermaid
flowchart TD
    A["Architecture-Specific Configuration"] --> B{"Processor?"}
    
    B -->|"X86"| C["ASM=ml"]
    B -->|"X64"| D["ASM=ml64"]
    B -->|"IA64"| E["ASM=ias\nAFLAGS=-F COFF32_PLUS\n/wd4163"]
    B -->|"ARM"| F["ASM=armasm\nAFLAGS=-coff_thumb2_only\n/D_ARM_WINAPI_PARTITION_DESKTOP_SDK_AVAILABLE"]
    B -->|"ARM64"| G["ASM=armasm64"]
    B -->|"ARM64EC"| H["ASM=ml64\n/arm64EC\n/machine:arm64x"]
```

Sources: [src/Makefile:19-44](), [samples/common.mak:25-74]()

## Customizing the Build

The build system allows customization through the following methods:

1. **Environment variables** - Set variables before running the build
2. **Command line parameters** - Pass variables directly to nmake
3. **Modifying makefile targets** - Create custom targets in component makefiles

### Key Customizable Variables

| Variable | Purpose | Default | File |
|----------|---------|---------|------|
| `DETOURS_TARGET_PROCESSOR` | Target architecture | Auto-detected | system.mak |
| `DETOURS_CONFIG` | Build configuration | "" (Release) | system.mak |
| `DETOURS_SOURCE_BROWSING` | Enable source browsing | 0 | system.mak |
| `CLIB` | C runtime library | `/MT` (static) | samples/common.mak |
| `ROOT` | Root directory path | `..` or `../..` | makefiles |

### Example: Custom Build Command

To build the Detours library for ARM64 in Debug configuration:

```
nmake DETOURS_TARGET_PROCESSOR=ARM64 DETOURS_CONFIG=Debug
```

Sources: [system.mak:10-17](), [system.mak:108-113](), [samples/common.mak:21-23]()

## Cross-Architecture Support

Detours includes support for targeting multiple architectures from a single build environment. The `DETOURS_OPTION_PROCESSOR` variable configures options for when code from one instruction set architecture will run on another (e.g., x86 code on x64 processor).

```
!IF "$(DETOURS_TARGET_PROCESSOR)" == "X64"
DETOURS_OPTION_PROCESSOR=X86
DETOURS_OPTION_BITS=32
!ELSEIF "$(DETOURS_TARGET_PROCESSOR)" == "IA64"
DETOURS_OPTION_PROCESSOR=X86
DETOURS_OPTION_BITS=32
```

This configuration is particularly important for the 64-bit platforms where 32-bit code might need special handling.

Sources: [system.mak:72-105]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [samples/traceapi/_win32.cpp](samples/traceapi/_win32.cpp)

</details>



This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Microsoft Detours library. The pipeline automates the building, testing, and analysis of the codebase across multiple platforms and architectures to ensure code quality and reliability. For information about the build configuration process, see [Build Configuration](#4.2).

## Overview

The Detours CI/CD pipeline is implemented using GitHub Actions, which automatically builds and tests the codebase whenever changes are pushed to the main branch or when pull requests targeting the main branch are created. The pipeline uses a build matrix to test across multiple Windows versions, processor architectures, and build configurations.

### Workflow Diagram

```mermaid
flowchart TD
    subgraph "Trigger Events"
        push["Push to main branch"]
        pr["Pull Request to main branch"]
    end

    subgraph "Build Matrix Generation"
        matrix["Build Matrix\n- OS: Windows 2019, 2022\n- Arch: x86, x64, x64_arm64\n- Config: Debug, Release"]
    end

    subgraph "Build Process"
        checkout["Checkout Repository"]
        setup["Configure MSVC Compiler"]
        codeql["Initialize CodeQL"]
        build["Build Detours"]
        test["Run Unit Tests"]
        artifacts["Upload Artifacts"]
        analyze["Perform CodeQL Analysis"]
    end

    push --> matrix
    pr --> matrix
    matrix --> checkout
    checkout --> setup
    setup --> codeql
    codeql --> build
    build --> test
    test --> artifacts
    artifacts --> analyze
```

Sources: [.github/workflows/main.yml:1-75]()

## Build Matrix

The pipeline uses a build matrix strategy to test various combinations of operating systems, architectures, and build configurations. This ensures that Detours functions correctly across all supported platforms.

### Matrix Dimensions

```mermaid
graph TD
    subgraph "OS"
        win2019["Windows 2019"]
        win2022["Windows 2022"]
    end

    subgraph "Architecture"
        x86["x86"]
        x64["x64"]
        arm64["x64_arm64"]
    end

    subgraph "Configuration"
        debug["Debug"]
        release["Release"]
    end

    win2019 --> x86 & x64 & arm64
    win2022 --> x86 & x64 & arm64
    x86 --> debug & release
    x64 --> debug & release
    arm64 --> debug & release
```

Sources: [.github/workflows/main.yml:23-30]()

The build matrix generates 12 different build combinations:
- 2 operating systems × 3 architectures × 2 configurations = 12 builds

| OS | Architecture | Configuration |
|----|-------------|--------------|
| Windows 2019 | x86 | Debug |
| Windows 2019 | x86 | Release |
| Windows 2019 | x64 | Debug |
| Windows 2019 | x64 | Release |
| Windows 2019 | x64_arm64 | Debug |
| Windows 2019 | x64_arm64 | Release |
| Windows 2022 | x86 | Debug |
| Windows 2022 | x86 | Release |
| Windows 2022 | x64 | Debug |
| Windows 2022 | x64 | Release |
| Windows 2022 | x64_arm64 | Debug |
| Windows 2022 | x64_arm64 | Release |

Sources: [.github/workflows/main.yml:25-30]()

## Pipeline Steps

The CI/CD pipeline consists of several sequential steps that are executed for each build matrix combination.

### Repository Checkout

The pipeline starts by checking out the repository code using the GitHub-provided `actions/checkout` action.

Sources: [.github/workflows/main.yml:33-34]()

### Compiler Setup

The build environment is configured using the `ilammy/msvc-dev-cmd` action, which sets up the MSVC compiler for the specified architecture.

Sources: [.github/workflows/main.yml:37-40]()

### Static Code Analysis

For specific build combinations (Windows 2019 with Debug configuration), the pipeline initializes CodeQL for C++ code analysis. This step is essential for identifying potential security vulnerabilities and code quality issues.

```mermaid
flowchart LR
    subgraph "CodeQL Process"
        init["Initialize CodeQL Analysis"]
        build["Build Codebase"]
        analyze["Run CodeQL Analysis"]
    end

    init --> build --> analyze
    
    subgraph "Security Scanning"
        queries["CodeQL Queries"]
        secIssues["Security Issues"]
        qualIssues["Quality Issues"]
    end
    
    analyze --> queries
    queries --> secIssues
    queries --> qualIssues
```

Sources: [.github/workflows/main.yml:42-47](), [.github/codeql/codeql-config.yml:1-6]()

The CodeQL analysis uses two query types:
- Security and quality queries
- Extended security queries

These queries help identify issues like memory leaks, buffer overflows, and other common security vulnerabilities.

Sources: [.github/codeql/codeql-config.yml:4-6]()

### Build Process

The build process uses `nmake` to compile the Detours library for the current architecture and configuration. The build environment is configured with the following variables:

- `DETOURS_TARGET_PROCESSOR`: Sets the target processor architecture
- `DETOURS_CONFIG`: Sets the build configuration (Debug or Release)
- `DETOURS_ANALYZE`: Enables MSVC analysis during build (set to true)
- `CL`: Compiler flags, including `/MP` for parallel compilation

Sources: [.github/workflows/main.yml:49-54](), [.github/workflows/main.yml:3-8]()

### Unit Tests

After the build completes successfully, the pipeline runs unit tests for x86 and x64 architectures (ARM64 tests are skipped). The tests are executed by changing to the `tests` directory and running `nmake test`.

Sources: [.github/workflows/main.yml:56-61]()

### Artifact Collection

The pipeline collects and uploads build artifacts for each build configuration, which include:

- Library files (`lib.*/`)
- Binary files (`bin.*/`)
- Include files (`include/`)

These artifacts are named according to the OS, architecture, and configuration they were built with.

Sources: [.github/workflows/main.yml:63-70]()

## Relationship to Codebase

The CI/CD pipeline is closely integrated with the Detours codebase structure. The following diagram illustrates how the pipeline interacts with key components of the codebase:

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        workflow["main.yml Workflow"]
        buildStep["nmake Build Step"]
        testStep["nmake test Step"]
    end

    subgraph "Build System"
        makefile["Root Makefile"]
        system_mak["system.mak"]
        common_mak["common.mak"]
        tests_make["tests/Makefile"]
    end

    subgraph "Source Code"
        core["Core Library\nsrc/*.cpp, src/*.h"]
        tests["Test Suite\ntests/*.cpp"]
    end

    workflow --> buildStep
    buildStep --> makefile
    makefile --> system_mak
    makefile --> core
    
    workflow --> testStep
    testStep --> tests_make
    tests_make --> tests
    tests_make --> common_mak
```

Sources: [.github/workflows/main.yml:49-54](), [.github/workflows/main.yml:56-61]()

## Pull Request Validation

The CI/CD pipeline serves as an important validation step for pull requests. Contributors need to ensure that their changes pass all pipeline checks before they can be merged. The pipeline verification helps maintain the quality and compatibility of the codebase.

The project maintains a pull request template that guides contributors through important considerations before submitting their changes:

- Ensuring no API breaks
- Testing the changes
- Confirming original authorship
- Checking license compatibility

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-14]()

## Bug Reporting and Integration

When bugs are discovered in the Detours library, the CI/CD pipeline plays a crucial role in validating bug fixes. The project provides a bug report template that encourages users to include:

- A clear description of the bug
- A command-line test case that reproduces the issue
- Expected behavior
- Detours version information

These reports help maintainers reproduce and fix issues, which are then validated by the CI/CD pipeline to ensure the fixes don't introduce regressions.

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-73]()

## Conclusion

The Detours CI/CD pipeline provides a robust system for ensuring code quality across multiple platforms and architectures. By automating the build, test, and analysis processes, it helps maintain the high standards required for a library that performs critical function interception operations. The pipeline is an essential part of the development workflow, validating all changes before they're integrated into the main codebase.

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [samples/Makefile](samples/Makefile)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)

</details>



The Microsoft Detours library includes a comprehensive collection of sample applications that demonstrate its API functionality and usage patterns. These samples serve as practical examples for developers looking to implement function interception, instrumentation, and DLL injection techniques in their applications.

This page provides an overview of the sample applications included in the Detours codebase, their purposes, and how they showcase different aspects of the library's capabilities. For information about the core API itself, see [Core API](#2), and for details about specific components like the transaction system, see [Transaction System](#2.3).

## Sample Applications Overview

The Detours sample applications are organized in the `/samples` directory and demonstrate various aspects of API hooking, function interception, and process manipulation. Each sample is designed to showcase specific capabilities of the Detours library.

```mermaid
flowchart TD
    subgraph "Sample Categories"
        Basic["Basic Hooking Techniques"]
        Tracing["Tracing & Instrumentation"]
        Utilities["Process & DLL Utilities"]
        MemMgmt["Memory Management"]
        COM["COM Object Manipulation"]
        Network["Network Communication"]
    end

    subgraph "Basic Samples"
        simple["simple\nBasic function hooking"]
        simple_safe["simple_safe\nSafe hooking patterns"]
        slept["slept\nSleep function interception"]
    end

    subgraph "Tracing Samples"
        syelog["syelog\nSystem event logging utility"]
        traceapi["traceapi\nAPI call tracing"]
        tracemem["tracemem\nMemory allocation tracing"]
        tracereg["tracereg\nRegistry access tracing"]
        traceser["traceser\nSerial port tracing"]
        tracessl["tracessl\nSSL tracing"]
        tracetcp["tracetcp\nTCP communication tracing"]
        tracelnk["tracelnk\nLink tracing"]
    end

    subgraph "Utility Samples"
        setdll["setdll\nModify DLL imports"]
        withdll["withdll\nRun program with DLL"]
        dumpe["dumpe\nDump PE file information"]
        dumpi["dumpi\nDump import tables"]
        findfunc["findfunc\nFunction finding"]
        tryman["tryman\nModule enumeration"]
        impmunge["impmunge\nImport table manipulation"]
    end

    Basic --> simple
    Basic --> simple_safe
    Basic --> slept
    
    Tracing --> syelog
    Tracing --> traceapi
    Tracing --> tracemem
    Tracing --> tracereg
    Tracing --> traceser
    Tracing --> tracessl
    Tracing --> tracetcp
    Tracing --> tracelnk
    
    Utilities --> setdll
    Utilities --> withdll
    Utilities --> dumpe
    Utilities --> dumpi
    Utilities --> findfunc
    Utilities --> tryman
    Utilities --> impmunge
    
    MemMgmt --> dynamic_alloc["dynamic_alloc\nDynamic memory allocation"]
    MemMgmt --> region["region\nMemory region manipulation"]
    
    COM --> comeasy["comeasy\nCOM object basics"]
    COM --> commem["commem\nCOM memory manipulation"]
    
    Network --> cping["cping\nNetwork communication"]
```

Sources: [samples/Makefile:19-94]()

## Key Sample Categories

### Basic Function Interception

The most fundamental samples demonstrate how to intercept (detour) function calls, modify their behavior, and call the original function through a trampoline.

| Sample | Description | Key Techniques |
|--------|-------------|----------------|
| simple | Basic function interception | DetourAttach, DetourDetach |
| simple_safe | Thread-safe function interception | Transaction system, thread synchronization |
| slept | Intercepts the Sleep function | API hooking, function parameter manipulation |

These samples demonstrate the core workflow of the Detours library:
1. Begin a transaction
2. Update thread states
3. Attach detours to functions
4. Commit the transaction

Sources: [samples/Makefile:22-26]()

### Tracing and Instrumentation

A significant set of samples focuses on tracing API calls and instrumenting applications to monitor their behavior. These samples use Detours to intercept various system APIs and log their usage.

```mermaid
graph TD
    subgraph "Tracing Architecture"
        App["Target Application"]
        Detours["Detours Hooking Engine"]
        Hook["Hook Functions\n(DetourAttach)"]
        Original["Original Functions\n(Trampolines)"]
        Logger["syelog\nEvent Logging System"]
        
        App --> |"Function call"| Hook
        Hook --> |"Log entry/parameters"| Logger
        Hook --> |"Continue execution"| Original
        Original --> |"Return to hook"| Hook
        Hook --> |"Log exit/return values"| Logger
        Hook --> |"Return to application"| App
        
        Detours -.-> |"Creates"| Hook
        Detours -.-> |"Creates"| Original
    end
```

| Sample | Description | APIs Traced |
|--------|-------------|-------------|
| traceapi | General API call tracing | Various Win32 APIs |
| tracemem | Memory allocation tracing | HeapAlloc, VirtualAlloc, etc. |
| tracereg | Registry access tracing | RegCreateKey, RegSetValue, etc. |
| traceser | Serial port communication | CreateFile, ReadFile, WriteFile |
| tracessl | SSL communication tracing | SSL APIs |
| tracetcp | TCP communication tracing | Winsock APIs |
| tracelnk | Link tracing | Linker functions |

The `syelog` utility underlies many of these tracing samples, providing a common logging mechanism with configurable facilities and severity levels.

Sources: [samples/Makefile:69-85](), [samples/syelog/syelog.cpp:726-845]()

### Process and DLL Utilities

Several samples demonstrate how to manipulate processes and DLLs, which is essential for instrumenting applications without modifying their source code.

```mermaid
flowchart TD
    subgraph "Process & DLL Manipulation"
        direction LR
        SetDLL["setdll\nModify import tables"]
        WithDLL["withdll\nInject DLL at process start"]
        DumpE["dumpe\nExamine PE structure"]
        DumpI["dumpi\nExamine import tables"]
        FindFunc["findfunc\nLocate functions"]
        TryMan["tryman\nModule enumeration"]
        ImpMunge["impmunge\nImport table modification"]
    end
    
    subgraph "Process Creation Flow"
        direction TB
        CreateProcess["CreateProcess API"]
        CreateDLL["DetourCreateProcessWithDll"]
        InjectDLL["Inject detour DLL"]
        UpdateImports["Update import tables"]
        RunProcess["Execute target process"]
        
        CreateProcess --> CreateDLL
        CreateDLL --> InjectDLL
        InjectDLL --> UpdateImports
        UpdateImports --> RunProcess
    end
    
    WithDLL -.-> CreateDLL
    ImpMunge -.-> UpdateImports
    SetDLL -.-> UpdateImports
    DumpE & DumpI & FindFunc & TryMan -.-> |"Analysis Tools"| Process
```

These utilities demonstrate different approaches to DLL injection and process creation, which are core techniques for instrumenting existing applications without source code modification.

Sources: [samples/Makefile:28-31](), [samples/tryman/tstman.cpp:54-112]()

### Memory Management

Samples that demonstrate memory allocation and management techniques when working with Detours:

| Sample | Description | Key Techniques |
|--------|-------------|----------------|
| dynamic_alloc | Dynamic memory allocation with Detours | Managing allocations during hooking |
| region | Memory region manipulation | Working with memory pages |
| talloc | Thread allocation (X64/IA64) | Thread-specific allocation strategies |

These samples are particularly useful for understanding how to handle memory safely when intercepting functions that may allocate or free memory.

Sources: [samples/Makefile:92-93](), [samples/Makefile:64-68]()

## Sample Applications Architecture

The following diagram illustrates how the sample applications relate to the core Detours components:

```mermaid
graph LR
    subgraph "Detours Core"
        DetourAPI["detours.h API"]
        DetourImpl["detours.cpp Implementation"]
        Disasm["Disassembly Engine"]
        Modules["Module Management"]
        Transaction["Transaction System"]
    end
    
    subgraph "Sample Applications"
        direction TB
        Basic["Basic Hooking Samples"]
        Tracing["Tracing Samples"]
        Utilities["Utility Samples"]
        Memory["Memory Management Samples"]
        COM["COM Samples"]
    end
    
    Basic --> DetourAPI
    Tracing --> DetourAPI
    Utilities --> DetourAPI
    Memory --> DetourAPI
    COM --> DetourAPI
    
    DetourAPI --> DetourImpl
    DetourImpl --> Disasm
    DetourImpl --> Modules
    DetourImpl --> Transaction
```

Sources: [samples/Makefile](), [README.md:3-12]()

## Key Sample Applications

### syelog - System Event Logging

The `syelog` utility provides a logging infrastructure used by many of the tracing samples. It implements a named pipe communication system for sending log messages between processes.

Key features:
- Message severity levels
- Facility identification
- Process identification
- Timestamp recording
- Thread-safe logging

This sample demonstrates how to create a robust logging system that can be used by multiple instrumented applications simultaneously.

Sources: [samples/syelog/syelog.cpp:726-845]()

### traceapi - API Call Tracing

The `traceapi` sample demonstrates how to create a general-purpose API tracing system using Detours. It intercepts various Win32 APIs and logs their usage, including parameters and return values.

This sample showcases:
- How to intercept a wide range of API functions
- Parameter and return value logging
- Entry and exit tracing
- Integration with the syelog system

### withdll - DLL Injection

The `withdll` utility demonstrates how to launch a process with a DLL injected at startup. This is a key technique for instrumenting applications without modifying their source code.

It uses the `DetourCreateProcessWithDll` function to:
1. Create a suspended process
2. Inject the specified DLL
3. Resume the process execution

This sample is often used as a launching point for other instrumentation techniques.

### findfunc - Function Finding

The `findfunc` sample demonstrates how to locate functions in loaded modules, which is a prerequisite for detouring them. It shows how to:

- Enumerate loaded modules
- Find functions by name
- Verify function signatures
- Locate function entry points

This is essential knowledge for creating detours on functions that may not be directly imported by a module.

Sources: [samples/tryman/tstman.cpp:276-289]()

## Platform-Specific Samples

Some samples are designed for specific processor architectures:

| Sample | x86 | x64 | ARM | ARM64 | IA64 |
|--------|-----|-----|-----|-------|------|
| excep | ✓ | | | | |
| talloc | | ✓ | | | ✓ |
| member | ✓ | ✓ | | | |
| findfunc | ✓ | ✓ | ✓ | | |
| einst | ✓ | ✓ | ✓ | | |

These samples demonstrate architecture-specific techniques and considerations when using Detours.

Sources: [samples/Makefile:44-62]()

## Building and Running Samples

The sample applications are built using the build system defined in the `/samples` directory. Each sample has its own Makefile and can be built individually or as part of the entire suite.

To build all samples:
```
cd samples
nmake
```

To build a specific sample:
```
cd samples/[sample_name]
nmake
```

Most samples include test targets that demonstrate their functionality:
```
cd samples/[sample_name]
nmake test
```

Sources: [samples/Makefile:19-94](), [samples/Makefile:238-320]()

## Common Patterns in Sample Applications

Across the sample applications, several common patterns emerge that demonstrate best practices for using Detours:

1. **Transaction System Usage**
   ```
   DetourTransactionBegin();
   DetourUpdateThread(GetCurrentThread());
   DetourAttach(&(PVOID&)OriginalFunction, MyFunction);
   DetourTransactionCommit();
   ```

2. **Original Function Calling**
   ```
   // Inside detour function
   BOOL MyFunction(PARAMETERS)
   {
       // Pre-processing
       BOOL result = OriginalFunction(PARAMETERS);
       // Post-processing
       return result;
   }
   ```

3. **Process Creation with DLL Injection**
   ```
   DetourCreateProcessWithDllEx(application, commandLine, 
                               processAttributes, threadAttributes,
                               inheritHandles, creationFlags,
                               environment, currentDirectory,
                               startupInfo, processInformation,
                               dllPath, createProcessFunction);
   ```

These patterns demonstrate the core techniques that most Detours-based applications will use.

Sources: [samples/tryman/tstman.cpp:295-300](), [samples/tryman/tstman.cpp:54-112]()

---

# Page: Function Finding and Symbol Testing

# Function Finding and Symbol Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/einst/Makefile](samples/einst/Makefile)
- [samples/findfunc/Makefile](samples/findfunc/Makefile)
- [samples/findfunc/extend.cpp](samples/findfunc/extend.cpp)
- [samples/findfunc/symtest.cpp](samples/findfunc/symtest.cpp)

</details>



## Purpose and Scope

This document describes the function finding and symbol testing capabilities in the Microsoft Detours library. These features allow developers to locate function addresses by name, even when the functions are not exported directly in the DLL's export table, by leveraging debug symbols and other techniques. This functionality is essential for intercepting functions that might otherwise be difficult to access through standard methods.

For information about the broader API and interception mechanism, see [Core API](#2) and [Function Interception Mechanism](#2.2).

## Overview of Function Finding and Symbol Testing

Microsoft Detours provides mechanisms to locate functions in loaded modules, whether they are explicitly exported or only accessible through debug symbols. This capability is essential for the library's core purpose of function interception.

```mermaid
graph TD
    subgraph "Function Discovery Methods"
        ExportTable["Export Table Lookup"]
        SymbolTable["Debug Symbol Lookup\n(dbghelp.dll)"]
    end
    
    subgraph "Detours API"
        FindFunction["DetourFindFunction()"]
        EnumModules["DetourEnumerateModules()"]
    end
    
    subgraph "Sample Applications"
        FindFuncApp["findfunc.exe\n(Function Finding Demo)"]
        SymTestApp["symtest.exe\n(Symbol Testing Demo)"]
    end
    
    FindFunction --> ExportTable
    FindFunction --> SymbolTable
    EnumModules --> FindFunction
    
    FindFuncApp --> FindFunction
    SymTestApp --> SymbolTable
```

Sources: [samples/findfunc/extend.cpp:51-69](), [samples/findfunc/symtest.cpp:258-378]()

## The DetourFindFunction API

The `DetourFindFunction` API is a core component that enables finding function addresses by name within a specific module. It works in two modes:

1. **Export Table Search**: First attempts to find the function in the module's export table
2. **Symbol-Based Search**: If the export search fails, it can use debug symbols to locate non-exported functions

The function signature is:

```
PVOID WINAPI DetourFindFunction(PCSTR pszModule, PCSTR pszFunction);
```

Where:
- `pszModule`: The name of the module containing the function (e.g., "kernel32.dll")
- `pszFunction`: The name of the function to find

### Function Finding Process

```mermaid
flowchart TD
    Start["DetourFindFunction()"] --> FindModule["Locate Module\nin Memory"]
    FindModule --> CheckExport["Check Export\nTable"]
    
    CheckExport --> ExportDecision{"Function\nExported?"}
    ExportDecision -->|"Yes"| ReturnExport["Return Function\nAddress"]
    
    ExportDecision -->|"No"| CheckSymbols["Attempt Symbol\nLookup"]
    CheckSymbols --> SymbolDecision{"Symbols\nAvailable?"}
    
    SymbolDecision -->|"Yes"| ReturnSymbol["Return Symbol\nAddress"]
    SymbolDecision -->|"No"| ReturnNull["Return NULL"]
    
    ReturnExport --> End["End"]
    ReturnSymbol --> End
    ReturnNull --> End
```

Sources: [samples/findfunc/extend.cpp:51-69]()

## Function Finding Sample Application

The `findfunc.exe` sample demonstrates how to use Detours to find and intercept both exported and non-exported functions. It works with two DLLs:

1. `target<bits>.dll`: Contains the target functions to be intercepted
2. `extend<bits>.dll`: Contains the detour functions and demonstration code

### Key Components and Workflow

```mermaid
sequenceDiagram
    participant App as "findfunc.exe"
    participant Extend as "extend<bits>.dll"
    participant Target as "target<bits>.dll"
    
    App->>Target: Load DLL (LoadLibrary)
    App->>App: Call Target function
    Target->>Target: Execute original code
    
    Note over App,Target: Without detour
    
    App->>Extend: Load DLL (withdll.exe)
    Extend->>Target: Find Target function (DetourFindFunction)
    Extend->>Extend: Create Detour (DetourAttach)
    App->>App: Call Target function
    App->>Extend: Jump to detour function
    Extend->>Target: Call original via trampoline
    Target->>Extend: Return to detour
    Extend->>App: Return to caller
    
    Note over App,Target: With detour
```

Sources: [samples/findfunc/Makefile:152-172](), [samples/findfunc/extend.cpp:22-42]()

## Symbol Testing

The `symtest.exe` application demonstrates how to use debug symbols to locate functions in loaded modules, using the Windows Debug Help Library (`dbghelp.dll`).

### Symbol Testing Process

```mermaid
flowchart TD
    Start["symtest.exe"] --> LoadDbgHelp["Load dbghelp.dll"]
    LoadDbgHelp --> InitSym["Initialize Symbol Handler\n(SymInitialize)"]
    InitSym --> SetOptions["Set Symbol Options\n(SymSetOptions)"]
    SetOptions --> LoadModule["Load Module Symbols\n(SymLoadModule64)"]
    LoadModule --> EnumModules["Enumerate Modules\n(SymEnumerateModules64)"]
    EnumModules --> EnumSymbols["Enumerate Symbols\n(SymEnumSymbols)"]
    EnumSymbols --> FindSymbols["Find Specific Symbols\n(SymFromName)"]
    FindSymbols --> TestTarget["Test Target() Function"]
```

The symbol testing sample performs the following key operations:

1. Loads the Windows Debug Help Library (`dbghelp.dll`)
2. Initializes the symbol handler for the current process
3. Sets appropriate symbol options
4. Loads symbols for the target module
5. Enumerates all loaded modules
6. Enumerates symbols in the target module
7. Looks up specific functions by name (e.g., "Target" and "Hidden")
8. Tests calling the identified functions

Sources: [samples/findfunc/symtest.cpp:165-383]()

### Debug Symbol API Usage

The symbol testing sample demonstrates the use of several important functions from the Windows Debug Help Library:

| Function | Purpose |
|----------|---------|
| `SymInitialize` | Initialize the symbol handler for a process |
| `SymSetOptions` | Configure symbol handling options |
| `SymLoadModule64` | Load symbols for a specific module |
| `SymEnumerateModules64` | Enumerate all modules with loaded symbols |
| `SymEnumSymbols` | Enumerate all symbols in a module |
| `SymFromName` | Look up a specific symbol by name |
| `SymGetModuleInfo64` | Retrieve information about a module |

Sources: [samples/findfunc/symtest.cpp:36-74](), [samples/findfunc/symtest.cpp:171-198]()

## Integration with Detours Interception

The function finding and symbol testing capabilities integrate with Detours' core function interception mechanism, allowing developers to intercept both exported and non-exported functions.

### Example: Finding and Intercepting Functions

```mermaid
graph TD
    subgraph "Function Lookup"
        FF["DetourFindFunction()"]
        Target["Target()\nExported Function"]
        Hidden["Hidden()\nNon-exported Function"]
        
        FF -->|"Find Export"| Target
        FF -->|"Find via Symbols"| Hidden
    end
    
    subgraph "Function Interception"
        Begin["DetourTransactionBegin()"]
        Update["DetourUpdateThread()"]
        Attach["DetourAttach()"]
        Commit["DetourTransactionCommit()"]
        
        Begin --> Update
        Update --> Attach
        Attach --> Commit
    end
    
    FF --> Begin
```

In the `extend.cpp` sample, the process of finding and intercepting functions follows these steps:

1. Call `DetourFindFunction` to locate the target functions:
   ```
   TrueTarget = (DWORD (WINAPI *)(DWORD))
      DetourFindFunction("target<bits>.dll", "Target");
   ```

2. Begin a detour transaction:
   ```
   DetourTransactionBegin();
   DetourUpdateThread(GetCurrentThread());
   ```

3. Attach the detour function:
   ```
   DetourAttach(&(PVOID&)TrueTarget, Extend);
   ```

4. Commit the transaction:
   ```
   error = DetourTransactionCommit();
   ```

Sources: [samples/findfunc/extend.cpp:51-85]()

## Building and Running the Samples

The function finding and symbol testing samples can be built using the provided Makefile in the `samples/findfunc` directory. The build process creates several binaries:

1. `target<bits>.dll`: Contains the target functions to intercept
2. `extend<bits>.dll`: Contains the detour functions
3. `findfunc.exe`: Demonstrates function finding and interception
4. `symtest.exe`: Demonstrates symbol testing
5. `dbghelp.dll`: Windows Debug Help Library (copied from system)

To run the samples:

1. **Function Finding Test**:
   ```
   withdll.exe -d:extend<bits>.dll findfunc.exe
   ```

2. **Symbol Testing**:
   ```
   symtest.exe
   ```

Sources: [samples/findfunc/Makefile:27-34](), [samples/findfunc/Makefile:152-176]()

## Common Use Cases

The function finding and symbol testing capabilities of Microsoft Detours enable several important scenarios:

1. **Intercepting Non-Exported Functions**:
   - Finding and hooking internal functions that aren't part of the public API
   - Accessing hidden functionality in system DLLs

2. **Debugging and Diagnostics**:
   - Locating functions during runtime
   - Enumerating available symbols for debugging purposes

3. **Extending Closed-Source Software**:
   - Identifying function entry points in third-party libraries
   - Adding functionality to applications without source code access

Sources: [samples/findfunc/extend.cpp:22-42](), [samples/findfunc/symtest.cpp:308-377]()

## Limitations and Considerations

When using the function finding and symbol testing capabilities, be aware of the following limitations:

1. **Symbol Availability**:
   - Debug symbols must be available for non-exported functions
   - The `dbghelp.dll` library must be accessible

2. **Symbol Server Configuration**:
   - Symbol paths may need to be configured for public or private symbol servers
   - Local symbol caching can improve performance

3. **Architecture Compatibility**:
   - Symbol formats may differ between 32-bit and 64-bit modules
   - The correct version of `dbghelp.dll` must be used (32-bit or 64-bit)

Sources: [samples/findfunc/Makefile:100-102](), [samples/findfunc/symtest.cpp:220-247]()

---

# Page: Tracing Applications

# Tracing Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/traceapi/trcapi.cpp](samples/traceapi/trcapi.cpp)
- [samples/tracebld/trcbld.cpp](samples/tracebld/trcbld.cpp)

</details>



This document explains how to use Microsoft Detours to create API tracing applications that log and monitor function calls. API tracing is a powerful debugging and analysis technique that allows developers to understand application behavior by intercepting and logging function calls to Windows APIs and other libraries.

## Overview of API Tracing

API tracing with Detours works by intercepting function calls, logging relevant information, and then passing control to the original function. This non-invasive approach allows for detailed monitoring of application behavior without modifying the target application's source code.

The Microsoft Detours package includes sample applications that demonstrate two different approaches to API tracing:

1. **General API Tracing** (trcapi): Logs API calls with function parameters and return values
2. **Build Process Tracing** (tracebld): Specialized for monitoring file and process operations during build processes

### API Tracing Architecture

```mermaid
flowchart TD
    A["Target Application"] --> B["Intercepted API Calls"]
    
    subgraph "Detours Tracing Infrastructure"
        B --> C["Mining Functions\n(Mine_XYZ)"]
        C --> D["Logging System"]
        C --> E["Original Functions\n(Real_XYZ)"]
        E --> F["Windows API"]
    end
    
    D --> G["Log Output\n(File/Pipe)"]
```

Sources: [samples/traceapi/trcapi.cpp:85-110](), [samples/tracebld/trcbld.cpp:97-336]()

## General API Tracing (trcapi)

The trcapi sample demonstrates a general-purpose API tracing infrastructure. It intercepts common Windows API calls and logs their parameters and return values with proper indentation to show the call hierarchy.

### Architecture of trcapi

```mermaid
classDiagram
    class "SyeLog Facility" {
        +SyelogOpen()
        +Syelog()
        +SyelogV()
        +SyelogClose()
    }
    
    class "Logging Functions" {
        +_PrintEnter()
        +_PrintExit()
        +_Print()
    }
    
    class "Detours Hooks" {
        +AttachDetours()
        +DetachDetours()
    }
    
    class "TLS Management" {
        +s_nTlsIndent
        +s_nTlsThread
        +ThreadAttach()
        +ThreadDetach()
    }

    "Detours Hooks" --> "Original Functions"
    "Detours Hooks" --> "Mining Functions"
    "Mining Functions" --> "Logging Functions"
    "Logging Functions" --> "SyeLog Facility"
    "Logging Functions" --> "TLS Management"
    "Original Functions" --> "Windows API"
```

Sources: [samples/traceapi/trcapi.cpp:115-254](), [samples/traceapi/trcapi.cpp:65-110]()

### Key Features of trcapi

1. **Thread-specific indentation**: Uses Thread Local Storage (TLS) to maintain indentation levels per thread, making it clear which function calls are nested within others.

2. **Function entry/exit tracking**: Provides special logging for function entry and exit points to visualize the call stack.

3. **Process and module enumeration**: Lists loaded modules and process information to provide context for the trace.

4. **Syelog integration**: Uses the Syelog facility for structured logging output.

### Thread-specific Indentation

The trcapi sample uses Thread Local Storage to maintain per-thread indentation levels, making it possible to visualize nested API calls clearly:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Hook as "Detours Hook"
    participant Log as "Logging System"
    participant API as "Original API"

    App->>Hook: Call API function
    Hook->>Log: _PrintEnter(function name)
    Note over Log: Increase indentation level
    Hook->>API: Call original function
    API-->>Hook: Return result
    Hook->>Log: _PrintExit(result)
    Note over Log: Decrease indentation level
    Hook-->>App: Return result
```

Sources: [samples/traceapi/trcapi.cpp:122-163](), [samples/traceapi/trcapi.cpp:165-207]()

## Build Process Tracing (tracebld)

The tracebld sample is specialized for tracing build processes, focusing on file operations, process creation, and environment variables. It provides detailed logging of how files are accessed during a build process.

### Architecture of tracebld

```mermaid
classDiagram
    class "Tblog Facility" {
        +TblogOpen()
        +Tblog()
        +TblogV()
        +TblogClose()
    }
    
    class "File Tracking" {
        +FileNames
        +OpenFiles
        +FindPartial()
        +FindFull()
    }
    
    class "Process Tracking" {
        +Procs
        +CreateProcessInternals()
        +Mine_CreateProcessW()
        +Mine_CreateProcessA()
    }
    
    class "Environment Tracking" {
        +EnvVars
        +SaveEnvironment()
    }

    "Detours Hooks" --> "Original Functions"
    "Detours Hooks" --> "Mining Functions"
    "Mining Functions" --> "File Tracking"
    "Mining Functions" --> "Process Tracking"
    "Mining Functions" --> "Environment Tracking"
    "File Tracking" --> "Tblog Facility"
    "Process Tracking" --> "Tblog Facility"
    "Environment Tracking" --> "Tblog Facility"
```

Sources: [samples/tracebld/trcbld.cpp:66-336](), [samples/tracebld/trcbld.cpp:816-849](), [samples/tracebld/trcbld.cpp:966-1233]()

### Key Features of tracebld

1. **File operation tracking**: Monitors file creation, reading, writing, and deletion operations.

2. **Process creation monitoring**: Tracks child processes created during the build.

3. **Environment variable tracking**: Records environment variables used during the build process.

4. **Pipe-based logging**: Uses named pipes for efficient logging communication.

5. **File content capture**: Can capture and log the contents of important files.

### File Operation Tracking

The tracebld sample keeps detailed records of file operations using the `FileNames` and `OpenFiles` classes:

```mermaid
flowchart TD
    subgraph "File Operation Tracking"
        A["Mine_CreateFileW"] --> B["FileNames::FindPartial()"]
        B --> C["Create FileInfo Object"]
        C --> D["OpenFiles::Remember()"]
        
        E["Mine_ReadFile"] --> F["OpenFiles::RecallFile()"]
        F --> G["OpenFiles::SetRead()"]
        
        H["Mine_WriteFile"] --> I["OpenFiles::RecallFile()"]
        I --> J["OpenFiles::SetWrite()"]
        
        K["Mine_CloseHandle"] --> L["Capture File Contents\nif necessary"]
    end
    
    subgraph "Logging Output"
        D --> M["FileInfo records"]
        G --> M
        J --> M
        L --> M
        M --> N["FileNames::Dump()"]
        N --> O["XML Formatted\nFile Operation Log"]
    end
```

Sources: [samples/tracebld/trcbld.cpp:966-1481](), [samples/tracebld/trcbld.cpp:2866-2966]()

## Implementation Details

### Hook Installation

Both tracing samples follow a common pattern for installing function hooks:

1. Define pointers to the original functions (prefixed with `Real_`)
2. Define replacement functions (prefixed with `Mine_`)
3. Use `DetourAttach` to redirect calls from original functions to replacements

```mermaid
sequenceDiagram
    participant App as "DllMain"
    participant Detour as "Detours API"
    participant Hook as "Hook Management"
    
    App->>Hook: ProcessAttach()
    Hook->>Detour: DetourTransactionBegin()
    Hook->>Detour: DetourUpdateThread(GetCurrentThread())
    
    loop For each function to hook
        Hook->>Detour: DetourAttach(&Real_Function, Mine_Function)
    end
    
    Hook->>Detour: DetourTransactionCommit()
    Hook-->>App: Return TRUE
```

Sources: [samples/traceapi/trcapi.cpp:392-416]()

### Logging Pattern

The typical pattern for a "Mine_" function in the tracing applications:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mine as "Mine_Function"
    participant Log as "Logging System"
    participant Real as "Real_Function"
    
    App->>Mine: Call function
    Mine->>Log: Log function entry with parameters
    Mine->>Real: Call original function
    Real-->>Mine: Return result
    Mine->>Log: Log function exit with result
    Mine-->>App: Return result
```

Sources: [samples/tracebld/trcbld.cpp:2377-2487](), [samples/traceapi/trcapi.cpp:122-207]()

## Usage Examples

### Tracing a Simple Application

To trace a Windows application using the trcapi sample:

1. Build the trcapi.dll
2. Use `withdll.exe` to inject the DLL into your target application:

```
withdll.exe -d:trcapi.dll targetapp.exe [arguments]
```

This will generate a log file containing all traced API calls made by the application.

### Tracing a Build Process

To trace a build process using the tracebld sample:

1. Build the tracebld.dll
2. Use `withdll.exe` to inject the DLL into your build process:

```
withdll.exe -d:tracebld.dll build.exe [arguments]
```

This will generate detailed logs of all file operations, process creations, and environment variables used during the build.

## Best Practices

1. **Be selective with traced APIs**: Tracing all API calls can generate overwhelming amounts of data. Focus on APIs relevant to your investigation.

2. **Use filtering**: Implement filtering in your tracing DLL to reduce log volume.

3. **Consider performance**: API tracing adds overhead. For performance-sensitive applications, trace only what's necessary.

4. **Check for recursive calls**: Some Windows APIs may call each other, potentially leading to recursive logging. Implement safeguards against excessive recursion.

5. **Handle multithreaded applications**: Ensure your tracing is thread-safe and properly distinguishes between different threads.

Sources: [samples/tracebld/trcbld.cpp:115-254](), [samples/traceapi/trcapi.cpp:365-389]()

## Related Topics

For more information about Detours core mechanisms, see [Function Interception Mechanism](#2.2).

For details on creating processes with DLLs injected, see [Process Creation and DLL Injection](#3.1).

---

# Page: Dynamic Memory Allocation

# Dynamic Memory Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/dynamic_alloc/main.cpp](samples/dynamic_alloc/main.cpp)
- [samples/dynamic_alloc/x64.asm](samples/dynamic_alloc/x64.asm)
- [samples/dynamic_alloc/x86.asm](samples/dynamic_alloc/x86.asm)

</details>



## Purpose and Scope

This document describes how the Microsoft Detours library supports dynamic memory allocation for detour functions. Unlike static detours where the detour function is predefined at compile time, dynamic allocation enables runtime creation of detour functions in memory regions accessible via direct jumps from target functions. This capability is particularly useful for scenarios requiring dynamic code generation or modification of detour functions at runtime.

For information about the general function interception mechanism in Detours, see [Function Interception Mechanism](#2.2).

## Overview of Dynamic Memory Allocation in Detours

Dynamic memory allocation in Detours refers to the ability to allocate memory regions at runtime that can serve as containers for detour functions. These regions must meet several requirements:

1. Be executable (have appropriate memory protection)
2. Be within "jump bounds" of the target function
3. Be of sufficient size to hold the detour code

This capability allows for more complex detouring scenarios where detour functions need to be created or modified dynamically rather than being statically defined at compile time.

```mermaid
flowchart TD
    A["Application Code"] --> B["Target Function"]
    
    subgraph "Dynamic Allocation Process"
        C["1. Allocate Memory Region\nDetourAllocateRegionWithinJumpBounds()"]
        D["2. Copy/Generate Code\ninto Region"]
        E["3. Attach Detour using\nDetourAttachEx()"]
    end
    
    F["Detoured Execution Flow"] --> G["Dynamically Allocated\nDetour Function"]
    G --> H["Original Function\n(via Trampoline)"]
    
    C --> D --> E --> F
```

Sources: [samples/dynamic_alloc/main.cpp:97-106]()

## The DetourAllocateRegionWithinJumpBounds API

The core API that enables dynamic memory allocation for detours is `DetourAllocateRegionWithinJumpBounds`. This function allocates a region of memory that is guaranteed to be within jumping distance of a specified target address, making it suitable for hosting a detour function.

### API Signature and Parameters

```
PVOID WINAPI DetourAllocateRegionWithinJumpBounds(
    _In_ PVOID pbTarget,
    _Out_ PDWORD pcbAllocatedSize
);
```

- `pbTarget`: The target function address for which a nearby region should be allocated
- `pcbAllocatedSize`: A pointer to a DWORD that receives the size of the allocated region

### Return Value

- On success: A pointer to the start of the allocated memory region
- On failure: NULL

### Usage Example

The sample application demonstrates allocating a region near the `target_function`:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Detours as "Detours Library"
    participant Memory as "Memory Manager"
    
    App->>Detours: "DetourAllocateRegionWithinJumpBounds(target_function, &size)"
    Detours->>Memory: "Find suitable memory region"
    Memory-->>Detours: "Return allocated region"
    Detours-->>App: "Return pointer to region"
    App->>App: "Copy code template to region"
    App->>Detours: "DetourAttachEx(target, detour_destination, ...)"
    Detours-->>App: "Attach successful"
```

Sources: [samples/dynamic_alloc/main.cpp:96-106](), [samples/dynamic_alloc/main.cpp:136-146]()

## The CodeRegionFactory Class

The sample demonstrates a helper class called `CodeRegionFactory` that encapsulates the management of dynamically allocated memory regions. This class provides a convenient interface for:

1. Allocating a memory region near a specified address
2. Sequentially pushing binary data (code) into the region
3. Properly freeing the region when it's no longer needed

```mermaid
classDiagram
    class CodeRegionFactory {
        -void* region_
        -uint8_t* current_
        -uint8_t* current_end_
        +CodeRegionFactory(const void* source)
        +~CodeRegionFactory()
        +void* PushTemplate(const void* start, const void* end)
    }
```

### Implementation Details

The class manages three key pointers:
- `region_`: The base address of the allocated region
- `current_`: The current position where new code can be written
- `current_end_`: The end boundary of the allocated region

The constructor allocates the region using `DetourAllocateRegionWithinJumpBounds`, while the destructor ensures proper cleanup using `VirtualFree`. The `PushTemplate` method copies binary code from a template into the region and returns the starting address of the copy.

Sources: [samples/dynamic_alloc/main.cpp:76-128]()

## Code Templates and Detour Implementation

The sample uses pre-defined assembly code templates (in `x86.asm` and `x64.asm`) that provide the implementation for the detour function. These templates contain a simple function that:

1. Includes NOP instructions for alignment
2. Sets a specific value in the return register (EAX for x86, RAX for x64)
3. Returns to the caller

### x86 Template

The x86 template sets `0xDEADBEEF` as the return value:

Sources: [samples/dynamic_alloc/x86.asm:17-26]()

### x64 Template

The x64 template sets `0xDEADBEEF00000000` as the return value:

Sources: [samples/dynamic_alloc/x64.asm:14-20]()

## Detour Process with Dynamic Allocation

The complete process of setting up a detour using dynamic memory allocation involves:

```mermaid
flowchart TD
    A["1. Create CodeRegionFactory\ninstance for target_function"]
    B["2. Push code template to\nallocated region"]
    C["3. Begin detour transaction"]
    D["4. Attach detour using\nDetourAttachEx"]
    E["5. Commit transaction"]
    F["6. Call target_function\n(will execute detour)"]
    G["7. Detach detour when done"]
    
    A --> B --> C --> D --> E --> F --> G
```

The sample demonstrates this process:

1. A `CodeRegionFactory` is created for the `target_function`
2. The code template is pushed repeatedly to the region (keeping the last instance)
3. A detour transaction is started 
4. The detour is attached using `DetourAttachEx`
5. The transaction is committed
6. The `target_function` is called (now detoured)
7. The detour is detached when no longer needed

Sources: [samples/dynamic_alloc/main.cpp:130-193]()

## DetourAttachEx and Trampoline Creation

When attaching a dynamically allocated detour, the sample uses `DetourAttachEx` instead of the simpler `DetourAttach`. This provides additional information about the created trampoline:

```cpp
LONG DetourAttachEx(
    PVOID *ppPointer,
    PVOID pDetour,
    PDETOUR_TRAMPOLINE *ppRealTrampoline,
    PVOID *ppRealTarget,
    PVOID *ppRealDetour
);
```

This function:
1. Attaches the detour function to the target function
2. Provides the address of the trampoline (for calling the original function)
3. Provides the real addresses of the target and detour functions

Sources: [samples/dynamic_alloc/main.cpp:153-157]()

## Usage Scenarios

Dynamic memory allocation for detours is particularly useful in scenarios such as:

1. **Runtime code generation**: When detour functions need to be generated or modified at runtime
2. **Multiple detour variations**: When different detour implementations need to be selected dynamically
3. **Self-modifying code**: When detour functions need to modify themselves at runtime
4. **Memory efficiency**: When detour functions are only needed temporarily

## Transaction Support

Like standard detours, dynamically allocated detours fully support the Detours transaction system, which ensures that all hooking operations are performed atomically:

```mermaid
flowchart TD
    A["DetourTransactionBegin()"]
    B["Attach detour function"]
    C{Success?}
    D["DetourTransactionCommit()"]
    E["DetourTransactionAbort()"]
    
    A --> B --> C
    C -->|Yes| D
    C -->|No| E
```

The sample demonstrates this with a helper function `DetourTransaction` that wraps the transaction operations and simplifies error handling.

Sources: [samples/dynamic_alloc/main.cpp:48-71](), [samples/dynamic_alloc/main.cpp:149-168]()

## Memory Management Considerations

When using dynamic memory allocation for detours, consider:

1. **Memory leaks**: Ensure allocated regions are properly freed when detours are no longer needed
2. **Memory protection**: The allocated regions must have execute permission
3. **Thread safety**: When attaching/detaching detours in a multi-threaded environment
4. **Jump bounds**: Different architectures have different limitations on jump distances

The `CodeRegionFactory` destructor handles cleanup of the allocated region automatically when the object goes out of scope.

Sources: [samples/dynamic_alloc/main.cpp:109-114]()

## Conclusion

The dynamic memory allocation capabilities in Detours provide a powerful mechanism for creating and attaching detour functions at runtime. This expands the applicability of Detours to scenarios requiring runtime code generation or modification while maintaining the same level of reliability and atomicity provided by the standard detour mechanisms.

For more information about general detouring techniques, see [Function Interception Mechanism](#2.2), and for thread-safety considerations, see [Thread Safety](#6.2).

---

# Page: Network Communication

# Network Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/cping/cping.cpp](samples/cping/cping.cpp)

</details>



## Purpose and Scope

This document describes the network communication instrumentation capabilities in Microsoft Detours, focusing specifically on the `cping` (COM Ping) sample application. This utility demonstrates how Detours can be used to intercept, monitor, and time network-related function calls across different layers of the networking stack, from high-level DCOM interfaces down to low-level socket operations.

The `cping` tool measures communication performance between DCOM/COM clients and servers, providing detailed timing information that helps developers understand and optimize network communication patterns.

For information on memory allocation instrumentation, see [Dynamic Memory Allocation](#5.3).

## Overview

The COM Ping (`cping`) sample demonstrates how to use function interception to instrument network communication stacks. It measures latency and throughput across different protocol layers while allowing for precise timing of operations at each network stack level.

```mermaid
flowchart TD
    A["Application"] --> B["DCOM Layer"]
    B --> C["RPC Layer"]
    C --> D["UDP/TCP Layer"]
    D --> E["Network Layer"]
    
    subgraph "Intercepted Functions by Layer"
        subgraph "DCOM"
            B1["E_Proxy"]
        end
        
        subgraph "RPC"
            C1["E_I_RpcGetBuffer"]
            C2["E_I_RpcSendReceive"]
            C3["E_I_RpcFreeBuffer"]
            C4["E_I_RpcSend/Receive"]
        end
        
        subgraph "UDP/TCP"
            D1["E_Send/SendTo"]
            D2["E_NtDeviceIoControlFileSend"]
        end
        
        subgraph "Network"
            E1["E_Recv/RecvFrom"]
            E2["E_NtWaitForSingleObject"]
            E3["E_NtDeviceIoControlFileRecv"]
        end
    end
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
```

Sources: [samples/cping/cping.cpp:188-274]()

## Architecture

The `cping` sample implements both client and server components for network performance testing using the following architecture:

```mermaid
classDiagram
    class IPing {
        <<interface>>
        +Ping()
        +PingToServer(pszString)
        +PingToClient(ppszString)
        +PingToClientSize(cbOut)
    }
    
    class CNetPingObject {
        -m_cRef: LONG
        -m_cbLast: ULONG
        -m_cbOut: ULONG
        +QueryInterface()
        +AddRef()
        +Release()
        +Ping()
        +PingToServer()
        +PingToClient()
        +PingToClientSize()
    }
    
    class CNetPingFactory {
        -m_cRef: LONG
        +static s_hevtDone: HANDLE
        +static s_nObjects: LONG
        +static s_nLocks: LONG
        +QueryInterface()
        +AddRef()
        +Release()
        +CreateInstance()
        +LockServer()
        +static InitSystem()
        +static FiniSystem()
    }
    
    class CSampleRecord {
        +m_dTime: DOUBLE
        +m_nWhen: FILETIME
        +m_cbToClient: LONG
        +m_cbToServer: LONG
        +m_dDcom: DOUBLE
        +m_dRpc: DOUBLE
        +m_dUdp: DOUBLE
        +m_dNet: DOUBLE
        +Measure()
        +Write()
    }
    
    class CRouteTime {
        +m_nRoute: ULONG
        +m_nOldRoute: ULONG
        +m_llBeg: LONGLONG
        +m_llOldMinus: LONGLONG
        +static s_nRoute: ULONG
        +static s_llMinus: LONGLONG
    }
    
    CNetPingObject ..|> IPing
    CNetPingFactory --> CNetPingObject : creates
    CSampleRecord --> IPing : measures
    CRouteTime --> "Timing System" : manages
```

Sources: [samples/cping/cping.cpp:774-1298](), [samples/cping/cping.cpp:1336-1364]()

## Instrumentation Mechanism

The `cping` tool uses Detours to intercept network-related functions across the communication stack. It employs a timing system that tracks function call durations at different layers to provide a detailed breakdown of where time is spent during network operations.

### Function Interception System

The sample intercepts functions from multiple layers of the network stack:

```mermaid
flowchart TD
    A["DetourTransactionBegin()"] --> B["DetourUpdateThread()"]
    B --> C["Attach Interceptors"]
    C --> D["DetourTransactionCommit()"]
    
    subgraph "Intercepted Function Categories"
        E1["RPC Functions
            I_RpcGetBuffer
            I_RpcSendReceive
            I_RpcFreeBuffer
            etc."]
        
        E2["Socket Functions
            send
            sendto
            recv
            recvfrom"]
        
        E3["NT API Functions
            NtWaitForSingleObject
            NtDeviceIoControlFile"]
        
        E4["Other Functions
            SleepEx"]
    end
    
    C --> E1
    C --> E2
    C --> E3
    C --> E4
```

Sources: [samples/cping/cping.cpp:704-769]()

### Timing Measurement System

The `CRouteTime` class provides precise timing for function calls:

```mermaid
sequenceDiagram
    participant A as "Network Function"
    participant B as "CRouteTime"
    participant C as "Timing System"
    
    A->>B: Function Called
    activate B
    B->>C: Record Start Time
    B->>A: Original Function Call
    activate A
    A-->>B: Function Returns
    deactivate A
    B->>C: Record End Time
    B->>C: Calculate Duration
    B->>C: Update Route Statistics
    B-->>A: Return to Caller
    deactivate B
```

Sources: [samples/cping/cping.cpp:278-330]()

## Measurement Categories

The `cping` tool categorizes network operations into distinct layers for measurement:

| Layer ID | Name | Description | Functions Measured |
|----------|------|-------------|-------------------|
| E_DCOM | DCOM Layer | High-level DCOM interface operations | COM method proxies |
| E_RPC | RPC Layer | Remote Procedure Call mechanisms | I_RpcGetBuffer, I_RpcSendReceive, etc. |
| E_UDP | UDP/TCP Layer | Socket send operations | send, sendto, NtDeviceIoControlFileSend |
| E_NET | Network Layer | Socket receive operations | recv, recvfrom, NtDeviceIoControlFileRecv |

Sources: [samples/cping/cping.cpp:190-238]()

## Timing Analysis Functions

The `cping` sample includes several test modes to measure network performance:

| Test Mode | Function | Description |
|-----------|----------|-------------|
| Fixed | Sample_Fixed | Tests fixed-size packets repeatedly |
| Simple | Sample_Simple | Quick test with various packet sizes |
| More | Sample_More | Comprehensive test with 64 iterations per size |
| Less | Sample_Less | Lighter test with 16 iterations per size |
| Profile | Sample_Profile | Detailed profiling across packet sizes |

Sources: [samples/cping/cping.cpp:1563-1799]()

## Usage and Command-Line Options

The `cping` utility supports both client and server modes with various measurement options:

```
Usage:
    cping [options] [hosts]  ..or.. cping [options] /s
Options:
    /u      : Unregister.
    /s      : Act as a server, waiting for clients.
    /?      : Display this help screen.
Client Options:
    /l      : Long-term loop test.
    /p      : Profile test.
    /n      : Null (0 length) test.
    /f:size : Fixed sized packets.
    /x      : Xtract detailed DCOM/RPC/NET data.
    /i      : Toggle instrumentation.
```

Sources: [samples/cping/cping.cpp:1881-2006]()

## Implementation Details

### Network Layers Instrumentation

The `cping` tool intercepts functions at multiple levels of the network stack to measure performance at each layer. Key interception points include:

1. **DCOM Layer**: Intercepts COM method calls through `Catch_IPing_Ping`, `Catch_IPing_PingToServer`, and `Catch_IPing_PingToClient` functions.

2. **RPC Layer**: Intercepts RPC runtime functions like `I_RpcGetBuffer`, `I_RpcSendReceive`, etc.

3. **UDP/TCP Layer**: Intercepts socket send operations through `send`, `sendto`, and `NtDeviceIoControlFileSend`.

4. **Network Layer**: Intercepts socket receive operations through `recv`, `recvfrom`, `NtDeviceIoControlFileRecv`, and `NtWaitForSingleObject`.

Sources: [samples/cping/cping.cpp:413-664]()

### Timing Mechanism

The `CRouteTime` class provides a sophisticated mechanism for timing function calls:

1. When a route timing object is created, it records the current high-resolution timestamp
2. It also tracks the current route and maintains accounting for nested function calls
3. When the object is destroyed, it calculates the time spent in the function and updates statistics
4. The system accounts for nested calls by subtracting inner call durations from outer calls

Sources: [samples/cping/cping.cpp:278-330]()

### Performance Reporting

The `CSampleRecord` class measures and reports performance:

1. Records timing information for network operations
2. Captures timing at each layer (DCOM, RPC, UDP/TCP, Network)
3. Outputs formatted performance data including timestamps, packet sizes, and timing breakdowns
4. Calculates bandwidth based on packet size and timing information

Sources: [samples/cping/cping.cpp:1336-1464]()

## Example Output Analysis

When running performance tests, the `cping` tool produces output showing timing statistics. Here's how to interpret the results:

| Field | Description |
|-------|-------------|
| Min Latency | Minimum round-trip time observed (best case) |
| Max Latency | Maximum round-trip time observed (worst case) |
| Avg Latency | Average round-trip time across all samples |
| Relative Bnd | Bandwidth calculated relative to baseline latency |
| Bandwidth | Raw bandwidth calculation based on packet size/latency |

The detailed output also shows timing breakdowns across protocol layers:

```
Protocol Cycles Per DCOM Call:
   DCOM                   1234    0.123ms      5678    0.567ms :    10
   RPC                     567    0.056ms      2345    0.234ms :    10
   UDP/TCP (Send Only)     123    0.012ms       456    0.045ms :    10
   NET                     345    0.034ms       789    0.078ms :    10
```

This shows:
- Function-specific time (excluding nested calls)
- Total time (including nested calls)
- Count of operations
- Timing in both CPU cycles and milliseconds

Sources: [samples/cping/cping.cpp:332-411](), [samples/cping/cping.cpp:1449-1462]()

## Practical Applications

The `cping` sample demonstrates several practical applications of Detours for network instrumentation:

1. **Performance Profiling**: Analyze network performance across protocol layers
2. **Bottleneck Identification**: Identify which network layer is causing slowdowns
3. **Protocol Overhead Analysis**: Measure overhead introduced by different protocol layers
4. **Bandwidth Testing**: Measure effective bandwidth with different packet sizes
5. **Latency Analysis**: Measure and analyze network round-trip times

By intercepting function calls at multiple layers, Detours provides insights into network performance that would otherwise be difficult to obtain.

Sources: [samples/cping/cping.cpp:1563-1799]()

## Summary

The `cping` sample demonstrates how Microsoft Detours can be used to instrument network communication stacks, providing detailed timing information across protocol layers. By intercepting function calls at the DCOM, RPC, UDP/TCP, and low-level network layers, it enables developers to identify performance bottlenecks and analyze communication patterns in distributed applications.

This capability is particularly valuable for troubleshooting performance issues in networked applications and for understanding the overhead introduced by different communication protocols.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/findfunc/target.h](samples/findfunc/target.h)
- [samples/slept/slept.h](samples/slept/slept.h)
- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/corruptor.h](tests/corruptor.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document covers the advanced aspects of using Microsoft Detours effectively. It explores complex topics beyond the basic function interception mechanisms, including cross-architecture support, thread safety considerations, and error handling methodologies. For basic concepts and getting started with Detours, please refer to the [Introduction to Detours](#1.1) page.

## Cross-Architecture Support

Microsoft Detours provides support for multiple processor architectures, with architecture-specific implementations for generating trampolines, handling instruction sets, and performing code analysis.

### Supported Architectures

Detours currently supports the following architectures:

| Architecture | Preprocessor Definition | Code Structure | Primary Files |
|--------------|-------------------------|----------------|--------------|
| 32-bit x86   | `DETOURS_X86`           | Custom trampoline structure with 30-byte code buffer | disolx86.cpp |
| 64-bit x64   | `DETOURS_X64`           | Larger trampoline structure with handling for larger instructions | disolx64.cpp |
| IA64         | `DETOURS_IA64`          | Complex trampoline handling for VLIW architecture | disolia64.cpp |
| ARM          | `DETOURS_ARM`           | Support for Thumb-2 instruction set | disolarm.cpp |
| ARM64        | `DETOURS_ARM64`         | Advanced handling for ARM64 instructions | disolarm64.cpp |

Sources: [src/detours.h:76-124](), [src/detours.cpp:110-918]()

### Architecture Detection Diagram

```mermaid
flowchart TD
    A["Application Start"] --> B["Architecture Detection"]
    
    B --> C{"CPU Architecture?"}
    
    C -->|"x86" defined| D["DETOURS_X86\n32-bit Mode"]
    C -->|"AMD64/ARM64EC" defined| E["DETOURS_X64\n64-bit Mode"]
    C -->|"IA64" defined| F["DETOURS_IA64"]
    C -->|"ARM" defined| G["DETOURS_ARM"]
    C -->|"ARM64" defined| H["DETOURS_ARM64"]
    
    D --> I["_DETOUR_TRAMPOLINE\n(x86 Specific)"]
    E --> J["_DETOUR_TRAMPOLINE\n(x64 Specific)"]
    F --> K["_DETOUR_TRAMPOLINE\n(IA64 Specific)"]
    G --> L["_DETOUR_TRAMPOLINE\n(ARM Specific)"]
    H --> M["_DETOUR_TRAMPOLINE\n(ARM64 Specific)"]
    
    I --> N["Architecture-Specific\nCode Manipulation"]
    J --> N
    K --> N
    L --> N
    M --> N
```

Sources: [src/detours.h:76-124](), [src/detours.cpp:110-918]()

### Architecture-Specific Considerations

#### Jump Distance Limitations

Different architectures have different limitations for relative jumps:

```mermaid
flowchart LR
    A["detour_find_jmp_bounds()"] --> B{"Architecture?"}
    
    B --> C["x86/x64\n±2GB Range"]
    B --> D["ARM/ARM64\n±2GB Range"]
    B --> E["IA64\nSpecial Handling"]
    
    C --> F["Calculate Upper/Lower\nBounds for Trampoline"]
    D --> F
    E --> G["Use Fixed Bounds"]
    
    F --> H["Place Trampoline within\nJump Distance"]
    G --> H
```

Sources: [src/detours.cpp:223-246](), [src/detours.cpp:454-490](), [src/detours.cpp:734-741](), [src/detours.cpp:873-884]()

#### Instruction Sizing and Parsing

Detours needs to understand the CPU's instruction set to safely modify code without corrupting surrounding instructions:

| Architecture | Min Instruction Size | Max Instruction Size | Complexity | Special Handling |
|--------------|---------------------|----------------------|------------|------------------|
| x86          | 1 byte              | 15 bytes             | Medium     | Prefix bytes, ModR/M parsing |
| x64          | 1 byte              | 15 bytes             | High       | REX prefixes, RIP-relative addressing |
| ARM          | 2 bytes (Thumb)     | 4 bytes              | Medium     | Thumb/ARM mode switching |
| ARM64        | 4 bytes             | 4 bytes              | Medium     | Fixed-size instructions |
| IA64         | 16 bytes (bundle)   | 16 bytes             | Very High  | VLIW bundles, template bits |

Sources: [src/detours.cpp:114-335](), [src/detours.cpp:343-578](), [src/detours.cpp:584-755](), [src/detours.cpp:761-914](), [src/detours.cpp:919-1075]()

## Thread Safety

Detours implements a sophisticated transaction-based model to ensure thread safety when applying patches to running code.

### Transaction System

The transaction system ensures that all detours operations are atomic with respect to the running threads:

```mermaid
sequenceDiagram
    participant A as "Application Code"
    participant D as "Detours API"
    participant T as "Transaction System"
    participant P as "Patching Engine"
    participant TM as "Thread Manager"
    
    A->>D: DetourTransactionBegin()
    D->>T: Initialize Transaction
    
    A->>D: DetourUpdateThread(ThreadHandle)
    D->>TM: Suspend Thread
    TM-->>D: Thread Suspended
    
    A->>D: DetourAttach(ppPointer, pDetour)
    D->>T: Register Function to Patch
    
    A->>D: DetourTransactionCommit()
    D->>T: Validate Transaction
    T->>P: Apply All Patches
    P->>T: Patches Applied
    T->>TM: Resume All Threads
    TM-->>D: Threads Resumed
    D-->>A: Transaction Complete
```

Sources: [src/detours.h:562-567](), [src/detours.h:568-582]()

### Thread Suspension

When modifying code that could be executing in other threads, Detours suspends those threads to prevent inconsistent state:

1. All threads must be suspended before modifying their executable code
2. The transaction system manages this through `DetourUpdateThread()`
3. On commit, changes are applied atomically while threads are suspended
4. If any operation fails, the transaction is aborted and threads are resumed safely

### Race Condition Prevention

Detours uses several mechanisms to prevent race conditions:

```mermaid
flowchart TD
    A["DetourTransactionBegin()"] --> B["Create Transaction Context"]
    B --> C["Record Current State"]
    
    D["DetourAttach()"] --> E["Register Target/Detour Pair"]
    E --> F["Validate Function Pointers"]
    
    G["DetourUpdateThread()"] --> H["Suspend Thread"]
    H --> I["Add to Transaction"]
    
    J["DetourTransactionCommit()"] --> K{"Any Threads\nMissing?"}
    K -->|"Yes"| L["Auto-Suspend Current Process Threads"]
    K -->|"No"| M["Proceed with Existing Threads"]
    L --> N["Apply All Changes Atomically"]
    M --> N
    N --> O["Resume All Threads"]
```

Sources: [src/detours.h:562-567](), [src/detours.h:568-582]()

## Error Handling and Debugging

Robust error handling is essential when working with Detours, as it involves direct code manipulation that can cause application instability if not properly managed.

### Common Error Codes

| Error Code | Description | Typical Cause |
|------------|-------------|---------------|
| `ERROR_INVALID_BLOCK` | Invalid memory block | Corrupted function prologue |
| `ERROR_INVALID_HANDLE` | Invalid handle | Thread handle no longer valid |
| `ERROR_INVALID_OPERATION` | Invalid operation | Transaction already in progress |
| `ERROR_NOT_ENOUGH_MEMORY` | Memory allocation failure | Cannot allocate trampoline |
| `ERROR_INVALID_PARAMETER` | Invalid parameter | NULL pointer passed to API |
| `ERROR_DYNAMIC_CODE_BLOCKED` | Dynamic code generation blocked | Process prohibits code modification |

Sources: [src/detours.h:70-71](), [tests/test_module_api.cpp:144-185]()

### Debugging Techniques

Detours includes several features to assist with debugging:

1. **Trampoline Structure**: Contains special padding and break instructions to make debugging easier.
   ```c
   struct _DETOUR_TRAMPOLINE
   {
       BYTE            rbCode[30];     // target code + jmp to pbRemain
       BYTE            cbCode;         // size of moved target code.
       BYTE            cbCodeBreak;    // padding to make debugging easier.
       // Other fields...
   };
   ```

2. **Alignment Structures**: Help ensure proper instruction alignment:
   ```c
   struct _DETOUR_ALIGN
   {
       BYTE    obTarget        : 3;
       BYTE    obTrampoline    : 5;
   };
   ```

3. **Debug Assertions**: In debug builds, detailed function name reporting for assertions:
   ```c
   int Detour_AssertExprWithFunctionName(int reportType, 
                                         const char* filename, 
                                         int linenumber, 
                                         const char* FunctionName, 
                                         const char* msg);
   ```

Sources: [src/detours.cpp:24-40](), [src/detours.cpp:44-50](), [src/detours.cpp:114-128](), [src/detours.cpp:343-357](), [src/detours.cpp:586-659](), [src/detours.cpp:761-773](), [src/detours.cpp:920-955]()

### Error Recovery and Fallback Mechanisms

```mermaid
flowchart TD
    A["Begin Detour Process"] --> B["DetourTransactionBegin()"]
    B --> C{"Success?"}
    C -->|"Yes"| D["Continue with Transaction"]
    C -->|"No"| E["Handle Transaction Error"]
    
    D --> F["DetourAttach()"]
    F --> G{"Success?"}
    G -->|"Yes"| H["Register More Detours..."]
    G -->|"No"| I["DetourTransactionAbort()"]
    
    H --> J["DetourTransactionCommit()"]
    J --> K{"Success?"}
    K -->|"Yes"| L["Detours Applied Successfully"]
    K -->|"No"| M["DetourTransactionCommitEx()"]
    
    M --> N["Identify Failed Pointer"]
    N --> O["Selective Retry or Fallback"]
    
    I --> P["Clean Up Resources"]
    P --> Q["Report Specific Error"]
    
    E --> R["Examine GetLastError()"]
    R --> S["Implement Alternative Strategy"]
```

Sources: [src/detours.h:562-567](), [src/detours.h:570-582](), [tests/test_module_api.cpp:144-185]()

## System Region Boundaries

Detours allows defining system region boundaries to prevent detours from being placed in system DLL regions.

### System Region Configuration

The library has internal settings for defining regions that should not be used for trampolines:

```c
static PVOID    s_pSystemRegionLowerBound   = (PVOID)(ULONG_PTR)0x70000000;
static PVOID    s_pSystemRegionUpperBound   = (PVOID)(ULONG_PTR)0x80000000;
```

These boundaries can be configured using:

```c
PVOID WINAPI DetourSetSystemRegionLowerBound(_In_ PVOID pSystemRegionLowerBound);
PVOID WINAPI DetourSetSystemRegionUpperBound(_In_ PVOID pSystemRegionUpperBound);
```

Sources: [src/detours.cpp:55-57](), [src/detours.h:584-585]()

### Memory Allocation Strategy

Detours employs a sophisticated strategy for allocating memory for trampolines:

```mermaid
flowchart TD
    A["DetourAttach()"] --> B["Find Target Function"]
    B --> C["Analyze Function Prologue"]
    C --> D["detour_find_jmp_bounds()"]
    
    D --> E["Calculate ±2GB Range"]
    E --> F["Exclude System Regions"]
    F --> G["Allocate Trampoline Memory"]
    
    G --> H{"Memory Available?"}
    H -->|"Yes"| I["Create Trampoline"]
    H -->|"No"| J["ERROR_NOT_ENOUGH_MEMORY"]
    
    I --> K["Copy Original Code"]
    K --> L["Create Jump to Detour"]
    L --> M["Atomic Replacement"]
```

Sources: [src/detours.cpp:223-246](), [src/detours.cpp:454-490](), [src/detours.cpp:734-741](), [src/detours.cpp:873-884]()

### Custom Memory Allocation

For advanced scenarios, Detours provides a helper function to allocate memory within jump bounds:

```c
PVOID WINAPI DetourAllocateRegionWithinJumpBounds(_In_ LPCVOID pbTarget,
                                                 _Out_ PDWORD pcbAllocatedSize);
```

This function ensures that the allocated memory is within valid relative jump distance from the target function.

Sources: [src/detours.h:600-601]()

## Multi-Architecture Support Implementation

The Detours library implements architecture-specific trampolines and code manipulation techniques through conditional compilation:

```mermaid
flowchart TD
    A["detours.h"] --> B["Architecture Detection"]
    B --> C{"#if defined(_X86_)"}
    B --> D{"#elif defined(_AMD64_)"}
    B --> E{"#elif defined(_IA64_)"}
    B --> F{"#elif defined(_ARM_)"}
    B --> G{"#elif defined(_ARM64_)"}
    
    C -->|"Yes"| H["DETOURS_X86\nInclude x86 Code"]
    D -->|"Yes"| I["DETOURS_X64\nInclude x64 Code"]
    E -->|"Yes"| J["DETOURS_IA64\nInclude IA64 Code"]
    F -->|"Yes"| K["DETOURS_ARM\nInclude ARM Code"]
    G -->|"Yes"| L["DETOURS_ARM64\nInclude ARM64 Code"]
    
    H --> M["x86 Trampoline\nStructure"]
    I --> N["x64 Trampoline\nStructure"]
    J --> O["IA64 Trampoline\nStructure"]
    K --> P["ARM Trampoline\nStructure"]
    L --> Q["ARM64 Trampoline\nStructure"]
    
    M --> R["Architecture-Specific\nDisassembly/Patching"]
    N --> R
    O --> R
    P --> R
    Q --> R
```

Sources: [src/detours.h:76-124](), [src/detours.cpp:110-918]()

## Process Boundaries and Cross-Process Detours

Detours supports operations across process boundaries, allowing for DLL injection and function interception in other processes.

### Process Creation with DLL Injection

The library provides functions to create new processes with DLLs automatically injected:

```mermaid
flowchart TD
    A["DetourCreateProcessWithDll()"] --> B["Create Suspended Process"]
    B --> C["Update Target Process Memory"]
    C --> D["Inject Helper DLL"]
    D --> E["Resume Process"]
    
    F["DetourCreateProcessWithDlls()"] --> G["Create Suspended Process"]
    G --> H["Update Target Process Memory"]
    H --> I["Inject Multiple DLLs"]
    I --> J["Resume Process"]
    
    K["DetourProcessViaHelper()"] --> L["Launch Helper Process"]
    L --> M["Helper Injects DLL"]
    M --> N["Original Process Continues"]
```

Sources: [src/detours.h:707-805](), [src/detours.h:807-835]()

### Working with Running Processes

Detours can update already running processes with new DLLs:

```c
BOOL WINAPI DetourUpdateProcessWithDll(_In_ HANDLE hProcess,
                                      _In_reads_(nDlls) LPCSTR *rlpDlls,
                                      _In_ DWORD nDlls);
```

Payloads can also be shared between processes:

```c
PVOID WINAPI DetourCopyPayloadToProcessEx(_In_ HANDLE hProcess,
                                         _In_ REFGUID rguid,
                                         _In_reads_(cbData) PVOID pvData,
                                         _In_ DWORD cbData);

PVOID WINAPI DetourFindRemotePayload(_In_ HANDLE hProcess,
                                    _In_ REFGUID rguid,
                                    _Out_opt_ DWORD *pcbData);
```

Sources: [src/detours.h:837-847](), [tests/test_module_api.cpp:719-816]()

## Testing and Validation

The Detours library includes comprehensive test cases to validate its functionality across different scenarios:

```mermaid
flowchart LR
    A["Detours Tests"] --> B["API Validation"]
    A --> C["Architecture Tests"]
    A --> D["Edge Cases"]
    A --> E["Error Handling"]
    
    B --> F["Module API Tests"]
    B --> G["Transaction Tests"]
    B --> H["Thread Safety Tests"]
    
    C --> I["x86 Tests"]
    C --> J["x64 Tests"]
    C --> K["ARM/ARM64 Tests"]
    
    D --> L["Module Corruption Tests"]
    D --> M["Memory Boundary Tests"]
    
    E --> N["Invalid Parameters"]
    E --> O["Out-of-Memory Scenarios"]
```

Sources: [tests/test_module_api.cpp:128-859]()

## Function Import Detection

Detours can determine if a function is imported from a DLL or statically linked, which is important for certain interception scenarios:

```c
BOOL WINAPI DetourIsFunctionImported(_In_ PBYTE pbCode,
                                    _In_ PBYTE pbAddress);
```

This function helps in determining the best approach for hooking a function, as imported functions may require different handling.

Sources: [src/detours.h:602-603](), [src/detours.cpp:61-94](), [tests/test_module_api.cpp:842-857]()

## Performance Optimization

### Code Filler Detection

Detours can identify and work around code fillers (NOP instructions and padding) to optimize the hooking process:

```c
inline ULONG detour_is_code_filler(PBYTE pbCode)
{
    // 1-byte through 11-byte NOPs.
    if (pbCode[0] == 0x90) {
        return 1;
    }
    // Additional NOP patterns...
    
    // int 3.
    if (pbCode[0] == 0xcc) {
        return 1;
    }
    return 0;
}
```

Sources: [src/detours.cpp:278-335](), [src/detours.cpp:521-578](), [src/detours.cpp:750-755](), [src/detours.cpp:905-914]()

### Function End Detection

To minimize the amount of code that needs to be relocated, Detours can detect function endings:

```c
inline BOOL detour_does_code_end_function(PBYTE pbCode)
{
    if (pbCode[0] == 0xeb ||    // jmp +imm8
        pbCode[0] == 0xe9 ||    // jmp +imm32
        pbCode[0] == 0xe0 ||    // jmp eax
        pbCode[0] == 0xc2 ||    // ret +imm8
        pbCode[0] == 0xc3 ||    // ret
        pbCode[0] == 0xcc) {    // brk
        return TRUE;
    }
    // Additional patterns...
    return FALSE;
}
```

Sources: [src/detours.cpp:249-276](), [src/detours.cpp:492-519](), [src/detours.cpp:743-748](), [src/detours.cpp:887-903]()

## Conclusion

This document has covered the advanced aspects of using Microsoft Detours, including cross-architecture support, thread safety, error handling, system region boundaries, cross-process operations, and performance optimizations. These topics provide deeper insights into how Detours works internally and how to use it effectively in complex scenarios.

For more information on specific implementation details, please refer to the related wiki pages on [Core API Reference](#2.1) and [Function Interception Mechanism](#2.2).

---

# Page: Cross-Architecture Support

# Cross-Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/disas/Makefile](samples/disas/Makefile)
- [samples/disas/disas.cpp](samples/disas/disas.cpp)
- [src/disasm.cpp](src/disasm.cpp)
- [system.mak](system.mak)

</details>



## Purpose and Scope

This document describes how Microsoft Detours provides support for multiple processor architectures. It covers the architecture-specific components of the library, how architecture detection works, and details the instruction parsing and copying mechanisms across different processor types. For information about the general detour mechanism that's common across architectures, see [Function Interception Mechanism](#2.2).

## Supported Architectures

Microsoft Detours supports multiple processor architectures to enable function interception across different Windows platforms. The library is designed with a modular architecture that allows it to handle the unique instruction sets of each supported processor.

| Architecture | Description | Bit Width | Status |
|--------------|-------------|-----------|--------|
| x86 | 32-bit Intel/AMD processors | 32-bit | Fully supported |
| x64 | 64-bit Intel/AMD processors | 64-bit | Fully supported |
| ARM | 32-bit ARM processors | 32-bit | Fully supported |
| ARM64 | 64-bit ARM processors | 64-bit | Fully supported |
| IA64 | Intel Itanium processors | 64-bit | Legacy support |
| ARM64EC | ARM64 Emulation Compatible | 64-bit | Supported |

Sources: [system.mak:74-99](), [disasm.cpp:29-40]()

## Architecture Detection and Configuration

Detours uses a build-time configuration system to determine the target processor architecture.

```mermaid
flowchart TD
    A["Build System Start"] --> B{"DETOURS_TARGET_PROCESSOR<br/>already set?"}
    B -->|Yes| C["Use existing value"]
    B -->|No| D{"VSCMD_ARG_TGT_ARCH<br/>available?"}
    D -->|Yes| E["Use Visual Studio<br/>target architecture"]
    D -->|No| F{"Check PROCESSOR_ARCHITECTURE<br/>environment variable"}
    F --> G["Normalize architecture name"]
    G --> H{"Special cases handling<br/>(WIN32, AMD64)"}
    H --> I{"32-bit or 64-bit?"}
    I -->|32-bit| J["Set DETOURS_32BIT=1<br/>DETOURS_BITS=32"]
    I -->|64-bit| K["Set DETOURS_64BIT=1<br/>DETOURS_BITS=64"]
    J --> L["Configure build variables<br/>for specific architecture"]
    K --> L
    C --> L
    E --> G
```

The build system also defines architecture-specific option flags:

- `DETOURS_OPTION_PROCESSOR`: Set when the processor can run code from another instruction set architecture (e.g., x86 on x64)
- `DETOURS_OPTION_BITS`: Set when the processor may have an alternative word size

Sources: [system.mak:10-105]()

## Architecture-Specific Preprocessor Definitions

The disassembler code uses preprocessor definitions to conditionally compile architecture-specific code:

```mermaid
flowchart LR
    A["Source Code"] --> B{"Preprocessor<br/>Definitions"}
    B --> C["DETOURS_X86"]
    B --> D["DETOURS_X64"]
    B --> E["DETOURS_ARM"]
    B --> F["DETOURS_ARM64"]
    B --> G["DETOURS_IA64"]
    
    C --> H["x86-specific<br/>Code Paths"]
    D --> I["x64-specific<br/>Code Paths"]
    E --> J["ARM-specific<br/>Code Paths"]
    F --> K["ARM64-specific<br/>Code Paths"]
    G --> L["IA64-specific<br/>Code Paths"]

    H --> M["Common Disassembler<br/>Interface"]
    I --> M
    J --> M
    K --> M
    L --> M
```

These definitions also enable offline library builds for each architecture through additional definitions like `DETOURS_X86_OFFLINE_LIBRARY`.

Sources: [disasm.cpp:29-84]()

## Disassembly Engine Architecture

The disassembly engine is a core component of cross-architecture support in Detours. It's responsible for parsing instructions and safely copying them to enable function interception.

```mermaid
classDiagram
    class CDetourDis {
        +CopyInstruction()
        +AdjustTarget()
        +SanityCheckSystem()
        +SetCodeModule()
        -COPYENTRY s_rceCopyTable[]
        -BYTE s_rbModRm[]
    }

    class COPYENTRY {
        +nFixedSize : ULONG
        +nFixedSize16 : ULONG
        +nModOffset : ULONG
        +nRelOffset : ULONG
        +nFlagBits : ULONG
        +pfCopy : COPYFUNC
    }

    CDetourDis -- COPYENTRY

    class "Architecture Specific Implementations" {
        +CopyBytesPrefix()
        +CopyBytesSegment()
        +CopyBytesRax()
        +CopyBytesJump()
        +CopyF2()
        +CopyF3()
        +Copy0F()
    }

    CDetourDis <|-- "Architecture Specific Implementations"

    class "DetourCopyInstruction" {
        +DetourCopyInstructionX86()
        +DetourCopyInstructionX64()
        +DetourCopyInstructionARM()
        +DetourCopyInstructionARM64()
        +DetourCopyInstructionIA64()
    }

    "Architecture Specific Implementations" <-- "DetourCopyInstruction"
```

The disassembler uses a table-driven approach to handle instruction parsing:

1. The `CDetourDis` class provides the core disassembly capabilities
2. Architecture-specific tables define how to parse and copy different instructions
3. Each architecture has specialized instruction copying functions
4. The `DetourCopyInstruction` function serves as the public API and routes to the appropriate architecture-specific implementation

Sources: [disasm.cpp:156-309](), [disasm.cpp:312-322]()

## Architecture-Specific Instruction Handling

Each architecture has unique instruction formats and requirements for function hooking. Detours handles these differences in architecture-specific code paths.

### x86/x64 Instruction Handling

For x86 and x64 architectures, Detours handles:

- Instruction size differences (x64 instructions can be longer)
- Register size differences (32-bit vs 64-bit)
- Relative offset adjustments
- REX prefixes in x64 (for extended registers)
- Instruction set extensions (like VEX and EVEX prefixes)

The `CopyBytes` method adjusts for these differences when copying instructions:

```mermaid
flowchart TD
    A["CopyBytes Method"] --> B{"Check for VEX/EVEX prefixes"}
    B --> C{"Check Address/Operand<br/>Override Flags"}
    C --> D{"Determine Fixed<br/>Instruction Size"}
    D --> E{"Check ModR/M Byte<br/>if present"}
    E --> F{"Copy Instruction Bytes"}
    F --> G{"Adjust Relative Targets<br/>if needed"}
    G --> H{"Handle Special Flags<br/>(DYNAMIC, NOENLARGE)"}
    H --> I["Return Next Instruction<br/>Address"]
```

Sources: [disasm.cpp:361-440]()

### ARM and ARM64 Instruction Handling

ARM architectures require special handling for:

- Thumb mode vs ARM mode instructions
- PC-relative addressing adjustments
- Branch and link instructions
- Conditional execution

ARM64 adds complexity with:

- 64-bit registers
- Extended instruction set
- New addressing modes

Sources: [disasm.cpp:15-91]()

### IA64 Instruction Handling

IA64 (Itanium) has a unique instruction format with bundles and multiple instruction slots. Detours provides specialized handling for:

- Instruction bundles
- Template decoding
- Branch decoding
- Register rotation

Sources: [disasm.cpp:246-398]()

## Instruction Copying Process

The core of cross-architecture support is the `DetourCopyInstruction` function, which adapts to each architecture:

```mermaid
sequenceDiagram
    participant Client
    participant DetourCopyInstruction
    participant CDetourDis
    participant ArchSpecificCode

    Client->>DetourCopyInstruction: Copy instruction(src, dst)
    DetourCopyInstruction->>CDetourDis: Create instance
    CDetourDis->>CDetourDis: Initialize fields
    CDetourDis->>CDetourDis: CopyInstruction(dst, src)
    CDetourDis->>CDetourDis: Look up instruction in table
    CDetourDis->>ArchSpecificCode: Call architecture-specific handler
    ArchSpecificCode->>ArchSpecificCode: Parse instruction
    ArchSpecificCode->>ArchSpecificCode: Copy bytes
    ArchSpecificCode->>ArchSpecificCode: Adjust relative offsets
    ArchSpecificCode-->>CDetourDis: Return next source address
    CDetourDis-->>DetourCopyInstruction: Return result
    DetourCopyInstruction-->>Client: Return copied instruction
```

The function determines:
1. The size of the instruction
2. How to copy it correctly
3. Whether it contains a target (like a jump)
4. How to adjust any relative offsets

Sources: [disasm.cpp:312-322](), [disasm.cpp:342-358]()

## Building for Different Architectures

Detours provides a flexible build system to target different architectures:

```mermaid
flowchart LR
    A["Makefile"] --> B{"DETOURS_TARGET_PROCESSOR"}
    B --> C["x86 Build"]
    B --> D["x64 Build"]
    B --> E["ARM Build"]
    B --> F["ARM64 Build"]
    B --> G["IA64 Build"]
    
    C --> H["bin.x86*/lib.x86*"]
    D --> I["bin.x64*/lib.x64*"]
    E --> J["bin.arm*/lib.arm*"]
    F --> K["bin.arm64*/lib.arm64*"]
    G --> L["bin.ia64*/lib.ia64*"]
```

The build system creates architecture-specific output directories:
- `bin.{architecture}{config}` for binaries
- `lib.{architecture}{config}` for libraries
- `obj.{architecture}{config}` for object files

Sources: [system.mak:115-144]()

## Testing Cross-Architecture Support

The Detours library includes a disassembler test program (`disas.exe`) that validates instruction parsing and copying for different architectures:

```mermaid
flowchart TD
    A["disas.exe<br/>Test Program"] --> B{"Target<br/>Architecture"}
    
    B -->|"x86"| C["Test x86<br/>Instructions"]
    B -->|"x64"| D["Test x64<br/>Instructions"]
    B -->|"ARM"| E["Test ARM<br/>Instructions"]
    B -->|"ARM64"| F["Test ARM64<br/>Instructions"]
    B -->|"IA64"| G["Test IA64<br/>Instructions"]
    
    C --> H["Validate Instruction<br/>Copying"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Test Pre-defined<br/>Instruction Sequences"]
    H --> J["Test Real-world<br/>Code (DLLs)"]
```

The testing is architecture-specific, with conditionally compiled code for each supported processor.

Sources: [samples/disas/disas.cpp:401-700](), [samples/disas/Makefile:12-74]()

## Architecture-Specific Edge Cases

Each architecture has unique challenges for function interception:

### x86/x64 Challenges
- Short vs. long jumps and their conversion
- Instruction length variability
- RIP-relative addressing in x64
- Handling of segment prefixes

### ARM/ARM64 Challenges
- Thumb and ARM mode interworking
- Different branch instruction formats
- PC-relative data access adjustments

### Common Considerations
- Atomic updates during hooking
- Thread safety across architectures
- Handling of self-modifying code

Sources: [disasm.cpp:462-494](), [disasm.cpp:496-574]()

## Summary

Microsoft Detours provides comprehensive cross-architecture support through:

1. Architecture-specific detection and configuration at build time
2. A modular disassembly engine that adapts to each architecture
3. Specialized instruction parsing and copying for each processor type
4. Architecture-aware offset calculations and adjustments
5. A unified public API that abstracts architecture differences

This design allows Detours to provide consistent function interception capabilities across all supported Windows platforms and processor architectures.

---

# Page: Thread Safety

# Thread Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detours.cpp](src/detours.cpp)
- [src/detours.h](src/detours.h)
- [tests/test_module_api.cpp](tests/test_module_api.cpp)

</details>



This document explains the thread safety mechanisms in the Microsoft Detours library, focusing on how Detours ensures correct operation in multi-threaded environments. It covers the transaction system that ensures atomic hook operations, thread suspension during critical modifications, and thread-safe memory management techniques.

## Overview of Thread Safety in Detours

Microsoft Detours uses a transaction-based approach to ensure thread safety during hook operations. This approach ensures that function interception operations remain atomic and consistent in multi-threaded environments. 

The primary thread safety mechanisms in Detours include:

1. Transaction-based hook application
2. Thread synchronization during modifications
3. Atomic thread state updates
4. Thread-safe memory management for trampolines

```mermaid
flowchart TD
    A["Application Code"] --> B["DetourTransactionBegin"]
    B --> C["DetourUpdateThread"]
    C --> D["DetourAttach/DetourDetach"]
    D --> E["DetourTransactionCommit"]
    
    B -- "Failure" --> F["DetourTransactionAbort"]
    E -- "Failure" --> F
    
    subgraph "Thread Safety Mechanisms"
        G["Exclusive Transaction Lock"]
        H["Thread Suspension"]
        I["Memory Protection"]
        J["Atomic Updates"]
    end
    
    B --- G
    C --- H
    D --- I
    E --- J
```

Sources: [src/detours.cpp:1667-1739](), [src/detours.h:563-566]()

## Transaction System

The transaction system is the cornerstone of Detours' thread safety model. It ensures that all hook operations are performed atomically, preventing other threads from applying conflicting changes simultaneously.

### Single-Transaction Lock

Detours enforces that only one transaction can be active at any time by using an atomic thread ID comparison. This mechanism acts as a global lock for all Detours operations.

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2
    participant "s_nPendingThreadId" as PendingThreadId
    
    Note over PendingThreadId: Initially 0
    
    Thread1->>PendingThreadId: InterlockedCompareExchange(GetCurrentThreadId(), 0)
    Note over PendingThreadId: Now Thread1's ID
    
    Thread2->>PendingThreadId: InterlockedCompareExchange(GetCurrentThreadId(), 0)
    Note over Thread2: Fails - returns ERROR_INVALID_OPERATION
    
    Thread1->>PendingThreadId: DetourTransactionCommit()
    Note over PendingThreadId: Reset to 0
    
    Thread2->>PendingThreadId: InterlockedCompareExchange(GetCurrentThreadId(), 0)
    Note over PendingThreadId: Now Thread2's ID
```

Key implementation details:

```
// Only one transaction is allowed at a time.
_Benign_race_begin_
if (s_nPendingThreadId != 0) {
    return ERROR_INVALID_OPERATION;
}
_Benign_race_end_

// Make sure only one thread can start a transaction.
if (InterlockedCompareExchange(&s_nPendingThreadId, (LONG)GetCurrentThreadId(), 0) != 0) {
    return ERROR_INVALID_OPERATION;
}
```

Sources: [src/detours.cpp:1670-1679]()

### Thread Management During Transactions

When a transaction is initiated, Detours suspends the threads it needs to modify to ensure no thread is executing code being patched.

```mermaid
stateDiagram-v2
    [*] --> TransactionBegin
    TransactionBegin --> ThreadEnumeration
    ThreadEnumeration --> ThreadSuspension
    ThreadSuspension --> CodePatching
    CodePatching --> ThreadResumption
    ThreadResumption --> TransactionEnd
    
    TransactionBegin --> TransactionAbort
    ThreadSuspension --> TransactionAbort
    CodePatching --> TransactionAbort
    TransactionAbort --> ThreadResumption
    ThreadResumption --> [*]
    TransactionEnd --> [*]
```

During the transaction, Detours maintains a list of suspended threads that will be resumed when the transaction completes:

```c
struct DetourThread {
    DetourThread *      pNext;
    HANDLE              hThread;
};

static DetourThread *       s_pPendingThreads       = NULL;
```

Sources: [src/detours.cpp:1604-1608](), [src/detours.cpp:1626]()

## Memory Protection Management

Detours manages memory protection to ensure that code regions can be modified during transactions and protected afterward:

```mermaid
flowchart TD
    A["detour_writable_trampoline_regions()"] --> B["VirtualProtect(PAGE_EXECUTE_READWRITE)"]
    C["detour_runnable_trampoline_regions()"] --> D["VirtualProtect(PAGE_EXECUTE_READ)"]
    E["FlushInstructionCache()"]
    
    B -- "Transaction Operations" --> C
    D --> E
```

The memory protection changes happen at specific points in the transaction lifecycle:

1. At transaction begin: `detour_writable_trampoline_regions()` makes trampolines writable
2. At transaction commit/abort: `detour_runnable_trampoline_regions()` makes trampolines executable

Sources: [src/detours.cpp:1268-1290](), [src/detours.cpp:1686](), [src/detours.cpp:1718]()

## Race Condition Handling

Detours includes specific handling for race conditions that may occur during its operation.

### Benign Race Conditions

Some race conditions are considered benign and explicitly marked as such:

```c
_Benign_race_begin_
if (s_nPendingThreadId != 0) {
    return ERROR_INVALID_OPERATION;
}
_Benign_race_end_
```

This code acknowledges a potential race condition when checking if a transaction is already in progress. This race is considered benign because it's immediately followed by an atomic `InterlockedCompareExchange` that provides the true thread-safe check.

Sources: [src/detours.cpp:1670-1674]()

### Atomic Operations

Detours uses `InterlockedCompareExchange` to atomically update the pending thread ID:

```c
if (InterlockedCompareExchange(&s_nPendingThreadId, (LONG)GetCurrentThreadId(), 0) != 0) {
    return ERROR_INVALID_OPERATION;
}
```

This ensures that only one thread can successfully initiate a transaction, providing mutual exclusion.

Sources: [src/detours.cpp:1677-1679]()

## Transaction Lifecycle

The complete transaction lifecycle with thread safety considerations is shown below:

```mermaid
flowchart TD
    A["DetourTransactionBegin()"] --> B{{"InterlockedCompareExchange()"}}
    B --> |"Success"| C["Set s_nPendingThreadId to current thread"]
    B --> |"Failure"| D["Return ERROR_INVALID_OPERATION"]
    
    C --> E["detour_writable_trampoline_regions()"]
    E --> |"For each thread"| F["DetourUpdateThread()"]
    F --> G["Suspend the thread"]
    G --> H["Add to s_pPendingThreads"]
    
    H --> |"For each hook"| I["DetourAttach() or DetourDetach()"]
    I --> J["Modify target function code"]
    
    J --> K["DetourTransactionCommit()"]
    K --> L["Apply all pending changes"]
    L --> M["Resume all suspended threads"]
    M --> N["detour_runnable_trampoline_regions()"]
    N --> O["Clear s_nPendingThreadId"]
    
    J --> |"If error"| P["DetourTransactionAbort()"]
    K --> |"If error"| P
    P --> Q["Restore original code"]
    Q --> M
```

Sources: [src/detours.cpp:1667-1739]()

## Trampoline Memory Management

Detours uses regions of memory to store trampolines (the code that jumps to detour functions). These regions must be accessed in a thread-safe manner.

```mermaid
classDiagram
    class DETOUR_REGION {
        +ULONG dwSignature
        +DETOUR_REGION* pNext
        +DETOUR_TRAMPOLINE* pFree
    }
    
    class DETOUR_TRAMPOLINE {
        +BYTE rbCode[30]
        +BYTE cbCode
        +PBYTE pbRemain
        +PBYTE pbDetour
    }
    
    DETOUR_REGION "1" -- "*" DETOUR_TRAMPOLINE : contains
```

Global variables maintain the list of regions:

```c
static PDETOUR_REGION s_pRegions = NULL;            // List of all regions.
static PDETOUR_REGION s_pRegion = NULL;             // Default region.
```

The transaction system ensures thread-safe access to these data structures by enforcing exclusive access through the transaction lock.

Sources: [src/detours.cpp:1253-1266](), [src/detours.cpp:1478-1557]()

## Best Practices for Thread-Safe Usage

To ensure thread safety when using Detours, follow these guidelines:

1. Always use the transaction API (begin, update, attach/detach, commit)
2. Update all relevant threads with `DetourUpdateThread()` before attaching/detaching hooks
3. Keep transactions as short as possible to minimize thread suspension time
4. Handle transaction errors by aborting the transaction
5. Don't attempt to run multiple transactions concurrently

```mermaid
flowchart LR
    subgraph "Thread-Safe Pattern"
        direction TB
        A["DetourTransactionBegin()"] --> B["DetourUpdateThread()"]
        B --> C["DetourAttach() / DetourDetach()"]
        C --> D["DetourTransactionCommit()"]
    end
    
    subgraph "Non-Thread-Safe Pattern"
        direction TB
        E["Direct function modification"] --> F["without transaction"]
    end
    
    A --- |"Use"| G(["Thread-Safe"])
    E --- |"Avoid"| H(["NOT Thread-Safe"])
```

Sources: [src/detours.cpp:1667-1739](), [src/detours.h:563-580]()

## Common Thread Safety Issues

### Thread Creation During Transactions

If new threads are created during a transaction, they won't be suspended by `DetourUpdateThread()` calls that occurred before their creation. Always ensure that thread creation is synchronized with Detours operations.

### Long-Running Transactions

Keeping threads suspended for long periods during a transaction can cause performance issues and potential deadlocks. Keep transactions as short as possible.

### Manual Memory Protection Changes

Changing memory protection manually while a Detours transaction is in progress can lead to race conditions and crashes. Let Detours manage memory protection during transactions.

Sources: [src/detours.cpp:1667-1739]()

## Related Pages

For information about cross-architecture support in relation to thread safety, see [Cross-Architecture Support](#6.1).

For information about error handling during thread-related operations, see [Error Handling and Debugging](#6.3).

---

# Page: Error Handling and Debugging

# Error Handling and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/findfunc/target.h](samples/findfunc/target.h)
- [samples/slept/slept.h](samples/slept/slept.h)
- [src/detours.cpp](src/detours.cpp)
- [tests/corruptor.h](tests/corruptor.h)

</details>



## Purpose and Scope

This document details the error handling mechanisms and debugging techniques for the Microsoft Detours library. It covers how Detours reports and handles errors during function interception operations, debugging features available to developers using the library, and techniques for diagnosing issues with detoured functions. For information about thread safety considerations, see [Thread Safety](#6.2).

## Error Handling Architecture

Detours employs a consistent error handling pattern throughout its codebase, providing specific error codes and state preservation mechanisms to help identify and resolve issues.

### Error Return Values

Most Detours API functions follow a consistent error reporting pattern:

- Functions return `TRUE` on success
- Functions return `FALSE` on failure, with error details available via `GetLastError()`

This pattern enables applications to implement robust error handling when using Detours:

```c
if (!DetourTransactionCommit()) {
    DWORD error = GetLastError();
    // Handle error based on code
}
```

### Last Error Preservation

Detours carefully preserves and restores the last error value (`GetLastError()`) during operations that might change it but aren't actually failing. This pattern appears throughout the codebase:

```mermaid
sequenceDiagram
    participant "Application Code" as App
    participant "Detours API Function" as API
    participant "Internal Helper Function" as Helper
    
    App->>API: "Call Detours API"
    API->>API: "SaveLastError = GetLastError()"
    API->>Helper: "Call helper function"
    Helper->>Helper: "Do work, might change LastError"
    Helper-->>API: "Return result"
    API->>API: "SetLastError(SaveLastError)"
    alt Operation Failed
        API->>API: "SetLastError(NEW_ERROR)"
        API-->>App: "Return FALSE"
    else Operation Succeeded
        API-->>App: "Return TRUE"
    end
```

Sources: [src/detours.cpp:24-40]()

### Common Error Reporting Pattern

For debug builds, Detours includes enhanced error reporting:

```mermaid
flowchart TD
    A["Function Entry"] --> B{"Debug Build?"}
    B -->|"Yes"| C["Enhanced error reporting\nwith function name context"]
    B -->|"No"| D["Standard error codes"]
    C --> E["Preserve LastError"]
    D --> E
    E --> F["Return error or success"]

    style A stroke-width:2px
    style F stroke-width:2px
```

Sources: [src/detours.cpp:24-40]()

## Debug Tracing and Assertions

### Debug Build Features

In debug builds, Detours provides enhanced error detection and reporting through assertions and debug output:

1. **Function Context Assertions**: Debug assertions capture function name context for more useful error messages
2. **Debug Tracing**: The `DETOUR_TRACE` macro outputs detailed operation information

The assertion mechanism augments standard assertion failures with module and function context:

```c
// Debug builds include function name in assertion failures
int Detour_AssertExprWithFunctionName(int reportType, const char* filename, 
                                     int linenumber, const char* FunctionName, 
                                     const char* msg);
```

Sources: [src/detours.cpp:24-40]()

### Debug Trace Mechanisms

The `DETOUR_TRACE` macro (enabled by defining `DETOUR_DEBUG`) provides detailed operation tracing:

```mermaid
flowchart TD
    A["DETOUR_TRACE macro called"] --> B{"DETOUR_DEBUG defined?"}
    B -->|"Yes"| C["Format and output debug message"]
    B -->|"No"| D["No-op (removed in non-debug builds)"]
    C --> E["Debug output shows operation details"]
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Examples of traced operations in Detours include:
- Memory allocation attempts
- Code analysis for detouring
- Import table modifications
- Transaction operations

Sources: [src/detours.cpp:11-13]()

## Exception Handling

### Structured Exception Handling

Detours uses Structured Exception Handling (SEH) to gracefully handle unexpected conditions, particularly when examining potentially invalid memory:

```c
__try {
    // Potentially dangerous operation (e.g., accessing headers)
    // ...
}
__except(GetExceptionCode() == EXCEPTION_ACCESS_VIOLATION ?
         EXCEPTION_EXECUTE_HANDLER : EXCEPTION_CONTINUE_SEARCH) {
    // Handle access violation
    return FALSE; // or other error handling
}
```

This pattern is particularly important when:
- Examining memory that might be invalid
- Handling potentially corrupted PE images
- Working with code that might be protected

Sources: [src/detours.cpp:64-94]()

### Recovery From Access Violations

The SEH pattern allows Detours to safely probe memory and recover from invalid memory access without crashing:

```mermaid
sequenceDiagram
    participant "Detours Function" as DF
    participant "Protected Memory" as PM
    participant "SEH Handler" as SEH
    
    DF->>DF: "Begin SEH block"
    DF->>PM: "Try to access potentially invalid memory"
    alt Memory valid
        PM-->>DF: "Access successful"
    else Memory invalid
        PM->>SEH: "Access violation exception"
        SEH->>DF: "Controlled exception handling"
        DF->>DF: "Return appropriate error"
    end
```

Sources: [src/detours.cpp:64-94]()

## Debugging Mechanisms

### Breakpoint Instructions

Detours includes functions to inject breakpoint instructions (`int 3` or `brk`) into code:

1. **Generation**: `detour_gen_brk` adds breakpoint instructions to code regions
2. **Detection**: `detour_is_code_filler` identifies if code includes breakpoints

This feature enables:
- Debugging detoured functions
- Marking boundaries in trampolines
- Creating detectable code patterns for analysis

Sources: [src/detours.cpp:149-155](), [src/detours.cpp:330-335]()

### Architecture-Specific Debug Support

Detours provides architecture-specific debugging support for each supported platform:

| Architecture | Breakpoint Mechanism | Implementation |
|--------------|----------------------|----------------|
| x86          | `0xCC` (int 3)       | [src/detours.cpp:149-155]() |
| x64          | `0xCC` (int 3)       | [src/detours.cpp:382-388]() |
| ARM          | `0xDEFE` (BKPT)      | [src/detours.cpp:828-834]() |
| ARM64        | `0xD4100000 | (0xF000 << 5)` | [src/detours.cpp:1070-1076]() |
| IA64         | Not applicable       | [src/detours.cpp:750-755]() |

## Diagnosing Common Issues

### Error Codes and Their Meanings

When Detours functions fail, they set specific error codes retrievable via `GetLastError()`:

| Error Code | Constant | Common Meaning in Detours |
|------------|----------|---------------------------|
| 5          | ERROR_ACCESS_DENIED | Insufficient permissions to modify code |
| 8          | ERROR_NOT_ENOUGH_MEMORY | Failed to allocate trampoline regions |
| 87         | ERROR_INVALID_PARAMETER | Invalid function pointer or parameter |
| 1114       | ERROR_DLL_INIT_FAILED | Problems during DLL injection |
| 1313       | ERROR_NO_UNICODE_TRANSLATION | String conversion issues in process creation |

### Memory Protection Issues

Many Detours failures relate to memory protection:

```mermaid
flowchart TD
    A["DetourAttach/DetourTransactionCommit fails"] --> B{"What error code?"}
    B -->|"ERROR_ACCESS_DENIED"| C["Memory protection issue"]
    B -->|"ERROR_NOT_ENOUGH_MEMORY"| D["Allocation failure"]
    B -->|"ERROR_INVALID_PARAMETER"| E["Invalid pointer"]
    
    C --> F["Check:\n1. DEP settings\n2. Code in system region\n3. Write protection"]
    D --> G["Check:\n1. Available memory\n2. 2GB distance constraint"]
    E --> H["Check:\n1. NULL pointers\n2. Invalid function addresses"]
```

Sources: [src/detours.cpp:1273-1277]()

## Testing Error Conditions

### The Image Corruptor Utility

Detours includes a test utility (`ImageCorruptor`) for deliberately corrupting PE images to test error handling:

```mermaid
classDiagram
    class ImageCorruptor {
        +ImageCorruptor(PIMAGE_DOS_HEADER)
        +~ImageCorruptor()
        +ModifyDosMagic(WORD)
        +ModifyNtSignature(ULONG)
        -m_TargetDosHeader: PIMAGE_DOS_HEADER
        -m_OriginalDosHeader: IMAGE_DOS_HEADER
        -m_OriginalDosProtection: DWORD
        -m_TargetNtHeaders: PIMAGE_NT_HEADERS
        -m_OriginalNtHeaders: IMAGE_NT_HEADERS
        -m_OriginalNtProtection: DWORD
    }
```

This utility allows testing of error handling by:
1. Temporarily corrupting critical PE header fields
2. Testing Detours functionality with corrupted images
3. Restoring original values when testing is complete

Sources: [tests/corruptor.h:11-47]()

### Debugging With VirtualProtect Failures

A common issue in Detours is `VirtualProtect` failures. The pattern used for handling these errors is:

```mermaid
flowchart TD
    A["Call VirtualProtect"] --> B{"Success?"}
    B -->|"Yes"| C["Continue operations"]
    B -->|"No"| D["GetLastError()"]
    D --> E["Return error to caller"]
    
    style A stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
```

When debugging `VirtualProtect` failures, check:
1. DEP (Data Execution Prevention) settings
2. Code located in system-protected regions
3. Third-party security software blocking memory modifications

Sources: [src/detours.cpp:1273-1277]()

## Best Practices for Debugging

### Enabling Debug Output

To get detailed trace information from Detours:

1. Define `DETOUR_DEBUG` before including detours.h
2. Use the Debug build of Detours
3. Set up a debugger to capture debug output

### Handling Transaction Failures

The transaction model in Detours provides atomic updates but requires careful error handling:

```c
DetourTransactionBegin();
DetourUpdateThread(GetCurrentThread());
DetourAttach(&(PVOID&)TargetFunction, MyFunction);

// Always check transaction result
if (DetourTransactionCommit() != NO_ERROR) {
    DWORD error = GetLastError();
    // Handle error appropriately based on error code
}
```

### Using Debug Breakpoints

For complex debugging scenarios:

1. Use breakpoint instructions via `detour_gen_brk`
2. Add manual debugging code in detour functions
3. Examine trampoline memory regions for corruption

Sources: [src/detours.cpp:149-155](), [src/detours.cpp:382-388]()

## Error Handling in Sample Applications

The sample applications in the Detours package demonstrate proper error handling techniques:

1. **Error checking**: Functions check return values and handle errors
2. **Error propagation**: Errors are reported to the application layer
3. **Cleanup on failure**: Resources are properly released when operations fail

Sources: [samples/findfunc/target.h:11-14](), [samples/slept/slept.h:11-16]()

## Summary

Effective error handling and debugging with Detours involves:

1. Checking function return values and examining error codes
2. Using debug builds for enhanced error information
3. Understanding common failure patterns and their solutions
4. Proper transaction handling with appropriate cleanup
5. Utilizing built-in debugging mechanisms for complex issues

For advanced usage scenarios, understanding the architecture-specific debugging features and memory management patterns of Detours will help resolve complex issues more effectively.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [README.md](README.md)
- [samples/syelog/syelog.cpp](samples/syelog/syelog.cpp)
- [samples/tryman/tstman.cpp](samples/tryman/tstman.cpp)

</details>



This document outlines how to contribute to the Microsoft Detours project. Whether you're interested in reporting bugs, improving documentation, or contributing code, this guide will help you understand the process and best practices for effectively participating in the project.

Sources: [README.md:18-36]()

## Ways to Contribute

There are several ways you can contribute to the Microsoft Detours project:

1. **Answer questions**: Help other users by answering questions in the [GitHub Issues](https://github.com/microsoft/detours/issues) or [Discussions](https://github.com/microsoft/detours/discussions) sections.

2. **Improve documentation**: Enhance the Wiki with better explanations, examples, or clarifications.

3. **Submit bugs**: Report bugs and help verify fixes as they are implemented.

4. **Review code**: Provide feedback on pending pull requests.

5. **Contribute code**: Implement new features or fix existing issues.

```mermaid
flowchart TD
    subgraph "Contribution Areas"
        A["Potential Contributor"] --> B["Answer Questions"]
        A --> C["Improve Documentation"]
        A --> D["Submit Bugs"]
        A --> E["Review Code"]
        A --> F["Contribute Code"]
    end
    
    subgraph "Project Components"
        G["Core API\n(detours.h/detours.cpp)"]
        H["Disassembly Engine\n(disasm*.cpp)"]
        I["Module Management\n(modules.cpp)"]
        J["Process Creation\n(creatwth.cpp)"]
        K["Import Tables\n(uimports.cpp)"]
        L["Samples\n(samples/*)"]
        M["Build System\n(*.mak)"]
    end
    
    B -.-> N["GitHub Issues/Discussions"]
    C -.-> O["Wiki Pages"]
    D -.-> P["Bug Tracker"]
    E -.-> Q["Pull Requests"]
    F -.-> Q
    
    P -.-> G
    P -.-> H
    P -.-> I
    P -.-> J
    P -.-> K
    P -.-> L
    P -.-> M
    
    Q -.-> G
    Q -.-> H
    Q -.-> I
    Q -.-> J
    Q -.-> K
    Q -.-> L
    Q -.-> M
```

Sources: [README.md:18-27]()

## Contributing Process

The general process for contributing to the Detours project follows these steps:

```mermaid
flowchart TD
    A["Identify Issue/Feature"] --> B["Check Documentation\n(Wiki/FAQ)"]
    B --> C["Create GitHub Issue"]
    C --> D["Discuss with Maintainers"]
    D --> E["Fork Repository"]
    E --> F["Implement Solution"]
    F --> G["Test Across Platforms\n(x86, x64, ARM, ARM64)"]
    G --> H["Submit Pull Request"]
    H --> I["CLA Verification"]
    I --> J["Code Review"]
    J --> K{"Changes Required?"}
    K -- "Yes" --> F
    K -- "No" --> L["PR Merged"]
```

Sources: [README.md:18-36](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Reporting Issues

When reporting issues with Detours, it's important to provide clear, concise information that helps maintainers understand and reproduce the problem.

### Bug Report Guidelines

1. **Check existing issues**: Before reporting, search existing issues to avoid duplicates.

2. **Include a minimal test case**: Create a small, self-contained test program that demonstrates the issue.

3. **Provide compilation commands**: Include the exact commands used to compile your test case.

4. **Specify Detours version**: Indicate which version of Detours you're using.

5. **Describe expected behavior**: Clearly state what you expected to happen versus what actually happened.

Example bug report format:

```
Description:
[Clear description of the issue]

Test Case:
[Minimal code demonstrating the problem]

Compilation:
[Command used to compile the test]

Output:
[Actual output/error messages]

Expected Output:
[What was expected to happen]

Detours Version: 4.0.1
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-73]()

### Questions and Discussions

For general questions about using Detours:

1. First check the [Wiki](https://github.com/microsoft/Detours/wiki) and [FAQ](https://github.com/microsoft/Detours/wiki/FAQ).

2. Use [GitHub Discussions](https://github.com/microsoft/Detours/discussions) rather than filing an issue for questions.

Sources: [.github/ISSUE_TEMPLATE/question.md:1-18]()

## Pull Request Guidelines

When submitting code changes to Detours, follow these guidelines to ensure your contribution can be efficiently reviewed and merged:

### Before Submitting

1. **Maintain API Compatibility**: Ensure your changes don't break existing APIs by changing return types, function parameters, or renaming functions.

2. **Test Thoroughly**: All changes must be tested across supported platforms and architectures.

3. **Original Work**: Your contributions should be written from scratch. If derived from other projects, you must disclose this.

### Technical Implementation Guidelines

When implementing your changes, consider these technical aspects of the Detours codebase:

1. **Preserve cross-platform support**: Detours supports multiple Windows architectures (x86, x64, ARM, ARM64, IA64).

2. **Maintain build system compatibility**: Changes should build with the existing makefiles.

3. **Consider backward compatibility**: Detours is used in many production environments, so backward compatibility is critical.

```mermaid
flowchart LR
    subgraph "Pull Request Workflow"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit PR"]
        E --> F["Address Feedback"]
        F --> G["PR Merged"]
    end
    
    subgraph "Testing Requirements"
        H["Test on x86"]
        I["Test on x64"]
        J["Test on ARM/ARM64\n(if applicable)"]
        K["Verify Sample Applications"]
    end
    
    D --- H
    D --- I
    D --- J
    D --- K
```

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Contributor License Agreement

Most contributions to the Detours project require signing a Contributor License Agreement (CLA) declaring that you have the right to, and actually do, grant Microsoft the rights to use your contribution.

### CLA Process

1. When you submit a pull request, a CLA bot will automatically determine whether you need to provide a CLA.

2. The bot will decorate the PR appropriately (e.g., with a status check or comment) with instructions.

3. Follow the instructions provided by the bot to complete the CLA process.

4. You only need to complete the CLA once for all Microsoft open-source projects.

Sources: [README.md:28-34]()

## Code of Conduct

The Detours project has adopted the [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/). By participating in this project, you agree to abide by its terms.

Sources: [README.md:36]()

## Detours Codebase Organization

Understanding the structure of the Detours codebase will help you contribute more effectively. The codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        A["detours.h"] --- B["detours.cpp"]
        B --- C["disasm.cpp"]
        C --- C1["disolx86.cpp"]
        C --- C2["disolx64.cpp"]
        C --- C3["disolarm.cpp"]
        C --- C4["disolarm64.cpp"]
        C --- C5["disolia64.cpp"]
        B --- D["modules.cpp"]
        B --- E["creatwth.cpp"]
        B --- F["uimports.cpp"]
    end
    
    subgraph "Build System"
        G["Makefiles"]
        G1["system.mak"]
        G2["common.mak"]
        G --- G1
        G --- G2
    end
    
    subgraph "Samples and Tests"
        H["Sample Applications"]
        I["Test Suite"]
    end
    
    A -.-> H
    B -.-> I
```

When contributing code, focus on the specific component you're modifying, and ensure that your changes are consistent with the architectural patterns used throughout that component.

Sources: System Architecture Overview diagrams

## Common Contribution Scenarios

Here are some common scenarios for contributing to Detours:

### Documentation Improvements

1. Identify unclear or missing documentation in the Wiki
2. Create a pull request with improved documentation
3. Ensure explanations are technically accurate and easy to understand

### Bug Fixes

1. Create a minimal test case that reproduces the issue
2. Locate the relevant component in the codebase
3. Implement a fix that addresses the root cause
4. Test the fix across all supported platforms
5. Submit a pull request with the fix

### New Features

1. Discuss the proposed feature in a GitHub issue first
2. Get feedback from maintainers on the design
3. Implement the feature with consideration for compatibility
4. Add appropriate tests and documentation
5. Submit a pull request

Sources: [README.md:18-36](), System Architecture Overview diagrams

## Getting Help

If you have questions about contributing to Detours:

1. Check the [Detours Wiki](https://github.com/microsoft/Detours/wiki)
2. Ask in [GitHub Discussions](https://github.com/microsoft/Detours/discussions)
3. Reach out via the appropriate channels listed in the README

You can also subscribe to the detours-announce mailing list for important announcements about the project by sending an email to listserv@lists.research.microsoft.com with a message body containing only the text `SUBSCRIBE DETOURS-ANNOUNCE`.

Sources: [README.md:42-49]()

---

# Page: Reporting Issues

# Reporting Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)

</details>



## Purpose and Scope

This document provides guidelines for reporting bugs and issues in the Microsoft Detours library. It covers how to create effective bug reports, what information to include, and where to submit different types of issues. For information about contributing code changes, see [Pull Request Guidelines](#7.2).

## Issue Reporting Channels

Microsoft Detours has two primary channels for reporting issues and asking questions:

1. **GitHub Issues** - For confirmed bugs and implementation issues
2. **GitHub Discussions** - For questions, usage help, and unclear problems

Choose the appropriate channel to ensure your issue is addressed efficiently.

```mermaid
flowchart TD
    A["Issue or Question?"] -->|"Bug or defect"| B["GitHub Issues"]
    A -->|"Question about usage"| C["GitHub Discussions"]
    A -->|"Not sure"| D["Check FAQ first"]
    D -->|"Not answered"| C
    D -->|"Found bug"| B
    
    B --> E["Use Bug Report Template"]
    C --> F["Search existing discussions"]
    F -->|"Not found"| G["Create new discussion"]
```

Sources: [.github/ISSUE_TEMPLATE/question.md](), [.github/ISSUE_TEMPLATE/bug-report.md]()

## Before Reporting

Before reporting an issue, take these preliminary steps:

1. **Check the FAQ**: Many common issues are already addressed in the [FAQ](#) section
2. **Search existing issues**: Your issue may have been reported already
3. **Verify the problem**: Confirm it's reproducible and not specific to your environment
4. **Determine issue type**: Decide if it's a bug (GitHub Issues) or a question (GitHub Discussions)

Sources: [.github/ISSUE_TEMPLATE/question.md:13-14]()

## Bug Report Contents

When reporting a bug, include these essential components to help maintainers understand and fix the issue:

```mermaid
graph TD
    subgraph "Bug Report Structure"
        A["Clear Issue Title"] --> B["Detailed Bug Description"]
        B --> C["Minimal Reproducible Example"]
        C --> D["Compilation Commands"]
        D --> E["Expected vs. Actual Behavior"]
        E --> F["Detours Version Information"]
        F --> G["Additional Context"]
    end
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:10-72]()

### Reproducible Test Case

A minimal reproducible test case is crucial for efficient bug fixing. It should:

1. Be self-contained and minimal
2. Demonstrate only the issue being reported
3. Include compilation commands
4. Show program output if relevant

Example format:

```
C:\Temp>type repro.cpp
#include <detours.h>
// Minimal code that reproduces the issue

C:\Temp>cl.exe /EHsc /W4 /WX .\repro.cpp -I. ..\lib.X64\detours.lib
// Include compiler output

C:\Temp>.\repro.exe
// Include program output
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:16-50]()

### Version Information

Always include the Detours version you're using, using one of these methods:

| Method | Format | Example |
|--------|--------|---------|
| Release version | Version X.Y.Z of Detours | Version 4.0.1 of Detours |
| Git commit hash | GitHub commit URL | https://github.com/microsoft/Detours/commit/2195148 |

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:57-69]()

## Asking Questions

For questions about using Detours, follow this process:

1. Check the Wiki and FAQ first
2. If your question isn't answered, use GitHub Discussions instead of Issues
3. Be specific about what you're trying to accomplish
4. Include relevant code snippets if needed

This helps keep the Issues tracker focused on actual bugs.

Sources: [.github/ISSUE_TEMPLATE/question.md:10-17]()

## Issue Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Submitted
    Submitted --> Triage: Maintainer review
    Triage --> NeedsInfo: More information needed
    Triage --> Confirmed: Bug verified
    Triage --> Declined: Not a bug/won't fix
    Triage --> Duplicate: Already reported
    
    NeedsInfo --> Confirmed: Information provided
    NeedsInfo --> Stale: No response
    Stale --> Closed: Timeout
    
    Confirmed --> InProgress: Developer assigned
    InProgress --> FixSubmitted: PR created
    FixSubmitted --> Fixed: PR merged
    Fixed --> [*]
    
    Declined --> [*]
    Duplicate --> [*]
    Closed --> [*]
```

## Best Practices for Issue Reporting

### Do:
- Use clear, descriptive titles
- Provide minimal code that reproduces the issue
- Include exact compiler commands
- Specify the Detours version
- Check if the issue already exists

### Don't:
- Ask general usage questions in Issues (use Discussions instead)
- Submit multiple problems in a single issue
- Omit steps needed to reproduce the problem
- Include unrelated code in your example

## Security Issues

For security vulnerabilities, do not report them publicly as Issues. Instead, follow responsible disclosure practices and report security issues per Microsoft's security reporting guidelines.

## FAQ for Issue Reporting

**Q: When should I use Issues vs. Discussions?**  
A: Use Issues for confirmed bugs in Detours implementation. Use Discussions for questions, usage help, and unclear problems.

**Q: My issue was closed as "Not a bug," what does this mean?**  
A: This usually indicates the behavior is either working as designed or is outside the scope of what Detours is intended to handle.

**Q: How do I report a build system issue?**  
A: Include the exact build commands, environment details, and complete error messages in your bug report.

Sources: [.github/ISSUE_TEMPLATE/bug-report.md](), [.github/ISSUE_TEMPLATE/question.md]()

---

# Page: Pull Request Guidelines

# Pull Request Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md](.github/PULL_REQUEST_TEMPLATE/pull_request_template.md)
- [.github/codeql/codeql-config.yml](.github/codeql/codeql-config.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [samples/traceapi/_win32.cpp](samples/traceapi/_win32.cpp)

</details>



This page outlines the guidelines and processes for submitting pull requests to the Microsoft Detours project. Following these guidelines will help ensure that your contributions are processed efficiently and can be integrated smoothly into the codebase.

For information about reporting bugs or asking questions, see [Reporting Issues](#7.1).

## Overview of Pull Request Process

The Microsoft Detours project follows a structured pull request process to maintain code quality and compatibility. All changes to the codebase, whether bug fixes, new features, or documentation improvements, should follow these guidelines.

```mermaid
flowchart TD
    A["Developer Fork"] --> B["Make Changes"]
    B --> C["Run Tests Locally"]
    C --> D["Create Pull Request"]
    D --> E["CI Builds Run"]
    E --> F["Code Review"]
    F --> G{Approved?}
    G -->|Yes| H["Merge"]
    G -->|No| I["Address Feedback"]
    I --> F
```

Sources: [.github/workflows/main.yml:10-15](), [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Prerequisites

Before submitting a pull request, ensure you have:

1. **Forked the repository** and created a branch for your changes
2. **Set up your development environment** with the necessary tools
3. **Familiarized yourself** with the Detours architecture and components
4. **Read the contribution requirements** in this document

## Pull Request Requirements

### Core Requirements

All pull requests must adhere to these core requirements:

```mermaid
graph TD
    subgraph "PR Requirements"
        A["No API Breaks"] --> B["Changes Must Be Tested"]
        B --> C["Original Work"]
        C --> D["License Compatible"]
        D --> E["Passes CI Builds"]
    end
    
    subgraph "API Compatibility"
        A1["Keep Function Signatures"] 
        A2["Maintain Return Types"]
        A3["Preserve Parameter Names/Types"]
        A4["Keep Existing Behavior"]
    end
    
    A --- A1
    A --- A2
    A --- A3
    A --- A4
```

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:3-12]()

1. **API Compatibility**: Changes must not break existing public APIs
   - No changes to public function return types
   - No changes to function parameter types or counts
   - No renaming of public-facing functions
   - No changes that would alter behavior in a way that breaks existing code

2. **Tested Changes**: All changes must include appropriate testing
   - Any new functionality should have corresponding tests
   - Bug fixes should include tests that reproduce the fixed issue
   - Existing tests must continue to pass

3. **Original Work**: Changes should be written from scratch using only this repository
   - If your changes are derived from any other project, you must explicitly mention this

4. **License Compatibility**: Any code from external sources must have compatible licensing
   - When incorporating outside ideas, ensure license compatibility is noted in the PR

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:3-12]()

### Code Quality Requirements

Pull requests should maintain high code quality standards:

1. **Code Style**: Follow the existing code style in the repository
   - Match indentation, naming conventions, and formatting
   - Be consistent with the surrounding code

2. **Documentation**: Include appropriate documentation
   - Update existing documentation affected by your changes
   - Add comments to explain complex logic
   - Provide clear PR description explaining the changes

3. **Performance**: Consider performance implications
   - Avoid introducing performance regressions
   - Be mindful of resource usage, especially in critical paths

## Test Requirements

All pull requests must pass the CI pipeline before being merged.

### Continuous Integration Checks

The CI system automatically runs a series of checks on your pull request:

```mermaid
flowchart TD
    PR["Pull Request Submitted"] --> CI["CI Process Begins"]
    
    subgraph "Build Matrix"
        B1["Windows 2019 x86 Debug"]
        B2["Windows 2019 x86 Release"]
        B3["Windows 2019 x64 Debug"]
        B4["Windows 2019 x64 Release"]
        B5["Windows 2019 ARM64 Debug"]
        B6["Windows 2019 ARM64 Release"]
        B7["Windows 2022 x86 Debug"]
        B8["Windows 2022 x86 Release"]
        B9["Windows 2022 x64 Debug"]
        B10["Windows 2022 x64 Release"]
        B11["Windows 2022 ARM64 Debug"]
        B12["Windows 2022 ARM64 Release"]
    end
    
    subgraph "Analysis"
        C1["CodeQL Analysis"]
        C2["Static Analysis"]
    end
    
    CI --> B1
    CI --> B2
    CI --> B3
    CI --> B4
    CI --> B5
    CI --> B6
    CI --> B7
    CI --> B8
    CI --> B9
    CI --> B10
    CI --> B11
    CI --> B12
    
    CI --> C1
    CI --> C2
    
    B1 & B2 & B3 & B4 & B5 & B6 & B7 & B8 & B9 & B10 & B11 & B12 & C1 & C2 --> D["All Checks Pass?"]
    
    D -->|Yes| E["Ready for Review"]
    D -->|No| F["Fix Issues"]
    F --> PR
```

Sources: [.github/workflows/main.yml:23-74]()

1. **Build Matrix**: The CI system builds your changes across multiple environments:
   - Operating Systems: Windows 2019, Windows 2022
   - Architectures: x86, x64, ARM64
   - Configurations: Debug, Release

2. **Tests**: Unit tests are run for supported platforms

3. **Code Analysis**:
   - CodeQL analysis for security and quality issues
   - Microsoft C++ static analysis

### Local Testing

Before submitting, you should test your changes locally:

1. Build the library with your changes using:
   ```
   nmake
   ```

2. Run the test suite:
   ```
   cd tests
   nmake test
   ```

3. Test on multiple configurations if possible:
   - Test on x86 and x64 architectures
   - Test in both Debug and Release configurations

Sources: [.github/workflows/main.yml:49-61]()

## Submitting Your Pull Request

When ready to submit your PR:

1. **Create the PR** against the `main` branch
2. **Fill out the PR template** completely
3. **Reference any related issues**
4. **Provide a clear description** of the changes

### PR Description Guidelines

Your PR description should include:

1. **What**: A clear description of the changes
2. **Why**: The purpose of the changes and the problem they solve
3. **How**: Brief explanation of implementation approach
4. **Testing**: Description of how the changes were tested
5. **Screenshots/Examples**: If applicable, for visual changes

## Pull Request Review Process

After submitting your PR:

1. **CI checks run** to verify builds and tests pass
2. **Maintainers review** the code changes
3. **Feedback may be provided** which needs to be addressed
4. **Approval** is given when the PR meets all requirements
5. **Merge** occurs after approval, typically by repository maintainers

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| CI Build Failures | Check the detailed logs for specific errors. Most commonly, failures are due to compiler warnings, failing tests, or platform-specific issues. |
| Code Style Feedback | Apply suggested style changes to match existing code patterns. |
| API Compatibility Concerns | Revise your approach to maintain backward compatibility. |
| Test Coverage | Add or improve tests to cover your changes. |
| Documentation | Update or add documentation to reflect your changes. |

## Contribution License

By submitting a pull request, you confirm that your contributions are made under the license of the project. All new files should include the appropriate license header.

Sources: [.github/PULL_REQUEST_TEMPLATE/pull_request_template.md:1-13]()

## Related Resources

- [Overview](#1) - Introduction to the Microsoft Detours library
- [Reporting Issues](#7.1) - How to report bugs or issues
- [Build System](#4) - Details on building the library
- [CI/CD Pipeline](#4.3) - More information about the continuous integration process