<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseMapper.cpp](Core/BaseMapper.cpp)
- [Core/BaseMapper.h](Core/BaseMapper.h)
- [Core/CNROM.h](Core/CNROM.h)
- [Core/CPU.cpp](Core/CPU.cpp)
- [Core/CPU.h](Core/CPU.h)
- [Core/Core.vcxproj](Core/Core.vcxproj)
- [Core/Core.vcxproj.filters](Core/Core.vcxproj.filters)
- [Core/Debugger.cpp](Core/Debugger.cpp)
- [Core/Debugger.h](Core/Debugger.h)
- [Core/DebuggerTypes.h](Core/DebuggerTypes.h)
- [Core/GameDatabase.cpp](Core/GameDatabase.cpp)
- [Core/GameDatabase.h](Core/GameDatabase.h)
- [Core/MapperFactory.cpp](Core/MapperFactory.cpp)
- [Core/MapperFactory.h](Core/MapperFactory.h)
- [Core/MemoryDumper.cpp](Core/MemoryDumper.cpp)
- [Core/MemoryDumper.h](Core/MemoryDumper.h)
- [Core/MemoryManager.cpp](Core/MemoryManager.cpp)
- [Core/MemoryManager.h](Core/MemoryManager.h)
- [Core/PPU.cpp](Core/PPU.cpp)
- [Core/PPU.h](Core/PPU.h)
- [Core/RomData.h](Core/RomData.h)
- [Core/UnifBoards.h](Core/UnifBoards.h)
- [Core/UnifLoader.cpp](Core/UnifLoader.cpp)
- [Core/UnifLoader.h](Core/UnifLoader.h)
- [Core/iNesLoader.cpp](Core/iNesLoader.cpp)
- [GUI.NET/Config/DebugInfo.cs](GUI.NET/Config/DebugInfo.cs)
- [GUI.NET/Debugger/frmDebugger.Designer.cs](GUI.NET/Debugger/frmDebugger.Designer.cs)
- [GUI.NET/Debugger/frmDebugger.cs](GUI.NET/Debugger/frmDebugger.cs)
- [GUI.NET/Dependencies/MesenDB.txt](GUI.NET/Dependencies/MesenDB.txt)
- [InteropDLL/DebugWrapper.cpp](InteropDLL/DebugWrapper.cpp)
- [Libretro/MesenDB.inc](Libretro/MesenDB.inc)

</details>



This page provides definitions and technical code pointers for NES hardware terminology and Mesen-specific architectural concepts used across the emulation core and frontends.

---

## NES Hardware Terms

### PRG ROM & CHR ROM
- **PRG ROM (Program ROM):** The memory area containing the game's 6502 machine code and fixed data tables. Mapped into the CPU address space (typically `$8000–$FFFF`) via the cartridge mapper.
- **CHR ROM (Character ROM):** The graphics pattern table memory containing 2bpp tile graphics used by the Picture Processing Unit (PPU). Accessed through the PPU bus (`$0000–$1FFF`). If a cartridge uses **CHR RAM** instead, it is writable RAM backed by battery or volatile memory.
- **Code Pointers:** `BaseMapper` manages PRG/CHR bank switching and memory mappings [Core/BaseMapper.h:15](); `iNesLoader.cpp` and `UnifLoader.cpp` parse these regions from ROM files.

### Mapper
- **Definition:** The hardware chip or circuit on an NES cartridge PCB responsible for bank-switching PRG and CHR data, controlling nametable mirroring, and generating scanline/cycle interrupts (IRQs).
- **Code Pointers:** `BaseMapper` serves as the abstract base class for all mappers [Core/BaseMapper.h:15](); `MapperFactory.cpp` instantiates concrete mappers based on iNES/UNIF board IDs [Core/MapperFactory.cpp:3]().

### Nametable & Attribute Table
- **Nametable:** A $1024$-byte region in PPU memory ($2000–$2FFF$) holding a $32 \times 32$ grid of tile indices that form the background screen.
- **Attribute Table:** The last 64 bytes of each nametable defining color palette assignments for $4 \times 4$ tile blocks.
- **Code Pointers:** `BaseMapper` manages nametable RAM pointers and mirroring configurations [Core/BaseMapper.h:28](); `PPU.cpp` renders pixels using nametable lookups [Core/PPU.cpp:127]().

### OAM (Object Attribute Memory)
- **Definition:** Internal PPU memory ($256$ bytes) that stores coordinates, tile indices, attributes, and palette selections for up to 64 hardware sprites. Secondary OAM ($32$ bytes) stores sprites evaluated for the current scanline.
- **Code Pointers:** `PPU` handles sprite evaluation, OAM decay simulation, and DMA transfers via `$4014` [Core/PPU.h:45]().

