<!-- source: DeepWiki mcp.deepwiki.com · repo arcanite24/gb-recompiled · page 3 Runtime Library (libgbrt) · fetched 2026-11-16 -->

# Runtime Library (libgbrt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/include/gbrt.h](runtime/include/gbrt.h)
- [runtime/src/gbrt.c](runtime/src/gbrt.c)
- [runtime/src/interpreter.c](runtime/src/interpreter.c)

</details>



The **libgbrt** library is the backbone of the recompiled Game Boy environment. While `gbrecomp` translates Game Boy instructions into C, those generated functions rely on `libgbrt` to provide the emulated hardware context, memory bus logic, and subsystem timing (PPU, APU, and Timer). It acts as the glue between the recompiled logic and the host platform's hardware.

### System Overview

The library is designed around the `GBContext` structure, which represents the entire state of a Game Boy. The generated code receives a pointer to this context and interacts with it via memory access functions and cycle-synchronization calls.

#### Core-to-Hardware Mapping
The following diagram illustrates how the generated C code interacts with the `libgbrt` components and how those components map to the emulated hardware.

**Diagram: libgbrt Component Interaction**
```mermaid
graph TD
    subgraph "Generated Code Space"
        GC["Generated C Functions"]
        GD["gb_dispatch()"]
    end

    subgraph "libgbrt Core (Code Entity Space)"
        CTX["GBContext [runtime/include/gbrt.h]"]
        BUS["gb_read8 / gb_write8 [runtime/src/gbrt.c]"]
        SYNC["gb_sync [runtime/src/gbrt.c]"]
    end

    subgraph "Subsystems"
        PPU["ppu_tick [runtime/src/ppu.c]"]
        APU["gb_audio_step [runtime/src/audio.c]"]
        INT["gb_interpret [runtime/src/interpreter.c]"]
    end

    GC -->|Updates Regs/PC| CTX
    GC -->|Memory Access| BUS
    GC -->|Cycle Advancement| SYNC
    SYNC -->|Timing| PPU
    SYNC -->|Timing| APU
    BUS -->|Unmapped Address| INT
    GD --> GC
```
**Sources:** [runtime/include/gbrt.h:132-315](), [runtime/src/gbrt.c:38-40](), [runtime/src/interpreter.c:105-120]()

---

### GBContext & Memory Bus
The `GBContext` structure encapsulates all CPU registers (AF, BC, DE, HL, SP, PC), interrupt states, and memory banks. The memory bus handles the complex banking logic required for MBC1, MBC2, MBC3, and MBC5 cartridges. It also enforces hardware-level restrictions, such as blocking OAM access during DMA transfers or VRAM access during specific PPU modes.

For details, see [GBContext & Memory Bus](#3.1).

**Sources:** [runtime/include/gbrt.h:132-210](), [runtime/src/gbrt.c:16-20]()

---

### PPU (Pixel Processing Unit)
The PPU emulation implements a cycle-accurate state machine that transitions through four modes: OAM Scan, Drawing, H-Blank, and V-Blank. It handles background, window, and sprite rendering with support for both DMG and CGB (Color) palettes. The PPU provides the final framebuffer to the platform layer via `ppu_get_framebuffer`.

For details, see [PPU (Pixel Processing Unit)](#3.2).

**Sources:** [runtime/src/ppu.c:1-50](), [runtime/include/gbrt.h:114-114]()

---

### APU (Audio Processing Unit)
The APU provides four-channel sound synthesis (two pulse channels, one wave channel, and one noise channel). It is driven by the `DIV` register's frame sequencer and generates fixed-point samples at 44100 Hz. The system includes high-pass filtering and DC-offset removal to ensure high-quality audio output across different host platforms.

For details, see [APU (Audio Processing Unit)](#3.3).

**Sources:** [runtime/src/audio.c:1-100](), [runtime/include/gbrt.h:42-42]()

---

### Interpreter & Differential Execution
`libgbrt` includes a fallback SM83 interpreter (`gb_interpret`) used when the CPU jumps to an address that was not identified during static analysis. Additionally, a "Differential Execution" mode allows running the recompiled code and the interpreter in lock-step to verify state parity (registers, RAM, and I/O) after every instruction, which is essential for debugging.

For details, see [Interpreter & Differential Execution](#3.4).

**Sources:** [runtime/src/interpreter.c:105-138](), [runtime/include/gbrt.h:68-86]()

---

### Platform Layer (SDL2)
The platform layer abstracts host-specific concerns like window management, input polling, and audio playback. It uses SDL2 by default and provides a set of callbacks (`GBPlatformCallbacks`) for the runtime to request frame rendering or battery RAM persistence. This layer also manages frame pacing to maintain the Game Boy's native ~59.7 Hz refresh rate.

For details, see [Platform Layer (SDL2)](#3.5).

**Sources:** [runtime/include/gbrt.h:113-124](), [runtime/src/gbrt.c:5-5]()

---

### Hardware State Mapping
The following table maps Game Boy hardware concepts to their corresponding definitions in the `libgbrt` source code.

| Hardware Component | Code Entity | File Path |
| :--- | :--- | :--- |
| **CPU Registers** | `struct GBContext` | [runtime/include/gbrt.h:132-153]() |
| **Interrupt Flags** | `ctx->io[0x0F]` (IF), `ctx->io[0xFF]` (IE) | [runtime/include/gbrt.h:205-205]() |
| **Memory Bus** | `gb_read8` / `gb_write8` | [runtime/src/gbrt.c:105-128]() |
| **OAM DMA** | `ctx->dma` | [runtime/include/gbrt.h:172-179]() |
| **CGB HDMA** | `ctx->hdma` | [runtime/include/gbrt.h:182-190]() |
| **MBC State** | `ctx->mbc` | [runtime/include/gbrt.h:212-225]() |

**Sources:** [runtime/include/gbrt.h:132-225](), [runtime/src/gbrt.c:1-50]()

---

