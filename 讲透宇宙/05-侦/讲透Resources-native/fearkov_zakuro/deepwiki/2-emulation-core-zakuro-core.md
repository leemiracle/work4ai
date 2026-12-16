<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 2 Emulation Core (zakuro-core) · fetched 2026-11-16 -->

# Emulation Core (zakuro-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/lib.rs](crates/zakuro-core/src/lib.rs)

</details>



The `zakuro-core` crate serves as the central emulation engine for Zakuro, orchestrating the Nintendo 3DS hardware subsystems. It integrates the ARM11 CPU interpreter/recompiler (`zakuro-cpu`), PICA200 GPU graphics pipeline (`zakuro-gpu`), high-level emulated (HLE) kernel, system services, memory management, and file loaders into a cohesive system loop.

### System Architecture Overview

At the heart of the core is the `System` struct, which aggregates all emulated hardware components and runtime state [crates/zakuro-core/src/lib.rs:157-186](). Configuration parameters are supplied via the `Config` struct [crates/zakuro-core/src/lib.rs:37-94](), allowing the frontend to control console models, regions, hardware rendering options, and debugging features.

```mermaid
graph TD
    System["System (crates/zakuro-core/src/lib.rs:157)"] --> Cpu["Cpu (zakuro_cpu::Cpu)"]
    System --> Memory["Memory (memory::Memory)"]
    System --> Kernel["Kernel (kernel::Kernel)"]
    System --> Gpu["Gpu (zakuro_gpu::Gpu)"]
    System --> Services["ServiceState (services::ServiceState)"]
    System --> Config["Config (crates/zakuro-core/src/lib.rs:37)"]
    System --> Cro["CroManager (cro::CroManager)"]
```

Sources: [crates/zakuro-core/src/lib.rs:37-186]()

---

## 2.1. System Loop, Config & Pacing

The system execution loop drives emulation forward frame-by-frame or step-by-step. `System` manages cycle budgets, thread scheduling quanta, and frame pacing to synchronize the emulated hardware clock with host display refresh rates. The `FrameOutcome` enum [crates/zakuro-core/src/lib.rs:127-135]() tracks whether a frame completed successfully, or if the guest application triggered an exit or fault condition.

For details on initialization, `System::run_frame`, cycle accounting, idle loops, and frame pacing mechanics, see [System Loop, Config & Pacing](#2.1).

Sources: [crates/zakuro-core/src/lib.rs:37-135]()

---

## 2.2. HLE Kernel

Zakuro implements a high-level emulation (HLE) kernel that mimics the Nintendo 3DS CTR-SDK operating system kernel services. This includes supervisor call (SVC) dispatching, thread scheduling, synchronization primitives (mutexes, semaphores, events, and address arbiters), handle tables, and inter-process communication (IPC) command buffers.

For details on supervisor calls, scheduling priorities, thread states, and kernel synchronization objects, see [HLE Kernel](#2.2).

Sources: [crates/zakuro-core/src/lib.rs:11-30]()

---

## 2.3. Memory Subsystem

The memory subsystem manages the 3DS address space, mapping virtual memory pages to physical memory blocks such as FCRAM, VRAM, and application-specific memory regions. It enforces page permissions (read, write, execute) and handles shared memory pages used for inter-service communication and configuration data storage.

For details on virtual/physical address translation, FCRAM/VRAM allocation, and shared memory layouts, see [Memory Subsystem](#2.3).

Sources: [crates/zakuro-core/src/lib.rs:13-31]()

---

## 2.4. Title Loading & Module Linking

Titles (CIAs, 3DS ROMs, ExeFS, RomFS) are loaded through the boot pipeline, which parses exheaders, sets up initial process memory maps, and maps code and BSS segments. The module linker handles dynamic shared modules (`.cro` files via `ldr:ro`), system updates, and downloadable content (DLC) attachments.

For details on the `loader::load` pipeline, exheader parsing, and dynamic module loading, see [Title Loading & Module Linking](#2.4).

Sources: [crates/zakuro-core/src/lib.rs:7-12]()

---

## 2.5. Save States, Cheats & Enhancements

Persistence and enhancements are managed through state serialization, an integrated cheat engine, and input recording/replay systems. The core supports saving and restoring full emulation states, applying custom patch codes, and running built-in game enhancements.

For details on state serialization, cheat code execution, and input recording, see [Save States, Cheats & Enhancements](#2.5).

Sources: [crates/zakuro-core/src/lib.rs:5-19]()

---

