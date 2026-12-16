<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 2 Core Runtime Architecture · fetched 2026-11-16 -->

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/dispatch.c](core/dispatch.c)
- [core/dynamo.c](core/dynamo.c)
- [core/fcache.c](core/fcache.c)
- [core/globals.h](core/globals.h)
- [core/heap.c](core/heap.c)
- [core/heap.h](core/heap.h)
- [core/lib/globals_shared.h](core/lib/globals_shared.h)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/options.c](core/options.c)
- [core/optionsx.h](core/optionsx.h)
- [core/os_shared.h](core/os_shared.h)
- [core/synch.c](core/synch.c)
- [core/translate.c](core/translate.c)
- [core/win32/callback.c](core/win32/callback.c)
- [core/win32/os.c](core/win32/os.c)
- [core/win32/os_exports.h](core/win32/os_exports.h)
- [core/win32/os_private.h](core/win32/os_private.h)
- [core/win32/syscall.c](core/win32/syscall.c)
- [core/win32/syscallx.h](core/win32/syscallx.h)
- [make/configure.cmake.h](make/configure.cmake.h)

</details>



This page presents a high-level overview of DynamoRIO’s core runtime components and execution model. It introduces the essential subsystems that collaborate to intercept, transform, and execute application code dynamically and transparently. Detailed technical discussions and implementation specifics appear in the child pages.

---

## 2.1 Initialization and Execution Control

The runtime initializes through a multi-phase sequence beginning with `dynamorio_app_init()` ([core/dynamo.c:400-740]()). This sequence includes option parsing, memory and system setup, and finally takeover of application threads.

At runtime, DynamoRIO orchestrates execution via a central dispatch loop implemented in `d_r_dispatch(dcontext_t *dcontext)` ([core/dispatch.c:132-243]()). This loop manages transitions between the application and the code cache, handling fragment lookup, building basic blocks or traces, and entering the transformed code for execution.

Control flow management ensures that no application instruction executes without passing through DynamoRIO’s dispatch infrastructure. Special tags and exceptions are handled explicitly within this loop.

