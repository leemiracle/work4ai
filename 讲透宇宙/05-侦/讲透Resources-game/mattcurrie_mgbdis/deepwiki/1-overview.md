<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [mgbdis.py](mgbdis.py)

</details>



`mgbdis` is a Game Boy ROM disassembler written in Python that converts binary Game Boy ROM images into clean, modular assembly code fully compatible with the [RGBDS](https://rgbds.gbdev.io) toolchain (`rgbasm`, `rgblink`, `rgbfix`, `rgbgfx`) [README.md:1-12](). It is designed to assist in ROM hacking, reverse engineering, and auditing Game Boy software by producing an instantly re-buildable project structure complete with a generated `Makefile`, hardware register definitions, and extracted graphics assets.

At a high level, `mgbdis` reads a raw ROM binary alongside optional symbol and configuration data, processes the address space bank-by-bank, and emits structured assembly source files.

### High-Level Pipeline & Repo Layout

The tool's core logic is anchored in `mgbdis.py`, which coordinates file I/O, header parsing, symbol resolution, and output generation.

```mermaid
graph TD
    A["Game Boy ROM Binary"] -->|Loaded by| B["ROM [mgbdis.py]"]
    B -->|Instantiates| C["Bank [mgbdis.py]"]
    C -->|Resolves Ranges via| D[".sym Magic Labels"]
    C -->|Emits Output Files| E["Assembly & Config Files"]

    sub-1["Sources: mgbdis.py:213-250, README.md:1-12"]
```

For details on the disassembler's internal architecture, see Section 2 (Disassembler Architecture) in the main wiki outline.

---

## 1.1. Getting Started & CLI Usage

`mgbdis` requires Python 3.6 or later [README.md:15-17] and targets assembly code designed to be assembled with [RGBDS](https://rgbds.gbdev.io) v0.8.0 or later [README.md:18-20]. Running the disassembler against a ROM binary produces a `disassembly` directory (by default) containing bank assembly files, a master `game.asm`, a `Makefile`, and a `gfx/` subdirectory for assets [README.md:21-34]. 

For comprehensive documentation on installation steps, command-line arguments, output directory layouts, and rebuilding the ROM using `make`, see the child page:
👉 **[Getting Started & CLI Usage](#1.1)**

Sources: `README.md:15-34`

---

## 1.2. Symbol Files and Magic Labels

Because the SM83 CPU instruction set features variable-length instructions and data can be freely interleaved with code inside a ROM, static disassembly can occasionally misalign instructions [README.md:35-40]. `mgbdis` resolves this by accepting companion `.sym` symbol files [README.md:35-44]. These files map `bank:address` pairs to user labels and specialized "magic labels" (`.code`, `.data`, `.text`, `.padding`, and `.image`) that dictate how specific memory ranges should be processed [README.md:45-48].

```mermaid
graph LR
    A[".sym File"] -->|Interpreted by| B["Bank [mgbdis.py]"]
    B -->|Processes .code| C["SM83 Instructions"]
    B -->|Processes .data/.text| D["db/dw Directives"]
    B -->|Processes .image| E["PNG Graphics Assets"]

    sub-2["Sources: mgbdis.py:213-250, README.md:35-121"]
```

For a full specification of the `.sym` format, memory address syntax, and magic label arguments (including custom character maps and image options), see the child page:
👉 **[Symbol Files and Magic Labels](#1.2)**

Sources: `README.md:35-142`, `mgbdis.py:21-67`

---

