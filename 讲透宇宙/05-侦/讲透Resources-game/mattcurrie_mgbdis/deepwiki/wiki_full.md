# Page: Overview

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

# Page: Getting Started & CLI Usage

# Getting Started & CLI Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [mgbdis.py](mgbdis.py)

</details>



## Purpose and Scope

This page covers the initial setup, system requirements, command-line interface (CLI) options, output directory structure, and the ROM reassembly process using `make` for `mgbdis`. 

Sources: `README.md:1-34`()

---

## Prerequisites & Toolchain Requirements

To successfully run `mgbdis` and rebuild disassembled Game Boy ROMs, the following toolchain components must be installed on your system:

| Tool | Minimum Version | Role |
| :--- | :--- | :--- |
| **Python** | v3.6 or later | Executes the `mgbdis.py` disassembler script [README.md:15-17](). |
| **RGBDS** | v0.8.0 or later | Assembles and links the generated assembly code back into a binary ROM (`rgbasm`, `rgblink`, `rgbfix`, `rgbgfx`) [README.md:18-19](). |

Sources: `README.md:15-19`()

---

## Command-Line Interface (CLI) Usage

The primary entry point for disassembly is the Python script `mgbdis.py`. 

### Basic Execution

To disassemble a ROM file into the default output directory (`disassembly/`), run:

```bash
./mgbdis.py some-game.gb
```

Sources: `README.md:21-27`()

### CLI Options & Formatting Flags

`mgbdis` provides various command-line flags to control instruction formatting styles, symbol file locations, and custom character map paths. To inspect all available arguments and flags, invoke the help command:

```bash
./mgbdis.py -h
```

Sources: `README.md:31-34`()

---

## Output Directory Layout

When `mgbdis` executes against a target ROM, it populates an output directory (defaulting to `disassembly/`) with a complete, buildable RGBDS project structure.

```
disassembly/
├── game.asm          # Master assembly file including bank files and hardware definitions
├── hardware.inc      # Hardware register definitions (sourced from gbdev/hardware.inc)
├── bank_000.asm      # Disassembled ROM bank 0
├── bank_001.asm      # Disassembled ROM bank 1 (and subsequent bank_*.asm files)
├── gfx/              # Extracted tile graphics (.png format)
└── Makefile          # Build script orchestrating rgbasm, rgblink, rgbfix, and rgbgfx
```

Sources: `README.md:25-29`()

---

## Rebuilding the ROM with Make

The generated `Makefile` inside the output directory automates the round-trip build process. It invokes `rgbasm` on each bank assembly file, links them using `rgblink`, fixes the ROM header checksums via `rgbfix`, and converts `.png` assets back to binary tile data via `rgbgfx`.

To rebuild the ROM:

```bash
cd disassembly
make
```

Upon successful execution, this builds the output binary (`game.gb` or `game.gbc`), which should achieve a strict byte-for-byte match with the original input ROM.

Sources: `README.md:27-29`()

---

## CLI Execution and Pipeline Architecture

The following diagram illustrates the flow from invoking `mgbdis.py` on the command line to generating the output directory structure and executing `make`.

```mermaid
graph TD
    CLI["CLI Command: ./mgbdis.py some-game.gb"] --> Script["mgbdis.py Entry Point"]
    Script --> RomClass["Rom Class (Header & Binary Parsing)"]
    RomClass --> BankClass["Bank Class [mgbdis.py:213-250]()"]
    BankClass --> OutputFiles["Output Generation"]
    
    OutputFiles --> GameAsm["game.asm"]
    OutputFiles --> BankAsm["bank_*.asm"]
    OutputFiles --> HardwareInc["hardware.inc"]
    OutputFiles --> GfxDir["gfx/ (.png assets)"]
    OutputFiles --> Makefile["Makefile"]
    
    Makefile --> MakeCmd["cd disassembly && make"]
    MakeCmd --> Rgbasm["rgbasm / rgblink / rgbfix / rgbgfx"]
    Rgbasm --> RomBinary["Rebuilt game.gb"]
```

Sources: `README.md:21-29`(), `mgbdis.py:213-250`()

---

# Page: Symbol Files and Magic Labels

# Symbol Files and Magic Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [test/test.sym](test/test.sym)

</details>



This page details the format and usage of symbol files (`.sym`) in `mgbdis`. Because the Game Boy's SM83 processor utilizes variable-length instructions and data is frequently interleaved with code, the disassembler relies on symbol files to accurately segment ROM regions into code, data, text, padding, and image assets [README.md:37-39].

---

## 1. The `.sym` File Format & Bank:Address Syntax

A symbol file shares the base name of the ROM file with a `.sym` extension and must reside in the same directory [README.md:43]. 

### Syntax Rules
* **Hexadecimal Encoding**: All numerical values (bank numbers, addresses, lengths, and palettes) must be written in hexadecimal format, with the sole exception of image width values prefixed with `w` [README.md:45, 110].
* **Format Structure**: Entries consist of a bank number and a memory address separated by a colon, followed either by a symbolic label name or a magic label directive [README.md:45-47].

```
bank:address label_name
bank:address .magic_label:length[:arguments]
```

### Example `.sym` Layout
```text
00:0150 Main
00:0300 Heading
00:0300 .text:f
02:4000 SomePointers
02:4000 .data:6:3
02:4010 SomeData
02:4010 .data:20
```
*Sources: `README.md [README.md:35-48]`, `test/test.sym [test/test.sym:1-38]`*

---

## 2. Magic Labels and Block Types

Magic labels instruct `mgbdis` how to process specific ranges of memory within a bank. Five primary magic labels are supported: `.code`, `.data`, `.text`, `.padding`, and `.image` [README.md:47].

### Diagram: Symbol File Parsing Pipeline
The following diagram illustrates how symbol file entries guide the parser from natural language/symbol declarations to structural code generation components.

```mermaid
graph TD
    SymFile["SymbolFile (.sym)"] --> ParseSym["Symbol Parser"]
    ParseSym --> CodeBlock["Code Block (.code)"]
    ParseSym --> DataBlock["Data Block (.data)"]
    ParseSym --> TextBlock["Text Block (.text)"]
    ParseSym --> PadBlock["Padding Block (.padding)"]
    ParseSym --> ImageBlock["Image Block (.image)"]
    
    CodeBlock --> EmitASM["Instruction Decoder"]
    DataBlock --> EmitDB["Byte / Table Emission"]
    TextBlock --> EmitChar["Charmap / DB Emission"]
    PadBlock --> EmitDS["DS / DB Padding"]
    ImageBlock --> EmitPNG["png.py & rgbgfx Rules"]
```
*Sources: `README.md [README.md:35-138]`, `test/test.sym [test/test.sym:1-38]`*

### 2.1 Code (`.code`)
Code blocks define where valid SM83 instructions begin. Providing code entry points prevents the disassembler from misaligning instructions when data and code interleave [README.md:39].
```text
03:47f2 Read_Joypad_State
```
*Sources: `README.md [README.md:49-55]`*

### 2.2 Data (`.data`)
Data blocks define regions containing raw bytes or lookup tables rather than CPU instructions [README.md:37]. They accept optional arguments for formatting items per line [README.md:66-71].
* **Basic Data**: `.data:length`
* **Formatted Data**: `.data:length:bytes_per_line`

```text
0d:4800 Level_Data
0d:4800 .data:200

0d:4900 Level_Pointers
0d:4900 .data:30:3
```
*Sources: `README.md [README.md:57-72]`, `test/test.sym [test/test.sym:32-35]`*

### 2.3 Text (`.text`)
Text blocks designate areas of string data to be output as text definitions or character map sequences [README.md:37].
```text
00:3d00 Character_Name
00:3d00 .text:10
```
*Sources: `README.md [README.md:73-80]`, `test/test.sym [test/test.sym:10-27]`*

### 2.4 Padding (`.padding`)
Padding blocks represent alignment space or unused ROM filler bytes (typically `0x00` or `0xFF`) [README.md:47].
```text
0d:3e00 .padding:100
```
*Sources: `README.md [README.md:82-88]`*

