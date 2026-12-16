<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 1 Overview · fetched 2026-11-16 -->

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

