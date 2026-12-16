<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 2 Emulation Core · fetched 2026-11-16 -->

# Emulation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CPU.cpp](Core/CPU.cpp)
- [Core/CPU.h](Core/CPU.h)
- [Core/Console.cpp](Core/Console.cpp)
- [Core/Console.h](Core/Console.h)
- [Core/MemoryManager.cpp](Core/MemoryManager.cpp)
- [Core/MemoryManager.h](Core/MemoryManager.h)
- [Core/PPU.cpp](Core/PPU.cpp)
- [Core/PPU.h](Core/PPU.h)
- [InteropDLL/ConsoleWrapper.cpp](InteropDLL/ConsoleWrapper.cpp)

</details>



The emulation core of Mesen is implemented in standard C++ and serves as the hardware-agnostic foundation for all platforms and frontends. It handles console orchestration, cycle-accurate simulation of the 6502 CPU, PPU rendering, APU sound generation, memory bus routing, and cartridge mapper logic. 

Interop boundaries (such as `InteropDLL/ConsoleWrapper.cpp`) expose these core components to the C# frontend (`GUI.NET`) and other clients like Libretro.

---

## Core Architecture Overview

At the heart of the core lies the `Console` class (`[Core/Console.h:45-246]()`), which owns and synchronizes instances of the primary hardware subsystems: the processor (`CPU`), picture processing unit (`PPU`), audio processing unit (`APU`), memory management (`MemoryManager`), active cartridge mapper (`BaseMapper`), and input handling (`ControlManager`).

### Diagram 1: Emulation Core Component Architecture
```mermaid
graph TD
    Console["Console (Core/Console.h)"] --> CPU["CPU (Core/CPU.h)"]
    Console --> PPU["PPU (Core/PPU.h)"]
    Console --> APU["APU (Core/APU.h)"]
    Console --> MemoryManager["MemoryManager (Core/MemoryManager.h)"]
    Console --> BaseMapper["BaseMapper (Core/BaseMapper.h)"]
    Console --> ControlManager["ControlManager (Core/ControlManager.h)"]
```
Sources: `[Core/Console.h:45-85](), [Core/CPU.h:17-30](), [Core/PPU.h:29-55](), [Core/MemoryManager.h:12-25]()`

---

## 2.1 Console Lifecycle and Emulation Loop

The lifecycle of an emulation session begins with console instantiation and ROM loading via `RomLoader` inside `Console::Initialize` (`[Core/Console.cpp:245-254]()`). The main execution loop orchestrates frame rendering, input polling, audio sample generation, and state saving or rewinding.

For detailed information on thread management, frame loops, run-ahead execution, pause/resume mechanisms, and save state serialization, see [Console Lifecycle and Emulation Loop](#2.1).

Sources: `[Core/Console.cpp:53-141]()`

---

## 2.2 CPU, PPU and Memory Bus

The execution cycle is driven primarily by the 6502 `CPU` (`[Core/CPU.h:17-30]()`), whose clock ticks coordinate the cycle-exact execution of instructions, interrupt processing, and sprite DMA transfers. The `PPU` (`[Core/PPU.h:29-52]`) operates concurrently, managing scanline rendering, sprite evaluation, and VBLANK flags. All memory reads and writes pass through `MemoryManager` (`[Core/MemoryManager.h:12-58]()`), which acts as an address decoder dispatching operations to internal RAM, IO registers, or cartridge mappers via the `IMemoryHandler` interface.

### Diagram 2: Execution and Memory Routing Flow
```mermaid
sequenceDiagram
    participant Console as "Console (Core/Console.cpp)"
    participant CPU as "CPU (Core/CPU.cpp)"
    participant PPU as "PPU (Core/PPU.cpp)"
    participant Mem as "MemoryManager (Core/MemoryManager.cpp)"
    Console->>CPU: "Run(cycles)"
    CPU->>Mem: "Read/Write(addr)"
    Mem->>PPU: "ReadRAM/WriteRAM(addr)"
```
Sources: `[Core/Console.cpp:53-141](), [Core/CPU.cpp:12-78](), [Core/PPU.cpp:15-40](), [Core/MemoryManager.cpp:8-23]()`

For detailed technical specifications on 6502 opcodes, PPU timing, DMA, and memory bus routing, see [CPU, PPU and Memory Bus](#2.2).

Sources: `[Core/CPU.h:17-58](), [Core/PPU.h:29-252](), [Core/MemoryManager.h:12-58]()`

---

## 2.3 Audio Subsystem (APU and Sound Mixer)

The audio subsystem emulates the NES APU channels (pulse, triangle, noise, DMC), frame counters, and various expansion audio chips (such as VRC6, MMC5, FDS, and Sunsoft 5B) found on specific cartridges. The `SoundMixer` aggregates these audio streams and interfaces with the platform sound manager.

For details on APU channel implementations, sound mixing, HD audio, and OGG playback, see [Audio Subsystem (APU and Sound Mixer)](#2.3).

Sources: `[Core/Console.cpp:90-92]()`

---

## 2.4 Cartridges, Mappers and ROM Loading

Cartridge emulation is built around the `BaseMapper` abstraction and `MapperFactory`, which instantiate specific board behaviors (e.g., MMC1, MMC3, VRC chips) based on the detected ROM format (iNES, NES 2.0, UNIF, NSF, FDS). The subsystem also utilizes the MesenDB game database for header corrections and CRC matching.

For concrete mapper implementations, ROM format loaders, and special system hardware (FDS, VS System, NSF), see [Cartridges, Mappers and ROM Loading](#2.4).

Sources: `[Core/Console.cpp:170-183]()`

---

## 2.5 Input Devices and Control Manager

The `ControlManager` handles input device polling and abstraction across standard controllers, Zapper light guns, hyper shots, keyboards, mice, and custom expansion port devices.

For details on device polling and key manager abstractions, see [Input Devices and Control Manager](#2.5).

Sources: `[Core/Console.cpp:11-12]()`

---

## 2.6 Video Pipeline and Filters

The video pipeline processes raw PPU output buffers through `VideoDecoder` and `VideoRenderer` pipelines. It supports scaling filters (HQX, xBRZ, Scale2x), NTSC color filters, and HD pack replacements.

For details on video decoding, filtering algorithms, and HD pack integration, see [Video Pipeline and Filters](#2.6).

Sources: `[Core/Console.cpp:83-84]()`

---

## 2.7 Movies, Netplay and Cheats

The core includes integrated support for recording and playing back input movies, a netplay client/server protocol for remote multiplayer sessions, a robust cheat manager supporting Game Genie and Pro Action Rocky codes, and history viewers.

For details on movie formats, netplay networking, and cheat management, see [Movies, Netplay and Cheats](#2.7).

Sources: `[Core/Console.cpp:87-87]()`

---

