<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 3 Runtime (runner/) · fetched 2026-11-16 -->

# Runtime (runner/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/snes/dsp_regs.h](runner/src/snes/dsp_regs.h)
- [runner/src/snes/snes_regs.h](runner/src/snes/snes_regs.h)
- [runner/src/types.h](runner/src/types.h)
- [runner/src/util.c](runner/src/util.c)
- [runner/src/util.h](runner/src/util.h)

</details>



## Purpose and Scope

The `runner/` directory contains the complete runtime environment that hosts recompiled SNES code. It bridges the gap between statically translated C code and the host operating system by providing the core frame loop (`RtlRunFrame`), CPU execution infrastructure, an interpreter fallback bridge, and cycle-accurate or functional emulation of SNES hardware modules (PPU, APU, DMA, coprocessors). 

For details on specific subsystems, see the child sections below:
- [RTL Core and Frame Loop](#3.1)
- [CPU State and Execution Tiers](#3.2)
- [SNES Hardware Emulation](#3.3)
- [Save States, Rewind and Run-Ahead](#3.4)
- [Mods, Localization and Guarded Patches](#3.5)

```mermaid
graph TD
    subgraph "Host Layer"
        H["host_main.c"] -->|Calls| R["RtlRunFrame"]
    end
    subgraph "runner/ (Runtime)"
        R -->|Drives| C["common_rtl.c / common_cpu_infra.c"]
        C -->|Executes| AOT["Generated AOT Code"]
        C -->|Falls Back| INT["Interpreter / Interp Bridge"]
        C -->|Emulates Bus & HW| HW["runner/src/snes/"]
    end
    HW -->|PPU / DSP| OUT["Host Audio / Video Output"]

    style H fill:#fff,stroke:#000,stroke-width:1px
    style R fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style AOT fill:#fff,stroke:#000,stroke-width:1px
    style INT fill:#fff,stroke:#000,stroke-width:1px
    style HW fill:#fff,stroke:#000,stroke-width:1px
    style OUT fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/src/common_rtl.c:1-42](), [runner/src/common_cpu_infra.c:1-35]()

---

## 3.1 RTL Core and Frame Loop

The RTL (Runtime Library) core orchestrates game initialization via `SnesInit` [runner/src/common_cpu_infra.h:19-19] and manages the primary frame loop through `RtlRunFrame`. It handles game registration via `RtlRegisterGame` [runner/src/common_cpu_infra.h:111-144], tracks execution state, and coordinates audio buffer delivery to the host platform.

For a comprehensive breakdown of register dispatch, frame timing, and initialization hooks, see [RTL Core and Frame Loop](#3.1).

Sources: [runner/src/common_rtl.c:1-150](), [runner/src/common_cpu_infra.c:61-79]()

---

## 3.2 CPU State and Execution Tiers

Generated code interacts with the host through `CpuState`, which models the 65816 CPU registers, flags, and memory banks. The runtime utilizes a multi-tiered execution model consisting of statically recompiled (AOT) functions and an interpreter bridge (`interp_bridge.h`) that handles un-recompiled addresses or dynamic jumps via dispatch tables defined in `types.h` [runner/src/types.h:108-120].

For details on dispatch tables, tier-2 promotion tracking, and the AOT/interpreter bridge, see [CPU State and Execution Tiers](#3.2).

```mermaid
graph TD
    subgraph "Execution Tiers"
        PC["Guest PC / Jump Target"] -->|Lookup| DT["Dispatch Tables (types.h)"]
        DT -->|AOT Match| AOT["Recompiled C Function"]
        DT -->|Miss / Fallback| IB["Interp Bridge (interp_bridge.h)"]
        IB -->|Record Gap| T2["Tier-2 Capture Manifest"]
    end

    style PC fill:#fff,stroke:#000,stroke-width:1px
    style DT fill:#fff,stroke:#000,stroke-width:1px
    style AOT fill:#fff,stroke:#000,stroke-width:1px
    style IB fill:#fff,stroke:#000,stroke-width:1px
    style T2 fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/src/types.h:108-120](), [runner/src/common_cpu_infra.c:48-51]()

---

## 3.3 SNES Hardware Emulation

Hardware modules reside under `runner/src/snes/` and provide cycle-informed or functional emulation for the SNES peripheral set. This includes the system bus, PPU scanline renderer, APU/DSP audio engine, and various enhancement coprocessors.

For detailed documentation on specific hardware components, consult the following sub-topics:
- [System Bus, DMA and Timing](#3.3.1) — Core loop (`snes.c`), master clock, A/B bus, HDMA, and joypad auto-read.
- [PPU and Widescreen Rendering](#3.3.2) — Scanline rendering (`ppu.c`), priority buffers, widescreen margins, and shadow overlays (`ws_shadow.h`).
- [Audio: APU, DSP and MSU-1](#3.3.3) — SPC700 emulation (`apu.c`), DSP sound generation (`dsp.c`), and MSU-1 streaming.
- [Coprocessors (SuperFX, SA-1, CX4, DSP-1, S-DD1)](#3.3.4) — Enhancement chip modules, HLE gating, and test harnesses.

Sources: [runner/src/common_rtl.c:17-27](), [runner/src/common_cpu_infra.h:19-26]()

---

## 3.4 Save States, Rewind and Run-Ahead

The runtime includes robust support for snapshot serialization, enabling instant save states, rollback netcode integration, and frame-rewinding rings. Run-ahead execution models leverage speculative frame advancement via `RtlSetSpeculativeFrame` to reduce input latency on supported hosts.

For serialization internals, rollback state management, and fiber integration, see [Save States, Rewind and Run-Ahead](#3.4).

Sources: [runner/src/common_rtl.c:38-46](), [runner/src/common_cpu_infra.h:109-145]()

---

## 3.5 Mods, Localization and Guarded Patches

When compiled with `SNESRECOMP_ENABLE_MODS`, the runtime supports `.snesmod` package ingestion, plugin execution, catalog validation, runtime text translation, and guarded patching mechanisms to safely inject custom game logic or assets without corrupting guest memory integrity.

For mod package structures, plugin APIs, and runtime translation hooks, see [Mods, Localization and Guarded Patches](#3.5).

Sources: [runner/src/common_rtl.c:28-30]()

---

