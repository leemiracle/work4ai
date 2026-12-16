<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 2 Core API · fetched 2026-11-16 -->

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

