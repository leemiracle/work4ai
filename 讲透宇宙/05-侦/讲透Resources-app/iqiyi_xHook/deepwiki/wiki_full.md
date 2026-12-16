# Page: xHook Overview

# xHook Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose

xHook is a PLT (Procedure Linkage Table) hook library for Android native ELF (executable and shared libraries). This document introduces the core concepts, capabilities, and architecture of xHook. For detailed technical explanations of the PLT hooking mechanism, see [PLT Hooking on Android](#2.1). For API documentation, see [API Documentation](#4).

Sources: [README.md:15-17]()

## What is xHook?

xHook allows developers to intercept function calls in native libraries on Android without requiring root access or system permissions. It works by modifying the PLT entries in ELF files to redirect function calls to custom implementations, while preserving the ability to call the original functions when needed.

The library has been optimized for stability and compatibility across multiple Android versions and CPU architectures, making it a reliable tool for debugging, monitoring, and modifying the behavior of native code in Android applications.

Sources: [README.md:15-17](), [README.zh-CN.md:15-17]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Application Layer"
        App["Android Application"]
        Biz["Business Logic"]
    end
    
    subgraph "Java Interface Layer"
        XHookJava["XHookJava API"]
        NativeHandler["JNI Bridge"]
    end
    
    subgraph "Native Implementation Layer"
        xhook["xhook Core (xh_core)"]
        subgraph "Core Components"
            ELF["ELF Parser (xh_elf)"]
            Hook["Hook Management"]
            Util["Memory Utilities (xh_util)"]
            Log["Logging System (xh_log)"]
            SFP["Segmentation Fault Protection"]
        end
    end
    
    subgraph "Target Libraries"
        SysLibs["System Libraries"]
        AppLibs["Application Libraries"]
    end
    
    App --> XHookJava
    Biz --> XHookJava
    XHookJava --> NativeHandler
    NativeHandler --> xhook
    xhook --> Hook
    xhook --> ELF
    xhook --> Util
    xhook --> Log
    xhook --> SFP
    Hook -.-> SysLibs
    Hook -.-> AppLibs
```

Sources: [README.md:15-28](), [README.zh-CN.md:15-28]()

## Key Features

xHook provides a robust set of features for PLT hooking on Android:

| Feature | Description |
|---------|-------------|
| Wide platform support | Android 4.0 - 10 (API level 14 - 29) |
| Architecture support | armeabi, armeabi-v7a, arm64-v8a, x86, and x86_64 |
| Symbol indexing | Supports both ELF HASH and GNU HASH indexed symbols |
| Relocation encoding | Supports SLEB128 encoded relocation info |
| Pattern matching | Supports setting hook info via regular expressions (POSIX BRE) |
| No special permissions | Does not require root permission or any system permissions |
| Zero dependencies | Does not depend on any third-party shared libraries |
| Crash protection | Optional segmentation fault protection for stability |

Sources: [README.md:20-28](), [README.zh-CN.md:20-28]()

## How PLT Hooking Works

```mermaid
flowchart LR
    subgraph "Before Hooking"
        AppCode1["Application Code"]
        PLT1["PLT Entry"]
        GOT1["GOT Entry"]
        Original["Original Function"]
        
        AppCode1 -->|"Call function()"| PLT1
        PLT1 -->|"Jump via GOT"| GOT1
        GOT1 -->|"Points to"| Original
    end
    
    subgraph "After Hooking"
        AppCode2["Application Code"]
        PLT2["PLT Entry"]
        GOT2["GOT Entry"]
        Replacement["Replacement Function"]
        OriginalFunc["Original Function"]
        
        AppCode2 -->|"Call function()"| PLT2
        PLT2 -->|"Jump via GOT"| GOT2
        GOT2 -->|"Now points to"| Replacement
        Replacement -->|"Optional call to original"| OriginalFunc
    end
    
    xHookLib["xHook Library"] -->|"Modifies"| GOT2
```

xHook works by modifying the Global Offset Table (GOT) entries that PLT entries point to. When an application calls a function in a shared library, the call goes through the PLT, which then jumps to the address stored in the GOT. By changing the address in the GOT, xHook redirects the call to a custom implementation while preserving the ability to call the original function when needed.

Sources: [README.md:58-69](), [README.zh-CN.md:58-69]()

## Core Operational Flow

```mermaid
flowchart TD
    Start(["Application starts"])
    Init["1. Initialize xHook"]
    Register["2. Register hooks via xhook_register()"]
    Ignore["3. Optionally ignore hooks via xhook_ignore()"]
    Refresh["4. Execute hooks via xhook_refresh()"]
    Monitor["5. Monitor in background"]
    Hook["6. Intercept function calls"]
    Execute["7. Execute replacement functions"]
    
    Start --> Init
    Init --> Register
    Register --> Ignore
    Ignore --> Refresh
    Refresh --> Monitor
    Monitor -->|"Periodically"| Refresh
    Refresh --> Hook
    Hook --> Execute
```

The operational flow of xHook follows these steps:

1. **Initialization**: The application initializes the xHook library
2. **Hook Registration**: The application registers hooks for specific functions using `xhook_register()`
3. **Optional Ignoring**: Specific hooks can be ignored using `xhook_ignore()`
4. **Hook Execution**: The actual hooking is performed by calling `xhook_refresh()`
5. **Background Monitoring**: When using async mode, a background thread monitors for newly loaded libraries
6. **Function Interception**: When target functions are called, they are intercepted via the modified GOT
7. **Replacement Execution**: The replacement functions are executed instead of the original ones

Sources: [README.md:56-102](), [README.zh-CN.md:56-102]()

## API Overview

xHook provides a simple C API for registering and managing hooks:

| Function | Description |
|----------|-------------|
| `xhook_register()` | Register a hook for a specific symbol in libraries matching a regex pattern |
| `xhook_ignore()` | Ignore previously registered hooks based on library name and symbol |
| `xhook_refresh()` | Perform the actual hooking operation (async or sync) |
| `xhook_clear()` | Clear xHook's cache and reset all global flags |
| `xhook_enable_debug()` | Enable or disable debug logging |
| `xhook_enable_sigsegv_protection()` | Enable or disable segmentation fault protection |

For detailed API documentation, see [Native API](#4.1) and [Java API](#4.2).

Sources: [README.md:52-130](), [README.zh-CN.md:52-130]()

## Common Use Cases

xHook can be applied to various scenarios in Android native development:

```mermaid
graph TD
    subgraph "Use Cases"
        MemLeak["Memory Leak Detection"]
        NetMon["Network Traffic Monitoring"]
        SecMon["Security Monitoring"]
        BugFix["Bug Fixes/Workarounds"]
        Logging["Log Filtering & Redirection"]
        DefInjection["Defense Against Injection"]
    end
    
    subgraph "Example Hooks"
        MemFunc["malloc, calloc, realloc, free"]
        NetFunc["socket, connect, bind, getaddrinfo"]
        Log["__android_log_* functions"]
        SysFix["Replacement of buggy functions"]
        MapFunc["mmap, munmap"]
    end
    
    MemLeak --> MemFunc
    NetMon --> NetFunc
    SecMon --> NetFunc
    SecMon --> MapFunc
    BugFix --> SysFix
    Logging --> Log
    DefInjection --> NetFunc
    DefInjection --> MemFunc
```

Example use cases include:

1. **Memory leak detection**: Hook memory allocation functions to track allocations and detect leaks
2. **Network traffic monitoring**: Intercept socket operations to monitor network activity
3. **Security monitoring**: Track system calls to detect suspicious behavior
4. **Bug fixes**: Replace buggy functions in third-party libraries with fixed versions
5. **Log filtering**: Intercept logging functions to filter or redirect logs
6. **Defense against injection attacks**: Prevent malicious code from executing effectively

Sources: [README.md:135-177](), [README.zh-CN.md:135-177]()

## Example Hook Registration

Here's how to register hooks for memory allocation functions:

```c
// Hook all malloc/free calls in any .so file
xhook_register(".*\\.so$", "malloc",  my_malloc,  NULL);
xhook_register(".*\\.so$", "calloc",  my_calloc,  NULL);
xhook_register(".*\\.so$", "realloc", my_realloc, NULL);
xhook_register(".*\\.so$", "free",    my_free,    NULL);

// Apply the hooks
xhook_refresh(1);  // 1 for async mode
```

For more examples, see [Basic Usage](#5.1) and [Advanced Examples](#5.2).

Sources: [README.md:136-140](), [README.md:177]()

## Implementation Notes

### Segmentation Fault Protection

xHook includes an optional Segmentation Fault Protection (SFP) system to prevent crashes that might occur during the hooking process. This protection uses `sigaction()`, `SIGSEGV`, `siglongjmp()`, and `sigsetjmp()` to catch and handle segmentation faults that might occur when xHook is manipulating memory.

It's recommended to:
- Enable SFP in release builds to prevent crashes
- Disable SFP in debug builds to catch coding mistakes

Sources: [README.md:120-130](), [README.zh-CN.md:120-130]()

### Cache System

xHook maintains a global cache of loaded ELFs from `/proc/self/maps`. This cache is updated during `xhook_refresh()` calls and helps identify newly loaded libraries that need to be hooked. This approach minimizes the performance impact by only processing newly loaded libraries instead of rescanning all libraries on each refresh.

Sources: [README.md:98-99](), [README.zh-CN.md:98-99]()

## Next Steps

- For detailed information about the PLT hooking mechanism, see [PLT Hooking on Android](#2.1)
- For information about ELF file structure and manipulation, see [ELF File Structure and Manipulation](#2.2)
- For API documentation, see [Native API](#4.1) and [Java API](#4.2)
- For usage examples, see [Basic Usage](#5.1) and [Advanced Examples](#5.2)
- For build and integration information, see [Build and Integration](#6)

Sources: [README.md:31-49](), [README.zh-CN.md:31-49]()

---

# Page: Core Concepts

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

# Page: PLT Hooking on Android

# PLT Hooking on Android

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/android_plt_hook_overview.zh-CN.md](docs/overview/android_plt_hook_overview.zh-CN.md)
- [docs/overview/code/main/jni/main.c](docs/overview/code/main/jni/main.c)
- [docs/overview/res/elfheader.png](docs/overview/res/elfheader.png)
- [docs/overview/res/elfview.png](docs/overview/res/elfview.png)

</details>



This page explains how xHook's PLT (Procedure Linkage Table) hooking mechanism works on Android, including the underlying ELF file format structure, the relationship between PLT and GOT (Global Offset Table), and how function interception is implemented. For information about ELF file structure and manipulation, see [ELF File Structure and Manipulation](#2.2).

## ELF File Format and PLT/GOT Overview

Android applications and libraries are packaged in the ELF (Executable and Linkable Format) format. Understanding this structure is essential for implementing PLT hooking.

### Key Sections in an ELF File

| Section | Description |
|---------|-------------|
| `.dynstr` | Contains string constants, including function names |
| `.dynsym` | Contains symbol information (functions, types, etc.) |
| `.text` | Contains compiled code (machine instructions) |
| `.dynamic` | Contains information for dynamic linking |
| `.got` | Global Offset Table - stores addresses of external functions |
| `.plt` | Procedure Linkage Table - jump table for external calls |
| `.rel.plt` | Relocation information for external function calls |
| `.rel.dyn` | Other relocation information |

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:100-202](), [docs/overview/android_plt_hook_overview.zh-CN.md:192-201]()

### The Relationship Between PLT and GOT

PLT hooking is based on how dynamic linking works in ELF files. Here's how external function calls are normally executed:

```mermaid
flowchart LR
    subgraph "Function Call Process"
        direction LR
        AppCode["Application Code"]
        PLTEntry["PLT Entry (jump stub)"]
        GOTEntry["GOT Entry (function pointer)"]
        ExtFunc["External Function"]
        
        AppCode -->|"1. Call function()"| PLTEntry
        PLTEntry -->|"2. Jump via address in GOT"| GOTEntry
        GOTEntry -->|"3. Points to"| ExtFunc
    end
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:192-201](), [docs/overview/android_plt_hook_overview.zh-CN.md:372-394]()

When a program calls an external function:
1. The call goes to the function's PLT entry (a stub in the code)
2. The PLT entry jumps to an address stored in the corresponding GOT entry
3. The GOT entry contains the actual address of the function in its library

## How PLT Hooking Works

PLT hooking works by modifying the entries in the GOT to redirect function calls to replacement functions.

```mermaid
flowchart LR
    subgraph "Before Hooking"
        direction LR
        AppBefore["Application Code"]
        PLTBefore["PLT Entry"]
        GOTBefore["GOT Entry"]
        OrigFunc["Original Function"]
        
        AppBefore -->|"Call function()"| PLTBefore
        PLTBefore -->|"Jump via GOT"| GOTBefore
        GOTBefore -->|"Points to"| OrigFunc
    end
    
    subgraph "After Hooking"
        direction LR
        AppAfter["Application Code"]
        PLTAfter["PLT Entry"]
        GOTAfter["GOT Entry (modified)"]
        ReplacementFunc["Replacement Function"]
        OrigFuncAfter["Original Function"]
        
        AppAfter -->|"Call function()"| PLTAfter
        PLTAfter -->|"Jump via GOT"| GOTAfter
        GOTAfter -->|"Now points to"| ReplacementFunc
        ReplacementFunc -->|"Optional call to original"| OrigFuncAfter
    end
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:372-394](), [docs/overview/android_plt_hook_overview.zh-CN.md:472-475]()

## Implementation Steps for PLT Hooking

Implementing PLT hooking involves the following steps:

```mermaid
flowchart TD
    Start["Start Hook Process"]
    FindBase["Find Library Base Address"]
    VerifyELF["Verify ELF Header"]
    FindDynamic["Find .dynamic Section"]
    FindSymbol["Find Target Symbol"]
    FindGOT["Locate GOT Entry"]
    ChangeProtect["Change Memory Protection"]
    ModifyGOT["Replace Function Address"]
    RestoreProtect["Restore Memory Protection"]
    ClearCache["Clear Instruction Cache"]
    End["End Hook Process"]

    Start --> FindBase
    FindBase --> VerifyELF
    VerifyELF --> FindDynamic
    FindDynamic --> FindSymbol
    FindSymbol --> FindGOT
    FindGOT --> ChangeProtect
    ChangeProtect --> ModifyGOT
    ModifyGOT --> RestoreProtect
    RestoreProtect --> ClearCache
    ClearCache --> End
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:664-676]()

Let's examine each step in detail:

### 1. Finding the Library Base Address

The first step is to find where the target library is loaded in memory. This is done by parsing `/proc/self/maps`, which contains the memory layout of the process.

```c
// Find base address of libtest.so
if(NULL == (fp = fopen("/proc/self/maps", "r"))) return;
while(fgets(line, sizeof(line), fp))
{
    if(NULL != strstr(line, "libtest.so") &&
       sscanf(line, "%"PRIxPTR"-%*lx %*4s 00000000", &base_addr) == 1)
        break;
}
```

Sources: [docs/overview/main/jni/main.c:24-31]()

### 2. Calculating GOT Entry Address

Once we have the base address, we can calculate the absolute address of the GOT entry for our target function. In the simple example, this is hardcoded as an offset, but in a production implementation, you need to parse the ELF structure.

```c
// The absolute address
addr = base_addr + 0x3f90;
```

Sources: [docs/overview/main/jni/main.c:36]()

### 3. Changing Memory Protection

Before modifying the GOT entry, we need to make the memory page writable using `mprotect()`.

```c
// Add write permission
mprotect((void *)PAGE_START(addr), PAGE_SIZE, PROT_READ | PROT_WRITE);
```

Sources: [docs/overview/main/jni/main.c:39]()

### 4. Replacing the Function Address

Now we can replace the original function address with our hook function's address.

```c
// Replace the function address
*(void **)addr = my_malloc;
```

Sources: [docs/overview/main/jni/main.c:42]()

### 5. Clearing the Instruction Cache

After modifying memory, we need to clear the instruction cache to ensure the CPU fetches the updated instructions.

```c
// Clear instruction cache
__builtin___clear_cache((void *)PAGE_START(addr), (void *)PAGE_END(addr));
```

Sources: [docs/overview/main/jni/main.c:45]()

## Advanced Implementation in xHook

The basic example above demonstrates the concept, but xHook provides a robust implementation that handles:

1. Finding base addresses without hardcoded offsets
2. Proper ELF parsing to locate symbols and GOT entries
3. Error handling and segmentation fault protection
4. Multiple architecture support (ARM, ARM64, x86, etc.)
5. Regex-based library/function matching

The xHook implementation follows this general process:

```mermaid
flowchart TD
    Register["xh_core_register()")
    Refresh["xh_core_refresh()"]
    ParseMaps["Parse /proc/self/maps"]
    MatchLib["Match Target Libraries"]
    VerifyELF["Verify ELF Header"]
    ParseDynamic["Parse .dynamic Section"]
    LocateSymbols["Locate Symbols in .dynsym"]
    ProcessRel["Process .rel.plt Entries"]
    HookGOT["Hook GOT Entries"]
    
    Register --> Refresh
    Refresh --> ParseMaps
    ParseMaps --> MatchLib
    MatchLib --> VerifyELF
    VerifyELF --> ParseDynamic
    ParseDynamic --> LocateSymbols
    LocateSymbols --> ProcessRel
    ProcessRel --> HookGOT
```

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:664-676]()

## Handling Edge Cases and Considerations

### Segmentation Fault Protection

When hooking functions, segmentation faults may occur due to:
- Concurrent memory operations by other threads
- ROM-specific memory protection mechanisms
- Invalid memory addresses

xHook implements Segmentation Fault Protection (SFP) to handle these cases:

1. It sets flags before entering dangerous operations
2. Registers custom signal handlers for SIGSEGV
3. Uses `siglongjmp` to recover from segmentation faults
4. Provides an SFP on/off switch for debugging purposes

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:718-747]()

### Compiler Optimization Effects

Different compiler optimization levels can affect whether PLT hooking works:

| Optimization Level | Direct Calls | Function Pointer Calls | Local Function Pointer Calls |
|-------------------|--------------|------------------------|-----------------------------|
| -O0 (None)        | Can hook     | Can hook               | May not hook if assigned early |
| -O2 (Default)     | Can hook     | Can hook               | Can hook (optimized to direct calls) |

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:702-714]()

### Base Address Calculation

For precise base address calculation:
1. Find the offset 0 entry in `/proc/self/maps` for the target library
2. Find the first `PT_LOAD` segment with offset 0 in the ELF's Program Header Table
3. Calculate base address = maps_start_addr - segment_p_vaddr

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:685-699]()

## Limitations of PLT Hooking

PLT hooking cannot intercept:
- Internal function calls within the same library
- Functions that are inlined by the compiler
- Static functions not exposed through the PLT
- Calls that bypass the PLT through direct addressing

For these cases, inline hooking might be required. See [Core Implementation](#3.1) for more details.

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:752-769]()

## Use Cases for PLT Hooking

PLT hooking is most commonly used for:

1. Debugging and diagnostics (e.g., tracking memory allocations)
2. Monitoring API calls (network, file operations, etc.)
3. Performance profiling
4. Working around bugs in system libraries
5. Security monitoring and enforcement

The technique is particularly useful because it doesn't require modifying the original library source code or recompilation.

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:81-96]()

## Summary

PLT hooking provides a powerful mechanism to intercept function calls on Android by modifying the Global Offset Table. It leverages the ELF file format structure and dynamic linking process to redirect calls to replacement functions. While there are limitations to what can be hooked, PLT hooking is an effective technique for many debugging, monitoring, and patching scenarios.

---

# Page: ELF File Structure and Manipulation

# ELF File Structure and Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/res/elfheader.png](docs/overview/res/elfheader.png)
- [docs/overview/res/elfview.png](docs/overview/res/elfview.png)
- [libxhook/jni/xh_elf.c](libxhook/jni/xh_elf.c)
- [libxhook/jni/xh_elf.h](libxhook/jni/xh_elf.h)

</details>



## Purpose and Scope

