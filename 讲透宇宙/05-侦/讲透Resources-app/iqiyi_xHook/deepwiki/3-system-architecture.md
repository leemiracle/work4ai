<!-- source: DeepWiki mcp.deepwiki.com · repo iqiyi/xHook · page 3 System Architecture · fetched 2026-11-16 -->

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

