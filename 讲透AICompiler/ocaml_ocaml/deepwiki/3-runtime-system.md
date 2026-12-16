<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 3 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bytecomp/dll.ml](bytecomp/dll.ml)
- [bytecomp/dll.mli](bytecomp/dll.mli)
- [otherlibs/systhreads/st_posix.h](otherlibs/systhreads/st_posix.h)
- [otherlibs/systhreads/st_pthreads.h](otherlibs/systhreads/st_pthreads.h)
- [otherlibs/systhreads/st_stubs.c](otherlibs/systhreads/st_stubs.c)
- [otherlibs/systhreads/st_win32.h](otherlibs/systhreads/st_win32.h)
- [otherlibs/unix/kill.c](otherlibs/unix/kill.c)
- [otherlibs/unix/signals.c](otherlibs/unix/signals.c)
- [runtime/alloc.c](runtime/alloc.c)
- [runtime/backtrace.c](runtime/backtrace.c)
- [runtime/backtrace_byt.c](runtime/backtrace_byt.c)
- [runtime/backtrace_nat.c](runtime/backtrace_nat.c)
- [runtime/callback.c](runtime/callback.c)
- [runtime/caml/backtrace.h](runtime/caml/backtrace.h)
- [runtime/caml/backtrace_prim.h](runtime/caml/backtrace_prim.h)
- [runtime/caml/compatibility.h](runtime/caml/compatibility.h)
- [runtime/caml/config.h](runtime/caml/config.h)
- [runtime/caml/domain.h](runtime/caml/domain.h)
- [runtime/caml/domain_state.h](runtime/caml/domain_state.h)
- [runtime/caml/domain_state.tbl](runtime/caml/domain_state.tbl)
- [runtime/caml/dynlink.h](runtime/caml/dynlink.h)
- [runtime/caml/fail.h](runtime/caml/fail.h)
- [runtime/caml/fiber.h](runtime/caml/fiber.h)
- [runtime/caml/finalise.h](runtime/caml/finalise.h)
- [runtime/caml/gc_ctrl.h](runtime/caml/gc_ctrl.h)
- [runtime/caml/major_gc.h](runtime/caml/major_gc.h)
- [runtime/caml/memory.h](runtime/caml/memory.h)
- [runtime/caml/minor_gc.h](runtime/caml/minor_gc.h)
- [runtime/caml/misc.h](runtime/caml/misc.h)
- [runtime/caml/mlvalues.h](runtime/caml/mlvalues.h)
- [runtime/caml/osdeps.h](runtime/caml/osdeps.h)
- [runtime/caml/platform.h](runtime/caml/platform.h)
- [runtime/caml/shared_heap.h](runtime/caml/shared_heap.h)
- [runtime/caml/signals.h](runtime/caml/signals.h)
- [runtime/caml/stack.h](runtime/caml/stack.h)
- [runtime/caml/startup_aux.h](runtime/caml/startup_aux.h)
- [runtime/domain.c](runtime/domain.c)
- [runtime/dynlink.c](runtime/dynlink.c)
- [runtime/fail_byt.c](runtime/fail_byt.c)
- [runtime/fail_nat.c](runtime/fail_nat.c)
- [runtime/fiber.c](runtime/fiber.c)
- [runtime/finalise.c](runtime/finalise.c)
- [runtime/gc_ctrl.c](runtime/gc_ctrl.c)
- [runtime/instrtrace.c](runtime/instrtrace.c)
- [runtime/interp.c](runtime/interp.c)
- [runtime/major_gc.c](runtime/major_gc.c)
- [runtime/memory.c](runtime/memory.c)
- [runtime/meta.c](runtime/meta.c)
- [runtime/minor_gc.c](runtime/minor_gc.c)
- [runtime/misc.c](runtime/misc.c)
- [runtime/obj.c](runtime/obj.c)
- [runtime/platform.c](runtime/platform.c)
- [runtime/shared_heap.c](runtime/shared_heap.c)
- [runtime/signals.c](runtime/signals.c)
- [runtime/signals_nat.c](runtime/signals_nat.c)
- [runtime/startup_aux.c](runtime/startup_aux.c)
- [runtime/startup_byt.c](runtime/startup_byt.c)
- [runtime/startup_nat.c](runtime/startup_nat.c)
- [runtime/sys.c](runtime/sys.c)
- [runtime/unix.c](runtime/unix.c)
- [runtime/win32.c](runtime/win32.c)
- [testsuite/tools/test_ld_conf.ml](testsuite/tools/test_ld_conf.ml)