### 2.5 Image (`.image`)
The `.image` directive extracts 1-bit-per-pixel (1bpp) or 2-bit-per-pixel (2bpp) tile data into PNG graphics files located in the `/gfx` directory [README.md:106]. 
* **Length**: Must be a multiple of 16 bytes (since each tile requires 16 bytes) [README.md:108].
* **Width (`w`)**: Specifies image width in pixels (decimal number prefixed with `w`), which must be a multiple of 8 [README.md:110]. Defaults to 128 pixels [README.md:110].
* **Palette (`p`)**: A byte-sized value prefixed with `p` mirroring the BGP register (`0xFF47`) to configure shade mapping [README.md:112]. Defaults to `E4` [README.md:112].
* **Bit Depth**: Defaults to 2bpp; supplying the `1bpp` flag overrides this behavior [README.md:114].

```text
02:791a Title_Screen_Tile_Data
02:791a .image:500:w128,pe4

05:4000 Font
05:4000 .image:200:w128,1bpp
```
*Sources: `README.md [README.md:104-138]`, `test/test.sym [test/test.sym:29-30]`*

---

## 3. Custom Character Maps and Options

When games employ custom character encodings rather than standard ASCII, `mgbdis` supports mapping text blocks through RGBDS character maps (`charmap`) [README.md:92].

### Configuration Steps
1. Define character maps via `--character-map-path` on the CLI [README.md:94].
2. Reference the map inside the `.sym` file using `charmap=` or `cm=` followed by the map's identifier or index [README.md:95].

```text
00:32a Konami
00:32a .text:c:charmap=cmap
00:334 Smile
00:334 .text:2:charmap=cmap
```
*Sources: `README.md [README.md:90-102]`, `test/test.sym [test/test.sym:16-19]`*

---

# Page: Disassembler Architecture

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

# Page: ROM Loading and Output Generation

# ROM Loading and Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [test/expected/Makefile](test/expected/Makefile)
- [test/expected/game.asm](test/expected/game.asm)

</details>



## Purpose and Scope
This page details the implementation of the `ROM` class and the output generation pipeline within `mgbdis`. It covers binary loading, validation, header parsing, tiny ROM mode execution, MD5 hashing, and the systematic creation of output artifacts including individual bank files (`bank_*.asm`), the master driver (`game.asm`), hardware register definitions (`hardware.inc`), character maps, and the build `Makefile`.

Sources: `[mgbdis.py:1-212]`, `[test/expected/game.asm:1-12]`, `[test/expected/Makefile:1-22]`

---

## 1. Binary Ingestion, Validation, and Header Parsing
The disassembler ingests raw Game Boy ROM binaries from the file system, validating file sizes against standard Game Boy ROM configurations (e.g., 32KB for 32KB banks, or multiples thereof for banked cartridges). During initialization, the `ROM` class reads the cartridge header embedded within the fixed ROM bank ($0100–$014F). 

Key metadata extracted from the header includes:
- **Boot Header & Entry Point**: Instructions at `$0100` (`[mgbdis.py:50-51]`).
- **Nintendo Logo**: Graphics data block at `$0104` (`[mgbdis.py:52-53]`).
- **Cartridge Title**: ASCII/text block located at `$0134` (`[mgbdis.py:54-55]`).
- **Licensee and Hardware Flags**: SGB flag, cartridge type, ROM size, RAM size, destination code, old/new licensee codes, mask ROM version, complement check, and global checksum (`[mgbdis.py:56-66]`).
- **CGB Flags**: Color Game Boy specific header extensions (e.g., manufacturer code and CGB flag) parsed when analyzing GBC-compatible ROMs (`[mgbdis.py:69-75]`).

```mermaid
graph TD
    Title["ROM Loading & Parsing Pipeline"]
    sub5["Binary File"] -->|Read Bytes| sub6["ROM Class"]
    sub6 -->|Validate Size| sub7["Header Extraction ($0100-$014F)"]
    sub7 -->|Parse Title| sub8["HeaderTitle ($0134)"]
    sub7 -->|Parse Checksums| sub9["HeaderGlobalChecksum ($014e)"]
    sub6 -->|Initialize Banks| sub10["Bank Class Instances"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for ROM ingestion.*

Sources: `[mgbdis.py:50-76]`

---

## 2. Tiny ROM Mode and MD5 Hashing
For non-standard or truncated binaries (such as small bootloaders, test code, or single-bank demos smaller than the standard 32KB minimum), `mgbdis` implements a **tiny ROM mode** that bypasses strict bank-alignment checks. 

To ensure reproducibility and binary verification against known dumps, the `ROM` class computes an **MD5 checksum** of the loaded binary payload using Python's standard `hashlib` library (`[mgbdis.py:13-13]`). This hash is embedded into comments within generated output files to tie the disassembly directly to the specific source binary version.

Sources: `[mgbdis.py:13-13]`

---

## 3. Output Generation Pipeline
Once the binary is parsed, validated, and disassembled into structured memory blocks via the `Bank` class (`[mgbdis.py:213-257]`), `mgbdis` serializes the internal representation into an RGBDS-compatible project structure.

### Master Driver (`game.asm`)
The orchestrator emits `game.asm` as the entry point for `rgbasm`. This file includes required hardware definitions, character maps, and sequences of bank inclusions (`[test/expected/game.asm:1-12]()`).

```asm
INCLUDE "hardware.inc"
INCLUDE "charmap.asm"
SETCHARMAP main
INCLUDE "bank_000.asm"
INCLUDE "bank_001.asm"
INCLUDE "bank_002.asm"
INCLUDE "bank_003.asm"
```
*Reference: `[test/expected/game.asm:6-12]()`*

```mermaid
graph TD
    Title["Output Generation Hierarchy"]
    gameAsm["game.asm"] --> hwInc["hardware.inc"]
    gameAsm --> cmap["charmap.asm"]
    gameAsm --> bank0["bank_000.asm"]
    gameAsm --> bank1["bank_001.asm"]
    bank0 --> rgbasm["rgbasm"]
    bank1 --> rgbasm
    rgbasm --> gameObj["game.o"]
    gameObj --> rgblink["rgblink"]
    rgblink --> gameGb["game.gb"]
```
*Figure 2: Output file generation and build dependency flow.*

Sources: `[test/expected/game.asm:1-12]`, `[test/expected/Makefile:1-22]`

### Bank Files (`bank_*.asm`)
For each ROM bank processed, `mgbdis` writes an individual assembly file named `bank_000.asm`, `bank_001.asm`, etc. These files contain labels, instruction mnemonics formatted according to user style flags (`[mgbdis.py:158-182]`), data directives (`db`, `dw`), and binary inclusions (`INCBIN`) for extracted graphics or raw assets.

### Hardware Definitions (`hardware.inc`)
`mgbdis` generates or references `hardware.inc` containing standard Game Boy hardware register mappings. The disassembler maps absolute memory addresses (such as `0xFF40` for `rLCDC` or `0xFF44` for `rLY`) to their standard symbolic names defined in `hardware_labels` (`[mgbdis.py:77-135]`).

### Character Maps (`charmap.asm`)
When text blocks and custom encodings are detected, character map definitions are emitted using RGBDS `CHARMAP` and `SETCHARMAP` syntax, allowing strings to be disassembled into readable text literals rather than raw byte arrays.

### Build Integration (`Makefile`)
To complete the round-trip capability, `mgbdis` generates a build `Makefile`. The generated makefile defines rules for compiling assembly files with `rgbasm`, linking objects with `rgblink`, fixing headers/checksums with `rgbfix`, compiling PNG graphics assets into tile formats (`.1bpp`/`.2bpp`) via `rgbgfx`, and verifying output byte-parity via checksum tools (`[test/expected/Makefile:1-22]()`).

```makefile
IMAGE_DEPS = gfx/OldSkoolOutlineThick.2bpp

all: game.gb

%.2bpp: %.png
	rgbgfx --colors embedded -o $@ $<

%.1bpp: %.png
	rgbgfx -d 1 -o $@ $<

game.o: game.asm bank_*.asm $(IMAGE_DEPS)
	rgbasm -o game.o game.asm

game.gb: game.o
	rgblink -n game.sym -m game.map -o $@ $<
	rgbfix -v -p 255 $@

	@if which md5sum &>/dev/null; then md5sum $@; else md5 $@; fi

clean:
	rm -f game.o game.gb game.sym game.map
	find . \( -iname '*.1bpp' -o -iname '*.2bpp' \) -exec rm {} +
