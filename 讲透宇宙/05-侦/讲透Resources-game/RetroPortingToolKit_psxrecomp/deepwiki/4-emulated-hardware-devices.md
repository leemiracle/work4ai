<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 4 Emulated Hardware Devices · fetched 2026-11-16 -->

# Emulated Hardware Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/RECURSION_BUG.md](docs/RECURSION_BUG.md)
- [runtime/include/cdrom.h](runtime/include/cdrom.h)
- [runtime/include/dma.h](runtime/include/dma.h)
- [runtime/include/interrupts.h](runtime/include/interrupts.h)
- [runtime/include/mod_resident.h](runtime/include/mod_resident.h)
- [runtime/include/sio.h](runtime/include/sio.h)
- [runtime/include/spu.h](runtime/include/spu.h)
- [runtime/src/cdrom.c](runtime/src/cdrom.c)
- [runtime/src/crash_trace.c](runtime/src/crash_trace.c)
- [runtime/src/dma.c](runtime/src/dma.c)
- [runtime/src/freeze_heartbeat.c](runtime/src/freeze_heartbeat.c)
- [runtime/src/interrupts.c](runtime/src/interrupts.c)
- [runtime/src/memory.c](runtime/src/memory.c)
- [runtime/src/mod_guest_services.c](runtime/src/mod_guest_services.c)
- [runtime/src/mod_resident.cpp](runtime/src/mod_resident.cpp)
- [runtime/src/sio.c](runtime/src/sio.c)
- [runtime/src/spu.c](runtime/src/spu.c)
- [runtime/src/traps.c](runtime/src/traps.c)

</details>



This section provides a high-level overview of the simulated PlayStation 1 (PS1) hardware devices emulated within the `runtime/src` directory of the `psxrecomp` project. These devices closely model the behavior of the original PS1 peripherals, enabling faithful execution of games and BIOS code in the native runtime. Rather than deep technical detail, this page outlines the key functional components and their interrelations, and directs readers to child pages that cover each device's implementation and subtleties in detail.

---

## Purpose and Scope

The `psxrecomp` runtime simulates several significant hardware devices integral to the PS1 architecture. These peripheral subsystems include media handling (CD-ROM and audio), data transfer mechanisms (DMA and MDEC), input/output (controllers, serial I/O, memory cards), and hardware assist for geometry transformations (GTE and PGXP). Together, they form the essential bridge between the PS1 guest code and the host platform's native environment.

The hardware emulation here is done as pure software models with no reliance on host BIOS or other external components. The implemented devices handle register-level access, IRQ signaling, timed events, DMA transfers, and media stream decoding to reproduce PS1 system behavior at cycle-accurate or near cycle-accurate fidelity where required.

---

## Major Emulated Hardware Components

The runtime directory contains device implementations as separate source files grouped by subsystem. Each device exposes MMIO addresses and interrupts to the CPU, manages internal state machines and FIFOs, and integrates with the global interrupt controller and DMA system.

### CD-ROM, Disc Images, and SPU Audio

The CD-ROM subsystem emulates the PS1 optical drive controller at the hardware register level, including the overlay-controlled IRQ line signaling (`i_stat` bit 2). It supports multiple disc image formats, media tray and lid state simulation, and ISO sector read operations through a C++ ISOReader backend with a C wrapper.

Sector data buffering models hardware sector FIFOs and timing delays to reflect realistic seek and read latencies. The component also handles XA CD audio decoding and SPU audio mixing with configurable speed and turbo modes. Disc licensing region strings (`"SCEA"`, `"SCEE"`, `"SCEI"`) are reported to the BIOS based on the mounted image.

