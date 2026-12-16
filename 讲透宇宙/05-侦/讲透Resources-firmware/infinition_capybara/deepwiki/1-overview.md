<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [index.html](index.html)
- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)
- [src/main.rs](src/main.rs)

</details>



Capybara is a bare-metal ARMv7-M emulator written entirely in Rust, designed to execute original factory firmware images for the Tamagotchi Paradise running on the Sonix SNC73410 microcontroller [README.md:24-27](). Rather than acting as a high-level game reimplementation, Capybara implements an ARMv7-M CPU core, memory bus routing, and undocumented peripheral models from direct hardware measurements [README.md:24-27](). It hosts the real firmware execution environment inside a cross-platform desktop shell driven by `egui` and `eframe` [src/main.rs:31-81]().

### High-Level Architecture

The system centers around the `Machine` struct [src/emulator/mod.rs:49-101](), which encapsulates the CPU state, memory map, peripherals, and debugging facilities. The GUI application (`TamagotchiApp`) interacts with `Machine` by stepping the emulation loop per frame, feeding input events, and rendering the emulated display buffer (`DisplayController`) [src/emulator/mod.rs:17-20]().

Title: Capybara High-Level Architecture
```mermaid
graph TD
    subcode["Code Entity Space"]
        App["TamagotchiApp (src/app.rs)"] --> Mach["Machine (src/emulator/mod.rs)"]
        Mach --> Cpu["Cpu (src/emulator/cpu/mod.rs)"]
        Mach --> Bus["MemoryBus (src/emulator/mmu/mod.rs)"]
        Mach --> Periph["Peripherals (src/emulator/peripherals/mod.rs)"]
        Bus --> Pram["Pram"]
        Bus --> Sram["InternalSram"]
        Bus --> Flash["SpiFlash"]
    end
```
Sources: [README.md:24-27](), [src/emulator/mod.rs:49-101](), [src/main.rs:31-81]()

---

## 1.1. Getting Started & Build Configuration

Building Capybara requires a standard Rust toolchain and cargo profile configurations. The build setup handles desktop window icons via `winresource`, conditional compilation flags, and native graphics backend selections (such as forcing Vulkan on Windows to ensure pixel-level transparency support in game mode) [src/main.rs:53-74](). Execution relies on providing a valid 16 MB SPI flash dump from a physical console, which Capybara decrypts automatically using a derived device key [README.md:41-47]().

For details, see [Getting Started & Build Configuration](#1.1).

Sources: [README.md:41-47](), [src/main.rs:31-81]()

---

## 1.2. Application Entry & Startup Flow

The application bootstrap sequence originates in `src/main.rs`, configuring native window viewports, icon data, and backend graphics options before transferring control to `TamagotchiApp` [src/main.rs:24-81](). Startup logic handles asset loading, tray icon integration, update checks, and initial state restoration [src/main.rs:3-14]().

For details, see [Application Entry & Startup Flow](#1.2).

Sources: [src/main.rs:3-81]()

---