```
*Reference: `[test/expected/Makefile:1-22]()`*

Sources: `[test/expected/game.asm:1-12]`, `[test/expected/Makefile:1-22]`, `[mgbdis.py:77-135]`

---

# Page: Bank Disassembly and Block Resolution

# Bank Disassembly and Block Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [test/expected/bank_002.asm](test/expected/bank_002.asm)

</details>



The purpose of this page is to document the `Bank` class (`[mgbdis.py:213-251]()`), its block resolution mechanism, the two-pass label discovery pipeline, and the routing of ROM address ranges to specialized block processors (`code`, `data`, `text`, `padding`, `image`). 

As a parent page, this section provides a high-level architectural overview. Detailed mechanics for instruction decoding, text map processing, and graphics extraction are delegated to their respective child pages:
- [Instruction Decoding and the SM83 Instruction Set](#2.2.1)
- [Text Blocks and Character Maps](#2.2.2)
- [Graphics Extraction (.image blocks)](#2.2.3)

---

## The `Bank` Class and Range Routing

The `Bank` class represents a single 16KB ROM bank (`ROM0` or `ROMX`). It maintains the state required to parse binary ROM bytes into structured RGBDS assembly code. During initialization, `Bank` configures memory base addresses, target address collections for control flow instructions (`call`, `jp`, `jr`), and a dispatch dictionary (`self.disassemble_block_range`) that maps block types to their respective range processing methods (`[mgbdis.py:213-249]`).

```mermaid
graph TD
    A["ROMBinary"] -->|"Instantiates"| B["Bank(number, symbols, style, bank0, size)"]
    B --> C["resolve_blocks()"]
    C --> D{"Block Type"}
    D -->|"code"| E["process_code_in_range"]
    D -->|"data"| F["process_data_in_range"]
    D -->|"text"| G["process_text_in_range"]
    D -->|"padding"| H["process_padding_in_range"]
    D -->|"image"| I["process_image_in_range"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Bank initialization and block range dispatch routing through `Bank` methods.*

Sources: `[mgbdis.py:213-251]()`

---

## Two-Pass Label Discovery and Block Resolution

Disassembling a Game Boy ROM successfully without prior symbol files requires discovering where code branches and subroutines exist. The `Bank` class implements a two-pass resolution strategy via `resolve_blocks()`:

1. **Pass 1 (Discovery)**: Iterates through defined code blocks, decodes SM83 instructions, and identifies absolute and relative jump/call targets (`call`, `jp`, `jr`). These targets are collected into `self.target_addresses` (`[mgbdis.py:231-235]()`) to ensure that branching destinations receive proper local or global labels.
2. **Pass 2 (Generation)**: Emits assembly instructions, data bytes, character-mapped text strings, padding directives, or extracted graphics based on the resolved block types and discovered labels.

```mermaid
graph LR
    subgraph "Pass 1"
        P1A["ParseSymbolRanges"] --> P1B["DecodeInstructions"]
        P1B --> P1C["CollectTargetAddresses"]
    end
    subgraph "Pass 2"
        P2A["ApplyDiscoveredLabels"] --> P2B["DispatchBlockProcessors"]
        P2B --> P2C["EmitAssemblyOutput"]
    end
    P1C --> P2A

    style P1A fill:#fff,stroke:#000,stroke-width:1px
    style P1B fill:#fff,stroke:#000,stroke-width:1px
    style P1C fill:#fff,stroke:#000,stroke-width:1px
    style P2A fill:#fff,stroke:#000,stroke-width:1px
    style P2B fill:#fff,stroke:#000,stroke-width:1px
    style P2C fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: The two-pass block resolution and label discovery pipeline.*

Sources: `[mgbdis.py:213-251]()`

---

## Block Type Processors

The `Bank` disassembler routes blocks to specialized handlers depending on the user configuration or automatic heuristics defined in symbol tables:

- **Code Blocks (`.code`)**: Handled by `process_code_in_range`, which translates ROM bytes into SM83 instructions utilizing lookup tables from `instruction_set.py`. For details, see [Instruction Decoding and the SM83 Instruction Set](#2.2.1).
- **Data Blocks (`.data`)**: Emits raw byte declarations using `db` or equivalent directives for unstructured binary tables or pointer arrays (e.g., `test/expected/bank_002.asm:8-10`).
- **Text Blocks (`.text`)**: Handled by `process_text_in_range`, parsing multi-byte character sequences and emitting `SETCHARMAP` or string literals. For details, see [Text Blocks and Character Maps](#2.2.2).
- **Padding Blocks (`.padding`)**: Identifies repeated padding patterns (such as `$00` or `$ff`) and compresses them into clean spacer directives.
- **Image Blocks (`.image`)**: Handled by `process_image_in_range`, extracting 1bpp or 2bpp tile graphics into `.png` files via `png.py` and generating `INCBIN` directives. For details, see [Graphics Extraction (.image blocks)](#2.2.3).

Sources: `[mgbdis.py:243-249]`, `[test/expected/bank_002.asm:1-11]()`

---

# Page: Instruction Decoding and the SM83 Instruction Set

# Instruction Decoding and the SM83 Instruction Set

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instruction_set.py](instruction_set.py)
- [mgbdis.py](mgbdis.py)

</details>



## Purpose and Scope

This page details how `mgbdis` decodes raw ROM binary data into structured Game Boy (SM83) assembly instructions using `instruction_set.py` and `mgbdis.py`. It covers the core instruction tables, prefixed opcode handling, operand placeholder types (`d8`, `d16`, `a8`, `a16`, `r8`, `vec`), stylistic variant configuration, and special instruction cases such as `STOP`.

---

## Instruction Tables and Lookup (`instruction_set.py`)

The SM83 instruction set architecture is defined via dictionary lookup tables in `instruction_set.py`. The disassembler relies on two primary global dictionaries to map single-byte and prefix-extended opcodes to their human-readable mnemonic representations:

- `instructions`: Maps 8-bit base opcodes (`0x00` through `0xFF`) to mnemonic strings [instruction_set.py:1-275]().
- `cb_instructions`: Maps prefixed opcodes following the `0xCB` escape byte to their corresponding bit/shift/rotate mnemonics [instruction_set.py:277-305]().

When the disassembler encounters the base opcode `0xCB` during code stream analysis, it shifts execution to look up the subsequent byte in `cb_instructions` rather than `instructions`.

```mermaid
graph TD
    subinstruction["RomByteBuffer"] -->|ReadOpcode| lookup["InstructionLookup"]
    lookup -->|BaseOpcode| baseTable["instructions / instruction_set.py"]
    lookup -->|CB-Prefix 0xCB| cbTable["cb_instructions / instruction_set.py"]
    baseTable -->|MnemonicString| formatter["InstructionFormatter"]
    cbTable -->|MnemonicString| formatter
```
**Sources:** `instruction_set.py:1-305`, `mgbdis.py:19`

---

## Operand Types and Placeholders

Instruction definitions in `instruction_set.py` use string templates containing embedded operand specifiers. During the disassembly phase, these placeholders are parsed and replaced with actual immediate values, relative offsets, or vector addresses extracted directly from the ROM byte stream.

The standard operand specifiers include:
- `d8`: 8-bit immediate data (e.g., `ld b,d8`) [instruction_set.py:9]()
- `d16`: 16-bit immediate data (e.g., `ld bc,d16`) [instruction_set.py:4]()
- `a8`: 8-bit low-page address for `ldh` operations (e.g., `ldh [a8],a`) [instruction_set.py:241]()
- `a16`: 16-bit absolute memory address (e.g., `jp a16`) [instruction_set.py:210]()
- `r8`: 8-bit signed relative jump offset (e.g., `jr pc+r8`) [instruction_set.py:28]()
- `vec`: Restart vector target mapping (e.g., `rst vec`) [instruction_set.py:214]()

```mermaid
graph TD
    rawBytes["ROMStreamBytes"] --> operandParser["OperandParser"]
    operandParser -->|"Extract d8/d16/a8/a16/r8/vec"| template["InstructionTemplate"]
    template -->|FormatValue| hexFormatter["hex_byte / hex_word / to_signed"]
    hexFormatter --> finalOutput["AssembledLineString"]
```
**Sources:** `mgbdis.py:158-198`, `instruction_set.py:1-275`

---

## Style and Variant Output Options

Mnemonic variations and styling preferences are managed via `apply_style_to_instructions()` in `mgbdis.py`. This function processes user-specified style configurations to substitute alternate instruction variants (such as specific assembler syntax preferences) and format undefined opcodes as standard data bytes using the `db` directive [mgbdis.py:199-210]().

Hexadecimal representations are dynamically adjusted based on the uppercase configuration flag via utility functions `hex_word()`, `hex_byte()`, and `hex()` [mgbdis.py:158-176]().

```mermaid
graph TD
    config["StyleConfigDict"] --> applyStyle["apply_style_to_instructions"]
    applyStyle -->|UndefinedOpcode| dbFallback["db Directive Substitution"]
    applyStyle -->|VariantMatch| variantLookup["instruction_variants Lookup"]
    config -->|UppercaseHex| hexFormat["hex_byte / hex_word / hex"]
    dbFallback --> finalInstructions["ConfiguredInstructionsMap"]
    variantLookup --> finalInstructions
```
**Sources:** `mgbdis.py:199-210`, `mgbdis.py:158-176`

---

## Special Instruction Handling (`STOP` and others)

Certain instructions require special handling during decoding due to hardware specificities or padding behaviors on the Game Boy:

- **`STOP` (`0x10`)**: The `stop` instruction on the Game Boy is historically followed by an immediate zero byte (`0x00`) padding byte to halt the CPU clock effectively until a button is pressed. Disassemblers must account for this extra byte to prevent misalignment in the instruction stream.
- **Undocumented Opcodes**: Opcodes that do not map to valid SM83 instructions (such as `0xD3`, `0xDB`, `0xDD`, etc.) fall back to raw data directives like `db $d3` to maintain binary round-trip parity [instruction_set.py:227-254]().

**Sources:** `instruction_set.py:20`, `instruction_set.py:227-254`, `mgbdis.py:199-204`

---

# Page: Text Blocks and Character Maps

# Text Blocks and Character Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [test/expected/charmap.asm](test/expected/charmap.asm)
- [test/src/charmap.asm](test/src/charmap.asm)

</details>



## Overview and Scope

The text block and character map subsystem of `mgbdis` is responsible for translating raw ROM byte sequences into human-readable RGBDS assembly strings using custom character encodings. This page covers `CharacterMap` parsing, `SETCHARMAP` directive emission, multi-byte sequence matching algorithms, and the configuration of text blocks via `charmap=` or `cm=` magic label arguments.

Sources: `[mgbdis.py:213-250](), [test/src/charmap.asm:1-12]()`

---

## CharacterMap Parsing and Data Structures

Game Boy ROMs frequently use custom tile indices instead of ASCII for text rendering. `mgbdis` supports parsing character maps (often defined via `.sym` files or bundled directives) to map byte sequences back to their corresponding string tokens.

Character maps define bidirectional relationships between string literals and byte arrays. As seen in test definitions, directives like `CHARMAP` map character strings to one or more byte values [test/src/charmap.asm:1-12]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Charmap Definition File"]
        B["ROM Text Region"]
    end
    subgraph "CodeEntitySpace"
        C["Bank.process_text_in_range"]
        D["CharacterMap Engine"]
        E["SETCHARMAP Directive"]
    end
    A --> D
    B --> C
    C --> D
    D --> E
```

Sources: `[mgbdis.py:213-250](), [test/src/charmap.asm:1-12]()`

---

## The `charmap=` and `cm=` Block Arguments

When defining ranges within symbol files, text blocks can be configured to use specific character map definitions using block arguments. The `charmap=` (or its shorthand `cm=`) argument tells the disassembler which character map context to activate before processing the corresponding byte range.

*   **Argument syntax**: `.text:length,charmap=map_name` or `.text:length,cm=map_name`
*   **Behavior**: Emits a `SETCHARMAP` assembler directive prior to outputting the decoded text lines.

Sources: `[mgbdis.py:213-250]()`

---

## Multi-Byte Sequence Matching and Emission

Text disassembly does not merely process single bytes; it inspects streams of bytes to check for multi-byte character mappings (such as multi-byte control codes or wide glyphs). 

### Matching Algorithm Flow

```mermaid
graph TD
    NodeStart["Byte Stream Position"] --> NodeCheck["Lookup Multi-Byte Sequences"]
    NodeCheck --> NodeMatch{"Match Found?"}
    NodeMatch -- "Yes" --> NodeEmitString["Emit String Token / Literal"]
    NodeMatch -- "No" --> NodeFallback["Fallback to Single Byte db / Hex"]
    NodeEmitString --> NodeAdvance["Advance Stream Pointer"]
    NodeFallback --> NodeAdvance
```

Sources: `[mgbdis.py:213-250]()`

---

## SETCHARMAP Emission

When switching between different character maps across different blocks, `mgbdis` automatically generates `SETCHARMAP` statements in the output assembly stream, mirroring definitions established in files like `charmap.asm` [test/src/charmap.asm:1-12]().

```assembly
NEWCHARMAP cmap
CHARMAP "<up>", 1
CHARMAP "<down>", 2
```

Sources: `[test/src/charmap.asm:1-5](), [test/expected/charmap.asm:1-5]()`

---

# Page: Graphics Extraction (.image blocks)

# Graphics Extraction (.image blocks)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mgbdis.py](mgbdis.py)
- [png.py](png.py)
- [test/expected/gfx/OldSkoolOutlineThick.png](test/expected/gfx/OldSkoolOutlineThick.png)

</details>



This page details how `mgbdis` extracts raw Game Boy tile data from ROM binaries and converts them into PNG images using `png.py`, as well as how it emits `INCBIN` directives and `rgbgfx` rules for reassembly.

Sources: `mgbdis.py:248()`, `png.py:1-40()`

---

## 1. Overview of Graphics Blocks

In `mgbdis`, graphics blocks (`.image`) specify regions of the ROM that contain tile data (1bpp or 2bpp). During disassembly, the tool decodes these binary tiles into viewable PNG files and emits assembly directives to include the original binary data via `INCBIN`.

When `Bank.resolve_blocks()` [mgbdis.py:257()] or block processors run, `.image` ranges trigger `process_image_in_range` [mgbdis.py:248()].

Sources: `mgbdis.py:213-250()`

---

## 2. Data Decoding Flow and `png.py` Integration

The graphics extraction pipeline reads raw byte streams from the ROM buffer, maps pixel bit-planes to palette indices, and writes out a PNG file using the bundled `png.py` library.

```mermaid
title "Graphics Extraction Data Flow"
graph TD
    A["ROM Binary Data"] -->| "process_image_in_range" | B["Tile Bit-Plane Parsing"]
    B -->| "1bpp / 2bpp Decoding" | C["Pixel Index Matrix"]
    C -->| "Palette Mapping" | D["RGB / Indexed Color Array"]
    D -->| "png.Writer" | E["Output PNG File"]
    F[".image Block Args"] -->| "Width, Palette, etc." | B
    
    subgraph "Code Entities"
        B -.->|Calls| G["Bank.process_image_in_range"]
        D -.->|Uses| H["png.Writer"]
    end
```

Sources: `mgbdis.py:15-16()`, `png.py:50-65()`

---

## 3. Configuration Arguments: Width and Palettes

`.image` blocks accept several optional arguments in the symbol configuration file to control how the tile data is interpreted and rendered:

* **Width (`width=` or `w=`)**: Specifies the width of the image in tiles (or pixels, depending on configuration).
* **Palette (`palette=` or `pal=`)**: Defines the color mapping for the decoded pixel indices.
* **BPP (`1bpp` / `2bpp`)**: Determines whether the graphics data uses 1 bit per pixel or 2 bits per pixel (standard Game Boy tiles use 2bpp, occupying 16 bytes per 8x8 tile).

Sources: `mgbdis.py:213-250()`

---

## 4. INCBIN Emission and `rgbgfx` Rebuild Rules

For reassembly with `rgbgfx` and `rgbasm`, `mgbdis` outputs assembly source code that references the extracted binary files or uses `INCBIN` directives. 

```mermaid
title "Rebuild Rule Pipeline"
graph LR
    A["Original ROM"] -->|Disassembly| B["Generated .asm Files"]
    A -->|Extract Graphics| C["PNG Assets"]
    C -->|rgbgfx compiler| D["Binary Tile Data .bin"]
    D -->|INCBIN directive| E["rgbasm Reassembly"]
    E -->|Output ROM| F["Byte-Parity Match"]
```

Sources: `mgbdis.py:213-250()`

---

# Page: Symbols and Hardware Labels

# Symbols and Hardware Labels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hardware.inc](hardware.inc)
- [mgbdis.py](mgbdis.py)
- [test/expected/hardware.inc](test/expected/hardware.inc)

</details>



## Purpose and Scope
This section details how `mgbdis` manages symbol resolution, built-in vector definitions, hardware register labels, and the inclusion of the standard Game Boy hardware definition file (`hardware.inc`). Symbol management allows raw addresses in ROM to be replaced with human-readable names (`RST_00`, `VBlankInterrupt`, etc.) and magic labels (`.code`, `.data`, `.text`) during disassembly.

---

## 1. Default and GBC Symbol Sets

The disassembler initializes its symbol table using predefined lists for standard Game Boy systems and Game Boy Color (CGB) extensions. These include reset vectors, interrupt handlers, and cartridge header fields.

- `default_symbols`: Defines fixed addresses for RST vectors (`00:0000` through `00:0038`), interrupt service routines (`VBlankInterrupt` at `00:0040`, `LCDCInterrupt` at `00:0048`, etc.), the boot vector (`Boot` at `00:0100`), and standard header fields (`HeaderLogo`, `HeaderTitle`, `HeaderCartridgeType`, etc.) `[mgbdis.py:21-67]`.
- `gbc_symbols`: Appends Game Boy Color-specific header annotations such as `HeaderManufacturerCode` and `HeaderCGBFlag` when CGB mode or auto-detection is enabled `[mgbdis.py:69-75]`.

```mermaid
graph TD
    sub5["Natural Language Space: Reset Vectors & Headers"] --> code5["Code Entity Space: default_symbols"]
    sub6["Natural Language Space: CGB Header Extensions"] --> code6["Code Entity Space: gbc_symbols"]

    code5 --> parse["Bank Symbol Resolution"]
    code6 --> parse

    style sub5 fill:none,stroke:none
    style code5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
    style code6 fill:none,stroke:none
    style parse fill:none,stroke:none
```
*Diagram 1: Bridging architectural symbol concepts to Python collection definitions.*

Sources: `[mgbdis.py:21-75]()`

---

## 2. Hardware Register Labels

Memory-mapped I/O registers in the range `0xFF00` to `0xFF7F` and `0xFFFF` are mapped to standard RGBDS mnemonics using the `hardware_labels` dictionary `[mgbdis.py:77-135]`. 

During instruction decoding and operand formatting, addresses matching these keys are automatically substituted with their corresponding register names (e.g., `0xFF40` becomes `rLCDC`, `0xFF00` becomes `rP1`, `0xFFFF` becomes `rIE`).

```mermaid
graph TD
    ioAddr["Memory Address (e.g. 0xFF40)"] --> lookup["hardware_labels Lookup"]
    lookup --> regName["RGBDS Identifier (rLCDC)"]
    regName --> emitter["Assembly Instruction Formatter"]

    style ioAddr fill:none,stroke:none
    style lookup fill:none,stroke:none
    style regName fill:none,stroke:none
    style emitter fill:none,stroke:none
```
*Diagram 2: Hardware register lookup pipeline mapping raw I/O addresses to RGBDS labels.*

Sources: `[mgbdis.py:77-135]()`

---

## 3. Bundled `hardware.inc` Definitions

To ensure that the generated assembly projects can be built immediately with RGBDS, `mgbdis` writes a copy of `hardware.inc` to the output directory during ROM loading. 

This file defines general memory region constants (`_VRAM`, `_SRAM`, `_RAM`, `_OAMRAM`, `_IO`, `_HRAM`), memory bank controllers (`rRAMG`, `rROMB0`, `rRAMB`), and extensive bit flag constants for I/O registers `[hardware.inc:71-197]`. It includes an explicit revision check macro (`rev_Check_hardware_inc`) to enforce compatibility with RGBDS version 0.5.0 or later `[hardware.inc:43-68]`.

Sources: `[hardware.inc:1-197]`, `[test/expected/hardware.inc:1-197]()`

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [test/Makefile](test/Makefile)

</details>



## Purpose and Scope

The testing and continuous integration infrastructure of `mgbdis` verifies the correctness of the disassembler through an end-to-end round-trip pipeline. This pipeline ensures that assembling a reference source file produces a Game Boy ROM (`.gb`), disassembling that ROM reconstructs identical source code and assets, and rebuilding the disassembly yields a binary with exact byte-for-byte parity against the original ROM. 

This page provides a high-level overview of the test harnesses, test source files, expected baselines, and CI workflows. For deeper technical details, refer to the child pages linked below:
- Test Harness: [Test Harness (test/Makefile)](#3.1)
- Test ROM Source: [Test ROM Source](#3.2)
- Expected Output Baselines: [Expected Output Baselines](#3.3)
- CI Pipeline: [GitHub Actions Workflow](#3.4)

Sources: `[test/Makefile:1-42]()`, `[.github/workflows/test.yml:1-45]()`

---

## End-to-End Verification Pipeline

The verification process follows a multi-stage flow starting from test source compilation and ending with binary comparison. 

### Pipeline Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Build and Test Pipeline"
      A["TestAssemblySource"] -->|"rgbasm/rgblink"| B["TestRomBinary"]
      B -->|"mgbdis.py"| C["DisassembledOutput"]
      C -->|"diff"| D["ExpectedBaselines"]
      C -->|"make -C disassembly"| E["RebuiltRomBinary"]
      B -->|"xxd diff"| E
    end

    subgraph "CodeEntitySpace: Repository Files"
      F["test/src/test.asm"] -->|"test/Makefile:14-22"| G["test/gb"]
      G -->|"test/Makefile:25-31"| H["disassembly/"]
      H -->|"test/Makefile:29-30"| I["test/expected/"]
      H -->|"test/Makefile:33-38"| J["disassembly/game.gb"]
      G -->|"test/Makefile:36-38"| J
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
*Figure 1: High-level mapping of the end-to-end verification pipeline from natural language concepts to concrete code entities.*

Sources: `[test/Makefile:14-38]()`

---

## Test Harness Summary

The test harness is managed via a dedicated `Makefile` located in the `test/` directory. It coordinates cleaning artifacts, building the test ROM, running the disassembler, diffing text output against expectations, and rebuilding the disassembled project to verify binary equivalence.

For details on individual `make` targets (`all`, `clean`, `test-disasm`, `test-built`, `update-expected`) and the byte-parity check, see [Test Harness (test/Makefile)](#3.1).

Sources: `[test/Makefile:1-42]()`

---

## Test ROM Source Summary

The test ROM sources (`src/test.asm`, `src/charmap.asm`, and `src/font.asm`) alongside `test.sym` exercise specific features of `mgbdis`, including instruction decoding, custom character maps, text blocks, padding, and graphics extraction.

For details on how these source assets trigger specific disassembler paths, see [Test ROM Source](#3.2).

Sources: `[test/Makefile:14-17](), [test/Makefile:28]()`

---

## Expected Output Baselines Summary

The `test/expected/` directory houses the golden master files (`bank_000-003.asm`, `game.asm`, `hardware.inc`, graphics assets) used to validate disassembler regression behavior.

For a walkthrough of these baselines and instructions on updating them via `make update-expected`, see [Expected Output Baselines](#3.3).

Sources: `[test/Makefile:29](), [test/Makefile:40-42]()`

---

## GitHub Actions Workflow Summary

Continuous integration is automated via GitHub Actions in `.github/workflows/test.yml`. The workflow triggers on pushes and pull requests to the `master` branch, bootstraps the RGBDS toolchain from official releases, and executes the test suite.

For details on workflow triggers, toolchain setup, and job execution, see [GitHub Actions Workflow](#3.4).

Sources: `[.github/workflows/test.yml:1-45]()`

---

# Page: Test Harness (test/Makefile)

# Test Harness (test/Makefile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/Makefile](test/Makefile)

</details>



The test harness defined in `test/Makefile` provides an end-to-end automated verification pipeline for `mgbdis`. It compiles a comprehensive test ROM from source using the RGBDS toolchain (`rgbasm`, `rgblink`, `rgbfix`), runs `mgbdis.py` to disassemble the resulting binary, compares the resulting text files against expected baselines, and finally rebuilds the disassembled output to verify complete binary parity (`xxd` byte-for-byte identity) [test/Makefile:4-42]().

Sources: [test/Makefile:1-42]()

---

## Make Targets

The `test/Makefile` script exposes several key targets designed to orchestrate building, testing, and baseline maintenance [test/Makefile:4-42](). Because test execution relies on sequential artifact generation, parallel execution is explicitly disabled via `.NOTPARALLEL` [test/Makefile:4]().

### Target Summary

| Target | Description | Dependencies / Actions |
| :--- | :--- | :--- |
| `all` | Executes the complete test sequence [test/Makefile:6]() | `clean`, `test.gb`, `test-disasm`, `test-built` [test/Makefile:6]() |
| `clean` | Purges all temporary build artifacts and test binaries [test/Makefile:8-12]() | Removes `disassembly/`, `build/`, and `test.gb` [test/Makefile:10-12]() |
| `test.gb` | Compiles the test ROM binary [test/Makefile:19-23]() | Depends on `build/test.o`; runs `rgblink`, `rgbfix`, and prints MD5 hash [test/Makefile:19-23]() |
| `test-disasm` | Disassembles `test.gb` and compares output text [test/Makefile:25-31]() | Runs `mgbdis.py` and diffs `expected/` vs `disassembly/` [test/Makefile:28-29]() |
| `test-built` | Rebuilds the disassembly and checks binary parity [test/Makefile:33-38]() | Runs `make -C disassembly` and compares binary hexdumps [test/Makefile:35-36]() |
| `update-expected` | Refreshes text baselines [test/Makefile:40-42]() | Copies current `disassembly/*` into `expected/` [test/Makefile:42]() |

Sources: [test/Makefile:4-42]()

### Diagram: Build and Disassembly Pipeline

The following diagram maps the high-level build and test intentions to the concrete make targets, build tools, and script invocations inside `test/Makefile`.

```mermaid
graph TD
    UserReq[""Clean Build & Test Suite""] --> TargetAll[""Target: all [test/Makefile:6]""]
    
    TargetAll --> TargetClean[""Target: clean [test/Makefile:8-12]""]
    TargetAll --> TargetRom[""Target: test.gb [test/Makefile:19-23]""]
    TargetAll --> TargetDisasm[""Target: test-disasm [test/Makefile:25-31]""]
    TargetAll --> TargetBuilt[""Target: test-built [test/Makefile:33-38]""]

    TargetClean --> RmFiles[""rm -rf disassembly build test.gb [test/Makefile:10-12]""]
    
    TargetRom --> Rgbasm[""rgbasm -o build/test.o src/test.asm [test/Makefile:17]""]
    Rgbasm --> Rgblink[""rgblink -n build/test.sym -m build/test.map [test/Makefile:21]""]
    Rgblink --> Rgbfix[""rgbfix -v -p 255 test.gb [test/Makefile:22]""]

    TargetDisasm --> RunMgbdis[""mgbdis.py test.gb --character-map-path=src/charmap.asm [test/Makefile:28]""]
    TargetBuilt --> MakeDisasm[""make -C disassembly [test/Makefile:35]""]
```
Sources: [test/Makefile:4-42]()

---

## Verification and Round-Trip Byte-Parity Check

The core strength of the `mgbdis` test harness lies in its two-tier validation phase: text comparison and binary round-trip comparison [test/Makefile:25-38]().

### 1. Text Disassembly Validation (`test-disasm`)
The `test-disasm` target invokes the disassembler directly against the generated `test.gb` binary, passing the custom character map `src/charmap.asm` [test/Makefile:28]():
```bash
PYTHONWARNINGS=error ../mgbdis.py test.gb --character-map-path=src/charmap.asm
```
It then compares the generated `disassembly/` directory against the `expected/` baseline folder using `diff` with trailing carriage return stripping [test/Makefile:29-30]():
```bash
diff -r --strip-trailing-cr expected disassembly
```
If any discrepancy occurs, the target aborts with an exit code of `1` [test/Makefile:31]().

### 2. Binary Round-Trip Parity (`test-built`)
The `test-built` target ensures that the generated disassembly is not only readable and textually stable, but structurally and functionally equivalent to the original binary [test/Makefile:33-38](). It triggers a nested `make` inside the `disassembly/` directory [test/Makefile:35]():
```bash
$(MAKE) -C disassembly
```
Once `disassembly/game.gb` is compiled by RGBDS from the disassembled output, a byte-by-byte comparison is performed using `xxd` and `diff` [test/Makefile:36-37]():
```bash
diff -u <(xxd test.gb) <(xxd disassembly/game.gb)
```
If the hexdumps match completely, absolute byte-parity is confirmed [test/Makefile:37]().

Sources: [test/Makefile:25-38]()

### Diagram: Verification Flow

```mermaid
graph TD
    SubDisasm[""Textual Verification: test-disasm [test/Makefile:25-31]""] --> InvMgbdis[""Run mgbdis.py [test/Makefile:28]""]
    InvMgbdis --> DiffText[""diff -r expected disassembly [test/Makefile:29]""]
    DiffText -->|Identical| TextPass[""✅ Disassembly matches expected [test/Makefile:30]""]
    DiffText -->|Mismatch| TextFail[""❌ Fail test-disasm [test/Makefile:31]""]

    SubBinary[""Binary Round-Trip: test-built [test/Makefile:33-38]""] --> InvMake[""make -C disassembly [test/Makefile:35]""]
    InvMake --> GenGb[""Generate disassembly/game.gb""]
    GenGb --> HexDump[""xxd test.gb vs xxd disassembly/game.gb [test/Makefile:36]""]
    HexDump --> DiffBin[""diff -u hexdumps [test/Makefile:36]""]
    DiffBin -->|Identical| BinPass[""✅ Assembled ROM matches original [test/Makefile:37]""]
    DiffBin -->|Mismatch| BinFail[""❌ Fail test-built [test/Makefile:38]""]
```
Sources: [test/Makefile:25-38]()

---

## Updating Baselines

When disassembler output formatting changes intentionally (e.g., improved instruction variants, updated comment headers, or refined label generation), the expected baselines must be updated to match the new output [test/Makefile:40-42]().

The `update-expected` target automates this workflow [test/Makefile:40-42]():
```bash
update-expected:
	@echo "$(BOLD_WHITE)Updating \"expected\" from \"disassembly\"...$(RESET)"
	cp -r disassembly/* expected
```
Developers running `make update-expected` copy the contents of the current `disassembly/` build directly over the `expected/` version-controlled baseline files [test/Makefile:41-42]().

Sources: [test/Makefile:40-42]()

---

# Page: Test ROM Source

# Test ROM Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/src/charmap.asm](test/src/charmap.asm)
- [test/src/font.asm](test/src/font.asm)
- [test/src/test.asm](test/src/test.asm)
- [test/test.sym](test/test.sym)

</details>



## Purpose and Scope

The test ROM source files located in `test/src/` (`test.asm`, `charmap.asm`, and `font.asm`), alongside the symbol file `test/test.sym`, form the comprehensive validation suite for `mgbdis`. Together, they exercise virtually every core feature of the disassembler, including custom character maps (`charmap=`), multi-byte character translations, graphics asset extraction (`.image`), bank switching, pointer detection, metadata parsing, and specialized magic label annotations.

Sources: [`test/src/test.asm:1-202`]()

---

## Test ROM Structure (`test/src/test.asm`)

`test/src/test.asm` is a structured Game Boy assembly source file designed to be assembled, disassembled, and byte-compared against the expected disassembly output. It targets an MBC1 cartridge configuration with a 64KB ROM size (`CART_ROM_64KB`).

### Key Sections and Features Exercised

1. **Includes and Directives**:
   - Includes hardware definitions via `INCLUDE "../hardware.inc"` [test/src/test.asm:1]().
   - Includes custom character maps via `INCLUDE "src/charmap.asm"` [test/src/test.asm:2]() and selects the default charmap with `SETCHARMAP main` [test/src/test.asm:3]().
   - Utilizes custom macros like `copy_to_map` to handle tilemap copying [test/src/test.asm:5-10]().

2. **Fixed Vectors and Header Metadata**:
   - Defines standard Game Boy entry points and header slots, such as `ROM0[$10]` (NOP stub) [test/src/test.asm:13-15](), `ROM0[$18]` (`SetRomBank`) [test/src/test.asm:18-21](), and the boot jump at `ROM0[$100]` [test/src/test.asm:24-27]().
   - Populates cartridge header metadata fields including title (`$134`) [test/src/test.asm:29-31](), compatibility flag (`$143`) [test/src/test.asm:33-35](), cartridge type (`$147`) [test/src/test.asm:37-39](), and ROM size (`$148`) [test/src/test.asm:41-43]().

3. **Execution Logic and Library Subroutines**:
   - Implements main control flow in `Main` at `ROM0[$150]` [test/src/test.asm:45-63](), performing stack initialization, banking operations via `rst SetRomBank`, and a halted main loop [test/src/test.asm:56-59]() with trailing data bytes (`stop`, `$10`, `$69`) [test/src/test.asm:61-62]() to test instruction decoder edge cases.
   - Includes memory utility routines `MemCopy` and `MemSet` at `ROM0[$200]` [test/src/test.asm:65-90]().

4. **Text Blocks and Charmap Scope Switching**:
   - Exercises plain text strings, directional/symbolic tags (`<up>`, `<down>`, `<smiley>`, etc.), and escaped characters (`\\\{\}/\"_\"`) within `SECTION "text", ROM0[$300]` [test/src/test.asm:93-134]().
   - Uses `PUSHC cmap` and `POPC` assembler directives to push and pop custom character map contexts inline [test/src/test.asm:107-124]().

5. **Graphics Assets and Multi-Bank ROMX Data**:
   - Embeds font tile data directly via `INCLUDE "src/font.asm"` in `SECTION "font", ROM0[$400]` [test/src/test.asm:137-138]().
   - Exercises cross-bank pointers and data tables located in `ROMX` Bank 2 (`SomePointers`, `SomeData`) [test/src/test.asm:141-155]().
   - Implements bank-3 initialization logic (`Init`) that copies tile data to VRAM and sets up screen tilemaps [test/src/test.asm:157-201]().

```mermaid
graph TD
    TestAsm["test/src/test.asm"] --> Includes["Includes & Macros\n(hardware.inc, charmap.asm)"]
    TestAsm --> Header["Header Metadata\n(Title, MBC1, 64KB)"]
    TestAsm --> CodeROM0["ROM0 Execution Logic\n(Main, MemCopy, MemSet)"]
    TestAsm --> TextBlocks["Text & Charmap Blocks\n(PUSHC/POPC, Escaped strings)"]
    TestAsm --> BankROMX["ROMX Banks (Bank 2 & 3)\n(Pointers, Init routine, VRAM copy)"]
    
    FontAsm["test/src/font.asm"] --> TestAsm
    CharmapAsm["test/src/charmap.asm"] --> TestAsm
```
Sources: [`test/src/test.asm:1-202`]()

---

## Custom Character Maps (`test/src/charmap.asm`)

`test/src/charmap.asm` establishes the `cmap` character map configuration used by the disassembler and reassembler to map symbolic text representations to raw byte values in ROM text blocks.

### Mappings Defined
- **Directional Tags**: Maps UI arrows `<up>`, `<down>`, `<right>`, `<left>` to single-byte codes (`1` through `4`) [test/src/charmap.asm:2-5]().
- **Complex Symbols**: Maps `<smiley>` to a multi-byte sequence (`$3a, $29`) [test/src/charmap.asm:6]() and `<supports save states>` to a sequence of ten byte values (`$16`–`$1f`) [test/src/charmap.asm:7]().
- **Literal Strings & Digits**: Maps spaces, individual characters (`a`, `b`, `c`), and multi-character substitutions (`ab` -> `$43`) [test/src/charmap.asm:8-12]().

```mermaid
graph LR
    CharmapSrc["test/src/charmap.asm"] --> Define["NEWCHARMAP cmap"]
    Define --> Maps["CHARMAP Entries\n(<up> -> 1, <smiley> -> $3a $29, ab -> $43)"]
    Maps --> DisasmMatch["Disassembler Multi-byte / Tag Matching"]
```
Sources: [`test/src/charmap.asm:1-12`]()

---

## Font and Graphics Assets (`test/src/font.asm`)

`test/src/font.asm` contains raw Game Boy 2bpp tile data representing the `OldSkoolOutlineThick` font sheet. 

### Implementation Details
- Defines raw database directives (`DB`) containing tile rows [test/src/font.asm:17-113]().
- When paired with the magic label annotation `.image:800:w256,pe4` in `test/test.sym` [test/src/test.sym:30](), `mgbdis` extracts this byte region into a PNG graphics file (`old-skool-outline-thick.png`) and emits an `INCBIN` directive in the disassembled assembly output instead of raw `DB` statements.

Sources: [`test/src/font.asm:1-113`](), [`test/test.sym:29-30`]()

---

## Symbol Annotations and Magic Labels (`test/test.sym`)

`test/test.sym` provides symbol mappings and magic label directives that guide `mgbdis` during the two-pass disassembly process. It exercises advanced block formatting rules.

### Magic Labels Exercised in `test.sym`

| Address / Symbol | Magic Label Annotation | Disassembler Feature Exercised |
| :--- | :--- | :--- |
| `00:0300 Heading` | `.text:f` | Fixed-length text block of 15 (`$f`) bytes [test/test.sym:10-11]() |
| `00:032a Konami` | `.text:c:charmap=cmap` | Text block using custom charmap `cmap` over 12 (`$c`) bytes [test/test.sym:16-17]() |
| `00:0334 Smile` | `.text:2:charmap=cmap` | 2-byte text block using `cmap` [test/test.sym:18-19]() |
| `00:0400 OldSkoolOutlineThick` | `.image:800:w256,pe4` | Image extraction: 800 bytes, width 256px, palette 4 entries [test/test.sym:29-30]() |
| `02:4000 SomePointers` | `.data:6:3` | Data block: 6 structures of width 3 bytes [test/test.sym:32-33]() |
| `02:4010 SomeData` | `.data:20` | Data block: 32 (`$20`) raw byte entries [test/test.sym:34-35]() |

```mermaid
graph TD
    SymFile["test/test.sym"] --> TextAnnotations["Text Magic Labels\n(.text:f, .text:c:charmap=cmap)"]
    SymFile --> ImageAnnotations["Image Magic Labels\n(.image:800:w256,pe4)"]
    SymFile --> DataAnnotations["Data Magic Labels\n(.data:6:3, .data:20)"]

    TextAnnotations --> DisasmEngine["Bank.resolve_blocks()\n(mgbdis.py)"]
    ImageAnnotations --> DisasmEngine
    DataAccess["Data Processors"] --> DisasmEngine
```
Sources: [`test/test.sym:1-37`]()

---

# Page: Expected Output Baselines

# Expected Output Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/expected/bank_000.asm](test/expected/bank_000.asm)
- [test/expected/bank_001.asm](test/expected/bank_001.asm)
- [test/expected/bank_002.asm](test/expected/bank_002.asm)
- [test/expected/bank_003.asm](test/expected/bank_003.asm)
- [test/expected/game.asm](test/expected/game.asm)

</details>



## Purpose and Scope
This document details the expected output baselines located in `test/expected/` within the `mgbdis` test harness. These files act as golden reference artifacts against which the disassembler's output is verified during end-to-end regression testing. The scope covers master orchestration (`game.asm`), bank-specific disassembly outputs (`bank_000.asm` through `bank_003.asm`), architecture-specific include files (`hardware.inc`), and the workflow for updating these baselines.

---

## Baseline Architecture and File Layout
The `test/expected/` directory contains a complete RGBDS-compliant project structure generated from the reference test ROM (`test.gb`). When the test harness executes, the disassembler writes newly generated assembly files to a temporary workspace, which are subsequently compared byte-for-byte or line-by-line against the contents of `test/expected/`.

```
test/expected/
├── game.asm
├── bank_000.asm
├── bank_001.asm
├── bank_002.asm
├── bank_003.asm
└── hardware.inc
```

Sources: `test/expected/game.asm:1-12`, `test/expected/bank_000.asm:1-6`

---

## Master Assembly Integration (`game.asm`)
The file `test/expected/game.asm` serves as the entry point for the RGBDS assembler (`rgbasm`). It establishes the compilation order, includes hardware definitions, sets up character mappings, and pulls in individual bank assembly files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MasterAssemblyProject"] --> B["HardwareDefinitions"]
        A --> C["CharacterMapping"]
        A --> D["ROMBankFiles"]
    end

    subgraph "CodeEntitySpace"
        E["test/expected/game.asm"] --> F["test/expected/hardware.inc"]
        E --> G["charmap.asm"]
        E --> H["bank_000.asm"]
        E --> I["bank_001.asm"]
        E --> J["bank_002.asm"]
        E --> K["bank_003.asm"]
    end
```
Sources: `test/expected/game.asm:1-12`

`game.asm` explicitly defines the compilation sequence:
```assembly
INCLUDE "hardware.inc"
INCLUDE "charmap.asm"
SETCHARMAP main
INCLUDE "bank_000.asm"
INCLUDE "bank_001.asm"
INCLUDE "bank_002.asm"
INCLUDE "bank_003.asm"
```
Sources: `test/expected/game.asm:6-12`

---

## ROM Bank Baselines (`bank_000.asm` - `bank_003.asm`)
Each ROM bank is isolated into its own `.asm` file containing explicit RGBDS `SECTION` directives that match the memory layout of the Game Boy ROM header and banking model (MBC).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["FixedBankROM0"] --> B["RSTVectorsAndHeader"]
        A --> C["MainExecutionLoop"]
        D["SwappableBankROMX"] --> E["VRAMInitializationCode"]
        D --> F["DataAndPointerTables"]
    end

    subgraph "CodeEntitySpace"
        G["test/expected/bank_000.asm"] --> H["SECTIONROMBank$000,ROM0[$0]"]
        G --> I["Main::"]
        J["test/expected/bank_003.asm"] --> K["SECTIONROMBank$003,ROMX[$4000],BANK[$3]"]
        J --> L["Init::"]
        M["test/expected/bank_002.asm"] --> N["SECTIONROMBank$002,ROMX[$4000],BANK[$2]"]
        M --> O["SomePointers::"]
    end
```
Sources: `test/expected/bank_000.asm:1-497`, `test/expected/bank_002.asm:1-11`, `test/expected/bank_003.asm:1-70`

### Bank 0 (`bank_000.asm`)
Bank 0 houses fixed-address code residing in the lower 32KB of the Game Boy address space (`0x0000` - `0x3FFF`). This includes:
* **Restart Vectors (`RST_00` through `RST_38`)**: Padding and stub routines for instruction restarts [test/expected/bank_000.asm:8-88]().
* **Interrupt Handlers**: VBlank, LCDC, Timer Overflow, Serial Transfer, and Joypad transition vectors [test/expected/bank_000.asm:90-138]().
* **Cartridge Header**: Logo bytes, title string, licensee codes, and checksums [test/expected/bank_000.asm:298-335]().
* **`Main` Execution Logic**: Initialization sequence, stack pointer setup, and infinite loops [test/expected/bank_000.asm:336-348]().

### Swappable Banks (`bank_001.asm` - `bank_003.asm`)
Banks mapped to the switchable ROM area (`0x4000` - `0x7FFF`) utilize `ROMX` section declarations with explicit bank indices:
* **`bank_001.asm`**: Contains uninitialized or padding blocks filled with `nop` instructions [test/expected/bank_001.asm:1-522]().
* **`bank_002.asm`**: Declares pointer tables (`SomePointers`) and raw data structures (`SomeData`) [test/expected/bank_002.asm:6-25]().
* **`bank_003.asm`**: Implements high-level initialization routines (`Init`) responsible for copying tile data into VRAM, configuring scroll registers, and turning the LCD back on [test/expected/bank_003.asm:6-70]().

Sources: `test/expected/bank_000.asm:6-348`, `test/expected/bank_001.asm:6-15`, `test/expected/bank_002.asm:6-25`, `test/expected/bank_003.asm:6-70`

---

## Updating and Maintaining Baselines
When disassembler logic is modified—such as changes to instruction decoding formatting, label generation rules, or directive emission—existing expectations in `test/expected/` may fail validation. 

The test harness provides an explicit workflow to regenerate these baselines via the `update-expected` make target. When invoked, the test runner executes `mgbdis.py` against `test/test.gb` using the configurations specified in `test/test.sym`, overwriting the files in `test/expected/` with the newly produced output. Developers must manually inspect git diffs on these baseline files to ensure changes are intentional and correct before committing.

Sources: `test/expected/game.asm:1-12`

---

# Page: GitHub Actions Workflow

# GitHub Actions Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)

</details>



## Purpose and Scope

This page documents the Continuous Integration (CI) configuration defined in `[.github/workflows/test.yml]()`. The workflow automates the end-to-end verification of `mgbdis` by bootstrapping the required RGBDS toolchain, executing the test suite via the test harness Makefile, and confirming byte-for-byte fidelity of the disassembled and reassembled test ROM.

---

## Workflow Triggers and Environment Setup

The CI pipeline runs on GitHub Actions using the `ubuntu-latest` runner environment [.github/workflows/test.yml:12-14](). It is configured to execute automatically under three specific conditions [.github/workflows/test.yml:1-11]():
1. Pushes directed to the `master` branch.
2. Pull requests targeting the `master` branch.
3. Manual dispatches via the GitHub Actions UI (`workflow_dispatch`).

The initial job steps check out the repository code using the `actions/checkout` action [.github/workflows/test.yml:17-18]().

```mermaid
graph TD
    Trigger["GitHub Triggers"] -->|push / pull_request / workflow_dispatch| Workflow[".github/workflows/test.yml"]
    Workflow -->|ubuntu-latest| Checkout["actions/checkout@v6"]
    Checkout -->|Working Directory| Bootstrap["RGBDS Toolchain Bootstrap"]

    sub:Sources[.github/workflows/test.yml:1-19]
```
Sources: `[.github/workflows/test.yml:1-19]()`

---

## RGBDS Toolchain Bootstrap

Because `mgbdis` relies on RGBDS (`rgbasm`, `rgblink`, `rgbfix`, `rgbgfx`) to compile assembly back into valid Game Boy ROM binaries, the workflow must dynamically provision the assembler toolchain. This is handled by the "Install RGBDS" step [.github/workflows/test.yml:20-40]():

1. **Query Latest Release**: It queries the GitHub API (`https://api.github.com/repos/gbdev/rgbds/releases/latest`) using `curl` and `grep` to extract the latest semantic version tag (`tag_name`) [.github/workflows/test.yml:22]().
2. **Download Archive**: It constructs the download URL for `rgbds-linux-x86_64.tar.xz` and fetches it via `wget` into a temporary directory created with `mktemp -d` [.github/workflows/test.yml:23-31]().
3. **Extraction & Installation**: The archive is extracted using `tar -xJf`, and the bundled `install.sh` script is executed with `sudo` privileges to place binaries in system paths [.github/workflows/test.yml:32-35]().
4. **Verification**: The workflow verifies the installation by checking the tool version (`rgbasm --version`) [.github/workflows/test.yml:41-43]().

```mermaid
graph TD
    Step["Install RGBDS Step"] -->|curl API| Release["gbdev/rgbds latest tag"]
    Release -->|wget tar.xz| Extract["tar -xJf rgbds-linux-x86_64.tar.xz"]
    Extract -->|sudo ./install.sh| Binaries["System rgbasm/rgblink/rgbfix/rgbgfx"]
    Binaries -->|Verify| Version["rgbasm --version"]

    sub:Sources[.github/workflows/test.yml:20-43]
```
Sources: `[.github/workflows/test.yml:20-43]()`

---

## Test Execution

Once the RGBDS toolchain is installed and verified, the workflow invokes the test suite by executing `make -C test` [.github/workflows/test.yml:44-45](). This command enters the `test/` subdirectory and triggers the test harness rules (assembling source files, running the disassembler, and diffing outputs against expected baselines).

```mermaid
graph TD
    Exec["Run Makefile Step"] -->|make -C test| TestDir["test/Makefile"]
    TestDir -->|Assembly & Disassembly| Verify["Byte-parity check"]

    sub:Sources[.github/workflows/test.yml:44-45]
```
Sources: `[.github/workflows/test.yml:44-45]()`

---

# Page: Glossary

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