This document explains how xHook parses and manipulates ELF (Executable and Linkable Format) files to implement function hooking on Android. It covers the structure of ELF files, symbol resolution, and the techniques used to intercept function calls through relocation table manipulation. For information about the broader concept of PLT hooking, see [PLT Hooking on Android](#2.1).

## ELF Format Overview

ELF (Executable and Linkable Format) is the standard binary format used for executables, shared libraries, and object files on Linux-based systems, including Android. xHook needs to understand and manipulate this format to perform function hooking.

```mermaid
flowchart TD
    subgraph "ELF File Structure"
        ELFHeader["ELF Header"]
        ProgramHeaders["Program Headers"]
        Sections["Sections"]
        
        subgraph "Dynamic Linking"
            DynamicSection[".dynamic Section"]
            SymbolTable[".dynsym Section"]
            StringTable[".dynstr Section"]
            RelPlt[".rel.plt/.rela.plt Section"]
            RelDyn[".rel.dyn/.rela.dyn Section"]
            HashTables["Hash Tables (ELF/GNU)"]
            GOT["Global Offset Table"]
            PLT["Procedure Linkage Table"]
        end
    end
    
    ELFHeader --> ProgramHeaders
    ELFHeader --> Sections
    Sections --> DynamicSection
    DynamicSection --> SymbolTable
    DynamicSection --> StringTable
    DynamicSection --> RelPlt
    DynamicSection --> RelDyn
    DynamicSection --> HashTables
    RelPlt --> PLT
    PLT --> GOT
    RelDyn --> GOT
```

Sources: [libxhook/jni/xh_elf.h:35-74](), [libxhook/jni/xh_elf.c:259-299]()

### Key ELF Components in xHook

xHook represents an ELF file using the `xh_elf_t` structure, which contains pointers to all the relevant sections needed for hooking:

| Component | Description | Field in `xh_elf_t` |
|-----------|-------------|---------------------|
| ELF Header | Contains file identification and layout information | `ehdr` |
| Program Headers | Describes memory segments | `phdr` |
| Dynamic Section | Contains dynamic linking information | `dyn` |
| Symbol Table | Maps symbol names to addresses | `symtab` |
| String Table | Contains symbol names | `strtab` |
| Relocation Tables | Lists symbols that need to be resolved | `relplt`, `reldyn`, `relandroid` |
| Hash Tables | Used to look up symbols by name | `bucket`, `chain` (ELF hash) or `bloom`, etc. (GNU hash) |

Sources: [libxhook/jni/xh_elf.h:35-74]()

## ELF Parsing and Initialization

When xHook needs to hook a function in a loaded library, it first initializes an `xh_elf_t` structure by parsing the ELF file's memory layout.

```mermaid
sequenceDiagram
    participant XHook as "xHook Core"
    participant ELFParser as "ELF Parser (xh_elf_init)"
    participant ELFFile as "Loaded ELF Library"
    
    XHook->>ELFParser: "Initialize with base address"
    ELFParser->>ELFFile: "Validate ELF header"
    ELFFile-->>ELFParser: "Header information"
    ELFParser->>ELFFile: "Find load segments"
    ELFFile-->>ELFParser: "Segment information"
    ELFParser->>ELFFile: "Calculate bias address"
    ELFParser->>ELFFile: "Find dynamic segment"
    ELFFile-->>ELFParser: "Dynamic section location"
    ELFParser->>ELFFile: "Parse dynamic entries"
    ELFFile-->>ELFParser: "Symbol tables, relocation tables, hash tables"
    ELFParser-->>XHook: "Fully initialized xh_elf_t structure"
```

Sources: [libxhook/jni/xh_elf.c:760-926]()

### Initialization Process

1. Verify the ELF header using `xh_elf_check_elfheader()`
2. Find the first load segment to calculate the load bias
3. Locate the dynamic segment
4. Parse dynamic entries to find:
   - Symbol table (`.dynsym`)
   - String table (`.dynstr`)
   - Relocation tables (`.rel.plt`, `.rel.dyn`, `.rel.android`)
   - Hash tables (ELF hash or GNU hash)

Sources: [libxhook/jni/xh_elf.c:760-926](), [libxhook/jni/xh_elf.c:259-299]()

## Symbol Resolution

Before xHook can hook a function, it needs to find it in the library's symbol table. xHook supports two types of hash tables for symbol lookup:

1. **ELF Hash** - Traditional ELF symbol lookup mechanism
2. **GNU Hash** - Faster hash table format used in newer binaries

```mermaid
flowchart TD
    Start["Find symbol by name"]
    CheckHash["Check hash type"]
    
    subgraph "ELF Hash"
        ELFHashFunc["Calculate ELF hash"]
        FindBucket["Find bucket in hash table"]
        TraverseChain["Traverse chain"]
        CompareSymbol["Compare symbol names"]
    end
    
    subgraph "GNU Hash"
        GNUHashFunc["Calculate GNU hash"]
        CheckBloom["Check Bloom filter"]
        HashMatch["Match hash?"]
        DefSymbol["Check defined symbols"]
        UndefSymbol["Check undefined symbols"]
    end
    
    Result["Return symbol index"]
    
    Start --> CheckHash
    CheckHash -->|"GNU Hash"| GNUHashFunc
    CheckHash -->|"ELF Hash"| ELFHashFunc
    
    ELFHashFunc --> FindBucket
    FindBucket --> TraverseChain
    TraverseChain --> CompareSymbol
    CompareSymbol -->|"Found"| Result
    CompareSymbol -->|"Not Found"| TraverseChain
    
    GNUHashFunc --> CheckBloom
    CheckBloom -->|"Might exist"| HashMatch
    CheckBloom -->|"Definitely not exist"| UndefSymbol
    HashMatch -->|"Match"| DefSymbol
    HashMatch -->|"No Match"| UndefSymbol
    DefSymbol -->|"Found"| Result
    UndefSymbol -->|"Found"| Result
```

Sources: [libxhook/jni/xh_elf.c:302-446]()

### Symbol Lookup Process

1. Calculate a hash of the symbol name
2. Use the hash to find potential matches in the hash table
3. Compare the actual symbol names to find an exact match
4. Return the symbol index in the symbol table

The GNU hash method adds a Bloom filter check to quickly eliminate symbols that definitely don't exist before performing a more expensive lookup.

Sources: [libxhook/jni/xh_elf.c:356-446]()

## Relocation Processing

Relocation entries tell the dynamic linker where to patch the binary with actual addresses of symbols. xHook leverages these entries to find and replace function pointers.

xHook supports three types of relocation sections:
- `.rel.plt`/`.rela.plt` - Used for PLT function calls
- `.rel.dyn`/`.rela.dyn` - Used for global variables and direct function references
- `.rel.android`/`.rela.android` - Android-specific compressed relocation format

```mermaid
flowchart TD
    HookFunction["xh_elf_hook()"]
    FindSymbol["Find symbol index by name"]
    
    subgraph "Process Relocations"
        ProcessPLT["Process .rel.plt/.rela.plt"]
        ProcessDyn["Process .rel.dyn/.rela.dyn"]
        ProcessAndroid["Process .rel.android/.rela.android"]
        
        FindRelocEntry["Find relocation entry for symbol"]
        GetRelOffset["Get r_offset (GOT entry)"]
        ReplaceFunction["Replace function pointer in GOT"]
    end
    
    HookFunction --> FindSymbol
    FindSymbol --> ProcessPLT
    ProcessPLT --> FindRelocEntry
    FindRelocEntry --> GetRelOffset
    GetRelOffset --> ReplaceFunction
    
    ProcessPLT --> ProcessDyn
    ProcessDyn --> FindRelocEntry
    
    ProcessDyn --> ProcessAndroid
    ProcessAndroid --> FindRelocEntry
```

Sources: [libxhook/jni/xh_elf.c:928-1046]()

### Relocation Types

xHook handles two main types of relocations:

| Relocation Type | Description | Usage in xHook |
|-----------------|-------------|----------------|
| `JUMP_SLOT` | Used in PLT for function calls | Primary target for hooking functions |
| `GLOB_DAT`/`ABS` | Used in dynamic section for global data | Used for direct function references |

Both are handled differently depending on the architecture (ARM, AArch64, x86, x86_64).

Sources: [libxhook/jni/xh_elf.c:46-62](), [libxhook/jni/xh_elf.c:964-965]()

### Android-Specific Relocations

Android uses a compressed relocation format for efficiency. xHook includes specialized iterators to parse both standard and Android-specific relocation formats:

- `xh_elf_plain_reloc_iterator_t` - For standard relocations
- `xh_elf_packed_reloc_iterator_t` - For Android compressed relocations

Sources: [libxhook/jni/xh_elf.c:72-256]()

## Memory Manipulation for Function Hooking

Once xHook finds the GOT entry for a function, it needs to modify memory to replace the original function with the hook.

```mermaid
sequenceDiagram
    participant Hook as "xh_elf_hook()"
    participant Finder as "xh_elf_find_and_replace_func()"
    participant Replacer as "xh_elf_replace_function()"
    participant Memory as "Memory Protection"
    participant GOT as "GOT Entry"
    
    Hook->>Finder: "Find relocation for symbol"
    Finder->>Replacer: "Replace function at address"
    Replacer->>Memory: "Get memory protection"
    Memory-->>Replacer: "Current protection flags"
    Replacer->>Memory: "Set writable protection"
    Replacer->>GOT: "Write new function address"
    Replacer->>Memory: "Restore original protection"
    Replacer->>Memory: "Flush instruction cache"
    Replacer-->>Finder: "Replacement complete"
    Finder-->>Hook: "Function hooked"
```

Sources: [libxhook/jni/xh_elf.c:448-497]()

### Function Replacement Steps

1. Check if the memory is already writable
2. If not, change the memory protection to writable
3. Save the original function pointer (for later use by the hook)
4. Replace the pointer with the new hook function
5. Restore the original memory protection
6. Flush the instruction cache to ensure the CPU sees the changes

Sources: [libxhook/jni/xh_elf.c:448-497]()

## Architecture Support

xHook supports multiple CPU architectures by defining architecture-specific relocation types:

| Architecture | Relocation Types |
|--------------|------------------|
| ARM (32-bit) | `R_ARM_JUMP_SLOT`, `R_ARM_GLOB_DAT`, `R_ARM_ABS32` |
| AArch64 (ARM 64-bit) | `R_AARCH64_JUMP_SLOT`, `R_AARCH64_GLOB_DAT`, `R_AARCH64_ABS64` |
| x86 (32-bit) | `R_386_JMP_SLOT`, `R_386_GLOB_DAT`, `R_386_32` |
| x86_64 (64-bit) | `R_X86_64_JUMP_SLOT`, `R_X86_64_GLOB_DAT`, `R_X86_64_64` |

Sources: [libxhook/jni/xh_elf.c:46-62]()

## Core API Functions

The ELF manipulation module exposes three main functions:

| Function | Description | Usage |
|----------|-------------|-------|
| `xh_elf_init()` | Initializes an ELF parser instance | Called when xHook starts analyzing a library |
| `xh_elf_check_elfheader()` | Validates an ELF header | Used to verify a memory region is a valid ELF |
| `xh_elf_hook()` | Performs the actual function hooking | Main function for replacing a symbol |

Sources: [libxhook/jni/xh_elf.h:76-79]()

## Integration with xHook Core

The ELF module is a fundamental component of xHook's architecture, providing the core functionality needed to implement PLT hooking.

```mermaid
flowchart TD
    subgraph "xHook System"
        CoreModule["xh_core.c"]
        CoreRegister["xh_core_register()"]
        CoreRefresh["xh_core_refresh()"]
        
        subgraph "ELF Manipulation"
            ELFModule["xh_elf.c"]
            ELFInit["xh_elf_init()"]
            ELFHook["xh_elf_hook()"]
        end
        
        subgraph "Memory Utilities"
            UtilModule["xh_util.c"]
            MemProtect["Memory Protection Functions"]
            CacheFlush["Instruction Cache Flush"]
        end
    end
    
    CoreRegister --> CoreRefresh
    CoreRefresh --> ELFInit
    CoreRefresh --> ELFHook
    ELFHook --> MemProtect
    ELFHook --> CacheFlush
```

Sources: [libxhook/jni/xh_elf.c:984-1046](), [libxhook/jni/xh_elf.c:448-497]()

## Conclusion

The ELF File Structure and Manipulation component forms the backbone of xHook's hooking capability. By understanding and manipulating the ELF format, xHook can:

1. Parse and validate ELF files
2. Locate symbols by name using hash tables
3. Find the appropriate relocation entries
4. Modify the Global Offset Table (GOT) to redirect function calls
5. Support multiple architectures and Android-specific optimizations

This component works closely with memory protection utilities to ensure safe modification of memory during the hooking process.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libxhook/jni/xh_core.c](libxhook/jni/xh_core.c)
- [libxhook/jni/xh_core.h](libxhook/jni/xh_core.h)

</details>



## Purpose and Scope

This document describes the overall architecture of the xHook system, explaining how its components interact to implement PLT (Procedure Linkage Table) hooking in Android native libraries. It covers the internal structure, data flow, component relationships, and core operational mechanisms of xHook.

