<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [doc/img/8088mph_gallery_01.png](doc/img/8088mph_gallery_01.png)
- [doc/img/area5150_gallery_01.png](doc/img/area5150_gallery_01.png)
- [doc/img/martypc_debugger_01.png](doc/img/martypc_debugger_01.png)
- [doc/img/martypc_logo.png](doc/img/martypc_logo.png)
- [doc/img/martypc_multimon_01.png](doc/img/martypc_multimon_01.png)
- [doc/img/martypc_shader_01.png](doc/img/martypc_shader_01.png)
- [doc/img/windowed_shaders_01.png](doc/img/windowed_shaders_01.png)

</details>



This page introduces MartyPC, describes its goals and capabilities, and serves as the entry point for the rest of this wiki. It covers what the emulator is, which machines and devices it emulates, how the codebase is organized at a high level, and where to find more detailed documentation on each subsystem.

For detailed build instructions see [Getting Started](#2). For a full enumeration of emulated hardware with accuracy notes, see [Emulated Hardware Reference](#1.1). For the crate-by-crate breakdown of the workspace, see [Workspace and Crate Structure](#1.2).

---

## What Is MartyPC?

MartyPC is a cross-platform IBM PC emulator written in Rust. It targets the family of Intel 8088-based personal computers produced between 1981 and the mid-1980s, with a primary focus on **cycle-accurate emulation** of the CPU and peripheral hardware.

The project began as a learning exercise in Rust and has grown into a moderately full-featured emulator oriented toward retro software development and hardware research. Its distinguishing characteristic is that every CPU bus cycle is modeled explicitly — instructions execute in the same number of clock cycles they would on real hardware — validated against a physical Intel 8088 via the [Arduino8088](https://github.com/dbalsom/arduino_8088) hardware validator.

As of version **0.4.1** ([Cargo.toml:26]()), MartyPC passes the [8088 V2 Test Suite](https://github.com/SingleStepTests/8088) with **99.9997% cycle accuracy**.

The emulator runs on Windows, Linux, macOS, and WebAssembly (browser).

---

## Supported Machines

| Machine | Status | Notes |
|---|---|---|
| IBM PC 5150 (64K/256K) | Stable | Primary development target |
| IBM PC XT 5160 | Stable | With Xebec HDC or XT-IDE |
| IBM PCjr | Preliminary | Floppy still incomplete |
| Tandy 1000 | Preliminary | Mostly functional |
| Generic XT clone | Stable | Via machine config overlays |

---

## Key Capabilities

| Capability | Description |
|---|---|
| Cycle-accurate 8088 CPU | T-state level bus cycle modeling; BIU prefetch queue; validated against hardware |
| NEC V20 support | Native-mode instructions fully implemented; 8080 emulation mode added in 0.4.1 |
| Multi-video-card support | CGA, MDA, Hercules, EGA, VGA, TGA (PCjr/Tandy) |
| Bitstream disk emulation | Via [`fluxfox`](https://github.com/dbalsom/fluxfox); 10+ image formats; copy protection support |
| Debugger GUI | Disassembly, CPU state, memory viewer, peripheral state panels, breakpoints |
| CRT shader | Barrel distortion, scanline emulation, phosphor simulation, per-window presets |
| Hardware validation | Arduino8088 validator; instruction fuzzer; JSON test generation and execution |
| WebAssembly target | Full emulator running in a browser via `wasm32` target |

---

## High-Level Architecture

The codebase is organized as a Cargo workspace ([Cargo.toml:1-21]()) with three logical tiers.

**Tier 1 — Core:** Platform-independent emulation logic.  
**Tier 2 — Frontend Libraries:** Shared display, GUI, and audio abstractions.  
**Tier 3 — Binaries:** Executable targets for different platforms and use cases.

```mermaid
graph TD
    subgraph "Tier 3: Binaries"
        B1["martypc_eframe\n(default desktop)"]
        B2["martypc_headless\n(benchmark/test)"]
        B3["martypc_web_player_wgpu\n(WebAssembly)"]
        B4["martypc_desktop_wgpu\n(wgpu desktop)"]
        B5["martypc_launcher\n(Windows launcher)"]
    end

    subgraph "Tier 2: Frontend Libraries"
        F1["marty_frontend_common"]
        F2["marty_egui"]
        F3["marty_display_common"]
        F4["display_manager_wgpu"]
        F5["marty_videocard_renderer"]
        F6["marty_scaler_wgpu"]
        F7["marty_scaler_glow"]
        F8["marty_config"]
        F9["marty_web_helpers"]
        F10["marty_egui_common"]
        F11["marty_egui_wgpu"]
    end

    subgraph "Tier 1: Core"
        C1["marty_core\n(Machine, Bus, CPU, Devices)"]
        C2["marty_common\n(shared types/utils)"]
    end

    B1 --> F1
    B1 --> F2
    B1 --> F4
    B2 --> F1
    B3 --> F1
    B3 --> F9
    B4 --> F4

    F1 --> C1
    F2 --> C2
    F4 --> F3
    F4 --> F5
    F4 --> F6
    F5 --> C1
    F8 --> C2

    C1 --> C2
```

Sources: [Cargo.toml:1-21]()

---

## Core Emulation Subsystems

The `marty_core` crate contains all emulation logic. The diagram below maps major subsystems to their primary code locations within the crate.

```mermaid
graph LR
    subgraph "marty_core"
        M["Machine\n(orchestrator)"]
        BUS["BusInterface\n(memory + I/O dispatch)"]
        CPU808x["Intel808x\n(8088/8086 EU + BIU)"]
        CPUV20["NecVx0\n(V20/V30)"]
        DEV["Device Registry\n(IoDevice / MemoryMappedDevice traits)"]

        subgraph "Devices"
            CGA["CGA / MDA / EGA\n/ VGA / TGA / Hercules"]
            FDC["uPD765 FDC +\nfluxfox"]
            HDC["Xebec HDC /\nXtIde / JrIde"]
            PIT["8253 PIT"]
            PIC["8259 PIC"]
            PPI["8255 PPI"]
            DMA["8237 DMAC"]
            UART["8250 UART"]
            SND["PC Speaker /\nAdlib / SN76489\n/ Disney Sound Source"]
            EMS["LoTech EMS /\nFantasy EMS"]
        end
    end

    M --> BUS
    M --> CPU808x
    M --> CPUV20
    BUS --> DEV
    DEV --> CGA
    DEV --> FDC
    DEV --> HDC
    DEV --> PIT
    DEV --> PIC
    DEV --> PPI
    DEV --> DMA
    DEV --> UART
    DEV --> SND
    DEV --> EMS
    CPU808x --> BUS
    CPUV20 --> BUS
```

Sources: [README.md:58-103](), [Cargo.toml:3]()

---

## Frontend Architecture

The active desktop frontend is `martypc_eframe`, which uses a customized fork of [eframe](https://github.com/emilk/egui/tree/master/crates/eframe). Its GUI is built with [egui](https://github.com/emilk/egui). The frontend communicates with `marty_core` through an event-driven interface — the `GuiEvent` enum dispatches user actions to the emulation core, and display output flows from the core through `VideoRenderer` and `MartyScaler` to an on-screen surface.

```mermaid
flowchart LR
    subgraph "martypc_eframe binary"
        APP["eframe App\n(update loop)"]
        GUI["marty_egui\n(debug windows)"]
        DISP["EFrameDisplayManager\n(display_manager_wgpu)"]
        SND2["SoundInterface\n(rodio)"]
        INPUT["Keyboard / Mouse /\nGamepadInterface"]
    end

    subgraph "marty_core"
        MACHINE["Machine"]
    end

    APP -- "GuiEvent" --> MACHINE
    MACHINE -- "VideoFrameBuffer" --> DISP
    MACHINE -- "AudioSamples" --> SND2
    INPUT -- "key / mouse events" --> APP
    GUI -- "debug queries" --> MACHINE
    DISP -- "wgpu paint\ncallback" --> APP
```

Sources: [CHANGELOG.md:32-34](), [Cargo.toml:17]()

---

## Accuracy and Validation

MartyPC's 8088 implementation models the CPU at T-state granularity. The Bus Interface Unit (BIU) prefetch queue and the Execution Unit (EU) operate as separate pipelines, just as on the real chip.

Accuracy is verified by the **Arduino8088** hardware validator: the emulator and a physical CPU execute the same instruction in parallel, and their bus cycle traces are compared. This process was used to generate the [8088 V2 Test Suite](https://github.com/SingleStepTests/8088).

| Test Suite | Pass Rate |
|---|---|
| 8088 V2 (cycle-accurate) | 99.9997% |

Peripheral accuracy has been improved through dedicated hardware research: the 8253 PIT was analyzed with an Arduino, DMA timings were captured with an oscilloscope, and a custom bus sniffer was built with a logic analyzer.

Accuracy milestones:
- **April 2023** — Accurate enough to run *8088 MPH*
- **May 2023** — First emulator to reproduce all effects in *Area 5150*

Sources: [README.md:25-45](), [CHANGELOG.md:265-272]()

---

## Version Summary

| Version | Date | Notable Changes |
|---|---|---|
| 0.1.0 | 2023-05-29 | Initial preview |
| 0.1.2 | 2023-06-29 | CGA dynamic clocking; project restructured into library + frontend |
| 0.1.3 | 2023-07-06 | reenigne composite algorithm; egui/wgpu updates |
| 0.2.0 | 2024-04-01 | EGA; MDA; display manager framework; ROM/machine config framework |
| 0.2.1 | 2024-06-09 | NEC V20 CPU; Tandy 1000 / PCjr machines; TGA video; new BIU logic |
| 0.2.2 | 2024-06-22 | LoTech 2MB EMS; game port / joystick; PCjr cartridge slots |
| 0.4.0 | 2025-05-11 | VGA; eframe frontend; Adlib/SN76489/Disney Sound; fluxfox disks; XT-IDE; jr-IDE |
| 0.4.1 | 2025-05-31 | V20 8080 emulation mode; various bug fixes |

For the full change history see [Changelog and Version History](#1.3).

Sources: [CHANGELOG.md:1-590]()

---

## Wiki Navigation

| Section | Content |
|---|---|
| [Emulated Hardware Reference](#1.1) | Full table of all emulated devices with accuracy notes |
| [Workspace and Crate Structure](#1.2) | All crates, their roles, and the dependency graph |
| [Changelog and Version History](#1.3) | Milestone summary across all releases |
| [Getting Started](#2) | Build prerequisites, platform instructions, feature flags |
| [Building MartyPC](#2.1) | Detailed per-platform build steps, CI workflows |
| [Main Configuration Reference](#2.2) | `martypc.toml` key reference |
| [Machine Configuration Files](#2.3) | TOML machine configs and the overlay system |
| [Core Emulation](#3) | `marty_core` internals: `Machine`, `BusInterface`, execution loop |
| [CPU Emulation](#3.1) | Common `Cpu` trait, multi-CPU model |
| [Intel 808x Implementation](#3.1.1) | 8088/8086 T-state cycle model, BIU/EU pipeline |
| [NEC Vx0 Implementation](#3.1.2) | V20/V30 native and 8080 emulation modes |
| [CPU Validation and Fuzzing](#3.1.3) | Arduino8088 validator, test generation |
| [System Bus and Machine](#3.2) | `BusInterface`, ROM loading, `MachineBuilder` |
| [Device Emulation Overview](#3.3) | `IoDevice`, `MemoryMappedDevice`, device registry |
| [Frontend Architecture](#4) | Frontend layer overview, eframe/egui integration |
| [GUI Components and Debugger](#4.5) | Debug windows, CPU viewer, memory/disassembly views |
| [Development and Tooling](#5) | VS Code tasks, launch configs, wasm-pack workflow |

---

