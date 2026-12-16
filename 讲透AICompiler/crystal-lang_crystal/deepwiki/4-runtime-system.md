<!-- source: DeepWiki mcp.deepwiki.com · repo crystal-lang/crystal · page 4 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spec/std/gc_spec.cr](spec/std/gc_spec.cr)
- [src/crystal/event_loop/libevent/event.cr](src/crystal/event_loop/libevent/event.cr)
- [src/crystal/event_loop/libevent/evented.cr](src/crystal/event_loop/libevent/evented.cr)
- [src/crystal/event_loop/libevent/lib_event2.cr](src/crystal/event_loop/libevent/lib_event2.cr)
- [src/crystal/scheduler.cr](src/crystal/scheduler.cr)
- [src/crystal/system/thread.cr](src/crystal/system/thread.cr)
- [src/crystal/system/thread_linked_list.cr](src/crystal/system/thread_linked_list.cr)
- [src/crystal/system/unix/pthread.cr](src/crystal/system/unix/pthread.cr)
- [src/crystal/system/unix/pthread_condition_variable.cr](src/crystal/system/unix/pthread_condition_variable.cr)
- [src/crystal/system/unix/pthread_mutex.cr](src/crystal/system/unix/pthread_mutex.cr)
- [src/crystal/system/wasi/thread.cr](src/crystal/system/wasi/thread.cr)
- [src/crystal/system/win32/thread.cr](src/crystal/system/win32/thread.cr)
- [src/crystal/system/win32/thread_condition_variable.cr](src/crystal/system/win32/thread_condition_variable.cr)
- [src/fiber.cr](src/fiber.cr)
- [src/gc.cr](src/gc.cr)
- [src/gc/boehm.cr](src/gc/boehm.cr)
- [src/gc/none.cr](src/gc/none.cr)
- [src/kernel.cr](src/kernel.cr)
- [src/lib_c/x86_64-windows-msvc/c/synchapi.cr](src/lib_c/x86_64-windows-msvc/c/synchapi.cr)

</details>



## Purpose and Scope

The Runtime System provides the foundational execution environment for Crystal programs, orchestrating program lifecycle, cooperative concurrency, memory management, and asynchronous I/O. This document provides a high-level overview of the runtime architecture and its major subsystems.