For information about the fundamental technical concepts behind the hooking process, see [Core Concepts](#2). For detailed implementation of specific components, refer to [Core Implementation](#3.1).

## High-Level Architecture Overview

xHook follows a layered architecture that allows for flexible hooking of native functions in Android applications.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Android Application"]
        Biz["Business Logic"]
    end
    
    subgraph "Java Interface Layer"
        JNI["Native Handler JNI Bridge"]
    end
    
    subgraph "Native Implementation Layer"
        XHookCore["xh_core"]
        subgraph "Core Components"
            ELF["xh_elf<br>(ELF Parser)"]
            Util["xh_util<br>(Memory Utilities)"]
            Log["xh_log<br>(Logging System)"]
            SFP["SIGSEGV Protection"]
        end
    end
    
    subgraph "Target Libraries"
        SysLibs["System Libraries"]
        AppLibs["Application Libraries"]
    end
    
    App --> JNI
    Biz --> JNI
    JNI --> XHookCore
    XHookCore --> ELF
    XHookCore --> Util
    XHookCore --> Log
    XHookCore --> SFP
    ELF -.-> SysLibs
    ELF -.-> AppLibs
```

Sources: [README.md:15-19](), [libxhook/jni/xh_core.c:21-48]()

## Component Structure

The xHook system is composed of several key components that work together to implement PLT hooking:

```mermaid
classDiagram
    class XHookCore {
        +register(pathname_regex, symbol, new_func, old_func)
        +ignore(pathname_regex, symbol)
        +refresh(async)
        +clear()
        +enable_debug(flag)
        +enable_sigsegv_protection(flag)
    }
    
    class ELFParser {
        +init(base_addr, pathname)
        +check_elfheader(base_addr)
        +hook(symbol, new_func, old_func)
    }
    
    class MemoryUtil {
        +get_mem_protect()
        +set_addr_protect()
        +flush_instruction_cache()
    }
    
    class SignalHandler {
        +add_sigsegv_handler()
        +del_sigsegv_handler()
    }
    
    class HookDataStorage {
        +hook_info_queue
        +ignore_info_queue
        +map_info_tree
    }
    
    class RefreshManager {
        +refresh_thread_func()
        +refresh_impl()
    }
    
    XHookCore --> ELFParser: uses
    XHookCore --> MemoryUtil: uses
    XHookCore --> SignalHandler: uses
    XHookCore --> HookDataStorage: manages
    XHookCore --> RefreshManager: controls
```

Sources: [libxhook/jni/xh_core.h:31-42](), [libxhook/jni/xh_core.c:42-136]()

## Data Structures

xHook maintains three main data structures to track hook information, ignored hooks, and mapped libraries:

### Hook Information Queue

Stores information about functions to be hooked, including regular expressions for matching library pathnames, symbol names, and pointers to replacement functions.

```mermaid
graph LR
    subgraph "xh_core_hook_info_queue"
        HI1["Hook Info 1"]
        HI2["Hook Info 2"]
        HI3["Hook Info 3"]
        HI1 -->|"link"| HI2
        HI2 -->|"link"| HI3
    end
    
    subgraph "Hook Info Structure"
        PathnameRegex["pathname_regex"]
        Symbol["symbol"]
        NewFunc["new_func"]
        OldFunc["old_func"]
    end
    
    HI2 -.- PathnameRegex
    HI2 -.- Symbol
    HI2 -.- NewFunc
    HI2 -.- OldFunc
```

Sources: [libxhook/jni/xh_core.c:45-56]()

### Ignore Information Queue

Tracks which hooks should be ignored, based on library pathname patterns and optionally specific symbols.

```mermaid
graph LR
    subgraph "xh_core_ignore_info_queue"
        II1["Ignore Info 1"]
        II2["Ignore Info 2"]
        II1 -->|"link"| II2
    end
    
    subgraph "Ignore Info Structure"
        PathnameRegex["pathname_regex"]
        Symbol["symbol (NULL = ignore all)"]
    end
    
    II1 -.- PathnameRegex
    II1 -.- Symbol
```

Sources: [libxhook/jni/xh_core.c:58-68]()

### Map Information Tree

Maintains a Red-Black tree of mapped libraries, allowing efficient lookup by pathname.

```mermaid
graph TD
    subgraph "xh_core_map_info_tree"
        Root["Root Node"]
        Left["Left Child"]
        Right["Right Child"]
        Root --> Left
        Root --> Right
    end
    
    subgraph "Map Info Structure"
        Pathname["pathname"]
        BaseAddr["base_addr"]
        ELF["elf (parsed ELF data)"]
    end
    
    Root -.- Pathname
    Root -.- BaseAddr
    Root -.- ELF
```

Sources: [libxhook/jni/xh_core.c:70-83]()

## Operational Flow

The main operational flow of xHook consists of registration, initialization, and refreshing phases:

```mermaid
sequenceDiagram
    participant App as Application
    participant XH as xHook API
    participant Core as xh_core
    participant ELF as xh_elf
    participant SigHandler as Signal Handler
    participant Thread as Refresh Thread
    
    App->>XH: register(lib, symbol, new_func, old_func)
    XH->>Core: xh_core_register()
    Core-->>Core: Store hook info
    
    App->>XH: refresh(async)
    XH->>Core: xh_core_refresh(async)
    Core->>Core: xh_core_init_once()
    Core->>SigHandler: xh_core_add_sigsegv_handler()
    
    alt async=true
        Core->>Thread: Trigger async refresh
        Thread->>Core: xh_core_refresh_impl()
    else async=false
        Core->>Core: xh_core_refresh_impl()
    end
    
    Core->>Core: Parse /proc/self/maps
    Core->>Core: Filter libraries to hook
    
    loop For each library to hook
        Core->>ELF: xh_elf_init()
        Core->>ELF: xh_elf_hook()
        ELF-->>Core: Return hook result
    end
```

Sources: [libxhook/jni/xh_core.c:137-601]()

## Hook Registration and Processing

The registration and processing flow shows how hooks are registered and later applied:

```mermaid
flowchart TD
    Register["xh_core_register()"]
    Ignore["xh_core_ignore()"]
    Refresh["xh_core_refresh()"]
    Init["xh_core_init_once()"]
    Maps["Read /proc/self/maps"]
    Filter["Filter libraries by regex"]
    Hook["xh_core_hook()"]
    
    Register -->|"Store hook info"| HookQueue["Hook Info Queue"]
    Ignore -->|"Store ignore info"| IgnoreQueue["Ignore Info Queue"]
    Refresh --> Init
    Init --> Maps
    Maps --> Filter
    Filter --> Hook
    HookQueue -.->|"Check against"| Filter
    IgnoreQueue -.->|"Check against"| Filter
    Hook -->|"For each matching library"| ELFHook["xh_elf_hook()"]
```

Sources: [libxhook/jni/xh_core.c:137-176](), [libxhook/jni/xh_core.c:178-221](), [libxhook/jni/xh_core.c:574-601]()

## Memory Protection Mechanism

xHook implements a segmentation fault protection mechanism to prevent application crashes during hooking:

```mermaid
graph TD
    subgraph "Signal Protection Layer"
        SigAction["sigaction(SIGSEGV)"]
        SigJump["sigsetjmp()"]
        SigLongJump["siglongjmp()"]
    end
    
    subgraph "Core Operations"
        CheckELF["xh_core_check_elf_header()"]
        HookImpl["xh_core_hook_impl()"]
    end
    
    Enable["xh_core_enable_sigsegv_protection()"]
    
    Enable -->|"toggle"| SigAction
    SigAction -->|"protect"| CheckELF
    SigAction -->|"protect"| HookImpl
    SigJump -->|"save context"| CheckELF
    SigJump -->|"save context"| HookImpl
    CheckELF -->|"on fault"| SigLongJump
    HookImpl -->|"on fault"| SigLongJump
```

Sources: [libxhook/jni/xh_core.c:85-119](), [libxhook/jni/xh_core.c:223-302](), [README.md:120-130]()

## Asynchronous Refresh Mechanism

xHook can perform asynchronous refreshing using a dedicated thread:

```mermaid
graph TD
    Init["xh_core_init_async_once()"]
    Thread["xh_core_refresh_thread_func()"]
    Wait["pthread_cond_wait()"]
    Signal["pthread_cond_signal()"]
    Refresh["xh_core_refresh_impl()"]
    
    Init -->|"create thread"| Thread
    Thread -->|"wait for task"| Wait
    Refresh["Async Refresh Request"] -->|"trigger"| Signal
    Signal -->|"wake up"| Wait
    Wait -->|"continue"| Refresh
    Refresh -->|"complete"| Thread
```

Sources: [libxhook/jni/xh_core.c:485-514](), [libxhook/jni/xh_core.c:549-572]()

## Map Refresh Process

The map refresh process scans the system memory map and updates hooks for new libraries:

```mermaid
flowchart TD
    Start["xh_core_refresh_impl()"]
    OpenMaps["Open /proc/self/maps"]
    ParseLine["Parse map line"]
    CheckPerm["Check permissions"]
    CheckMatch["Check if needs hooking"]
    CheckELF["Check ELF header"]
    FindExisting["Check existing map info"]
    
    Start --> OpenMaps
    OpenMaps --> ParseLine
    ParseLine --> CheckPerm
    CheckPerm -->|"Executable"| CheckMatch
    CheckMatch -->|"Match found"| CheckELF
    CheckELF -->|"Valid ELF"| FindExisting
    
    subgraph "For each matched library"
        FindExisting -->|"Existing"| UpdateBase["Update base address if changed"]
        FindExisting -->|"New"| CreateNew["Create new map info"]
        UpdateBase --> DoHook["xh_core_hook()"]
        CreateNew --> DoHook
    end
    
    DoHook --> ParseLine
```

Sources: [libxhook/jni/xh_core.c:304-478]()

## PLT Hooking Mechanism

The core PLT hooking mechanism in xHook:

```mermaid
flowchart LR
    subgraph "Before Hooking"
        AppBefore["Application Code"]
        PLTBefore["PLT Entry"]
        GOTBefore["GOT Entry"]
        OrigFunc["Original Function"]
        
        AppBefore -->|"Call function()"| PLTBefore
        PLTBefore -->|"Jump to address in GOT"| GOTBefore
        GOTBefore -->|"Points to"| OrigFunc
    end
    
    subgraph "After Hooking"
        AppAfter["Application Code"]
        PLTAfter["PLT Entry"]
        GOTAfter["GOT Entry"]
        ReplacementFunc["Replacement Function"]
        OrigFuncAfter["Original Function"]
        
        AppAfter -->|"Call function()"| PLTAfter
        PLTAfter -->|"Jump to address in GOT"| GOTAfter
        GOTAfter -->|"Points to"| ReplacementFunc
        ReplacementFunc -->|"Optional call to original"| OrigFuncAfter
    end
    
    Hook["xh_elf_hook()"]
    Hook -->|"Modifies"| GOTAfter
```

Sources: [README.md:57-69](), [libxhook/jni/xh_core.c:248-281]()

## External API

xHook exposes a minimal but powerful API for applications:

| Function | Description | Parameters |
|----------|-------------|------------|
| `xhook_register` | Register a hook for a function | pathname_regex_str, symbol, new_func, old_func |
| `xhook_ignore` | Ignore hooks for specific libraries/symbols | pathname_regex_str, symbol |
| `xhook_refresh` | Refresh and apply hooks | async flag |
| `xhook_clear` | Clear all hooks and cached information | None |
| `xhook_enable_debug` | Toggle debug logging | flag |
| `xhook_enable_sigsegv_protection` | Toggle segmentation fault protection | flag |

Sources: [README.md:52-130](), [libxhook/jni/xh_core.h:31-42]()

## Synchronization Mechanisms

xHook uses several synchronization primitives to ensure thread safety:

```mermaid
graph TD
    subgraph "Mutex Locks"
        CoreMutex["xh_core_mutex"]
        RefreshMutex["xh_core_refresh_mutex"]
    end
    
    subgraph "Condition Variable"
        CoreCond["xh_core_cond"]
    end
    
    Register["Registration Functions"]
    Refresh["Refresh Functions"]
    Thread["Refresh Thread"]
    
    Register --> CoreMutex
    Refresh --> CoreMutex
    Refresh --> RefreshMutex
    Thread --> CoreMutex
    Thread --> RefreshMutex
    Thread --> CoreCond
```

Sources: [libxhook/jni/xh_core.c:125-135](), [libxhook/jni/xh_core.c:485-514]()

---

# Page: Core Implementation

# Core Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libxhook/jni/xh_core.c](libxhook/jni/xh_core.c)
- [libxhook/jni/xh_core.h](libxhook/jni/xh_core.h)
- [libxhook/jni/xhook.c](libxhook/jni/xhook.c)

</details>



This page documents the core implementation of xHook, detailing the internal mechanisms that enable PLT (Procedure Linkage Table) hooking in Android native libraries. For information about how to use xHook in your applications, see [Basic Usage](#5.1).

## Core Architecture Overview

The core implementation of xHook is responsible for handling hook registration, library detection, and function redirection. It provides a robust system for intercepting function calls to shared libraries and redirecting them to user-defined replacements.

```mermaid
flowchart TD
    subgraph "Public API"
        xhook["xhook.c API"]
    end
    
    subgraph "Core Implementation"
        xh_core["xh_core.c"]
        hook_info["Hook Registry"]
        ignore_info["Ignore Registry"]
        map_info["Memory Map Registry"]
        sigsegv["SIGSEGV Protection"]
        refresh["Refresh Mechanism"]
    end
    
    subgraph "ELF Operations"
        xh_elf["ELF Parser & Hooker"]
    end
    
    subgraph "System Utilities"
        xh_util["Memory Utilities"]
        xh_log["Logging System"]
    end
    
    xhook --> xh_core
    xh_core --> hook_info
    xh_core --> ignore_info
    xh_core --> map_info
    xh_core --> sigsegv
    xh_core --> refresh
    xh_core --> xh_elf
    xh_core --> xh_util
    xh_core --> xh_log
    xh_elf --> xh_util
    xh_elf --> xh_log
```

Sources: [libxhook/jni/xh_core.c:1-43](), [libxhook/jni/xh_core.h:1-48](), [libxhook/jni/xhook.c:1-56]()

## Core Data Structures

xHook's core implementation uses several key data structures to manage hooks, libraries to ignore, and memory mappings.

```mermaid
classDiagram
    class xh_core_hook_info {
        regex_t pathname_regex
        char* symbol
        void* new_func
        void** old_func
    }
    
    class xh_core_ignore_info {
        regex_t pathname_regex
        char* symbol
    }
    
    class xh_core_map_info {
        char* pathname
        uintptr_t base_addr
        xh_elf_t elf
    }
    
    xh_core_hook_info --o xh_core_hook_info_queue : TAILQ_ENTRY
    xh_core_ignore_info --o xh_core_ignore_info_queue : TAILQ_ENTRY
    xh_core_map_info --o xh_core_map_info_tree : RB_ENTRY
```

Sources: [libxhook/jni/xh_core.c:44-83]()

### Hook Registry

The hook registry maintains a queue of registered hooks, with each entry containing:
- A compiled regex pattern for matching library pathnames
- The symbol name to hook
- Pointers to the replacement function and original function

### Ignore Registry

The ignore registry maintains a queue of functions to ignore during hooking:
- A compiled regex pattern for matching library pathnames
- An optional symbol name (NULL means ignore all symbols in the matched library)

### Memory Map Registry

The memory map registry uses a red-black tree to store information about mapped libraries:
- The library pathname
- The base address in memory
- ELF structure information for hooking

Sources: [libxhook/jni/xh_core.c:122-125]()

## SIGSEGV Protection

xHook includes a protection mechanism to handle SIGSEGV signals that might occur during ELF parsing or hooking operations, particularly when dealing with malformed ELF files or memory access issues.

```mermaid
flowchart LR
    Operation["Operation (ELF Check/Hook)"]
    
    subgraph "SIGSEGV Protection"
        Handler["Signal Handler"]
        SigJmp["siglongjmp"]
    end
    
    Operation -->|"May cause SIGSEGV"| Handler
    Handler -->|"Recovers from crash"| SigJmp
    SigJmp --> Operation
```

Sources: [libxhook/jni/xh_core.c:86-119](), [libxhook/jni/xh_core.c:223-246](), [libxhook/jni/xh_core.c:284-302]()

## Hook Registration Process

The hook registration process involves:
1. Validating input parameters
2. Compiling a regex pattern for matching library pathnames
3. Allocating memory for hook information
4. Adding the hook info to the hook registry

```mermaid
sequenceDiagram
    participant API as "xhook API"
    participant Core as "xh_core"
    participant Registry as "Hook Registry"
    
    API->>Core: xh_core_register(pathname_regex, symbol, new_func, old_func)
    Core->>Core: Validate input parameters
    Core->>Core: Compile regex pattern
    Core->>Core: Allocate hook info
    Core->>Registry: Add hook info to queue
    Core->>API: Return result
```

Sources: [libxhook/jni/xh_core.c:137-176]()

## Refresh Mechanism

The refresh mechanism scans the process's memory mappings to find target libraries and applies hooks to the specified functions. It can operate synchronously or asynchronously.

```mermaid
flowchart TD
    Start["xh_core_refresh()"]
    Init["Initialize core"]
    CheckAsync["Async mode?"]
    AsyncRefresh["Signal refresh thread"]
    SyncRefresh["Call refresh_impl directly"]
    
    Start --> Init
    Init --> CheckAsync
    CheckAsync -->|"Yes"| AsyncRefresh
    CheckAsync -->|"No"| SyncRefresh
    
    subgraph "refresh_impl"
        ReadMaps["Read /proc/self/maps"]
        ProcessMap["Process each mapped library"]
        CheckHook["Check if library needs hooking"]
        PerformHook["Apply hook to function"]
        UpdateRegistry["Update map info registry"]
    end
    
    SyncRefresh --> ReadMaps
    AsyncRefresh -.-> ReadMaps
    ReadMaps --> ProcessMap
    ProcessMap --> CheckHook
    CheckHook -->|"Match found"| PerformHook
    CheckHook -->|"No match"| ProcessMap
    PerformHook --> UpdateRegistry
    UpdateRegistry --> ProcessMap
```

Sources: [libxhook/jni/xh_core.c:304-483](), [libxhook/jni/xh_core.c:574-601]()

### Asynchronous Refresh

xHook provides an asynchronous refresh mechanism using a dedicated thread that:
1. Waits for a refresh signal
2. Performs the refresh operation
3. Returns to the waiting state

This allows applications to continue execution while hooks are being applied.

Sources: [libxhook/jni/xh_core.c:485-514](), [libxhook/jni/xh_core.c:549-572]()

## Hooking Process

When a library is identified for hooking, the following steps occur:
1. ELF header validation
2. ELF parsing to locate symbol tables
3. Matching registered symbols with library exports
4. Modifying the GOT entries to redirect function calls

```mermaid
sequenceDiagram
    participant Core as "xh_core"
    participant ELF as "xh_elf"
    participant Memory as "xh_util"
    
    Core->>Core: Find library in memory map
    Core->>Core: Check ELF header
    Core->>ELF: Initialize ELF parser
    
    loop For each registered hook
        Core->>Core: Check if symbol should be hooked
        Core->>Core: Check if symbol should be ignored
        Core->>ELF: Hook symbol
        ELF->>ELF: Find symbol in ELF
        ELF->>Memory: Make GOT entry writable
        ELF->>Memory: Modify GOT entry
        ELF->>Memory: Restore memory protection
        ELF->>Memory: Flush instruction cache
    end
```

Sources: [libxhook/jni/xh_core.c:248-281]()

## Optimization Techniques

The core implementation employs several optimization techniques:

### Memory Map Caching

xHook maintains a cache of mapped libraries to avoid redundant processing:
- New libraries are processed when they appear in the memory map
- Base address changes trigger re-hooking
- Removed libraries are cleaned up from the cache

Sources: [libxhook/jni/xh_core.c:407-472]()

### Symbol Pattern Matching

The implementation uses regular expressions for flexible library pathname matching:
- Can match libraries by exact name
- Can match libraries by pattern (e.g., all libraries with a common prefix)
- Can match specific system libraries

Sources: [libxhook/jni/xh_core.c:377-402]()

## Thread Safety

xHook ensures thread safety through several mutex locks:

| Mutex | Purpose |
|-------|---------|
| xh_core_mutex | Protects hook/ignore registries and initialization |
| xh_core_refresh_mutex | Protects the refresh operation |

These locks prevent race conditions when registering hooks or refreshing the memory map.

Sources: [libxhook/jni/xh_core.c:125-131](), [libxhook/jni/xh_core.c:494-510]()

## Integration with Public API

The core implementation is accessed through a simplified public API defined in `xhook.c`, which provides straightforward wrappers for the core functions:

| Public API | Core Implementation |
|------------|---------------------|
| xhook_register | xh_core_register |
| xhook_ignore | xh_core_ignore |
| xhook_refresh | xh_core_refresh |
| xhook_clear | xh_core_clear |
| xhook_enable_debug | xh_core_enable_debug |
| xhook_enable_sigsegv_protection | xh_core_enable_sigsegv_protection |

Sources: [libxhook/jni/xhook.c:27-56]()

## Memory and Resource Management

The implementation includes careful memory management to prevent leaks:
- All allocated resources (regex patterns, strings, structs) are properly freed
- The clear function ensures complete cleanup of all resources
- Memory for original function pointers is handled carefully to ensure proper function chaining

Sources: [libxhook/jni/xh_core.c:603-666]()

## Error Handling

xHook includes robust error handling:

| Error Condition | Handling |
|-----------------|----------|
| Invalid inputs | Return XH_ERRNO_INVAL |
| Memory allocation failures | Return XH_ERRNO_NOMEM |
| SIGSEGV during operations | Recover via siglongjmp |
| Thread creation failures | Fallback to synchronous mode |

Sources: [libxhook/jni/xh_core.c:91-119](), [libxhook/jni/xh_core.c:143-165]()

---

# Page: Memory Management and Protection

# Memory Management and Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libtest/jni/test.c](libtest/jni/test.c)
- [libxhook/jni/Android.mk](libxhook/jni/Android.mk)
- [libxhook/jni/xh_errno.h](libxhook/jni/xh_errno.h)
- [libxhook/jni/xh_log.c](libxhook/jni/xh_log.c)
- [libxhook/jni/xh_log.h](libxhook/jni/xh_log.h)
- [libxhook/jni/xh_util.c](libxhook/jni/xh_util.c)
- [libxhook/jni/xh_util.h](libxhook/jni/xh_util.h)
- [libxhook/jni/xh_version.h](libxhook/jni/xh_version.h)

</details>



This page details how xHook manages memory and implements safeguards to prevent application crashes during hooking operations. Memory management is crucial to xHook's operation, as it involves modifying executable code at runtime, which requires careful handling of memory permissions and boundaries. For information about the core hooking implementation, see [Core Implementation](#3.1).

## Overview

xHook performs memory operations that require special handling, including:
- Reading memory maps to determine protection attributes
- Modifying memory protection to allow writing to code segments
- Ensuring memory operations don't cause segmentation faults
- Flushing instruction caches after modifying executable code

Sources: [libxhook/jni/xh_util.c:24-43](). [libxhook/jni/xh_util.h:42-45]()

## Memory Page Management

xHook works with memory at the page level when modifying memory protection attributes. It uses a set of macros to handle page boundaries correctly.

```mermaid
graph TD
    A["Memory Address"] --> B["PAGE_START()"]
    A --> C["PAGE_END()"]
    B --> D["Page Aligned Address"]
    C --> E["End of Page Address"]
    D --> F["mprotect()"]
    E --> F
    F --> G["Modified Memory Protection"]
```

The key page handling macros defined in xHook are:

| Macro | Purpose | Implementation |
|-------|---------|----------------|
| `PAGE_START(addr)` | Aligns address to page start | `(addr) & PAGE_MASK` |
| `PAGE_END(addr)` | Calculates end of page | `PAGE_START(addr + sizeof(uintptr_t) - 1) + PAGE_SIZE` |
| `PAGE_COVER(addr)` | Calculates page size to cover address | `PAGE_END(addr) - PAGE_START(addr)` |

When changing memory protection, xHook ensures it operates on complete memory pages, as required by the underlying system calls.

Sources: [libxhook/jni/xh_util.c:40-42](). [libxhook/jni/xh_util.c:112-113]()

## Memory Protection Operations

### Querying Memory Protection

xHook provides functions to determine the current memory protection attributes of a given memory region:

```mermaid
flowchart TD
    A["xh_util_get_mem_protect()"] --> B["Open /proc/self/maps"]
    B --> C{"Found target memory region?"}
    C -->|"Yes"| D["Extract protection attributes"]
    C -->|"No"| E["Continue scanning"]
    E --> C
    D --> F["Return protection flags:
    PROT_READ, PROT_WRITE, PROT_EXEC"]
```

The `xh_util_get_mem_protect()` function parses `/proc/self/maps` to determine the protection attributes (read, write, execute) of a specified memory range. It supports filtering by pathname to focus on specific memory regions.

Sources: [libxhook/jni/xh_util.c:44-103](). [libxhook/jni/xh_util.c:105-108]()

### Modifying Memory Protection

```mermaid
flowchart LR
    A["xh_util_set_addr_protect()"] --> B["Calculate page boundaries"]
    B --> C["Call mprotect()"]
    C --> D{"Success?"}
    D -->|"Yes"| E["Return success (0)"]
    D -->|"No"| F["Return error code"]
```

To modify memory content (especially in code segments), xHook needs to change memory protection attributes. The `xh_util_set_addr_protect()` function wraps the system `mprotect()` call, handling page alignment automatically.

Sources: [libxhook/jni/xh_util.c:110-116]()

## Instruction Cache Management

After modifying executable code in memory, xHook must flush the instruction cache to ensure the CPU executes the new instructions rather than potentially cached older versions.

```mermaid
flowchart TD
    A["Function call to be hooked"] --> B["Modify GOT entry"]
    B --> C["Flush instruction cache"]
    C --> D["CPU executes modified code"]
```

The `xh_util_flush_instruction_cache()` function handles this by calling `__builtin___clear_cache()` on the memory page containing the modified address.

Sources: [libxhook/jni/xh_util.c:118-121]()

## Error Handling for Memory Operations

xHook defines specific error codes for memory-related issues:

| Error Code | Value | Description |
|------------|-------|-------------|
| `XH_ERRNO_NOMEM` | 1003 | Memory allocation failure |
| `XH_ERRNO_BADMAPS` | 1006 | Could not read memory maps |
| `XH_ERRNO_SEGVERR` | 1009 | Segmentation violation error |
| `XH_ERRNO_UNKNOWN` | 1001 | Unknown error |

These error codes help diagnose issues that may occur during hooking operations.

Sources: [libxhook/jni/xh_errno.h:27-35]()

## Segmentation Fault Protection

One of xHook's features is the ability to enable segmentation fault protection, which helps prevent crashes when operating on memory. This is particularly important during the hooking process when xHook may need to access memory regions with unknown characteristics.

```mermaid
flowchart TD
    A["Application"] --> B["xhook_enable_sigsegv_protection()"]
    B --> C["Install SIGSEGV handler"]
    C --> D["Perform memory operations"]
    D --> E{"Segmentation fault?"}
    E -->|"Yes"| F["Handler catches fault"]
    F --> G["Return error instead of crashing"]
    E -->|"No"| H["Continue normal execution"]
```

The segmentation fault protection mechanism installs a signal handler for `SIGSEGV` signals to catch memory access violations gracefully instead of letting them crash the application.

The protection can be toggled with the `xhook_enable_sigsegv_protection()` function, which is exposed through both the native and Java APIs.

Sources: [libxhook/jni/Android.mk:4-16]() (Note: The specific implementation details of SIGSEGV protection are not visible in the provided file snippets, but the feature is referenced in the documentation and system architecture)

## Memory Management in the Context of Hooking

Understanding how xHook manages memory is essential to grasp the overall hooking process:

```mermaid
flowchart TD
    A["Start Hook Process"] --> B["Parse ELF file in memory"]
    B --> C["Identify GOT entry to modify"]
    C --> D["Check current memory protection"]
    D --> E["Temporarily change protection to writable"]
    E --> F["Modify GOT entry to point to hook function"]
    F --> G["Restore original memory protection"]
    G --> H["Flush instruction cache"]
    H --> I["Hook complete"]
```

This diagram shows how memory management operations integrate into the hooking workflow:
1. The process starts by parsing the ELF file structure in memory
2. Once the target GOT entry is identified, xHook checks its memory protection
3. If necessary, it temporarily changes the memory protection to make it writable
4. It then modifies the GOT entry to point to the hook function
5. After modification, it restores the original memory protection
6. Finally, it flushes the instruction cache to ensure the CPU sees the changes

Sources: [libxhook/jni/xh_util.c:44-121](). [libxhook/jni/xh_errno.h:27-35]()

## Logging for Memory Operations

xHook includes a logging system that helps track memory operations for debugging purposes. The logging priority can be configured to control the verbosity of debug information.

```mermaid
flowchart LR
    A["Memory operation"] --> B{"Debug enabled?"}
    B -->|"Yes"| C["Log operation details"]
    B -->|"No"| D["Continue silently"]
    C --> E["Android logcat output"]
```

Log messages related to memory operations include:
- Memory protection changes
- Memory reading and writing operations
- Instruction cache flushing
- Error conditions

Sources: [libxhook/jni/xh_log.h:33-39](). [libxhook/jni/xh_log.c:24-27]()

## Integration with Android Memory System

xHook works directly with the Android memory system, integrating with low-level memory management. It utilizes Android-specific features for memory inspection and manipulation:

1. Reading `/proc/self/maps` to determine memory layouts
2. Using system calls (`mprotect`) to change memory protection
3. Employing architecture-specific instructions to manage the instruction cache
4. Handling Android's memory page size and alignment requirements

These integrations allow xHook to perform its hooking operations safely across different Android versions and device architectures.

Sources: [libxhook/jni/xh_util.c:56-102](). [libxhook/jni/xh_util.c:110-121]()

---

# Page: Java Integration

# Java Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libxhook/jni/xh_jni.c](libxhook/jni/xh_jni.c)
- [xhookwrapper/xhook/src/main/AndroidManifest.xml](xhookwrapper/xhook/src/main/AndroidManifest.xml)

</details>



This document describes how xHook integrates with Java applications on Android, allowing developers to use the native PLT hooking functionality through a Java API. For information about the underlying native implementation, see [Core Implementation](#3.1).

## 1. Overview

xHook provides a Java wrapper that enables Android applications to access the native hooking capabilities without writing C/C++ code. This integration is accomplished through JNI (Java Native Interface), which serves as a bridge between the Java and native layers of the system.

## 2. Java Integration Architecture

The Java integration layer consists of two primary components that work together to expose xHook's functionality to Java applications:

### 2.1 Architecture Diagram

```mermaid
flowchart TD
    subgraph "Android Application"
        AppCode["Application Code"]
    end
    
    subgraph "xHook Java Layer"
        XHookJava["XHook Java API (com.qiyi.xhook)"]
        NativeHandler["NativeHandler (JNI Bridge)"]
    end
    
    subgraph "xHook Native Layer"
        JNIImpl["JNI Implementation (xh_jni.c)"]
        XHookCore["Native xHook Core Library"]
    end
    
    AppCode --> XHookJava
    XHookJava --> NativeHandler
    NativeHandler -- "JNI Calls" --> JNIImpl
    JNIImpl --> XHookCore
```

Sources: [libxhook/jni/xh_jni.c](), [xhookwrapper/xhook/src/main/AndroidManifest.xml]()

### 2.2 Component Structure

```mermaid
classDiagram
    class XHookJava {
        -boolean inited
        +static getInstance()
        +boolean init(Context)
        +boolean refresh(boolean)
        +void clear()
        +void enableDebug(boolean)
        +void enableSigSegvProtection(boolean)
    }
    
    class NativeHandler {
        +native int refresh(boolean)
        +native void clear()
        +native void enableDebug(boolean)
        +native void enableSigSegvProtection(boolean)
    }
    
    class xh_jni {
        +JNI_API_DEF(refresh)()
        +JNI_API_DEF(clear)()
        +JNI_API_DEF(enableDebug)()
        +JNI_API_DEF(enableSigSegvProtection)()
    }
    
    XHookJava --> NativeHandler : uses
    NativeHandler ..> xh_jni : implemented by
```

Sources: [libxhook/jni/xh_jni.c]()

## 3. JNI Bridge Implementation

The JNI bridge is the critical component that connects Java method calls to the native xHook implementation. It is defined in the `xh_jni.c` file.

### 3.1 JNI Function Mappings

| Java Method (NativeHandler) | JNI Function | Native xHook Function |
|----------------------------|--------------|----------------------|
| `refresh(boolean)` | `Java_com_qiyi_xhook_NativeHandler_refresh` | `xhook_refresh()` |
| `clear()` | `Java_com_qiyi_xhook_NativeHandler_clear` | `xhook_clear()` |
| `enableDebug(boolean)` | `Java_com_qiyi_xhook_NativeHandler_enableDebug` | `xhook_enable_debug()` |
| `enableSigSegvProtection(boolean)` | `Java_com_qiyi_xhook_NativeHandler_enableSigSegvProtection` | `xhook_enable_sigsegv_protection()` |

Sources: [libxhook/jni/xh_jni.c:27-59]()

### 3.2 JNI Implementation Details

The JNI implementation in `xh_jni.c` handles the conversion between Java and C data types and forwards the calls to the corresponding native functions:

#### 3.2.1 Refresh Function

The `refresh` function takes a boolean parameter indicating whether the operation should be performed asynchronously:

```mermaid
flowchart LR
    JM["refresh(boolean async)"] --> JNI["JNI_API_DEF(refresh)"]
    JNI --> Convert["Convert jboolean to int"]
    Convert --> XH["xhook_refresh(int async)"]
    XH --> Result["Return result as jint"]
```

Sources: [libxhook/jni/xh_jni.c:29-35]()

#### 3.2.2 Clear Function

The `clear` function simply forwards the call to the native implementation:

```mermaid
flowchart LR
    JM["clear()"] --> JNI["JNI_API_DEF(clear)"]
    JNI --> XH["xhook_clear()"]
```

Sources: [libxhook/jni/xh_jni.c:37-43]()

#### 3.2.3 Enable Debug Function

The `enableDebug` function controls debug logging in the native layer:

```mermaid
flowchart LR
    JM["enableDebug(boolean flag)"] --> JNI["JNI_API_DEF(enableDebug)"]
    JNI --> Convert["Convert jboolean to int"]
    Convert --> XH["xhook_enable_debug(int flag)"]
```

Sources: [libxhook/jni/xh_jni.c:45-51]()

#### 3.2.4 Enable SigSegv Protection Function

The `enableSigSegvProtection` function controls the segmentation fault protection mechanism:

```mermaid
flowchart LR
    JM["enableSigSegvProtection(boolean flag)"] --> JNI["JNI_API_DEF(enableSigSegvProtection)"]
    JNI --> Convert["Convert jboolean to int"]
    Convert --> XH["xhook_enable_sigsegv_protection(int flag)"]
```

Sources: [libxhook/jni/xh_jni.c:53-59]()

## 4. Java API Usage Flow

The following sequence diagram illustrates the typical flow of using xHook through its Java API:

```mermaid
sequenceDiagram
    participant App as "Android Application"
    participant XHJ as "XHookJava"
    participant NH as "NativeHandler"
    participant JNI as "JNI Implementation"
    participant XH as "Native xHook Library"
    
    App->>XHJ: getInstance()
    App->>XHJ: init(context)
    Note over XHJ: Loads native library
    
    App->>XHJ: enableDebug(true)
    XHJ->>NH: enableDebug(true)
    NH->>JNI: Java_com_qiyi_xhook_NativeHandler_enableDebug
    JNI->>XH: xhook_enable_debug(1)
    
    App->>XHJ: enableSigSegvProtection(true)
    XHJ->>NH: enableSigSegvProtection(true)
    NH->>JNI: Java_com_qiyi_xhook_NativeHandler_enableSigSegvProtection
    JNI->>XH: xhook_enable_sigsegv_protection(1)
    
    App->>XHJ: refresh(false)
    XHJ->>NH: refresh(false)
    NH->>JNI: Java_com_qiyi_xhook_NativeHandler_refresh
    JNI->>XH: xhook_refresh(0)
    XH-->>JNI: result
    JNI-->>NH: result
    NH-->>XHJ: result
    XHJ-->>App: result
    
    App->>XHJ: clear()
    XHJ->>NH: clear()
    NH->>JNI: Java_com_qiyi_xhook_NativeHandler_clear
    JNI->>XH: xhook_clear()
```

Sources: [libxhook/jni/xh_jni.c]()

## 5. Methods Available in the Java API

Based on the JNI implementation, the Java API provides the following methods:

| Method | Description | Corresponding Native Function |
|--------|-------------|------------------------------|
| `refresh(boolean async)` | Refreshes all registered hooks. The async parameter determines whether to perform the operation asynchronously. | `xhook_refresh()` |
| `clear()` | Clears all registered hooks. | `xhook_clear()` |
| `enableDebug(boolean flag)` | Enables or disables debug logging in the native layer. | `xhook_enable_debug()` |
| `enableSigSegvProtection(boolean flag)` | Enables or disables protection against segmentation faults during hook operations. | `xhook_enable_sigsegv_protection()` |

Sources: [libxhook/jni/xh_jni.c:29-59]()

## 6. Typical Usage Pattern

The typical pattern for using xHook's Java API in an Android application is as follows:

1. Get the singleton instance of XHookJava
2. Initialize the library
3. Configure debug and protection settings as needed
4. Register hooks for the functions to be intercepted
5. Refresh the hooks to activate them
6. Clear the hooks when they are no longer needed

```mermaid
flowchart TD
    A["Get XHookJava instance"] --> B["Initialize library"]
    B --> C["Configure settings"]
    C --> D["Register hooks"]
    D --> E["Refresh hooks"]
    E --> F["Application runs with hooks active"]
    F --> G["Clear hooks when done"]
```

## 7. Package Structure

The Java components of xHook are contained in the `com.qiyi.xhook` package, as defined in the AndroidManifest.xml file.

Sources: [xhookwrapper/xhook/src/main/AndroidManifest.xml]()

## 8. Conclusion

The Java integration layer of xHook provides Android developers with a convenient way to access the native hooking capabilities of the library. Through the JNI bridge, Java applications can control the hook registration, activation, and management process, enabling powerful function interception capabilities for debugging, monitoring, and modifying behavior of native libraries.

For more information about the native API that underlies this Java integration, see [Native API](#4.1).

---

# Page: API Documentation

# API Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libxhook/jni/xhook.h](libxhook/jni/xhook.h)

</details>



This page provides comprehensive documentation for xHook's API, detailing both the native C/C++ functions and the Java API wrapper. The documentation covers all public interfaces for integrating and utilizing xHook in Android applications to implement PLT hooking. For conceptual information about PLT hooking, see [PLT Hooking on Android](#2.1). For implementation details, see [Core Implementation](#3.1).

## API Overview

xHook provides a straightforward API for implementing PLT hooks in native Android libraries. The API enables developers to:

- Register function hooks for specific symbols in shared libraries
- Ignore previously registered hooks
- Refresh and apply all registered hooks
- Control debug output and safety features

```mermaid
flowchart TB
    subgraph "API Entry Points"
        Register["xhook_register()"]
        Ignore["xhook_ignore()"]
        Refresh["xhook_refresh()"]
        Clear["xhook_clear()"]
        Debug["xhook_enable_debug()"]
        SigSegv["xhook_enable_sigsegv_protection()"]
    end
    
    subgraph "Internal Processing"
        HookRegistry["Hook Registry"]
        ELFParser["ELF Parser"]
        MemoryManager["Memory Manager"]
        PLTModifier["PLT/GOT Modifier"]
    end
    
    subgraph "Target Application"
        NativeLibs["Native Libraries"]
        TargetFunc["Target Functions"]
        ReplacementFunc["Replacement Functions"]
    end
    
    Register --> HookRegistry
    Ignore --> HookRegistry
    Refresh --> HookRegistry
    Refresh --> ELFParser
    Refresh --> MemoryManager
    Refresh --> PLTModifier
    Clear --> HookRegistry
    Debug --> HookRegistry
    SigSegv --> MemoryManager
    
    HookRegistry --> PLTModifier
    ELFParser --> PLTModifier
    MemoryManager --> PLTModifier
    
    PLTModifier --> NativeLibs
    NativeLibs --> TargetFunc
    PLTModifier -.-> ReplacementFunc
    ReplacementFunc -.-> TargetFunc
```

Sources: [libxhook/jni/xhook.h](libxhook/jni/xhook.h), [README.md:52-132](README.md:52-132)

## Native C API

The native C API is defined in [libxhook/jni/xhook.h](libxhook/jni/xhook.h) and provides direct access to xHook's functionality. This API can be used from native C/C++ code in Android applications.

### Function Reference

#### xhook_register

```c
int xhook_register(const char *pathname_regex_str, const char *symbol, 
                   void *new_func, void **old_func);
```

**Purpose:** Registers a hook for a specific symbol in libraries matching the provided pathname pattern.

**Parameters:**
- `pathname_regex_str`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to hook
- `new_func`: Pointer to the replacement function
- `old_func`: Output parameter that will receive a pointer to the original function (can be NULL)

**Returns:** 0 on success, non-zero on failure

**Notes:**
- The replacement function must have the same signature as the original function
- The regular expression only supports POSIX BRE (Basic Regular Expression)
- This function only registers the hook, it doesn't apply it immediately

**Example:**
```c
void *old_malloc = NULL;
xhook_register(".*\\.so$", "malloc", my_malloc_function, &old_malloc);
```

#### xhook_ignore

```c
int xhook_ignore(const char *pathname_regex_str, const char *symbol);
```

**Purpose:** Ignores previously registered hook(s) based on pathname pattern and symbol.

**Parameters:**
- `pathname_regex_str`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to ignore (NULL to ignore all symbols)

**Returns:** 0 on success, non-zero on failure

**Notes:**
- When `symbol` is NULL, all hooks for libraries matching `pathname_regex_str` will be ignored
- This function only modifies the hook registry, it doesn't affect already applied hooks

**Example:**
```c
xhook_ignore(".*/libwebviewchromium.so$", NULL); // Ignore all hooks in this library
```

#### xhook_refresh

```c
int xhook_refresh(int async);
```

**Purpose:** Applies all registered hooks to loaded libraries.

**Parameters:**
- `async`: 1 for asynchronous hook application, 0 for synchronous

**Returns:** 0 on success, non-zero on failure

**Notes:**
- xHook maintains a cache of loaded libraries from `/proc/self/maps` to optimize performance
- Only newly loaded libraries will be processed in subsequent calls
- Asynchronous mode performs hooking in a separate thread

**Example:**
```c
xhook_refresh(1); // Apply hooks asynchronously
```

#### xhook_clear

```c
void xhook_clear();
```

**Purpose:** Clears all cached data and resets global flags to default values.

**Parameters:** None

**Returns:** None

**Notes:**
- Call this after you've applied all hooks to free memory
- This does not remove hooks that have already been applied

**Example:**
```c
xhook_refresh(0);
xhook_clear(); // Free memory after hooks are applied
```

#### xhook_enable_debug

```c
void xhook_enable_debug(int flag);
```

**Purpose:** Enables or disables debug logging.

**Parameters:**
- `flag`: 1 to enable debug logs, 0 to disable

**Returns:** None

**Notes:**
- Debug logs are sent to logcat with the tag "xhook"
- Disabled by default for performance

**Example:**
```c
xhook_enable_debug(1); // Enable debug logs
```

#### xhook_enable_sigsegv_protection

```c
void xhook_enable_sigsegv_protection(int flag);
```

**Purpose:** Enables or disables protection against segmentation faults during hooking.

**Parameters:**
- `flag`: 1 to enable protection, 0 to disable

**Returns:** None

**Notes:**
- Enabled by default
- Prevents crashes caused by xHook's memory operations
- Should be enabled in release builds but disabled in debug builds

**Example:**
```c
xhook_enable_sigsegv_protection(0); // Disable for debugging
```

Sources: [libxhook/jni/xhook.h:33-44](libxhook/jni/xhook.h:33-44), [README.md:56-130](README.md:56-130)

## Java API

xHook provides a Java wrapper for Android applications, allowing hook management from Java code.

```mermaid
classDiagram
    class XHookJava {
        -boolean inited
        +static XHookJava getInstance()
        +boolean init(Context context)
        +int register(String pathname_regex, String symbol, long new_func, long[] old_func)
        +int ignore(String pathname_regex, String symbol)
        +int refresh(boolean async)
        +void clear()
        +void enableDebug(boolean flag)
        +void enableSigSegvProtection(boolean flag)
    }
    
    class NativeHandler {
        -native int register(String pathname_regex, String symbol, long new_func, long[] old_func)
        -native int ignore(String pathname_regex, String symbol)
        -native int refresh(boolean async)
        -native void clear()
        -native void enableDebug(boolean flag)
        -native void enableSigSegvProtection(boolean flag)
    }
    
    XHookJava --> NativeHandler : uses
```

### XHookJava Class

#### Singleton Access

```java
public static XHookJava getInstance()
```

**Purpose:** Gets the singleton instance of the XHookJava class.

**Returns:** Singleton instance of XHookJava

**Example:**
```java
XHookJava xhook = XHookJava.getInstance();
```

#### Initialization

```java
public boolean init(Context context)
```

**Purpose:** Initializes the xHook library with Android context.

**Parameters:**
- `context`: Android context object

**Returns:** true if initialization succeeded, false otherwise

**Example:**
```java
if (xhook.init(getApplicationContext())) {
    // xHook initialized successfully
}
```

#### Register Hook

```java
public int register(String pathname_regex, String symbol, long new_func, long[] old_func)
```

**Purpose:** Registers a hook for a specific symbol in libraries matching the provided pathname pattern.

**Parameters:**
- `pathname_regex`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to hook
- `new_func`: Address of the replacement function
- `old_func`: Array of size 1 to receive the address of the original function

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
long[] oldFunc = new long[1];
int result = xhook.register(".*\\.so$", "malloc", myMallocFuncAddress, oldFunc);
```

#### Ignore Hook

```java
public int ignore(String pathname_regex, String symbol)
```

**Purpose:** Ignores previously registered hook(s) based on pathname pattern and symbol.

**Parameters:**
- `pathname_regex`: Regular expression to match library pathnames
- `symbol`: Name of the function symbol to ignore (null to ignore all symbols)

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
xhook.ignore(".*/libwebviewchromium.so$", null);
```

#### Refresh Hooks

```java
public int refresh(boolean async)
```

**Purpose:** Applies all registered hooks to loaded libraries.

**Parameters:**
- `async`: true for asynchronous hook application, false for synchronous

**Returns:** 0 on success, non-zero on failure

**Example:**
```java
xhook.refresh(true); // Apply hooks asynchronously
```

#### Clear Cache

```java
public void clear()
```

**Purpose:** Clears all cached data and resets global flags to default values.

**Example:**
```java
xhook.clear();
```

#### Enable Debug

```java
public void enableDebug(boolean flag)
```

**Purpose:** Enables or disables debug logging.

**Parameters:**
- `flag`: true to enable debug logs, false to disable

**Example:**
```java
xhook.enableDebug(true);
```

#### Enable Segmentation Fault Protection

```java
public void enableSigSegvProtection(boolean flag)
```

**Purpose:** Enables or disables protection against segmentation faults during hooking.

**Parameters:**
- `flag`: true to enable protection, false to disable

**Example:**
```java
xhook.enableSigSegvProtection(true);
```

Sources: Architecture diagrams and information from the provided system overview

## Common Usage Patterns

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "xHook Library"
    participant ELF as "ELF/Libraries"
    
    App->>XHook: Initialize (init/xhook_enable_*)
    App->>XHook: Register hooks (xhook_register)
    App->>XHook: Ignore specific hooks (xhook_ignore)
    App->>XHook: Refresh (xhook_refresh)
    
    XHook->>ELF: Parse ELF headers
    XHook->>ELF: Locate symbols
    XHook->>ELF: Modify GOT/PLT entries
    
    Note over XHook,ELF: Hooking complete
    
    App->>XHook: Clear cache (xhook_clear)
    
    Note over App,ELF: Function calls redirected
    
    ELF-->>App: Calls through hooked functions
```

### Basic Hooking Pattern

The typical pattern for using xHook follows these steps:

1. **Initialize**: Set up xHook with appropriate configuration
2. **Register**: Register hooks for functions you want to intercept
3. **Refresh**: Apply the hooks to currently loaded libraries
4. **Clear**: Optionally clear caches after hooking is complete

#### Native C/C++ Example

```c
// Initialize with debug output
xhook_enable_debug(1);

// Register hooks
xhook_register(".*\\.so$", "malloc", my_malloc, &old_malloc);
xhook_register(".*\\.so$", "free", my_free, &old_free);

// Ignore specific libraries
xhook_ignore(".*/linker$", NULL);

// Apply hooks synchronously
xhook_refresh(0);

// Clear cache to save memory
xhook_clear();
```

#### Java Example

```java
// Get instance and initialize
XHookJava xhook = XHookJava.getInstance();
xhook.init(context);

// Configure
xhook.enableDebug(true);
xhook.enableSigSegvProtection(true);

// Register hooks
xhook.register(".*\\.so$", "malloc", myMallocPtr, oldMallocPtr);
xhook.register(".*\\.so$", "free", myFreePtr, oldFreePtr);

// Ignore specific libraries
xhook.ignore(".*/linker$", null);

// Apply hooks asynchronously
xhook.refresh(true);

// Clear cache
xhook.clear();
```

### Common Use Cases

The xHook API can be used for various purposes, including:

| Use Case | Functions to Hook | Purpose |
|----------|-------------------|---------|
| Memory Leak Detection | `malloc`, `calloc`, `realloc`, `free` | Track memory allocations and detect leaks |
| Network Monitoring | `socket`, `connect`, `getaddrinfo`, etc. | Monitor network activity and connections |
| Performance Profiling | Various system and library calls | Measure execution time of functions |
| Security Analysis | Critical API calls | Monitor for potential security issues |
| Bug Fixes | Problematic functions | Replace buggy library functions with fixed versions |
| Logging/Debugging | Logging functions | Intercept and redirect logging |

Sources: [README.md:135-178](README.md:135-178)

## Error Handling and Best Practices

### Error Codes

The functions `xhook_register()`, `xhook_ignore()`, and `xhook_refresh()` return integer error codes:

- **0**: Success
- **Non-zero**: Failure (specific error codes are documented in the implementation)

### Best Practices

1. **Error Checking**
   ```c
   if (0 != xhook_register(".*\\.so$", "malloc", my_malloc, &old_malloc)) {
       // Handle error
   }
   ```

2. **Hook Registration Order**
   - Register all hooks before calling `xhook_refresh()`
   - Call `xhook_ignore()` after registering hooks but before refreshing

3. **Function Signatures**
   - Ensure replacement functions have exactly the same signature as original functions
   - Cast function pointers appropriately to avoid undefined behavior

4. **Thread Safety**
   - For thread safety, use synchronous refresh (`xhook_refresh(0)`) before any hooked functions might be called
   - Asynchronous refresh is suitable for initialization phases

5. **Performance Considerations**
   - Limit the scope of regular expressions to only target necessary libraries
   - Use specific symbol names rather than hooking all functions
   - Call `xhook_clear()` after successful hooking to free memory

6. **Debugging**
   - Enable debug mode with `xhook_enable_debug(1)` during development
   - Disable SFP with `xhook_enable_sigsegv_protection(0)` during debugging to catch errors
   - Re-enable SFP for production builds

7. **Library Loading Timing**
   - Account for dynamically loaded libraries by periodically calling `xhook_refresh()`
   - Consider hooking the dynamic loader functions to detect when new libraries are loaded

Sources: [README.md:125-130](README.md:125-130)

## API Limitations and Considerations

1. **PLT Hook Limitations**
   - xHook can only hook functions called through the PLT
   - Direct function calls within the same binary cannot be hooked
   - Inline functions cannot be hooked

2. **Regular Expression Support**
   - Only POSIX BRE (Basic Regular Expression) syntax is supported
   - Complex patterns might impact performance

3. **Android Version Compatibility**
   - Supports Android 4.0 - 10 (API level 14 - 29)
   - Different Android versions may have variations in ELF structure

4. **Architecture Support**
   - Supports armeabi, armeabi-v7a, arm64-v8a, x86, and x86_64
   - Each architecture has different PLT/GOT implementation details

5. **Memory Impact**
   - Hooking many functions increases memory footprint
   - Call `xhook_clear()` to reduce memory usage after hooking

6. **Symbol Resolution**
   - Supports both ELF HASH and GNU HASH indexed symbols
   - Supports SLEB128 encoded relocation info

Sources: [README.md:15-28](README.md:15-28)

---

# Page: Native API

# Native API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libxhook/jni/xhook.c](libxhook/jni/xhook.c)
- [libxhook/jni/xhook.h](libxhook/jni/xhook.h)

</details>



The xHook Native API provides a set of C/C++ functions for direct manipulation of PLT hooks in Android native libraries. This interface allows developers to intercept and replace function calls in shared libraries at runtime through direct native code integration. For information about using xHook in Java-based Android applications, see [Java API](#4.2).

## API Overview

The xHook Native API consists of six core functions defined in the xHook header file that enable developers to register, manage, and apply function hooks.

```mermaid
graph TD
    subgraph "xHook Native API"
        direction LR
        xhook_register["xhook_register()"] 
        xhook_ignore["xhook_ignore()"]
        xhook_refresh["xhook_refresh()"]
        xhook_clear["xhook_clear()"]
        xhook_enable_debug["xhook_enable_debug()"]
        xhook_enable_sigsegv_protection["xhook_enable_sigsegv_protection()"]
    end
    
    subgraph "Hook Registration"
        register["Register hook for function"]
        ignore["Ignore specific function"]
    end
    
    subgraph "Hook Management"
        refresh["Apply registered hooks"]
        clear["Remove all hooks"]
    end
    
    subgraph "Configuration"
        debug["Control debug output"]
        protection["SIGSEGV protection"]
    end
    
    xhook_register --> register
    xhook_ignore --> ignore
    xhook_refresh --> refresh
    xhook_clear --> clear
    xhook_enable_debug --> debug
    xhook_enable_sigsegv_protection --> protection
```

Sources: [libxhook/jni/xhook.h:31-44]()

## Function Reference

### xhook_register

```c
int xhook_register(const char *pathname_regex_str, const char *symbol,
                   void *new_func, void **old_func)
```

Registers a hook for a specific function symbol in libraries matching the provided pathname regex.

**Parameters:**
- `pathname_regex_str`: Regular expression matching library pathnames to hook
- `symbol`: Function symbol name to hook
- `new_func`: Pointer to replacement function
- `old_func`: Pointer to variable that will store original function address

**Return Value:**
- `0` on success
- Non-zero on failure

Sources: [libxhook/jni/xhook.h:33-34](), [libxhook/jni/xhook.c:27-31]()

### xhook_ignore

```c
int xhook_ignore(const char *pathname_regex_str, const char *symbol)
```

Instructs xHook to ignore a specific function in libraries matching the pathname regex (prevents hooking).

**Parameters:**
- `pathname_regex_str`: Regular expression matching library pathnames
- `symbol`: Function symbol name to ignore

**Return Value:**
- `0` on success
- Non-zero on failure

Sources: [libxhook/jni/xhook.h:36](), [libxhook/jni/xhook.c:33-36]()

### xhook_refresh

```c
int xhook_refresh(int async)
```

Scans loaded libraries and applies registered hooks.

**Parameters:**
- `async`: If non-zero, perform refresh in a background thread; if zero, perform synchronously

**Return Value:**
- `0` on success
- Non-zero on failure

Sources: [libxhook/jni/xhook.h:38](), [libxhook/jni/xhook.c:38-41]()

### xhook_clear

```c
void xhook_clear()
```

Removes all registered hooks.

Sources: [libxhook/jni/xhook.h:40](), [libxhook/jni/xhook.c:43-46]()

### xhook_enable_debug

```c
void xhook_enable_debug(int flag)
```

Enables or disables debug logging.

**Parameters:**
- `flag`: Non-zero enables debug output, zero disables it

Sources: [libxhook/jni/xhook.h:42](), [libxhook/jni/xhook.c:48-51]()

### xhook_enable_sigsegv_protection

```c
void xhook_enable_sigsegv_protection(int flag)
```

Enables or disables protection against segmentation faults during hooking.

**Parameters:**
- `flag`: Non-zero enables SIGSEGV protection, zero disables it

Sources: [libxhook/jni/xhook.h:44](), [libxhook/jni/xhook.c:53-56]()

## Typical Usage Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant xHook as "xHook API"
    participant Core as "xHook Core"
    participant Libs as "Target Libraries"
    
    Note over App,Libs: Configuration Phase
    App->>xHook: xhook_enable_debug(1)
    App->>xHook: xhook_enable_sigsegv_protection(1)
    
    Note over App,Libs: Registration Phase
    App->>xHook: xhook_register("libc\\.so", "malloc", new_malloc, &old_malloc)
    xHook->>Core: Store hook information
    
    App->>xHook: xhook_ignore("libsomelib\\.so", "some_function")
    xHook->>Core: Add to ignore list
    
    Note over App,Libs: Application Phase
    App->>xHook: xhook_refresh(0)
    xHook->>Core: Process registered hooks
    Core->>Libs: Scan loaded libraries
    Core->>Libs: Modify GOT entries
    
    Note over App,Libs: Runtime Execution
    Libs-->>App: Call to hooked function
    App-->>App: Replacement function executes
    App-->>Libs: Optional call to original function
    
    Note over App,Libs: Cleanup Phase
    App->>xHook: xhook_clear()
```

Sources: [libxhook/jni/xhook.h:33-44](), [libxhook/jni/xhook.c:27-56]()

## API Implementation Architecture

The xHook Native API provides a thin wrapper around core implementation functions, delegating the actual hooking operations to internal components.

```mermaid
classDiagram
    class "xhook API" {
        +xhook_register()
        +xhook_ignore()
        +xhook_refresh()
        +xhook_clear()
        +xhook_enable_debug()
        +xhook_enable_sigsegv_protection()
    }
    
    class "xh_core" {
        +xh_core_register()
        +xh_core_ignore()
        +xh_core_refresh()
        +xh_core_clear()
        +xh_core_enable_debug()
        +xh_core_enable_sigsegv_protection()
    }
    
    class "xh_elf" {
        +ELF parsing
        +GOT manipulation
    }
    
    class "Target Libraries" {
        +Original functions
        +Modified GOT entries
    }
    
    "xhook API" --> "xh_core" : delegates to
    "xh_core" --> "xh_elf" : uses
    "xh_elf" --> "Target Libraries" : modifies
```

Sources: [libxhook/jni/xhook.c:24-56]()

## Usage Example

Below is an example of how to use the xHook Native API to hook the `malloc` function in the C standard library:

```c
#include "xhook.h"
#include <stdlib.h>
#include <stdio.h>

// Original function pointer
void* (*original_malloc)(size_t size) = NULL;

// Replacement function
void* my_malloc(size_t size) {
    printf("malloc(%zu) called\n", size);
    void* ptr = original_malloc(size);
    printf("allocated at address: %p\n", ptr);
    return ptr;
}

int main() {
    // Enable debug output
    xhook_enable_debug(1);
    
    // Enable SIGSEGV protection
    xhook_enable_sigsegv_protection(1);
    
    // Register hook for malloc in libc.so
    int result = xhook_register("libc\\.so", "malloc", (void*)my_malloc, (void**)&original_malloc);
    if (result != 0) {
        printf("Failed to register hook\n");
        return 1;
    }
    
    // Apply hooks
    result = xhook_refresh(0);
    if (result != 0) {
        printf("Failed to refresh hooks\n");
        return 1;
    }
    
    // Test hooked function
    void* ptr = malloc(100);
    free(ptr);
    
    // Clear hooks before exit
    xhook_clear();
    
    return 0;
}
```

## Technical Considerations

### Synchronous vs. Asynchronous Refresh

When calling `xhook_refresh()`:
- **Synchronous mode** (`async=0`): Blocks the calling thread until all hooks are applied
- **Asynchronous mode** (`async=1`): Creates a background thread to apply hooks, allowing the main thread to continue execution

### Memory Protection

The `xhook_enable_sigsegv_protection` function controls whether xHook installs signal handlers to prevent crashes during hooking operations. This is particularly important when hooking system libraries, as memory access violations can occur during the hooking process.

### Error Handling

All functions that return an integer use the following convention:
- `0`: Operation succeeded
- Non-zero: Operation failed

Applications should check return values and implement appropriate error handling.

### Pathname Regular Expressions

The `pathname_regex_str` parameter in `xhook_register` and `xhook_ignore` expects a POSIX Extended Regular Expression (ERE) format string. Some examples:

| Regular Expression | Matches |
|-------------------|---------|
| `libc\\.so` | libc.so |
| `lib.*\\.so` | Any library with name starting with "lib" and ending with ".so" |
| `/system/lib/.*` | Any library in the /system/lib directory |

## Integration

To use the xHook Native API in your project:

1. Include the header file in your source code:
   ```c
   #include "xhook.h"
   ```

2. Link your application against the xHook library:
   - For Android.mk:
     ```
     LOCAL_SHARED_LIBRARIES += libxhook
     ```
   - For CMake:
     ```
     target_link_libraries(your_target libxhook)
     ```

For more details on building and integration, see [Build and Integration](#6).

---

# Page: Java API

# Java API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the Java API provided by xHook, which allows Android developers to use xHook's native function hooking capabilities directly from Java/Kotlin code. For information about using xHook's native C API directly, see [Native API](#4.1).

## Overview

The xHook Java API provides a convenient bridge to the native implementation through JNI (Java Native Interface). It allows Android applications to hook native functions without writing C/C++ code, making it accessible to developers who primarily work with Java or Kotlin.

```mermaid
flowchart TD
    subgraph "Application Layer"
        A["Android Application"]
    end
    
    subgraph "Java API Layer"
        B["XHook Java Singleton"]
        C["NativeHandler JNI Bridge"]
    end
    
    subgraph "Native Implementation"
        D["xhook C API"]
        E["Core Hooking Logic"]
    end
    
    A -->|"Uses"| B
    B -->|"Delegates to"| C
    C -->|"JNI calls"| D
    D -->|"Implements"| E
```

Sources: [README.md:1-196]()

## API Architecture

The Java API follows a singleton pattern and provides a clean interface to xHook's functionality. It handles the JNI communication with the native library and manages library initialization.

```mermaid
classDiagram
    class XHook {
        -static XHook sInstance
        -boolean mInited
        -Context mContext
        +static XHook getInstance()
        +boolean init(Context context)
        +void register(String pathRegex, String symbol, Object newFunc, Object oldFunc)
        +void ignore(String pathRegex, String symbol)
        +void refresh(boolean async)
        +void clear()
        +void enableDebug(boolean flag)
        +void enableSigSegvProtection(boolean flag)
    }
    
    class NativeHandler {
        -native int nativeRefresh(boolean async)
        -native void nativeClear()
        -native void nativeEnableDebug(boolean flag)
        -native void nativeEnableSigSegvProtection(boolean flag)
        -native int nativeRegister(String pathRegex, String symbol, Object newFunc, Object oldFunc)
        -native int nativeIgnore(String pathRegex, String symbol)
    }
    
    XHook --> NativeHandler : uses
```

Sources: [README.md:52-129]()

## Core API Methods

The Java API provides equivalent functionality to the native C API, with methods that correspond to the native functions documented in the README.

### Initialization

Before using xHook, you must initialize it with an Android Context:

```java
XHook.getInstance().init(context);
```

### Function Registration

To register a hook for a native function:

```java
XHook.getInstance().register(pathRegex, symbol, newFunc, oldFunc);
```

Parameters:
- `pathRegex`: Regular expression to match library pathnames
- `symbol`: Function name to hook
- `newFunc`: Replacement function (via reflection)
- `oldFunc`: Reference to store original function (via reflection)

### Ignoring Functions

To ignore previously registered hooks:

```java
XHook.getInstance().ignore(pathRegex, symbol);
```

### Activating Hooks

To refresh and activate registered hooks:

```java
XHook.getInstance().refresh(async);
```

The `async` parameter determines whether hooks are applied asynchronously (true) or synchronously (false).

### Clearing Hooks

To clear all hook information:

```java
XHook.getInstance().clear();
```

### Debug Configuration

To enable or disable debug logging:

```java
XHook.getInstance().enableDebug(true|false);
```

### Segmentation Fault Protection

To enable or disable segmentation fault protection:

```java
XHook.getInstance().enableSigSegvProtection(true|false);
```

Sources: [README.md:52-129]()

## Usage Workflow

The typical workflow for using the xHook Java API follows these steps:

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant XHook as "XHook Java API"
    participant Native as "Native xHook Library"
    participant Target as "Target Libraries"
    
    Note over App: Application startup
    App->>XHook: getInstance()
    App->>XHook: init(context)
    XHook->>Native: Load native library
    
    Note over App: Hook registration
    App->>XHook: register(pathRegex, symbol, newFunc, oldFunc)
    XHook->>Native: nativeRegister()
    
    Note over App: Optional: ignore specific hooks
    App->>XHook: ignore(pathRegex, symbol)
    XHook->>Native: nativeIgnore()
    
    Note over App: Activate hooks
    App->>XHook: refresh(async)
    XHook->>Native: nativeRefresh(async)
    Native->>Target: Modify GOT/PLT entries
    
    Note over App: Later: target function is called
    Target-->>Native: Intercept via hook
    Native-->>App: Execute replacement function
```

Sources: [README.md:87-91](), [README.md:133-178]()

## Example Usage

Here's an example of how to use the xHook Java API to hook memory allocation functions:

```java
// Initialize xHook
XHook.getInstance().init(context);

// Register hooks for memory functions
XHook.getInstance().register(".*\\.so$", "malloc", MyNativeHooks.class.getMethod("myMalloc", long.class), null);
XHook.getInstance().register(".*\\.so$", "free", MyNativeHooks.class.getMethod("myFree", long.class), null);

// Enable debug for development
XHook.getInstance().enableDebug(BuildConfig.DEBUG);

// Enable segfault protection for production
XHook.getInstance().enableSigSegvProtection(!BuildConfig.DEBUG);

// Activate hooks asynchronously
XHook.getInstance().refresh(true);
```

The `MyNativeHooks` class would need to define the replacement functions using JNI:

```java
public class MyNativeHooks {
    // Native methods implemented in C/C++
    public static native long myMalloc(long size);
    public static native void myFree(long ptr);
}
```

Sources: [README.md:136-141](), [README.md:176-177]()

## Threading Considerations

When using the Java API, be aware of these threading implications:

1. **Initialization** - The `init()` method should be called early in your application lifecycle, typically in `Application.onCreate()`.

2. **Refresh Mode** - The `refresh(boolean async)` method offers two modes:
   - Synchronous (`false`): Blocks the calling thread until hooking is complete
   - Asynchronous (`true`): Performs hooking in a background thread, returning immediately

3. **Thread Safety** - The XHook singleton is thread-safe and can be called from multiple threads.

## Best Practices

1. **Initialize Early**: Call `init()` as early as possible in your application lifecycle.

2. **Debug vs Production**: Enable debug mode for development but disable it for production builds:
   ```java
   XHook.getInstance().enableDebug(BuildConfig.DEBUG);
   ```

3. **Segmentation Fault Protection**: Enable segmentation fault protection for production builds to prevent crashes:
   ```java
   XHook.getInstance().enableSigSegvProtection(!BuildConfig.DEBUG);
   ```

4. **Resource Usage**: If you're done with hooking and want to free resources, call `clear()`:
   ```java
   XHook.getInstance().clear();
   ```

5. **Regular Expressions**: Use specific regular expressions to target only the libraries you need to hook, rather than using `.*` which matches everything.

Sources: [README.md:115-129]()

## Limitations

1. The Java API is a wrapper around the native implementation and inherits the same limitations.

2. For complex hooking scenarios or detailed control, you may need to use the Native API directly.

3. While the Java API makes hooking accessible, understanding the underlying PLT hooking mechanism (see [PLT Hooking on Android](#2.1)) is still important for effective use.

4. The API can only hook functions exported by shared libraries, not inline functions or static functions.

Sources: [README.md:15-29]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java](xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java)

</details>



This page provides practical examples and patterns for using xHook in various Android application scenarios. Here you'll find common use cases, integration patterns, and code examples to help you effectively implement PLT hooking in your projects. For background information on PLT hooking concepts, see [Core Concepts](#2) and for complete API documentation, see [API Documentation](#4).

## Overview of xHook Usage Flow

The typical usage pattern of xHook follows a consistent flow from initialization to hook execution:

```mermaid
flowchart TD
    subgraph "1. Initialization"
        A["Loading xHook library"] --> B["Initialize xHook"]
    end
    
    subgraph "2. Hook Registration"
        C["Register hooks using regex patterns"] --> D["Optional: Ignore specific hooks"]
    end
    
    subgraph "3. Hook Activation"
        E["Perform refresh (sync/async)"] --> F["Load target libraries"]
        F --> G["Optional: Periodic refresh"]
    end
    
    subgraph "4. Optional Configuration"
        H["Enable/disable debug logging"] 
        I["Enable/disable SIGSEGV protection"]
    end
    
    B --> C
    D --> E
    G --> E
    B --> H
    B --> I
```

Sources: [README.md:52-130](), [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

## Basic Usage

### Initialization

The first step in using xHook is to initialize the library:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "XHook.java"
    participant Native as "NativeHandler.java"
    participant Lib as "libxhook.so"
    
    App->>XHook: "getInstance()"
    App->>XHook: "init(context)"
    XHook->>XHook: "System.loadLibrary('xhook')"
    XHook-->>App: "return inited status"
    App->>XHook: "Optional: enableDebug(boolean)"
    XHook->>Native: "enableDebug(boolean)"
    Native->>Lib: "native call"
    App->>XHook: "Optional: enableSigSegvProtection(boolean)"
    XHook->>Native: "enableSigSegvProtection(boolean)"
    Native->>Lib: "native call"
```

Example initialization code:

```java
// Initialize xHook
com.qiyi.xhook.XHook.getInstance().init(context);
if(!com.qiyi.xhook.XHook.getInstance().isInited()) {
    // Handle initialization failure
    return;
}

// Optional: Enable debug logging
com.qiyi.xhook.XHook.getInstance().enableDebug(true);

// Optional: Disable segmentation fault protection (enabled by default)
com.qiyi.xhook.XHook.getInstance().enableSigSegvProtection(false);
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-20](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:25-120]()

### Registering Hooks

After initialization, you need to register the functions you want to hook:

```java
// Native code example
xhook_register("libpattern.so", "function_name", replacement_function, &original_function);
```

The registration is typically done in a native module via JNI. The first parameter is a regular expression matching the library pathname, the second is the function symbol name, the third is your replacement function, and the fourth is an optional pointer to store the original function address.

Sources: [README.md:58-63]()

### Hook Activation

To activate the registered hooks, you need to call the `refresh` method:

```java
// Sync mode (blocking call)
com.qiyi.xhook.XHook.getInstance().refresh(false);

// Async mode (non-blocking call)
com.qiyi.xhook.XHook.getInstance().refresh(true);
```

For libraries loaded after the initial hook activation, you may need to call `refresh` again. A common pattern is to periodically refresh in a background thread:

```java
new Thread(new Runnable() {
    @Override
    public void run() {
        while(true) {
            com.qiyi.xhook.XHook.getInstance().refresh(true);
            try {
                Thread.sleep(5000);
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }
}).start();
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:27-59](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:58-70]()

## Common Use Cases

### Memory Leak Detection

One common use case is detecting memory leaks by hooking memory allocation and deallocation functions:

```mermaid
flowchart LR
    subgraph "Original Flow"
        A1["App code"] -->|"malloc()"| B1["libc.so:malloc"]
        A2["App code"] -->|"free()"| B2["libc.so:free"]
    end
    
    subgraph "Hooked Flow"
        C1["App code"] -->|"malloc()"| D1["my_malloc()"]
        D1 -->|"Track allocation"| E1["Memory Tracker"]
        D1 -->|"Call original"| F1["libc.so:malloc"]
        
        C2["App code"] -->|"free()"| D2["my_free()"]
        D2 -->|"Track deallocation"| E2["Memory Tracker"]
        D2 -->|"Call original"| F2["libc.so:free"]
    end
```

Native code example:

```c
// Hook registration
xhook_register(".*\\.so$", "malloc",  my_malloc,  NULL);
xhook_register(".*\\.so$", "calloc",  my_calloc,  NULL);
xhook_register(".*\\.so$", "realloc", my_realloc, NULL);
xhook_register(".*\\.so$", "free",    my_free,    NULL);

// Implementation example of hooked function
void* my_malloc(size_t size) {
    void* ptr = original_malloc(size);
    // Track allocation
    track_memory_allocation(ptr, size);
    return ptr;
}
```

Sources: [README.md:136-140]()

### Network Traffic Monitoring

You can monitor network activity by hooking socket-related functions:

```c
// Hook registration
xhook_register(".*\\.so$", "getaddrinfo", my_getaddrinfo, NULL);
xhook_register(".*\\.so$", "socket",      my_socket,      NULL);
xhook_register(".*\\.so$", "setsockopt",  my_setsockopt,  NULL);
xhook_register(".*\\.so$", "bind",        my_bind,        NULL);
xhook_register(".*\\.so$", "listen",      my_listen,      NULL);
xhook_register(".*\\.so$", "connect",     my_connect,     NULL);
xhook_register(".*\\.so$", "shutdown",    my_shutdown,    NULL);
xhook_register(".*\\.so$", "close",       my_close,       NULL);
```

This approach allows you to:
- Log all network connections
- Collect metrics on network performance
- Detect security issues in network communication
- Implement custom network policies

Sources: [README.md:143-150]()

### Android Logging Interception

You can intercept Android logging functions to:
- Filter logs
- Save logs to a local file
- Modify log content
- Analyze application behavior

```c
// Hook registration
xhook_register(".*\\.so$", "__android_log_write",  my_log_write,  NULL);
xhook_register(".*\\.so$", "__android_log_print",  my_log_print,  NULL);
xhook_register(".*\\.so$", "__android_log_vprint", my_log_vprint, NULL);
xhook_register(".*\\.so$", "__android_log_assert", my_log_assert, NULL);
```

Sources: [README.md:153-156]()

### System Function Tracking

You can track system functions while ignoring specific libraries:

```c
// Hook registration
xhook_register("^/system/.*$", "mmap",   my_mmap,   NULL);
xhook_register("^/vendor/.*$", "munmap", my_munmap, NULL);

// Ignore specific libraries
xhook_ignore(".*/linker$",   "mmap");
xhook_ignore(".*/linker$",   "munmap");
xhook_ignore(".*/linker64$", "mmap");
xhook_ignore(".*/linker64$", "munmap");
```

Sources: [README.md:159-164]()

### Security Applications

xHook can be used for security purposes:

```c
// Defense against potential injection attacks
xhook_register(".*com\\.hacker.*\\.so$", "malloc", my_malloc_always_return_NULL, NULL);
xhook_register(".*/libhacker\\.so$", "connect", my_connect_with_recorder, NULL);
```

Sources: [README.md:167-168]()

### Bug Fixes for Third-party Libraries

You can fix bugs in third-party libraries by replacing problematic functions:

```c
// Fix buggy function in vendor library
xhook_register(".*some_vendor.*/libvictim\\.so$", "bad_func", my_nice_func, NULL);
```

Sources: [README.md:171]()

## Advanced Usage Patterns

### Combining Multiple Hook Types

You can combine different hook types in a single application:

```mermaid
flowchart TD
    A["Application Initialization"] --> B["Initialize xHook"]
    B --> C1["Register memory hooks"]
    B --> C2["Register network hooks"]
    B --> C3["Register custom hooks"]
    C1 --> D["Refresh hooks (sync)"]
    C2 --> D
    C3 --> D
    D --> E["Load target libraries"]
    E --> F["Start background refresh thread"]
    F -->|"Periodically"| G["Refresh hooks (async)"]
```

### Selective Library Hooking

You can be selective about which libraries to hook using regular expressions:

```c
// Hook all .so files
xhook_register(".*\\.so$", "function", my_function, NULL);

// Hook only system libraries
xhook_register("^/system/.*\\.so$", "function", my_function, NULL);

// Hook only a specific library
xhook_register("^/data/app/.*myapp.*/lib/arm/libspecific\\.so$", "function", my_function, NULL);
```

### Ignoring Libraries

You can choose to ignore all hooks for certain libraries:

```c
// Ignore WebView Chromium library
xhook_ignore(".*/libwebviewchromium.so$", NULL);
```

This is particularly useful for large libraries or libraries that might be incompatible with your hooking approach.

Sources: [README.md:174]()

## Best Practices

1. **Initialize Early**: Initialize xHook as early as possible in your application lifecycle.

2. **Refresh Strategically**: Call `refresh` at appropriate times:
   - After initial hook registration
   - After loading new libraries
   - Periodically in a background thread

3. **Debug Mode Management**:
   - Enable debug mode during development: `enableDebug(true)`
   - Disable debug mode in production for better performance

4. **SIGSEGV Protection**:
   - Keep SIGSEGV protection enabled in production: `enableSigSegvProtection(true)`
   - Disable it during debugging to catch coding issues: `enableSigSegvProtection(false)`

5. **Memory Management**:
   - Call `clear()` after completing your hook operations to free memory
   - Be cautious with hook patterns that affect a large number of libraries

6. **Regular Expression Usage**:
   - Use precise regular expressions to limit scope
   - Remember that xHook only supports POSIX Basic Regular Expressions (BRE)

Sources: [README.md:89-130](), [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:25-120]()

## Complete Integration Example

Below is a complete integration example showing the typical usage flow of xHook in an Android application:

```mermaid
sequenceDiagram
    participant App as "MainActivity"
    participant XHook as "XHook.getInstance()"
    participant BizLib as "Business Library"
    participant TargetLib as "Target Library"
    
    App->>XHook: "init(context)"
    Note over XHook: Loads libxhook.so
    XHook-->>App: "return initialization status"
    
    App->>XHook: "enableDebug(true/false)"
    App->>XHook: "enableSigSegvProtection(true/false)"
    
    App->>BizLib: "init()"
    Note over BizLib: Registers hook points
    Note over BizLib: via native JNI calls to xhook_register
    
    App->>XHook: "refresh(false)"
    Note over XHook: Synchronously applies hooks
    
    App->>TargetLib: "init()"
    Note over TargetLib: Target functions now hooked
    
    App->>TargetLib: "start()"
    Note over TargetLib: Hooked functions execute
    
    App->>XHook: "refresh(false)"
    Note over XHook: Refresh again for newly loaded libraries
    
    App->>App: "Create background refresh thread"
    loop Every 5 seconds
        App->>XHook: "refresh(true)"
        Note over XHook: Asynchronously applies hooks
    end
```

This example reflects the integration pattern shown in [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]() and demonstrates a complete implementation of xHook in a real application scenario.

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

For more specific use cases and examples, refer to [Basic Usage](#5.1) and [Advanced Examples](#5.2).

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libbiz/jni/biz.c](libbiz/jni/biz.c)
- [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java](xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/NativeHandler.java)
- [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java](xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java)

</details>



This page provides a step-by-step guide for implementing basic function hooking with xHook. It covers the fundamental operations including setup, initialization, hook registration, and refresh operations. For more complex hooking scenarios, see [Advanced Examples](#5.2).

## Setup and Initialization

Before using xHook, you need to initialize the library in your Android application. The initialization process involves loading the native library and setting up the hook environment.

```mermaid
flowchart TD
    A["Application Start"] --> B["Load xHook Library"]
    B --> C["Initialize xHook"]
    C --> D{{"Is Initialization
    Successful?"}}
    D -->|"Yes"| E["Configure Options (Optional)"]
    D -->|"No"| F["Handle Error"]
    E --> G["Ready for Hook Registration"]

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-20](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:34-52]()

### Java API Initialization

To initialize xHook in your Android application:

1. Get the XHook singleton instance
2. Call the `init()` method with your application context
3. Verify initialization was successful

```java
// Load and initialize xHook
com.qiyi.xhook.XHook.getInstance().init(this.getApplicationContext());
if(!com.qiyi.xhook.XHook.getInstance().isInited()) {
    // Handle initialization failure
    return;
}
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-18]()

### Optional Configuration

After initialization, you can configure additional options:

```java
// Enable debug logging (disabled by default)
com.qiyi.xhook.XHook.getInstance().enableDebug(true);

// Disable segmentation fault protection (enabled by default)
com.qiyi.xhook.XHook.getInstance().enableSigSegvProtection(false);
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:19-20](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:92-120]()

## Registering Hooks

After initialization, you need to register function hooks. This is typically done in a native library that you load from your Java code.

### Hook Registration in Native Code

Use the `xhook_register` function to register a hook. This function takes four parameters:

1. `pathname_regex`: Regular expression pattern to match the target library path
2. `symbol`: Function name to hook
3. `new_func`: Replacement function pointer
4. `old_func`: Pointer to store the original function (can be NULL)

```mermaid
flowchart LR
    A["Original Function"] -->|"Symbol name"| B["xhook_register()"]
    C["Replacement Function"] --> B
    D["Library Path Regex"] --> B
    B --> E["Registered Hook"]

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [libbiz/jni/biz.c:41-43]()

Example from the sample code:

```c
// Hook __android_log_print in system libraries
xhook_register("^/system/.*\\.so$", "__android_log_print", my_system_log_print, NULL);

// Hook __android_log_print in vendor libraries
xhook_register("^/vendor/.*\\.so$", "__android_log_print", my_system_log_print, NULL);

// Hook __android_log_print in libtest.so
xhook_register(".*/libtest\\.so$", "__android_log_print", my_libtest_log_print, NULL);
```

Sources: [libbiz/jni/biz.c:41-43]()

### Ignoring Specific Hooks

You can ignore hooks for specific libraries or functions using the `xhook_ignore` function:

```c
// Ignore __android_log_print in liblog.so
xhook_ignore(".*/liblog\\.so$", "__android_log_print");

// Ignore all hooks in libjavacore.so
xhook_ignore(".*/libjavacore\\.so$", NULL);
```

Sources: [libbiz/jni/biz.c:46-47]()

## Applying Hooks

After registering hooks, you need to refresh xHook to apply them. This should be done after loading the target libraries that contain the functions you want to hook.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "XHook Library"
    participant BizLib as "Business Library"
    participant TargetLib as "Target Library"
    
    App->>XHook: init()
    App->>BizLib: load & init()
    BizLib->>XHook: xhook_register()
    App->>XHook: refresh(false) - Sync mode
    App->>TargetLib: load & use
    TargetLib-->>XHook: Function calls intercepted
    App->>XHook: refresh(false) - Ensure all hooks applied
    
    Note over App,XHook: Optional background refresh
    
    App->>XHook: refresh(true) - Async mode
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:22-59]()

### Refresh Modes

xHook supports two refresh modes:

1. **Synchronous mode** (`refresh(false)`): Blocks until all hooks are applied
2. **Asynchronous mode** (`refresh(true)`): Applies hooks in a background thread

Example usage:

```java
// Synchronous refresh
com.qiyi.xhook.XHook.getInstance().refresh(false);

// Asynchronous refresh (in a background thread)
new Thread(new Runnable() {
    @Override
    public void run() {
        while(true) {
            com.qiyi.xhook.XHook.getInstance().refresh(true);
            try {
                Thread.sleep(5000); // Refresh every 5 seconds
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }
}).start();
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:27-59](), [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:59-70]()

## Common Usage Pattern

A typical usage pattern for xHook involves the following steps:

```mermaid
flowchart TD
    A["Initialize xHook"] --> B["Load Business Library<br/>(registers hooks)"]
    B --> C["Refresh xHook (sync)"]
    C --> D["Load Target Library<br/>(with functions to hook)"]
    D --> E["Use Target Library<br/>(functions now hooked)"]
    E --> F["Refresh xHook again<br/>(ensure all hooks applied)"]
    F --> G["Start background refresh<br/>(optional)"]

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

## Complete Usage Example

Here's a complete example showing the basic usage flow:

```java
// 1. Initialize xHook
com.qiyi.xhook.XHook.getInstance().init(this.getApplicationContext());
if(!com.qiyi.xhook.XHook.getInstance().isInited()) {
    return;
}

// Optional: Configure xHook
// com.qiyi.xhook.XHook.getInstance().enableDebug(true);
// com.qiyi.xhook.XHook.getInstance().enableSigSegvProtection(false);

// 2. Load and run your business library (registers hook points)
com.qiyi.biz.Biz.getInstance().init();
com.qiyi.biz.Biz.getInstance().start();

// 3. Refresh xHook to apply hooks
com.qiyi.xhook.XHook.getInstance().refresh(false);

// 4. Load and run the target library (whose functions will be hooked)
com.qiyi.test.Test.getInstance().init();
com.qiyi.test.Test.getInstance().start();

// 5. Refresh xHook again
com.qiyi.xhook.XHook.getInstance().refresh(false);

// 6. Optional: Start a background thread for periodic refreshing
// Useful after dynamically loading libraries with System.loadLibrary() or System.load()
new Thread(new Runnable() {
    @Override
    public void run() {
        while(true) {
            com.qiyi.xhook.XHook.getInstance().refresh(true);
            try {
                Thread.sleep(5000);
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
        }
    }
}).start();
```

Sources: [xhookwrapper/app/src/main/java/com/qiyi/xhookwrapper/MainActivity.java:14-59]()

## Hook Management

### Clearing Hooks

To clear all registered hooks and caches:

```java
com.qiyi.xhook.XHook.getInstance().clear();
```

Sources: [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:75-86]()

### API Summary

The following table summarizes the core methods in the XHook Java API:

| Method | Description |
|--------|-------------|
| `getInstance()` | Get the XHook singleton instance |
| `isInited()` | Check if XHook is initialized |
| `init(Context)` | Initialize XHook |
| `refresh(boolean)` | Apply hooks (true = async, false = sync) |
| `clear()` | Clear all hooks and caches |
| `enableDebug(boolean)` | Enable/disable debug logging |
| `enableSigSegvProtection(boolean)` | Enable/disable segmentation fault protection |

Sources: [xhookwrapper/xhook/src/main/java/com/qiyi/xhook/XHook.java:14-120]()

## PLT Hooking Mechanism

The following diagram illustrates how xHook intercepts function calls by modifying the Global Offset Table (GOT) entries:

```mermaid
flowchart LR
    subgraph "Before Hooking"
        A1["Application Code"] -->|"Call __android_log_print()"| B1["PLT Entry"]
        B1 -->|"Jump via GOT"| C1["GOT Entry"]
        C1 -->|"Points to"| D1["Original __android_log_print()"]
    end
    
    subgraph "After Hooking"
        A2["Application Code"] -->|"Call __android_log_print()"| B2["PLT Entry"]
        B2 -->|"Jump via GOT"| C2["GOT Entry"]
        C2 -->|"Points to"| D2["my_system_log_print()"]
        D2 -->|"Optional call to original"| E2["Original __android_log_print()"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [libbiz/jni/biz.c:8-34]()

For more detailed information about the PLT hooking mechanism, see [PLT Hooking on Android](#2.1).

---

# Page: Advanced Examples

# Advanced Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview/android_plt_hook_overview.zh-CN.md](docs/overview/android_plt_hook_overview.zh-CN.md)
- [docs/overview/code/main/jni/main.c](docs/overview/code/main/jni/main.c)
- [libbiz/jni/biz.c](libbiz/jni/biz.c)

</details>



This document provides advanced usage scenarios for xHook, demonstrating sophisticated PLT hooking techniques beyond basic implementations. It covers complex hooking patterns, real-world applications, and best practices for production environments.

For basic hooking techniques and fundamental concepts, see [Basic Usage](#5.1).

## Selective Hooking with Regular Expressions

One of xHook's most powerful features is its ability to selectively hook functions from specific libraries using regex patterns, allowing precise targeting of functions in certain libraries while ignoring others.

**Selective Library Hooking Pattern**

```mermaid
flowchart TD
    A["Application Code"] --> B["xhook_register()"]
    B -->|"^/system/.*\\.so$"| C["System Libraries"]
    B -->|".*/libtest\\.so$"| D["Specific Library"]
    B -->|"^/vendor/.*\\.so$"| E["Vendor Libraries"]
    
    C -->|"__android_log_print"| F["my_system_log_print()"]
    D -->|"__android_log_print"| G["my_libtest_log_print()"]
    E -->|"__android_log_print"| F
    
    H["xhook_ignore()"] -->|".*/liblog\\.so$"| I["Ignored Library"]
```

The example in `libbiz/jni/biz.c` demonstrates selective hooking of `__android_log_print` across different library categories:

```
xhook_register("^/system/.*\\.so$", "__android_log_print", my_system_log_print, NULL);
xhook_register("^/vendor/.*\\.so$", "__android_log_print", my_system_log_print, NULL);
xhook_register(".*/libtest\\.so$", "__android_log_print", my_libtest_log_print, NULL);
```

This pattern allows you to:
1. Target system libraries with one implementation
2. Target vendor libraries with the same implementation
3. Provide a different implementation for a specific library

Sources: [libbiz/jni/biz.c:41-43]()

### Ignoring Specific Libraries

The `xhook_ignore` function enables excluding libraries from hooking, useful when you want to hook a function in many libraries but exclude specific ones:

```
// Ignore this specific function in liblog.so
xhook_ignore(".*/liblog\\.so$", "__android_log_print");

// Ignore all hooks in this library
xhook_ignore(".*/libjavacore\\.so$", NULL);
```

When you pass `NULL` as the second parameter to `xhook_ignore`, all hooks for the specified library are ignored.

Sources: [libbiz/jni/biz.c:46-47]()

## Custom Hook Callbacks

Advanced hooking often requires sophisticated replacement functions that extend beyond simple interception.

**Hook Execution Flow**

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Lib as "Library (libtest.so)"
    participant Hook as "xHook Replacement Function"
    participant Orig as "Original Function"
    
    App->>Lib: Call function
    Lib->>Hook: PLT redirect
    Hook->>Hook: Add custom behavior
    Hook->>Orig: Call original function
    Orig->>Hook: Return result
    Hook->>Hook: Modify result (optional)
    Hook->>Lib: Return (modified) result
    Lib->>App: Return result
```

### Logging Interception Example

The following example from `libbiz/jni/biz.c` shows a custom replacement for `__android_log_print` that adds context information:

```
static int my_system_log_print(int prio, const char* tag, const char* fmt, ...)
{
    va_list ap;
    char buf[1024];
    int r;
    
    // Add a wrapper around the original tag and format
    snprintf(buf, sizeof(buf), "[%s] %s", (NULL == tag ? "" : tag), (NULL == fmt ? "" : fmt));

    // Call the original function with modified parameters
    va_start(ap, fmt);
    r = __android_log_vprint(prio, "xhook_system", buf, ap);
    va_end(ap);
    return r;
}
```

This replacement function:
1. Takes the same parameters as the original function
2. Adds a prefix to the log message
3. Changes the log tag to indicate it was intercepted
4. Preserves the original function's return value

Sources: [libbiz/jni/biz.c:8-20]()

### Memory Allocation Monitoring Example

The example from `docs/overview/code/main/jni/main.c` demonstrates hooking the `malloc` function to log allocation sizes:

```
void *my_malloc(size_t size)
{
    printf("%zu bytes memory are allocated by libtest.so\n", size);
    return malloc(size);
}
```

This simple hook logs the allocation size before calling the original `malloc` function, which can be expanded to build sophisticated memory tracking systems.

Sources: [docs/overview/code/main/jni/main.c:11-15]()

## Multi-library Hooking Techniques

xHook allows applying hooks across multiple libraries with a single operation pattern, useful for system-wide monitoring.

**Multi-library Hooking Process**

```mermaid
graph TD
    subgraph "Registration Phase"
        A["xhook_register()"] -->|"Library Pattern 1"| B["Hook Registry"]
        A -->|"Library Pattern 2"| B
        A -->|"Library Pattern 3"| B
    end
    
    subgraph "Refresh Phase"
        B --> C["xhook_refresh()"]
        C --> D["Process Memory Map"]
        D --> E["Find Matching Libraries"]
        E --> F["Apply Hooks"]
    end
    
    subgraph "Execution Phase"
        F --> G["Original Function Call"]
        G --> H["Replacement Function"]
        H --> I["Original Function"]
        I --> H
        H --> G
    end
```

### Same Function Different Behaviors

The example in `libbiz/jni/biz.c` demonstrates hooking `__android_log_print` across multiple libraries with different behaviors:

```
// Different behavior for system libraries
xhook_register("^/system/.*\\.so$", "__android_log_print", my_system_log_print, NULL);

// Different behavior for a specific library
xhook_register(".*/libtest\\.so$", "__android_log_print", my_libtest_log_print, NULL);
```

This approach allows you to:
1. Apply consistent hooks across categories of libraries
2. Specialize behavior for specific libraries
3. Maintain a cleaner codebase by centralizing hook registration

Sources: [libbiz/jni/biz.c:41-43]()

## Manual Hooking Implementation

While xHook provides a high-level API, understanding the underlying mechanism is valuable. The example in `docs/overview/code/main/jni/main.c` demonstrates a manual hook implementation.

**Manual Hooking Process**

```mermaid
flowchart TD
    A["Find Library Base Address"] --> B["Calculate Target GOT Address"]
    B --> C["Change Memory Protection"]
    C --> D["Replace Function Pointer"]
    D --> E["Clear Instruction Cache"]
    
    subgraph "Memory Operations"
        C
        D
        E
    end
```

The manual implementation involves several steps:

1. **Finding the library base address**: Parse `/proc/self/maps` to locate the base address of the target library.
2. **Calculating the target address**: Add the known offset of the GOT entry to the base address.
3. **Changing memory protection**: Use `mprotect()` to make the memory page writable.
4. **Replacing the function pointer**: Write the new function address to the GOT entry.
5. **Clearing the instruction cache**: Use `__builtin___clear_cache()` to ensure the processor sees the changes.

Sources: [docs/overview/code/main/jni/main.c:17-46]()

## Advanced Hook Management

Proper hook management is crucial for stable applications. This section covers best practices for registering, refreshing, and clearing hooks.

### Refresh Strategies

xHook provides both synchronous and asynchronous refresh options:

```
// Synchronous refresh (blocks until hooks are applied)
xhook_refresh(0);

// Asynchronous refresh (runs in a background thread)
xhook_refresh(1);
```

For applications where UI responsiveness is critical, asynchronous refreshing prevents blocking the main thread.

### Hook Cleanup and Debugging

When hooks are no longer needed, they should be cleared to prevent potential issues:

```
// Clear all registered hooks
xhook_clear();

// Enable debug logging during development
xhook_enable_debug(1);
```

Debug logs provide detailed information about the hooking process, including which libraries are being examined, which functions are being hooked, and any errors that occur.

## Error Handling and Safety Mechanisms

Hooking is a sensitive operation that can cause crashes if not handled properly. xHook provides safety mechanisms to prevent crashes.

**Segmentation Fault Protection Mechanism**

```mermaid
sequenceDiagram
    participant App as "Application"
    participant xHook as "xHook Library"
    participant Handler as "Signal Handler"
    participant OS as "Operating System"
    
    App->>xHook: xhook_enable_sigsegv_protection(1)
    xHook->>Handler: Register SIGSEGV handler
    xHook->>xHook: Set protection flag
    App->>xHook: xhook_refresh(0)
    
    xHook->>xHook: Begin hooking process
    
    alt Memory access error occurs
        OS->>Handler: Send SIGSEGV signal
        Handler->>Handler: Check if in protected code
        Handler->>xHook: Jump back to safe point
        xHook->>App: Continue execution
    else No errors
        xHook->>App: Return successful hooks count
    end
```

### Segmentation Fault Protection

xHook provides built-in protection against segmentation faults that might occur during hooking:

```
// Enable segmentation fault protection
xhook_enable_sigsegv_protection(1);
```

This protection mechanism:
1. Registers a custom signal handler for SIGSEGV signals
2. When a segmentation fault occurs during hooking, the handler catches it
3. Execution continues from a predetermined safe point
4. The problematic hooking operation is skipped

This is particularly important in production environments where stability is critical.

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:720-744]()

## Real-world Applications

This section provides examples of real-world applications of xHook based on the provided code files.

### System-wide Logging Enhancement

The example in `libbiz/jni/biz.c` demonstrates enhancing system logging to include additional context:

```
xhook_register("^/system/.*\\.so$", "__android_log_print", my_system_log_print, NULL);
xhook_register("^/vendor/.*\\.so$", "__android_log_print", my_system_log_print, NULL);
```

This approach enables:
1. Centralized log collection from system libraries
2. Adding metadata to logs (timestamps, source information)
3. Redirecting logs to custom destinations

Sources: [libbiz/jni/biz.c:41-42]()

### Memory Leak Detection Framework

Building on the simple `malloc` hook example, you can create a complete memory leak detection system by:

1. Hooking all memory allocation functions (`malloc`, `calloc`, `realloc`)
2. Hooking all memory deallocation functions (`free`)
3. Recording allocation details including size, stack trace, and timestamp
4. Tracking which allocations haven't been freed
5. Periodically reporting memory leaks

This can be implemented with multiple coordinated hooks:

```
// Setup hooks for all memory functions
xhook_register(".*\\.so$", "malloc", my_malloc_tracker, NULL);
xhook_register(".*\\.so$", "calloc", my_calloc_tracker, NULL);
xhook_register(".*\\.so$", "realloc", my_realloc_tracker, NULL);
xhook_register(".*\\.so$", "free", my_free_tracker, NULL);
```

Sources: [docs/overview/code/main/jni/main.c:11-15](), [docs/overview/android_plt_hook_overview.zh-CN.md:95-96]()

## Best Practices Table

| Category | Practice | Description |
|----------|----------|-------------|
| **Performance** | Use specific patterns | Target specific libraries rather than using broad patterns |
|  | Minimize hook count | Hook only the functions you need |
|  | Use asynchronous refreshing | Improve UI responsiveness with `xhook_refresh(1)` |
| **Stability** | Enable segmentation fault protection | Prevent crashes with `xhook_enable_sigsegv_protection(1)` |
|  | Test thoroughly | Verify hooks work across different Android versions |
|  | Clear hooks when not needed | Prevent interference with normal operation |
| **Compatibility** | Handle ABI differences | Be aware of differences between ARM, ARM64, x86 |
|  | Test across Android versions | System libraries may change between versions |
|  | Consider native library loading order | Ensure hooks are refreshed after all libraries are loaded |

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:742-767]()

## Limitations and Alternative Approaches

While PLT hooking is powerful, it has some limitations:

1. **Cannot hook internal function calls**: PLT hooking only works for external function calls through the PLT/GOT mechanism, not for internal calls within the same library.

2. **Compiler optimization impact**: High optimization levels may affect hookability of functions accessed through local function pointers.

3. **Dynamic symbol resolution**: Functions resolved via `dlsym()` at runtime bypass the PLT/GOT mechanism and cannot be hooked this way.

For cases where PLT hooking is insufficient, consider using inline hooking libraries which directly modify the function's machine code.

Sources: [docs/overview/android_plt_hook_overview.zh-CN.md:698-711](), [docs/overview/android_plt_hook_overview.zh-CN.md:749-767]()

---

# Page: Build and Integration

# Build and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [xhookwrapper/build.gradle](xhookwrapper/build.gradle)
- [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](xhookwrapper/gradle/wrapper/gradle-wrapper.properties)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This page documents how to build xHook from source and integrate it into Android projects. For information about using xHook's API after integration, refer to the [API Documentation](#4).

## Prerequisites

Before building xHook, you need the following development tools:

- Android SDK (API level 14 or higher)
- Android NDK
- Gradle 4.10.1 or compatible version
- Git (for cloning the repository)

Sources: [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](), [xhookwrapper/xhook/build.gradle:9-11]()

## Build Configuration

xHook is configured as an Android library with the following specifications:

| Configuration | Value |
|---------------|-------|
| Library Version | 1.2.0 |
| Compile SDK | 29 |
| Build Tools | 29.0.2 |
| Minimum SDK | 14 |
| Target SDK | 29 |
| Java Compatibility | 1.6 |

The native libraries are packaged from the `libs` directory in the source tree.

Sources: [xhookwrapper/xhook/build.gradle:4-16](), [xhookwrapper/xhook/build.gradle:27-31]()

## Build Process

**Build Process Flow**

```mermaid
graph TD
    A["Clone Repository"] --> B["Navigate to xhookwrapper"]
    B --> C["Run ./gradlew :xhook:build"]
    C --> D["Generate xhook-release.aar"]
    
    subgraph "Build Process Steps"
        C --> E["Compile Java (sourceCompatibility 1.6)"]
        C --> F["Include JNI libs from libs/ directory"]
        C --> G["Configure Android SDK (minSdk 14, targetSdk 29)"]
        E --> D
        F --> D
        G --> D
    end
    
    D --> H["AAR Ready for Integration"]
```

Sources: [xhookwrapper/xhook/build.gradle](), [xhookwrapper/build.gradle:3-16]()

### Building from Source

1. Clone the repository:
   ```
   git clone https://github.com/iqiyi/xHook.git
   ```

2. Navigate to the wrapper project:
   ```
   cd xHook/xhookwrapper
   ```

3. Build the library using Gradle:
   ```
   ./gradlew :xhook:build
   ```

4. The built AAR file will be located at:
   ```
   xhook/build/outputs/aar/xhook-release.aar
   ```

Sources: [xhookwrapper/build.gradle](), [xhookwrapper/xhook/build.gradle]()

## Integration Methods

**Integration Flow**

```mermaid
graph TD
    A["Choose Integration Method"] --> B["AAR Library"]
    A --> C["Maven (com.qiyi.xhook:xhook:1.2.0)"]
    A --> D["Source Module"]
    
    B --> E["Add xhook-release.aar to libs/"]
    E --> F["Add implementation(name:'xhook-release',ext:'aar')"]
    
    C --> G["Add implementation 'com.qiyi.xhook:xhook:1.2.0'"]
    
    D --> H["Include in settings.gradle"]
    H --> I["Add implementation project(':xhook')"]
    
    F --> J["Initialize in Application class"]
    G --> J
    I --> J
    
    J --> K["XHook.getInstance().init(context)"]
    K --> L["Register hooks with xhook_register()"]
    L --> M["XHook.getInstance().refresh(async)"]
```

Sources: [xhookwrapper/xhook/build.gradle:32-43]()

### Using the AAR Library

1. Copy the built AAR file to your project's `libs` directory
2. Ensure your app's `build.gradle` includes:
   ```gradle
   repositories {
       flatDir {
           dirs 'libs'
       }
   }
   
   dependencies {
       implementation(name: 'xhook-release', ext: 'aar')
   }
   ```

Sources: [xhookwrapper/xhook/build.gradle:46-48]()

### Using Maven

The xHook library is configured for Maven publication with artifact ID `xhook`, group ID `com.qiyi.xhook`, and version `1.2.0`:

```gradle
dependencies {
    implementation 'com.qiyi.xhook:xhook:1.2.0'
}
```

Sources: [xhookwrapper/xhook/build.gradle:32-43]()

### Including as a Module

1. Add the xHook source to your project
2. In your project's `settings.gradle`:
   ```gradle
   include ':app', ':xhook'
   project(':xhook').projectDir = new File('path/to/xhook/xhookwrapper/xhook')
   ```
3. In your app's `build.gradle`:
   ```gradle
   dependencies {
       implementation project(':xhook')
   }
   ```

Sources: [xhookwrapper/build.gradle:18-23]()

## Project Structure

When integrated, xHook exists as a library layer between your application and the target libraries you wish to hook. The diagram below illustrates how the different components interact.

**xHook Component Architecture**

```mermaid
graph TD
    subgraph "Android Application"
        AppCode["Application Code (MainActivity, etc.)"]
        JNICode["Application JNI Code"]
    end
    
    subgraph "xHook Library Components"
        XHookJava["XHookJava (Singleton Interface)"]
        NativeHandler["NativeHandler (JNI Bridge)"]
        
        subgraph "Native Implementation"
            xh_core["xh_core.c (xh_core_register, xh_core_refresh)"]
            xh_elf["xh_elf.c (xh_elf_init, xh_elf_hook)"]
            xh_util["xh_util.c (Memory & Protection Utils)"]
            xh_log["xh_log.c (Logging Functions)"]
        end
    end
    
    subgraph "Target Libraries"
        SysLibs["System Libraries (libc.so, etc.)"]
        ThirdPartyLibs["Third-party Libraries"]
        AppNativeLibs["App Native Libraries"]
    end
    
    AppCode --> XHookJava
    XHookJava --> NativeHandler
    NativeHandler --> xh_core
    xh_core --> xh_elf
    xh_core --> xh_util
    xh_core --> xh_log
    xh_elf --> xh_util
    xh_util --> xh_log
    xh_core --> SysLibs
    xh_core --> ThirdPartyLibs
    xh_core --> AppNativeLibs
    JNICode --> SysLibs
    JNICode --> ThirdPartyLibs
    JNICode --> AppNativeLibs
```

Sources: (Based on the architectural diagrams provided in the system overview)

## Basic Integration Example

After integrating the xHook library, initialize it in your application:

```java
public class MyApplication extends Application {
    @Override
    public void onCreate() {
        super.onCreate();
        // Initialize xHook
        XHook.getInstance().init(this);
        
        // Register hooks and refresh
        // ...
        
        // Refresh hooks (async or sync)
        XHook.getInstance().refresh(true); // true for async
    }
}
```

For details on registering hooks and using xHook features, refer to [API Documentation](#4).

## Troubleshooting

### Common Integration Issues

| Issue | Solution |
|-------|----------|
| Missing native libraries | Ensure AAR contains all required ABIs in the libs directory |
| Initialization errors | Check that XHook is initialized before registering hooks |
| Hook failures | Verify library paths and hook registration patterns |
| Development branching | For contributions, submit PRs to the `dev` branch, not `master` |

### Branch Management

When contributing to xHook, note the branch management practices:

1. `master` branch - latest (pre-)release branch used for tags
2. `dev` branch - stable development branch where all PRs should be submitted

Sources: [CONTRIBUTING.md:13-26]()

### Build Compatibility

If you encounter build issues, ensure your Gradle version is compatible with the project settings. The project uses Gradle 4.10.1 as specified in the wrapper properties.

Sources: [xhookwrapper/gradle/wrapper/gradle-wrapper.properties]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [xhookwrapper/app/build.gradle](xhookwrapper/app/build.gradle)
- [xhookwrapper/biz/build.gradle](xhookwrapper/biz/build.gradle)
- [xhookwrapper/build.gradle](xhookwrapper/build.gradle)
- [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](xhookwrapper/gradle/wrapper/gradle-wrapper.properties)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This document details the build configuration and setup for the xHook library. It covers the build infrastructure, module organization, and configuration options used in the project. For information about installing pre-built libraries, see [Library Installation](#6.2).

## Overview

xHook uses Gradle as its build system with specific configurations for Android native library development. The build system enables compilation of both Java and native components, manages dependencies, and configures the library for distribution.

```mermaid
flowchart TD
    subgraph "Build System Components"
        A["Top-level Gradle Config"]
        B["xHook Library Module"]
        C["App Demo Module"]
        D["Business Logic Module"]
        E["Gradle Wrapper"]
        
        A -->|"configures"| B
        A -->|"configures"| C
        A -->|"configures"| D
        A -->|"specifies version"| E
        C -->|"depends on"| B
        C -->|"depends on"| D
    end
```

Sources: [xhookwrapper/build.gradle](), [xhookwrapper/xhook/build.gradle](), [xhookwrapper/app/build.gradle](), [xhookwrapper/biz/build.gradle](), [xhookwrapper/gradle/wrapper/gradle-wrapper.properties]()

## Project Structure

The xHook project is organized into multiple Gradle modules:

| Module | Purpose |
|--------|---------|
| xhook  | Core library module containing the xHook implementation |
| app    | Demo application showing usage of the xHook library |
| biz    | Business logic module demonstrating integration with xHook |

Each module has its own build.gradle file with specific configurations. The top-level build.gradle file defines common settings for all modules.

Sources: [xhookwrapper/build.gradle](), [xhookwrapper/xhook/build.gradle](), [xhookwrapper/app/build.gradle](), [xhookwrapper/biz/build.gradle]()

## xHook Library Configuration

The xHook library module contains the core functionality and is defined in its own build.gradle file. Here are the key configurations:

```mermaid
graph LR
    subgraph "xHook Module Build Configuration"
        A["Library Configuration"]
        B["Version Management"]
        C["Native Library Integration"]
        D["Maven Publishing"]
        
        A --> B
        A --> C
        A --> D
    end
```

### Basic Configuration

The xHook library has the following settings:

- Library version: 1.2.0
- Compile SDK: 29 (Android 10)
- Build tools version: 29.0.2
- Minimum SDK: 14 (Android 4.0 Ice Cream Sandwich)
- Target SDK: 29 (Android 10)
- Java compatibility: Java 1.6

Sources: [xhookwrapper/xhook/build.gradle:4-16]()

### Build Types

The library defines both debug and release build types with the following configurations:

```
buildTypes {
    debug {
        minifyEnabled false
        useProguard false
    }
    release {
        minifyEnabled false
        useProguard false
    }
}
```

Both debug and release builds have code minification and ProGuard disabled to ensure the library functions correctly.

Sources: [xhookwrapper/xhook/build.gradle:17-26]()

### Native Library Integration

The xHook library includes native components (JNI libraries) located in the `libs` directory:

```
sourceSets {
    main {
        jniLibs.srcDirs = ['libs']
    }
}
```

This configuration ensures that native libraries are properly included in the final AAR package.

Sources: [xhookwrapper/xhook/build.gradle:27-31]()

### Maven Publishing

The xHook library is configured for distribution through Maven:

```
uploadArchives {
    repositories {
        mavenDeployer {
            repository(url: "") {
                authentication(userName: "", password: "")
            }
            pom.version = "$version"
            pom.artifactId = "xhook"
            pom.groupId = "com.qiyi.xhook"
        }
    }
}
```

This configuration allows the library to be published with the following coordinates:
- Group ID: com.qiyi.xhook
- Artifact ID: xhook
- Version: 1.2.0

Note that the repository URL and authentication credentials are left blank in the source code.

Sources: [xhookwrapper/xhook/build.gradle:32-43]()

## Demo Application Configuration

The demo application is configured to demonstrate the usage of the xHook library:

```mermaid
graph TD
    subgraph "App Module Dependencies"
        A["Application Module"]
        B["xHook Library Module"]
        C["Business Logic Module"]
        D["AndroidX Dependencies"]
        
        A -->|"implements"| B
        A -->|"implements"| C
        A -->|"implements"| D
    end
```

Key settings include:
- Package name: com.qiyi.xhookwrapper
- Minimum SDK: 14 (Android 4.0)
- Target SDK: 29 (Android 10)
- Dependencies: xHook library, business logic module, and AndroidX components

Sources: [xhookwrapper/app/build.gradle]()

## Gradle Version

The project uses Gradle 4.10.1 as specified in the gradle-wrapper.properties file:

```
distributionUrl=https\://services.gradle.org/distributions/gradle-4.10.1-all.zip
```

The Android Gradle Plugin version used is 3.3.2:

```
classpath 'com.android.tools.build:gradle:3.3.2'
```

Sources: [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](), [xhookwrapper/build.gradle:10]()

## Building the Project

To build the xHook library and sample application:

1. Ensure you have Android SDK installed with build tools 29.0.2
2. Clone the repository
3. Open a terminal in the project root directory
4. Run `./gradlew build` to build all modules
5. Run `./gradlew :xhook:assembleRelease` to build only the xHook library

The library AAR file will be generated in `xhook/build/outputs/aar/`.

Sources: [xhookwrapper/build.gradle](), [xhookwrapper/xhook/build.gradle]()

## Branch Management for Development

The xHook project follows a specific branch management strategy for contributions:

- `master` branch - Used for releases; should not receive direct pull requests
- `dev` branch - Stable development branch; all pull requests should target this branch

After the `dev` branch passes internal tests, it is merged to `master` for release.

Sources: [CONTRIBUTING.md:13-27]()

---

# Page: Library Installation

# Library Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install_libs.sh](install_libs.sh)
- [libbiz/jni/Application.mk](libbiz/jni/Application.mk)
- [libtest/jni/Application.mk](libtest/jni/Application.mk)
- [libxhook/jni/Application.mk](libxhook/jni/Application.mk)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This page explains how to install and use pre-built xHook libraries in your Android projects. It covers the installation methods, supported architectures, and project configuration required to properly integrate xHook into your application.

For information about building xHook from source code instead of using pre-built libraries, see the [Build System](#6.1) page.

## Installation Methods

There are two primary methods for installing the xHook library in your Android project: using pre-built binaries or adding it as a Gradle dependency.

### Using Pre-built Binaries

The most straightforward way to install xHook is by using pre-built binaries:

1. Obtain the pre-built `libxhook.so` files for each architecture you need
2. Create the appropriate directory structure in your project
3. Copy the libraries to the correct location

#### Installation Process Flow

```mermaid
flowchart TD
    A["Download libxhook.so files"] --> B["Create libs/ARCH directories"]
    B --> C["Copy .so files to corresponding directories"]
    C --> D["Configure build.gradle jniLibs.srcDirs"]
    D --> E["Build project with xHook integrated"]
```

Sources: [install_libs.sh:1-14]()

#### Directory Structure

The directory structure should follow Android's standard pattern for native libraries:

```
your-app/
├── app/
│   └── libs/
│       ├── armeabi/
│       │   └── libxhook.so
│       ├── armeabi-v7a/
│       │   └── libxhook.so
│       ├── arm64-v8a/
│       │   └── libxhook.so
│       ├── x86/
│       │   └── libxhook.so
│       └── x86_64/
│           └── libxhook.so
```

You can automate this process using a script similar to the provided `install_libs.sh` script, which creates the necessary directory structure and copies the appropriate binary files for each architecture.

### Using Gradle Dependency

If you prefer to use dependency management, you can add xHook as a Gradle dependency. Add the following to your app's `build.gradle` file:

```gradle
dependencies {
    implementation 'com.qiyi.xhook:xhook:1.2.0'
}
```

Based on the build.gradle file provided, xHook version 1.2.0 is available.

Sources: [xhookwrapper/xhook/build.gradle:4](), [xhookwrapper/xhook/build.gradle:46-48]()

## Supported Architectures

xHook supports the following CPU architectures, as defined in the `Application.mk` files:

| Architecture | Description | Target Platform |
|--------------|-------------|----------------|
| armeabi      | Legacy ARM devices | ARM v5TE based |
| armeabi-v7a  | Modern ARM devices | ARM v7-A + HW FPU |
| arm64-v8a    | 64-bit ARM devices | ARMv8-A |
| x86          | 32-bit x86 devices | x86 processors |
| x86_64       | 64-bit x86 devices | x86-64 processors |

It's recommended to include libraries for all architectures to ensure compatibility with a wide range of devices.

Sources: [libxhook/jni/Application.mk:1-2](), [libtest/jni/Application.mk:1-2](), [libbiz/jni/Application.mk:1-2]()

## xHook Library Components and Structure

This diagram shows the key components of the xHook library and how they're organized:

```mermaid
flowchart TD
    subgraph "libxhook.so Components"
        LibXHook["libxhook.so"] --> XHCore["xh_core.c/h"]
        LibXHook --> XHElf["xh_elf.c/h"]
        LibXHook --> XHUtil["xh_util.c/h"]
        LibXHook --> XHLog["xh_log.c/h"]
        XHCore --> CoreRegister["xh_core_register()"]
        XHCore --> CoreRefresh["xh_core_refresh()"]
        XHCore --> CoreClear["xh_core_clear()"]
        XHElf --> ElfInit["xh_elf_init()"]
        XHElf --> ElfHook["xh_elf_hook()"]
        XHUtil --> SetAddrProtect["xh_util_set_addr_protect()"]
        XHUtil --> GetMemProtect["xh_util_get_mem_protect()"]
        XHLog --> LogInfo["XH_LOG_INFO()"]
    end
```

## Project Configuration

After installing the xHook library, you need to configure your project to use it properly.

### Android Studio Project Setup

In your Android Studio project, you need to specify where to find the native libraries. If you're using the pre-built binaries, add the following to your module's `build.gradle`:

```gradle
android {
    // ... other configurations ...
    
    sourceSets {
        main {
            jniLibs.srcDirs = ['libs']
        }
    }
}
```

This configuration is similar to what's shown in `xhookwrapper/xhook/build.gradle`.

Sources: [xhookwrapper/xhook/build.gradle:27-31]()

## Integration Architecture

The following diagram shows how xHook integrates with your Android application:

```mermaid
flowchart LR
    subgraph "Android Application"
        JavaAppCode["Java App Code"] --> XHookJavaAPI["com.qiyi.xhook.XHook (Java API)"]
        XHookJavaAPI --> JNIInterface["JNI Interface"]
        JNIInterface --> LibXHookSo["libxhook.so"]
        LibXHookSo --> XHCoreImpl["xh_core.c implementation"]
        XHCoreImpl --> TargetFunctions["Target Functions"]
    end
    
    subgraph "Installation Files"
        InstallScript["install_libs.sh"] --> CopyLibs["Copy libraries"]
        AppMk["Application.mk"] --> DefineArch["Define target architectures"]
        BuildGradle["build.gradle"] --> ConfigLibrary["Configure library in project"]
    end
    
    CopyLibs --> LibXHookSo
    DefineArch --> LibXHookSo
    ConfigLibrary --> XHookJavaAPI
```

Sources: [install_libs.sh:1-14](), [libxhook/jni/Application.mk:1-2](), [xhookwrapper/xhook/build.gradle:27-31]()

## Verifying Installation

To verify that xHook is correctly installed, you can add a simple test to your application:

```java
import com.qiyi.xhook.XHook;

// ...

if (XHook.getInstance().init(context)) {
    Log.i("XHook", "XHook initialized successfully");
} else {
    Log.e("XHook", "Failed to initialize XHook");
}
```

If the initialization succeeds, the library is correctly installed and ready to use.

## Next Steps

After installing xHook, you can start using it to hook native functions. For basic usage examples, see the [Basic Usage](#5.1) page.

For more advanced scenarios and techniques, refer to the [Advanced Examples](#5.2) page.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [xhookwrapper/build.gradle](xhookwrapper/build.gradle)
- [xhookwrapper/gradle/wrapper/gradle-wrapper.properties](xhookwrapper/gradle/wrapper/gradle-wrapper.properties)

</details>



This page provides comprehensive guidelines for contributing to the xHook project. It outlines the development workflow, coding standards, and procedures for submitting issues and pull requests. For information about building and integrating xHook into your projects, see [Build and Integration](#6).

## Development Workflow

The xHook project follows a specific branch management strategy to maintain code quality and stability.

```mermaid
flowchart TB
    subgraph "Branch Management"
        dev["dev branch<br>(development)"] 
        master["master branch<br>(release)"]
        pr["Pull Requests"]
        tests["Internal Tests"]
        releases["Releases/Tags"]
    end

    pr --> |"Submit PRs to"| dev
    dev --> |"Internal testing"| tests
    tests --> |"Pass"| master
    master --> |"Tagged for"| releases

    style dev fill:white,stroke:black
    style master fill:white,stroke:black
    style pr fill:white,stroke:black
    style tests fill:white,stroke:black
    style releases fill:white,stroke:black
```

The xHook project maintains two main branches:

1. **master branch**: The latest (pre-)release branch used for tags
2. **dev branch**: The stable development branch where all contributions should be submitted

All pull requests should be submitted to the `dev` branch. After internal testing at iQIYI, changes from the `dev` branch are merged into the `master` branch for release.

Sources: [CONTRIBUTING.md:12-27]()

## Reporting Issues

When reporting issues with xHook, follow these guidelines to help maintainers understand and address your concerns efficiently:

1. **Search First**: Check existing issues before creating a new one to avoid duplicates
2. **Clear Description**: Provide a clear, detailed description of the issue
3. **Reproduction Steps**: Include specific instructions to reproduce the problem
4. **Environment Details**: Specify your Android version, device model, and xHook version

Sources: [CONTRIBUTING.md:5-11]()

## Pull Request Process

```mermaid
flowchart LR
    fork["Fork Repository"]
    branch["Create Branch from master"]
    code["Make Code Changes"]
    test["Test Changes"]
    squash["Squash Commits"]
    copyright["Add Copyright Notice"]
    submit["Submit PR to dev branch"]

    fork --> branch
    branch --> code
    code --> test
    test --> copyright
    copyright --> squash
    squash --> submit

    style fork fill:white,stroke:black
    style branch fill:white,stroke:black
    style code fill:white,stroke:black
    style test fill:white,stroke:black
    style squash fill:white,stroke:black
    style copyright fill:white,stroke:black
    style submit fill:white,stroke:black
```

When submitting a pull request to xHook, please ensure the following:

1. **Fork and Branch**: Fork the repository and create your branch from `master`
2. **Copyright Notice**: Add the copyright notice to the top of any new files you've added
3. **Test Your Code**: Thoroughly test your changes to ensure they work as expected
4. **Commit Organization**: Squash all your commits into one meaningful commit with a clear message
5. **Target Branch**: Submit your pull request to the `dev` branch, not `master`

Sources: [CONTRIBUTING.md:29-37]()

## Code Style Guidelines

The xHook project maintains specific code style conventions to ensure consistency across the codebase:

| Aspect | Convention |
|--------|------------|
| Indentation | 4 spaces (no tabs) |
| Naming | Follow existing C code style conventions |
| Line length | Keep reasonable line length for readability |
| Comments | Add comments for complex logic |
| File structure | Maintain consistency with existing files |

Contributors should adhere to these guidelines and follow the C code style already in place throughout the codebase.

Sources: [CONTRIBUTING.md:39-43]()

## Project Structure and Components

Understanding the project's architecture is essential for effective contributions. The following diagram illustrates the main components of xHook that you might work with:

```mermaid
classDiagram
    class xh_core {
        +xh_core_register()
        +xh_core_ignore()
        +xh_core_refresh()
        +xh_core_clear()
        +xh_core_enable_debug()
        +xh_core_enable_sigsegv_protection()
    }
    
    class xh_elf {
        +xh_elf_init()
        +xh_elf_hook()
        +xh_elf_check_elfheader()
    }
    
    class xh_util {
        +xh_util_get_mem_protect()
        +xh_util_set_addr_protect()
        +xh_util_flush_instruction_cache()
    }
    
    class xh_log {
        +XH_LOG_DEBUG()
        +XH_LOG_INFO()
        +XH_LOG_WARN()
        +XH_LOG_ERROR()
    }
    
    class NativeHandler {
        +native int refresh(boolean)
        +native void clear()
        +native void enableDebug(boolean)
        +native void enableSigSegvProtection(boolean)
    }
    
    class XHookJava {
        -boolean inited
        +static getInstance()
        +boolean init(Context)
        +void refresh(boolean)
        +void clear()
        +void enableDebug(boolean)
        +void enableSigSegvProtection(boolean)
    }
    
    xh_core --> xh_elf : uses
    xh_core --> xh_util : uses
    xh_core --> xh_log : uses
    xh_elf --> xh_util : uses
    xh_elf --> xh_log : uses
    xh_util --> xh_log : uses
    NativeHandler --> xh_core : calls
    XHookJava --> NativeHandler : uses
```

When contributing to xHook, you may need to work with one or more of these components:

- **xh_core**: Core implementation of hook management
- **xh_elf**: ELF file parsing and manipulation
- **xh_util**: Memory protection and cache management utilities
- **xh_log**: Logging system
- **NativeHandler**: JNI bridge between Java and native code
- **XHookJava**: Java API wrapper

Understanding these relationships helps when making changes or fixing bugs in specific components.

## Build Configuration and Environment Setup

The project uses Gradle as its build system:

```mermaid
flowchart TB
    subgraph "Build Environment"
        android["Android Gradle Plugin<br>3.3.2"]
        gradle["Gradle<br>4.10.1"]
        repos["Repositories<br>Google & JCenter"]
        build["Build Process"]
    end

    gradle --> build
    android --> build
    repos --> build

    style android fill:white,stroke:black
    style gradle fill:white,stroke:black
    style repos fill:white,stroke:black
    style build fill:white,stroke:black
```

To set up your development environment:

1. Use Gradle 4.10.1 (as specified in the gradle wrapper configuration)
2. The project relies on the Android Gradle Plugin 3.3.2
3. Dependencies are sourced from Google and JCenter repositories

Sources: [xhookwrapper/build.gradle:1-27](), [xhookwrapper/gradle/wrapper/gradle-wrapper.properties:1-7]()

## License

By contributing to xHook, you agree that your contributions will be licensed under its MIT License. Ensure that any new files you add include the appropriate copyright notice at the top.

Sources: [CONTRIBUTING.md:45-47]()

## Additional Resources

For more detailed information about the components you might be working with, refer to:

- [Core Concepts](#2) - For understanding the technical fundamentals
- [System Architecture](#3) - For details on how components interact
- [API Documentation](#4) - For reference when modifying or extending the API

Remember that contributing to xHook not only helps improve the library itself but also benefits the broader community of developers working on Android native code instrumentation and hooking.

---

# Page: Version Information

# Version Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libxhook/jni/xh_version.c](libxhook/jni/xh_version.c)
- [xhookwrapper/xhook/build.gradle](xhookwrapper/xhook/build.gradle)

</details>



This document details xHook's versioning system, how version information is defined within the codebase, and how application developers can access version information at runtime. For information about building and integrating xHook into your projects, see [Build and Integration](#6).

## Versioning Scheme

xHook follows a semantic versioning scheme with three components:

- **MAJOR**: Incremented for incompatible API changes
- **MINOR**: Incremented for backward-compatible functionality additions
- **PATCH** (referred to as EXTRA in the code): Incremented for backward-compatible bug fixes

The current version of xHook is **1.2.0**.

```mermaid
graph TD
    subgraph "Semantic Version Structure"
        Major["MAJOR (1)"]
        Minor["MINOR (2)"]
        Extra["EXTRA/PATCH (0)"]
        Combined["Combined Version: 1.2.0"]
        
        Major -->|"Shifted left by 16 bits"| Combined
        Minor -->|"Shifted left by 8 bits"| Combined
        Extra -->|"Added directly"| Combined
    end
```

Sources: [libxhook/jni/xh_version.c:26-28](), [libxhook/jni/xh_version.c:30]()

## Version Implementation

The version information is defined in two primary locations within the codebase:

1. **Native Library**: In `xh_version.c`, where version components are defined as macros and combined into an integer value
2. **Java Wrapper**: In `build.gradle`, where the version string is defined for the Android library

```mermaid
classDiagram
    class XhVersionConstants {
        +XH_VERSION_MAJOR: 1
        +XH_VERSION_MINOR: 2
        +XH_VERSION_EXTRA: 0
        +XH_VERSION: ((MAJOR << 16) | (MINOR << 8) | EXTRA)
        +XH_VERSION_STR: "1.2.0"
        +XH_VERSION_ARCH: "arm|aarch64|x86|x86_64"
        +XH_VERSION_STR_FULL: "libxhook 1.2.0 (arch)"
    }
    
    class XhVersionAPI {
        +unsigned int xh_version()
        +const char* xh_version_str()
        +const char* xh_version_str_full()
    }
    
    class BuildSystem {
        +version: "1.2.0"
        +groupId: "com.qiyi.xhook"
        +artifactId: "xhook"
    }
    
    XhVersionConstants ..> XhVersionAPI: provides values
    BuildSystem ..> "Android Library": defines version for
```

Sources: [libxhook/jni/xh_version.c:22-66](), [xhookwrapper/xhook/build.gradle:4](), [xhookwrapper/xhook/build.gradle:38-40]()

### Native Version Definition

In the native code, the version is defined using macros and combined into a single integer:

```c
#define XH_VERSION_MAJOR 1  
#define XH_VERSION_MINOR 2
#define XH_VERSION_EXTRA 0

#define XH_VERSION ((XH_VERSION_MAJOR << 16) | (XH_VERSION_MINOR <<  8) | (XH_VERSION_EXTRA))
```

The version number is encoded as a 32-bit unsigned integer where:
- Major version occupies bits 16-23
- Minor version occupies bits 8-15
- Extra/patch version occupies bits 0-7

This encoding allows for easy comparison of version numbers using integer comparison operators.

Sources: [libxhook/jni/xh_version.c:26-30]()

### Architecture-Specific Versioning

xHook includes architecture information in its version string, with support for:

| Architecture | Identifier in Version String |
|--------------|------------------------------|
| ARM 32-bit   | arm                          |
| ARM 64-bit   | aarch64                      |
| x86 32-bit   | x86                          |
| x86 64-bit   | x86_64                       |
| Other        | unknown                      |

This allows applications to identify which architecture variant of the library they're using.

Sources: [libxhook/jni/xh_version.c:39-49]()

### Version String Formatting

xHook provides two string representations of its version:

1. **Basic version string**: Just the version number (e.g., "1.2.0")
2. **Full version string**: Includes library name and architecture (e.g., "libxhook 1.2.0 (arm)")

```c
#define XH_VERSION_STR XH_VERSION_TO_STR(XH_VERSION_MAJOR) "." \
                       XH_VERSION_TO_STR(XH_VERSION_MINOR) "." \
                       XH_VERSION_TO_STR(XH_VERSION_EXTRA)

#define XH_VERSION_STR_FULL "libxhook "XH_VERSION_STR" ("XH_VERSION_ARCH")"
```

Sources: [libxhook/jni/xh_version.c:35-37](), [libxhook/jni/xh_version.c:51]()

## Retrieving Version Information

Applications using xHook can retrieve version information at runtime through three API functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XHook as "xHook Library"
    
    App->>XHook: xh_version()
    XHook-->>App: Returns unsigned int (0x010200 for v1.2.0)
    
    App->>XHook: xh_version_str()
    XHook-->>App: Returns "1.2.0"
    
    App->>XHook: xh_version_str_full()
    XHook-->>App: Returns "libxhook 1.2.0 (arch)"
```

The API functions are:

1. **`unsigned int xh_version()`**: Returns the numeric representation of the version (e.g., `0x010200` for version 1.2.0)
2. **`const char *xh_version_str()`**: Returns the version as a string (e.g., "1.2.0")
3. **`const char *xh_version_str_full()`**: Returns the full version string with architecture information (e.g., "libxhook 1.2.0 (arm)")

These functions can be useful for:
- Logging which version of xHook is being used
- Ensuring compatibility with specific versions
- Implementing version-dependent logic

Sources: [libxhook/jni/xh_version.c:53-66]()

## Java Wrapper Version Information

The Java wrapper library (Android AAR package) also maintains version information in its build configuration:

```gradle
def version = "1.2.0"

// Later used in the pom configuration
pom.version = "$version"
pom.artifactId = "xhook"
pom.groupId = "com.qiyi.xhook"
```

This version number is used when publishing the library through Maven repositories and should match the native library version to ensure consistency.

Sources: [xhookwrapper/xhook/build.gradle:4](), [xhookwrapper/xhook/build.gradle:38-40]()

## Version Compatibility Considerations

When using xHook in your applications, consider the following:

1. **API Compatibility**: Major version changes may introduce incompatible API changes
2. **Binary Compatibility**: Ensure the native library version matches the Java wrapper version
3. **Architecture Compatibility**: Use the appropriate architecture variant for your target devices
4. **Android Version Compatibility**: The current version supports Android API level 14 and above

The current version (1.2.0) is compiled with:
- Minimum SDK version: 14
- Target SDK version: 29
- Java compatibility: 1.6

Sources: [xhookwrapper/xhook/build.gradle:9-11](), [xhookwrapper/xhook/build.gradle:13-16]()

## Checking Version Compatibility

When implementing version checks in your application, you can use code like this:

```c
// Check if xHook version is at least 1.2.0
if (xh_version() >= 0x010200) {
    // Use features available in 1.2.0 and above
} else {
    // Fall back to older approach
}

// Log the version being used
const char *version = xh_version_str_full();
// Log the version string
```

This allows your application to adapt to different versions of xHook if necessary.

Sources: [libxhook/jni/xh_version.c:53-56](), [libxhook/jni/xh_version.c:64-66]()