For details, see the child page: [CD-ROM, Disc Images and SPU Audio](#4.1).

### DMA and MDEC Video Decoder

DMA emulation models all 7 PS1 DMA channels, delivering synchronous or cycle-budgeted asynchronous data transfers between CPU memory and devices such as the GPU and MDEC. A GPU linked-list DMA mode and the ordering-table clear (OTC) channel implement hardware-typical behavior.

The MDEC (motion decoder) handles video decode operations used for FMV playback, tightly integrated with DMA to provide backpressure and timing accuracy. DMA execution stages track word counts and maintain provenance for debugging and tracing.

To learn more, see the child page: [DMA and MDEC](#4.2).

### Controllers, SIO and Memory Cards

The Serial I/O (SIO0) controller manages PS1 controller ports and memory card communication through software modeling of the serial protocol. It supports digital and analog input, multitap devices (SCPH-1070), device configuration commands, rumble motor controls, and pad state polling.

Analog stick emulation implements the DualShock poll response format; type switching is enforced atomically at bus-idle boundaries to maintain coherence. The memory card subsystem interprets device file formats and file IO for persistent storage.

For a comprehensive overview, see [Controllers, SIO and Memory Cards](#4.3).

### GTE and PGXP Precision Geometry Engine

The Geometry Transformation Engine (GTE) is a coprocessor model that emulates the PS1’s fixed-function vector math hardware used to accelerate 3D transformations. This includes command emulation, register layout, and lookup tables for division and clipping.

PGXP is an extra precision enhancement layer that improves geometry accuracy through shadow value propagation, NCLIP precision improvements, and projection scale corrections. It also incorporates a geometry correction cache for efficient shader-like adjustments at runtime.

Consult the child page [GTE and PGXP Precision](#4.4) for full details.

---

## Interrelation and Global Integration

All these devices interact with shared core systems such as the interrupt controller (`interrupts.c`), scheduling (`psx_scheduler.h`), and memory map (`memory.c`). For example:

- The CD-ROM issues IRQs via `i_stat` bit 2, monitored centrally.
- DMA channel registers are exposed for device data flow control and trigger interrupt delivery.
- The SIO controller raises interrupts on serial transfer completion (`i_stat` bit 7).
- SPU audio (sound processing unit) playback is integrated with CD-ROM XA audio streaming.
- The GTE geometry pipeline's results influence primitive draws scheduled by the GPU emulator.

These devices' lifecycles are managed in the native runtime's main loop, with cycle advances invoking peripheral tick functions, DMA transfers executing accordingly, and interrupt checks performed at dispatch boundaries.

### Mapping of Natural Language Devices to Code Entities

```mermaid
graph TD
    A[CD-ROM Controller] -->|implemented in| B(runtime/src/cdrom.c)
    A --> C(ISOReader C++ backend - iso_reader_c.cpp)
    D[DMA Controller] -->|all channels in| E(runtime/src/dma.c)
    E -->|MDEC support| F(runtime/src/mdec.c) 
    G[SIO Controller (Pads & Memcards)] -->|SIO0 protocol| H(runtime/src/sio.c)
    I[SPU Audio Unit] -->|ADPCM voices, DSP| J(runtime/src/spu.c)
    K[GTE (Geometry Engine)] -->|Command emulation| L(runtime/src/gte.c)
    L -->|PGXP precision corrections| M(runtime/src/pgxp.c)
```

### Peripheral Interrupt Integration Overview

```mermaid
graph LR
    Subgraph Interrupt Controller (interrupts.c)
    IC
    end
    CDROM --> |raises IRQ bit 2| IC
    DMA --> |raises IRQ bits per channel| IC
    SIO --> |raises IRQ bit 7| IC
    SPU --> |raises IRQ bit 9| IC
```

---

## Links to Detailed Child Pages

The following subsections each have their own dedicated pages with source-level insights, register definitions, timing diagrams, and emulation nuances:

- **[CD-ROM, Disc Images and SPU Audio](#4.1)**  
  Covers the CD-ROM controller emulation, disc image handling, tray/lid simulation, IRQ delivery, XA audio and SPU sound mixing.

- **[DMA and MDEC](#4.2)**  
  Details the DMA subsystem: all channel handlers, GPU-linked-list DMA, MDEC video decode operations and DMA timing fidelity.

- **[Controllers, SIO and Memory Cards](#4.3)**  
  Focuses on SIO0 serial controller, multitap support, pad analog/digital protocols, memory card IO, input handling and host interfacing.

- **[GTE and PGXP Precision](#4.4)**  
  Examines GTE command emulation, CPUState register layout, division tables, geometry correction caches, and PGXP precision methods.

---

## Summary

The emulated hardware device components in `psxrecomp`'s runtime are modeled with meticulous fidelity at the register and timing levels, forming the essential glue between the static recompiled MIPS modules and the host platform. Each device interacts with the global interrupt framework and cycle scheduler to ensure accurate event timing and state transitions, resulting in a runtime environment capable of executing PlayStation games faithfully.

For in-depth exploration of each peripheral subsystem, please navigate to the respective child page linked above.

---

## Sources

- `runtime/src/cdrom.c:1-157` — CD-ROM controller, IRQ, disc image interface  
- `runtime/src/dma.c:1-168` — DMA channels, MDEC, GPU DMA linked-list mode  
- `runtime/src/sio.c:1-154` — SIO pad/memcard controller, multitap, pad state  
- `runtime/src/spu.c:1-156` — SPU sound processing, ADPCM voices, IRQ model  
- `runtime/include/cdrom.h:1-145` — CD-ROM interface API  
- `runtime/include/sio.h:1-148` — SIO controller interface  
- `runtime/include/dma.h`, `runtime/include/spu.h` (referenced indirectly)  
- `runtime/src/interrupts.c:1-143` — Interrupt delivery core  
- `runtime/src/memory.c:1-178` — Memory map and MMIO coordination relevant to device IRQs  
- `runtime/src/traps.c:1-154` — Trap and exception integration mentioning device IRQ contexts  

---

# Child pages:

### 4.1 CD-ROM, Disc Images and SPU Audio  
### 4.2 DMA and MDEC  
### 4.3 Controllers, SIO and Memory Cards  
### 4.4 GTE and PGXP Precision

---

