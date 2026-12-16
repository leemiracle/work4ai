<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/overview/android_plt_hook_overview.zh-CN.md](docs/overview/android_plt_hook_overview.zh-CN.md)
- [docs/overview/code/main/jni/main.c](docs/overview/code/main/jni/main.c)

</details>



This document explains the fundamental technical concepts behind xHook, focusing on PLT (Procedure Linkage Table) hooking, ELF file structure, memory management, and how function interception works in Android native libraries. For practical usage examples, see [Basic Usage](#5.1) and [Advanced Examples](#5.2). For the implementation details, see [Core Implementation](#3.1).

## What is PLT Hooking?

PLT hooking is a technique that intercepts function calls between shared libraries by modifying function address pointers in memory. It allows developers to replace external function calls with custom implementations without modifying the original library files.

In Android native development, applications often use shared libraries (.so files) that call functions from other libraries. These external function calls go through the Procedure Linkage Table (PLT) and Global Offset Table (GOT), which are part of the ELF (Executable and Linkable Format) file structure. By modifying entries in these tables, xHook can redirect function calls to custom implementations.

**PLT Hooking Mechanism**

```mermaid
flowchart LR
    subgraph "Before Hooking"
        AppCodeBefore["Application Code"] -->|"Calls function"| PLTBefore["PLT Entry"]
        PLTBefore -->|"Jumps to address in"| GOTBefore["GOT Entry"]
        GOTBefore -->|"Points to"| OrigFunc["Original Function"]
    end
    
    subgraph "After Hooking"
        AppCodeAfter["Application Code"] -->|"Calls function"| PLTAfter["PLT Entry"]
        PLTAfter -->|"Jumps to address in"| GOTAfter["GOT Entry"]
        GOTAfter -->|"Modified to point to"| HookFunc["Hook Function"]
        HookFunc -->|"Can optionally call"| OrigFuncAfter["Original Function"]
    end
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:202-207](). [docs/overview/android_plt_hook_overview.zh-CN.md:669-676]()

## ELF File Structure

Android native libraries are in ELF format. Understanding this structure is essential for implementing PLT hooking.

**Key ELF Components for Hooking**

```mermaid
flowchart TD
    ELF["ELF File"] --> Header["ELF Header"]
    ELF --> PHT["Program Header Table (PHT)"]
    ELF --> SHT["Section Header Table (SHT)"]
    
    Header -->|"Contains pointers to"| PHT
    Header -->|"Contains pointers to"| SHT
    
    SHT --> Sections["Important Sections"]
    
    Sections --> DynStr[".dynstr: String Constants"]
    Sections --> DynSym[".dynsym: Symbol Information"]
    Sections --> Text[".text: Machine Instructions"]
    Sections --> Dynamic[".dynamic: Dynamic Linking Info"]
    Sections --> GOT[".got: Global Offset Table"]
    Sections --> PLT[".plt: Procedure Linkage Table"]
    Sections --> RelPlt[".rel.plt: PLT Relocation Info"]
    Sections --> RelDyn[".rel.dyn: Other Relocation Info"]
    
    DynStr -.-> DynSym
    GOT <-.-> PLT
    RelPlt --> PLT
    RelDyn --> GOT
    
    subgraph "Runtime Memory View"
        Dynamic -->|"Provides locations of"| GOT
        Dynamic -->|"Provides locations of"| PLT
    end
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:145-207](). [docs/overview/android_plt_hook_overview.zh-CN.md:241-261]()

When an ELF file is loaded into memory, it exists in what's called the "execution view," organized by segments rather than sections. The dynamic linker maps these segments into memory and performs relocations that resolve the addresses of external functions.

## The Hooking Process

xHook implements PLT hooking through a systematic process of locating, modifying, and managing function pointers in memory.

**xHook Processing Flow**

```mermaid
flowchart TD
    Start(["Start Hook Process"]) --> FindELF["Find Target ELF in Memory"]
    FindELF --> ValidateELF["Validate ELF Header"]
    ValidateELF --> CalcBaseAddr["Calculate ELF Base Address"]
    CalcBaseAddr --> FindDynamic["Locate .dynamic Section"]
    FindDynamic --> GetSections["Get Addresses of Key Sections"]
    GetSections --> FindSymbol["Find Target Symbol"]
    FindSymbol --> LocateReloc["Locate Relocation Entries"]
    LocateReloc --> CheckPerm["Check Memory Permissions"]
    CheckPerm --> ModifyPerm["Modify Memory Permissions if Needed"]
    ModifyPerm --> BackupOrig["Backup Original Function Pointer"]
    BackupOrig --> ReplacePtr["Replace with New Function Pointer"]
    ReplacePtr --> RestorePerm["Restore Memory Permissions"]
    RestorePerm --> ClearCache["Clear Instruction Cache"]
    ClearCache --> End(["Hook Complete"])
    
    subgraph "Memory Management"
        CheckPerm
        ModifyPerm
        RestorePerm
        ClearCache
    end
    
    subgraph "ELF Navigation"
        FindELF
        ValidateELF
        CalcBaseAddr
        FindDynamic
        GetSections
    end
    
    subgraph "Target Location"
        FindSymbol
        LocateReloc
    end
    
    subgraph "Hook Operation"
        BackupOrig
        ReplacePtr
    end
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:669-676](). [docs/overview/code/main/jni/main.c:17-46]()

## Base Address Calculation

One of the critical aspects of hooking is correctly determining the base address of the target library in memory. This is essential because ELF files can be loaded at different addresses each time an application runs due to Address Space Layout Randomization (ASLR).

xHook calculates the base address by:
1. Reading `/proc/self/maps` to find where the library is loaded
2. Identifying the entry with offset 0 for the target library
3. Calculating the true base address by adjusting for the virtual address in the first PT_LOAD segment

```mermaid
flowchart LR
    Maps["/proc/self/maps"] -->|"Parse"| LibEntries["Library Entries"]
    LibEntries -->|"Find target with offset 0"| TargetEntry["Target Entry"]
    TargetEntry -->|"Extract start address"| StartAddr["Start Address (p0)"]
    
    ELF["ELF File"] -->|"Parse PHT"| PTLoadSegment["First PT_LOAD Segment"]
    PTLoadSegment -->|"Extract p_vaddr"| Vaddr["Virtual Address (p1)"]
    
    StartAddr -->|"Calculate: p0 - p1"| BaseAddr["Actual Base Address"]
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:481-527](). [docs/overview/android_plt_hook_overview.zh-CN.md:684-698](). [docs/overview/code/main/jni/main.c:24-33]()