---

## Mesen-Specific Architectural Terms

### CDL (Code Data Logger)
- **Definition:** A diagnostic tracking format used to record which bytes in PRG ROM and CHR ROM have been executed as CPU instructions, read as data, or accessed as graphics. Essential for ROM hacking and disassembly.
- **Code Pointers:** `CodeDataLogger` manages CDL state and logging; `Debugger.cpp` loads and saves `.cdl` files corresponding to ROM names [Core/Debugger.cpp:118]().

### UNIF (Universal NES Image Format)
- **Definition:** An extensible ROM image format designed to replace iNES by explicitly naming physical board types and hardware components rather than relying on numeric mapper numbers.
- **Code Pointers:** `UnifLoader.cpp` parses UNIF chunks and instantiates corresponding board handlers.

### FDS (Famicom Disk System)
- **Definition:** An official Nintendo disk drive add-on for the Famicom, emulated in Mesen with disk side switching, BIOS execution, and custom audio hardware (RP2C33 sound chip).
- **Code Pointers:** `FDS.cpp` implements disk controller registers and media operations [Core/MapperFactory.cpp:62]().

### NSF (NES Sound Format)
- **Definition:** A music rip format containing 6502 code and data for playing soundtrack tracks from NES games, utilizing a built-in player interface.
- **Code Pointers:** `NsfMapper.h` implements the special playback mapper and player routines [Core/MapperFactory.cpp:209]().

### HD Pack
- **Definition:** A Mesen feature allowing replacement of original NES graphics, audio samples, and music tracks with high-definition custom assets, widescreen rendering enhancements, and OGG audio streams.
- **Code Pointers:** Managed via the `HdPacks` subsystem filter [Core/Core.vcxproj.filters:89]().

### Run-Ahead
- **Definition:** An emulation latency-reduction technique where the core runs one or more frames ahead of input processing and rolls back or predicts states to eliminate input lag.
- **Code Pointers:** Implemented in console orchestration loops to manage frame-advance timing.

### Interop Wrapper / InteropDLL
- **Definition:** The C++-to-C# interoperability layer that exposes unmanaged DLL exports (`ConsoleWrapper`, `DebugWrapper`) via P/Invoke to the WinForms frontend (`GUI.NET`).
- **Code Pointers:** `InteropEmu.cs` defines the managed P/Invoke signature bindings.

---

## Terminology Mapping Diagrams

### Natural Language Space to Code Entity Space: Hardware and Mappers

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["PRG/CHR ROM"]
        B["Cartridge Mapper"]
        C["PPU Nametable & OAM"]
        D["FDS / NSF Audio"]
    end

    subgraph CodeSpace["Code Entity Space"]
        E["BaseMapper.cpp / BaseMapper.h"]
        F["MapperFactory.cpp"]
        G["PPU.cpp / PPU.h"]
        H["FDS.cpp / NsfMapper.h"]
    end

    A -->|"Mapped via"| E
    B -->|"Instantiated by"| F
    C -->|"Rendered in"| G
    D -->|"Managed by"| H

    classDef default stroke:#000,fill:#fff;
```
*Sources: [Core/BaseMapper.h:15](), [Core/MapperFactory.cpp:3](), [Core/PPU.cpp:1](), [Core/MapperFactory.cpp:62]()*

### Natural Language Space to Code Entity Space: Debugger and Utilities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        I["Code Data Logger (CDL)"]
        J["Debug Breakpoints & Watch"]
        K["Interop Wrapper (DLL)"]
        L["Trace Logger"]
    end

    subgraph CodeSpace["Code Entity Space"]
        M["CodeDataLogger.h"]
        N["Debugger.cpp / frmDebugger.cs"]
        O["InteropEmu.cs / DebugWrapper.cpp"]
        P["TraceLogger.cpp"]
    end

    I -->|"Tracked in"| M
    J -->|"Evaluated in"| N
    K -->|"Exported via"| O
    L -->|"Formatted by"| P

    classDef default stroke:#000,fill:#fff;
```
*Sources: [Core/Debugger.cpp:12](), [Core/Debugger.cpp:38](), [GUI.NET/Debugger/frmDebugger.cs:20](), [Core/TraceLogger.cpp:1]()*, [GUI.NET/Config/DebugInfo.cs:40]()

---
Sources: [Core/BaseMapper.h:15](), [Core/MapperFactory.cpp:3](), [Core/PPU.cpp:1](), [Core/Debugger.cpp:38](), [GUI.NET/Debugger/frmDebugger.cs:20]()