</details>



This page provides a comprehensive overview of the OCaml runtime system, which serves as the foundation for executing OCaml programs. The runtime system manages memory allocation and collection, coordinates concurrency between domains and threads, handles signals, and provides mechanisms for dynamic linking. This document focuses on the internal structure and behavior of the runtime rather than its external API.

## Overview of the Runtime System

The OCaml runtime system is responsible for several crucial facets of executing OCaml programs:

1. **Memory Management** — Allocating heap values and performing garbage collection, with a generational GC design.
2. **Concurrency** — Managing multiple domains (parallel execution entities), fibers (lightweight concurrency with effects), and OS threads.
3. **Bytecode Interpreter** — A virtual machine executing compiled OCaml bytecode.
4. **Signal Handling** — Processing asynchronous signals and interrupt requests in a thread-safe manner.
5. **Dynamic Linking** — Loading compiled OCaml code or external shared libraries at runtime.

These components collaborate closely, with concurrency managed by domains sharing a global major heap, while each domain maintains its own minor heap and execution state.

```mermaid
flowchart TB
    subgraph "Runtime System Components"
        domain["Domain Management<br>(runtime/domain.c)"]
        memory["Memory Management<br>(runtime/memory.c,<br>runtime/minor_gc.c,<br>runtime/major_gc.c,<br>runtime/shared_heap.c)"]
        interp["Bytecode Interpreter<br>(runtime/interp.c)"]
        signals["Signal Handling<br>(runtime/signals.c)"]
        dynamiclink["Dynamic Linking<br>(bytecomp/dll.ml,<br>runtime/win32.c)"]
        fiber["Fibers and Effects<br>(runtime/fiber.c)"]
    end
    
    application["OCaml Application"] --> domain
    application --> memory
    application --> interp
    application --> signals
    application --> dynamiclink
    domain --> fiber
    domain --> memory
    domain --> signals
```

Sources: [runtime/domain.c:1-160](), [runtime/memory.c:1-134](), [runtime/minor_gc.c:1-163](), [runtime/major_gc.c:1-125](), [runtime/shared_heap.c:1-130](), [runtime/signals.c:1-140](), [runtime/interp.c:18-138]()

---

## Domain Architecture and Concurrency Model

Since OCaml 5, the runtime uses **domains** to support parallel execution. A domain corresponds conceptually to an OS thread running OCaml code, with its own minor heap and stack, but sharing a major heap with other domains. This enables true parallelism on multicore CPUs.

### Domain State and Lifecycle

Each domain's state is encapsulated in a `caml_domain_state` struct defined in `runtime/caml/domain_state.h` and exposed via `runtime/caml/domain.h`. Key fields include:

- `young_ptr` and `young_end`: pointers managing the domain's minor heap.
- `current_stack`: pointer to the active execution stack.
- `id` and `unique_id`: identifiers for over domain lifecycle.

Domains coordinate using a stop-the-world (STW) mechanism for synchronization points such as garbage collection phases, ensuring no mutator code runs concurrently during critical GC operations. Domains register as STW participants and poll for interrupts frequently during mutator code execution.

A backup thread mechanism supports servicing STW interrupts during blocking C calls from OCaml, by handing off responsibilities between the main OS thread and backup thread within the domain's lifecycle [runtime/domain.c:84-153]().

### Threads and Fibers

The concurrency model is layered:

- **Domains** are OS-level threads running OCaml code in parallel.
- **Lightweight Fibers** implement effect handlers and cooperative multitasking within domains, switching between stacks efficiently [runtime/fiber.c:50-93]().
- **Systhreads library** (otherlibs/systhreads/st_stubs.c) offers an OCaml-threading abstraction mapped to OS threads.

