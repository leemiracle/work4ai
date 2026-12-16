# Page: Overview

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

# Page: Emulated Hardware Reference

# Emulated Hardware Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [doc/img/8088mph_gallery_01.png](doc/img/8088mph_gallery_01.png)
- [doc/img/area5150_gallery_01.png](doc/img/area5150_gallery_01.png)
- [doc/img/martypc_debugger_01.png](doc/img/martypc_debugger_01.png)
- [doc/img/martypc_logo.png](doc/img/martypc_logo.png)
- [doc/img/martypc_multimon_01.png](doc/img/martypc_multimon_01.png)
- [doc/img/martypc_shader_01.png](doc/img/martypc_shader_01.png)
- [doc/img/windowed_shaders_01.png](doc/img/windowed_shaders_01.png)

</details>



This page is a comprehensive reference for all hardware components emulated by MartyPC. Each entry includes the component's accuracy level and known limitations. This page describes *what* is emulated; for implementation details, see the following related pages:

- CPU implementation internals: [3.1](#3.1), [3.1.1](#3.1.1), [3.1.2](#3.1.2)
- System bus architecture and device dispatch: [3.2](#3.2)
- Storage device implementation: [3.3.1](#3.3.1)
- Memory expansion implementation: [3.3.2](#3.3.2)
- Video, sound, and input implementation: [3.3.3](#3.3.3)
- Machine configuration file format: [2.3](#2.3)

---

## Supported Machine Types

MartyPC emulates four machine families. Hardware configurations are defined in TOML machine configuration files and assembled by `MachineBuilder` using a base configuration plus optional overlay files. See [2.3](#2.3) for the configuration schema.

| Machine | Config Identifier | Default CPU | Default Video | Default Storage |
|---|---|---|---|---|
| IBM PC (64K board) | `Ibm5150v64K` | Intel 8088 | CGA | µPD765 FDC |
| IBM PC (256K board) | `Ibm5150v256K` | Intel 8088 | CGA | µPD765 FDC |
| IBM XT | `Ibm5160` / `ibm5160_xtide` | Intel 8088 | CGA | µPD765 FDC + XtIDE |
| IBM PCjr | `IbmPCjr` | Intel 8088 | TGA | µPD765 FDC, jr-IDE |
| Tandy 1000 | `Tandy1000` | Intel 8088 | TGA | µPD765 FDC |

Any 8088-based machine can substitute the CPU for a NEC V20 by applying the `cpu_v20` overlay.

Sources: [README.md:51-53](), [CHANGELOG.md:292-300]()

---

## Device Architecture Overview

The following diagram maps hardware categories to the key struct and trait names used in the codebase. All devices are registered with `BusInterface`, which dispatches I/O port reads/writes and memory-mapped I/O via the `IoDevice` and `MemoryMappedDevice` traits.

**Diagram: Hardware Device Categories and Key Code Entities**

```mermaid
flowchart LR
    BusIF["BusInterface"]

    subgraph CPULayer["CPU (Cpu trait)"]
        I8088["Intel 8088 / 8086 (808x)"]
        NecVx0["NecVx0 (V20/V30)"]
    end

    subgraph ChipsetLayer["System Chipset (IoDevice)"]
        PPI["i8255 PPI"]
        PIC["i8259 PIC"]
        PIT["i8253 PIT"]
        DMAC["i8237 DMAC"]
        UART["i8250 UART"]
        ParPort["Parallel Port"]
        GamePortDev["Game Port"]
    end

    subgraph VideoLayer["Video (IoDevice + MemoryMappedDevice)"]
        CGACard["CGA (MC6845)"]
        MDACard["MDA (MC6845)"]
        HercCard["Hercules (MDA subtype)"]
        EGACard["EGA"]
        VGACard["VGA"]
        TGACard["TGA (PCjr / Tandy)"]
    end

    subgraph SoundLayer["Sound (IoDevice)"]
        PCSpeaker["PC Speaker (via PIT)"]
        AdlibCard["AdlibCard (opl3-rs)"]
        SN76489Dev["SN76489"]
        DisneySSCard["DisneySSCard"]
    end

    subgraph StorageLayer["Storage (IoDevice)"]
        uPD765["uPD765 FDC (fluxfox)"]
        XebecHDC["XebecHDC (20MB)"]
        XtIdeCtrl["XtIdeController"]
        JrIdeCtrl["JrIdeController"]
        AtaDev["AtaDevice"]
    end

    subgraph MemLayer["Memory Expansion (MemoryMappedDevice)"]
        LoTechEMS["LoTech 2MB EMS"]
        FantasyEMS["Fantasy EMS 4.0"]
        GenericMem["Generic Memory Card"]
    end

    subgraph InputLayer["Input"]
        KbdCtrl["Keyboard Controller"]
        SerMouse["Serial Mouse (via UART)"]
        LightPenDev["Light Pen"]
    end

    BusIF --> CPULayer
    BusIF --> ChipsetLayer
    BusIF --> VideoLayer
    BusIF --> SoundLayer
    BusIF --> StorageLayer
    BusIF --> MemLayer
    BusIF --> InputLayer
```

Sources: [README.md:57-103](), [CHANGELOG.md:41-93]()

---

## CPUs

| CPU | Struct / Module | Accuracy | Notes |
|---|---|---|---|
| Intel 8088 | `808x` | Cycle-accurate | Passes 8088 V2 Test Suite at 99.9997% cycle accuracy. Validated against real hardware via Arduino8088. Full BIU/EU pipeline, prefetch queue, and T-state modeling. |
| Intel 8086 | `808x` (8086 subtype) | Cycle-accurate | Shares 8088 implementation with 16-bit data bus. Added in v0.4.0. |
| NEC V20 | `NecVx0` | Instruction-accurate | All native-mode instructions implemented and validated against hardware. 8080 emulation mode added in v0.4.1 (preliminary). Cycle timings not yet adjusted from 8088 baseline. |

Adding a V20 to any machine is done via the `cpu_v20` overlay in the machine configuration. For implementation details, see [3.1.1](#3.1.1) (808x) and [3.1.2](#3.1.2) (NEC Vx0).

Sources: [README.md:58-61](), [README.md:25-29](), [CHANGELOG.md:283-291](), [CHANGELOG.md:1-18]()

---

## System Chipset

These devices represent the standard PC/XT system board logic. All implement the `IoDevice` trait and register their I/O port ranges on the `BusInterface`.

| Component | Chip | Accuracy | Notes |
|---|---|---|---|
| Programmable Peripheral Interface | 8255 PPI | High | Handles keyboard shift register, DIP switches, memory configuration. Supports Turbo XT "turbo bit". PCjr and Tandy 1000 variants include machine-specific PPI behavior. |
| Programmable Interrupt Controller | 8259 PIC | Moderate | Core interrupt dispatch is functional. Priority rotation and nested interrupt modes are not implemented. Edge-triggered mode and IRQ masking are emulated. |
| Programmable Interval Timer | 8253 PIT | High | Highly accurate. Supports all timer modes including PWM audio output for the PC speaker. Counter write latency modeled. |
| DMA Controller | 8237 DMAC | Moderate | DMA transfers are currently approximated rather than cycle-accurately timed. DRAM refresh DMA is simulated via a scheduling system rather than real bus cycles. |
| UART | 8250 UART | Moderate | Supports serial mouse emulation and serial passthrough. Significant fixes applied in v0.2.2. PCjr-specific keyboard handling on UART supported. |
| Parallel Port | LPT | Basic | Detected by BIOS. Not functional beyond detection; used as attachment point for Disney Sound Source. |
| Game Port | IBM Game Port | Moderate | Two 2-button, 2-axis analog joysticks assumed connected. Host gamepad or keyboard mapping supported. See [4.4](#4.4). |

Sources: [README.md:62-70](), [CHANGELOG.md:361-366](), [CHANGELOG.md:496-512]()

---

## Video Devices

MartyPC simulates the complete display field including overscan and sync periods. All video cards implement both `IoDevice` (for register access) and `MemoryMappedDevice` (for VRAM).

### Video Card Hierarchy

**Diagram: Video Card Inheritance and CRTC Relationships**

```mermaid
flowchart TD
    MC6845["MC6845 CRTC"]
    CGACard["CGACard"]
    MDACard["MDACard"]
    HercCard["HerculesCard"]
    EGACard["EGACard"]
    VGACard["VGACard"]
    TGACard["TGACard"]
    PCjrCard["PCjr Video (TGA subtype)"]

    MC6845 --> CGACard
    MC6845 --> MDACard
    MDACard -- "optional mode" --> HercCard
    CGACard -- "techniques" --> EGACard
    EGACard -- "extended" --> VGACard
    TGACard -- "subtype" --> PCjrCard
```

Sources: [README.md:71-78](), [CHANGELOG.md:302-313](), [CHANGELOG.md:418-450]()

### Video Device Reference

| Card | Clock Model | Key Features | Accuracy | Limitations |
|---|---|---|---|---|
| CGA | Cycle or character (dynamic) | Full display field including overscan, composite output via reenigne's algorithm, CGA snow emulation, light pen support | High | CGA snow not 100% accurate |
| MDA | Character | 9-dot character clock, underline attribute, LPT port integration | High | Slower to emulate than EGA due to 9-dot alignment |
| Hercules | Character | Extends MDA with graphics mode (720×348) | High | Implemented as optional mode of `MDACard` |
| EGA | Character | MC6845-independent; models all 5 LSI chips, per-scanline pel panning, line compare, redefinable fonts, vsync interrupts, CGA compatibility mode | Moderate | Some obscure registers unimplemented; may have visual glitches with certain drivers |
| VGA | Character | Mode 13h (320×200 256-color), ModeX/Y (Mode 13h chain-4 unchained), based on EGA implementation at 28 MHz | Preliminary | Work in progress; scrolling may produce glitches; performance-intensive |
| TGA | Character | PCjr/Tandy Video Gate Array; uses system RAM for VRAM via `MemoryMappedDevice` MMIO passback; hi-res 640×200 2bpp, 256K aperture support | Moderate | Floppy disk operation on PCjr incomplete |

Sources: [README.md:71-78](), [CHANGELOG.md:43-47](), [CHANGELOG.md:160-165](), [CHANGELOG.md:302-313]()

---

## Sound Devices

| Device | Implementation | Accuracy | Notes |
|---|---|---|---|
| PC Speaker | Driven by `i8253 PIT` channel 0 | High | Produces PWM audio from timer output. Capable of PCM-quality output in demos. No dedicated device struct; output is derived from PIT. |
| Adlib Music Card | `AdlibCard` via `opl3-rs` (Nuked-OPL3 bindings) | High | OPL2 synthesis via Nuked-OPL3 library. CPU-intensive. Available on any machine via overlay. |
| SN76489 | `SN76489` | Moderate | 3-voice PSG found in IBM PCjr and Tandy 1000. Installed automatically on PCjr and Tandy 1000 machines. Debug window shows per-channel UV meters and oscilloscope view. |
| Disney Sound Source | `DisneySSCard` | Moderate | 16-sample FIFO parallel DAC. Requires a parallel port adapter configured in the machine. Compatible with Wolf 3D, Prince of Persia, and Disney titles. |

Sources: [README.md:79-84](), [CHANGELOG.md:62-76]()

---

## Storage Devices

Floppy disk image support is provided by the `fluxfox` library, which enables bitstream-level emulation and copy protection support. Hard disk images use the VHD format.

| Device | Struct | Disk Format | Accuracy | Notes |
|---|---|---|---|---|
| µPD765 FDC | `FloppyDiskDrive` / `FDC uPD765` | Via `fluxfox`: TD0, IMD, PSI, TC, PRI, MFM, HFE, 86f, MFI, SCP, RAW, ZIP/directory | Moderate | Supports DOS, Minix, and several copy-protected titles. Not as accurate as real hardware; image loading is multithreaded. |
| IBM/Xebec 20MB HDC | `XebecHDC` | VHD (fixed, 20MB single geometry) | Moderate | Single supported geometry of 20MB. Available as `ibm5160_hdd` overlay. |
| XT-IDE Rev 2 | `XtIdeController` | VHD (fixed, wide geometry selection), ATA | Moderate | Default for `ibm5160_xtide`. Open-source BIOS; supports wide range of geometries. Not all ATA commands implemented. VHDs are compatible with 86Box. |
| jr-IDE | `JrIdeController` | VHD (fixed), ATA, LBA | Moderate | Provides PCjr with IDE hard disk and 736K conventional memory backfill. RTC and flash features not yet emulated. |
| PCjr Cartridge | ROM overlay | JRipCart (`.JRC`) | N/A | Cartridge insertion or removal triggers a machine reboot. Browsable from GUI. |

### Supported Floppy Image Formats

| Format | Extension | Notes |
|---|---|---|
| TeleDisk | `.td0` | Read |
| ImageDisk | `.imd` | Read |
| PCE Sector Image | `.psi` | Read |
| TransCopy | `.tc` | Read |
| PCE Bitstream | `.pri` | Read/Write |
| HxC Bitstream | `.mfm` | Read |
| HxC Floppy | `.hfe` (v1) | Read |
| 86Box Disk Image | `.86f` | Read/Write |
| MAME Floppy | `.mfi` | Read |
| SuperCardPro | `.scp` | Read |
| Kryoflux stream set | RAW | Read |
| Directory or ZIP | — | Dynamically built as FAT12 via `rust-fatfs` |

Sources: [README.md:85-94](), [CHANGELOG.md:82-120](), [CHANGELOG.md:48-61]()

---

## Memory Expansion

| Device | Struct | Standard | Capacity | Notes |
|---|---|---|---|---|
| LoTech 2MB EMS Board | `LoTechEMS` | EMS 3.2 | Up to 2MB | I/O base address and window segment configurable. Must match real hardware-supported values for drivers to work. Added via `lotech_ems` overlay. |
| Fantasy EMS 4.0 | `FantasyEMS` | EMS 4.0 | Configurable | VLSI SCAMP-based register scheme. Supports conventional memory backfill. See [3.3.2](#3.3.2). |
| Generic Memory Card | — | N/A | Any | Conventional RAM cards at arbitrary address/size. Supports ISA bus or PCjr SideCar slot. Non-contiguous memory regions are possible. |
| PCjr Memory Sidecar | `pcjr_memory_sidecar` (overlay) | N/A | +512K | Brings PCjr from 128K to 640K conventional memory. |

Sources: [README.md:95-98](), [CHANGELOG.md:77-80](), [CHANGELOG.md:200-208]()

---

## Input Devices

| Device | Implementation | Notes |
|---|---|---|
| IBM Model F Keyboard | `KeyboardController` | Low-level shift register emulation via 8255 PPI. Configurable typematic rate and delay. International layout translation files supported. |
| Tandy 1000 Keyboard | `KeyboardController` | Machine-specific variant. |
| PCjr Keyboard | `KeyboardController` | NMI-on-keypress and scancode serializer implemented. Serial protocol has some remaining bugs. |
| Serial Mouse | `SerialMouse` (via `i8250 UART`) | Standard Microsoft serial mouse protocol. Attachable to any configured COM port. |
| Game Port Joystick | `GamePort` | Two 2-axis 2-button joysticks. Input from physical gamepad (`gilrs`) or configurable keyboard keys. Automatically installed on PCjr and Tandy 1000. |
| Light Pen | `LightPen` | Emulated for CGA and PCjr video adapters. Toggle between mouse and light pen capture mode from the input menu. |

Sources: [README.md:99-103](), [CHANGELOG.md:148-153](), [CHANGELOG.md:209-215]()

---

## Machine-to-Hardware Availability Matrix

The following diagram shows which hardware is present by default for each machine type, versus requiring an overlay.

**Diagram: Machine Type Default Hardware (MachineConfiguration)**

```mermaid
flowchart LR
    subgraph Machines["Machine Configurations"]
        M5150v64["Ibm5150v64K"]
        M5150v256["Ibm5150v256K"]
        M5160["Ibm5160 (ibm5160_xtide)"]
        MPCjr["IbmPCjr"]
        MTandy["Tandy1000"]
    end

    subgraph VideoDevices["Video"]
        VCGA["CGA (MC6845)"]
        VTGA["TGA (Gate Array)"]
    end

    subgraph StorageDevices["Storage"]
        SFDC["uPD765 FDC (fluxfox)"]
        SXebec["XebecHDC"]
        SXtIde["XtIdeController"]
        SJrIde["JrIdeController"]
    end

    subgraph SoundDevices["Sound"]
        SSpeaker["PC Speaker (PIT)"]
        SSN76489["SN76489"]
    end

    subgraph InputDevices["Input"]
        IGP["GamePort"]
        ICart["PCjr Cartridge"]
    end

    M5150v64 --> VCGA
    M5150v64 --> SFDC
    M5150v64 --> SSpeaker

    M5150v256 --> VCGA
    M5150v256 --> SFDC
    M5150v256 --> SSpeaker

    M5160 --> VCGA
    M5160 --> SFDC
    M5160 --> SXtIde
    M5160 --> SSpeaker

    MPCjr --> VTGA
    MPCjr --> SFDC
    MPCjr --> SJrIde
    MPCjr --> SSN76489
    MPCjr --> IGP
    MPCjr --> ICart

    MTandy --> VTGA
    MTandy --> SFDC
    MTandy --> SSN76489
    MTandy --> IGP
```

> **Note:** MDA, EGA, VGA, Adlib, LoTech EMS, and Xebec HDC (on the 5160) are available via overlay configurations. A NEC V20 can replace the 8088 in any machine via the `cpu_v20` overlay.

Sources: [README.md:51-103](), [CHANGELOG.md:21-93](), [CHANGELOG.md:292-300]()

---

# Page: Workspace and Crate Structure

# Workspace and Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)

</details>



This page describes the physical layout of the MartyPC repository, the role of each Rust crate, and how they depend on one another. It covers the Cargo workspace definition, the three-tier hierarchy, feature flag propagation, and build profiles. For details on what the core emulation crate does internally, see [Core Emulation](#3). For the frontend architecture that sits on top of these crates, see [Frontend Architecture](#4).

---

## Repository Layout

The repository is a Cargo workspace rooted at `Cargo.toml`. All crates live under `crates/`, organized into three subdirectories that correspond to the three tiers of the hierarchy.

```
/
├── Cargo.toml                        ← workspace root
├── install/                          ← runtime assets (configs, ROMs, media)
├── tests/                            ← CPU test data and tooling
├── crates/
│   ├── marty_core/                   ← emulation engine
│   ├── marty_common/                 ← shared types / utilities
│   ├── lib/
│   │   └── frontend/                 ← frontend support libraries
│   │       ├── marty_frontend_common/
│   │       ├── marty_display_common/
│   │       ├── marty_videocard_renderer/
│   │       ├── marty_scaler_wgpu/
│   │       ├── marty_scaler_glow/
│   │       ├── display_manager_wgpu/
│   │       ├── marty_egui/
│   │       ├── marty_egui_common/
│   │       ├── marty_egui_wgpu/
│   │       ├── marty_config/
│   │       └── marty_web_helpers/
│   └── binaries/
│       ├── martypc_eframe/           ← default binary (desktop + web)
│       ├── martypc_headless/
│       ├── martypc_desktop_wgpu/
│       ├── martypc_web_player_wgpu/
│       └── martypc_launcher/
└── .github/workflows/                ← CI for Windows, Linux, macOS
```

The workspace default member is `crates/binaries/martypc_eframe`, so a plain `cargo build` builds the `martypc` binary produced by that crate.

Sources: [Cargo.toml:1-23]()

---

## Crate Inventory

The following table lists every workspace member and its role.

### Tier 1 — Core

| Crate | Path | Role |
|---|---|---|
| `marty_core` | `crates/marty_core` | The complete emulation engine: CPU, bus, devices, machine orchestration. No UI dependencies. |
| `marty_common` | `crates/marty_common` | Shared primitive types and utilities used by both `marty_core` and frontend crates. |

### Tier 2 — Frontend Libraries

| Crate | Path | Role |
|---|---|---|
| `marty_frontend_common` | `crates/lib/frontend/marty_frontend_common` | Cross-frontend abstractions: `EmulatorBuilder`, resource/ROM/floppy managers, event types. |
| `marty_display_common` | `crates/lib/frontend/marty_display_common` | Display-backend-agnostic types: display targets, surface descriptors, video modes. |
| `marty_videocard_renderer` | `crates/lib/frontend/marty_videocard_renderer` | Converts raw video card output (CGA, EGA, VGA) into RGBA pixel buffers. |
| `marty_scaler_wgpu` | `crates/lib/frontend/marty_scaler_wgpu` | WGPU-based image scaling pipeline (`MartyScaler`). |
| `marty_scaler_glow` | `crates/lib/frontend/marty_scaler_glow` | OpenGL/glow-based image scaling pipeline. |
| `display_manager_wgpu` | `crates/lib/frontend/display_manager_wgpu` | Manages WGPU display surfaces and render passes independent of the window system. |
| `marty_egui` | `crates/lib/frontend/marty_egui` | All egui-based debug and viewer panels: CPU state, memory, disassembly, peripheral views. |
| `marty_egui_common` | `crates/lib/frontend/marty_egui_common` | Shared egui types and helpers used across the egui crates. |
| `marty_egui_wgpu` | `crates/lib/frontend/marty_egui_wgpu` | Wires egui's WGPU paint callback into the display pipeline. |
| `marty_config` | `crates/lib/frontend/marty_config` | Loads and parses `martypc.toml` and machine config files into typed structs. |
| `marty_web_helpers` | `crates/lib/frontend/marty_web_helpers` | WASM-specific helpers: `Blob` creation, URL handling, file fetch via `web-sys`. |

### Tier 3 — Binaries

| Crate | Package name | Output binary | Target |
|---|---|---|---|
| `martypc_eframe` | `martypc_eframe` | `martypc` | Desktop (native) + WebAssembly via eframe |
| `martypc_headless` | `martypc_headless` | `martypc_headless` | Native; no GUI, used for benchmarks and test runs |
| `martypc_desktop_wgpu` | `martypc_desktop_wgpu` | `martypc_desktop_wgpu` | Native desktop, raw WGPU (no eframe) |
| `martypc_web_player_wgpu` | `martypc_web_player_wgpu` | WASM module | Browser, WGPU via WebGPU |
| `martypc_launcher` | `martypc_launcher` | `martypc_launcher` | Thin native launcher wrapper |

Sources: [Cargo.toml:1-21](), [crates/binaries/martypc_eframe/Cargo.toml:14-17]()

---

## Three-Tier Dependency Hierarchy

The workspace enforces a strict unidirectional dependency flow: binaries depend on frontend libraries, and frontend libraries (optionally) depend on core. The core crates have no dependency on any frontend crate.

**Tier diagram — crate paths as node labels:**

```mermaid
graph TD
    subgraph "Tier3_Binaries"
        E["martypc_eframe\n(crates/binaries/martypc_eframe)"]
        H["martypc_headless\n(crates/binaries/martypc_headless)"]
        W["martypc_web_player_wgpu\n(crates/binaries/martypc_web_player_wgpu)"]
        D["martypc_desktop_wgpu\n(crates/binaries/martypc_desktop_wgpu)"]
    end
    subgraph "Tier2_FrontendLibraries"
        FC["marty_frontend_common"]
        DC["marty_display_common"]
        VR["marty_videocard_renderer"]
        EG["marty_egui"]
        EC["marty_egui_common"]
        CF["marty_config"]
        SW["marty_scaler_wgpu"]
        SG["marty_scaler_glow"]
        DW["display_manager_wgpu"]
        EW["marty_egui_wgpu"]
        WH["marty_web_helpers"]
    end
    subgraph "Tier1_Core"
        MC["marty_core\n(crates/marty_core)"]
        CM["marty_common\n(crates/marty_common)"]
    end
    E --> FC
    E --> DC
    E --> VR
    E --> EG
    E --> CF
    E --> MC
    E --> WH
    H --> FC
    H --> CF
    H --> MC
    W --> FC
    W --> DC
    W --> VR
    W --> MC
    D --> FC
    D --> DC
    D --> VR
    D --> MC
    FC --> MC
    VR --> MC
    EG --> EC
    MC --> CM
```

Sources: [Cargo.toml:1-21](), [crates/binaries/martypc_eframe/Cargo.toml:20-56]()

---

## The `martypc_eframe` Binary in Detail

`martypc_eframe` is the primary binary. Its `[[bin]]` stanza names the compiled output `martypc`, not `martypc_eframe` [crates/binaries/martypc_eframe/Cargo.toml:14-17](). It targets both native desktop (via eframe's native backend) and WebAssembly (via eframe's glow/wgpu web backend) from the same source tree.

The native build adds several platform-specific dependencies:

- `env_logger` for logging
- `egui-winit` with `accesskit` for accessibility
- `eframe` with `persistence` and `wayland` features
- `serialport` for serial port emulation
- `async-std` for async file operations
- `marty_config` with `use_bpaf` for command-line argument parsing

The WASM build drops `serialport`, `async-std`, and `use_bpaf`, and adds `wasm-bindgen`, `web-sys`, and `getrandom` with the `wasm_js` feature.

Sources: [crates/binaries/martypc_eframe/Cargo.toml:67-104]()

---

## Feature Flags

Feature flags are defined on `martypc_eframe` and most propagate inward to `marty_core`, `marty_frontend_common`, and `marty_videocard_renderer`. The default feature set enables most optional hardware and the WGPU backend.

**Feature propagation diagram:**

```mermaid
graph LR
    subgraph "martypc_eframe_features"
        F_ega["ega"]
        F_vga["vga"]
        F_sound["sound"]
        F_opl["opl"]
        F_wgpu["use_wgpu"]
        F_glow["use_glow"]
        F_gilrs["use_gilrs"]
        F_serial["use_serialport"]
        F_devtools["devtools"]
        F_validator["cpu_validator"]
        F_win7["win7"]
        F_all["all_video_cards"]
    end
    F_all -->|"enables"| F_ega
    F_all -->|"enables"| F_vga
    F_ega -->|"marty_core/ega"| MC_ega["marty_core: ega"]
    F_ega -->|"marty_frontend_common/ega"| FC_ega["marty_frontend_common: ega"]
    F_ega -->|"marty_videocard_renderer/ega"| VR_ega["marty_videocard_renderer: ega"]
    F_vga -->|"marty_core/vga"| MC_vga["marty_core: vga"]
    F_sound -->|"marty_core/sound"| MC_sound["marty_core: sound"]
    F_opl -->|"marty_core/opl"| MC_opl["marty_core: opl"]
    F_gilrs -->|"marty_frontend_common/use_gilrs"| FC_gilrs["marty_frontend_common: use_gilrs"]
    F_serial -->|"marty_core/serial"| MC_serial["marty_core: serial"]
    F_devtools -->|"marty_egui/devtools"| EG_dev["marty_egui: devtools"]
    F_wgpu -->|"marty_frontend_common/use_wgpu"| FC_wgpu["marty_frontend_common: use_wgpu"]
    F_wgpu -->|"marty_display_common/use_wgpu"| DC_wgpu["marty_display_common: use_wgpu"]
```

| Feature | Default | Description |
|---|---|---|
| `all_video_cards` | ✓ | Enables both `ega` and `vga` |
| `ega` | via `all_video_cards` | EGA video card support |
| `vga` | via `all_video_cards` | VGA video card support |
| `sound` | ✓ | Audio output via `rodio` |
| `opl` | ✓ | OPL2 synthesis (`opl3-rs`) |
| `use_wgpu` | ✓ | WGPU rendering backend |
| `use_glow` | — | OpenGL/glow rendering backend |
| `use_winit` | ✓ | Raw winit input integration |
| `use_gilrs` | ✓ | Gamepad support via `gilrs` |
| `use_serialport` | ✓ | Serial port pass-through |
| `devtools` | — | Developer-only debug UI |
| `cpu_validator` | — | CPU validation framework |
| `arduino_validator` | — | Arduino8088 hardware validator |
| `win7` | — | Windows 7 compatibility (uses `gilrs/xinput`) |
| `markdown` | — | Markdown rendering in egui panels |
| `devmode` | — | CPU trace comment logging in release builds |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

## Build Profiles

The workspace defines three build profiles in the root `Cargo.toml`:

| Profile | Inherits | `opt-level` | LTO | Strip | Notes |
|---|---|---|---|---|---|
| `dev` | — | 0 (host), 3 (deps) | No | No | Dependencies compiled at opt-level 3 to keep dev builds fast |
| `release` | — | 3 | No | No | Standard release build |
| `release-lto` | `release` | 3 | Yes | Yes | Used by all CI workflows; produces smaller, faster binaries |

The CI workflows (Windows, Linux, macOS) all invoke `cargo build --profile release-lto`. The Windows 7 workflow additionally passes `--no-default-features` and explicitly lists a compatible feature set.

Sources: [Cargo.toml:176-188](), [.github/workflows/windows.yml:49-53](), [.github/workflows/linux.yml:53-54](), [.github/workflows/windows7.yml:44-49]()

---

## Workspace-Level Dependencies

Key third-party dependencies are pinned at the workspace level in `[workspace.dependencies]` so all crates share a single version. Notable pinned dependencies include:

| Dependency | Version / Source | Notes |
|---|---|---|
| `wgpu` | 23.0 | GPU abstraction layer |
| `egui` / `eframe` | fork at `dbalsom/egui_martypc`, branch `0.30.0_raw_winit_hook` | Forked to add raw winit input hook |
| `fluxfox` | git, branch `martypc_consumer` | Floppy disk flux image library |
| `rodio` | git, `dbalsom/rodio_martypc`, branch `buffer_size` | Audio output; forked for buffer control |
| `serialport` | git, `dbalsom/serialport-rs`, branch `arduino-fix` | Serial port; forked for Arduino fix |
| `winit` | 0.30 | Window and input handling |
| `wasm-bindgen` | `=0.2.100` | Pinned to exact version matching Trunk |

The use of forked dependencies is reflected in the workspace `[workspace.dependencies]` section. Consumers inherit these versions automatically via `workspace = true` in their own `Cargo.toml` files.

Sources: [Cargo.toml:32-115]()

---

## Related Pages

- For the internals of `marty_core`: see [Core Emulation](#3) and [System Bus and Machine](#3.2).
- For how `marty_frontend_common` and the egui crates are used at runtime: see [Frontend Architecture](#4) and [Emulator Initialization](#4.1).
- For build instructions, feature flag combinations, and platform notes: see [Building MartyPC](#2.1).

---

# Page: Changelog and Version History

# Changelog and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



## Scope

This page summarizes the MartyPC release history from version 0.1.0 through 0.4.1, covering new features, architectural changes, and device additions per release. The primary source is [CHANGELOG.md:1-590]().

For details on how specific subsystems work, see: CPU emulation ([3.1](#3.1)), device emulation ([3.3](#3.3)), the bus and machine model ([3.2](#3.2)), frontend architecture ([4](#4)), and build instructions ([2.1](#2.1)).

> **Note on version numbering:** No 0.3.x release series exists in the public history. Version numbers jumped directly from 0.2.2 to 0.4.0.

---

## Release Summary

| Version | Release Date | Primary Focus |
|---------|-------------|---------------|
| 0.1.0 | 2023-05-29 | Limited testing preview |
| 0.1.1 | 2023-05-31 | CGA fixes, HDD drive1 |
| 0.1.2 | 2023-06-29 | MIT relicense, CGA dynamic clocking, crate restructure |
| 0.1.3 | 2023-07-06 | CGA composite algorithm, Wayland, winit 0.29 |
| 0.2.0 | 2024-04-01 | Display Manager, ROM/Machine config frameworks, EGA, MDA, Model F keyboard |
| 0.2.1 | 2024-06-09 | Multi-CPU framework, NEC V20 (`NecVx0`), 7-cycle BIU, Tandy 1000, PCjr, TGA |
| 0.2.2 | 2024-06-22 | LoTech EMS card, Game Port, PCjr cartridge slots |
| 0.4.0 | 2025-05-11 | eframe frontend, VGA, XTIDE, jr-IDE, Adlib, SN76489, fluxfox disk library |
| 0.4.1 | 2025-05-31 | V20 8080 emulation mode, bugfixes |

---

## Version Timeline (Architectural Milestones)

**Diagram: Key Code Entities Introduced Per Release**

```mermaid
timeline
    title "MartyPC Key Code Entities by Release"
    "0.1.2 (Jun 2023)" : "marty_core crate separation" : "MIT license" : "CGA dynamic clocking"
    "0.1.3 (Jul 2023)" : "reenigne CGA composite algorithm"
    "0.2.0 (Apr 2024)" : "EgaCard" : "MdaCard" : "DisplayBackend trait" : "RomManager" : "MachineConfiguration" : "Model F keyboard"
    "0.2.1 (Jun 2024)" : "Cpu trait (multi-CPU)" : "NecVx0" : "TgaCard" : "7-cycle BIU logic" : "Tandy 1000 / PCjr"
    "0.2.2 (Jun 2024)" : "LoTechEmsCard" : "GamePort"
    "0.4.0 (May 2025)" : "eframe frontend" : "VgaCard" : "XtIdeController" : "JrIdeController" : "fluxfox" : "AdlibCard" : "Sn76489" : "DisneySound"
    "0.4.1 (May 2025)" : "V20 8080 emulation mode"
```

Sources: [CHANGELOG.md:1-590]()

---

## 0.1.x Series — Initial Public Releases (2023)

### 0.1.0 — Limited Preview (2023-05-29)

The first public release. CGA-only, very limited feature set.

### 0.1.1 (2023-05-31)

- CGA cursor handling fixed.
- HDD `drive1` support added.
- ROM override feature added.

### 0.1.2 (2023-06-29)

The most significant 0.1.x release. Key changes:

- **MIT relicense.**
- **CGA redesign:** "dynamic clocking" support — the CGA card switches between cycle-level and character-level clocking as appropriate. Horizontal centering in all graphics modes fixed.
- **Project restructure:** emulator core separated into a Rust library (`marty_core`), frontend components isolated. This is the architectural split that all subsequent development builds on.
- Performance: `cgmath` replaced with `glam` (~30% speedup in composite simulation); `bytemuck` used for 32-bit-at-a-time CGA palette conversion (~3x speedup); `fast_image_resize` SIMD acceleration (~5x speedup in aspect correction).
- CGA composite color improvements (better `8088mph` color matching).
- PIC, PIT, PPI bug fixes.

Sources: [CHANGELOG.md:541-574]()

### 0.1.3 (2023-07-06)

- Replaced CGA composite simulation with **reenigne's color multiplexer algorithm**, improving color accuracy with a 3x speed improvement.
- Added contrast, phase and CGA type controls.
- `winit` updated to 0.29, fixing non-US keyboard layout issues and enabling Wayland support.

Sources: [CHANGELOG.md:521-540]()

---

## 0.2.x Series — Major Architectural Refactoring (2024)

### 0.2.0 (2024-04-01)

The largest single release in the project's history. Multiple foundational frameworks were added or rewritten.

#### New Frameworks

| Framework | Purpose |
|-----------|---------|
| `DisplayManager` | Graphics backend abstraction; scaling modes (Fixed, Integer, Fit, Stretch); display apertures; multi-window support; shader presets |
| `RomManager` | ROM set definitions moved from hardcoded to TOML files in the ROM directory |
| `MachineConfiguration` | Named machine hardware configurations selectable in config or via CLI |
| `ResourceManager` | Configurable path-to-resource-ID mapping; file tree building |

#### New Hardware

- **`EgaCard`** — Character-clock accurate EGA implementation. Functional emulation of all 5 LSI chips. Per-scanline pel panning, line compare register, CGA compatibility mode, software fonts.
- **`MdaCard`** — MDA support with 9th column rendering and underline. Can be installed alongside CGA or EGA for dual-head display. Includes LPT port framework.
- **Model F keyboard** — Low-level keyboard emulation instead of direct OS event translation. International layout support via translation files (US, UK, IT). Configurable hotkeys and typematic rate.

#### Notable Core Fixes

- BIU state logic simplified (later rewritten again in 0.2.1).
- DRAM refresh DMA improved — fixes `8088MPH` CPU test.
- `PIC`: edge-triggered mode, multiple IRR bits, IRQ offset from IWC2.
- `PIT`: counter write latency simulation, revised count register loading.
- `CGA`: preliminary snow emulation.
- `Xebec HDC`: missing `Read Sector Buffer` command; Reset state delay fix.

Sources: [CHANGELOG.md:374-520]()

---

### 0.2.1 (2024-06-09)

#### New BIU Logic

Discovery of the 8088's 7-cycle bus access time enabled a simpler and more accurate `BIU` state machine. The previous BIU logic from 0.2.0 was replaced entirely. Cycle log format updated: bus and T-cycles now appear in two separate pipeline slots.

See [3.1.1](#3.1.1) for detailed BIU documentation.

#### Multi-CPU Framework

A `Cpu` trait was introduced so the emulator core can support multiple CPU types without hardcoding the 8088. See [3.1](#3.1).

#### NEC V20 (`NecVx0`)

- Initial implementation of the NEC V20 added as `NecVx0`.
- All native-mode V20 instructions implemented (except `BRKEM`).
- Not yet cycle-accurate at this release (copied and modified from the 8088 implementation).
- Arduino8088 test infrastructure extended to generate a V20 CPU test suite.
- Add to any 8088-based machine via the `cpu_v20` overlay.

See [3.1.2](#3.1.2).

#### New Machines and Video

- **Tandy 1000** and **IBM PCjr** machine types added (work in progress).
- **`TgaCard`** — TGA graphics for Tandy/PCjr. Operates differently from other adapters: no dedicated VRAM; reads and writes mapped back to system memory. New MMIO infrastructure required in `BusInterface`.
- **Hercules** — initial support as `MdaCard` subtype.

#### Debugger Additions

- Cycle stopwatch UI in CPU Control window.
- `step-over` for `rep` string operations.
- IO Statistics display (per-port read/write counts).
- Instruction history now shows interrupts, traps, NMIs, and taken branches.

Sources: [CHANGELOG.md:264-373]()

---

### 0.2.2 (2024-06-22)

#### New Devices

| Device | Description |
|--------|-------------|
| `LoTechEmsCard` | LoTech 2MB EMS Board emulation. Configurable window segment and I/O base address. Added via `lotech_ems` overlay. |
| `GamePort` | IBM game port card with keyboard-based joystick emulation. PCjr/Tandy get one automatically; others use `game_port` overlay. |
| PCjr Cartridge Slots | JRipCart format support. Insert/remove triggers machine reboot. |

#### Core Fixes

- `8250 UART`: many fixes; PCjr boots without error code 'D'.
- `MC6845`: fixed vertical total adjust period entry if vertical total = 127 (fixes Hercules display issues).
- `Machine`: new facility to record disassembly listings from running code (`disassembly_file` config key).

Sources: [CHANGELOG.md:196-263]()

---

## 0.4.x Series — Current Generation (2025)

### 0.4.0 (2025-05-11)

The second largest release in the project's history.

#### New Frontend: `eframe`

The desktop frontend was migrated from the previous `winit`+`pixels` stack to a customized fork of `eframe`. Native file dialogs via the `rfd` crate. Startup errors reported via system `MessageBox`.

See [4](#4) for frontend architecture details.

#### New Hardware Devices

| Device | Notes |
|--------|-------|
| `VgaCard` | IBM VGA emulation. Clocked at 28 MHz, character-clock accurate. Mode 13h and Mode X/Y supported. Based on EGA implementation. |
| `XtIdeController` | XTIDE Rev 2 controller. Open-source BIOS; default machine config is `ibm5160_xtide`. VHD compatibility with 86Box (fixed VHD format). |
| `JrIdeController` | jr-IDE for PCjr. LBA-enabled ATA hard disk support and 736K conventional memory backfill. |
| `AdlibCard` | Adlib Music Card. OPL2 emulation via `nuked-opl3` (`opl3-rs` Rust binding). |
| `Sn76489` | 3-voice sound chip for IBM PCjr and Tandy 1000. Installed automatically on those machines. |
| `DisneySound` | Disney Sound Source via parallel adapter. Digitized audio playback. |
| Memory Expansion | Conventional memory expansion cards at arbitrary addresses and capacities. `pcjr_memory_sidecar` overlay adds 512K to PCjr. |

#### `fluxfox` Disk Image Library

Bitstream-level floppy disk emulation via the `fluxfox` crate. Multithreaded image loading.

| Supported Read Formats |
|------------------------|
| TD0 (TeleDisk), IMD (ImageDisk), PSI, TC, PRI, MFM, HFE v1, 86f, MFI, SCP, RAW (Kryoflux) |

**Write formats:** 86f, PRI.

Additional features: disk surface visualization window; directory and ZIP archive mounting as FAT12 images via `rust-fatfs`.

#### Debugger Additions

- Floppy controller debug window.
- SN76489 debug window with oscilloscope display.
- Memory viewer: editing support, MMIO region resolution.
- CPU state viewer: register and flag editing while paused.
- Disassembly viewer: decodes memory-mapped regions (e.g., PCjr cartridges).

#### Core Fixes

- `TgaCard` improvements: hi-res 2bpp mode (ColorPaint), palette lookups, framerate fixes, 256K aperture support.
- Added `8086` subtype (16-bit data bus).
- `PIT`: improved accuracy.
- DRAM refresh DMA rework — removes the timer hack needed for Area 5150 end credits; many `Acid88` tests now pass.
- Overall emulation speed improved ~10%.

Sources: [CHANGELOG.md:21-195]()

---

### 0.4.1 (2025-05-31)

Primarily a bugfix release, with one notable feature addition.

#### New Feature

- **V20 8080 emulation mode** (`NecVx0`): the V20's ability to enter 8080 emulation mode is now implemented. Marked as preliminary; not yet as thoroughly tested as the native mode.

See [3.1.2](#3.1.2) for V20 implementation details.

#### Fixes

| Area | Fix |
|------|-----|
| Frontend | ROM definition `repeat` field added; fixes 1982 5160 BIOSes |
| Frontend | CPU Status window update when paused/stepping |
| Frontend | PIQ flush on V20 CPU |
| Frontend | `--machinescan` option |
| Core | VGA cursor disable bit (Ferraro reference had polarity reversed) |
| Core | Controller support on Windows 7 |

Sources: [CHANGELOG.md:1-20]()

---

## Device Support Matrix

**Diagram: Hardware Devices and the Versions That Introduced Them**

```mermaid
flowchart TB
    subgraph v01x["0.1.x (2023)"]
        CGA["CGA\n(dynamic clocking v0.1.2)"]
        Xebec["XebecHdc"]
        FDC["uPD765 FDC"]
    end

    subgraph v020["0.2.0 (Apr 2024)"]
        EGA["EgaCard"]
        MDA["MdaCard"]
    end

    subgraph v021["0.2.1 (Jun 2024)"]
        TGA["TgaCard\n(Tandy/PCjr)"]
        Hercules["Hercules\n(MdaCard subtype)"]
        NecV20["NecVx0\n(V20 CPU)"]
    end

    subgraph v022["0.2.2 (Jun 2024)"]
        LoTechEMS["LoTechEmsCard"]
        GamePort["GamePort"]
    end

    subgraph v040["0.4.0 (May 2025)"]
        VGA["VgaCard"]
        XTIDE["XtIdeController"]
        JRIDE["JrIdeController"]
        Adlib["AdlibCard\n(opl3-rs)"]
        SN76489["Sn76489"]
        Disney["DisneySound"]
        MemExp["MemoryExpansion"]
    end

    subgraph v041["0.4.1 (May 2025)"]
        V20_8080["NecVx0\n8080 mode"]
    end
```

Sources: [CHANGELOG.md:1-590]()

---

## Architectural Evolution Summary

**Diagram: Core Architectural Components Mapped to Versions**

```mermaid
flowchart LR
    subgraph CoreSplit["v0.1.2: Crate Split"]
        marty_core["marty_core\n(emulator library)"]
        frontend_v1["Frontend\n(pixels + winit)"]
    end

    subgraph Frameworks020["v0.2.0: New Frameworks"]
        RomManager["RomManager\n(TOML-based ROM sets)"]
        MachineConfiguration["MachineConfiguration\n(named machine TOML)"]
        DisplayBackend["DisplayBackend trait\n(wgpu/glow abstraction)"]
        ResourceManager["ResourceManager\n(path mapping)"]
    end

    subgraph CPUFramework021["v0.2.1: CPU Framework"]
        CpuTrait["Cpu trait\n(multi-CPU support)"]
        Intel808x["Intel808x\n(8088/8086)"]
        NecVx0["NecVx0\n(V20/V30)"]
        BIU7["7-cycle BIU\nstate machine"]
    end

    subgraph Frontend040["v0.4.0: Frontend Migration"]
        eframe_app["eframe\n(egui + wgpu/glow)"]
        EFrameDisplayManager["EFrameDisplayManager"]
        FluxfoxLib["fluxfox\n(bitstream disk images)"]
    end

    marty_core --> CpuTrait
    CpuTrait --> Intel808x
    CpuTrait --> NecVx0
    Intel808x --> BIU7
    frontend_v1 --> eframe_app
    eframe_app --> EFrameDisplayManager
    DisplayBackend --> EFrameDisplayManager
```

Sources: [CHANGELOG.md:264-590]()

---

## Dependency Milestones

Key third-party dependency version changes that drove refactoring:

| Version | Dependency | Changed To | Impact |
|---------|-----------|------------|--------|
| 0.1.2 | `pixels` | 0.12.1 | — |
| 0.1.3 | `pixels` | 0.13; `egui`/`egui-wgpu` 0.22; `winit` 0.29 | Wayland, keyboard fixes |
| 0.2.0 | `wgpu` | 0.18; `egui` 0.24.2; `winit` 0.29.15 | Display backend rewrite |
| 0.2.2 | `egui` | 0.27.2; `wgpu` 0.19.4 | — |
| 0.4.0 | (eframe migration) | Custom eframe fork | Frontend framework switch |

Sources: [CHANGELOG.md:514-519](), [CHANGELOG.md:258-262]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)
- [install/martypc.toml](install/martypc.toml)

</details>



This page is a practical guide to building MartyPC from source and running it for the first time. It covers toolchain prerequisites, platform-specific build commands, a full Cargo feature flag reference, the expected install directory layout, and a minimal working configuration.

For detailed per-platform build steps, CI workflow analysis, and the `release-lto` profile, see [Building MartyPC](#2.1).  
For a complete key-by-key reference of `martypc.toml`, see [Main Configuration Reference](#2.2).  
For machine configuration TOML files and the overlay system, see [Machine Configuration Files](#2.3).

---

## Prerequisites

| Requirement | Details |
|---|---|
| Rust toolchain | Nightly channel. Workspace `rust-version` is `1.76`; `martypc_eframe` requires `1.81`. |
| Cargo | Included with Rust via `rustup` |
| Git | To clone the repository |

Install nightly Rust via `rustup`:

```bash
rustup toolchain install nightly
rustup default nightly
```

### Linux System Dependencies

The following system packages are required on Debian/Ubuntu-based distributions before building:

| Package | Purpose |
|---|---|
| `pkg-config` | Build system metadata |
| `libasound2-dev` | ALSA audio backend |
| `libudev-dev` | Device enumeration |
| `libc-dev` | C runtime |
| `libx11-dev` | X11 windowing |
| `libclang-dev` | `bindgen` (used by `serialport`) |

```bash
sudo apt install pkg-config libasound2-dev libudev-dev libc-dev libx11-dev libclang-dev
```

Sources: [.github/workflows/linux.yml:33-41]()

### Windows Dependencies

**Windows (MSYS2/MinGW64):** Install the MINGW64 toolchain via `msys2`. Builds must statically link the CRT:

```bash
RUSTFLAGS="-C target-feature=+crt-static" cargo build --profile release-lto
```

**Windows 7 (MSVC):** Requires the MSVC Developer Tools (`ilammy/msvc-dev-cmd`). Static CRT linking is also required.

Sources: [.github/workflows/windows.yml:29-53](), [.github/workflows/windows7.yml:27-49]()

---

## Project Structure and Default Build Target

The workspace root is `Cargo.toml`. The default build target is `crates/binaries/martypc_eframe`, which produces the `martypc` binary.

**Workspace → Binary relationship:**

```mermaid
flowchart LR
    WS["Cargo.toml (workspace)\ndefault-members: martypc_eframe"]
    EF["martypc_eframe\n(crates/binaries/martypc_eframe)"]
    BIN["martypc\n(binary)"]
    CORE["marty_core\n(crates/marty_core)"]
    FEC["marty_frontend_common\n(crates/lib/frontend/marty_frontend_common)"]
    EGUI["marty_egui\n(crates/lib/frontend/marty_egui)"]
    DMGR["display_manager_wgpu\n(crates/lib/frontend/display_manager_wgpu)"]

    WS --> EF
    EF --> BIN
    EF --> CORE
    EF --> FEC
    EF --> EGUI
    EF --> DMGR
```

Sources: [Cargo.toml:1-23](), [crates/binaries/martypc_eframe/Cargo.toml:1-17]()

---

## Build Commands

### Build Profiles

Two primary profiles are defined in the root `Cargo.toml`:

| Profile | Command | Description |
|---|---|---|
| `dev` | `cargo build` | Fast compile; dependencies still compiled at `opt-level = 3` |
| `release` | `cargo build --release` | Full optimization, no LTO |
| `release-lto` | `cargo build --profile release-lto` | Release + LTO + strip; used for distribution |

The `release-lto` profile is defined at [Cargo.toml:179-183]():

```toml
[profile.release-lto]
inherits = "release"
lto = true
strip = true
opt-level = 3
```

> **Note:** Even in `dev` builds, all dependency packages compile at `opt-level = 3` ([Cargo.toml:185-187]()), which keeps emulation performance acceptable during development.

### Platform Build Commands

| Platform | Build Command |
|---|---|
| Linux | `cargo build --profile release-lto` |
| Windows (MSYS2) | `RUSTFLAGS="-C target-feature=+crt-static" cargo build --profile release-lto` |
| Windows 7 (MSVC) | see below |
| macOS (ARM) | `cargo +nightly build --profile release-lto` |
| macOS (x86) | `cargo +nightly build --profile release-lto --features use_winit,use_wgpu,sound,opl` |

**Windows 7 (MSVC) — explicit feature set, no default features:**

```bash
cargo build --profile release-lto --no-default-features \
  --features win7,use_winit,use_wgpu,sound,opl,use_gilrs,use_serialport
```

The Windows 7 build replaces `gilrs_default` (which uses DirectInput/XInput auto-detect) with `win7` (which forces `gilrs/xinput`).

Sources: [.github/workflows/linux.yml:53-54](), [.github/workflows/windows.yml:49-53](), [.github/workflows/windows7.yml:45-49](), [.github/workflows/macos.yml:33-34](), [.github/workflows/macos.yml:73-74]()

---

## Feature Flag Reference

Feature flags are declared in `crates/binaries/martypc_eframe/Cargo.toml`.

**Default feature composition:**

```mermaid
flowchart TD
    DEF["default"]
    AVC["all_video_cards"]
    EGA["ega"]
    VGA["vga"]
    SND["sound (dep: rodio)"]
    OPL["opl"]
    WGPU["use_wgpu (dep: wgpu, eframe/wgpu)"]
    GLOW["use_glow (dep: glow, eframe/glow)"]
    WINIT["use_winit (dep: egui-winit)"]
    GILRS["use_gilrs (dep: gilrs)"]
    GILRS_DEF["gilrs_default"]
    WIN7["win7 (gilrs/xinput)"]
    SERIAL["use_serialport"]

    DEF --> AVC
    DEF --> WINIT
    DEF --> WGPU
    DEF --> GILRS
    DEF --> GILRS_DEF
    DEF --> SND
    DEF --> OPL
    DEF --> SERIAL

    AVC --> EGA
    AVC --> VGA

    WGPU -. "mutually exclusive" .- GLOW
    GILRS_DEF -. "replaced by" .- WIN7
```

**Full feature table:**

| Feature | In Default | Description |
|---|---|---|
| `all_video_cards` | ✓ | Alias enabling both `ega` and `vga` |
| `ega` | ✓ (via `all_video_cards`) | EGA card in `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `vga` | ✓ (via `all_video_cards`) | VGA card in `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `sound` | ✓ | Audio output via `rodio`; enables `marty_core/sound` |
| `opl` | ✓ | OPL2/OPL3 emulation; enables `marty_core/opl` |
| `use_wgpu` | ✓ | wgpu rendering backend; enables scaler UI |
| `use_glow` | — | OpenGL/glow rendering backend (alternative to `use_wgpu`) |
| `use_winit` | ✓ | winit window creation (disabled for WASM builds) |
| `use_gilrs` | ✓ | Gamepad input via `gilrs` |
| `gilrs_default` | ✓ | gilrs default platform backends |
| `use_serialport` | ✓ | Host-to-guest serial port bridge |
| `win7` | — | Windows 7 compatibility; forces `gilrs/xinput` |
| `devtools` | — | Internal development UI; not supported for end users |
| `arduino_validator` | — | Arduino8088 hardware CPU validator |
| `cpu_validator` | — | CPU validation framework |
| `markdown` | — | Markdown rendering in disk image browser via `egui_commonmark` |
| `devmode` | — | CPU trace comments; may be unstable |
| `wasm_glow` | — | WebAssembly target using glow backend |
| `wasm_wgpu` | — | WebAssembly target using wgpu backend |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

## Install Directory Layout

MartyPC uses a portable directory layout. The binary is run from the `install/` directory in the repository. All paths in `martypc.toml` are relative to `basedir`, which defaults to `"."` (the current working directory).

**Directory layout as defined by the `paths` entries in `martypc.toml`:**

```mermaid
flowchart TD
    BD["basedir (.)"]
    CFG["configs/"]
    MEDIA["media/"]
    MOUNT["mount/"]
    OUT["output/"]

    BD --> CFG
    BD --> MEDIA
    BD --> MOUNT
    BD --> OUT

    CFG --> MCH["machines/\n(resource: machine)"]
    CFG --> KBD["keyboard_layouts/\n(resource: keyboard_layout)"]
    CFG --> RD["rom_definitions/\n(resource: romdef)"]

    MEDIA --> ROM["roms/\n(resource: rom)"]
    MEDIA --> HDD["hdds/\n(resource: hdd)"]
    MEDIA --> FLP["floppies/\n(resource: floppy)"]
    MEDIA --> CART["cartridges/\n(resource: cartridge)"]
    MEDIA --> CASS["cassettes/\n(resource: cassette)"]

    MOUNT --> AFLD["floppy/\n(resource: autofloppy)"]

    OUT --> DUMP["dumps/\n(resource: dump)"]
    OUT --> TRC["traces/\n(resource: trace)"]
    OUT --> SS["screenshots/\n(resource: screenshot)"]
```

The resource strings (`machine`, `rom`, `hdd`, etc.) are the keys used internally by `ResourceManager` to locate files. Paths marked `create = true` in the config are created automatically on first run if they do not exist.

Sources: [install/martypc.toml:185-198]()

### ROM Files

ROM files are excluded from version control (see [.gitignore:42-54]()). The following files are included in the repository and are sufficient to boot:

| File | Location | Notes |
|---|---|---|
| GLaBIOS ROM | `install/media/roms/GLaBIOS/` | Open-source IBM PC BIOS replacement |
| `BOCHS-VGABIOS.bin` | `install/media/roms/VGA/` | VGA BIOS for VGA card emulation |
| `ide_xtl.bin` | `install/media/roms/XUB/` | XTIDE ROM for the `ibm5160_xtide` configuration |
| `default_xtide.vhd` | `install/media/hdds/` | Pre-formatted DOS 3.30 VHD (32MB) |

To use proprietary IBM ROMs, place them in `install/media/roms/` in the appropriate subdirectory. ROM definition files in `install/configs/rom_definitions/` specify how ROM files are matched and loaded.

---

## Minimal Working Configuration

`martypc.toml` must be present in the working directory. A default configuration is provided at `install/martypc.toml`.

The three most important settings to verify before first launch:

```toml
[machine]
# Select the machine to emulate. Must match a name in configs/machines/*.toml
config_name = "ibm5160_xtide"

[emulator]
# All other paths are relative to this directory
basedir = "."

[[emulator.media.vhd]]
drive = 0
filename = "default_xtide.vhd"
```

Available built-in `config_name` values (from `install/martypc.toml`):

| `config_name` | Description |
|---|---|
| `ibm5160_xtide` | IBM PC XT with XTIDE hard disk controller (recommended default) |
| `ibm5160` | IBM PC XT, no hard disk |
| `ibm5160_hdd` | IBM PC XT with original Xebec HDC (requires Xebec ROM) |
| `ibm5150_16k` | IBM PC 5150 with 16K motherboard |
| `ibm5150_256k` | IBM PC 5150 with 256K motherboard |
| `ibm_pcjr` | IBM PCjr |
| `tandy1000` | Tandy 1000 |
| `generic_xt` | Generic XT-compatible |

Sources: [install/martypc.toml:16-38]()

For the full set of configuration keys, see [Main Configuration Reference](#2.2). For how `config_name` resolves to a machine definition TOML file, see [Machine Configuration Files](#2.3).

---

## Running the Emulator

After building, copy the `martypc` binary into the `install/` directory alongside `martypc.toml`, then run from that directory:

```bash
cd install
./martypc
```

The binary searches for `martypc.toml` in the current working directory. To specify a different configuration file:

```bash
./martypc --configfile /path/to/my_config.toml
```

On first run with `auto_poweron = true` and `cpu_autostart = true` (the defaults in `martypc.toml`), the emulated machine powers on immediately and begins executing the BIOS. The emulator window opens with the GUI menu bar visible. Press `Ctrl+F10` to capture mouse input for the emulated machine.

**Default hotkeys** (configurable under `[emulator.input].hotkeys` in `martypc.toml`):

| Key | Action |
|---|---|
| `Ctrl+F10` | Capture/release mouse |
| `Ctrl+F11` | Ctrl+Alt+Del (soft reset) |
| `Ctrl+F12` | Hard reboot |
| `Ctrl+F5` | Save screenshot |
| `Ctrl+F1` | Toggle GUI visibility |
| `Ctrl+Enter` | Toggle fullscreen |

Sources: [install/martypc.toml:563-574](), [install/martypc.toml:207-213]()

---

# Page: Building MartyPC

# Building MartyPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)

</details>



This page covers prerequisites, platform-specific build commands, build profiles, and the full feature flag reference for the `martypc_eframe` binary. It also documents how the CI workflows automate these builds.

For configuration after a successful build, see the main configuration reference at [2.2](#2.2). For an overview of the workspace crate layout, see [1.2](#1.2).

---

## Prerequisites

MartyPC is a Rust workspace. The minimum declared `rust-version` in the workspace is `1.76`, but the CI pipelines and recommended toolchain is **Rust nightly**. Using stable Rust may work for basic builds but is not the tested configuration.

Install the Rust toolchain via [rustup](https://rustup.rs):

```sh
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
rustup toolchain install nightly
```

The default workspace member (and the one all normal builds target) is `crates/binaries/martypc_eframe`, which produces the `martypc` binary.

Sources: [Cargo.toml:26-28](), [crates/binaries/martypc_eframe/Cargo.toml:8]()

---

## Build Profiles

The workspace defines two release-oriented profiles in addition to the standard `dev` profile.

| Profile | `opt-level` | `lto` | `strip` | Usage |
|---|---|---|---|---|
| `dev` | 0 (default; deps forced to 3) | off | off | Local development |
| `release` | 3 | off | off | Quick release build |
| `release-lto` | 3 | on | on | CI and distribution artifacts |

The `dev` profile applies `opt-level = 3` to all dependencies (but not the workspace crates themselves) to keep emulation performance acceptable even in debug mode.

The `release-lto` profile is what the CI uses for all distributed artifacts. Build with it using:

```sh
cargo build --profile release-lto
```

Sources: [Cargo.toml:176-187]()

---

## Platform-Specific Build Instructions

### Windows (MSYS2 / MinGW64)

The standard Windows build uses MSYS2 with the MINGW64 environment and a statically linked CRT. This produces a self-contained `.exe` with no external DLL dependencies.

**Setup:**
1. Install [MSYS2](https://www.msys2.org/) and the `mingw-w64-x86_64-toolchain` pacboy package.
2. Install Rust nightly targeting `x86_64-pc-windows-gnu`.

**Build:**
```sh
RUSTFLAGS="-C target-feature=+crt-static" \
  $USERPROFILE/.cargo/bin/cargo build --profile release-lto
```

Sources: [.github/workflows/windows.yml:29-53]()

---

### Windows 7 (MSVC / Win7 compatibility)

Windows 7 support requires the MSVC toolchain and disabling certain default features (specifically the `gilrs` XInput back-end is switched to `xinput` mode via the `win7` feature). The `all_video_cards` and `devtools` features are excluded from this build.

**Build:**
```sh
# Run from an MSVC Developer Prompt
$env:RUSTFLAGS = "-C target-feature=+crt-static"
cargo build --profile release-lto --no-default-features --features win7,use_winit,use_wgpu,sound,opl,use_gilrs,use_serialport
```

The CI pins a specific nightly version (`1.85.0`) obtained as an MSI installer for reproducibility.

Sources: [.github/workflows/windows7.yml:46-49]()

---

### Linux

Linux builds require several system libraries for audio (ALSA), input (udev), windowing (X11), and the Clang toolchain (required by some native dependencies).

**Install dependencies (Ubuntu/Debian):**
```sh
sudo apt update && sudo apt install \
  pkg-config \
  libasound2-dev \
  libudev-dev \
  libc-dev \
  libx11-dev \
  libclang-dev
```

**Build:**
```sh
cargo build --profile release-lto
```

Sources: [.github/workflows/linux.yml:32-54]()

---

### macOS (ARM / Apple Silicon)

```sh
cargo +nightly build --profile release-lto
```

The CI runs this on `macos-14` (Apple M1 runner), targeting `aarch64-apple-darwin`.

Sources: [.github/workflows/macos.yml:19-33]()

---

### macOS (x86_64)

The x86 macOS build explicitly specifies the relevant features since the default feature set may pull in platform-incompatible dependencies:

```sh
cargo +nightly build --profile release-lto --features use_winit,use_wgpu,sound,opl
```

The CI runs this on `macos-13`, targeting `x86_64-apple-darwin`.

Sources: [.github/workflows/macos.yml:56-74]()

---

### WebAssembly (wasm32-unknown-unknown)

The WASM target is built via `wasm-pack` against the `martypc_web_player_wgpu` or `martypc_eframe` crate. The relevant feature sets are `wasm_glow` or `wasm_wgpu`.

```sh
# Basic cargo check
cargo build --target wasm32-unknown-unknown

# Full wasm-pack build (web target)
wasm-pack build --release --target web
```

For detailed WASM deployment steps, see [4.6](#4.6).

Sources: [crates/binaries/martypc_eframe/Cargo.toml:113-114](), [.vscode/tasks.json:66-92]()

---

## Feature Flags Reference

All feature flags below apply to the `martypc_eframe` crate ([crates/binaries/martypc_eframe/Cargo.toml:111-149]()).

### Default Features

The default feature set is:

```
all_video_cards, use_winit, use_wgpu, use_gilrs, gilrs_default, sound, opl, use_serialport
```

### Complete Feature Table

| Feature | Default | Description |
|---|---|---|
| `all_video_cards` | ✓ | Alias enabling both `ega` and `vga` |
| `ega` | (via `all_video_cards`) | Compile EGA video card emulation |
| `vga` | (via `all_video_cards`) | Compile VGA video card emulation |
| `sound` | ✓ | Enable audio output via `rodio` |
| `opl` | ✓ | Enable OPL2/AdLib sound (requires `marty_core/opl`) |
| `use_winit` | ✓ | Enable `egui-winit` for native window/input handling |
| `use_wgpu` | ✓ | Use the wgpu rendering backend |
| `use_glow` | — | Use the OpenGL (glow) rendering backend instead of wgpu |
| `use_gilrs` | ✓ | Enable gamepad support via `gilrs` |
| `gilrs_default` | ✓ | Enable gilrs's own default features |
| `use_serialport` | ✓ | Enable serial port emulation |
| `win7` | — | Windows 7 compatibility (uses XInput gilrs backend) |
| `wasm_glow` | — | Preset for WASM builds using glow |
| `wasm_wgpu` | — | Preset for WASM builds using wgpu |
| `shader_ui` | — | Enable shader/scaler parameter UI controls |
| `markdown` | — | Enable Markdown rendering (`egui_commonmark`) |
| `devtools` | — | Enable internal development UI tooling (unsupported) |
| `devmode` | — | Enable CPU trace comments in core (may be unstable) |
| `cpu_validator` | — | Build CPU validation infrastructure |
| `arduino_validator` | — | Enable Arduino8088 hardware validator client |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-149]()

---

## Feature Dependency Graph

The following diagram shows how the feature flags in `martypc_eframe` propagate into the downstream crates.

**Feature Flag Propagation**

```mermaid
graph TD
  subgraph "martypc_eframe features"
    all_video_cards["all_video_cards"]
    ega["ega"]
    vga["vga"]
    sound_feat["sound"]
    opl_feat["opl"]
    use_wgpu["use_wgpu"]
    use_glow["use_glow"]
    use_gilrs["use_gilrs"]
    win7["win7"]
    cpu_validator["cpu_validator"]
    arduino_validator["arduino_validator"]
    devtools["devtools"]
  end

  subgraph "marty_core features"
    core_ega["ega"]
    core_vga["vga"]
    core_sound["sound"]
    core_opl["opl"]
    core_serial["serial"]
    core_validator["cpu_validator"]
    core_arduino["arduino_validator"]
  end

  subgraph "marty_frontend_common features"
    fe_ega["ega"]
    fe_vga["vga"]
    fe_wgpu["use_wgpu"]
    fe_gilrs["use_gilrs"]
  end

  subgraph "marty_videocard_renderer features"
    vr_ega["ega"]
    vr_vga["vga"]
  end

  subgraph "marty_egui features"
    egui_devtools["devtools"]
    egui_scaler["scaler_ui"]
  end

  all_video_cards --> ega
  all_video_cards --> vga

  ega --> core_ega
  ega --> fe_ega
  ega --> vr_ega

  vga --> core_vga
  vga --> fe_vga
  vga --> vr_vga

  sound_feat --> core_sound
  opl_feat --> core_opl
  use_wgpu --> fe_wgpu
  use_wgpu --> egui_scaler
  use_gilrs --> fe_gilrs

  cpu_validator --> core_validator
  arduino_validator --> core_arduino
  devtools --> egui_devtools
```

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-149]()

---

## CI Workflow Summary

The four CI workflows trigger on pushes to `main` and on pull requests, ignoring Markdown-only changes.

**CI Build Matrix**

```mermaid
flowchart LR
  push["Push to main / PR"]

  push --> W["windows.yml\nMSYS2 MINGW64\nwindows-2022"]
  push --> W7["windows7.yml\nMSVC Win7 compat\nwindows-2022"]
  push --> L["linux.yml\nubuntu-22.04"]
  push --> MA["macos.yml (arm)\nmacos-14"]
  push --> MX["macos.yml (x86)\nmacos-13"]

  W --> AW["artifact: martypc-windows-gha"]
  W7 --> AW7["artifact: martypc-windows7-gha"]
  L --> AL["artifact: martypc-linux-gha\n(tarball)"]
  MA --> AMA["artifact: martypc-macos-arm-gha\n(tarball)"]
  MX --> AMX["artifact: martypc-macos-x86-gha\n(tarball)"]
```

Each workflow:
1. Installs the nightly Rust toolchain for the target platform.
2. Checks out the repository.
3. Installs any platform-specific system dependencies.
4. Runs `cargo build --profile release-lto` (with platform-specific flags where needed).
5. Copies `LICENSE`, `README.md`, `CHANGELOG.md`, `CREDITS.md`, and the built binary into the `install/` directory.
6. Uploads the result as a workflow artifact.

The Linux and macOS jobs additionally `tar` the output directory to preserve Unix file permissions, since GitHub's artifact ZIP format strips them.

Sources: [.github/workflows/windows.yml:1-66](), [.github/workflows/windows7.yml:1-59](), [.github/workflows/linux.yml:1-76](), [.github/workflows/macos.yml:1-96]()

---

## Binary and Crate Mapping

**Build Target to Crate Mapping**

```mermaid
graph LR
  subgraph "Workspace default-members"
    eframe_bin["crates/binaries/martypc_eframe\nproduces: martypc"]
  end

  subgraph "Other binaries"
    headless["crates/binaries/martypc_headless\nproduces: martypc_headless"]
    desktop_wgpu["crates/binaries/martypc_desktop_wgpu\nproduces: martypc_desktop_wgpu"]
    web_player["crates/binaries/martypc_web_player_wgpu\ntarget: wasm32-unknown-unknown"]
    launcher["crates/binaries/martypc_launcher\nproduces: martypc_launcher.exe"]
  end

  eframe_bin --> marty_core["crates/marty_core"]
  eframe_bin --> marty_config["crates/lib/frontend/marty_config"]
  eframe_bin --> display_manager_eframe["crates/lib/frontend/display_manager_eframe"]
  eframe_bin --> marty_frontend_common["crates/lib/frontend/marty_frontend_common"]
  eframe_bin --> marty_egui["crates/lib/frontend/marty_egui"]
```

Running `cargo build` without specifying a package will build `martypc_eframe` (the `martypc` binary) because it is listed as the sole `default-members` entry in the workspace `Cargo.toml`.

Sources: [Cargo.toml:2-24](), [crates/binaries/martypc_eframe/Cargo.toml:14-55]()

---

## Common Build Commands Reference

| Goal | Command |
|---|---|
| Debug build (default) | `cargo build` |
| Release build | `cargo build --release` |
| Optimized distribution build | `cargo build --profile release-lto` |
| With EGA support | `cargo build --features ega` |
| With EGA + VGA | `cargo build --features ega,vga` |
| With dev tooling | `cargo build --features devtools` |
| With CPU validator | `cargo build --features cpu_validator,arduino_validator` |
| Windows 7 compatible | `cargo build --profile release-lto --no-default-features --features win7,use_winit,use_wgpu,sound,opl,use_gilrs,use_serialport` |
| WASM debug | `cargo build --target wasm32-unknown-unknown` |
| WASM release via wasm-pack | `wasm-pack build --release --target web` |

Sources: [.github/workflows/windows.yml:49-53](), [.github/workflows/windows7.yml:45-49](), [.github/workflows/linux.yml:53-54](), [.github/workflows/macos.yml:33](), [.github/workflows/macos.yml:74](), [.vscode/tasks.json:1-92](), [.vscode/launch.json:1-30]()

---

# Page: Main Configuration Reference (martypc.toml)

# Main Configuration Reference (martypc.toml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [install/martypc.toml](install/martypc.toml)

</details>



## Purpose and Scope

This page is a full reference for `martypc.toml`, the primary configuration file for MartyPC. It controls machine selection, CPU behavior, emulator paths, display windows, scaler presets, input hotkeys, audio, serial bridging, and testing infrastructure.

This file does **not** define the internal hardware layout of a specific emulated machine (ROM sets, device cards, memory maps, etc.). That is handled by the machine configuration files described in [Machine Configuration Files](#2.3).

The canonical template for this file is located at [install/martypc.toml]().

---

## File Structure Overview

The file is a TOML document. Sections form a hierarchy. Array-of-table sections (prefixed `[[`) can appear multiple times to define lists of windows, scaler presets, VHD mounts, and serial ports.

**Diagram: Section Hierarchy in martypc.toml**

```mermaid
graph TD
    root["martypc.toml"]

    root --> meta["[meta]"]
    root --> machine["[machine]"]
    root --> emulator["[emulator]"]
    root --> gui["[gui]"]
    root --> validator["[validator]"]
    root --> tests["[tests]"]

    machine --> machine_input["[machine.input]"]
    machine --> machine_cpu["[machine.cpu]"]

    emulator --> emulator_backend["[emulator.backend]"]
    emulator --> emulator_audio["[emulator.audio]"]
    emulator --> emulator_media["[emulator.media]"]
    emulator --> emulator_debugger["[emulator.debugger]"]
    emulator --> emulator_input["[emulator.input]"]
    emulator --> emulator_serial_bridge["[emulator.serial_bridge]"]
    emulator --> emulator_benchmark["[emulator.benchmark]"]

    emulator_media --> vhd["[[emulator.media.vhd]] (array)"]
    emulator_serial_bridge --> port["[[emulator.serial_bridge.port]] (array)"]

    root --> window["[[emulator.window]] (array)"]
    root --> scaler_preset["[[emulator.scaler_preset]] (array)"]
    scaler_preset --> renderer["[emulator.scaler_preset.renderer]"]
```

Sources: [install/martypc.toml:1-726]()

---

## `[meta]`

Identifies the file type and version. MartyPC uses these fields for validation on load.

| Key | Type | Example | Description |
|---|---|---|---|
| `file_type` | string | `"main_config"` | Must be `"main_config"` |
| `config_version` | string | `"0.4"` | Config schema version |

Sources: [install/martypc.toml:4-7]()

---

## `[machine]`

Selects the emulated machine and controls ROM and ROM-adjacent behavior.

| Key | Type | Default | Description |
|---|---|---|---|
| `config_name` | string | `"ibm5160_xtide"` | Name of the machine configuration to load. Resolved against machine config files in the `machine` resource path. See [Machine Configuration Files](#2.3). |
| `config_overlays` | string array | `[]` | Optional list of overlay names to layer on top of the base machine config. |
| `prefer_oem` | bool | `false` | Prefer OEM ROMs over compatible alternatives when both are present. |
| `reload_roms` | bool | `true` | Reload ROMs from disk on hard reboot (not Ctrl+Alt+Del). |
| `patch_roms` | bool | `true` | Apply ROM patches defined in ROM sets. Disable for maximum authenticity. |
| `custom_roms` | bool | `true` | Enable loading of custom ROM definitions. |
| `no_roms` | bool | `false` | If `true`, no ROMs are loaded at all. |
| `disassembly_recording` | bool | `false` | Record a disassembly listing sorted by address as the machine runs. |
| `disassembly_file` | string | `"disassembly.lst"` | Output filename for disassembly recording (saved under `trace` resource path). |
| `terminal_port` | integer | _(absent)_ | If set, writes to this I/O port are echoed to the host terminal. ESC bytes are filtered. |
| `turbo` | bool | `false` | Run CPU at higher clock (7.16 MHz instead of 4.77 MHz on IBM PC/XT). Other devices remain at normal speed. |
| `pit_phase` | integer | `0` | PIT phase offset relative to CPU. Leave at `0` unless you know why you'd change it. |

### Known `config_name` Values

| Name | Description |
|---|---|
| `ibm5160_xtide` | IBM 5160 (XT) with XTIDE controller (ROM included) |
| `ibm5150_16k` | IBM 5150 with 16 KB RAM |
| `ibm5150_256k` | IBM 5150 with 256 KB RAM |
| `ibm5160` | IBM 5160 with no hard disk controller |
| `ibm5160_hdd` | IBM 5160 with original Xebec HDC (requires Xebec ROM) |
| `ibm_pcjr` | IBM PCjr |
| `tandy1000` | Tandy 1000 |
| `generic_xt` | Generic XT-compatible |

Sources: [install/martypc.toml:16-88]()

---

## `[machine.input]`

Overrides input-related machine defaults.

| Key | Type | Default | Description |
|---|---|---|---|
| `keyboard_layout` | string | _(machine default)_ | Override keyboard layout (e.g., `"US"`). A matching keyboard mapping file must be present in the `keyboard_layout` resource path. |
| `controller_layout` | string | `"TwoJoysticksTwoButtons"` | Configures the game port. Valid values: `TwoJoysticksTwoButtons`, `OneJoystickFourButtons`. |

Sources: [install/martypc.toml:92-104]()

---

## `[machine.cpu]`

Controls CPU emulation accuracy and debugging features.

| Key | Type | Default | Description |
|---|---|---|---|
| `dram_refresh_simulation` | bool | `true` | Simulate DRAM DMA refresh cycles. Required for accuracy with demos such as 8088MPH and Area 5150. |
| `wait_states` | bool | `true` | Emulate wait states from DMA, memory, and device I/O. Disabling increases speed but reduces accuracy. |
| `off_rails_detection` | bool | `false` | Halt when invalid instructions are detected. Disable for test programs like acid88. |
| `on_halt` | string | `"Warn"` | Behavior on unrecoverable CPU halt. Values: `Continue`, `Warn`, `Stop`. |
| `instruction_history` | bool | `false` | Record recent instruction history. Modest performance cost; primarily for debugging. |
| `service_interrupt` | bool | `true` | Enable MartyPC's internal service interrupt at vector `0xFC`. Required by `mdebug.com`. |
| `trace_on` | bool | `false` | Enable CPU tracing output. |
| `trace_mode` | string | `"CycleSigrok"` | Tracing format. See table below. |
| `trace_file` | string | `"cycle_trace.log"` | Output file for traces (saved under `trace` resource path). |

### CPU Trace Modes

| `trace_mode` Value | Output Granularity | Notes |
|---|---|---|
| `Instruction` | Per instruction | Slow; large output |
| `CycleText` | Per cycle, text | Very slow; very large output |
| `CycleCsv` | Per cycle, text/CSV | Recommended for cycle traces |
| `CycleSigrok` | Per cycle, Sigrok CSV | For import into PulseView; import string: `t,x20,l,l,x2,x3,l,l,l,l,l,l` |

> **Warning:** Any trace mode will generate multi-gigabyte files quickly. Use with care.

Sources: [install/martypc.toml:109-161]()

---

## `[emulator]`

General emulator options and resource path definitions.

### `basedir` and `paths`

| Key | Type | Default | Description |
|---|---|---|---|
| `basedir` | string | `"."` | Root directory for relative path resolution. The token `$basedir$` in path entries expands to this value. |
| `paths` | array of path entries | see below | Defines named resource paths used by the emulator. |
| `ignore_dirs` | string array | `["parking"]` | Directory names to skip during recursive resource scanning. |

Each entry in `paths` has the following fields:

| Field | Type | Required | Description |
|---|---|---|---|
| `resource` | string | yes | Resource type name |
| `path` | string | yes | Filesystem path; may contain `$basedir$` |
| `recurse` | bool | no | Whether to scan subdirectories |
| `create` | bool | no | Create the directory if it does not exist |

### Default Resource Names

| Resource Name | Default Path | Purpose |
|---|---|---|
| `machine` | `$basedir$/configs/machines` | Machine configuration TOML files |
| `keyboard_layout` | `$basedir$/configs/keyboard_layouts` | Keyboard layout mapping files |
| `romdef` | `$basedir$/configs/rom_definitions` | ROM definition files |
| `rom` | `$basedir$/media/roms` | ROM binary images |
| `hdd` | `$basedir$/media/hdds` | VHD hard disk images |
| `autofloppy` | `$basedir$/mount/floppy` | Auto-mounted floppy images |
| `floppy` | `$basedir$/media/floppies` | Floppy disk images |
| `cartridge` | `$basedir$/media/cartridges` | Cartridge images (PCjr, etc.) |
| `cassette` | `$basedir$/media/cassettes` | Cassette images |
| `dump` | `$basedir$/output/dumps` | Memory/state dumps |
| `trace` | `$basedir$/output/traces` | CPU trace output files |
| `screenshot` | `$basedir$/output/screenshots` | Screenshot output |

### General Emulator Keys

| Key | Type | Default | Description |
|---|---|---|---|
| `auto_poweron` | bool | `true` | Power on the machine automatically at startup (GUI mode only). |
| `cpu_autostart` | bool | `true` | Start the CPU running at startup; if `false`, CPU starts paused (GUI mode only). |
| `benchmark_mode` | bool | `false` | Run in benchmark mode. Equivalent to `--benchmark-mode` CLI flag. |
| `headless` | bool | `false` | Run without any windows. See [Headless and Alternative Frontends](#4.6). |
| `fuzzer` | bool | `false` | Run the instruction fuzzer (requires `validator` feature flag). |
| `title_hacks` | bool | `true` | Enable compatibility tweaks for specific software titles. |
| `debug_mode` | bool | `false` | Enables debug mode: disables CPU autostart, opens debug panels, turns on instruction history. |
| `debug_warn` | bool | `true` | Display a warning if MartyPC was compiled in debug mode. |
| `run_bin` | string | _(absent)_ | Path to a flat binary to run instead of booting the BIOS. |
| `run_bin_seg` | integer | `0x1000` | Segment at which to load `run_bin`. |
| `run_bin_ofs` | integer | `0x0000` | Offset at which to load `run_bin`. |
| `vreset_bin_seg` | integer | `0x1000` | Segment for the CPU reset vector when running a binary. |
| `vreset_bin_ofs` | integer | `0x0000` | Offset for the CPU reset vector when running a binary. |

Sources: [install/martypc.toml:178-243]()

---

## `[emulator.backend]`

Controls the rendering backend behavior.

| Key | Type | Default | Description |
|---|---|---|---|
| `vsync` | bool | `false` | Enable VSync. The FIFO presentation mode increases latency and can cause window resize issues; leaving this off is recommended for the wgpu frontend. |
| `macos_stripe_fix` | bool | `false` | Workaround for a wgpu bug causing vertical stripes in fullscreen on Intel macOS graphics. Sets the surface one pixel smaller than fullscreen. |

Sources: [install/martypc.toml:245-253]()

---

## `[emulator.audio]`

| Key | Type | Default | Description |
|---|---|---|---|
| `enabled` | bool | `true` | Initialize the sound system. Set to `false` to disable all audio. |

Sources: [install/martypc.toml:255-257]()

---

## `[emulator.media]`

Controls how media images are discovered and handled.

| Key | Type | Default | Description |
|---|---|---|---|
| `raw_sector_image_extensions` | string array | `["img","ima","dsk","mnx"]` | File extensions treated as raw sector floppy images; always shown in the image browser. |
| `write_protect_default` | bool | `false` | Default write-protect state for newly loaded floppy images. |

### `[[emulator.media.vhd]]`

An array of VHD images to auto-mount at startup. Each entry has:

| Key | Type | Description |
|---|---|---|
| `drive` | integer | Drive index (0 = C:, 1 = D:, etc.) |
| `filename` | string | VHD filename to locate in the `hdd` resource path |

Sources: [install/martypc.toml:259-291]()

---

## `[emulator.debugger]`

| Key | Type | Default | Description |
|---|---|---|---|
| `checkpoint_notify_level` | integer | `0` | Toast notification level for ROM checkpoints. |
| `breakpoint_notify` | bool | `true` | Show a toast notification when a breakpoint is hit. |

Sources: [install/martypc.toml:295-299]()

---

## `[[emulator.window]]`

An array of window definitions. At least one must be present. The first entry defines the **main window**. Additional entries are optional (set `enabled = false` to define but not activate them).

| Key | Type | Default | Description |
|---|---|---|---|
| `name` | string | _(required)_ | Unique name for the window. |
| `enabled` | bool | `true` | Whether this window is created. Can be set to `false` to disable optional windows. |
| `background` | bool | `true` | Render the primary card's output in the window background. |
| `background_color` | integer | `0x323338` | RGBA window background color (hex). |
| `size` | `{w, h}` | _(none)_ | Minimum initial window size. Actual size may be larger if the video aperture is larger. |
| `menu_adjust` | bool | `true` | Add the GUI menu bar height to window height so it does not overlap the video output. |
| `resizable` | bool | `true` | Whether the user can resize the window. |
| `card_id` | integer | _(none)_ | Index of the video card to display. Matches card order in the machine config. Omit to display no card. |
| `card_scale` | integer | _(none)_ | If present, sizes the window to `card_aperture × card_scale`. Overrides `size` and `resizable`. |
| `scaler_preset` | string | `"default"` | Name of a `[[emulator.scaler_preset]]` to apply to this window. |
| `always_on_top` | bool | `false` | Request window stays above all other windows. |

> **Note on sizing:** The real minimum window size is the unscaled video aperture of the attached card. If this exceeds `size`, `size` is ignored. To get exactly 640×480, use the `"Cropped"` aperture in your scaler preset renderer.

Sources: [install/martypc.toml:302-388]()

---

## `[[emulator.scaler_preset]]`

Named presets referenced by `[[emulator.window]]` entries. At least one preset named `"default"` must exist.

**Diagram: Window → ScalerPreset → Renderer Pipeline**

```mermaid
graph LR
    W["[[emulator.window]]"]
    W -->|"scaler_preset name"| SP["[[emulator.scaler_preset]]"]
    SP --> R["[emulator.scaler_preset.renderer]"]
    SP -->|"mode, filter, crt_effect, ..."| Scaler["MartyScaler"]
    R -->|"display_aperture, aspect_correction, composite"| VideoRenderer["VideoRenderer"]
    Scaler --> Output["Display Output"]
    VideoRenderer --> Scaler
```

Sources: [install/martypc.toml:405-535]()

### Scaler Preset Keys

| Key | Type | Default | Description |
|---|---|---|---|
| `name` | string | _(required)_ | Unique preset identifier. Must include `"default"`. |
| `mode` | string | `"Integer"` | Scaling mode. See table below. |
| `filter` | string | `"Linear"` | Texture filter. `Linear` (bilinear) or `Nearest` (nearest-neighbor). |
| `border_color` | integer | `0x323338` | RGBA color for borders and window backgrounds with no card. |
| `crt_effect` | bool | `false` | Enable CRT shader effects. |
| `crt_corner_radius` | float | `0.0` | Corner rounding: `0.0` (sharp) to `1.0` (maximum). |
| `crt_barrel_distortion` | float | `0.0` | Barrel distortion: `0` (none) to `1.0`. |
| `crt_phosphor_type` | string | `"Color"` | Phosphor emulation. Values: `Color`, `White`, `Green`, `Amber`. |
| `crt_scanlines` | bool | `false` | Emulate scanlines. |
| `gamma` | float | `1.0` | Gamma correction (applies when `crt_phosphor_type` is not `Color`). |

### Scaler Modes

| `mode` Value | Behavior |
|---|---|
| `Fixed` | Display at native base resolution (no scaling). |
| `Integer` | Scale to the largest integer multiple fitting the window. Clearest output, may have large borders. |
| `Fit` | Scale proportionally to fill the window. |
| `Stretch` | Stretch to exactly fill the window, ignoring aspect ratio. |

### `[emulator.scaler_preset.renderer]`

Renderer options appear as a subsection within each scaler preset definition and must be at the end of the preset block.

| Key | Type | Default | Description |
|---|---|---|---|
| `display_aperture` | string | _(none)_ | Aperture mode. See table below. |
| `aspect_correction` | bool | `true` | Scale output to 4:3 aspect ratio. Introduces vertical blur at non-integer scales. |
| `aspect_ratio` | `{h, v}` | `{h=4, v=3}` | Explicit aspect ratio to target. |
| `composite` | bool | `false` | Emulate composite color signal (artifact color). Has no effect unless the card is CGA. |

### Display Aperture Values

| `display_aperture` | Description |
|---|---|
| `Cropped` | Traditional resolution without overscan (320×200, 640×350, 640×480). |
| `Accurate` | Include overscan as it would appear on a typical CRT. |
| `Full` | Show entire overscan area. |
| `Debug` | Show full video field including horizontal and vertical blanking periods. |

### Built-in Preset Examples

| Preset Name | Notable Settings |
|---|---|
| `default` | Integer scale, Linear filter, CRT off, `Accurate` aperture, aspect correction on |
| `IBM 5153` | CRT on, barrel distortion 0.2, corner radius 0.2, scanlines, Color phosphor |
| `Green CRT` | CRT on, barrel distortion 0.2, corner radius 0.2, scanlines, Green phosphor |
| `Amber CRT` | CRT on, barrel distortion 0.2, corner radius 0.2, scanlines, Amber phosphor |

Sources: [install/martypc.toml:405-535]()

---

## `[emulator.input]`

**Diagram: Input Event Flow**

```mermaid
graph TD
    HW["Physical Input (keyboard/gamepad)"]
    HW --> hotkeys["hotkeys array"]
    HW --> joystick_keys["joystick_keys array"]
    hotkeys -->|"event name"| GuiEvent["GuiEvent dispatch"]
    joystick_keys -->|"JoyButton1, JoyUp, ..."| JoystickState["JoystickState"]
    GuiEvent --> Actions["CaptureMouse / CtrlAltDel / Reboot / Screenshot / ToggleGui / ToggleFullscreen / DebugStep..."]
```

Sources: [install/martypc.toml:540-599]()

### Top-level Input Keys

| Key | Type | Default | Description |
|---|---|---|---|
| `reverse_mouse_buttons` | bool | `false` | Override platform-detected mouse button order. |
| `keyboard_joystick` | bool | `false` | Enable keyboard → joystick emulation. Can be toggled with the `JoyToggle` hotkey. |
| `gamepad_dead_zone` | float | `0.2` | Analog stick dead zone threshold. Inputs below this value are treated as zero. |
| `gamepad_auto_connect` | bool | `true` | Auto-connect newly attached gamepads to the first available joystick slot. |
| `debug_keyboard` | bool | `false` | Print keystroke information to the terminal for debugging. |

### `hotkeys` Array

Each entry in `hotkeys` maps a keyboard sequence to an emulator event.

| Field | Type | Description |
|---|---|---|
| `event` | string | Event name (see table below) |
| `keys` | string array | Key code names from the keyboard mapping file |
| `scope` | string | When the hotkey fires: `Any`, `Gui`, `Machine`, `Captured` |
| `capture_disable` | bool | Disable this hotkey while input is captured |

### Hotkey Event Names

| Event | Description |
|---|---|
| `CaptureMouse` | Toggle mouse capture |
| `CtrlAltDel` | Send Ctrl+Alt+Del to the guest |
| `Reboot` | Hard reboot the emulated machine |
| `Screenshot` | Save a screenshot |
| `ToggleGui` | Show or hide the GUI overlay |
| `ToggleFullscreen` | Toggle fullscreen mode |
| `DebugStep` | Single-step the CPU (GUI scope) |
| `DebugStepOver` | Step over (GUI scope) |
| `JoyToggle` | Toggle keyboard joystick emulation |

### `joystick_keys` Array

Maps joystick input names to keyboard keys when `keyboard_joystick = true`.

| `input` Value | Description |
|---|---|
| `JoyButton1` | Fire button 1 |
| `JoyButton2` | Fire button 2 |
| `JoyUp` | Up direction |
| `JoyDown` | Down direction |
| `JoyLeft` | Left direction |
| `JoyRight` | Right direction |

Sources: [install/martypc.toml:540-599]()

---

## `[emulator.serial_bridge]`

Bridges emulated serial ports to physical host serial ports.

### `[[emulator.serial_bridge.connection]]`

Defines an active connection to a host serial port (optional; if defined, connection is attempted at startup).

| Key | Type | Description |
|---|---|---|
| `guest_port` | integer | Emulated COM port index (0 = COM1, 1 = COM2, …) |
| `host_port_name` | string | OS name of the physical host port (e.g., `"COM11"`) |

### `[[emulator.serial_bridge.port]]`

Defines serial communication parameters for a named host port. Use `"default"` to apply to all unmatched ports.

| Key | Type | Default | Description |
|---|---|---|---|
| `host_port_name` | string | `"default"` | OS port name or `"default"` |
| `baud_rate` | integer | `9600` | Baud rate |
| `stop_bits` | integer | `1` | Stop bits (1 or 2) |
| `data_bits` | integer | `8` | Data bits (7 or 8) |
| `parity` | string | `"None"` | Parity: `"Odd"`, `"Even"`, `"None"` |
| `flow_control` | string | `"None"` | Flow control: `"Hardware"`, `"Software"`, `"None"` |

Sources: [install/martypc.toml:604-641]()

---

## `[emulator.benchmark]`

Configuration for benchmark runs. Some options here mirror the `[machine]` section to define which machine to benchmark.

| Key | Type | Default | Description |
|---|---|---|---|
| `config_name` | string | `"ibm5160"` | Machine configuration to use for benchmarking |
| `config_overlays` | string array | `[]` | Overlays to apply |
| `prefer_oem` | bool | `true` | Prefer OEM ROMs |
| `end_condition` | string | `"Timeout"` | Benchmark termination condition. Values: `Timeout`, `Trigger`, `Cycles` |
| `timeout` | integer | `60` | Seconds to run when `end_condition = "Timeout"` |
| `cycles` | integer | `572400000` | CPU cycles to run when `end_condition = "Cycles"` |

Sources: [install/martypc.toml:645-657]()

---

## `[gui]`

Controls the appearance of the egui-based GUI overlay.

| Key | Type | Default | Description |
|---|---|---|---|
| `theme` | string | `"Purple"` | GUI color theme. Valid values: `DefaultLight`, `Lilac`, `Hal`, `DefaultDark`, `Purple`, `Cobalt`. |
| `menu_theme` | string | `"DefaultLight"` | Separate theme for the top menu bar. Same valid values as `theme`. |
| `zoom` | float | `1.0` | Global GUI zoom level. Range: 0.1–1.0. |

Sources: [install/martypc.toml:662-679]()

---

## `[validator]`

Configures the Arduino8088 hardware CPU validator. Requires an Arduino8088 device connected via USB. See [CPU Validation and Fuzzing](#3.1.3) for full context.

| Key | Type | Default | Description |
|---|---|---|---|
| `type` | string | `"Arduino8088"` | Validator type identifier. |
| `trigger_address` | integer | `0xFFFF0` | Physical address at which to trigger validation. |
| `trace_file` | string | `"./traces/validator_trace.log"` | File path for validator trace output. |

Sources: [install/martypc.toml:687-691]()

---

## `[tests]`

Controls JSON test generation and validation. Test generation requires a functioning validator (see `[validator]`).

| Key | Type | Default | Description |
|---|---|---|---|
| `test_mode` | string | `"None"` | Operating mode. Values: `None` (run normally), `Generate` (produce tests), `Validate` (run tests against core). |
| `test_seed` | integer | `1234` | Random seed for test generation. Same seed produces identical test sets. |
| `test_dir` | string | `"tests/v1"` | Directory to read from or write tests to. |
| `test_opcode_range` | `[start, end]` | `[0, 0]` | Inclusive opcode range to generate or validate. If start == end, only that opcode is processed. |
| `test_opcode_exclude_list` | integer array | `[0xF1]` | Opcodes to skip during generation or validation. |
| `test_opcode_gen_count` | integer | `5000` | Number of tests to generate per opcode. |
| `test_opcode_gen_append` | bool | `true` | If `true`, append to existing test JSON when count is below `test_opcode_gen_count`. If `false`, overwrite. |

Sources: [install/martypc.toml:696-726]()

---

## Configuration Loading in Code

The diagram below maps configuration sections to the Rust types used to deserialize them during emulator initialization. See [Emulator Initialization](#4.1) for the full initialization sequence.

**Diagram: TOML Sections → Rust Config Structs**

```mermaid
graph LR
    toml["martypc.toml"]

    toml --> MetaConfig["MetaConfig\n[meta]"]
    toml --> MachineConfigParams["MachineConfigParams\n[machine]"]
    toml --> EmulatorConfigParams["EmulatorConfigParams\n[emulator]"]
    toml --> GuiConfigParams["GuiConfigParams\n[gui]"]
    toml --> ValidatorConfigParams["ValidatorConfigParams\n[validator]"]
    toml --> TestConfigParams["TestConfigParams\n[tests]"]

    MachineConfigParams --> CpuConfigParams["CpuConfigParams\n[machine.cpu]"]
    MachineConfigParams --> InputConfigParams["InputConfigParams\n[machine.input]"]

    EmulatorConfigParams --> BackendConfigParams["BackendConfigParams\n[emulator.backend]"]
    EmulatorConfigParams --> AudioConfigParams["AudioConfigParams\n[emulator.audio]"]
    EmulatorConfigParams --> MediaConfigParams["MediaConfigParams\n[emulator.media]"]
    EmulatorConfigParams --> WindowConfigParams["WindowConfigParams\n[[emulator.window]]"]
    EmulatorConfigParams --> ScalerPresetConfigParams["ScalerPresetConfigParams\n[[emulator.scaler_preset]]"]
    EmulatorConfigParams --> EmulatorInputConfigParams["EmulatorInputConfigParams\n[emulator.input]"]
    EmulatorConfigParams --> SerialBridgeConfigParams["SerialBridgeConfigParams\n[emulator.serial_bridge]"]

    ScalerPresetConfigParams --> RendererConfigParams["RendererConfigParams\n[emulator.scaler_preset.renderer]"]
```

Sources: [install/martypc.toml:1-726]()

---

# Page: Machine Configuration Files

# Machine Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml](crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml)
- [crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs](crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs)
- [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs)
- [crates/marty_core/src/bus/dispatch.rs](crates/marty_core/src/bus/dispatch.rs)
- [crates/marty_core/src/bus/io.rs](crates/marty_core/src/bus/io.rs)
- [crates/marty_core/src/bus/memory.rs](crates/marty_core/src/bus/memory.rs)
- [crates/marty_core/src/bus/mod.rs](crates/marty_core/src/bus/mod.rs)
- [crates/marty_core/src/devices/mod.rs](crates/marty_core/src/devices/mod.rs)
- [crates/marty_core/src/machine.rs](crates/marty_core/src/machine.rs)
- [crates/marty_core/src/machine_config.rs](crates/marty_core/src/machine_config.rs)
- [crates/marty_core/src/machine_types.rs](crates/marty_core/src/machine_types.rs)
- [install/configs/machines/config_overlays.toml](install/configs/machines/config_overlays.toml)
- [install/configs/machines/generic_xt.toml](install/configs/machines/generic_xt.toml)
- [install/configs/machines/ibm5150.toml](install/configs/machines/ibm5150.toml)
- [install/configs/machines/ibm5160.toml](install/configs/machines/ibm5160.toml)
- [install/configs/machines/readme.md](install/configs/machines/readme.md)
- [install/media/hdds/default_xtide.vhd](install/media/hdds/default_xtide.vhd)

</details>



## Overview

This page covers the TOML-based machine configuration system that defines the emulated hardware of a MartyPC session. Machine configuration files specify which components are present — CPU variant, memory, video cards, storage controllers, input devices, and sound cards — and are separate from the main emulator settings (`martypc.toml`, described in [2.2](#2.2)).

The system has two distinct concepts: **base machine configurations** and **overlay configurations**. Both are defined in TOML files located in the `machines` resource directory. At startup, `MachineManager` loads all `.toml` files in that directory, collects all `[[machine]]` and `[[overlay]]` tables, and stores them by name. When a machine is selected, the named base configuration is merged with any referenced overlays to produce a `MachineConfiguration` struct that is passed to `MachineBuilder` and ultimately to `Machine::new()`.

For how the resulting `MachineConfiguration` is used to instantiate devices on the bus, see [3.2](#3.2). For the full emulator initialization sequence, see [4.1](#4.1).

---

## File Discovery and Loading

`MachineManager` (defined in [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:131-303]()) scans for all files with a `.toml` extension in the `machine` resource directory. Every such file is parsed as a `MachineConfigFile`, which is a struct with two optional top-level arrays:

```toml
[[machine]]   # Zero or more base machine configurations
...

[[overlay]]   # Zero or more overlay definitions
...
```

Any `.toml` file in the machines directory may contain any mix of `[[machine]]` and `[[overlay]]` entries. MartyPC ships with several such files:

| File | Contents |
|---|---|
| `install/configs/machines/ibm5150.toml` | IBM 5150 configurations |
| `install/configs/machines/ibm5160.toml` | IBM 5160 configurations |
| `install/configs/machines/generic_xt.toml` | Generic XT configurations |
| `install/configs/machines/config_overlays.toml` | Reusable overlay library |

All names across all files are merged into two global lookup maps: `configs` (keyed by machine name) and `overlays` (keyed by overlay name). Duplicate names cause an error. See [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:164-221]() for the loading logic.

*Sources: [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:164-221](), [install/configs/machines/readme.md](), [install/configs/machines/ibm5150.toml](), [install/configs/machines/ibm5160.toml]()*

---

## Configuration Resolution Pipeline

**Config Loading and Resolution Pipeline**

```mermaid
flowchart TD
    A["*.toml files\n(machines directory)"] -->|"ResourceManager::enumerate_items"| B["MachineManager::load_configs"]
    B -->|"parse_config_file"| C["MachineConfigFile"]
    C --> D["BTreeMap: configs\n(MachineConfigFileEntry)"]
    C --> E["BTreeMap: overlays\n(MachineConfigFileOverlayEntry)"]

    D -->|"get_config_with_overlays(name)"| F["base MachineConfigFileEntry\n(cloned)"]
    E -->|"apply_overlay() for each"| F
    F --> G["active_config: MachineConfigFileEntry"]
    G -->|"to_machine_config()"| H["MachineConfiguration"]

    I["MACHINE_DESCS: HashMap\n(MachineDescriptor)"] -->|"get_machine_descriptor()"| J["MachineDescriptor"]

    H --> K["MachineBuilder::build()"]
    J --> K
    K --> L["Machine::new()"]
    L -->|"bus.install_devices()"| M["BusInterface\n(devices instantiated)"]
```

*Sources: [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:260-303](), [crates/marty_core/src/machine.rs:361-477](), [crates/marty_core/src/machine_config.rs:447-604]()*

---

## Rust Struct Relationships

**Config Struct Relationships**

```mermaid
classDiagram
    class MachineConfigFile {
        +machine: Option~Vec~MachineConfigFileEntry~~
        +overlay: Option~Vec~MachineConfigFileOverlayEntry~~
    }
    class MachineConfigFileEntry {
        +name: String
        +machine_type: MachineType
        +rom_set: String
        +overlays: Option~Vec~String~~
        +cpu: Option~CpuConfig~
        +memory: MemoryConfig
        +ems: Option~EmsMemoryConfig~
        +speaker: bool
        +ppi_turbo: Option~bool~
        +fdc: Option~FloppyControllerConfig~
        +hdc: Option~HardDriveControllerConfig~
        +serial: Option~Vec~SerialControllerConfig~~
        +parallel: Option~Vec~ParallelControllerConfig~~
        +video: Option~Vec~VideoCardConfig~~
        +sound: Option~Vec~SoundDeviceConfig~~
        +keyboard: Option~KeyboardConfig~
        +serial_mouse: Option~SerialMouseConfig~
        +game_port: Option~GamePortConfig~
        +conventional_expansion: Option~Vec~ConventionalExpansionConfig~~
    }
    class MachineConfigFileOverlayEntry {
        +name: String
        +cpu: Option~CpuConfig~
        +memory: Option~MemoryConfig~
        +ems: Option~EmsMemoryConfig~
        +fdc: Option~FloppyControllerConfig~
        +hdc: Option~HardDriveControllerConfig~
        +serial: Option~Vec~SerialControllerConfig~~
        +parallel: Option~Vec~ParallelControllerConfig~~
        +video: Option~Vec~VideoCardConfig~~
        +sound: Option~Vec~SoundDeviceConfig~~
        +keyboard: Option~KeyboardConfig~
        +serial_mouse: Option~SerialMouseConfig~
        +game_port: Option~GamePortConfig~
        +conventional_expansion: Option~Vec~ConventionalExpansionConfig~~
    }
    class MachineConfiguration {
        +machine_type: MachineType
        +speaker: bool
        +ppi_turbo: Option~bool~
        +cpu: Option~CpuConfig~
        +memory: MemoryConfig
        +ems: Option~EmsMemoryConfig~
        +keyboard: Option~KeyboardConfig~
        +serial_mouse: Option~SerialMouseConfig~
        +video: Vec~VideoCardConfig~
        +sound: Vec~SoundDeviceConfig~
        +serial: Vec~SerialControllerConfig~
        +parallel: Vec~ParallelControllerConfig~
        +game_port: Option~GamePortConfig~
        +fdc: Option~FloppyControllerConfig~
        +hdc: Option~HardDriveControllerConfig~
        +conventional_expansion: Vec~ConventionalExpansionConfig~
    }
    class MachineDescriptor {
        +machine_type: MachineType
        +system_crystal: f64
        +cpu_type: CpuType
        +cpu_factor: ClockFactor
        +pit_type: PitType
        +have_ppi: bool
        +onboard_sound: Option~...~
    }

    MachineConfigFile "1" --> "*" MachineConfigFileEntry
    MachineConfigFile "1" --> "*" MachineConfigFileOverlayEntry
    MachineConfigFileEntry ..> MachineConfiguration : "converts to"
    MachineConfigFileOverlayEntry ..> MachineConfigFileEntry : "apply_overlay()"
    MachineDescriptor ..> MachineConfiguration : "used alongside"
```

*Sources: [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:65-121](), [crates/marty_core/src/machine_config.rs:130-305](), [crates/marty_core/src/machine_config.rs:368-393]()*

---

## The `[[machine]]` Table

Each `[[machine]]` entry defines a named base configuration. The `name` field is the identifier used in `martypc.toml` (under `[machine]`) to select this configuration.

### Top-Level Fields

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Unique identifier for this configuration |
| `type` | `MachineType` | Yes | Base hardware platform (see table below) |
| `rom_set` | string | Yes | ROM set alias, or `"auto"` |
| `overlays` | list of strings | No | Overlay names to apply, in order |
| `speaker` | bool | No (default `false`) | Enable PC speaker audio |
| `ppi_turbo` | bool or absent | No | Tri-state: absent = no turbo bit, `true` = PPI high enables turbo, `false` = PPI low enables turbo |

### Supported Machine Types

The `type` field maps to `MachineType` ([crates/marty_core/src/machine_types.rs:41-53]()). Each type selects a fixed `MachineDescriptor` from the `MACHINE_DESCS` static map ([crates/marty_core/src/machine_config.rs:447-603]()).

| `type` value | Platform | Base CPU | Notes |
|---|---|---|---|
| `"Ibm5150v64K"` | IBM 5150 | Intel 8088 | 16–64K motherboard; DIP-constrained memory steps |
| `"Ibm5150v256K"` | IBM 5150 | Intel 8088 | 64–256K motherboard; DIP-constrained memory steps |
| `"Ibm5160"` | IBM 5160 (XT) | Intel 8088 | |
| `"IbmPCJr"` | IBM PCjr | Intel 8088 | No DMA; onboard SN76489 sound; cartridge slots |
| `"Tandy1000"` | Tandy 1000 | Intel 8088 | Onboard SN76489 sound; no expansion video |
| `"Tandy1000HX"` | Tandy 1000 HX | Intel 8088 | As Tandy1000; turbo mode |
| `"Tandy1000SL"` | Tandy 1000 SL | Intel 8086 | Runs at ~7.16 MHz |
| `"CompaqPortable"` | Compaq Portable | Intel 8088 | |
| `"CompaqDeskpro"` | Compaq Deskpro | Intel 8086 | |

*Sources: [crates/marty_core/src/machine_types.rs:40-53](), [crates/marty_core/src/machine_config.rs:447-603]()*

---

## Hardware Component Sections

### `[machine.memory]`

Defines conventional memory. The `size` value is normalized to a 4K boundary. For IBM 5150 variants, it is further snapped to the nearest valid DIP-switch step ([crates/marty_core/src/machine_config.rs:610-672]()).

```toml
[machine.memory]
conventional.size = 0xA0000      # 640K
conventional.wait_states = 0
```

| Key | Type | Description |
|---|---|---|
| `conventional.size` | u32 (hex) | Amount of conventional RAM in bytes |
| `conventional.wait_states` | u32 | Access wait states (placeholder, not fully implemented) |

---

### `[machine.fdc]` and `[[machine.fdc.drive]]`

Floppy disk controller. The controller type currently determines the interrupt and DMA configuration. Up to four drives may be attached.

```toml
[machine.fdc]
bus_type = "ISA"
type = "IbmNec"

    [[machine.fdc.drive]]
    type = "360k"

    [[machine.fdc.drive]]
    type = "720k"
```

| Key | Valid Values | Description |
|---|---|---|
| `type` | `"IbmNec"`, `"IbmPCJrNec"` | FDC chip variant (`FdcType`) |
| `bus_type` | `"ISA"`, `"PCjr"` | Bus type |
| **drive** `type` | `"360k"`, `"720k"`, `"1.2m"`, `"1.44m"` | Drive capacity (`FloppyDriveType`) |
| **drive** `image` | filename string | Optional default disk image to mount |

*Sources: [crates/marty_core/src/machine_config.rs:231-243](), [crates/marty_core/src/machine_types.rs:263-267]()*

---

### `[machine.hdc]` and `[[machine.hdc.drive]]`

Hard disk controller. At most two drives may be attached for Xebec/XtIde controllers.

```toml
[machine.hdc]
bus_type = "ISA"
type = "IbmXebec"

    [[machine.hdc.drive]]
    format = "Mfm"
    vhd = "xebec20MB.vhd"
```

| Key | Valid Values | Description |
|---|---|---|
| `type` | `"IbmXebec"`, `"XtIde"`, `"JrIde"` | Controller variant (`HardDiskControllerType`) |
| `bus_type` | `"ISA"`, `"Isa8"`, `"PCjr"` | Bus type |
| **drive** `format` | `"Mfm"`, `"Rll"` | Encoding format (`HardDriveFormat`) |
| **drive** `vhd` | filename string | VHD image file to mount |

*Sources: [crates/marty_core/src/machine_config.rs:245-258](), [crates/marty_core/src/machine_types.rs:269-274]()*

---

### `[[machine.video]]`

Video card definition. Multiple cards may be specified (e.g., CGA + MDA). The `type` field maps to `VideoType`.

```toml
[[machine.video]]
bus_type = "ISA"
type = "CGA"
clock_mode = "Dynamic"
line_double = true
snow = false
```

| Key | Valid Values | Description |
|---|---|---|
| `type` | `"CGA"`, `"MDA"`, `"EGA"`, `"VGA"`, `"TGA"` | Video card type (`VideoType`) |
| `subtype` | `"Hercules"` | Optional card variant (`VideoCardSubType`) |
| `clock_mode` | `"Default"`, `"Dynamic"`, `"Cycle"`, `"Character"`, `"Scanline"` | Rendering clock granularity |
| `line_double` | bool | Apply line doubling for 200-line modes (before aspect correction) |
| `snow` | bool | Enable CGA snow effect |
| `dip_switch` | u8 | EGA DIP switch value (e.g. `0b1001` for EGA on EGA monitor) |

The `ega` and `vga` feature flags must be enabled at compile time for EGA and VGA to be available (see [2.1](#2.1)).

*Sources: [crates/marty_core/src/machine_config.rs:187-194](), [install/configs/machines/config_overlays.toml:147-226]()*

---

### `[[machine.serial]]` and `[[machine.serial.port]]`

Serial controller. Multiple controllers may be specified, each with multiple ports.

```toml
[[machine.serial]]
bus_type = "ISA"
type = "IbmAsync"

    [[machine.serial.port]]
    io_base = 0x3F8
    irq = 4

    [[machine.serial.port]]
    io_base = 0x2F8
    irq = 3
```

| Key | Valid Values | Description |
|---|---|---|
| `type` | `"IbmAsync"` | Controller type (`SerialControllerType`) |
| **port** `io_base` | u32 | I/O base address |
| **port** `irq` | u32 | IRQ line |
| **port** `out2_suppresses_int` | bool (default `true`) | OUT2 interrupt suppression |

---

### `[[machine.parallel]]` and `[[machine.parallel.port]]`

Parallel (LPT) controller.

```toml
[[machine.parallel]]
bus_type = "ISA"
type = "Standard"

    [[machine.parallel.port]]
    io_base = 0x378
```

---

### `[machine.keyboard]`

Keyboard type and layout. The `layout` value determines which translation file is loaded from the `keyboard/` directory.

```toml
[machine.keyboard]
type = "ModelF"
layout = "US"
typematic = true
typematic_delay = 500.0
typematic_rate = 50.0
```

| Key | Description |
|---|---|
| `type` | Keyboard model; currently only `"ModelF"` (83-key) |
| `layout` | Layout string, e.g. `"US"` — loads `keyboard_US.toml` |
| `typematic` | Enable emulated typematic repeat |
| `typematic_delay` | Milliseconds before repeat begins |
| `typematic_rate` | Milliseconds between repeated scancodes |

---

### `[machine.serial_mouse]`

Attaches a serial mouse to a specified COM port. Requires a serial controller to also be configured.

```toml
[machine.serial_mouse]
type = "Microsoft"
port = 1    # 0 = COM1, 1 = COM2
```

---

### `[machine.game_port]`

Game port / joystick interface.

```toml
[machine.game_port]
io_base = 0x201
```

---

### `[[machine.sound]]`

Sound devices. The `opl` feature flag must be enabled for AdLib to be available.

```toml
[[machine.sound]]
type = "AdLib"
io_base = 0x388

[[machine.sound]]
type = "SoundSource"
lpt_port = 0
```

| `type` | Description | Required field |
|---|---|---|
| `"AdLib"` | Yamaha OPL2 FM synthesis card | `io_base` |
| `"SoundSource"` | Disney Sound Source (PCM, via parallel port) | `lpt_port` |

---

### `[machine.ems]`

Expanded Memory Specification card.

```toml
[machine.ems]
ems_type = "Fantasy4MB"
window = 0xD000
io_base = 0x260
size = 0x400000
```

| Key | Valid Values | Description |
|---|---|---|
| `ems_type` | `"LoTech2MB"`, `"Fantasy4MB"` | EMS card variant (`EmsType`) |
| `window` | `0xC000`, `0xD000`, `0xE000` | 64K EMS page frame address |
| `io_base` | `0x260`, `0x264`, `0x268`, `0x26C` | I/O register base address |
| `size` | u32 | Total EMS backing memory in bytes |

---

### `[[machine.conventional_expansion]]`

Additional conventional memory cards, used for machines with limited onboard RAM (e.g., PCjr sidecars).

```toml
[[machine.conventional_expansion]]
type = "PCjr"
address = 0x20000
size = 0x80000
wait_states = 0
```

| Key | Valid Values | Description |
|---|---|---|
| `type` | `"PCjr"`, `"Isa8"` | Bus type for the expansion (`BusType`) |
| `address` | u32 | Physical start address |
| `size` | u32 | Size in bytes |
| `wait_states` | u32 | Memory access wait states |

*Sources: [crates/marty_core/src/machine_config.rs:276-283](), [install/configs/machines/config_overlays.toml:306-338]()*

---

## The Overlay Mechanism

Overlays reduce repetition across configurations. Common hardware combinations (keyboard, serial ports, floppy drives, video cards, etc.) are defined once as `[[overlay]]` entries and referenced by name in a machine config's `overlays` list.

**Overlay Application Order**

```mermaid
flowchart LR
    base["MachineConfigFileEntry\n(base config)"] --> merge1["apply_overlay()\nfirst overlay"]
    merge1 --> merge2["apply_overlay()\nsecond overlay"]
    merge2 --> mergeN["apply_overlay()\n...Nth overlay"]
    mergeN --> final["active_config\n(MachineConfigFileEntry)"]
```

The base config's `overlays` array is evaluated first, in order. Additional overlays may also be passed in programmatically via `get_config_with_overlays()` ([crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:260-288]()).

### Merge Semantics

Overlay fields follow different merge strategies depending on whether they are singular or plural:

| Field type | Strategy | Examples |
|---|---|---|
| Singular (scalar/struct) | **Replace** — overlay value wins if present | `cpu`, `memory`, `ems`, `fdc`, `hdc`, `keyboard`, `serial_mouse`, `game_port` |
| Collection (array) | **Extend** — overlay entries are appended | `serial`, `parallel`, `video`, `sound`, `conventional_expansion` |

This means a machine config can define a base video card inline and an overlay can add additional cards, or an overlay can add serial ports without overwriting existing ones.

*Sources: [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:100-121](), [install/configs/machines/config_overlays.toml]()*

### Standard Overlay Library

The file `install/configs/machines/config_overlays.toml` provides a library of pre-defined overlays. The table below lists them:

| Overlay Name | Adds |
|---|---|
| `cpu_v20` | CPU upgrade to NEC V20 |
| `lotech_ems` | LoTech 2MB EMS card |
| `fantasy_ems` | Fantasy 4MB EMS card |
| `adlib` | AdLib OPL2 sound card |
| `sound_source` | Disney Sound Source |
| `adlib_and_sound_source` | Both AdLib and Sound Source |
| `us_modelf_keyboard` | Model F keyboard, US layout, typematic |
| `parallel_port` | Standard LPT card at 0x378 |
| `pcxt_2_serial_ports` | Two-port IBM async serial card (COM1+COM2) |
| `ibm_xebec` | IBM Xebec HDC with 20MB VHD |
| `ibm_cga` | CGA video card, Default clocking |
| `ibm_mda` | MDA video card |
| `hercules` | MDA/Hercules video card |
| `ibm_ega` | EGA card on EGA monitor |
| `ibm_ega_on_cga` | EGA card on CGA monitor |
| `ibm_cga_and_mda` | CGA + MDA dual-head |
| `ibm_vga` | VGA card |
| `pcxt_2_720k_floppies` | Two 720K floppy drives via IbmNec FDC |
| `pcxt_2_360k_floppies` | Two 360K floppy drives via IbmNec FDC |
| `pcxt_4_360k_floppies` | Four 360K floppy drives via IbmNec FDC |
| `microsoft_serial_mouse` | Microsoft serial mouse on COM2 |
| `microsoft_serial_mouse_com1` | Microsoft serial mouse on COM1 |
| `game_port` | Game port at 0x201 |
| `pcjr_memory_sidecar` | 512K PCjr memory sidecar (fills to 640K) |
| `xtide` | XT-IDE hard disk controller |
| `jride` | JrIDE hard disk controller + PCjr memory |

*Sources: [install/configs/machines/config_overlays.toml]()*

---

## Complete Example

The following is a typical IBM 5160 configuration from `install/configs/machines/ibm5160.toml` using overlays for common peripherals:

```toml
[[machine]]
name = "ibm5160"
type = "Ibm5160"
rom_set = "auto"
speaker = true
overlays = [
    "pcxt_2_720k_floppies",
    "pcxt_2_serial_ports",
    "us_modelf_keyboard",
    "microsoft_serial_mouse",
    "game_port",
]

    [machine.memory]
    conventional.size = 0xA0000
    conventional.wait_states = 0

    [[machine.video]]
    bus_type = "ISA"
    type = "CGA"
    clock_mode = "Dynamic"
```

The video card and memory are defined inline; the remaining hardware (FDC, serial card, keyboard, mouse, game port) is contributed by overlays. After all overlays are applied, the result is a `MachineConfigFileEntry` containing the full hardware description.

*Sources: [install/configs/machines/ibm5160.toml:34-55]()*

---

## Relationship to `MachineDescriptor`

A `MachineConfiguration` (user-configurable hardware) is always paired with a `MachineDescriptor` (fixed hardware). The descriptor is not read from config files; it is statically defined in `MACHINE_DESCS` ([crates/marty_core/src/machine_config.rs:447-603]()) and looked up by `MachineType`.

**Config vs Descriptor Responsibilities**

```mermaid
flowchart LR
    subgraph "User-Defined (MachineConfiguration)"
        A["RAM amount\n(MemoryConfig)"]
        B["Video cards\n(VideoCardConfig)"]
        C["Storage controllers\n(FDC / HDC)"]
        D["Serial / parallel\n(SerialControllerConfig)"]
        E["Sound devices\n(SoundDeviceConfig)"]
        F["Keyboard / mouse"]
        G["EMS card\n(EmsMemoryConfig)"]
    end
    subgraph "Fixed by Platform (MachineDescriptor)"
        H["system_crystal: f64"]
        I["cpu_type: CpuType"]
        J["cpu_factor: ClockFactor"]
        K["pit_type: PitType"]
        L["have_ppi: bool"]
        M["onboard_sound\n(SoundChipType)"]
        N["dma_type: Option~DmaType~"]
    end
    A & B & C & D & E & F & G --> MC["MachineConfiguration"]
    H & I & J & K & L & M & N --> MD["MachineDescriptor"]
    MC --> Build["MachineBuilder::build()"]
    MD --> Build
    Build --> Machine["Machine"]
```

The `MachineDescriptor::is_compatible_configuration()` method ([crates/marty_core/src/machine_config.rs:427-444]()) validates that any CPU upgrade specified in the config is compatible with the base CPU type before the machine is constructed.

*Sources: [crates/marty_core/src/machine_config.rs:368-444](), [crates/marty_core/src/machine.rs:562-566]()*

---

## CPU Upgrade Override

A `[machine.cpu]` section (or its overlay equivalent) allows the base CPU to be replaced with a compatible variant. At present, only the Intel 8088 ↔ NEC V20 substitution is supported:

```toml
[machine.cpu]
upgrade_type = "NecV20"
```

Compatibility is checked via the `COMPATIBLE_CPUS` map ([crates/marty_core/src/machine_config.rs:348-354]()). The resolved CPU type is used in `Machine::new()` to instantiate the correct `CpuDispatch` variant ([crates/marty_core/src/machine.rs:571-573]()).

*Sources: [crates/marty_core/src/machine_config.rs:130-133](), [crates/marty_core/src/machine_config.rs:348-354](), [install/configs/machines/config_overlays.toml:7-10]()*

---

# Page: Core Emulation

# Core Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml](crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml)
- [crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs](crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs)
- [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs)
- [crates/marty_core/src/bus/dispatch.rs](crates/marty_core/src/bus/dispatch.rs)
- [crates/marty_core/src/bus/io.rs](crates/marty_core/src/bus/io.rs)
- [crates/marty_core/src/bus/memory.rs](crates/marty_core/src/bus/memory.rs)
- [crates/marty_core/src/bus/mod.rs](crates/marty_core/src/bus/mod.rs)
- [crates/marty_core/src/devices/mod.rs](crates/marty_core/src/devices/mod.rs)
- [crates/marty_core/src/machine.rs](crates/marty_core/src/machine.rs)
- [crates/marty_core/src/machine_config.rs](crates/marty_core/src/machine_config.rs)
- [crates/marty_core/src/machine_types.rs](crates/marty_core/src/machine_types.rs)
- [install/configs/machines/config_overlays.toml](install/configs/machines/config_overlays.toml)
- [install/martypc.toml](install/martypc.toml)

</details>



## Purpose and Scope

This page describes the internal architecture of the `marty_core` crate: how the `Machine`, `BusInterface`, CPU, and peripheral devices are organized, how the execution loop operates, and how the core exposes itself to frontends.

For CPU-specific internals (instruction decode, BIU state, T-states), see [CPU Emulation](#3.1). For how the bus and machine are constructed from ROM and configuration data, see [System Bus and Machine](#3.2). For individual device implementations, see [Device Emulation Overview](#3.3). For how the frontend initializes the core, see [Emulator Initialization](#4.1).

---

## `marty_core` Crate Overview

`marty_core` is the platform-independent emulation library. It has no GUI or windowing dependencies. Frontends import it as a library dependency and interact with it through the `Machine` struct.

The crate is organized into the following primary modules:

| Module | Purpose |
|---|---|
| `machine` | `Machine` struct, `MachineBuilder`, execution control |
| `bus` | `BusInterface`, IO dispatch, MMIO dispatch, memory access |
| `cpu_808x` | Intel 8088/8086 implementation |
| `cpu_necvx0` | NEC V20/V30 implementation |
| `cpu_common` | Shared `Cpu` trait, `CpuDispatch`, `CpuAddress`, etc. |
| `devices` | All peripheral device implementations |
| `machine_config` | `MachineDescriptor`, `MachineConfiguration` |
| `machine_types` | Enums for `MachineType`, `FdcType`, `HardDiskControllerType`, etc. |
| `device_traits` | Shared traits: `VideoCard`, `SoundDevice` |

Sources: [crates/marty_core/src/devices/mod.rs:1-66](), [crates/marty_core/src/machine.rs:1-36](), [crates/marty_core/src/bus/mod.rs:1-35]()

---

## Machine Configuration Types

Before a `Machine` is created, two complementary configuration types must be resolved.

### `MachineDescriptor`

`MachineDescriptor` is a compile-time-defined, read-only description of a machine's motherboard architecture. It is not user-editable. A static table of descriptors is defined in `MACHINE_DESCS` (a `lazy_static` `HashMap<MachineType, MachineDescriptor>`).

Key fields:

| Field | Type | Description |
|---|---|---|
| `machine_type` | `MachineType` | Enum variant (e.g. `Ibm5160`, `IbmPCJr`) |
| `system_crystal` | `f64` | System clock in MHz (derived: 157.5/11.0 ≈ 14.318 MHz) |
| `cpu_type` | `CpuType` | Default CPU (e.g. `Intel8088`) |
| `cpu_factor` | `ClockFactor` | CPU clock as divisor or multiplier of system crystal |
| `bus_type` | `BusType` | `Isa8`, `Isa16`, or `PCjr` |
| `have_ppi` | `bool` | Whether an 8255 PPI is present |
| `dma_type` | `Option<DmaType>` | `Single`, `Chained`, or absent (PCjr has no DMA) |
| `onboard_sound` | `Option<(SoundChipType, u16, ClockFactor)>` | Onboard sound chip (PCjr/Tandy SN76489) |
| `pcjr_cart_slot` | `bool` | Whether cartridge slots are present |

Sources: [crates/marty_core/src/machine_config.rs:369-424]()

### `MachineConfiguration`

`MachineConfiguration` is the user-defined hardware configuration, read from TOML machine definition files. It specifies optional components layered on top of the fixed architecture described by `MachineDescriptor`.

Key fields:

| Field | Type | Description |
|---|---|---|
| `machine_type` | `MachineType` | Identifies the base machine |
| `memory` | `MemoryConfig` | Conventional memory size and wait states |
| `video` | `Vec<VideoCardConfig>` | One or more video cards |
| `sound` | `Vec<SoundDeviceConfig>` | Optional sound cards |
| `fdc` | `Option<FloppyControllerConfig>` | Floppy controller and drives |
| `hdc` | `Option<HardDriveControllerConfig>` | Hard disk controller and drives |
| `serial` | `Vec<SerialControllerConfig>` | Serial ports |
| `parallel` | `Vec<ParallelControllerConfig>` | Parallel ports |
| `ems` | `Option<EmsMemoryConfig>` | EMS card (LoTech or Fantasy) |
| `conventional_expansion` | `Vec<ConventionalExpansionConfig>` | Expansion RAM regions |

Sources: [crates/marty_core/src/machine_config.rs:285-305](), [crates/marty_core/src/machine_types.rs:41-53]()

---

## Core Data Structures

**Component ownership hierarchy**

```mermaid
graph TD
    Machine["Machine\n(machine.rs)"] --> CpuDispatch["CpuDispatch\n(cpu_common)"]
    CpuDispatch --> Intel808x["Intel808x\n(cpu_808x)"]
    CpuDispatch --> NecVx0["NecVx0\n(cpu_necvx0)"]
    Intel808x --> BusInterface["BusInterface\n(bus/mod.rs)"]
    NecVx0 --> BusInterface
    BusInterface --> Pit["pit: Option(Pit)"]
    BusInterface --> Ppi["ppi: Option(Box(Ppi))"]
    BusInterface --> Dma["dma1/dma2: Option(Box(DMAController))"]
    BusInterface --> Pic["pic1/pic2: Option(Box(Pic))"]
    BusInterface --> Fdc["fdc: Option(Box(FloppyController))"]
    BusInterface --> Hdc["hdc / xtide / jride"]
    BusInterface --> Video["videocards: FxHashMap(VideoCardId, VideoCardDispatch)"]
    BusInterface --> Sound["adlib / sn76489 / sound_source"]
    BusInterface --> Serial["serial: Option(SerialPortController)"]
    BusInterface --> Memory["memory: Vec(u8)\nmemory_mask: Vec(u8)"]
```

Sources: [crates/marty_core/src/machine.rs:481-515](), [crates/marty_core/src/bus/mod.rs:434-500]()

### `Machine`

`Machine` is the top-level struct. It owns the `CpuDispatch` value (which in turn owns `BusInterface`). It maintains execution state, ROM manifest, event queue, and disassembly listing.

Key fields:

| Field | Type | Description |
|---|---|---|
| `cpu` | `CpuDispatch` | Active CPU, owns `BusInterface` |
| `state` | `MachineState` | Power state |
| `cpu_cycles` | `u64` | Cumulative CPU cycles |
| `system_ticks` | `u64` | Cumulative system clock ticks |
| `rom_manifest` | `MachineRomManifest` | Loaded ROMs, checkpoints, patches |
| `checkpoint_map` | `HashMap<u32, usize>` | Address → checkpoint index |
| `events` | `Vec<MachineEvent>` | Events to return to frontend each frame |
| `turbo_button` | `bool` | Current turbo state |

Sources: [crates/marty_core/src/machine.rs:481-515]()

### `BusInterface`

`BusInterface` owns the system memory array and all connected devices. All device instances are stored as `Option<Box<Device>>` or `Option<Device>` directly in the struct (no registry indirection). This avoids the need for `RefCell` at the cost of a large struct.

Two key dispatch maps are maintained for fast access:

- `io_map: FxHashMap<u16, IoDeviceType>` — maps I/O port numbers to a device type enum
- `mmio_map_fast: [MmioDeviceType; MMIO_MAP_LEN]` — maps 8KB address segments to a device type enum

Sources: [crates/marty_core/src/bus/mod.rs:434-500]()

---

## Machine Construction

`MachineBuilder` implements the builder pattern to produce a `Machine`. All parameters are mandatory before `build()` is called.

```mermaid
flowchart LR
    A["MachineBuilder::new()"] --> B["with_core_config()"]
    B --> C["with_machine_config()"]
    C --> D["with_roms()"]
    D --> E["with_trace_mode()"]
    E --> F["with_sound_config()"]
    F --> G["build()"]
    G --> H["Machine::new()"]
    H --> I["CpuBuilder"]
    I --> J["BusInterface::install_devices()"]
    J --> K["Running Machine"]
```

Key builder methods on `MachineBuilder`:

| Method | Sets |
|---|---|
| `with_core_config()` | `CoreConfig` (base dir, options) |
| `with_machine_config()` | `MachineConfiguration` + resolves `MachineDescriptor` |
| `with_roms()` | `MachineRomManifest` (ROMs, checkpoints, patches) |
| `with_trace_mode()` | CPU trace mode (Instruction, CycleCsv, etc.) |
| `with_sound_config()` | `SoundOutputConfig` |
| `with_keyboard_layout()` | Layout file path |
| `with_listing_file()` | Disassembly listing output path |

Sources: [crates/marty_core/src/machine.rs:361-478]()

---

## Execution Model

### Machine State

Two state enums govern what the machine is doing at any point in time.

**`MachineState`** — power level state:

| Variant | Meaning |
|---|---|
| `On` | Machine is powered and running |
| `Paused` | CPU is paused, devices may still tick |
| `Resuming` | Transitioning back to running |
| `Rebooting` | Hard reset in progress |
| `Off` | Machine is off |

**`ExecutionState`** — CPU execution state:

| Variant | Meaning |
|---|---|
| `Running` | CPU is executing freely |
| `Paused` | Stopped at current instruction |
| `BreakpointHit` | Stopped due to a breakpoint |
| `StepOverHit` | `StepOver` target address reached |
| `Halted` | CPU executed `HLT` and is waiting for interrupt |

**`ExecutionOperation`** — operations the frontend can request:

| Variant | Preconditions |
|---|---|
| `Run` | `can_run()`: Paused, BreakpointHit, StepOverHit |
| `Pause` | `can_pause()`: Running |
| `Step` | `can_step()`: Paused, BreakpointHit, StepOverHit |
| `StepOver` | `can_step()` |
| `RunToNext` | `can_step()` |
| `Reset` | Any state |

Sources: [crates/marty_core/src/machine.rs:114-263]()

### Execution State Transitions

```mermaid
stateDiagram-v2
    [*] --> Paused : Machine power on
    Paused --> Running : ExecutionOperation::Run
    Running --> Paused : ExecutionOperation::Pause
    Running --> BreakpointHit : MEM_BPE_BIT hit
    Running --> Halted : HLT instruction
    BreakpointHit --> Running : ExecutionOperation::Run
    BreakpointHit --> Paused : ExecutionOperation::Step
    Halted --> Running : Interrupt received
    Paused --> Paused : ExecutionOperation::Step (single step)
```

Sources: [crates/marty_core/src/machine.rs:143-263]()

### Run Loop

Each call to `Machine::run()` performs a bounded amount of CPU work and returns a `MachineRunResult`:

```rust
pub struct MachineRunResult {
    pub cycles: u64,
    pub instructions: u64,
    pub sound_output: SoundOutput,
}
```

Internally, `run()` iterates:
1. Calls the CPU step function (`CpuDispatch::step()` or similar)
2. The CPU executes one instruction, ticking `BusInterface` for each bus cycle
3. After the CPU step, `BusInterface::run()` ticks all devices by the elapsed cycle count
4. Device events in `DeviceRunContext.events` are processed and may update machine state
5. If a `MEM_CP_BIT` address is executed, a `MachineEvent::CheckpointHit` is queued
6. If a `MEM_BPE_BIT` address is executed, execution transitions to `BreakpointHit`

The frontend drains `Machine.events` after each call to `run()`.

Sources: [crates/marty_core/src/machine.rs:86-111](), [crates/marty_core/src/bus/mod.rs:137-197]()

---

## The Bus Interface

### Memory Model

`BusInterface` maintains two parallel byte arrays of size `ADDRESS_SPACE` (1MB = 0x100000 bytes):

- `memory: Vec<u8>` — actual memory contents
- `memory_mask: Vec<u8>` — per-byte flag bits

**Memory mask flags:**

| Constant | Bit | Meaning |
|---|---|---|
| `MEM_ROM_BIT` | `0b1000_0000` | Address is ROM (write-protected) |
| `MEM_RET_BIT` | `0b0100_0000` | Return address (CALL/INT tracking) |
| `MEM_BPE_BIT` | `0b0010_0000` | Breakpoint on execute |
| `MEM_BPA_BIT` | `0b0001_0000` | Breakpoint on access |
| `MEM_CP_BIT`  | `0b0000_1000` | ROM checkpoint |
| `MEM_MMIO_BIT`| `0b0000_0100` | MMIO-mapped address |
| `MEM_SW_BIT`  | `0b0000_0010` | Cycle stopwatch |

On each memory read, the mask byte at that address is checked first. If `MEM_MMIO_BIT` is set, the read is dispatched to a device; otherwise, it falls through to the raw `memory` array. This check is a single array lookup, so the fast path (conventional memory) incurs minimal overhead.

Sources: [crates/marty_core/src/bus/mod.rs:119-126](), [crates/marty_core/src/bus/memory.rs:234-287]()

### Memory and I/O Dispatch

**Memory dispatch (read path)**

```mermaid
flowchart TD
    A["BusInterface::read_u8(address, cycles)"] --> B{"memory_mask[address]\n& MEM_MMIO_BIT ?"}
    B -- "0 (no MMIO)" --> C["return memory[address]"]
    B -- "set" --> D["mmio_map_fast[address >> MMIO_MAP_SHIFT]"]
    D --> E{"MmioDeviceType?"}
    E -- "Video(vid)" --> F["videocards[vid].mmio_read_u8()"]
    E -- "Ems" --> G["ems.mmio_read_u8() OR fantasy_ems.mmio_read_u8()"]
    E -- "Cart" --> H["cart_slot.mmio_read_u8()"]
    E -- "JrIde" --> I["jride.mmio_read_u8()"]
    E -- "MemoryExpansion(id)" --> J["memory_expansions[id].mmio_read_u8()"]
```

**I/O dispatch (read path)**

```mermaid
flowchart TD
    A["BusInterface::io_read_u8(port, cycles)"] --> B["io_map.get(port)"]
    B -- "None" --> C["return NO_IO_BYTE (0xFF)"]
    B -- "Some(IoDeviceType)" --> D{"match IoDeviceType"}
    D -- "Ppi" --> E["ppi.read_u8()"]
    D -- "Pit" --> F["pit.read_u8(SystemTicks)"]
    D -- "PicPrimary" --> G["pic1.read_u8()"]
    D -- "FloppyController" --> H["fdc.read_u8()"]
    D -- "Video(vid)" --> I["videocards[vid].io_read_u8(SystemTicks)"]
    D -- "Sound" --> J["adlib.read_u8()"]
    D -- "Ems" --> K["ems.read_u8() OR fantasy_ems.read_u8()"]
```

The `MMIO_MAP_SIZE` granularity is 8KB (`0x2000`). The fast map has 128 entries covering the 1MB address space. MMIO regions must be registered at 8KB-aligned boundaries.

Sources: [crates/marty_core/src/bus/memory.rs:234-288](), [crates/marty_core/src/bus/io.rs:46-166](), [crates/marty_core/src/bus/mod.rs:109-118]()

### Device Registration Macros

Two macros simplify device registration on the bus:

```rust
add_io_device!(self, device, IoDeviceType::Pit)
add_mmio_device!(self, device, MmioDeviceType::Video(card_id))
```

`add_io_device!` calls `device.port_list()` and inserts each `(port, IoDeviceType)` pair into `io_map` and `io_desc_map`. `add_mmio_device!` calls `device.get_mapping()` and calls `register_map()` for each `MemRangeDescriptor`.

Sources: [crates/marty_core/src/bus/mod.rs:502-519]()

---

## Device Architecture

### `IoDevice` Trait

Every device handling I/O ports implements `IoDevice`:

```rust
pub trait IoDevice {
    fn read_u8(&mut self, port: u16, delta: DeviceRunTimeUnit) -> u8;
    fn write_u8(&mut self, port: u16, data: u8,
                bus: Option<&mut BusInterface>,
                delta: DeviceRunTimeUnit,
                analyzer: Option<&mut LogicAnalyzer>);
    fn read_wait(&mut self, port: u16, delta: DeviceRunTimeUnit) -> u32;
    fn write_wait(&mut self, port: u16, delta: DeviceRunTimeUnit) -> u32;
    fn port_list(&self) -> Vec<(String, u16)>;
}
```

The `delta` parameter provides elapsed time since the last tick, allowing timing-sensitive devices to self-advance before responding.

The `bus` parameter on `write_u8` allows a device to perform bus operations during its write handler. Because Rust ownership prevents holding a mutable borrow of both the device and the bus simultaneously, devices that need the bus are temporarily taken out of `BusInterface` with `.take()`, called, then replaced.

Sources: [crates/marty_core/src/bus/mod.rs:356-395](), [crates/marty_core/src/bus/io.rs:241-250]()

### `MemoryMappedDevice` Trait

Devices that occupy a memory address range implement `MemoryMappedDevice`:

```rust
pub trait MemoryMappedDevice {
    fn get_read_wait(&mut self, address: usize, cycles: u32) -> u32;
    fn mmio_read_u8(&mut self, address: usize, cycles: u32,
                   cpumem: Option<&[u8]>) -> (u8, u32);
    fn mmio_read_u16(&mut self, address: usize, cycles: u32,
                    cpumem: Option<&[u8]>) -> (u16, u32);
    fn mmio_peek_u8(&self, address: usize, cpumem: Option<&[u8]>) -> u8;
    fn mmio_peek_u16(&self, address: usize, cpumem: Option<&[u8]>) -> u16;
    fn get_write_wait(&mut self, address: usize, cycles: u32) -> u32;
    fn mmio_write_u8(&mut self, address: usize, data: u8, cycles: u32,
                    cpumem: Option<&mut [u8]>) -> u32;
    fn mmio_write_u16(&mut self, address: usize, data: u16, cycles: u32,
                     cpumem: Option<&mut [u8]>) -> u32;
    fn get_mapping(&self) -> Vec<MemRangeDescriptor>;
}
```

The `cpumem` parameter provides a reference to the main memory array. Some devices (notably the TGA/PCjr video adapter) need to read from or write back to main memory during MMIO handling.

Sources: [crates/marty_core/src/bus/mod.rs:244-256]()

### Enum-based Dispatch

Rather than using trait objects (`dyn IoDevice`), most device dispatch is done through concrete enums. This avoids vtable overhead and makes device state directly accessible.

**`IoDeviceType`** (used in `io_map`):

```
A0Register, Ppi, Pit, DmaPrimary, DmaSecondary, PicPrimary, PicSecondary,
Serial, Parallel, FloppyController, HardDiskController, Mouse, Ems,
GamePort, Video(VideoCardId), Sound, Sn76489
```

**`MmioDeviceType`** (used in `mmio_map_fast`):

```
None, Memory, Video(VideoCardId), Cga, Ega, Vga, Rom, Ems,
MemoryExpansion(usize), Cart, JrIde
```

**`VideoCardDispatch`** — dispatches to `MDACard`, `CGACard`, `TGACard`, `EGACard`, `VGACard`.

Sources: [crates/marty_core/src/bus/mod.rs:297-424](), [crates/marty_core/src/bus/dispatch.rs:139-210]()

---

## Timing Model

The IBM PC/XT system clock is derived from a crystal: `157.5 / 11.0 ≈ 14.318 MHz`. The CPU clock is this divided by 3, giving ≈ 4.77 MHz.

`ClockFactor` expresses a device's clock relationship to the system crystal:

```rust
pub enum ClockFactor {
    Divisor(u8),    // device_clock = system_clock / n
    Multiplier(u8), // device_clock = system_clock * n
}
```

When the CPU completes some number of cycles, the bus converts that to system ticks and microseconds using `BusInterface.timing_table`, a precomputed lookup table:

```rust
pub struct TimingTableEntry {
    pub sys_ticks: u32,
    pub us: f64,
}
```

Device tick calls receive a `DeviceRunContext`:

```rust
pub struct DeviceRunContext {
    pub delta_ticks: u32,    // System ticks elapsed
    pub delta_us: f64,       // Microseconds elapsed
    pub break_on: Option<DeviceId>,
    pub events: VecDeque<DeviceEvent>,
}
```

Devices push `DeviceEvent` entries into the context's queue. The bus drains this queue and applies state changes (e.g. `NmiTransition`, `InterruptUpdate`, `DramRefreshUpdate`, `TurboToggled`).

`DeviceRunTimeUnit` allows devices to express time in either ticks or microseconds:
```rust
pub enum DeviceRunTimeUnit {
    SystemTicks(u32),
    Microseconds(f64),
}
```

Sources: [crates/marty_core/src/bus/mod.rs:137-197](), [crates/marty_core/src/bus/mod.rs:212-242](), [crates/marty_core/src/machine_config.rs:63-65]()

---

## ROM and Checkpoint System

`MachineRomManifest` bundles all ROM-related data:

```rust
pub struct MachineRomManifest {
    pub roms: Vec<MachineRomEntry>,       // ROM bytes + load addresses
    pub checkpoints: Vec<MachineCheckpoint>, // Monitored BIOS addresses
    pub patches: Vec<MachinePatch>,        // Byte patches applied at triggers
    pub rom_paths: Vec<PathBuf>,
}
```

**Checkpoints** are BIOS execution addresses of interest (e.g., POST stages). When installed, `MEM_CP_BIT` is set in `memory_mask` for each checkpoint address. When the CPU fetches that address, the machine fires `MachineEvent::CheckpointHit(index, level)`.

**Patches** are also triggered by checkpoint-like addresses. When a trigger address is executed, the patch bytes are written to the specified memory location. This is used to speed up boot sequences (e.g., skipping long memory tests).

The `checkpoint_map: HashMap<u32, usize>` and `patch_map: HashMap<u32, usize>` on `Machine` map trigger addresses to their index in the manifest for O(1) lookup.

Sources: [crates/marty_core/src/machine.rs:284-358](), [crates/marty_core/src/bus/mod.rs:651-689]()

---

## Frontend Integration

`Machine` does not know about any frontend. The frontend drives the core by calling `Machine` methods and consuming results. The primary interface points are:

| Method / Field | Direction | Purpose |
|---|---|---|
| `Machine::run()` | Frontend → Core | Execute a slice of emulation; returns `MachineRunResult` |
| `Machine.events` | Core → Frontend | `Vec<MachineEvent>` drained each frame |
| `MachineRunResult.sound_output` | Core → Frontend | Audio samples for this slice |
| `machine.bus().get_video_frame(card_id)` | Frontend → Core | Retrieve rendered video frame |
| `ExecutionControl::set_op()` | Frontend → Core | Request Pause, Step, Run, Reset |
| `Cpu::get_state()` | Frontend → Core | Read register state for debug UI |
| `BusInterface::io_read_u8()`/ `peek_u8()` | Frontend → Core | Memory/IO inspection for debug UI |

The frontend's `process_update` loop (see [Event Loop and GUI Events](#4.2)) calls `machine.run()` once per frame with a time budget, then processes `MachineEvent` entries: checkpoint hits trigger toast notifications, `Halted` may show a warning, and `Service` events handle the internal debug service interrupt.

Sources: [crates/marty_core/src/machine.rs:313-319](), [crates/marty_core/src/machine.rs:106-111]()

---

# Page: CPU Emulation

# CPU Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs](crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs)
- [crates/lib/frontend/marty_egui_common/src/lib.rs](crates/lib/frontend/marty_egui_common/src/lib.rs)
- [crates/marty_core/src/cpu_808x/biu.rs](crates/marty_core/src/cpu_808x/biu.rs)
- [crates/marty_core/src/cpu_808x/cycle.rs](crates/marty_core/src/cpu_808x/cycle.rs)
- [crates/marty_core/src/cpu_808x/logging.rs](crates/marty_core/src/cpu_808x/logging.rs)
- [crates/marty_core/src/cpu_808x/mod.rs](crates/marty_core/src/cpu_808x/mod.rs)
- [crates/marty_core/src/cpu_common/mod.rs](crates/marty_core/src/cpu_common/mod.rs)
- [crates/marty_core/src/cpu_vx0/addressing.rs](crates/marty_core/src/cpu_vx0/addressing.rs)
- [crates/marty_core/src/cpu_vx0/cpu.rs](crates/marty_core/src/cpu_vx0/cpu.rs)
- [crates/marty_core/src/cpu_vx0/cycle.rs](crates/marty_core/src/cpu_vx0/cycle.rs)
- [crates/marty_core/src/cpu_vx0/decode_8080.rs](crates/marty_core/src/cpu_vx0/decode_8080.rs)
- [crates/marty_core/src/cpu_vx0/emulation_mode.rs](crates/marty_core/src/cpu_vx0/emulation_mode.rs)
- [crates/marty_core/src/cpu_vx0/execute_8080.rs](crates/marty_core/src/cpu_vx0/execute_8080.rs)
- [crates/marty_core/src/cpu_vx0/execute_extended.rs](crates/marty_core/src/cpu_vx0/execute_extended.rs)
- [crates/marty_core/src/cpu_vx0/mod.rs](crates/marty_core/src/cpu_vx0/mod.rs)

</details>



This page describes the CPU emulation framework in `marty_core`: the common `Cpu` trait, the multi-CPU dispatch model, shared data types, register access, breakpoints, tracing, and the relationship between the CPU and `BusInterface`. It covers what is shared across all emulated CPU types.

For a deep dive into the Intel 8088/8086 implementation specifically, see [Intel 808x Implementation](#3.1.1).  
For the NEC V20/V30 implementation, see [NEC Vx0 Implementation](#3.1.2).  
For CPU validation and fuzzing infrastructure, see [CPU Validation and Fuzzing](#3.1.3).  
For how the CPU integrates with the system bus and machine loop, see [System Bus and Machine](#3.2).

---

## Framework Overview

MartyPC supports multiple CPU types through a common trait-based abstraction. Each CPU implementation — currently `Intel808x` and `NecVx0` — implements the `Cpu` trait. An `enum_dispatch`-powered enum (`CpuDispatch`) enables zero-cost dynamic dispatch over the two types without boxing.

The common framework lives in `crates/marty_core/src/cpu_common/`. The CPU implementations live in:

| Module path | Struct | CPU types covered |
|---|---|---|
| `crates/marty_core/src/cpu_808x/` | `Intel808x` | Intel 8088, Intel 8086, Harris 80C88 |
| `crates/marty_core/src/cpu_vx0/` | `NecVx0` | NEC V20, NEC V30 |

Each CPU **owns** its `BusInterface` instance. The CPU is the point of ownership for the entire bus and device tree during execution.

Sources: [crates/marty_core/src/cpu_common/mod.rs:544-549](), [crates/marty_core/src/cpu_808x/mod.rs:462-490](), [crates/marty_core/src/cpu_vx0/mod.rs:489-514]()

---

## The `Cpu` Trait

The `Cpu` trait is defined in `crates/marty_core/src/cpu_common/mod.rs` and is the sole interface through which the rest of `marty_core` interacts with any CPU. The `#[enum_dispatch]` attribute on the `CpuDispatch` enum automatically generates dispatch implementations.

**CPU Trait Method Groups**

| Group | Example methods | Purpose |
|---|---|---|
| Control | `reset`, `step`, `step_finish`, `flush_piq` | Execution control |
| State query | `get_type`, `get_ip`, `get_register16`, `get_flags`, `get_cycle_ct` | Register/flag reads |
| State mutation | `set_register16`, `set_register8`, `set_flags`, `set_nmi`, `set_intr` | Register/flag writes |
| Addressing | `flat_ip`, `flat_sp`, `eval_address` | Address calculations |
| Breakpoints | `set_breakpoints`, `get_step_over_breakpoint`, `set_stopwatch` | Debug breakpoints |
| Options | `set_option`, `get_option` | Runtime configuration |
| Bus access | `bus`, `bus_mut` | Borrow the owned bus |
| Logging | `emit_header`, `trace_flush`, `get_cycle_trace` | Cycle trace output |
| Validation | `get_vregisters`, `get_validator` | Test/validate integration |
| Fuzzing | `randomize_regs`, `randomize_mem`, `random_inst_from_opcodes` | Fuzz test support |

Sources: [crates/marty_core/src/cpu_common/mod.rs:600-679]()

---

## CPU Type System

**Dispatch Architecture**

```mermaid
graph TD
    CpuDispatch["CpuDispatch (enum)"]
    CpuDispatch -->|"variant"| I808x["Intel808x"]
    CpuDispatch -->|"variant"| Vx0["NecVx0"]
    CpuDispatch -.->|"impl via enum_dispatch"| CpuTrait["Cpu trait"]
    I808x -.->|"impl"| CpuTrait
    Vx0 -.->|"impl"| CpuTrait
    CpuTrait --> reset["reset()"]
    CpuTrait --> step["step()"]
    CpuTrait --> bus["bus() / bus_mut()"]
    CpuTrait --> get_reg["get_register16()"]
```

Sources: [crates/marty_core/src/cpu_common/mod.rs:544-548]()

**`CpuType` and `CpuSubType` enums**

`CpuType` uniquely identifies the active CPU for purposes like disassembly, queue sizing, and mode display. `CpuSubType` specifies hardware variants within a family.

```mermaid
graph LR
    CpuType -->|"variant"| T8088["Intel8088"]
    CpuType -->|"variant"| T8086["Intel8086"]
    CpuType -->|"variant"| TV20["NecV20(CpuArch)"]
    CpuType -->|"variant"| TV30["NecV30(CpuArch)"]
    TV20 --> Arch_I86["CpuArch::I86 (native)"]
    TV20 --> Arch_8080["CpuArch::I8080 (emulation)"]
    TV30 --> Arch2_I86["CpuArch::I86 (native)"]
    TV30 --> Arch2_8080["CpuArch::I8080 (emulation)"]
    CpuSubType -->|"variant"| ST8088["Intel8088"]
    CpuSubType -->|"variant"| ST8086["Intel8086"]
    CpuSubType -->|"variant"| STHC88["Harris80C88"]
    CpuSubType -->|"variant"| STNone["None"]
```

The `CpuArch` variant embedded in `NecV20` and `NecV30` tracks whether the V20/V30 is currently in native (i86) mode or 8080 emulation mode. This directly affects which decode table and disassembler are active.

`CpuType::queue_size()` returns the instruction pre-fetch queue size: 4 bytes for 8088/V20, 6 bytes for 8086/V30.

Sources: [crates/marty_core/src/cpu_common/mod.rs:88-93](), [crates/marty_core/src/cpu_common/mod.rs:336-442](), [crates/marty_core/src/cpu_common/mod.rs:444-451]()

---

## Core Shared Types

### `CpuAddress`

`CpuAddress` is an enum representing a CPU memory address in either segmented or flat form:

```
CpuAddress::Segmented(segment: u16, offset: u16)
CpuAddress::Flat(addr: u32)
```

It is used for reset vectors, breakpoints, step-over targets, and the `eval_address` expression evaluator. The helper `calc_linear_address(segment, offset)` computes `((segment << 4) + offset) & 0xFFFFF`.

Sources: [crates/marty_core/src/cpu_common/addressing.rs](), [crates/marty_core/src/cpu_common/mod.rs:45]()

### `ExecutionResult`

Returned by the execution path of each instruction. The machine loop inspects this to determine next actions.

| Variant | Meaning |
|---|---|
| `Okay` | Normal completion |
| `OkayJump` | Instruction caused a taken branch |
| `OkayRep` | REP-prefixed instruction still repeating |
| `ExecutionError(String)` | Emulator-level error |
| `ExceptionError(CpuException)` | CPU exception (divide error, bounds) |
| `Halt` | HLT instruction executed |

Sources: [crates/marty_core/src/cpu_common/mod.rs:96-105]()

### `StepResult`

Returned by `Cpu::step()` and `Cpu::step_finish()`, used by the debugger.

| Variant | Meaning |
|---|---|
| `Normal` | Ordinary step completed |
| `Call(CpuAddress)` | A CALL was executed; address is the expected return for step-over |
| `Rep(CpuAddress)` | REP string op; address is next instruction for step-over |
| `BreakpointHit` | A breakpoint was triggered |
| `StepOverHit` | Step-over target address reached |
| `ProgramEnd` | End address reached (used in test/headless mode) |

Sources: [crates/marty_core/src/cpu_common/mod.rs:499-511]()

### Register Enums

`Register8` and `Register16` are the canonical register identifiers used in the `Cpu` trait methods.

| Enum | Variants |
|---|---|
| `Register8` | `AL, CL, DL, BL, AH, CH, DH, BH` |
| `Register16` | `AX, CX, DX, BX, SP, BP, SI, DI, ES, CS, SS, DS, PC` |

`Register16::PC` is the internal program counter (physical fetch pointer), distinct from the architecturally-visible `IP` which is computed as `PC - queue_len`.

`Register16_8080` and `Register8_8080` provide 8080-mapped aliases used when the V20/V30 is in emulation mode. They convert to x86 register identifiers via `From` implementations.

Sources: [crates/marty_core/src/cpu_common/mod.rs:172-246]()

### `Segment`

```
Segment::None | CS | SS | DS | ES
```

Used throughout instruction decoding and address calculation to indicate the active segment. Segment overrides are represented as `Option<Segment>` in the instruction struct, replacing a custom enum in earlier versions of the code.

Sources: [crates/marty_core/src/cpu_common/mod.rs:248-256]()

---

## `CpuOption` — Runtime Configuration

The `CpuOption` enum is passed to `Cpu::set_option()` to configure emulation behavior at runtime.

| Option | Effect |
|---|---|
| `InstructionHistory(bool)` | Enable/disable instruction history ring buffer |
| `ScheduleInterrupt(bool, period, start, retrigger)` | Periodic interrupt injection for testing |
| `ScheduleDramRefresh(bool, period, start, retrigger)` | DRAM refresh DMA simulation |
| `DramRefreshAdjust(u32)` | Adjust DRAM refresh timing |
| `HaltResumeDelay(u32)` | Cycles to wait before resuming after HALT |
| `OffRailsDetection(bool)` | Detect runaway execution (repeated opcode 0x00) |
| `EnableWaitStates(bool)` | Toggle memory/IO wait state insertion |
| `TraceLoggingEnabled(bool)` | Enable cycle-level trace output |
| `EnableServiceInterrupt(bool)` | Enable internal emulator service interrupt |

Sources: [crates/marty_core/src/cpu_common/mod.rs:487-497]()

---

## Breakpoints and Stopwatches

Breakpoints are passed to the CPU as a `Vec<BreakPointType>` via `Cpu::set_breakpoints()`. The CPU checks the breakpoint list during each `step()` call.

`CycleStopWatch` and `StopWatchData` implement a cycle-accurate stopwatch: two addresses are specified (start, stop) and the CPU measures elapsed cycles between them. Up to two stopwatches are supported (indexed). This is used in the debugger's CPU Control window to time code regions.

The step-over mechanism uses `step_over_target: Option<CpuAddress>` inside the CPU struct. When `step()` returns `StepResult::Call`, the frontend calls `set_step_over_breakpoint` with the return address, and the CPU clears it when execution reaches that point.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:573-576](), [crates/marty_core/src/cpu_common/mod.rs:643-648]()

---

## Trace Logging

The `TraceMode` enum selects the cycle trace output format:

| Mode | Format | Description |
|---|---|---|
| `None` | — | No tracing |
| `CycleText` | Human-readable text | CycleText format with bus status, segment, queue op, I8288 signals |
| `CycleCsv` | Token-based CSV | Columnar cycle trace usable in spreadsheets |
| `CycleSigrok` | PulseView-compatible | Imports into sigrok/PulseView as logic analyzer data |
| `Instruction` | Instruction-level text | One line per instruction, not per cycle |

All modes write through `TraceLogger`. `CycleText` and `CycleCsv` populate `trace_str_vec` and `trace_token_vec` on the CPU struct respectively. `CycleSigrok` uses the `LogicAnalyzer` / `AnalyzerEntry` system which collects entries and emits edge transitions.

`CpuStringState` is a flat struct of pre-formatted strings representing the entire CPU register/flag state at a point in time, used by the GUI CPU state viewer (`CpuViewerControl`).

Sources: [crates/marty_core/src/cpu_common/mod.rs:453-484](), [crates/marty_core/src/cpu_808x/logging.rs:62-100]()

---

## CPU — Bus Interface

Each CPU struct directly owns a `BusInterface` field (`bus: BusInterface`). The `Cpu` trait exposes this via `bus() -> &BusInterface` and `bus_mut() -> &mut BusInterface`. This means:

- Memory reads and writes are performed by calling into `self.bus` directly from within instruction execute and BIU functions.
- I/O reads and writes are routed through `bus.io_read_u8` / `bus.io_write_u8`.
- Wait state counts are fetched from the bus during T2 of each bus cycle via `bus.get_read_wait` / `bus.get_write_wait`.

The CPU's BIU loop calls into the bus on every cycle that involves a data transfer (T3 or last Tw). The `BusInterface` also provides access to specific devices the CPU needs cycle-accurate interaction with (e.g., `bus.pit_mut()` is called from the logging module to read the PIT counter for DMA printout).

```mermaid
sequenceDiagram
    participant EU as "EU (execute)"
    participant BIU as "BIU (biu.rs / cycle.rs)"
    participant Bus as "BusInterface"
    participant Mem as "Memory / MMIO"
    EU->>BIU: "biu_read_u8 / biu_write_u8"
    BIU->>BIU: "set bus_status, begin address cycle (TaCycle::Tr)"
    BIU->>BIU: "T1: ALE asserted"
    BIU->>Bus: "get_read_wait / get_write_wait (T2)"
    BIU->>Bus: "read_u8 / write_u8 (T3 or last Tw)"
    Bus->>Mem: "dispatch to memory or device"
    Bus-->>BIU: "data + wait states"
    BIU-->>EU: "data available"
```

Sources: [crates/marty_core/src/cpu_808x/mod.rs:487-489](), [crates/marty_core/src/cpu_808x/biu.rs:96-172](), [crates/marty_core/src/cpu_808x/cycle.rs:145-175]()

---

## Internal `ServiceEvent` System

`ServiceEvent` is a small enum that allows the CPU to signal the emulator host asynchronously without a callback:

| Variant | Trigger |
|---|---|
| `TriggerPITLogging` | Request PIT log output |
| `QuitEmulator(u8)` | Request graceful shutdown (exit code) |

Events are pushed onto a `VecDeque<ServiceEvent>` inside the CPU and drained by the `Machine` on each iteration via `Cpu::get_service_event()`. This is primarily used by the `mquit` utility to terminate a headless test run.

Sources: [crates/marty_core/src/cpu_common/mod.rs:513-521]()

---

## CPU Initialization Flow

**CPU construction and reset flow**

```mermaid
flowchart TD
    A["Intel808x::new(cpu_type, subtype, clock_factor, trace_mode, trace_logger)"]
    A --> B["configure queue size and fetch_size based on subtype"]
    B --> C["optionally initialize CpuValidator"]
    C --> D["Intel808x::reset()"]
    D --> E["clear all registers and flags"]
    E --> F["set CS:PC from reset_vector (0xFFFF:0x0000)"]
    F --> G["execute 6 initial cycles (microcode 0x1e4-0x1e8)"]
    G --> H["biu_queue_flush() or set_queue_contents()"]
    H --> I["CPU ready for step()"]
```

The `Intel808x::new` constructor selects the instruction pre-fetch queue size based on `CpuSubType`: 4 bytes / byte-wide for 8088/Harris, 6 bytes / word-wide for 8086. The `reset()` method then executes the microcode reset sequence (lines `0x1e4`–`0x1e8`) to match cycle-accurate hardware reset behavior.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:797-868](), [crates/marty_core/src/cpu_808x/mod.rs:870-1025]()

---

## Module Map

**CPU common and implementation modules**

```mermaid
graph TD
    subgraph "cpu_common"
        CM["mod.rs — Cpu trait, CpuDispatch, CpuType, ExecutionResult"]
        CA["addressing.rs — CpuAddress, AddressingMode, Displacement"]
        CAlg["alu.rs — ALU trait impls (AluAdd, AluAdc, AluSbb, ...)"]
        CAN["analyzer.rs — LogicAnalyzer, AnalyzerEntry"]
        CB["builder.rs — CpuBuilder"]
        CI["instruction.rs — Instruction, InstructionWidth"]
        CMN["mnemonic.rs — Mnemonic, Mnemonic8080"]
        CO["operands.rs — OperandType, OperandSize"]
        CS["services.rs — CPUDebugServices"]
    end

    subgraph "cpu_808x"
        M808["mod.rs — Intel808x struct, TCycle, TaCycle, BusStatus"]
        BIU808["biu.rs — BIU logic, ByteQueue impl"]
        CYC808["cycle.rs — cycle_i(), tick_dma()"]
        LOG808["logging.rs — cycle_state_string(), sigrok output"]
        DEC808["decode.rs — instruction decoder"]
        EX808["execute.rs — instruction executor"]
        MC808["microcode.rs — microcode constants"]
    end

    subgraph "cpu_vx0"
        MVx0["mod.rs — NecVx0 struct"]
        BIUVx0["biu.rs — BIU logic"]
        CYCVx0["cycle.rs — cycle_i()"]
        EMVx0["emulation_mode.rs — enter/exit_emulation_mode()"]
        D8080["decode_8080.rs — 8080 instruction decode table"]
        EX8080["execute_8080.rs — 8080 instruction execution"]
        EXExt["execute_extended.rs — 0x0F-prefixed V20 instructions"]
    end

    CM --> M808
    CM --> MVx0
    CA --> M808
    CA --> MVx0
```

Sources: [crates/marty_core/src/cpu_808x/mod.rs:55-80](), [crates/marty_core/src/cpu_vx0/mod.rs:36-65](), [crates/marty_core/src/cpu_common/mod.rs:33-68]()

---

## `CpuStringState` and the Debug GUI

`CpuStringState` is a flat struct of pre-formatted `String` fields covering every visible register, each flag, cycle count, DMA state, and instruction queue content. It is produced by `Cpu::get_string_state()` on each GUI update tick.

The frontend's `CpuViewerControl` (in `crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs`) holds a cached `CpuStringState` and renders it using egui text-edit widgets. When the emulator is paused, the widgets become editable and changes are sent back as `GuiEvent::Register16Update(reg, val)` or `GuiEvent::CpuFlagsUpdate(flags)` events. The V20's `M` (mode) flag is shown as a read-only field since it cannot be directly edited through the normal flag update path.

Sources: [crates/marty_core/src/cpu_common/mod.rs:258-300](), [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:43-49](), [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:300-316]()

---

# Page: Intel 808x Implementation

# Intel 808x Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs](crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs)
- [crates/lib/frontend/marty_egui_common/src/lib.rs](crates/lib/frontend/marty_egui_common/src/lib.rs)
- [crates/marty_core/src/cpu_808x/biu.rs](crates/marty_core/src/cpu_808x/biu.rs)
- [crates/marty_core/src/cpu_808x/cycle.rs](crates/marty_core/src/cpu_808x/cycle.rs)
- [crates/marty_core/src/cpu_808x/logging.rs](crates/marty_core/src/cpu_808x/logging.rs)
- [crates/marty_core/src/cpu_808x/mod.rs](crates/marty_core/src/cpu_808x/mod.rs)
- [crates/marty_core/src/cpu_common/mod.rs](crates/marty_core/src/cpu_common/mod.rs)
- [crates/marty_core/src/cpu_vx0/addressing.rs](crates/marty_core/src/cpu_vx0/addressing.rs)
- [crates/marty_core/src/cpu_vx0/cpu.rs](crates/marty_core/src/cpu_vx0/cpu.rs)
- [crates/marty_core/src/cpu_vx0/cycle.rs](crates/marty_core/src/cpu_vx0/cycle.rs)
- [crates/marty_core/src/cpu_vx0/decode_8080.rs](crates/marty_core/src/cpu_vx0/decode_8080.rs)
- [crates/marty_core/src/cpu_vx0/emulation_mode.rs](crates/marty_core/src/cpu_vx0/emulation_mode.rs)
- [crates/marty_core/src/cpu_vx0/execute_8080.rs](crates/marty_core/src/cpu_vx0/execute_8080.rs)
- [crates/marty_core/src/cpu_vx0/execute_extended.rs](crates/marty_core/src/cpu_vx0/execute_extended.rs)
- [crates/marty_core/src/cpu_vx0/mod.rs](crates/marty_core/src/cpu_vx0/mod.rs)

</details>



## Purpose and Scope

This page covers the cycle-accurate emulation of the Intel 8088 and 8086 CPUs implemented in the `cpu_808x` module within `marty_core`. It details the dual EU/BIU architecture, T-state bus cycle model, address cycle pipeline, instruction prefetch queue mechanics, microcode execution model, and the cycle-level trace logging system.

For the common `Cpu` trait and multi-CPU dispatch model, see [3.1](). For the NEC V20/V30 implementation (which shares structural similarities), see [3.1.2](). For the CPU validation and fuzzing infrastructure, see [3.1.3]().

---

## Supported CPU Subtypes

The `Intel808x` struct implements three CPU subtypes, selected at construction time via the `CpuSubType` enum and `CpuType` discriminant.

| `CpuSubType` | Queue Size | Fetch Width | Bus Width |
|---|---|---|---|
| `Intel8088` | 4 bytes | Byte | Byte |
| `Harris80C88` | 4 bytes | Byte | Byte |
| `Intel8086` | 6 bytes | Word | Word |

The Harris 80C88 is treated identically to the Intel 8088 from a bus and queue perspective.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:806-823]()

---

## Module Structure

The `cpu_808x` crate module is split into focused submodules. Each submodule owns a distinct part of the CPU's behavior.

**Diagram: cpu_808x Module Structure**
```mermaid
graph TD
    mod["cpu_808x/mod.rs\n(Intel808x struct, TaCycle,\nTCycle, BusStatus, I8288)"]
    biu["biu.rs\n(BusInterface Unit logic:\nbiu_queue_read, biu_fetch_start,\nbiu_make_fetch_decision,\nbiu_queue_flush, biu_fetch_suspend)"]
    cycle["cycle.rs\n(cycle_i: T-state machine,\ntick_dma, biu_bus_end)"]
    decode["decode.rs\n(Instruction decode table)"]
    execute["execute.rs / execute_fn.rs\n(Instruction execution)"]
    microcode["microcode.rs\n(MC_* constants, microcode table)"]
    logging["logging.rs\n(cycle_state_string,\ncycle_state_tokens,\npush_analyzer_entry)"]
    queue["queue.rs\n(InstructionQueue: push8, push16,\npop, flush, has_room_for_fetch)"]
    interrupt["interrupt.rs"]
    alu["alu.rs / bcd.rs / muldiv.rs"]
    step["step.rs\n(step, step_finish)"]
    fuzzer["fuzzer.rs\n(randomize_regs, randomize_mem)"]

    mod --> biu
    mod --> cycle
    mod --> decode
    mod --> execute
    mod --> microcode
    mod --> logging
    mod --> queue
    mod --> interrupt
    mod --> alu
    mod --> step
    mod --> fuzzer
```

Sources: [crates/marty_core/src/cpu_808x/mod.rs:55-79]()

---

## The `Intel808x` Struct

The `Intel808x` struct holds the complete emulated CPU state. Key fields are grouped below.

### Registers

| Field | Type | Description |
|---|---|---|
| `a`, `b`, `c`, `d` | `GeneralRegister` | AX/BX/CX/DX as unions of `u16` / two `u8` halves |
| `sp`, `bp`, `si`, `di` | `u16` | Pointer and index registers |
| `cs`, `ds`, `ss`, `es` | `u16` | Segment registers |
| `pc` | `u16` | Program Counter — points to the **next byte to be fetched** (not the currently-executing instruction) |
| `flags` | `u16` | CPU flags register |
| `mc_pc` | `u16` | Microcode Program Counter |

`IP` is not a physical register. It is computed on demand by `ip()` as `pc - queue.len_p()`, accounting for bytes in the prefetch queue that have been fetched but not yet consumed.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:462-654](), [crates/marty_core/src/cpu_808x/mod.rs:1042-1047]()

### General Register Union

`GeneralRegister` is a `#[repr(C)]` union of a `u16` word and a `GeneralRegisterBytes` struct with `l` and `h` byte fields. This avoids shifts and masks for byte-register access.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:196-264]()

### Bus and Cycle State

| Field | Type | Description |
|---|---|---|
| `t_cycle` | `TCycle` | Current T-state within a bus cycle |
| `ta_cycle` | `TaCycle` | Current address pipeline cycle |
| `bus_status` | `BusStatus` | Bus status for current cycle (valid T1–T2) |
| `bus_status_latch` | `BusStatus` | Latched bus status (valid T1–T4) |
| `pl_status` | `BusStatus` | Pipelined (upcoming) bus status |
| `fetch_state` | `FetchState` | Current prefetch state |
| `bus_pending` | `BusPendingType` | Whether the EU has claimed the bus |
| `queue` | `InstructionQueue` | The instruction prefetch queue |
| `bus_width` | `BusWidth` | Byte (8088) or Word (8086) |
| `i8288` | `I8288` | Emulated Intel 8288 Bus Controller signal state |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:503-530]()

---

## EU and BIU Architecture

The 808x family splits CPU functionality between two logical units:

- **EU (Execution Unit)**: Decodes and executes instructions, manages registers and ALU operations. Reads instruction bytes from the queue. Drives `bus_pending` to request bus cycles.
- **BIU (Bus Interface Unit)**: Manages the physical bus, drives address and data lines, fills the prefetch queue with code bytes, and arbitrates bus access between the EU and DMA.

The BIU logic is primarily in `biu.rs`. The cycle state machine in `cycle.rs` coordinates both units each clock tick.

**Diagram: EU/BIU Interaction (key code paths)**
```mermaid
sequenceDiagram
    participant EU as "EU (execute.rs)"
    participant queue as "InstructionQueue (queue.rs)"
    participant BIU as "BIU (biu.rs)"
    participant bus as "BusInterface"

    BIU->>bus: "Code fetch (CodeFetch)"
    bus-->>BIU: "Byte data"
    BIU->>queue: "push8 / push16"
    EU->>queue: "biu_queue_read()"
    queue-->>EU: "Instruction byte"
    EU->>BIU: "bus_pending = EuEarly/EuLate"
    BIU->>bus: "MemRead / MemWrite / IoRead / IoWrite"
    bus-->>BIU: "Data"
    BIU-->>EU: "data_bus"
```

Sources: [crates/marty_core/src/cpu_808x/biu.rs:174-255](), [crates/marty_core/src/cpu_808x/cycle.rs:196-213]()

---

## T-State Bus Cycles

Each bus cycle consists of T-states. The `TCycle` enum represents all possible states.

| `TCycle` | Meaning |
|---|---|
| `Tinit` | Internal transition state — immediately becomes `T1` |
| `Ti` | Idle — no bus transaction active |
| `T1` | Address is driven on the bus; ALE asserted |
| `T2` | Read/write command signals asserted; ALE de-asserted |
| `T3` | Data latch; bus transfer occurs if no wait states |
| `Tw` | Wait state(s) inserted between T3 and T4 |
| `T4` | Bus cycle ends; fetched code bytes pushed to queue |

**Diagram: TCycle State Machine (cycle_i)**
```mermaid
stateDiagram-v2
    [*] --> Ti
    Ti --> T1 : "bus_status_latch != Passive"
    Ti --> Ti : "Passive"
    T1 --> T2
    T2 --> T3
    T3 --> Tw : "have_wait_states()"
    T3 --> T4 : "ready"
    Tw --> Tw : "have_wait_states()"
    Tw --> T4 : "ready"
    T4 --> Ti : "bus_status_latch = Passive"
    Tinit --> T1
```

The `READY` signal (`ready` field) is derived from whether any wait states remain. Wait states come from three sources: `bus_wait_states` (memory), `io_wait_states` (I/O), and `dma_wait_states`.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:299-364](), [crates/marty_core/src/cpu_808x/mod.rs:742-765]()

### I8288 Bus Controller Signals

The `I8288` struct models the command and control outputs of the Intel 8288 Bus Controller chip. Signals are set and cleared in `cycle_i()` as T-states advance.

| Signal | Set At | Meaning |
|---|---|---|
| `ale` | T1 | Address Latch Enable — valid address on bus |
| `mrdc` | T2 (read) | Memory Read Command |
| `amwc` | T2 (write) | Advanced Memory Write Command |
| `mwtc` | T3 (write) | Memory Write Command |
| `iorc` | T2 (IO read) | I/O Read Command |
| `aiowc` | T2 (IO write) | Advanced I/O Write Command |
| `iowc` | T3 (IO write) | I/O Write Command |
| `inta` | T2 (INTA) | Interrupt Acknowledge |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:446-460](), [crates/marty_core/src/cpu_808x/cycle.rs:114-145]()

---

## Address Cycle Pipeline (TaCycle)

The 8088 has a total 7-cycle bus access time, but 3 of those cycles — the address calculation cycles — can be **pipelined** during the final cycles of the preceding bus transaction. The `TaCycle` enum models this pipeline slot.

| `TaCycle` | Meaning |
|---|---|
| `Tr` | T-Request: EU or prefetcher requests a bus cycle |
| `Ts` | T-Start: First cycle of address calculation |
| `T0` | T-Zero: Address calculation completes (may repeat) |
| `Td` | T-Done: No address cycle in progress |
| `Ta` | T-Abort: Address cycle aborted (prefetch abort) |

**Diagram: TaCycle Pipeline (cycle_i transitions)**
```mermaid
stateDiagram-v2
    Td --> Td
    Tr --> Ts
    Ts --> T0
    T0 --> Td : "CodeFetch + no EU pending\n+ Ti/T4: calls biu_bus_begin_fetch()"
    T0 --> Ta : "CodeFetch + EuLate pending\n+ Ti/T4: calls biu_fetch_abort()"
    T0 --> T0 : "other conditions"
    Ta --> Ta
    Td --> Tr : "biu_fetch_start() called"
```

The pipeline allows a new bus address to be computed during T3/T4 of the current cycle, so the next bus cycle begins at T1 immediately after T4, with no idle cycles.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:246-295](), [crates/marty_core/src/cpu_808x/mod.rs:699-734]()

---

## Instruction Prefetch Queue

The `InstructionQueue` struct (in `queue.rs`) models the prefetch FIFO.

| CPU | Queue Capacity | Fetch Width | Policy Length |
|---|---|---|---|
| 8088 | 4 bytes | 1 byte | 3 bytes |
| 8086 | 6 bytes | 2 bytes | — |

`QUEUE_POLICY_LEN = 3` — when the queue contains exactly 3 bytes during a code fetch, the next fetch is delayed by `FETCH_DELAY = 2` cycles. This models the real hardware's fetch delay behavior.

### FetchState

| `FetchState` | Meaning |
|---|---|
| `Normal` | Fetching is active and unrestricted |
| `PausedFull` | Queue is full; fetch resumes when a byte is consumed |
| `Delayed(u8)` | Fetch delayed by N cycles (policy length trigger) |
| `Suspended` | Fetch suspended by EU via `biu_fetch_suspend()` (SUSP microcode) |
| `Halted` | Fetch suspended due to CPU HALT state |

### Queue Operations (`QueueOp`)

The `QueueOp` enum is set each cycle and is visible in trace logs. It reflects the state of the queue status pins (QS0/QS1 on real hardware).

| `QueueOp` | Meaning |
|---|---|
| `Idle` | No queue activity |
| `First` | First byte of an instruction read from queue |
| `Flush` | Queue flushed |
| `Subsequent` | Subsequent byte of an instruction read |

### Key BIU Queue Functions

| Function | Description |
|---|---|
| `biu_queue_read()` | Read one byte from queue; blocks until available |
| `biu_fetch_next()` | Preload next instruction byte after current instruction completes |
| `biu_make_fetch_decision()` | Called at Ti/T2/T4; decides whether to start a code fetch |
| `biu_fetch_start()` | Initiates an address cycle for code fetch (`ta_cycle = Tr`) |
| `biu_queue_flush()` | Flushes queue and immediately restarts fetching |
| `biu_fetch_suspend()` | Suspends fetching (used by SUSP microcode); waits for current fetch to complete |

Sources: [crates/marty_core/src/cpu_808x/biu.rs:40-44](), [crates/marty_core/src/cpu_808x/biu.rs:174-400](), [crates/marty_core/src/cpu_808x/mod.rs:385-393]()

---

## Microcode Execution Model

MartyPC models the 808x's internal microcode sequencer. Each instruction execution corresponds to a sequence of microcode operations, each taking one clock cycle. The `mc_pc` field tracks which microcode line is being executed.

The `microcode.rs` module provides `MC_*` constants as `u16` identifiers for specific microcode lines, plus a lookup table `MICROCODE_SRC_8088` mapping line numbers to source mnemonics (used for trace output).

Key constants:
- `MC_NONE` — no specific microcode address (generic cycle)
- `MC_CORR` — the CORR (correct PC) microcode routine
- `MC_RTN` — microcode return
- `MC_JUMP` — microcode jump

### `cycles_mc!` Macro

The `cycles_mc!` macro is used throughout instruction execution to tick the CPU while annotating each cycle with the microcode line being executed:

```rust
// Example: three microcode cycles with addresses 0x1e4, 0x1e5, 0x1e6
cycles_mc!(self, 0x1e4, 0x1e5, 0x1e6);
```

This expands to sequential calls to `cycle_i(address)`, which records the microcode address in `trace_instr` for logging.

### `corr()` — PC Correction

When an instruction is about to flush the queue (jump, call), the `corr()` method corrects `pc` to account for bytes in the queue that will be discarded:

```
self.pc = self.pc.wrapping_sub(self.queue.len())
```

This is a two-cycle operation corresponding to the CORR microcode routine.

Sources: [crates/marty_core/src/cpu_808x/mod.rs:1070-1077](), [crates/marty_core/src/cpu_808x/cycle.rs:61-68](), [crates/marty_core/src/cpu_common/mod.rs:558-565]()

---

## DMA and DRAM Refresh Simulation

The 808x emulation includes an internal scheduler (`tick_dma()`) called every CPU cycle that simulates the DRAM refresh DMA channel (channel 0). This is enabled by the `dram_refresh_simulation` flag.

**Diagram: DmaState Machine (tick_dma)**
```mermaid
stateDiagram-v2
    Idle --> Dreq : "dram_refresh_cycle_num == 0"
    Dreq --> Hrq : "next cycle"
    Hrq --> HoldA : "bus is Passive or T3/Tw/T4 and !lock"
    HoldA --> Operating0 : "bus_wait_states < 2"
    Operating0 --> Operating1 : "dma_wait_states = 7"
    Operating1 --> Operating2 : "dma_ack = true"
    Operating2 --> Operating3
    Operating3 --> Operating4 : "dma_holda = false"
    Operating4 --> Operating5 : "dma_aen = false"
    Operating5 --> Idle
```

The DMA scheduler injects `dma_wait_states` to stall the CPU while the DMA controller has bus ownership (`dma_aen = true`). This models the periodic ~15µs DRAM refresh cycle that reduces effective CPU throughput on real IBM PC hardware.

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:382-471](), [crates/marty_core/src/cpu_808x/mod.rs:346-357]()

---

## Cycle-Level Tracing

The `logging.rs` module implements three trace output formats, controlled by the `TraceMode` enum. Tracing is driven from `cycle_i()` via a call to `do_cycle_trace()`.

| `TraceMode` | Format | Output Function | Use |
|---|---|---|---|
| `CycleText` | Human-readable text, one line per cycle | `cycle_state_string()` | Human review, validator comparison |
| `CycleCsv` | Token vector per cycle | `cycle_state_tokens()` | GUI cycle trace table |
| `CycleSigrok` | Edge-pair timestamp CSV | `push_analyzer_entry()` / `emit_analyzer_entries()` | Import into sigrok PulseView |
| `Instruction` | One line per instruction | `instruction_state_string()` | High-level execution log |

### CycleText Format Fields

A single CycleText line captures the complete CPU state for one clock cycle. The `cycle_state_string()` function assembles the following fields:

| Field | Description |
|---|---|
| ALE indicator | `A:` if ALE is asserted |
| Segment | Active bus segment (`CS`, `DS`, `SS`, `ES`) |
| Queue op char | `F`=First, `S`=Subsequent, `E`=Flush, ` `=Idle |
| Preload char | `*` if a queue preload byte is pending |
| I8288 mem signals | `R`=MRDC, `A`=AMWC, `W`=MWTC |
| I8288 I/O signals | `R`=IORC, `A`=AIOWC, `W`=IOWC |
| Data transfer | `<-r XXXX` (read) or `->w XXXX` (write) |
| Address bus | 20-bit hex address |
| Bus status | `BusStatus` display string |
| TCycle | `T1`–`T4`, `Ti`, `Tw` |
| TaCycle | `Tr`, `Ts`, `T0`, `  ` (Td), `Ta` |
| Microcode addr | Hex microcode line or source mnemonic |
| Comment | Trace annotations added via `trace_comment()` |

### CycleSigrok Format

The sigrok format uses `LogicAnalyzer` (`AnalyzerEntry`) to accumulate bus signal states per cycle, then emit two edge rows per cycle (rising and falling clock edge) as a timestamped CSV compatible with sigrok's digital import. Signals captured include: address bus, READY, queue status (QS), bus status (S0-S2), CLK0, INTR, DMA REQ/HOLDA, and video sync signals (VS, HS, DEN).

Sources: [crates/marty_core/src/cpu_808x/logging.rs:61-246](), [crates/marty_core/src/cpu_808x/mod.rs:583-588]()

---

## Bus Status Types

The `BusStatus` enum represents the eight possible bus cycle types, advertised on status pins S0–S2 in Maximum mode. `Passive` (all pins high) indicates no active bus transaction.

| `BusStatus` | Value | Meaning |
|---|---|---|
| `InterruptAck` | 0 | Interrupt acknowledge cycle |
| `IoRead` | 1 | I/O read |
| `IoWrite` | 2 | I/O write |
| `Halt` | 3 | CPU halt notification |
| `CodeFetch` | 4 | Instruction prefetch |
| `MemRead` | 5 | Memory data read |
| `MemWrite` | 6 | Memory write |
| `Passive` | 7 | Idle (no active cycle) |

Sources: [crates/marty_core/src/cpu_808x/mod.rs:767-795]()

---

## Key State Relationships

**Diagram: Core State Fields and Their Governing Logic**
```mermaid
graph LR
    subgraph "TCycle (cycle.rs: cycle_i)"
        Tinit2["Tinit"]
        Ti2["Ti"]
        T12["T1"]
        T22["T2"]
        T32["T3"]
        Tw2["Tw"]
        T42["T4"]
    end

    subgraph "TaCycle (cycle.rs: cycle_i)"
        Tr2["Tr"]
        Ts2["Ts"]
        T02["T0"]
        Td2["Td"]
        Ta2["Ta"]
    end

    subgraph "FetchState (biu.rs)"
        Normal2["Normal"]
        PausedFull2["PausedFull"]
        Delayed2["Delayed(u8)"]
        Suspended2["Suspended"]
        Halted2["Halted"]
    end

    subgraph "BusPendingType (mod.rs)"
        BPN["None"]
        BPEarly["EuEarly"]
        BPLate["EuLate"]
    end

    T02 -->|"decides abort vs start"| BPLate
    FetchState -->|"checked in biu_make_fetch_decision"| Td2
    BPN -->|"allows code fetch"| Td2
    T42 -->|"push to InstructionQueue"| Normal2
```

Sources: [crates/marty_core/src/cpu_808x/cycle.rs:246-295](), [crates/marty_core/src/cpu_808x/biu.rs:402-432](), [crates/marty_core/src/cpu_808x/mod.rs:377-393]()

---

# Page: NEC Vx0 Implementation

# NEC Vx0 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs](crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs)
- [crates/lib/frontend/marty_egui_common/src/lib.rs](crates/lib/frontend/marty_egui_common/src/lib.rs)
- [crates/marty_core/src/cpu_808x/biu.rs](crates/marty_core/src/cpu_808x/biu.rs)
- [crates/marty_core/src/cpu_808x/cycle.rs](crates/marty_core/src/cpu_808x/cycle.rs)
- [crates/marty_core/src/cpu_808x/logging.rs](crates/marty_core/src/cpu_808x/logging.rs)
- [crates/marty_core/src/cpu_808x/mod.rs](crates/marty_core/src/cpu_808x/mod.rs)
- [crates/marty_core/src/cpu_common/mod.rs](crates/marty_core/src/cpu_common/mod.rs)
- [crates/marty_core/src/cpu_vx0/addressing.rs](crates/marty_core/src/cpu_vx0/addressing.rs)
- [crates/marty_core/src/cpu_vx0/cpu.rs](crates/marty_core/src/cpu_vx0/cpu.rs)
- [crates/marty_core/src/cpu_vx0/cycle.rs](crates/marty_core/src/cpu_vx0/cycle.rs)
- [crates/marty_core/src/cpu_vx0/decode_8080.rs](crates/marty_core/src/cpu_vx0/decode_8080.rs)
- [crates/marty_core/src/cpu_vx0/emulation_mode.rs](crates/marty_core/src/cpu_vx0/emulation_mode.rs)
- [crates/marty_core/src/cpu_vx0/execute_8080.rs](crates/marty_core/src/cpu_vx0/execute_8080.rs)
- [crates/marty_core/src/cpu_vx0/execute_extended.rs](crates/marty_core/src/cpu_vx0/execute_extended.rs)
- [crates/marty_core/src/cpu_vx0/mod.rs](crates/marty_core/src/cpu_vx0/mod.rs)

</details>



This page documents the NEC V20/V30 CPU emulation in MartyPC, covering the `NecVx0` struct, its module layout, the native-mode extended instruction set, and the 8080 emulation mode. It focuses on the `cpu_vx0` crate module within `marty_core`.

For the underlying bus cycle model, prefetch queue, and T-state machinery shared with the Intel 8088 (which the Vx0 largely replicates), see the Intel 808x Implementation page ([3.1.1](#3.1.1)). For CPU validation and testing infrastructure, see ([3.1.3](#3.1.3)).

---

## Overview

The NEC V20 and V30 are drop-in replacements for the Intel 8088 and 8086, respectively. They are source-compatible with those processors but add:

- A set of extended native-mode instructions (prefixed `0F`).
- A built-in **8080 emulation mode** that allows direct execution of Intel 8080 programs.
- Additional REP prefix variants (`REPNC`, `REPC`).
- A **Mode flag** (`MD`) in bit 15 of the flags register, which tracks whether the CPU is in native or 8080-emulation mode.

MartyPC's Vx0 emulation lives entirely in `crates/marty_core/src/cpu_vx0/` and is exposed as the `NecVx0` struct. It implements the same `Cpu` trait as `Intel808x`, allowing it to be dispatched through the `CpuDispatch` enum.

---

## Module Layout

The `cpu_vx0` crate module mirrors the structure of `cpu_808x`, with several additions for the extended and 8080-mode instruction sets.

**Title: cpu_vx0 Submodule Breakdown**
```mermaid
graph TD
    A["cpu_vx0/mod.rs\n(NecVx0 struct, constants, LUTs)"] --> B["addressing.rs"]
    A --> C["alu.rs"]
    A --> D["bcd.rs"]
    A --> E["bitwise.rs"]
    A --> F["biu.rs"]
    A --> G["cpu.rs\n(Cpu trait impl)"]
    A --> H["cycle.rs"]
    A --> I["decode.rs\n(DecodeTable, native)"]
    A --> J["decode_8080.rs\n(DECODE_8080, DECODE_8080_ED)"]
    A --> K["decode_v20.rs\n(OperandTemplate, extended)"]
    A --> L["display.rs"]
    A --> M["emulation_mode.rs\n(enter/exit_emulation_mode)"]
    A --> N["execute.rs\n(native instruction dispatch)"]
    A --> O["execute_8080.rs\n(execute_8080_instruction)"]
    A --> P["execute_extended.rs\n(execute_extended_instruction)"]
    A --> Q["fuzzer.rs"]
    A --> R["interrupt.rs"]
    A --> S["jump.rs"]
    A --> T["logging.rs"]
    A --> U["microcode.rs"]
    A --> V["mnemonic.rs"]
    A --> W["modrm.rs"]
    A --> X["muldiv.rs"]
    A --> Y["queue.rs\n(InstructionQueue)"]
    A --> Z["stack.rs"]
    A --> AA["step.rs"]
    A --> AB["string.rs"]
```

Sources: [crates/marty_core/src/cpu_vx0/mod.rs:36-64]()

Modules in bold differ meaningfully from the `cpu_808x` counterpart:

| Module | Purpose |
|---|---|
| `decode.rs` | Native-mode decode table; manages `DecodeTable` and table switching |
| `decode_v20.rs` | Operand templates for extended (0Fh-prefix) V20 instructions |
| `decode_8080.rs` | Static decode tables `DECODE_8080` and `DECODE_8080_ED` |
| `emulation_mode.rs` | `enter_emulation_mode()` / `exit_emulation_mode()` |
| `execute_extended.rs` | Execution logic for 0Fh-prefix extended instructions |
| `execute_8080.rs` | Execution logic for 8080-mode instructions |
| `bitwise.rs` | Extended bitfield operations (BINS, BEXT, TEST1, etc.) |

---

## The NecVx0 Struct

`NecVx0` is the central CPU state struct, defined in `crates/marty_core/src/cpu_vx0/mod.rs`. Its layout is nearly identical to `Intel808x`, with the following important differences:

[crates/marty_core/src/cpu_vx0/mod.rs:488-540]()

| Field | Type | Purpose |
|---|---|---|
| `cpu_type` | `CpuType` | Tracks current type including arch mode (`I86` or `I8080`) |
| `decode` | `DecodeTable` | Holds the active instruction decode table (swaps on mode change) |
| `flags` | `u16` | Flags register; bit 15 is the MD (Mode) flag |
| `emulation_mode` | `bool` | True when in 8080-emulation mode |
| `fetch_size` | `TransferSize` | Byte for V20, Word for V30 |

The `RepType` enum gains two extra variants not present in `Intel808x`:

```
RepType::Repnc   // REP if no carry
RepType::Repc    // REP if carry
```

[crates/marty_core/src/cpu_vx0/mod.rs:383-393]()

---

## CPU Type Representation

In `cpu_common`, the `CpuType` enum represents NEC CPUs as parameterized variants carrying a `CpuArch` field. This allows the same `CpuType::NecV20` or `CpuType::NecV30` value to indicate which instruction set mode is currently active.

[crates/marty_core/src/cpu_common/mod.rs:88-94]()
[crates/marty_core/src/cpu_common/mod.rs:336-343]()

**Title: CpuType and CpuArch Relationship**
```mermaid
graph LR
    CT["CpuType (enum)"] -->|"Intel8088"| I88["Intel8088 (no arch)"]
    CT -->|"Intel8086"| I86["Intel8086 (no arch)"]
    CT -->|"NecV20(arch)"| V20["NecV20(CpuArch)"]
    CT -->|"NecV30(arch)"| V30["NecV30(CpuArch)"]
    V20 -->|"CpuArch::I86"| NM20["Native Mode\n(80x86 ISA)"]
    V20 -->|"CpuArch::I8080"| EM20["Emulation Mode\n(8080 ISA)"]
    V30 -->|"CpuArch::I86"| NM30["Native Mode"]
    V30 -->|"CpuArch::I8080"| EM30["Emulation Mode"]
```

Sources: [crates/marty_core/src/cpu_common/mod.rs:88-94](), [crates/marty_core/src/cpu_common/mod.rs:336-443]()

The `CpuType` is used by the disassembler dispatch in `CpuType::decode()` and `CpuType::tokenize_instruction()`:

```rust
CpuType::NecV20(arch) | CpuType::NecV30(arch) => match arch {
    CpuArch::I86   => NecVx0::decode(bytes, peek),
    CpuArch::I8080 => NecVx0::decode_8080(bytes, peek),
},
```

[crates/marty_core/src/cpu_common/mod.rs:424-432]()

The `CpuDispatch` enum, also in `cpu_common`, holds either an `Intel808x` or a `NecVx0` and dispatches via `#[enum_dispatch]`:

[crates/marty_core/src/cpu_common/mod.rs:544-548]()

---

## The Mode Flag

The V20/V30 use bit 15 of the flags register as the **MD (Mode)** flag. This bit does not exist on the Intel 8088/8086.

```
CPU_FLAG_MODE: u16 = 0b1000_0000_0000_0000   // bit 15
```

[crates/marty_core/src/cpu_vx0/mod.rs:162]()

- **MD = 1**: native mode (80x86 instruction set)
- **MD = 0**: 8080 emulation mode

The `FLAGS_POP_MASK` in the Vx0 includes bit 15 so that `POPF` can restore the mode bit, unlike the 808x where the top four bits are always masked:

```
// Vx0
FLAGS_POP_MASK: u16 = 0b1000_1111_1101_0101

// 808x
FLAGS_POP_MASK: u16 = 0b0000_1111_1101_0101
```

[crates/marty_core/src/cpu_vx0/mod.rs:175]()
[crates/marty_core/src/cpu_808x/mod.rs:171]()

The CPU state viewer in the frontend checks `cpu_type.is_nec()` to conditionally display the MD flag:

[crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:304-305]()

---

## Native Mode: Extended Instructions

The V20/V30 add an extended instruction set accessible via the `0F` opcode prefix. These instructions are decoded in `decode_v20.rs` and executed in `execute_extended.rs`.

**Title: Extended Instruction Execution Flow (Native Mode)**
```mermaid
sequenceDiagram
    participant "step.rs" as step
    participant "execute.rs" as exec
    participant "execute_extended.rs" as ext
    participant "BusInterface" as bus

    step->>exec: "execute_instruction()"
    exec->>exec: "opcode == 0x0F ?"
    exec->>ext: "execute_extended_instruction()"
    ext->>bus: "read_operand8/16()"
    ext->>ext: "ALU / bitfield logic"
    ext-->>exec: "ExecutionResult"
```

Sources: [crates/marty_core/src/cpu_vx0/execute_extended.rs:56-100]()

Notable extended instructions implemented in `execute_extended.rs`:

| Opcode | Mnemonic | Description |
|---|---|---|
| `0F 10` / `0F 18` | `TEST1 r/m8, CL/imm8` | Bit test (byte) |
| `0F 11` / `0F 19` | `TEST1 r/m16, CL/imm8` | Bit test (word) |
| `0F 12` / `0F 1A` | `CLR1 r/m8, CL/imm8` | Clear bit |
| `0F 13` / `0F 1B` | `SET1 r/m8, CL/imm8` | Set bit |
| `0F 14` / `0F 1C` | `NOT1 r/m8, CL/imm8` | Complement bit |
| `0F 20` | `ADD4S` | 4-bit packed BCD add string |
| `0F 22` | `SUB4S` | 4-bit packed BCD subtract string |
| `0F 26` | `CMP4S` | 4-bit packed BCD compare string |
| `0F 28` | `ROL4 r/m8` | Rotate nibble left |
| `0F 2A` | `ROR4 r/m8` | Rotate nibble right |
| `0F 31` | `INS r/m16, reg` | Bitfield insert |
| `0F 33` | `EXT r/m16, reg` | Bitfield extract |

[crates/marty_core/src/cpu_vx0/execute_extended.rs:95-380]()

> **Note:** `BRKEM` (the instruction that formally enters 8080 emulation mode via the native instruction set) is noted in the changelog as not yet implemented as of version 0.2.1. Entry into emulation mode in the current implementation is handled by the internal `enter_emulation_mode()` function when required by the decode path.

---

## 8080 Emulation Mode

### Overview

The NEC V20/V30 contain hardware-level 8080 emulation. When active, the CPU fetches and executes Intel 8080 opcodes. The V20/V30 registers are remapped to simulate the 8080's register set.

### Entering and Exiting Emulation Mode

Mode transitions are managed by `emulation_mode.rs`.

[crates/marty_core/src/cpu_vx0/emulation_mode.rs:35-84]()

**Title: Emulation Mode State Machine**
```mermaid
stateDiagram-v2
    NativeMode: "Native Mode\n(CpuArch::I86)\nMD flag = 1"
    EmulationMode: "8080 Emulation Mode\n(CpuArch::I8080)\nMD flag = 0"

    NativeMode --> EmulationMode: "enter_emulation_mode()\nclears MD flag\ncalls decode.set_emulation_table()"
    EmulationMode --> NativeMode: "exit_emulation_mode()\nsets MD flag\ncalls decode.set_native_table()"
```

Sources: [crates/marty_core/src/cpu_vx0/emulation_mode.rs:42-83]()

`enter_emulation_mode()` performs three actions:
1. Clears the `Flag::Mode` bit in the flags register.
2. Updates `self.cpu_type` to `CpuType::NecV20(CpuArch::I8080)` (or V30 equivalent), which directs the disassembler to use 8080 mnemonics.
3. Calls `self.decode.set_emulation_table()`, which switches the active decode table to `DECODE_8080`.

`exit_emulation_mode()` reverses these steps.

On `reset()`, the CPU always starts in native mode — `CPU_FLAG_MODE` is set in the initial flags and `exit_emulation_mode()` is called:

[crates/marty_core/src/cpu_vx0/cpu.rs:120-125]()

### Register Mapping

The 8080 has a different register set. The V20/V30 map 8080 registers onto their own x86-compatible registers. The lookup tables are defined as constants in `cpu_vx0/mod.rs`:

[crates/marty_core/src/cpu_vx0/mod.rs:281-297]()

**8-bit register mapping (REGISTER8_8080_LUT):**

| 8080 Register | x86 Register (marty_core) |
|---|---|
| B | `Register8::CH` |
| C | `Register8::CL` |
| D | `Register8::DH` |
| E | `Register8::DL` |
| H | `Register8::BH` |
| L | `Register8::BL` |
| MEM (indirect HL) | `None` (handled separately) |
| ACC (accumulator) | `Register8::AL` |

**16-bit register pair mapping (REGISTER16_8080_LUT):**

| 8080 Register Pair | x86 Register |
|---|---|
| BC | `Register16::CX` |
| DE | `Register16::DX` |
| HL | `Register16::BX` |
| SP | `Register16::BP` |

The same mappings appear in `cpu_common/mod.rs` as `From` trait implementations on `Register8_8080` and `Register16_8080`:

[crates/marty_core/src/cpu_common/mod.rs:115-169]()

### Instruction Decoding in 8080 Mode

8080-mode decoding is done by `NecVx0::decode_8080()`, which uses two static tables in `decode_8080.rs`:

- `DECODE_8080`: 256-entry table covering all standard 8080 opcodes.
- `DECODE_8080_ED`: ED-prefix subtable containing `CALLN` (call a native-mode subroutine from emulation mode) and `RETEM` (return to native mode from 8080 code).

[crates/marty_core/src/cpu_vx0/decode_8080.rs:110-116]()
[crates/marty_core/src/cpu_vx0/decode_8080.rs:119-127]()

Each entry in the table is an `InstTemplate` with:
- `mnemonic`: A `Mnemonic::I8080(Mnemonic8080::...)` variant.
- `operand1` / `operand2`: `OperandTemplate` values describing how to decode operands.

### Instruction Execution in 8080 Mode

8080 instructions are executed by `execute_8080_instruction()` in `execute_8080.rs`.

[crates/marty_core/src/cpu_vx0/execute_8080.rs:58-95]()

The function decodes instructions by their octal structure (the 8080 ISA is organized by the top 2 bits and bottom 3 bits of the opcode). For example:

```
param0 = opcode & 0x07      // low 3 bits
param1 = (opcode >> 3) & 0x07  // middle 3 bits
match opcode & 0xC0 { ... } // top 2 bits select quadrant
```

[crates/marty_core/src/cpu_vx0/execute_8080.rs:95-99]()

Operations use the x86 register identifiers with helper methods such as `self.hl_80()`, `self.bc_80()`, etc., which return the 16-bit value of the corresponding mapped register pairs.

**Title: 8080 Mode Instruction Dispatch**
```mermaid
flowchart TD
    A["step()\nstep.rs"] --> B{"emulation_mode?"}
    B -->|"true"| C["decode_8080()\ndecode_8080.rs"]
    B -->|"false"| D{"0x0F prefix?"}
    D -->|"yes"| E["decode_v20()\ndecode_v20.rs"]
    D -->|"no"| F["decode()\ndecode.rs"]
    C --> G["execute_8080_instruction()\nexecute_8080.rs"]
    E --> H["execute_extended_instruction()\nexecute_extended.rs"]
    F --> I["execute_instruction()\nexecute.rs"]
```

Sources: [crates/marty_core/src/cpu_vx0/step.rs](), [crates/marty_core/src/cpu_vx0/decode_8080.rs](), [crates/marty_core/src/cpu_vx0/execute_8080.rs](), [crates/marty_core/src/cpu_vx0/execute_extended.rs]()

---

## Differences from Intel808x

The following table summarizes the main structural differences between `NecVx0` and `Intel808x`:

| Aspect | Intel808x | NecVx0 |
|---|---|---|
| Struct name | `Intel808x` | `NecVx0` |
| Module path | `cpu_808x/` | `cpu_vx0/` |
| Mode flag | Not present | `CPU_FLAG_MODE` (bit 15) |
| `FLAGS_POP_MASK` | `0x0FD5` | `0x8FD5` (includes MD bit) |
| `RepType` variants | 5 | 7 (adds `Repnc`, `Repc`) |
| Decode table | Single static table | `DecodeTable` (switchable: native / 8080) |
| Extended instructions | None | `0F`-prefix set via `execute_extended.rs` |
| 8080 emulation | Not present | `emulation_mode.rs`, `decode_8080.rs`, `execute_8080.rs` |
| `CpuType` | `Intel8088` / `Intel8086` | `NecV20(CpuArch)` / `NecV30(CpuArch)` |
| Queue size (V20/8088) | 4 bytes | 4 bytes |
| Queue size (V30/8086) | 6 bytes | 6 bytes |
| Cycle accuracy | Yes | Not yet (copied from 808x baseline) |

Sources: [crates/marty_core/src/cpu_vx0/mod.rs:150-175](), [crates/marty_core/src/cpu_808x/mod.rs:148-171](), [crates/marty_core/src/cpu_common/mod.rs:413-423]()

---

## Adding the V20 to a Machine Configuration

From a user perspective, the V20 can be substituted into any 8088-based machine using the `cpu_v20` overlay in the machine configuration file. This is described in the Machine Configuration Files documentation ([2.3](#2.3)).

Internally, the `CpuType::NecV20` or `CpuType::NecV30` value is passed to `NecVx0::new()`, which sets the queue size and fetch width according to the CPU model — identical to how `Intel808x::new()` distinguishes between 8088 (byte-wide) and 8086 (word-wide) via `CpuSubType`.

Sources: [CHANGELOG.md:285-291](), [crates/marty_core/src/cpu_common/mod.rs:417-422]()

---

# Page: CPU Validation and Fuzzing

# CPU Validation and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/tasks.json](.vscode/tasks.json)
- [CHANGELOG.md](CHANGELOG.md)

</details>



## Purpose and Scope

This page documents the CPU testing infrastructure in MartyPC: the Arduino8088 hardware validator, the `remote_cpu` client protocol, the instruction fuzzer, test generation pipelines, test execution modes, result processing, and the cycle-trace comparison tools.

For details on the cycle log formats (CycleText, Sigrok, CSV) produced and consumed by these tools, see [Intel 808x Implementation](#3.1.1). For configuration keys under `[validator]` and `[tests]` in `martypc.toml`, see [Main Configuration Reference](#2.2). For the headless test-execution mode, see [Headless and Alternative Frontends](#4.6).

---

## Overview

MartyPC's CPU validation system exists to verify that the emulated 808x CPU matches the behavior of real silicon at the cycle level. The system has two primary modes of operation:

| Mode | Purpose |
|---|---|
| **Test generation** | Drive a real CPU via Arduino8088 hardware, capture cycle-accurate output, and serialize the results as JSON test vectors |
| **Test execution** | Load previously generated JSON test vectors, run each against the emulated CPU, and compare register state and bus cycles |

The test suite generated by this system was used to publish the first comprehensive test suite for the Intel 8088, available publicly as the `8088` suite under TomHarte/ProcessorTests. A V20 equivalent suite was subsequently generated at singleStepTests/v20.

---

## Feature Flags

Validation infrastructure is gated behind Cargo feature flags and is not compiled into standard builds.

| Feature Flag | Description |
|---|---|
| `cpu_validator` | Enables the in-process test execution and comparison engine |
| `arduino_validator` | Enables the serial client that communicates with the Arduino8088 hardware device |

Both flags are used together when generating new test vectors. The `cpu_validator` flag alone is sufficient for running existing test files against the emulated CPU.

Build configurations using these flags are defined in [.vscode/tasks.json:44-65]().

---

## Hardware Validator: Arduino8088

The Arduino8088 is an external hardware platform that sockets a real Intel 8088 (or NEC V20) processor and controls it via a microcontroller. MartyPC acts as the host driving the Arduino8088 over a serial/USB connection.

### Role in the Pipeline

The Arduino8088 serves as the ground truth source. Rather than inferring expected CPU behavior from a specification, the system captures what real hardware does—including undocumented flags, undefined behavior, and precise bus cycle timings.

**Arduino8088 system diagram:**

```mermaid
flowchart TD
    FuzzerEngine["FuzzerEngine\n(generates instruction bytes)"]
    RemoteCpuClient["remote_cpu client\n(serial/USB protocol)"]
    Arduino8088["Arduino8088\n(microcontroller + real 8088/V20 socket)"]
    RealCPU["Real Intel 8088 / NEC V20"]
    CycleCapture["Cycle capture\n(bus signals, register state)"]
    TestSerializer["TestSerializer\n(JSON output)"]

    FuzzerEngine --> RemoteCpuClient
    RemoteCpuClient -->|"sends opcodes + initial state"| Arduino8088
    Arduino8088 --> RealCPU
    RealCPU -->|"drives bus pins"| CycleCapture
    CycleCapture --> Arduino8088
    Arduino8088 -->|"returns result over serial"| RemoteCpuClient
    RemoteCpuClient --> TestSerializer
```

*Sources: [CHANGELOG.md:287-290](), [CHANGELOG.md:338-341](), [.vscode/tasks.json:44-51]()*

---

## remote_cpu Client Protocol

The `remote_cpu` client is the software component that manages the connection between MartyPC's test generation engine and the Arduino8088 device. The protocol exchanges:

1. **Initial CPU state** — registers (AX, BX, CX, DX, SP, BP, SI, DI, CS, DS, ES, SS, IP, flags) and a flat memory image for the test segment
2. **Instruction bytes** — the raw opcode bytes to execute
3. **Result CPU state** — register values after execution
4. **Bus cycle trace** — per-cycle bus signals (address, data, status lines) captured from the real CPU

The protocol allows the emulator to set up a deterministic initial state, execute exactly one instruction on the real hardware, and read back the full outcome including the bus activity that occurred.

---

## Instruction Fuzzer

The fuzzer generates instruction encodings that are fed to the hardware validator and to the emulated CPU. Its role is to produce wide coverage of the instruction space, including valid, partially valid, and edge-case encodings.

**Fuzzer responsibilities:**

- Enumerate opcode space, including all ModRM combinations
- Generate varied immediate values, displacements, and memory operands
- Optionally produce "prefetched" test variants where the prefetch queue is pre-filled to a known state before execution begins
- Vary the initial register and flag state to exercise condition-dependent behavior

Prefetched test variants were added in the 0.2.1 cycle, enabling more accurate BIU queue modeling in test vectors. [CHANGELOG.md:340-341]()

---

## Test Generation Pipeline

**Test generation data flow:**

```mermaid
flowchart LR
    Fuzzer["InstructionFuzzer\n(opcode + state generation)"]
    RemoteCpu["remote_cpu\n(Arduino8088 client)"]
    EmulatedCpu["EmulatedCpu\n(marty_core 8088/V20)"]
    HardwareCPU["Arduino8088\n(real silicon)"]
    Comparator["ResultComparator"]
    JSONWriter["JSON TestVector writer\ntests/v1/"]

    Fuzzer -->|"initial state + opcodes"| RemoteCpu
    Fuzzer -->|"initial state + opcodes"| EmulatedCpu
    RemoteCpu --> HardwareCPU
    HardwareCPU -->|"HwResult"| Comparator
    EmulatedCpu -->|"EmulatorResult"| Comparator
    Comparator -->|"on pass"| JSONWriter
```

*Sources: [CHANGELOG.md:476-478](), [CHANGELOG.md:338-341](), [CHANGELOG.md:287-290]()*

### Test Vector Format

Tests are serialized as JSON files in `tests/v1/`. Each test vector encodes:

- The instruction bytes
- The initial CPU state (all registers, flags, relevant memory)
- The expected final CPU state (registers and flags)
- The expected bus cycle trace (address, data, bus status per cycle)
- Metadata such as whether the prefetch queue was initialized

---

## Test Execution

Test execution runs saved test vectors against the emulated CPU without requiring the Arduino8088 hardware. This mode is available when building with the `cpu_validator` feature flag alone.

**Test execution flow:**

```mermaid
flowchart TD
    TestLoader["TestLoader\n(reads JSON from tests/v1/)"]
    StateSetup["CpuStateSetup\n(applies initial register + memory state)"]
    EmulatedCpu["808xCpu::execute()\n(marty_core)"]
    ResultCapture["ResultCapture\n(final registers + cycle log)"]
    Comparator["Comparator\n(expected vs actual)"]
    Reporter["TestReporter\n(pass/fail statistics, mismatch details)"]

    TestLoader --> StateSetup
    StateSetup --> EmulatedCpu
    EmulatedCpu --> ResultCapture
    ResultCapture --> Comparator
    TestLoader -->|"expected result"| Comparator
    Comparator --> Reporter
```

Test execution can be run via the headless frontend's `--test-mode` operation. For more detail on this mode, see [Headless and Alternative Frontends](#4.6).

---

## Result Processing

When a test case fails, the comparator identifies which fields diverged. Mismatches can occur in:

| Mismatch Category | Description |
|---|---|
| Register state | One or more registers hold the wrong value after execution |
| Flag state | One or more flags (CF, ZF, SF, OF, etc.) are incorrect |
| Bus cycle count | The instruction took more or fewer cycles than the reference |
| Bus cycle content | A specific cycle has wrong address, data, or status signals |

The level of comparison strictness is configurable; cycle-level comparison is the most demanding and requires precise BIU timing to pass.

---

## CycleText and Sigrok Trace Comparison

The emulator can emit cycle traces in multiple formats (described in [Intel 808x Implementation](#3.1.1)). These same formats are used in the comparison pipeline:

| Format | Use in Validation |
|---|---|
| **CycleText** | Human-readable diff between expected and actual bus cycles; used for debugging individual test failures |
| **Sigrok** | Binary format compatible with the PulseView logic analyzer; allows visual comparison of bus waveforms between real hardware and emulator |
| **CSV** | Tabular format for spreadsheet-based analysis of large test runs |

The Sigrok format was added specifically to support visual validation workflows where a logic analyzer capture from real hardware can be placed alongside the emulator's output for direct waveform comparison. [CHANGELOG.md:487-488]()

---

## Test Tooling: condense.py

The `tests/tools/condense.py` script post-processes generated test files in `tests/v1/`. It consolidates many small per-instruction test files into a smaller number of larger files, reducing filesystem overhead when distributing or loading the test suite.

It is invoked as a VS Code task:

```
python ${workspaceFolder}/tests/tools/condense.py ${workspaceFolder}/tests/v1
```

[.vscode/tasks.json:279-283]()

---

## End-to-End Flow Summary

**Full system overview:**

```mermaid
flowchart TD
    subgraph "Hardware Path"
        A8088["Arduino8088\n(real 8088 / V20)"]
        SerialPort["Serial / USB port"]
    end

    subgraph "MartyPC (cpu_validator + arduino_validator features)"
        Fuzzer["InstructionFuzzer"]
        RemoteCpuClient["remote_cpu client"]
        Serializer["JSON TestVector Serializer"]
        TestsDir["tests/v1/ (JSON files)"]
        CondensePy["tests/tools/condense.py"]
    end

    subgraph "MartyPC (cpu_validator feature)"
        TestLoader["TestLoader"]
        CpuUnderTest["808xCpu / NecVx0Cpu\n(emulated)"]
        Comparator["ResultComparator"]
        CycleTracer["CycleText / Sigrok / CSV"]
    end

    Fuzzer -->|"opcodes + init state"| RemoteCpuClient
    RemoteCpuClient -->|"protocol"| SerialPort
    SerialPort --> A8088
    A8088 -->|"hw result"| SerialPort
    SerialPort --> RemoteCpuClient
    RemoteCpuClient --> Serializer
    Serializer --> TestsDir
    TestsDir --> CondensePy
    TestsDir --> TestLoader
    TestLoader --> CpuUnderTest
    CpuUnderTest --> Comparator
    Comparator --> CycleTracer
```

*Sources: [CHANGELOG.md:476-478](), [CHANGELOG.md:286-291](), [CHANGELOG.md:338-341](), [.vscode/tasks.json:44-65](), [.vscode/tasks.json:279-283]()*

---

## Coverage: Supported CPUs

| CPU | Test Generation | Test Execution | Notes |
|---|---|---|---|
| Intel 8088 | ✓ | ✓ | First suite generated; published as TomHarte/ProcessorTests 8088 |
| Intel 8086 | Partial | Partial | 16-bit data bus variant of 8088 |
| NEC V20 | ✓ | ✓ | Suite published at singleStepTests/v20; [CHANGELOG.md:287-290]() |
| NEC V30 | — | — | Not separately targeted; shares V20 infrastructure |

---

# Page: System Bus and Machine

# System Bus and Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml](crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml)
- [crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs](crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs)
- [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs)
- [crates/marty_core/src/bus/dispatch.rs](crates/marty_core/src/bus/dispatch.rs)
- [crates/marty_core/src/bus/io.rs](crates/marty_core/src/bus/io.rs)
- [crates/marty_core/src/bus/memory.rs](crates/marty_core/src/bus/memory.rs)
- [crates/marty_core/src/bus/mod.rs](crates/marty_core/src/bus/mod.rs)
- [crates/marty_core/src/devices/mod.rs](crates/marty_core/src/devices/mod.rs)
- [crates/marty_core/src/machine.rs](crates/marty_core/src/machine.rs)
- [crates/marty_core/src/machine_config.rs](crates/marty_core/src/machine_config.rs)
- [crates/marty_core/src/machine_types.rs](crates/marty_core/src/machine_types.rs)
- [install/configs/machines/config_overlays.toml](install/configs/machines/config_overlays.toml)
- [install/martypc.toml](install/martypc.toml)

</details>



## Purpose and Scope

This page documents the central orchestration layer of the `marty_core` crate:

- **`BusInterface`** — owns all emulated device state, the 1 MB memory buffer, and all dispatch logic for memory-mapped and I/O-port accesses.
- **`Machine`** — the top-level emulated computer that owns the CPU (and transitively the bus), manages execution state, and coordinates ROM loading, checkpoints, and patches.
- **`MachineBuilder`** — the builder pattern for constructing a `Machine`.
- **`MachineDescriptor`** / **`MachineConfiguration`** — the two-struct hardware description system.
- **`MachineManager`** — frontend-layer service for loading and resolving TOML machine configuration files.

For the traits that devices must implement and device-specific timing, see [Device Emulation Overview](#3.3). For CPU internals and how the CPU accesses the bus, see [CPU Emulation](#3.1). For how `MachineBuilder` is invoked during emulator startup, see [Emulator Initialization](#4.1). For the TOML machine configuration schema, see [Machine Configuration Files](#2.3).

---

## BusInterface

`BusInterface` is defined in [crates/marty_core/src/bus/mod.rs:434-500](). It serves three simultaneous roles:

1. **Memory arbiter** — holds the raw 1 MB memory buffer and routes reads/writes to MMIO device handlers when appropriate.
2. **I/O arbiter** — holds a port-to-device map and routes I/O reads and writes.
3. **Device container** — directly owns every emulated peripheral as an `Option<T>` field.

This flat ownership model avoids `RefCell`/`Mutex` during the hot emulation path. Devices that need to call back into the bus during I/O writes use a `take()`/replace pattern described in [I/O Port Dispatch](#io-port-dispatch).

**BusInterface Field Groupings**

```mermaid
graph TD
  BUS["BusInterface\nbus/mod.rs"]

  MEM["Memory Storage\nmemory: Vec&lt;u8&gt;\nmemory_mask: Vec&lt;u8&gt;"]
  IOMAP["IO Dispatch\nio_map: FxHashMap\nport to IoDeviceType\nio_stats: FxHashMap"]
  MMIOMAP["MMIO Dispatch\nmmio_map_fast array\nmmio_map: Vec\nmemory_expansions: Vec"]
  TIMING["Timing\ntiming_table\ncpu_factor: ClockFactor"]

  COREDEV["Core Devices\nppi, pit\ndma1, dma2\npic1, pic2\na0"]
  STORAGE["Storage\nfdc, hdc\nxtide, jride"]
  VIDEO["Video\nvideocards: FxHashMap\nVideoCardId to VideoCardDispatch"]
  SOUND["Sound\nadlib, sound_source\nsn76489"]
  INPUT["Input\nkeyboard, mouse\ngame_port"]
  EMS["Memory Expansion\nems, fantasy_ems\nmemory_expansions"]
  SERIAL["IO Controllers\nserial, parallel\ncart_slot"]

  BUS --> MEM
  BUS --> IOMAP
  BUS --> MMIOMAP
  BUS --> TIMING
  BUS --> COREDEV
  BUS --> STORAGE
  BUS --> VIDEO
  BUS --> SOUND
  BUS --> INPUT
  BUS --> EMS
  BUS --> SERIAL
```

Sources: [crates/marty_core/src/bus/mod.rs:434-500]()

---

### Memory Model and Address Space

The bus allocates two parallel byte arrays of size `ADDRESS_SPACE = 0x10_0000` (1 MB):

| Field | Role |
|---|---|
| `memory: Vec<u8>` | Raw storage for the entire 20-bit address space |
| `memory_mask: Vec<u8>` | Per-byte flag bits controlling access mode and dispatch |

ROM images are written into `memory` via `copy_from()` in [crates/marty_core/src/bus/memory.rs:47-82](), which also marks every byte of the loaded range with `MEM_ROM_BIT` in `memory_mask`. Conventional RAM occupies `0..conventional_size` and is zeroed on reset. Addresses that are neither conventional RAM, ROM, nor MMIO return `open_bus_byte` (typically `0xFF`).

### Memory Mask Flags

Every byte in `memory_mask` is a bitfield. The flags are defined in [crates/marty_core/src/bus/mod.rs:119-126]():

| Constant | Bit | Meaning |
|---|---|---|
| `MEM_ROM_BIT` | `0b1000_0000` | Read-only; CPU writes are discarded |
| `MEM_RET_BIT` | `0b0100_0000` | Debugger: marks a CALL/INT return address |
| `MEM_BPE_BIT` | `0b0010_0000` | Debugger: execute breakpoint |
| `MEM_BPA_BIT` | `0b0001_0000` | Debugger: access breakpoint |
| `MEM_CP_BIT`  | `0b0000_1000` | Checkpoint or patch trigger at this address |
| `MEM_MMIO_BIT`| `0b0000_0100` | Address is handled by an MMIO device |
| `MEM_SW_BIT`  | `0b0000_0010` | Address is within a stopwatch range |

`MEM_MMIO_BIT` is the most performance-critical flag: every memory read checks it first, and if clear, returns `memory[address]` directly with no further dispatch.

---

### MMIO Registration and Dispatch

MMIO dispatch uses a two-level structure:

- **`mmio_map_fast: [MmioDeviceType; MMIO_MAP_LEN]`** — a flat 128-element array, one entry per 8 KB page (`MMIO_MAP_SIZE = 0x2000`, `MMIO_MAP_SHIFT = 13`). Indexed by `address >> 13`. This is the hot-path lookup.
- **`mmio_map: Vec<(MemRangeDescriptor, MmioDeviceType)>`** — a list of all registered ranges, retained for inspection.

`register_map()` in [crates/marty_core/src/bus/mod.rs:709-738]() sets `MEM_MMIO_BIT` in `memory_mask` for every byte in the range and populates `mmio_map_fast` for each 8 KB segment. MMIO ranges must be aligned to 8 KB.

The `add_mmio_device!` macro in [crates/marty_core/src/bus/mod.rs:511-519]() calls `device.get_mapping()` and passes each returned `MemRangeDescriptor` to `register_map()`.

**MMIO Read Dispatch (BusInterface::read_u8)**

```mermaid
flowchart TD
  A["BusInterface::read_u8(address, cycles)"]
  B{"MEM_MMIO_BIT\nset in memory_mask?"}
  C["return memory[address]\n(fast path)"]
  D["system_ticks = cpu_cycles_to_system_ticks(cycles)"]
  E["mmio_map_fast[address >> MMIO_MAP_SHIFT]"]
  F{"MmioDeviceType"}
  G["VideoCardDispatch::mmio_read_u8()"]
  H["LotechEmsCard or\nFantasyEmsCard::mmio_read_u8()"]
  I["CartridgeSlot::mmio_read_u8()"]
  J["JrIdeController::mmio_read_u8()"]
  K["memory_expansions[id].mmio_read_u8()"]
  L["Err(MemError::MmioError)"]

  A --> B
  B -->|"no"| C
  B -->|"yes"| D
  D --> E
  E --> F
  F -->|"Video(vid)"| G
  F -->|"Ems"| H
  F -->|"Cart"| I
  F -->|"JrIde"| J
  F -->|"MemoryExpansion(id)"| K
  F -->|"other"| L
```

Sources: [crates/marty_core/src/bus/memory.rs:234-288](), [crates/marty_core/src/bus/mod.rs:709-738](), [crates/marty_core/src/bus/dispatch.rs:99-137]()

---

### I/O Port Dispatch

Port routing uses `io_map: FxHashMap<u16, IoDeviceType>`. Devices register their ports via the `add_io_device!` macro in [crates/marty_core/src/bus/mod.rs:502-509](), which calls `device.port_list()` and inserts each returned `(String, u16)` pair. The `IoDeviceType` enum in [crates/marty_core/src/bus/mod.rs:297-315]() enumerates all addressable device types.

`io_read_u8()` and `io_write_u8()` are implemented in [crates/marty_core/src/bus/io.rs](). Reads look up the port, call the device's `read_u8()`, update `io_stats`, and return the result. Unregistered ports return `NO_IO_BYTE = 0xFF`.

**I/O Write: take/write/replace Pattern**

Some devices (PPI, PIT, DMA, PIC) call back into `BusInterface` during their write handler. Since `io_write_u8` holds `&mut self`, a second mutable borrow would be illegal. These devices are temporarily removed with `.take()`, called with `Some(self)` as the bus argument, then placed back.

```mermaid
sequenceDiagram
  participant CPU
  participant BUS as "BusInterface (io_write_u8)"
  participant PIT as "Pit"

  CPU->>BUS: io_write_u8(port, data, cycles)
  BUS->>BUS: lookup io_map[port] -> IoDeviceType::Pit
  BUS->>BUS: pit = self.pit.take()
  BUS->>PIT: pit.write_u8(port, data, Some(self), delta)
  PIT-->>BUS: may invoke bus methods
  BUS->>BUS: self.pit = Some(pit)
```

Devices that do not call back into the bus (e.g., `SerialPortController`, `GamePort`) are called via a direct mutable borrow without the take/replace. All I/O operations incur a default of 1 wait state; device-specific overrides are applied via `io_write_wait()` (currently only the SN76489 uses a custom write wait).

Sources: [crates/marty_core/src/bus/io.rs:46-166](), [crates/marty_core/src/bus/io.rs:207-400]()

---

### Timing Model

The bus pre-computes a `timing_table: Box<[TimingTableEntry; TIMING_TABLE_LEN]>` mapping CPU cycle counts (0–2047) to `(sys_ticks: u32, us: f64)` pairs. This avoids repeated floating-point division in the hot path. The table is rebuilt by `update_timing_table()` when the clock factor changes.

Timing is expressed in two units used by different devices:

| Type | Used By |
|---|---|
| `DeviceRunTimeUnit::SystemTicks(u32)` | PIT, CGA (cycle-accurate clocking) |
| `DeviceRunTimeUnit::Microseconds(f64)` | General purpose device timing |

`ClockFactor` governs the CPU-to-system-clock relationship:

| Variant | Formula | Typical Use |
|---|---|---|
| `ClockFactor::Divisor(n)` | `sys_ticks = cpu_cycles * n` | IBM PC/XT: `Divisor(3)` → 4.77 MHz from 14.318 MHz crystal |
| `ClockFactor::Multiplier(n)` | `sys_ticks = cpu_cycles / n` | Higher-speed machines |

`DeviceRunContext` in [crates/marty_core/src/bus/mod.rs:149-197]() bundles a pre-computed `delta_ticks` and `delta_us` and is passed to device `run()` calls to advance device state by exactly the elapsed CPU time.

Sources: [crates/marty_core/src/bus/mod.rs:129-197](), [crates/marty_core/src/machine_config.rs:63-64]()

---

## Device Installation

`BusInterface::install_devices()` in [crates/marty_core/src/bus/mod.rs:894-]() is called once during `Machine::new()`. It takes a `&MachineDescriptor` (fixed hardware) and a `&MachineConfiguration` (optional peripherals) and instantiates every required peripheral in hardware-dependency order: conventional memory expansion first, then A0 register, PPI, PIT, DMA, PIC, serial, parallel, FDC, HDC, video cards, sound, keyboard, mouse, game port, and EMS.

**Device Registration Flow**

```mermaid
flowchart LR
  IODEV["IoDevice impl\ne.g. Pit, Ppi, FloppyController"]
  IOMAC["add_io_device! macro\ndevice.port_list()"]
  IOMAP["io_map: FxHashMap\nport to IoDeviceType"]
  IODESC["io_desc_map\nport to description String"]

  MMIODEV["MemoryMappedDevice impl\ne.g. CGACard, EGACard, FantasyEmsCard"]
  MMIOMAC["add_mmio_device! macro\ndevice.get_mapping()"]
  MMIOREG["register_map()\nMmioDeviceType, MemRangeDescriptor"]
  MMIOFAST["mmio_map_fast\nindex by addr >> 13"]
  MMIOBIT["memory_mask byte\nMEM_MMIO_BIT set"]

  IODEV --> IOMAC --> IOMAP
  IOMAC --> IODESC
  MMIODEV --> MMIOMAC --> MMIOREG
  MMIOREG --> MMIOFAST
  MMIOREG --> MMIOBIT
```

Sources: [crates/marty_core/src/bus/mod.rs:502-519](), [crates/marty_core/src/bus/mod.rs:894-960]()

---

## ROM Loading, Checkpoints, and Patching

### ROM Loading

`MachineRomManifest` in [crates/marty_core/src/machine.rs:300-306]() carries ROM image data, checkpoints, and patches into the machine constructor. Each `MachineRomEntry` ([crates/marty_core/src/machine.rs:276-282]()) records the target address, the byte data, a name, and an MD5 hash.

`BusInterface::copy_from()` in [crates/marty_core/src/bus/memory.rs:47-82]() writes each ROM's bytes into `memory` and sets `MEM_ROM_BIT` in `memory_mask` for every byte, making those addresses read-only.

### Checkpoint System

Checkpoints watch for CPU instruction fetches at specific ROM addresses. They are used for debug notifications at known BIOS milestones and as triggers for ROM patches.

A `MachineCheckpoint` in [crates/marty_core/src/machine.rs:285-289]() has:

| Field | Type | Role |
|---|---|---|
| `addr` | `u32` | Watched address |
| `lvl` | `u32` | Notification level (controls GUI toasts) |
| `desc` | `String` | Human-readable label |

`install_checkpoints()` in [crates/marty_core/src/bus/mod.rs:651-655]() sets `MEM_CP_BIT` in `memory_mask` for each address. When the CPU fetches from a flagged address, `Machine` queries `checkpoint_map: HashMap<u32, usize>` (pre-built from the manifest at construction) to look up the checkpoint index and enqueues a `MachineEvent::CheckpointHit(idx, lvl)`.

### ROM Patching

A `MachinePatch` in [crates/marty_core/src/machine.rs:292-298]() writes replacement bytes to a target address when a trigger address is executed:

| Field | Role |
|---|---|
| `trigger: u32` | Fetch-address that fires the patch (has `MEM_CP_BIT` set) |
| `addr: u32` | Destination for replacement bytes |
| `bytes: Vec<u8>` | Replacement bytes |
| `installed: bool` | Guards against double-installation |

`install_patch_checkpoints()` in [crates/marty_core/src/bus/mod.rs:657-662]() arms triggers. When a checkpoint hit matches a patch trigger address, `install_patch()` in [crates/marty_core/src/bus/mod.rs:670-689]() writes the bytes directly into `memory`, bypassing ROM write protection. A common use is shortening or skipping slow POST memory tests to reduce emulated boot time.

`clear_checkpoints()` in [crates/marty_core/src/bus/mod.rs:664-668]() strips all `MEM_CP_BIT` flags from `memory_mask` during a full machine reset, after which checkpoints are reinstalled from the manifest.

Sources: [crates/marty_core/src/machine.rs:276-357](), [crates/marty_core/src/bus/mod.rs:651-689]()

---

## Machine

### Machine Struct

`Machine` in [crates/marty_core/src/machine.rs:481-515]() is the top-level object for a powered-on emulated computer. Notable fields:

| Field | Type | Role |
|---|---|---|
| `cpu` | `CpuDispatch` | CPU implementation; owns `BusInterface` |
| `machine_desc` | `MachineDescriptor` | Fixed hardware description |
| `machine_config` | `MachineConfiguration` | Optional component config |
| `rom_manifest` | `MachineRomManifest` | ROMs, checkpoints, patches |
| `checkpoint_map` | `HashMap<u32, usize>` | Address → checkpoint index |
| `patch_map` | `HashMap<u32, usize>` | Trigger address → patch index |
| `state` | `MachineState` | Power state (On/Off/Rebooting/…) |
| `events` | `Vec<MachineEvent>` | Events pending for the frontend |
| `cpu_factor` | `ClockFactor` | Active CPU clock divisor/multiplier |
| `turbo_button` | `bool` | Whether turbo clock factor is active |
| `disassembly_listing` | `BTreeMap<CpuAddress, DisassemblyListingEntry>` | Optional instruction recording |

The bus is accessed exclusively through `cpu.bus_mut()`. `Machine` has no independent bus reference.

**Machine Ownership Hierarchy**

```mermaid
graph TD
  FE["Frontend binary\ne.g. martypc_desktop_wgpu"]
  MACH["Machine\nmachine.rs"]
  CPU["CpuDispatch\ncpu_common/builder.rs"]
  BUS["BusInterface\nbus/mod.rs"]
  DEVS["Peripheral devices\nppi, pit, fdc, videocards, ..."]
  MEM["memory: Vec&lt;u8&gt;\nmemory_mask: Vec&lt;u8&gt;"]
  MANIFEST["MachineRomManifest\nroms, checkpoints, patches"]

  FE -->|"owns"| MACH
  MACH -->|"owns"| CPU
  MACH -->|"owns"| MANIFEST
  CPU -->|"bus_mut()"| BUS
  BUS -->|"owns as Option fields"| DEVS
  BUS -->|"owns"| MEM
```

Sources: [crates/marty_core/src/machine.rs:481-515]()

---

### MachineBuilder

`MachineBuilder<'a>` in [crates/marty_core/src/machine.rs:360-478]() assembles all inputs before calling `Machine::new()`. All methods return `Self` for chaining.

| Builder Method | Sets | Required |
|---|---|---|
| `with_core_config(config)` | `core_config` | Yes |
| `with_machine_config(config)` | `machine_config`, `descriptor`, `mtype` | Yes |
| `with_roms(manifest)` | `rom_manifest` | Yes |
| `with_trace_mode(mode)` | `trace_mode` | No |
| `with_trace_log(path)` | `trace_logger` | No |
| `with_sound_config(config)` | `sound_config` | No (feature `sound`) |
| `with_sound_override(bool)` | `sound_override` | No |
| `with_keyboard_layout(layout)` | `keyboard_layout` | No |
| `with_listing_file(path)` | `listing_file` | No |

`build()` in [crates/marty_core/src/machine.rs:446-477]() validates required fields, resolves the effective CPU type (applying any `upgrade_type` from `CpuConfig`, e.g., upgrading `Intel8088` to `NecV20`), builds the CPU via `CpuBuilder`, configures the bus, installs devices, and finally constructs `Machine`.

**MachineBuilder Construction Sequence**

```mermaid
sequenceDiagram
  participant FE as "EmulatorBuilder (frontend)"
  participant MB as "MachineBuilder"
  participant CB as "CpuBuilder"
  participant CPU as "CpuDispatch"
  participant BUS as "BusInterface"
  participant MACH as "Machine::new()"

  FE->>MB: MachineBuilder::new()
  FE->>MB: with_core_config()
  FE->>MB: with_machine_config()
  FE->>MB: with_roms(rom_manifest)
  FE->>MB: build()
  MB->>MB: resolve cpu_type from descriptor + config.cpu.upgrade_type
  MB->>CB: CpuBuilder::new().with_cpu_type().with_trace_mode().build()
  CB-->>CPU: CpuDispatch
  MB->>BUS: cpu.bus_mut().set_options(title_hacks)
  MB->>BUS: cpu.bus_mut().install_devices(machine_desc, machine_config)
  MB-->>MACH: Machine::new(cpu, config, desc, rom_manifest, ...)
  MACH->>BUS: load ROM bytes via copy_from()
  MACH->>BUS: install_checkpoints()
  MACH->>BUS: install_patch_checkpoints()
  MACH-->>FE: Ok(Machine)
```

Sources: [crates/marty_core/src/machine.rs:360-644]()

---

### Execution State and Control

`Machine` exposes two orthogonal state concepts:

**`MachineState`** in [crates/marty_core/src/machine.rs:114-126]() — high-level power state:

| State | Meaning |
|---|---|
| `On` | Machine is powered on and may be running or paused |
| `Paused` | Machine power is on but execution is held |
| `Resuming` | Transitioning from paused back to running |
| `Rebooting` | Machine is mid-reboot sequence |
| `Off` | Machine is powered off |

**`ExecutionState`** in [crates/marty_core/src/machine.rs:134-140]() — CPU execution granularity:

| State | Meaning |
|---|---|
| `Running` | CPU is executing continuously |
| `Paused` | CPU is halted; awaiting command |
| `BreakpointHit` | CPU stopped at a registered breakpoint |
| `StepOverHit` | Step-over operation has completed |
| `Halted` | CPU entered an unrecoverable HLT condition |

`ExecutionControl` in [crates/marty_core/src/machine.rs:183-263]() manages transitions via `set_op()`. Transitions are guarded: `Pause` only takes effect from `Running`; `Step` and `StepOver` only from `Paused` or `BreakpointHit`; `Reset` is always permitted.

**`MachineEvent`** in [crates/marty_core/src/machine.rs:106-111]() — events enqueued by the machine and consumed by the frontend each frame:

| Variant | Meaning |
|---|---|
| `CheckpointHit(idx, lvl)` | A ROM checkpoint or patch trigger was fetched |
| `Halted` | CPU entered an unrecoverable halt |
| `Reset` | Machine was reset |
| `Service(ServiceEvent)` | Internal emulator service interrupt event |

Sources: [crates/marty_core/src/machine.rs:106-263]()

---

## Machine Configuration

Hardware is described by two complementary structs: `MachineDescriptor` for fixed/motherboard properties and `MachineConfiguration` for optional expansion components.

### MachineDescriptor

`MachineDescriptor` in [crates/marty_core/src/machine_config.rs:369-393]() is a compile-time description of a machine's fixed silicon. All known descriptors are stored in the `MACHINE_DESCS` static `HashMap<MachineType, MachineDescriptor>` in [crates/marty_core/src/machine_config.rs:450-603]() and retrieved via `get_machine_descriptor(machine_type)`.

Key fields:

| Field | Type | IBM 5160 Default |
|---|---|---|
| `system_crystal` | `f64` (MHz) | `157.5 / 11.0` ≈ 14.318 |
| `cpu_type` | `CpuType` | `Intel8088` |
| `cpu_factor` | `ClockFactor` | `Divisor(3)` |
| `cpu_turbo_factor` | `ClockFactor` | `Divisor(1)` |
| `bus_type` | `BusType` | `Isa8` |
| `have_ppi` | `bool` | `true` |
| `a0` | `Option<A0Type>` | `Some(PCXT)` |
| `pit_type` | `PitType` | `Model8253` |
| `pic_type` | `PicType` | `Single` |
| `dma_type` | `Option<DmaType>` | `Some(Single)` |
| `onboard_sound` | `Option<(SoundChipType, u16, ClockFactor)>` | `None` (PCjr/Tandy only) |
| `pcjr_cart_slot` | `bool` | `false` |

`is_compatible_configuration()` in [crates/marty_core/src/machine_config.rs:426-444]() validates that any requested CPU upgrade is listed in the `COMPATIBLE_CPUS` map before `Machine::new()` proceeds.

### MachineConfiguration

`MachineConfiguration` in [crates/marty_core/src/machine_config.rs:286-305]() represents user-selectable peripherals populated from TOML files:

| Field | Type | Description |
|---|---|---|
| `machine_type` | `MachineType` | Must match a `MachineDescriptor` key |
| `memory` | `MemoryConfig` | Conventional memory size and wait states |
| `cpu` | `Option<CpuConfig>` | Optional CPU upgrade type |
| `video` | `Vec<VideoCardConfig>` | One or more video adapters |
| `sound` | `Vec<SoundDeviceConfig>` | Sound devices (AdLib, SoundSource) |
| `fdc` | `Option<FloppyControllerConfig>` | FDC type and attached drives |
| `hdc` | `Option<HardDriveControllerConfig>` | HDC type and attached drives |
| `serial` | `Vec<SerialControllerConfig>` | Serial port controllers |
| `parallel` | `Vec<ParallelControllerConfig>` | Parallel port controllers |
| `ems` | `Option<EmsMemoryConfig>` | EMS card type, window, IO base |
| `keyboard` | `Option<KeyboardConfig>` | Keyboard type and layout |
| `game_port` | `Option<GamePortConfig>` | Game port IO base |
| `conventional_expansion` | `Vec<ConventionalExpansionConfig>` | Extra RAM cards |

`normalize_conventional_memory()` in [crates/marty_core/src/machine_config.rs:610-672]() rounds the configured conventional memory size up to the nearest valid DIP switch value for 5150 machines.

Sources: [crates/marty_core/src/machine_config.rs:286-672](), [crates/marty_core/src/machine_types.rs:40-53]()

---

## MachineManager

`MachineManager` in [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:131-155]() is a frontend-layer service (in `marty_frontend_common`) that parses machine TOML files and resolves named configurations with overlays applied. It is initialized during emulator startup.

### Configuration File Structure

Each TOML file may contain both `[[machine]]` and `[[overlay]]` tables. The top-level parsed type is `MachineConfigFile` in [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:66-69](). After loading, names are checked for duplicates, and entries are stored in two sorted maps:

- `configs: BTreeMap<String, MachineConfigFileEntry>`
- `overlays: BTreeMap<String, MachineConfigFileOverlayEntry>`

`MachineConfigFileEntry` contains all hardware configuration fields plus a required `rom_set` name and an optional base `overlays` list. `MachineConfigFileOverlayEntry` has the same hardware fields but no `machine_type` or `rom_set`.

### Overlay Application

`get_config_with_overlays()` in [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:260-288]() resolves a configuration in three steps:

1. Clone the named base `MachineConfigFileEntry` from `configs`.
2. Concatenate the base config's `overlays` list with any `additional_overlays` from the caller (`config_overlays` in `martypc.toml`).
3. Apply each overlay in sequence via `apply_overlay()`.

`apply_overlay()` merges non-`None` fields from the overlay into the base config. For `Vec` fields (`video`, `sound`, `serial`, `parallel`, `conventional_expansion`), overlay entries are appended rather than replaced, so multiple overlays can each add a device.

**MachineManager Configuration Resolution**

```mermaid
flowchart TD
  TOML["TOML files\nconfigs/machines/*.toml"]
  RM["ResourceManager\nenumerate_items(machine)"]
  MM["MachineManager\nload_configs()"]
  CONFIGS["configs: BTreeMap\nname to MachineConfigFileEntry"]
  OVERLAYS["overlays: BTreeMap\nname to MachineConfigFileOverlayEntry"]
  CN["config_name\nmartypc.toml"]
  ADDOVL["config_overlays\nmartypc.toml"]
  GCO["get_config_with_overlays()"]
  APPO["apply_overlay() per overlay"]
  MC["MachineConfiguration\n(merged result)"]
  MB["MachineBuilder\nwith_machine_config()"]

  TOML --> RM --> MM
  MM --> CONFIGS
  MM --> OVERLAYS
  CN --> GCO
  ADDOVL --> GCO
  CONFIGS --> GCO
  OVERLAYS --> GCO
  GCO --> APPO --> MC --> MB
```

Sources: [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs:131-450](), [install/configs/machines/config_overlays.toml]()

---

# Page: Device Emulation Overview

# Device Emulation Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml](crates/binaries/martypc_eframe/assets/configs/machines/config_overlays.toml)
- [crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs](crates/lib/frontend/marty_egui/src/windows/fantasy_ems_stats_viewer.rs)
- [crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/machine_manager/mod.rs)
- [crates/marty_core/src/bus/dispatch.rs](crates/marty_core/src/bus/dispatch.rs)
- [crates/marty_core/src/bus/io.rs](crates/marty_core/src/bus/io.rs)
- [crates/marty_core/src/bus/memory.rs](crates/marty_core/src/bus/memory.rs)
- [crates/marty_core/src/bus/mod.rs](crates/marty_core/src/bus/mod.rs)
- [crates/marty_core/src/devices/mod.rs](crates/marty_core/src/devices/mod.rs)
- [crates/marty_core/src/machine.rs](crates/marty_core/src/machine.rs)
- [crates/marty_core/src/machine_config.rs](crates/marty_core/src/machine_config.rs)
- [crates/marty_core/src/machine_types.rs](crates/marty_core/src/machine_types.rs)
- [doc/img/8088mph_gallery_01.png](doc/img/8088mph_gallery_01.png)
- [doc/img/area5150_gallery_01.png](doc/img/area5150_gallery_01.png)
- [doc/img/martypc_debugger_01.png](doc/img/martypc_debugger_01.png)
- [doc/img/martypc_logo.png](doc/img/martypc_logo.png)
- [doc/img/martypc_multimon_01.png](doc/img/martypc_multimon_01.png)
- [doc/img/martypc_shader_01.png](doc/img/martypc_shader_01.png)
- [doc/img/windowed_shaders_01.png](doc/img/windowed_shaders_01.png)
- [install/configs/machines/config_overlays.toml](install/configs/machines/config_overlays.toml)

</details>



This page describes the architecture by which peripheral devices are integrated into the emulated system: how devices advertise I/O ports and memory-mapped regions, how the bus dispatches reads and writes to them, and how devices receive timing information for cycle-accurate operation.

For details on the `BusInterface` and `Machine` structs that coordinate device execution, see [System Bus and Machine](#3.2). For documentation on specific device families, see [Storage Devices](#3.3.1), [Memory Expansion Devices](#3.3.2), and [Video, Sound, and Input Devices](#3.3.3).

---

## Device Traits

All devices in MartyPC interact with the bus through one or both of two traits, defined in [crates/marty_core/src/bus/mod.rs:244-395]().

### `IoDevice`

Implemented by any device that occupies I/O port addresses. The key methods are:

| Method | Purpose |
|---|---|
| `read_u8(port, delta)` | Read a byte from the given port. Default returns `0xFF`. |
| `write_u8(port, data, bus, delta, analyzer)` | Write a byte to the given port. Receives optional `&mut BusInterface` for devices that need to trigger bus-level side effects on write. |
| `read_wait(port, delta)` | Returns additional wait states to insert on a read. Default `0`. |
| `write_wait(port, delta)` | Returns additional wait states to insert on a write. Default `0`. |
| `port_list()` | Returns a `Vec<(String, u16)>` of `(description, port_number)` tuples. Used during registration. |

`port_list()` is the mechanism by which a device declares ownership of its I/O addresses.

### `MemoryMappedDevice`

Implemented by any device that occupies a range of the CPU's memory address space. The key methods are:

| Method | Purpose |
|---|---|
| `mmio_read_u8(address, cycles, cpumem)` | Read a byte from the mapped address. Returns `(u8, wait_cycles)`. |
| `mmio_write_u8(address, data, cycles, cpumem)` | Write a byte to the mapped address. Returns wait cycles. |
| `mmio_peek_u8(address, cpumem)` | Non-destructive read (for debugger use). No side effects. |
| `get_read_wait(address, cycles)` | Returns read wait states without performing a read. |
| `get_write_wait(address, cycles)` | Returns write wait states without performing a write. |
| `get_mapping()` | Returns `Vec<MemRangeDescriptor>` describing the device's memory ranges. Used during registration. |

The `cpumem` parameter is an optional slice of the CPU's flat memory array. Some devices (like the EGA) need to read back conventional memory during MMIO operations.

Sources: [crates/marty_core/src/bus/mod.rs:244-395]()

---

## Timing Model

**`DeviceRunTimeUnit`** ([crates/marty_core/src/bus/mod.rs:213-216]()) is a two-variant enum passed to `IoDevice` read and write methods to convey how much time has elapsed since the device's last update:

```
DeviceRunTimeUnit::SystemTicks(u32)   // in system oscillator ticks
DeviceRunTimeUnit::Microseconds(f64)  // in wall-clock microseconds
```

The most timing-sensitive devices (the PIT, video cards) use `SystemTicks`. Most other devices receive `DeviceRunTimeUnit::Microseconds(0.0)` (the constant `NULL_DELTA_US`) since they do not need to track elapsed time precisely.

**`ClockFactor`** ([crates/marty_core/src/bus/mod.rs:144-147]()) specifies the relationship between the CPU clock and the system oscillator:

| Variant | Meaning |
|---|---|
| `ClockFactor::Divisor(n)` | CPU clock = system crystal / n |
| `ClockFactor::Multiplier(n)` | CPU clock = system crystal × n |

For the IBM PC/XT the factor is `Divisor(3)` — the 14.318 MHz system crystal divided by three produces the ~4.77 MHz CPU clock.

**`DeviceRunContext`** ([crates/marty_core/src/bus/mod.rs:150-197]()) is a richer timing container used when `BusInterface::run()` advances devices by a batch of CPU cycles. It holds the pre-computed `delta_ticks` and `delta_us` for that run interval, along with an event queue for device-generated events.

Sources: [crates/marty_core/src/bus/mod.rs:135-197]()

---

## The Device Registry on `BusInterface`

`BusInterface` owns all device instances directly as `Option`-wrapped fields. It also maintains two lookup structures:

| Field | Type | Purpose |
|---|---|---|
| `io_map` | `FxHashMap<u16, IoDeviceType>` | Maps each I/O port number to the device type that handles it |
| `io_desc_map` | `FxHashMap<u16, String>` | Maps each port number to a human-readable description |
| `mmio_map_fast` | `[MmioDeviceType; MMIO_MAP_LEN]` | Fast lookup: `address >> 13` → MMIO device type |
| `mmio_map` | `Vec<(MemRangeDescriptor, MmioDeviceType)>` | Full MMIO range registration list |
| `memory_mask` | `Vec<u8>` | Per-byte flag array; `MEM_MMIO_BIT` marks MMIO addresses |

The fast MMIO table (`mmio_map_fast`) has a granularity of `MMIO_MAP_SIZE = 0x2000` (8 KB), so registered MMIO ranges must be aligned to and sized in multiples of 8 KB.

Sources: [crates/marty_core/src/bus/mod.rs:434-500](), [crates/marty_core/src/bus/mod.rs:109-134]()

---

## Device Type Identifiers

**`IoDeviceType`** is the tag stored in `io_map` for each registered port:

[crates/marty_core/src/bus/mod.rs:297-315]()

```
IoDeviceType::A0Register
IoDeviceType::Ppi
IoDeviceType::Pit
IoDeviceType::DmaPrimary / DmaSecondary
IoDeviceType::PicPrimary / PicSecondary
IoDeviceType::Serial
IoDeviceType::Parallel
IoDeviceType::FloppyController
IoDeviceType::HardDiskController
IoDeviceType::Mouse
IoDeviceType::Ems
IoDeviceType::GamePort
IoDeviceType::Video(VideoCardId)
IoDeviceType::Sound
IoDeviceType::Sn76489
```

**`MmioDeviceType`** is the tag stored in `mmio_map_fast` for each 8 KB region:

[crates/marty_core/src/bus/mod.rs:411-424]()

```
MmioDeviceType::None
MmioDeviceType::Memory
MmioDeviceType::Video(VideoCardId)
MmioDeviceType::Rom
MmioDeviceType::Ems
MmioDeviceType::MemoryExpansion(usize)
MmioDeviceType::Cart
MmioDeviceType::JrIde
```

**`DeviceId`** is a separate, smaller enum used within `DeviceRunContext` to indicate which device a break-on-tick event targets.

---

## Device Registration

**Diagram: Registration Flow**

```mermaid
flowchart TD
    install["install_devices()"]
    create["Create device struct"]
    addio["add_io_device! macro"]
    addmmio["add_mmio_device! macro"]
    portlist["device.port_list()"]
    getmapping["device.get_mapping()"]
    iomap["io_map: FxHashMap port->IoDeviceType"]
    iodescmap["io_desc_map: FxHashMap port->String"]
    registermap["BusInterface::register_map()"]
    memorymask["memory_mask MEM_MMIO_BIT set"]
    fastmap["mmio_map_fast array updated"]
    mmiomap["mmio_map Vec appended"]

    install --> create
    create --> addio
    create --> addmmio
    addio --> portlist
    portlist --> iomap
    portlist --> iodescmap
    addmmio --> getmapping
    getmapping --> registermap
    registermap --> memorymask
    registermap --> fastmap
    registermap --> mmiomap
```

Sources: [crates/marty_core/src/bus/mod.rs:502-519](), [crates/marty_core/src/bus/mod.rs:703-737]()

### `add_io_device!` Macro

[crates/marty_core/src/bus/mod.rs:502-509]()

Calls `port_list()` on the device and inserts each `(port, IoDeviceType)` pair into `io_map`, and each `(port, description)` pair into `io_desc_map`. Example usage from `install_devices`:

```rust
add_io_device!(self, pit, IoDeviceType::Pit);
```

### `add_mmio_device!` Macro

[crates/marty_core/src/bus/mod.rs:511-519]()

Calls `get_mapping()` on the device and calls `register_map()` once per `MemRangeDescriptor` returned.

### `register_map()`

[crates/marty_core/src/bus/mod.rs:703-737]()

1. Updates `mmio_data.first_map` / `last_map` bounds.
2. Sets `MEM_MMIO_BIT` in `memory_mask` for every byte in the range.
3. Asserts that `mem_descriptor.size` is a multiple of `MMIO_MAP_SIZE`.
4. Writes the `MmioDeviceType` tag into `mmio_map_fast` for each 8 KB segment.
5. Appends `(MemRangeDescriptor, MmioDeviceType)` to `mmio_map`.

---

## I/O Dispatch

**Diagram: I/O Read Dispatch**

```mermaid
flowchart TD
    cpu["CPU: IN instruction"]
    ioread["BusInterface::io_read_u8(port, cycles)"]
    iomap_lookup["io_map.get(port)"]
    match_type["match IoDeviceType"]
    pit["Pit::read_u8 SystemTicks delta"]
    ppi["Ppi::read_u8 null delta"]
    fdc["FloppyController::read_u8"]
    video["VideoCardDispatch::io_read_u8 SystemTicks delta"]
    no_device["return NO_IO_BYTE 0xFF"]
    io_stats["io_stats updated"]

    cpu --> ioread
    ioread --> iomap_lookup
    iomap_lookup -->|"found"| match_type
    iomap_lookup -->|"not found"| no_device
    match_type -->|"Pit"| pit
    match_type -->|"Ppi"| ppi
    match_type -->|"FloppyController"| fdc
    match_type -->|"Video"| video
    pit --> io_stats
    ppi --> io_stats
    fdc --> io_stats
    video --> io_stats
    no_device --> io_stats
```

Sources: [crates/marty_core/src/bus/io.rs:47-166]()

The `io_write_u8` path is similar, but uses a `.take()` pattern for some devices (PPI, PIT, DMA, PIC, FDC, HDC) to temporarily remove the device from its `Option` field. This allows passing `Option<&mut BusInterface>` to the device write method without a double-borrow:

```rust
if let Some(mut pit) = self.pit.take() {
    pit.write_u8(port, data, Some(self), delta, analyzer);
    self.pit = Some(pit);
}
```

Devices that do not call back into the bus (serial, parallel, EMS, game port) are accessed with a plain mutable reference instead.

Sources: [crates/marty_core/src/bus/io.rs:207-390]()

---

## MMIO Dispatch

**Diagram: Memory Read Dispatch**

```mermaid
flowchart TD
    cpu["CPU memory read"]
    readu8["BusInterface::read_u8(address, cycles)"]
    mmio_check["memory_mask MEM_MMIO_BIT set?"]
    plain["return memory byte directly"]
    fast_lookup["mmio_map_fast address >> MMIO_MAP_SHIFT"]
    match_mmio["match MmioDeviceType"]
    video_r["VideoCardDispatch::mmio_read_u8"]
    ems_r["LotechEmsCard / FantasyEmsCard::mmio_read_u8"]
    cart_r["CartridgeSlot::mmio_read_u8"]
    jride_r["JrIdeController::mmio_read_u8"]
    memexp_r["MemoryDispatch::mmio_read_u8"]
    err["MemError::MmioError"]

    cpu --> readu8
    readu8 --> mmio_check
    mmio_check -->|"not set"| plain
    mmio_check -->|"set"| fast_lookup
    fast_lookup --> match_mmio
    match_mmio -->|"Video"| video_r
    match_mmio -->|"Ems"| ems_r
    match_mmio -->|"Cart"| cart_r
    match_mmio -->|"JrIde"| jride_r
    match_mmio -->|"MemoryExpansion"| memexp_r
    match_mmio -->|"no match"| err
```

Sources: [crates/marty_core/src/bus/memory.rs:234-288]()

`peek_u8` follows the same structure but calls `mmio_peek_u8` (non-destructive) and uses immutable references. It is used by the debugger.

---

## Enum-Based Device Dispatch

Rather than using trait objects (`Box<dyn IoDevice>`), most device dispatch is done by matching on enum variants. This avoids virtual dispatch overhead and preserves Rust's ownership rules without `RefCell`.

**`VideoCardDispatch`** in [crates/marty_core/src/bus/dispatch.rs:139-256]() wraps `MDACard`, `CGACard`, `TGACard`, `EGACard`, `VGACard` and implements both `io_read_u8`/`io_write_u8` and all `MemoryMappedDevice` methods for each variant.

**`HdcDispatch`** ([crates/marty_core/src/bus/dispatch.rs:42-92]()) wraps `HardDiskController`, `XtIdeController`, and `JrIdeController`.

**`MemoryDispatch`** ([crates/marty_core/src/bus/dispatch.rs:99-137]()) wraps `ConventionalMemory`, `LotechEmsCard`, and `FantasyEmsCard` for memory-expansion MMIO.

```mermaid
classDiagram
    class VideoCardDispatch {
        <<enum>>
        None
        Mda(Box~MDACard~)
        Cga(Box~CGACard~)
        Tga(Box~TGACard~)
        Ega(Box~EGACard~)
        Vga(Box~VGACard~)
        +io_read_u8()
        +io_write_u8()
        +mmio_read_u8()
        +mmio_write_u8()
    }
    class HdcDispatch {
        <<enum>>
        Xebec(HardDiskController)
        XtIde(XtIdeController)
        JrIde(JrIdeController)
        +io_read_u8()
        +io_write_u8()
        +mmio_read_u8()
    }
    class MemoryDispatch {
        <<enum>>
        Conventional(ConventionalMemory)
        Ems(LotechEmsCard)
        FantasyEms(FantasyEmsCard)
        +mmio_read_u8()
        +mmio_write_u8()
        +mmio_peek_u8()
    }
```

Sources: [crates/marty_core/src/bus/dispatch.rs:1-256]()

---

## Device Instantiation

All devices are created inside `BusInterface::install_devices()` ([crates/marty_core/src/bus/mod.rs:894-1059]()) based on the `MachineDescriptor` (fixed hardware for a given machine type) and `MachineConfiguration` (user-selected optional hardware). The general sequence is:

1. Conventional memory expansion cards are created and registered as `MmioDeviceType::MemoryExpansion`.
2. The A0 register, PPI, PIT, DMA, and PIC are created unconditionally (if `machine_desc.have_ppi` is true, etc.).
3. Each optional device (FDC, HDC, serial, parallel, EMS, video cards, sound cards, game port) is created only if present in `MachineConfiguration`.
4. Each device registers its ports via `add_io_device!` and its MMIO ranges via `add_mmio_device!` immediately after creation.

**Diagram: Device Ownership in `BusInterface`**

```mermaid
flowchart LR
    BusInterface --> ppi["ppi: Option~Box~Ppi~~"]
    BusInterface --> pit["pit: Option~Pit~"]
    BusInterface --> dma1["dma1: Option~Box~DMAController~~"]
    BusInterface --> pic1["pic1: Option~Box~Pic~~"]
    BusInterface --> fdc["fdc: Option~Box~FloppyController~~"]
    BusInterface --> hdc["hdc: Option~Box~HardDiskController~~"]
    BusInterface --> xtide["xtide: Option~Box~XtIdeController~~"]
    BusInterface --> jride["jride: Option~Box~JrIdeController~~"]
    BusInterface --> serial["serial: Option~SerialPortController~"]
    BusInterface --> ems["ems: Option~LotechEmsCard~"]
    BusInterface --> fantasy_ems["fantasy_ems: Option~FantasyEmsCard~"]
    BusInterface --> videocards["videocards: FxHashMap~VideoCardId VideoCardDispatch~"]
    BusInterface --> adlib["adlib: Option~AdLibCard~ (opl feature)"]
    BusInterface --> sn76489["sn76489: Option~Sn76489~"]
    BusInterface --> sound_source["sound_source: Option~DSoundSource~"]
    BusInterface --> game_port["game_port: Option~GamePort~"]
    BusInterface --> memory_expansions["memory_expansions: Vec~MemoryDispatch~"]
```

Sources: [crates/marty_core/src/bus/mod.rs:434-500]()

---

## Device Modules

All device implementations live under `crates/marty_core/src/devices/`. The module directory is:

| Module | Device |
|---|---|
| `a0` | A0 NMI register (PC/XT motherboard) |
| `adlib` *(opl feature)* | AdLib OPL2 sound card |
| `ata` | ATA command layer (shared by HDC implementations) |
| `cartridge_slots` | PCjr cartridge slot (MMIO ROM) |
| `cga` | IBM Color Graphics Adapter |
| `conventional_memory` | Generic ISA/PCjr memory expansion (MMIO backed) |
| `dma` | Intel 8237 DMA controller |
| `ega` *(ega feature)* | IBM Enhanced Graphics Adapter |
| `fdc` | µPD765 floppy disk controller |
| `floppy_drive` | Floppy drive model (media state) |
| `game_port` | PC game port (joystick interface) |
| `hdc` | Hard disk controllers (xebec, xtide, jr_ide submodules) |
| `keyboard` | PC keyboard (Model F, PCjr, Tandy) |
| `lotech_ems` | LoTech 2MB EMS card |
| `fantasy_ems` | Fantasy 4MB EMS card |
| `lpt_card` / `lpt_port` | Parallel port controller |
| `mc6845` | Motorola MC6845 CRTC (shared by CGA/MDA) |
| `mda` | IBM Monochrome Display Adapter / Hercules |
| `mouse` | Microsoft serial mouse |
| `pic` | Intel 8259 Programmable Interrupt Controller |
| `pit` | Intel 8253/8254 Programmable Interval Timer |
| `ppi` | Intel 8255 Programmable Peripheral Interface |
| `serial` | Intel 8250 UART / serial port controller |
| `sn76489` | TI SN76489 / NCR 8496 sound chip (PCjr, Tandy) |
| `sound_source` | Disney Sound Source parallel DAC |
| `tga` | PCjr/Tandy Video Gate Array |
| `vga` *(vga feature)* | IBM VGA card |

Sources: [crates/marty_core/src/devices/mod.rs:1-66]()

---

# Page: Storage Devices

# Storage Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/lib/frontend/display_manager_eframe/src/builder.rs](crates/lib/frontend/display_manager_eframe/src/builder.rs)
- [crates/lib/frontend/marty_egui/src/menu/machine.rs](crates/lib/frontend/marty_egui/src/menu/machine.rs)
- [crates/lib/frontend/marty_egui/src/menu/media.rs](crates/lib/frontend/marty_egui/src/menu/media.rs)
- [crates/lib/frontend/marty_egui/src/menu/mod.rs](crates/lib/frontend/marty_egui/src/menu/mod.rs)
- [crates/lib/frontend/marty_egui/src/menu/show.rs](crates/lib/frontend/marty_egui/src/menu/show.rs)
- [crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs)
- [crates/lib/frontend/marty_frontend_common/src/thread_events.rs](crates/lib/frontend/marty_frontend_common/src/thread_events.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/window.rs](crates/lib/frontend/marty_frontend_common/src/types/window.rs)
- [crates/marty_common/src/types/ui.rs](crates/marty_common/src/types/ui.rs)
- [crates/marty_core/src/device_types/disk.rs](crates/marty_core/src/device_types/disk.rs)
- [crates/marty_core/src/devices/ata/ata_device.rs](crates/marty_core/src/devices/ata/ata_device.rs)
- [crates/marty_core/src/devices/ata/ata_identification.rs](crates/marty_core/src/devices/ata/ata_identification.rs)
- [crates/marty_core/src/devices/floppy_drive.rs](crates/marty_core/src/devices/floppy_drive.rs)
- [crates/marty_core/src/devices/hdc/jr_ide.rs](crates/marty_core/src/devices/hdc/jr_ide.rs)
- [crates/marty_core/src/devices/hdc/xebec.rs](crates/marty_core/src/devices/hdc/xebec.rs)
- [crates/marty_core/src/devices/hdc/xtide.rs](crates/marty_core/src/devices/hdc/xtide.rs)
- [crates/marty_core/src/lib.rs](crates/marty_core/src/lib.rs)

</details>



This page covers the emulated storage devices in MartyPC: the floppy disk subsystem (drive model and FDC controller), and the hard disk subsystem (Xebec HDC, XT-IDE, JR-IDE, and the shared ATA device layer). It also describes the VHD image format used as the backing store for virtual hard disks.

This page focuses on device-level implementation. For how devices are registered on the bus and what traits they implement, see [Device Emulation Overview](#3.3). For how floppy and hard disk images are managed at the frontend level (file loading, quick-access menus), see [Emulator Initialization](#4.1) and [GUI Components and Debugger](#4.5).

---

## Floppy Disk Emulation

### FloppyDiskDrive

Each emulated floppy drive is represented by a `FloppyDiskDrive` struct defined in [crates/marty_core/src/devices/floppy_drive.rs:148-173](). It is not itself an `IoDevice`; it is owned by the FDC controller, which dispatches data operations to it.

**Key fields:**

| Field | Type | Purpose |
|---|---|---|
| `drive_type` | `FloppyDriveType` | Capability class of the drive (360K, 720K, 1.2M, 1.44M) |
| `drive_geom` | `DiskChs` | Physical geometry of the drive mechanism |
| `media_geom` | `DiskChs` | Geometry of the inserted disk image |
| `disk_image` | `Option<Arc<RwLock<DiskImage>>>` | Shared reference to the fluxfox disk image |
| `motor_on` | `bool` | Motor state |
| `disk_present` | `bool` | Whether a disk is loaded |
| `write_protected` | `bool` | Write-protect status |
| `operation_buf` | `Cursor<Vec<u8>>` | Staging buffer for the result of a read/format operation |
| `operation_status` | `OperationStatus` | Flags set during the last operation (CRC errors, deleted mark, sector not found, etc.) |

Sources: [crates/marty_core/src/devices/floppy_drive.rs:148-173]()

---

### fluxfox Integration

MartyPC delegates all floppy image parsing and bitstream-level sector I/O to the external `fluxfox` crate. A loaded `DiskImage` is stored inside `FloppyDiskDrive` as `Arc<RwLock<DiskImage>>`, making it shareable with the GUI's floppy viewer.

**Image loading** uses `DiskImage::load()` and stores the result via `FloppyDiskDrive::load_image_from()` or `attach_image()`. The image geometry is extracted from `image.image_format().geometry` and stored in `media_geom`.

**New blank images** are built with fluxfox's `ImageBuilder`, optionally initialising a FAT12 filesystem:

```
ImageBuilder::new()
    .with_standard_format(format)
    .with_resolution(TrackDataResolution::BitStream)
    .with_filesystem(FileSystemType::Fat12)
    .build()
```

Sources: [crates/marty_core/src/devices/floppy_drive.rs:253-343]()

---

### Drive Operations

The `FloppyDiskDrive` exposes three core operations called by the FDC:

| Method | Description |
|---|---|
| `command_read_data()` | Reads one or more sectors via fluxfox's `read_sector()`. Handles multi-track, deleted marks, skip flag, and CRC errors. Result stored in `operation_buf`. |
| `command_write_data()` | Writes one or more sectors using `write_sector()` with `RwScope::DataOnly`. Increments the sector ID after each write. |
| `command_format_track()` | Formats a track by translating the 4-byte-per-sector format buffer into `DiskChsn` entries and calling fluxfox's `format_track()`. |
| `command_read_track()` | Reads all sectors on a track using `read_all_sectors()`. |

After a read or format, the FDC retrieves bytes sequentially from `operation_buf` via `read_operation_buf()`.

**OperationStatus flags** set during a read:

| Flag | Meaning |
|---|---|
| `sector_not_found` | No matching sector ID on track |
| `address_crc_error` | Bad CRC in address mark |
| `data_crc_error` | Bad CRC in data field |
| `deleted_mark` | Sector has a deleted data mark |
| `wrong_cylinder` | Physical cylinder differs from ID cylinder |
| `no_dam` | No data address mark found |

Sources: [crates/marty_core/src/devices/floppy_drive.rs:368-726]()

---

### Drive Type Capabilities

`FloppyDriveType` determines what image formats the drive can accept:

| Drive Type | Supported Formats |
|---|---|
| `Floppy360K` | `Image360K` only |
| `Floppy720K` | `Image720K` only |
| `Floppy12M` | `Image360K`, `Image12M` |
| `Floppy144M` | `Image720K`, `Image144M` |

Physical geometry per drive type comes from the `DRIVE_CAPABILITIES` map imported from `device_types::fdc`.

Sources: [crates/marty_core/src/devices/floppy_drive.rs:202-220]()

---

### Floppy Subsystem Diagram

**Floppy disk subsystem: struct relationships**

```mermaid
graph TD
    FDC["FDC (uPD765 controller)\ncrates/marty_core/src/devices/fdc/"]
    FDD["FloppyDiskDrive\nfloppy_drive.rs"]
    DiskImage["DiskImage (fluxfox)\nArc<RwLock<DiskImage>>"]
    OpBuf["operation_buf\nCursor<Vec<u8>>"]
    OpStatus["OperationStatus"]
    fluxfox["fluxfox crate\nread_sector / write_sector / format_track"]

    FDC -->|"owns [drive_a, drive_b]"| FDD
    FDD -->|"disk_image"| DiskImage
    FDD -->|"operation_buf"| OpBuf
    FDD -->|"operation_status"| OpStatus
    DiskImage -->|"calls"| fluxfox
```

Sources: [crates/marty_core/src/devices/floppy_drive.rs:148-200](), [crates/marty_core/src/lib.rs:69]()

---

## Hard Disk Emulation

MartyPC supports three hard disk controllers, each targeting a different machine configuration. All three share a common `AtaDevice` abstraction for the actual drive logic, and all use `VirtualHardDisk` (VHD) files as the backing store.

### Controller Overview

| Controller | Struct | File | Machine Target | Interface | IRQ | DMA |
|---|---|---|---|---|---|---|
| IBM/Xebec 20MB HDC | `HardDiskController` | `hdc/xebec.rs` | IBM 5160 (XT) | I/O 0x320–0x323 | IRQ 5 | DMA 3 |
| XT-IDE rev2 | `XtIdeController` | `hdc/xtide.rs` | IBM 5150/5160 | I/O 0x300 (default) | IRQ 5 | — (PIO only) |
| JR-IDE | `JrIdeController` | `hdc/jr_ide.rs` | IBM PCjr | I/O + MMIO at 0xC0000 | IRQ 5 | DMA 3 |

---

### IBM/Xebec Hard Disk Controller (`HardDiskController`)

The Xebec controller implements the IBM Fixed Disk Adapter used in the IBM PC/XT. It is a CHS-only device that uses an 8-bit host interface and DMA channel 3 for data transfers.

**I/O Port Map:**

| Port | Read | Write |
|---|---|---|
| `0x320` (`HDC_DATA_REGISTER`) | Read result/sense bytes | Write command byte / DCB bytes |
| `0x321` (`HDC_STATUS_REGISTER`) | Read controller status | Triggers controller reset |
| `0x322` (`HDC_READ_DIP_REGISTER` / `HDC_CONTROLLER_SELECT`) | Read drive-type DIP switches | Pulse controller select |
| `0x323` (`HDC_WRITE_MASK_REGISTER`) | — | Enable/disable DMA and IRQ |

**Status Register Bits (0x321):**

| Bit | Constant | Meaning |
|---|---|---|
| 0 | `R1_STATUS_REQ` | Request (ready to accept/send data) |
| 1 | `R1_STATUS_IOMODE` | I/O mode (direction) |
| 2 | `R1_STATUS_BUS` | Command/Data bus flag |
| 3 | `R1_STATUS_BUSY` | Controller busy |
| 4 | `R1_STATUS_DREQ` | DMA request |
| 5 | `R1_STATUS_INT` | Interrupt active |

**Device Control Block (DCB):** Commands are followed by 5 DCB bytes encoding drive select, cylinder (10-bit), head, sector, block count/interleave, and step/retry flags. These are decoded by `read_dcb()`.

**Supported Drive Geometries:**

| Description | Cylinders | Heads | Sectors | WPC |
|---|---|---|---|---|
| 10MB, Type 1 | 306 | 4 | 17 | 0 |
| 20MB, Type 16 | 612 | 4 | 17 | 0 |
| 20MB, Type 2 | 615 | 4 | 17 | 300 |
| 20MB, Type 13 | 306 | 8 | 17 | 128 |

The correct drive type is encoded in DIP switch bits readable at port 0x322. When a VHD is loaded via `set_vhd()`, the controller matches its geometry to the supported list and programs `drive_type_dip` accordingly.

**Command Set:**

| Opcode | Command |
|---|---|
| `0b000_00000` | Test Drive Ready |
| `0b000_00001` | Recalibrate |
| `0b000_00011` | Request Sense |
| `0b000_00100` | Format Drive |
| `0b000_00101` | Read Verify |
| `0b000_01000` | Read |
| `0b000_01010` | Write |
| `0b000_01011` | Seek |
| `0b000_01100` | Initialize Drive Characteristics |
| `0b000_01110` | Read Sector Buffer |
| `0b000_01111` | Write Sector Buffer |
| `0b111_00000` | RAM Diagnostic |
| `0b111_00011` | Drive Diagnostic |
| `0b111_00100` | Controller Diagnostic |

Sources: [crates/marty_core/src/devices/hdc/xebec.rs:51-86](), [crates/marty_core/src/devices/hdc/xebec.rs:290-382](), [crates/marty_core/src/devices/hdc/xebec.rs:617-793]()

---

### XT-IDE Controller (`XtIdeController`)

The XT-IDE emulates revision 2 of the XT-IDE open-source hardware adapter, which allows connecting an ATA hard disk to an 8-bit ISA bus via PIO. Rather than the proprietary Xebec command protocol, it exposes a standard ATA register file.

Because the 8-bit ISA data bus cannot transfer ATA's 16-bit data words in a single cycle, the XT-IDE uses two adjacent 8-bit ports for data: `HDC_DATA_REGISTER0` and `HDC_DATA_REGISTER1`.

**Port Remapping:** The XT-IDE does not use a straight 0–7 register offset. It swaps bits 0 and 3 of the ATA register index, implemented by the `mod_swap!` macro:

```
// mod_swap!(val): swaps bit 0 and bit 3
let b0 = (val & 0x01) << 3;
let b3 = (val >> 3) & 0x01;
(val & !0x09) | b3 | b0
```

**Resulting port offsets from `io_base` (default 0x300):**

| ATA Register | Standard Offset | XT-IDE Offset | Port (default) |
|---|---|---|---|
| Data (low byte) | 0x00 | 0x00 | 0x300 |
| Data (high byte) | — | 0x01 | 0x301 |
| Error / Features | 0x01 | 0x08 | 0x308 |
| Sector Count | 0x02 | 0x02 | 0x302 |
| Sector Number | 0x03 | 0x0A | 0x30A |
| Cylinder Low | 0x04 | 0x04 | 0x304 |
| Cylinder High | 0x05 | 0x0C | 0x30C |
| Drive/Head | 0x06 | 0x06 | 0x306 |
| Status/Command | 0x07 | 0x0E | 0x30E |

All register reads and writes are delegated to the selected `AtaDevice` in the `drives` array.

Sources: [crates/marty_core/src/devices/hdc/xtide.rs:57-73](), [crates/marty_core/src/devices/hdc/xtide.rs:161-249](), [crates/marty_core/src/devices/hdc/xtide.rs:281-477]()

---

### JR-IDE Controller (`JrIdeController`)

The JR-IDE is a combined ROM/IDE adapter for the IBM PCjr. Unlike the XT-IDE, it is a memory-mapped device, implementing both `IoDevice` and `MemoryMappedDevice`. It maps into the expansion ROM space at `0xC0000` by default.

**MMIO Layout (offsets from `base_address`):**

| Offset Range | Size | Purpose |
|---|---|---|
| `0x0000`–`0x39FF` | 14.5 KB | Pass-through to CPU memory (ROM image) |
| `0x3A00`–`0x3BFF` (`DATA_WINDOW_OFFSET`) | 512 bytes | Sector data window — maps ATA sector buffer |
| `0x3C00`–`0x3C07` (`CS0_REGISTER_FILE_OFFSET`) | 8 bytes | ATA register file (CS0: primary registers) |
| `0x3C08`–`0x3C0F` (`CS1_REGISTER_FILE_OFFSET`) | 8 bytes | ATA register file (CS1: alt status/control) |
| `0x3C10` (`FILL_ENABLE_REGISTER`) | 1 byte | Fill enable control |
| `0x3C11` (`WINDOW_ENABLE_REGISTER`) | 1 byte | Window enable control |
| `0x3C12`–`0x3FFF` (`SCRATCH_RAM`) | 1006 bytes | Battery-backed scratch RAM |

Reading from the data window automatically advances the buffer pointer; reading byte `DATA_WINDOW_SIZE - 1` (offset 0x3BFF) calls `sector_buffer_mark_read()` to clear the DRQ flag on the device.

Sources: [crates/marty_core/src/devices/hdc/jr_ide.rs:55-68](), [crates/marty_core/src/devices/hdc/jr_ide.rs:475-536]()

---

### ATA Device Layer (`AtaDevice`)

`AtaDevice` is the shared implementation of an ATA hard disk, used by both `XtIdeController` and `JrIdeController`. Each controller owns a fixed-size array `Box<[AtaDevice; DRIVE_CT]>` and delegates all register accesses to the currently selected drive.

**Struct fields of note:**

| Field | Purpose |
|---|---|
| `disk` | `Option<Disk>` — wrapper around the VHD |
| `state` | `AtaState` — current command pipeline state |
| `command_fn` | `Option<CommandDispatchFn>` — function pointer to the active command handler |
| `sector_buffer` | `Cursor<Vec<u8>>` — 512-byte staging buffer for sector data |
| `status_register` | `AtaStatusRegister` (bitfield) — ERR, DRQ, DSC, DWF, READY, BUSY bits |
| `error_register` | `AtaErrorRegister` (bitfield) — AMNF, TK0, ABRT, IDNF, UNC, BBK bits |
| `lba` | `bool` — LBA mode enabled |
| `dma_channel` | `Option<u8>` — DMA channel if DMA transfers are used |

**ATA Command State Machine:**

```mermaid
stateDiagram-v2
    [*] --> Reset
    Reset --> WaitingForCommand : "mask_register_write()"
    WaitingForCommand --> ReceivingCommand : "handle_command_register_write()"
    ReceivingCommand --> ReceivingCommand : "process_command_byte() (more bytes expected)"
    ReceivingCommand --> ExecutingCommand : "Continuation::ContinueAsOperation"
    ReceivingCommand --> HaveCommandStatus : "Continuation::CommandComplete"
    ExecutingCommand --> HaveCommandStatus : "run() completes operation"
    HaveCommandStatus --> WaitingForCommand : "next command received"
```

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:59-101](), [crates/marty_core/src/devices/ata/ata_device.rs:140-191](), [crates/marty_core/src/devices/ata/ata_device.rs:549-685]()

---

### ATA Command Set

Commands are written to the command register (offset 0x07) when the device is in `WaitingForCommand` state. The handler dispatches to a function pointer stored in `command_fn` via `process_command_byte()`.

| Opcode | `AtaCommand` Variant | Handler Method |
|---|---|---|
| `0x20` | `ReadSectorRetry` | `command_read_sectors_retry()` |
| `0x21` | `ReadSector` | `command_read_sectors()` |
| `0x30` | `WriteSector` | `command_write_sectors()` |
| `0x40` | `ReadVerifySector` | `command_read_verify_sectors()` |
| `0x70–0x7F` | *(Seek — not dispatched)* | — |
| `0xC4` | `ReadMultiple` | `command_read_multiple()` |
| `0xC5` | `WriteMultiple` | `command_write_multiple()` |
| `0xC6` | `ReadMultipleMode` | `command_set_multiple_mode()` |
| `0xEC` | `IdentifyDrive` | `command_identify_drive()` |
| `0xEF` | `SetFeatures` | *(no-op)* |

The `Continuation` enum returned by each command handler determines whether the command completes immediately or transitions to `ExecutingCommand` for ongoing multi-sector transfers handled in `run()`.

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:79-101](), [crates/marty_core/src/devices/ata/ata_device.rs:549-644]()

---

### CHS and LBA Addressing

When a command is issued, `set_command_address()` reads the drive/head register's LBA bit (bit 6, `DRIVE_HEAD_LBA_BIT = 0x40`) to decide how to interpret the address registers:

- **CHS mode**: Cylinder is assembled from `cylinder_high_register` (upper 8 bits) and `cylinder_low_register` (lower 8 bits); head comes from the low nibble of the drive/head register; sector from `sector_number_register`. Stored in `command_chs`.
- **LBA mode**: A 28-bit address is assembled across `sector_number_register`, `cylinder_low_register`, `cylinder_high_register`, and the low nibble of the drive/head register. It is then converted to CHS via `DiskChs::from_lba()` for use with the underlying `Disk` abstraction.

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:321-432]()

---

### ATA Drive Identification (`AtaDriveIdentification`)

The `IdentifyDrive` command (0xEC) writes a 512-byte identification block to the sector buffer, allowing the BIOS or driver to discover drive geometry, capabilities, and model string. This is implemented in `AtaDriveIdentification` using the `binrw` crate for binary serialization.

Key identification fields populated from the `DriveGeometry`:

| Field | Value |
|---|---|
| `cylinders` / `current_cylinders` | From VHD geometry |
| `num_heads` / `current_heads` | From VHD geometry |
| `sectors_per_track` / `current_sectors_per_track` | From VHD geometry |
| `user_addressable_sectors` | `c * h * s` |
| `capabilities` | `CAPABILITIES_LBA` (bit 9) and/or `CAPABILITIES_DMA` (bit 8) |
| `serial_no` | Fixed: `"0000000000000MARTYPC"` |
| `model_number` | Fixed: `"MartyPC Hard Drive"` (as `AtaString<40>`) |

Sources: [crates/marty_core/src/devices/ata/ata_identification.rs:43-111]()

---

### Disk and VHD Backing Store

The `Disk` struct ([crates/marty_core/src/device_types/disk.rs:37-41]()) is a thin wrapper held by `AtaDevice`. It records:

- `position: DiskChs` — current read/write head position
- `geometry: DriveGeometry` — total CHS dimensions of the virtual disk
- `vhd: Option<VirtualHardDisk>` — optional VHD image

`Disk::seek()` validates the target CHS against `geometry` before updating `position`. `Disk::next_sector()` advances the position by one sector within the geometry.

`VirtualHardDisk` (defined in `crates/marty_core/src/vhd.rs`) provides `read_sector()` and `write_sector()` using the Microsoft VHD fixed-disk format. When a VHD is loaded via `AtaDevice::set_vhd()` or `XtIdeController::set_vhd()`, the VHD geometry is verified against a list of supported formats before being accepted.

Sources: [crates/marty_core/src/device_types/disk.rs:37-122](), [crates/marty_core/src/devices/ata/ata_device.rs:288-303](), [crates/marty_core/src/devices/hdc/xtide.rs:343-383]()

---

## Device Relationship Diagram

**Hard disk subsystem: controller-to-device relationships**

```mermaid
graph TD
    Machine["Machine\nmachine.rs"]

    subgraph "Xebec path"
        XebecHDC["HardDiskController\nhdc/xebec.rs"]
        HardDisk["HardDisk\n(internal struct)"]
        VHD_X["VirtualHardDisk\nvhd.rs"]
        XebecHDC -->|"drives[0..1]"| HardDisk
        HardDisk -->|"vhd"| VHD_X
    end

    subgraph "XtIDE path"
        XtIDE["XtIdeController\nhdc/xtide.rs"]
        AtaDev_XT["AtaDevice\nata/ata_device.rs"]
        Disk_XT["Disk\ndevice_types/disk.rs"]
        VHD_XT["VirtualHardDisk\nvhd.rs"]
        XtIDE -->|"drives[0..1]"| AtaDev_XT
        AtaDev_XT -->|"disk"| Disk_XT
        Disk_XT -->|"vhd"| VHD_XT
    end

    subgraph "JrIDE path"
        JrIDE["JrIdeController\nhdc/jr_ide.rs"]
        AtaDev_JR["AtaDevice\nata/ata_device.rs"]
        Disk_JR["Disk\ndevice_types/disk.rs"]
        VHD_JR["VirtualHardDisk\nvhd.rs"]
        JrIDE -->|"drives[0..1]"| AtaDev_JR
        AtaDev_JR -->|"disk"| Disk_JR
        Disk_JR -->|"vhd"| VHD_JR
    end

    Machine --> XebecHDC
    Machine --> XtIDE
    Machine --> JrIDE
```

Sources: [crates/marty_core/src/devices/hdc/xebec.rs:290-325](), [crates/marty_core/src/devices/hdc/xtide.rs:281-317](), [crates/marty_core/src/devices/hdc/jr_ide.rs:264-312](), [crates/marty_core/src/device_types/disk.rs:37-122]()

---

## Sector Transfer Flow

**ATA PIO read path (XtIDE / JrIDE)**

```mermaid
sequenceDiagram
    participant BIOS
    participant XtIdeController
    participant AtaDevice
    participant Disk
    participant VirtualHardDisk

    BIOS->>XtIdeController: "write sector count, CHS registers"
    BIOS->>XtIdeController: "write command register (0x20/0x21)"
    XtIdeController->>AtaDevice: "handle_command_register_write(0x20)"
    AtaDevice->>AtaDevice: "set_command_address() → command_chs"
    AtaDevice->>Disk: "seek(command_chs)"
    AtaDevice->>Disk: "read_sector_into_buffer()"
    Disk->>VirtualHardDisk: "read_sector(c, h, s)"
    VirtualHardDisk-->>Disk: "512 bytes"
    Disk-->>AtaDevice: "fills sector_buffer"
    AtaDevice->>AtaDevice: "status_register.set_drq(true)"
    AtaDevice-->>XtIdeController: "Continuation::CommandComplete"
    loop "512 byte reads"
        BIOS->>XtIdeController: "read data register (port 0x300)"
        XtIdeController->>AtaDevice: "data_register_read()"
        AtaDevice-->>BIOS: "byte from sector_buffer"
    end
    AtaDevice->>AtaDevice: "status_register.set_drq(false) at end"
```

Sources: [crates/marty_core/src/devices/ata/ata_device.rs:784-840](), [crates/marty_core/src/devices/ata/ata_device.rs:467-532](), [crates/marty_core/src/devices/hdc/xtide.rs:161-249]()

---

# Page: Memory Expansion Devices

# Memory Expansion Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs)
- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs)
- [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs](crates/binaries/martypc_eframe/src/event_loop/egui_update.rs)
- [crates/lib/frontend/marty_egui/src/lib.rs](crates/lib/frontend/marty_egui/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/debug.rs](crates/lib/frontend/marty_egui/src/menu/debug.rs)
- [crates/lib/frontend/marty_egui/src/state.rs](crates/lib/frontend/marty_egui/src/state.rs)
- [crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs](crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs)
- [crates/lib/frontend/marty_egui/src/windows/mod.rs](crates/lib/frontend/marty_egui/src/windows/mod.rs)
- [crates/lib/frontend/marty_egui/src/workspace.rs](crates/lib/frontend/marty_egui/src/workspace.rs)
- [crates/marty_core/src/devices/fantasy_ems.rs](crates/marty_core/src/devices/fantasy_ems.rs)

</details>



This page documents the Fantasy EMS 4.0 card emulated in MartyPC: its design rationale, physical memory layout, I/O register scheme, page address translation, and conventional backfill behavior. The device is implemented entirely within `marty_core`.

For information on how the associated debug windows are built and rendered, see [GUI Components and Debugger](#4.5). For how devices in general register I/O ports and MMIO ranges, see [Device Emulation Overview](#3.3).

---

## Design Overview

The Fantasy EMS card (`FantasyEmsCard`) is a **non-existent, fictional** EMS 4.0 expansion board. It does not correspond to any real hardware. Its I/O register scheme is loosely modeled on the VLSI SCAMP chipset's EMS register layout. The intent is to provide a simple, well-understood EMS 4.0 target that DOS memory managers (e.g., EMM386, QEMM) can use when conventional and expanded memory support is needed in emulation.

**Key characteristics:**

| Property | Value |
|---|---|
| Physical EMS pool size | 8 MB (`FANTASY_EMS_SIZE = 0x800000`) |
| EMS page frame size | 64 KB (`FANTASY_EMS_WINDOW_SIZE = 0x10000`) |
| Default page frame segment | `0xD000` (`FANTASY_DEFAULT_EMS_WINDOW_SEG`) |
| Total page registers | 52 (`FANTASY_PAGE_COUNT`) |
| Writable page registers | 36 (`FANTASY_WRITABLE_PAGE_COUNT`) |
| Page size | 16 KB (`1 << FANTASY_PAGE_SHIFT`, shift = 14) |
| Default I/O base | `0x260` (`FANTASY_DEFAULT_IO_BASE`) |
| I/O ports used | `0xE8`, `0xEA`, `0xEB` |

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:56-87]()

---

## MMIO Memory Regions

The card registers three distinct MMIO regions via `get_mapping()`:

**Figure 1: MMIO regions registered by `FantasyEmsCard`**

```mermaid
graph TD
    CARD["FantasyEmsCard"]

    CARD --> EW["EMS Page Frame Window\n0xD0000–0xDFFFF (64 KB)\nwindow_addr = FANTASY_DEFAULT_EMS_WINDOW_SEG << 4"]
    CARD --> NPC["Non-Pageable Conventional\n0x00000–0x3FFFF (256 KB)\nnon_pageable_conventional_base_addr"]
    CARD --> PC["Pageable Conventional\n0x40000–0x9FFFF (384 KB)\npageable_conventional_base_addr"]

    EW --> EMSPOOL["EMS Physical Pool\nmem: Vec[u8] (8 MB)"]
    NPC --> EMSPOOL
    PC --> EMSPOOL
```

All three regions are backed by the same `mem` vector. Reads and writes translate the physical CPU address into an offset within `mem` using the page register array.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:630-661]()

---

## Page Register Array

The card maintains 52 `PageRegister` entries in the `pages` field. Each register holds a `page_addr` — the byte offset within `mem` to which a 16 KB physical address window is mapped.

```rust
struct PageRegister {
    page_addr: usize,       // byte offset into self.mem
    unmapped_default: u8    // reset value (page index)
}
```

**Page register index assignment:**

| Index range | Covers physical segment | Notes |
|---|---|---|
| 0–3 | `0xC000`–`0xCFFF` | EMS frame, window at `0xC000` |
| 4–7 | `0xD000`–`0xDFFF` | EMS frame, window at `0xD000` (default) |
| 8–11 | `0xE000`–`0xEFFF` | EMS frame, window at `0xE000` |
| 12–35 | `0x4000`–`0x9FFF` | Pageable conventional |
| 36–51 | `0x0000`–`0x3FFF` | Non-pageable conventional (read-only index) |

Only indices 0–35 (`FANTASY_WRITABLE_PAGE_COUNT`) are writable via I/O registers. Indices 36–51 are fixed identity mappings for conventional memory below 0x40000.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:90-124](), [crates/marty_core/src/devices/fantasy_ems.rs:143-152]()

---

## Address Translation

**Figure 2: Physical address → EMS memory offset translation (`mmio_read_u8` / `mmio_write_u8`)**

```mermaid
flowchart LR
    CPUADDR["CPU Physical Address\n(20-bit)"]
    PAGEMASK["Apply FANTASY_PAGE_MASK\n0xFC000\nbits 19:14"]
    PAGESHIFT[">> FANTASY_PAGE_SHIFT\n(14)"]
    LOOKUP["PAGE_LOOKUP_TABLE\nstatic table of 64 u8 entries"]
    PAGEREG["pages[page_index].page_addr\nbyte offset in mem"]
    BASEMASK["address & FANTASY_BASE_MASK\n0x03FFF\nbits 13:0 (offset within page)"]
    ADD["ems_addr =\npage_addr + offset"]
    MEM["self.mem[ems_addr]"]

    CPUADDR --> PAGEMASK --> PAGESHIFT --> LOOKUP --> PAGEREG --> ADD
    CPUADDR --> BASEMASK --> ADD
    ADD --> MEM
```

The translation is performed identically in `mmio_read_u8`, `mmio_peek_u8`, and `mmio_write_u8`:

```
page = PAGE_LOOKUP_TABLE[(address & FANTASY_PAGE_MASK) >> FANTASY_PAGE_SHIFT]
ems_addr = pages[page].page_addr + (address & FANTASY_BASE_MASK)
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:579-622](), [crates/marty_core/src/devices/fantasy_ems.rs:73-108]()

---

## I/O Registers

The card implements the `IoDevice` trait and responds to three ports:

| Port | Constant | Direction | Description |
|---|---|---|---|
| `0xE8` | `FANTASY_PAGE_SELECT_REGISTER` | R/W | Selects the active page index (0–35). Bit 6 enables auto-increment. |
| `0xEA` | `FANTASY_PAGE_SET_REGISTER_LO` | R/W | Latches the low 8 bits of the target EMS page number. |
| `0xEB` | `FANTASY_PAGE_SET_REGISTER_HI` | W | Combines with latched lo byte, commits mapping. Writing `0xFFFF` resets to default. |

### Auto-increment

If bit 6 (`FANTASY_AUTOINCREMENT_PAGE_FLAG = 0x40`) is set in the value written to `0xE8`, `page_index_auto_increment_on` is set to `true`. After each write to `0xEB`, `current_page_index` increments automatically (wrapping at `FANTASY_WRITABLE_PAGE_COUNT = 36`). This allows a driver to rapidly map a contiguous sequence of EMS pages.

**Figure 3: I/O write sequence to map an EMS page**

```mermaid
sequenceDiagram
    participant Driver
    participant Port0xE8 as "IoDevice::write_u8 (0xE8)"
    participant Port0xEA as "IoDevice::write_u8 (0xEA)"
    participant Port0xEB as "IoDevice::write_u8 (0xEB)"
    participant PageReg as "pages[N].page_addr"

    Driver->>Port0xE8: Write page_index N (bit6=autoincrement)
    Port0xE8->>Port0xE8: current_page_index = N\npage_index_auto_increment_on = (data & 0x40) != 0
    Driver->>Port0xEA: Write lo_byte of EMS page number
    Port0xEA->>Port0xEA: current_page_set_register_lo_value = lo_byte
    Driver->>Port0xEB: Write hi_byte of EMS page number
    Port0xEB->>Port0xEB: combined = (hi << 8) | lo
    alt combined == 0xFFFF
        Port0xEB->>PageReg: page_reg_unmap(N) - restore unmapped_default
    else
        Port0xEB->>PageReg: page_reg_write(N, combined)\npage_addr = combined << 14
    end
    alt auto_increment on
        Port0xEB->>Port0xEB: current_page_index += 1 (wrap at 36)
    end
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:500-571](), [crates/marty_core/src/devices/fantasy_ems.rs:394-402]()

### Read Behavior

Reading port `0xE8` returns `current_page_index`. Reading `0xEA` returns the low byte of the currently selected page's `page_addr`. Reading `0xEB` returns the high byte. This allows software to query the current mapping state.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:501-517]()

---

## Conventional Backfill

Beyond the EMS page frame, the card also maps conventional memory regions. This allows the card to supply RAM for address ranges that would otherwise fall into a memory hole on IBM PC hardware.

- **Non-pageable conventional** (`0x00000`–`0x3FFFF`): Backed by page registers 36–51, which have fixed identity mappings. These cannot be reassigned by software.
- **Pageable conventional** (`0x40000`–`0x9FFFF`): Backed by page registers 12–35. These are writable and can be remapped like EMS pages.

The `non_pageable_conventional_base_addr` field controls where the non-pageable region starts. It can be passed via `FantasyEmsCard::new(window_seg, base_addr)`.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:386-392](), [crates/marty_core/src/devices/fantasy_ems.rs:630-661]()

---

## Reset Behavior

Two reset methods are provided:

| Method | Clears `mem` | Resets page registers | Resets control state |
|---|---|---|---|
| `reset()` | No (commented out) | Yes → `unmapped_default` | Yes |
| `reset_warm()` | No | Yes → `unmapped_default` | Yes |

Both methods restore all writable page registers to their `unmapped_default` identity mappings and clear `current_page_index`, `current_page_set_register_lo_value`, and `page_index_auto_increment_on`. The EMS physical memory contents are preserved across resets to reflect real-world warm-boot behavior.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:466-495]()

---

## Struct and Trait Relationships

**Figure 4: `FantasyEmsCard` struct and trait implementations**

```mermaid
classDiagram
    class FantasyEmsCard {
        +window_addr: usize
        +non_pageable_conventional_base_addr: usize
        +pageable_conventional_base_addr: usize
        +pages: [PageRegister; 52]
        +mem: Vec~u8~
        +page_index_auto_increment_on: bool
        +current_page_set_register_lo_value: u8
        +current_page_index: u8
        +new(window_seg, base_addr) Self
        +page_reg_write(port_num, data)
        +page_reg_unmap(port_num)
        +get_ems_debug_state() EMSDebugState
        +peek_virtual_u8(address) u8
        +get_mem_blob() Vec~u8~
        +eval_virtual_address(expr) Option~CpuAddress~
        +reset()
        +reset_warm()
    }

    class PageRegister {
        +page_addr: usize
        +unmapped_default: u8
    }

    class IoDevice {
        <<trait>>
        +read_u8(port, delta) u8
        +write_u8(port, data, bus, delta, analyzer)
        +port_list() Vec
    }

    class MemoryMappedDevice {
        <<trait>>
        +mmio_read_u8(address, cycles, cpumem) (u8, u32)
        +mmio_write_u8(address, byte, cycles, cpumem) u32
        +mmio_peek_u8(address, cpumem) u8
        +get_mapping() Vec~MemRangeDescriptor~
    }

    class EMSDebugState {
        +current_page_index_state: u8
        +current_page_set_register_lo_value_state: u8
        +page_index_auto_increment_on_state: bool
        +page_register_state: Vec~(u8, u16, usize)~
    }

    FantasyEmsCard "1" *-- "52" PageRegister
    FantasyEmsCard ..|> IoDevice
    FantasyEmsCard ..|> MemoryMappedDevice
    FantasyEmsCard ..> EMSDebugState : produces
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:127-152](), [crates/marty_core/src/devices/fantasy_ems.rs:500-665]()

---

## Debug and Inspection Tools

Two egui debug windows expose EMS state at runtime:

### `FantasyEMSStatsViewerControl`

Displays the current page register table. The frontend calls `get_ems_debug_state()` to obtain an `EMSDebugState` snapshot, then passes it to `fantasy_ems_stats_viewer.update_state(&ems_state)`. Available under **Debug → Memory → EMS Stats Viewer**.

### `EMSVirtualMemoryViewerControl`

A scrollable hex dump viewer that reads directly from the EMS physical memory pool. The frontend calls `eval_virtual_address()` on the card to resolve a hex address string (6 hex digits), then fetches the region via `bus().dump_virtual_flat_tokens_ex()`. Available under **Debug → Memory → EMS Virtual Memory Viewer**.

The `get_mem_blob()` method returns a full copy of the EMS physical pool as a `Vec<u8>`, for use by diagnostic tooling.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:405-463](), [crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs:42-171](), [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:172-198](), [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:247-255]()

---

# Page: Video, Sound, and Input Devices

# Video, Sound, and Input Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [crates/lib/frontend/marty_egui/src/menu/machine.rs](crates/lib/frontend/marty_egui/src/menu/machine.rs)
- [crates/lib/frontend/marty_egui/src/menu/media.rs](crates/lib/frontend/marty_egui/src/menu/media.rs)
- [crates/lib/frontend/marty_egui/src/menu/mod.rs](crates/lib/frontend/marty_egui/src/menu/mod.rs)
- [crates/lib/frontend/marty_egui/src/menu/show.rs](crates/lib/frontend/marty_egui/src/menu/show.rs)
- [crates/marty_common/src/types/ui.rs](crates/marty_common/src/types/ui.rs)
- [crates/marty_core/src/device_types/disk.rs](crates/marty_core/src/device_types/disk.rs)
- [crates/marty_core/src/devices/ata/ata_device.rs](crates/marty_core/src/devices/ata/ata_device.rs)
- [crates/marty_core/src/devices/ata/ata_identification.rs](crates/marty_core/src/devices/ata/ata_identification.rs)
- [crates/marty_core/src/devices/hdc/jr_ide.rs](crates/marty_core/src/devices/hdc/jr_ide.rs)
- [crates/marty_core/src/devices/hdc/xebec.rs](crates/marty_core/src/devices/hdc/xebec.rs)
- [crates/marty_core/src/devices/hdc/xtide.rs](crates/marty_core/src/devices/hdc/xtide.rs)
- [doc/img/8088mph_gallery_01.png](doc/img/8088mph_gallery_01.png)
- [doc/img/area5150_gallery_01.png](doc/img/area5150_gallery_01.png)
- [doc/img/martypc_debugger_01.png](doc/img/martypc_debugger_01.png)
- [doc/img/martypc_logo.png](doc/img/martypc_logo.png)
- [doc/img/martypc_multimon_01.png](doc/img/martypc_multimon_01.png)
- [doc/img/martypc_shader_01.png](doc/img/martypc_shader_01.png)
- [doc/img/windowed_shaders_01.png](doc/img/windowed_shaders_01.png)

</details>



## Purpose and Scope

This page documents the emulation of video cards, sound devices, and input devices in MartyPC's `marty_core` crate. It covers the design decisions, architecture, and notable implementation details of each device category.

This page focuses on the **core emulation** side of these devices — how they are modeled at the hardware level, how they register I/O ports or MMIO ranges, and how they generate output. For the **frontend side** — how video frames are displayed, how audio is mixed and played, and how host keyboard and mouse events are translated into emulated input — see page [4.4](). For the device emulation architecture that applies to all devices generally, see page [3.3]().

---

## Video Devices

MartyPC emulates six distinct video adapter types, all located under `crates/marty_core/src/devices/`. Each adapter registers its own set of I/O ports and MMIO regions via the `IoDevice` and `MemoryMappedDevice` traits. The Motorola MC6845 CRTC, shared between CGA, MDA, and Hercules, is likely a separate module used by those adapters.

### Video Device Summary

| Device | Struct (approx.) | Clocking Model | VRAM | CRTC |
|--------|-----------------|----------------|------|------|
| CGA | `CGACard` | Cycle **or** Character (dynamic) | Internal | MC6845 |
| MDA | `MDACard` | Character | Internal | MC6845 |
| Hercules | `MDACard` (subtype) | Character | Internal | MC6845 |
| EGA | `EGACard` | Character | Internal (4 planes) | Custom LSI |
| VGA | `VGACard` | Character (28 MHz) | Internal | Custom LSI |
| TGA | `TGACard` | Character | **System RAM** | Internal |

**Device hierarchy diagram:**

```mermaid
graph TD
    subgraph "crates/marty_core/src/devices/"
        CGA["cga/ - CGACard"]
        MDA["mda/ - MDACard"]
        EGA["ega/ - EGACard"]
        VGA["vga/ - VGACard"]
        TGA["tga/ - TGACard"]
        MC6845["mc6845/ - Mc6845"]
    end

    CGA -->|"uses"| MC6845
    MDA -->|"uses"| MC6845
    MDA -->|"subtype: Hercules"| HERC["Hercules mode"]
    VGA -->|"based on"| EGA
    TGA -->|"PCjr subtype"| PCJrTGA["PCjr TGA variant"]
```

Sources: [README.md:71-78](), [CHANGELOG.md:229-231]()

---

### CGA (Color Graphics Adapter)

The CGA is the most complex video device in MartyPC due to its precision requirements for running demanding PC demos like *8088MPH* and *Area 5150*.

**Key design feature — dynamic clocking:** The CGA implementation switches between two rendering modes at runtime:
- **Cycle-accurate mode**: Used when the program is manipulating CRTC registers mid-frame or performing tricks that require per-cycle precision.
- **Character-clock mode**: Used when the display is stable. Rendering entire characters in one step is significantly faster.

This mode-switching is described as "dynamic clocking" and was introduced in v0.1.2.

**MC6845 CRTC emulation:** The full register set of the Motorola MC6845 is emulated, including:
- Horizontal/vertical totals and sync positions
- Cursor position and blink
- Line compare (last-line flag)
- Vertical total adjust

**Composite output:** CGA composite simulation uses Andrew Jenner's (reenigne's) color multiplexer algorithm — the same algorithm used by DOSBox and 86Box. The output includes a configurable composite phase, contrast, and CGA hardware revision type. The conversion was accelerated in v0.1.2 using the `glam` vector library (approximately 3× speedup) and SIMD-aligned 32-bit writes.

**Snow emulation:** Preliminary CGA snow emulation (the pixel noise caused by conflicting CPU and CGA VRAM accesses) was added, though it is noted as not yet 100% accurate.

**Display field model:** Rather than rendering only the visible area, the CGA models the *entire* display field including overscan, hblank, and vblank periods. This is necessary for demos that use raster timing tricks.

Sources: [README.md:72-73](), [CHANGELOG.md:541-558](), [CHANGELOG.md:497-512]()

---

### MDA (Monochrome Display Adapter) and Hercules

The MDA uses the MC6845 CRTC and produces a monochrome display. Notable implementation details:

- **9th column rendering**: The MDA uses a 9-dot character clock. For characters in the box-drawing range (0xC0–0xDF), the 9th column is copied from the 8th column; otherwise, the 9th column is blank. This requires writing pixels in increments of 9, making SIMD-width-aligned writes impossible, which contributes to MDA being slower to emulate than EGA.
- **Underline attribute**: Supported as per hardware behavior.
- **Hercules subtype**: The `MDACard` struct optionally emulates a Hercules Graphics Adapter — a popular MDA-compatible card that added a 720×348 monochrome graphics mode.
- **Parallel port**: The MDA card includes a parallel port (LPT) framework; it is detected by software but not fully functional.

Sources: [README.md:74-76](), [CHANGELOG.md:434-441](), [CHANGELOG.md:229-231]()

---

### EGA (Enhanced Graphics Adapter)

The EGA emulation is structured to replicate the logical functions of each of the five LSI chips found on the original IBM EGA board. This is a character-clocked implementation.

**LSI chip model:**

```mermaid
graph LR
    CPU["CPU / BUS"]
    CPU -->|"I/O writes"| SEQ["Sequencer\n(seq regs)"]
    CPU -->|"I/O writes"| GC["Graphics Controller\n(gc regs)"]
    CPU -->|"I/O writes"| ATC["Attribute Controller\n(atc regs)"]
    CPU -->|"I/O writes"| CRTC["CRTC\n(crtc regs)"]
    CPU -->|"I/O writes"| MISC["Misc Output\n(misc regs)"]
    SEQ -->|"plane enables"| PLANES["4-Plane VRAM\n(vram[4])"]
    GC -->|"read/write mode, rotate, ALU"| PLANES
    PLANES -->|"pixel data"| ATC
    ATC -->|"palette lookup, pel pan"| RENDER["Render Output"]
    CRTC -->|"hblank, vblank, line compare"| RENDER
```

**Notable features:**
- Per-scanline **pel panning** via the attribute controller's pel panning register — used for smooth horizontal scrolling effects
- **Line compare register**: Allows a split-screen display (used in game status bars, e.g., Catacomb 3D)
- **Redefinable character fonts** (software fonts): Supports custom font data in the EGA's character generator RAM
- **CGA compatibility mode**: The EGA can be configured to behave like a CGA for software that probes for CGA
- **EGA dipswitch**: The EGA board has a DIP switch that determines which monitor is attached; this is configurable in MartyPC machine configuration files
- **vsync interrupts**: Supported

Sources: [README.md:76-77](), [CHANGELOG.md:419-430](), [CHANGELOG.md:354-355]()

---

### VGA (Video Graphics Array)

VGA emulation is based on the EGA implementation with appropriate additions. The VGA operates at up to 28 MHz character clock, making it computationally expensive at character-clock accuracy.

**Supported modes:**
- **Mode 13h**: Standard 320×200 256-color packed-pixel mode
- **Mode X / Mode Y**: Unchained 256-color modes using VGA's four-plane organization. Wolfenstein 3D's "Mode Y" (320×200 unchained) is explicitly confirmed working.

**VGA-specific changes from EGA:**
- DAC palette (256 entries of 18-bit RGB color, 6 bits per component)
- Attribute controller changes (256-color mode)
- VGA cursor disable bit behavior (a bug in the Ferraro VGA reference had the bit backwards; this was corrected in v0.4.1)

**Debug support:** The Video Card debugger window shows VGA register state and the current 256-color palette in realtime.

Sources: [README.md:77](), [CHANGELOG.md:43-48](), [CHANGELOG.md:19]()

---

### TGA (Tandy/PCjr Graphics Adapter)

The TGA is the video adapter for the IBM PCjr and Tandy 1000. It differs architecturally from all other adapters in one critical way: **it has no dedicated VRAM**. Instead, it maps video data directly from system RAM.

**MMIO passthrough:** New core functionality was added to allow MMIO reads and writes to propagate back to system RAM. The TGA implements `MemoryMappedDevice` and, when a video memory region is accessed, reads from or writes to a `cpumem` slice passed in by the bus.

**Supported modes:**

| Mode | Resolution | Colors | Notes |
|------|-----------|--------|-------|
| Text (8×8) | 40×25 or 80×25 | 16 | Standard |
| Text (8×9) | 80×25 tall | 16 | Tandy BIOS default |
| 2bpp graphics | 320×200 | 4 | Standard CGA-like |
| Hi-res 2bpp | 640×200 | 4 | ColorPaint app support |
| Low-res | 160×200 | 16 | |

**PCjr variant:** PCjr graphics are implemented as a subtype of the TGA adapter, with PCjr-specific palette and mode behavior.

**256k aperture support:** The TGA supports 256k apertures as required by the Tandy 1000HX.

Sources: [README.md:73](), [CHANGELOG.md:161-165](), [CHANGELOG.md:306-312]()

---

## Sound Devices

All sound devices in `marty_core` generate audio data that is consumed by the frontend's sound interface. The core side produces samples or control signals; the frontend side (see page [4.4]()) handles mixing and playback via `rodio`.

Sound support is a compile-time feature flag. The `opl` feature flag controls whether OPL2 (Adlib) support is compiled in (see page [2.1]() for build flags).

**Sound device overview:**

```mermaid
graph TD
    subgraph "marty_core devices"
        PIT["PIT (8253)\ncrates/.../devices/pit/"]
        ADLIB["Adlib Card\ncrates/.../devices/adlib/"]
        SN["SN76489\ncrates/.../devices/sn76489/"]
        DSS["Disney Sound Source\ncrates/.../devices/dss/"]
        OPL3["opl3-rs crate\n(nuked-opl3 bindings)"]
    end
    subgraph "frontend (marty_frontend_common)"
        SI["SoundInterface"]
        SS["SoundSource"]
        ALC["AudioLatencyController"]
    end
    PIT -->|"channel 2 square wave"| SS
    ADLIB -->|"uses"| OPL3
    OPL3 -->|"OPL2 samples"| SS
    SN -->|"PSG samples"| SS
    DSS -->|"parallel DAC bytes"| SS
    SS --> SI
    SI --> ALC
```

Sources: [README.md:79-84](), [CHANGELOG.md:62-76]()

---

### PC Speaker

The PC Speaker is not an independent device. It is driven by **channel 2 of the 8253 PIT** (Programmable Interval Timer). The PIT generates a square wave whose frequency is set by the CPU writing a divisor to the PIT's channel 2 registers.

Some software (notably the demo *8088MPH*) uses rapid writes to the PIT speaker control bit in conjunction with PIT timing to produce PWM audio — pulse-width modulation that approximates digitized sound. The PIT's high-accuracy emulation (including counter write latency simulation added in v0.2.0) is critical to this working correctly.

The PIT is located at `crates/marty_core/src/devices/pit/`.

Sources: [README.md:80](), [CHANGELOG.md:503-505]()

---

### Adlib Music Card (OPL2)

The Adlib Music Card is MartyPC's first third-party device emulation — OPL2 synthesis is provided by the [nuked-opl3](https://github.com/nukeykt/Nuked-OPL3) library via Rust bindings in the [`opl3-rs`](https://github.com/dbalsom/opl3-rs) crate.

**Architecture:**
- The Adlib card registers I/O ports (typically `0x388`/`0x389`)
- Writes to these ports are forwarded to the `opl3-rs` interface
- The `opl3-rs` crate generates PCM audio samples at the configured sample rate
- Samples are delivered to the frontend's `SoundInterface`

**Performance note:** OPL2 emulation via nuked-opl3 is CPU-intensive. Fast host hardware is recommended.

The `opl` feature flag must be enabled at compile time to include this device (see page [2.1]()).

Sources: [README.md:81](), [CHANGELOG.md:63-67]()

---

### SN76489 (Programmable Sound Generator)

The SN76489 is the 3-voice sound chip found in the IBM PCjr and the Tandy 1000 line. It produces three square-wave tone channels and one noise channel.

**Integration:**
- Machines that include a PCjr or Tandy 1000 configuration **automatically** include the SN76489 — no explicit overlay is required.
- The SN76489 registers I/O port `0xC0` (PCjr) or `0xC0` (Tandy variant).

**Debug support:** A dedicated SN76489 debug window provides per-channel UV meters and oscilloscope views of waveform output — one of the more visually detailed debugger panels.

Sources: [README.md:82](), [CHANGELOG.md:68-71](), [CHANGELOG.md:131]()

---

### Disney Sound Source

The Disney Sound Source is a simple parallel-port DAC with a 16-sample FIFO buffer and a volume knob. It supports a limited but functional set of games (Disney titles, Wolfenstein 3D, Prince of Persia).

**Implementation:**
- Requires a parallel port adapter to be present in the machine configuration
- Monitors writes to the LPT data port
- The 16-sample FIFO is drained by the PIT; audio playback is synchronized with the PIT timer
- Samples are delivered to the frontend's `SoundSource`

Sources: [README.md:83](), [CHANGELOG.md:72-76]()

---

## Input Devices

Input devices in MartyPC occupy two layers: the hardware emulation layer in `marty_core` (this section) and the host event translation layer in the frontend (page [4.4]()).

**Input device chain overview:**

```mermaid
graph LR
    HOST["Host OS events\n(winit / egui)"]
    KBD_FE["Frontend keyboard handler\n(marty_frontend_common)"]
    MOUSE_FE["Frontend MouseState\n(marty_frontend_common)"]
    JOY_FE["GamepadInterface\n(marty_frontend_common)"]

    HOST --> KBD_FE
    HOST --> MOUSE_FE
    HOST --> JOY_FE

    KBD_FE -->|"scancodes"| PPI["PPI (8255)\ncrates/.../devices/ppi/"]
    PPI -->|"shift register"| KBD_CORE["Keyboard shift register\n(ModelF / Tandy / PCjr)"]
    MOUSE_FE -->|"delta x/y, buttons\nor light pen coords"| UART["8250 UART\ncrates/.../devices/serial/"]
    JOY_FE -->|"axis / button state"| GPORT["Game Port\ncrates/.../devices/game_port/"]
```

Sources: [README.md:99-103](), [CHANGELOG.md:443-450]()

---

### Keyboard

MartyPC performs **low-level emulation of a physical keyboard**, rather than directly forwarding OS key events.

**Keyboard types emulated:**

| Machine | Keyboard Type |
|---------|--------------|
| IBM PC/XT | Model F (83-key) |
| Tandy 1000 | Tandy keyboard |
| IBM PCjr | PCjr keyboard (NMI-based) |

**Hardware path:**
1. The frontend translates host key events into scan codes using configurable **layout translation files** (defined per key, supporting full macro sequences)
2. Scan codes are fed into the **8255 PPI** keyboard shift register emulation
3. The PPI serializes these to the CPU via IRQ 1

**PCjr keyboard:** The PCjr uses a different mechanism — pressing a key generates an **NMI** rather than a maskable interrupt. The PCjr keyboard scancode serializer is emulated in the PPI device.

**Typematic behavior:** Configurable typematic rate and delay are supported.

**International layouts:** Layout translation files use W3C key code names (e.g., `KeyA`, `ShiftLeft`), making them portable across operating systems. Initial files include US, UK, and Italian layouts.

Sources: [README.md:100](), [CHANGELOG.md:443-450](), [CHANGELOG.md:361-364]()

---

### Serial Mouse

The Microsoft serial mouse is emulated via the **8250 UART** device. The UART at `crates/marty_core/src/devices/serial/` generates serial mouse protocol bytes in response to mouse movement and button events.

**Configuration:** The serial mouse can be attached to any configured COM port.

**Light pen mode:** The `MouseCaptureMode` enum ([crates/marty_common/src/types/ui.rs:34-37]()) provides a `LightPen` variant. When the frontend is in light pen mode, mouse position coordinates are interpreted as light pen position rather than serial mouse deltas, and forwarded to the CGA or PCjr video device. The user can toggle this mode in the Input/Output menu.

```
MouseCaptureMode::Mouse    // default - drives 8250 UART serial mouse
MouseCaptureMode::LightPen // drives CGA/PCjr light pen register
```

**UART accuracy:** Substantial work on UART accuracy went into v0.2.2, which fixed PCjr boot errors and resolved issues with serial diagnostics.

Sources: [README.md:101](), [crates/marty_common/src/types/ui.rs:34-47](), [CHANGELOG.md:224-225]()

---

### Joystick / Game Port

The IBM Game Port adapter emulates two analog joysticks with two buttons each.

**How analog joystick emulation works:**

The real IBM Game Port works by charging capacitors and measuring the time until a threshold is reached. Each axis produces a timer count value. MartyPC emulates this by:
1. Mapping joystick axis values to equivalent timer counts
2. Responding to I/O port `0x201` reads with the appropriate timer and button state bits

**Input sources:**
- **Keyboard-based joystick**: Configurable keys (`joystick_keys` in the main config) control the axes and buttons. A hotkey (`JoyToggle`, default `Ctrl-F9`) enables/disables this.
- **Physical gamepad** (via `gilrs`): The frontend's `GamepadInterface` (page [4.4]()) maps physical controller axes and buttons to joystick state, which is then fed to the game port device.

**Auto-configuration:** PCjr and Tandy 1000 machines automatically include a game port. Other machines can add one via the `game_port` overlay.

Sources: [README.md:101-102](), [CHANGELOG.md:207-213]()

---

### Light Pen

A light pen is emulated for the **CGA card** and the **IBM PCjr**.

The CGA MC6845 CRTC contains a light pen latch register. When the emulated light pen fires, the current CRTC horizontal and vertical position is latched into the light pen registers, which the CPU can then read.

In MartyPC, the host mouse cursor position — when `MouseCaptureMode::LightPen` is active — is converted to a screen coordinate, which is used to compute the corresponding CRTC position and trigger the latch.

Sources: [README.md:103](), [crates/marty_common/src/types/ui.rs:34-47]()

---

## Device Registration Summary

All video, sound, and input devices register their I/O ports through the `IoDevice` trait's `port_list()` method (see page [3.3]()). The table below lists the primary I/O ranges used.

| Device | Primary I/O Range | IRQ | Notes |
|--------|------------------|-----|-------|
| CGA | `0x3D0`–`0x3DF` | — | MMIO: `0xB8000` |
| MDA | `0x3B0`–`0x3BF` | — | MMIO: `0xB0000` |
| EGA | `0x3C0`–`0x3CF`, `0x3D0`–`0x3DF` | 2 | MMIO: `0xA0000` |
| VGA | `0x3C0`–`0x3DF` | 2 | MMIO: `0xA0000` |
| TGA | various | — | Uses system RAM |
| Adlib | `0x388`–`0x389` | — | |
| SN76489 | `0xC0` | — | PCjr/Tandy |
| Disney Sound Source | LPT data port | — | Parallel port required |
| Game Port | `0x201` | — | |
| Serial (UART) | `0x3F8`–`0x3FF` (COM1) | 4 | Configurable |

Sources: [README.md:55-103](), [CHANGELOG.md:41-76]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs](crates/binaries/martypc_eframe/src/emulator/joystick_state.rs)
- [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](crates/binaries/martypc_eframe/src/emulator/mouse_state.rs)
- [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs](crates/binaries/martypc_eframe/src/emulator_builder/builder.rs)
- [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/timestep_update.rs](crates/binaries/martypc_eframe/src/timestep_update.rs)
- [crates/binaries/martypc_headless/src/lib.rs](crates/binaries/martypc_headless/src/lib.rs)
- [crates/lib/frontend/marty_config/src/lib.rs](crates/lib/frontend/marty_config/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/input.rs](crates/lib/frontend/marty_egui/src/menu/input.rs)
- [crates/lib/frontend/marty_egui_eframe/src/context.rs](crates/lib/frontend/marty_egui_eframe/src/context.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs](crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs)
- [crates/marty_core/src/devices/serial.rs](crates/marty_core/src/devices/serial.rs)

</details>



This page describes the overall architecture of the MartyPC frontend layer: how the emulator core is separated from presentation concerns, the role of shared frontend libraries, and how the primary `martypc_eframe` binary wires everything together. For narrower topics within the frontend, see the child pages:

- Emulator initialization details: see [Emulator Initialization](#4.1)
- Event loop and GUI events: see [Event Loop and GUI Events](#4.2)
- Display pipeline: see [Display Management](#4.3)
- Input and sound: see [Input and Sound](#4.4)
- Debug GUI components: see [GUI Components and Debugger](#4.5)
- Headless and alternative frontends: see [Headless and Alternative Frontends](#4.6)

For core emulation internals that the frontend calls into, see [Core Emulation](#3).

---

## Purpose and Scope

The frontend layer is responsible for everything that `marty_core` deliberately does not handle: windowing, rendering emulator output to the screen, user input, sound output, GUI widgets, and the initialization sequence that assembles a runnable emulator from configuration files, ROM images, and disk images. The core emulation (`marty_core`) exposes a `Machine` struct and does not import any frontend crate. All cross-boundary communication flows through types defined in `marty_frontend_common`.

---

## Three-Tier Crate Hierarchy

The workspace is organized into three tiers. All members are declared in [Cargo.toml:1-21]().

| Tier | Crates | Role |
|---|---|---|
| **Core** | `marty_core`, `marty_common` | Emulation, device models, CPU |
| **Frontend Libraries** | `marty_frontend_common`, `marty_config`, `marty_egui`, `marty_egui_common`, `marty_egui_wgpu`, `marty_display_common`, `marty_videocard_renderer`, `marty_scaler_wgpu`, `marty_scaler_glow`, `display_manager_wgpu`, `marty_web_helpers` | Shared abstractions, rendering pipeline, GUI widgets, config |
| **Binaries** | `martypc_eframe`, `martypc_headless`, `martypc_desktop_wgpu`, `martypc_web_player_wgpu`, `martypc_launcher` | Executable entry points |

The default workspace member (built by `cargo build` with no arguments) is `martypc_eframe`, the primary desktop binary.

Sources: [Cargo.toml:1-24]()

---

**Diagram: Workspace Crate Dependency Graph**

```mermaid
graph TB
    subgraph "Binaries"
        martypc_eframe["martypc_eframe (default)"]
        martypc_headless["martypc_headless"]
        martypc_web_player_wgpu["martypc_web_player_wgpu"]
        martypc_desktop_wgpu["martypc_desktop_wgpu"]
    end

    subgraph "Frontend Libraries"
        marty_frontend_common["marty_frontend_common"]
        marty_config["marty_config"]
        marty_egui["marty_egui"]
        marty_egui_common["marty_egui_common"]
        display_manager_wgpu["display_manager_wgpu"]
        marty_videocard_renderer["marty_videocard_renderer"]
        marty_scaler_wgpu["marty_scaler_wgpu"]
        marty_scaler_glow["marty_scaler_glow"]
        marty_web_helpers["marty_web_helpers"]
    end

    subgraph "Core"
        marty_core["marty_core"]
        marty_common["marty_common"]
    end

    martypc_eframe --> marty_config
    martypc_eframe --> marty_frontend_common
    martypc_eframe --> marty_egui
    martypc_eframe --> display_manager_wgpu
    martypc_eframe --> marty_core

    martypc_headless --> marty_config
    martypc_headless --> marty_frontend_common
    martypc_headless --> marty_core

    martypc_web_player_wgpu --> marty_config
    martypc_web_player_wgpu --> marty_frontend_common
    martypc_web_player_wgpu --> marty_web_helpers
    martypc_web_player_wgpu --> marty_core

    marty_config --> marty_frontend_common
    marty_config --> marty_core

    display_manager_wgpu --> marty_videocard_renderer
    display_manager_wgpu --> marty_scaler_wgpu
    display_manager_wgpu --> marty_scaler_glow
    display_manager_wgpu --> marty_frontend_common

    marty_egui --> marty_frontend_common
    marty_egui --> marty_core

    marty_frontend_common --> marty_common
    marty_core --> marty_common
```

Sources: [Cargo.toml:1-21](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:33-77](), [crates/binaries/martypc_eframe/src/timestep_update.rs:33-47]()

---

## Core / Frontend Separation

`marty_core` defines and implements the `Machine` struct, the CPU, bus, and all device emulations. It has no dependency on any windowing, rendering, or GUI library. The frontend communicates with the core exclusively through:

- `Machine::run(cycles, exec_control)` — advances emulation by the requested number of cycles
- `Machine::get_event()` — drains the machine event queue (`MachineEvent` enum)
- Direct accessors on `Machine` for CPU state, video card framebuffers, audio streams, and peripheral state (used by the GUI debugger windows)

The `marty_frontend_common` crate defines the shared manager types (`ResourceManager`, `RomManager`, `FloppyManager`, `VhdManager`, `CartridgeManager`, `MachineManager`, `TimestepManager`) and shared data types like `JoystickMapping`, `FrontendThreadEvent`, and `GuiContextOptions` that multiple frontends can use without duplicating code.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:61-74](), [crates/binaries/martypc_eframe/src/timestep_update.rs:36-43]()

---

## Configuration Layer: `marty_config`

The `marty_config` crate owns TOML configuration parsing. Its primary output is the `ConfigFileParams` struct, which is the authoritative configuration object consumed by `EmulatorBuilder`.

```
ConfigFileParams
├── emulator: Emulator         (basedir, paths, window defs, audio, media, backend)
├── machine: Machine           (config_name, cpu, input, disassembly options)
├── gui: Gui                   (theme, zoom, disabled flag)
├── validator: Validator       (type, trigger_address, trace_file)
└── tests: Tests               (test_mode, test ranges, validation flags)
```

On native targets, `read_config_file()` reads a TOML file then overlays command-line arguments (parsed by the `bpaf` library when the `use_bpaf` feature is enabled) via `ConfigFileParams::overlay()`. On `wasm32` targets, `read_config_string()` is used, and URL query parameters are parsed instead of CLI args.

Sources: [crates/lib/frontend/marty_config/src/lib.rs:364-511]()

---

## EmulatorBuilder: Initialization Pattern

The `EmulatorBuilder` struct in `crates/binaries/martypc_eframe/src/emulator_builder/builder.rs` implements the builder pattern and produces an `Emulator` instance. It is `async` to support both native (blocking via `pollster`) and web (non-blocking) targets.

**Initialization sequence inside `EmulatorBuilder::build()`:**

```mermaid
flowchart TD
    A["EmulatorBuilder::build()"] --> B["resolve_config() -> ConfigFileParams"]
    B --> C["SoundInterface::new() + open_device() + open_stream()"]
    C --> D["ResourceManager::from_config()"]
    D --> D2["resource_manager.load_manifest() (wasm only)"]
    D2 --> E["MachineManager::new() + load_configs()"]
    E --> F["RomManager::new() + load_defs() + scan() + resolve_rom_sets()"]
    F --> G["FloppyManager::new() + scan_resource()"]
    G --> G2["VhdManager::new() + CartridgeManager::new()"]
    G2 --> H["machine_manager.get_config_with_overlays()"]
    H --> I["rom_manager.create_manifest_async()"]
    I --> J["MachineBuilder::new().with_core_config()...build()"]
    J --> K["Emulator { machine, gui, gi, ... }"]
```

Key types created during this sequence:

| Type | Crate | Purpose |
|---|---|---|
| `ConfigFileParams` | `marty_config` | Parsed configuration |
| `ResourceManager` | `marty_frontend_common` | Path resolution, file scanning |
| `MachineManager` | `marty_frontend_common` | Loads machine TOML config files |
| `RomManager` | `marty_frontend_common` | Scans and resolves ROM sets |
| `FloppyManager` | `marty_frontend_common` | Scans floppy image directories |
| `VhdManager` | `marty_frontend_common` | Scans VHD image directories |
| `CartridgeManager` | `marty_frontend_common` | Scans cartridge directories |
| `SoundInterface` | `martypc_eframe` (feature-gated) | Rodio audio or null stub |
| `HotkeyManager` | `martypc_eframe` | Hotkey binding from config |
| `ExecutionControl` | `marty_core` | Shared CPU run/pause state |
| `MachineBuilder` | `marty_core` | Constructs the `Machine` |
| `Emulator` | `martypc_eframe` | Container for all runtime state |

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:115-760]()

---

## Runtime Architecture: The Update Loop

The primary eframe binary drives execution through `process_update()`, defined in `crates/binaries/martypc_eframe/src/timestep_update.rs`. This function is called from the eframe `App::update()` callback on every frame.

`process_update()` delegates to `TimestepManager::wm_update()` (from `marty_frontend_common`), which internally partitions work into three callback tiers:

| Callback tier | Approximate frequency | Work performed |
|---|---|---|
| Per-second | Once per second | Collect `MachinePerfStats` (MHz, cycle count, frame count) |
| Per-emulation-update | Multiple times per frame | `machine.run(cycles, exec_control)` — advances emulation |
| Per-frame | Once per frame | Mouse/gamepad dispatch, machine event draining, frame rendering, GUI update |

**Diagram: `process_update()` Data Flow**

```mermaid
flowchart TD
    eframe_update["eframe App::update()"] --> process_update["process_update(emu, dm, tm)"]
    process_update --> wm_update["TimestepManager::wm_update()"]

    wm_update --> per_sec["per-second: MachinePerfStats collection"]
    wm_update --> per_emu["per-emu-update: machine.run(cycles)"]
    wm_update --> per_frame["per-frame callbacks"]

    per_frame --> mouse_dispatch["mouse.update() or renderer.update_cursor()"]
    per_frame --> gamepad_poll["GamepadInterface::poll() -> GamePort events"]
    per_frame --> machine_events["machine.get_event() drain loop"]
    per_frame --> render_frame["render_frame() -> EFrameDisplayManager"]
    per_frame --> update_egui["update_egui() -> GuiState"]

    machine_events --> checkpoint["MachineEvent::CheckpointHit -> toast"]
    machine_events --> reset["MachineEvent::Reset -> reload ROMs"]
```

Sources: [crates/binaries/martypc_eframe/src/timestep_update.rs:50-290]()

---

## GUI Layer: `marty_egui` and `GuiRenderContext`

The GUI is built with `egui` through the `marty_egui` library crate. The top-level GUI state object is `GuiState` (defined in `marty_egui::state`). It owns the menu bar, all debug/viewer windows, and an internal event queue.

`GuiRenderContext` (in `crates/lib/frontend/marty_egui_eframe/src/context.rs`) wraps an `egui::Context` and drives the render pass by calling:

- `egui::TopBottomPanel` → `state.show_menu(ui)`
- `state.show_windows(&ctx)` — all floating debug windows
- `egui::CentralPanel` — the main display area (either a widget or background)

Theme selection (via `MartyGuiTheme`) is applied separately to the menu bar and main panel via `GuiTheme::visuals()`.

**Diagram: GUI Rendering Structure**

```mermaid
flowchart TD
    GuiRenderContext_show["GuiRenderContext::show()"] --> top_panel["TopBottomPanel (menu bar)"]
    GuiRenderContext_show --> windows["state.show_windows(&ctx)"]
    GuiRenderContext_show --> window_render["window_render callback (display widget)"]
    GuiRenderContext_show --> central_panel["CentralPanel (main panel)"]

    top_panel --> show_menu["GuiState::show_menu(ui)"]
    windows --> debug_windows["CPU viewer, Memory viewer, Disassembly, etc."]
    central_panel --> main_panel_render["main_panel_render callback"]

    show_menu --> input_menu["show_input_menu()"]
    show_menu --> sound_menu["show_sound_menu()"]
    show_menu --> media_menu["show_media_menu()"]
    show_menu --> debug_menu["show_debug_menu()"]
```

Sources: [crates/lib/frontend/marty_egui_eframe/src/context.rs:43-198](), [crates/lib/frontend/marty_egui/src/menu/input.rs:32-293]()

---

## Event-Driven Communication: `GuiEvent`

User actions in the GUI are not applied immediately. Instead, `GuiState` accumulates events in an internal `event_queue` using the `GuiEvent` enum. After each frame, the frontend drains this queue and calls `handle_egui_event()` (from the eframe binary), which dispatches each event to the appropriate subsystem.

Common event categories in the `GuiEvent` enum include:

| Event variant (representative) | Effect |
|---|---|
| `VariableChanged(GuiVariableContext, GuiVariable)` | Updates emulator or GUI settings |
| `BridgeSerialPort(port_id, host_port_name, host_id)` | Connects guest serial port to host serial port |
| `ClearKeyboard` | Resets emulated keyboard state |
| `GamepadMapping` (via `GuiEnum::GamepadMapping`) | Updates joystick-to-gamepad slot mapping |

The `GuiVariable` enum wraps typed values (`GuiEnum`, `GuiFloat`, `bool`) and `GuiVariableContext` scopes them (e.g., `GuiVariableContext::Global` vs. `GuiVariableContext::SerialPort(id)`).

Sources: [crates/lib/frontend/marty_egui/src/menu/input.rs:27-293]()

---

## Input Handling

### Keyboard and Mouse

- `KeyboardData` (in `crates/binaries/martypc_eframe/src/emulator/keyboard_state.rs`) tracks modifier state and current pressed keys.
- `MouseState` (in `crates/binaries/martypc_eframe/src/emulator/mouse_state.rs`) accumulates per-frame delta X/Y, button pressed/released events, and capture state. Its `reset()` method is called after each frame's mouse data is forwarded to the emulated mouse device or the light-pen renderer.
- Mouse can operate in two modes controlled by `MouseCaptureMode`: `Mouse` (standard delta forwarding) or `LightPen` (forwarded to the video renderer as cursor position).

### Gamepad / Joystick

The `GamepadInterface` type has two concrete implementations selected at compile time by the `use_gilrs` feature flag:

| Feature | Implementation file | Backing library |
|---|---|---|
| `use_gilrs` enabled | `crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs` | `gilrs` crate |
| `use_gilrs` disabled | `crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs` | none |

Both implementations present the same interface: `poll()`, `mapping()`, `set_mapping()`, `is_joykey()`, `joykey_mapping()`, and `toggle_joykeys()`.

The `JoystickMapping` enum (in `crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs`) has two variants:
- `JoystickMapping::JoyKeys` — keyboard keys simulate joystick axes (via `JoystickState`)
- `JoystickMapping::Gamepad(GamepadId)` — a physical gamepad is mapped to a joystick slot

**Diagram: Gamepad/Joystick Dispatch**

```mermaid
flowchart TD
    gilrs_or_null["GamepadInterface (gilrs or null)"] --> poll["poll() -> Vec<GamepadEvent>"]
    poll --> connected["GamepadEvent::Connected -> update GuiState gamepads"]
    poll --> disconnected["GamepadEvent::Disconnected -> clear mapping slot"]
    poll --> gilrs_event["GamepadEvent::Event(gilrs::Event)"]

    gilrs_event --> select_id["gi.select_id(id) -> joystick slot index"]
    select_id --> axis_changed["AxisChanged -> gameport.set_stick_pos()"]
    select_id --> btn_pressed["ButtonPressed -> gameport.set_button()"]
    select_id --> btn_released["ButtonReleased -> gameport.set_button()"]

    JoystickState["JoystickState (keyboard joykeys)"] --> joy_xy["get_xy() -> (f64, f64)"]
    joy_xy --> gameport2["gameport.set_stick_pos()"]
```

Sources: [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs:36-256](), [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs:33-137](), [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs:28-45](), [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs:1-47](), [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs:1-57](), [crates/binaries/martypc_eframe/src/timestep_update.rs:131-243]()

---

## Sound Interface

Sound is initialized early in `EmulatorBuilder::build()` because web browsers restrict audio context creation to user-gesture events. The `SoundInterface` type is resolved at compile time:

- With the `sound` feature: a `rodio`-backed implementation opens a real audio device and stream.
- Without the `sound` feature: a null stub is used with the same API surface.

After initialization, `SoundInterface::config()` returns audio parameters consumed by `marty_core` to configure audio sample rates for emulated sound devices.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:310-337]()

---

## Feature Flags Affecting Frontend Behavior

| Feature flag | Effect |
|---|---|
| `use_wgpu` | Enables wgpu-backed rendering and display manager |
| `use_glow` | Enables OpenGL (glow) backend |
| `sound` | Enables rodio audio output |
| `use_gilrs` | Enables gilrs gamepad library |
| `use_serialport` | Enables serial port bridging to host |
| `use_bpaf` | Enables command-line argument parsing via bpaf |
| `ega`, `vga` | Enable EGA/VGA video card emulation in core |
| `cpu_validator`, `arduino_validator` | Enable CPU validation infrastructure |
| `win7` | Windows 7 compatibility mode |

Sources: [Cargo.toml:32-70](), [CHANGELOG.md:21-38]()

---

## Alternative Frontends

Beyond `martypc_eframe`, the workspace contains additional binaries targeting different use cases:

| Binary | Crate path | Purpose |
|---|---|---|
| `martypc_headless` | `crates/binaries/martypc_headless` | No GUI; used for benchmarks, CPU tests, and fuzzing |
| `martypc_desktop_wgpu` | `crates/binaries/martypc_desktop_wgpu` | Earlier wgpu-native desktop frontend |
| `martypc_web_player_wgpu` | `crates/binaries/martypc_web_player_wgpu` | WebAssembly target using wgpu |
| `martypc_launcher` | `crates/binaries/martypc_launcher` | Minimal launcher helper |

The headless frontend (`crates/binaries/martypc_headless/src/lib.rs`) runs the same initialization sequence as the eframe frontend (ResourceManager, RomManager, MachineManager, MachineBuilder) but omits all display, GUI, and sound initialization. Its `run()` function dispatches to `run_benchmark()`, `run_headless()`, `run_gentests()`, `run_runtests()`, or `run_fuzzer()` depending on the configuration. See [Headless and Alternative Frontends](#4.6) for more detail.

Sources: [crates/binaries/martypc_headless/src/lib.rs:29-270](), [Cargo.toml:16-20]()

---

# Page: Emulator Initialization

# Emulator Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs](crates/binaries/martypc_eframe/src/emulator/joystick_state.rs)
- [crates/binaries/martypc_eframe/src/emulator/mod.rs](crates/binaries/martypc_eframe/src/emulator/mod.rs)
- [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](crates/binaries/martypc_eframe/src/emulator/mouse_state.rs)
- [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs](crates/binaries/martypc_eframe/src/emulator_builder/builder.rs)
- [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/timestep_update.rs](crates/binaries/martypc_eframe/src/timestep_update.rs)
- [crates/binaries/martypc_headless/src/lib.rs](crates/binaries/martypc_headless/src/lib.rs)
- [crates/lib/frontend/display_manager_eframe/src/lib.rs](crates/lib/frontend/display_manager_eframe/src/lib.rs)
- [crates/lib/frontend/marty_config/src/lib.rs](crates/lib/frontend/marty_config/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/input.rs](crates/lib/frontend/marty_egui/src/menu/input.rs)
- [crates/lib/frontend/marty_egui/src/windows/data_visualizer.rs](crates/lib/frontend/marty_egui/src/windows/data_visualizer.rs)
- [crates/lib/frontend/marty_egui_eframe/src/context.rs](crates/lib/frontend/marty_egui_eframe/src/context.rs)
- [crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs](crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs)
- [crates/lib/frontend/marty_frontend_common/src/vhd_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/vhd_manager/mod.rs)
- [crates/marty_common/src/path/mod.rs](crates/marty_common/src/path/mod.rs)
- [crates/marty_core/src/devices/serial.rs](crates/marty_core/src/devices/serial.rs)
- [crates/marty_core/src/file_util.rs](crates/marty_core/src/file_util.rs)

</details>



## Purpose and Scope

This page documents the initialization sequence for the `martypc_eframe` frontend, specifically the `EmulatorBuilder` pattern implemented in `crates/binaries/martypc_eframe/src/emulator_builder/builder.rs`. It covers configuration loading, resource path setup, ROM scanning and resolution, media manager initialization, and the `MachineBuilder` sequence that produces a running `Machine` instance wrapped in the frontend `Emulator` struct.

This page focuses on startup only — how all subsystems are assembled before the event loop begins. For the event loop and GUI event handling, see [4.2](#4.2). For the internal organization of `Machine` and `BusInterface`, see [3.2](#3.2). For the configuration file schema reference, see [2.2](#2.2) and [2.3](#2.3).

---

## Overview

`EmulatorBuilder` accumulates options via a fluent method chain, then executes an `async build()` function that performs all initialization in a fixed sequence, returning an `Emulator` on success or an `EmuBuilderError` on failure. The `Emulator` struct it produces is the "god object" for the eframe frontend — it holds every subsystem the event loop needs to operate.

**Relationship between builder, output, and core**

```mermaid
flowchart LR
    subgraph "martypc_eframe"
        EB["EmulatorBuilder\n(builder.rs)"]
        E["Emulator\n(emulator/mod.rs)"]
    end
    subgraph "marty_frontend_common"
        RM["ResourceManager"]
        ROM["RomManager"]
        FM["FloppyManager"]
        VHD["VhdManager"]
        CM["CartridgeManager"]
        MM["MachineManager"]
    end
    subgraph "marty_config"
        CFP["ConfigFileParams"]
    end
    subgraph "marty_core"
        MB["MachineBuilder"]
        M["Machine"]
    end
    subgraph "marty_egui"
        GS["GuiState"]
    end

    EB -- "resolve_config()" --> CFP
    CFP --> RM
    RM --> MM
    RM --> ROM
    RM --> FM
    RM --> VHD
    RM --> CM
    ROM -- "MachineRomManifest" --> MB
    MM -- "MachineConfigFile" --> MB
    CFP --> MB
    MB -- "build()" --> M
    EB -- "returns" --> E
    E --> M
    E --> GS
    E --> RM
    E --> ROM
    E --> FM
    E --> VHD
    E --> CM
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:1-910](), [crates/binaries/martypc_eframe/src/emulator/mod.rs:91-114]()

---

## EmulatorBuilder

`EmulatorBuilder` is defined in [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:122-140]().

### Builder Fields

| Field | Type | Purpose |
|---|---|---|
| `platform` | `BuildPlatform` | `Native` or `Web` |
| `toml_config_path` | `Option<PathBuf>` | Path to `martypc.toml` (native) |
| `toml_config_url` | `Option<Url>` | URL to config TOML (web) |
| `toml_manifest_url` | `Option<Url>` | URL to file manifest (web) |
| `base_url` | `Option<Url>` | Base URL for resource fetching (web) |
| `enable_floppy_manager` | `bool` | Initialize `FloppyManager` |
| `enable_vhd_manager` | `bool` | Initialize `VhdManager` |
| `enable_cart_manager` | `bool` | Initialize `CartridgeManager` |
| `enable_sound` | `bool` | Open audio device |
| `enable_gui` | `bool` | Render egui GUI (stored in `EmuFlags`) |

Methods follow the fluent pattern and return `Self`. `build()` is `async` and accepts `stdout`/`stderr` writers for startup logging.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:115-214]()

---

## Full Initialization Sequence

`build()` runs at [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:298-909]():

**`EmulatorBuilder::build()` step sequence**

```mermaid
flowchart TD
    A["resolve_config()"] --> B["SoundInterface::new()\nopen_device() + open_stream()"]
    B --> C["ResourceManager::from_config()\n(basedir + paths)"]
    C --> D["load_manifest() — web only"]
    D --> E["mount_overlay() — if virtual_fs set"]
    E --> F["MachineManager::new()\nload_configs()"]
    F --> G["Resolve config_name\n+ config_overlays\n(benchmark override if active)"]
    G --> H["RomManager::new(prefer_oem)\nload_defs()"]
    H --> I["get_config_with_overlays()"]
    I --> J["machine_config_file\n.get_rom_requirements()"]
    J --> K["rom_manager.scan()\nresolve_rom_sets()"]
    K --> L["resolve_requirements\n(required, optional, override)"]
    L --> M["create_manifest_async()"]
    M --> N["FloppyManager::new()\nset_extensions()\nscan_resource() + scan_autofloppy()"]
    N --> O["VhdManager::new()\nscan_resource()"]
    O --> P["CartridgeManager::new()\nscan_resource()"]
    P --> Q["serialport::available_ports()\n— if use_serialport"]
    Q --> R["HotkeyManager::new()\nadd_hotkeys()"]
    R --> S["ExecutionControl::new()\nwrap in Rc<RefCell<>>"]
    S --> T["KeyboardData::new()\nMouseState::new()\nJoystickState::new()"]
    T --> U["MachineBuilder::new()\n... .build()"]
    U --> V["machine.get_sound_sources()\nsi.add_source() for each"]
    V --> W["GamepadInterface::new()"]
    W --> X["crossbeam_channel::unbounded()"]
    X --> Y["GuiState::new()"]
    Y --> Z["Populate GUI state\n(drives, HDDs, serial ports, paths)\ngui.initialize()"]
    Z --> AA["Return Emulator"]
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:298-909]()

---

## Phase 1: Configuration Loading

`resolve_config()` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:221-280]() dispatches on whether a file path or URL was set. Exactly one must be set.

- **Native**: calls `marty_config::read_config_file()`, which reads the TOML from disk and overlays parsed `bpaf` command-line arguments (when the `use_bpaf` feature is active).
- **Web**: fetches via `marty_web_helpers::fetch_file()` and calls `marty_config::read_config_string()`, overlaying URL query parameters.

The result is a `ConfigFileParams` [crates/lib/frontend/marty_config/src/lib.rs:365-371]().

### `ConfigFileParams` Top-Level Sections

| Field | Type | Key contents |
|---|---|---|
| `emulator` | `Emulator` | `basedir`, `paths`, `audio`, `media`, `input`, `window`, `benchmark`, `benchmark_mode` |
| `machine` | `Machine` | `config_name`, `config_overlays`, `prefer_oem`, `cpu`, `input`, `pit_phase` |
| `gui` | `Gui` | `disabled`, `theme`, `menu_theme`, `zoom` |
| `validator` | `Validator` | `vtype`, `trigger_address`, `trace_file` |
| `tests` | `Tests` | CPU test and fuzzer parameters |

Command-line arguments are merged via `ConfigFileParams::overlay()` [crates/lib/frontend/marty_config/src/lib.rs:374-510](), which applies them with higher priority than the TOML file values.

Sources: [crates/lib/frontend/marty_config/src/lib.rs:365-510]()

---

## Phase 2: Sound Initialization

Sound is opened early [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:308-337]() because web browsers require audio context creation within a user-gesture event handler.

If `enable_sound || config.emulator.audio.enabled`:

1. `SoundInterface::new(enabled)` constructs the interface.
2. `open_device()` is called; failure returns `EmuBuilderError::AudioDeviceError`.
3. `open_stream()` is called; failure returns `EmuBuilderError::AudioStreamError`.
4. `sound_player.config()` captures the `SoundConfig` to pass later to `MachineBuilder`.

After `Machine` is built, sound sources are registered:

```
let sound_sources = machine.get_sound_sources();
for source in sound_sources {
    si.add_source(source);
}
si.set_volume(0, Some(0.25), None);  // PC Speaker defaults to 25%
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:308-337](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:719-740]()

---

## Phase 3: ResourceManager

`ResourceManager::from_config(basedir, paths)` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:350-356]() constructs the resource manager from the config's `basedir` and `paths` entries.

The `ResourceManager` provides a named path abstraction. Media managers and the ROM manager use named resource keys to locate files:

| Resource name | Used by |
|---|---|
| `"rom"` | `RomManager::scan()` |
| `"romdef"` | `RomManager::load_defs()` |
| `"floppy"` | `FloppyManager::scan_resource()` |
| `"autofloppy"` | `FloppyManager::scan_autofloppy()` |
| `"hdd"` | `VhdManager::scan_resource()` |
| `"cartridge"` | `CartridgeManager::scan_resource()` |
| `"keyboard_layout"` | Keyboard layout TOML loading |
| `"trace"` | CPU trace and disassembly log paths |

For web builds, `resource_manager.load_manifest()` loads a file manifest from a URL before any resource enumeration occurs. If `config.emulator.virtual_fs` points to an archive, `mount_overlay()` is called to layer it over the base paths.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:348-396]()

---

## Phase 4: MachineManager and Config Resolution

`MachineManager::new()` + `load_configs(&mut resource_manager)` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:397-403]() scans the resource manager for machine configuration TOML files.

The active machine configuration name is taken from `config.machine.config_name`. When `config.emulator.benchmark_mode` is true, `config.emulator.benchmark.config_name` overrides it instead, enabling reproducible benchmark configurations.

`machine_manager.get_config_with_overlays(name, overlays)` merges the base machine config with any overlay files named in `config.machine.config_overlays`, returning a `MachineConfigFile`.

Two diagnostic exit modes are supported:
- `--machinescan`: prints all discovered machine names and their ROM requirements, then exits.
- `--romscan`: prints ROM candidate and set statistics (can be combined with `--machinescan`), then exits.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:397-468]()

---

## Phase 5: ROM Management

**ROM resolution pipeline**

```mermaid
flowchart LR
    TOML["ROM definition TOMLs\nromdef resource\nRomSetDefinition[]"] --> LD["RomManager\n::load_defs()"]
    FILES["ROM binary files\nrom resource"] --> SC["RomManager\n::scan()"]
    LD --> RRS["resolve_rom_sets()\nbuild rom_sets_complete\nHashSet"]
    SC --> RRS
    MCONF["MachineConfigFile\n.get_rom_requirements()"] --> RR["resolve_requirements\n(required_features,\noptional_features,\nspecified_rom_set)"]
    RRS -- "rom_sets_by_feature\nHashMap" --> RR
    RR --> CMA["create_manifest_async()\nload ROM data"]
    CMA --> MRM["MachineRomManifest\n→ MachineBuilder"]
```

### ROM Manager Steps

| Step | Method | Purpose |
|---|---|---|
| 1 | `RomManager::new(prefer_oem)` | Create manager; `prefer_oem` adds 100 to OEM set priority during sort |
| 2 | `load_defs(&mut rm)` | Parse each `.toml` under `romdef`, populate `rom_defs` and `rom_sets_by_feature` |
| 3 | `get_rom_requirements(custom_roms)` | Ask the machine config for `(required_features, optional_features)` string vectors |
| 4 | `scan(&mut rm)` | MD5-hash every file under `rom`, populate `rom_candidates` HashMap |
| 5 | `resolve_rom_sets()` | Walk `rom_defs`, mark sets as complete in `rom_sets_complete` if all files are present |
| 6 | `resolve_requirements(req, opt, override)` | For each required feature, pick the highest-priority complete set from `rom_sets_by_feature` |
| 7 | `create_manifest_async(sets, &mut rm)` | Load ROM binary data and assemble `MachineRomManifest` |

The `prefer_oem` flag is set from `config.machine.prefer_oem` and causes ROM sets tagged `oem = true` (or `oem_for` matching the feature) to sort above non-OEM sets of the same feature [crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs:261-306]().

Sources: [crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs:195-550](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:470-552]()

---

## Phase 6: Media Managers

### FloppyManager

[crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:554-582]()

1. Extension list built by merging `config.emulator.media.raw_sector_image_extensions` with `supported_floppy_extensions()` from `marty_core` (the fluxfox-supported formats).
2. `floppy_manager.set_extensions(Some(floppy_extensions))` registers the list.
3. `scan_resource(&mut rm)` indexes all files under the `"floppy"` resource.
4. `scan_autofloppy(&mut rm)` indexes files under `"autofloppy"` for auto-mount candidates.

### VhdManager

[crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:584-588]()

`scan_resource(&mut rm)` indexes `.vhd` files under the `"hdd"` resource into `image_vec` and `image_map`. VHD data is not loaded at this stage — paths are enumerated for later use via `load_vhd_file_by_name()` or `load_vhd_file_by_path()`.

### CartridgeManager

[crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:590-594]()

`scan_resource(&mut rm)` indexes cartridge images under the `"cartridge"` resource.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:554-594](), [crates/lib/frontend/marty_frontend_common/src/vhd_manager/mod.rs:103-148]()

---

## Phase 7: Input State and Hotkeys

[crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:623-645]()

| Struct | Constructor | Config Source |
|---|---|---|
| `HotkeyManager` | `HotkeyManager::new()` + `add_hotkeys()` | `config.emulator.input.hotkeys` |
| `ExecutionControl` | `ExecutionControl::new()` in `Rc<RefCell<>>` | `cpu_autostart` → `set_state(ExecutionState::Running)` |
| `KeyboardData` | `KeyboardData::new()` | — |
| `MouseState` | `MouseState::new(reverse_mouse_buttons)` | `config.emulator.input.reverse_mouse_buttons` |
| `JoystickState` | `JoystickState::new(joystick_keys)` | `config.emulator.input.joystick_keys` |
| `Counter` | `Counter::new()` | — |

`ExecutionControl` is shared via `Rc<RefCell<>>` between `Emulator` and `GuiState` so the GUI's control widget can change CPU run state without going through an event.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:623-645](), [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](), [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs]()

---

## Phase 8: MachineBuilder

`MachineBuilder` (from `marty_core::machine`) is the core's own builder. It is assembled at [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:699-717]():

```
MachineBuilder::new()
    .with_core_config(Box::new(&config))       // ConfigFileParams
    .with_machine_config(&machine_config)       // converted MachineConfiguration
    .with_roms(rom_manifest)                    // MachineRomManifest
    .with_trace_mode(trace_mode)
    .with_trace_log(trace_file_path)
    .with_keyboard_layout(kb_layout)            // loaded TOML string
    .with_listing_file(disassembly_file_path)
    [.with_sound_config(sound_config)]          // if `sound` feature enabled
    .build()                                    // → Machine
```

`machine_config` is produced by `machine_config_file.to_machine_config()` with `config.machine.input.controller_layout` overlaid. The keyboard layout string (e.g., `"US"`) is resolved from `config.machine.input.keyboard_layout` or the machine config's keyboard section, then looked up as `keyboard_US.toml` under the `"keyboard_layout"` resource and loaded as a string.

Trace and disassembly log paths are constructed relative to the `"trace"` named resource path.

For the internals of `MachineBuilder::build()`, see [3.2](#3.2).

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:647-717]()

---

## Phase 9: GUI State Population

`GuiState::new(exec_control.clone(), sender.clone(), render_callback)` creates the GUI state, sharing the `ExecutionControl` reference [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:766-768]().

The newly-built `Machine` is then queried to populate GUI:

| Machine Query | GUI Call | Effect |
|---|---|---|
| `bus().enumerate_serial_ports()` | `gui.set_serial_ports()` | Populates serial port menu entries |
| `bus().floppy_drive_ct()` + `fdc.drive(i).get_type()` | `gui.set_floppy_drives()` | Registers drive types for disk menus |
| `bus().hdd_ct()` | `gui.set_hdds()` | Registers hard disk count |
| `bus().cart_ct()` | `gui.set_cart_slots()` | Registers cartridge slot count |
| `resource_manager.resource_path("floppy")` | `gui.set_paths()` | Default path for Save As dialogs |
| `floppy_manager.get_autofloppy_paths()` | `gui.set_autofloppy_paths()` | Auto-mount path list (native only) |
| — | `gui.initialize()` | Emits initial GUI events |

When the `use_serialport` feature is enabled, `serialport::available_ports()` enumerates host serial ports. Any `config.emulator.serial_bridge` connections are applied by calling `serial_controller.bridge_port()` for each configured connection. The GUI state is updated with `gui.set_option_enum(GuiEnum::SerialPortBridge(...))` for each successfully bridged port.

A `crossbeam_channel::unbounded()` channel provides `FrontendThreadEvent<Arc<DiskImage>>` communication between the background file-open worker and the event loop. Both `sender` and `receiver` are stored in `Emulator`.

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:758-876]()

---

## The Emulator Struct

**`Emulator` struct composition and crate origins**

```mermaid
classDiagram
    class Emulator {
        +rm: ResourceManager
        +romm: RomManager
        +romsets: Vec~String~
        +config: ConfigFileParams
        +machine: Machine
        +machine_events: Vec~MachineEvent~
        +exec_control: Rc~RefCell~ExecutionControl~~
        +mouse_data: MouseState
        +joy_data: JoystickState
        +kb_data: KeyboardData
        +stat_counter: Counter
        +gui: GuiState
        +floppy_manager: FloppyManager
        +vhd_manager: VhdManager
        +cart_manager: CartridgeManager
        +flags: EmuFlags
        +perf: PerfSnapshot
        +hkm: HotkeyManager
        +si: Option~SoundInterface~
        +gi: GamepadInterface
        +sender: Sender
        +receiver: Receiver
    }
    class Machine {
        <<marty_core>>
    }
    class ExecutionControl {
        <<marty_core>>
    }
    class ConfigFileParams {
        <<marty_config>>
    }
    class GuiState {
        <<marty_egui>>
    }
    class ResourceManager {
        <<marty_frontend_common>>
    }
    class RomManager {
        <<marty_frontend_common>>
    }
    class FloppyManager {
        <<marty_frontend_common>>
    }
    class VhdManager {
        <<marty_frontend_common>>
    }
    class CartridgeManager {
        <<marty_frontend_common>>
    }
    Emulator --> Machine
    Emulator --> ExecutionControl
    Emulator --> ConfigFileParams
    Emulator --> GuiState
    Emulator --> ResourceManager
    Emulator --> RomManager
    Emulator --> FloppyManager
    Emulator --> VhdManager
    Emulator --> CartridgeManager
```

Sources: [crates/binaries/martypc_eframe/src/emulator/mod.rs:76-114]()

### Post-Build Initialization

After `build()` returns, the eframe frontend calls `emulator.apply_config()` [crates/binaries/martypc_eframe/src/emulator/mod.rs:124-269]() to apply settings that require both `Machine` and `GuiState`:

- Machine power-on state (`auto_poweron`)
- CPU options: `OffRailsDetection`, `EnableServiceInterrupt`, `EnableWaitStates`, `InstructionHistory`, `TraceLoggingEnabled`
- PIT phase offset
- Debug mode window configuration
- Scaler preset and mode lists in GUI
- Loading a raw binary (`run_bin`) if specified in config

Floppy and VHD mounting (`mount_floppies()`, `mount_vhds()`) is also performed at this stage, after `apply_config()`.

Sources: [crates/binaries/martypc_eframe/src/emulator/mod.rs:124-387]()

---

## Error Handling

`EmuBuilderError` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:83-113]() covers all failure modes in `build()`:

| Variant | Cause |
|---|---|
| `ConfigNotFound(String)` | Config TOML file does not exist at specified path |
| `ConfigIOError(String, String)` | IO error reading config file |
| `ConfigParseError(String, String)` | TOML parse failure |
| `UnsupportedPlatform(String)` | Feature unavailable on target (e.g., URL config on native) |
| `AudioDeviceError(String)` | Could not open audio device |
| `AudioStreamError(String)` | Could not open audio stream |
| `ValidatorNotSpecified` | `cpu_validator` feature compiled in but no `vtype` set in config |
| `NoResourcePaths` | `ResourceManager` resolved zero paths after configuration |
| `ResourceError(String)` | Error scanning resource directories |
| `MachineConfigError(String)` | Error loading or parsing machine config TOML files |
| `BadMachineConfig(String)` | No machine config found matching `config_name` |

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:83-113]()

---

## Platform Differences

| Aspect | Native | Web (wasm32) |
|---|---|---|
| Config source | `toml_config_path` → `read_config_file()` | `toml_config_url` → `fetch_file()` |
| Argument overlay | `bpaf` command-line parsing | URL query parameter parsing |
| File manifest | Not used | `load_manifest(manifest_url)` required |
| Virtual FS | Optional overlay archive | Optional overlay archive |
| Floppy auto-mount | Direct file I/O in `mount_floppies()` | Web worker async dispatch via `file_open::open_file()` |
| `autofloppy` paths in GUI | Set via `gui.set_autofloppy_paths()` | Skipped (`#[cfg(not(target_arch = "wasm32"))]`) |
| Host serial ports | Enumerated via `serialport::available_ports()` | Feature unavailable |

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:221-280](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:596-615](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:869-873]()

---

# Page: Event Loop and GUI Events

# Event Loop and GUI Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs](crates/binaries/martypc_eframe/src/event_loop/egui_events.rs)
- [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs](crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs)
- [crates/binaries/martypc_eframe/src/lib.rs](crates/binaries/martypc_eframe/src/lib.rs)
- [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs](crates/binaries/martypc_eframe/src/sound/rodio_interface.rs)
- [crates/lib/backend/display_backend_trait/src/lib.rs](crates/lib/backend/display_backend_trait/src/lib.rs)
- [crates/lib/frontend/display_manager_eframe/src/builder.rs](crates/lib/frontend/display_manager_eframe/src/builder.rs)
- [crates/lib/frontend/marty_egui/src/windows/floppy_viewer.rs](crates/lib/frontend/marty_egui/src/windows/floppy_viewer.rs)
- [crates/lib/frontend/marty_frontend_common/src/lib.rs](crates/lib/frontend/marty_frontend_common/src/lib.rs)
- [crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/resource_manager/mod.rs)
- [crates/lib/frontend/marty_frontend_common/src/thread_events.rs](crates/lib/frontend/marty_frontend_common/src/thread_events.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/window.rs](crates/lib/frontend/marty_frontend_common/src/types/window.rs)
- [crates/marty_core/src/devices/floppy_drive.rs](crates/marty_core/src/devices/floppy_drive.rs)
- [crates/marty_core/src/lib.rs](crates/marty_core/src/lib.rs)

</details>



## Purpose and Scope

This page describes how the `martypc_eframe` frontend processes events each frame: the `eframe` update cycle, the `GuiEvent` dispatch mechanism, the `GuiVariable`/`GuiVariableContext` settings model, winit keyboard translation, hotkey processing, and the `FrontendThreadEvent` channel used for asynchronous file operations.

This page focuses on **event routing and handling** within the eframe frontend binary. For display target management and rendering, see [Display Management (4.3)](#4.3). For sound and input device abstraction, see [Input and Sound (4.4)](#4.4). For GUI debug windows and viewer controls, see [GUI Components and Debugger (4.5)](#4.5).

---

## Overview

The eframe frontend processes three distinct categories of events each frame:

| Category | Source | Handler |
|---|---|---|
| GUI events | `marty_egui` widget interactions (menus, buttons) | `handle_egui_event()` |
| Platform keyboard events | winit `KeyEvent` | `handle_winit_key_event()`, `process_hotkeys()`, `process_joykeys()` |
| Async thread events | crossbeam channel (file dialogs, async loads) | per-variant dispatch on `FrontendThreadEvent` |

The `Emulator` struct (defined in `crates/binaries/martypc_eframe/src/emulator.rs`) is the central state object passed mutably into every handler. It holds `machine`, `gui`, all managers (`rm`, `floppy_manager`, `vhd_manager`, `cart_manager`), sound (`si`), input state (`kb_data`, `mouse_data`, `joy_data`), the hotkey manager (`hkm`), and the crossbeam `sender`/`receiver` pair.

**Event Loop Architecture**

```mermaid
flowchart TD
    A["eframe App::update()"] --> B["drain FrontendThreadEvent receiver"]
    A --> C["egui render pass / GuiEventQueue drain"]
    A --> D["winit raw input handler"]
    A --> E["TimestepManager advance"]

    B --> F["per-variant dispatch on FrontendThreadEvent"]
    C --> G["handle_egui_event(emu, dm, tm, tmu, event)"]
    D --> H["handle_winit_key_event(emu, dm, ctx, wid, key_event, gui_has_focus)"]

    G --> M["machine / display / media state"]
    H --> I["process_hotkeys(emu, dm, ctx, keycode, pressed, gui_focus)"]
    H --> J["process_joykeys(emu, keycode, pressed, controller)"]
    H --> K["machine.key_press() / machine.key_release()"]

    I --> M
    J --> M
    K --> M

    F --> N["FloppyImageLoadComplete -> fdc.load_image_from()"]
    F --> O["QuitRequested -> ctx.send_viewport_cmd(Close)"]
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:73-79](), [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:67-74](), [crates/lib/frontend/marty_frontend_common/src/thread_events.rs:98-124]()

---

## `GuiEvent` and `handle_egui_event`

The `GuiEvent` enum is defined in the `marty_egui` crate and imported into the eframe binary. All UI actions from menus and controls produce `GuiEvent` values that are queued on a `GuiEventQueue`. Each frame, the app drains this queue and dispatches every event to `handle_egui_event`.

```
pub fn handle_egui_event(
    emu: &mut Emulator,
    dm: &mut EFrameDisplayManager,
    _tm: &TimestepManager,
    tmu: &mut TimestepUpdate,
    gui_event: &GuiEvent,
)
```

The function is a single large `match` over `GuiEvent` variants. It is the authoritative connection between GUI actions and emulator state mutations.

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:73-79]()

### `GuiEvent` Variants

The following table lists the handled variants. The file is partially truncated; more variants exist beyond `QueryCompatibleFloppyFormats`.

| Variant | Parameters | Primary Effect |
|---|---|---|
| `Exit` | — | Sends `FrontendThreadEvent::QuitRequested` via `emu.sender` |
| `SetNMI` | `bool` | Calls `machine.set_nmi(state)` |
| `VariableChanged` | `GuiVariableContext, GuiVariable` | Dispatches to sub-handler; see [GuiVariable](#guivariable-and-guivariablecontext) |
| `LoadVHD` | `drive_idx, image_idx` | Loads and mounts VHD via `vhd_manager`, attaches to `hdc` or `xtide` |
| `DetachVHD` | `drive_idx` | Calls `hdc.unload_vhd()` or `xtide.unload_vhd()` |
| `CreateVHD` | `filename, fmt` | Writes new VHD file via `vhd::create_vhd()`, rescans `vhd_manager` |
| `RescanMediaFolders` | — | Re-scans floppy, VHD, and cartridge resource directories; rebuilds GUI trees |
| `InsertCartridge` | `slot_select, item_idx` | Loads PCjr cartridge via `cart_manager`; triggers `MachineState::Rebooting` |
| `RemoveCartridge` | `slot_select` | Calls `cart_slot.remove_cart()`; triggers `MachineState::Rebooting` |
| `RequestLoadFloppyDialog` | `drive_select` | Opens a native/wasm file dialog (`FileOpenContext::FloppyDiskImage`) |
| `RequestSaveFloppyDialog` | `drive_select, format` | Opens a save dialog |
| `LoadQuickFloppy` | `drive_select, item_idx` | Calls `handle_load_floppy()` with `FileSelectionContext::Index` |
| `LoadFloppyAs` | `drive_select, path` | Calls `handle_load_floppy()` with `FileSelectionContext::Path` |
| `LoadAutoFloppy` | `drive_select, path` | Mounts a host directory as a virtual floppy image |
| `SaveFloppy` | `drive_select, image_idx` | Saves current floppy image back to its original file |
| `SaveFloppyAs` | `drive_select, format, filepath` | Writes via `fluxfox::ImageWriter` to a specified path |
| `EjectFloppy` | `drive_select` | Calls `fdc.unload_image()` and clears GUI selection |
| `CreateNewFloppy` | `drive_select, format, formatted` | Creates a blank floppy image via `fdc.create_new_image()` |
| `QueryCompatibleFloppyFormats` | `drive_select` | Reads `image.compatible_formats()` and pushes to GUI |

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:81-820]()

---

## `GuiVariable` and `GuiVariableContext`

Settings that have a persistent, toggleable, or adjustable state are dispatched through the `GuiEvent::VariableChanged(ctx, eopt)` variant. This avoids per-action event variants for every settings checkbox, slider, or dropdown.

`GuiVariable` is an enum with three inner types:

- `GuiVariable::Bool(GuiBoolean, bool)` — boolean toggles
- `GuiVariable::Float(GuiFloat, f32)` — continuous values
- `GuiVariable::Enum(GuiEnum)` — discrete selections, always paired with a `GuiVariableContext`

`GuiVariableContext` acts as a **namespace** that allows the same `GuiEnum` variant to be stored for multiple instances. For example, `GuiVariableContext::Display(DtHandle)` allows independent display settings per configured display target.

**GuiVariable Dispatch Structure**

```mermaid
flowchart TD
    GEV["GuiEvent::VariableChanged(ctx, eopt)"] --> GVB["GuiVariable::Bool(GuiBoolean, bool)"]
    GEV --> GVF["GuiVariable::Float(GuiFloat, f32)"]
    GEV --> GVE["GuiVariable::Enum(GuiEnum)"]

    GVB --> B1["CpuEnableWaitStates -> machine.set_cpu_option(EnableWaitStates)"]
    GVB --> B2["CpuInstructionHistory -> machine.set_cpu_option(InstructionHistory)"]
    GVB --> B3["CpuTraceLoggingEnabled -> machine.set_cpu_option(TraceLoggingEnabled)"]
    GVB --> B4["TurboButton -> machine.set_turbo_mode()"]

    GVF --> F1["EmulationSpeed -> tmu.new_throttle_factor + si.set_master_speed()"]
    GVF --> F2["MouseSpeed -> mouse.set_speed()"]

    GVE --> CTX["GuiVariableContext"]
    CTX --> CG["Global: MouseCaptureMode, GamepadMapping"]
    CTX --> CD["Display(DtHandle): DisplayType, DisplayAperture, DisplayScalerMode, DisplayScalerPreset, DisplayComposite, DisplayAspectCorrect"]
    CTX --> CS["SoundSource(usize): AudioMuted, AudioVolume"]
    CTX --> CSP["SerialPort(usize): SerialPortBridge (feature=use_serialport)"]
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:94-242]()

### `GuiBoolean` Options

| `GuiBoolean` Variant | Machine Call |
|---|---|
| `CpuEnableWaitStates` | `machine.set_cpu_option(CpuOption::EnableWaitStates(state))` |
| `CpuInstructionHistory` | `machine.set_cpu_option(CpuOption::InstructionHistory(state))` |
| `CpuTraceLoggingEnabled` | `machine.set_cpu_option(CpuOption::TraceLoggingEnabled(state))` |
| `TurboButton` | `machine.set_turbo_mode(state)` |

### `GuiFloat` Options

| `GuiFloat` Variant | Effect |
|---|---|
| `EmulationSpeed` | Sets `tmu.new_throttle_factor`; calls `si.set_master_speed()` to synchronize audio |
| `MouseSpeed` | Calls `mouse.set_speed()` on the serial mouse device |

### `GuiEnum` + `GuiVariableContext::Display`

| `GuiEnum` Variant | `EFrameDisplayManager` Call |
|---|---|
| `DisplayType(t)` | `dm.set_display_type(dth, t)` |
| `DisplayAperture(a)` | `dm.set_display_aperture(dth, a)` + `dm.on_card_resized()` |
| `DisplayScalerMode(m)` | `dm.set_scaler_mode(dth, m)` |
| `DisplayScalerPreset(p)` | `dm.apply_scaler_preset(dth, p)`; updates scaler adjust window |
| `DisplayComposite(s)` | `renderer.set_composite(s)` |
| `DisplayAspectCorrect(s)` | `dm.set_aspect_correction(dth, s)` |

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:126-243]()

---

## Timestep Management

`handle_egui_event` receives both a `&TimestepManager` (read-only) and a `&mut TimestepUpdate`. The `TimestepUpdate` struct collects changes to apply to the timestep manager after all events are processed. Currently, the only field written during event handling is `tmu.new_throttle_factor`, set when the user adjusts `GuiFloat::EmulationSpeed`.

This pattern avoids mutating the live timestep state mid-event-drain, deferring it to the next update cycle.

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:68-79](), [crates/lib/frontend/marty_frontend_common/src/lib.rs:32-59]()

---

## Keyboard Handling

Platform keyboard events arrive from winit and are handled in `crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs`. The entry point is `handle_winit_key_event`, which returns `true` if the event was consumed, or `false` if it should be forwarded to egui.

**Keyboard Event Flow**

```mermaid
flowchart TD
    WE["winit KeyEvent"] --> HWK["handle_winit_key_event(emu, dm, ctx, wid, event, gui_has_focus)"]

    HWK --> MOD["handle_modifiers() - updates emu.kb_data.modifiers"]
    HWK --> PK["PhysicalKey::Code(KeyCode)"]
    HWK --> UK["PhysicalKey::Unidentified -> forward to egui"]

    PK --> PHK["process_hotkeys(emu, dm, ctx, keycode, pressed, gui_focus)"]
    PK --> PJK["process_joykeys(emu, keycode, pressed, controller_slot)"]
    PK --> GF{"gui_has_focus?"}

    GF -- "true" --> FWDEGUI["return false (egui processes it)"]
    GF -- "false" --> RUN{"exec_control.is_running?"}

    RUN -- "true, !repeat, Pressed" --> KP["machine.key_press(keycode.to_internal(), modifiers)"]
    RUN -- "true, !repeat, Released" --> KR["machine.key_release(keycode.to_internal())"]
    RUN -- "false" --> SKIP["ignored"]

    PHK --> HKM["emu.hkm.keydown() -> Option<Vec<HotkeyEvent>>"]
    HKM --> HKD["dispatch HotkeyEvent variants"]
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:67-170]()

### `TranslateKey` Trait

The `TranslateKey` trait (from `crate::input`) is implemented on winit's `KeyCode`. It provides a `to_internal()` method that converts a platform `KeyCode` into MartyPC's internal key representation before forwarding to `machine.key_press()` or `machine.key_release()`.

### Hotkey Processing

`process_hotkeys` queries the hotkey manager via `emu.hkm.keydown(key, gui_focus, mouse_captured)`, which returns a list of triggered `HotkeyEvent` values. Each event is dispatched as follows:

| `HotkeyEvent` Variant | Action |
|---|---|
| `ToggleGui` | Flips `emu.flags.render_gui` |
| `CaptureMouse` | Toggles cursor grab via `ViewportCommand::CursorGrab` and `emu.mouse_data.is_captured` |
| `CtrlAltDel` | Calls `machine.emit_ctrl_alt_del()` |
| `Reboot` | Calls `machine.change_state(MachineState::Rebooting)` |
| `ToggleFullscreen` | Sends `ViewportCommand::Fullscreen(!current)` |
| `Screenshot` | Calls `dm.save_screenshot(DtHandle::default(), path)` |
| `DebugStep` | Sets `exec_control.op = ExecutionOperation::Step` |
| `DebugStepOver` | Sets `exec_control.op = ExecutionOperation::StepOver` |
| `JoyToggle` | Calls `emu.gi.toggle_joykeys(0)` |
| `Quit` | Sends `ViewportCommand::Close` |

Sources: [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:172-281]()

### Joystick Key Emulation

`process_joykeys` intercepts keyboard events when the joystick key-mapping mode is active (checked via `emu.gi.joykey_mapping()`). It maps configured `KeyCode` values to `JoyKeyInput` actions and updates the emulated game port via `gameport.set_button()` or `gameport.set_stick_pos()`. If a key is consumed as a joystick input, `process_joykeys` returns `true` and the key is not forwarded to the emulator's keyboard controller.

Sources: [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:284-320]()

---

## `FrontendThreadEvent`: Asynchronous Operations

File dialogs, long floppy image loads, and other asynchronous operations cannot complete within a single `update()` call. Results are sent back to the main thread via a crossbeam channel. The sender half (`emu.sender`) is passed into spawned async tasks; the receiver half (`emu.receiver`) is drained each frame.

`FrontendThreadEvent` is a generic enum, parameterized on `D` (the disk image type, usually a wrapper around a fluxfox `DiskImage`).

**`FrontendThreadEvent` Variants**

| Variant | Purpose |
|---|---|
| `FileOpenDialogComplete { context, path, contents }` | Native file dialog completed; contents delivered inline |
| `FileSaveDialogComplete(FileSaveContext)` | Save dialog path confirmed |
| `FileOpenError(FileOpenContext, String)` | File open failed with error message |
| `FileSaveError(String)` | File save failed |
| `FileDialogCancelled` | User cancelled the dialog |
| `FloppyImageLoadError(String)` | Async floppy load failed |
| `FloppyImageBeginLongLoad` | Notifies UI that a slow load has started |
| `FloppyImageLoadProgress(String, f64)` | Progress update during load |
| `FloppyImageLoadComplete { drive_select, item, image, path }` | Async load succeeded; `image` ready to mount |
| `FloppyImageSaveError(String)` | Async save failed |
| `FloppyImageSaveComplete(PathBuf)` | Async save completed |
| `QuitRequested` | Triggers graceful shutdown |
| `ToggleFullscreen` | Requests fullscreen toggle from async context |

**`FileSelectionContext`** identifies how a file was selected:

| Variant | Meaning |
|---|---|
| `Index(usize)` | Item picked from a quick-access menu by index |
| `Path(PathBuf)` | File selected via a file dialog |
| `Uninitialized` | Default / not yet set |

**`FrontendThreadEvent` Channel Flow**

```mermaid
flowchart LR
    ASYNC["async task (file dialog, image loader)"] --> TX["emu.sender (crossbeam Sender)"]
    TX --> RX["emu.receiver (crossbeam Receiver)"]
    RX --> DRAIN["drained each frame in App::update()"]
    DRAIN --> FLC["FloppyImageLoadComplete -> fdc.load_image_from()"]
    DRAIN --> FOD["FileOpenDialogComplete -> handle_load_floppy()"]
    DRAIN --> QR["QuitRequested -> ctx.send_viewport_cmd(Close)"]
    DRAIN --> FLP["FloppyImageLoadProgress -> gui progress indicator"]
```

Sources: [crates/lib/frontend/marty_frontend_common/src/thread_events.rs:98-124](), [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:82-86]()

---

## Notification Durations

When events produce user-visible toast notifications, three standard durations are used, imported from `marty_frontend_common::constants`:

| Constant | Used for |
|---|---|
| `SHORT_NOTIFICATION_TIME` | Ephemeral confirmations (eject, new floppy) |
| `NORMAL_NOTIFICATION_TIME` | Standard confirmations (load, save, mount) |
| `LONG_NOTIFICATION_TIME` | Errors requiring user attention |

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:36-39]()

---

# Page: Display Management

# Display Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/src/emulator/mod.rs](crates/binaries/martypc_eframe/src/emulator/mod.rs)
- [crates/lib/frontend/display_manager_eframe/src/lib.rs](crates/lib/frontend/display_manager_eframe/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/windows/data_visualizer.rs](crates/lib/frontend/marty_egui/src/windows/data_visualizer.rs)
- [crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/rom_manager/mod.rs)
- [crates/lib/frontend/marty_frontend_common/src/vhd_manager/mod.rs](crates/lib/frontend/marty_frontend_common/src/vhd_manager/mod.rs)
- [crates/marty_common/src/path/mod.rs](crates/marty_common/src/path/mod.rs)
- [crates/marty_core/src/file_util.rs](crates/marty_core/src/file_util.rs)

</details>



This page documents the display management subsystem used by the `martypc_eframe` frontend. It covers the `EFrameDisplayManager`, the `DisplayTargetContext` abstraction, backend selection (wgpu/glow), the `VideoRenderer`, and the `MartyScaler` pipeline including scaler preset application and the WGPU paint callback.

This page covers display *output* — how emulated video card output is presented to the user. For information about the video card devices themselves (CGA, EGA, VGA), see [3.3.3](#3.3.3). For the event loop that calls into the display manager each frame, see [4.2](#4.2). For alternative frontends (headless, desktop-wgpu), see [4.6](#4.6).

---

## Architecture Overview

The display manager sits between the emulator core and the egui/wgpu rendering layer. Its job is to receive pixel data produced by the emulated video card, process it through a renderer and scaler pipeline, and composite the result into an egui panel or viewport.

**Diagram: Display Management — System Context**

```mermaid
flowchart TD
    Core["marty_core\n(Machine + VideoCard)"]
    Renderer["VideoRenderer\n(marty_videocard_renderer)"]
    Surface["DynDisplayTargetSurface\n(GPU texture)"]
    Scaler["MartyScaler\n(marty_scaler_wgpu or marty_scaler_glow)"]
    Callback["DisplayTargetCallback\n(egui_wgpu::CallbackTrait)"]
    EguiPanel["egui Panel / Viewport"]

    Core -->|"pixel buffer"| Renderer
    Renderer -->|"writes RGBA to"| Surface
    Surface -->|"bound as input texture"| Scaler
    Scaler -->|"render_with_renderpass()"| Callback
    Callback -->|"paint()"| EguiPanel
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:1-50]()

---

## Crate Organization

Display management is split across several frontend library crates:

| Crate | Role |
|---|---|
| `marty_display_common` | `DisplayManager` trait, common types (`DtHandle`, `DisplayTargetType`, `ScalerPreset`, `ScalerParams`) |
| `display_manager_eframe` | `EFrameDisplayManager` + `DisplayTargetContext` — the eframe-specific impl |
| `display_backend_eframe_wgpu` | `EFrameBackend`, `DisplayTargetSurface` backed by `wgpu::Texture` |
| `display_backend_eframe_glow` | `EFrameBackend`, surface backed by an egui `TextureHandle` |
| `marty_scaler_wgpu` | `MartyScaler` — wgpu-based post-processing pipeline |
| `marty_scaler_glow` | `MartyScaler` — glow/OpenGL-based post-processing pipeline |
| `marty_videocard_renderer` | `VideoRenderer` — converts raw video card output to RGBA |

The correct backend crate is selected at compile time via feature flags `use_wgpu` and `use_glow`. At least one must be enabled; the crate will fail to compile otherwise:

```rust
#[cfg(not(any(feature = "use_wgpu", feature = "use_glow")))]
compile_error!("You must select either the use_wgpu or use_glow features!");
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:46-95](), [Cargo.toml:1-21]()

---

## Key Types and Traits

**Diagram: Core Type Relationships**

```mermaid
classDiagram
    class EFrameDisplayManager {
        +backend: Option~EFrameBackend~
        +targets: Vec~Arc~RwLock~DisplayTargetContext~~~
        +viewport_id_map: MartyHashMap~ViewportId, usize~
        +card_id_map: MartyHashMap~VideoCardId, Vec~usize~~
        +scaler_presets: MartyHashMap~String, ScalerPreset~
        +create_target()
        +main_display_callback()
        +main_display_target()
    }

    class DisplayTargetContext {
        +name: String
        +dt_type: DisplayTargetType
        +dt_flags: DisplayTargetFlags
        +card_id: Option~VideoCardId~
        +renderer: Option~VideoRenderer~
        +surface: Option~DynDisplayTargetSurface~
        +scaler: Option~EFrameScalerType~
        +scaler_params: Option~ScalerParams~
        +apply_scaler_preset()
        +apply_scaler_params()
        +request_params()
        +resolve()
    }

    class DisplayTargetCallback {
        +lock: Arc~RwLock~DisplayTargetContext~~
        +paint()
    }

    class DisplayTargetParams {
        +buf_dim: DisplayTargetDimensions
        +render_dim: DisplayTargetDimensions
        +surface_dim: DisplayTargetDimensions
        +window_dim: DisplayTargetDimensions
        +need_to_resolve()
    }

    class ViewportState {
        +w: u32
        +h: u32
        +fullscreen: bool
    }

    EFrameDisplayManager "1" --> "*" DisplayTargetContext : "targets (Arc~RwLock~)"
    EFrameDisplayManager --> DisplayTargetCallback : "produces"
    DisplayTargetContext --> DisplayTargetParams : "resolved_params / requested_params"
    DisplayTargetContext --> ViewportState : "viewport_state"
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:295-421]()

### `DisplayManager` Trait

`EFrameDisplayManager` implements the `DisplayManager` trait from `marty_display_common`. The trait is generic and its associated types are resolved as follows:

| Associated Type | wgpu value | glow value |
|---|---|---|
| `NativeTexture` | `wgpu::Texture` | `egui::TextureHandle` |
| `NativeEncoder` | `wgpu::CommandEncoder` | `()` |
| `ImplSurface` | `DynDisplayTargetSurface` | `DynDisplayTargetSurface` |
| `ImplScaler` | `EFrameScalerType` | `EFrameScalerType` |
| `ImplDisplayTarget` | `DisplayTargetContext` | `DisplayTargetContext` |

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:752-770]()

### `DisplayTargetType`

Each display target has a `dt_type: DisplayTargetType` that controls how the scaler's mode is constrained:

| Variant | Usage |
|---|---|
| `GuiWidget` | Rendered inside an egui panel (main emulator screen). Scaler is forced to `ScalerMode::Windowed`. |
| `WindowBackground` | Rendered as the background of a secondary egui viewport. Scaler mode comes from the preset. |

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:570-575]()

---

## Display Target Lifecycle

### Handle System

Display targets are referred to via `DtHandle` (an index wrapper). Targets are stored in a `Vec<Arc<RwLock<DisplayTargetContext>>>`. Handles are validated by bounds-checking against this vec. The macros `is_valid_handle!`, `resolve_dtc!`, and `resolve_dtc_mut!` are used throughout to acquire read/write locks.

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:151-268]()

### Target Creation

`create_target()` on `EFrameDisplayManager` follows this sequence:

**Diagram: create_target() Flow**

```mermaid
flowchart TD
    A["create_target() called"] --> B["Resolve ScalerPreset by name"]
    B --> C{"preset found?"}
    C -- No --> ERR["Return Err"]
    C -- Yes --> D["Get dimensions from DmViewportOptions\nor use DEFAULT_RESOLUTION_W/H (640x480)"]
    D --> E["backend.create_surface(BufferDimensions, TextureDimensions)"]
    E --> F["MartyScaler::new(...) with initial dimensions"]
    F --> G["Construct DisplayTargetContext"]
    G --> H["Push to targets vec"]
    H --> I["Update viewport_id_map, card_id_map"]
    I --> J["Return DtHandle"]
```

Key defaults: `DEFAULT_RESOLUTION_W = 640`, `DEFAULT_RESOLUTION_H = 480`.

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:270-272](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:773-950]()

### Parameter Resolution

`DisplayTargetParams` tracks four independent dimension sets. When any of these needs to change (e.g., card resolution changes), the caller calls `request_params()`, which sets `requested_params: Option<DisplayTargetParams>`. The actual resize is deferred and performed by `resolve()`.

`need_to_resolve()` returns a bitmask of which components must be updated:

| Flag | Value | Meaning |
|---|---|---|
| `RESOLVE_BUFFER` | `0x01` | Backend pixel buffer must resize |
| `RESOLVE_RENDERER` | `0x02` | `VideoRenderer` must reconfigure |
| `RESOLVE_SURFACE` | `0x08` | GPU surface texture must resize |
| `RESOLVE_WINDOW` | `0x10` | Window/viewport client area changed |

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:288-326](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:689-715]()

---

## Backend Abstraction

`EFrameBackend` is the single shared backend instance held by `EFrameDisplayManager`. Unlike earlier designs, there is one backend per display manager (not per target). The backend creates `DynDisplayTargetSurface` instances on demand via `backend.create_surface(BufferDimensions, TextureDimensions)`.

In the wgpu backend, a surface wraps a `wgpu::Texture`. The `EFrameScalerType` holds a reference to this backing texture as its input.

In the glow backend, a surface wraps an `egui::TextureHandle`, and the scaler receives it via `render_with_context(painter.gl(), texture)`.

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:62-95](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:883-896]()

---

## VideoRenderer

`VideoRenderer` (from `marty_videocard_renderer`) sits between the emulated video card and the GPU surface. It is stored as `renderer: Option<VideoRenderer>` on each `DisplayTargetContext`. Its responsibilities include:

- Converting raw video card pixel data into RGBA for upload to the surface texture
- Tracking aperture (`DisplayApertureType`): the region of the video card output to expose
- Performing aspect ratio correction (`AspectCorrectionMode::Hardware`)
- Enabling composite output simulation (CGA composite colour)
- Controlling double-scan/line-doubling metadata used to set scanline count in the scaler

The renderer's current parameters are queried by `apply_scaler_params()` to compute the correct scanline count for the CRT scanline effect:

```rust
let lines = if rparams.line_double { rparams.render.h / 2 } else { rparams.render.h };
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:132-133](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:623-649]()

---

## MartyScaler Pipeline

`MartyScaler` is the post-processing pipeline that applies display effects before compositing into egui. The correct implementation is imported based on the active feature flag:

```rust
#[cfg(feature = "use_wgpu")]
use marty_scaler_wgpu::MartyScaler;
#[cfg(feature = "use_glow")]
use marty_scaler_glow::MartyScaler;
```

The scaler takes the surface backing texture as input and renders to the egui render pass.

### ScalerPreset Application

A `ScalerPreset` is a named configuration stored in `scaler_presets: MartyHashMap<String, ScalerPreset>`. Applying a preset calls `apply_scaler_preset()` on `DisplayTargetContext`:

**Diagram: apply_scaler_preset() Pipeline**

```mermaid
flowchart LR
    Preset["ScalerPreset"]
    subgraph "apply_scaler_preset()"
        S1["Determine ScalerMode\n(forced Windowed if GuiWidget)"]
        S2["scaler.set_mode()"]
        S3["scaler.set_bilinear()\n(Linear or Nearest)"]
        S4["scaler.set_fill_color()\n(border_color)"]
        S5["apply_scaler_params()"]
        S6["renderer.set_aperture()"]
        S7["renderer.set_aspect_ratio()"]
        S8["renderer.set_composite()"]
    end
    Preset --> S1 --> S2 --> S3 --> S4 --> S5
    Preset --> S6 --> S7 --> S8
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:557-594]()

### ScalerParams and Options

`apply_scaler_params()` translates `ScalerParams` into a `Vec<ScalerOption>` and calls `scaler.set_options()`:

| `ScalerOption` variant | Source field | Effect |
|---|---|---|
| `Geometry` | `crt_barrel_distortion`, `crt_corner_radius` | CRT screen curvature and rounded corners |
| `Adjustment` | `gamma` (h/s/c/b hardcoded to 1.0) | Gamma correction |
| `Filtering` | `filter` | Bilinear (`Linear`) or nearest-neighbor (`Nearest`) |
| `Scanlines` | `crt_scanlines`, line count from renderer | CRT scanline simulation |
| `Mono` | `crt_phosphor_type` | Monochrome phosphor tinting |

`PhosphorType` variants and their RGB values:

| Variant | R | G | B | Description |
|---|---|---|---|---|
| `Color` | — | — | — | Full colour (mono disabled) |
| `White` | 1.0 | 1.0 | 1.0 | White phosphor (P4) |
| `Green` | 0.0 | 1.0 | 0.0 | Green phosphor (P1) |
| `Amber` | 1.0 | 0.75 | 0.0 | Amber phosphor (P3) |

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:596-687]()

---

## WGPU Paint Callback

When using the `use_wgpu` feature, each display target renders by registering a `DisplayTargetCallback` with egui's custom callback system. `DisplayTargetCallback` holds an `Arc<RwLock<DisplayTargetContext>>` and implements `egui_wgpu::CallbackTrait`.

**Diagram: WGPU Paint Path**

```mermaid
sequenceDiagram
    participant egui as "egui frame loop"
    participant cb as "DisplayTargetCallback"
    participant dtc as "DisplayTargetContext"
    participant scaler as "MartyScaler (wgpu)"

    egui ->> cb: "paint(info, render_pass, callback_resources)"
    cb ->> dtc: "lock.write() → acquire write lock"
    dtc -->> cb: "dtc guard"
    cb ->> dtc: "check surface.is_some() && scaler.is_some()"
    cb ->> scaler: "scaler.render_with_renderpass(render_pass)"
    scaler -->> egui: "(writes to active render pass)"
```

`main_display_callback()` on `EFrameDisplayManager` constructs a `DisplayTargetCallback` wrapping `targets[0]` and returns it to the caller to register with egui.

For the glow backend, `main_display_callback()` instead returns an `egui::PaintCallback` using `egui_glow::CallbackFn`. Inside the closure, it reads the backing texture from the surface and calls `scaler.render_with_context(painter.gl(), texture)`.

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:362-403](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:723-749]()

---

## Mouse Capture State

Each `DisplayTargetContext` tracks whether the mouse is currently captured by that target (`mouse_grabbed: bool`). `set_grabbed()` sets this flag and, when the capture mode is `MouseCaptureMode::LightPen`, also updates the renderer's cursor visibility state via `renderer.set_cursor_state(grabbed)`.

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:512-524]()

---

## Summary: Data Flow per Frame

**Diagram: Per-Frame Display Data Flow**

```mermaid
flowchart LR
    VC["VideoCard\n(marty_core device)"]
    VR["VideoRenderer\napply_scaler_preset / set_aperture"]
    Surf["DynDisplayTargetSurface\n(wgpu::Texture or TextureHandle)"]
    ScW["MartyScaler\nset_options / render_with_renderpass"]
    CB["DisplayTargetCallback\npaint()"]
    EP["egui Panel\n(composited output)"]

    VC -->|"raw pixel buffer"| VR
    VR -->|"RGBA upload"| Surf
    Surf -->|"input texture binding"| ScW
    ScW --> CB
    CB --> EP
```

Sources: [crates/lib/frontend/display_manager_eframe/src/lib.rs:367-403](), [crates/lib/frontend/display_manager_eframe/src/lib.rs:557-687]()

---

# Page: Input and Sound

# Input and Sound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs](crates/binaries/martypc_eframe/src/emulator/joystick_state.rs)
- [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](crates/binaries/martypc_eframe/src/emulator/mouse_state.rs)
- [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs](crates/binaries/martypc_eframe/src/emulator_builder/builder.rs)
- [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs](crates/binaries/martypc_eframe/src/event_loop/egui_events.rs)
- [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs](crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs)
- [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/lib.rs](crates/binaries/martypc_eframe/src/lib.rs)
- [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs](crates/binaries/martypc_eframe/src/sound/rodio_interface.rs)
- [crates/binaries/martypc_eframe/src/timestep_update.rs](crates/binaries/martypc_eframe/src/timestep_update.rs)
- [crates/binaries/martypc_headless/src/lib.rs](crates/binaries/martypc_headless/src/lib.rs)
- [crates/lib/backend/display_backend_trait/src/lib.rs](crates/lib/backend/display_backend_trait/src/lib.rs)
- [crates/lib/frontend/marty_config/src/lib.rs](crates/lib/frontend/marty_config/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/input.rs](crates/lib/frontend/marty_egui/src/menu/input.rs)
- [crates/lib/frontend/marty_egui/src/windows/floppy_viewer.rs](crates/lib/frontend/marty_egui/src/windows/floppy_viewer.rs)
- [crates/lib/frontend/marty_egui_eframe/src/context.rs](crates/lib/frontend/marty_egui_eframe/src/context.rs)
- [crates/lib/frontend/marty_frontend_common/src/lib.rs](crates/lib/frontend/marty_frontend_common/src/lib.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs](crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs)
- [crates/marty_core/src/devices/serial.rs](crates/marty_core/src/devices/serial.rs)

</details>



This page covers the frontend input handling (keyboard, mouse, and gamepad/joystick) and sound output systems in the `martypc_eframe` frontend. These systems translate host platform events and audio output into signals suitable for the emulated machine. For the emulated hardware side of input and sound devices (keyboard controller, game port, PC Speaker, OPL2, etc.), see [3.3.3](#3.3.3). For how the event loop integrates these systems on each frame, see [4.2](#4.2).

---

## Architecture Overview

Input and sound are initialized during `EmulatorBuilder::build` and stored as fields on the `Emulator` struct. They are polled and updated during each frame in `process_update`.

**Input and Sound Component Overview**

```mermaid
graph TD
    subgraph "Host Platform"
        W["winit KeyEvent"]
        M["winit MouseEvent"]
        G["gilrs GamepadEvent"]
    end

    subgraph "martypc_eframe input layer"
        KD["KeyboardData\n(keyboard_state.rs)"]
        MS["MouseState\n(mouse_state.rs)"]
        JS["JoystickState\n(joystick_state.rs)"]
        GI["GamepadInterface\n(gilrs or null)"]
        HKM["HotkeyManager"]
    end

    subgraph "marty_core machine"
        KM["machine.key_press / key_release"]
        MM["mouse.update"]
        GP["game_port.set_stick_pos / set_button"]
    end

    subgraph "Sound"
        SI["SoundInterface\n(rodio_interface.rs)"]
        SS["SoundSource (per device)"]
        ALC["AudioLatencyController"]
        CH["crossbeam Receiver<AudioSample>"]
    end

    W --> KD
    W --> HKM
    M --> MS
    G --> GI
    GI --> JS
    KD --> KM
    MS --> MM
    JS --> GP
    GI --> GP
    CH --> SS
    SS --> ALC
    SI --> SS
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:635-906](), [crates/binaries/martypc_eframe/src/timestep_update.rs:80-205]()

---

## Keyboard Handling

### KeyboardData

`KeyboardData` (defined in `crates/binaries/martypc_eframe/src/emulator/keyboard_state.rs`) stores the current state of keyboard modifiers. It is initialized in `EmulatorBuilder::build` and stored in `Emulator::kb_data`.

Fields:
| Field | Type | Purpose |
|---|---|---|
| `modifiers` | `KeyboardModifiers` | Current state of Ctrl, Alt, Shift, Meta |
| `ctrl_pressed` | `bool` | Convenience flag for Ctrl state |

`handle_modifiers` [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:52-63]() updates `kb_data` on every `WindowEvent::ModifiersChanged`.

### Keyboard Layout Files

The emulator loads a TOML keyboard layout file at startup to support non-US keyboard mappings. The layout string is resolved in this order:

1. `config.machine.input.keyboard_layout` (main config override)
2. `machine_config.keyboard.layout` (machine configuration default)
3. Fallback: `"US"`

The resolved string is used to construct a path like `keyboard_US.toml` under the `keyboard_layout` resource directory. The file content is passed to `MachineBuilder::with_keyboard_layout` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:660-683]().

### Key Event Dispatch

`handle_winit_key_event` [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:67-170]() is the primary handler for keyboard input. It processes `PhysicalKey::Code(keycode)` events through the following pipeline:

**Key Event Flow**

```mermaid
flowchart TD
    A["winit KeyEvent"] --> B{"PhysicalKey::Code?"}
    B -- "No (Unidentified)" --> Z["Forward to egui"]
    B -- "Yes" --> C["process_hotkeys()"]
    C --> D{"gi.joykey_mapping()\nreturns Some?"}
    D -- "Yes" --> E["process_joykeys()\nreturns consumed?"]
    E -- "true" --> END["Event consumed"]
    E -- "false" --> F{"gui_has_focus?"}
    D -- "No" --> F
    F -- "true" --> Z
    F -- "false" --> G{"state?"}
    G -- "Pressed" --> H["machine.key_press(keycode.to_internal(), modifiers)"]
    G -- "Released" --> I["machine.key_release(keycode.to_internal())"]
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:67-170]()

The `TranslateKey` trait (`to_internal()`) converts a winit `KeyCode` to MartyPC's internal `MartyKey` type. Host typematic repeat events are filtered out before forwarding to the machine.

### Hotkey Processing

`process_hotkeys` [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:172-281]() delegates key lookup to `HotkeyManager`. Hotkeys are defined in the `[emulator.input]` section of `martypc.toml` as `HotkeyConfigEntry` values.

| `HotkeyEvent` variant | Action |
|---|---|
| `ToggleGui` | Toggle `emu.flags.render_gui` |
| `CaptureMouse` | Grab/release cursor via egui `ViewportCommand` |
| `CtrlAltDel` | Call `machine.emit_ctrl_alt_del()` |
| `Reboot` | `machine.change_state(MachineState::Rebooting)` |
| `ToggleFullscreen` | Toggle via egui `ViewportCommand::Fullscreen` |
| `Screenshot` | `dm.save_screenshot()` |
| `DebugStep` / `DebugStepOver` | Set operation on `exec_control` |
| `JoyToggle` | `gi.toggle_joykeys(0)` |
| `Quit` | `ViewportCommand::Close` |

Sources: [crates/binaries/martypc_eframe/src/event_loop/winit_keyboard.rs:172-281]()

---

## Mouse Handling

### MouseState

`MouseState` [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs:1-57]() accumulates mouse input between frames:

| Field | Purpose |
|---|---|
| `is_captured` | Whether the cursor is currently grabbed |
| `capture_mode` | `MouseCaptureMode::Mouse` or `MouseCaptureMode::LightPen` |
| `frame_delta_x/y` | Accumulated movement delta for the current frame |
| `l/r_button_was_pressed/released` | Edge events within the frame |
| `reverse_buttons` | Swaps left/right buttons if configured |

`reverse_buttons` is set from `config.emulator.input.reverse_mouse_buttons`.

### Mouse Update and Capture Modes

Each frame, `process_update` [crates/binaries/martypc_eframe/src/timestep_update.rs:84-127]() sends any pending mouse state to the machine if `mouse_data.is_captured` and `mouse_data.have_update` are both true.

Behavior varies by `capture_mode`:

| `MouseCaptureMode` | Action |
|---|---|
| `Mouse` | `mouse.update(l_button, r_button, delta_x, delta_y)` |
| `LightPen` | `renderer.update_cursor(delta_x, delta_y, l_button)` (updates cursor position in renderer) |

After dispatch, `mouse_data.reset()` is called to clear per-frame state. Mouse capture is toggled by the `CaptureMouse` hotkey or by the `GuiEnum::MouseCaptureMode` GUI event.

Sources: [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs:1-57](), [crates/binaries/martypc_eframe/src/timestep_update.rs:84-127]()

---

## Joystick and Gamepad

### GamepadInterface Abstraction

The `GamepadInterface` type is selected at compile time via feature flags:

| Feature | Module | Backend |
|---|---|---|
| `use_gilrs` | `gilrs_gamepad_interface.rs` | `gilrs` crate (native gamepads) |
| _(none)_ | `null_gamepad_interface.rs` | Stub; only JoyKeys supported |

Both modules define a `GamepadInterface` struct with identical public methods, allowing the rest of the codebase to use them interchangeably without conditional compilation.

**GamepadInterface Code-Level Structure**

```mermaid
classDiagram
    class GamepadInterface_gilrs {
        +gilrs: Gilrs
        +mapping: (Option~JoystickMapping~, Option~JoystickMapping~)
        +auto_connect: bool
        +deadzone: f32
        +new(auto_connect, deadzone) Self
        +poll() Vec~GamepadEvent~
        +mapping() tuple
        +set_mapping(mapping)
        +joykey_mapping() Option~usize~
        +toggle_joykeys(slot) bool
        +select_id(id) Option~usize~
        +is_joykey(slot) bool
        +deadzone() f32
    }
    class GamepadInterface_null {
        +mapping: (Option~JoystickMapping~, Option~JoystickMapping~)
        +new(auto_connect, deadzone) Self
        +poll() Vec~GamepadEvent~
        +mapping() tuple
        +set_mapping(mapping)
        +joykey_mapping() Option~usize~
        +toggle_joykeys(slot) bool
    }
    class JoystickMapping {
        <<enum>>
        JoyKeys
        Gamepad(GamepadId)
    }
```

Sources: [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs:36-256](), [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs:33-137]()

### JoystickMapping

`JoystickMapping` [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs:34-38]() identifies how each of the two emulated joystick slots is driven:

- `JoystickMapping::JoyKeys` — the slot is driven by keyboard key bindings
- `JoystickMapping::Gamepad(GamepadId)` — the slot is driven by a physical gamepad

The active mapping is a tuple `(Option<JoystickMapping>, Option<JoystickMapping>)` — one entry per joystick slot (0 and 1). `None` means no device is assigned to that slot.

The GUI exposes this via `GuiEnum::GamepadMapping`, and changes emit `GuiEvent::VariableChanged` which calls `gi.set_mapping()`.

### JoystickState (Keyboard Joystick Emulation)

`JoystickState` [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs:1-47]() maintains the state for keyboard-to-joystick emulation ("joykeys"):

| Field | Type | Purpose |
|---|---|---|
| `key_state` | `HashMap<MartyKey, (JoyKeyInput, bool)>` | Maps host key → joystick input + pressed state |
| `joy_state` | `HashMap<JoyKeyInput, bool>` | Current state of each joystick axis/button |

`JoyKeyInput` axes are: `JoyLeft`, `JoyRight`, `JoyUp`, `JoyDown`, `JoyButton1`, `JoyButton2`.

`get_xy()` computes a normalized XY position from the current axis states and is called by `process_joykeys` before calling `game_port.set_stick_pos()`.

Key bindings are configured in `martypc.toml` under `[emulator.input]` as `joystick_keys` entries (`JoyKeyEntry` values). JoyKey emulation is enabled by setting `keyboard_joystick = true` in config, or toggled at runtime via the `JoyToggle` hotkey.

### Gamepad Event Processing

`process_update` polls `gi.poll()` each frame [crates/binaries/martypc_eframe/src/timestep_update.rs:131-205]() and dispatches events to the emulated game port:

```mermaid
flowchart TD
    A["gi.poll() -> Vec~GamepadEvent~"] --> B{"event type?"}
    B -- "Connected(info)" --> C["gui.set_gamepad_mapping(gi.mapping())"]
    B -- "Disconnected(id)" --> D["clear mapping slot\ngui.set_gamepad_mapping()"]
    B -- "Event(gilrs_event)" --> E["gi.select_id(id) -> Option~slot~"]
    E -- "None (not mapped)" --> SKIP["ignore"]
    E -- "Some(slot)" --> F{"event kind?"}
    F -- "AxisChanged" --> G["apply deadzone\ngame_port.set_stick_pos(slot, axis, val)"]
    F -- "ButtonPressed/Released" --> H["game_port.set_button(slot, btn_idx, pressed)"]
```

The `deadzone` value filters out small axis values to prevent drift. It is configured via `config.emulator.input.gamepad_dead_zone`.

Auto-connect (`gamepad_auto_connect = true`) maps the first detected gamepad to slot 0 and a second to slot 1 automatically on connection or any input event.

Sources: [crates/binaries/martypc_eframe/src/timestep_update.rs:131-205](), [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs:89-168]()

---

## Sound

### Feature Flag and Module Selection

Sound support is conditional on the `sound` feature flag. The `crates/binaries/martypc_eframe/src/sound/` module re-exports either `rodio_interface::SoundInterface` (when `sound` is enabled) or a null stub. The builder uses `use crate::sound::SoundInterface` [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:57]() without conditional compilation at the call site.

### SoundInterface

`SoundInterface` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:158-386]() owns the audio device, the output stream, and a `Vec<SoundSource>` for each emulated sound device:

| Field | Purpose |
|---|---|
| `device` | `rodio::cpal::Device` — the host audio output device |
| `stream` | `rodio::OutputStream` — the active output stream |
| `stream_handle` | `rodio::OutputStreamHandle` — used to create sinks |
| `sources` | `Vec<SoundSource>` — one per emulated sound device |
| `master_speed` | Global playback speed multiplier |

### Initialization Sequence

Sound is initialized early in `EmulatorBuilder::build` because browsers require audio context creation to occur within a user gesture handler:

```mermaid
sequenceDiagram
    participant B as "EmulatorBuilder::build"
    participant SI as "SoundInterface"
    participant M as "Machine"

    B->>SI: "new(enabled)"
    B->>SI: "open_device()"
    note over SI: "cpal default host\ndefault_output_device()\nbuffer_size = min(device_min, 100)"
    B->>SI: "open_stream()"
    B->>SI: "config() -> SoundOutputConfig"
    B->>M: "MachineBuilder::with_sound_config(sound_config)"
    B->>M: "build()"
    B->>M: "get_sound_sources() -> Vec~SoundSourceDescriptor~"
    loop "for each source"
        B->>SI: "add_source(descriptor)"
        note over SI: "Sink::try_new(stream_handle)\nsink.set_volume(0.25)"
    end
    B->>SI: "set_volume(0, Some(0.25), None)"
    note over SI: "PC Speaker always index 0"
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:308-740]()

### SoundSource

Each `SoundSource` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:52-82]() corresponds to one emulated sound device:

| Field | Type | Purpose |
|---|---|---|
| `name` | `String` | Device name (e.g., "PC Speaker") |
| `receiver` | `Receiver<AudioSample>` | Channel receiving samples from the core |
| `sink` | `rodio::Sink` | rodio playback queue |
| `muted` | `bool` | Mute state |
| `volume` | `f32` | Volume level (0.0–1.0) |
| `latency_ms` | `f32` | Current measured latency |
| `controller` | `AudioLatencyController` | PID-style latency compensator |

`add_source` uses `SoundSourceDescriptor` (from `marty_core`) which contains the `crossbeam_channel::Receiver<AudioSample>` used to receive samples generated by the emulated device.

### SoundInterface::run

`run` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:286-339]() is called once per frame for each sound source:

1. Drain `source.receiver` to collect all pending `f32` samples.
2. If samples were received:
   - Compute block duration from sample count and sample rate.
   - Measure queue latency: `(block_duration − sink.get_pos()) + (sink.len() × block_duration)`.
   - Run `AudioLatencyController::update(measured_latency)` to get a new playback speed.
   - If `latency_ms < MAX_LATENCY` (150 ms): append samples to sink via `SamplesBuffer`.
   - Apply speed: `sink.set_speed(new_speed × master_speed)`.

Samples are dropped when latency exceeds 150 ms to prevent unbounded queue growth when the window is minimized or the emulator is paused.

### AudioLatencyController

`AudioLatencyController` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:85-155]() is a simple proportional controller that adjusts the rodio sink playback speed to maintain a target audio latency:

| Parameter | Default | Purpose |
|---|---|---|
| `target_latency` | 50 ms | Desired queue latency |
| `tolerance` | 20 ms | Dead band (no correction within ±20 ms of target) |
| `kp` | 0.001 | Proportional gain |
| `min_speed` | 0.90 | Minimum playback speed |
| `max_speed` | 1.10 | Maximum playback speed |

When measured latency falls outside `[target − tolerance, target + tolerance]`, the error is multiplied by `kp` and added to the current speed. Speed is clamped to `[min_speed, max_speed]`. Within the tolerance band, speed is reset to 1.0.

This compensates for slight clock drift between the emulated CPU clock and the host audio sample rate.

### Volume and Mute Control

`SoundInterface::set_volume(s_idx, volume, muted)` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:355-372]() updates a source by index. When `muted = Some(true)`, the sink volume is set to 0.0 but `source.volume` retains the pre-mute level. This is driven from the GUI via `GuiVariableContext::SoundSource(s_idx)` events [crates/binaries/martypc_eframe/src/event_loop/egui_events.rs:127-138]().

`set_master_speed(speed)` [crates/binaries/martypc_eframe/src/sound/rodio_interface.rs:253-259]() applies a global speed multiplier to all sinks, used when the emulation speed slider is adjusted.

---

## Configuration Reference

The following `martypc.toml` keys control input and sound behavior:

| Key | Type | Default | Purpose |
|---|---|---|---|
| `emulator.audio.enabled` | bool | `true` | Enable sound output |
| `emulator.input.reverse_mouse_buttons` | bool | `false` | Swap L/R mouse buttons |
| `emulator.input.keyboard_joystick` | bool | `false` | Enable JoyKeys for joystick slot 0 at startup |
| `emulator.input.joystick_keys` | `Vec<JoyKeyEntry>` | — | Key-to-joystick-input bindings |
| `emulator.input.gamepad_auto_connect` | bool | `false` | Auto-assign first detected gamepad |
| `emulator.input.gamepad_dead_zone` | `Option<f32>` | `0.0` | Axis dead zone threshold |
| `emulator.input.hotkeys` | `Vec<HotkeyConfigEntry>` | — | Hotkey definitions |
| `machine.input.keyboard_layout` | `Option<String>` | `"US"` | Layout file suffix (e.g., `"DE"` → `keyboard_DE.toml`) |

Sources: [crates/lib/frontend/marty_config/src/lib.rs:148-152](), [crates/lib/frontend/marty_config/src/lib.rs:336-348]()

---

# Page: GUI Components and Debugger

# GUI Components and Debugger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs)
- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs)
- [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs](crates/binaries/martypc_eframe/src/event_loop/egui_update.rs)
- [crates/lib/frontend/marty_egui/src/lib.rs](crates/lib/frontend/marty_egui/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/debug.rs](crates/lib/frontend/marty_egui/src/menu/debug.rs)
- [crates/lib/frontend/marty_egui/src/menu/machine.rs](crates/lib/frontend/marty_egui/src/menu/machine.rs)
- [crates/lib/frontend/marty_egui/src/menu/media.rs](crates/lib/frontend/marty_egui/src/menu/media.rs)
- [crates/lib/frontend/marty_egui/src/menu/mod.rs](crates/lib/frontend/marty_egui/src/menu/mod.rs)
- [crates/lib/frontend/marty_egui/src/menu/show.rs](crates/lib/frontend/marty_egui/src/menu/show.rs)
- [crates/lib/frontend/marty_egui/src/state.rs](crates/lib/frontend/marty_egui/src/state.rs)
- [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs](crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs)
- [crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs](crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs)
- [crates/lib/frontend/marty_egui/src/windows/mod.rs](crates/lib/frontend/marty_egui/src/windows/mod.rs)
- [crates/lib/frontend/marty_egui/src/workspace.rs](crates/lib/frontend/marty_egui/src/workspace.rs)
- [crates/lib/frontend/marty_egui_common/src/lib.rs](crates/lib/frontend/marty_egui_common/src/lib.rs)
- [crates/marty_common/src/types/ui.rs](crates/marty_common/src/types/ui.rs)
- [crates/marty_core/src/cpu_808x/biu.rs](crates/marty_core/src/cpu_808x/biu.rs)
- [crates/marty_core/src/cpu_808x/cycle.rs](crates/marty_core/src/cpu_808x/cycle.rs)
- [crates/marty_core/src/cpu_808x/logging.rs](crates/marty_core/src/cpu_808x/logging.rs)
- [crates/marty_core/src/cpu_808x/mod.rs](crates/marty_core/src/cpu_808x/mod.rs)
- [crates/marty_core/src/cpu_common/mod.rs](crates/marty_core/src/cpu_common/mod.rs)
- [crates/marty_core/src/cpu_vx0/addressing.rs](crates/marty_core/src/cpu_vx0/addressing.rs)
- [crates/marty_core/src/cpu_vx0/cpu.rs](crates/marty_core/src/cpu_vx0/cpu.rs)
- [crates/marty_core/src/cpu_vx0/cycle.rs](crates/marty_core/src/cpu_vx0/cycle.rs)
- [crates/marty_core/src/cpu_vx0/decode_8080.rs](crates/marty_core/src/cpu_vx0/decode_8080.rs)
- [crates/marty_core/src/cpu_vx0/emulation_mode.rs](crates/marty_core/src/cpu_vx0/emulation_mode.rs)
- [crates/marty_core/src/cpu_vx0/execute_8080.rs](crates/marty_core/src/cpu_vx0/execute_8080.rs)
- [crates/marty_core/src/cpu_vx0/execute_extended.rs](crates/marty_core/src/cpu_vx0/execute_extended.rs)
- [crates/marty_core/src/cpu_vx0/mod.rs](crates/marty_core/src/cpu_vx0/mod.rs)
- [crates/marty_core/src/device_types/disk.rs](crates/marty_core/src/device_types/disk.rs)
- [crates/marty_core/src/devices/ata/ata_device.rs](crates/marty_core/src/devices/ata/ata_device.rs)
- [crates/marty_core/src/devices/ata/ata_identification.rs](crates/marty_core/src/devices/ata/ata_identification.rs)
- [crates/marty_core/src/devices/fantasy_ems.rs](crates/marty_core/src/devices/fantasy_ems.rs)
- [crates/marty_core/src/devices/hdc/jr_ide.rs](crates/marty_core/src/devices/hdc/jr_ide.rs)
- [crates/marty_core/src/devices/hdc/xebec.rs](crates/marty_core/src/devices/hdc/xebec.rs)
- [crates/marty_core/src/devices/hdc/xtide.rs](crates/marty_core/src/devices/hdc/xtide.rs)

</details>



## Purpose and Scope

This page documents the egui-based debug and viewer windows that make up MartyPC's interactive debugging interface. It covers the window management system, the `GuiState` aggregate struct, all `GuiWindow` variants and their corresponding control structs, the per-frame update pattern that pulls state from the emulation core, and the `GuiEvent` types used to write user edits back to the core.

This page does not cover the broader eframe event loop architecture or how `GuiEvent`s are dispatched — for that, see [Event Loop and GUI Events](#4.2). For display management (scaler/composite adjust, wgpu render targets), see [Display Management](#4.3).

---

## Architecture Overview

All debug windows live in the `marty_egui` crate ([crates/lib/frontend/marty_egui/src/]()), which is a pure-egui library with no direct dependency on a windowing backend. The binary crates (`martypc_eframe`, `martypc_desktop_wgpu`) host the update loop that feeds state into `marty_egui` each frame.

**Diagram: Component relationships across crates**

```mermaid
graph TD
    subgraph "Binary crate (martypc_eframe / martypc_desktop_wgpu)"
        Emulator["Emulator struct"]
        update_egui["update_egui()"]
        handle_egui_event["handle_egui_event()"]
    end

    subgraph "marty_egui crate"
        GuiState["GuiState"]
        GuiEventQueue["GuiEventQueue"]
        Controls["Control structs\n(CpuViewerControl, MemoryViewerControl, ...)"]
        WORKSPACE_WINDOWS["WORKSPACE_WINDOWS (BTreeMap)"]
    end

    subgraph "marty_core crate"
        Machine["Machine"]
        Cpu["Cpu trait impl"]
        BusInterface["BusInterface"]
        FantasyEmsCard["FantasyEmsCard"]
    end

    Emulator --> GuiState
    Emulator --> Machine
    Machine --> Cpu
    Machine --> BusInterface
    Machine --> FantasyEmsCard

    update_egui -->|"is_window_open() gate"| GuiState
    update_egui -->|"get_string_state()\nget_sw_data()\nget_step_over_breakpoint()"| Cpu
    update_egui -->|"dump_flat_tokens_ex()"| BusInterface
    update_egui -->|"get_ems_debug_state()\neval_virtual_address()\npeek_virtual_u8()"| FantasyEmsCard
    update_egui -->|"update_state() / set_memory() / etc."| Controls

    GuiState --> GuiEventQueue
    GuiEventQueue -->|"GuiEvent variants"| handle_egui_event
    handle_egui_event -->|"set_option() / write_byte() / etc."| Machine
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:1-200](), [crates/lib/frontend/marty_egui/src/state.rs:257-365](), [crates/lib/frontend/marty_egui/src/lib.rs:86-274]()

---

## Window Management

### `GuiWindow` Enum

Every openable panel is identified by a variant of the `GuiWindow` enum defined in `lib.rs`. The enum derives `EnumIter`, `Hash`, `Serialize`, and `Deserialize`, allowing it to be used as a `HashMap` key for open-state tracking and serialized as part of workspace persistence.

[crates/lib/frontend/marty_egui/src/lib.rs:102-133]()

### `WORKSPACE_WINDOWS` Static Registry

A `lazy_static!` `BTreeMap<GuiWindow, WorkspaceWindowDef>` maps each `GuiWindow` variant to metadata used at render time:

```rust
pub struct WorkspaceWindowDef {
    pub id: GuiWindow,
    pub title: &'static str,    // window title bar text
    pub menu: &'static str,     // label shown in Debug menu
    pub width: f32,             // default initial width
    pub resizable: bool,
}
```

[crates/lib/frontend/marty_egui/src/lib.rs:323-624]()

### `WorkspaceWindowState`

Runtime position and size are tracked per-window in `BTreeMap<GuiWindow, WorkspaceWindowState>` inside `GuiState`. This state is serializable for workspace save/restore.

[crates/lib/frontend/marty_egui/src/state.rs:234-255]()

### Open-State Gating

The update loop queries `is_window_open(GuiWindow::X)` before querying the emulation core for a window's data. This prevents unnecessary state extraction for closed windows.

---

## `GuiState` — The Central GUI Aggregate

`GuiState` in `state.rs` owns one instance of every control struct, all option maps, and the event queue. It is the single shared state object passed into every egui draw call.

[crates/lib/frontend/marty_egui/src/state.rs:257-365]()

Key fields:

| Field | Type | Purpose |
|---|---|---|
| `window_open_flags` | `HashMap<GuiWindow, bool>` | Open/closed state per window |
| `window_state` | `BTreeMap<GuiWindow, WorkspaceWindowState>` | Position/size per window |
| `option_flags` | `HashMap<GuiBoolean, bool>` | Toggle options (wait states, history, trace) |
| `option_enums` | `GuiEnumMap` | Context-keyed enum settings (aperture, scaler) |
| `event_queue` | `GuiEventQueue` | Outbound events to the frontend |
| `machine_state` | `MachineState` | Last-known machine run state |

---

## GUI Option Types

### `GuiBoolean`

Represents boolean options that the user can toggle from menus or the debug panel. Changes emit `GuiEvent::VariableChanged(ctx, GuiVariable::Bool(...))`.

| Variant | Effect |
|---|---|
| `CpuEnableWaitStates` | Enables/disables CPU memory wait state simulation |
| `CpuInstructionHistory` | Enables recording of executed instruction history |
| `CpuTraceLoggingEnabled` | Activates per-cycle trace logging to file |
| `TurboButton` | Removes emulation speed cap |
| `ShowBackBuffer` | Debug: renders the back buffer directly |
| `ShowRasterPosition` | Overlays current CRT raster beam position |

[crates/lib/frontend/marty_egui/src/lib.rs:148-157]()

### `GuiEnum` and `GuiVariableContext`

`GuiEnum` handles multi-value settings (display aperture, scaler mode, mouse capture mode, etc.). `GuiVariableContext` allows the same setting type to be stored independently per logical context (e.g., per display index, per serial port). The enum map key is a `(GuiVariableContext, Discriminant<GuiEnum>)` tuple.

[crates/lib/frontend/marty_egui/src/lib.rs:165-220]()

---

## Debug Window Catalog

The windows module ([crates/lib/frontend/marty_egui/src/windows/mod.rs]()) declares a submodule per window. The table below maps each `GuiWindow` variant to its control struct and module:

**Diagram: GuiWindow variants mapped to control structs**

```mermaid
graph LR
    subgraph "CPU / Execution"
        CpuControl_w["GuiWindow::CpuControl"] --> CpuControl_s["CpuControl\n(cpu_control.rs)"]
        CpuStateViewer_w["GuiWindow::CpuStateViewer"] --> CpuViewerControl_s["CpuViewerControl\n(cpu_state_viewer.rs)"]
        Disasm_w["GuiWindow::DisassemblyViewer"] --> DisassemblyControl_s["DisassemblyControl\n(disassembly_viewer.rs)"]
        IH_w["GuiWindow::InstructionHistoryViewer"] --> InstructionHistoryControl_s["InstructionHistoryControl\n(instruction_history_viewer.rs)"]
        CycleTrace_w["GuiWindow::CycleTraceViewer"] --> CycleTraceViewerControl_s["CycleTraceViewerControl\n(cycle_trace_viewer.rs)"]
        CallStack_w["GuiWindow::CallStack"] --> CallStackViewer_s["CallStackViewer\n(call_stack_viewer.rs)"]
        IVT_w["GuiWindow::IvtViewer"] --> IvtViewerControl_s["IvtViewerControl\n(ivt_viewer.rs)"]
    end
    subgraph "Memory"
        MemViewer_w["GuiWindow::MemoryViewer"] --> MemoryViewerControl_s["MemoryViewerControl\n(memory_viewer.rs)"]
        EMSMem_w["GuiWindow::EMSVirtualMemoryViewer"] --> EMSVirtualMemoryViewerControl_s["EMSVirtualMemoryViewerControl\n(ems_virtual_memory_viewer.rs)"]
    end
    subgraph "Peripheral State"
        PIT_w["GuiWindow::PitViewer"] --> PitViewerControl_s["PitViewerControl\n(pit_viewer.rs)"]
        PIC_w["GuiWindow::PicViewer"] --> PicViewerControl_s["PicViewerControl\n(pic_viewer.rs)"]
        PPI_w["GuiWindow::PpiViewer"] --> PpiViewerControl_s["PpiViewerControl\n(ppi_viewer.rs)"]
        DMA_w["GuiWindow::DmaViewer"] --> DmaViewerControl_s["DmaViewerControl\n(dma_viewer.rs)"]
        Serial_w["GuiWindow::SerialViewer"] --> SerialViewerControl_s["SerialViewerControl\n(serial_viewer.rs)"]
        IO_w["GuiWindow::IoStatsViewer"] --> IoStatsViewerControl_s["IoStatsViewerControl\n(io_stats_viewer.rs)"]
    end
    subgraph "Storage / Media"
        FDC_w["GuiWindow::FdcViewer"] --> FdcViewerControl_s["FdcViewerControl\n(fdc_viewer.rs)"]
        Floppy_w["GuiWindow::FloppyViewer"] --> FloppyViewerControl_s["FloppyViewerControl\n(floppy_viewer.rs)"]
        VHD_w["GuiWindow::VHDCreator"] --> VhdCreator_s["VhdCreator\n(vhd_creator.rs)"]
    end
    subgraph "EMS"
        FEMSS_w["GuiWindow::FantasyEMSStatsViewer"] --> FantasyEMSStatsViewerControl_s["FantasyEMSStatsViewerControl\n(fantasy_ems_stats_viewer.rs)"]
    end
    subgraph "Display / Data"
        DataVis_w["GuiWindow::DataVisualizer"] --> DataVisualizerControl_s["DataVisualizerControl\n(data_visualizer.rs)"]
        TextMode_w["GuiWindow::TextModeViewer"] --> TextModeViewer_s["TextModeViewer\n(text_mode_viewer.rs)"]
        Video_w["GuiWindow::VideoCardViewer"] --> VideoCardViewer_s["(videocard_viewer.rs)"]
        SN_w["GuiWindow::SnViewer"] --> SnViewerControl_s["SnViewerControl\n(sn_viewer.rs)"]
    end
```

Sources: [crates/lib/frontend/marty_egui/src/windows/mod.rs:1-65](), [crates/lib/frontend/marty_egui/src/state.rs:316-356]()

Full property table:

| `GuiWindow` Variant | Control Struct | Default Width | Resizable |
|---|---|---|---|
| `About` | `AboutDialog` | 400 | No |
| `CpuControl` | `CpuControl` | 300 | No |
| `CpuStateViewer` | `CpuViewerControl` | 400 | No |
| `DisassemblyViewer` | `DisassemblyControl` | 540 | No |
| `InstructionHistoryViewer` | `InstructionHistoryControl` | 540 | Yes |
| `CycleTraceViewer` | `CycleTraceViewerControl` | 600 | Yes |
| `CallStack` | `CallStackViewer` | 540 | Yes |
| `IvtViewer` | `IvtViewerControl` | 400 | No |
| `MemoryViewer` | `MemoryViewerControl` | 400 | No |
| `EMSVirtualMemoryViewer` | `EMSVirtualMemoryViewerControl` | 400 | No |
| `FantasyEMSStatsViewer` | `FantasyEMSStatsViewerControl` | 500 | No |
| `IoStatsViewer` | `IoStatsViewerControl` | 500 | No |
| `PitViewer` | `PitViewerControl` | 400 | No |
| `PicViewer` | `PicViewerControl` | 400 | No |
| `PpiViewer` | `PpiViewerControl` | 400 | No |
| `DmaViewer` | `DmaViewerControl` | 400 | No |
| `SerialViewer` | `SerialViewerControl` | 400 | No |
| `FdcViewer` | `FdcViewerControl` | 800 | No |
| `FloppyViewer` | `FloppyViewerControl` | 700 | No |
| `VideoCardViewer` | *(inline)* | 400 | No |
| `DataVisualizer` | `DataVisualizerControl` | 400 | No |
| `TextModeViewer` | `TextModeViewer` | 700 | No |
| `SnViewer` | `SnViewerControl` | 600 | No |
| `PerfViewer` | `PerformanceViewerControl` | 400 | No |
| `VHDCreator` | `VhdCreator` | 400 | No |
| `DeviceControl` | `DeviceControl` | 400 | No |
| `DelayAdjust` | `DelayAdjustControl` | 400 | No |
| `CompositeAdjust` *(use_display)* | `CompositeAdjustControl` | 400 | No |
| `ScalerAdjust` *(use_display)* | `ScalerAdjustControl` | 400 | No |

Sources: [crates/lib/frontend/marty_egui/src/lib.rs:331-624]()

---

## CPU State Viewer (`CpuViewerControl`)

`CpuViewerControl` is the primary register and flag inspector. Its source is in [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs]().

### Structure

```rust
pub struct CpuViewerControl {
    exec_control: Rc<RefCell<ExecutionControl>>,
    cpu_state: CpuStringState,
    reg_updated: bool,
    flag_updated: bool,
    paused_updates: u32,
}
```

It holds a reference to `ExecutionControl` to query the current run state (`Running`, `Paused`, `Stopped`), and a cached `CpuStringState` that is updated each frame the window is open.

### `CpuStringState`

`CpuStringState` is the core-side DTO ([crates/marty_core/src/cpu_common/mod.rs:258-300]()) serializing all register values and flag bits as strings. It is produced by `cpu.get_string_state()` and consumed by `cpu_viewer.update_state()`.

Fields include: `ah`, `al`, `ax`, `bh`, `bl`, `bx`, ..., `cs`, `ds`, `ss`, `es`, `pc`, `ip`, `flags`, individual flag strings (`c_fl`, `p_fl`, `a_fl`, `z_fl`, `s_fl`, `t_fl`, `i_fl`, `d_fl`, `o_fl`), `piq`, `instruction_count`, `cycle_count`, `dma_state`, `dram_refresh_cycle_period`, `dram_refresh_cycle_num`.

### Render Behavior

`draw()` queries `ExecutionControl::get_state()` each frame:

- **Running state**: calls `show_immutable_regs()` — all fields are read-only `TextEdit` widgets.
- **Paused state**: calls `show_mutable_regs()` — 16-bit registers (`AX`, `BX`, `CX`, `DX`, `SP`, `BP`, `SI`, `DI`, `CS`, `DS`, `SS`, `ES`, `IP`) are rendered as editable single-line fields. Committing a value emits `GuiEvent::Register16Update(Register16, u16)`. Flag checkboxes emit `GuiEvent::CpuFlagsUpdate(u16)`.

- **PIQ** (`piq` field) is always shown. When paused, a **Flush** button emits `GuiEvent::CpuFlushQueue`.
- **DMA Scheduler** subsection is rendered as a `CollapsingHeader` containing `dma_state`, `dram_refresh_cycle_period`, and `dram_refresh_cycle_num`.

[crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:62-155]()

**Diagram: CpuViewerControl data flow**

```mermaid
sequenceDiagram
    participant UE as "update_egui()"
    participant CPU as "Cpu impl (Intel808x)"
    participant CVC as "CpuViewerControl"
    participant UI as "egui UI"
    participant EQ as "GuiEventQueue"

    UE->>CPU: "get_string_state()"
    CPU-->>UE: "CpuStringState"
    UE->>CVC: "update_state(CpuStringState)"
    UI->>CVC: "draw(ui, events)"
    CVC->>UI: "TextEdit widgets (registers, flags, PIQ)"
    UI-->>CVC: "user edits value"
    CVC->>EQ: "GuiEvent::Register16Update(reg, val)"
    CVC->>EQ: "GuiEvent::CpuFlagsUpdate(flags)"
    CVC->>EQ: "GuiEvent::CpuFlushQueue"
```

Sources: [crates/lib/frontend/marty_egui/src/windows/cpu_state_viewer.rs:1-300](), [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:119-122]()

---

## Memory Viewer (`MemoryViewerControl`)

The memory viewer shows a hex dump of the flat 20-bit address space. The update path each frame:

1. `memory_viewer.get_address()` returns the current address string expression (e.g., `"CS:IP"` or `"F000:0"`) and the source of the last change.
2. `machine.cpu().eval_address(&expr)` resolves the expression to a flat `u32` address.
3. The address is rounded down to a 16-byte boundary.
4. `bus().dump_flat_tokens_ex(base, highlight_addr, viewport_len)` returns a `Vec<SyntaxToken>` for rendering.
5. `memory_viewer.set_memory(tokens)` stores them for the next `draw()` call.

The viewer accepts address expressions rather than only raw hex values, allowing symbolic references to CPU registers.

[crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:144-169]()

---

## EMS-Specific Viewers

### `EMSVirtualMemoryViewerControl`

This viewer shows the raw EMS device memory buffer rather than the CPU's physical address space. It uses `FantasyEmsCard::eval_virtual_address(&str)` to parse the address string, then reads bytes via `peek_virtual_u8(address)` — a non-side-effecting peek into the EMS card's `mem` vector.

[crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:172-215]()

The address expression parser in `eval_virtual_address` accepts 6-digit hex flat addresses (e.g., `"04000"`), matching a `FLAT_REX` regex.

[crates/marty_core/src/devices/fantasy_ems.rs:443-458]()

### `FantasyEMSStatsViewerControl`

Displays the EMS page register table. The core side produces `EMSDebugState` via `FantasyEmsCard::get_ems_debug_state()`, which includes:

- `current_page_index` — the currently selected page register index
- `current_page_set_register_lo_value` — the lo byte of the pending page set pair
- `page_index_auto_increment_on` — whether auto-increment is active
- `page_register_state: Vec<(u8, u16, usize)>` — `(page_index, segment_address, ems_physical_address)` for all 52 page registers

[crates/marty_core/src/devices/fantasy_ems.rs:127-135](), [crates/marty_core/src/devices/fantasy_ems.rs:418-435]()

---

## Disassembly Viewer (`DisassemblyControl`)

The disassembly viewer decodes instructions starting at CS:IP and renders them as syntax-highlighted token rows. The update loop feeds it the CPU's current segmented address and a slice of memory bytes from `BusInterface`. Instructions are decoded using the same `CpuType::decode()` path used by the emulation core.

[crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:1-400]()

---

## Instruction History and Cycle Trace Viewers

### `InstructionHistoryControl`

Shows recently executed instructions from the CPU's `instruction_history` ring buffer. History recording is enabled via the `GuiBoolean::CpuInstructionHistory` option (which maps to `CpuOption::InstructionHistory` in the core).

### `CycleTraceViewerControl`

Displays per-CPU-cycle bus state captured during trace recording. This requires `CpuTraceLoggingEnabled` to be active. The viewer renders columns for cycle number, T-state, bus status, address, data, queue operation, and I8288 signal states.

---

## Peripheral State Panels

These panels are straightforward state viewers: the update loop conditionally queries the corresponding device state struct each frame when the window is open. None of them expose editing.

| Window | Device Queried | State Type |
|---|---|---|
| `PitViewer` | PIT 8253/8254 | `PitDisplayState` |
| `PicViewer` | PIC 8259 | `PicStringState` |
| `PpiViewer` | PPI 8255 | (raw register fields) |
| `DmaViewer` | DMA 8237 | (channel state structs) |
| `SerialViewer` | UART 8250 | `SerialPortDescriptor` |
| `FdcViewer` | FDC µPD765 | (command/phase state) |
| `IoStatsViewer` | Bus I/O port table | per-port access counts |

---

## Floppy Viewer (`FloppyViewerControl`)

The floppy viewer renders a graphical visualization of a loaded disk image using the `fluxfox_egui` crate's render callback abstraction (`Arc<dyn RenderCallback>`). When a floppy is ejected, `floppy_viewer.clear_visualization(drive)` is called. The viewer is per-drive (index 0 or 1).

[crates/lib/frontend/marty_egui/src/state.rs:652-659]()

---

## Data Visualizer (`DataVisualizerControl`)

`DataVisualizerControl` renders memory contents as a configurable bitmap, useful for inspecting video RAM, sprite data, and other structured binary regions. It exposes a dump path setting (`set_dump_path`) for writing the current view to disk.

[crates/lib/frontend/marty_egui/src/state.rs:592-594]()

---

## Per-Frame Update Pattern

The update loop in `update_egui()` follows a consistent conditional-fetch pattern for every debug window:

```
if emu.gui.is_window_open(GuiWindow::X) {
    let state = emu.machine.some_device().get_state();
    emu.gui.x_viewer.update(state);
}
```

This ensures zero-cost for closed windows. The `draw()` call for each window then happens in the workspace rendering pass, separate from the update pass.

**Diagram: Per-frame update and draw pipeline**

```mermaid
sequenceDiagram
    participant EL as "eframe update()"
    participant UE as "update_egui()"
    participant GS as "GuiState"
    participant MC as "Machine / Devices"
    participant WS as "workspace draw pass"

    EL->>UE: "called each frame"
    UE->>GS: "is_window_open(GuiWindow::X)"
    alt "window is open"
        UE->>MC: "get_string_state() / get_device_state() / etc."
        MC-->>UE: "state DTO"
        UE->>GS: "x_viewer.update_state(dto)"
    end
    UE->>GS: "handle GuiEvent queue"
    GS-->>UE: "GuiEvent"
    UE->>MC: "apply event (set_option, write_byte, ...)"
    EL->>WS: "draw workspace windows"
    WS->>GS: "x_viewer.draw(ui, events)"
    GS->>GS: "GuiEventQueue.send(event)"
```

Sources: [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:46-400](), [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs:1-400]()

---

## Debug Menu

The Debug sub-menu ([crates/lib/frontend/marty_egui/src/menu/debug.rs]()) contains buttons that open most of the windows documented above. It also houses boolean toggle checkboxes wired to `GuiBoolean` options (`CpuEnableWaitStates`, `CpuInstructionHistory`, `CpuTraceLoggingEnabled`) and actions such as:

- **Dump VRAM / Dump Segment** → `GuiEvent::DumpVRAM`, `GuiEvent::DumpSegment(Register16)`
- **Dump All Memory** → `GuiEvent::DumpAllMem`
- **Reset I/O Stats** → `GuiEvent::ResetIOStats`
- **Start / Stop Recording Disassembly** → `GuiEvent::StartRecordingDisassembly`, `GuiEvent::StopRecordingDisassembly`
- **Trigger NMI / Parity Error** → `GuiEvent::SetNMI(true)`, `GuiEvent::TriggerParity`

[crates/lib/frontend/marty_egui/src/menu/debug.rs:34-200]()

---

# Page: Headless and Alternative Frontends

# Headless and Alternative Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/src/emulator/joystick_state.rs](crates/binaries/martypc_eframe/src/emulator/joystick_state.rs)
- [crates/binaries/martypc_eframe/src/emulator/mouse_state.rs](crates/binaries/martypc_eframe/src/emulator/mouse_state.rs)
- [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs](crates/binaries/martypc_eframe/src/emulator_builder/builder.rs)
- [crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/gilrs_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs](crates/binaries/martypc_eframe/src/input/null_gamepad_interface.rs)
- [crates/binaries/martypc_eframe/src/timestep_update.rs](crates/binaries/martypc_eframe/src/timestep_update.rs)
- [crates/binaries/martypc_headless/src/lib.rs](crates/binaries/martypc_headless/src/lib.rs)
- [crates/lib/frontend/marty_config/src/lib.rs](crates/lib/frontend/marty_config/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/input.rs](crates/lib/frontend/marty_egui/src/menu/input.rs)
- [crates/lib/frontend/marty_egui_eframe/src/context.rs](crates/lib/frontend/marty_egui_eframe/src/context.rs)
- [crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs](crates/lib/frontend/marty_frontend_common/src/types/gamepad.rs)
- [crates/marty_core/src/devices/serial.rs](crates/marty_core/src/devices/serial.rs)

</details>



## Purpose and Scope

This page documents the non-primary binary frontends in MartyPC: `martypc_headless`, `martypc_desktop_wgpu`, and `martypc_web_player_wgpu`. These are distinct from the primary `martypc_eframe` graphical frontend. They either omit the GUI entirely or use a different rendering stack.

For details on the primary graphical frontend's initialization, event loop, display management, input handling, and GUI components, see pages [4.1](), [4.2](), [4.3](), [4.4](), and [4.5]().

---

## Frontend Binary Inventory

The workspace defines five binary crates under `crates/binaries/`. This page covers three of them.

| Crate | Path | Primary Target | GUI | Purpose |
|-------|------|----------------|-----|---------|
| `martypc_eframe` | `crates/binaries/martypc_eframe` | native, wasm32 | egui | Primary graphical frontend (see page [4]()) |
| `martypc_headless` | `crates/binaries/martypc_headless` | native | none | Benchmark, test, fuzzer, and plain headless execution |
| `martypc_desktop_wgpu` | `crates/binaries/martypc_desktop_wgpu` | native | none or minimal | Alternative desktop frontend using wgpu directly |
| `martypc_web_player_wgpu` | `crates/binaries/martypc_web_player_wgpu` | wasm32 | none or minimal | Browser-based player using wgpu + WebAssembly |
| `martypc_launcher` | `crates/binaries/martypc_launcher` | native | platform | Launcher stub (not covered here) |

Sources: [Cargo.toml:1-21]()

---

**Workspace binary crate dependency overview**

```mermaid
graph TD
    martypc_headless["martypc_headless"]
    martypc_eframe["martypc_eframe"]
    martypc_desktop_wgpu["martypc_desktop_wgpu"]
    martypc_web_player_wgpu["martypc_web_player_wgpu"]
    marty_core["marty_core"]
    marty_frontend_common["marty_frontend_common"]
    marty_config["marty_config"]
    marty_egui["marty_egui"]
    display_manager_wgpu["display_manager_wgpu"]
    marty_scaler_wgpu["marty_scaler_wgpu"]
    marty_web_helpers["marty_web_helpers"]

    martypc_headless --> marty_core
    martypc_headless --> marty_frontend_common
    martypc_headless --> marty_config

    martypc_eframe --> marty_core
    martypc_eframe --> marty_frontend_common
    martypc_eframe --> marty_config
    martypc_eframe --> marty_egui
    martypc_eframe --> marty_web_helpers

    martypc_desktop_wgpu --> marty_core
    martypc_desktop_wgpu --> marty_frontend_common
    martypc_desktop_wgpu --> display_manager_wgpu
    martypc_desktop_wgpu --> marty_scaler_wgpu

    martypc_web_player_wgpu --> marty_core
    martypc_web_player_wgpu --> marty_frontend_common
    martypc_web_player_wgpu --> display_manager_wgpu
    martypc_web_player_wgpu --> marty_web_helpers
```

Sources: [Cargo.toml:1-21]()

---

## `martypc_headless`

### Overview

`martypc_headless` is a self-contained binary that initialises the emulator core and routes execution to one of several specialised run modes. It has no windowing, no audio output (by default), and no GUI. It is the intended target for CPU validation, benchmark measurement, test generation/execution, and inspection tasks.

The eframe frontend explicitly refuses the `headless` config flag rather than trying to implement headless execution inline; the comment in `EmulatorBuilder::build` states that "A true headless mode is probably best implemented as a separate front-end." ([crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:612-616]())

### Source Layout

| Module | File | Role |
|--------|------|------|
| `lib` | `src/lib.rs` | Entry point `run()`, shared types (`Counter`, `MouseData`, `JoystickData`, `KeyboardData`) |
| `emulator` | `src/emulator.rs` | `Emulator` struct and `EmuFlags` |
| `run_headless` | `src/run_headless.rs` | Default headless execution loop |
| `run_benchmark` | `src/run_benchmark.rs` | Benchmark execution |
| `run_fuzzer` | `src/run_fuzzer.rs` | Instruction fuzzer (requires `arduino_validator`) |
| `cpu_test::gen_tests` | `src/cpu_test/gen_tests.rs` | Test generation |
| `cpu_test::run_tests` | `src/cpu_test/run_tests.rs` | Test execution |
| `cpu_test::process_tests` | `src/cpu_test/process_tests.rs` | Test result processing |

Sources: [crates/binaries/martypc_headless/src/lib.rs:34-57]()

### Initialisation

The entry point `run()` [crates/binaries/martypc_headless/src/lib.rs:269-600]() performs the following steps in order:

1. Call `marty_config::read_config_file("./martypc.toml")` to parse the main config and overlay CLI arguments.
2. Construct `ResourceManager::from_config()` with the resolved base directory and path entries.
3. Construct `MachineManager::new()`, then call `load_configs()` using `pollster::FutureExt::block_on()` (synchronous async via pollster, not a full async runtime).
4. Resolve benchmark vs. standard config name and overlays.
5. Construct `RomManager::new()`, call `load_defs()`, then `scan()`, then `resolve_rom_sets()`.
6. Construct `FloppyManager`, `VhdManager`, `CartridgeManager` and scan their respective resource directories.
7. Enumerate host serial ports via `serialport::available_ports()`.
8. Dispatch to the appropriate run mode function.

> **Note:** Unlike `martypc_eframe`, `martypc_headless` does not use the `EmulatorBuilder` pattern. A `TODO` comment at [crates/binaries/martypc_headless/src/lib.rs:272]() acknowledges this as future work.

Async operations use `pollster::FutureExt::block_on()` rather than an async runtime. This keeps the headless frontend synchronous and avoids executor overhead.

Sources: [crates/binaries/martypc_headless/src/lib.rs:269-600]()

---

**`martypc_headless` initialisation and mode dispatch**

```mermaid
flowchart TD
    A["run()"] --> B["marty_config::read_config_file()"]
    B --> C["ResourceManager::from_config()"]
    C --> D["MachineManager::load_configs()\nblock_on()"]
    D --> E["RomManager::scan() + resolve_rom_sets()\nblock_on()"]
    E --> F["FloppyManager + VhdManager + CartridgeManager scan"]
    F --> G{"emulator.fuzzer\nfeature=arduino_validator"}
    G -- "true" --> H["run_fuzzer()"]
    G -- "false" --> I{"tests.test_mode\nfeature=cpu_validator"}
    I -- "Generate\narduino_validator" --> J["run_gentests()"]
    I -- "Run / Validate\ncpu_tests" --> K["run_runtests()"]
    I -- "Process\narduino_validator" --> L["run_processtests()"]
    I -- "None" --> M{"emulator.benchmark_mode"}
    M -- "true" --> N["run_benchmark()"]
    M -- "false" --> O["run_headless()"]
```

Sources: [crates/binaries/martypc_headless/src/lib.rs:557-600]()

---

### Shared Types in `lib.rs`

Several types are defined directly in `lib.rs` as lightweight alternatives to the richer types in `martypc_eframe`.

**`Counter`** — tracks per-frame and per-second performance statistics:

| Field | Type | Description |
|-------|------|-------------|
| `frame_count` | `u64` | Total rendered frames |
| `cycle_count` | `u64` | Total CPU cycles |
| `instr_count` | `u64` | Total CPU instructions |
| `current_ups` | `u32` | Updates per second |
| `current_cps` | `u64` | Cycles per second |
| `cpu_mhz` | `f64` | Measured CPU MHz |
| `cycles_per_frame` | `u32` | Cycles executed this frame |
| `emulation_time` | `Duration` | Time spent in emulation per frame |
| `render_time` | `Duration` | Time spent rendering per frame |

`MouseData`, `JoystickData`, and `KeyboardData` hold raw input state and are simpler than the eframe counterparts (`MouseState`, `JoystickState`, `KeyboardData` in `martypc_eframe`). `JoystickData` supports keyboard-based joystick emulation via `JoyKeyEntry` bindings but no physical gamepad backend.

Sources: [crates/binaries/martypc_headless/src/lib.rs:88-268]()

---

### Operating Modes

The mode selected determines which function `run()` delegates to. Mode priority follows the order below; the first matching condition wins.

| Priority | Mode | Activating Config | Required Feature | Function |
|----------|------|-------------------|------------------|----------|
| 1 | Fuzzer | `emulator.fuzzer = true` | `arduino_validator` | `run_fuzzer()` |
| 2 | Generate tests | `tests.test_mode = Generate` | `arduino_validator` | `run_gentests()` |
| 3 | Run / Validate tests | `tests.test_mode = Run` or `Validate` | `cpu_tests` | `run_runtests()` |
| 4 | Process tests | `tests.test_mode = Process` | `arduino_validator` | `run_processtests()` |
| 5 | Benchmark | `emulator.benchmark_mode = true` | none | `run_benchmark()` |
| 6 | Headless | (default) | none | `run_headless()` |

`TestMode` is defined in `marty_config` [crates/lib/frontend/marty_config/src/lib.rs:88-118]() with variants `None`, `Generate`, `Run`, `Validate`, `Process`.

Sources: [crates/binaries/martypc_headless/src/lib.rs:557-599](), [crates/lib/frontend/marty_config/src/lib.rs:88-118]()

---

### Benchmark Mode

Benchmark mode runs the emulator without a display and reports performance metrics. It is activated by `emulator.benchmark_mode = true` in `martypc.toml`, or by the `--benchmark` CLI flag.

When benchmark mode is enabled, the machine configuration is sourced from the `[emulator.benchmark]` section rather than `[machine]`. This allows a stable, reproducible configuration independent of the user's normal machine settings.

The `Benchmark` struct ([crates/lib/frontend/marty_config/src/lib.rs:244-252]()):

| Field | Type | Description |
|-------|------|-------------|
| `config_name` | `String` | Machine config name to use for the benchmark |
| `config_overlays` | `Option<Vec<String>>` | Config overlays to apply |
| `prefer_oem` | `bool` | Prefer OEM ROM sets |
| `end_condition` | `BenchmarkEndCondition` | Stopping criterion (from `marty_frontend_common`) |
| `timeout` | `Option<u32>` | Maximum run time in seconds |
| `cycles` | `Option<u64>` | Target CPU cycle count |

`run_benchmark()` receives the pre-built `machine_config_file`, `rom_manifest`, `resource_manager`, `rom_manager`, and `floppy_manager` from `run()` rather than reinitialising them.

Sources: [crates/binaries/martypc_headless/src/lib.rs:590-598](), [crates/lib/frontend/marty_config/src/lib.rs:244-252]()

---

### Test Mode

Test mode runs automated CPU instruction tests. Three sub-modes exist:

- **Generate** (`run_gentests`): Connects to an Arduino8088 hardware validator, generates test vectors, and writes them to JSON files. Requires the `arduino_validator` feature.
- **Run / Validate** (`run_runtests`): Loads previously generated JSON test files, executes each instruction in the emulated CPU, and compares results. Requires the `cpu_tests` feature.
- **Process** (`run_processtests`): Post-processes raw test output files, typically to condense or reformat them. Requires `arduino_validator`.

For a detailed description of the CPU validation and testing infrastructure, see page [3.1.3]().

The `Tests` struct in `marty_config` ([crates/lib/frontend/marty_config/src/lib.rs:254-286]()) controls test behaviour with fields for CPU type, seed, opcode ranges, output paths, and per-category validation flags.

Sources: [crates/binaries/martypc_headless/src/lib.rs:563-588](), [crates/lib/frontend/marty_config/src/lib.rs:254-286]()

---

### Headless Execution Loop

When no specialised mode is triggered, `run_headless()` in `src/run_headless.rs` runs the emulator in a bare loop. The machine is built with `MachineBuilder` using the same configuration sequence as the eframe frontend, but without any display manager, render callback, GUI state, or sound interface.

The machine construction at the end of `run()` proceeds as:

1. Convert `machine_config_file` to `MachineConfiguration` via `to_machine_config()`.
2. Resolve CPU trace file path under the `trace` resource directory.
3. Resolve keyboard layout file path under the `keyboard_layout` resource directory.
4. Construct `MachineBuilder` with core config, machine config, ROM manifest, trace mode, trace log, and keyboard layout.
5. Call `MachineBuilder::build()` to produce a `Machine`.

Sources: [crates/binaries/martypc_headless/src/lib.rs:601-]()

---

## `martypc_desktop_wgpu`

`martypc_desktop_wgpu` (`crates/binaries/martypc_desktop_wgpu`) is an alternative desktop frontend that uses wgpu directly rather than through eframe. It relies on the `display_manager_wgpu` and `marty_scaler_wgpu` library crates in the workspace, which implement the `DisplayBackend` trait and scaler pipeline independently of eframe's widget system.

This frontend targets native desktop platforms. Unlike the eframe frontend, it does not use egui for rendering or the `EmulatorBuilder` pattern from `martypc_eframe`. It is appropriate in situations where the eframe overhead is undesirable or where a custom windowing setup via `winit` + `wgpu` is preferred.

Detailed documentation of this frontend requires examination of its source files, which are not included in the current reference set.

Sources: [Cargo.toml:18-20]()

---

## `martypc_web_player_wgpu`

`martypc_web_player_wgpu` (`crates/binaries/martypc_web_player_wgpu`) is the WebAssembly browser target. It compiles to `wasm32-unknown-unknown` and is bundled using Trunk.

### Web-Specific Resource Loading

Unlike native builds, which load config and resources from the local filesystem, the web player fetches everything over HTTP:

- The main config TOML is fetched via URL using `marty_web_helpers::fetch_file()`.
- A file manifest (a list of available remote resources) is fetched and loaded into the `ResourceManager` via `load_manifest()`. This gives the resource manager a virtual view of available server-side files.
- ROM data, floppy images, and other media are fetched on demand.
- An optional virtual filesystem zip can be mounted via `config.emulator.virtual_fs` and `resource_manager.mount_overlay()`.

The `EmulatorBuilder` in `martypc_eframe` demonstrates the pattern used for web init ([crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:256-280]()):

```
BuildPlatform::Web
  └── with_toml_config_url(url)
  └── with_toml_manifest_url(manifest_url)
  └── build() ──► marty_web_helpers::fetch_file()
                ──► ResourceManager::load_manifest()
                ──► ResourceManager::mount_overlay()
```

### Build and Deployment

The workspace pins `wasm-bindgen` to an exact version matching Trunk's bundled version ([Cargo.toml:67]()), as version mismatches cause linker errors. The web player's output directories (`wasm/` and `web/bin`) are excluded from version control.

Configuration overrides for the web build come from URL query parameters rather than CLI arguments. This is handled by `web_config::parse_query_params()` in `marty_config`, which mirrors the `CmdLineArgs` struct used in native builds.

Sources: [Cargo.toml:19](), [Cargo.toml:63-72](), [crates/lib/frontend/marty_config/src/lib.rs:42-43](), [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:256-280](), [.gitignore:32](), [.gitignore:104-105]()

---

**Web player initialisation vs. native initialisation**

```mermaid
flowchart LR
    subgraph native["Native (martypc_headless / martypc_eframe)"]
        na["read_config_file(path)"]
        nb["ResourceManager::from_config()"]
        nc["rom_manager.scan()\n(local filesystem)"]
        na --> nb --> nc
    end

    subgraph web["Web (martypc_web_player_wgpu)"]
        wa["fetch_file(config_url)\nmarty_web_helpers"]
        wb["ResourceManager::load_manifest(url)"]
        wc["ResourceManager::mount_overlay()\nvirtual_fs zip"]
        wa --> wb --> wc
    end

    native --> marty_core["marty_core\nMachine::run()"]
    web --> marty_core
```

Sources: [crates/binaries/martypc_eframe/src/emulator_builder/builder.rs:219-282](), [crates/lib/frontend/marty_config/src/lib.rs:530-581]()

---

## Relationship to `marty_core`

All frontends — headless, desktop-wgpu, and web — share the same `marty_core` emulation layer. The frontend's only responsibilities are:

1. Parsing configuration and constructing a `MachineBuilder`.
2. Calling `Machine::run(cycles, exec_control)` on a schedule.
3. Optionally rendering video output, routing audio samples, and dispatching input.

The headless frontend omits step 3 entirely or performs it minimally (e.g., no audio, no display). This separation is enforced by the `marty_core` design: the `Machine` struct has no direct dependency on any frontend crate.

For a description of the `Machine` execution loop and `BusInterface`, see page [3.2]().

Sources: [crates/binaries/martypc_headless/src/lib.rs:60-66]()

---

# Page: Development and Tooling

# Development and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [.github/workflows/windows7.yml](.github/workflows/windows7.yml)
- [.gitignore](.gitignore)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Cargo.toml](Cargo.toml)
- [crates/binaries/martypc_eframe/Cargo.toml](crates/binaries/martypc_eframe/Cargo.toml)

</details>



This page covers the developer-facing infrastructure for working on MartyPC: the VS Code task and launch configuration files, GitHub Actions CI workflows, Cargo build profiles, feature flags, the WebAssembly deployment workflow, and the `condense.py` test post-processing script.

For information on building MartyPC as a user, see page [2](#2) (Getting Started) and [2.1](#2.1) (Building MartyPC). For documentation on what the CPU validator and test infrastructure actually does, see [3.1.3](#3.1.3).

---

## VS Code Tasks

The file [.vscode/tasks.json:1-284]() defines the full set of build tasks available under **Terminal → Run Task** in VS Code. All tasks use either the `cargo` task type or the `shell` task type and belong to the `build` group.

### Build Task Reference

| Label | Type | Target | Notes |
|---|---|---|---|
| `rust: cargo build` | cargo | debug, default features | Basic development build |
| `rust: cargo build release` | cargo | `--release`, default features | Standard release build |
| `rust: cargo build release with EGA` | cargo | `-r --features ega` | Release with EGA video card |
| `rust: cargo build with validator` | cargo | `--features cpu_validator,arduino_validator` | Debug build with hardware validator |
| `rust: cargo build release with validator` | cargo | `-r --features cpu_validator,arduino_validator` | Release with hardware validator |
| `rust: cargo build wasm32` | cargo | `--target wasm32-unknown-unknown` | WASM debug build |
| `rust: cargo build release wasm32` | cargo | `--release --target wasm32-unknown-unknown` | WASM release build |
| `rust: wasm-pack martypc player release wasm32` | shell | `wasm-pack build --release --target web` | Packages WASM via wasm-pack |
| `rust: build and install martypc player release wasm32` | shell | depends on wasm-pack + install tasks | Full build-and-deploy chain |
| `rust: install martypc wasm player web files` | shell | copies `/web/*` to `MARTYPC_WEB_DIR` | Deploys HTML/JS shims |
| `runCondenseScript` | shell | `python tests/tools/condense.py tests/v1` | Post-processes CPU test output |

Sources: [.vscode/tasks.json:1-284]()

---

### Task Dependency Graph

**Title: VS Code WASM Build Task Dependencies**

```mermaid
graph TD
    A["rust: build and install martypc player release wasm32"]
    B["rust: wasm-pack martypc player release wasm32"]
    C["rust: install martypc wasm player web files"]
    D["wasm-pack build --release --target web\n(cwd: frontends/martypc_pixels_wasm32)"]
    E["xcopy/cp pkg/* to MARTYPC_WEB_DIR"]
    F["xcopy/cp web/* to MARTYPC_WEB_DIR"]

    A --> B
    A --> C
    B --> D
    C --> B
    C --> F
    D --> E
```

Sources: [.vscode/tasks.json:93-204]()

---

## VS Code Launch Configurations

[.vscode/launch.json:1-512]() defines all debugger launch configurations for the `CodeLLDB` extension. Each configuration invokes `cargo build` with a specific set of feature flags, then launches the resulting binary with a specified working directory and environment variables.

### Launch Configuration Reference

| Name | Build Mode | Key Features | Config File Arg | RUST_LOG Level |
|---|---|---|---|---|
| `Release executable 'martypc'` | release | `devtools` | *(none)* | `marty_core::cpu_808x=trace` |
| `Release executable 'martypc', EGA` | release | `devtools,ega` | `martypc_ega.toml` | `wgpu_core=error` |
| `Debug executable 'martypc', EGA` | debug | `devtools,ega` | `martypc_ega.toml` | `wgpu_core=error` |
| `Release executable 'martypc', GLaBIOS` | release | `devtools` | `martypc_glabios.toml` | `devices::dma=trace` |
| `Debug executable 'martypc'` | debug | `devtools` | *(none)* | `marty_core=debug` |
| `Debug executable 'martypc', run specified program` | debug | *(none)* | `marty_runprog.toml` | `marty_core=debug` |
| `Debug executable 'martypc' with validator on` | debug | `cpu_validator arduino_validator` | *(none)* | `martypc=trace` |
| `Debug executable 'martypc' with validator on, run specified program` | debug | `cpu_validator arduino_validator` | `marty_runprog.toml` | `marty_core=debug` |
| `Release executable 'martypc', generate tests` | release | `cpu_validator arduino_validator` | `martypc_gentests.toml` | `marty_core=trace` |
| `Debug executable 'martypc', generate tests` | debug | `cpu_validator arduino_validator` | `martypc_gentests.toml` | `marty_core=trace` |
| `Debug executable 'martypc', validate JSON tests` | debug | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=trace` |
| `Release executable 'martypc', validate JSON tests` | release | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=trace` |
| `Release executable 'martypc', quick-run JSON tests` | release | `cpu_validator arduino_validator` | `martypc_runtests.toml` | `marty_core=warn` |
| `Release executable 'martypc', process JSON tests` | release | `cpu_validator arduino_validator` | `martypc_processtests.toml` | `marty_core=trace` |
| `Debug executable 'martypc' in fuzzer mode` | debug | `cpu_validator arduino_validator` | `marty_fuzzer.toml` | `marty_core=debug` |
| `Release executable 'martypc' release candidate` | release | *(none)* | *(none)* | `naga=error,wgpu_core=error` |
| `Debug unit tests in executable 'martypc'` | test | *(none)* | *(none)* | *(none)* |

All configurations set `RUST_BACKTRACE=1` and `RUST_LOG_STYLE=always`. The `cwd` is `${workspaceFolder}` except for the two "release candidate" configurations, which use `${workspaceFolder}/releases/0_1_4/`.

Sources: [.vscode/launch.json:1-512]()

---

### Launch Configuration Groups by Purpose

**Title: Launch Configuration Groupings by Purpose**

```mermaid
graph LR
    subgraph "Normal Execution"
        L1["Release 'martypc'\n(devtools)"]
        L2["Release 'martypc', EGA\n(devtools,ega)"]
        L3["Debug 'martypc'\n(devtools)"]
        L4["Debug 'martypc', EGA\n(devtools,ega)"]
        L5["Release 'martypc', GLaBIOS\n(devtools)"]
        L6["Debug 'martypc', run program"]
    end

    subgraph "CPU Validation"
        V1["Debug + validator\n(cpu_validator arduino_validator)"]
        V2["Debug + validator,\nrun program"]
        V3["Debug, fuzzer mode\n(marty_fuzzer.toml)"]
    end

    subgraph "Test Generation and Execution"
        T1["Release, generate tests\n(martypc_gentests.toml)"]
        T2["Debug, generate tests\n(martypc_gentests.toml)"]
        T3["Debug, validate JSON tests\n(martypc_runtests.toml)"]
        T4["Release, validate JSON tests\n(martypc_runtests.toml)"]
        T5["Release, quick-run JSON tests\n(martypc_runtests.toml)"]
        T6["Release, process JSON tests\n(martypc_processtests.toml)"]
    end

    subgraph "Unit Tests"
        U1["Debug unit tests\n(cargo test)"]
    end
```

Sources: [.vscode/launch.json:1-512]()

---

## Cargo Build Profiles

[Cargo.toml:176-188]() defines three relevant build profiles:

| Profile | `opt-level` | `lto` | `strip` | Notes |
|---|---|---|---|---|
| `dev` (dependencies only) | `3` | — | — | Speeds up debug builds by optimizing third-party crates |
| `release` | `3` | false | false | Standard release |
| `release-lto` | `3` | `true` | `true` | Used by all CI workflows; produces smallest, fastest binary |

The `release-lto` profile is invoked in CI as `cargo build --profile release-lto`.

Sources: [Cargo.toml:176-188]()

---

## Feature Flags

Feature flags for the primary `martypc_eframe` binary are declared in [crates/binaries/martypc_eframe/Cargo.toml:111-150](). They control optional hardware emulation, rendering backends, audio, input, and development tooling.

### Feature Flag Reference

| Flag | Default | Enables |
|---|---|---|
| `all_video_cards` | yes | `ega`, `vga` |
| `ega` | via `all_video_cards` | EGA video card emulation across `marty_core`, `marty_frontend_common`, `marty_videocard_renderer` |
| `vga` | via `all_video_cards` | VGA video card emulation (same crates) |
| `sound` | yes | `rodio` audio output, `marty_core/sound` |
| `opl` | yes | OPL2/OPL3 synthesis via `marty_core/opl` |
| `use_wgpu` | yes | wgpu rendering backend through `eframe`, `display_manager_eframe`, `marty_frontend_common`, `marty_display_common` |
| `use_glow` | no | OpenGL (glow) rendering backend |
| `use_winit` | yes | Raw winit input via `egui-winit` |
| `use_gilrs` | yes | Gamepad support via `gilrs` and `marty_frontend_common/use_gilrs` |
| `gilrs_default` | yes | Enables `gilrs/default` backend (Linux evdev, etc.) |
| `use_serialport` | yes | Serial port support for the validator and serial mouse |
| `devtools` | no | Internal debugging UI panels via `marty_egui/devtools` |
| `arduino_validator` | no | Arduino8088 hardware validator client via `marty_core/arduino_validator` |
| `cpu_validator` | no | CPU validation infrastructure via `marty_core/cpu_validator` |
| `win7` | no | Windows 7 compatibility — uses `gilrs/xinput` instead of the default backend |
| `devmode` | no | Enables `marty_core/cpu_trace_comments`; may be unstable |
| `markdown` | no | Markdown rendering in UI via `egui_commonmark` |
| `shader_ui` | no | Scaler/shader parameter UI via `marty_egui/scaler_ui` |
| `wasm_glow` | no | Preset for WASM with glow backend: `all_video_cards,sound,use_glow,use_gilrs` |
| `wasm_wgpu` | no | Preset for WASM with wgpu backend: `all_video_cards,sound,use_wgpu,use_gilrs` |

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

### Feature Flag Dependency Map

**Title: martypc_eframe Feature Flag Propagation**

```mermaid
graph TD
    ALL["all_video_cards"] --> EGA["ega"]
    ALL --> VGA["vga"]

    EGA --> CORE_EGA["marty_core/ega"]
    EGA --> FE_EGA["marty_frontend_common/ega"]
    EGA --> VR_EGA["marty_videocard_renderer/ega"]

    VGA --> CORE_VGA["marty_core/vga"]
    VGA --> FE_VGA["marty_frontend_common/vga"]
    VGA --> VR_VGA["marty_videocard_renderer/vga"]

    SOUND["sound"] --> RODIO["dep:rodio"]
    SOUND --> CORE_SOUND["marty_core/sound"]

    USE_WGPU["use_wgpu"] --> EFRAME_WGPU["eframe/wgpu"]
    USE_WGPU --> FE_WGPU["marty_frontend_common/use_wgpu"]
    USE_WGPU --> DC_WGPU["marty_display_common/use_wgpu"]
    USE_WGPU --> DM_WGPU["display_manager_eframe/use_wgpu"]

    USE_GILRS["use_gilrs"] --> GILRS_DEP["dep:gilrs"]
    USE_GILRS --> FE_GILRS["marty_frontend_common/use_gilrs"]

    DEVTOOLS["devtools"] --> EGUI_DEV["marty_egui/devtools"]

    CPU_VAL["cpu_validator"] --> CORE_VAL["marty_core/cpu_validator"]
    ARD_VAL["arduino_validator"] --> CORE_ARD["marty_core/arduino_validator"]

    WIN7["win7"] --> GILRS_XINPUT["gilrs/xinput"]
```

Sources: [crates/binaries/martypc_eframe/Cargo.toml:111-150]()

---

## GitHub Actions CI Workflows

Four workflow files automate building and artifact upload on every push to `main` (excluding `*.md` changes) and on pull requests.

### Workflow Summary

| File | Trigger | Runner | Toolchain | Build Command | Artifact Name |
|---|---|---|---|---|---|
| `windows.yml` | push/PR | `windows-2022` | nightly (MSYS2 MINGW64) | `cargo build --profile release-lto` | `martypc-windows-gha` |
| `windows7.yml` | push/PR | `windows-2022` | nightly 1.85.0 (MSVC) | `cargo build --profile release-lto --no-default-features --features win7,...` | `martypc-windows7-gha` |
| `linux.yml` | push/PR | `ubuntu-22.04` | nightly | `cargo build --profile release-lto` | `martypc-linux-gha` |
| `macos.yml` | push/PR | `macos-14` (ARM), `macos-13` (x86) | nightly | `cargo build --profile release-lto` | `martypc-<job>-gha<run>` |

### Platform-Specific Details

**Windows (MSYS2)** — [.github/workflows/windows.yml:1-66]()  
Uses `msys2/setup-msys2@v2` with `MINGW64`. Sets `RUSTFLAGS: -C target-feature=+crt-static` for a statically-linked binary. Rust nightly installed via `rustup-init.sh` targeting `x86_64-pc-windows-gnu`.

**Windows 7** — [.github/workflows/windows7.yml:1-60]()  
Uses the MSVC toolchain via `ilammy/msvc-dev-cmd@v1`. Downloads Rust 1.85.0 nightly as an MSI from a third-party mirror. Feature set omits `all_video_cards` and `devtools`; explicitly enables `win7` to use `gilrs/xinput` for Windows 7 controller compatibility. Also sets `RUSTFLAGS: -C target-feature=+crt-static`.

**Linux** — [.github/workflows/linux.yml:1-76]()  
Installs system dependencies via `apt`: `pkg-config libasound2-dev libudev-dev libc-dev libx11-dev libclang-dev`. Uses a `actions/cache@v4` step to cache `~/.cargo/registry`, `~/.cargo/git`, and `target/`. Packages the `install/` directory as a `.tar` to preserve file permissions.

**macOS** — [.github/workflows/macos.yml:1-96]()  
Two jobs: `macos-14` (ARM, `aarch64-apple-darwin`) and `macos-13` (x86, `x86_64-apple-darwin`). The x86 job explicitly passes `--features use_winit,use_wgpu,sound,opl` to override the default feature set. Both package output as `.tar` for the same permissions reason as Linux.

Sources: [.github/workflows/windows.yml:1-66](), [.github/workflows/windows7.yml:1-60](), [.github/workflows/linux.yml:1-76](), [.github/workflows/macos.yml:1-96]()

---

### CI Workflow Pipeline

**Title: GitHub Actions CI Build and Artifact Pipeline**

```mermaid
flowchart TD
    PUSH["push to main\nor pull_request"]

    PUSH --> WF_WIN["windows.yml\n(windows-2022, MSYS2 MINGW64)"]
    PUSH --> WF_WIN7["windows7.yml\n(windows-2022, MSVC)"]
    PUSH --> WF_LIN["linux.yml\n(ubuntu-22.04)"]
    PUSH --> WF_MAC_ARM["macos.yml\n(macos-14, ARM)"]
    PUSH --> WF_MAC_X86["macos.yml\n(macos-13, x86)"]

    WF_WIN --> BUILD_WIN["cargo build --profile release-lto\n(RUSTFLAGS: +crt-static)"]
    WF_WIN7 --> BUILD_WIN7["cargo build --profile release-lto\n--no-default-features\n--features win7,use_winit,use_wgpu,...\n(RUSTFLAGS: +crt-static)"]
    WF_LIN --> APT["apt install\npkg-config libasound2-dev\nlibudev-dev libx11-dev libclang-dev"]
    APT --> BUILD_LIN["cargo build --profile release-lto"]
    WF_MAC_ARM --> BUILD_MAC_ARM["cargo +nightly build --profile release-lto"]
    WF_MAC_X86 --> BUILD_MAC_X86["cargo +nightly build --profile release-lto\n--features use_winit,use_wgpu,sound,opl"]

    BUILD_WIN --> ART_WIN["artifact: martypc-windows-gha\n(zip)"]
    BUILD_WIN7 --> ART_WIN7["artifact: martypc-windows7-gha\n(zip)"]
    BUILD_LIN --> ART_LIN["artifact: martypc-linux-gha\n(martypc.tar)"]
    BUILD_MAC_ARM --> ART_MAC_ARM["artifact: martypc-macos-arm-gha<run>\n(martypc.tar)"]
    BUILD_MAC_X86 --> ART_MAC_X86["artifact: martypc-macos-x86-gha<run>\n(martypc.tar)"]
```

Sources: [.github/workflows/windows.yml:1-66](), [.github/workflows/windows7.yml:1-60](), [.github/workflows/linux.yml:1-76](), [.github/workflows/macos.yml:1-96]()

---

## WebAssembly Deployment Workflow

The WASM target is built with `wasm-pack` rather than directly with `cargo`. The VS Code task `rust: wasm-pack martypc player release wasm32` [.vscode/tasks.json:94-110]() runs:

```
wasm-pack build --release --target web
```

from the directory `frontends/martypc_pixels_wasm32`. This produces a `pkg/` directory containing the compiled `.wasm` file and JavaScript bindings.

The follow-up task `rust: install martypc wasm player web files` [.vscode/tasks.json:167-204]() copies the static HTML/JS shim files from `frontends/martypc_pixels_wasm32/web/` to the deployment directory specified by the `MARTYPC_WEB_DIR` environment variable. On Windows this uses `xcopy /E /Y`; on Linux/macOS it uses `cp -R`.

The `.gitignore` excludes the generated `wasm/` output directory at `frontends/martypc_web_player_wgpu/wasm/` [.gitignore:32]() and the built web binaries at `frontends/martypc_web_player_wgpu/web/bin` [.gitignore:105](), keeping generated WASM artifacts out of version control.

Sources: [.vscode/tasks.json:94-204](), [.gitignore:32-105]()

---

## Test Post-Processing: `condense.py`

The task `runCondenseScript` [.vscode/tasks.json:279-283]() invokes:

```
python ${workspaceFolder}/tests/tools/condense.py ${workspaceFolder}/tests/v1
```

This script is located at `tests/tools/condense.py`. Its purpose is to post-process CPU test output (located under `tests/v1/`) after a test generation or validation run. The script path is whitelisted in `.gitignore` [.gitignore:37]() with `!/tests/tools` to keep the tools directory present even though most test output files are excluded.

Several launch configurations reference a commented-out `"postDebugTask": "runCondenseScript"` [.vscode/launch.json:321](), indicating the script was intended to run automatically after test generation sessions.

For details on what these tests contain and how they are generated, see [3.1.3](#3.1.3) (CPU Validation and Fuzzing).

Sources: [.vscode/tasks.json:279-283](), [.gitignore:24-37](), [.vscode/launch.json:319-322]()

---

## `.gitignore` Conventions

The `.gitignore` [.gitignore:1-117]() excludes several categories relevant to development:

| Category | Patterns | Purpose |
|---|---|---|
| Build output | `/target` | Cargo build artifacts |
| VS Code state | `/.vscode/settings.json` | Per-user workspace settings; `.vscode/` dir itself is tracked |
| JetBrains state | `/.idea/shelf/`, `/.idea/workspace.xml` | Per-user IDE state |
| Config files | `marty*.toml`, `*.cfg` | User-local config variants (e.g. `martypc_ega.toml`, `martypc_gentests.toml`) |
| Test output | `/tests/v*` | Generated test vectors |
| Log/trace files | `*.log`, `*.pcm`, `*.crt` | Runtime output |
| WASM output | `frontends/martypc_web_player_wgpu/wasm/` | Generated wasm-pack output |
| ROM/media files | `/install/media/roms/*`, `/install/media/floppies/*` | Proprietary or large binary assets |
| Dev machine configs | `acid88.toml`, `s100.toml` | Incomplete machine definitions |

The `install/` directory is selectively included: most ROM and media files are excluded, but the default `martypc.toml`, bundled GLaBIOS ROMs, the BOCHS VGA BIOS, and a default VHD are explicitly allowed through negation rules.

Sources: [.gitignore:1-117]()