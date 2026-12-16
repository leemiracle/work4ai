<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 2 Core Emulation Systems · fetched 2026-11-16 -->

# Core Emulation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/cdrom.cc](src/core/cdrom.cc)
- [src/core/cdrom.h](src/core/cdrom.h)
- [src/core/psxinterpreter.cc](src/core/psxinterpreter.cc)
- [src/core/r3000a.cc](src/core/r3000a.cc)
- [src/core/r3000a.h](src/core/r3000a.h)
- [src/core/sstate.cc](src/core/sstate.cc)
- [src/core/sstate.h](src/core/sstate.h)
- [vsprojects/core/core.vcxproj](vsprojects/core/core.vcxproj)
- [vsprojects/core/core.vcxproj.filters](vsprojects/core/core.vcxproj.filters)
- [vsprojects/gui/gui.vcxproj](vsprojects/gui/gui.vcxproj)
- [vsprojects/gui/gui.vcxproj.filters](vsprojects/gui/gui.vcxproj.filters)

</details>



This document provides an overview of the fundamental emulation components that comprise the PlayStation 1 hardware emulation in PCSX-Redux. These systems work together to accurately recreate the behavior of the original PlayStation hardware, including the MIPS R3000A CPU, GPU rendering pipeline, memory subsystem, CD-ROM, SPU, and various I/O controllers.

For detailed information about specific subsystems, see [CPU Emulation](#2.1), [GPU Rendering](#2.2), [Memory Management](#2.3), [CD-ROM Subsystem](#2.4), [Sound Processing Unit (SPU)](#2.5), [Input/Output Systems](#2.6), and [Save States and Rewind](#2.7).

## System Architecture Overview

The core emulation architecture is built around several interconnected subsystems that mirror the original PlayStation hardware design. Each subsystem is implemented as a modular component with well-defined interfaces, allowing for different implementation strategies (such as interpreted vs. dynamic recompilation for the CPU, or software vs. hardware-accelerated rendering for the GPU).

### High-Level System Interaction

```mermaid
graph TB
    subgraph "Core Emulation Systems"
        CPU["R3000Acpu<br/>MIPS Processor"]
        GPU["GPU<br/>Graphics Processor"]
        Memory["Memory<br/>System RAM & VRAM"]
        HW["HW<br/>Hardware Registers"]
        DMA["DMA Controllers<br/>Direct Memory Access"]
        SPU["SPUInterface<br/>Sound Processor"]
        CDROM["CDRom<br/>Disc Controller"]
        SIO["SIO/SIO1<br/>Serial I/O"]
    end
    
    CPU --> Memory
    CPU --> HW
    GPU --> Memory
    GPU --> DMA
    HW --> DMA
    DMA --> Memory
    DMA --> SPU
    DMA --> GPU
    SPU --> Memory
    CDROM --> Memory
    SIO --> HW
    
    Memory --> CPU
    HW --> CPU
```

Sources: [src/core/psxemulator.h:69-94](), [src/core/r3000a.h:183-198](), [src/core/psxhw.cc:66-133]()

---

## 2.1 CPU Emulation

The CPU emulation subsystem executes MIPS R3000A instructions and manages execution state, interrupts, and cycle counting. PCSX-Redux provides both a reference instruction interpreter (`InterpretedCPU`) and high-performance dynamic recompilers for x86-64 (`DynaRecCPU`) and ARM64 platforms. It also handles coprocessor execution, including the Geometry Transformation Engine (COP2/GTE) and PGXP precision geometry processing.

For details, see [CPU Emulation](#2.1).

Sources: [src/core/r3000a.h:84-257](), [src/core/psxinterpreter.cc:84-104](), [src/core/r3000a.cc:40-55]()

---

## 2.2 GPU Rendering

The GPU subsystem processes GP0 and GP1 command streams, manages VRAM storage, and coordinates display synchronization. Rendering is handled through an abstract base class `PCSX::GPU` which supports multiple backends: an OpenGL hardware-accelerated renderer (`OpenGL_GPU`) and a high-accuracy software rasterizer (`SoftGPU`).

For details, see [GPU Rendering](#2.2).

Sources: [src/core/gpu.h:46-133](), [vsprojects/core/core.vcxproj.filters:124-126]()

---

## 2.3 Memory Management

The memory management system implements address translation via fast Look-Up Tables (LUTs) mapping the 4GB MIPS address space to physical WRAM, BIOS ROM, expansion memory, and hardware registers. This subsystem also integrates the Memory Sanitizer (`msan`) for uninitialized access detection, hardware I/O dispatch via the `HW` class, DMA channels, and the MDEC macroblock decoder.

For details, see [Memory Management](#2.3).

Sources: [src/core/psxmem.h:56-200](), [src/core/psxmem.cc:100-136](), [src/core/psxhw.cc:66-129]()

---

## 2.4 CD-ROM Subsystem

The CD-ROM emulation layer models the CXD1199 buffer/decoder chip and CD drive mechanics via the `CDRom` interface. It supports various disc image formats (CUE/BIN, MDS, PBP, ECM, CCD, TOC), PPF patching, ISO9660 reading, CDDA and XA audio decoding, and precise interrupt scheduling.

For details, see [CD-ROM Subsystem](#2.4).

Sources: [src/core/cdrom.h:42-100](), [src/core/cdrom.cc:45-144]()

---

## 2.5 Sound Processing Unit (SPU)

The Sound Processing Unit emulation manages ADPCM audio decoding, ADSR envelope generation, pitch interpolation, XA audio mixing, reverb effects, and noise generation via an asynchronous mixer thread. Audio output is delivered through an SDL backend, with full state serialization support for save states.

For details, see [Sound Processing Unit (SPU)](#2.5).

Sources: [src/core/spu.cc:1-25]()

---

## 2.6 Input/Output Systems

Input/output systems handle peripheral communication via the SIO serial controller (gamepads, multi-tap, and memory cards), the `PadsImpl` input abstraction layer supporting keyboard, mouse, and SDL gamepads with rumble, the `MemoryCard`/`PocketStation` storage classes, the SIO1 serial link cable server, and PIO expansion cart interfaces.

For details, see [Input/Output Systems](#2.6).

Sources: [src/core/sio.cc:1-50](), [src/core/pad.cc:1-50]()

---

## 2.7 Save States and Rewind

Save state serialization uses a Protobuf-based schema (`src/core/sstate.*`, `src/support/protobuf.h`) to capture complete machine state, including memory, registers, and per-subsystem data. The emulator also features a high-speed ring buffer in `PCSX::Emulator` enabling real-time rewind functionality.

For details, see [Save States and Rewind](#2.7).

Sources: [src/core/sstate.h:30-100](), [src/core/sstate.cc:36-60]()

---

