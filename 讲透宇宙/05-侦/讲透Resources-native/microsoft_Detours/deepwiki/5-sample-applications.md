<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 5 Sample Applications · fetched 2026-11-16 -->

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