Threads are managed per domain with saved registers and stacks, and special support is included for blocking sections where the domain releases its lock to allow concurrency.

For detailed concurrency mechanisms, see the [Concurrency and Parallelism](#3.2) child page.

```mermaid
flowchart LR
    subgraph "Domain and Concurrency"
      domain_state["caml_domain_state (runtime/caml/domain_state.h)"]
      stw_mechanism["STW Mechanism<br>(runtime/domain.c)"]
      backup_thread["Backup Thread States<br>(runtime/domain.c)"]
      fibers["Fibers & Stack Cache<br>(runtime/fiber.c)"]
      systhreads["Systhreads<br>(otherlibs/systhreads/st_stubs.c)"]
      
      domain_state --> stw_mechanism
      stw_mechanism --> backup_thread
      domain_state --> fibers
      domain_state --> systhreads
    end
```

Sources: [runtime/caml/domain.h:17-156](), [runtime/domain.c:84-153](), [runtime/fiber.c:50-93](), [otherlibs/systhreads/st_stubs.c:110-147]()

---

## Memory Management

The OCaml runtime employs a **generational garbage collector** with a split heap:

- **Minor Heap**: Per-domain, short-lived objects live here. Allocation is via bump-pointer in `young_ptr` region.
- **Major Heap**: Shared among all domains, uses a concurrent mark-and-sweep collector.

New objects are first allocated in the minor heap, and when the minor heap fills, a **minor collection** copies live data ("oldifies" objects) into the major heap. The major collector runs in incremental slices, stops all mutators for phases, and performs sweeping operations.

### Components Summary

| Component         | Description                                                  | Implementation Files                        |
|-------------------|--------------------------------------------------------------|---------------------------------------------|
| Minor Garbage Collector | Per-domain copying collector on minor heap               | runtime/minor_gc.c                           |
| Major Garbage Collector | Concurrent mark-and-sweep on shared heap                  | runtime/major_gc.c                           |
| Shared Heap       | Manages shared pools and large object management              | runtime/shared_heap.c                         |
| GC Control & Stats| Interfaces for tuning and statistics reporting                | runtime/gc_ctrl.c                            |

### Allocation and Garbage Collection Workflow

```mermaid
flowchart LR
    subgraph "Memory Allocation and GC"
      alloc_small["caml_alloc_small()"]
      minor_heap["Minor Heap (domain-specific)"]
      minor_gc["Minor GC<br>(runtime/minor_gc.c)"]
      promotion["Promotion to Major Heap"]
      major_heap["Major Heap (shared)"]
      major_gc["Major GC<br>(runtime/major_gc.c)"]
      shared_heap["Shared Heap pools<br>(runtime/shared_heap.c)"]

      alloc_small --> minor_heap
      minor_heap -- "Minor heap full?" --> minor_gc
      minor_gc --> promotion
      promotion --> major_heap
      major_heap --> major_gc
      major_heap --> shared_heap
    end
```

Minor collections are triggered when the `young_ptr` passes a `young_limit` threshold. The runtime tracks minor and major GC metrics, supporting tuning parameters such as `caml_percent_free` and minor heap sizes [runtime/gc_ctrl.c:45-150](). 

For details on data structure representations, allocation strategies, and the full GC pipeline including ephemerons, weak references, and memory profiling, see the [Memory Management](#3.1) child page.

Sources: [runtime/minor_gc.c:1-163](), [runtime/major_gc.c:1-120](), [runtime/shared_heap.c:40-130](), [runtime/gc_ctrl.c:15-150]()

---

## Bytecode Interpreter

The OCaml bytecode interpreter executes compiled OCaml bytecode in a platform-independent way. It implements an abstract machine with registers:

- `pc`: program counter (points to next instruction)
- `sp`: stack pointer (grows downward)
- `accu`: accumulator holding intermediate values
- `env`: environment pointer (closure environment)

Optimizations include **threaded code** (direct branching to instruction labels) to reduce instruction dispatch overhead when supported by the compiler and architecture [runtime/interp.c:50-67](). The interpreter manages cooperative interaction with the GC by saving and restoring registers around allocation and garbage collection calls.

The interpreter loop supports signaling, trapping exceptions, and debugger hooks that integrate with the runtime's concurrency and garbage collector subsystems.

```mermaid
flowchart TB
    interpreter["Bytecode Interpreter (runtime/interp.c)"]
    registers["Abstract Machine Registers<br>(pc, sp, accu, env)"]
    threaded_code["Threaded Code Dispatch"]
    gc_interface["GC Interface<br>(Setup_for_gc, Restore_after_gc)"]
    signals["Signal and Interrupt Handling"]
    debugger["Debugger Hooks"]

    interpreter --> registers
    interpreter --> threaded_code
    interpreter --> gc_interface
    interpreter --> signals
    interpreter --> debugger
```

Sources: [runtime/interp.c:18-138]()

---

## Signal Handling and Interrupts

Signal handling ensures asynchronous signals (e.g., `SIGINT`) are safely processed in the OCaml runtime. Signals are recorded atomically in a global bit vector (`caml_pending_signals`) and processed at safe poll points.

Key features and flow:

- Signals are marked as pending by `caml_record_signal` [runtime/signals.c:112-121]().
- Pending signals are processed synchronously by `caml_process_pending_signals_res` at predefined points such as allocations or poll loops [runtime/signals.c:62-107]().
- The runtime uses the `young_limit` variable inside the domain state as an interrupt point forcing execution into the runtime system to check for signals or perform GC [runtime/caml/domain.h:44-55]().
- Blocking sections allow the runtime to safely release and re-acquire locks around C calls, ensuring signal delivery doesn't stall [runtime/signals.c:144-184]().

This design supports low-latency, safe signal processing even in the presence of multiple domains and threads.

Sources: [runtime/signals.c:41-140](), [runtime/caml/domain.h:44-76]()

---

## Dynamic Linking

The runtime provides an interface to load OCaml code dynamically at runtime, supporting both bytecode and native code:

- Bytecode dynamic linking involves loading `.cmo` files, updating symbol tables for the interpreter.
- Native dynamic linking (`.cmxs` files) uses platform-specific shared library loading (e.g., `.dll` on Windows, `.so` on Unix).
- The dynamic linking interface integrates with the runtime loader and symbol resolver.
- The interface also supports runtime events and tracing related to dynamic code loading.

For details on the dynamic linker design, interaction with the DLL interface, and the runtime event tracing system, see the [Dynamic Linking](#3.3) child page.

Sources: [runtime/win32.c:220-235](), [bytecomp/dll.ml]()

---

# Summary

The OCaml runtime system comprises several interlocking components designed for efficient, parallel, and safe execution of OCaml programs:

- Memory management balances per-domain minor heaps with a shared major heap, coordinating garbage collection between domains.
- Domains provide the concurrency primitive for parallel execution, with fibers and threads built on top.
- The bytecode interpreter supports portable execution complemented by support for native code dynamic loading.
- Signal handling integrates asynchronous event processing robustly across concurrent domains.
- The dynamic linking interface allows extensible and dynamic program composition at runtime.

For in-depth technical details, exploration of specific data structures, algorithms, and tuning options, please consult the following child pages:

- [Memory Management](#3.1)
- [Concurrency and Parallelism](#3.2)
- [Dynamic Linking](#3.3)

---

# Code Citations Summary

- `runtime/domain.c:1-160`
- `runtime/caml/domain.h:17-198`
- `runtime/minor_gc.c:1-163`
- `runtime/major_gc.c:1-120`
- `runtime/shared_heap.c:1-130`
- `runtime/memory.c:1-134`
- `runtime/gc_ctrl.c:15-150`
- `runtime/interp.c:18-138`
- `runtime/signals.c:41-140`
- `otherlibs/systhreads/st_stubs.c:110-147`
- `runtime/win32.c:220-235`
- `bytecomp/dll.ml`

---

