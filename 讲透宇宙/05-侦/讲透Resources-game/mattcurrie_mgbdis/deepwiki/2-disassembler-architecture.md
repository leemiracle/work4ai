<!-- source: DeepWiki mcp.deepwiki.com · repo mattcurrie/mgbdis · page 2 Disassembler Architecture · fetched 2026-11-16 -->

# Disassembler Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)

</details>



This page outlines the internal architecture of `mgbdis.py`, focusing on ROM orchestration, Bank processing, and the two-pass disassembly design. 

`mgbdis` transforms a compiled Game Boy binary ROM into human-readable, RGBDS-compatible assembly source files. The architecture separates concerns into binary loading (`ROM`), memory bank analysis and block resolution (`Bank`), and symbol/label management (`Symbols`).

For detailed explorations of specific subsystems, refer to the child pages:
- [ROM Loading and Output Generation](#2.1)
- [Bank Disassembly and Block Resolution](#2.2)
- [Symbols and Hardware Labels](#2.3)

---

## High-Level Pipeline & Orchestration

The disassembly lifecycle proceeds through distinct operational phases coordinated by `mgbdis.py`. The process begins with binary validation and header inspection, followed by symbol loading and multi-pass bank analysis.

```mermaid
title "Disassembly Pipeline Architecture"
graph TD
    A["CLI Arguments & ROM File"] --> B["ROM Class Loading [mgbdis.py:213]()"]
    B --> C["Header Parsing & Tiny ROM Detection"]
    C --> D["Symbol Resolution (Symbols Class)"]
    D --> E["Bank Processing [mgbdis.py:213]()"]
    E --> F["Pass 1: Block & Label Discovery"]
    F --> G["Pass 2: Instruction & Data Emission"]
    G --> H["Output Generation (bank_*.asm, game.asm, Makefile)"]

    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
    end
```
*Sources: [mgbdis.py:213-257]()*

---

## ROM Loading and Output Generation

The `ROM` class manages file ingestion, MD5 checksum calculation, cartridge header parsing (such as ROM size, RAM size, and licensee codes), and configuration of tiny ROM modes. Once banks are processed, it emits the project layout including individual bank files (`bank_*.asm`), the main entry point (`game.asm`), hardware definitions (`hardware.inc`), character maps, and a build `Makefile`.

For a detailed breakdown of binary validation, header parsing, and output file generation, see [ROM Loading and Output Generation](#2.1).

*Sources: [mgbdis.py:213-257]()*

---

## Bank Disassembly and Block Resolution

The `Bank` class (`[mgbdis.py:213]()`) encapsulates the disassembly state for an individual 16KB ROM bank. It maintains memory and ROM base addresses, tracks disassembled addresses, and resolves target jump/call destinations.

```mermaid
title "Bank Disassembly and Block Resolution Architecture"
graph TD
    A["Bank.__init__ [mgbdis.py:213]()"] --> B["resolve_blocks [mgbdis.py:257]()"]
    B --> C["Pass 1: Discover Labels & Control Flow"]
    C --> D["Pass 2: Process Block Ranges"]
    D --> E["process_code_in_range [mgbdis.py:244]()"]
    D --> F["process_data_in_range [mgbdis.py:245]()"]
    D --> G["process_padding_in_range [mgbdis.py:246]()"]
    D --> H["process_text_in_range [mgbdis.py:247]()"]
    D --> I["process_image_in_range [mgbdis.py:248]()"]

    subgraph "Code Entity Space"
        A
        B
        E
        F
        G
        H
        I
    end
```

The disassembly strategy uses a two-pass algorithm:
1. **Pass 1 (Discovery):** Scans known code blocks and follows control flow (`call`, `jp`, `jr`) to discover branch targets and automatically generate local labels.
2. **Pass 2 (Emission):** Iterates over resolved block ranges using specialized processors (`disassemble_block_range` dictionary mapping to code, data, padding, text, and image handlers `[mgbdis.py:243-249]()`).

For deeper details on block resolution, instruction decoding via `instruction_set.py`, text map extraction, and graphical asset conversion using `png.py`, see [Bank Disassembly and Block Resolution](#2.2).

*Sources: [mgbdis.py:213-249]()*

---

## Symbols and Hardware Labels

Symbol management handles the mapping between memory addresses and symbolic names. `mgbdis` seeds disassemblies with standard hardware registers (`hardware_labels` dictionary `[mgbdis.py:77-135]()`), default reset/interrupt vectors (`default_symbols` `[mgbdis.py:21-67]()`), and Color Game Boy specific extensions (`gbc_symbols` `[mgbdis.py:69-75]()`). User-provided symbol files can override or supplement these default mappings.

For complete coverage of the `Symbols` class, default register assignments, and bundled hardware definitions, see [Symbols and Hardware Labels](#2.3).

*Sources: [mgbdis.py:21-135]()*

---

