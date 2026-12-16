<!-- source: DeepWiki mcp.deepwiki.com · repo beehive-lab/mambo · page 2 Core DBM Engine · fetched 2026-11-16 -->

# Core DBM Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dbm.c](dbm.c)
- [dbm.h](dbm.h)
- [dispatcher.c](dispatcher.c)
- [signals.c](signals.c)
- [traces.c](traces.c)

</details>



## Purpose and Scope

The Core DBM (Dynamic Binary Modification) Engine is the runtime heart of MAMBO. It manages the execution lifecycle of target applications by intercepting control flow, translating instructions into a software code cache, orchestrating multi-threaded states, and optimising hot execution paths through dynamic code tracing and linking. 

This page provides a high-level architectural overview of the runtime engine subsystems, global and thread-local state management, fragment lookup, control flow dispatching, signal handling, system call interception, and low-level runtime helpers. For deep technical implementation details, refer to the respective child pages linked throughout this document.

---

## High-Level Runtime Architecture

The MAMBO runtime operates by decoupling native execution from the host CPU. When control flow leaves translated blocks or encounters uninstrumented targets, control is transferred to the runtime dispatcher via assembly stubs or explicit exit points.

```mermaid
graph TD
    subgraph "Native Execution Space"
        native["Target Application Code"]
    end

    subgraph "MAMBO DBM Engine"
        disp["dispatcher() (dispatcher.c:47)"]
        lookup["lookup_or_scan() (dbm.c:139)"]
        cache["dbm_code_cache (dbm.h:142)"]
        scanner["scanner / scan()"]
    end

    native -->|Branch Miss / Stub| disp
    disp --> lookup
    lookup -->|Hit in entry_address| cache
    lookup -->|Miss| scanner
    scanner -->|Emits Translation| cache
    cache -->|Direct Jump / Execution| native
```
**Sources:** `dbm.h:142-144`, `dbm.c:47-100`, `dbm.c:139-147`, `dispatcher.c:47-100`

---

## 2.1 Global and Thread State, Code Cache

The engine maintains a global configuration structure (`dbm_global`) alongside thread-specific execution contexts (`dbm_thread`). Each thread possesses its own isolated software code cache, metadata tracking array (`code_cache_meta`), and entry address hash table (`entry_address`).

```mermaid
graph LR
    global["global_data (dbm.c:69)"] --> thread["current_thread (dbm.c:70)"]
    thread --> tstruct["dbm_thread (dbm.h:235)"]
    tstruct --> ccache["dbm_code_cache (dbm.h:142)"]
    tstruct --> meta["dbm_code_cache_meta (dbm.h:188)"]
    tstruct --> htable["entry_address (hash_table)"]
```
**Sources:** `dbm.h:142-188`, `dbm.h:235-278`, `dbm.c:69-74`

- For detailed documentation on structure layouts, cache buffer allocations, block metadata tracking, cache flushing via `flush_code_cache`, and thread registration lifecycles, see [Global and Thread State, Code Cache](#2.1).

---

## 2.2 Dispatcher and Fragment Lookup

When control flow cannot proceed directly between translated blocks (e.g., indirect branches or cache misses), it enters the runtime dispatcher. The lookup mechanism queries the thread's hash table of translated entry addresses (`entry_address`). If a target is missing, `lookup_or_scan` triggers the instruction decoder and translator. For speculative paths or conditional branch targets, `lookup_or_stub` provisions stub basic blocks.

- For detailed documentation on `lookup_or_scan`, `lookup_or_stub`, hash table lookups, `dispatcher()` routing logic, and architecture-specific assembly entry stubs, see [Dispatcher and Fragment Lookup](#2.2).

**Sources:** `dbm.h:250`, `dbm.c:104-204`, `dispatcher.c:47-100`

---

## 2.3 Traces and Hot Path Optimisation

To eliminate dispatcher overhead on frequently executed paths, MAMBO detects trace heads via execution counters and stitches sequences of basic blocks into contiguous trace fragments. These traces bypass indirect lookup tables and link directly to subsequent trace exits.

- For details on trace head detection, `create_trace`, `scan_trace`, `install_trace`, trace exit handling, dynamic linking/unlinking, and RISC-V trace support, see [Traces and Hot Path Optimisation](#2.3).

**Sources:** `dbm.h:219-227`, `dbm.h:251-258`, `traces.c:60-99`

---

## 2.4 Signals and Lazy Unlinking

Asynchronous signals and cache invalidations require unlinking translated code blocks to ensure consistency. MAMBO intercepts POSIX signals using a dedicated signal trampoline and a special unlinking signal (`UNLINK_SIGNAL`). When a block is unlinked, trap instructions are written into the code cache, forcing threads out of native execution and back into the safety of the runtime engine.

- For detailed information on `signal_dispatcher`, `UNLINK_SIGNAL`, trap codes, interrupted frame translation, signal trampolines, and deferred signal delivery, see [Signals and Lazy Unlinking](#2.4).

**Sources:** `signals.c:68-156`

---

## 2.5 System Call Interception

System calls executed by the target application are intercepted using pre- and post-handlers (`syscall_handler_pre` and `syscall_handler_post`). The DBM engine transparently emulates memory-management and process-lifecycle system calls—such as `brk`, `mmap`, `mprotect`, `munmap`, and `clone`—to maintain shadow memory consistency and manage newly spawned threads.

- For details on system call wrapping, memory operation notifications, thread creation, and emulation routines, see [System Call Interception](#2.5).

**Sources:** `dbm.h:191-196`, `dbm.h:268-273`

---

## 2.6 Low-level Runtime Helpers

Low-level assembly helpers and utility functions in `util.S` and `common.c` provide foundational primitives for the engine. These include client entry hooks (`dbm_client_entry`), thread entry wrappers (`th_enter`), raw system call dispatchers (`raw_syscall`), atomic operations, safe function call trampolines (`safe_fcall_trampoline`), and robust memory copying utilities (`__try_memcpy`).

- For further details on assembly helpers, atomic wrappers, and utility macros, see [Low-level Runtime Helpers](#2.6).

**Sources:** `dbm.h:36-37`, `common.c`, `util.S`

---

