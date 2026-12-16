<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 2 Emulation Core · fetched 2026-11-16 -->

# Emulation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)

</details>



The Emulation Core is the heart of the `capybara` emulator, responsible for executing the Tamagotchi Paradise firmware on a simulated Sonix SNC73410 microcontroller [src/emulator/mod.rs:1-12](). It integrates the ARMv7-M CPU, the system memory bus, mapped peripherals, and the machine runtime loop that orchestrates frames, breakpoints, and state snapshots. 

As a parent page, this section provides a high-level architectural overview. For deep technical details, refer to the individual child pages linked below.

---

## 2.1 Machine Runtime Loop

The machine runtime loop drives execution frame-by-frame, managing instruction budgets (`instructions_per_frame`), breakpoints, and console debugging intercepts [src/emulator/mod.rs:49-61](). It also tracks diagnostic states such as serial link rejections (`TraceRefus`) and audio voice tables across different hardware editions [src/emulator/mod.rs:35-101]().

For details, see [Machine Runtime Loop](#2.1).

```mermaid
graph TD
    A["Machine Loop Entry"] --> B["Machine::new() [src/emulator/mod.rs:110-142]"]
    B --> C["Cpu::reset() [src/emulator/cpu.rs]"]
    C --> D["run_frame / step execution"]
    D --> E{StopReason / Breakpoint}
    E -->|Hit| F["Halted / StopState"]
    E -->|Continue| D

    sub: Machine Structure
    classDef default stroke:#000,fill:#fff;
    class Machine,Cpu,MemoryBus,Peripherals default;
```
*Sources: [src/emulator/mod.rs:49-142]()*

---

## 2.2 CPU Core

The CPU core provides a cycle-accurate or step-accurate emulation of the ARM Cortex-M3 architecture. It manages core registers, execution modes, the instruction decode pipeline for Thumb-16 and Thumb-32 instruction sets, and exception processing via the Nested Vectored Interrupt Controller (NVIC).

For details, see [CPU Core](#2.2).

```mermaid
graph LR
    CPU["Cpu [src/emulator/cpu.rs]"] --> REGS["Registers [src/emulator/cpu/registers.rs]"]
    CPU --> NVIC["Nvic [src/emulator/cpu/nvic.rs]"]
    CPU --> DEC["Disassembler / Decoders [src/emulator/cpu/decoder.rs]"]
    
    sub: CPU Code Mapping
    classDef default stroke:#000,fill:#fff;
    class CPU,REGS,NVIC,DEC default;
```
*Sources: [src/emulator/mod.rs:13](), [src/emulator/etat.rs:28-29]*

---

## 2.3 Memory Map & MMU

The memory management unit and bus router (`MemoryBus`) coordinate memory accesses across internal SRAM, PRAM, boot ROM, SPI flash, and memory-mapped registers (MMIO). It supports XIP (Execute-in-Place) windows, bit-banding regions, and dirty-page tracking for incremental state saving.

For details, see [Memory Map & MMU](#2.3).

```mermaid
graph TD
    BUS["MemoryBus [src/emulator/mmu/bus.rs]"] --> PRAM["Pram [src/emulator/mmu/pram.rs]"]
    BUS --> SRAM["InternalSram [src/emulator/mmu/sram.rs]"]
    BUS --> FLASH["SpiFlash [src/emulator/mmu/flash.rs]"]
    BUS --> MMIO["MmioTrace / Peripherals"]

    sub: MMU Entities
    classDef default stroke:#000,fill:#fff;
    class BUS,PRAM,SRAM,FLASH,MMIO default;
```
*Sources: [src/emulator/mod.rs:16](), [src/emulator/etat.rs:24-27]*

---

## 2.4 Firmware Loading & Decryption

The firmware loader handles unpacking, device key resolution, and AES decryption of encrypted firmware images for the Sonix SNC73410. It parses load tables, sets up boot information blocks, and configures the initial XIP layout in SPI flash.

For details, see [Firmware Loading & Decryption](#2.4).

```mermaid
graph TD
    LOADER["FirmwareLoader [src/emulator/loader.rs]"] --> AES["aes::decrypt [src/emulator/aes.rs]"]
    LOADER --> BUS_SETUP["MemoryBus Initialization"]
    LOADER --> REPORT["LoadReport & LoadedRegion"]

    sub: Loader Code Mapping
    classDef default stroke:#000,fill:#fff;
    class LOADER,AES,BUS_SETUP,REPORT default;
```
*Sources: [src/emulator/mod.rs:1,5,15]*

---