## Memory Management and Protection

Modifying code in memory requires careful handling of memory permissions and processor cache management.

### Memory Permissions

xHook needs to modify memory that may be read-only by default. It uses `mprotect()` to temporarily change memory permissions, perform the hook, and then restore the original permissions.

### Instruction Cache Management

After modifying memory, xHook must clear the instruction cache to ensure the processor sees the changes. This is done using `__builtin___clear_cache()`.

### Segmentation Fault Protection (SFP)

xHook implements a system to handle potential segmentation faults during hooking operations:

```mermaid
flowchart TD
    Start(["Hook Operation"]) --> SetFlag["Set Global Safety Flag"]
    SetFlag --> HookLogic["Enter Dangerous Memory Operation"]
    HookLogic -->|"Success"| ClearFlag["Clear Safety Flag"]
    HookLogic -->|"Segmentation Fault"| SigHandler["Signal Handler"]
    SigHandler -->|"Check Safety Flag"| Decision{"In Dangerous Area?"}
    Decision -->|"Yes"| LongJump["Skip Operation via siglongjmp()"]
    Decision -->|"No"| RestoreHandler["Restore Default Handler"]
    RestoreHandler --> Crash["Allow Normal Crash Handling"]
    LongJump --> ClearFlag
    ClearFlag --> End(["Continue Execution"])
```

This protection mechanism prevents the application from crashing if a segmentation fault occurs during the hooking process.

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:717-747](). [README.md:123-130]()

## Symbol Resolution and Interception

xHook identifies functions to hook using symbol names (like "malloc"). It searches for these symbols in the target library and identifies all places where they're called.

The interception mechanism works through these key steps:
1. Register hook information using symbol names and replacement functions
2. Locate all occurrences of the symbol in loaded libraries
3. Replace function pointers in the GOT with pointers to replacement functions
4. Optionally store the original function pointers for later use

The registration process can use regular expressions to match library pathnames, allowing for precise targeting of specific libraries.

**Symbol Resolution and Interception Flow**

```mermaid
flowchart LR
    Register["xhook_register()"] -->|"Stores info"| HookInfo["Hook Registration Info"]
    Refresh["xhook_refresh()"] -->|"Triggers"| Processing["Hook Processing"]
    
    Processing -->|"For each registered hook"| FindLib["Find Matching Libraries"]
    FindLib -->|"For each library"| FindSymbol["Find Symbol in .dynsym"]
    FindSymbol -->|"Get symbol index"| LocateRelocs["Locate Relocations"]
    LocateRelocs -->|"Find GOT entries"| ModifyEntries["Modify GOT Entries"]
    
    ModifyEntries --> BackupOrig["Store Original Function"]
    ModifyEntries --> ReplaceFunc["Install New Function"]
```

Sources: [README.md:56-98](). [docs/overview/android_plt_hook_overview.zh-CN.md:326-357]()

## Implementation Considerations

### Compatibility Challenges

xHook addresses several compatibility challenges:

- **Different ELF Hash Types**: Supports both ELF HASH and GNU HASH indexed symbols
- **Relocation Encoding**: Handles SLEB128 encoded relocation information
- **Architecture Support**: Works with armeabi, armeabi-v7a, arm64-v8a, x86, and x86_64
- **Android Version Support**: Compatible with Android 4.0 through 10 (API levels 14-29)

### Hook Limitations

PLT hooking has some inherent limitations:

1. It can only hook external function calls, not internal function calls within the same library
2. Certain compiler optimizations may affect hookability, especially with local function pointers
3. Lazy binding (supported only on MIPS architecture in Android) affects when hooks take effect

Sources: [README.md:20-28](). [docs/overview/android_plt_hook_overview.zh-CN.md:703-713](). [docs/overview/android_plt_hook_overview.zh-CN.md:752-768]()

## Practical Use Cases

xHook enables several important capabilities for Android developers:

| Use Case | Description | Example |
|----------|-------------|---------|
| Memory Leak Detection | Hook memory allocation functions to track allocations and detect leaks | Hooking malloc/free/realloc |
| Network Monitoring | Intercept socket operations to monitor network traffic | Hooking socket/connect calls |
| Security Monitoring | Track security-sensitive operations | Monitoring system calls |
| Bug Workarounds | Fix issues in third-party libraries without source code | Replacing problematic functions |
| Performance Analysis | Measure execution time of critical functions | Adding timing code |

Sources: [README.md:136-171](). [docs/overview/android_plt_hook_overview.zh-CN.md:82-91]()

By understanding these core concepts, developers can effectively utilize xHook to monitor, debug, and modify the behavior of native code in Android applications without requiring root access or modifying the original libraries.

---

