<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · page 3 Core Emulation · fetched 2026-11-16 -->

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

