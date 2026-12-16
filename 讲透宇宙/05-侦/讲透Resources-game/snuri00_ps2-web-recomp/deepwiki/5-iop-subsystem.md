<!-- source: DeepWiki mcp.deepwiki.com · repo snuri00/ps2-web-recomp · page 5 IOP Subsystem · fetched 2026-11-16 -->

# IOP Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/src/iop/cpu.cpp](runtime/src/iop/cpu.cpp)
- [runtime/src/iop/hw.hpp](runtime/src/iop/hw.hpp)
- [runtime/src/iop/iop.hpp](runtime/src/iop/iop.hpp)
- [runtime/src/iop/kernel.cpp](runtime/src/iop/kernel.cpp)

</details>



## Purpose and Scope
This page provides an overview of the I/O Processor (IOP) emulation subsystem within `ps2-web-recomp`. The IOP is the PlayStation 2's secondary processor (a 33.8 MHz R3000A-based microcontroller) responsible for managing system services, handling I/O devices (pads, memory cards, CDVD), managing audio processing (SPU2), and orchestrating communication with the Emotion Engine (EE) via the SIF bridge.

The IOP runtime comprises an R3000 interpreter, a high-level emulation (HLE) kernel for IRX modules and library exports, hardware timers, and SIF RPC bridges.

For specific details, refer to the following child pages:
- [IOP Kernel and Module Libraries](#5.1) — IOP thread/job scheduler, HLE of IRX modules and library exports in `libs.cpp`, `io.cpp` file services.
- [SIF: EE-IOP Communication and RPC](#5.2) — SIF DMA, command packets, RPC bind/call, HLE servers for `fileio`/`loadfile`/`iopheap`.
- [SPU2 Audio and IOP Hardware](#5.3) — SPU2 cores, voices, ADPCM, ADSR envelopes, DMA and IRQA; IOP MMIO, interrupts and DMA controller.
- [CDVD, Disc Access and Controllers](#5.4) — CDVD/`cdvdfsv` emulation, ISO disc image reading, SIO2 pads and memory cards.

---

## Architecture Overview

The IOP subsystem bridges guest IRX driver modules, hardware registers, and the Emotion Engine runtime. It runs inside the unified execution loop alongside the EE, synchronized via cycle budgets.

```mermaid
title "IOP Subsystem High-Level Architecture"
graph TD
    A["EE Runtime / ps2::run"] -->| "Cycle Budget & SIF" | B[iop::run]
    B --> C[iop::Cpu R3000 Interpreter]
    C --> D[iop::kernel Scheduler & Syscalls]
    D --> E["HLE Modules (libs.cpp)"]
    D --> F["I/O Services (io.cpp)"]
    C --> G["Hardware Registers (hw.hpp)"]
    G --> H[SPU2 Audio]
    G --> I[SIF Bridge]
    G --> J[CDVD & SIO2]
    
    subgraph IOP["IOP Subsystem"]
        C
        D
        E
        F
        G
        H
        I
        J
    end
```
*Sources: `runtime/src/iop/iop.hpp:1-82` [iop/iop.hpp](), `runtime/src/iop/kernel.cpp:1-50` [iop/kernel.cpp]()*

---

## Sub-Topics and Child Pages

### 5.1. IOP Kernel and Module Libraries
The IOP kernel (`runtime/src/iop/kernel.cpp`) manages threads, synchronization primitives (semaphores, mutexes, event flags), alarms, and system calls. It emulates the PlayStation 2 OS kernel environment expected by IRX modules, routing library calls through high-level function bindings (`libs.cpp`) and virtual file system services (`io.cpp`).
- For details, see [IOP Kernel and Module Libraries](#5.1).

### 5.2. SIF: EE-IOP Communication and RPC
The Subsystem Interface (SIF) facilitates data transfer and remote procedure calls between the Emotion Engine and the IOP. It handles SIF DMA channels, command packet queues, RPC binding, and emulates core system servers such as `fileio`, `loadfile`, and `iopheap`.
- For details, see [SIF: EE-IOP Communication and RPC](#5.2).

### 5.3. SPU2 Audio and IOP Hardware
The SPU2 subsystem manages the dual-core sound processor, voice channels, ADPCM decoding, ADSR volume envelopes, and hardware IRQs. The hardware controller (`hw.hpp`) handles memory-mapped I/O (MMIO), interrupt controllers, and DMA channels for peripheral devices.
- For details, see [SPU2 Audio and IOP Hardware](#5.3).

### 5.4. CDVD, Disc Access and Controllers
CDVD and `cdvdfsv` modules handle communication with optical media, reading raw sectors from ISO disc images. The SIO2 serial interface controller manages controllers (DualShock 2 pads) and memory cards.
- For details, see [CDVD, Disc Access and Controllers](#5.4).

---

## Core Code Entities

The IOP runtime centers around a few primary classes and structures defined across the IOP codebase:

| Entity Name | Location | Role |
| :--- | :--- | :--- |
| `ps2::iop::Cpu` | `runtime/src/iop/iop.hpp` [iop/iop.hpp:23-28]() | R3000 register file (`r[32]`, `hi`, `lo`, `pc`, `npc`, control registers). |
| `ps2::iop::kernel::Thread` | `runtime/src/iop/kernel.cpp` | IOP thread control block, priority, status (`kReady`, `kRun`, etc.), and thread context. |
| `ps2::iop::hw` | `runtime/src/iop/hw.hpp` [iop/hw.hpp:9-25]() | MMIO routing, interrupt controller, and DMA channel management. |
| `ps2::iop::register_hle` | `runtime/src/iop/iop.hpp` [iop/iop.hpp:62]() | Registers high-level emulation handlers for IOP library imports. |

```mermaid
title "IOP Control Flow and Execution Bridge"
graph LR
    EE["Emotion Engine"] -->| "SIF / MMIO" | HW["iop::hw::write"]
    HW --> INT["iop::hw::raise_interrupt"]
    INT --> KRN["iop::kernel"]
    KRN --> CPU["iop::execute"]
    CPU --> HLE["HLE Function Bindings"]
```
*Sources: `runtime/src/iop/iop.hpp:54-80` [iop/iop.hpp](), `runtime/src/iop/hw.hpp:14-21` [iop/hw.hpp]()*

---

