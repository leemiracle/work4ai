<!-- source: DeepWiki mcp.deepwiki.com · repo icecr4ck/bnGB · page 4 Binary View (GBView) · fetched 2026-11-16 -->

# Binary View (GBView)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gbview.py](gbview.py)

</details>



The `GBView` class, implemented in `gbview.py`, serves as the core Game Boy ROM loader binary view for the `bnGB` Binary Ninja plugin. It inherits from Binary Ninja's `BinaryView` base class and is responsible for recognizing Game Boy ROM files, parsing their cartridge headers, configuring the 16-bit address space segments and sections, and registering hardware register symbols. 

For detailed information on specific subsystems, refer to the child pages:
- [ROM Validation and Header Parsing](#4.1)
- [Memory Map: Segments and Sections](#4.2)
- [Hardware Register Symbols and Entry Point](#4.3)

Sources: [gbview.py:11-120]()

---

## Overview of GBView Initialization Workflow

```mermaid
graph TD
    A["Raw Binary Data"] --> B["GBView.is_valid_for_data"]
    B --> C{"Signature Match?"}
    C -- "Yes" --> D["GBView.__init__"]
    C -- "No" --> E["Reject View"]
    D --> F["GBView.init"]
    F --> G["Parse Header & Unpack Fields"]
    F --> H["Setup Segments & Sections"]
    F --> I["Define Hardware Register Symbols"]
```
*Figure 1: High-level flow from raw file input to fully initialized `GBView`.*

Sources: [gbview.py:11-120]()

---

## 4.1. ROM Validation and Header Parsing

The `GBView` plugin determines if an input file is a valid Game Boy ROM by inspecting the mandatory Nintendo logo signature located at offset `0x104` and verifying the header structure at offset `0x134`. Once validated, `GBView.init` extracts metadata such as the ROM title, cartridge type, ROM/RAM bank counts, and checksum values using Python's `struct` module.

For detailed code walkthroughs of the signature matching algorithm and header unpacking logic, see [ROM Validation and Header Parsing](#4.1).

Sources: [gbview.py:31-54]()

---

## 4.2. Memory Map: Segments and Sections

Game Boy hardware maps fixed and switchable memory banks across a 16-bit address space. `GBView` sets up these regions using binary ninja automatic segments and sections. This includes `ROM0`, `ROM1`, Video RAM (`VRAM`), External/Work RAM (`RAM0`, `RAM1`), Echo RAM (`ECHO`), Object Attribute Memory (`OAM`), I/O Registers (`IO`), and High RAM (`HRAM`).

For detailed breakdowns of segment bounds, sizes, and section semantics, see [Memory Map: Segments and Sections](#4.2).

Sources: [gbview.py:56-78]()

---

## Memory Map and Code Entity Mapping

```mermaid
graph TD
    subgraph "Code Entities"
        GBV["GBView.init"]
        AS["add_auto_segment"]
        AST["add_auto_section"]
        SYM["define_auto_symbol"]
    end

    subgraph "Memory Spaces"
        R0["ROM0 (0x0000 - 0x3FFF)"]
        R1["ROM1 (0x4000 - 0x7FFF)"]
        VR["VRAM (0x8000 - 0x9FFF)"]
        IO_REG["IO Registers (FF00 - FF4A)"]
    end

    GBV --> AS
    GBV --> AST
    GBV --> SYM
    AS --> R0
    AS --> R1
    AS --> VR
    AS --> IO_REG
    SYM --> IO_REG
```
*Figure 2: Mapping between `GBView` methods and the resulting memory segments and symbol allocations.*

Sources: [gbview.py:56-120]()

---

## 4.3. Hardware Register Symbols and Entry Point

To assist reverse engineering, `GBView` defines automatic data symbols for Game Boy hardware registers mapped in the I/O and HRAM ranges (e.g., `P1`, `DIV`, `LCDC`, `LY`, `BGP`). It also establishes constants for the CPU entry point (`_start` at address `0x100`).

For a complete list of registered I/O symbols and entry point configurations, see [Hardware Register Symbols and Entry Point](#4.3).

Sources: [gbview.py:19-120]()

---

