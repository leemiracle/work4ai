<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [hardware.inc](hardware.inc)
- [instruction_set.py](instruction_set.py)
- [mgbdis.py](mgbdis.py)

</details>



This page provides technical definitions and context for the Game Boy architecture, RGBDS toolchain, and disassembler-specific terms used throughout the `mgbdis` codebase and documentation. Each term includes its functional role and code pointers to relevant implementation files.

## Core Architecture and Disassembly Terms

### SM83
The custom 8-bit CPU core used in the Game Boy (often referred to historically as a Sharp LR35902 or Z80-like processor). `mgbdis` uses instruction tables defined in `instruction_set.py` to decode SM83 opcodes, including standard instructions, CB-prefixed bitwise operations, and variant formats [instruction_set.py:1-594]().

### Bank and ROM0 / ROMX
Game Boy ROMs larger than 32KB are partitioned into 16KB blocks called banks. 
* **ROM0**: The first 16KB bank ($0000–$3FFF), which is permanently mapped to memory.
* **ROMX**: Switchable ROM banks ($4000–$7FFF) controlled by the Memory Bank Controller (MBC).
In `mgbdis`, the `Bank` class manages memory base addresses and ROM offsets depending on whether the bank number is `0` or greater [mgbdis.py:213-230]().

### Tiny ROM
A cartridge configuration where the ROM size is 32KB or smaller, requiring only a single bank (ROM0) without requiring an MBC.

### Target Address
An address referenced by control flow instructions (`call`, `jp`, `jr`) that the disassembler discovers during pass one to automatically generate labels. These are tracked in `Bank.target_addresses` [mgbdis.py:231-235]().

```mermaid
graph TD
    A["ROM Binary"] --> B["Bank Class\nmgbdis.py:213"]
    B --> C["ROM0 ($0000-$3FFF)\nmgbdis.py:224"]
    B --> D["ROMX ($4000-$7FFF)\nmgbdis.py:227"]
    C --> E["Target Addresses\nmgbdis.py:231"]
    D --> E
    E --> F["Instruction Set Tables\ninstruction_set.py:1"]
```
*Sources: [mgbdis.py:213-235](), [instruction_set.py:1-1]()*.

---

## Memory Regions and Hardware

### MBC (Memory Bank Controller)
A hardware chip on the Game Boy cartridge that enables memory banking for ROM and external SRAM, as well as features like real-time clocks (RTC) and rumble motors. Constants for MBC registers like `rRAMG`, `rROMB0`, and `rROMB1` are defined in `hardware.inc` [hardware.inc:101-152]().

### VRAM (Video RAM)
The memory region ($8000–$9FFF) dedicated to tile data and background map data. Defined in `hardware.inc` as `_VRAM` [hardware.inc:77]().

### OAM (Object Attribute Memory)
The memory region ($FE00–$FE9F) containing sprite attribute tables. Defined in `hardware.inc` as `_OAMRAM` [hardware.inc:83]().

### HRAM (High RAM)
The internal high-speed RAM region ($FF80–$FFFE) located right before the interrupt enable register. Defined in `hardware.inc` as `_HRAM` [hardware.inc:86]().

```mermaid
graph TD
    H["hardware.inc"] --> V["_VRAM ($8000-$9FFF)\nhardware.inc:77"]
    H --> O["_OAMRAM ($FE00-$FE9F)\nhardware.inc:83"]
    H --> R["_HRAM ($FF80-$FFFE)\nhardware.inc:86"]
    H --> M["MBC Registers\nhardware.inc:101-152"]
```
*Sources: [hardware.inc:77-152]()*.

---

## RGBDS Toolchain and Directives

### RGBDS
Rednex Game Boy Development System, the standard assembler/linker package for Game Boy development. `mgbdis` outputs assembly code strictly targeted to RGBDS syntax [README.md:19]().

### rgbasm / rgblink / rgbfix / rgbgfx
The core components of the RGBDS toolchain invoked by the generated `Makefile`:
* **rgbasm**: Assembles source files into object files (`.o`).
* **rgblink**: Links object files into a unified binary (`.gb` / `.gbc`).
* **rgbfix**: Computes and stamps checksums into the ROM header.
* **rgbgfx**: Converts PNG graphics back into 1bpp or 2bpp binary tile formats [README.md:106]().

### INCBIN
An RGBDS assembler directive used to include raw binary files (such as graphics or level data) directly into the built ROM binary. `mgbdis` emits `INCBIN` directives for `.image` blocks [README.md:106]().

### SETCHARMAP
An RGBDS directive used to switch active character maps during assembly. Emitted by `mgbdis` when custom character maps are specified for `.text` blocks [README.md:92-95]().

```mermaid
graph TD
    T["Disassembled Files\ngame.asm / bank_*.asm"] --> ASM["rgbasm\nAssembles Objects"]
    ASM --> OBJ["Object Files (.o)"]
    OBJ --> LNK["rgblink\nLinks Binary"]
    PNG["PNG Assets (.png)"] --> GFX["rgbgfx\nConverts to Binary Tiles"]
    GFX --> LNK
    LNK --> ROM["ROM Binary (game.gb)"]
    ROM --> FIX["rgbfix\nFixes Checksums"]
```
*Sources: [README.md:19](), [README.md:106]()*.

---

## Disassembler Metadata and Formatting

### Magic Label
Special annotations inside a `.sym` symbol file (such as `.code`, `.data`, `.text`, `.padding`, and `.image`) that instruct `mgbdis` how to interpret specific byte ranges within a ROM bank [README.md:47]().

### Charmap
A mapping definition that translates custom byte values in ROM text blocks to human-readable strings or specific character indices via RGBDS character maps (`--character-map-path`) [README.md:92-95]().

### 1bpp / 2bpp
Bit-per-pixel formats used for Game Boy tile graphics. 
* **1bpp**: Uses 8 bytes per tile (font data).
* **2bpp**: Uses 16 bytes per tile standard background/sprite graphics [README.md:108-114]().

### Padding Block
A designated block type (`.padding`) in a symbol file used to account for alignment filler bytes (typically `$00` or `$FF`) in the ROM without treating them as executable code or general data [README.md:47]().

*Sources: [README.md:35-138]()*.