For detailed coverage of initialization procedures, execution dispatch loop, and control flow handling, see [Initialization and Execution Control](#2.1).

---

## 2.2 Code Cache and Fragment Management

DynamoRIO’s code cache stores dynamically translated application code fragments for efficient reuse. The fundamental unit is the `fragment_t` structure representing basic blocks or traces ([core/fragment.h:30-100]()). The architecture includes:

- **Fragment Lookup**: Rapid hash table lookups (`fragment_lookup_fine_and_coarse()`) to find cached fragments using application PCs ([core/fragment.c]).
- **Fragment Creation**: Building new fragments when miss occurs; involves instruction decoding, mangling for safe relocation, and instrumentation ([core/arch/emit_utils_shared.c]).
- **Code Cache Organization**: The cache, represented by `fcache_t`, consists of multiple heap units (`fcache_unit_t`) allocated from the virtual memory manager ([core/fcache.c]).
- **Replacement Policies**: Implements FIFO or free-list replacement to recycle code cache units under memory pressure.

Fragments also track coarse-grain units for larger code areas shared across threads. Exit stubs and indirect branch lookup (IBL) routines handle control flow outside the cache.

See [Code Cache and Fragment Management](#2.2) for comprehensive details.

---

## 2.3 Memory Management

DynamoRIO manages its memory independently of the application using layered allocators designed for stability and security ([core/heap.c]):

- **Virtual Memory Manager (VMM)**: Reserves large contiguous address space and commits pages as needed across several distinct heaps (`vmm_heap_t`), e.g., the reachable `vmcode` heap for executable code, and `vmheap` for general data.
- **Thread-Local and Global Heaps**: Use thread-private heaps to minimize contention and a global heap for shared allocations.
- **Special Heaps and Large Allocations**: Fixed-size buckets for frequently allocated objects, and direct OS allocations for large non-heap objects.
- **Heap Units and Free Lists**: Memory regions are managed in units (`heap_unit_t`) with free lists by block size.

This strict separation prevents conflicts with application allocations, supports self-protection mechanisms, and facilitates precise memory tracking.

For details on allocation strategies, heap internals, and reachable allocations, see [Memory Management](#2.3).

---

## 2.4 Thread Management and Synchronization

DynamoRIO intercepts thread creation and termination events to maintain full control over thread state ([core/dynamo.c:1200-1350], [core/synch.c]):

- **Thread Context (`dcontext_t`)**: Per-thread structure holding execution state, including next application PC, last exit info, and machine context ([core/globals.h:450-536]).
- **Thread Record (`thread_record_t`)**: Tracks OS thread IDs and bookkeeping information ([core/globals.h:269-281]).
- **Thread Interception**: Platform-specific interception strategies:
  - Linux/Unix intercept `clone()` system calls ([core/unix/os.c]).
  - Windows hooks `LdrInitializeThunk()` to catch thread starts ([core/win32/callback.c]).
- **TLS and Stolen Register**: Thread-local storage includes pointers to `dcontext_t`, with ARM/AArch64/RISC-V using a stolen register for fast TLS access ([core/arch/arch_exports.h:140-210]).
- **Synchronization Primitives**: Locks and conditions synchronize thread state during complex operations such as detach, suspend, or cache flush.

Refer to [Thread Management and Synchronization](#2.4) for in-depth coverage.

---

## 2.5 OS Abstraction Layer

DynamoRIO relies on a platform abstraction layer to isolate OS-specific behavior ([core/win32/os.c], [core/unix/os.c]):

- **System Call Interception**: Hooks system call entry/exit for both Windows and Unix systems to manage execution transitions and track process state.
- **Thread and Process Interaction**: OS hooks facilitate thread interception, access to thread-local storage, and process environment tracking.
- **File Descriptor and Environment Management**: Provides wrappers around OS functions to maintain transparency and control.

This abstraction enables DynamoRIO’s cross-platform support while encapsulating system-dependent mechanisms.

See [OS Abstraction Layer](#2.5) for implementation specifics.

---

## 2.6 Virtual Memory Area Tracking

DynamoRIO maintains detailed tracking of the address space via `vm_area_t` structures ([core/vmareas.h]) to:

- Monitor executable and data memory regions allocated to the application.
- Associate cached fragments with memory regions to detect self-modifying code.
- Identify when application code pages are modified, prompting cache invalidation.

This memory tracking system integrates with the code cache and fragment management to ensure correctness and transparency.

Detailed explanations appear in [Virtual Memory Area Tracking](#2.6).

---

## Overview Diagram: Core Runtime Components and Their Code Entities

```mermaid
graph TD
    subgraph "Core Runtime"
        Dispatch["d_r_dispatch()\n(dispatch.c:132-243)"]
        FragmentLookup["fragment_lookup_fine_and_coarse()\n(fragment.c)"]
        BuildBB["build_basic_block_fragment()\n(emit_utils_shared.c)"]
        FCache["fcache_t, fcache_unit_t\n(fcache.c, fragment.h)"]
        Monitor["monitor_cache_enter()\n(monitor.c)"]
    end

    subgraph "Thread Context"
        DContext["dcontext_t\n(globals.h:450-536)"]
        ThreadRec["thread_record_t\n(globals.h:269-281)"]
        LocalState["local_state_t\n(arch_exports.h:140-210)"]
    end

    subgraph "Memory Management"
        VMMHeap["vmm_heap_t\n(heap.c)"]
        VMAreas["vm_area_t\n(vmareas.h)"]
        SpecialHeap["special_heap_t\n(heap.c)"]
    end

    subgraph "OS Abstraction"
        OSInit["os_init()\n(win32/os.c, unix/os.c)"]
        SyscallHandler["handle_post_system_call()\n(dispatch.c:90-123)"]
        SignalHandler["main_signal_handler()\n(unix/signal.c)"]
        CallbackHandler["callback_interception()\n(win32/callback.c)"]
    end

    App["Application Code"] -->|next_tag| Dispatch
    Dispatch -->|cache lookup| FragmentLookup
    FragmentLookup -->|miss| BuildBB
    BuildBB -->|new fragment_t| FCache
    Monitor -->|trace construction| FCache
    FCache -->|fcache_enter()| Execute["Execute Cache Code"]
    Execute -->|exit stub| Dispatch

    Dispatch --- DContext
    DContext --- ThreadRec
    DContext --- LocalState

    Dispatch <--> VMMHeap
    FCache --- VMAreas

    Dispatch --> SyscallHandler
    Dispatch --> SignalHandler
    Dispatch --> CallbackHandler
```

---

## Dispatch Execution Flow: Linking Runtime to Code

```mermaid
flowchart TD
    DRDispatch["d_r_dispatch(dcontext) (dispatch.c:132-243)"] --> CheckTag["Check dcontext->next_tag"]
    CheckTag -->|special tag| HandleSpecial["handle_special_tag()"]
    CheckTag -->|normal| FragmentLookup["fragment_lookup_fine_and_coarse() (fragment.c)"]

    FragmentLookup -->|found| MonitorDecision["monitor_cache_enter() (monitor.c)"]
    FragmentLookup -->|not found| BuildBB["build_basic_block_fragment() (emit_utils_shared.c)"]
    
    BuildBB --> AddFrag["fragment_add(fragment_t*) (fragment.c)"]
    AddFrag --> MonitorDecision

    MonitorDecision -->|continue block| EnterCache["dispatch_enter_fcache() (dispatch.c)"]
    MonitorDecision -->|start trace| BuildTrace["build_trace() (monitor.c)"]
    BuildTrace --> EnterCache

    EnterCache --> ExecuteCache["Execute code cache fragment"]
    ExecuteCache --> ExitCache["dispatch_exit_fcache()"]
    ExitCache --> UpdateStats["dispatch_exit_fcache_stats()"]
    UpdateStats --> PostSyscall["handle_post_system_call()"]
    PostSyscall --> DRDispatch

    HandleSpecial --> DRDispatch
```

---

# Summary

DynamoRIO’s core runtime provides the scaffolding required to:

- Intercept all threads of a process and take control of execution
- Dynamically decode, instrument, and compile application code fragments into a flexible code cache
- Manage memory regions, threads, and OS interactions to ensure seamless operation and transparency
- Provide stable, efficient runtime support across multiple OS and ISA platforms

Each subsystem is modular and extensible to maintain strong isolation and support a wide range of instrumentation client use-cases.

---

# Links to Child Pages

For detailed technical descriptions, follow to the respective subsystems’ wiki pages:

- [Initialization and Execution Control](#2.1)
- [Code Cache and Fragment Management](#2.2)
- [Memory Management](#2.3)
- [Thread Management and Synchronization](#2.4)
- [OS Abstraction Layer](#2.5)
- [Virtual Memory Area Tracking](#2.6)

---

Sources:  
- [core/dispatch.c:71-96,132-243]()  
- [core/fragment.c:1-500]()  
- [core/fcache.c:1-300]()  
- [core/arch/emit_utils_shared.c:1-500]()  
- [core/instrument.c:1-300]()  
- [core/dynamo.c:400-740,1200-1350]()  
- [core/globals.h:269-281,450-536]()  
- [core/arch/arch_exports.h:140-210]()  
- [core/heap.c:1-500]()  
- [core/unix/os.c:1-500]()  
- [core/win32/os.c:30-150]()  
- [core/win32/callback.c:1-500]()  
- [core/vmareas.h:1-100]()  
- [core/synch.c:1-500]()

---

