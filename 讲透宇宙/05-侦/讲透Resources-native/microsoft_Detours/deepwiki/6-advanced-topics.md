<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/Detours · page 6 Advanced Topics · fetched 2026-11-16 -->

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

