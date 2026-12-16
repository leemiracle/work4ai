<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 1 xHook Overview · fetched 2026-11-16 -->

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