For deep technical details, consult the following child pages:
- [Program Initialization and Kernel](#4.1) — Details on `kernel.cr`, standard stream setup, global functions, exception handling, and call stack unwinding.
- [Fiber-based Concurrency](#4.2) — In-depth exploration of the `Fiber` class, `Crystal::Scheduler`, cooperative scheduling, and multi-threading models.
- [Garbage Collection](#4.3) — Documentation of the `GC` module, Boehm GC integration (`src/gc/boehm.cr`), stack scanning, and finalizers.
- [Event Loop and Asynchronous I/O](#4.4) — Explanation of non-blocking I/O integration via `Crystal::EventLoop` across event backends.
- [Platform Abstraction and C Bindings](#4.5) — Overview of `Crystal::System` platform abstraction and target-specific C library bindings (`src/lib_c`).

---

## Runtime Architecture Overview

The runtime system coordinates execution across distinct architectural layers, bridging high-level Crystal abstractions with operating system primitives and C libraries.

```mermaid
graph TD
    subgraph "Initialization [src/kernel.cr]"
        kernel["kernel.cr"]
        stdio["STDIN, STDOUT, STDERR"]
    end

    subgraph "Concurrency [src/fiber.cr]"
        fiber["Fiber"]
        scheduler["Crystal::Scheduler"]
        thread["Thread [src/crystal/system/thread.cr]"]
    end

    subgraph "Memory Management [src/gc.cr]"
        gc_mod["GC"]
        libgc["LibGC [src/gc/boehm.cr]"]
    end

    subgraph "I/O & Platform [src/crystal/system/]"
        eventloop["Crystal::EventLoop"]
        system["Crystal::System"]
    end

    kernel --> stdio
    stdio --> fiber
    scheduler --> fiber
    thread --> scheduler
    fiber --> eventloop
    gc_mod --> libgc
    system --> thread
```
Sources: [src/kernel.cr:1-123](), [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/gc/boehm.cr:51-129](), [src/crystal/system/thread.cr:62-86]()

---

## Subsystem Overview

### Program Initialization and Kernel
The runtime bootstraps environment variables, command-line arguments (`ARGV`, `PROGRAM_NAME`), and standard I/O descriptors (`STDIN`, `STDOUT`, `STDERR`) inside `src/kernel.cr` [src/kernel.cr:7-81](). Standard streams are configured with non-blocking properties or platform-specific buffering rules to facilitate cooperative concurrency. 

For details, see [Program Initialization and Kernel](#4.1).

Sources: [src/kernel.cr:7-123]()

### Fiber-based Concurrency
Crystal implements lightweight cooperative multitasking using the `Fiber` class [src/fiber.cr:13-47]() and `Crystal::Scheduler` [src/crystal/scheduler.cr:22-38](). Fibers multiplex over OS threads managed by the `Thread` class [src/crystal/system/thread.cr:62-86](). Concurrency primitives coordinate asynchronous execution blocks without incurring operating system thread overhead [src/fiber.cr:13-24]().

For details, see [Fiber-based Concurrency](#4.2).

Sources: [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/crystal/system/thread.cr:62-86]()

### Garbage Collection
Automatic memory management is handled through the `GC` module [src/gc.cr:51-78](), which integrates by default with the Boehm-Demers-Weiser garbage collector (`LibGC`) [src/gc/boehm.cr:51-129](). The subsystem provides allocation primitives such as `GC.malloc` and `GC.malloc_atomic` [src/gc.cr:146-168](), alongside runtime hooks for stack scanning and finalizer invocation.

For details, see [Garbage Collection](#4.3).

Sources: [src/gc.cr:51-174](), [src/gc/boehm.cr:51-129]()

### Event Loop and Asynchronous I/O
The runtime coordinates I/O readiness via `Crystal::EventLoop`, which integrates directly with the scheduler [src/crystal/scheduler.cr:23-38](). When a fiber performs an I/O operation that cannot be completed immediately, it suspends execution and yields to the scheduler, allowing other runnable fibers to execute until the event loop signals readiness [src/fiber.cr:27-46]().

For details, see [Event Loop and Asynchronous I/O](#4.4).

Sources: [src/crystal/scheduler.cr:22-38](), [src/fiber.cr:27-46]()

### Platform Abstraction and C Bindings
Operating system discrepancies are hidden behind the `Crystal::System` abstraction layer and target-specific `src/lib_c` bindings. This enables uniform interaction with system threads, synchronization primitives, and low-level system calls across Unix, Windows, and WASI targets.

For details, see [Platform Abstraction and C Bindings](#4.5).

Sources: [src/crystal/system/thread.cr:51-59]()

---

## Initialization Sequence

```mermaid
graph TD
    start([Program Start]) --> gc_init["GC.init"]
    gc_init --> thread_init["Thread.init"]
    thread_init --> fiber_init["Fiber.init"]
    fiber_init --> user_main["LibCrystalMain.__crystal_main"]
    user_main --> exit_proc["At Exit Handlers & Shutdown"]
    exit_proc --> stop([Program End])
```
Sources: [src/crystal/main.cr:38-75](), [src/crystal/main.cr:128-130]()

---

## Summary

The Crystal Runtime System establishes a lightweight, high-performance execution model built on cooperative fibers, non-blocking I/O event loops, and conservative garbage collection. 

For comprehensive coverage of each component, consult the child pages:
- [Program Initialization and Kernel](#4.1)
- [Fiber-based Concurrency](#4.2)
- [Garbage Collection](#4.3)
- [Event Loop and Asynchronous I/O](#4.4)
- [Platform Abstraction and C Bindings](#4.5)

---
Sources: [src/kernel.cr:1-123](), [src/fiber.cr:13-47](), [src/crystal/scheduler.cr:22-38](), [src/gc/boehm.cr:51-129](), [src/crystal/system/thread.cr:62-86](), [src/gc.cr:51-174](), [src/crystal/main.cr:38-75]()

---

