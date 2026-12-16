# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [README](README)
- [docs/source/_static/slides.pdf](docs/source/_static/slides.pdf)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)

</details>



This page describes the purpose, scope, and high-level architecture of Project IceStorm: what it is, what devices it targets, what tools it provides, and how those tools relate to each other. For the complete step-by-step design flow, see [Design Flow](#1.2). For supported device variants and package options, see [Supported Devices](#1.1).

---

## What is Project IceStorm?

Project IceStorm is a fully open-source toolchain for Lattice iCE40 FPGAs. It has two stated goals:

1. **Document** the iCE40 bitstream format by reverse-engineering configuration memory bit patterns using the proprietary iCEcube2 toolchain (see [Fuzzing and Database Generation](#4)).
2. **Provide tools** for analyzing, creating, and manipulating iCE40 bitstream files, enabling a complete Verilog-to-programmed-device flow without any proprietary software.

The project was originally developed by Claire Wolf and Mathias Lasser. IceMulti was written by Marcus Comstedt. Most of the code is licensed under the ISC license ([README:6-18]()).

The primary design focus was the iCE40 LP/HX 1K/4K/8K family, with the HX1K-TQ144 and HX8K-CT256 parts being the reference devices. iCE40 UltraPlus (UP3K/UP5K) is also supported, including DSP, SPRAM, oscillators, and RGB drivers. iCE40 LM, Ultra, and UltraLite parts are not supported ([docs/source/overview.rst:36-39]()).

Sources: [docs/source/overview.rst:26-39](), [README:1-4]()

---

## Why the iCE40?

The iCE40 was chosen because of its architectural properties:

- **Regular, minimalistic tile structure** — few distinct tile types (Logic, IO, RAM), making bitstream reverse-engineering tractable.
- **Low cost entry hardware** — the Lattice iCEstick (HX1K-TQ144) is an inexpensive USB development board, which made the platform accessible for open-source development.
- **Reference platform value** — the simplicity of the architecture makes it useful as a testbed for open-source FPGA tool development in general.

Sources: [docs/source/overview.rst:41-55]()

---

## The Central Data Format: `.asc`

All IceStorm tools communicate through a plain-text ASCII bitstream format (`.asc`). This is the canonical intermediate representation between synthesis/place-and-route and the hardware binary (`.bin`).

The `.asc` format represents each FPGA tile as a named block of `0` and `1` characters, one bit per character. Example:

```
.logic_tile 12 12
000000000000000000000000000000000000000000000000000000
000000000000000000000011010000000000000000000000000000
...
000000000000000000000000001000001000010101010000000000
000000000000000000000000000101010000101010100000000000
```

Bits are referenced as `B`*y*`[`*x*`]`, where `B0[0]` is the first bit of the first row.

The binary `.bin` format is what the FPGA actually loads. `icepack` converts `.asc` → `.bin`; `iceunpack` converts `.bin` → `.asc`. All analysis and manipulation tools operate on `.asc`, not `.bin`.

Sources: [docs/source/overview.rst:381-388](), [docs/source/overview.rst:486-510]()

---

## Tool Ecosystem

**Tool data flow — from source to hardware:**

```mermaid
graph TD
    V[".v Verilog source"]
    PCF[".pcf pin constraints"]
    YOSYS["yosys\n(synth_ice40)"]
    JSON[".json netlist"]
    NEXTPNR["nextpnr-ice40\n(place and route)"]
    ASC[".asc ASCII bitstream"]
    BIN[".bin binary bitstream"]
    FPGA["iCE40 FPGA hardware"]

    V --> YOSYS
    PCF --> NEXTPNR
    YOSYS --> JSON
    JSON --> NEXTPNR
    NEXTPNR --> ASC

    ASC --> ICEPACK["icepack"]
    ICEPACK --> BIN
    BIN --> ICEPROG["iceprog"]
    ICEPROG --> FPGA

    ASC --> ICETIME["icetime\n(timing analysis)"]
    ASC --> ICEBOX["icebox_*\n(inspection, vlog, explain)"]
    ASC --> ICEBRAM["icebram\n(BRAM content swap)"]
    BIN --> ICEMULTI["icemulti\n(multi-boot image)"]
    CHIPDB["chipdb-*.txt"] --> NEXTPNR
    CHIPDB --> ICETIME
```

Sources: [docs/source/overview.rst:370-436]()

---

**Tool summary:**

| Tool | Language | Primary role | Key input | Key output |
|------|----------|-------------|-----------|------------|
| `icepack` / `iceunpack` | C++ | Pack/unpack bitstream | `.asc` / `.bin` | `.bin` / `.asc` |
| `icetime` | C++ | Static timing analysis | `.asc`, `chipdb-*.txt` | `.rpt` timing report |
| `icebox` (library + scripts) | Python | Device DB, inspection, conversion | `.asc`, `iceboxdb.py` | Verilog, HTML, diffs |
| `iceprog` | C | Flash and SRAM programming via FTDI | `.bin` | — (programs device) |
| `icemulti` | C++ | Multi-boot image builder | multiple `.bin` files | combined `.bin` |
| `icepll` | C++ | PLL parameter calculator | desired frequencies | Verilog snippet |
| `icebram` | C++ | BRAM content replacement | `.asc` + hex files | modified `.asc` |
| `icecompr` / `iceuncompr` | C/Python | Bitstream compression | `.bin` | compressed binary |
| `icebox_chipdb` | Python | Chip database export | `iceboxdb.py` | `chipdb-*.txt` |

For detailed documentation on each tool, see [IceStorm Tools](#2).

Sources: [docs/source/overview.rst:370-436]()

---

## Core Components and Their Relationships

**Internal components — mapping system names to code entities:**

```mermaid
graph LR
    subgraph "icebox (Python)"
        ICEBOXPY["icebox.py\niceconfig class"]
        ICEBOXDB["iceboxdb.py\ntile/routing database"]
        SCRIPTS["icebox_vlog.py\nicebox_explain.py\nicebox_chipdb.py\nicebox_diff.py\nicebox_stat.py"]
    end

    subgraph "icepack (C++)"
        FPGACONFIG["FpgaConfig struct\nread_bits / write_bits\nread_ascii / write_ascii"]
    end

    subgraph "icetime (C++)"
        TIMINGANALYSIS["TimingAnalysis struct\nget_delay\nread_pcf"]
        CHIPDB_TXT["chipdb-*.txt\ntimings_*.txt"]
    end

    subgraph "iceprog (C)"
        MPSSE["mpsse_init\nmpsse_send_spi\nmpsse_set_gpio"]
        SPI["SPI flash ops\n(read, program, erase)"]
    end

    ICEBOXDB --> ICEBOXPY
    ICEBOXPY --> SCRIPTS
    ICEBOXPY --> CHIPDB_TXT
    CHIPDB_TXT --> TIMINGANALYSIS
    FPGACONFIG --> ASC2["ASCII .asc files"]
    ASC2 --> ICEBOXPY
    ASC2 --> TIMINGANALYSIS
```

Sources: [docs/source/overview.rst:395-436]()

---

## Supported Device Families

IceStorm supports the following iCE40 device families. For the full package/pin matrix, see [Supported Devices](#1.1).

| Family | Example Parts | Toolchain flag (nextpnr) | icetime flag |
|--------|--------------|--------------------------|-------------|
| LP/HX 1K | iCE40-HX1K, iCE40-LP1K | `--hx1k` / `--lp1k` | `-d hx1k` / `-d lp1k` |
| LP/HX 4K | iCE40-HX4K, iCE40-LP4K | `--hx8k --package cb132:4k` | `-d hx8k` |
| LP/HX 8K | iCE40-HX8K, iCE40-LP8K | `--hx8k` / `--lp8k` | `-d hx8k` / `-d lp8k` |
| LP 384 | iCE40-LP384 | `--lp384` | `-d lp384` |
| UltraPlus 5K | iCE40-UP5K, iCE40-UP3K | `--up5k` | `-d up5k` |

The 1K and 8K devices are the most thoroughly documented; `icebox_vlog` can produce correct functional Verilog models for all bitstreams generated by iCEcube2 on HX1K-TQ144 and HX8K-CT256 ([docs/source/overview.rst:60-64]()).

Sources: [docs/source/overview.rst:67-240]()

---

## Licensing

Most of Project IceStorm is licensed under the **ISC license**, a permissive open-source license ([README:6-18]()):

> Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies.

The `iceprog` tool depends on `libftdi`, which may impose additional licensing requirements depending on how the library is linked.

Sources: [README:6-18]()

---

## Citation

In papers and reports, Project IceStorm should be cited as:

> Claire Wolf, Mathias Lasser. *Project IceStorm.* https://prjicestorm.readthedocs.io/

BibTeX ([docs/source/overview.rst:732-737]()):

```bibtex
@MISC{IceStorm,
    author = {Claire Wolf and Mathias Lasser},
    title = {Project IceStorm},
    howpublished = "\url{https://prjicestorm.readthedocs.io/}"
}
```

Sources: [docs/source/overview.rst:726-737]()

---

# Page: Supported Devices

# Supported Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/source/_static/slides.pdf](docs/source/_static/slides.pdf)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)

</details>



This page describes the iCE40 FPGA device families supported by Project IceStorm, including their internal device identifiers, tile grid dimensions, tile type layouts, package variants, and hardware features relevant to tooling. For context on how device-specific data flows into the build pipeline, see the [Overview](#1) and [Design Flow](#1.2) pages. For how per-device configuration is managed in code, see [iceconfig Class and Device Configuration](#2.2.1).

---

## Device Families

IceStorm supports six device families, each identified by a short string used consistently in tool flags, `.asc` file directives, and Python APIs.

| Device ID | Lattice Family Name         | Tool Flag (nextpnr) | Tool Flag (icetime) |
|-----------|-----------------------------|---------------------|---------------------|
| `384`     | iCE40-LP384                 | `--lp384`           | `-d lp384`          |
| `1k`      | iCE40-LP1K / HX1K           | `--lp1k` / `--hx1k` | `-d lp1k` / `-d hx1k` |
| `lm4k`   | iCE40-LM4K                  | *(nextpnr-icelm)*   | *(not in icetime)*  |
| `u4k`     | iCE40-Ultra4K (UltraLite)   | `--u4k`             | *(not in icetime)*  |
| `5k`      | iCE40-UP5K / UP3K (UltraPlus) | `--up5k`          | `-d up5k`           |
| `8k`      | iCE40-LP4K/HX4K/LP8K/HX8K  | `--lp8k` / `--hx8k` | `-d lp8k` / `-d hx8k` |

> **Note on 4K devices:** The LP4K and HX4K are the same silicon die as the LP8K/HX8K with some resources disabled. IceStorm uses the `8k` device ID for all of them; the distinction is handled by the package designation (e.g. `cm81:4k`, `tq144:4k`, `cb132:4k`).

Sources: [icebox/icebox.py:67-219](), [docs/source/overview.rst:67-240]()

---

## Tile Grid Dimensions

Each device is modeled as a rectangular grid of tiles. The `iceconfig` class stores dimensions as `max_x` and `max_y`; the full grid runs from `(0,0)` to `(max_x, max_y)` inclusive, for a total of `(max_x+1) × (max_y+1)` positions.

| Device ID | `max_x` | `max_y` | Full Grid (W×H) | Interior Logic+RAM Columns |
|-----------|---------|---------|-----------------|---------------------------|
| `384`     | 7       | 9       | 8 × 10          | x = 1..6                  |
| `1k`      | 13      | 17      | 14 × 18         | x = 1..12                 |
| `lm4k`    | 25      | 21      | 26 × 22         | x = 1..24                 |
| `u4k`     | 25      | 21      | 26 × 22         | x = 1..24                 |
| `5k`      | 25      | 31      | 26 × 32         | x = 1..24                 |
| `8k`      | 33      | 33      | 34 × 34         | x = 1..32                 |

Sources: [icebox/icebox.py:67-219]()

**Grid layout schematic — standard devices (384, 1k, lm4k, 8k):**

```mermaid
graph TD
    subgraph "Standard device tile grid (e.g. 1k: 14x18)"
        T["IO tiles: y=0 row (bottom)"]
        B["IO tiles: y=max_y row (top)"]
        L["IO tiles: x=0 column (left)"]
        R["IO tiles: x=max_x column (right)"]
        LOGIC["Interior: LOGIC tiles\n(most columns)"]
        RAMB["Interior: RAMB tiles\n(odd y in RAM columns)"]
        RAMT["Interior: RAMT tiles\n(even y in RAM columns)"]
    end
```

For `1k`: RAM columns are at x=3 and x=10. For `8k`: RAM columns are at x=8 and x=25.

**Grid layout schematic — Ultra/UltraPlus devices (5k, u4k):**

```mermaid
graph TD
    subgraph "UltraPlus device tile grid (e.g. 5k: 26x32)"
        T2["IO tiles: y=0 row (bottom)"]
        B2["IO tiles: y=max_y row (top)"]
        L2["x=0 column: DSP0/DSP1/DSP2/DSP3 + IPCON tiles\n(NO IO on left/right sides)"]
        R2["x=max_x column: DSP0/DSP1/DSP2/DSP3 + IPCON tiles\n(NO IO on left/right sides)"]
        LOGIC2["Interior: LOGIC tiles (most columns)"]
        RAMB2["Interior: RAMB tiles (odd y in RAM columns)"]
        RAMT2["Interior: RAMT tiles (even y in RAM columns)"]
    end
```

The method `is_ultra()` in [icebox/icebox.py:281-282]() returns `True` for `5k` and `u4k`, controlling this distinction throughout the codebase. The `tile_type()` method at [icebox/icebox.py:457-471]() uses `is_ultra()` to determine whether the left/right edge columns are IO or DSP/IPCON.

Sources: [icebox/icebox.py:457-471](), [icebox/icebox.py:281-282]()

---

## Tile Type Composition Per Device

The following diagram maps each device string to its `setup_empty_*` method and the tile dictionaries it populates.

```mermaid
flowchart LR
    subgraph "Device ID → setup method → tile dicts"
        D384["384"] --> S384["setup_empty_384()"]
        D1K["1k"] --> S1K["setup_empty_1k()"]
        DLM4K["lm4k"] --> SLM4K["setup_empty_lm4k()"]
        DU4K["u4k"] --> SU4K["setup_empty_u4k()"]
        D5K["5k"] --> S5K["setup_empty_5k()"]
        D8K["8k"] --> S8K["setup_empty_8k()"]

        S384 --> IO384["io_tiles\nlogic_tiles\n(no RAM)"]
        S1K --> IO1K["io_tiles\nlogic_tiles\nramb_tiles\nramt_tiles"]
        SLM4K --> IOLM4K["io_tiles\nlogic_tiles\nramb_tiles\nramt_tiles"]
        SU4K --> IOU4K["io_tiles\nlogic_tiles\nramb_tiles\nramt_tiles\ndsp_tiles[0..3]\nipcon_tiles"]
        S5K --> IO5K["io_tiles\nlogic_tiles\nramb_tiles\nramt_tiles\ndsp_tiles[0..3]\nipcon_tiles"]
        S8K --> IO8K["io_tiles\nlogic_tiles\nramb_tiles\nramt_tiles"]
    end
```

Sources: [icebox/icebox.py:67-219]()

The `tile_db()` method at [icebox/icebox.py:421-455]() selects the correct per-tile configuration database based on device ID and tile position:

| Device       | Logic tile DB          | RAM tile DB                      | DSP/IPCON tile DB               |
|--------------|------------------------|----------------------------------|---------------------------------|
| `384`        | `logictile_384_db`     | *(none)*                         | *(none)*                        |
| `1k`         | `logictile_db`         | `rambtile_db` / `ramttile_db`    | *(none)*                        |
| `lm4k`, `8k` | `logictile_8k_db`     | `rambtile_8k_db` / `ramttile_8k_db` | *(none)*                    |
| `5k`, `u4k`  | `logictile_5k_db`     | `rambtile_8k_db` / `ramttile_8k_db` | `dsp0_5k_db` … `dsp3_5k_db`, `ipcon_5k_db` |

Sources: [icebox/icebox.py:421-455]()

---

## RAM Column Positions

Each device has exactly two RAM columns in its interior. Each column alternates RAMB (odd y) and RAMT (even y) tiles, forming vertical pairs that represent one `SB_RAM40_4K` block each.

| Device ID          | RAM column X positions |
|--------------------|------------------------|
| `1k`               | 3, 10                  |
| `lm4k`             | 6, 19                  |
| `u4k`              | 6, 19                  |
| `5k`               | 6, 19                  |
| `8k`               | 8, 25                  |
| `384`              | *(none)*               |

Sources: [icebox/icebox.py:85-219]()

---

## PLL Availability

The `pll_list()` method at [icebox/icebox.py:264-277]() returns the PLL identifiers that apply to a given device. These IDs index into the `pllinfo_db` database.

| Device ID | PLL count | PLL identifiers      |
|-----------|-----------|----------------------|
| `384`     | 0         | *(none)*             |
| `1k`      | 1         | `"1k"`               |
| `lm4k`   | 1         | `"lm4k"`             |
| `u4k`     | 1         | `"u4k"`              |
| `5k`      | 1         | `"5k"`               |
| `8k`      | 2         | `"8k_0"`, `"8k_1"`  |

Sources: [icebox/icebox.py:264-277]()

---

## DSP and Hard IP (Ultra/UltraPlus Only)

`5k` and `u4k` replace the IO tiles on the left (`x=0`) and right (`x=max_x`) columns with DSP and IPConnect tiles. These host the following hard IP primitives:

- **DSP tiles** (`dsp_tiles[0..3]`): host the `SB_MAC16` 16×16 multiplier-accumulator. Four DSP tile rows form one MAC16 cell.
- **IPCON tiles** (`ipcon_tiles`): host `SB_I2C`, `SB_SPI`, `SB_LEDDA_IP`, `SB_HFOSC`, `SB_LFOSC`, `SB_RGBA_DRV`, `SB_FILTER_50NS`.

For `5k`, DSP blocks appear at y ∈ {5,6,7,8}, {10,11,12,13}, {15,16,17,18}, {23,24,25,26} on both left and right columns. For `u4k`, DSP blocks appear at y ∈ {5,6,7,8}, {13,14,15,16}.

The `5k` also includes `SB_SPRAM256KA` (single-port RAM) and `SB_WARMBOOT`. These are represented as `extra_cells` in the chip database, not as standard tile types.

For detailed documentation of these primitives and their bitstream encoding, see [UltraPlus Tiles (DSP, SPRAM, Hard IP)](#3.6).

Sources: [icebox/icebox.py:133-196](), [icebox/icebox_chipdb.py:299-355]()

---

## Package Variants

Multiple physical packages are supported per device family. The `pinloc_db()` method at [icebox/icebox.py:237-247]() maps a `(device, package)` pair to pin location data. If no package is specified, it returns a default.

### iCE40-LP384 (`384`)

| Package | Pins | I/Os | Key Identifier |
|---------|------|------|----------------|
| QFN-32  | 32   | 21   | `qn32` *(default)* |
| ucBGA-36 | 36  | 25   | `cm36`         |
| ucBGA-49 | 49  | 37   | `cm49`         |

### iCE40-LP1K / HX1K (`1k`)

| Package    | Pins | I/Os | Key Identifier |
|------------|------|------|----------------|
| WLCSP-16   | 16   | 10   | `swg16tr`      |
| ucBGA-36   | 36   | 25   | `cm36`         |
| ucBGA-49   | 49   | 35   | `cm49`         |
| ucBGA-81   | 81   | 63   | `cm81`         |
| ucBGA-121  | 121  | 95   | `cm121`        |
| QFNS-84    | 84   | 67   | `qn84`         |
| csBGA-81   | 81   | 62   | `cb81`         |
| csBGA-121  | 121  | 92   | `cb121`        |
| csBGA-132  | 132  | 95   | `cb132`        |
| VQFP-100   | 100  | 72   | `vq100`        |
| TQFP-144   | 144  | 96   | `tq144` *(default)* |

### iCE40-LP4K / HX4K / LP8K / HX8K (`8k`)

| Package    | Pins | I/Os | Key Identifier   |
|------------|------|------|------------------|
| ucBGA-81   | 81   | 63   | `cm81` / `cm81:4k` |
| ucBGA-121  | 121  | 93   | `cm121` / `cm121:4k` |
| ucBGA-225  | 225  | 178  | `cm225` / `cm225:4k` |
| caBGA-121  | 121  | 93   | `bg121` / `bg121:4k` |
| csBGA-132  | 132  | 95   | `cb132` / `cb132:4k` |
| TQFP-144   | 144  | 107  | `tq144` / `tq144:4k` |
| caBGA-256  | 256  | 206  | `ct256` *(default)* |

### iCE40-LM4K (`lm4k`)

| Package  | Pins | I/Os | Key Identifier |
|----------|------|------|----------------|
| ucBGA-49 | 49   | —    | `cm49` *(default)* |

### iCE40-UP5K / UP3K (`5k`)

| Package  | Pins | I/Os | Key Identifier |
|----------|------|------|----------------|
| WLCSP-30 | 30   | 21   | `uwg30`        |
| QFN-48   | 48   | 39   | `sg48` *(default)* |

### iCE40-Ultra4K / UltraLite (`u4k`)

| Package  | Pins | I/Os | Key Identifier |
|----------|------|------|----------------|
| QFN-48   | 48   | —    | `sg48` *(default)* |

Sources: [icebox/icebox.py:237-247](), [docs/source/overview.rst:67-240]()

---

## Chipdb Generation Per Device

The `icebox_chipdb.py` script generates the `chipdb-*.txt` files consumed by `nextpnr-ice40` and other place-and-route tools. Each device is selected via a command-line flag:

| Flag | Device | Output file (typical) |
|------|--------|----------------------|
| *(default)* | `1k` | `chipdb-1k.txt`    |
| `-3` | `384`  | `chipdb-384.txt`    |
| `-4` | `lm4k` | `chipdb-lm4k.txt`  |
| `-u` | `u4k`  | `chipdb-u4k.txt`   |
| `-5` | `5k`   | `chipdb-5k.txt`    |
| `-8` | `8k`   | `chipdb-8k.txt`    |

For more detail on the chipdb format and generation process, see [Chip Database Generation](#2.2.4).

Sources: [icebox/icebox_chipdb.py:21-79]()

---

## Device Feature Summary

```mermaid
flowchart TD
    subgraph "Feature presence by device"
        D384b["384"] --> F384["Logic tiles only\nNo RAM\nNo PLL\nIO on all 4 sides"]
        D1Kb["1k"] --> F1K["Logic + 2 RAM columns\n1 PLL\nIO on all 4 sides"]
        DLM4Kb["lm4k"] --> FLM4K["Logic + 2 RAM columns\n1 PLL\nIO on all 4 sides"]
        DU4Kb["u4k"] --> FU4K["Logic + 2 RAM columns\n1 PLL\nIO on top/bottom only\nDSP + IPCON on left/right\nis_ultra()=True"]
        D5Kb["5k"] --> F5K["Logic + 2 RAM columns\n1 PLL\nIO on top/bottom only\nDSP + IPCON on left/right\nSPRAM\nis_ultra()=True"]
        D8Kb["8k"] --> F8K["Logic + 2 RAM columns\n2 PLLs\nIO on all 4 sides"]
    end
```

Sources: [icebox/icebox.py:264-277](), [icebox/icebox.py:281-282](), [icebox/icebox.py:67-219]()

---

# Page: Design Flow

# Design Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [config.mk](config.mk)
- [docs/source/_static/slides.pdf](docs/source/_static/slides.pdf)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [examples/hx8kboard/.gitignore](examples/hx8kboard/.gitignore)
- [examples/hx8kboard/Makefile](examples/hx8kboard/Makefile)
- [examples/icestick/.gitignore](examples/icestick/.gitignore)
- [examples/icestick/Makefile](examples/icestick/Makefile)
- [examples/icestick/rs232demo.v](examples/icestick/rs232demo.v)
- [examples/icestick/rs232demo_tb.v](examples/icestick/rs232demo_tb.v)
- [icebram/Makefile](icebram/Makefile)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepll/Makefile](icepll/Makefile)

</details>



This page describes the complete pipeline from Verilog source code to a programmed iCE40 FPGA, explaining how the IceStorm tools fit into the broader open-source toolchain. It covers the role of each tool at each stage, the file formats exchanged between them, and provides a concrete example from the repository.

For detailed documentation on individual tools, see [IceStorm Tools](#2). For information on supported device variants and their identifiers used in tool flags, see [Supported Devices](#1.1).

---

## Overview

The IceStorm flow is a fully open-source Verilog-to-bitstream pipeline for iCE40 FPGAs. It depends on two external tools (Yosys and nextpnr-ice40) for synthesis and place-and-route, and uses IceStorm tools for the remaining steps: bitstream packing, timing analysis, and device programming.

**Pipeline stages and the file formats exchanged:**

| Stage | Tool | Input | Output |
|---|---|---|---|
| Synthesis | Yosys (`synth_ice40`) | `.v` Verilog | `.json` netlist |
| Place & Route | nextpnr-ice40 | `.json`, `.pcf` | `.asc` ASCII bitstream |
| Bitstream Pack | `icepack` | `.asc` | `.bin` binary bitstream |
| Timing Analysis | `icetime` | `.asc` | `.rpt` timing report |
| Programming | `iceprog` | `.bin` | iCE40 FPGA (via FTDI USB) |

The `.asc` ASCII bitstream is the central intermediate format consumed and produced by all IceStorm tools. See [ASCII (.asc) Bitstream Format](#3.2) for its structure.

Sources: [examples/icestick/Makefile:1-53](), [examples/hx8kboard/Makefile:1-31](), [docs/source/overview.rst:244-268]()

---

## Pipeline Diagram

**Full Verilog-to-Device Pipeline**

```mermaid
flowchart TD
    V[".v Verilog source"]
    PCF[".pcf pin constraints"]
    YOSYS["Yosys\nsynth_ice40 -json"]
    JSON[".json netlist"]
    NEXTPNR["nextpnr-ice40\n--asc --pcf --json"]
    ASC[".asc ASCII bitstream"]
    ICEPACK["icepack"]
    BIN[".bin binary bitstream"]
    ICETIME["icetime\n-d DEVICE -mtr"]
    RPT[".rpt timing report"]
    ICEPROG["iceprog"]
    FPGA["iCE40 FPGA hardware"]

    V --> YOSYS
    YOSYS --> JSON
    JSON --> NEXTPNR
    PCF --> NEXTPNR
    NEXTPNR --> ASC
    ASC --> ICEPACK
    ICEPACK --> BIN
    ASC --> ICETIME
    ICETIME --> RPT
    BIN --> ICEPROG
    ICEPROG --> FPGA
```

Sources: [examples/icestick/Makefile:1-53](), [examples/hx8kboard/Makefile:1-31]()

---

## Stage 1: Synthesis (Yosys)

Yosys performs synthesis using the `synth_ice40` pass, which maps Verilog RTL to iCE40 primitives (`SB_LUT4`, `SB_DFF`, `SB_RAM40_4K`, etc.) and outputs a JSON netlist.

```
yosys -p 'synth_ice40 -top top -json design.json' design.v
```

The `-top` flag names the top-level module. The output `.json` netlist describes a technology-mapped gate-level circuit in terms of iCE40 primitives. This file is not part of the IceStorm repository; it is consumed by nextpnr-ice40.

Sources: [examples/icestick/Makefile:11-12](), [examples/hx8kboard/Makefile:8-9]()

---

## Stage 2: Place and Route (nextpnr-ice40)

nextpnr-ice40 reads the JSON netlist and a pin constraints file (`.pcf`), assigns logic cells to physical tile locations and routes wires through the fabric, then writes an ASCII bitstream (`.asc`).

```
nextpnr-ice40 --hx1k --package tq144 --json design.json --pcf design.pcf --asc design.asc
```

Key flags:

| Flag | Description |
|---|---|
| `--hx1k`, `--hx8k`, `--up5k`, etc. | Device family selection |
| `--package tq144`, `--package ct256`, etc. | Package variant |
| `--json` | Input netlist from Yosys |
| `--pcf` | Pin constraint file mapping net names to physical pins |
| `--asc` | Output ASCII bitstream |

nextpnr-ice40 builds its internal chip database from the `chipdb-*.txt` files generated by the icebox tooling (see [Chip Database Generation](#2.2.4)). The output `.asc` file is the primary input for all subsequent IceStorm stages.

Sources: [examples/icestick/Makefile:14-15](), [examples/hx8kboard/Makefile:11-12](), [docs/source/overview.rst:314-323]()

---

## Stage 3: Bitstream Packing (icepack)

`icepack` converts the human-readable `.asc` file into the binary `.bin` format that the iCE40 FPGA accepts. It reads tile CRAM data, BRAM initialization data, and extra bits from the ASCII representation and serializes them according to the iCE40 binary bitstream protocol.

```
icepack design.asc design.bin
```

The reverse operation, `iceunpack`, converts a `.bin` back to `.asc`:

```
iceunpack design.bin design.asc
```

All other IceStorm tools work on `.asc` files, not `.bin` files. `icepack`/`iceunpack` are the only tools that cross this boundary. See [icepack and iceunpack](#2.1) for full documentation.

Sources: [examples/icestick/Makefile:17-18](), [docs/source/overview.rst:380-387]()

---

## Stage 4: Timing Analysis (icetime)

`icetime` performs static timing analysis on the placed-and-routed design by reading the `.asc` file and the chip timing database. It reports the critical path delay and maximum achievable clock frequency.

```
icetime -d hx1k -mtr design.rpt design.asc
```

Key flags:

| Flag | Description |
|---|---|
| `-d DEVICE` | Device type (`hx1k`, `hx8k`, `up5k`, `lp384`, etc.) |
| `-m` | Print maximum clock frequency |
| `-t` | Perform topological timing analysis |
| `-r FILE` | Write timing report to file |

The `.rpt` file contains the identified critical path(s) with per-cell delays. `icetime` is independent of `icepack`; it operates directly on `.asc`, so timing analysis can be run without producing a `.bin`. See [icetime Timing Analyzer](#2.3) for full documentation.

Sources: [examples/icestick/Makefile:20-21](), [examples/hx8kboard/Makefile:17-18](), [docs/source/overview.rst:389-396]()

---

## Stage 5: Device Programming (iceprog)

`iceprog` writes a `.bin` bitstream to the iCE40 FPGA via the FTDI MPSSE interface present on development boards such as the iCEstick and the HX8K Breakout Board.

```
iceprog design.bin
```

`iceprog` can program either the SPI flash (which the FPGA loads from on power-up) or the FPGA SRAM directly (volatile, lost on power cycle). See [iceprog Flash Programmer](#2.4) for full documentation.

On Linux, a udev rule is required to allow non-root access to the FTDI device:

```
ATTRS{idVendor}=="0403", ATTRS{idProduct}=="6010", MODE="0660", GROUP="plugdev", TAG+="uaccess"
```

Sources: [examples/icestick/Makefile:43-47](), [docs/source/overview.rst:340-347]()

---

## Concrete Example: iCEstick LED Design

The repository includes a complete working example for the iCEstick (iCE40-HX1K, TQ144 package) in `examples/icestick/`.

**Source files:**

| File | Role |
|---|---|
| `example.v` | Top-level Verilog design |
| `icestick.pcf` | Pin constraint file |
| `Makefile` | Build automation |

**Build targets defined in `examples/icestick/Makefile`:**

| Target | Command run | Output |
|---|---|---|
| `example.json` | `yosys -p 'synth_ice40 -top top -json ...'` | JSON netlist |
| `example.asc` | `nextpnr-ice40 --hx1k --package tq144 ...` | ASCII bitstream |
| `example.bin` | `icepack example.asc example.bin` | Binary bitstream |
| `example.rpt` | `icetime -d hx1k -mtr example.rpt example.asc` | Timing report |
| `prog` | `iceprog example.bin` | Programs the device |
| `sim` | `iverilog` + `vvp` | Functional simulation |
| `postsim` | `iverilog` + `vvp` on synthesized netlist | Post-synthesis simulation |

Running `make` builds both `example.rpt` and `example.bin` (the default `all` target is `$(PROJ).rpt $(PROJ).bin`).

Sources: [examples/icestick/Makefile:1-53]()

---

## Tool Interaction and File Format Map

**File formats and the tools that read or write them**

```mermaid
flowchart LR
    subgraph "formats"
        V[".v"]
        PCF[".pcf"]
        JSON[".json"]
        ASC[".asc"]
        BIN[".bin"]
        RPT[".rpt"]
        CHIPDB["chipdb-*.txt"]
    end

    subgraph "IceStorm tools"
        ICEPACK["icepack / iceunpack"]
        ICETIME["icetime"]
        ICEPROG["iceprog"]
        ICEBOX["icebox_*\nicebox_vlog\nicebox_explain\nicebox_stat\nicebox_diff"]
        ICEBRAM["icebram"]
        ICEMULTI["icemulti"]
        ICEPLL["icepll"]
    end

    subgraph "external tools"
        YOSYS["yosys synth_ice40"]
        NEXTPNR["nextpnr-ice40"]
    end

    V --> YOSYS
    PCF --> NEXTPNR
    YOSYS --> JSON
    JSON --> NEXTPNR
    CHIPDB --> NEXTPNR
    NEXTPNR --> ASC
    ASC --> ICEPACK
    ICEPACK --> BIN
    BIN --> ICEPACK
    BIN --> ICEPROG
    ASC --> ICETIME
    ICETIME --> RPT
    ASC --> ICEBOX
    ASC --> ICEBRAM
    ICEBRAM --> ASC
    BIN --> ICEMULTI
    ICEMULTI --> BIN
    ICEPLL --> V
```

Sources: [examples/icestick/Makefile:1-53](), [examples/hx8kboard/Makefile:1-31](), [docs/source/overview.rst:370-437]()

---

## Optional Post-PnR Tools

Several IceStorm tools can be applied after place-and-route without re-running synthesis or P&R:

| Tool | Purpose | Input → Output |
|---|---|---|
| `icebram` | Replace BRAM initialization data | `.asc` → `.asc` |
| `icemulti` | Combine multiple bitstreams for multi-boot | `.bin` × N → `.bin` |
| `icebox_vlog` | Decompile bitstream back to Verilog | `.asc` → `.v` |
| `icebox_explain` | Human-readable bit descriptions | `.asc` → text |
| `icebox_stat` | Resource utilization summary | `.asc` → text |
| `icebox_diff` | Diff two bitstreams | `.asc` × 2 → text |
| `icecompr` | Compress bitstream for constrained storage | `.bin` → compressed `.bin` |

`icebram` is particularly useful in SoC designs: it allows firmware to be updated in the `.asc` without re-running synthesis and place-and-route. See [icebram BRAM Content Tool](#2.7).

`icemulti` allows up to four independent bitstreams to be stored in a single SPI flash image with a boot-select header. See [icemulti Multi-boot Image Tool](#2.5).

Sources: [docs/source/overview.rst:412-435](), [icemulti/icemulti.cc:36-37](), [examples/icestick/Makefile:29-35]()

---

## Makefile Pattern

Both example Makefiles follow the same pattern and can serve as a template for new projects. The key variables to set are:

```makefile
PROJ    = mydesign        # base name for all generated files
PIN_DEF = myboard.pcf    # pin constraint file
DEVICE  = hx1k           # device family for nextpnr and icetime
PACKAGE = tq144          # package for nextpnr
```

The implicit make rules then chain the tools automatically:

```
%.json: %.v
    yosys -p 'synth_ice40 -top top -json $@' $<

%.asc: $(PIN_DEF) %.json
    nextpnr-ice40 --$(DEVICE) --package $(PACKAGE) --asc $@ --pcf $< --json $*.json

%.bin: %.asc
    icepack $< $@

%.rpt: %.asc
    icetime -d $(DEVICE) -mtr $@ $<
```

Sources: [examples/icestick/Makefile:11-21](), [examples/hx8kboard/Makefile:8-18]()

---

# Page: IceStorm Tools

# IceStorm Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [config.mk](config.mk)
- [docs/source/_static/slides.pdf](docs/source/_static/slides.pdf)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/requirements.txt](docs/source/requirements.txt)
- [icebox/Makefile](icebox/Makefile)
- [icebram/Makefile](icebram/Makefile)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepack/Makefile](icepack/Makefile)
- [icepll/Makefile](icepll/Makefile)
- [iceprog/Makefile](iceprog/Makefile)

</details>



## Purpose and Scope

This page is a top-level reference for the IceStorm tool suite: what each tool does, the data formats it consumes and produces, and where its source code lives. For an end-to-end walkthrough of the design flow these tools enable, see [Design Flow](#1.2). For documentation of the bitstream formats the tools operate on, see [Bitstream Format](#3). For how chip databases are generated, see [Fuzzing and Database Generation](#4). For build system configuration, see [Build System](#6).

---

## Central Data Formats

The `.asc` ASCII bitstream is the hub format. All IceStorm analysis, modification, and inspection tools operate on `.asc` rather than directly on binary `.bin` files.

| Format | Extension | Role in toolchain |
|--------|-----------|------------------|
| ASCII bitstream | `.asc` | Tile-by-tile configuration data; input/output of every IceStorm analysis and modification tool |
| Binary bitstream | `.bin` | Loaded directly to iCE40 SPI flash; produced by `icepack`, consumed by `iceprog` |
| Chip database | `chipdb-*.txt` | Per-device routing and cell data; generated by `icebox_chipdb.py`, consumed by `icetime` and `nextpnr-ice40` |
| High-Level Configuration | `.hlc` | Human-readable intermediate format; produced/consumed by `icebox_asc2hlc.py` and `icebox_hlc2asc.py` |
| Timing report | `.rpt` | Output of `icetime` |

---

## Tool Inventory

| Tool | Language | Source File(s) | Purpose | Details |
|------|----------|---------------|---------|---------|
| `icepack` | C++ | `icepack/icepack.cc` | Pack `.asc` → `.bin` | [2.1](#2.1) |
| `iceunpack` | C++ | `icepack/icepack.cc` (symlink) | Unpack `.bin` → `.asc` | [2.1](#2.1) |
| `icetime` | C++ | `icetime/icetime.cc` | Static timing analysis on `.asc` | [2.3](#2.3) |
| `iceprog` | C | `iceprog/iceprog.c`, `iceprog/mpsse.c` | Program iCE40 via FTDI SPI flash | [2.4](#2.4) |
| `icemulti` | C++ | `icemulti/icemulti.cc` | Combine multiple `.bin` images into a multi-boot image | [2.5](#2.5) |
| `icepll` | C++ | `icepll/icepll.cc` | Calculate iCE40 PLL configuration parameters | [2.6](#2.6) |
| `icebram` | C++ | `icebram/icebram.cc` | Replace BRAM initialization data in `.asc` | [2.7](#2.7) |
| `icecompr` / `iceuncompr` | C / Python | `icecompr/` | Compress and decompress binary bitstreams | [2.8](#2.8) |
| `icebox` (library) | Python | `icebox/icebox.py`, `icebox/iceboxdb.py` | Core Python device configuration library | [2.2](#2.2) |
| `icebox_chipdb` | Python | `icebox/icebox_chipdb.py` | Generate `chipdb-*.txt` per-device databases | [2.2.4](#2.2.4) |
| `icebox_vlog` | Python | `icebox/icebox_vlog.py` | Convert `.asc` to equivalent Verilog netlist | [2.2.2](#2.2.2) |
| `icebox_explain` | Python | `icebox/icebox_explain.py` | Human-readable description of `.asc` config bits | [2.2.2](#2.2.2) |
| `icebox_diff` | Python | `icebox/icebox_diff.py` | Diff two `.asc` files | [2.2.2](#2.2.2) |
| `icebox_stat` | Python | `icebox/icebox_stat.py` | Resource utilization report from `.asc` | [2.2.2](#2.2.2) |
| `icebox_html` | Python | `icebox/icebox_html.py` | Generate HTML tile documentation | [2.2.2](#2.2.2) |
| `icebox_maps` | Python | `icebox/icebox_maps.py` | Generate NetPBM tile bitmaps | [2.2.2](#2.2.2) |
| `icebox_colbuf` | Python | `icebox/icebox_colbuf.py` | Column buffer bit checking and fixing | [2.2.2](#2.2.2) |
| `icebox_asc2hlc` | Python | `icebox/icebox_asc2hlc.py` | Convert `.asc` to HLC format | [2.2.3](#2.2.3) |
| `icebox_hlc2asc` | Python | `icebox/icebox_hlc2asc.py` | Convert HLC back to `.asc` | [2.2.3](#2.2.3) |

Sources: [Makefile:1-24](), [icebox/Makefile:1-107](), [icemulti/Makefile:1-28](), [iceprog/Makefile:1-31](), [icebram/Makefile:1-31](), [icepll/Makefile:1-25](), [icepack/Makefile:1-37]()

---

## Tool Data Flow

The following diagram maps each tool to its source file and shows the data formats exchanged between them. All IceStorm-internal tool names correspond directly to a directory and source file of the same name.

**Diagram: IceStorm tool ecosystem data flow (with source file annotations)**

```mermaid
flowchart TD
    verilog["'.v' Verilog source"]
    pcf["'.pcf' pin constraints"]
    json["'.json' netlist"]
    asc["'.asc' ASCII bitstream (hub format)"]
    bin["'.bin' binary bitstream"]
    multiboot["'.bin' multi-boot image"]
    chipdb["chipdb-*.txt"]
    rpt["timing report"]
    fpga["iCE40 FPGA hardware"]
    hexfile["'.hex' BRAM init data"]
    pllvlog["SB_PLL40 Verilog snippet"]
    vlogout["Verilog netlist"]
    humanout["human-readable config description"]

    yosys["Yosys (external synthesis)"]
    nextpnr["nextpnr-ice40 (external PnR)"]

    icepack["icepack -- icepack/icepack.cc"]
    iceunpack["iceunpack -- icepack/icepack.cc (symlink)"]
    icetime["icetime -- icetime/icetime.cc"]
    iceprog["iceprog -- iceprog/iceprog.c + mpsse.c"]
    icemulti["icemulti -- icemulti/icemulti.cc"]
    icebram["icebram -- icebram/icebram.cc"]
    icepll["icepll -- icepll/icepll.cc"]
    icebox_chipdb["icebox_chipdb.py -- icebox/icebox_chipdb.py"]
    icebox_vlog["icebox_vlog.py -- icebox/icebox_vlog.py"]
    icebox_explain["icebox_explain.py -- icebox/icebox_explain.py"]

    verilog --> yosys --> json --> nextpnr --> asc
    pcf --> nextpnr
    chipdb --> nextpnr
    icebox_chipdb --> chipdb

    asc --> icepack --> bin
    bin --> iceunpack --> asc

    bin --> iceprog --> fpga
    bin --> icemulti --> multiboot --> iceprog

    asc --> icetime --> rpt
    chipdb --> icetime

    asc --> icebram
    hexfile --> icebram --> asc

    asc --> icebox_vlog --> vlogout
    asc --> icebox_explain --> humanout

    icepll --> pllvlog
```

Sources: [Makefile:1-24](), [docs/source/overview.rst:380-438](), [icemulti/icemulti.cc:85-158](), [iceprog/Makefile:1-31](), [icepack/Makefile:8-14]()

---

## icebox Python Library Ecosystem

The `icebox` Python library (`icebox/icebox.py`) and its data store (`icebox/iceboxdb.py`) form the backbone for all `icebox_*` scripts. The `iceconfig` class in `icebox.py` provides device configuration, tile lookups, and net-following logic used by every downstream script. The `icebox_chipdb.py` script additionally produces the `chipdb-*.txt` files consumed by C++ tools.

**Diagram: icebox.py dependency graph (source file → script → output)**

```mermaid
flowchart TD
    iceboxdb["iceboxdb.py (raw tile and routing database)"]
    icebox["icebox.py (iceconfig class)"]

    iceboxdb --> icebox

    icebox --> icebox_vlog["icebox_vlog.py"]
    icebox --> icebox_explain["icebox_explain.py"]
    icebox --> icebox_diff["icebox_diff.py"]
    icebox --> icebox_stat["icebox_stat.py"]
    icebox --> icebox_html["icebox_html.py"]
    icebox --> icebox_maps["icebox_maps.py"]
    icebox --> icebox_colbuf["icebox_colbuf.py"]
    icebox --> icebox_asc2hlc["icebox_asc2hlc.py"]
    icebox --> icebox_hlc2asc["icebox_hlc2asc.py"]
    icebox --> icebox_chipdb["icebox_chipdb.py"]

    icebox_chipdb --> chipdb1k["chipdb-1k.txt"]
    icebox_chipdb --> chipdb8k["chipdb-8k.txt"]
    icebox_chipdb --> chipdb5k["chipdb-5k.txt"]
    icebox_chipdb --> chipdb384["chipdb-384.txt"]
    icebox_chipdb --> chiplm4k["chipdb-lm4k.txt"]
    icebox_chipdb --> chipu4k["chipdb-u4k.txt"]
```

Sources: [icebox/Makefile:9-41](), [icebox/Makefile:53-85]()

---

## Tool Descriptions

### icepack and iceunpack

`icepack` and `iceunpack` are implemented as a single binary (`icepack/icepack.cc`), with `iceunpack` installed as a symlink [icepack/Makefile:13-14](). The central data structure is `FpgaConfig`, which holds tile CRAM data and supports `read_ascii`, `write_ascii`, `read_bits`, and `write_bits` operations. Every other IceStorm tool depends on `.asc` files produced by `iceunpack`.

See [icepack and iceunpack](#2.1) for full documentation.

### icebox Python Library and Tools

`icebox.py` provides the `iceconfig` class and `iceboxdb.py` provides the raw database. Together they underpin all `icebox_*` utilities. The `icebox/Makefile` install target rewrites `import icebox` and `import iceboxdb` statements with prefixed names to support namespace-safe installation [icebox/Makefile:65-85]().

See [icebox Python Library](#2.2) for documentation of the library, and its child pages for each utility script.

### icetime

`icetime` reads a `.asc` file together with a `chipdb-*.txt` database and performs topological static timing analysis. It outputs a human-readable timing report and can compute maximum achievable clock frequency.

See [icetime Timing Analyzer](#2.3) for full documentation.

### iceprog

`iceprog` uses `libftdi` to communicate with the FTDI MPSSE interface present on the iCEstick and HX8K breakout board. It supports SPI flash programming, SRAM programming, erase, and verify operations. Linking against `libftdi` is detected at build time [iceprog/Makefile:7-9]().

See [iceprog Flash Programmer](#2.4) for full documentation.

### icemulti

`icemulti` combines up to four iCE40 `.bin` bitstream images into a single multi-boot image. It writes five 32-byte headers (using `write_header` in [icemulti/icemulti.cc:125-158]()) followed by the concatenated image payloads. One header acts as the power-on-reset selector; the others index each image via a boot address.

See [icemulti Multi-boot Image Tool](#2.5) for full documentation.

### icepll

`icepll` computes divider and feedback parameters for the iCE40 `SB_PLL40` primitives given a desired input and output frequency. It prints a ready-to-use Verilog instantiation of the PLL to stdout.

See [icepll PLL Calculator](#2.6) for full documentation.

### icebram

`icebram` replaces BRAM initialization data embedded in `.asc` files without requiring re-synthesis or re-routing. This enables workflows such as updating firmware in a SoC design after place-and-route is already complete.

See [icebram BRAM Content Tool](#2.7) for full documentation.

### icecompr and iceuncompr

`icecompr` compresses iCE40 binary bitstreams using a delta/run-length encoding scheme, producing a self-describing compressed format with a magic header. `iceuncompr` reverses the process. A standalone C decompressor is provided for microcontroller integration.

See [icecompr Bitstream Compression](#2.8) for full documentation.

---

## Build System

All tools are built from the top-level `Makefile` by delegating to per-tool subdirectory Makefiles [Makefile:1-24](). The `iceprog` subdirectory is included only when `ICEPROG=1` (the default). The `icebox` subdirectory produces `chipdb-*.txt` files as part of its build step. Installation prefix and tool name prefix are controlled by `PREFIX` and `PROGRAM_PREFIX` in `config.mk`.

See [Build System](#6) for details on build variables and installation targets.

---

# Page: icepack and iceunpack

# icepack and iceunpack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/Makefile](icebox/Makefile)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icepack/Makefile](icepack/Makefile)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)
- [iceprog/Makefile](iceprog/Makefile)

</details>



`icepack` and `iceunpack` are the tools that bridge the gap between the human-readable ASCII `.asc` bitstream format used throughout IceStorm and the binary `.bin` format consumed by hardware programmers. `icepack` converts `.asc` → `.bin`; `iceunpack` converts `.bin` → `.asc`. Both are compiled from a single source file, with `iceunpack` being a symlink to the `icepack` binary.

This page documents the internal mechanics of both tools. For the format specifications themselves, see the [Binary Bitstream Format](#3.1) and [ASCII (.asc) Bitstream Format](#3.2) pages. For programming the resulting `.bin` to hardware, see [iceprog](#2.4).

---

## Architecture Overview

Both tools are implemented entirely in [icepack/icepack.cc](). The central type is `FpgaConfig`, which holds a fully decoded representation of an iCE40 configuration. All format conversions go through this struct.

**Data Flow Diagram**

```mermaid
flowchart LR
    BIN["\"input.bin\"\n(binary bitstream)"]
    ASC["\"input.asc\"\n(ASCII bitstream)"]
    FC["FpgaConfig\nstruct"]
    ASCOUT["\"output.asc\""]
    BINOUT["\"output.bin\""]
    PBM["\"output.pbm\"\n(NetPBM visualization)"]

    BIN -->|"read_bits()"| FC
    ASC -->|"read_ascii()"| FC
    FC -->|"write_ascii()"| ASCOUT
    FC -->|"write_bits()"| BINOUT
    FC -->|"write_cram_pbm()\nwrite_bram_pbm()"| PBM
```

Sources: [icepack/icepack.cc:101-145]()

---

## The `FpgaConfig` Struct

`FpgaConfig` is the sole in-memory representation of an iCE40 configuration. It is declared at [icepack/icepack.cc:101-145]().

| Field | Type | Description |
|---|---|---|
| `device` | `string` | Device identifier: `"384"`, `"1k"`, `"5k"`, `"u4k"`, `"lm4k"`, `"8k"` |
| `freqrange` | `string` | SPI clock frequency range: `"low"`, `"medium"`, `"high"` |
| `warmboot` | `string` | Warm boot enable: `"enabled"` or `"disabled"` |
| `nosleep` | `string` | No-sleep mode: `"enabled"` or `"disabled"` |
| `cram_width` | `int` | Width of each CRAM bank in bits |
| `cram_height` | `int` | Height of each CRAM bank in bits |
| `cram` | `vector<vector<vector<bool>>>` | CRAM data, indexed as `cram[bank][x][y]`, 4 banks |
| `bram_width` | `int` | Width of each BRAM bank in bits |
| `bram_height` | `int` | Height of each BRAM bank in bits |
| `bram` | `vector<vector<vector<bool>>>` | BRAM initialization data, indexed as `bram[bank][x][y]`, 4 banks |
| `skip_bram_initialization` | `bool` | If true, BRAM data blocks are omitted from `write_bits()` output |
| `initblop` | `vector<uint8_t>` | Raw bytes before the bitstream preamble (used to carry `.comment` data) |

### CRAM Bank Layout

The CRAM is divided into four banks arranged as a 2×2 grid over the chip. The bank number is derived from a tile's position: bit 0 indicates top half, bit 1 indicates right half.

```mermaid
quadrantChart
    title "CRAM Bank Assignment by Tile Position"
    x-axis "Left Half" --> "Right Half"
    y-axis "Bottom Half" --> "Top Half"
    quadrant-1 "Bank 3 (top_half=1, right_half=1)"
    quadrant-2 "Bank 1 (top_half=1, right_half=0)"
    quadrant-3 "Bank 0 (top_half=0, right_half=0)"
    quadrant-4 "Bank 2 (top_half=0, right_half=1)"
```

Sources: [icepack/icepack.cc:1206-1260]()

---

## Index Converters

Two helper structs translate between tile-local bit coordinates and the flat CRAM/BRAM arrays.

### `CramIndexConverter`

Declared at [icepack/icepack.cc:147-168]().

Given a tile's `(tile_x, tile_y)` grid position and a bit's `(bit_x, bit_y)` within that tile, `get_cram_index()` returns the `(cram_bank, cram_x, cram_y)` triple that addresses the corresponding bit in `FpgaConfig::cram`.

Internally, the converter resolves `tile_type`, `tile_width`, the `left_right_io` flag, and `bank_xoff` (the accumulated column-width offset within the bank).

### `BramIndexConverter`

Declared at [icepack/icepack.cc:170-180]().

Given a RAMB tile position, `get_bram_index()` returns the `(bram_bank, bram_x, bram_y)` triple that addresses the corresponding initialization bit in `FpgaConfig::bram`.

```mermaid
flowchart TD
    TileXY["\"(tile_x, tile_y)\"\ntile grid coordinates"]
    BitXY["\"(bit_x, bit_y)\"\nwithin-tile bit position"]
    CIC["CramIndexConverter\nconstructor"]
    BIC["BramIndexConverter\nconstructor"]
    CRAMIDX["\"get_cram_index()\"\n→ (cram_bank, cram_x, cram_y)"]
    BRAMIDX["\"get_bram_index()\"\n→ (bram_bank, bram_x, bram_y)"]
    CRAMARRAY["\"FpgaConfig::cram\n[bank][x][y]\""]
    BRAMARRAY["\"FpgaConfig::bram\n[bank][x][y]\""]

    TileXY --> CIC
    TileXY --> BIC
    BitXY --> CRAMIDX
    BitXY --> BRAMIDX
    CIC --> CRAMIDX
    BIC --> BRAMIDX
    CRAMIDX --> CRAMARRAY
    BRAMIDX --> BRAMARRAY
```

Sources: [icepack/icepack.cc:147-180](), [icepack/icepack.cc:1206-1310]()

---

## Device and Tile Metadata

### Device Dimensions

`FpgaConfig` provides three pure query methods that return chip-level layout information.

| Method | Returns |
|---|---|
| `chip_width()` | Number of tile columns (interior, not counting IO ring) |
| `chip_height()` | Number of tile rows (interior) |
| `chip_cols()` | Per-column CRAM widths as a `vector<int>` |

Device-to-CRAM-dimension mapping, used by `read_bits()` to detect the device after parsing:

| Device | `cram_width` | `cram_height` | `bram_width` | `bram_height` |
|---|---|---|---|---|
| `384` | 182 | 80 | 0 | 0 |
| `1k` | 332 | 144 | 64 | 256 |
| `8k` | 872 | 272 | 128 | 256 |
| `5k` | 692 | 336 | 160 | 256 |
| `u4k` | 692 | 176 | 80 | 256 |
| `lm4k` | 656 | 176 | 80 | 256 |

Sources: [icepack/icepack.cc:414-429](), [icepack/icepack.cc:671-706](), [icepack/icepack.cc:1066-1098]()

### Tile Types and Widths

`tile_type(x, y)` returns a string identifying the tile at grid position `(x, y)`. `tile_width(type)` returns the bit-width of that tile's CRAM row.

| Tile Type | CRAM row width (bits) | Condition |
|---|---|---|
| `"corner"` | 0 | Four corners of the grid |
| `"io"` | 18 | Top/bottom rows and left/right columns |
| `"logic"` | 54 | Interior, non-RAM columns |
| `"ramb"` | 42 | RAM column, odd y |
| `"ramt"` | 42 | RAM column, even y |
| `"dsp0"`…`"dsp3"` | 54 | 5k/u4k specific y positions on left/right edge |
| `"ipcon"` | 54 | 5k/u4k remaining left/right edge tiles |

Sources: [icepack/icepack.cc:1100-1161]()

---

## Binary Bitstream: `read_bits()` and `write_bits()`

### `read_bits()`

[icepack/icepack.cc:211-430]()

Parses the binary `.bin` format from an input stream into `FpgaConfig`. The parser:

1. Reads bytes into `initblop` until the preamble `0x7EAA997E` is found.
2. Enters a command loop. Each command byte's upper nibble is the opcode; the lower nibble is the payload byte count.
3. Terminates on the Wakeup command (`0x00` / sub-command `0x06`).
4. Detects the device by matching `cram_width × cram_height`.

**Command opcode table:**

| Upper Nibble | Opcode Name | Lower Nibble (payload bytes) | Action |
|---|---|---|---|
| `0x0_` | Sub-command | 1 | Dispatch on payload: `0x01` = Write CRAM, `0x03` = Write BRAM, `0x05` = Reset CRC, `0x06` = Wakeup |
| `0x1_` | Set Bank | 1 | Sets `current_bank` |
| `0x2_` | CRC Check | 2 | Verifies `crc_value == 0` (CRC-16-CCITT) |
| `0x5_` | Set Freq Range | 1 | `0`=low, `1`=medium, `2`=high |
| `0x6_` | Set Bank Width | 2 | `current_width = payload + 1` |
| `0x7_` | Set Bank Height | 2 | `current_height = payload` |
| `0x8_` | Set Bank Offset | 2 | `current_offset = payload` |
| `0x9_` | Warmboot/Nosleep | 2 | Bit 5 = warmboot enable, Bit 0 = nosleep enable |

CRC is computed over every byte after the CRC-reset command (`0x01 0x05`), using CRC-16-CCITT (init `0xFFFF`, polynomial `0x1021`). The helpers `read_byte()` and `write_byte()` update the running CRC on every byte access.

### `write_bits()`

[icepack/icepack.cc:432-613]()

Serializes a `FpgaConfig` back to binary. The write sequence is:

1. Write `initblop` raw.
2. Write preamble `0x7E 0xAA 0x99 0x7E`.
3. Write frequency range command (`0x51`).
4. Write CRC reset (`0x01 0x05`), then reset `crc_value` to `0xFFFF`.
5. Write warmboot/nosleep command (`0x92`).
6. Write CRAM bank-width, bank-height (except 5k, which emits per-bank heights), bank-offset.
7. For each of the 4 CRAM banks: set bank (`0x11`), write data (`0x01 0x01`), emit bits MSB-first packed 8 per byte, terminate with `0x00 0x00`.
8. If BRAM data is present and `skip_bram_initialization` is false: write each bank's data in 128-row chunks with the appropriate bank-width and offset commands.
9. Write CRC check command (`0x22`) with computed CRC bytes.
10. Write Wakeup (`0x01 0x06`) and a padding byte `0x00`.

Sources: [icepack/icepack.cc:182-613]()

---

## ASCII Bitstream: `read_ascii()` and `write_ascii()`

### `read_ascii()`

[icepack/icepack.cc:615-856]()

Parses an `.asc` file from an input stream. It is a line-oriented parser that dispatches on the directive keyword at the start of each line.

**Directive handling table:**

| Directive | Action |
|---|---|
| `.comment` | Reads comment lines into `initblop` (as pre-preamble bytes) |
| `.device <name>` | Sets device, allocates `cram` and `bram` arrays |
| `.warmboot <setting>` | Sets `warmboot` field |
| `.io_tile x y` | Reads 16 rows of binary digits into CRAM via `CramIndexConverter` |
| `.logic_tile x y` | Same as `.io_tile` |
| `.ramb_tile x y` | Same as `.io_tile` |
| `.ramt_tile x y` | Same as `.io_tile` |
| `.dsp*_tile x y` | Same as `.io_tile` |
| `.ipcon_tile x y` | Same as `.io_tile` |
| `.ram_data x y` | Reads 16 rows of 64-character hex into BRAM via `BramIndexConverter` |
| `.extra_bit bank x y` | Sets a single CRAM bit directly by bank/x/y |
| `.sym ...` | Silently ignored |

The `nosleep` setting has no `.nosleep` directive; it is injected from the command-line flag passed as the `nosleep` parameter to `read_ascii()`.

### `write_ascii()`

[icepack/icepack.cc:858-961]()

Writes the full `.asc` file. For each tile in the grid (iterating `y` from `0` to `chip_height()+1`, `x` from `0` to `chip_width()+1`):

1. Skips `"corner"` and `"unsupported"` tile types.
2. Emits the tile header (e.g., `.logic_tile 5 3`).
3. Emits 16 rows of bit characters (`'0'` or `'1'`), each row being `tile_width` characters wide, using `CramIndexConverter::get_cram_index()` to look up each bit.
4. For `"ramb"` tiles with non-empty `bram`, also emits a `.ram_data x y` section with 16 rows of 64 hex nibbles.

After all tiles, any CRAM bits not associated with any tile are emitted as `.extra_bit bank x y` lines.

```mermaid
flowchart TD
    START["write_ascii() start"]
    COMMENT["emit .comment\n(from initblop)"]
    DEVICE["emit .device <name>"]
    WARMBOOT["emit .warmboot (if not enabled)"]
    TILES["for each tile (x,y)\nin chip grid"]
    SKIP["skip 'corner'\n'unsupported'"]
    HEADER["emit .<type>_tile x y"]
    CRAMROWS["16 rows of bit chars\nvia CramIndexConverter\n::get_cram_index()"]
    RAMB{"tile_type == 'ramb'\n&& bram non-empty?"}
    RAMDATA["emit .ram_data x y\n16 rows hex\nvia BramIndexConverter\n::get_bram_index()"]
    EXTRABITS["emit .extra_bit lines\nfor unaccounted CRAM bits"]

    START --> COMMENT --> DEVICE --> WARMBOOT --> TILES
    TILES --> SKIP
    TILES --> HEADER --> CRAMROWS --> RAMB
    RAMB -->|"yes"| RAMDATA --> TILES
    RAMB -->|"no"| TILES
    TILES --> EXTRABITS
```

Sources: [icepack/icepack.cc:858-961]()

---

## NetPBM Visualization: `write_cram_pbm()` and `write_bram_pbm()`

These two methods write visual representations of the CRAM and BRAM contents in NetPBM format. They are useful for debugging bitstream contents.

### `write_cram_pbm()`

[icepack/icepack.cc:963-1040]()

Writes a P3 (color PPM) file of dimensions `(2 × cram_width) × (2 × cram_height)`. The image shows all four CRAM banks tiled into a 2×2 arrangement. Each pixel is colored by tile type:

| Tile type | Color (RGB) |
|---|---|
| `"io"` | Green (`0x00aa00`) |
| `"logic"` (even x+y) | Blue (`0x0000ff`) |
| `"logic"` (odd x+y) | Dark blue (`0x0000aa`) |
| `"ramt"` | Red (`0xff0000`) |
| `"ramb"` | Dark red (`0xaa0000`) |
| `"unsupported"` | Dark grey (`0x333333`) |
| Set bit | White (`255 255 255`) |

An optional `bank_num` argument (default `-1`) restricts output to a single bank; other banks render as white.

### `write_bram_pbm()`

[icepack/icepack.cc:1042-1064]()

Writes a P1 (binary bitmap PBM) file of dimensions `(2 × bram_width) × (2 × bram_height)`, tiling all four BRAM banks. Set bits output `1`, clear bits output `0`.

Sources: [icepack/icepack.cc:963-1064]()

---

## CRAM Utility Methods

Three methods manipulate the CRAM array directly, used during testing and debug:

| Method | Signature | Effect |
|---|---|---|
| `cram_clear()` | `void cram_clear()` | Sets every CRAM bit to `false` |
| `cram_fill_tiles()` | `void cram_fill_tiles()` | Sets every bit belonging to a tile to `true` |
| `cram_checkerboard(m)` | `void cram_checkerboard(int m=0)` | Sets all bits in tiles where `(x+y) % 2 != m` to `true` |

Sources: [icepack/icepack.cc:1163-1204]()

---

## Command-Line Interface

`iceunpack` is a symlink to `icepack` created at build time. Both are built from `icepack/icepack.cc`.

```
icepack  [options] <input.asc>  <output.bin>
iceunpack [options] <input.bin> <output.asc>
```

| Flag | Description |
|---|---|
| `-u` | Unpack mode: binary `.bin` → ASCII `.asc` (used when invoked as `icepack -u` on Windows where symlinks are unavailable) |
| `-v` | Verbose output (sets `log_level = 1`) |
| `-d` | Debug output (sets `log_level = 2`) |
| `-s` | Enable nosleep mode in the output binary |
| `-b` | Write a BRAM PBM visualization to stdout instead of a `.asc`/`.bin` |
| `-B <bank>` | Same as `-b` but restricted to one BRAM bank |
| `-c` | Write a CRAM PBM visualization to stdout |
| `-C <bank>` | Same as `-c` but restricted to one CRAM bank |
| `-n` | Skip writing BRAM initialization data in the binary output |

**Build note:** On non-Windows platforms, `iceunpack` is created as a symlink: `ln -sf icepack iceunpack`. On Windows, only `icepack -u` is available.

Sources: [icepack/Makefile:8-14]()

---

## Struct and Function Reference

```mermaid
classDiagram
    class FpgaConfig {
        +string device
        +string freqrange
        +string nosleep
        +string warmboot
        +int cram_width
        +int cram_height
        +vector bram
        +vector cram
        +bool skip_bram_initialization
        +vector initblop
        +read_bits(istream)
        +write_bits(ostream)
        +read_ascii(istream, bool nosleep)
        +write_ascii(ostream)
        +write_cram_pbm(ostream, int bank_num)
        +write_bram_pbm(ostream, int bank_num)
        +chip_width() int
        +chip_height() int
        +chip_cols() vector_int
        +tile_type(x, y) string
        +tile_width(type) int
        +cram_clear()
        +cram_fill_tiles()
        +cram_checkerboard(m)
    }

    class CramIndexConverter {
        +FpgaConfig fpga
        +int tile_x
        +int tile_y
        +string tile_type
        +int tile_width
        +int bank_num
        +int bank_tx
        +int bank_ty
        +int bank_xoff
        +int bank_yoff
        +get_cram_index(bit_x, bit_y, bank, x, y)
    }

    class BramIndexConverter {
        +FpgaConfig fpga
        +int tile_x
        +int tile_y
        +int bank_num
        +int bank_off
        +get_bram_index(bit_x, bit_y, bank, x, y)
    }

    FpgaConfig --> CramIndexConverter : "used by read_ascii\nwrite_ascii\nwrite_cram_pbm"
    FpgaConfig --> BramIndexConverter : "used by read_ascii\nwrite_ascii"
```

Sources: [icepack/icepack.cc:101-180]()

---

# Page: icebox Python Library

# icebox Python Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)

</details>



## Purpose and Scope

`icebox` is the central Python library that underlies all `icebox_*` analysis and conversion scripts in the IceStorm toolchain. It resides in `icebox/icebox.py` and provides a programmatic model of an iCE40 device configuration: the tile grid, per-tile CRAM bit arrays, routing databases, and net-following algorithms.

This page covers the overall architecture of the library, the relationship between `icebox.py` and its companion data file `iceboxdb.py`, the `iceconfig` class and its API, and the full set of tool scripts that depend on it.

For detailed documentation of individual tool scripts built on this library, see:
- [iceconfig Class and Device Configuration](#2.2.1)
- [Analysis and Inspection Utilities](#2.2.2)
- [HLC Format and ASC Conversion](#2.2.3)
- [Chip Database Generation](#2.2.4)

---

## Two-File Architecture

The library is split across two files with distinct roles:

| File | Role |
|------|------|
| `icebox/iceboxdb.py` | Static data store: raw tab-delimited text strings encoding all tile configuration bit mappings, produced by the fuzzing pipeline |
| `icebox/icebox.py` | Runtime library: parses `iceboxdb.py` strings at import time, implements `iceconfig`, and all routing/analysis logic |

`iceboxdb.py` is a **generated file**. It is produced by running `icefuzz/export.py`, which reads the processed `database_*.txt` files from the fuzzing pipeline and embeds them as Python triple-quoted string literals. For how this data is originally produced, see [Fuzzing and Database Generation](#4).

**Diagram: Architecture from Data Store to Tool Scripts**

```mermaid
flowchart TD
    A["icefuzz/export.py"] -->|"writes"| B["icebox/iceboxdb.py\n(database_*_txt literals)"]
    B -->|"import iceboxdb\nparsed at module load"| C["icebox/icebox.py\nmodule-level dicts:\nlogictile_db, pinloc_db,\ngbufin_db, pllinfo_db, ..."]
    C --> D["iceconfig class\ntile_db(x,y)\nfollow_net(netspec)\ngroup_segments()"]
    D --> E["icebox_chipdb.py"]
    D --> F["icebox_vlog.py"]
    D --> G["icebox_explain.py"]
    D --> H["icebox_asc2hlc.py\nicebox_hlc2asc.py"]
    D --> I["icebox_diff.py\nicebox_stat.py\nicebox_maps.py\nicebox_colbuf.py\nicebox_html.py"]
```

Sources: [icebox/icebox.py:1-44](), [icebox/iceboxdb.py:1-10](), [icefuzz/export.py:1-19]()

---

## iceboxdb.py: The Data Store

`iceboxdb.py` contains one multi-line string variable per tile type. Each string encodes a table of tab-separated records with the format:

```
<bit_expression>\t<entry_type>\t<field1>[\t<field2>]
```

A `<bit_expression>` is a comma-separated list of bit addresses in `B<col>[<row>]` notation; a `!` prefix means the bit must be 0. For example, from `database_io_txt` at [icebox/iceboxdb.py:1-4]():

```
B1[9]	ColBufCtrl	glb_netwk_0
B0[9]	ColBufCtrl	glb_netwk_1
B3[17]	IOB_0	PINTYPE_0
```

The complete set of string variables embedded by `icefuzz/export.py` is:

| Variable in `iceboxdb.py` | Tile type |
|---------------------------|-----------|
| `database_io_txt` | IO tiles (all devices) |
| `database_logic_txt` | Logic tiles (1k/384 baseline) |
| `database_ramb_txt` | RAM bottom tiles (1k) |
| `database_ramt_txt` | RAM top tiles (1k) |
| `database_ramb_8k_txt` | RAM bottom tiles (8k/lm4k/5k/u4k) |
| `database_ramt_8k_txt` | RAM top tiles (8k/lm4k/5k/u4k) |
| `database_dsp0_5k_txt` … `database_dsp3_5k_txt` | DSP row tiles (5k/u4k) |
| `database_ipcon_5k_txt` | IP Connect tiles (5k/u4k) |

Entry types appearing in these strings include: `routing`, `buffer`, `ColBufCtrl`, `IOB_0`/`IOB_1`, `IoCtrl`, `NegClk`, `RamConfig`, `RamCascade`, `PLL`, `Icegate`, `IpConfig`.

Sources: [icebox/iceboxdb.py:1-50](), [icefuzz/export.py:6-18](), [icefuzz/database.py:34-99]()

---

## Module-Level Databases in icebox.py

When `icebox.py` is imported, it parses all `iceboxdb` strings into Python data structures at module scope. These are accessible both as return values from `iceconfig` instance methods and directly as `icebox.<name>` from any importing script.

### Tile Configuration Database Lists

Each variable is a list of tuples in the form `(bits_tuple, type, ...)`, directly usable for matching tile CRAM bits to functions:

| Variable | Used for |
|----------|----------|
| `logictile_db` | 1k logic tiles |
| `logictile_8k_db` | 8k and lm4k logic tiles |
| `logictile_5k_db` | 5k and u4k logic tiles |
| `logictile_384_db` | 384 logic tiles |
| `iotile_l_db` / `iotile_r_db` | Left and right IO (1k/8k/lm4k/384) |
| `iotile_t_db` / `iotile_b_db` | Top and bottom IO (standard devices) |
| `iotile_t_5k_db` / `iotile_b_5k_db` | Top and bottom IO (5k/u4k) |
| `rambtile_db` / `ramttile_db` | RAMB and RAMT tiles (1k) |
| `rambtile_8k_db` / `ramttile_8k_db` | RAMB and RAMT tiles (8k family) |
| `dsp0_5k_db` … `dsp3_5k_db` | DSP row 0–3 tiles (5k/u4k) |
| `ipcon_5k_db` | IP Connect tiles (5k/u4k) |

### Device-Keyed Database Dictionaries

These are accessed via `iceconfig` wrapper methods or directly as `icebox.<name>`:

| Variable | Key | Value |
|----------|-----|-------|
| `pinloc_db` | `"<device>-<package>"` | List of `(pin_name, tile_x, tile_y, pio_num)` |
| `gbufin_db` | device string | List of `(tile_x, tile_y, global_net_idx)` |
| `iolatch_db` | device string | List of `(tile_x, tile_y)` |
| `padin_pio_db` | device string | Ordered list mapping pad-in index to PIO location |
| `extra_bits_db` | device string | Dict: `(bank, addr_x, addr_y)` → function tuple |
| `ieren_db` | device string | IE/REN mapping for each IO block |
| `warmbootinfo_db` | device string | Warmboot cell configuration fields |
| `pllinfo_db` | PLL id (e.g. `"1k"`, `"8k_0"`) | PLL config bits and `LOC` coordinate |
| `noplls_db` | package string | Set of PLL ids absent from that package |
| `dsp_config_db` | `"default"` or `"<device>_<x>_<y>"` | DSP configuration bit locations |
| `extra_cells_db` | device string | Hard IP cell data (I2C, SPI, LEDDA, etc.) |
| `spram_db` | device string | SPRAM cell locations for 5k/u4k |

Sources: [icebox/icebox.py:237-278](), [icebox/icebox_chipdb.py:211-362]()

---

## The iceconfig Class

`iceconfig` ([icebox/icebox.py:47]()) is the primary API class. It represents a complete device configuration state and exposes all database lookups, tile queries, and routing operations.

### Instantiation and Device Setup

A blank device configuration is initialized by calling one of the `setup_empty_*` methods. Each method calls `clear()` first, then populates the tile dictionaries with all-zero CRAM arrays for the given device's grid:

| Method | `device` | `max_x` × `max_y` | RAM columns (x) |
|--------|----------|--------------------|-----------------|
| `setup_empty_384()` | `"384"` | 7 × 9 | — |
| `setup_empty_1k()` | `"1k"` | 13 × 17 | 3, 10 |
| `setup_empty_lm4k()` | `"lm4k"` | 25 × 21 | 6, 19 |
| `setup_empty_u4k()` | `"u4k"` | 25 × 21 | 6, 19 |
| `setup_empty_5k()` | `"5k"` | 25 × 31 | 6, 19 |
| `setup_empty_8k()` | `"8k"` | 33 × 33 | 8, 25 |

Sources: [icebox/icebox.py:67-219]()

### Instance State

After setup, the following attributes hold the device configuration:

| Attribute | Type | CRAM width (bits) | Description |
|-----------|------|-------------------|-------------|
| `device` | `str` | — | Device identifier |
| `max_x`, `max_y` | `int` | — | Grid extent |
| `logic_tiles` | `dict[(x,y)]` | 54 | Interior logic tiles |
| `io_tiles` | `dict[(x,y)]` | 18 | Perimeter IO tiles |
| `ramb_tiles` | `dict[(x,y)]` | 42 | RAM bottom tiles |
| `ramt_tiles` | `dict[(x,y)]` | 42 | RAM top tiles |
| `dsp_tiles[0..3]` | `list[dict[(x,y)]]` | 54 | DSP tiles (4 rows per MAC16) |
| `ipcon_tiles` | `dict[(x,y)]` | 54 | IP Connect tiles (5k/u4k side columns) |
| `ram_data` | `dict[(x,y)]` | — | BRAM initialization content |
| `extra_bits` | `set` | — | Global configuration bits |
| `symbols` | `dict` | — | Optional symbol annotations from `.asc` |
| `warmboot` | `bool` | — | Warmboot enable flag |

Each tile value is a list of 16 strings, where string index `r` is CRAM row `r` and each character at column `c` is the bit value. A blank tile is `["0" * width] * 16`.

Sources: [icebox/icebox.py:51-65](), [icebox/icebox.py:85-107]()

---

### tile_db() and tile_type() Dispatch

`tile_db(x, y)` returns the module-level database list appropriate for the tile at `(x, y)`. It is the primary dispatch mechanism for interpreting a tile's CRAM bits.

**Diagram: tile_db(x, y) Dispatch to Module-Level Variables**

```mermaid
flowchart TD
    A["tile_db(x, y)"] --> B{"device in\n384 1k lm4k 8k\nand x==0 or x==max_x?"}
    B -- "yes" --> C["iotile_l_db or iotile_r_db"]
    B -- "no" --> D{"y==0 or y==max_y?"}
    D -- "yes, 5k or u4k" --> E["iotile_b_5k_db or iotile_t_5k_db"]
    D -- "yes, other" --> F["iotile_b_db or iotile_t_db"]
    D -- "no" --> G{"device"}
    G -- "1k" --> H{"tile dict"}
    H -- "logic_tiles" --> I["logictile_db"]
    H -- "ramb_tiles" --> J["rambtile_db"]
    H -- "ramt_tiles" --> K["ramttile_db"]
    G -- "5k or u4k" --> L{"tile dict"}
    L -- "logic_tiles" --> M["logictile_5k_db"]
    L -- "ramb_tiles" --> N["rambtile_8k_db"]
    L -- "ramt_tiles" --> O["ramttile_8k_db"]
    L -- "ipcon_tiles" --> P["ipcon_5k_db"]
    L -- "dsp_tiles[0]" --> Q["dsp0_5k_db"]
    L -- "dsp_tiles[1]" --> R["dsp1_5k_db"]
    L -- "dsp_tiles[2]" --> S["dsp2_5k_db"]
    L -- "dsp_tiles[3]" --> T["dsp3_5k_db"]
    G -- "8k or lm4k" --> U{"tile dict"}
    U -- "logic_tiles" --> V["logictile_8k_db"]
    U -- "ramb_tiles" --> W["rambtile_8k_db"]
    U -- "ramt_tiles" --> X["ramttile_8k_db"]
    G -- "384" --> Y["logictile_384_db"]
```

`tile_type(x, y)` returns a string tag (`"IO"`, `"LOGIC"`, `"RAMB"`, `"RAMT"`, `"DSP0"`–`"DSP3"`, `"IPCON"`) and uses the same membership tests. `tile_pos(x, y)` returns a single-character position indicator (`"l"`, `"r"`, `"t"`, `"b"`, `"x"`) used by the routing functions.

Sources: [icebox/icebox.py:421-479]()

---

### Net Routing API

The routing model is built around three-element tuples `(x, y, netname)` called **net segments**. The central method is `follow_net(netspec)`, which returns all segments electrically connected to a given segment.

| Method | Signature | Description |
|--------|-----------|-------------|
| `follow_net` | `(netspec)` → `set` | Returns all segments adjacent to `(x, y, netname)` by span, funcnet, and global net rules |
| `tile_follow_net` | `(x, y, direction, netname)` → `str` | Resolves which net name a span wire becomes when followed one step in a cardinal direction |
| `follow_funcnet` | `(x, y, func)` → `set` | Returns the eight `neigh_op_*`/`logic_op_*` neighbors of position `(x, y)` for function index `func` |
| `lookup_funcnet` | `(nx, ny, x, y, func)` → tuple | Maps a `neigh_op` / `logic_op` reference at `(nx,ny)` back to the driver net in that tile |
| `rlookup_funcnet` | `(x, y, netname)` → `set` | Reverse of `lookup_funcnet`: finds which `neigh_op`/`logic_op` segments `netname` at `(x,y)` can reach |
| `tile_has_net` | `(x, y, netname)` → `bool` | Returns True if `netname` is a valid net at this tile position; LRU-cached via `@functools.lru_cache` |
| `tile_has_entry` | `(x, y, entry)` → `bool` | Returns True if both source and destination nets in a routing/buffer entry exist at this tile |

`follow_net` handles the following net categories: span-4 horizontal and vertical (`sp4_v_*`, `sp4_r_v_*`), span-12 (`sp12_*`), global networks (`glb_netwk_*`), carry chains (`carry_in`, `lutff_7/cout`), logic/neighbour operator nets, and direction-following for UltraPlus corner tiles.

Sources: [icebox/icebox.py:486-516](), [icebox/icebox.py:518-548](), [icebox/icebox.py:688-776]()

### Segment Grouping

`group_segments(all_from_tiles, extra_connections, extra_segments, connect_gb)` traces full connectivity across a tile set using `follow_net` and the active routing/buffer configuration bits in each tile. It returns a set of frozensets; each frozenset is one electrically connected group of `(x, y, netname)` segments.

`all_group_segments()` is a memoized wrapper that groups every tile in the device and caches the result as `self.all_groups`. `get_net_number(segment)` assigns a stable integer index to each group, used by `icebox_chipdb.py` when writing `.net` records.

Sources: [icebox/icebox.py:787-860](), [icebox/icebox_chipdb.py:206-208]()

---

## The tileconfig Helper Class

`tileconfig` wraps a single tile's CRAM array (a list of 16 bit-string rows) and provides matching against database entries. It is used internally by `group_segments()` and similar methods:

| Method | Argument | Description |
|--------|----------|-------------|
| `match(bits)` | List of `"B<col>[<row>]"` / `"!B<col>[<row>]"` strings | Returns `True` if all specified bits are set (or unset for `!`) in the tile |
| `set_config(bits, value)` | Same format | Writes bit values into the tile array |

The `B<col>[<row>]` addressing convention used throughout `iceboxdb.py` maps directly to the tile's 2D CRAM array: `tile[row][col]`.

Sources: [icebox/icebox.py:813-830]()

---

## UltraPlus-Specific Routing

For `5k` and `u4k` devices, `is_ultra()` ([icebox/icebox.py:281-282]()) returns `True`. This changes several aspects of the routing model:

- Left and right columns (`x == 0` and `x == max_x`) hold DSP and IPConnect tiles instead of IO tiles. `tile_type()` and `tile_db()` dispatch accordingly.
- `follow_net()` handles the four corners of the chip differently: `span4_horz_*` and `span4_vert_*` wires routed to a corner are resolved via `ultraplus_follow_corner()` ([icebox/icebox.py:624-655]()) and `ultraplus_trace_corner_idx()` ([icebox/icebox.py:658-670]()), which remap the wire index to the correct adjacent edge segment.
- `tile_has_net()` and `follow_funcnet()` suppress `logic_op_lft_*` / `logic_op_rgt_*` neighbour nets on the left and right edges.

---

## Performance: Regex Caching

`icebox.py` performs a very large number of regex operations when processing full-chip databases. Lines [icebox/icebox.py:22-44]() define LRU-cached wrappers for the three most-used `re` functions:

| Wrapper | Wraps | Cache size |
|---------|-------|------------|
| `re_match_cached` | `re.match` | 16384 |
| `re_sub_cached` | `re.sub` | 16384 |
| `re_search_cached` | `re.search` | 16384 |

These replace direct calls to `re.match`/`re.sub`/`re.search` throughout the module. `tile_has_net` is independently LRU-cached with `@functools.lru_cache(maxsize=2**16)` ([icebox/icebox.py:486]()).

---

## Dependent Tool Scripts

Every script in the `icebox/` directory with the `icebox_` prefix imports `icebox` and uses `iceconfig` as its primary interface to device data:

| Script | Summary | Documented in |
|--------|---------|--------------|
| `icebox_chipdb.py` | Generates `chipdb-*.txt` for nextpnr-ice40 | [§2.2.4](#2.2.4) |
| `icebox_vlog.py` | Converts `.asc` bitstream to structural Verilog | [§2.2.2](#2.2.2) |
| `icebox_explain.py` | Prints human-readable descriptions of all set bits | [§2.2.2](#2.2.2) |
| `icebox_diff.py` | Shows bit differences between two `.asc` files | [§2.2.2](#2.2.2) |
| `icebox_stat.py` | Reports resource utilization from a bitstream | [§2.2.2](#2.2.2) |
| `icebox_html.py` | Generates HTML tile bit-layout documentation | [§2.2.2](#2.2.2) |
| `icebox_maps.py` | Renders tile CRAM as bitmap images | [§2.2.2](#2.2.2) |
| `icebox_colbuf.py` | Checks and repairs column buffer enable bits | [§2.2.2](#2.2.2) |
| `icebox_asc2hlc.py` | Converts `.asc` format to HLC text | [§2.2.3](#2.2.3) |
| `icebox_hlc2asc.py` | Converts HLC text back to `.asc` | [§2.2.3](#2.2.3) |

Sources: [icebox/icebox_chipdb.py:1-80]()

---

# Page: iceconfig Class and Device Configuration

# iceconfig Class and Device Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)

</details>



## Purpose and Scope

This page documents the `iceconfig` class defined in [icebox/icebox.py:47-776](), which is the central Python object representing an in-memory iCE40 device configuration. It holds all tile data, provides device-aware database lookups, and implements the routing net-following logic used by every `icebox_*` tool.

This page covers instance state, `setup_empty_*` initialization methods, tile data dictionaries, tile-type and database dispatch, per-device peripheral databases (`pinloc_db`, `gbufin_db`, `iolatch_db`, `extra_bits_db`), the `follow_net` routing traversal, and DSP/IPCON net and config databases.

For the binary/ASCII bitstream formats that `iceconfig` reads and writes, see [Bitstream Format](#3). For the `icebox_*` utility scripts that consume `iceconfig`, see [Analysis and Inspection Utilities](#2.2.2). For how the underlying database strings in `iceboxdb.py` are generated, see [Chip Database Generation](#2.2.4).

---

## Class Overview

`iceconfig` holds the complete runtime state of a single iCE40 device's configuration memory. Every higher-level icebox tool creates one instance and either populates it from an `.asc` file or initializes it as empty.

**Figure: iceconfig instance data model**

```mermaid
classDiagram
    class iceconfig {
        +str device
        +int max_x
        +int max_y
        +bool warmboot
        +dict logic_tiles
        +dict io_tiles
        +dict ramb_tiles
        +dict ramt_tiles
        +list dsp_tiles
        +dict ipcon_tiles
        +dict ram_data
        +set extra_bits
        +dict symbols
        +clear()
        +setup_empty_384()
        +setup_empty_1k()
        +setup_empty_lm4k()
        +setup_empty_u4k()
        +setup_empty_5k()
        +setup_empty_8k()
        +tile(x,y)
        +tile_db(x,y)
        +tile_type(x,y)
        +tile_pos(x,y)
        +follow_net(netspec)
        +pinloc_db(package)
        +gbufin_db()
        +iolatch_db()
        +extra_bits_db()
        +colbuf_db()
        +get_dsp_nets_db(x,y)
        +get_dsp_config_db(x,y)
    }
```

Sources: [icebox/icebox.py:47-65]()

---

## `clear()` and Instance State

`clear()` [icebox/icebox.py:51-65]() resets all instance attributes to empty defaults. It is called by `__init__` and by every `setup_empty_*` method before repopulating.

| Attribute | Type | Contents |
|---|---|---|
| `device` | `str` | Device string: `"384"`, `"1k"`, `"lm4k"`, `"u4k"`, `"5k"`, `"8k"` |
| `max_x`, `max_y` | `int` | Grid boundary (inclusive) |
| `warmboot` | `bool` | Warmboot enable flag |
| `logic_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 54 chars wide |
| `io_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 18 chars wide |
| `ramb_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 42 chars wide |
| `ramt_tiles` | `dict` | `(x,y)` → list of 16 bit-strings, each 42 chars wide |
| `dsp_tiles` | `list[dict]` | 4-element list; each element is `(x,y)` → list of 16 × 54-char strings |
| `ipcon_tiles` | `dict` | `(x,y)` → list of 16 × 54-char strings |
| `ram_data` | `dict` | `(x,y)` → list of BRAM initialization data strings |
| `extra_bits` | `set` | Set of `(bank, addr_x, addr_y)` tuples for non-tile config bits |
| `symbols` | `dict` | Optional debug symbol information |

Each bit-string row is stored as a fixed-width string of `'0'` and `'1'` characters, indexed as `tile[row][col]`.

---

## Device Initialization: `setup_empty_*` Methods

Each method calls `clear()`, sets `device`, `max_x`, `max_y`, and populates the tile dicts with all-zero bit strings.

**Figure: Device grid layouts**

```mermaid
graph TD
    subgraph "setup_empty_384"
        d384["device=384\nmax_x=7 max_y=9\nLogic: x in 1..6 y in 1..8\nIO: perimeter"]
    end
    subgraph "setup_empty_1k"
        d1k["device=1k\nmax_x=13 max_y=17\nLogic: interior, skip x=3,10\nRAMB/RAMT: x=3,10\nIO: perimeter"]
    end
    subgraph "setup_empty_lm4k"
        dlm4k["device=lm4k\nmax_x=25 max_y=21\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: perimeter"]
    end
    subgraph "setup_empty_8k"
        d8k["device=8k\nmax_x=33 max_y=33\nLogic: interior, skip x=8,25\nRAMB/RAMT: x=8,25\nIO: perimeter"]
    end
    subgraph "setup_empty_5k"
        d5k["device=5k\nmax_x=25 max_y=31\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: top and bottom\nDSP/IPCON: left and right edges"]
    end
    subgraph "setup_empty_u4k"
        du4k["device=u4k\nmax_x=25 max_y=21\nLogic: interior, skip x=6,19\nRAMB/RAMT: x=6,19\nIO: top and bottom\nDSP/IPCON: left and right edges"]
    end
```

Sources: [icebox/icebox.py:67-219]()

### RAM Column Positions

| Device | RAMB/RAMT X columns |
|---|---|
| 1k | 3, 10 |
| lm4k | 6, 19 |
| u4k | 6, 19 |
| 5k | 6, 19 |
| 8k | 8, 25 |
| 384 | none |

RAM tiles are split by row parity: odd `y` → `ramb_tiles`, even `y` → `ramt_tiles`.

### DSP/IPCON Placement (UltraPlus: 5k and u4k)

On `5k` and `u4k`, the left (`x=0`) and right (`x=max_x`) columns are occupied by DSP and IPCON tiles instead of IO. DSP tiles occupy four consecutive rows; IPCON tiles fill the remaining rows.

**Figure: UltraPlus left/right column tile assignment (5k)**

```mermaid
graph TD
    subgraph "x=0 or x=25 column (5k)"
        Y5["y=5"] --> DSP0_A["dsp_tiles[0]"]
        Y6["y=6"] --> DSP1_A["dsp_tiles[1]"]
        Y7["y=7"] --> DSP2_A["dsp_tiles[2]"]
        Y8["y=8"] --> DSP3_A["dsp_tiles[3]"]
        Y10["y=10"] --> DSP0_B["dsp_tiles[0]"]
        Y11["y=11"] --> DSP1_B["dsp_tiles[1]"]
        Y12["y=12"] --> DSP2_B["dsp_tiles[2]"]
        Y13["y=13"] --> DSP3_B["dsp_tiles[3]"]
        YX["other y"] --> IPCON["ipcon_tiles"]
    end
```

Sources: [icebox/icebox.py:166-196]()

---

## Tile Access and Type Dispatch

### `tile(x, y)`

[icebox/icebox.py:227-235]() returns the raw tile data (list of bit-strings) by probing all tile dicts in order: `io_tiles` → `logic_tiles` → `ramb_tiles` → `ramt_tiles` → `dsp_tiles[0..3]` → `ipcon_tiles`. Returns `None` if the coordinate has no tile.

### `tile_type(x, y)`

[icebox/icebox.py:457-471]() returns a string type label based on position and tile membership:

| Condition | Return value |
|---|---|
| Edge tile on non-Ultra device, or y==0 or y==max_y | `"IO"` |
| `(x,y) in ramb_tiles` | `"RAMB"` |
| `(x,y) in ramt_tiles` | `"RAMT"` |
| `(x,y) in logic_tiles` | `"LOGIC"` |
| Ultra device, side column, dsp_tiles[i] | `"DSP0"` .. `"DSP3"` |
| Ultra device, side column, other | `"IPCON"` |

### `tile_pos(x, y)`

[icebox/icebox.py:473-479]() returns a single-character position code used for net-following logic:

| Code | Meaning |
|---|---|
| `"l"` | Left edge (x=0) |
| `"r"` | Right edge (x=max_x) |
| `"b"` | Bottom edge (y=0) |
| `"t"` | Top edge (y=max_y) |
| `"x"` | Interior |
| `None` | Corner (x and y both at boundary) |

### `tile_db(x, y)`

[icebox/icebox.py:421-455]() returns the correct module-level database object for the tile at `(x,y)`. The database objects are parsed from `iceboxdb.py` at module load time.

**Figure: tile_db dispatch to iceboxdb.py database objects**

```mermaid
flowchart TD
    TDB["tile_db(x, y)"]
    TDB --> Q1{"device in\n384,1k,lm4k,8k\nand x==0?"}
    Q1 -->|yes| IOL["iotile_l_db"]
    Q1 -->|no| Q2{"x==max_x\nand not ultra?"}
    Q2 -->|yes| IOR["iotile_r_db"]
    Q2 -->|no| Q3{"y==0?"}
    Q3 -->|"yes, 5k/u4k"| IOB5["iotile_b_5k_db"]
    Q3 -->|"yes, other"| IOB["iotile_b_db"]
    Q3 -->|no| Q4{"y==max_y?"}
    Q4 -->|"yes, 5k/u4k"| IOT5["iotile_t_5k_db"]
    Q4 -->|"yes, other"| IOT["iotile_t_db"]
    Q4 -->|no| Q5{"device?"}
    Q5 -->|"1k, logic"| LDB1["logictile_db"]
    Q5 -->|"1k, ramb"| RB1["rambtile_db"]
    Q5 -->|"1k, ramt"| RT1["ramttile_db"]
    Q5 -->|"5k/u4k, logic"| LDB5["logictile_5k_db"]
    Q5 -->|"5k/u4k, ramb"| RB8["rambtile_8k_db"]
    Q5 -->|"5k/u4k, ramt"| RT8["ramttile_8k_db"]
    Q5 -->|"5k/u4k, ipcon"| IPCON["ipcon_5k_db"]
    Q5 -->|"5k/u4k, dsp[0..3]"| DSP["dsp0..3_5k_db"]
    Q5 -->|"8k/lm4k, logic"| LDB8["logictile_8k_db"]
    Q5 -->|"8k/lm4k, ramb"| RBK["rambtile_8k_db"]
    Q5 -->|"8k/lm4k, ramt"| RTK["ramttile_8k_db"]
    Q5 -->|"384, logic"| LDB384["logictile_384_db"]
```

Sources: [icebox/icebox.py:421-455]()

These module-level database variables (e.g. `logictile_db`, `rambtile_db`) are populated at import time by parsing the multi-line string literals embedded in `iceboxdb.py`. Each entry in a database list is a tuple of the form `(bits_list, entry_type, ...)`.

---

## Peripheral Device Databases

These methods return slices of module-level dictionaries, keyed by device string. All underlying data originates from `iceboxdb.py`.

### `pinloc_db(package=None)`

[icebox/icebox.py:237-247]() returns pin location data. Each entry is a tuple `(pin_name, tile_x, tile_y, pio_num)`.

- With no argument, returns the default package for the device.
- With `package="tq144"`, looks up `pinloc_db["1k-tq144"]`.

Default package per device:

| Device | Default package key |
|---|---|
| 384 | `384-qn32` |
| 1k | `1k-tq144` |
| lm4k | `lm4k-cm49` |
| u4k | `u4k-sg48` |
| 5k | `5k-sg48` |
| 8k | `8k-ct256` |

### `gbufin_db()`

[icebox/icebox.py:249-250]() returns `gbufin_db[self.device]` — a list of `(tile_x, tile_y, glb_num)` tuples mapping IO tiles to the global network they can drive via `fabout`.

### `iolatch_db()`

[icebox/icebox.py:252-253]() returns `iolatch_db[self.device]` — a list of `(tile_x, tile_y)` tuples identifying which IO tiles drive the latch signal for their bank via `fabout`.

### `extra_bits_db()`

[icebox/icebox.py:258-259]() returns `extra_bits_db[self.device]` — a dict mapping `(bank, addr_x, addr_y)` tuples to `(function_name,)` tuples for configuration bits that don't belong to any tile.

### `lookup_extra_bit(bit)`

[icebox/icebox.py:221-225]() looks up a specific extra bit tuple in `extra_bits_db`, returning `("UNKNOWN_FUNCTION",)` if not found.

### `ieren_db()`

[icebox/icebox.py:261-262]() returns `ieren_db[self.device]` — a list of `(pio_tx, pio_ty, pio_num, ieren_tx, ieren_ty, ieren_num)` tuples associating IO blocks with their IeRen (input enable / receive enable) blocks.

### `pll_list()`

[icebox/icebox.py:264-277]() returns the list of PLL identifier strings for the device:

| Device | PLL list |
|---|---|
| 1k | `["1k"]` |
| lm4k | `["lm4k"]` |
| u4k | `["u4k"]` |
| 5k | `["5k"]` |
| 8k | `["8k_0", "8k_1"]` |
| 384 | `[]` |

### `colbuf_db()`

[icebox/icebox.py:284-362]() returns a list of `(src_x, src_y, dst_x, dst_y)` tuples describing which tile's `ColBufCtrl` bits distribute the global clock network vertically. Each destination tile `(dst_x, dst_y)` has exactly one source `(src_x, src_y)`. The source `y` values are device-specific:

| Device | Source y bands |
|---|---|
| 1k | y≤4→4, 5-8→5, 9-12→12, 13+→13 |
| lm4k/u4k | y≤4→4, 5-10→5, 11-16→16, 17+→17 |
| 8k | y≤8→8, 9-16→9, 17-24→24, 25+→25 |
| 5k | y≤4→4, 5-10→5, 11-14→14, 15-20→15, 21-26→26, 27+→27 |
| 384 | y≤2→2, 3-4→3, 5-6→6, 7+→7 |

### `is_ultra()`

[icebox/icebox.py:281-282]() returns `True` for `device in ["5k", "u4k"]`. Used throughout the class to branch between Ultra/UltraPlus behavior (side-column DSP/IPCON instead of IO) and the behavior of all other devices.

---

## Net Following: `follow_net(netspec)`

`follow_net` [icebox/icebox.py:688-776]() is the core routing traversal function. Given a net specifier `(x, y, netname)`, it returns the set of all net specifiers directly connected to it.

**Figure: follow_net resolution steps**

```mermaid
flowchart TD
    FN["follow_net(x, y, netname)"]
    FN --> FUNC["rlookup_funcnet(x,y,netname)\nfunction output nets"]
    FN --> CARRY["carry_in / lutff_7/cout\nvertical carry chain"]
    FN --> GLB["glb_netwk_*\nbroadcast to all tiles"]
    FN --> SP4R["sp4_r_v_b_N\nright-shift sp4 vertical"]
    FN --> SP4V["sp4_v_[bt]_N\nleft-shift sp4 vertical"]
    FN --> LOGOP["logic_op / neigh_op\nlookup_funcnet for cell output"]
    FN --> DIR["tile_follow_net for\nl, r, t, b directions"]
    DIR --> CORNER["ultraplus_follow_corner\nfor Ultra corner routing"]
    DIR --> NONULTRA["span4 vert/horz\ncorner bending for non-Ultra"]
    FN --> RES["neighbours set"]
```

Sources: [icebox/icebox.py:688-776]()

### Carry Chain

The carry chain runs vertically within a column. `follow_net` adds:
- `(x, y-1, "lutff_7/cout")` when `netname == "carry_in"` and `y > 1`
- `(x, y+1, "carry_in")` when `netname == "lutff_7/cout"` and `y+1 < max_y`

### Global Networks

When `netname` starts with `"glb_netwk_"`, the net is added to every valid tile position on the entire device.

### Span-4 Routing

Two complementary moves handle `sp4` vertical shift registers:
- `sp4_r_v_b_N` at `(x, y)` connects to `sp4_v_b_N` at `(x+1, y)`.
- `sp4_v_[bt]_N` at `(x, y)` connects to `sp4_r_v_b_N` at `(x-1, y)`.

### `tile_follow_net(x, y, direction, netname)` and `tile_has_net(x, y, netname)`

`tile_follow_net` [icebox/icebox.py:518-529]() maps a net at a boundary position to its continuation in the specified direction, using the `pos_follow_net` module-level function.

`tile_has_net` [icebox/icebox.py:486-516]() is `@functools.lru_cache` decorated and checks whether a named net exists at a given tile position. It dispatches to `pos_has_net` for normal nets, and has explicit handling for `logic_op_*` nets which only exist at specific edge positions.

### UltraPlus Corner Routing

`ultraplus_follow_corner` [icebox/icebox.py:624-655]() and `ultraplus_trace_corner_idx` [icebox/icebox.py:658-670]() handle the special routing that exists at the corners `"bl"`, `"br"`, `"tl"`, `"tr"` of Ultra devices, where `span4_horz/vert` nets bend around the corner to connect horizontal and vertical segments.

---

## Function Net Lookup: `follow_funcnet` and `lookup_funcnet`

`follow_funcnet(x, y, func)` [icebox/icebox.py:531-548]() returns all tiles that could receive the output of logic function `func` (0–7) from tile `(x, y)`. It generates eight directional neighbours using names like `neigh_op_bot_N` for interior tiles and `logic_op_bot_N` for edge tiles.

`lookup_funcnet(nx, ny, x, y, func)` [icebox/icebox.py:550-586]() resolves a functional net reference to its canonical source:

| Source tile type | Canonical net |
|---|---|
| logic tile | `"lutff_N/out"` |
| dsp tile | `"mult/O_N"` |
| ramb tile (1k) | `"ram/RDATA_N"` |
| ramb tile (8k/5k/lm4k) | `"ram/RDATA_(15-N)"` |
| IO tile (from interior) | `"io_0/D_IN_0"`, `"io_0/D_IN_1"`, etc. |

`rlookup_funcnet(x, y, netname)` [icebox/icebox.py:588-622]() is the reverse: given a canonical output net name, it returns the set of functional-op net names that correspond to it.

---

## DSP Net and Config Databases

These methods apply only to UltraPlus (`5k` and `u4k`) devices and require `(x, y)` to be in `dsp_tiles[0]`.

### `get_dsp_nets_db(x, y)`

[icebox/icebox.py:365-403]() returns a dict from DSP port name to `(tile_x, tile_y, netname)`. The DSP macro spans 4 tile rows starting at `y`. Ports are distributed across those rows:

| Port group | Tile row offset | Net pattern |
|---|---|---|
| CLK | y+2 | `lutff_global/clk` |
| CE | y+2 | `lutff_global/cen` |
| IRSTTOP | y+1 | `lutff_global/s_r` |
| IRSTBOT | y+0 | `lutff_global/s_r` |
| ORSTTOP | y+3 | `lutff_global/s_r` |
| ORSTBOT | y+2 | `lutff_global/s_r` |
| A[0..7] | y+2 | `lutff_N/in_3` |
| A[8..15] | y+2 | `lutff_N/in_1` |
| B[0..7] | y+1 | `lutff_N/in_3` |
| B[8..15] | y+1 | `lutff_N/in_1` |
| C[0..7] | y+3 | `lutff_N/in_3` |
| C[8..15] | y+3 | `lutff_N/in_1` |
| D[0..7] | y+0 | `lutff_N/in_3` |
| D[8..15] | y+0 | `lutff_N/in_1` |
| O[0..31] | y+(i//8) | `mult/O_N` |
| CO | y+4 | `slf_op_0` |
| CI | y+0 | `lutff_4/in_0` |

Sources: [icebox/icebox.py:365-403]()

### `get_dsp_config_db(x, y)`

[icebox/icebox.py:406-419]() returns a dict from configuration key string to `(tile_x, tile_y, bit_string)`. It merges a `"default"` entry from the module-level `dsp_config_db` with any device+position-specific override entry keyed as `"device_x_y"`. Offsets are added to the supplied `x`, `y` coordinates.

---

## Net Segment Grouping

`group_segments(all_from_tiles, extra_connections, extra_segments, connect_gb)` [icebox/icebox.py:798-]() performs union-find over all net segments to produce equivalence classes of electrically connected nets. It is called by `all_group_segments()` which caches the result, and is used by `icebox_chipdb.py` to assign integer net indices.

`get_net_number(segment)` [icebox/icebox.py:778-785]() returns the integer net index for a given `(x, y, netname)` segment, lazily building a reverse map from `all_group_segments()` on first call.

---

## Relationship to iceboxdb.py

All tile database objects (`logictile_db`, `rambtile_db`, etc.) and all peripheral databases (`pinloc_db`, `gbufin_db`, etc.) are module-level variables in `icebox.py`, populated by parsing the string literals embedded in `iceboxdb.py`.

**Figure: Data flow from iceboxdb.py into iceconfig methods**

```mermaid
flowchart LR
    ICEBOXDB["iceboxdb.py\n(embedded string literals)"]
    ICEBOXDB --> |"parsed at import"| MODVARS["icebox.py module-level vars\nlogictile_db, rambtile_db,\npinloc_db, gbufin_db,\niolatch_db, extra_bits_db,\ndsp_config_db, ..."]
    MODVARS --> |"tile_db(x,y)"| TILEDB["per-tile config\nentry lists"]
    MODVARS --> |"pinloc_db()"| PINLOC["pin location tuples"]
    MODVARS --> |"gbufin_db()"| GBUF["global buffer\ninput tuples"]
    MODVARS --> |"extra_bits_db()"| EBITS["extra config bit\nmappings"]
    MODVARS --> |"get_dsp_config_db()"| DSPCFG["DSP config\nbit locations"]
    ICECFG["iceconfig instance\nself.device, self.max_x, ..."]
    TILEDB --> ICECFG
    PINLOC --> ICECFG
    GBUF --> ICECFG
    EBITS --> ICECFG
    DSPCFG --> ICECFG
```

Sources: [icebox/icebox.py:18](), [icebox/iceboxdb.py:1-19](), [icefuzz/export.py:1-19]()

The `icefuzz/export.py` script writes `iceboxdb.py` by reading the `database_*.txt` files produced by `icefuzz/database.py`. The string variable names in `iceboxdb.py` (e.g. `database_io_txt`, `database_logic_txt`) correspond directly to the database objects loaded into `icebox.py` at import time.

---

# Page: Analysis and Inspection Utilities

# Analysis and Inspection Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/icebox_colbuf.py](icebox/icebox_colbuf.py)
- [icebox/icebox_diff.py](icebox/icebox_diff.py)
- [icebox/icebox_explain.py](icebox/icebox_explain.py)
- [icebox/icebox_html.py](icebox/icebox_html.py)
- [icebox/icebox_maps.py](icebox/icebox_maps.py)
- [icebox/icebox_stat.py](icebox/icebox_stat.py)
- [icebox/icebox_vlog.py](icebox/icebox_vlog.py)

</details>



This page documents the `icebox_*` Python utility scripts that analyze, inspect, and transform `.asc` bitstream files. All tools in this section depend on the `icebox` Python library (specifically the `iceconfig` class) and accept `.asc` files as primary input. They do not produce `.asc` output (except `icebox_colbuf.py` in fix mode).

For documentation of the underlying `iceconfig` class and its databases, see [2.2.1](#2.2.1). For conversion tools between `.asc` and the HLC format, see [2.2.3](#2.2.3). For the tool that generates the chip database files consumed by place-and-route, see [2.2.4](#2.2.4).

---

## Tool Overview

**Tool-to-file mapping:**

| Tool | File | Input | Output |
|---|---|---|---|
| `icebox_vlog` | `icebox/icebox_vlog.py` | `.asc` | Verilog netlist |
| `icebox_explain` | `icebox/icebox_explain.py` | `.asc` | Human-readable bit report |
| `icebox_diff` | `icebox/icebox_diff.py` | two `.asc` files | Diff report |
| `icebox_stat` | `icebox/icebox_stat.py` | `.asc` | Resource utilization counts |
| `icebox_html` | `icebox/icebox_html.py` | *(none — uses iceboxdb)* | HTML tile documentation |
| `icebox_maps` | `icebox/icebox_maps.py` | *(none — uses iceboxdb)* | Tile bit layout text maps |
| `icebox_colbuf` | `icebox/icebox_colbuf.py` | `.asc` | Check/fix report, optional `.asc` |

**Data flow through the analysis utilities:**

```mermaid
graph TD
    ASC[".asc bitstream"]
    IC["icebox.iceconfig\n(read_file)"]
    DB["iceboxdb\n(tile databases)"]

    ASC --> IC
    DB --> IC

    IC --> VLOG["icebox_vlog.py\n→ Verilog module"]
    IC --> EXPLAIN["icebox_explain.py\n→ bit report"]
    IC --> DIFF["icebox_diff.py\n→ diff report"]
    IC --> STAT["icebox_stat.py\n→ utilization counts"]
    IC --> COLBUF["icebox_colbuf.py\n→ colbuf check/fix"]
    DB --> HTML["icebox_html.py\n→ HTML docs"]
    DB --> MAPS["icebox_maps.py\n→ bitmap text maps"]
```

Sources: [icebox/icebox_vlog.py:1-30](), [icebox/icebox_explain.py:1-30](), [icebox/icebox_diff.py:1-40](), [icebox/icebox_stat.py:1-55](), [icebox/icebox_html.py:1-65](), [icebox/icebox_maps.py:1-50](), [icebox/icebox_colbuf.py:1-60]()

---

## icebox_vlog — Bitstream to Verilog Netlist

`icebox_vlog.py` reconstructs a Verilog structural netlist from a placed-and-routed `.asc` bitstream. The output is a `module` declaration containing instantiations of `SB_IO`, `SB_PLL40_*`, `SB_WARMBOOT`, and LUT/FF logic expressed as `always`/`assign` statements.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-s` | Strip all comments from output |
| `-S` | Strip only interconnect wire comments |
| `-l` | Map IO tile ports to package pin numbers |
| `-L` | Look up `.sym` symbol names from `chipdb-*.txt` |
| `-n <name>` | Output module name (default: `chip`) |
| `-p <pcf>` | Read `set_io` port names from a PCF file |
| `-P <pcf>` | Like `-p`, with iCEcube2 name normalization heuristics |
| `-d <pkg>` | Specify package for pin lookup |
| `-c` | Collect multi-bit ports into buses |
| `-R` | Enable IeRen database checks on input buffers |
| `-D` | Enable exactly-one-driver consistency checks |

### Processing Pipeline

```mermaid
flowchart TD
    ASC["input .asc\n(ic.read_file)"]
    PLL["PLL detection\n(ic.pll_list, pllinfo_db)"]
    SEGS["segment grouping\n(ic.group_segments)"]
    IO["IO cell classification\n(iocells, iocells_in,\niocells_out, iocells_type)"]
    NETS["net naming\n(next_netname, seg_to_net,\nseg2net, nets)"]
    LUT["LUT/FF emission\n(luts_queue, special_5k_queue)"]
    OUT["Verilog module output\n(text_ports, text_wires,\ntext_func)"]

    ASC --> PLL
    ASC --> SEGS
    SEGS --> IO
    IO --> NETS
    NETS --> LUT
    PLL --> OUT
    NETS --> OUT
    LUT --> OUT
```

Sources: [icebox/icebox_vlog.py:139-370]()

### Key Globals and Functions

- `seg2net` (dict): maps a `(x, y, netname)` segment tuple to a wire name string.
- `nets` (dict): reverse map from wire name to the set of segments on that net.
- `luts_queue` (set): collects `(x, y, lut_idx)` tuples that need logic cell Verilog emitted.
- `special_5k_queue` (set): collects UltraPlus (5k/u4k) IpCon/DSP tile coordinates.
- `iocells_type` (dict): maps `(x, y, io_idx)` to a 6-character `PINTYPE` string.
- `iocells_negclk` (set): IO cells with `NegClk` configuration.
- `next_netname()`: allocates the next auto-generated wire name (`n1`, `n2`, …), skipping names already used as port names.
- `seg_to_net(seg, default)`: returns the wire name for a segment; auto-allocates if absent; if `default="-"`, allocates a new disconnected `open_N` wire.
- `is_interconn(netname)`: returns `True` for routing-only net prefixes (`sp4_`, `sp12_`, `span4_`, `span12_`, `logic_op_`, `neigh_op_`, `slf_op_`, `local_`).
- `get_pll_bit(pllinfo, name)` / `get_pll_bits(pllinfo, name, n)`: read PLL configuration bit values from the loaded tile data.

The PCF `-P` mode strips common iCEcube2 name suffixes (`_ibuf`, `_obuft`, `_obuf`, `_gb_io`, `_pad`) and lowercases port names before inserting them into `pcf_data` [icebox/icebox_vlog.py:95-119]().

Symbol lookup (`-L`) reads `chipdb-*.txt` to match net index numbers in the `.asc` `.sym` statements to wire names [icebox/icebox_vlog.py:387-414]().

---

## icebox_explain — Human-Readable Bit Report

`icebox_explain.py` reads an `.asc` file and, for each tile that has non-default configuration bits set, prints a human-readable translation using the tile database.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-b` | Print the raw bit names (`B3[7]`) alongside each interpreted statement |
| `-m` | Print the raw tile bitmap rows alongside each tile |
| `-A` | Print all tiles, including those with only default bits |
| `-t 'X Y'` | Print only the tile at coordinates (X, Y) |

### Core Function: `print_tile`

[icebox/icebox_explain.py:73-156]()

`print_tile(stmt, ic, x, y, tile, db)` performs the following steps:

1. Builds `bits` (set of `"Br[c]"`) and `mapped_bits` from the tile's data rows.
2. Iterates `db` (the tile database) to find matching entries; skips `LC_` entries and checks net presence for routing/buffer entries.
3. Computes a `text_default_mask` to suppress output for tiles with only the default `IE_0`/`IE_1` (IO input enable) or `PowerUp` (RAM) bits set.
4. Builds `bitinfo` rows for the bitmap display. Bits in the LUT configuration range (columns 36–45) are shown as `*`/`-`. Bits that are `1` but have no database entry are shown as `?` and trigger a warning.
5. For each active logic cell (`used_lc`), calls `icebox.get_lutff_lut_bits()` and `icebox.get_lutff_seq_bits()` to emit an `LC_N <lut_bits> [CarryEnable] [DffEnable] [Set_NoReset] [AsyncSetReset]` line.
6. For each `.extra_bit`, calls `ic.lookup_extra_bit(bit)` to print the function name.

The function iterates over all tile dictionaries in order: `io_tiles`, `logic_tiles`, `ramb_tiles`, `ramt_tiles`, `dsp_tiles[0..3]`, `ipcon_tiles` [icebox/icebox_explain.py:158-181]().

---

## icebox_diff — Bitstream Comparison

`icebox_diff.py` takes exactly two `.asc` files and prints a unified-diff-style comparison of every tile that differs between them.

Usage:
```
icebox_diff bitmap1.asc bitmap2.asc
```

### Key Functions

- `format_bits(line_nr, this_line, other_line)` [icebox/icebox_diff.py:37-45](): returns a string of `Bn[m]` bit names for positions where the two lines differ, aligned in columns of width 8. Positions that are `1` in `this_line` but `0` in `other_line` are annotated; the other direction uses empty space.

- `explained_bits(db, tile)` [icebox/icebox_diff.py:47-68](): returns a set of `"<bits> function args"` strings for all non-routing, non-LC database entries whose bit pattern matches the given tile. This is used to show *what changed*, not just *which bits changed*.

- `diff_tiles(stmt, tiles1, tiles2)` [icebox/icebox_diff.py:70-101](): iterates over the union of keys from both tile dictionaries. Prints tiles present in only one file with full `+`/`-` prefix lines. For tiles present in both but different, prints changed rows with `format_bits` annotations, followed by the human-readable `explained_bits` diff.

The tool covers `io_tiles`, `logic_tiles`, `ramb_tiles`, and `ramt_tiles` [icebox/icebox_diff.py:103-107]().

### Output Format

```
  .logic_tile 5 8
- 000000000000000000000000000000000000100000000000000000
+   ...
- <B0[6]> LC_2.CarryEnable
+ <B1[5]> routing sp4_v_b_3,local_g0_5
```

---

## icebox_stat — Resource Utilization

`icebox_stat.py` scans a placed `.asc` file and counts the major resource types in use.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-v` | Verbose mode: prints progress messages before each analysis phase |

### Counted Resources

| Resource | Detection Method |
|---|---|
| `DFFs` | `lutff_N/out` segment present AND `get_lutff_seq_bits()[1] == "1"` |
| `LUTs` | Any `lutff_N/in_*` segment present in a LOGIC tile |
| `CARRYs` | Any `lutff_N/cout` segment present in a LOGIC tile |
| `BRAMs` | Any `ram/*` segment in a RAMB or RAMT tile (counted per even-row pair) |
| `IOBs` | Any `io_N/D_IN_*` or `io_N/D_OUT_*` segment in an IO tile |
| `PLLs` | PLL with `PLLTYPE != "000"` (reads `pllinfo_db`, `iotile_l_db`) |
| `GLBs` | Any `glb_netwk_N` segment (counts distinct N values 0–7) |

[icebox/icebox_stat.py:57-139]()

The detection uses `ic.group_segments()` to traverse all active routing connections, then checks each segment's tile type and net name pattern [icebox/icebox_stat.py:68-107]().

---

## icebox_html — HTML Tile Documentation

`icebox_html.py` generates a set of static HTML pages documenting the tile types and their configuration bits for a given device. It operates directly on `iceboxdb` data (not on a specific `.asc` file). This tool is used to produce the human-browsable bitstream documentation for Project IceStorm.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-x N` / `-y N` | Start with the tile at coordinate (N, N) |
| `-d <outdir>` | Write output files to this directory |
| `-8` | Target HX8K device |
| `-3` | Target LP384 device |

Default target is HX1K.

### Generated Files

- `index.html` — full-chip tile grid with clickable highlighted tiles
- `tile_X_Y.html` — per-tile detail page for each tile in `mktiles`

The `mktiles` set is hardcoded to include a representative sample of tiles covering all distinct neighbour-type combinations [icebox/icebox_html.py:66-138]().

### Page Structure for Each Tile (`print_tile`)

[icebox/icebox_html.py:199-600]()

```mermaid
flowchart TD
    PT["print_tile(tx, ty)"]
    BM["Configuration Bitmap\n(bitmap_cells grid,\ncolored by entry type)"]
    NC["Nets and Connectivity\n(ic.group_segments for tile,\ngrouped by net2cat)"]
    RC["Routing Configuration\n(connectivity matrix,\nbuffer/routing entries)"]
    NRC["Non-Routing Config\n(other_config_groups,\nIOB/LC/ColBufCtrl/etc)"]

    PT --> BM
    PT --> NC
    PT --> RC
    PT --> NRC
```

The `net2cat(netname)` function [icebox/icebox_html.py:342-371]() maps net name prefixes to display categories:

| Prefix | Category |
|---|---|
| `glb_netwk_`, `fabout` | Global Networks |
| `local_` | Local Tracks |
| `lutff_N/` | Logic Unit N |
| `neigh_op_`, `logic_op_` | Neighbourhood |
| `sp4_v_`, `span4_vert_` | Span-4 Vertical |
| `sp4_h_`, `span4_horz_` | Span-4 Horizontal |
| `sp12_v_`, `span12_vert_` | Span-12 Vertical |
| `sp12_h_`, `span12_horz_` | Span-12 Horizontal |

The bitmap legend uses colors for cell type:
- `#faa` (R) — routing switch
- `#afa` (B) — buffer
- `#aaf` — non-routing config bit (further subdivided by type letter: `O` ColBufCtrl, `L` LC, `N` NegClk, `C` CarryInSet, `I` IOB, `T` IoCtrl, `G` Icegate, `A` Cascade, `M` RamConfig/RamCascade, `P` PLL)

Sources: [icebox/icebox_html.py:245-310]()

---

## icebox_maps — Tile Bit Layout Text Maps

`icebox_maps.py` prints text-mode visualizations of tile bit layouts and net lists. It does not read `.asc` files — it works directly from the `iceboxdb` database objects.

### Modes (`-m <mode>`)

| Mode | Output |
|---|---|
| `bitmaps` | 16×N character grid per tile type showing bit function codes |
| `io_tile_nets_l` | Net list for left IO tile (`iotile_l_db`) |
| `io_tile_nets_r` | Net list for right IO tile (`iotile_r_db`) |
| `io_tile_nets_t` | Net list for top IO tile (`iotile_t_db`) |
| `io_tile_nets_b` | Net list for bottom IO tile (`iotile_b_db`) |
| `logic_tile_nets` | Net list for logic tile (`logictile_db`) |
| `ramb_tile_nets` | Net list for RAM bottom tile (`rambtile_db`) |
| `ramt_tile_nets` | Net list for RAM top tile (`ramttile_db`) |

### Bitmap Character Codes

`get_bit_group(x, y, db)` [icebox/icebox_maps.py:51-79]() scans a database for all entries that reference bit `Br[c]` and returns a single character:

| Character | Meaning |
|---|---|
| `i` | IOB_0, IOB_1, or IoCtrl entry |
| `r` | routing entry |
| `b` | buffer entry |
| `l` | LC_ logic entry |
| `N` | NegClk entry |
| `o` | ColBufCtrl entry |
| `C` | CarryInSet entry |
| `a` | Cascade entry |
| `-` | no database entry (bit unused) |
| `?` | unrecognized entry type |
| `X` | bit appears in multiple different entry types |

### Net List Format

`print_db_nets(stmt, db, pos)` [icebox/icebox_maps.py:89-111]() collects all net names referenced in routing or buffer entries of a given database, filters them through `icebox.pos_has_net(pos, netname)` for the given tile position, then sorts them using `icebox.key_netname`. Consecutive nets sharing the same alphabetic prefix are printed on one line with comma-separated numeric suffixes.

Sources: [icebox/icebox_maps.py:51-158]()

---

## icebox_colbuf — Column Buffer Bit Checker and Fixer

`icebox_colbuf.py` verifies and optionally repairs the `ColBufCtrl` configuration bits that enable global network column buffers in each tile region. A column buffer must be enabled in the source tile for a global network if any tile in the same column region uses that network via a buffer connection.

### Command-Line Flags

| Flag | Description |
|---|---|
| `-c` | Check mode: report errors and exit with non-zero status if found |
| `-f` | Fix mode: report and correct errors, write output `.asc` file |

Exactly one of `-c` or `-f` must be given. Usage:

```
icebox_colbuf -c input.asc
icebox_colbuf -f input.asc [output.asc]
```

If `-f` is given with only one file argument, the input is overwritten.

### Internal Architecture

```mermaid
flowchart TD
    READ["ic.read_file(input.asc)"]
    CBD["ic.colbuf_db()\n→ colbuf_map\n(dest_tile → src_tile)"]
    BUF["make_cache('buffer', tile_db)\n→ find glb_netwk_N buffer entries"]
    CBC["make_cache('ColBufCtrl', tile_db)\n→ find ColBufCtrl entries"]
    AT_BUF["analyze_tile(ic, cache, tile)\n→ used_glbs_map"]
    AT_CBC["analyze_tile(ic, cache, tile)\n→ driven_glbs_map"]
    CMP["Compare used_glbs_map vs driven_glbs_map"]
    FIX["set_colbuf(ic, tile, bit, value)\n→ patch tile data"]
    WRITE["ic.write_file(output.asc)"]

    READ --> CBD
    READ --> BUF
    READ --> CBC
    BUF --> AT_BUF
    CBC --> AT_CBC
    AT_BUF --> CMP
    AT_CBC --> CMP
    CBD --> CMP
    CMP -->|errors found, fixup_mode| FIX
    FIX --> WRITE
```

### Key Functions

- `make_cache(stmt, raw_db)` [icebox/icebox_colbuf.py:64-77](): pre-processes a tile database into a list of `[glb_index, [(row, col, value), ...]]` entries for fast per-tile matching. Handles inverted bit values (entries starting with `!`).

- `match_cache_entry(cache_entry, tile_dat)` [icebox/icebox_colbuf.py:79-83](): returns `True` if all bits in a cache entry match the current tile data.

- `analyze_tile(ic, cache, tile_pos)` [icebox/icebox_colbuf.py:85-91](): runs `match_cache_entry` for every entry in the cache and returns the set of global network indices active in that tile.

- `set_colbuf(ic, tile, bit, value)` [icebox/icebox_colbuf.py:119-130](): locates the `ColBufCtrl` database entry for `glb_netwk_N` in the given tile and directly patches the tile data string.

### Error Classes

| Condition | Message | Fix Action |
|---|---|---|
| Used in tile region but no ColBufCtrl bit set in source tile | `Missing driver for glb_netwk_N in tile T` | Set the ColBufCtrl bit to `"1"` |
| ColBufCtrl bit set in source tile but no tile in region uses that network | `Unused driver for glb_netwk_N in tile T` | Clear the ColBufCtrl bit to `"0"` |

Sources: [icebox/icebox_colbuf.py:93-157]()

---

## Relationships Between Tools

```mermaid
graph LR
    subgraph "iceboxdb module"
        LTDB["logictile_db"]
        IODB["iotile_l/r/t/b_db"]
        RBTDB["rambtile_db / ramttile_db"]
    end

    subgraph "icebox.iceconfig"
        RF["read_file()"]
        TDB["tile_db(x,y)"]
        TT["tile_type(x,y)"]
        GS["group_segments()"]
        CBD["colbuf_db()"]
        PLL["pll_list()"]
    end

    LTDB --> TDB
    IODB --> TDB
    RBTDB --> TDB

    RF --> TDB
    TDB --> VLOG["icebox_vlog.py\n(seg_to_net, luts_queue)"]
    TDB --> EXPLAIN["icebox_explain.py\n(print_tile)"]
    TDB --> DIFF["icebox_diff.py\n(explained_bits, diff_tiles)"]
    GS --> STAT["icebox_stat.py\n(dff/lut/carry/bram counts)"]
    GS --> VLOG
    TDB --> HTML["icebox_html.py\n(print_tile, net2cat)"]
    TDB --> MAPS["icebox_maps.py\n(get_bit_group, print_db_nets)"]
    CBD --> COLBUF["icebox_colbuf.py\n(colbuf_map, set_colbuf)"]
    TDB --> COLBUF
    PLL --> VLOG
    PLL --> STAT
```

Sources: [icebox/icebox.py:421-455](), [icebox/icebox_vlog.py:139-200](), [icebox/icebox_stat.py:54-107](), [icebox/icebox_colbuf.py:93-130]()

---

# Page: HLC Format and ASC Conversion

# HLC Format and ASC Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox_asc2hlc.py](icebox/icebox_asc2hlc.py)
- [icebox/icebox_colbuf.py](icebox/icebox_colbuf.py)
- [icebox/icebox_diff.py](icebox/icebox_diff.py)
- [icebox/icebox_explain.py](icebox/icebox_explain.py)
- [icebox/icebox_hlc2asc.py](icebox/icebox_hlc2asc.py)
- [icebox/icebox_html.py](icebox/icebox_html.py)
- [icebox/icebox_maps.py](icebox/icebox_maps.py)
- [icebox/icebox_stat.py](icebox/icebox_stat.py)
- [icebox/icebox_vlog.py](icebox/icebox_vlog.py)
- [icebox/tc_logic_xpr.py](icebox/tc_logic_xpr.py)
- [icebox/tc_rxlat_netnames.py](icebox/tc_rxlat_netnames.py)
- [icebox/tc_xlat_netnames.py](icebox/tc_xlat_netnames.py)

</details>



## Purpose and Scope

This page documents the **High-Level Configuration (HLC)** format and the two tools that translate between it and the `.asc` ASCII bitstream format: `icebox_asc2hlc.py` and `icebox_hlc2asc.py`. HLC is a human-readable, position-independent representation of an iCE40 FPGA configuration.

For documentation on the `.asc` format itself, see [3.2](#3.2). For the `icepack`/`iceunpack` tools that handle `.asc` ↔ `.bin` conversion, see [2.1](#2.1). For the `iceconfig` class that both tools use to load and write `.asc` files, see [2.2.1](#2.2.1).

---

## Overview of the HLC Format

The HLC format is a tiled, textual configuration format. It differs from `.asc` in three key ways:

| Property | `.asc` Format | HLC Format |
|---|---|---|
| Span wire names | Tile-local (`sp4_h_r_0`, etc.) | Position-independent (`span4_y3_g4_1`, etc.) |
| LUT contents | Raw 16-bit binary string | Human-readable logic expression (`a & b \| !c`) |
| `fabout` net at global buffer tiles | `fabout` | `glb_netwk_N` |

### HLC File Structure

**Diagram: HLC File Structure**

```mermaid
block-beta
  columns 1
  block:preamble["Preamble"]
    A["device &quot;HX1K&quot; 12 16"]
    B["warmboot = off"]
  end
  block:tiles["Tile Blocks (one per active tile)"]
    C["logic_tile X Y\n  src_net -> dst_net\n  src_net ~> dst_net\n  lc N { ... }"]
    D["io_tile X Y\n  src_net -> dst_net"]
    E["ramb_tile X Y / ramt_tile X Y\n  src_net -> dst_net"]
  end
```

Sources: [icebox/icebox_hlc2asc.py:566-626]()

### HLC Syntax Summary

| Syntax | Meaning |
|---|---|
| `device "HX1K" 12 16` | Device name and fabric dimensions |
| `warmboot = on\|off` | Warmboot flag (parsed but not encoded in `.asc`) |
| `logic_tile X Y` | Begin logic tile block at grid position (X, Y) |
| `io_tile X Y` | Begin IO tile block |
| `ramb_tile X Y` / `ramt_tile X Y` | Begin RAM tile blocks |
| `net_a -> net_b` | Buffer connection (active buffer from `net_a` to `net_b`) |
| `net_a ~> net_b` | Routing connection |
| `net_a -> net_b -> net_c` | Chained connections (shorthand) |
| `net .sym> name` | Assign debug symbol `name` to a net |

Within a `logic_tile` block, a `lc N` sub-block describes logic cell `N` (0–7). It contains a LUT represented as a logic expression over inputs `in_0`, `in_1`, `in_2`, `in_3`.

---

## `icebox_asc2hlc`: ASC → HLC

`icebox_asc2hlc.py` reads an `.asc` file via the `icebox.iceconfig` API and emits HLC to stdout.

**Diagram: asc2hlc Processing Pipeline**

```mermaid
flowchart LR
    ASC[".asc file"] --> IC["icebox.iceconfig\n.read_file()"]
    IC --> TILES["Tile Iteration"]
    TILES --> XLAT["translate_netname()\nfor span wires"]
    TILES --> FAB["lookup_fabout()\nfor fabout nets"]
    TILES --> LUT2EX["lut_to_logic_expression()\nfor LUT bits"]
    XLAT --> HLC["HLC output"]
    FAB --> HLC
    LUT2EX --> HLC
```

Sources: [icebox/icebox_asc2hlc.py:1-211]()

### `translate_netname`

[icebox/icebox_asc2hlc.py:56-211]()

```python
def translate_netname(x, y, fw, fh, net)
```

Converts a tile-local span wire name to a position-independent global name. The function takes the tile coordinates `(x, y)`, the fabric dimensions `(fw, fh)`, and the tile-local net name. It returns a globally unique name, or returns `net` unchanged if the name is not a span wire.

**Diagram: translate_netname Span Wire Families**

```mermaid
flowchart TD
  subgraph "Logic/RAM Tiles (interior)"
    A["sp4_h_r_N / sp4_h_l_N"] --> B["span4_yY_gG_I"]
    C["sp4_v_b_N / sp4_v_t_N"] --> D["span4_xX_gG_I"]
    E["sp4_r_v_b_N"] --> F["span4_xX_gG_I or dummy_yY_gG_I"]
    G["sp12_h_r_N / sp12_h_l_N"] --> H["span12_yY_gG_I"]
    I["sp12_v_b_N / sp12_v_t_N"] --> J["span12_xX_gG_I"]
  end
  subgraph "I/O Tiles (boundary)"
    K["span4_horz_N"] --> L["span4_yY_gG_I"]
    M["span4_vert_N"] --> N["span4_xX_gG_I"]
    O["span4_horz_r_N / span4_horz_l_N"] --> P["span4_bottom/top/left/right/topleft/bottomright"]
    Q["span4_vert_b_N / span4_vert_t_N"] --> R["span4_bottom/top/left/right/topleft/bottomright"]
  end
```

The global name format encodes the wire's geometric identity:
- `span4_yY_gG_I` — a horizontal span-4 wire at row `Y`, group `G`, index `I`
- `span4_xX_gG_I` — a vertical span-4 wire at column `X`, group `G`, index `I`
- `dummy_yY_gG_I` — a non-connecting stub wire (right edge of fabric)

Sources: [icebox/icebox_asc2hlc.py:56-211]()

### `lookup_fabout`

[icebox/icebox_asc2hlc.py:216-220]()

```python
def lookup_fabout(x, y)
```

Returns the human-readable name of the `fabout` net for IO tile `(x, y)`. For the eight IO tiles that feed the global buffer network (`GLB_NETWK_INTERNAL_TILES`), it returns `glb_netwk_N` (where `N` is the global net index). For all other IO tiles it returns `'fabout'`.

The constant `GLB_NETWK_INTERNAL_TILES` [icebox/icebox_asc2hlc.py:20-23]() specifies which IO tile positions correspond to each global network index.

Sources: [icebox/icebox_asc2hlc.py:20-23](), [icebox/icebox_asc2hlc.py:216-220]()

### `lut_to_logic_expression`

[icebox/icebox_asc2hlc.py:358-540]()

```python
def lut_to_logic_expression(lut, args)
```

Converts a raw 16-character LUT string (e.g. `'00010000'`) and a list of argument names (e.g. `['a', 'b', 'c', 'd']`) into a compact human-readable logic expression string (e.g. `'a & b & !c'`).

The algorithm works in stages:

1. **`discard_unused_arguments`** — removes inputs that have no effect on the output, reducing LUT width.
2. **Top-level AND/OR factoring** — detects inputs that make the output constant (0 or 1) when set to a specific value, extracting them as top-level `& arg` or `| !arg` factors.
3. **Top-level XOR factoring** — detects inputs that invert the output, extracting them as top-level `^ arg` factors.
4. **Ternary condition detection** — recognizes patterns of the form `condition ? a : b` among pairs of remaining arguments.
5. **Recursive descent** — applies the above steps recursively to the reduced LUT.

Helper functions:

| Function | Role |
|---|---|
| `discard_argument(lut, args, i, keep)` | Remove argument `i`, fixing its value to `keep` |
| `discard_unused_arguments(lut, args)` | Remove all arguments that do not affect the output |
| `negate_expr(expr)` | Negate a tuple-form logic expression (applying De Morgan's laws) |
| `stringify(expr, parenthize)` | Convert a tuple-form expression to a string |

Sources: [icebox/icebox_asc2hlc.py:238-540]()

---

## `icebox_hlc2asc`: HLC → ASC

`icebox_hlc2asc.py` reads an HLC file (from stdin or a file argument) and writes an `.asc` to stdout via `icebox.iceconfig.write_file('/dev/stdout')`.

**Diagram: hlc2asc Parser Class Hierarchy**

```mermaid
classDiagram
  class Main {
    +ic: iceconfig
    +device: str
    +warmboot: bool
    +tiles: dict
    +read(fields)
    +new_block(fields)
    +writeout()
  }
  class Tile {
    +ic: iceconfig
    +x: int
    +y: int
    +data: list
    +db: list
    +bits_lookup: dict
    +buffers: list
    +routings: list
    +bits_set: set
    +bits_cleared: set
    +apply_directive(*fields)
    +set_bits(bits)
    +read(fields)
    +new_block(fields)
  }
  class LogicTile {
    +read(fields)
    +new_block(fields)
  }
  class IOTile {
    +blocks: list
    +read(fields)
  }
  class RAMBTile {
    +power_up: bool
  }
  class RAMTTile {
  }
  Tile <|-- LogicTile
  Tile <|-- IOTile
  Tile <|-- RAMBTile
  Tile <|-- RAMTTile
  Main "1" --> "*" Tile : tiles dict
```

Sources: [icebox/icebox_hlc2asc.py:558-845]()

### `untranslate_netname`

[icebox/icebox_hlc2asc.py:30-279]()

```python
def untranslate_netname(x, y, fw, fh, net)
```

The inverse of `translate_netname`. Given a tile position `(x, y)`, fabric size `(fw, fh)`, and a global HLC net name, it returns the tile-local name expected by the `icebox` tile database. If the input net name does not match any recognized span wire pattern, it is returned unchanged.

The function handles all the same span wire families as `translate_netname`:
- `span4_yY_gG_I` → `sp4_h_r_N` or `sp4_h_l_N` (or `span4_horz_N` at IO tiles)
- `span4_xX_gG_I` → `sp4_v_b_N`, `sp4_v_t_N`, or `sp4_r_v_b_N`
- `span4_bottom_gG_I`, `span4_top_gG_I`, `span4_left_gG_I`, `span4_right_gG_I` → IO tile boundary names
- `span4_topleftN_I`, `span4_bottomrightN_I` → corner wire names
- `span12_*` variants follow the same pattern

Sources: [icebox/icebox_hlc2asc.py:30-279]()

### `revert_to_fabout`

[icebox/icebox_hlc2asc.py:287-294]()

```python
def revert_to_fabout(ic, x, y, net)
```

Called on the destination net of every buffer or routing statement in an IO tile. If `net` is `glb_netwk_N` and the current tile `(x, y)` matches the expected position for that global network (via `ic.gbufin_db()`), the function returns `'fabout'`. This restores the tile-database-compatible name. If the global network exists but the tile is not the right position, a `ParseError` is raised.

Sources: [icebox/icebox_hlc2asc.py:287-294]()

### `logic_expression_to_lut`

[icebox/icebox_hlc2asc.py:381-506]()

```python
def logic_expression_to_lut(s, args)
```

The inverse of `lut_to_logic_expression`. Parses a string logic expression and evaluates it for all `2^N` input combinations to produce a LUT string.

The parser uses a recursive-descent approach with an explicit stack, handling:
- `!` (NOT, prefix)
- `&` (AND)
- `^` (XOR)
- `|` (OR)
- `?` `:` (ternary)
- `(` `)` (grouping)
- `0`, `1` (constants)
- Named arguments matched against the `args` list

The internal representation uses constant integers (`EXPR_AND`, `EXPR_XOR`, `EXPR_OR`, `EXPR_TERN`, `EXPR_NOT`, `EXPR_ZERO`, `EXPR_ONE`) [icebox/icebox_hlc2asc.py:297]() as expression node type tags, with nested lists/tuples forming the expression tree. The `evaluate(expr, args)` function [icebox/icebox_hlc2asc.py:322-369]() recursively evaluates this tree for a given input assignment.

Sources: [icebox/icebox_hlc2asc.py:297-506]()

### `writeout()` Fixup Mechanism

After all tiles are parsed, `Main.writeout()` [icebox/icebox_hlc2asc.py:628-721]() applies three automatic fixups before writing the `.asc`:

1. **IE/REN bit fixup** — Iterates over `ic.ieren_db()`. For each IO block that was declared, sets the appropriate `IE_N` and `REN_N` bits in the corresponding ieren tile. On the `1k` device, all unused ieren entries have `IE` set by default (inverted polarity).

2. **RAMB power-up bit fixup** — For each RAMB tile, sets or clears the `RamConfig.PowerUp` bit based on the `power_up` flag of the `RAMBTile` object and the device type.

3. **Column buffer enablement** — For every buffer or routing in every tile that sources from `glb_netwk_N`, looks up the column buffer driving tile via `ic.colbuf_db()`, creates a tile object for it if not already present, and applies `ColBufCtrl` for the global net.

Sources: [icebox/icebox_hlc2asc.py:628-721]()

---

## Net Name Translation: End-to-End

**Diagram: Roundtrip Net Name Flow**

```mermaid
flowchart LR
  subgraph "ASC Domain"
    T1["tile (3,5): sp4_h_r_12"]
    T2["tile (7,5): sp4_h_l_0"]
  end
  subgraph "HLC Domain"
    G["span4_y5_g5_0\n(global, position-independent)"]
  end
  T1 -- "translate_netname(3,5,12,16,'sp4_h_r_12')" --> G
  T2 -- "translate_netname(7,5,12,16,'sp4_h_l_0')" --> G
  G -- "untranslate_netname(3,5,12,16,'span4_y5_g5_0')" --> T1
  G -- "untranslate_netname(7,5,12,16,'span4_y5_g5_0')" --> T2
```

The same global name `span4_y5_g5_0` is shared by all tile-local names that refer to the same physical span wire. All segments in a connected span group produce the same global name.

Sources: [icebox/icebox_asc2hlc.py:56-211](), [icebox/icebox_hlc2asc.py:30-279]()

---

## LUT ↔ Logic Expression: End-to-End

```mermaid
flowchart LR
  LUT["LUT string\ne.g. '00010000'"] -- "lut_to_logic_expression(['a','b','c'])" --> EX["'a & b & !c'"]
  EX -- "logic_expression_to_lut(['a','b','c'])" --> LUT
```

| Example LUT | Arguments | Resulting Expression |
|---|---|---|
| `0000000000000000` | any | `0` |
| `1111111111111111` | any | `1` |
| `1010101010101010` | `['a','b','c','d']` | `a` |
| `0001000000000000` | `['a','b','c','d']` | `a & b & !c & !d` (approx.) |
| `0110011001100110` | `['a','b','c','d']` | `a ^ b` |
| `0010111000101110` | `['a','b','c']` | `c ? a : (a & b)` (example) |

Sources: [icebox/icebox_asc2hlc.py:238-540](), [icebox/icebox_hlc2asc.py:297-506]()

---

## Test Scripts

Three test scripts in `icebox/` validate the conversion logic independently of any real hardware:

### `tc_logic_xpr.py`

[icebox/tc_logic_xpr.py:22-43]()

Exhaustively tests all 65536 possible 4-input LUT configurations. For each:
1. Calls `lut_to_logic_expression(lut, ('a', 'b', 'c', 'd'))`
2. Calls `logic_expression_to_lut(s, ('a', 'b', 'c', 'd'))` on the result
3. Asserts the LUT string is recovered exactly

This validates that the expression converter and its inverse are a perfect roundtrip for every possible logic function.

### `tc_xlat_netnames.py`

[icebox/tc_xlat_netnames.py:20-65]()

Tests **forward** translation (`translate_netname`) for the `384`, `1k`, and `8k` devices. For each device:
- Groups all span wire segments using `ic.group_segments()`
- Asserts that every segment in a connected group translates to the **same** global name
- Asserts there are **no duplicate** global names across different groups

### `tc_rxlat_netnames.py`

[icebox/tc_rxlat_netnames.py:21-55]()

Tests **backward** translation (`untranslate_netname`) for the `384`, `1k`, and `8k` devices. For each span wire group:
1. Translates the first segment forward to get the global name
2. For every segment `(x, y, net)` in the group, calls `untranslate_netname(x, y, fw, fh, global_name)`
3. Asserts the result equals the original tile-local `net`

**Diagram: Test Coverage Map**

```mermaid
flowchart TD
  TC1["tc_logic_xpr.py"] --> FWD["lut_to_logic_expression\n(asc2hlc)"]
  TC1 --> BWD["logic_expression_to_lut\n(hlc2asc)"]
  TC2["tc_xlat_netnames.py"] --> TN["translate_netname\n(asc2hlc)"]
  TC3["tc_rxlat_netnames.py"] --> UTN["untranslate_netname\n(hlc2asc)"]
  TC3 --> TN
```

Sources: [icebox/tc_logic_xpr.py:1-44](), [icebox/tc_xlat_netnames.py:1-81](), [icebox/tc_rxlat_netnames.py:1-71]()

---

# Page: Chip Database Generation

# Chip Database Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/Makefile](icebox/Makefile)
- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icepack/Makefile](icepack/Makefile)
- [iceprog/Makefile](iceprog/Makefile)

</details>



## Purpose and Scope

This page documents `icebox_chipdb.py`, the script that generates the `chipdb-*.txt` files consumed by place-and-route tools such as `nextpnr-ice40`. These files encode the complete structural description of a given iCE40 device: tile topology, routing net connectivity, configuration bit locations, and special cell declarations. The generator draws exclusively from the `icebox.py` and `iceboxdb.py` libraries — no binary bitstreams are read at generation time.

For background on the `iceconfig` class and the databases it exposes, see [2.2.1](#2.2.1). For how `iceboxdb.py` was originally produced from fuzzing, see [4.3](#4.3). For how `icetime` reads and uses the resulting `chipdb-*.txt` files, see [2.3](#2.3).

---

## Build System Integration

The `icebox/Makefile` defines one Make target per supported device. Each target invokes `icebox_chipdb.py` with a device-select flag, captures output to a `.new` file, and atomically renames it.

[icebox/Makefile:9-33]()

| Make Target | Flag | Output File |
|---|---|---|
| `chipdb-1k.txt` | *(default)* | `chipdb-1k.txt` |
| `chipdb-384.txt` | `-3` | `chipdb-384.txt` |
| `chipdb-5k.txt` | `-5` | `chipdb-5k.txt` |
| `chipdb-lm4k.txt` | `-4` | `chipdb-lm4k.txt` |
| `chipdb-u4k.txt` | `-u` | `chipdb-u4k.txt` |
| `chipdb-8k.txt` | `-8` | `chipdb-8k.txt` |

All six targets depend on `icebox.py`, `iceboxdb.py`, and `icebox_chipdb.py`. Any change to those files triggers regeneration of all chipdb files.

The chipdb files are installed to `$(PREFIX)/share/$(PROGRAM_PREFIX)icebox/` by the `install` target.

[icebox/Makefile:44-56]()

Sources: `icebox/Makefile`

---

## Command-Line Usage

```
icebox_chipdb.py [options]

  -3    create chipdb for 384 device
  -5    create chipdb for 5k device
  -8    create chipdb for 8k device
  -4    create chipdb for lm4k device
  -u    create chipdb for u4k device
  (none) create chipdb for 1k device (default)
```

[icebox/icebox_chipdb.py:27-46]()

The script unconditionally writes to `stdout`. The Makefile redirects this output to the destination file.

At most one device flag should be set at a time. The flags map directly to `iceconfig.setup_empty_*` calls:

[icebox/icebox_chipdb.py:67-79]()

---

## Data Flow

**Data flow from sources to chipdb output:**

```mermaid
graph TD
    iceboxdb["iceboxdb.py\n(raw tile config strings)"]
    icebox["icebox.py\niceconfig class"]
    chipdb_script["icebox_chipdb.py"]
    output["chipdb-*.txt"]

    iceboxdb --> icebox
    icebox --> chipdb_script
    chipdb_script --> output
```

The `icebox_chipdb.py` script creates a single `iceconfig` instance, calls `setup_empty_<device>()`, and then queries the instance for every category of data:

| Data Category | `iceconfig` Method / Attribute |
|---|---|
| Tile grid dimensions | `ic.max_x`, `ic.max_y` |
| Tile dictionaries | `ic.io_tiles`, `ic.logic_tiles`, `ic.ramb_tiles`, `ic.ramt_tiles`, `ic.dsp_tiles[0..3]`, `ic.ipcon_tiles` |
| Per-tile config DB | `ic.tile_db(x, y)` |
| Package pin locations | `icebox.pinloc_db` |
| Global buffer inputs | `ic.gbufin_db()` |
| Pad-in to PIO mapping | `ic.padin_pio_db()` |
| IO latch tiles | `ic.iolatch_db()` |
| IeRen block mapping | `ic.ieren_db()` |
| Column buffer layout | `ic.colbuf_db()` |
| Extra bits | `ic.extra_bits_db()` |
| Warmboot cell info | `icebox.warmbootinfo_db` |
| PLL cell info | `icebox.pllinfo_db`, `icebox.noplls_db` |
| DSP net mapping | `ic.get_dsp_nets_db(x, y)` |
| DSP config bits | `ic.get_dsp_config_db(x, y)` |
| Hard IP extra cells | `icebox.extra_cells_db` |
| SPRAM cells | `icebox.spram_db` |
| Routing net groups | `ic.group_segments(all_tiles, connect_gb=False)` |

Sources: `icebox/icebox_chipdb.py`, `icebox/icebox.py`

---

## Output File Format

The chipdb file is a plain-text file with directives introduced by lines beginning with `.`. The file header contains a quick reference of all section types as a comment block.

[icebox/icebox_chipdb.py:90-204]()

**Structure of a chipdb file:**

```mermaid
graph TD
    A[".device declaration"] --> B[".pins sections (per package)"]
    B --> C[".gbufin"]
    C --> D[".gbufpin"]
    D --> E[".iolatch"]
    E --> F[".ieren"]
    F --> G[".colbuf"]
    G --> H["Tile location declarations\n(.io_tile .logic_tile .ramb_tile\n.ramt_tile .dsp0-3_tile .ipcon_tile)"]
    H --> I["Tile bit declarations\n(.*_tile_bits)"]
    I --> J[".extra_cell declarations\n(WARMBOOT, PLL, MAC16, SPRAM, SB_I2C, ...)"]
    J --> K[".extra_bits"]
    K --> L[".net declarations"]
    L --> M[".buffer and .routing declarations"]
```

### Section Reference

| Section | Syntax | Description |
|---|---|---|
| `.device` | `.device DEVICE WIDTH HEIGHT NUM_NETS` | Device type and grid dimensions, net count |
| `.pins` | `.pins PACKAGE` followed by `PIN_NUM TILE_X TILE_Y PIO_NUM` per line | Package pin to IO tile and block |
| `.gbufin` | `TILE_X TILE_Y GLB_NUM` per line | IO tile that drives a global network via `fabout` |
| `.gbufpin` | `TILE_X TILE_Y PIO_NUM GLB_NUM` per line | IO tile that drives a global network via pad |
| `.iolatch` | `TILE_X TILE_Y` per line | IO tiles driving the bank latch via `fabout` |
| `.ieren` | `PIO_TILE_X PIO_TILE_Y PIO_NUM IEREN_TILE_X IEREN_TILE_Y IEREN_NUM` | IO block to IeRen block association |
| `.colbuf` | `SRC_X SRC_Y DST_X DST_Y` per line | Column buffer source/destination positions |
| `.*_tile X Y` | `.io_tile`, `.logic_tile`, etc. | Declares existence of a tile at coordinates |
| `.*_tile_bits COLS ROWS` | Followed by `FUNCTION CONFIG_BIT_NAMES...` per line | Non-routing configuration bits for tile type |
| `.extra_cell X Y <type>` | Followed by `KEY VALUE...` per line | Special cells: `WARMBOOT`, `PLL`, `MAC16`, `SPRAM`, `SB_I2C`, `SB_SPI`, `SB_RGBA_DRV`, etc. |
| `.extra_bits` | `FUNCTION BANK_NUM ADDR_X ADDR_Y` per line | Non-routing global configuration bits |
| `.net N` | Followed by `X Y name` per line | A routing net and all its tile-local names |
| `.buffer X Y DST_NET BITS` | Followed by `BIT_PATTERN SRC_NET` per line | A buffered mux in the specified tile |
| `.routing X Y DST_NET BITS` | Followed by `BIT_PATTERN SRC_NET` per line | A pass-gate routing switch in the specified tile |

Sources: `icebox/icebox_chipdb.py:90-204`

---

## Net Group Computation

The net index (`NUM_NETS` in the `.device` line, and all `.net N` sections) is derived by computing routing connectivity groups across the entire device.

[icebox/icebox_chipdb.py:206-208]()

The call is:

```python
all_group_segments = ic.group_segments(all_tiles, connect_gb=False)
```

`group_segments` is defined on the `iceconfig` class in `icebox.py`. It traces all routing and buffer connections declared in tile databases, unions connected segments into groups (using a seed-and-flood algorithm), and returns a set of frozensets. Each frozenset is one logical net containing all `(x, y, netname)` segments that are physically connected.

[icebox/icebox.py:798-895]()

The `connect_gb=False` argument means global network connections are not merged across tiles during this phase — global nets still appear as individual segments per tile in the `.net` sections, rather than being collapsed into one super-net.

**Net group computation and output:**

```mermaid
flowchart LR
    all_tiles["all_tiles\n(set of (x,y))"]
    group_segments["iceconfig.group_segments\nall_tiles, connect_gb=False"]
    all_group_segments["all_group_segments\nset of frozensets of (x,y,netname)"]
    seg_to_net["seg_to_net\ndict: (x,y,netname) -> int"]
    net_to_segs["net_to_segs\nlist: int -> frozenset"]
    dot_net[".net N sections"]
    dot_buf[".buffer / .routing sections"]

    all_tiles --> group_segments
    group_segments --> all_group_segments
    all_group_segments --> seg_to_net
    all_group_segments --> net_to_segs
    net_to_segs --> dot_net
    seg_to_net --> dot_buf
```

Each segment group is assigned an index by its position in `net_to_segs`. The `seg_to_net` dict is used when emitting `.buffer` and `.routing` sections to look up the integer net index for any named segment.

[icebox/icebox_chipdb.py:365-397]()

Sources: `icebox/icebox_chipdb.py:206-373`, `icebox/icebox.py:798-895`

---

## Tile Non-Routing Bits

The function `print_tile_nonrouting_bits` [icebox/icebox_chipdb.py:271-291]() emits a `.*_tile_bits` section for a given tile type. It:

1. Picks a representative tile of that type.
2. Determines its CRAM dimensions (`len(tile[0])` columns, `len(tile)` rows).
3. Iterates `ic.tile_db(x, y)` for all entries that are not `routing` or `buffer`.
4. Groups each remaining entry under a function key formed by joining its fields with `.` (e.g. `LC_0.LUT_INIT_0`, `IOB_0.PINTYPE_0`).
5. Outputs each function key followed by its config bit names.

[icebox/icebox_chipdb.py:271-302]()

This is called for `logic`, `io`, `ramb`, `ramt` tile types (always), and for `dsp0`–`dsp3` and `ipcon` tile types when the device is an Ultra/UltraPlus variant (i.e., `ic.is_ultra()` returns `True`).

---

## Extra Cell Sections

Three categories of extra cells are emitted after tile bit declarations:

**WARMBOOT:**  
Always one WARMBOOT cell. Its location depends on whether the device is Ultra (`ic.is_ultra()`): Ultra devices place it at `(max_x, 0)`, others at `(0, 0)`.

[icebox/icebox_chipdb.py:303-309]()

**PLL:**  
One `.extra_cell` per PLL, sourced from `icebox.pllinfo_db`. The `ic.pll_list()` method returns the PLL identifiers for the device (e.g., `["1k"]`, `["8k_0", "8k_1"]`). Packages where the PLL is not available are listed as `LOCKED <pkg>` lines.

[icebox/icebox_chipdb.py:311-323]()

**MAC16 (DSP):**  
One `.extra_cell X Y 0 MAC16` per DSP block (identified by entries in `ic.dsp_tiles[0]`). Net and config data come from `ic.get_dsp_nets_db(x, y)` and `ic.get_dsp_config_db(x, y)`.

[icebox/icebox_chipdb.py:325-335]()

**Hard IP and SPRAM (UltraPlus only):**  
Cells from `icebox.extra_cells_db[ic.device]` (covers `SB_I2C`, `SB_SPI`, `SB_LEDDA_IP`, `SB_HFOSC`, `SB_LFOSC`, `SB_RGBA_DRV`, `SB_FILTER_50NS`) and `icebox.spram_db[ic.device]` (covers `SB_SPRAM256KA`).

[icebox/icebox_chipdb.py:337-355]()

Sources: `icebox/icebox_chipdb.py:303-355`, `icebox/icebox.py:264-278`

---

## Buffer and Routing Section Generation

After all `.net` sections, the script iterates every tile and emits `.buffer` and `.routing` sections. For each tile, it:

1. Reads `ic.tile_db(idx[0], idx[1])` for all entries of type `buffer` or `routing`.
2. Filters for entries where both the source and destination net names are present in the tile (via `ic.tile_has_net`).
3. Groups entries by their canonical bit tuple (entry type + sorted bit names with `!`-prefixes stripped).
4. For each group, identifies the shared destination net index from `seg_to_net`.
5. For each entry in the group, computes a binary pattern string (which bits are active vs. inactive) and looks up the source net index.

[icebox/icebox_chipdb.py:375-397]()

The resulting output for a buffer looks like:

```
.buffer 5 4 312 B3[2],B4[2]
10 208
01 277
```

This declares a buffer in tile (5,4) driving net 312, controlled by bits `B3[2]` and `B4[2]`, where pattern `10` selects source net 208 and pattern `01` selects source net 277.

Sources: `icebox/icebox_chipdb.py:375-397`, `icebox/icebox.py:421-455`

---

# Page: icetime Timing Analyzer

# icetime Timing Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/.gitignore](icebox/.gitignore)
- [icefuzz/.gitignore](icefuzz/.gitignore)
- [icefuzz/cached_io.txt](icefuzz/cached_io.txt)
- [icefuzz/cached_ramt.txt](icefuzz/cached_ramt.txt)
- [icefuzz/cached_ramt_8k.txt](icefuzz/cached_ramt_8k.txt)
- [icefuzz/pinloc/.gitignore](icefuzz/pinloc/.gitignore)
- [icefuzz/timings.py](icefuzz/timings.py)
- [icefuzz/timings_loop.sh](icefuzz/timings_loop.sh)
- [icefuzz/timings_up5k.txt](icefuzz/timings_up5k.txt)
- [icefuzz/tmedges.txt](icefuzz/tmedges.txt)
- [icefuzz/tmedges.ys](icefuzz/tmedges.ys)
- [icetime/.gitignore](icetime/.gitignore)
- [icetime/Makefile](icetime/Makefile)
- [icetime/cells.v](icetime/cells.v)
- [icetime/icetime.cc](icetime/icetime.cc)
- [icetime/iceutil.cc](icetime/iceutil.cc)
- [icetime/mktest.py](icetime/mktest.py)
- [icetime/show.sh](icetime/show.sh)
- [icetime/timings.py](icetime/timings.py)

</details>



icetime is the static timing analysis tool in the IceStorm suite. Given a placed-and-routed `.asc` bitstream and a `chipdb-*.txt` chip database, it reconstructs the post-route netlist, traverses all combinational paths between registered endpoints, and reports the critical path delay and the corresponding maximum clock frequency. For documentation of the `.asc` format see [3.2](#3.2), and for the chip database generation pipeline see [2.2.4](#2.2.4).

---

## Inputs and Outputs

icetime reads three categories of input and can produce up to three categories of output.

| Input | Flag | Description |
|---|---|---|
| `.asc` bitstream | positional | Tile types and configuration bits for the placed design |
| `chipdb-*.txt` | auto-located or `-c` | Routing graph, net segments, buffer/mux config bits |
| `.pcf` constraint file | `-p` | Maps pin numbers to logical net names for report labeling |

| Output | Flag | Description |
|---|---|---|
| Timing report | `-r <file>` or stdout | Human-readable critical path report |
| Verilog netlist | `-o <file>` | Internal routing netlist (for equivalence checking) |
| JSON path data | `-j <file>` | Machine-readable path data |

**Supported device types** (passed via `-d`):

| `-d` argument | Aliases handled |
|---|---|
| `lp384` | — |
| `lp1k` | — |
| `lp8k` | `lp4k` |
| `hx1k` | — |
| `hx8k` | `hx4k` |
| `up5k` | `up3k` |
| `u4k` | `u1k`, `u2k` |

Sources: [icetime/icetime.cc:769-796](), [icetime/Makefile:11](), [icetime/Makefile:53-63]()

---

## Build-time Timing Database Generation

Each supported device has its timing data compiled directly into the `icetime` binary as a C++ function. The Makefile rule that produces these is:

```
timings-%.cc: timings.py ../icefuzz/timings_%.txt
    $(PYTHON3) timings.py $* > $@
```

The script `icetime/timings.py` reads `icefuzz/timings_<chip>.txt` and emits a function named `get_delay_<chip>(cell_type, in_port, out_port)`. For each `IOPATH` record it takes the maximum across all six `min:typ:max` values (rising and falling) and converts from picoseconds to nanoseconds. For each `SETUP` record it similarly takes the maximum and emits a branch gated on `out_port == "*setup*"`. Clock-edge entries (`posedge:` / `negedge:`) are normalized to the special sentinel `"*clkedge*"`.

**Diagram: Timing database pipeline**

```mermaid
flowchart LR
  SDF["iCEcube2 .sdf files"]
  FUZZ["icefuzz/timings.py"]
  TXT["icefuzz/timings_hx1k.txt\n(CELL / IOPATH / SETUP records)"]
  GEN["icetime/timings.py"]
  CC["timings-hx1k.cc\nget_delay_hx1k()"]
  BIN["icetime binary"]

  SDF --> FUZZ --> TXT --> GEN --> CC --> BIN
```

Sources: [icetime/Makefile:34-37](), [icetime/timings.py:1-61](), [icefuzz/timings.py:131-203](), [icefuzz/timings_up5k.txt:1-110]()

---

## Startup and Input Parsing

At startup icetime calls three functions in sequence before any analysis:

### `read_config()`

[icetime/icetime.cc:249-334]()

Parses the `.asc` file line by line. Directive lines beginning with `.` set the current tile coordinates and type (`io`, `logic`, `ramb`, `ramt`, `dsp0`–`dsp3`, `ipcon`). Subsequent bit rows are stored in the four-dimensional array `config_bits[tile_x][tile_y][bit_row][bit_col]`. `.sym` directives populate `net_symbols`, which maps numeric net IDs to user-visible signal names for annotating the report.

### `read_chipdb()`

[icetime/icetime.cc:336-607]()

Parses the `chipdb-*.txt` for the target device. The parser is mode-driven: the current section is tracked in a local `mode` string that changes on each `.`-prefixed directive line.

| chipdb section | Action |
|---|---|
| `.net` | Populates `net_to_segments` and `segments` |
| `.buffer` | Reads config bits, checks against `config_bits`, adds active buffers to `net_buffers`/`net_rbuffers` |
| `.routing` | Same as `.buffer` but for bidirectional routing muxes (`net_routing`) |
| `.pins` | Builds `pin_pos` map from pin name to tile position |
| `.gbufin` | Synthesizes extra buffer edges from `fabout` nets to `glb_netwk_*` nets |
| `.*_tile_bits` | Populates per-tile-type bit descriptors used when building the netlist |
| `.extra_cell` | Records UltraPlus hard-IP cell locations in `extra_cells` |

After parsing, unused nets are pruned and two lookup indexes are constructed: `x_y_net_segment` and `x_y_name_net`.

### `read_pcf()`

[icetime/icetime.cc:203-247]()

Parses `set_io` directives from the `.pcf` file into `pin_names[pin_number] = signal_name`. Only the two positional arguments of `set_io` are recorded; flags like `--warn-no-port`, `-pullup`, and `-pullup_resistor` are skipped. This information is used during report generation to substitute readable names for `net_*` identifiers.

Sources: [icetime/icetime.cc:203-334](), [icetime/icetime.cc:336-607]()

---

## Netlist Construction

After reading inputs, icetime walks the active routing graph to build a flat Verilog-style netlist in three global maps:

- `netlist_cell_ports[cell_name][port_name]` → net name string
- `netlist_cell_params[cell_name][param_name]` → parameter string
- `netlist_cell_types[cell_name]` → cell type string

Each tile type is processed by a dedicated function. Logic tile processing creates `LogicCell40` cells (one per active logic cell in a tile), IO tile processing creates `PRE_IO` cells, RAM tile processing creates `SB_RAM40_4K` cells, and UltraPlus tiles create `SB_MAC16`, `SB_SPRAM256KA`, and IPConnect cells.

Routing primitives (`Span4Mux_h*`, `Span12Mux_v*`, `LocalMux`, `InMux`, `GlobalMux`, `ICE_GB`, etc.) are also instantiated as cells so that their propagation delays can be accounted for in path computation.

**Diagram: Netlist cell type hierarchy and timing dispatch**

```mermaid
flowchart TD
  subgraph "Routing primitives (zero or small delay)"
    SP4H["Span4Mux_h0..h4"]
    SP4V["Span4Mux_v0..v4"]
    SP12H["Span12Mux_h0..h12"]
    SP12V["Span12Mux_v0..v12"]
    INMUX["InMux"]
    LMUX["LocalMux"]
    GMUX["GlobalMux"]
    GB["ICE_GB"]
    INTRCN["INTERCONN (0 delay)"]
  end

  subgraph "Primitive cells (registered endpoints)"
    LC40["LogicCell40"]
    PREIO["PRE_IO"]
    RAM["SB_RAM40_4K"]
    SPRAM["SB_SPRAM256KA"]
    DSP["SB_MAC16_*"]
  end

  GD["get_delay(cell_type, in_port, out_port)"]
  DISP["device_type dispatch"]
  D_LP384["get_delay_lp384()"]
  D_LP1K["get_delay_lp1k()"]
  D_HX1K["get_delay_hx1k()"]
  D_HX8K["get_delay_hx8k()"]
  D_UP5K["get_delay_up5k()"]
  D_U4K["get_delay_u4k()"]

  LC40 --> GD
  PREIO --> GD
  SP4H --> GD
  INMUX --> GD
  GD --> DISP
  DISP --> D_LP384
  DISP --> D_LP1K
  DISP --> D_HX1K
  DISP --> D_HX8K
  DISP --> D_UP5K
  DISP --> D_U4K
```

Sources: [icetime/icetime.cc:637-796](), [icetime/icetime.cc:120-134]()

---

## Delay Lookup

### `get_delay()`

[icetime/icetime.cc:769-796]()

The central delay lookup function. It takes three strings: `cell_type`, `in_port`, and `out_port`. Two special sentinel values are used instead of real port names:

| Sentinel | Meaning |
|---|---|
| `"*clkedge*"` | Clock-to-output delay from a registered cell (used as `in_port`) |
| `"*setup*"` | Setup time constraint at a registered input (used as `out_port`) |

`get_delay()` dispatches to a device-specific function based on the global `device_type` string. `INTERCONN` cells always return 0.

### Device-specific functions

Each `get_delay_<chip>()` function is auto-generated by `icetime/timings.py` from the corresponding `icefuzz/timings_<chip>.txt` file. The generated functions consist of a chain of `if` statements matching `(cell_type, in_port, out_port)` triples and returning the delay in nanoseconds.

For `SB_MAC16_*` variants, the timing specification is incomplete (not every input affects every output bit). The generated code returns `0.0` for any non-clock-edge / non-setup query that lacks an explicit entry rather than erroring out.

### `get_inports()`

[icetime/icetime.cc:637-759]()

Returns the set of input port names for a given cell type. This is used by the path traversal to know which inbound nets of a driving cell to consider. The map is initialized on the first call and covers all supported cell types. For `SB_MAC16_*` variants, the prefix is normalized to `"SB_MAC16"` before lookup.

Sources: [icetime/icetime.cc:637-796](), [icetime/timings.py:11-52]()

---

## TimingAnalysis: Path Traversal

[icetime/icetime.cc:798-1142]()

The `TimingAnalysis` struct performs all analysis. It is constructed once and its constructor immediately runs the full analysis.

### Data members

| Member | Type | Purpose |
|---|---|---|
| `net_driver` | `map<string, pair<string,string>>` | Maps each net to the `(cell, port)` that drives it |
| `net_max_setup` | `map<string, tuple<double,string,string>>` | Worst-case setup time at each net |
| `net_max_path_parent` | `map<string, tuple<...>>` | Tracks the upstream parent net and edge details for backtracing |
| `net_max_path_delay` | `map<string, double>` | Memoization cache for computed path delays |
| `global_max_path_net` | `string` | Net with the globally worst `path_delay + setup_time` |
| `global_max_path_delay` | `double` | The worst-case total delay in nanoseconds |
| `interior_timing` | `bool` | When true, restricts endpoints to register-to-register paths |
| `interior_nets` | `set<string>` | Nets that are sinks of non-IO registers (used with `interior_timing`) |

### Constructor

The constructor scans `netlist_cell_ports` to populate `net_driver` and `net_max_setup`. For every cell port that is an input port (per `get_inports()`), the setup time at that net is updated if larger than any previously seen. For every cell port that is an output port, the net is added to `net_driver`.

After populating the driver and setup maps, the constructor iterates over all nets and calls `calc_net_max_path_delay()` to find the worst total delay (path + setup).

### `calc_net_max_path_delay()`

[icetime/icetime.cc:816-886]()

A recursive function with memoization. For a given net `n`:

1. If `net_max_path_delay[n]` is already populated, return it.
2. If `n` has no driver, return 0.
3. If the driver cell output `is_primary()` (i.e., is a registered output):
   - Return `get_delay(driver_type, "*clkedge*", driver_port) + GLOBAL_CLK_DIST_JITTER`
   - `GLOBAL_CLK_DIST_JITTER` is 0.1 ns, a fixed adder for clock distribution skew.
4. Otherwise, for each input port of the driving cell:
   - Skip clock ports (`clk`, `INPUTCLK`, `OUTPUTCLK`, `PADIN`).
   - For `LogicCell40` LUT outputs, skip ports not set in `lc_lut_in_mask` (inputs that are constant or unused).
   - Recursively call `calc_net_max_path_delay()` on the upstream net.
   - Add `get_delay(driver_type, inport, driver_port)`.
   - Track the maximum; update `net_max_path_parent[n]` for backtrace.

**Diagram: `calc_net_max_path_delay` traversal**

```mermaid
flowchart TD
  START["calc_net_max_path_delay(net)"]
  CACHED{"net_max_path_delay\ncached?"}
  RETURN_CACHED["return cached value"]
  NO_DRIVER{"net_driver\nexists?"}
  RETURN_ZERO["return 0"]
  IS_PRIMARY{"is_primary(\ncell, port)?"}
  CLK_DELAY["return get_delay('*clkedge*', port)\n+ GLOBAL_CLK_DIST_JITTER (0.1 ns)"]
  FOR_INPORTS["for each inport in get_inports(cell_type)"]
  SKIP_CLK{"skip clk /\nLUT mask\nfilter?"}
  RECURSE["calc_net_max_path_delay(upstream_net)"]
  ADD_DELAY["+ get_delay(cell_type, inport, outport)"]
  TRACK_MAX["update net_max_path_parent if max"]
  MEMOIZE["net_max_path_delay[net] = max_delay"]

  START --> CACHED
  CACHED -- yes --> RETURN_CACHED
  CACHED -- no --> NO_DRIVER
  NO_DRIVER -- no --> RETURN_ZERO
  NO_DRIVER -- yes --> IS_PRIMARY
  IS_PRIMARY -- yes --> CLK_DELAY
  IS_PRIMARY -- no --> FOR_INPORTS
  FOR_INPORTS --> SKIP_CLK
  SKIP_CLK -- skip --> FOR_INPORTS
  SKIP_CLK -- process --> RECURSE
  RECURSE --> ADD_DELAY
  ADD_DELAY --> TRACK_MAX
  TRACK_MAX --> FOR_INPORTS
  FOR_INPORTS -- done --> MEMOIZE
```

Sources: [icetime/icetime.cc:816-886](), [icetime/icetime.cc:44-45]()

### `is_primary()`

[icetime/icetime.cc:609-635]()

Determines whether a cell output is a registered timing endpoint. Registered endpoints terminate path traversal (their clock-to-output delay is the path origin). The rules are:

| Cell type | Condition |
|---|---|
| `SB_RAM40_4K` | Always primary |
| `LogicCell40` (port `lcout`) | `SEQ_MODE[3] == '1'` (DFF enabled) |
| `PRE_IO` | Always primary |
| `SB_SPRAM256KA` | Always primary |
| `SB_MAC16_*` | Primary unless a `_BYPASS` combinational variant |

### LUT input mask (`lc_lut_in_mask`)

For `LogicCell40` cells driving `lcout` or `ltout`, the 4-bit field `lc_lut_in_mask` records which of the four LUT inputs (`in0`–`in3`) actually appear in the LUT truth table. Inputs absent from the truth table are skipped during path traversal. This avoids pessimistic paths through unused LUT inputs.

Sources: [icetime/icetime.cc:609-635](), [icetime/icetime.cc:844-861]()

---

## Report Generation

### `TimingAnalysis::report()`

[icetime/icetime.cc:949-1141]()

After analysis, `report()` is called (with no argument for the critical path, or with a net name to report a specific path). It backtraces from `global_max_path_net` through `net_max_path_parent` to reconstruct the path from source to sink in reverse, then prints the path in chronological order.

Each path entry is printed as:

```
  <cumulative_delay> ns  <net_name> (<symbol_if_available>)
          <cell_name> (<cell_type>) <in_port> -> <out_port>: <cell_delay> ns
```

At the end of the report:

```
Total number of logic levels: N
Total path delay: X.XX ns (Y.YY MHz)
```

- **Logic levels** counts only `LogicCell40` stages on the path.
- **Maximum frequency** is `1000.0 / total_delay_ns` MHz.
- If `net_symbols` (from `.sym` lines in the `.asc`) maps net IDs to user names, those are shown in parentheses.
- **Resolvable net names**: if any net on the path resolves to a symbol, a separate section prints the time range over which each symbol is active.

The report is written to `frpt` (the report file handle). If JSON output is enabled (`fjson`), a parallel JSON representation is also written with per-hop objects containing `hwnet`, `cell`, `cell_type`, `cell_in_port`, `cell_out_port`, and `delay_ns` fields.

Sources: [icetime/icetime.cc:949-1141]()

---

## Global Clock Distribution Jitter

[icetime/icetime.cc:44-45]()

```c
#define GLOBAL_CLK_DIST_JITTER 0.1
```

When a path starts from a registered output (i.e., `is_primary()` returns true), the constant `GLOBAL_CLK_DIST_JITTER` of 0.1 ns is added to the clock-to-output delay. This is a conservative estimate of the worst-case clock distribution skew across the iCE40 routing fabric and is not derived from measured silicon data. It applies to all device variants uniformly.

Sources: [icetime/icetime.cc:44-45](), [icetime/icetime.cc:831-836]()

---

## Interior Timing Mode

[icetime/icetime.cc:813-814](), [icetime/icetime.cc:901-947]()

The `TimingAnalysis` constructor accepts a boolean `interior_timing`. When `true`:

- Only paths that begin and end at flip-flops within the fabric are analyzed (register-to-register paths).
- Paths that originate at or terminate at `PRE_IO` cells are excluded.
- `mark_interior()` is called for nets that are inputs to non-IO flip-flops, populating `interior_nets`. Only nets in `interior_nets` are considered as candidate endpoints in the global maximum search.

This mode is used when the `-t` (timing only, no IO) flag is passed on the command line.

Sources: [icetime/icetime.cc:813-947]()

---

## Chipdb Lookup: `find_chipdb()`

[icetime/iceutil.cc:144-182]()

The `find_chipdb()` function in `iceutil.cc` searches for `chipdb-<device>.txt` in a priority-ordered list of locations:

1. `~/share/<CHIPDB_SUBDIR>/chipdb-<device>.txt` (if `PREFIX` starts with `~/`)
2. `<PREFIX>/share/<CHIPDB_SUBDIR>/chipdb-<device>.txt`
3. `<binary_dir>/../share/<CHIPDB_SUBDIR>/chipdb-<device>.txt`

`CHIPDB_SUBDIR` and `PREFIX` are baked in at compile time via the Makefile flags `-DPREFIX='"..."' -DCHIPDB_SUBDIR='"..."'`. The function uses platform-specific code (`/proc/self/exe` on Linux, `_NSGetExecutablePath` on macOS, `GetModuleFileName` on Windows) to locate the binary directory for the relative path search.

Sources: [icetime/iceutil.cc:144-182](), [icetime/Makefile:3]()

---

## Data Flow Summary

**Diagram: icetime internal data flow**

```mermaid
flowchart TD
  ASC[".asc file"]
  PCF[".pcf file"]
  CHIPDB["chipdb-N.txt"]

  RC["read_config()\n→ config_bits\n→ config_tile_type\n→ net_symbols"]
  RP["read_pcf()\n→ pin_names"]
  RCH["read_chipdb()\n→ net_to_segments\n→ net_buffers / net_rbuffers\n→ net_routing\n→ segments\n→ x_y_name_net"]

  NB["netlist build\n→ netlist_cell_ports\n→ netlist_cell_types\n→ lc_lut_in_mask"]

  TA["TimingAnalysis(interior)\n→ net_driver\n→ net_max_setup\n→ net_max_path_delay\n→ net_max_path_parent\n→ global_max_path_net"]

  GD["get_delay(cell_type, in_port, out_port)\nvia get_delay_hx1k() etc."]

  RPT["report()\n→ .rpt timing report\n→ .json path data\n→ Max frequency (MHz)"]

  ASC --> RC
  PCF --> RP
  CHIPDB --> RCH
  RC --> NB
  RCH --> NB
  NB --> TA
  RP --> RPT
  TA --> RPT
  GD --> TA
```

Sources: [icetime/icetime.cc:1-1142](), [icetime/iceutil.cc:144-182]()

---

# Page: iceprog Flash Programmer

# iceprog Flash Programmer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/Makefile](icebox/Makefile)
- [icepack/Makefile](icepack/Makefile)
- [iceprog/Makefile](iceprog/Makefile)
- [iceprog/iceprog.c](iceprog/iceprog.c)
- [iceprog/mpsse.c](iceprog/mpsse.c)
- [iceprog/mpsse.h](iceprog/mpsse.h)

</details>



`iceprog` is the hardware programming utility for iCE40 FPGAs. It transfers binary bitstreams (`.bin` files, as produced by `icepack`) to either the SPI configuration flash or directly to the FPGA's configuration SRAM, using an FTDI USB-to-MPSSE bridge chip (typically the FT2232H found on the iCEstick and HX8K breakout board).

This page documents the internals of `iceprog`: the MPSSE communication layer, SPI flash protocol operations, GPIO signal handling, and all command-line flags. For background on the `.bin` binary bitstream format that iceprog consumes, see [3.1](#3.1). For the full design flow placing iceprog in context, see [1.2](#1.2).

---

## Architecture Overview

`iceprog` is a single C binary composed of two source files:

| File | Role |
|------|------|
| `iceprog/mpsse.c` | Low-level FTDI MPSSE driver (USB, SPI, GPIO) |
| `iceprog/iceprog.c` | Flash/SRAM protocol logic and `main()` |

It depends on **libftdi** (either `libftdi1` or `libftdi`), detected at build time via `pkg-config` in `iceprog/Makefile`.

**Architecture diagram: source-to-hardware call stack**

```mermaid
graph TD
    main["main()\niceprog.c"]

    subgraph FlashOps["Flash Operations (iceprog.c)"]
        flash_read_id["flash_read_id()"]
        flash_prog["flash_prog()"]
        flash_read["flash_read()"]
        flash_wait["flash_wait()"]
        flash_bulk_erase["flash_bulk_erase()"]
        flash_4kB["flash_4kB_sector_erase()"]
        flash_64kB["flash_64kB_sector_erase()"]
        flash_write_enable["flash_write_enable()"]
        flash_disable_protection["flash_disable_protection()"]
    end

    subgraph GPIOOps["GPIO Control (iceprog.c)"]
        set_cs_creset["set_cs_creset()"]
        get_cdone["get_cdone()"]
    end

    subgraph MPSSELayer["MPSSE Layer (mpsse.c)"]
        mpsse_init["mpsse_init()"]
        mpsse_send_spi["mpsse_send_spi()"]
        mpsse_xfer_spi["mpsse_xfer_spi()"]
        mpsse_set_gpio["mpsse_set_gpio()"]
        mpsse_readb_low["mpsse_readb_low()"]
        mpsse_send_dummy_bytes["mpsse_send_dummy_bytes()"]
        mpsse_send_dummy_bit["mpsse_send_dummy_bit()"]
        mpsse_close["mpsse_close()"]
    end

    libftdi["libftdi\n(OS USB driver)"]
    hw["FT2232H / FT232H\nUSB-to-SPI bridge"]

    main --> FlashOps
    main --> GPIOOps
    main --> mpsse_init
    main --> mpsse_close
    FlashOps --> mpsse_send_spi
    FlashOps --> mpsse_xfer_spi
    GPIOOps --> mpsse_set_gpio
    GPIOOps --> mpsse_readb_low
    MPSSELayer --> libftdi
    libftdi --> hw
```

Sources: [iceprog/iceprog.c:1-50](), [iceprog/mpsse.c:1-40](), [iceprog/mpsse.h:1-40](), [iceprog/Makefile:1-32]()

---

## MPSSE Interface Layer

The MPSSE (Multi-Protocol Synchronous Serial Engine) is a hardware mode of FTDI chips that allows direct SPI/I2C/JTAG generation from USB. `mpsse.c` abstracts the raw libftdi calls into reusable primitives used by `iceprog.c`.

### GPIO Pin Mapping

The standard iCE40 development board wiring uses the low byte (`ADBUS`) of the FTDI interface:

| FTDI Pin | Signal | Mode |
|----------|--------|------|
| xDBUS0 | SCK | MPSSE (hardware clocked) |
| xDBUS1 | MOSI | MPSSE (hardware clocked) |
| xDBUS2 | MISO | MPSSE (hardware clocked) |
| xDBUS3 | (unused) | — |
| xDBUS4 (GPIOL0) | CS (active low) | GPIO output |
| xDBUS5 | (unused) | — |
| xDBUS6 (GPIOL2) | CDONE | GPIO input |
| xDBUS7 (GPIOL3) | CRESET (active low) | GPIO output |

Sources: [iceprog/mpsse.c:39-50]()

### `mpsse_init()`

[iceprog/mpsse.c:273-355]()

`mpsse_init(int ifnum, const char *devstr, bool slow_clock)` performs the complete FTDI setup sequence:

1. Selects interface A–D based on `ifnum`.
2. Opens the USB device. Without `devstr`, tries vendor `0x0403` / product `0x6010` (FT2232H), then `0x6014` (FT232H).
3. Resets the device and purges USB buffers.
4. Saves and sets the latency timer to 1 ms (fastest USB polling).
5. Enters `BITMODE_MPSSE` with all pins as output.
6. Enables clock divide-by-5 (`MC_TCK_D5`), then sets the SPI clock:
   - Normal: divisor 0 → **6 MHz**
   - Slow (`-s`): divisor 119 → **50 kHz**

### SPI Transfer Functions

| Function | Direction | Unit | MPSSE Command Byte |
|----------|-----------|------|--------------------|
| `mpsse_send_spi(data, n)` | Output only | bytes | `MC_DATA_OUT \| MC_DATA_OCN` |
| `mpsse_xfer_spi(data, n)` | Bidirectional | bytes | `MC_DATA_IN \| MC_DATA_OUT \| MC_DATA_OCN` |
| `mpsse_xfer_spi_bits(data, n)` | Bidirectional | bits (≤8) | adds `MC_DATA_BITS` |

`mpsse_send_spi` is used for write-only commands (programming, erase commands). `mpsse_xfer_spi` is used whenever a response is needed (ID reads, status reads). Data is clocked MSB-first, updated on the falling edge, sampled on the rising edge.

### GPIO Functions

`mpsse_set_gpio(uint8_t gpio, uint8_t direction)` issues an `MC_SETB_LOW` command to the MPSSE engine, setting the value and direction of the low byte GPIO pins in a single operation.

`mpsse_readb_low()` issues `MC_READB_LOW` and reads back the current state of the low byte, used by `get_cdone()` to sample bit 6 (`0x40`) of the bus.

Sources: [iceprog/mpsse.c:184-255](), [iceprog/mpsse.h:25-38]()

---

## GPIO Signal Control

`iceprog.c` wraps `mpsse_set_gpio()` into named functions for the three iCE40-relevant signals: CS, CRESET, and CDONE.

### `set_cs_creset()`

[iceprog/iceprog.c:96-112]()

Controls the two output signals simultaneously. The direction register always has bits 0 and 1 set (SCK and MOSI). CS is driven by asserting direction bit 4 (`GPIOL0`); CRESET by direction bit 7 (`GPIOL3`). Setting direction drives the pin low (GPIO value is always 0); clearing direction tristates the pin, which the board pull-up drives high.

The four meaningful states are:

| Function | CS | CRESET | Use |
|----------|----|--------|-----|
| `flash_release_reset()` | deasserted | deasserted | Normal FPGA operation |
| `flash_chip_select()` / `sram_reset()` | asserted | asserted | Flash access (FPGA held in reset) |
| `flash_chip_deselect()` | deasserted | asserted | Flash deselected, FPGA still reset |
| `sram_chip_select()` | asserted | deasserted | SRAM bitstream stream |

### `get_cdone()`

[iceprog/iceprog.c:114-118]()

Reads `mpsse_readb_low()` and checks bit 6. Returns `true` when CDONE is high, indicating the FPGA has successfully completed configuration.

Sources: [iceprog/iceprog.c:94-157]()

---

## Flash Command Set

Flash commands are defined in the `flash_cmd` enum in `iceprog.c`, based on the Winbond W25Q128JV command set.

**Diagram: flash command → SPI byte sequence**

```mermaid
sequenceDiagram
    participant SW as "iceprog.c"
    participant SPI as "SPI Flash"

    Note over SW,SPI: "flash_write_enable()"
    SW->>SPI: "0x06 (FC_WE)"

    Note over SW,SPI: "flash_4kB_sector_erase(addr)"
    SW->>SPI: "0x20 (FC_SE), addr[23:16], addr[15:8], addr[7:0]"

    Note over SW,SPI: "flash_prog(addr, data, n)"
    SW->>SPI: "0x02 (FC_PP), addr[23:16], addr[15:8], addr[7:0]"
    SW->>SPI: "data[0..n-1]"

    Note over SW,SPI: "flash_read(addr, buf, n)"
    SW->>SPI: "0x03 (FC_RD), addr[23:16], addr[15:8], addr[7:0]"
    SPI-->>SW: "data[0..n-1]"

    Note over SW,SPI: "flash_wait() polling loop"
    SW->>SPI: "0x05 (FC_RSR1), 0x00"
    SPI-->>SW: "status_byte (bit0=BUSY)"
```

Sources: [iceprog/iceprog.c:52-90](), [iceprog/iceprog.c:288-430]()

### Key Flash Operation Functions

| Function | Flash Command | Notes |
|----------|--------------|-------|
| `flash_read_id()` | `FC_JEDECID` (0x9F) | Reads manufacturer + device ID bytes |
| `flash_reset()` | 8× 0xFF, then 2-bit 0xFF | Exits CRM and QPI modes |
| `flash_power_up()` | `FC_RPD` (0xAB) | Releases power-down state |
| `flash_power_down()` | `FC_PD` (0xB9) | Puts flash into low-power state |
| `flash_write_enable()` | `FC_WE` (0x06) | Must precede every erase or program |
| `flash_bulk_erase()` | `FC_CE` (0xC7) | Erases entire chip |
| `flash_4kB_sector_erase(addr)` | `FC_SE` (0x20) | 4 kB granularity |
| `flash_32kB_sector_erase(addr)` | `FC_BE32` (0x52) | 32 kB granularity |
| `flash_64kB_sector_erase(addr)` | `FC_BE64` (0xD8) | 64 kB granularity (default) |
| `flash_prog(addr, data, n)` | `FC_PP` (0x02) | Up to 256 bytes per call (page aligned) |
| `flash_read(addr, data, n)` | `FC_RD` (0x03) | 256 bytes per call |
| `flash_wait()` | `FC_RSR1` (0x05) | Polls BUSY bit; requires two consecutive non-busy reads to exit |
| `flash_disable_protection()` | `FC_WSR1` (0x01), value 0x00 | Clears all block-protect bits in SR1 |

Sources: [iceprog/iceprog.c:158-481]()

---

## Operating Modes

`main()` implements four mutually exclusive operating modes, selected by command-line flags.

### Flash Programming (default)

**Diagram: flash write flow**

```mermaid
flowchart TD
    A["mpsse_init()"]
    B["flash_chip_deselect()\n(CRESET asserted)"]
    C["flash_reset() + flash_power_up()"]
    D["flash_read_id()"]
    E{"disable_protect?"}
    F["flash_write_enable()\nflash_disable_protection()"]
    G{"bulk_erase?"}
    H["flash_write_enable()\nflash_bulk_erase()\nflash_wait()"]
    I["sector erase loop\n(4/32/64 kB blocks)"]
    J["page program loop\nflash_write_enable()\nflash_prog(addr, buf, 256)\nflash_wait()"]
    K["verify loop\nflash_read() + memcmp()"]
    L["flash_power_down()"]
    M["flash_release_reset()\n(CDONE check)"]
    N["mpsse_close()"]

    A --> B --> C --> D --> E
    E -- yes --> F --> G
    E -- no --> G
    G -- yes --> H --> J
    G -- no --> I --> J
    J --> K --> L --> M --> N
```

The page program loop reads from the input file in up to 256-byte chunks, aligning each write to the flash's 256-byte page boundary [iceprog/iceprog.c:1004-1021](). The verify loop re-reads the flash and calls `memcmp()` on each 256-byte block [iceprog/iceprog.c:1041-1057]().

Sources: [iceprog/iceprog.c:930-1075]()

### SRAM Programming (`-S`)

Direct SRAM programming bypasses the SPI flash entirely and streams the bitstream directly into the FPGA's configuration SRAM.

**Diagram: SRAM programming sequence**

```mermaid
sequenceDiagram
    participant SW as "iceprog.c"
    participant FPGA as "iCE40 FPGA"

    SW->>FPGA: "sram_reset(): CS=0, CRESET=0"
    Note over SW,FPGA: "wait 100 µs"
    SW->>FPGA: "sram_chip_select(): CS=0, CRESET=1"
    Note over SW,FPGA: "wait 2000 µs"
    SW->>FPGA: "mpsse_send_spi(bitstream data, 4096 bytes per chunk)"
    Note over FPGA: "receiving configuration..."
    SW->>FPGA: "mpsse_send_dummy_bytes(6)"
    SW->>FPGA: "mpsse_send_dummy_bit()"
    Note over SW,FPGA: "check get_cdone() == true"
```

The dummy bytes and bit after the bitstream data are required by the iCE40 SPI slave configuration protocol to clock in the final configuration bits [iceprog/iceprog.c:924-928]().

> **Note:** Direct SRAM programming requires hardware modification of the iCEstick board (desoldering the flash chip and rewiring). The HX8K breakout board supports SRAM mode via a jumper setting.

Sources: [iceprog/iceprog.c:893-929]()

### Read Mode (`-r` / `-R`)

Reads flash contents and writes to a file or stdout. Default read size is 256 kB; `-R <size>` overrides this. Reads in 256-byte chunks using `flash_read()`.

### Check/Verify Mode (`-c`)

Reads the flash and compares against the input file without writing anything. Uses the same verify loop as the default write mode.

### Test Mode (`-t` / `-Q`)

`-t` calls `flash_read_id()` to print the JEDEC ID bytes and exits.  
`-Q` calls `flash_enable_quad()` to set the QE bit in Status Register 2 for quad SPI operation.

---

## Command-Line Reference

### General Options

| Flag | Argument | Default | Description |
|------|----------|---------|-------------|
| `-d` | device string | auto | USB device selector (see formats below) |
| `-I` | `A`/`B`/`C`/`D` | `A` | FTDI chip interface |
| `-o` | bytes | 0 | Start address for read/write (accepts `k`/`M` suffix) |
| `-s` | — | 6 MHz | Use slow SPI clock (50 kHz) |
| `-k` | — | off | Skip flash power-down command on exit |
| `-v` | — | off | Verbose output (prints SPI bytes, status registers) |
| `-i` | `4`, `32`, or `64` | `64` | Erase block size in kB |

### Device String Formats (`-d`)

| Format | Example | Description |
|--------|---------|-------------|
| `d:<node>` | `d:002/005` | USB bus/device node |
| `i:<vid>:<pid>` | `i:0x0403:0x6010` | Vendor + product ID |
| `i:<vid>:<pid>:<idx>` | `i:0x0403:0x6010:0` | With enumeration index |
| `s:<vid>:<pid>:<serial>` | `s:0x0403:0x6010:ABC` | By serial string |

Default probes `0x0403:0x6010` then `0x0403:0x6014`.

### Mode Flags (mutually exclusive)

| Flag | Description |
|------|-------------|
| (default) | Write input file to flash, then verify |
| `-X` | Write to flash only, skip verification |
| `-r` | Read 256 kB from flash to output file |
| `-R <size>` | Read specified number of bytes from flash |
| `-c` | Verify only (no write) |
| `-S` | Program FPGA SRAM directly |
| `-t` | Read and print flash JEDEC ID |
| `-Q` | Enable quad SPI (set QE bit in SR2) |
| `-e <size>` | Erase flash as if writing the given number of bytes |

### Erase Control Flags

| Flag | Description |
|------|-------------|
| (default) | Erase aligned blocks covering the write region |
| `-b` | Bulk erase (full chip erase before write) |
| `-n` | Skip erase entirely before writing |
| `-p` | Disable write protection (clear SR1) before erase/write |

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 1 | Non-hardware error (bad arguments, file I/O failure) |
| 2 | Hardware communication failure (FTDI device not found or USB error) |
| 3 | Verify mismatch between flash and file |

Sources: [iceprog/iceprog.c:487-560](), [iceprog/iceprog.c:562-719]()

---

## File Handling for Flash Programming

Because flash programming requires knowing the file size in advance (to calculate the erase region), and because the file must be read twice (program pass + verify pass), `main()` handles two cases [iceprog/iceprog.c:812-854]():

- **Seekable file**: Uses `fseek`/`ftell` to determine size, then seeks back to offset 0.
- **Non-seekable (pipe)**: Copies the entire stream into a `tmpfile()`, then uses that for both passes.

This allows `iceprog` to accept piped input from `icepack` or other tools while still supporting full verify.

---

## Build Notes

`iceprog/Makefile` links against whichever of `libftdi1` or `libftdi` is available on the system, queried via `pkg-config`. Static linking is supported via `STATIC=1`. The resulting binary is `iceprog` (or with optional `PROGRAM_PREFIX`).

Sources: [iceprog/Makefile:1-31]()

---

# Page: icemulti Multi-boot Image Tool

# icemulti Multi-boot Image Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [config.mk](config.mk)
- [icebram/Makefile](icebram/Makefile)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepll/Makefile](icepll/Makefile)

</details>



`icemulti` combines up to four iCE40 binary bitstreams (`.bin` files) into a single multi-boot flash image. The iCE40 SPI flash boot protocol supports up to four independently addressable bitstream images; `icemulti` constructs the header table and lays out the image data in the format the device expects. This page covers the tool's internal structure, the binary output format, and all command-line options.

This page covers `icemulti` only. For the tool that produces the individual `.bin` input files, see [icepack and iceunpack](#2.1). For the tool that programs the resulting image to flash, see [iceprog Flash Programmer](#2.4). For a worked example of combining four bitstreams and programming them, see [HX8K Board, iCEblink, and Multi-boot Examples](#5.2).

---

## Overview

The iCE40 SPI flash boot mechanism reads a header table at the start of flash to determine where each bitstream image resides. `icemulti` writes this header table followed by the image data payloads. Up to four header slots are supported. A special "power-on-reset" header (at offset 0) points to the image that loads on cold power-up.

The entire tool is implemented in a single source file: [icemulti/icemulti.cc]().

---

## The `Image` Class

[icemulti/icemulti.cc:85-123]()

The `Image` class encapsulates one input bitstream file.

| Member | Type | Description |
|--------|------|-------------|
| `filename` | `const char *const` | Path to the source `.bin` file |
| `ifs` | `std::ifstream` | Binary file stream, opened at construction |
| `offs` | `uint32_t` | Byte offset within the output file, set by `place()` |

**Methods:**

| Method | Description |
|--------|-------------|
| `Image(const char *filename)` | Opens the file in binary mode; calls `error()` on failure |
| `size()` | Seeks to end, returns byte count; errors if file is empty |
| `place(uint32_t o)` | Records the assigned output offset |
| `offset()` | Returns the previously assigned offset |
| `write(std::ostream &ofs, uint32_t &file_offset)` | Copies file contents into the output stream |

The main function creates at most `NUM_IMAGES` (4) `Image` objects. If the same filename appears multiple times on the command line, the existing `Image` object is reused, so the image data is written once but referenced by multiple header slots.

Sources: [icemulti/icemulti.cc:85-123]()

---

## Output File Layout

**Key constants** [icemulti/icemulti.cc:36-37]():

```
NUM_IMAGES   = 4
HEADER_SIZE  = 32 bytes
```

The output file begins with a contiguous block of five 32-byte headers, followed by the image payloads.

**Output file structure diagram:**

```mermaid
block-beta
    columns 1
    block:headers["Header Block (5 × 32 = 160 bytes)"]
        h0["Header 0 (offset 0x00): Power-On-Reset header\n→ points to por_image, coldboot flag here"]
        h1["Header 1 (offset 0x20): Image slot 0 header"]
        h2["Header 2 (offset 0x40): Image slot 1 header"]
        h3["Header 3 (offset 0x60): Image slot 2 header"]
        h4["Header 4 (offset 0x80): Image slot 3 header"]
    end
    block:images["Image Payloads (after offset 0xA0, alignment-padded)"]
        img0["Image 0 data"]
        img1["Image 1 data (if distinct from image 0)"]
        imgN["... up to 4 unique images"]
    end
```

The image payload area starts at `(NUM_IMAGES + 1) * HEADER_SIZE = 160` bytes [icemulti/icemulti.cc:287](). Gaps between payloads are padded with `0xff` bytes by `pad_to()` [icemulti/icemulti.cc:77-83]().

Sources: [icemulti/icemulti.cc:287-327]()

---

## Header Format

Each 32-byte header is written by `write_header()` [icemulti/icemulti.cc:125-158]().

**Header byte layout:**

| Offset | Bytes | Value | Description |
|--------|-------|-------|-------------|
| 0 | 4 | `7E AA 99 7E` | Preamble |
| 4 | 3 | `92 00 [boot_mode]` | Boot mode field; `boot_mode` = `0x10` if coldboot, `0x00` otherwise |
| 7 | 5 | `44 03 [A2] [A1] [A0]` | Boot address (24-bit big-endian offset of the target image) |
| 12 | 3 | `82 00 00` | Bank offset (fixed zero) |
| 15 | 2 | `01 08` | Reboot command |
| 17 | up to 15 | `00 …` | Zero-padding to next 32-byte boundary |

The boot address bytes `[A2] [A1] [A0]` are extracted from `image->offset()` as:
```
A2 = (offset >> 16) & 0xff
A1 = (offset >>  8) & 0xff
A0 =  offset        & 0xff
```

**Header writing diagram:**

```mermaid
flowchart LR
    WH["write_header(ofs, file_offset, image, coldboot)"]
    WH --> P["Preamble\n7E AA 99 7E"]
    WH --> BM["Boot mode\n92 00 [coldboot?10:00]"]
    WH --> BA["Boot address\n44 03 A2 A1 A0"]
    WH --> BO["Bank offset\n82 00 00"]
    WH --> RB["Reboot\n01 08"]
    WH --> PAD["Zero-pad to HEADER_SIZE boundary"]
```

Sources: [icemulti/icemulti.cc:125-158]()

---

## Image Placement and Alignment

[icemulti/icemulti.cc:286-296]()

After parsing all input files, the tool assigns each unique image an output offset using `align_offset()` [icemulti/icemulti.cc:39-44]().

```
align_offset(offset, bits):
    mask = (1 << bits) - 1
    if offset & mask:
        offset = (offset | mask) + 1
```

This rounds `offset` up to the next multiple of `2^bits`.

Placement logic:

1. Start at `offs = (NUM_IMAGES + 1) * HEADER_SIZE` (160).
2. If `-A<n>` was given (`align_first = true`), apply `align_offset` to the starting offset.
3. For each unique image:
   - Call `image->place(offs)`.
   - Advance `offs` by `image->size()`.
   - Apply `align_offset(offs, align_bits)` (no-op if `align_bits == 0`).

Sources: [icemulti/icemulti.cc:286-296]()

---

## Header Slot Population

[icemulti/icemulti.cc:298-301]()

The `header_images[NUM_IMAGES]` array maps each of the four iCE40 boot slots to an `Image*`. It is populated as follows:

1. Each command-line filename (in order) fills one `header_images` slot.
2. Any remaining unfilled slots (up to index 3) are set to `header_images[por_image]`.
3. Header 0 (the POR header) always points to `header_images[por_image]`.

This means if fewer than four images are provided, unused slots silently fall back to the power-on-reset image.

**Slot assignment diagram:**

```mermaid
flowchart TD
    CLI["Command-line filenames (0..3)"]
    CLI --> HI["header_images[0..header_count-1]"]
    FILL["Fill header_images[header_count..3] with header_images[por_image]"]
    HI --> FILL

    FILL --> H0["Header 0 (POR)\n→ header_images[por_image]\ncoldboot flag"]
    FILL --> H1["Header 1 → header_images[0]"]
    FILL --> H2["Header 2 → header_images[1]"]
    FILL --> H3["Header 3 → header_images[2]"]
    FILL --> H4["Header 4 → header_images[3]"]
```

Sources: [icemulti/icemulti.cc:263-278](), [icemulti/icemulti.cc:298-322]()

---

## Coldboot Mode

[icemulti/icemulti.cc:125-158](), [icemulti/icemulti.cc:199-281]()

There are two boot selection modes:

| Mode | Flag | Behavior |
|------|------|----------|
| Normal | `-p0` / `-p1` / `-p2` / `-p3` | `por_image` selects which slot loads on power-on. Header 0 boot mode byte = `0x00`. |
| Coldboot | `-c` | The iCE40 `CBSEL0`/`CBSEL1` pins select the active image slot at power-on. Header 0 boot mode byte = `0x10`. `-c` and `-p` are mutually exclusive. |

In coldboot mode, `header_images[por_image]` must remain 0 (the default), since `por_image != 0` would be a conflicting selection and is rejected with an error.

Sources: [icemulti/icemulti.cc:199](), [icemulti/icemulti.cc:280-284](), [icemulti/icemulti.cc:319]()

---

## Command-Line Reference

Defined in `usage()` [icemulti/icemulti.cc:160-181]() and parsed in `main()` [icemulti/icemulti.cc:220-256]().

| Option | Argument | Description |
|--------|----------|-------------|
| `-c` | — | Coldboot mode; image selected by `CBSEL0`/`CBSEL1` pins. Mutually exclusive with `-p`. |
| `-p0` / `-p1` / `-p2` / `-p3` | — | Select the power-on-reset image slot (default: 0). |
| `-a<n>` | integer ≥ 0 | Align each image payload (except image 0) to a `2^n` byte boundary. |
| `-A<n>` | integer ≥ 0 | Same as `-a<n>` but also aligns image 0. |
| `-o filename` | string | Write output to `filename` instead of stdout. |
| `-v` | — | Verbose: print each image's start and end offset to stderr. |

**Example usage:**

```
icemulti -v -A16 -p1 -o config.bin app0.bin app1.bin app2.bin app3.bin
```

This aligns all four images at 64 KiB boundaries, selects `app1.bin` as the power-on-reset image, and writes the result to `config.bin`.

To use the same bitstream in multiple slots:

```
icemulti -o config.bin base.bin base.bin app.bin
```

Here `base.bin` is opened once; header slots 0 and 1 both reference it, while slot 2 holds `app.bin`.

Sources: [icemulti/icemulti.cc:160-181](), [icemulti/icemulti.cc:220-256](), [icemulti/icemulti.cc:263-278]()

---

## Low-Level I/O Helpers

These static functions manage all output serialization. They all maintain a running `file_offset` counter by reference.

| Function | Description |
|----------|-------------|
| `write_byte(ofs, file_offset, byte)` | Writes one byte; increments `file_offset` by 1 |
| `write_bytes(ofs, file_offset, buf, n)` | Writes `n` bytes from buffer |
| `write_file(ofs, file_offset, ifs, filename)` | Copies all bytes from an `istream` using an 8 KiB buffer |
| `pad_to(ofs, file_offset, target)` | Fills with `0xff` bytes until `file_offset == target`; errors if already past `target` |
| `align_offset(offset, bits)` | Rounds `offset` up to the next `2^bits` boundary in-place |

Sources: [icemulti/icemulti.cc:39-83]()

---

## Build and Install

`icemulti` is a single-translation-unit C++ program with no external dependencies beyond the standard library.

| Makefile target | Action |
|-----------------|--------|
| `all` | Compiles `icemulti.o` and links `icemulti` (or `icemulti.exe` on Windows) |
| `install` | Copies binary to `$(DESTDIR)$(PREFIX)/bin/` |
| `uninstall` | Removes installed binary |
| `clean` | Removes compiled objects and binaries |

The `PROGRAM_PREFIX` variable in `config.mk` is prepended to the installed binary name, allowing parallel installations. `icemulti` is included in the top-level `SUBDIRS` and in the `EMCC` (Emscripten/WebAssembly) build target [config.mk:41]().

Sources: [icemulti/Makefile](), [config.mk:41](), [Makefile:3]()

---

# Page: icepll PLL Calculator

# icepll PLL Calculator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [config.mk](config.mk)
- [icebram/Makefile](icebram/Makefile)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/Makefile](icepll/Makefile)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



## Purpose and Scope

`icepll` is a standalone command-line tool that calculates the optimal integer divider parameters (`DIVR`, `DIVF`, `DIVQ`, `FILTER_RANGE`) for the iCE40 PLL primitives, given a desired input and output frequency. It can emit the result as a Verilog parameter header snippet or as a complete instantiation module. It does not read or write `.asc` bitstream files; it is a pure calculation aid that sits alongside the synthesis step in the design flow.

For information about how the resulting PLL configuration bits are physically stored in IO tiles, see [IO Tile and PLL](#3.4). For the overall tool ecosystem, see [IceStorm Tools](#2).

---

## iCE40 PLL Architecture Background

The iCE40 PLL contains three integer dividers and a loop filter. `icepll` finds values for these dividers that bring the achieved output frequency as close as possible to the requested frequency.

**PLL signal chain (SIMPLE feedback mode):**

```mermaid
flowchart LR
    PLLIN["f_pllin\n(input clock)"]
    DIVR_node["DIVR\n(÷ DIVR+1)"]
    PFD["PFD\nf_pfd"]
    VCO["VCO\nf_vco"]
    DIVQ_node["DIVQ\n(÷ 2^DIVQ)"]
    PLLOUT["f_pllout\n(output clock)"]

    PLLIN --> DIVR_node --> PFD --> VCO --> DIVQ_node --> PLLOUT
    VCO -- "DIVF (feedback ÷ DIVF+1)" --> PFD
```

**Frequency equations (SIMPLE mode):**

| Signal | Formula |
|--------|---------|
| `f_pfd` | `f_pllin / (DIVR + 1)` |
| `f_vco` | `f_pfd * (DIVF + 1)` |
| `f_pllout` | `f_vco / 2^DIVQ` |

**Hardware constraints enforced by `analyze()`:**

| Parameter | Valid range |
|-----------|-------------|
| `f_pllin` | 10 – 133 MHz |
| `f_pllout` | 16 – 275 MHz |
| `f_pfd` | 10 – 133 MHz |
| `f_vco` | 533 – 1066 MHz |
| `DIVR` | 0 – 15 (4 bits) |
| `DIVF` (SIMPLE mode) | 0 – 127 (7 bits) |
| `DIVF` (non-SIMPLE mode) | 0 – 63 (6 bits) |
| `DIVQ` | 1 – 6 (3 bits) |

Sources: [icepll/icepll.cc:81-154]()

---

## Core Calculation: `analyze()`

The function `analyze()` [icepll/icepll.cc:81-154]() performs an exhaustive search over all valid `(DIVR, DIVF, DIVQ)` combinations and selects the combination whose achieved output frequency is closest to the requested `f_pllout`.

```mermaid
flowchart TD
    start["analyze(simple_feedback, f_pllin, f_pllout, ...)"]
    loopR["for DIVR in 0..15"]
    calcPFD["f_pfd = f_pllin / (DIVR+1)\ncheck 10 ≤ f_pfd ≤ 133"]
    loopF["for DIVF in 0..divf_max"]
    simple{"simple_feedback?"}

    simple_vco["f_vco = f_pfd * (DIVF+1)\ncheck 533 ≤ f_vco ≤ 1066"]
    loopQ_simple["for DIVQ in 1..6"]
    fout_simple["fout = f_vco * 2^-DIVQ"]

    nonsimple_loopQ["for DIVQ in 1..6"]
    nonsimple_vco["f_vco = f_pfd * (DIVF+1) * 2^DIVQ\ncheck 533 ≤ f_vco ≤ 1066"]
    fout_nonsimple["fout = f_vco * 2^-DIVQ"]

    update["if |fout - f_pllout| < best so far\nupdate best_fout, best_divr, best_divf, best_divq"]
    ret["return found_something"]

    start --> loopR --> calcPFD --> loopF --> simple
    simple -- "yes" --> simple_vco --> loopQ_simple --> fout_simple --> update
    simple -- "no"  --> nonsimple_loopQ --> nonsimple_vco --> fout_nonsimple --> update
    update --> loopF
    update --> loopR
    loopR --> ret
```

The `divf_max` variable is set to 127 for SIMPLE mode and 63 otherwise, reflecting a correction to the iCE40 PLL Usage Guide documentation noted in the source [icepll/icepll.cc:92-95]().

Sources: [icepll/icepll.cc:81-154]()

---

## `FILTER_RANGE` Derivation

After the best divider combination is found, `FILTER_RANGE` is derived deterministically from `f_pfd` [icepll/icepll.cc:316-321]():

| `f_pfd` range (MHz) | `FILTER_RANGE` |
|---------------------|---------------|
| < 17                | 1             |
| 17 – 25             | 2             |
| 26 – 43             | 3             |
| 44 – 65             | 4             |
| 66 – 100            | 5             |
| ≥ 101               | 6             |

Sources: [icepll/icepll.cc:316-321]()

---

## Best-Frequency Mode

When `-b` or `-B` is used, `icepll` iterates over a table of standard oscillator frequencies instead of using a single input frequency. The best combination across all tested input frequencies is selected.

**Default frequency table** (`freq_table`) [icepll/icepll.cc:157-173]() contains 79 values sourced from ABRACOM Crystal oscillators normally stocked at Mouser (e.g. 10, 12, 12.288, 16, 25, 48, 100 MHz, etc.). The table is terminated by a `0.0` sentinel.

**Custom frequency file** (`-B <filename>`): the `readfreqfile()` function [icepll/icepll.cc:175-192]() reads whitespace-separated floating-point values from a file, overwriting the default table.

```mermaid
flowchart LR
    bmodecheck{"best_mode?"}
    singlemode["analyze(f_pllin, f_pllout, ...)"]
    freqloop["for each freq in freq_table[]"]
    analyzefreq["analyze(freq_table[i], f_pllout, ...)"]
    comparebest["if |fout - f_pllout| < global best\nupdate best, set f_pllin = freq_table[i]"]
    result["best_divr, best_divf, best_divq, best_fout"]

    bmodecheck -- "no" --> singlemode --> result
    bmodecheck -- "yes" --> freqloop --> analyzefreq --> comparebest --> freqloop
    comparebest --> result
```

Sources: [icepll/icepll.cc:156-173](), [icepll/icepll.cc:175-192](), [icepll/icepll.cc:287-311]()

---

## Verilog Output

`icepll` produces two distinct Verilog output formats, controlled by the `-m` flag.

### Parameter Header (default, without `-m`)

Writes only the parameter assignments to a file or stdout. The output is suitable for direct inclusion (e.g. via `` `include ``) into a hand-written `SB_PLL40_*` instantiation. Compatible with `SB_PLL40_CORE`, `SB_PLL40_PAD`, `SB_PLL40_2_PAD`, `SB_PLL40_2F_CORE`, and `SB_PLL40_2F_PAD` [icepll/icepll.cc:427-445]().

**Example output for 12 MHz → 60 MHz:**
```
.FEEDBACK_PATH("SIMPLE"),
.DIVR(4'b0000),         // DIVR =  0
.DIVF(7'b1001111),  // DIVF = 79
.DIVQ(3'b100),         // DIVQ =  4
.FILTER_RANGE(3'b001)  // FILTER_RANGE = 1
```

### Full Verilog Module (with `-m`)

Wraps the primitive instantiation in a complete Verilog module with standard ports [icepll/icepll.cc:397-421]():

| Port | Direction | Description |
|------|-----------|-------------|
| `clock_in` | input | Reference clock input |
| `clock_out` | output | PLL output clock (`PLLOUTCORE`) |
| `locked` | output | PLL lock indicator (`LOCK`) |

The primitive used is `SB_PLL40_CORE` by default, or `SB_PLL40_PAD` when `-p` is specified. The corresponding clock input port changes between `REFERENCECLK` (CORE) and `PACKAGEPIN` (PAD).

The module is named `pll` by default; `-n <name>` overrides this [icepll/icepll.cc:397-420]().

A comment header in the output records the given input frequency, requested output frequency, and achieved output frequency [icepll/icepll.cc:385-394]().

Sources: [icepll/icepll.cc:358-451]()

---

## Stdout Output (Human-Readable Summary)

Unless suppressed with `-q`, `icepll` prints a summary to stdout:

```
F_PLLIN:    12.000 MHz (given)
F_PLLOUT:   60.000 MHz (requested)
F_PLLOUT:   60.000 MHz (achieved)

FEEDBACK: SIMPLE
F_PFD:    12.000 MHz
F_VCO:   960.000 MHz

DIVR:  0 (4'b0000)
DIVF: 79 (7'b1001111)
DIVQ:  4 (3'b100)

FILTER_RANGE: 1 (3'b001)
```

Binary representation of each divider value is produced by the `binstr()` helper [icepll/icepll.cc:28-38](), which formats an integer `v` as an `n`-digit binary string.

Note: writing to stdout with `-f -` implies `-q` automatically [icepll/icepll.cc:271-275]().

Sources: [icepll/icepll.cc:331-356](), [icepll/icepll.cc:28-38]()

---

## Command-Line Reference

```
Usage: icepll [options]
```

| Flag | Argument | Default | Description |
|------|----------|---------|-------------|
| `-i` | `<MHz>` | `12` | PLL input frequency |
| `-o` | `<MHz>` | `60` | PLL output frequency |
| `-p` | — | off | Use `SB_PLL40_PAD` instead of `SB_PLL40_CORE` |
| `-S` | — | off | Disable SIMPLE feedback mode (use NON_SIMPLE) |
| `-b` | — | off | Best-input-frequency mode using built-in oscillator table |
| `-B` | `<filename>` | — | Best-input-frequency mode using frequencies from file |
| `-f` | `<filename>` or `-` | — | Save Verilog output to file; `-` means stdout |
| `-m` | — | off | Output a full Verilog module (requires `-f` or implies `-f -`) |
| `-n` | `<name>` | `pll` | Module name when using `-m` |
| `-q` | — | off | Suppress human-readable stdout summary |

Sources: [icepll/icepll.cc:40-79](), [icepll/icepll.cc:221-258]()

---

## Code Entity Map

The following diagram maps the tool's logical operations to the code entities that implement them.

```mermaid
flowchart TD
    main_func["main()\nicepll/icepll.cc:194"]
    analyze_func["analyze()\nicepll/icepll.cc:81"]
    binstr_func["binstr()\nicepll/icepll.cc:28"]
    readfreqfile_func["readfreqfile()\nicepll/icepll.cc:175"]
    freq_table_var["freq_table[100]\nicepll/icepll.cc:157"]

    parse["option parsing\ngetopt loop"]
    best_loop["best_mode loop\nover freq_table"]
    filter_calc["FILTER_RANGE\ncalculation"]
    verilog_out["Verilog output\n(module or header)"]
    stdout_out["stdout summary\nprintf block"]

    main_func --> parse
    main_func --> best_loop
    main_func --> analyze_func
    main_func --> filter_calc
    main_func --> verilog_out
    main_func --> stdout_out

    best_loop --> freq_table_var
    best_loop --> readfreqfile_func
    best_loop --> analyze_func

    verilog_out --> binstr_func
    stdout_out --> binstr_func
```

Sources: [icepll/icepll.cc:1-455]()

---

## Build and Install

`icepll` is built from a single source file with no library dependencies beyond the C standard library and `libm`. The build is driven by [icepll/Makefile:1-27]():

```
make -C icepll
make -C icepll install
```

The installed binary is placed at `$(PREFIX)/bin/$(PROGRAM_PREFIX)icepll`. The `PROGRAM_PREFIX` variable (from [config.mk:4]()) allows installing under a custom prefix such as `icestorm-icepll`.

Sources: [icepll/Makefile:1-27](), [config.mk:1-10]()

---

# Page: icebram BRAM Content Tool

# icebram BRAM Content Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [icebram/.gitignore](icebram/.gitignore)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icebram/makedemo.py](icebram/makedemo.py)
- [icebram/rundemo.sh](icebram/rundemo.sh)
- [icemulti/.gitignore](icemulti/.gitignore)
- [icepack/.gitignore](icepack/.gitignore)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/.gitignore](icepll/.gitignore)
- [icepll/icepll.cc](icepll/icepll.cc)
- [iceprog/.gitignore](iceprog/.gitignore)

</details>



`icebram` is a post-place-and-route utility that replaces BRAM initialization data embedded in an `.asc` ASCII bitstream file without requiring re-synthesis or re-running place-and-route. It operates by pattern-matching known "from" hex data against the bit slices stored in the bitstream, then substituting corresponding "to" hex data in-place.

For background on the `.asc` format and how BRAM data is stored in it, see [3.5](#3.5). For the tools that produce and consume `.asc` files, see [2.1](#2.1).

---

## Motivation

iCE40 BRAMs are initialized at bitstream load time. Normally, changing the initialization data requires a full re-synthesis. `icebram` avoids this by treating the BRAM content as a substitutable payload: it locates the exact bit patterns written during synthesis and replaces them with new content at the bitstream level.

The recommended workflow is:

1. Synthesize with a known "placeholder" hex file (or a randomly-generated one).
2. After place-and-route, use `icebram` to swap in the real firmware/data hex file.

---

## Modes of Operation

`icebram` has two distinct modes selected by the presence or absence of the `-g` flag.

| Mode | Trigger | Inputs | Output |
|---|---|---|---|
| **Update** | (default) | `from_hexfile`, `to_hexfile`; `.asc` on stdin | Updated `.asc` on stdout |
| **Generate** | `-g` | `width` (bits), `depth` (words) | Random hex file on stdout |

---

## Command-Line Interface

```
icebram [options] <from_hexfile> <to_hexfile>
icebram [options] -g [-s <seed>] <width> <depth>
```

| Flag | Description |
|---|---|
| `-g` | Generate mode: emit a random hex file to stdout |
| `-s <seed>` | Fix the random seed (integer) for generate mode |
| `-v` | Verbose: print progress information to stderr |

Sources: [icebram/icebram.cc:626-648]()

---

## Code Architecture

**Overall component diagram:**

```mermaid
graph TD
    CLI["main()"] --> OP{"-g flag?"}
    OP -- "yes" --> GEN["generate()"]
    OP -- "no" --> UPD["update()"]

    UPD --> HF_FROM["HexFile hf_from\n(from_hexfile)"]
    UPD --> HF_TO["HexFile hf_to\n(to_hexfile)"]
    HF_FROM --> GP["hf_from.generate_pattern(hf_to)"]
    HF_TO --> GP
    GP --> PAT["pattern map\nvector<bool> -> pair<vector<bool>,int>"]
    UPD --> ASC["AscFile bitstream"]
    ASC --> LC["bitstream.load_config(cin)"]
    LC --> EBR["EBRData per .ram_data block"]
    EBR --> LD["EBRData::load_data()"]
    EBR --> LCFG["EBRData::load_config()"]
    PAT --> AP["bitstream.apply_pattern(pattern)"]
    AP --> EBR_AP["EBRData::apply_pattern()"]
    EBR_AP --> SD["EBRData::save_data()"]
    ASC --> SC["bitstream.save_config(cout)"]
```

Sources: [icebram/icebram.cc:447-541]()

---

## Class Reference

### `HexFile`

Defined at [icebram/icebram.cc:63-209]().

Parses a plain hex text file where each line contains one or more space-separated hex words. All words must be the same width in bits (width is inferred from the number of hex digits per word).

| Member | Type | Description |
|---|---|---|
| `m_data` | `vector<vector<bool>>` | Array of words, each a bit vector (LSB = index 0) |
| `m_word_size` | `size_t` | Number of bits per word |

**Key methods:**

| Method | Description |
|---|---|
| `HexFile(filename, pad_words)` | Reads and parses the file; optionally pads shorter words to maximum width |
| `parse_line(line)` | Parses one text line into one or more words; accepts `x`/`z` as 0 |
| `parse_digits(digits)` | Converts a vector of 4-bit digit values to a `vector<bool>` |
| `pad_words_to(size)` | Zero-extends all words to `size` bits |
| `pad_to(size)` | Appends zero words until depth reaches `size` |
| `generate_pattern(to)` | Builds the bit-slice substitution map from `this` (from) to `to` |

**`generate_pattern` logic:**

For each bit position `i` in `[0, word_size)`, the method iterates over all words in groups of 256 and concatenates the bit values at position `i` across those 256 words into a 256-bit `pattern_from` vector. The corresponding bits from `to` form `pattern_to`. The result is a map:

```
pattern_from (256 bits) -> (pattern_to (256 bits), match_count)
```

The 256-word group size corresponds directly to the iCE40 BRAM address depth per bit slice.

Sources: [icebram/icebram.cc:183-209]()

---

### `EBRData`

Defined at [icebram/icebram.cc:215-373]().

Represents a single 4 Kbit (256 × 16-bit addressable) Embedded Block RAM extracted from an `.asc` file. It holds a reference into the `AscFile`'s line vector rather than a copy.

| Member | Type | Description |
|---|---|---|
| `m_data` | `vector<bool>` | Flat 4096-bit array representing the EBR content |
| `m_read_mode` | `int` | 0–3: determined from `RamConfig.CBIT_2` and `CBIT_3` |
| `m_pos[2]` | `int[2]` | Tile x/y coordinates |
| `m_data_line` | `int` | Line index of `.ram_data X Y` header in `m_lines` |
| `m_config_line` | `int` | Line index of `.ramt_tile X Y` header in `m_lines` |
| `m_lines` | `vector<string>&` | Reference to the parent `AscFile`'s line storage |

**Key methods:**

| Method | Description |
|---|---|
| `load_data()` | Reads 16 hex rows (each 64 chars = 256 bits) from `m_lines` into `m_data` |
| `save_data()` | Writes `m_data` back into the corresponding lines in `m_lines` |
| `load_config()` | Reads `m_read_mode` from `RamConfig` CBIT_2/CBIT_3 bits in the `.ramt_tile` section |
| `apply_pattern(pattern)` | Pattern-matches and substitutes BRAM content respecting read mode interleaving |

**Read mode and bit interleaving:**

The iCE40 BRAM stores data with a bit-interleaving that depends on the configured read width. `apply_pattern` accounts for this using a `subidx_map`:

| `m_read_mode` | Read width | `subidx` vector |
|---|---|---|
| 0 | 1-bit | `{0}` |
| 1 | 2-bit | `{0, 1}` |
| 2 | 4-bit | `{0, 2, 1, 3}` |
| 3 | 8-bit | `{0, 4, 2, 6, 1, 5, 3, 7}` |

`m_read_mode` is decoded from two bits of the `.ramt_tile` configuration:
- bit 7 of line `m_config_line + 3` → `CBIT_2` (contributes 2)
- bit 7 of line `m_config_line + 4` → `CBIT_3` (contributes 1)

Sources: [icebram/icebram.cc:325-373]()

---

### `AscFile`

Defined at [icebram/icebram.cc:240-441]().

Holds the entire `.asc` file as a line vector and maintains a map of all `EBRData` instances found in it.

| Member | Type | Description |
|---|---|---|
| `m_lines` | `vector<string>` | All lines of the `.asc` file |
| `m_ebr` | `map<int, EBRData>` | EBR instances keyed by `pos[0] \| (pos[1] << 8)` |

**Key methods:**

| Method | Description |
|---|---|
| `load_config(is)` | Reads all lines from `is`; records line indices for `.ram_data` and `.ramt_tile` headers; discards EBRs without `.ram_data`; calls `load_data()` and `load_config()` on each |
| `save_config(os)` | Calls `save_data()` on every EBR, then writes all `m_lines` to `os` |
| `apply_pattern(pattern)` | Delegates to `EBRData::apply_pattern` for each tracked EBR |
| `n_ebrs()` | Returns number of initialized EBRs found |

**`load_config` detail:**

When scanning lines, `load_config` matches:
- `.ram_data X Y` → stores line index in the corresponding `EBRData::m_data_line`
- `.ramt_tile X Y` → stores line index in `EBRData::m_config_line`, using `Y-1` as the key y-coordinate (to co-locate with the `.ram_data` entry at the RAMB tile)

EBR objects with no `.ram_data` (i.e., uninitialized BRAMs) are removed from `m_ebr` after scanning.

Sources: [icebram/icebram.cc:376-441]()

---

## Update Mode: Data Flow in Detail

**Diagram: update() data flow with code symbols**

```mermaid
sequenceDiagram
    participant CLI as "main()/update()"
    participant HFF as "HexFile hf_from"
    participant HFT as "HexFile hf_to"
    participant ASC as "AscFile bitstream"
    participant EBR as "EBRData (per EBR)"

    CLI->>HFF: "HexFile(from_hexfile)"
    CLI->>HFT: "HexFile(to_hexfile, pad_words=true)"
    CLI->>CLI: "validate sizes match"
    CLI->>HFF: "hf_from.generate_pattern(hf_to)"
    HFF-->>CLI: "pattern map"
    CLI->>ASC: "bitstream.load_config(cin)"
    ASC->>EBR: "EBRData::load_data()"
    ASC->>EBR: "EBRData::load_config()"
    CLI->>ASC: "bitstream.apply_pattern(pattern)"
    ASC->>EBR: "EBRData::apply_pattern(pattern)"
    EBR->>EBR: "save_data() writes back to m_lines"
    CLI->>ASC: "bitstream.save_config(cout)"
```

Sources: [icebram/icebram.cc:447-541]()

**Pattern application validation:**

After `apply_pattern`, the tool checks that every bit-slice pattern in the map was applied the same number of times. If some slices matched more times than others, the tool exits with an error, indicating a corrupt or unexpected bitstream. If `max_replace_cnt == 0`, no substitution was performed and the tool also errors out.

Sources: [icebram/icebram.cc:516-535]()

---

## Generate Mode

The `-g` mode writes a random hex file to stdout with the specified dimensions. This is intended to be used as the placeholder during synthesis, so it can later be used as `from_hexfile` during the update step.

**Constraints:**
- `width` must be > 0 and divisible by 4
- `depth` must be > 0 and divisible by 256

**PRNG:** `xorshift64star` (a 64-bit xorshift* variant) [icebram/icebram.cc:548-555]()

**Seed initialization:**

```
x = (seed_nr << 32) ^ (depth << 16) ^ (width << 10)
// 3 warmup iterations
if not fixed seed:
    x ^= (tv_sec << 20) ^ tv_usec
// 3 more warmup iterations
```

If `-s <seed>` is not given, the seed base comes from `getpid()`. The timestamp XOR ensures two back-to-back runs with the same PID still produce different files.

Sources: [icebram/icebram.cc:557-618]()

---

## The `rundemo.sh` Workflow

`rundemo.sh` demonstrates the complete icebram post-PnR BRAM replacement and simulation verification cycle.

**Diagram: rundemo.sh pipeline**

```mermaid
graph LR
    A["makedemo.py"] -- "demo.v\ndemo_tb.v\ndemo_dat0.hex\ndemo_dat1.hex" --> B["yosys synth_ice40"]
    B -- "demo.json" --> C["nextpnr-ice40 --hx8k"]
    C -- "demo.asc" --> D["icebram -v demo_dat0.hex demo_dat1.hex"]
    D -- "demo_new.asc" --> E["icebox_vlog -n demo -p demo.pcf -c"]
    E -- "demo_new.v" --> F["iverilog + vvp"]
    F -- "simulation pass/fail" --> G["All tests OK."]
```

Sources: [icebram/rundemo.sh:1-12]()

**`makedemo.py` generates:**

| File | Contents |
|---|---|
| `demo.v` | Verilog module with `$readmemh("demo_dat0.hex", memory)` |
| `demo_tb.v` | Testbench reading `demo_dat1.hex` as expected data reference |
| `demo_dat0.hex` | Random hex data (used during synthesis as placeholder) |
| `demo_dat1.hex` | Different random hex data (the "real" content to substitute in) |

The BRAM width is a random multiple of 4 (4–32 bits) and depth is a random multiple of 256 (256–2048 words), subject to total size fitting within available BRAM capacity.

Sources: [icebram/makedemo.py:1-71]()

**The key step** is line 8 of `rundemo.sh`:

```
./icebram -v demo_dat0.hex demo_dat1.hex < demo.asc > demo_new.asc
```

`demo_dat0.hex` is the content synthesized into the bitstream; `demo_dat1.hex` is what gets substituted in. The simulation then reads `demo_dat1.hex` as the reference and verifies the bitstream's BRAM contents match exactly.

Sources: [icebram/rundemo.sh:8]()

---

## Limitations and Constraints

- The hex file depth must be divisible by 256. This reflects the BRAM's 256-deep bit-slice structure used in pattern matching.
- The tool requires that all bit-slice patterns from `from_hexfile` match the same number of times across all EBRs in the bitstream. Non-uniform match counts indicate a mismatch between the synthesis placeholder and the actual bitstream.
- Multiple EBR instances of the same memory (e.g., wide memories mapped across multiple BRAMs) are handled transparently because each BRAM's bit slices appear in the pattern map independently.
- `x` and `z` characters in the hex file are treated as 0 by `parse_line`.

Sources: [icebram/icebram.cc:484-493](), [icebram/icebram.cc:130-161]()

---

# Page: icecompr Bitstream Compression

# icecompr Bitstream Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/iceblink/README](examples/iceblink/README)
- [icecompr/.gitignore](icecompr/.gitignore)
- [icecompr/Makefile](icecompr/Makefile)
- [icecompr/README](icecompr/README)
- [icecompr/example_1k.bin](icecompr/example_1k.bin)
- [icecompr/example_8k.bin](icecompr/example_8k.bin)
- [icecompr/icecompr.cc](icecompr/icecompr.cc)
- [icecompr/icecompr.py](icecompr/icecompr.py)
- [icecompr/iceuncompr.c](icecompr/iceuncompr.c)
- [icefuzz/tests/example_icestick.v](icefuzz/tests/example_icestick.v)

</details>



## Purpose and Scope

This page documents the `icecompr` and `iceuncompr` tools found in `icecompr/`, which compress and decompress iCE40 binary bitstreams (`.bin` files). The motivation is reducing bandwidth when uploading bitstreams — for example, from a microcontroller to the FPGA on a board that lacks on-chip flash. The iCE40 FPGA itself cannot decode this format; decompression must be performed externally, typically in microcontroller firmware.

This page covers the compression algorithm, the opcode format, the `ICECOMPR` file magic, the Python reference implementation, and the standalone C decompressor. For information on the binary bitstream format that this tool consumes, see [Binary Bitstream Format](#3.1). For the tool that produces `.bin` files from `.asc` files, see [icepack and iceunpack](#2.1).

---

## Files and Components

| File | Language | Role |
|---|---|---|
| `icecompr/icecompr.cc` | C++ | Compressor (`ice_compress`) + integrity-check decompressor (`ice_uncompress`) |
| `icecompr/icecompr.py` | Python 3 | Reference implementation (`ice_compress_bits`, `ice_compress_bytes`) |
| `icecompr/iceuncompr.c` | C | Standalone decompressor (`ice_uncompress`) for microcontroller use |
| `icecompr/Makefile` | Make | Builds binaries, runs roundtrip tests against example bitstreams |
| `icecompr/example_1k.bin` | Binary | Example 1K iCE40 bitstream used in tests |

Sources: [icecompr/Makefile:1-36](), [icecompr/README:1-53]()

---

## Algorithm Overview

iCE40 bitstreams are sparse: the overwhelming majority of configuration bits are zero. The algorithm exploits this by encoding the bitstream as a sequence of *delta values* — the count of zero bits between each pair of consecutive set (ONE) bits.

**Compression pipeline:**

**Compression pipeline: `ice_compress` / `ice_compress_bits`**

```mermaid
flowchart TD
    A["Input binary bitstream\n(MSB-first bytes)"] --> B["Expand bytes to bit vector"]
    B --> C["Scan bits: collect deltas\n(zero-run lengths between ONEs)"]
    C --> D{"For each delta,\nchoose encoding"}
    D --> E["Prefix code opcode\n(d4 / d32 / d256 / d8M)"]
    D --> F["Raw block escape\n(0001 opcode)"]
    E --> G["Append to compressed bit stream"]
    F --> G
    G --> H["Append END opcode\n(trailing zeros count)"]
    H --> I["Pack bits into bytes"]
    I --> J["Prepend ICECOMPR magic (8 bytes)"]
    J --> K["Output .compr file"]
```

Sources: [icecompr/icecompr.cc:39-160](), [icecompr/icecompr.py:16-107]()

The `deltas` vector is built by iterating over all input bits: when a ONE is seen, the current zero count is appended and the counter resets [icecompr/icecompr.cc:48-59](). The trailing zero count (after the final ONE) is stored separately in `numzeros` and emitted as the END opcode.

---

## Opcode Format

After the 8-byte `ICECOMPR` magic, the compressed stream consists of a sequence of variable-length opcodes. All opcodes are interpreted MSB-first. Numeric fields are written MSB-first (`push_int_bits`, `read_int`).

**Opcode table**

| Prefix bits | Payload | Delta range | Total bits (min) | Action |
|---|---|---|---|---|
| `1` | `count[2]` | 0–3 | 3 | Emit *count* zeros, emit ONE |
| `01` | `count[5]` | 0–31 | 7 | Emit *count* zeros, emit ONE |
| `001` | `count[8]` | 0–255 | 11 | Emit *count* zeros, emit ONE |
| `0001` | `count[6]`, `data[count]` | — | 10 + count | Emit *count* raw bits verbatim, emit ONE |
| `00001` | `count[23]` | 0–8M | 28 | Emit *count* zeros, emit ONE |
| `00000` | `count[23]` | — | 28 | Emit *count* zeros, **STOP** |

The `0001` opcode is a **raw-block escape**: when a run of deltas compresses poorly, the compressor stores the original bits directly rather than using prefix codes. The `count` field holds `raw_len - 1` (zero-indexed). The raw payload includes zeros and intermediate ONEs from the original stream; the terminating ONE is always appended by the decompressor, not stored in the payload.

The `00000` opcode marks end of stream. Its `count` field encodes the number of trailing zeros after the last ONE bit in the original input.

Sources: [icecompr/README:28-43](), [icecompr/icecompr.cc:114-150](), [icecompr/iceuncompr.c:79-106]()

---

## Opcode Encoding Decision

**Opcode selection logic in `ice_compress`**

```mermaid
flowchart TD
    start["For each delta in deltas[]"] --> scan["Scan forward: accumulate\nraw_len and compr_len\nfor a candidate raw block"]
    scan --> cmp{"best_compr_raw_diff > 9\n(compressed is >9 bits\nlarger than raw)?"}
    cmp -- "Yes: raw block wins" --> raw["Emit 0001 opcode\ncount[6] = raw_len-1\ndata = raw bits"]
    raw --> advance["Advance i by best_compr_raw_idx+1"]
    cmp -- "No: use prefix code" --> d4{"delta < 4?"}
    d4 -- "Yes" --> op1["Emit 1 + count[2]\n(opcode_stats_d4)"]
    d4 -- "No" --> d32{"delta < 32?"}
    d32 -- "Yes" --> op2["Emit 01 + count[5]\n(opcode_stats_d32)"]
    d32 -- "No" --> d256{"delta < 256?"}
    d256 -- "Yes" --> op3["Emit 001 + count[8]\n(opcode_stats_d256)"]
    d256 -- "No" --> op4["Emit 00001 + count[23]\n(opcode_stats_d8M)"]
```

The raw-block scan is capped: it breaks early if `compr_len - raw_len` drops more than 4 below the current best, or if `raw_len > 64` [icecompr/icecompr.cc:83-84](). This keeps the scan O(1) amortized.

With `-v -v`, the compressor prints a per-opcode frequency breakdown (`opcode_stats_d4`, `opcode_stats_d32`, etc.) to stderr [icecompr/icecompr.cc:152-159]().

Sources: [icecompr/icecompr.cc:61-159](), [icecompr/icecompr.py:32-106]()

---

## File Magic

The compressed file begins with the ASCII string `ICECOMPR`, which equals the two big-endian 32-bit values `0x49434543` and `0x4f4d5052`.

In `icecompr.cc`, the magic is written by `main()` as a literal string after the integrity check passes [icecompr/icecompr.cc:293]().

In `icecompr.py`, `ice_compress_bits()` prepends the magic as the first 64 bits of the returned bit list using `make_int_bits(0x49434543, 32)` and `make_int_bits(0x4f4d5052, 32)` [icecompr/icecompr.py:17-19]().

In `iceuncompr.c`, `ice_uncompress()` reads and validates both 32-bit words; a mismatch aborts with `"Missing ICECOMPR magic. Abort!"` [icecompr/iceuncompr.c:71-76]().

Sources: [icecompr/README:25-27](), [icecompr/icecompr.cc:293-299](), [icecompr/icecompr.py:17-19](), [icecompr/iceuncompr.c:71-76]()

---

## C++ Compressor (`icecompr.cc`)

**Key functions**

| Function | Signature | Role |
|---|---|---|
| `ice_compress` | `(vector<bool>& out, const vector<bool>& in)` | Encodes input bit vector into compressed bit vector |
| `ice_uncompress` | `(vector<bool>& out, const vector<bool>& in)` | Decodes compressed bit vector; used only for integrity checking |
| `push_int_bits` | `(vector<bool>&, int value, int bits)` | Appends `bits`-wide integer MSB-first |
| `decode_int_from_bits` | `(const vector<bool>&, int& cursor, int bits)` | Reads integer from bit stream at `cursor` |
| `push_zero_bits` | `(vector<bool>&, int bits)` | Appends `bits` zero bits |

`main()` reads input bytes, expands to a `vector<bool>` (MSB-first per byte), calls `ice_compress`, then calls `ice_uncompress` on the result to verify integrity before writing output [icecompr/icecompr.cc:247-302]().

**Command-line usage:**

```
icecompr [-v] [input-file [output-file]]
```

`-v` can be repeated: once enables size stats, twice additionally enables per-opcode frequency stats [icecompr/icecompr.cc:267-279]().

Sources: [icecompr/icecompr.cc:18-303]()

---

## Python Reference Implementation (`icecompr.py`)

`icecompr.py` provides a functionally identical implementation, used to cross-validate the C++ output in the test suite.

| Function | Role |
|---|---|
| `make_int_bits(value, nbits)` | Encodes integer as MSB-first boolean list |
| `ice_compress_bits(inbits)` | Compresses a boolean list; returns compressed boolean list **including** the 64-bit magic prefix |
| `ice_compress_bytes(inbytes)` | Converts bytes to bits, calls `ice_compress_bits`, packs result back to bytes |

When run as a script, it reads from stdin and writes to stdout [icecompr/icecompr.py:130-134]():

```
python3 icecompr.py < example_8k.bin > example_8k.compr
```

Sources: [icecompr/icecompr.py:1-134]()

---

## Standalone C Decompressor (`iceuncompr.c`)

`iceuncompr.c` is a self-contained, plain-C implementation of the decompressor, explicitly designed to be copy-pasted into microcontroller firmware. It uses no dynamic memory allocation and only standard `stdio.h` I/O.

**Key functions and globals**

| Symbol | Type | Role |
|---|---|---|
| `ice_uncompress` | `int ()` | Full decompressor; returns 0 on success, 1 on bad magic |
| `read_bit` | `static int ()` | Reads one bit from `input_file`; buffers via `read_buffer` / `read_bitcounter` |
| `read_int` | `static int (int bits)` | Reads `bits`-wide integer MSB-first |
| `write_bit` | `static void (int value)` | Writes one bit to `output_file`; buffers via `write_buffer` / `write_bitcounter` |
| `write_zeros` | `static void (int bits)` | Writes `bits` zero bits |
| `input_file` | `FILE*` | Global input handle |
| `output_file` | `FILE*` | Global output handle |

**Decompressor decode loop structure** [icecompr/iceuncompr.c:79-106]():

```mermaid
flowchart TD
    loop["Read next bit (prefix)"] --> b1{"bit == 1?"}
    b1 -- "Yes (prefix: 1)" --> p1["read_int(2) → zeros\nwrite_zeros; write_bit(1)"]
    b1 -- "No" --> b2{"bit == 1?"}
    b2 -- "Yes (prefix: 01)" --> p2["read_int(5) → zeros\nwrite_zeros; write_bit(1)"]
    b2 -- "No" --> b3{"bit == 1?"}
    b3 -- "Yes (prefix: 001)" --> p3["read_int(8) → zeros\nwrite_zeros; write_bit(1)"]
    b3 -- "No" --> b4{"bit == 1?"}
    b4 -- "Yes (prefix: 0001)" --> p4["n = read_int(6)\nwrite n raw bits\nwrite_bit(1)"]
    b4 -- "No" --> b5{"bit == 1?"}
    b5 -- "Yes (prefix: 00001)" --> p5["read_int(23) → zeros\nwrite_zeros; write_bit(1)"]
    b5 -- "No (prefix: 00000)" --> end_["read_int(23) → zeros\nwrite_zeros; BREAK"]
    p1 & p2 & p3 & p4 & p5 --> loop
```

**Command-line usage:**

```
iceuncompr [input-file [output-file]]
```

Sources: [icecompr/iceuncompr.c:1-161]()

---

## Build and Test

The `Makefile` builds both tools and runs a roundtrip test for `example_1k.bin` and `example_8k.bin`.

**Test targets** [icecompr/Makefile:22-25]():

For each example, the `%.ok` target:
1. Compresses with `icecompr` → `.compr`
2. Compresses with `icecompr.py` → `.compr_py`
3. Decompresses `.compr` with `iceuncompr` → `.uncompr`
4. Asserts `.compr == .compr_py` (C++ and Python outputs are identical)
5. Asserts `.uncompr == .bin` (roundtrip is lossless)

**Build flow**

```mermaid
flowchart LR
    src_cc["icecompr/icecompr.cc"] --> obj["icecompr.o"]
    obj --> bin_cc["icecompr\n(C++ binary)"]
    src_c["icecompr/iceuncompr.c"] --> obj2["iceuncompr.o"]
    obj2 --> bin_c["iceuncompr\n(C binary)"]
    src_py["icecompr/icecompr.py"] --> py_out["example_Xk.compr_py"]
    bin_cc --> compr["example_Xk.compr"]
    compr --> uncompr["example_Xk.uncompr"]
    bin_c --> uncompr
    compr --> ok["example_Xk.ok\n(cmp check)"]
    py_out --> ok
    uncompr --> ok
    bin_ref["example_Xk.bin"] --> ok
```

Sources: [icecompr/Makefile:1-36]()

---

## Design Notes

- **Not supported by the FPGA hardware.** The iCE40 SPI configuration interface does not understand this format. Decompression must happen in software, such as in a microcontroller SPI passthrough.
- **The raw-block escape is critical for BRAM sections.** BRAM initialization data has high bit density and compresses poorly with run-length encoding. The `0001` escape allows those sections to be stored verbatim [icecompr/README:18-23]().
- **The C++ `ice_uncompress` function is for integrity checking only.** The separate `iceuncompr` binary (from `iceuncompr.c`) is the intended standalone decompressor for embedded use [icecompr/README:46-52]().
- **Byte order.** Both compressor and decompressor treat bytes MSB-first: bit 7 of each byte is the first bit processed [icecompr/icecompr.cc:257-261]().

Sources: [icecompr/README:1-53](), [icecompr/icecompr.cc:282-302]()

---

# Page: Bitstream Format

# Bitstream Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



## Purpose and Scope

This page introduces the iCE40 FPGA bitstream format as implemented by Project IceStorm. It covers the two file representations (binary `.bin` and ASCII `.asc`), the role of CRAM and BRAM memory banks, how tile types map to configuration memory, and the central data structures that bridge the two formats.

For the binary `.bin` command encoding, see [Binary Bitstream Format](#3.1). For the full `.asc` syntax reference, see [ASCII Bitstream Format](#3.2). Tile-type-specific configuration is documented in [Logic Tile](#3.3), [IO Tile and PLL](#3.4), [RAM Tile](#3.5), and [UltraPlus Tiles](#3.6). For the tool that converts between formats, see [icepack and iceunpack](#2.1).

---

## Overview

An iCE40 bitstream describes the complete static configuration of the FPGA: routing, logic cell function, IO settings, BRAM initialization data, and global flags. Project IceStorm works with two representations:

- **`.bin`** — the binary format programmed into flash and loaded directly by the FPGA. Consumed by `iceprog`.
- **`.asc`** — a plain-text ASCII format used as the shared interchange format by all IceStorm tools. `icepack` converts between the two.

The central in-memory structure for both conversions is `FpgaConfig`, defined in `icepack/icepack.cc`. Tools such as `icetime`, `icebram`, and the `icebox_*` scripts all operate on `.asc` files.

**FpgaConfig I/O methods**

```mermaid
graph LR
    BIN[".bin binary"]
    ASC[".asc ASCII"]
    FC["FpgaConfig"]
    PBM[".pbm visualization"]

    BIN -->|"read_bits()"| FC
    FC -->|"write_bits()"| BIN
    ASC -->|"read_ascii()"| FC
    FC -->|"write_ascii()"| ASC
    FC -->|"write_cram_pbm() / write_bram_pbm()"| PBM
```

Sources: [icepack/icepack.cc:101-145]()

---

## FpgaConfig Data Structure

`FpgaConfig` in [icepack/icepack.cc:101-145]() holds the complete in-memory representation of a bitstream.

| Field | Type | Description |
|-------|------|-------------|
| `device` | `string` | Device identifier: `"384"`, `"1k"`, `"5k"`, `"u4k"`, `"lm4k"`, `"8k"` |
| `freqrange` | `string` | Internal oscillator range: `"low"`, `"medium"`, `"high"` |
| `warmboot` | `string` | `"enabled"` or `"disabled"` |
| `nosleep` | `string` | `"enabled"` or `"disabled"` |
| `cram` | `vector<vector<vector<bool>>>` | Configuration RAM, indexed `cram[bank][x][y]` |
| `bram` | `vector<vector<vector<bool>>>` | Block RAM initialization data, indexed `bram[bank][x][y]` |
| `initblop` | `vector<uint8_t>` | Pre-preamble bytes (comment block) |
| `skip_bram_initialization` | `bool` | If true, omit BRAM data blocks when writing `.bin` |

Two converter helper classes handle address translation between tile-local bit positions and global memory bank addresses:

- `CramIndexConverter` — maps `(tile_x, tile_y, bit_x, bit_y)` to `(cram_bank, cram_x, cram_y)`. Defined in [icepack/icepack.cc:147-168]().
- `BramIndexConverter` — maps `(tile_x, tile_y, bit_x, bit_y)` to `(bram_bank, bram_x, bram_y)`. Defined in [icepack/icepack.cc:170-180]().

Sources: [icepack/icepack.cc:101-180]()

---

## CRAM Banks

The Configuration RAM (CRAM) holds all routing multiplexer selections, LUT truth tables, flip-flop settings, IO configuration, and hard IP parameters. There are **four CRAM banks**, one per chip quadrant.

The chip is split into quadrants at the horizontal and vertical midpoints. `CramIndexConverter` determines the bank number from two flags:

```
bank_num = (top_half ? 1 : 0) | (right_half ? 2 : 0)
```

| Bank | Quadrant | `top_half` | `right_half` |
|------|----------|-----------|-------------|
| 0 | Bottom-left | 0 | 0 |
| 1 | Top-left | 1 | 0 |
| 2 | Bottom-right | 0 | 1 |
| 3 | Top-right | 1 | 1 |

Within each bank, address `(0, 0)` is the outermost corner of the quadrant; addresses increase toward the chip center. CRAM dimensions (which also identify the device type in `read_bits()`) are:

| Device | Tile Grid (W×H) | CRAM Width | CRAM Height |
|--------|-----------------|------------|-------------|
| `384` | 6×8 | 182 | 80 |
| `1k` | 12×16 | 332 | 144 |
| `5k` | 24×30 | 692 | 336 |
| `u4k` | 24×20 | 692 | 176 |
| `lm4k` | 24×20 | 656 | 176 |
| `8k` | 32×32 | 872 | 272 |

> **Note (5k):** The `5k` device uses a 2/3 split point rather than a midpoint for the vertical axis, so odd-numbered CRAM banks are shorter. This is handled separately in `write_bits()` and `read_ascii()`. See [icepack/icepack.cc:505-517]().

Sources: [icepack/icepack.cc:248-430](), [icepack/icepack.cc:664-741](), [docs/source/format.rst:111-150]()

---

## BRAM Banks

The Block RAM (BRAM) banks store initialization data for `SB_RAM40_4K` primitives. There are **four BRAM banks**. The `384` device has no BRAM.

| Device | BRAM Width | BRAM Total Height |
|--------|------------|-------------------|
| `384` | 0 | 0 |
| `1k` | 64 | 256 |
| `5k` | 160 | 256 |
| `u4k` | 80 | 256 |
| `lm4k` | 80 | 256 |
| `8k` | 128 | 256 |

In the binary format, BRAM data is written in chunks of 128 rows (`bram_chunk_size` in `write_bits()`). For the `5k` device, odd-numbered BRAM banks have half the width of even banks. The `BramIndexConverter` handles coordinate translation for `.ram_data` sections in the `.asc` file.

Sources: [icepack/icepack.cc:537-599](), [icepack/icepack.cc:694-736]()

---

## Tile Types and CRAM Width

The FPGA fabric is a rectangular grid of tiles. Every tile occupies exactly **16 rows** in the CRAM. The number of CRAM columns is tile-type-dependent. `FpgaConfig::tile_type()` classifies any `(x, y)` coordinate, and `FpgaConfig::tile_width()` returns its configuration width.

| Tile Type | CRAM Width (bits) | Notes |
|-----------|--------------------|-------|
| `corner` | 0 | Four chip corners; no configuration |
| `io` | 18 | All perimeter positions |
| `logic` | 54 | All interior non-RAM positions |
| `ramb` | 42 | Bottom tile of each RAM column pair (odd y) |
| `ramt` | 42 | Top tile of each RAM column pair (even y) |
| `dsp0`–`dsp3` | 54 | UltraPlus DSP tiles (left/right edge) |
| `ipcon` | 54 | UltraPlus IP connect tiles (left/right edge) |

**RAM column x-coordinates by device:**

| Device | RAM column positions |
|--------|----------------------|
| `1k` | `x = 3, 10` |
| `5k`, `u4k`, `lm4k` | `x = 6, 19` |
| `8k` | `x = 8, 25` |

On the `5k` and `u4k` devices, positions at `x = 0` and `x = chip_width()+1` that would normally be IO tiles are instead DSP or IPConnect tiles at specific y-coordinates.

Sources: [icepack/icepack.cc:1100-1161]()

---

## Tile Grid Layout and CRAM Addressing

**CRAM address calculation via CramIndexConverter**

```mermaid
flowchart TD
    TXY["tile (tile_x, tile_y)"]
    BITXY["bit position (bit_x, bit_y)"]
    CIC["CramIndexConverter(fpga, tile_x, tile_y)"]
    BN["bank_num = (top_half ? 1 : 0) OR (right_half ? 2 : 0)"]
    TX["bank_tx = distance from quadrant edge"]
    XOFF["bank_xoff = sum of chip_cols() widths up to bank_tx"]
    GCI["get_cram_index(bit_x, bit_y, cram_bank, cram_x, cram_y)"]
    OUT["cram[cram_bank][cram_x][cram_y]"]

    TXY --> CIC
    CIC --> BN
    CIC --> TX
    TX --> XOFF
    BN --> GCI
    XOFF --> GCI
    BITXY --> GCI
    GCI --> OUT
```

The `chip_cols()` method returns the sequence of CRAM column widths for one quadrant (e.g., for the `1k` device: `{18, 54, 54, 42, 54, 54, 54}`). The cumulative sum of these widths gives the `bank_xoff` — the horizontal CRAM offset for a tile in a given column.

Top and bottom IO tiles use a non-trivial bit column permutation in the CRAM, handled by the `left_right_io` flag inside `CramIndexConverter`. Left and right IO tiles use the same linear mapping as interior tiles. See [icepack/icepack.cc:1206-1320]() for the full conversion logic.

The `chip_cols()` values and the interleaving pattern for top/bottom IO tiles are the source of the checkerboard-like structure visible when the CRAM is rendered as a bitmap via `write_cram_pbm()`.

Sources: [icepack/icepack.cc:1088-1098](), [icepack/icepack.cc:1206-1320](), [docs/source/format.rst:112-165]()

---

## ASCII (.asc) Format Overview

The `.asc` format is a line-oriented text file. Each section begins with a directive starting with `.`, followed by data lines. `FpgaConfig::read_ascii()` and `FpgaConfig::write_ascii()` implement the full read/write cycle.

| Directive | Data Rows | Format |
|-----------|-----------|--------|
| `.comment` | variable | Free text; becomes `initblop` in binary |
| `.device <name>` | 0 | Required; must precede all tile sections |
| `.warmboot <enabled\|disabled>` | 0 | Omitted from output when value is `"enabled"` |
| `.io_tile X Y` | 16 | 18 characters of `0`/`1` per row |
| `.logic_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.ramb_tile X Y` | 16 | 42 characters of `0`/`1` per row |
| `.ramt_tile X Y` | 16 | 42 characters of `0`/`1` per row |
| `.ram_data X Y` | 16 | 64 hex characters per row (256 bits, MSN first) |
| `.extra_bit BANK X Y` | 0 | Single CRAM bit outside any tile block |
| `.dsp0_tile` … `.dsp3_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.ipcon_tile X Y` | 16 | 54 characters of `0`/`1` per row |
| `.sym` | 0 | Symbol annotation; silently ignored by `icepack` |

Each tile data row lists bits for `bit_x = 0` to `tile_width - 1`, for `bit_y = 0` to `15`. The `.ram_data` section encodes 256 bits per row as 64 hex nibbles, written from the most-significant nibble to the least-significant.

`.extra_bit` lines represent CRAM bits that are set but not associated with any tile's configuration block. These encode global net routing, PLL parameters, and other chip-level features. See [docs/source/io_tile.rst:236-273]() for the global net extra-bit addresses.

Sources: [icepack/icepack.cc:615-961](), [docs/source/format.rst:1-80]()

---

## Binary (.bin) Format Overview

The binary file begins with optional pre-preamble bytes (stored in `initblop`, enclosed by `0xFF 0x00` … `0x00 0xFF`), followed by the 4-byte preamble `0x7EAA997E`, and then a sequence of commands. Each command byte encodes the opcode in its high nibble and the payload length in bytes in its low nibble.

| High Nibble (opcode) | Payload / Low Nibble | Meaning |
|---------------------|----------------------|---------|
| `0x0` (1-byte payload) | `0x01` | Write CRAM data block |
| `0x0` (1-byte payload) | `0x03` | Write BRAM data block |
| `0x0` (1-byte payload) | `0x05` | Reset CRC to `0xFFFF` |
| `0x0` (1-byte payload) | `0x06` | Wakeup (end of bitstream) |
| `0x1` (1-byte payload) | bank number | Set current bank number |
| `0x2` (2-byte payload) | CRC value | CRC check |
| `0x5` (1-byte payload) | `0`/`1`/`2` | Set frequency range (low/medium/high) |
| `0x6` (2-byte payload) | width − 1 | Set bank width |
| `0x7` (2-byte payload) | height | Set bank height |
| `0x8` (2-byte payload) | offset | Set bank offset |
| `0x9` (2-byte payload) | flags | Set warmboot/nosleep (`0x00`/`0x01`/`0x20`/`0x21`) |

A CRAM or BRAM data block is written as: set bank width → set bank height → set bank offset → set bank number → data command → `(width × height / 8)` data bytes (MSB-first row-major) → two zero bytes.

The CRC algorithm is CRC-16-CCITT (polynomial `0x1021`), initialized to `0xFFFF` after the Reset CRC command. The per-byte update is in `update_crc16()` at [icepack/icepack.cc:182-189]().

Sources: [icepack/icepack.cc:211-430](), [docs/source/format.rst:1-165]()

---

## Relationship to Other IceStorm Tools

**Bitstream formats in the IceStorm tool flow**

```mermaid
flowchart LR
    nextpnr["nextpnr-ice40"] -->|".asc"| icepack_tool["icepack"]
    icepack_tool -->|".bin"| iceprog_tool["iceprog"]
    iceprog_tool -->|"SPI flash"| FPGA["iCE40 FPGA"]

    bin_file[".bin file"] -->|"iceunpack"| asc_file[".asc file"]
    asc_file --> icetime_tool["icetime"]
    asc_file --> icebram_tool["icebram\n(AscFile / EBRData)"]
    asc_file --> icebox_tools["icebox_*\n(iceconfig)"]
```

All tools operating on `.asc` files parse the same set of directives processed by `FpgaConfig::read_ascii()`. The one exception is `icebram`, which uses its own `AscFile` and `EBRData` classes in `icebram/icebram.cc` to perform line-level substitution without constructing a full `FpgaConfig`.

Sources: [icepack/icepack.cc:615-856](), [icebram/icebram.cc:240-441]()

---

# Page: Binary Bitstream Format

# Binary Bitstream Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



This page describes the structure of the binary `.bin` bitstream files consumed by the iCE40 FPGA and produced/consumed by `icepack`/`iceunpack`. It covers the file layout, command opcode semantics, CRAM and BRAM data encoding, and how `icepack` implements reading and writing.

For the human-readable ASCII `.asc` format that all IceStorm tools use internally, see page [3.2](#3.2). For tool-level documentation of `icepack`/`iceunpack`, see page [2.1](#2.1).

---

## File Layout Overview

A `.bin` bitstream file consists of three regions, in order:

1. **Pre-preamble** — optional comment block, preserved verbatim across pack/unpack cycles.
2. **Preamble** — 4-byte magic token that marks the start of the command stream.
3. **Command stream** — a sequence of variable-length commands encoding CRAM data, BRAM data, and configuration.

**Diagram: Binary .bin File Structure**

```mermaid
block-beta
    columns 1
    block:prepreamble["Pre-preamble (initblop)"]
        A["0xFF 0x00"]
        B["Null-terminated comment strings"]
        C["0x00 0xFF"]
    end
    block:preamble["Preamble"]
        D["0x7E 0xAA 0x99 0x7E"]
    end
    block:commands["Command Stream (CRC scope starts after Reset CRC command)"]
        E["Set oscillator frequency range (opcode 5)"]
        F["Reset CRC (opcode 0, sub-cmd 5)"]
        G["Set warmboot / nosleep (opcode 9)"]
        H["Set bank width / height / offset (opcodes 6, 7, 8)"]
        I["Set bank number (opcode 1) + Write CRAM Data (opcode 0, sub-cmd 1)"]
        J["[Repeat for 4 CRAM banks]"]
        K["Set bank width / height (opcodes 6, 7) + Write BRAM Data (opcode 0, sub-cmd 3)"]
        L["[Optional: 4 BRAM banks x chunks]"]
        M["CRC check (opcode 2)"]
        N["Wakeup (opcode 0, sub-cmd 6)"]
        O["Padding byte (0x00)"]
    end
```

Sources: [icepack/icepack.cc:211-430](), [icepack/icepack.cc:432-613](), [docs/source/format.rst:1-30]()

---

## Pre-Preamble Section

The file may begin with a comment block before the preamble. The format is:

- Starts with `0xFF 0x00`
- Followed by one or more null-terminated ASCII strings (each line ends with `0x00`)
- Ends with `0x00 0xFF`

`FpgaConfig` stores this in the `initblop` field (`vector<uint8_t>`). During `read_bits`, all bytes before the preamble are accumulated into `initblop`. During `write_bits`, `initblop` is written verbatim before the preamble.

When `read_ascii` encounters a `.comment` directive, it reconstructs `initblop` with the same `0xFF 0x00 ... 0x00 0xFF` framing [icepack/icepack.cc:641-662]().

> **Note:** A bug in the Lattice toolchain may place the trailing `0x00 0xFF` a few bytes early. The parser in `read_bits` tolerates this by scanning for the preamble token rather than parsing the comment block structurally.

Sources: [icepack/icepack.cc:219-238](), [docs/source/format.rst:7-12]()

---

## Preamble

The preamble is the 4-byte sequence:

```
0x7E  0xAA  0x99  0x7E
```

`read_bits` scans bytes one at a time, accumulating them into a 32-bit shift register, and begins command parsing as soon as the value `0x7EAA997E` is assembled [icepack/icepack.cc:221-234](). All bytes read before the preamble (including the last 3 bytes of the preamble itself being shifted out) are stored in `initblop`.

---

## Command Format

Each command occupies at least one byte. The byte is split into two nibbles:

**Diagram: Command Byte Layout**

```mermaid
packet-beta
    0-3: "Opcode (upper nibble)"
    4-7: "Payload length in bytes (lower nibble)"
```

```
command byte = (opcode << 4) | payload_length
```

- `payload_length` is the number of bytes that immediately follow the command byte and are read as a big-endian integer into `payload`.
- For opcode `0x0`, the payload itself is a sub-command discriminator; no additional data block follows unless the sub-command is a data write.
- For all other opcodes, the payload is an integer argument.

The parser in `read_bits` does [icepack/icepack.cc:259-268]():

```
command = read_byte(...)
payload = 0
for i in 0 .. (command & 0x0f):
    payload = (payload << 8) | read_byte(...)
switch (command & 0xf0): ...
```

Sources: [icepack/icepack.cc:255-412](), [docs/source/format.rst:14-25]()

---

## Command Opcode Table

| Opcode (upper nibble) | Encoded as | Payload length | Meaning |
|---|---|---|---|
| `0x0` | `0x01` | 1 byte | Sub-command; payload value selects action (see below) |
| `0x1` | `0x11` | 1 byte | Set current bank number |
| `0x2` | `0x22` | 2 bytes | CRC check — reads 2-byte expected CRC; rolling CRC must be 0 |
| `0x4` | `0x42` | 2 bytes | Set boot address (not used by `icepack`) |
| `0x5` | `0x51` | 1 byte | Set oscillator frequency range |
| `0x6` | `0x62` | 2 bytes | Set bank width (value = actual_width − 1) |
| `0x7` | `0x72` | 2 bytes | Set bank height |
| `0x8` | `0x82` | 2 bytes | Set bank offset |
| `0x9` | `0x92` | 2 bytes | Set warmboot / nosleep flags |

### Opcode 0 Sub-Commands

| Payload value | Action |
|---|---|
| `0x01` | Write CRAM data block |
| `0x02` | Read BRAM data (not generated by `icepack`) |
| `0x03` | Write BRAM data block |
| `0x04` | Read BRAM data (not generated by `icepack`) |
| `0x05` | Reset CRC (sets rolling CRC to `0xFFFF`) |
| `0x06` | Wakeup — terminates the command stream |
| `0x08` | Reboot (not generated by `icepack`) |

### Opcode 5 — Oscillator Frequency Range

| Payload | String value in `FpgaConfig::freqrange` |
|---|---|
| `0x00` | `"low"` |
| `0x01` | `"medium"` |
| `0x02` | `"high"` |

### Opcode 9 — Warmboot / No-Sleep

The 2-byte payload's effective value (upper byte is always `0x00`):

| Payload | `warmboot` | `nosleep` |
|---|---|---|
| `0x0000` | `"disabled"` | `"disabled"` |
| `0x0001` | `"disabled"` | `"enabled"` |
| `0x0020` | `"enabled"` | `"disabled"` |
| `0x0021` | `"enabled"` | `"enabled"` |

Sources: [icepack/icepack.cc:270-412](), [icepack/icepack.cc:432-613](), [docs/source/format.rst:24-71]()

---

## Writing SRAM Data Blocks

Both CRAM and BRAM writes use the same protocol. The required setup sequence precedes each data command:

**Diagram: SRAM Write Sequence**

```mermaid
sequenceDiagram
    participant W as "write_bits"
    participant S as "output stream"
    W->>S: "opcode 6: Set bank width (width-1)"
    W->>S: "opcode 7: Set bank height"
    W->>S: "opcode 8: Set bank offset"
    W->>S: "opcode 1: Set bank number"
    W->>S: "opcode 0 sub 1 or 3: Write CRAM or BRAM data"
    W->>S: "(width × height / 8) data bytes"
    W->>S: "0x00 0x00 end token"
```

Data bits are packed in **MSB-first, row-major order**: for each row (y-axis) from 0 to `height-1`, bits are packed from column 0 to `width-1`, with 8 bits per byte, MSB first.

BRAM is written in chunks of 128 rows. The offset command (opcode `0x8`) specifies the vertical start position within the bank for each chunk.

Sources: [icepack/icepack.cc:502-598](), [docs/source/format.rst:82-113]()

---

## CRAM Organization

The configuration CRAM is divided into 4 banks, each holding the configuration bits for one quadrant of the chip. The quadrant mapping uses the `bank_num` field computed in `CramIndexConverter`.

**Diagram: CRAM Bank to Chip Quadrant Mapping (iCE40 1k example)**

```mermaid
quadrantChart
    x-axis "Left" --> "Right"
    y-axis "Bottom" --> "Top"
    quadrant-1 "Bank 3 (top-right)"
    quadrant-2 "Bank 1 (top-left)"
    quadrant-3 "Bank 0 (bottom-left)"
    quadrant-4 "Bank 2 (bottom-right)"
```

The bank number formula in `CramIndexConverter` [icepack/icepack.cc:1228-1231]():

```
bank_num = 0
if top_half:   bank_num |= 1
if right_half: bank_num |= 2
```

For a 1k device (12×16 tiles), the bank corners are:
- Bank 0 → tile (1, 1)
- Bank 1 → tile (1, 16)
- Bank 2 → tile (12, 1)
- Bank 3 → tile (12, 16)

Within each bank, address 0 is always the corner of the quadrant. Coordinates increase toward the interior of the chip.

### CRAM Dimensions by Device

| Device | `cram_width` | `cram_height` | Notes |
|---|---|---|---|
| `384` | 182 | 80 | No BRAM |
| `1k` | 332 | 144 | |
| `8k` | 872 | 272 | |
| `5k` | 692 | 336 | Odd-numbered banks have smaller height |
| `u4k` | 692 | 176 | |
| `lm4k` | 656 | 176 | |

Device identity is inferred from `cram_width` × `cram_height` after parsing [icepack/icepack.cc:414-428]().

### Tile CRAM Widths

| Tile type | CRAM width (bits) |
|---|---|
| `io` | 18 |
| `logic` | 54 |
| `ramb` | 42 |
| `ramt` | 42 |
| `dsp0`–`dsp3` | 54 |
| `ipcon` | 54 |
| `corner` | 0 (unused) |

Each tile's configuration block is always 16 rows tall regardless of type. The `CramIndexConverter` class handles the conversion from tile-local `(bit_x, bit_y)` coordinates to global `(cram_bank, cram_x, cram_y)` coordinates, including the non-trivial permutation applied to top/bottom IO tiles [icepack/icepack.cc:1206-1300]().

Sources: [icepack/icepack.cc:414-428](), [icepack/icepack.cc:1066-1098](), [icepack/icepack.cc:1150-1161](), [icepack/icepack.cc:1206-1300](), [docs/source/format.rst:112-149]()

---

## BRAM Organization

BRAM banks hold the initialization contents of the iCE40 block RAMs. There are 4 BRAM banks, parallel to the 4 CRAM banks. `BramIndexConverter` maps `(tile_x, tile_y, bit_x, bit_y)` to `(bram_bank, bram_x, bram_y)` [icepack/icepack.cc:1302-1340]().

### BRAM Dimensions by Device

| Device | `bram_width` | `bram_height` |
|---|---|---|
| `1k` | 64 | 256 |
| `8k` | 128 | 256 |
| `5k` | 160 | 256 (odd banks: width/2) |
| `u4k` | 80 | 256 |
| `lm4k` | 80 | 256 |
| `384` | 0 | 0 (no BRAM) |

In the bitstream, BRAM is written in 128-row chunks. For non-5k devices, 2 chunks of 128 rows are written per bank. For 5k, the bank width varies between even and odd banks due to the asymmetric layout.

If `FpgaConfig::skip_bram_initialization` is set, the BRAM write commands are omitted entirely [icepack/icepack.cc:583-596]().

Sources: [icepack/icepack.cc:537-598](), [icepack/icepack.cc:1302-1340]()

---

## CRC Algorithm

The bitstream uses CRC-16-CCITT:

| Parameter | Value |
|---|---|
| Polynomial (truncated) | `0x1021` |
| Initial value (after Reset CRC command) | `0xFFFF` |
| Zero padding | None |
| Bit order | MSB first |

The rolling CRC is computed over every byte from the Reset CRC command onward (inclusive of the command byte `0x01 0x05` itself). The `update_crc16` function processes one byte at a time, bit by bit from MSB to LSB [icepack/icepack.cc:182-189]().

The CRC check command (opcode `0x2`) writes the 2-byte CRC value. Because those 2 bytes are fed through `update_crc16` before the check, the rolling CRC will equal `0x0000` if and only if the data is uncorrupted. The `read_bits` parser verifies `crc_value == 0` at that point [icepack/icepack.cc:351-354]().

During `write_bits`, the CRC is written as:

```c
write_byte(ofs, crc_value, file_offset, 0x22);
uint8_t crc_hi = crc_value >> 8, crc_lo = crc_value;
write_byte(ofs, crc_value, file_offset, crc_hi);
write_byte(ofs, crc_value, file_offset, crc_lo);
```

[icepack/icepack.cc:601-605]()

Sources: [icepack/icepack.cc:182-209](), [icepack/icepack.cc:601-605](), [docs/source/format.rst:156-163]()

---

## FpgaConfig and CramIndexConverter Code Entities

**Diagram: Key Structs and Their Roles**

```mermaid
classDiagram
    class FpgaConfig {
        +string device
        +string freqrange
        +string nosleep
        +string warmboot
        +int cram_width
        +int cram_height
        +vector cram
        +int bram_width
        +int bram_height
        +vector bram
        +vector~uint8_t~ initblop
        +bool skip_bram_initialization
        +read_bits(istream)
        +write_bits(ostream)
        +read_ascii(istream, bool)
        +write_ascii(ostream)
        +tile_type(x, y) string
        +tile_width(type) int
        +chip_width() int
        +chip_height() int
    }

    class CramIndexConverter {
        +FpgaConfig fpga
        +int tile_x
        +int tile_y
        +string tile_type
        +int tile_width
        +bool left_right_io
        +bool right_half
        +bool top_half
        +int bank_num
        +int bank_xoff
        +int bank_yoff
        +get_cram_index(bit_x, bit_y, bank, x, y)
    }

    class BramIndexConverter {
        +FpgaConfig fpga
        +int tile_x
        +int tile_y
        +int bank_num
        +int bank_off
        +get_bram_index(bit_x, bit_y, bank, x, y)
    }

    FpgaConfig ..> CramIndexConverter : "used in read_bits / write_bits"
    FpgaConfig ..> BramIndexConverter : "used in read_bits / write_bits"
```

Sources: [icepack/icepack.cc:101-145](), [icepack/icepack.cc:147-180](), [icepack/icepack.cc:1206-1340]()

---

## Full Write Sequence (write_bits)

**Diagram: Command Sequence Emitted by write_bits**

```mermaid
flowchart TD
    A["emit initblop bytes (pre-preamble)"]
    B["emit preamble: 0x7E 0xAA 0x99 0x7E"]
    C["emit 0x51: Set freqrange (low/medium/high)"]
    D["emit 0x01 0x05: Reset CRC → crc_value = 0xFFFF"]
    E["emit 0x92 0x00 flag: Set warmboot/nosleep"]
    F["emit 0x62: Set CRAM bank width (width-1)"]
    G["emit 0x72: Set CRAM bank height (skipped for 5k)"]
    H["emit 0x82 0x00 0x00: Set bank offset = 0"]
    I["loop: cram_bank = 0..3"]
    J["emit 0x72: Set per-bank height (5k only)"]
    K["emit 0x11 bank: Set bank number"]
    L["emit 0x01 0x01: Write CRAM data"]
    M["emit width*height/8 data bytes"]
    N["emit 0x00 0x00: End token"]
    O{"BRAM present?"}
    P["emit 0x62: Set BRAM bank width"]
    Q["emit 0x72 128: Set BRAM chunk height"]
    R["loop: bram_bank = 0..3, offset = 0, 128, ..."]
    S["emit 0x11 bank / 0x82 offset / 0x62 width (5k)"]
    T["emit 0x01 0x03: Write BRAM data"]
    U["emit data bytes + 0x00 0x00"]
    V["emit 0x22 crc_hi crc_lo: CRC check"]
    W["emit 0x01 0x06: Wakeup"]
    X["emit 0x00: Padding"]

    A-->B-->C-->D-->E-->F-->G-->H-->I
    I-->J-->K-->L-->M-->N-->I
    I-->O
    O-- "yes" -->P-->Q-->R-->S-->T-->U-->R
    O-- "no" -->V
    R-->V
    V-->W-->X
```

Sources: [icepack/icepack.cc:432-613]()

---

# Page: ASCII (.asc) Bitstream Format

# ASCII (.asc) Bitstream Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox_colbuf.py](icebox/icebox_colbuf.py)
- [icebox/icebox_diff.py](icebox/icebox_diff.py)
- [icebox/icebox_explain.py](icebox/icebox_explain.py)
- [icebox/icebox_html.py](icebox/icebox_html.py)
- [icebox/icebox_maps.py](icebox/icebox_maps.py)
- [icebox/icebox_stat.py](icebox/icebox_stat.py)
- [icebox/icebox_vlog.py](icebox/icebox_vlog.py)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



## Purpose and Scope

This page documents the ASCII bitstream format (`.asc`) used by all IceStorm tools as the primary human-readable representation of an iCE40 FPGA configuration. The format encodes both configuration RAM (CRAM) and block RAM (BRAM) initialization data using plain text directives and binary-encoded rows.

This page covers the syntax, semantics, and layout of every directive in the `.asc` format, and explains how tile coordinates map to CRAM banks. For the binary `.bin` format that `icepack` converts to and from, see [Binary Bitstream Format](#3.1). For details on what the configuration bits in each tile type mean functionally, see [Logic Tile](#3.3), [IO Tile and PLL](#3.4), and [RAM Tile](#3.5).

---

## Overview

The `.asc` file is the central artifact in the IceStorm toolchain. Every tool that reads or writes an FPGA configuration operates on this format.

**Diagram: .asc Format in the IceStorm Tool Ecosystem**

```mermaid
flowchart LR
    BIN[".bin binary bitstream"]
    ASC[".asc ASCII bitstream"]
    nextpnr["nextpnr-ice40"]
    icetime["icetime"]
    icebox["icebox Python tools"]
    icebram["icebram"]
    iceprog["iceprog"]

    nextpnr -->|"writes"| ASC
    ASC -->|"FpgaConfig::read_ascii"| icepack_r["icepack"]
    icepack_r -->|"FpgaConfig::write_bits"| BIN
    BIN -->|"FpgaConfig::read_bits"| icepack_w["iceunpack"]
    icepack_w -->|"FpgaConfig::write_ascii"| ASC
    ASC --> icetime
    ASC --> icebox
    ASC --> icebram
    BIN --> iceprog
```

Sources: [icepack/icepack.cc:121-127]()

---

## File Structure

An `.asc` file is a sequence of directive lines. Each directive begins with a `.` character. Lines that follow a tile directive until the next `.` directive are data rows for that section.

**Diagram: Directive Ordering in a Typical .asc File**

```mermaid
flowchart TD
    comment_sec["[.comment]"]
    device_sec[".device &lt;type&gt;"]
    warmboot_sec["[.warmboot &lt;setting&gt;]"]
    tile_loop["For each tile (y=0..H+1, x=0..W+1)"]
    tile_sec[".&lt;tile_type&gt;_tile X Y\n16 bit-rows"]
    ram_data_sec["[.ram_data X Y\n16 hex-rows]"]
    extra_bits["[.extra_bit BANK X Y\n...]"]

    comment_sec --> device_sec
    device_sec --> warmboot_sec
    warmboot_sec --> tile_loop
    tile_loop --> tile_sec
    tile_sec -->|"if tile_type == ramb"| ram_data_sec
    ram_data_sec --> tile_loop
    tile_loop -->|"after all tiles"| extra_bits
```

Sources: [icepack/icepack.cc:858-961]()

---

## Directives Reference

| Directive | Required | Arguments | Purpose |
|---|---|---|---|
| `.comment` | No | (body lines until next `.`) | Pre-preamble comment block embedded in `.bin` |
| `.device` | **Yes** | `<type>` | Declares device family; must appear before any tile section |
| `.warmboot` | No | `enabled` or `disabled` | Controls warm boot enable bit; default is `enabled` |
| `.io_tile` | — | `X Y` | IO tile CRAM configuration |
| `.logic_tile` | — | `X Y` | Logic tile CRAM configuration |
| `.ramb_tile` | — | `X Y` | RAM bottom tile CRAM configuration |
| `.ramt_tile` | — | `X Y` | RAM top tile CRAM configuration |
| `.dsp0_tile` .. `.dsp3_tile` | — | `X Y` | DSP tile CRAM (iCE40 UltraPlus only) |
| `.ipcon_tile` | — | `X Y` | IP Connect tile CRAM (iCE40 UltraPlus only) |
| `.ram_data` | — | `X Y` | BRAM initialization data (immediately follows `.ramb_tile`) |
| `.extra_bit` | — | `BANK CRAM_X CRAM_Y` | Sets a single CRAM bit not belonging to any tile |
| `.sym` | — | (any) | Symbol annotation; silently ignored by `icepack` |

Sources: [icepack/icepack.cc:615-856]()

---

## `.device` Directive

The `.device` directive must appear exactly once, before any tile section. It sets the device family, which determines the CRAM and BRAM dimensions and the tile grid layout.

```
.device 1k
```

### CRAM and BRAM Dimensions by Device

| Device | Tile Grid (W×H) | CRAM Width | CRAM Height | BRAM Width | BRAM Height |
|---|---|---|---|---|---|
| `384` | 6×8 | 182 | 80 | — | — |
| `1k` | 12×16 | 332 | 144 | 64 | 256 |
| `lm4k` | 24×20 | 656 | 176 | 80 | 256 |
| `u4k` | 24×20 | 692 | 176 | 80 | 256 |
| `5k` | 24×30 | 692 | 336 | 160 | 256 |
| `8k` | 32×32 | 872 | 272 | 128 | 256 |

*Tile grid dimensions exclude the surrounding row/column of IO tiles.*

Sources: [icepack/icepack.cc:664-742](), [icepack/icepack.cc:1066-1098]()

---

## `.comment` Directive

The `.comment` section contains free-form text and is re-embedded into the pre-preamble area of the binary `.bin` file (`FpgaConfig::initblop`). Tools such as `icepack` use this to carry comments from the ASCII file into the binary.

```
.comment
Created by nextpnr-ice40
Timestamp: 2024-01-01
.device 1k
```

The body continues until the next line starting with `.`. When `write_ascii` reconstructs the `.comment` block from `initblop`, it encodes null bytes as line separators.

Sources: [icepack/icepack.cc:641-662](), [icepack/icepack.cc:863-878]()

---

## `.warmboot` Directive

Controls whether the iCE40 warm boot feature is enabled. The default when absent is `enabled`.

```
.warmboot disabled
```

Valid values: `enabled`, `disabled`.

Note: the `nosleep` flag (which shares the same binary byte as warmboot) is not stored in the `.asc` file; it is injected by `icepack` at pack time via a command-line flag. See [icepack and iceunpack](#2.1) for details.

Sources: [icepack/icepack.cc:744-754]()

---

## Tile Sections

### Section Header

Each tile section begins with a directive naming the tile type and its (X, Y) coordinate in the tile grid:

```
.logic_tile 4 7
```

### Tile Types and Bit Widths

The number of bit columns in each data row depends on tile type:

| Tile Type | Bit-row Width | Header Directive |
|---|---|---|
| `io` | 18 | `.io_tile X Y` |
| `logic` | 54 | `.logic_tile X Y` |
| `ramb` | 42 | `.ramb_tile X Y` |
| `ramt` | 42 | `.ramt_tile X Y` |
| `dsp0`–`dsp3` | 54 | `.dsp{0-3}_tile X Y` |
| `ipcon` | 54 | `.ipcon_tile X Y` |
| `corner` | — | *(skipped; not emitted)* |

Sources: [icepack/icepack.cc:1150-1161]()

### Bit Row Encoding

Following the header, exactly **16 rows** of bits are written. Each row is a string of `0` and `1` characters, `tile_width` characters wide (no spaces).

```
.logic_tile 4 7
000000000000000000000000000000000000000000000000000000
000000000000000000000000000000000000000000000000000000
010100000000000000000000000000000000100000000000000000
000000000000000000000000000000000000000000000000000000
...
```

- Row index 0 corresponds to `bit_y = 0` within the tile.
- Column index 0 corresponds to `bit_x = 0` within the tile.
- A `1` character at `(bit_x, bit_y)` means that CRAM bit is set.

`icepack`'s `read_ascii` iterates these rows and calls `CramIndexConverter::get_cram_index(bit_x, bit_y, ...)` to find the corresponding CRAM bank and coordinates.

Sources: [icepack/icepack.cc:778-793]()

### CRAM Bank Mapping

The iCE40 CRAM is split into 4 banks. The bank a tile belongs to depends on whether it is in the top/bottom and left/right halves of the chip. The `CramIndexConverter` struct performs this translation.

**Diagram: Tile Coordinate to CRAM Bank Mapping (CramIndexConverter)**

```mermaid
flowchart TD
    tile_xy["tile (x, y)"]
    right_half["right_half = x > chip_width/2"]
    top_half["top_half = y > chip_height/2"]
    bank_num["bank_num = 0\nif top_half: bank_num |= 1\nif right_half: bank_num |= 2"]
    bank0["Bank 0\nbottom-left"]
    bank1["Bank 1\ntop-left"]
    bank2["Bank 2\nbottom-right"]
    bank3["Bank 3\ntop-right"]
    cram_xy["(cram_bank, cram_x, cram_y)\nvia get_cram_index()"]

    tile_xy --> right_half
    tile_xy --> top_half
    right_half --> bank_num
    top_half --> bank_num
    bank_num -->|"0"| bank0
    bank_num -->|"1"| bank1
    bank_num -->|"2"| bank2
    bank_num -->|"3"| bank3
    bank0 --> cram_xy
    bank1 --> cram_xy
    bank2 --> cram_xy
    bank3 --> cram_xy
```

Sources: [icepack/icepack.cc:1206-1290]()

---

## `.ram_data` Section

The `.ram_data` section immediately follows the `.ramb_tile` section for the same (X, Y) coordinate and encodes the BRAM initialization data.

```
.ram_data 3 1
0000000000000000000000000000000000000000000000000000000000000000
0000000000000000000000000000000000000000000000000000000000000000
...
```

- **16 rows** follow the header.
- Each row is **64 hexadecimal characters** (= 256 bits = one 256-bit slice of the 4096-bit BRAM cell).
- Characters are ordered MSB-first (leftmost character encodes the highest-address bits of that row).
- The 16 rows together encode the full 4096-bit content of one `SB_RAM40_4K` block.

### Hex-to-Bit Mapping

Each hex character encodes 4 bits. The `read_ascii` loop iterates `bit_x` from 252 down to 0 in steps of 4, and `ch_idx` from 0 upward, so the leftmost hex character maps to the highest `bit_x` address:

```
character position 0  → bit_x = 252..255  (most significant)
character position 63 → bit_x = 0..3      (least significant)
```

The resulting bits are mapped via `BramIndexConverter::get_bram_index` to `(bram_bank, bram_x, bram_y)`.

Sources: [icepack/icepack.cc:796-835](), [icepack/icepack.cc:915-941]()

---

## `.extra_bit` Directive

Configuration bits that cannot be attributed to any tile (e.g., global routing bits, certain device-level settings) are emitted as individual `.extra_bit` entries after all tile sections:

```
.extra_bit 0 197 12
```

Arguments:
- `BANK` — CRAM bank index (0–3)
- `CRAM_X` — column within the bank
- `CRAM_Y` — row within the bank

`write_ascii` emits an `.extra_bit` for every CRAM bit that is set but was not covered by any tile section's bit grid. `read_ascii` directly sets the named CRAM coordinate.

Sources: [icepack/icepack.cc:837-847](), [icepack/icepack.cc:944-948]()

---

## `.sym` Directive

The `.sym` directive is silently skipped by `icepack`'s `read_ascii`. It is written by place-and-route tools to annotate nets with symbolic names, and is consumed by `icebox_vlog.py` for symbol lookup when the `-L` flag is used.

Sources: [icepack/icepack.cc:849-850]()

---

## Complete Format: Annotated Example

```
.comment
Generated by nextpnr-ice40
.device 1k
.warmboot disabled

.io_tile 0 1
000000000000000000   ← row B0 (18 bits wide)
000000000000000000   ← row B1
...                  ← rows B2–B15 (16 rows total)

.logic_tile 1 1
000000000000000000000000000000000000000000000000000000  ← 54 bits wide
...

.ramb_tile 3 1
000000000000000000000000000000000000000000  ← 42 bits wide
...

.ram_data 3 1
0000000000000000000000000000000000000000000000000000000000000000  ← 64 hex chars
...                  ← 16 rows total

.ramt_tile 3 2
...

.extra_bit 0 197 12
.extra_bit 2 338 67
```

---

## Format Parsing in Code

**Diagram: read_ascii / write_ascii Dispatch on Directive Type**

```mermaid
flowchart TD
    line["getline(ifs, line)"]
    cmd["parse command token"]

    cmd -->|".comment"| comment_handler["build initblop\nfrom body lines"]
    cmd -->|".device"| device_handler["set device string\nresize cram[][] and bram[][]"]
    cmd -->|".warmboot"| warmboot_handler["set this->warmboot"]
    cmd -->|".io_tile\n.logic_tile\n.ramb_tile\n.ramt_tile\n.dsp*_tile\n.ipcon_tile"| tile_handler["CramIndexConverter cic(this, x, y)\nread 16 rows\ncic.get_cram_index(bit_x, bit_y, ...)"]
    cmd -->|".ram_data"| ram_handler["BramIndexConverter bic(this, x, y)\nread 16 hex rows\nbic.get_bram_index(bit_x, bit_y, ...)"]
    cmd -->|".extra_bit"| extra_handler["cram[bank][cram_x][cram_y] = true"]
    cmd -->|".sym"| sym_handler["continue (silently skip)"]

    line --> cmd
```

Sources: [icepack/icepack.cc:629-855]()

The two key helper structs that convert between tile-local bit coordinates and CRAM/BRAM addresses are:

| Struct | File | Role |
|---|---|---|
| `CramIndexConverter` | [icepack/icepack.cc:147-168]() | Translates `(tile_x, tile_y, bit_x, bit_y)` → `(cram_bank, cram_x, cram_y)` |
| `BramIndexConverter` | [icepack/icepack.cc:170-180]() | Translates `(tile_x, tile_y, bit_x, bit_y)` → `(bram_bank, bram_x, bram_y)` |

Both are used symmetrically in `read_ascii` (to store bits) and `write_ascii` (to read bits back out).

---

## Consumers of the .asc Format

Beyond `icepack` / `iceunpack`, the following tools read `.asc` files directly:

| Tool | How It Uses .asc |
|---|---|
| `icetime` | Reads tile configuration to trace timing paths |
| `icebox` (`icebox.iceconfig.read_file`) | Loads full chip state; base of all Python analysis tools |
| `icebram` (`AscFile::load_config`) | Scans `.ram_data` and `.ramt_tile` sections to find and replace BRAM content |
| `icebox_explain.py` | Reads `.asc`, prints human-readable meaning of each set bit |
| `icebox_diff.py` | Reads two `.asc` files and diffs them tile-by-tile |
| `icebox_vlog.py` | Reconstructs a Verilog netlist from the `.asc` configuration |
| `icebox_colbuf.py` | Reads and optionally patches column buffer control bits |

Sources: [icebram/icebram.cc:389-422](), [icebox/icebox_explain.py:158-180](), [icebox/icebox_diff.py:103-106](), [icebox/icebox_colbuf.py:60-63]()

---

# Page: Logic Tile

# Logic Tile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)

</details>



This page documents the internal architecture of iCE40 logic tiles: their logic cells, LUT configuration bits, carry chain, flip-flop controls, local interconnect tracks, and span-wire routing resources. It also describes the tile-level control bits (`NegClk`, `CarryInSet`, `ColBufCtrl`) and how these structures are represented in the IceStorm codebase.

For the binary and ASCII representations of tile configuration data, see [Bitstream Format](#3) and [ASCII (.asc) Bitstream Format](#3.2). For IO tile architecture, see [IO Tile and PLL](#3.4). For how the tile database is generated from fuzzing, see [Fuzzing and Database Generation](#4).

---

## Overview

A logic tile is the primary compute resource of the iCE40 FPGA fabric. Each logic tile contains one **logic block** with **8 logic cells** (`lutff_0` through `lutff_7`). In the iCE40 1k device, most interior tile positions are logic tiles; the exceptions are RAM tile columns. In the `.asc` bitstream format, logic tiles appear as `.logic_tile X Y` sections.

In `icebox.py`, logic tiles are stored in `iceconfig.logic_tiles`, a dict keyed by `(x, y)` coordinate. Each entry is a list of 16 strings, each 54 characters wide — reflecting the 54-column CRAM configuration block for a logic tile.

The tile database entries for the 1k, 8k, and 5k devices are stored separately in `icebox.py` as `logictile_db`, `logictile_8k_db`, and `logictile_5k_db` respectively. The correct database is selected by `iceconfig.tile_db(x, y)`.

Sources: [icebox/icebox.py:85-99](), [icebox/icebox.py:421-455](), [docs/source/logic_tile.rst:1-10]()

---

## Logic Tile Data Layout in CRAM

Each logic tile occupies a 54-column × 16-row region of CRAM. The 16 rows are indexed `B0` through `B15`. The 54 columns are indexed `[0]` through `[53]`. Routing and buffer configuration bits occupy columns 0–35, while logic cell (`LC_i`) configuration bits occupy columns 36–53 (rows 0–15 across two row pairs per cell).

In the `iceconfig`, a tile at `(x, y)` is accessed via `iceconfig.logic_tiles[(x,y)]`, which returns a list of 16 strings (`["0"*54, ...]`).

Sources: [icebox/icebox.py:85-99](), [docs/source/format.rst:111-149]()

---

## Logic Block: 8 Logic Cells

### Structure

Each logic tile contains 8 logic cells, referred to as `lutff_0` through `lutff_7`. Each logic cell contains:

- A **4-input look-up table (LUT)** with inputs `in_0`, `in_1`, `in_2`, `in_3`
- A **carry unit**
- A **D flip-flop (DFF)**

**Tile-level shared signals** (all 8 cells share):

| Signal Name | Description |
|---|---|
| `lutff_global/clk` | Clock input |
| `lutff_global/cen` | Clock enable |
| `lutff_global/s_r` | Synchronous/asynchronous set or reset |
| `NegClk` | Polarity bit: switches all 8 FFs to negative-edge mode |

**Per-cell outputs:**

| Net Name | Description |
|---|---|
| `lutff_i/out` | Output of cell `i` (after the FF, or LUT output if DFF disabled) |
| `lutff_i/lout` | LUT output before the FF (only visible via LUT cascade) |
| `lutff_i/cout` | Carry output of cell `i` |

Sources: [docs/source/logic_tile.rst:202-232]()

### Logic Cell Block Diagram

**Diagram: Single Logic Cell (lutff_i) Internal Structure**

```mermaid
graph TD
    in0["lutff_i/in_0"]
    in1["lutff_i/in_1"]
    in2["lutff_i/in_2"]
    in3["lutff_i/in_3"]
    LUT["LUT (LC_i[0..19])"]
    lout["lutff_i/lout"]
    DFF["DFF\n(LC_i[9]=DffEnable)"]
    out["lutff_i/out"]
    CU["Carry Unit"]
    cout["lutff_i/cout"]
    prev_cout["lutff_(i-1)/cout\nor carry_in_mux"]

    in0 --> LUT
    in1 --> LUT
    in2 --> LUT
    in3 --> LUT
    LUT --> lout
    lout --> DFF
    DFF --> out
    lout --> out

    in1 --> CU
    in2 --> CU
    prev_cout --> CU
    CU --> cout
```

Sources: [docs/source/logic_tile.rst:202-232]()

---

## LUT Configuration

Each LUT is a 16-entry truth table encoded in 16 bits of the `LC_i` configuration word. The LUT evaluates:

| in_3 | in_2 | in_1 | in_0 | lout |
|------|------|------|------|------|
| 0 | 0 | 0 | 0 | `LC_i[4]` |
| 0 | 0 | 0 | 1 | `LC_i[14]` |
| 0 | 0 | 1 | 0 | `LC_i[15]` |
| 0 | 0 | 1 | 1 | `LC_i[5]` |
| 0 | 1 | 0 | 0 | `LC_i[6]` |
| 0 | 1 | 0 | 1 | `LC_i[16]` |
| 0 | 1 | 1 | 0 | `LC_i[17]` |
| 0 | 1 | 1 | 1 | `LC_i[7]` |
| 1 | 0 | 0 | 0 | `LC_i[3]` |
| 1 | 0 | 0 | 1 | `LC_i[13]` |
| 1 | 0 | 1 | 0 | `LC_i[12]` |
| 1 | 0 | 1 | 1 | `LC_i[2]` |
| 1 | 1 | 0 | 0 | `LC_i[1]` |
| 1 | 1 | 0 | 1 | `LC_i[11]` |
| 1 | 1 | 1 | 0 | `LC_i[10]` |
| 1 | 1 | 1 | 1 | `LC_i[0]` |

Unconnected LUT inputs are driven low. The unconnected set/reset is driven low; the unconnected clock enable is driven high.

Sources: [docs/source/logic_tile.rst:294-315]()

---

## LC_i Configuration Bits Layout

Each logic cell `i` (0–7) has 20 configuration bits named `LC_i[0]` through `LC_i[19]`. They are distributed across CRAM rows in pairs. The bit positions in the tile's CRAM rows are:

| Bit | LC_0 | LC_1 | LC_2 | LC_3 | LC_4 | LC_5 | LC_6 | LC_7 |
|-----|------|------|------|------|------|------|------|------|
| `LC_i[0]` | B0[36] | B2[36] | B4[36] | B6[36] | B8[36] | B10[36] | B12[36] | B14[36] |
| `LC_i[1]` | B0[37] | B2[37] | B4[37] | B6[37] | B8[37] | B10[37] | B12[37] | B14[37] |
| `LC_i[8]` | B0[44] | B2[44] | B4[44] | B6[44] | B8[44] | B10[44] | B12[44] | B14[44] |
| `LC_i[9]` | B0[45] | B2[45] | B4[45] | B6[45] | B8[45] | B10[45] | B12[45] | B14[45] |
| `LC_i[10]` | B1[36] | B3[36] | B5[36] | B7[36] | B9[36] | B11[36] | B13[36] | B15[36] |
| `LC_i[19]` | B1[45] | B3[45] | B5[45] | B7[45] | B9[45] | B11[45] | B13[45] | B15[45] |

(Full table in [docs/source/logic_tile.rst:238-280]())

The four semantically significant bits per cell are:

| Bit | Name | Meaning |
|-----|------|---------|
| `LC_i[8]` | `CarryEnable` | Must be set when carry logic is used |
| `LC_i[9]` | `DffEnable` | Enables the output flip-flop |
| `LC_i[18]` | `Set_NoReset` | When set, the set/reset signal performs a set (not reset) |
| `LC_i[19]` | `AsyncSetReset` | When set, the set/reset signal is asynchronous |

The remaining 16 bits (`LC_i[0..7]` and `LC_i[10..17]`) encode the LUT truth table as shown above.

Sources: [docs/source/logic_tile.rst:238-293]()

---

## Carry Chain

The carry unit in each cell computes:

```
lutff_i/cout = (lutff_i/in_1 + lutff_i/in_2 + lutff_(i-1)/cout) > 1
```

For `i=0`, the third carry input is `carry_in_mux`. The `carry_in_mux` can be:
- Constant 0 (default when no driver)
- Constant 1 (via `CarryInSet` tile-level bit)
- The `lutff_7/cout` signal from the logic tile directly below (via routing buffer)

The carry chain propagates vertically between tiles. `follow_net` in `icebox.py` models this:

- `carry_in` in tile `(x, y)` is connected to `lutff_7/cout` in tile `(x, y-1)` when `y > 1`
- `lutff_7/cout` in tile `(x, y)` connects to `carry_in` in tile `(x, y+1)` when `y+1 < max_y`

Sources: [docs/source/logic_tile.rst:221-232](), [icebox/icebox.py:695-699]()

---

## Flip-Flop Configuration

Each logic cell has a flip-flop that can be enabled individually via `LC_i[9]` (`DffEnable`). When enabled, `lutff_i/out` is the registered version of `lutff_i/lout`. When disabled, `lutff_i/out` passes the LUT output combinatorially.

**Tile-level FF control bits** (affect all 8 cells in a tile):

| Bit Name | Effect |
|----------|--------|
| `NegClk` | All 8 FFs use negative clock edge instead of positive edge |
| `CarryInSet` | Drives `carry_in_mux` high |

**Per-cell FF control bits:**

| Bit | Effect |
|-----|--------|
| `LC_i[9]` (`DffEnable`) | Enables the flip-flop for cell `i` |
| `LC_i[18]` (`Set_NoReset`) | Set/reset input performs set instead of reset |
| `LC_i[19]` (`AsyncSetReset`) | Set/reset is asynchronous |

Clock, clock enable, and set/reset routing is a tile-level concern: all 8 cells share `lutff_global/clk`, `lutff_global/cen`, and `lutff_global/s_r`.

Sources: [docs/source/logic_tile.rst:205-232]()

---

## Special LUT Input Modes

### Carry Input to in_3

`lutff_i/in_3` can be configured to be driven by `lutff_(i-1)/cout` (or `carry_in_mux` for `i=0`) instead of the local track routing. This is represented in the tile database as a routing buffer entry that connects the carry output to `in_3`.

### LUT Cascade via in_2

`lutff_i/in_2` for `i > 0` can be configured to be driven by `lutff_(i-1)/lout`, the raw (pre-FF) LUT output of the previous cell. This creates a cascade that allows building wider combinational functions. This is the `LC_i[x]_inmux02_5` cascade bit referenced in the UltraPlus documentation.

Sources: [docs/source/logic_tile.rst:213-220](), [docs/source/ultraplus.rst:163-180]()

---

## Local Tracks

### Overview

Local tracks are the intermediate routing layer between the global span-wires and the logic cell inputs. Every logic tile has **32 local tracks**, organized as 4 groups of 8: `local_g0_0` through `local_g3_7`.

Routing into local tracks is a **two-stage process**:
1. A span-wire or neighbour output signal is buffered onto a local track.
2. The local track is buffered onto a logic cell input (`lutff_i/in_j`).

### Span-Wire and Neighbour Sources to Local Tracks

Each local track is driven by one buffer with a 5-bit configuration field: 1 enable bit + 4 selection bits, selecting from 16 possible input sources. The mix of available sources is different for each local track.

For example, the 16 sources selectable for `local_g0_0` include span wires (`sp4_r_v_b_24`, `sp4_v_b_16`, `sp4_h_r_0`, `sp12_h_r_0`, etc.) and neighbour outputs (`neigh_op_bot_0`, `neigh_op_top_0`, `neigh_op_lft_0`, `neigh_op_bnr_0`, `lutff_0/out`).

### Local Tracks to Logic Cell Inputs

Each logic cell input (`lutff_i/in_j`) is driven by a buffer selecting from 16 local tracks. The selection again uses a 5-bit configuration field.

For `lutff_0/in_0`, the 16 selectable local tracks are `local_g0_0`, `local_g2_0`, `local_g1_1`, `local_g3_1`, `local_g0_2`, `local_g2_2`, `local_g1_3`, `local_g3_3`, `local_g0_4`, `local_g2_4`, `local_g1_5`, `local_g3_5`, `local_g0_6`, `local_g2_6`, `local_g1_7`, `local_g3_7`.

### Global Nets to Local Tracks

The 8 global nets (`glb_netwk_0` through `glb_netwk_7`) can be routed to local tracks via the `glb2local_0` through `glb2local_3` intermediate nets. The clock, clock enable, and set/reset inputs can also be driven directly from one of 4 global nets or one of 4 local tracks.

Sources: [docs/source/logic_tile.rst:113-201]()

---

## Span-4 and Span-12 Routing Wires

**Diagram: Routing Resource Hierarchy in a Logic Tile**

```mermaid
graph TD
    subgraph "Span Wires (Inter-tile)"
        SP4H["sp4_h_l/r_*\n(48 horizontal span-4)"]
        SP4V["sp4_v_t/b_*\nsp4_r_v_b_*\n(48+48 vertical span-4)"]
        SP12H["sp12_h_l/r_*\n(24 horizontal span-12)"]
        SP12V["sp12_v_t/b_*\n(24 vertical span-12)"]
    end
    subgraph "Neighbour Outputs"
        NEIGH["neigh_op_bot/top/lft/rgt/bnl/bnr/tnl/tnr_*"]
    end
    subgraph "Global Nets"
        GLB["glb_netwk_0..7\nvia glb2local_0..3"]
    end
    subgraph "Local Tracks (32 wires)"
        LT["local_g0_0..local_g3_7"]
    end
    subgraph "Logic Cell Inputs"
        IN0["lutff_i/in_0"]
        IN1["lutff_i/in_1"]
        IN2["lutff_i/in_2"]
        IN3["lutff_i/in_3"]
    end

    SP4H --> LT
    SP4V --> LT
    SP12H --> LT
    SP12V --> LT
    NEIGH --> LT
    GLB --> LT
    LT --> IN0
    LT --> IN1
    LT --> IN2
    LT --> IN3
```

Sources: [docs/source/logic_tile.rst:1-120]()

### Span-4 Horizontal

The 48 horizontal span-4 connections are named `sp4_h_l_0` to `sp4_h_l_47` on the left side of the cell and `sp4_h_r_0` to `sp4_h_r_47` on the right. The lower 36 wires on the left (`sp4_h_l_0` to `sp4_h_l_35`) are connected to `sp4_h_r_12` to `sp4_h_r_47` on the right (pairwise crossed). IceStorm normalizes these to `sp4_h_r_0` through `sp4_h_r_35`. The wires `sp4_h_l_36` to `sp4_h_l_47` and `sp4_h_r_0` to `sp4_h_r_11` terminate in the cell.

A wire spans 4 cells: `sp4_h_r_0` in cell `(x, y)` is named `sp4_h_l_0` / `sp4_h_r_13` in `(x+1, y)`, `sp4_h_l_13` / `sp4_h_r_24` in `(x+2, y)`, `sp4_h_l_24` / `sp4_h_r_37` in `(x+3, y)`, and `sp4_h_l_37` in `(x+4, y)`.

### Span-4 Vertical

48 connections on top (`sp4_v_t_0` to `sp4_v_t_47`) and 48 on bottom (`sp4_v_b_0` to `sp4_v_b_47`). The wires `sp4_v_t_0` to `sp4_v_t_35` are connected to `sp4_v_b_12` to `sp4_v_b_47` (pairwise crossed). IceStorm normalizes these to `sp4_v_b_12` to `sp4_v_b_47`.

Additionally, each cell has access to the `sp4_v_b_0` to `sp4_v_b_47` of its right neighbour — named `sp4_r_v_b_0` to `sp4_r_v_b_47` — giving vertical span-4 wires access to 9 cells total.

In `icebox.py`, the `follow_net` function handles vertical span-4 propagation using `sp4v_normalize` and the `sp4_r_v_b_*` → `sp4_v_b_*` transformation.

### Span-12 Horizontal and Vertical

24 connections per side. `sp12_v_t_0` to `sp12_v_t_21` connect to `sp12_v_b_2` to `sp12_v_b_23` (pairwise crossed). The terminating wires are `sp12_v_b_0`, `sp12_v_b_1`, `sp12_v_t_22`, `sp12_v_t_23`. Wire names are normalized to `sp12_v_b_2` to `sp12_v_b_23` (vertical) and `sp12_h_r_2` to `sp12_h_r_23` (horizontal).

Sources: [docs/source/logic_tile.rst:17-112](), [icebox/icebox.py:707-718]()

---

## Neighbour Output Connections

A logic tile broadcasts each of its 8 `lutff_i/out` signals to its 8 surrounding neighbours. This mechanism is called the **neighbour output** network. The direction naming uses compass-style suffixes relative to the *receiving* tile:

| Net Name Pattern | Meaning |
|---|---|
| `neigh_op_bot_i` | Output `i` of the tile directly below |
| `neigh_op_top_i` | Output `i` of the tile directly above |
| `neigh_op_lft_i` | Output `i` of the tile to the left |
| `neigh_op_rgt_i` | Output `i` of the tile to the right |
| `neigh_op_bnl_i` | Output `i` of the tile below-and-left |
| `neigh_op_bnr_i` | Output `i` of the tile below-and-right |
| `neigh_op_tnl_i` | Output `i` of the tile above-and-left |
| `neigh_op_tnr_i` | Output `i` of the tile above-and-right |

In `icebox.py`, `follow_funcnet` and `lookup_funcnet` handle the mapping between a tile's `lutff_i/out` and the `neigh_op_*_i` names in neighbouring tiles.

Sources: [icebox/icebox.py:531-586](), [docs/source/logic_tile.rst:113-120]()

---

## ColBufCtrl Bits

### Purpose

Each logic tile has **8 `ColBufCtrl` bits**, one per global net. In most tiles these bits are inactive. In specific tile rows they control which global nets are distributed down and/or up through the column of tiles.

For the **1k device**, the active rows are 4, 5, 12, and 13. For RAM tile columns the active rows are 3, 5, 11, and 13. For the **8k device**, active rows are 8, 9, 24, and 25.

The `colbuf_db` method in `iceconfig` returns a list of tuples `(src_x, src_y, dst_x, dst_y)` mapping source tiles (where `ColBufCtrl` bits are effective) to destination tiles (which receive the global nets). For example:

```python
# 1k device colbuf_db logic (from icebox.py)
if  0 <= y <=  4: src_y =  4
if  5 <= y <=  8: src_y =  5
if  9 <= y <= 12: src_y = 12
if 13 <= y <= 17: src_y = 13
```

### Code Mapping

**Diagram: ColBufCtrl Data Flow in icebox.py**

```mermaid
graph LR
    colbuf_db["iceconfig.colbuf_db()"]
    logictile_db["logictile_db\n(tile database entries)"]
    tileconfig["tileconfig(tile)"]
    ColBufCtrl["ColBufCtrl bit\n(in tile CRAM)"]
    glb_netwk["glb_netwk_0..7\n(global net distribution)"]

    colbuf_db --> |"src/dst tile mapping"| glb_netwk
    logictile_db --> |"ColBufCtrl entries"| tileconfig
    tileconfig --> |"bit match"| ColBufCtrl
    ColBufCtrl --> glb_netwk
```

Sources: [icebox/icebox.py:284-362](), [docs/source/io_tile.rst:286-299]()

---

## NegClk and Icegate Bits

### NegClk

`NegClk` is a single tile-level bit that switches all 8 flip-flops in the tile to negative-edge clocking. It is stored in the tile's CRAM and is listed as a function entry in `logictile_db`. This bit is classified by `database.py` in the fuzzing pipeline.

When set, the global clock signal on `lutff_global/clk` is effectively inverted before reaching all 8 FFs.

### Icegate

`Icegate` is a feature where the clock enable signal to a set of logic cells can be gated. In the context of the PLL, enabling `Icegate` for a PLL output means the clock enable input of the IO block's input path is used as a gate. This is referenced in the IO tile documentation as the `ICEGATE` function enabled by setting certain IO block input pin types to `PIN_INPUT_LATCH`.

These bits are distinct from the `LC_i` per-cell bits and are tracked separately in the tile database.

Sources: [docs/source/logic_tile.rst:229-232](), [docs/source/io_tile.rst:87-92](), [docs/source/io_tile.rst:474-479]()

---

## Code Entity Map

**Diagram: Logic Tile Concepts to Code Entities**

```mermaid
graph TD
    subgraph "icebox.py"
        logic_tiles["iceconfig.logic_tiles\ndict[(x,y)] = [str*16]"]
        logictile_db["logictile_db\n(1k tile entry list)"]
        logictile_8k_db["logictile_8k_db\n(8k tile entry list)"]
        logictile_5k_db["logictile_5k_db\n(5k tile entry list)"]
        tile_db["iceconfig.tile_db(x,y)\n-> selects correct db"]
        colbuf_db["iceconfig.colbuf_db()\n-> ColBufCtrl src/dst"]
        follow_net["iceconfig.follow_net(netspec)\n-> carry_in, lutff_7/cout propagation"]
        follow_funcnet["iceconfig.follow_funcnet(x,y,func)\n-> neigh_op_* resolution"]
        tileconfig["tileconfig(tile)\n-> bit match helper"]
    end

    subgraph "CRAM structure"
        rows["16 rows (B0..B15)"]
        cols["54 columns per row"]
        LC_bits["LC_i[0..19] at cols 36-53"]
        routing_bits["Routing/buffer bits at cols 0-35"]
    end

    subgraph "Net names"
        lutff_in["lutff_i/in_0..in_3"]
        lutff_out["lutff_i/out"]
        lutff_cout["lutff_i/cout"]
        local_g["local_g0_0..local_g3_7"]
        sp4["sp4_h_r_*, sp4_v_b_*, sp4_r_v_b_*"]
        sp12["sp12_h_r_*, sp12_v_b_*"]
        neigh["neigh_op_bot/top/lft/rgt/bnl/bnr/tnl/tnr_i"]
        global_clk["lutff_global/clk, /cen, /s_r"]
    end

    logic_tiles --> rows
    rows --> cols
    cols --> LC_bits
    cols --> routing_bits
    tile_db --> logictile_db
    tile_db --> logictile_8k_db
    tile_db --> logictile_5k_db
    logictile_db --> routing_bits
    LC_bits --> lutff_in
    routing_bits --> local_g
    local_g --> lutff_in
    sp4 --> local_g
    sp12 --> local_g
    neigh --> local_g
    lutff_out --> neigh
    lutff_cout --> follow_net
    follow_funcnet --> neigh
```

Sources: [icebox/icebox.py:421-455](), [icebox/icebox.py:531-586](), [icebox/icebox.py:688-776](), [docs/source/logic_tile.rst:1-327]()

---

## Summary of Logic Tile Configuration Bits

| Category | Bits / Nets | Scope |
|---|---|---|
| LUT truth table | `LC_i[0..7]`, `LC_i[10..17]` | Per cell |
| Carry enable | `LC_i[8]` | Per cell |
| DFF enable | `LC_i[9]` | Per cell |
| Set/Reset mode | `LC_i[18]`, `LC_i[19]` | Per cell |
| Clock polarity | `NegClk` | Per tile (all 8 cells) |
| Carry-in high | `CarryInSet` | Per tile |
| Global net column gating | `ColBufCtrl[0..7]` | Per tile (active rows only) |
| LUT inputs | `lutff_i/in_0..in_3` | Per cell (from local tracks) |
| Shared clock/CE/SR | `lutff_global/clk`, `/cen`, `/s_r` | Per tile |
| Carry chain | `lutff_i/cout`, `carry_in`, `carry_in_mux` | Vertical chain |
| Cell outputs | `lutff_i/out`, `lutff_i/lout` | Per cell |

Sources: [docs/source/logic_tile.rst:205-315](), [icebox/icebox.py:284-362]()

---

# Page: IO Tile and PLL

# IO Tile and PLL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icefuzz/pinloc/pinloc-1k-cb132.sh](icefuzz/pinloc/pinloc-1k-cb132.sh)
- [icefuzz/pinloc/pinloc-1k-qn84.sh](icefuzz/pinloc/pinloc-1k-qn84.sh)
- [icefuzz/pinloc/pinloc-1k-tq144.sh](icefuzz/pinloc/pinloc-1k-tq144.sh)
- [icefuzz/pinloc/pinloc-1k-vq100.sh](icefuzz/pinloc/pinloc-1k-vq100.sh)
- [icefuzz/pinloc/pinloc-4k-cb132.sh](icefuzz/pinloc/pinloc-4k-cb132.sh)
- [icefuzz/pinloc/pinloc-4k-tq144.sh](icefuzz/pinloc/pinloc-4k-tq144.sh)
- [icefuzz/pinloc/pinloc-8k-cb132.sh](icefuzz/pinloc/pinloc-8k-cb132.sh)
- [icefuzz/pinloc/pinloc-8k-cm225.sh](icefuzz/pinloc/pinloc-8k-cm225.sh)
- [icefuzz/pinloc/pinloc-8k-ct256.sh](icefuzz/pinloc/pinloc-8k-ct256.sh)
- [icefuzz/pinloc/pinlocdb.py](icefuzz/pinloc/pinlocdb.py)

</details>



## Purpose and Scope

This page documents the IO tile architecture in iCE40 FPGAs as represented in IceStorm, covering: the two IO blocks per tile implementing `SB_IO`, PIN_TYPE configuration encoding, `IoCtrl` bits (IE, REN, LVDS), global net connections, the `io_global/latch` mechanism, `SB_WARMBOOT`, and the `PLLCONFIG_*` bits distributed across IO tiles for PLL configuration.

For the binary and ASCII bitstream container formats, see [3](#3) and [3.1](#3.1)/[3.2](#3.2). For logic tile internals, see [3.3](#3.3). For RAM tile internals, see [3.5](#3.5). For UltraPlus DSP and IP tiles that replace left/right IO tiles on `5k`/`u4k`, see [3.6](#3.6).

---

## IO Tile Position and Storage

IO tiles occupy the perimeter of the FPGA grid. In `icebox.py`, they are stored in the `io_tiles` dict of `iceconfig`, keyed by `(x, y)` tuples. Each entry is a list of 16 strings, each 18 characters wide (18 CRAM bits per row, 16 rows = 288 bits per tile).

| Edge | Condition | Note |
|---|---|---|
| Bottom | y = 0 | present on all devices |
| Top | y = max_y | present on all devices |
| Left | x = 0 | absent on `5k`/`u4k` (DSP/IPCON instead) |
| Right | x = max_x | absent on `5k`/`u4k` |

The `tile_type()` method returns `"IO"` for all perimeter tiles. The `tile_db()` method dispatches to the correct database depending on position:

| Position | Database |
|---|---|
| Left edge (x=0) | `iotile_l_db` |
| Right edge (x=max_x) | `iotile_r_db` |
| Bottom edge (y=0) | `iotile_b_db` (or `iotile_b_5k_db` for 5k/u4k) |
| Top edge (y=max_y) | `iotile_t_db` (or `iotile_t_5k_db` for 5k/u4k) |

Sources: [icebox/icebox.py:421-455](), [icebox/icebox.py:457-471]()

---

## IO Block Structure

Each IO tile contains two IO blocks (`io_0` and `io_1`), each implementing the `SB_IO` primitive. Inputs to both blocks are routed via a two-stage local-track process (same mechanism as logic cells). The `io_global/*` signals are shared between both blocks in the tile.

| SB_IO Port | IO Block 0 Net | IO Block 1 Net |
|---|---|---|
| `D_IN_0` | `io_0/D_IN_0` | `io_1/D_IN_0` |
| `D_IN_1` | `io_0/D_IN_1` | `io_1/D_IN_1` |
| `D_OUT_0` | `io_0/D_OUT_0` | `io_1/D_OUT_0` |
| `D_OUT_1` | `io_0/D_OUT_1` | `io_1/D_OUT_1` |
| `OUTPUT_ENABLE` | `io_0/OUT_ENB` | `io_1/OUT_ENB` |
| `CLOCK_ENABLE` | `io_global/cen` | (shared) |
| `INPUT_CLK` | `io_global/inclk` | (shared) |
| `OUTPUT_CLK` | `io_global/outclk` | (shared) |
| `LATCH_INPUT_VALUE` | `io_global/latch` | (shared) |

Sources: [docs/source/io_tile.rst:36-55]()

---

**IO Tile Internal Structure and Code Entity Map**

```mermaid
graph TD
    subgraph "iceconfig.io_tiles[(x,y)]"
        subgraph "io_0 (IO Block 0)"
            DIN0["io_0/D_IN_0\nio_0/D_IN_1"]
            DOUT0["io_0/D_OUT_0\nio_0/D_OUT_1"]
            OEB0["io_0/OUT_ENB"]
        end
        subgraph "io_1 (IO Block 1)"
            DIN1["io_1/D_IN_0\nio_1/D_IN_1"]
            DOUT1["io_1/D_OUT_0\nio_1/D_OUT_1"]
            OEB1["io_1/OUT_ENB"]
        end
        SHARED["io_global/cen\nio_global/inclk\nio_global/outclk\nio_global/latch"]
        PT0["IOB_0: PINTYPE_0..PINTYPE_5"]
        PT1["IOB_1: PINTYPE_0..PINTYPE_5"]
        IOCTRL["IoCtrl IE_0, IE_1\nIoCtrl REN_0, REN_1\nIoCtrl LVDS"]
    end
    SHARED --> DIN0
    SHARED --> DIN1
    PT0 --> DIN0
    PT0 --> DOUT0
    PT1 --> DIN1
    PT1 --> DOUT1
    IOCTRL --> DIN0
    IOCTRL --> DIN1
```

Sources: [docs/source/io_tile.rst:36-99](), [icebox/icebox.py:814-823]()

---

**iceconfig IO Tile Method and Database Map**

```mermaid
graph LR
    IC["iceconfig\nicebox.py"]
    IOTILES["io_tiles\ndict (x,y) -> list-of-strings"]
    TILEDB["tile_db(x,y)"]
    LDB["iotile_l_db"]
    RDB["iotile_r_db"]
    BDB["iotile_b_db\niotile_b_5k_db"]
    TDB["iotile_t_db\niotile_t_5k_db"]
    IOLATCH["iolatch_db()\n=> iolatch_db[device]"]
    GBUFIN["gbufin_db()\n=> gbufin_db[device]"]
    PADIN["padin_pio_db()\n=> padin_pio_db[device]"]
    IEREN["ieren_db()\n=> ieren_db[device]"]
    PLLLIST["pll_list()\n=> pllinfo_db[pllid]"]
    EXTRA["extra_bits_db()\n=> extra_bits_db[device]"]

    IC --> IOTILES
    IC --> TILEDB
    TILEDB --> LDB
    TILEDB --> RDB
    TILEDB --> BDB
    TILEDB --> TDB
    IC --> IOLATCH
    IC --> GBUFIN
    IC --> PADIN
    IC --> IEREN
    IC --> PLLLIST
    IC --> EXTRA
```

Sources: [icebox/icebox.py:47-278]()

---

## D_IN Function Index Mapping

IO tiles broadcast their `D_IN` signals to neighboring logic tiles using the same `neigh_op_*` mechanism that logic cells use for `lutff_*/out`. The function index determines which D_IN net is exposed:

| Function Index | D_IN Net |
|---|---|
| 0, 4 | `io_0/D_IN_0` |
| 1, 5 | `io_0/D_IN_1` |
| 2, 6 | `io_1/D_IN_0` |
| 3, 7 | `io_1/D_IN_1` |

For example, `io_1/D_IN_0` in IO tile `(0, 5)` is visible as `neigh_op_lft_2` and `neigh_op_lft_6` in logic tile `(1, 5)`.

The reverse lookup is implemented in `rlookup_funcnet()` and `lookup_funcnet()` in `iceconfig`.

Sources: [docs/source/io_tile.rst:67-86](), [icebox/icebox.py:580-586]()

---

## PIN_TYPE Encoding

Each IO block has a 6-bit `PIN_TYPE` field stored as configuration bits `IOB_0.PINTYPE_0` through `IOB_0.PINTYPE_5` in the tile database entries. The bit fields control output and input behavior:

| Bits | Field | Controls |
|---|---|---|
| `PINTYPE_0`, `PINTYPE_1` | Output enable mode | Tristate, registered output, combinatorial |
| `PINTYPE_2`, `PINTYPE_3` | Output register mode | DDR, SDR, unregistered |
| `PINTYPE_4`, `PINTYPE_5` | Input register mode | Registered, latched, combinatorial |

In `group_segments()`, bits `PINTYPE[2:5]` being non-zero is used to detect whether `io_N/D_OUT_0` is actively driven and should be seeded as a routing segment:

```python
if "".join(pintypes[0][2:6]) != "0000":
    seed_segments.add((idx[0], idx[1], "io_0/D_OUT_0"))
```

Sources: [icebox/icebox.py:815-823]()

---

## IoCtrl Bits

Each IO tile has `IoCtrl` bits configuring the electrical behavior of the attached pins:

| Bit | Function | Default state |
|---|---|---|
| `IoCtrl IE_0` | Enable input buffer for pin pair 0 | Active-low on 1K/LP; set = disabled |
| `IoCtrl IE_1` | Enable input buffer for pin pair 1 | Active-low on 1K/LP; set = disabled |
| `IoCtrl REN_0` | Enable pull-up resistor for pin 0 | Active-low; cleared = pull-up active |
| `IoCtrl REN_1` | Enable pull-up resistor for pin 1 | Active-low; cleared = pull-up active |
| `IoCtrl LVDS` | Enable LVDS differential mode | Set only for `SB_LVDS_INPUT` |

**Active polarity varies by device family:**
- `HX1K` / `LP1K` / `384`: IE bits are **active low**. An unused tile has both IE bits set (input disabled) and both REN bits cleared (pull-up enabled).
- `HX8K` / `LP8K`: IE bits are **active high**. An unused tile has all bits cleared.

For LVDS configuration (bank 3 / left edge only): `IE_0`, `IE_1`, `REN_0`, `REN_1`, and `LVDS` are all set.

**IE/REN Block Correspondence**: The `IoCtrl IE_N` and `IoCtrl REN_N` bits do not always line up with the IO block of the same index in the same tile. On the right and bottom chip edges the numbering matches, but on the left and top edges the indices are swapped. In some cases they reside in an entirely different tile. The `ieren_db` in `icebox.py` (populated by `icefuzz/pinloc/pinlocdb.py`) captures the exact per-pin correspondence. The `ieren_db()` method on `iceconfig` returns this mapping for the current device.

Sources: [docs/source/io_tile.rst:93-228](), [icebox/icebox.py:261-262](), [icefuzz/pinloc/pinlocdb.py:1-41]()

---

## Global Nets

iCE40 FPGAs have 8 global nets (`glb_netwk_0` through `glb_netwk_7`). Two mechanisms exist to drive them from IO tiles.

### External Pad to Global Net (extra bits)

Routing an external signal directly to a global net is controlled by CRAM bits that do not belong to any tile ("extra bits"). For HX1K-TQ144:

| Global Net | Pin | IO Tile + Block | `.extra_bit` statement |
|---|---|---|---|
| 0 | 93 | 13 8 1 | `.extra_bit 0 330 142` |
| 1 | 21 | 0 8 1 | `.extra_bit 0 331 142` |
| 2 | 128 | 7 17 0 | `.extra_bit 1 330 143` |
| 3 | 50 | 7 0 0 | `.extra_bit 1 331 143` |
| 4 | 20 | 0 9 0 | `.extra_bit 1 330 142` |
| 5 | 94 | 13 9 0 | `.extra_bit 1 331 142` |
| 6 | 49 | 6 0 1 | `.extra_bit 0 330 143` |
| 7 | 129 | 6 17 1 | `.extra_bit 0 331 143` |

These are stored in `extra_bits_db` and exposed via `extra_bits_db()` on `iceconfig`.

### Internal Fabric to Global Net (fabout)

An internal signal is routed to a global net by driving the `fabout` net on one of a fixed set of IO tiles. The `gbufin_db()` method returns the `(tile_x, tile_y, global_net_index)` mapping. For HX1K, the IO tiles driving each global net via `fabout` are:

| Global Net | IO Tile (x, y) |
|---|---|
| 0 | 7, 0 |
| 1 | 7, 17 |
| 2 | 13, 9 |
| 3 | 0, 9 |
| 4 | 6, 17 |
| 5 | 6, 0 |
| 6 | 0, 8 |
| 7 | 13, 8 |

Sources: [docs/source/io_tile.rst:233-283](), [icebox/icebox.py:249-250]()

---

## Column Buffer Control Bits

Each IO tile (as well as each logic and RAMB tile) carries 8 `ColBufCtrl` bits, one per global net. These bits are functional only in tiles at specific "column buffer rows". They control which global nets are distributed to the column of tiles above and/or below.

| Device | Column Buffer Rows |
|---|---|
| 1k | 4, 5, 12, 13 (RAM cols: 3, 5, 11, 13) |
| 8k | 8, 9, 24, 25 |
| lm4k / u4k | 4, 5, 16, 17 |
| 5k | 4, 5, 14, 15, 26, 27 |
| 384 | 2, 3, 6, 7 |

The `colbuf_db()` method on `iceconfig` returns a list of `(src_x, src_y, dst_x, dst_y)` tuples, one per column buffer relationship.

Sources: [docs/source/io_tile.rst:288-299](), [icebox/icebox.py:284-362]()

---

## io_global/latch and iolatch

The `io_global/latch` signal (the `LATCH_INPUT_VALUE` input of `SB_IO`) is shared across **all IO tiles on one chip edge** and is driven by the `fabout` net of one designated tile per edge. For HX1K:

| Edge | IO Tile driving latch via fabout |
|---|---|
| Left | (0, 7) |
| Right | (13, 10) |
| Bottom | (5, 0) |
| Top | (8, 17) |

The `iolatch_db()` method returns the set of these tile coordinates for the current device. This is used to identify which `fabout` drives are latch signals rather than global net inputs.

Sources: [docs/source/io_tile.rst:62-65](), [icebox/icebox.py:252-253]()

---

## NegClk Bits

Each IO tile has two `NegClk` configuration bits, one per IO block. When set, the clock signal is inverted for that IO block. The Lattice tools do not allow two IO blocks with different clock polarity in the same tile; in practice, both bits are always set or cleared together.

Sources: [docs/source/io_tile.rst:88-93]()

---

## SB_WARMBOOT

`SB_WARMBOOT` has three inputs and no outputs. Each input is driven by the `fabout` net of a specific IO tile. For HX1K:

| Warmboot Pin | IO Tile |
|---|---|
| `BOOT` | (12, 0) |
| `S0` | (13, 1) |
| `S1` | (13, 2) |

In the `chipdb` export, warmboot appears as `.extra_cell 0 0 WARMBOOT` (or `max_x 0 WARMBOOT` on UltraPlus). The `warmbootinfo_db` dictionary in `icebox.py` holds the per-device pin-to-tile assignments. See `icebox_chipdb.py` for the export logic.

Sources: [docs/source/io_tile.rst:304-315](), [icebox/icebox_chipdb.py:303-309]()

---

## Span Wires in IO Tiles

IO tile span-wire topology differs between edge orientations.

**Left/Right IO tiles (vertical edges):**
- Top edge: `span4_vert_t_0` .. `span4_vert_t_15`; bottom edge: `span4_vert_b_0` .. `span4_vert_b_15`
- `span4_vert_t_0..11` connect to `span4_vert_b_4..15`
- Adjacent logic tile's span-4/12 horizontal wires arrive as `span4_horz_0..47`, `span12_horz_0..23`

**Top/Bottom IO tiles (horizontal edges):**
- Left edge: `span4_horz_l_0..15`; right edge: `span4_horz_r_0..15`
- `span4_horz_l_0..11` connect to `span4_horz_r_4..15`
- Adjacent logic tile's span-4/12 vertical wires arrive as `span4_vert_0..47`, `span12_vert_0..23`

**Corner connections:** Vertical span-4 wires on left/right IO tiles wrap around corners and become horizontal span-4 wires on top/bottom tiles. For example, `span4_vert_b_0` in IO cell `(0, 1)` connects to `span4_horz_l_0` (= `span4_horz_r_4`) in IO cell `(1, 0)`.

Unlike logic-to-logic connections, IO-to-IO span connections are **not** pairwise crossed.

Corner follow logic is handled by `tile_follow_net()` and `ultraplus_follow_corner()` in `iceconfig`.

Sources: [docs/source/io_tile.rst:1-33](), [icebox/icebox.py:518-655]()

---

## PLL Configuration

### Overview

iCE40 PLLs are not conventional tiles; their configuration is encoded in `PLLCONFIG_*` bits scattered across multiple IO tiles along the left edge of the chip. In the `chipdb` export they appear as `.extra_cell X Y PLL` entries.

The `pll_list()` method on `iceconfig` returns the PLL identifiers for the current device:

| Device | PLL IDs |
|---|---|
| `1k` | `["1k"]` |
| `8k` | `["8k_0", "8k_1"]` |
| `lm4k` | `["lm4k"]` |
| `u4k` | `["u4k"]` |
| `5k` | `["5k"]` |
| `384` | `[]` (no PLL) |

The `pllinfo_db` dictionary (keyed by these IDs) stores the `LOC` and all `PLLCONFIG` bit addresses. The `noplls_db` dictionary records which packages cannot use the PLL (due to IO pin conflicts); those entries generate a `LOCKED` annotation in the chipdb.

Sources: [icebox/icebox.py:264-277](), [icebox/icebox_chipdb.py:311-323]()

### PLL Type Selection

The PLL type is encoded in a 3-bit field. The most significant bit is `PLLCONFIG_5` in IO tile `(0, 3)`:

| Encoding | PLL Type |
|---|---|
| `000` | DISABLED |
| `010` | `SB_PLL40_PAD` |
| `100` | `SB_PLL40_2_PAD` |
| `110` | `SB_PLL40_2F_PAD` |
| `011` | `SB_PLL40_CORE` |
| `111` | `SB_PLL40_2F_CORE` |

Sources: [docs/source/io_tile.rst:328-343]()

### PLLCONFIG Bit Distribution (HX1K)

PLL parameters are distributed across IO tiles on the left edge. The mapping from IO tile and config bit to `SB_PLL40_*` parameter for the 1K device:

| IO Tile | PLLCONFIG Bits | SB_PLL40 Parameter |
|---|---|---|
| (0, 1) | `PLLCONFIG_1..4` | `DIVR[3:0]` |
| (0, 1) | `PLLCONFIG_5..9` | `DIVF[4:0]` (LSBs) |
| (0, 2) | `PLLCONFIG_1..2` | `DIVF[6:5]` (MSBs) |
| (0, 2) | `PLLCONFIG_3..5` | `DIVQ[2:0]` |
| (0, 2) | `PLLCONFIG_6..8` | `FILTER_RANGE[2:0]` |
| (0, 2) | `PLLCONFIG_9` + (0,3) `PLLCONFIG_1` + (0,4) `PLLCONFIG_1..3` | `FDA_FEEDBACK[3:0]` |
| (0, 3) | `PLLCONFIG_2..3` | `PLLOUT_SELECT_PORTB` |
| (0, 3) | `PLLCONFIG_4` | `SHIFTREG_DIV_MODE` |
| (0, 3) | `PLLCONFIG_5` | PLL type MSB (see above) |
| (0, 3) | `PLLCONFIG_6..7` | `PLLOUT_SELECT_PORTA` |
| (0, 3) | `PLLCONFIG_8` | `TEST_MODE` |
| (0, 4) | `PLLCONFIG_4` | `DELAY_ADJUSTMENT_MODE_FEEDBACK` |
| (0, 4) | `PLLCONFIG_6..8` + (0,5) `PLLCONFIG_5` | `FDA_RELATIVE[3:0]` |
| (0, 4) | `PLLCONFIG_9` | `DELAY_ADJUSTMENT_MODE_RELATIVE` |
| (0, 5) | `PLLCONFIG_1,3,5` | `FEEDBACK_PATH[2:0]` |
| (0, 5) | `PLLCONFIG_2` | ICEGATE enable for `PLLOUTGLOBALA` |
| (0, 5) | `PLLCONFIG_4` | ICEGATE enable for `PLLOUTGLOBALB` |

`FEEDBACK_PATH` encoding: `000` = `"DELAY"`, `001` = `"SIMPLE"`, `010` = `"PHASE_AND_DELAY"`, `110` = `"EXTERNAL"`.

Sources: [docs/source/io_tile.rst:344-441]()

### PLL Signal Routing (HX1K)

PLL input ports are driven by `fabout` from designated IO tiles. Some outputs appear via `neigh_op_*` nets in corners.

| IO Tile | Net | SB_PLL40 Port |
|---|---|---|
| (0, 1) | `fabout` | `REFERENCECLK` |
| (0, 2) | `fabout` | `EXTFEEDBACK` |
| (0, 4) | `fabout` | `DYNAMICDELAY` |
| (1, 0) | `fabout` | `BYPASS` |
| (2, 0) | `fabout` | `RESETB` |
| (5, 0) | `fabout` | `LATCHINPUTVALUE` |
| (4, 0) | `fabout` | `SDI` |
| (3, 0) | `fabout` | `SCLK` |
| (1, 1) | `neigh_op_bnl_1` | `LOCK` (output) |
| (12, 1) | `neigh_op_bnr_3` | `SDO` (output) |

Sources: [docs/source/io_tile.rst:448-468]()

---

**PLL Configuration Data Flow for HX1K**

```mermaid
graph LR
    subgraph "IO Tiles (left edge, x=0)"
        T01["IO Tile (0,1)\nPLLCONFIG_1..9\n-> DIVR, DIVF lsbs"]
        T02["IO Tile (0,2)\nPLLCONFIG_1..9\n-> DIVF msbs, DIVQ\nFILTER_RANGE, FDA_FEEDBACK"]
        T03["IO Tile (0,3)\nPLLCONFIG_1..9\n-> Type, PLLOUT_SELECT\nSHIFTREG_DIV_MODE"]
        T04["IO Tile (0,4)\nPLLCONFIG_1..9\n-> FDA_RELATIVE\nDELAY_ADJ_MODE"]
        T05["IO Tile (0,5)\nPLLCONFIG_1..5\n-> FEEDBACK_PATH\nICEGATE enables"]
    end
    subgraph "SB_PLL40 Parameters"
        DIVR["DIVR[3:0]"]
        DIVF["DIVF[6:0]"]
        DIVQ["DIVQ[2:0]"]
        FR["FILTER_RANGE[2:0]"]
        FBPATH["FEEDBACK_PATH"]
        PTYPE["PLL Type"]
        ICEG["ICEGATE"]
    end
    T01 --> DIVR
    T01 --> DIVF
    T02 --> DIVF
    T02 --> DIVQ
    T02 --> FR
    T03 --> PTYPE
    T04 --> FBPATH
    T05 --> FBPATH
    T05 --> ICEG
```

Sources: [docs/source/io_tile.rst:323-441]()

---

**PLL Signal Routing Paths for HX1K**

```mermaid
graph LR
    subgraph "IO Tiles (fabout inputs)"
        F01["(0,1) fabout"]
        F02["(0,2) fabout"]
        F04["(0,4) fabout"]
        F10["(1,0) fabout"]
        F20["(2,0) fabout"]
        F50["(5,0) fabout"]
        F40["(4,0) fabout"]
        F30["(3,0) fabout"]
    end
    subgraph "SB_PLL40 Ports"
        REFCLK["REFERENCECLK"]
        EXTFB["EXTFEEDBACK"]
        DYNDLY["DYNAMICDELAY"]
        BYPASS["BYPASS"]
        RESETB["RESETB"]
        LATCH["LATCHINPUTVALUE"]
        SDI["SDI"]
        SCLK["SCLK"]
    end
    subgraph "PLL Outputs via neigh_op"
        LOCK["LOCK\n(1,1) neigh_op_bnl_1"]
        SDO["SDO\n(12,1) neigh_op_bnr_3"]
    end
    subgraph "PLL Clock Outputs (IO path stolen)"
        PORTA["PLLOUTGLOBALA\n-> PIO 1 of (6,0)"]
        PORTB["PLLOUTGLOBALB\n-> PIO 0 of (7,0)"]
    end
    F01 --> REFCLK
    F02 --> EXTFB
    F04 --> DYNDLY
    F10 --> BYPASS
    F20 --> RESETB
    F50 --> LATCH
    F40 --> SDI
    F30 --> SCLK
```

Sources: [docs/source/io_tile.rst:443-479]()

---

### PLL Clock Outputs and ICEGATE

PLL clock outputs are fed into the input path of specific IO tiles, making those PIOs unavailable as general inputs while the PLL is active. For HX1K:
- `PLLOUTGLOBALA` / `PLLOUTCOREA`: steals PIO 1 of IO tile `(6, 0)`
- `PLLOUTGLOBALB` / `PLLOUTCOREB`: steals PIO 0 of IO tile `(7, 0)`

The `ICEGATE` function gates the PLL core output. It is activated per port by:
1. Setting the corresponding ICEGATE enable bit (`PLLCONFIG_2` or `PLLCONFIG_4` at `(0, 5)`), **and**
2. Setting the input pin type of the stolen IO input path to `PIN_INPUT_LATCH`.

Sources: [docs/source/io_tile.rst:470-479]()

---

## PLL in the Chipdb Export

`icebox_chipdb.py` emits PLLs as `.extra_cell X Y PLL` records. For each PLL ID returned by `pll_list()`, it reads `pllinfo_db[pllid]` and writes the `LOC` coordinates and all configuration bit addresses. Packages that conflict with PLL IO usage are listed in `noplls_db` and annotate the entry with a `LOCKED` field.

```python
for pllid in ic.pll_list():
    pllinfo = icebox.pllinfo_db[pllid]
    print(".extra_cell %d %d PLL" % pllinfo["LOC"])
    for key in sorted(pllinfo):
        if key != "LOC":
            print("%s %s" % (key, " ".join([str(k) for k in pllinfo[key]])))
```

Sources: [icebox/icebox_chipdb.py:311-323]()

---

# Page: RAM Tile

# RAM Tile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icebram/icebram.cc](icebram/icebram.cc)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icepack/icepack.cc](icepack/icepack.cc)
- [icepll/icepll.cc](icepll/icepll.cc)

</details>



This page documents the RAM tile pair used in iCE40 FPGAs: the RAMB (bottom) and RAMT (top) tiles. It covers the CRAM configuration bits stored in both tiles, the BRAM data initialization encoding, and how these map to the `.asc` format and binary bitstream. For the binary bitstream command opcodes that write BRAM data, see [3.1](). For the `.asc` directives (`.ramb_tile`, `.ramt_tile`, `.ram_data`) see [3.2](). For `icebram`, the tool that replaces BRAM content in `.asc` files, see [2.7]().

---

## Tile Pair Architecture

Each `SB_RAM40_4K` block RAM primitive occupies two vertically adjacent tiles: a **RAMB** tile (bottom, at odd y) and a **RAMT** tile (top, at even y). These two tiles together provide 672 CRAM configuration bits each (42 bits wide × 16 rows), covering routing muxes, RAM configuration, and cascade control. The BRAM data (initialization contents) is stored separately in the BRAM banks, not in the CRAM.

**RAM tile pair relationship**

```mermaid
graph TD
  subgraph "RAM column (e.g. x=3, 1k device)"
    RAMT["ramt tile (x, y_even)\n42 × 16 CRAM bits\nRamCascade CBITs\nRamConfig CBITs"]
    RAMB["ramb tile (x, y_odd = y_even - 1)\n42 × 16 CRAM bits\nRamConfig.PowerUp\nColBufCtrl bits"]
    BRAMDATA[".ram_data block\n16 rows × 64 hex chars\n= 4096 bits init data"]
    RAMT --> RAMB
    RAMB --> BRAMDATA
  end
```

Sources: [icepack/icepack.cc:1100-1161](), [icebram/icebram.cc:389-422]()

---

## Tile Placement by Device

The `tile_type` method in `FpgaConfig` determines which tiles are RAM tiles. RAM columns appear at fixed x-coordinates, and the even/odd y position determines RAMT vs RAMB.

| Device   | RAM Column x values | RAMB condition     | RAMT condition    |
|----------|--------------------|--------------------|-------------------|
| `384`    | none               | —                  | —                 |
| `1k`     | 3, 10              | y % 2 == 1         | y % 2 == 0        |
| `8k`     | 8, 25              | y % 2 == 1         | y % 2 == 0        |
| `5k`     | 6, 19              | y % 2 == 1         | y % 2 == 0        |
| `u4k`    | 6, 19              | y % 2 == 1         | y % 2 == 0        |
| `lm4k`   | 6, 19              | y % 2 == 1         | y % 2 == 0        |

The CRAM width for both RAMB and RAMT is 42 bits (compared to 54 for logic tiles, 18 for IO tiles). Each RAM tile has 16 bit-rows, giving 672 CRAM bits per tile.

```mermaid
flowchart LR
  subgraph "FpgaConfig methods"
    TT["tile_type(x, y)"]
    TW["tile_width(type)"]
  end
  TT -- "returns \"ramb\" or \"ramt\"" --> TW
  TW -- "returns 42" --> CRAM["42-bit wide CRAM slice\n(16 rows = 672 bits)"]
```

Sources: [icepack/icepack.cc:1100-1161]()

---

## CRAM Configuration Bits

Both tiles have their configuration bits stored in the CRAM, accessed through `CramIndexConverter`. The specific bit meanings are defined in `iceboxdb.py` (in the `database_ramb_txt` and `database_ramt_txt` string variables) and were reverse-engineered via the fuzzing pipeline (see [4.3]()).

### RamConfig Bits (RAMB tile)

The RAMB tile holds the `RamConfig` bits that control the `SB_RAM40_4K` primitive's power and functional parameters:

| Bit name              | Function                                     |
|-----------------------|----------------------------------------------|
| `RamConfig.PowerUp`   | Power-up control (from `MEMB_Power_Up_Control`) |
| `RamConfig.CBIT_*`    | Functional configuration bits                |

In `database.py`, these are normalized during the fuzzing pipeline:

- `MEMB_Power_Up_Control` → `PowerUp`
- `MEMT_bram_cbit_N` → `CBIT_N`

### RamCascade Bits (RAMT tile)

The RAMT tile holds `RamCascade` bits that control input mux connectivity for the RAM block:

| Bit name              | Origin pattern                                      |
|-----------------------|-----------------------------------------------------|
| `RamCascade.CBIT_N`   | `MEMT_LC\d+_inmux\d+_bram_cbit_N`                  |

These are processed in `database.py`'s `read_database` function under the `Cascade` branch.

### Read Port Width Configuration

`icebram` reads `RamConfig.CBIT_2` and `RamConfig.CBIT_3` from the RAMT tile to determine the DATA_WIDTH_R (read port width mode). The `EBRData.load_config` method accesses rows at offset +3 and +4 from the `.ramt_tile` header line, at bit column 7:

| CBIT_2 | CBIT_3 | `m_read_mode` | Port width |
|--------|--------|---------------|------------|
| 0      | 0      | 0             | 1-bit      |
| 0      | 1      | 1             | 2-bit      |
| 1      | 0      | 2             | 4-bit      |
| 1      | 1      | 3             | 8-bit      |

This `m_read_mode` determines how bits are interleaved when `EBRData.apply_pattern` substitutes BRAM content.

Sources: [icefuzz/database.py:71-79](), [icebram/icebram.cc:325-373]()

---

## BRAM Data Storage

### BRAM Banks

BRAM data is stored separately from CRAM in four BRAM banks (indexed 0–3). The `FpgaConfig` struct holds BRAM data as `bram[BANK][X][Y]`. Device-specific dimensions:

| Device | `bram_width` | `bram_height` | Bits/bank | Total bits |
|--------|-------------|---------------|-----------|------------|
| `384`  | 0           | 0             | 0         | 0          |
| `1k`   | 64          | 256           | 16,384    | 65,536     |
| `8k`   | 128         | 256           | 32,768    | 131,072    |
| `5k`   | 160         | 256           | varies†   | 163,840†   |
| `u4k`  | 80          | 256           | 20,480    | 81,920     |
| `lm4k` | 80          | 256           | 20,480    | 81,920     |

† The 5k device uses half-width BRAM banks for odd-numbered banks (80 bits vs 160).

The `BramIndexConverter` class (in `icepack.cc`) maps a tile position and tile-relative bit coordinates `(bit_x, bit_y)` to a `(bram_bank, bram_x, bram_y)` triple, analogous to how `CramIndexConverter` works for CRAM.

```mermaid
classDiagram
  class FpgaConfig {
    +string device
    +int bram_width
    +int bram_height
    +vector bram
    +read_ascii(ifs, nosleep)
    +write_ascii(ofs)
    +read_bits(ifs)
    +write_bits(ofs)
  }
  class BramIndexConverter {
    +FpgaConfig* fpga
    +int tile_x
    +int tile_y
    +int bank_num
    +int bank_off
    +get_bram_index(bit_x, bit_y, bram_bank, bram_x, bram_y)
  }
  class CramIndexConverter {
    +FpgaConfig* fpga
    +int tile_x
    +int tile_y
    +string tile_type
    +int tile_width
    +int bank_num
    +get_cram_index(bit_x, bit_y, cram_bank, cram_x, cram_y)
  }
  FpgaConfig --> BramIndexConverter : "used by read_ascii / write_ascii"
  FpgaConfig --> CramIndexConverter : "used by read_ascii / write_ascii"
```

Sources: [icepack/icepack.cc:170-180](), [icepack/icepack.cc:676-710]()

### ASC Format: `.ram_data` Section

In the `.asc` file, BRAM initialization data is written immediately after the `.ramb_tile` section. The directive is tagged with the RAMB tile coordinates (odd y). It contains exactly 16 rows, each row being 64 hexadecimal characters representing 256 bits, for a total of 4096 bits (one `SB_RAM40_4K`).

Example layout:
```
.ramb_tile 3 1
<42 binary chars × 16 rows of CRAM config>
.ram_data 3 1
<64 hex chars per row, 16 rows = 4096 bits>
.ramt_tile 3 2
<42 binary chars × 16 rows of CRAM config>
```

**Bit ordering within `.ram_data`**: bits are written MSB-first horizontally within each row. The write loop in `write_ascii` iterates `bit_x` from 252 down to 0 in steps of 4, outputting one hex nibble per iteration. The read loop in `read_ascii` reverses this.

**Only RAMB tiles emit `.ram_data`**: in `write_ascii`, the block is only written when `cic.tile_type == "ramb"` and the BRAM is non-empty.

Sources: [icepack/icepack.cc:915-941](), [icepack/icepack.cc:796-835]()

### Binary Format: BRAM Banks

In the binary `.bin` bitstream, BRAM data is written after all CRAM banks using the Write BRAM Data command (opcode `0x01 0x03`). The binary write process in `write_bits`:

1. Set bank width (opcode `0x62`)
2. Set bank height (opcode `0x72`) — uses a chunk size of 128 rows
3. For each of the 4 BRAM banks:
   - Set bank number (opcode `0x11`)
   - For each 128-row chunk:
     - Set bank offset (opcode `0x82`)
     - Write BRAM data (opcode `0x01 0x03`) followed by `(width × height / 8)` bytes
     - Two zero bytes as end token

If `skip_bram_initialization` is set on `FpgaConfig`, the write step is skipped entirely.

**Data bit ordering**: bits are packed MSB-first in row-major order (`bram_y` iterates outer, `bram_x` inner).

```mermaid
sequenceDiagram
  participant W as "write_bits()"
  participant OS as "output stream (.bin)"
  W->>OS: "0x62 width-1 (Set bank width)"
  W->>OS: "0x72 128 (Set bank height)"
  loop "bram_bank 0..3"
    W->>OS: "0x11 bram_bank (Set bank)"
    loop "offset = 0, 128, 256..."
      W->>OS: "0x82 offset (Set bank offset)"
      W->>OS: "0x01 0x03 (Write BRAM Data)"
      W->>OS: "(width × 128 / 8) data bytes"
      W->>OS: "0x00 0x00 (end token)"
    end
  end
```

Sources: [icepack/icepack.cc:537-598](), [icepack/icepack.cc:303-329]()

---

## icebram Integration

`icebram` replaces BRAM initialization data in `.asc` files without re-running synthesis. It uses the `AscFile` and `EBRData` classes from `icebram/icebram.cc`.

**How `AscFile.load_config` identifies RAM blocks:**

- Lines beginning with `.ram_data` → stores line index as `m_data_line` for the `EBRData` at those coordinates.
- Lines beginning with `.ramt_tile` → stores the line index as `m_config_line` for the `EBRData` at `(x, y-1)` (the RAMB coordinates). The `y-1` shift links the RAMT config to the RAMB data entry.

```mermaid
flowchart TD
  ASC[".asc file lines"]
  ASC -- ".ram_data X Y" --> DL["EBRData.m_data_line\n(at pos X,Y)"]
  ASC -- ".ramt_tile X Y" --> CL["EBRData.m_config_line\n(at pos X, Y-1)"]
  DL --> LD["EBRData.load_data()\nparses 16 × 64 hex chars\ninto 4096-bit m_data vector"]
  CL --> LC["EBRData.load_config()\nreads CBIT_2, CBIT_3\nat config_line+3, config_line+4\ncolumn 7"]
  LC --> RM["m_read_mode (0-3)\ndetermines bit interleaving\nin apply_pattern()"]
```

**Pattern application**: `HexFile.generate_pattern` creates a map from 256-bit column slices of the old hex content to 256-bit column slices of the new hex content. `EBRData.apply_pattern` walks the 4096-bit BRAM data, extracts the same slices (accounting for the interleaving given by `m_read_mode`), and substitutes them where a match is found.

Sources: [icebram/icebram.cc:261-441](), [icebram/icebram.cc:183-209]()

---

## Summary of Directives and Data Structures

| ASC directive      | Tile    | Content                                   | Code handler                        |
|--------------------|---------|-------------------------------------------|-------------------------------------|
| `.ramb_tile X Y`   | RAMB    | 42×16 CRAM config bits (binary)           | `CramIndexConverter`, `read_ascii`  |
| `.ramt_tile X Y`   | RAMT    | 42×16 CRAM config bits (binary)           | `CramIndexConverter`, `read_ascii`  |
| `.ram_data X Y`    | RAMB    | 16×64 hex chars = 4096 bits of BRAM init  | `BramIndexConverter`, `read_ascii`  |

| Config bit group   | Tile   | Meaning                                               |
|--------------------|--------|-------------------------------------------------------|
| `RamConfig.PowerUp`| RAMB   | Power-up control for the EBR                          |
| `RamConfig.CBIT_N` | RAMT   | Functional parameters (including read port width)     |
| `RamCascade.CBIT_N`| RAMT   | Input mux cascade configuration                       |
| `ColBufCtrl`       | RAMB   | Column buffer enable for global nets                  |

Sources: [icepack/icepack.cc:764-835](), [icefuzz/database.py:71-99](), [icebram/icebram.cc:389-422]()

---

# Page: UltraPlus Tiles (DSP, SPRAM, Hard IP)

# UltraPlus Tiles (DSP, SPRAM, Hard IP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/format.rst](docs/source/format.rst)
- [docs/source/io_tile.rst](docs/source/io_tile.rst)
- [docs/source/logic_tile.rst](docs/source/logic_tile.rst)
- [docs/source/ultraplus.rst](docs/source/ultraplus.rst)
- [examples/up5k_rgb/rgb.pcf](examples/up5k_rgb/rgb.pcf)
- [examples/up5k_rgb/rgb.v](examples/up5k_rgb/rgb.v)
- [icefuzz/tests/ip/trace_ip.py](icefuzz/tests/ip/trace_ip.py)
- [icefuzz/tests/ip/up5k_I2C_data.txt](icefuzz/tests/ip/up5k_I2C_data.txt)
- [icefuzz/tests/ip/up5k_LEDDA_IP_data.txt](icefuzz/tests/ip/up5k_LEDDA_IP_data.txt)
- [icefuzz/tests/ip/up5k_SPI_data.txt](icefuzz/tests/ip/up5k_SPI_data.txt)
- [icefuzz/tests/sb_io_i3c.pcf](icefuzz/tests/sb_io_i3c.pcf)
- [icefuzz/tests/sb_io_i3c.v](icefuzz/tests/sb_io_i3c.v)
- [icefuzz/tests/spram/.gitignore](icefuzz/tests/spram/.gitignore)
- [icefuzz/tests/spram/fuzz_spram.py](icefuzz/tests/spram/fuzz_spram.py)
- [icefuzz/tests/spram/up5k_spram_data.txt](icefuzz/tests/spram/up5k_spram_data.txt)

</details>



## Purpose and Scope

This page documents the tile types and hard IP primitives exclusive to the iCE40 UltraPlus family (UP5K and U4K devices): the DSP tiles hosting `SB_MAC16`, the single-port RAM blocks (`SB_SPRAM256KA`), the IPConnect tiles, and the hard IP cores (`SB_I2C`, `SB_SPI`, `SB_LEDDA_IP`, `SB_HFOSC`, `SB_LFOSC`, `SB_RGBA_DRV`). It covers how Verilog primitive ports map to specific tile coordinates and net names in the IceStorm bitstream model.

For general bitstream and tile structure shared with all iCE40 devices, see the Logic Tile page [3.3](), IO Tile page [3.4](), and RAM Tile page [3.5](). For the fuzzing methodology that produced the data here, see [4]().

---

## Architectural Overview

The most significant structural change in UltraPlus devices is that the left and right edges of the chip are **not IO columns** as on LP/HX devices. Instead, they are populated with DSP tiles and IPConnect tiles.

**Diagram: UltraPlus Device Column Layout vs. Older Devices**

```mermaid
graph LR
    subgraph "LP/HX Devices"
        OLD_L["IO Tiles (left edge)"]
        OLD_M["Logic + RAM Tiles (interior)"]
        OLD_R["IO Tiles (right edge)"]
    end
    subgraph "UltraPlus UP5K/U4K"
        NEW_L["DSP + IPConnect Tiles\n(left edge, x=0)"]
        NEW_M["Logic + RAM Tiles (interior)"]
        NEW_R["DSP + IPConnect Tiles\n(right edge, x=25)"]
    end
```

IO tiles remain on the top and bottom rows. The `y=0` and `y=31` tiles on the left/right edges are still IO.

Sources: [docs/source/ultraplus.rst:1-19]()

---

## DSP Tiles (SB_MAC16)

Each `SB_MAC16` instance is implemented across **four consecutive DSP tiles** (referred to as DSP0 through DSP3 in ascending y-order) plus one IPConnect tile above the group (called IPCON4 in this context). The DSP tiles are structurally similar to logic tiles but the LUT and DFF logic is replaced by a multiplier-accumulator function.

### Physical Structure

**Diagram: SB_MAC16 Four-Tile Physical Layout**

```mermaid
graph TD
    IPCON4["IPCON4 tile\n(IPConnect, above DSP3)\nCO output via slf_op_0"]
    DSP3["DSP3 tile\n(highest y)\nC port, ORSTTOP, CHOLD, OHOLDTOP, OLOADTOP\nO[31:24] output"]
    DSP2["DSP2 tile\nA port, CLK, CE, ORSTBOT, AHOLD\nO[23:16] output"]
    DSP1["DSP1 tile\nB port, IRSTTOP, BHOLD, TOPADDSUB config\nO[15:8] output"]
    DSP0["DSP0 tile\n(lowest y)\nD port, IRSTBOT, DHOLD, OHOLDBOT, OLOADBOT, CI\nO[7:0] output"]

    IPCON4 --- DSP3
    DSP3 --- DSP2
    DSP2 --- DSP1
    DSP1 --- DSP0
```

Sources: [docs/source/ultraplus.rst:22-92]()

### Signal Assignments

The table below maps each `SB_MAC16` port to the tile and net name that carries it. Net names follow the same conventions as logic tiles (`lutff_N/in_M`, `lutff_global/clk`, `mult/O_[...]`).

| SB_MAC16 Port | Tile | Net in Tile |
|---|---|---|
| `CLK` | DSP2 | `lutff_global/clk` |
| `CE` | DSP2 | `lutff_global/cen` |
| `D[7:0]` | DSP0 | `lutff_[7:0]/in_3` |
| `D[15:8]` | DSP0 | `lutff_[7:0]/in_1` |
| `B[7:0]` | DSP1 | `lutff_[7:0]/in_3` |
| `B[15:8]` | DSP1 | `lutff_[7:0]/in_1` |
| `A[7:0]` | DSP2 | `lutff_[7:0]/in_3` |
| `A[15:8]` | DSP2 | `lutff_[7:0]/in_1` |
| `C[7:0]` | DSP3 | `lutff_[7:0]/in_3` |
| `C[15:8]` | DSP3 | `lutff_[7:0]/in_1` |
| `IRSTBOT` | DSP0 | `lutff_global/s_r` |
| `IRSTTOP` | DSP1 | `lutff_global/s_r` |
| `ORSTBOT` | DSP2 | `lutff_global/s_r` |
| `ORSTTOP` | DSP3 | `lutff_global/s_r` |
| `AHOLD` | DSP2 | `lutff_0/in_0` |
| `BHOLD` | DSP1 | `lutff_0/in_0` |
| `CHOLD` | DSP3 | `lutff_0/in_0` |
| `DHOLD` | DSP0 | `lutff_0/in_0` |
| `OHOLDTOP` | DSP3 | `lutff_1/in_0` |
| `OHOLDBOT` | DSP0 | `lutff_1/in_0` |
| `OLOADTOP` | DSP3 | `lutff_2/in_0` |
| `OLOADBOT` | DSP0 | `lutff_2/in_0` |
| `CI` | DSP0 | `lutff_4/in_0` |
| `O[7:0]` | DSP0 | `mult/O_[7:0]` |
| `O[15:8]` | DSP1 | `mult/O_[15:8]` |
| `O[23:16]` | DSP2 | `mult/O_[23:16]` |
| `O[31:24]` | DSP3 | `mult/O_[31:24]` |
| `CO` | IPCON4 | `slf_op_0` |

Sources: [docs/source/ultraplus.rst:36-92]()

### Configuration Bits

DSP configuration parameters map to `CBIT` fields in specific DSP tiles. The full parameter set (`CBIT[24:0]`) distributes across DSP0–DSP3 in order, with one documented exception for the DSP at tile `(0, 15)`.

| Parameter | Normal Tile | Normal Bit | DSP (0,15) Tile | DSP (0,15) Bit |
|---|---|---|---|---|
| `C_REG` | DSP0 | `CBIT_0` | — | — |
| `A_REG` | DSP0 | `CBIT_1` | — | — |
| `B_REG` | DSP0 | `CBIT_2` | — | — |
| `D_REG` | DSP0 | `CBIT_3` | — | — |
| `TOP_8x8_MULT_REG` | DSP0 | `CBIT_4` | — | — |
| `BOT_8x8_MULT_REG` | DSP0 | `CBIT_5` | — | — |
| `PIPELINE_16x16_MULT_REG1` | DSP0 | `CBIT_6` | — | — |
| `PIPELINE_16x16_MULT_REG2` | DSP0 | `CBIT_7` | — | — |
| `TOPOUTPUT_SELECT[0]` | DSP1 | `CBIT_0` | — | — |
| `TOPOUTPUT_SELECT[1]` | DSP1 | `CBIT_1` | `(0,19)` | `CBIT_3` |
| `TOPADDSUB_LOWERINPUT[1:0]` | DSP1 | `CBIT_[3:2]` | `(0,19)` | `CBIT_[5:4]` |
| `TOPADDSUB_UPPERINPUT` | DSP1 | `CBIT_4` | `(0,19)` | `CBIT_6` |
| `TOPADDSUB_CARRYSELECT[1:0]` | DSP1 | `CBIT_[6:5]` | — | — |
| `BOTOUTPUT_SELECT[0]` | DSP1 | `CBIT_7` | — | — |
| `BOTOUTPUT_SELECT[1]` | DSP2 | `CBIT_0` | — | — |
| `BOTADDSUB_LOWERINPUT[1:0]` | DSP2 | `CBIT_[2:1]` | — | — |
| `BOTADDSUB_UPPERINPUT` | DSP2 | `CBIT_3` | — | — |
| `BOTADDSUB_CARRYSELECT[1:0]` | DSP2 | `CBIT_[5:4]` | — | — |
| `MODE_8x8` | DSP2 | `CBIT_6` | — | — |
| `A_SIGNED` | DSP2 | `CBIT_7` | — | — |
| `B_SIGNED` | DSP3 | `CBIT_0` | — | — |

The exception for DSP at `(0, 15)`: in DSP1 tile `(0, 16)`, `CBIT[4:1]` are used for IP such as the internal oscillator. The DSP's own configuration bits that would normally occupy those positions are instead located in IPConnect tile `(0, 19)` at `CBIT[6:3]`.

Sources: [docs/source/ultraplus.rst:94-161]()

### LC Bits in DSP Tiles

All active DSP tiles and all IPConnect tiles have the LC cell bits set to a fixed pattern, regardless of function. When interpreted as a logic tile, each of the 8 "logic cells" has its LUT configured as `0000111100001111 0000` (a buffer of input 2 to output), and the cascade bit `LC0x_inmux02_5` is set to chain the cells. The DSP functions incorrectly if these bits are absent.

Sources: [docs/source/ultraplus.rst:163-181]()

---

## IPConnect Tiles

IPConnect tiles occupy the left and right columns (`x=0` and `x=25`) at all y-positions not occupied by DSP tiles. They host connections to hard IP blocks including oscillators, SPRAM, RGB drivers, I2C, SPI, and LED PWM.

Like DSP tiles, IPConnect tile outputs use net names `slf_op_0` through `slf_op_7`. Inputs use the same `lutff_N/in_M` naming as logic tiles. The `clk` net connects the tile's clock input.

Sources: [docs/source/ultraplus.rst:182-189]()

---

## SPRAM (SB_SPRAM256KA)

The UP5K provides 1 Mbit of single-ported RAM, split into **four 256 Kbit blocks** (each a `SB_SPRAM256KA` instance). Two blocks are located on the left edge (x=0) and two on the right edge (x=25), all at y=0.

Each SPRAM block has a single configuration bit (`SPRAM_EN`) that must be set to enable it. This bit is located in an IPConnect tile at the same column.

### Block Locations

| Instance | (x, y, z) | `SPRAM_EN` Bit |
|---|---|---|
| SPRAM 1 | `(0, 0, 1)` | `(0, 1, CBIT_0)` |
| SPRAM 2 | `(0, 0, 2)` | `(0, 1, CBIT_1)` |
| SPRAM 3 | `(25, 0, 3)` | `(25, 1, CBIT_0)` |
| SPRAM 4 | `(25, 0, 4)` | `(25, 1, CBIT_1)` |

### Signal-to-Net Mapping (SB_SPRAM256KA)

The table below is for SPRAM instance `(0, 0, 1)`. The other three instances follow the same pattern shifted to their respective column (x=0 or x=25) and block offset.

**Diagram: SB_SPRAM256KA Port to IPConnect Net Mapping (instance 0,0,1)**

```mermaid
graph LR
    subgraph "SB_SPRAM256KA (0,0,1)"
        ADDR["ADDRESS[13:0]"]
        DIN["DATAIN[15:0]"]
        DOUT["DATAOUT[15:0]"]
        MWREN["MASKWREN[3:0]"]
        CTRL["WREN, CHIPSELECT\nCLOCK, STANDBY\nSLEEP, POWEROFF"]
    end

    subgraph "IPConnect Tile (0,1)"
        I1_CLK["clk"]
        I1_IN3["lutff_[7:0]/in_3 (DATAIN[7:0])"]
        I1_IN1["lutff_[7:0]/in_1 (DATAIN[15:8])"]
        I1_OP["slf_op_[7:0] (DATAOUT[7:0])"]
    end

    subgraph "IPConnect Tile (0,2)"
        I2_IN1["lutff_[7:0]/in_1 (ADDRESS[7:0])"]
        I2_IN0["lutff_[1:0]/in_0 (ADDRESS[9:8])"]
        I2_OP["slf_op_[7:0] (DATAOUT[15:8])"]
    end

    subgraph "IPConnect Tile (0,3)"
        I3_IN3["lutff_[5:0]/in_3 (ADDRESS[13:8] partial)"]
        I3_IN0["lutff_[3:0]/in_0 (MASKWREN[3:0])"]
        I3_IN1["lutff_4/in_1 (WREN)\nlutff_6/in_1 (CHIPSELECT)"]
    end

    subgraph "IPConnect Tile (0,4)"
        I4_IN3["lutff_[0,2,4]/in_3 (STANDBY, SLEEP, POWEROFF)"]
    end

    ADDR --> I2_IN1
    DIN --> I1_IN3
    DIN --> I1_IN1
    DOUT --- I1_OP
    DOUT --- I2_OP
    MWREN --> I3_IN0
    CTRL --> I3_IN1
    CTRL --> I4_IN3
    CTRL --> I1_CLK
```

Sources: [docs/source/ultraplus.rst:239-310](), [icefuzz/tests/spram/up5k_spram_data.txt:1-59]()

Full signal-to-net data for all four SPRAM blocks is in [icefuzz/tests/spram/up5k_spram_data.txt:1-237](). The fuzzing script that generated it is [icefuzz/tests/spram/fuzz_spram.py:1-175]().

---

## Internal Oscillators

Both oscillators connect through IPConnect tiles. Their outputs can optionally drive global networks by setting the `padin` extra bit.

### SB_HFOSC

The `SB_HFOSC` primitive produces a 48 MHz internal clock (with optional divider).

| Port | Tile | Net |
|---|---|---|
| `CLKHFPU` (input) | `(0, 29)` | `lutff_0/in_1` |
| `CLKHFEN` (input) | `(0, 29)` | `lutff_7/in_3` |
| `CLKHF` (output) | `(0, 28)` | `slf_op_7` |

The output also drives `padin` of `glb_netwk_4`.

Divider configuration:

| Parameter | Tile | Bit |
|---|---|---|
| `CLKHF_DIV[1]` | DSP1 `(0, 16)` | `CBIT_4` |
| `CLKHF_DIV[0]` | DSP1 `(0, 16)` | `CBIT_3` |

An undocumented trimming interface (`TRIM0`–`TRIM9`) is also available: `TRIM[3:0]` connect to `(25, 28, lutff_[7:4]/in_0)` and `TRIM[9:4]` connect to `(25, 29, lutff_[5:0]/in_3)`. Trimming requires `CBIT_5` of tile `(0, 16)` to be set.

### SB_LFOSC

The `SB_LFOSC` produces a ~10 kHz internal clock and has no configuration bits.

| Port | Tile | Net |
|---|---|---|
| `CLKLFPU` (input) | `(25, 29)` | `lutff_0/in_1` |
| `CLKLFEN` (input) | `(25, 29)` | `lutff_7/in_3` |
| `CLKLF` (output) | `(25, 29)` | `slf_op_0` |

The output also drives `padin` of `glb_netwk_5`.

Sources: [docs/source/ultraplus.rst:191-235]()

---

## RGB LED Driver (SB_RGBA_DRV)

`SB_RGBA_DRV` is a 3-channel constant-current driver (2–24 mA) broken out on physical pins 39, 40, and 41 of the QFN48 package. It is implemented through IPConnect tiles and is separate from the normal IO cell structure on those pins.

An example instantiation is in [examples/up5k_rgb/rgb.v:63-78]() with pin assignments in [examples/up5k_rgb/rgb.pcf:1-4]().

### Signal Connections

| Signal | Tile + Net |
|---|---|
| `CURREN` | `(25, 29, lutff_6/in_3)` |
| `RGBLEDEN` | `(0, 30, lutff_1/in_1)` |
| `RGB0PWM` | `(0, 30, lutff_2/in_1)` |
| `RGB1PWM` | `(0, 30, lutff_3/in_1)` |
| `RGB2PWM` | `(0, 30, lutff_4/in_1)` |

### Configuration Bits

| Parameter | Tile + Bit |
|---|---|
| `RGBA_DRV_EN` | `(0, 28, CBIT_5)` |
| `CURRENT_MODE` | `(0, 28, CBIT_4)` |
| `RGB0_CURRENT[1:0]` | `(0, 28, CBIT_[7:6])` |
| `RGB0_CURRENT[5:2]` | `(0, 29, CBIT_[3:0])` |
| `RGB1_CURRENT[3:0]` | `(0, 29, CBIT_[7:4])` |
| `RGB1_CURRENT[5:4]` | `(0, 30, CBIT_[1:0])` |
| `RGB2_CURRENT[5:0]` | `(0, 30, CBIT_[7:2])` |

`RGBA_DRV_EN` is automatically set if any channel is enabled.

Sources: [docs/source/ultraplus.rst:312-351]()

---

## Hard IP

The UP5K contains three types of soft-register-accessible hard IP: two I2C controllers (`SB_I2C`), two SPI controllers (`SB_SPI`), and one LED PWM generator (`SB_LEDDA_IP`). All use a common 8-bit register bus with the `SBADRI`, `SBDATI`, `SBDATO`, `SBCLKI`, `SBRWI`, `SBSTBI`, `SBACKO` signals.

**Diagram: Hard IP Primitive to IPConnect Tile Location**

```mermaid
graph TD
    subgraph "Left Column (x=0)"
        SPI_L["SB_SPI\n(0, 0, 0)\nIPConnect tiles y=19-22"]
        SPRAM_L["SB_SPRAM256KA x2\n(0,0,1) and (0,0,2)\nIPConnect tiles y=1-4"]
        HFOSC["SB_HFOSC\nIPConnect tiles y=28-29"]
        LEDDA["SB_LEDDA_IP\n(0, 31, 2)\nIPConnect tiles y=28-29"]
        I2C_L["SB_I2C\n(0, 31, 0)\nIPConnect tiles y=29-30"]
        RGBA["SB_RGBA_DRV\nIPConnect tiles y=28-30"]
    end
    subgraph "Right Column (x=25)"
        SPI_R["SB_SPI\n(25, 0, 1)\nIPConnect tiles y=19-22"]
        SPRAM_R["SB_SPRAM256KA x2\n(25,0,3) and (25,0,4)\nIPConnect tiles y=1-4"]
        LFOSC["SB_LFOSC\nIPConnect tile y=29"]
        I2C_R["SB_I2C\n(25, 31, 0)\nIPConnect tiles y=29-30"]
    end
```

Sources: [docs/source/ultraplus.rst:402-413](), [icefuzz/tests/ip/trace_ip.py:11-14]()

### SB_I2C

Two I2C instances exist: `(0, 31, 0)` on the left and `(25, 31, 0)` on the right. Each uses two IPConnect tiles for its port connections. The register bus and I2C physical signals connect as follows (shown for the left instance; right instance replaces x=0 with x=25):

| Signal | Tile | Net |
|---|---|---|
| `SBCLKI` | `(0, 30)` | `clk` |
| `SBSTBI` | `(0, 29)` | `lutff_3/in_0` |
| `SBRWI` | `(0, 29)` | `lutff_4/in_0` |
| `SBADRI[6:0]` | `(0, 30)` | `lutff_[7:1]/in_0` |
| `SBADRI7` | `(0, 29)` | `lutff_2/in_0` |
| `SBDATI[2:0]` | `(0, 29)` | `lutff_[7:5]/in_0` |
| `SBDATI[3]` | `(0, 30)` | `lutff_0/in_3` |
| `SBDATI[6:4]` | `(0, 30)` | `lutff_[7:5]/in_1` |
| `SBDATI[7]` | `(0, 30)` | `lutff_0/in_0` |
| `SBDATO[1:0]` | `(0, 29)` | `slf_op_[7:6]` |
| `SBDATO[7:2]` | `(0, 30)` | `slf_op_[5:0]` |
| `SBACKO` | `(0, 30)` | `slf_op_6` |
| `I2CIRQ` | `(0, 30)` | `slf_op_7` |
| `I2CWKUP` | `(0, 29)` | `slf_op_5` |
| `SCLI` | `(0, 29)` | `lutff_2/in_1` |
| `SCLO` | `(0, 29)` | `slf_op_3` |
| `SCLOE` | `(0, 29)` | `slf_op_4` |
| `SDAI` | `(0, 29)` | `lutff_1/in_1` |
| `SDAO` | `(0, 29)` | `slf_op_1` |
| `SDAOE` | `(0, 29)` | `slf_op_2` |

Enable bits (both must be set to activate the I2C block):

| Config | Tile | Net |
|---|---|---|
| `I2C_ENABLE_0` | `(13, 31)` | `cbit2usealt_in_0` |
| `I2C_ENABLE_1` | `(12, 31)` | `cbit2usealt_in_1` |

`SDA_INPUT_DELAYED` and `SDA_OUTPUT_DELAYED` are also fuzzable configuration bits in tiles near `(12, 31)`.

Sources: [icefuzz/tests/ip/up5k_I2C_data.txt:1-42](), [docs/source/ultraplus.rst:405-500]()

### SB_SPI

Two SPI instances exist: `(0, 0, 0)` on the left and `(25, 0, 1)` on the right. Each uses IPConnect tiles `y=19` through `y=22` for its connections (shown for left instance):

| Signal | Tile | Net |
|---|---|---|
| `SBCLKI` | `(0, 20)` | `clk` |
| `SBSTBI` | `(0, 20)` | `lutff_6/in_3` |
| `SBRWI` | `(0, 19)` | `lutff_0/in_3` |
| `SBADRI[1:0]` | `(0, 19)` | `lutff_[2:1]/in_1` |
| `SBADRI[7:2]` | `(0, 20)` | `lutff_[5:0]/in_3` |
| `SBDATI[6:0]` | `(0, 19)` | `lutff_[7:1]/in_3` |
| `SBDATI7` | `(0, 19)` | `lutff_0/in_1` |
| `SBDATO[6:0]` | `(0, 19)` | `slf_op_[7:1]` |
| `SBDATO7` | `(0, 20)` | `slf_op_0` |
| `SBACKO` | `(0, 20)` | `slf_op_1` |
| `SPIIRQ` | `(0, 20)` | `slf_op_2` |
| `SPIWKUP` | `(0, 20)` | `slf_op_3` |
| `SI` | `(0, 22)` | `lutff_7/in_3` |
| `SO` | `(0, 20)` | `slf_op_4` |
| `SOE` | `(0, 20)` | `slf_op_5` |
| `MI` | `(0, 22)` | `lutff_0/in_1` |
| `MO` | `(0, 20)` | `slf_op_6` |
| `MOE` | `(0, 20)` | `slf_op_7` |
| `SCKI` | `(0, 22)` | `lutff_1/in_1` |
| `SCKO` | `(0, 21)` | `slf_op_0` |
| `SCKOE` | `(0, 21)` | `slf_op_1` |
| `SCSNI` | `(0, 22)` | `lutff_2/in_1` |
| `MCSNO[3:0]` | `(0, 21-22)` | various `slf_op_*` |
| `MCSNOE[3:0]` | `(0, 21-22)` | various `slf_op_*` |

Enable bits (left instance):

| Config | Tile | Net |
|---|---|---|
| `SPI_ENABLE_0` | `(7, 0)` | `cbit2usealt_in_0` |
| `SPI_ENABLE_1` | `(7, 0)` | `cbit2usealt_in_1` |
| `SPI_ENABLE_2` | `(6, 0)` | `cbit2usealt_in_0` |
| `SPI_ENABLE_3` | `(6, 0)` | `cbit2usealt_in_1` |

Sources: [icefuzz/tests/ip/up5k_SPI_data.txt:1-54]()

### SB_LEDDA_IP

One `SB_LEDDA_IP` instance exists at `(0, 31, 2)`. It uses IPConnect tiles `y=28` and `y=29`.

| Signal | Tile | Net |
|---|---|---|
| `LEDDEXE` | `(0, 28)` | `lutff_0/in_1` |
| `LEDDCS` | `(0, 28)` | `lutff_2/in_0` |
| `LEDDCLK` | `(0, 29)` | `clk` |
| `LEDDDEN` | `(0, 28)` | `lutff_1/in_1` |
| `LEDDADDR[3:0]` | `(0, 28)` | `lutff_[7:4]/in_0` |
| `LEDDDAT[5:0]` | `(0, 28)` | `lutff_[7:2]/in_1` |
| `LEDDDAT[7:6]` | `(0, 28)` | `lutff_[1:0]/in_0` |
| `LEDDON` | `(0, 29)` | `slf_op_0` |
| `PWMOUT0` | `(0, 28)` | `slf_op_4` |
| `PWMOUT1` | `(0, 28)` | `slf_op_5` |
| `PWMOUT2` | `(0, 28)` | `slf_op_6` |

Sources: [icefuzz/tests/ip/up5k_LEDDA_IP_data.txt:1-23]()

---

## IO Changes

### UltraPlus Pullup Strength Bits

UltraPlus IO tiles include additional bits not present in LP/HX devices. The bits `padeb_test_0` and `padeb_test_1` are set for all non-output pins. Programmable pullup strength is also available per cell:

| Strength | Cell 0 Bit | Cell 1 Bit |
|---|---|---|
| 3.3 kΩ | `cf_bit_32` / `B7[10]` | `cf_bit_36` / `B13[10]` |
| 6.8 kΩ | `cf_bit_33` / `B6[10]` | `cf_bit_37` / `B12[10]` |
| 10 kΩ | `cf_bit_34` / `B7[15]` | `cf_bit_38` / `B13[15]` |
| 100 kΩ (default) | `!cf_bit_35` / `!B6[15]` | `!cf_bit_39` / `!B12[15]` |

Sources: [docs/source/ultraplus.rst:353-376]()

### I3C-Capable IO (SB_IO_I3C)

Two pins (23 and 25 in the SG48 package) are designed for MIPI I³C. Each has a fixed 100 kΩ weak pullup and a switchable strong pullup (configurable via the strength table above). The strong pullup control signals route through IPConnect tiles, not the IO tile directly.

| Signal | Pin 23 `(19, 31, 0)` | Pin 25 `(19, 31, 1)` |
|---|---|---|
| `PU_ENB` | `(25, 27, lutff_6/in_0)` | `(25, 27, lutff_7/in_0)` |
| `WEAK_PU_ENB` | `(25, 27, lutff_4/in_0)` | `(25, 27, lutff_5/in_0)` |

An example `SB_IO_I3C` instantiation is in [icefuzz/tests/sb_io_i3c.v:1-35]() with pin constraints in [icefuzz/tests/sb_io_i3c.pcf:1-8]().

Sources: [docs/source/ultraplus.rst:378-400]()

---

# Page: Fuzzing and Database Generation

# Fuzzing and Database Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/Makefile](icefuzz/Makefile)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icefuzz/fuzzconfig.py](icefuzz/fuzzconfig.py)
- [icefuzz/icecube.sh](icefuzz/icecube.sh)
- [icefuzz/make_aig.py](icefuzz/make_aig.py)
- [icefuzz/make_pll.py](icefuzz/make_pll.py)

</details>



This page describes the `icefuzz` directory: the system Project IceStorm uses to reverse-engineer the iCE40 bitstream format. It covers how the proprietary iCEcube2 toolchain is driven to produce thousands of known-configuration bitstreams, how those bitstreams are analyzed to extract configuration bit patterns, and how the resulting data is compiled into `iceboxdb.py`.

For how `iceboxdb.py` is consumed by the icebox Python library, see [icebox Python Library](#2.2). For the chipdb generation that runs on top of `iceboxdb.py`, see [Chip Database Generation](#2.2.4). For timing data extraction (a parallel pipeline using `.sdf` files), see [Timing Data Extraction](#4.4).

---

## Overview

The iCE40 bitstream format was not publicly documented by Lattice. IceStorm reverse-engineered it by a systematic fuzzing approach:

1. **Generate** many small Verilog designs that instantiate individual primitives with randomized parameters.
2. **Synthesize and place-and-route** each design through the proprietary iCEcube2 toolchain to produce a binary bitstream.
3. **Convert** each bitstream to the `.asc` ASCII format using `iceunpack`.
4. **Extract** bit patterns per tile type from the `.asc` and `.glb` output files.
5. **Classify** extracted bits into routing, IOB, PLL, ColBufCtrl, and other functional categories.
6. **Export** the final database into `iceboxdb.py` as embedded Python string constants.

The entire system lives under the `icefuzz/` directory. The `Makefile` coordinates all phases. Normal users of IceStorm do not need to run this pipeline — the pre-computed `cached_*.txt` files and the compiled `iceboxdb.py` are committed to the repository.

Sources: [icefuzz/Makefile:1-215](), [icefuzz/fuzzconfig.py:1-128]()

---

## Pipeline Architecture

**Diagram: Full Fuzzing and Database Generation Pipeline**

```mermaid
flowchart TD
    A["make_*.py scripts\n(test case generators)"] -->|"Verilog + PCF files"| B["icecube.sh\n(iCEcube2 wrapper)"]
    B -->|".bin .asc .glb .sdf .vsb"| C["extract.py\n(per-tile bit extraction)"]
    C -->|"data_DEVICE_TEST.txt"| D["Makefile aggregation\n(grep + sort-u)"]
    D -->|"bitdata_TYPE.txt"| E["database.py\n(bit classification)"]
    E -->|"database_TYPE.txt"| F["export.py\n(embed into Python)"]
    F -->|"../icebox/iceboxdb.py"| G["iceboxdb.py\n(embedded string constants)"]
    B -->|".glb"| H["glbcheck.py\n(consistency check)"]
    H -->|"pass/fail"| B
    G -->|"consumed by"| I["icebox.py\n(tile_db, follow_net, etc.)"]
```

Sources: [icefuzz/Makefile:187-194](), [icefuzz/icecube.sh:482-505](), [icefuzz/export.py:1-19]()

---

## Device and Test Configuration (`fuzzconfig.py`)

`icefuzz/fuzzconfig.py` is imported by all `make_*.py` scripts. It defines per-device constants based on the `ICEDEVICE` environment variable.

| Variable | Purpose |
|---|---|
| `device_class` | Read from `ICEDEVICE` env var (`1k`, `8k`, `5k`, `u4k`, `384`, `4k`) |
| `num` | Number of randomized test cases to generate per test type (20) |
| `pins` | List of usable I/O package pins for the selected device |
| `gpins` | Global buffer input pins (kept separate from regular `pins`) |
| `num_ramb40` | Number of RAMB40 blocks available on the device |
| `num_dsp` | Number of DSP blocks (non-zero for `5k` and `u4k`) |

The `output_makefile(working_dir, fuzzname)` function writes a `Makefile` into each test working directory. Each rule invokes `icecube.sh` to build a `.bin` file, and then `glbcheck.py` to validate the result.

Sources: [icefuzz/fuzzconfig.py:1-128]()

---

## Test Case Generation (`make_*.py`)

Each test type has a corresponding `make_*.py` script. When run, a script:

1. Creates a working directory named `work_DEVICECLASS_TESTNAME/`.
2. Generates `num` randomized Verilog (`.v`) and constraint (`.pcf`) files.
3. Calls `output_makefile()` to write a `Makefile` that will invoke `icecube.sh` on each pair.

The `Makefile` at the top level invokes these via the `data_template` pattern:

```
data_$(DEVICECLASS)_$(TEST).txt: make_$(TEST).py ../icepack/icepack
    ICEDEVICE=$(DEVICECLASS) python3 make_$(TEST).py
    +ICEDEV=$(DEVICE) $(MAKE) -C work_$(DEVICECLASS)_$(TEST)
    ICEDEVICE=$(DEVICECLASS) python3 extract.py work_$(DEVICECLASS)_$(TEST)/*.glb > $@
```

**Diagram: Test Types by Device Class**

```mermaid
flowchart LR
    subgraph "all_devices"
        T1["binop"]
        T2["pin2pin"]
        T3["mesh"]
        T4["fanout"]
        T5["logic"]
        T6["cluster"]
        T7["iopack"]
        T8["io"]
        T9["gbio / gbio2"]
        T10["prim"]
        T11["fflogic"]
    end
    subgraph "not_384"
        T12["ram40"]
        T13["mem"]
        T14["pll"]
        T15["aig"]
    end
    subgraph "5k_only"
        T16["dsp"]
        T17["upip"]
    end
    subgraph "u4k_only"
        T18["dsp"]
        T19["uip"]
    end
```

Sources: [icefuzz/Makefile:36-63](), [icefuzz/fuzzconfig.py:120-128]()

### Example: `make_pll.py`

`make_pll.py` randomly selects from `SB_PLL40_CORE`, `SB_PLL40_2F_CORE`, `SB_PLL40_PAD`, `SB_PLL40_2_PAD`, and `SB_PLL40_2F_PAD`. It generates random values for `DIVR`, `DIVF`, `DIVQ`, `FILTER_RANGE`, `FEEDBACK_PATH`, `DELAY_ADJUSTMENT_MODE_FEEDBACK`, `FDA_FEEDBACK`, `FDA_RELATIVE`, `SHIFTREG_DIV_MODE`, and `PLLOUT_SELECT` parameters. Pin assignments are drawn from random permutations of `pins`.

Sources: [icefuzz/make_pll.py:1-129]()

### Example: `make_aig.py`

`make_aig.py` generates random and-inverter graphs (AIG). For `1k`-class devices it generates 100 AND gates; for `8k`-class it generates 1000. This exercises the logic tile routing exhaustively.

Sources: [icefuzz/make_aig.py:1-61]()

---

## iCEcube2 Integration (`icecube.sh`)

`icecube.sh` is the bridge between the fuzzing infrastructure and the proprietary Lattice iCEcube2 toolchain. It is invoked as:

```
bash icecube.sh [-1k|-8k|-384|-ul1k|-up5k|-lm4k|-u4k] <project_name>
```

The `ICEDEV` environment variable (or the flag) determines the device/package pair.

**Diagram: icecube.sh Internal Pipeline**

```mermaid
flowchart TD
    A["input.v + input.pcf + input.sdc"] --> B["LSE synthesis\n(synthesis -f impl_lse.prj)"]
    B -->|"impl/impl.edf"| C["edifparser\n(netlist conversion)"]
    C -->|"netlist/oadb-top"| D["sbtplacer\n(placement)"]
    D -->|"outputs/placer/"| E["packer"]
    E -->|"outputs/packer/"| F["sbrouter\n(routing)"]
    F -->|"outputs/router/"| G["netlister\n(Verilog + SDF output)"]
    G -->|"top_sbt.v, top_sbt.sdf"| H["sbtimer\n(timing analysis)"]
    H -->|"top_timing.rpt, top_sbt.sdf"| I["bitmap\n(bitstream generation)"]
    I -->|"top_bitmap.bin, top_bitmap_glb.txt"| J["iceunpack\n(bin to asc)"]
    J -->|"project.asc"| K["Output files"]
```

### Output Files

After `icecube.sh` completes, the following files are copied to the working directory:

| File | Source | Contents |
|---|---|---|
| `<name>.bin` | `outputs/bitmap/top_bitmap.bin` | Binary bitstream |
| `<name>.glb` | `outputs/bitmap/top_bitmap_glb.txt` | Global buffer annotation file |
| `<name>.asc` | Via `iceunpack` | ASCII bitstream |
| `<name>.psb` | `outputs/placer/top_sbt.pcf` | Post-place PCF |
| `<name>.vsb` | `outputs/netlist/top_sbt.v` | Post-route Verilog netlist |
| `<name>.sdf` | `outputs/netlist/top_sbt.sdf` | Standard Delay Format (HX timing) |
| `<name>.slp` | `outputs/netlist/top_sbt_lp.sdf` | LP-variant SDF (when `ICE_SBTIMER_LP=1`) |
| `<name>.rpt` | `outputs/netlist/top_timing.rpt` | Timing report |

The `ICECUBEDIR` environment variable sets the iCEcube2 installation directory (default: `/opt/lscc/iCEcube2.2015.08`).

Sources: [icefuzz/icecube.sh:31-505]()

### Device/Package Mapping

`icecube.sh` translates the `ICEDEV` string (e.g., `hx1k-tq144`) into the three variables iCEcube2 requires: `iCE40DEV`, `iCEPACKAGE`, and `icetech`. A subset of supported mappings:

| `ICEDEV` | `iCE40DEV` | `iCEPACKAGE` | `icetech` |
|---|---|---|---|
| `hx1k-tq144` | `iCE40HX1K` | `TQ144` | `SBTiCE40` |
| `hx8k-ct256` | `iCE40HX8K` | `CT256` | `SBTiCE40` |
| `lp384-cm49` | `iCE40LP384` | `CM49` | `SBTiCE40` |
| `up5k-sg48` | `iCE40UP5K` | `SG48` | `SBTiCE40UP` |
| `lm4k-cm49` | `iCE40LM4K` | `CM49` | `SBTiCE40LM` |
| `u4k-sg48` | `iCE5LP4K` | `SG48` | `SBTiCE5LP` |

Sources: [icefuzz/icecube.sh:83-320]()

---

## Bit Extraction (`extract.py`)

After `icecube.sh` runs, `extract.py` is invoked with the `.glb` files from a test's working directory:

```
python3 extract.py work_DEVICE_TEST/*.glb > data_DEVICE_TEST.txt
```

`extract.py` parses each `.glb` file (iCEcube2's global buffer annotation), identifies which tile each bit belongs to by tile type, and normalizes `logic_op_prefix` names. The output `data_*.txt` files have one line per bit per design, with a tile-type prefix (`io`, `logic`, `ramb`, `ramt`, `dsp0_5k`, etc.) followed by the raw bit record.

`glbcheck.py` is called after each `icecube.sh` run to verify consistency between the `.asc` and `.glb` outputs.

Sources: [icefuzz/Makefile:187-194](), [icefuzz/fuzzconfig.py:121-128]()

---

## Makefile Aggregation

The top-level `icefuzz/Makefile` aggregates all `data_DEVICE_TEST.txt` files into per-tile-type `bitdata_TYPE.txt` files using `grep` and `sort -u`:

```makefile
bitdata_io.txt: data_cached.txt $(addprefix data_$(DEVICECLASS)_,$(addsuffix .txt,$(TESTS)))
    grep ^io $^ | tr -s ' ' | tr -d '\r' | cut -f2- -d' ' | sort -u > $@
```

This union of all observations across all test cases gives the complete set of known routing and configuration bit patterns for each tile type.

The `data_cached.txt` target combines all `cached_*.txt` files, which contain pre-computed bit data checked in to the repository. These cached files allow the `database` target to be built without running new iCEcube2 jobs when only some device classes are being re-fuzzed.

Sources: [icefuzz/Makefile:63-180]()

---

## Database Processing (`database.py`)

`database.py` reads each `bitdata_TYPE.txt` file and produces a structured `database_TYPE.txt`. The central function is `read_database(filename, tile_type)`.

**Diagram: read_database Internal Processing**

```mermaid
flowchart TD
    A["bitdata_TYPE.txt\n(raw iCEcube2 annotations)"] --> B["Parse each line\ninto (bit, record) tuples\nraw_db list"]
    B --> C{"Record type?"}
    C -->|"routing"| D["Add to raw_db\nas routing triple"]
    C -->|"Enable bit of Mux MuxEn"| E["route_to_buffer set\nadd_mux_bits dict\nConvert routing -> buffer"]
    C -->|"IoCtrl"| F["Strip prefix\nSkip LP384 reversals"]
    C -->|"IOB_0 / IOB_1"| G["Add PINTYPE bits"]
    C -->|"PLL"| H["Normalize PLLCONFIG_ names"]
    C -->|"ColBufCtrl"| I["Normalize glb_netwk_ names\n(1k_ / 8k_ prefix)"]
    C -->|"Cascade"| J["Remap to buffer or RamCascade"]
    C -->|"RamConfig"| K["Normalize PowerUp / CBIT_"]
    C -->|"NegClk / Icegate / LC_N"| L["Add single-key tuple"]
    C -->|"IpConfig"| M["Normalize CBIT_ prefix"]
    D & E & F & G & H & I & J & K & L & M --> N["func_to_bits dict\nGroup bits by function"]
    N --> O["bit_groups: union overlapping bit sets"]
    O --> P["Resolve active-high vs active-low\n(add ! prefix for inactive bits)"]
    P --> Q["database_TYPE.txt\n(tab-separated bit groups + function tuples)"]
```

### Bit Record Format

The raw `bitdata_TYPE.txt` lines look like iCEcube2 internal annotations:

```
(row col) routing <source_wire> <X> <dest_wire>
(row col) Enable bit of Mux <mux_name> => <source> <dest>
(row col) IO control bit: IE_0
(row col) Column buffer control bit: IO_half_column_clock_enable_3
(row col) PLL config bit: CLOCK_T_0_0_IOLEFT_pll_cf_bit_1
```

`database.py` normalizes these into canonical forms. Key normalizations:

| Raw prefix | Normalized form |
|---|---|
| `Enable bit of Mux` | `MuxEn` → then reclassified as `buffer` |
| `IO control bit:` | `IoCtrl` |
| `Column buffer control bit:` | `ColBufCtrl` |
| `Negative Clock bit` | `NegClk` |
| `Cascade (buffer Enable )?bit:` | `Cascade` |
| `Ram config bit:` | `RamConfig` |
| `PLL config bit:` | `PLL` |
| `Icegate Enable bit:` | `Icegate` |
| `MAC16 functional bit:` / `Hard IP config bit:` | `IpConfig` |

The `wire_gbuf/in` internal name is globally renamed to `fabout`.

`MuxEn` entries that correspond to `routing` entries are converted to `buffer` records. The active/inactive bit polarity is resolved: if two bits always appear together with one high and one low, the low bit gets a `!` prefix in the output.

Sources: [icefuzz/database.py:1-167]()

### Output Files Produced

`database.py` writes:

| Output file | Tile type |
|---|---|
| `database_io.txt` | IO tiles |
| `database_logic.txt` | Logic tiles |
| `database_ramb.txt` | RAMB tiles (1k/lp) |
| `database_ramt.txt` | RAMT tiles (1k/lp) |
| `database_ramb_8k.txt` | RAMB tiles (8k) |
| `database_ramt_8k.txt` | RAMT tiles (8k) |
| `database_dsp0_5k.txt` through `database_dsp3_5k.txt` | DSP tiles (5k) |
| `database_ipcon_5k.txt` | IPConnect tiles (5k) |

Sources: [icefuzz/database.py:135-167]()

---

## Cached Database Files

The `icefuzz/` directory contains pre-computed `cached_*.txt` files:

- `cached_io.txt`, `cached_logic.txt`
- `cached_ramb.txt`, `cached_ramt.txt`
- `cached_ramb_8k.txt`, `cached_ramt_8k.txt`
- `cached_dsp0_5k.txt` through `cached_dsp3_5k.txt`
- `cached_ipcon_5k.txt`

These are used by the `data_cached.txt` Makefile target, which prefixes each line with its tile type and combines them. When the `database` make target runs, it diffs the newly generated `bitdata_*.txt` against the cached versions and updates the cache only if there are changes.

```makefile
diff -U0 cached_io.txt bitdata_io.txt || cp -v bitdata_io.txt cached_io.txt
```

This allows partial re-fuzzing: device classes not being re-fuzzed contribute their cached data unchanged.

Sources: [icefuzz/Makefile:63-89](), [icefuzz/cached_dsp3_5k.txt:1-50]()

---

## Export to `iceboxdb.py` (`export.py`)

`export.py` is the final step. It reads all `database_*.txt` files and writes them into `../icebox/iceboxdb.py` as Python triple-quoted string constants:

```python
database_io_txt = """
B1[9]	ColBufCtrl	glb_netwk_0
...
"""
database_logic_txt = """
...
"""
```

The variable naming pattern is `<filename without extension>_txt`. `icebox.py`'s `tile_db()` method selects the appropriate constant based on tile type and parses it at runtime.

Sources: [icefuzz/export.py:1-19](), [icebox/iceboxdb.py:1-30]()

**Diagram: export.py Output Variables in iceboxdb.py**

```mermaid
flowchart LR
    subgraph "icefuzz"
        F1["database_io.txt"] --> E["export.py"]
        F2["database_logic.txt"] --> E
        F3["database_ramb.txt"] --> E
        F4["database_ramt.txt"] --> E
        F5["database_ramb_8k.txt"] --> E
        F6["database_ramt_8k.txt"] --> E
        F7["database_dsp0_5k.txt"] --> E
        F8["database_dsp1_5k.txt"] --> E
        F9["database_dsp2_5k.txt"] --> E
        F10["database_dsp3_5k.txt"] --> E
        F11["database_ipcon_5k.txt"] --> E
    end
    subgraph "icebox/iceboxdb.py"
        V1["database_io_txt"]
        V2["database_logic_txt"]
        V3["database_ramb_txt"]
        V4["database_ramt_txt"]
        V5["database_ramb_8k_txt"]
        V6["database_ramt_8k_txt"]
        V7["database_dsp0_5k_txt"]
        V8["database_dsp1_5k_txt"]
        V9["database_dsp2_5k_txt"]
        V10["database_dsp3_5k_txt"]
        V11["database_ipcon_5k_txt"]
    end
    E --> V1 & V2 & V3 & V4 & V5 & V6 & V7 & V8 & V9 & V10 & V11
```

Sources: [icefuzz/export.py:1-19](), [icebox/iceboxdb.py:1-10]()

---

## Running the Pipeline

The `database` make target in `icefuzz/Makefile` coordinates the full pipeline for a chosen device class:

```bash
# Fuzz for 1k (default)
make DEVICECLASS=1k database

# Fuzz for 8k
make DEVICECLASS=8k database

# Fuzz for up5k (includes DSP and IPCON tiles)
make DEVICECLASS=5k database
```

The `timings` make target runs the separate timing extraction pipeline using the `.sdf` and `.vsb` files produced by `icecube.sh`. See [Timing Data Extraction](#4.4) for details.

Sources: [icefuzz/Makefile:1-216]()

---

# Page: iCEcube2 Integration

# iCEcube2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icefuzz/Makefile](icefuzz/Makefile)
- [icefuzz/fuzzconfig.py](icefuzz/fuzzconfig.py)
- [icefuzz/icecube.sh](icefuzz/icecube.sh)
- [icefuzz/make_aig.py](icefuzz/make_aig.py)
- [icefuzz/make_pll.py](icefuzz/make_pll.py)

</details>



## Purpose and Scope

This page documents `icefuzz/icecube.sh`, the shell script that drives the proprietary iCEcube2 toolchain as part of the IceStorm bitstream fuzzing infrastructure. `icecube.sh` accepts a Verilog design, runs it through iCEcube2's full synthesis-to-bitmap pipeline, and concludes by invoking `iceunpack` to produce a `.asc` ASCII bitstream file that the rest of the fuzzing pipeline can consume.

This page covers only the iCEcube2 wrapper itself. For how the generated `.asc` files and `.glb` files feed into the bitstream database extraction pipeline, see [Database Processing Pipeline](#4.3). For the test case generators that call `icecube.sh`, see [Test Case Generation Scripts](#4.2). For how timing SDF files produced here are processed, see [Timing Data Extraction](#4.4).

---

## Prerequisites and Installation

iCEcube2 must be installed separately from the IceStorm tools. The script targets version `iCEcube2.2015.08` by default.

| Item | Expected Location |
|---|---|
| iCEcube2 installation | `/opt/lscc/iCEcube2.2015.08` (or override via `$ICECUBEDIR`) |
| License file | `$ICECUBEDIR/license.dat` |
| Lattice LSE synthesizer | `$ICECUBEDIR/LSE/bin/lin[64]/synthesis` |
| SBT backend binaries | `$ICECUBEDIR/sbt_backend/bin/linux/opt/` |

On 64-bit Ubuntu systems, the comments in the script list the required 32-bit compatibility libraries and two `sed` patches needed for the Synplify Pro wrapper scripts. The LSE synthesizer (which the script actually uses) does not require those patches.

[icefuzz/icecube.sh:1-29]()

---

## Command-Line Usage

```
bash icecube.sh [-1k|-8k|-384|-ul1k|-up5k|-lm4k|-u4k] <project_name>
```

`<project_name>` is a base name. The script expects:
- `<project_name>.v` — Verilog source (top module must be named `top`)
- `<project_name>.sdc` — timing constraints (optional, empty file created if absent)
- `<project_name>.pcf` — physical pin constraints (optional, empty file created if absent)

The device flag sets the `ICEDEV` environment variable if not already set externally. If no flag is given, `ICEDEV` defaults to `hx1k-tq144`.

[icefuzz/icecube.sh:34-70]()

---

## Device and Package Configuration

`ICEDEV` is a string of the form `<family>-<package>`. The script uses a two-stage `case` statement to resolve it into five internal variables used throughout the rest of the pipeline.

**Stage 1: `ICEDEV` → `iCEPACKAGE` and `iCE40DEV`**

[icefuzz/icecube.sh:83-247]()

**Stage 2: `iCE40DEV` → `icetech`, `libfile`, `devfile`**

[icefuzz/icecube.sh:249-320]()

The following table summarizes the mapping for the most commonly used device classes:

| `ICEDEV` | `iCEPACKAGE` | `iCE40DEV` | `icetech` | `libfile` | `devfile` |
|---|---|---|---|---|---|
| `hx1k-tq144` | `TQ144` | `iCE40HX1K` | `SBTiCE40` | `ice40HX1K.lib` | `ICE40P01.dev` |
| `hx8k-ct256` | `CT256` | `iCE40HX8K` | `SBTiCE40` | `ice40HX8K.lib` | `ICE40P08.dev` |
| `lp384-cm49` | `CM49` | `iCE40LP384` | `SBTiCE40` | `ice40LP384.lib` | `ICE40P03.dev` |
| `up5k-sg48` | `SG48` | `iCE40UP5K` | `SBTiCE40UP` | `ice40UP5K.lib` | `ICE40T05.dev` |
| `lm4k-cm49` | `CM49` | `iCE40LM4K` | `SBTiCE40LM` | `ice40LM4K.lib` | `ICE40R04.dev` |
| `u4k-sg48` | `SG48` | `iCE5LP4K` | `SBTiCE5LP` | `ice40TH4K.lib` | `ICE40T04.dev` |
| `ul1k-cm36a` | `CM36A` | `iCE40UL1K` | `SBTiCE40UL` | `ice40BT1K.lib` | `ICE40T01.dev` |

The `icetech` value is used in the LSE project file as the `-a` technology option. The `libfile` and `devfile` are paths relative to `$ICECUBEDIR/sbt_backend/devices/`.

**Device resolution diagram:**

```mermaid
flowchart TD
    ENV["\"ICEDEV env var\n(e.g. hx1k-tq144)\""]
    FLAG["\"CLI flag\n(-1k / -8k / -384 / -up5k / ...)\""]
    DEFAULT["\"default: hx1k-tq144\""]

    ENV --> CASE1["\"case ICEDEV\n(icecube.sh:83-247)\""]
    FLAG --> CASE1
    DEFAULT --> CASE1

    CASE1 --> PKG["\"iCEPACKAGE\n(e.g. TQ144)\""]
    CASE1 --> DEV["\"iCE40DEV\n(e.g. iCE40HX1K)\""]

    DEV --> CASE2["\"case iCE40DEV\n(icecube.sh:249-320)\""]

    CASE2 --> TECH["\"icetech\n(e.g. SBTiCE40)\""]
    CASE2 --> LIB["\"libfile\n(e.g. ice40HX1K.lib)\""]
    CASE2 --> DEVF["\"devfile\n(e.g. ICE40P01.dev)\""]
```

Sources: [icefuzz/icecube.sh:34-67](), [icefuzz/icecube.sh:83-320]()

---

## Environment Setup

Before invoking any iCEcube2 binary, the script exports these environment variables:

| Variable | Value |
|---|---|
| `FOUNDRY` | `$ICECUBEDIR/LSE` |
| `SBT_DIR` | `$ICECUBEDIR/sbt_backend` |
| `SYNPLIFY_PATH` | `$ICECUBEDIR/synpbase` |
| `LM_LICENSE_FILE` | `$ICECUBEDIR/license.dat` |
| `TCL_LIBRARY` | `$ICECUBEDIR/sbt_backend/bin/linux/lib/tcl8.4` |
| `LD_LIBRARY_PATH` | sbt_backend opt, synpwrap, lib/linux/opt, LSE bin dirs |

The `lin_lin64` variable is set to `lin64` if the 64-bit LSE binary directory exists, otherwise `lin`. This controls which LSE binary subdirectory is used.

[icefuzz/icecube.sh:71-81]()

---

## The iCEcube2 Pipeline

All pipeline steps execute inside a temporary working directory `<project_name>.tmp/`. The following directory structure is created before any tool runs:

```
<project_name>.tmp/
├── input.v          (copy of source Verilog)
├── input.sdc        (copy of SDC, or empty)
├── input.pcf        (copy of PCF, or empty)
├── impl_lse.prj     (generated LSE project file)
├── impl/            (LSE output: impl.edf)
├── netlist/         (edifparser output: oadb-top)
├── outputs/
│   ├── placer/      (sbtplacer output)
│   ├── packer/      (packer output)
│   ├── router/      (sbrouter output)
│   ├── netlist/     (netlister + sbtimer output)
│   └── bitmap/      (bitmap output: top_bitmap.bin, top_bitmap_glb.txt)
└── Temp/            (sbt_temp.sdc, created by edifparser)
```

**Pipeline flow diagram:**

```mermaid
flowchart TD
    SRC["\"input.v\ninput.sdc\ninput.pcf\""]

    LSE["\"LSE synthesis\nLSE/bin/lin[64]/synthesis\n-f impl_lse.prj\n→ impl/impl.edf\""]

    EDIF["\"edifparser\nsbt_backend/.../edifparser\n$devfile impl.edf\n→ netlist/oadb-top\""]

    PLACER["\"sbtplacer\nsbt_backend/.../sbtplacer\n--des-lib netlist/oadb-top\n→ outputs/placer/top_pl.sdc\""]

    PACKER["\"packer\nsbt_backend/.../packer\n$devfile netlist/oadb-top\n→ outputs/packer/top_pk.sdc\""]

    ROUTER["\"sbrouter\nsbt_backend/.../sbrouter\n$devfile netlist/oadb-top\n→ outputs/router/\n   top_sbt.sdf\""]

    NETLISTER["\"netlister\nsbt_backend/.../netlister\n→ outputs/netlist/top_sbt.v\n   top_sbt.vhd\n   top_sbt.sdc\""]

    TIMER["\"sbtimer\nsbt_backend/.../sbtimer\n→ outputs/netlist/top_timing.rpt\n   top_sbt.sdf\""]

    BITMAP["\"bitmap\nsbt_backend/.../bitmap\n→ outputs/bitmap/top_bitmap.bin\n   top_bitmap_glb.txt\""]

    ICEUNPACK["\"iceunpack\nicepack/iceunpack\n→ <project>.asc\""]

    SRC --> LSE
    LSE --> EDIF
    EDIF --> PLACER
    PLACER --> PACKER
    PACKER --> ROUTER
    ROUTER --> NETLISTER
    NETLISTER --> TIMER
    TIMER --> BITMAP
    BITMAP --> ICEUNPACK
```

Sources: [icefuzz/icecube.sh:322-504]()

### Stage Details

**1. LSE Synthesis**

The script generates `impl_lse.prj` at runtime and passes it to the LSE synthesizer. The project file uses `icetech`, `iCE40DEV`, and `iCEPACKAGE` to target the correct device. Key options include `-optimization_goal Area`, `-bram_utilization 100.00`, `-use_carry_chain 1`, and `-max_fanout 10000`.

Output: `impl/impl.edf` (EDIF netlist).

Note: The script also generates `impl_syn.prj` for the Synplify Pro synthesizer, but the Synplify branch is disabled (`if false`). LSE is always used.

[icefuzz/icecube.sh:391-436]()

**2. `edifparser`**

Converts the EDIF netlist into iCEcube2's internal `oadb-top` database format. Arguments include the `.dev` device file, the EDIF file, the output netlist directory, the package (`-p`), the PCF (`-y`), and the SDC (`-s`).

[icefuzz/icecube.sh:439]()

**3. `sbtplacer`**

Runs the placer against `netlist/oadb-top`. Reads the device file and library file. Outputs `outputs/placer/top_pl.sdc` and `outputs/placer/top_sbt.pcf`.

[icefuzz/icecube.sh:442]()

**4. `packer`**

Packs the placed design. Translates the post-placement SDC to a post-packing SDC (`top_pk.sdc`).

[icefuzz/icecube.sh:445]()

**5. `sbrouter`**

Routes the design. Generates the post-route SDF file (`outputs/netlist/top_sbt.sdf`) used later by `sbtimer` for timing analysis.

[icefuzz/icecube.sh:448]()

**6. `netlister`**

Produces a post-route Verilog netlist (`top_sbt.v`) and VHDL netlist (`top_sbt.vhd`) along with `top_sbt.sdc`. These are used by the fuzzing pipeline for timing extraction.

[icefuzz/icecube.sh:451]()

**7. `sbtimer`**

Runs twice when `$ICE_SBTIMER_LP` is set (once for LP timing, once for default timing). The timer requires the presence of `foobar_sbt.project`, a synthetic project file generated by the script using `sed` to strip the device family suffix from `iCE40DEV`. The script creates symlinks `sbt` and `foobar_Implmnt` pointing to `.` so that the timer finds `netlist/oadb-top` via `foobar_Implmnt/sbt/netlist/oadb-top`.

[icefuzz/icecube.sh:453-478]()

**8. `bitmap`**

Produces the final binary bitstream `outputs/bitmap/top_bitmap.bin` and the global buffer annotation file `outputs/bitmap/top_bitmap_glb.txt`. Invoked with `--debug --low_power on --init_ram on --init_ram_bank 1111 --frequency low --warm_boot on`.

[icefuzz/icecube.sh:481]()

---

## Output Files

After the pipeline completes, files are copied from the `.tmp/` directory to the project root:

| Destination | Source inside `.tmp/` | Description |
|---|---|---|
| `<project>.bin` | `outputs/bitmap/top_bitmap.bin` | Binary bitstream |
| `<project>.glb` | `outputs/bitmap/top_bitmap_glb.txt` | Global buffer annotation |
| `<project>.psb` | `outputs/placer/top_sbt.pcf` | Post-placement PCF |
| `<project>.vsb` | `outputs/netlist/top_sbt.v` | Post-route Verilog netlist |
| `<project>.sdf` | `outputs/netlist/top_sbt.sdf` | SDF timing delays (HX) |
| `<project>.rpt` | `outputs/netlist/top_timing.rpt` | Timing report |
| `<project>.slp` | `outputs/netlist/top_sbt_lp.sdf` | SDF timing delays (LP, if `$ICE_SBTIMER_LP`) |
| `<project>.rlp` | `outputs/netlist/top_timing_lp.rpt` | LP timing report (if `$ICE_SBTIMER_LP`) |
| `<project>.asc` | *(generated by iceunpack)* | ASCII bitstream |

[icefuzz/icecube.sh:492-504]()

The final step is the `iceunpack` call:

```
$scriptdir/../icepack/iceunpack "$1.bin" "$1.asc"
```

This converts the binary `.bin` bitstream into the `.asc` ASCII format consumed by all downstream IceStorm tools. `$LD_LIBRARY_PATH` is cleared before this call so that `iceunpack` runs against the system libraries, not the iCEcube2 libraries.

[icefuzz/icecube.sh:503-504]()

---

## Integration with the Fuzzing Infrastructure

`icecube.sh` is not called directly by the main `icefuzz/Makefile`. Instead, `fuzzconfig.py`'s `output_makefile` function writes a per-test-suite `Makefile` that invokes `icecube.sh` once per test case:

```makefile
<basename>.bin:
    -bash ../icecube.sh <basename> > <basename>.log 2>&1 && rm -rf <basename>.tmp || tail <basename>.log
    python3 ../glbcheck.py <basename>.asc <basename>.glb
```

[icefuzz/fuzzconfig.py:121-127]()

The leading `-` means Make does not abort on failure; failed syntheses are tolerated because some random test cases are not legally placeable. The `glbcheck.py` call immediately follows each successful `icecube.sh` run, verifying consistency between the `.asc` and `.glb` outputs.

The top-level `icefuzz/Makefile` drives test suites using the `data_template` pattern:

```makefile
data_$(DEVICECLASS)_$(TEST).txt: make_$(TEST).py ../icepack/icepack
    ICEDEVICE=$(DEVICECLASS) python3 make_$(TEST).py
    +ICEDEV=$(DEVICE) $(MAKE) -C work_$(DEVICECLASS)_$(TEST)
    ICEDEVICE=$(DEVICECLASS) python3 extract.py work_$(DEVICECLASS)_$(TEST)/*.glb > $@
```

[icefuzz/Makefile:187-194]()

The `ICEDEV` variable is set from the `DEVICECLASS`-to-`DEVICE` mapping at the top of the Makefile (for example, `DEVICECLASS=1k` → `DEVICE=hx1k-tq144`), which is then passed to `icecube.sh` via the environment.

[icefuzz/Makefile:1-35]()

**Data flow from test case to database:**

```mermaid
flowchart LR
    MAKETEST["\"make_*.py\n(generate .v + .pcf)\""]
    CUBESH["\"icecube.sh\n(proprietary pipeline)\""]
    BIN["\"<name>.bin\n(binary bitstream)\""]
    ASC["\"<name>.asc\n(ASCII bitstream)\""]
    GLB["\"<name>.glb\n(global buffer annotations)\""]
    SDF["\"<name>.sdf / .slp\n(timing delays)\""]
    VSB["\"<name>.vsb\n(post-route netlist)\""]
    ICEUNPACK["\"iceunpack\""]
    GLBCHECK["\"glbcheck.py\""]
    EXTRACT["\"extract.py\n→ data_*.txt\""]
    TIMINGS["\"timings.py\n→ timings_*.txt\""]
    DATABASE["\"database.py\n→ bitdata_*.txt\""]
    EXPORT["\"export.py\n→ iceboxdb.py\""]

    MAKETEST --> CUBESH
    CUBESH --> BIN
    BIN --> ICEUNPACK
    ICEUNPACK --> ASC
    CUBESH --> GLB
    CUBESH --> SDF
    CUBESH --> VSB
    ASC --> GLBCHECK
    GLB --> GLBCHECK
    ASC --> EXTRACT
    GLB --> EXTRACT
    EXTRACT --> DATABASE
    SDF --> TIMINGS
    VSB --> TIMINGS
    DATABASE --> EXPORT
```

Sources: [icefuzz/icecube.sh:492-504](), [icefuzz/Makefile:187-194](), [icefuzz/fuzzconfig.py:121-127]()

---

# Page: Test Case Generation Scripts

# Test Case Generation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icefuzz/Makefile](icefuzz/Makefile)
- [icefuzz/fuzzconfig.py](icefuzz/fuzzconfig.py)
- [icefuzz/icecube.sh](icefuzz/icecube.sh)
- [icefuzz/make_aig.py](icefuzz/make_aig.py)
- [icefuzz/make_dsp.py](icefuzz/make_dsp.py)
- [icefuzz/make_fanout.py](icefuzz/make_fanout.py)
- [icefuzz/make_fflogic.py](icefuzz/make_fflogic.py)
- [icefuzz/make_gbio.py](icefuzz/make_gbio.py)
- [icefuzz/make_gbio2.py](icefuzz/make_gbio2.py)
- [icefuzz/make_io.py](icefuzz/make_io.py)
- [icefuzz/make_logic.py](icefuzz/make_logic.py)
- [icefuzz/make_mesh.py](icefuzz/make_mesh.py)
- [icefuzz/make_pll.py](icefuzz/make_pll.py)
- [icefuzz/make_prim.py](icefuzz/make_prim.py)
- [icefuzz/make_ram40.py](icefuzz/make_ram40.py)
- [icefuzz/rename_dsps.py](icefuzz/rename_dsps.py)

</details>



This page documents the `make_*.py` family of scripts in `icefuzz/` and their shared configuration module `fuzzconfig.py`. These scripts generate randomized Verilog modules and PCF pin constraint files used to fuzz the iCE40 bitstream format by running the proprietary iCEcube2 toolchain on many design variants and observing which configuration bits change.

For the downstream processing of the bitstreams these tests produce, see [Database Processing Pipeline](#4.3). For the iCEcube2 wrapper that the generated Makefiles invoke, see [iCEcube2 Integration](#4.1).

---

## Role in the Fuzzing Pipeline

Each `make_*.py` script is responsible for one "test group." It creates a working directory, writes `num` pairs of `.v` / `.pcf` files into it, and writes a `Makefile` that drives iCEcube2 synthesis on each pair. The Makefile in `icefuzz/` then calls `extract.py` on the outputs to produce a `data_<device>_<test>.txt` file containing observed tile bit patterns.

**Overall data flow for one test group:**

```mermaid
flowchart TD
    ENV["ICEDEVICE env var"] --> MAKEPY["make_X.py"]
    FUZZ["fuzzconfig.py"] --> MAKEPY
    MAKEPY --> WORKDIR["work_DEVICE_X/\n  X_00.v, X_00.pcf\n  X_01.v, X_01.pcf\n  ...\n  Makefile"]
    WORKDIR --> ICECUBE["icecube.sh\n(per test case)"]
    ICECUBE --> BINFILES["X_NN.bin + X_NN.asc\nX_NN.glb + X_NN.sdf"]
    BINFILES --> GLBCHECK["glbcheck.py"]
    BINFILES --> EXTRACT["extract.py"]
    EXTRACT --> DATAFILE["data_DEVICE_X.txt"]
    DATAFILE --> DATABASE["database.py"]
```

Sources: [icefuzz/Makefile:187-194](), [icefuzz/fuzzconfig.py:120-128]()

---

## fuzzconfig.py — Shared Configuration

All `make_*.py` scripts import `fuzzconfig.py` with `from fuzzconfig import *`. This module provides:

| Symbol | Type | Purpose |
|---|---|---|
| `num` | `int` | Number of randomized test cases to generate per group (20) |
| `device_class` | `str` | Value of `ICEDEVICE` env var (e.g. `"1k"`, `"8k"`, `"5k"`) |
| `pins` | `list[str]` | Package pin names valid for general I/O on this device |
| `gpins` | `list[str]` | Pins that connect to global buffers (GBINs) |
| `num_ramb40` | `int` | Number of BRAM blocks available (device-dependent) |
| `num_iobanks` | `int` | Number of I/O banks (device-dependent) |
| `num_dsp` | `int` | Number of DSP (SB_MAC16) blocks (5k/u4k only) |
| `output_makefile` | `function` | Writes the working-directory `Makefile` |

Sources: [icefuzz/fuzzconfig.py:1-128]()

### Device Classes and Pin Counts

The `ICEDEVICE` environment variable selects the device class. `fuzzconfig.py` branches on its value:

| `ICEDEVICE` | `pins` count | `gpins` count | `num_ramb40` | `num_dsp` |
|---|---|---|---|---|
| `1k` | ~84 | 8 | 16 | 0 |
| `8k` | ~120 | 8 | 32 | 0 |
| `384` | ~36 | 8 | 0 | 0 |
| `4k` | ~25 | 6 | 20 | 0 |
| `5k` | ~44 | 4 | 30 | 8 |
| `u4k` | ~44 | 4 | 20 | 4 |

Sources: [icefuzz/fuzzconfig.py:7-119]()

### output_makefile

`output_makefile(working_dir, fuzzname)` writes `working_dir/Makefile`. The generated Makefile:

- Declares an `all` target depending on `<fuzzname>_00.bin` through `<fuzzname>_19.bin`
- Each `.bin` rule invokes `icecube.sh` (suppressing errors with `-`) and then runs `glbcheck.py` on the resulting `.asc` and `.glb` files

```
all: gbio_00.bin gbio_01.bin ... gbio_19.bin
gbio_00.bin:
    -bash ../icecube.sh gbio_00 > gbio_00.log 2>&1 && rm -rf gbio_00.tmp || tail gbio_00.log
    python3 ../glbcheck.py gbio_00.asc gbio_00.glb
```

Sources: [icefuzz/fuzzconfig.py:120-128]()

---

## Top-Level Makefile Integration

The `icefuzz/Makefile` uses a `data_template` macro to wire each test group into the build system:

```mermaid
flowchart LR
    subgraph "icefuzz/Makefile"
        DT["data_template macro\nfor each test in TESTS"]
        DEV["DEVICECLASS variable\n(default: 1k)"]
    end
    DT --> STEP1["ICEDEVICE=DEVICECLASS\npython3 make_X.py"]
    DT --> STEP2["ICEDEV=DEVICE\n$(MAKE) -C work_DEVICECLASS_X"]
    DT --> STEP3["ICEDEVICE=DEVICECLASS\npython3 extract.py work_DEVICECLASS_X/*.glb\n> data_DEVICECLASS_X.txt"]
    DEV --> DT
```

The `TESTS` list in the Makefile is device-class-dependent:

| Condition | Tests included |
|---|---|
| All devices | `binop pin2pin mesh fanout logic cluster iopack io gbio gbio2 prim fflogic` |
| All except `384` | `+ ram40 mem pll aig` |
| `5k` only | `+ dsp upip` |
| `u4k` only | `+ dsp uip` |

Sources: [icefuzz/Makefile:36-63](), [icefuzz/Makefile:187-194]()

---

## Working Directory Layout

Each `make_*.py` script creates and populates a directory named `work_<ICEDEVICE>_<testname>/`. After iCEcube2 runs, this directory contains:

```
work_1k_logic/
    logic_00.v          # generated Verilog
    logic_00.pcf        # generated pin constraints
    logic_00.bin        # binary bitstream from iCEcube2
    logic_00.asc        # unpacked by iceunpack
    logic_00.glb        # global buffer report from bitmap tool
    logic_00.sdf        # timing data
    logic_00.rpt        # timing report
    logic_00.log        # icecube.sh stdout/stderr
    Makefile            # generated by output_makefile()
    ...
    logic_19.*          # test case 19
```

Sources: [icefuzz/fuzzconfig.py:120-128](), [icefuzz/icecube.sh:492-504]()

---

## Script Inventory

### Diagram: Script-to-Primitive Mapping

```mermaid
graph LR
    subgraph "make_*.py scripts"
        MIO["make_io.py"]
        MLOG["make_logic.py"]
        MPLL["make_pll.py"]
        MRAM["make_ram40.py"]
        MGBIO["make_gbio.py"]
        MGBIO2["make_gbio2.py"]
        MMESH["make_mesh.py"]
        MFFL["make_fflogic.py"]
        MFAN["make_fanout.py"]
        MDSP["make_dsp.py"]
        MAIG["make_aig.py"]
        MPRIM["make_prim.py"]
    end
    subgraph "iCE40 Primitives / Structures"
        SBIO["SB_IO"]
        SBGBIO["SB_GB_IO"]
        PLLCORE["SB_PLL40_CORE\nSB_PLL40_PAD\nSB_PLL40_2F_CORE\nSB_PLL40_2_PAD\nSB_PLL40_2F_PAD"]
        RAM40["SB_RAM40_4K\nSB_RAM40_4KNRNW etc"]
        WIRE["Wire routing"]
        FF["Flip-flop w/ reset/enable"]
        DSP["SB_MAC16"]
        AIG["And-Inverter Graph"]
        COMB["Combinational ops"]
    end
    MIO --> SBIO
    MGBIO --> SBGBIO
    MGBIO2 --> SBGBIO
    MPLL --> PLLCORE
    MRAM --> RAM40
    MMESH --> WIRE
    MFAN --> WIRE
    MFFL --> FF
    MDSP --> DSP
    MAIG --> AIG
    MLOG --> COMB
    MPRIM --> FF
    MPRIM --> COMB
```

Sources: [icefuzz/make_io.py](), [icefuzz/make_logic.py](), [icefuzz/make_pll.py](), [icefuzz/make_ram40.py](), [icefuzz/make_gbio.py](), [icefuzz/make_gbio2.py](), [icefuzz/make_mesh.py](), [icefuzz/make_fflogic.py](), [icefuzz/make_fanout.py](), [icefuzz/make_dsp.py](), [icefuzz/make_aig.py](), [icefuzz/make_prim.py]()

---

### make_logic.py

Generates combinational logic expressions of the form `(a OP b) OP (c OP d)` where `OP` is randomly chosen from `+`, `-`, `^`, `&`, `|`, `&~`, `|~`. Uses `bus_width = len(pins) // 5` to fit within the available package pins. Pin assignments are a random permutation of the `pins` list.

Sources: [icefuzz/make_logic.py:1-33]()

---

### make_io.py

Instantiates an array of `SB_IO` primitives with randomly chosen `PIN_TYPE`, `PULLUP`, and `NEG_TRIGGER` parameter values. Array width is `num_iobanks`. Pin assignments cover all 10 SB_IO ports (`pin`, `latch_in`, `clk_en`, `clk_in`, `clk_out`, `oen`, `dout_0`, `dout_1`, `din_0`, `din_1`).

Sources: [icefuzz/make_io.py:1-63]()

---

### make_pll.py

Randomly selects one of five PLL primitive types:

- `SB_PLL40_CORE`
- `SB_PLL40_2F_CORE`
- `SB_PLL40_PAD`
- `SB_PLL40_2_PAD`
- `SB_PLL40_2F_PAD`

Randomizes all `defparam` settings: `DIVR`, `DIVF`, `DIVQ`, `FILTER_RANGE`, `FEEDBACK_PATH`, `DELAY_ADJUSTMENT_MODE_FEEDBACK`, `FDA_FEEDBACK`, `FDA_RELATIVE`, `SHIFTREG_DIV_MODE`, and `PLLOUT_SELECT`. The `gpins` list is excluded from the general `pins` pool before assignment. `DIVQ` is constrained to avoid `000` and `111`.

Sources: [icefuzz/make_pll.py:1-130]()

---

### make_ram40.py

Instantiates `num_ramb40` instances of `SB_RAM40_4K` (or its negated-clock variants `SB_RAM40_4KNR`, `SB_RAM40_4KNW`, `SB_RAM40_4KNRNW`). For each instance, randomly selects `READ_MODE` (0–3) and `WRITE_MODE` (0–3, constrained so that mode 3 read only pairs with mode 1–3 write). Up to 8 global buffer signals can drive selected address, data, write-enable, or clock inputs. Output data is XOR-chained between instances to prevent the tool from optimizing away unused logic.

Sources: [icefuzz/make_ram40.py:1-116]()

---

### make_gbio.py and make_gbio2.py

Both fuzz `SB_GB_IO`. `make_gbio.py` uses a single arrayed instantiation, while `make_gbio2.py` instantiates each `SB_GB_IO` individually so that per-instance `PIN_TYPE`, `PULLUP`, and `NEG_TRIGGER` values can be varied independently across the array.

The width `w` is computed as `min(min((len(pins) - 8) // 4, len(gpins)), 8)` to stay within pin budget. A small `always` block uses randomly ordered `globals[]` indices to exercise the async reset/clock selection paths.

Sources: [icefuzz/make_gbio.py:1-99](), [icefuzz/make_gbio2.py:1-92]()

---

### make_mesh.py

Generates a simple pass-through `assign y = a` module with `io_count = len(pins) // 2` bits. The PCF file assigns all pins to a random permutation of the available `pins` list. The purpose is to exercise routing resources rather than logic configuration bits.

Sources: [icefuzz/make_mesh.py:1-33]()

---

### make_fanout.py

Generates `assign y = {N{a}}` (fanout replication) with `output_count = len(pins) - 2` outputs driven from a 2-bit input. The goal is to force the router to use span-4 and span-12 routing resources to distribute the high-fanout signal.

Sources: [icefuzz/make_fanout.py:1-29]()

---

### make_fflogic.py

Generates flip-flops in three modes (`a`: simple clocked, `b`: synchronous reset, `c`: asynchronous reset) with random clock edges (`posedge`/`negedge`), optional enable signal, optional negated reset polarity, and a random arithmetic/bitwise operator. Two register chains `p` and `q` are generated, with a final combinational output.

The helper `print_seq_op(dst, src1, src2, op, f)` [icefuzz/make_fflogic.py:19-42]() builds each always-block variant.

Sources: [icefuzz/make_fflogic.py:1-56]()

---

### make_prim.py

Generates a simple module with two input registers (`aa`, `bb`), a combinational output `x`, and a vector output `y`. Randomly selects clock edge, operators, and whether to include pin constraints for each port. Includes a guard that forces clock pin assignment to a constrained pin if all `gpins` are already used, to prevent iCEcube2 placement failures.

Sources: [icefuzz/make_prim.py:1-72]()

---

### make_aig.py

Generates an And-Inverter Graph (AIG) by starting with input bits and iteratively adding random `wire N = !A && !B` nodes. The number of internal nodes is 100 for small devices (`num_ramb40 < 20`) or 1000 for larger ones. The signal list is then reduced back to `w = len(pins) // 2` outputs via additional AND nodes.

Sources: [icefuzz/make_aig.py:1-62]()

---

### make_dsp.py

Restricted to `device_class in ["5k", "u4k"]`. Instantiates `num_dsp` instances of `SB_MAC16`. Rather than fully randomizing the 25 configuration parameters (which would produce illegal combinations rejected by iCEcube2), it selects from a curated `allowed_configs` list of 29 named configurations such as `SB_MAC16_MUL_U_8X8_ALL_PIPELINE` and `SB_MAC16_MAC_U_16X16_BYPASS`.

Each selected configuration is written to a `dsp_NN.dsp` sidecar file for use by `rename_dsps.py` during timing edge extraction.

The `coverage` assertion [icefuzz/make_dsp.py:53-59]() verifies that the `allowed_configs` list exercises at least 24 of the 25 DSP configuration bits.

Sources: [icefuzz/make_dsp.py:1-239](), [icefuzz/rename_dsps.py:1-19]()

---

## Common Patterns Across All Scripts

**Diagram: Common make_*.py structure**

```mermaid
flowchart TD
    A["import fuzzconfig\n(pins, gpins, num, device_class)"] --> B["set working_dir =\nwork_DEVICE_testname"]
    B --> C["os.system: rm -rf working_dir\nos.mkdir working_dir"]
    C --> D["for idx in range(num):"]
    D --> E["open working_dir/X_NN.v\nwrite randomized Verilog"]
    D --> F["open working_dir/X_NN.pcf\nwrite np.random.permutation(pins)"]
    E --> G["output_makefile(working_dir, testname)"]
    F --> G
```

Sources: [icefuzz/fuzzconfig.py:120-128](), [icefuzz/make_logic.py](), [icefuzz/make_io.py](), [icefuzz/make_mesh.py]()

Key patterns shared across all scripts:

- **Randomization via NumPy**: All scripts use `numpy.random` for permutations (`np.random.permutation(pins)`) and selections (`np.random.choice(...)`). No seed is fixed, so each run of the script produces a different set of test cases.
- **Pin budget management**: Scripts compute a bus width from `len(pins)` to ensure the total number of assigned pins fits within the device package.
- **Global pin separation**: Scripts that use `SB_GB_IO` or need to avoid global-buffer-capable pins on regular I/O remove `gpins` from `pins` before computing widths or making assignments.
- **Working directory naming**: Always `work_<ICEDEVICE>_<testname>/`, where `ICEDEVICE` comes from the environment variable read by `fuzzconfig.py` [icefuzz/fuzzconfig.py:5]().
- **`output_makefile` call**: Every script ends with a call to `output_makefile(working_dir, fuzzname)` to create the per-directory build driver.

---

# Page: Database Processing Pipeline

# Database Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/iceboxdb.py](icebox/iceboxdb.py)
- [icefuzz/Makefile](icefuzz/Makefile)
- [icefuzz/cached_dsp0_5k.txt](icefuzz/cached_dsp0_5k.txt)
- [icefuzz/cached_dsp1_5k.txt](icefuzz/cached_dsp1_5k.txt)
- [icefuzz/cached_dsp2_5k.txt](icefuzz/cached_dsp2_5k.txt)
- [icefuzz/cached_dsp3_5k.txt](icefuzz/cached_dsp3_5k.txt)
- [icefuzz/cached_ipcon_5k.txt](icefuzz/cached_ipcon_5k.txt)
- [icefuzz/database.py](icefuzz/database.py)
- [icefuzz/export.py](icefuzz/export.py)
- [icefuzz/extract.py](icefuzz/extract.py)
- [icefuzz/fuzzconfig.py](icefuzz/fuzzconfig.py)
- [icefuzz/glbcheck.py](icefuzz/glbcheck.py)
- [icefuzz/icecube.sh](icefuzz/icecube.sh)
- [icefuzz/make_aig.py](icefuzz/make_aig.py)
- [icefuzz/make_pll.py](icefuzz/make_pll.py)
- [icefuzz/make_uip.py](icefuzz/make_uip.py)
- [icefuzz/tests/rgb_drv_cbit/.gitignore](icefuzz/tests/rgb_drv_cbit/.gitignore)
- [icefuzz/tests/rgb_drv_cbit/fuzz_rgb_drv_cbit.py](icefuzz/tests/rgb_drv_cbit/fuzz_rgb_drv_cbit.py)
- [icefuzz/tests/rgb_drv_cbit/rgb_drv_data_u4k.txt](icefuzz/tests/rgb_drv_cbit/rgb_drv_data_u4k.txt)
- [icefuzz/tests/sb_rgb_drv.pcf](icefuzz/tests/sb_rgb_drv.pcf)
- [icefuzz/tests/sb_rgb_drv.v](icefuzz/tests/sb_rgb_drv.v)
- [icefuzz/timings_u4k.txt](icefuzz/timings_u4k.txt)

</details>



This page documents the pipeline that transforms raw iCEcube2 fuzzing output into the `iceboxdb.py` data store consumed by all IceStorm tools. The pipeline lives entirely in the `icefuzz/` directory. For documentation on the test-case generation scripts that produce the inputs to this pipeline, see [4.2](#4.2). For documentation on how `iceboxdb.py` is used at runtime by `icebox.py`, see [2.2](#2.2).

---

## Overview

The pipeline answers the question: given hundreds of compiled bitstreams with known configurations, which CRAM bits correspond to which routing mux, IOB pin, PLL parameter, or control signal?

The answer is built up in four stages:

1. **Per-test extraction** (`extract.py`) — parse raw iCEcube2 `.glb` debug files and categorize bits by tile type.
2. **Consistency verification** (`glbcheck.py`) — confirm each `.asc` bitstream matches its companion `.glb` file before trusting it.
3. **Classification and normalization** (`database.py`) — read aggregated bit data, classify each bit, resolve routing-vs-buffer duality, and group related bits.
4. **Export** (`export.py`) — embed the processed `database_*.txt` files as Python string literals into `icebox/iceboxdb.py`.

Intermediate results are persisted in `cached_*.txt` files so that re-running the pipeline on a subset of tests does not discard previously discovered bits.

---

## Pipeline Data Flow

**Diagram: Full Pipeline from `.glb` Files to `iceboxdb.py`**

```mermaid
flowchart TD
    subgraph "Per-test (one per TESTS entry)"
        MK["make_*.py\n(generates Verilog + PCF)"]
        ICECUBE["icecube.sh\n(runs iCEcube2)"]
        GLB[".glb file\n(iCEcube2 debug bitmap)"]
        ASC[".asc file\n(ASCII bitstream)"]
        GLBCHK["glbcheck.py\n(verify asc == glb)"]
        EXTRACT["extract.py\n(tile categorization)"]
        DATATXT["data_DEVICE_TEST.txt"]
    end

    subgraph "Aggregation (Makefile grep + sort)"
        CACHED["cached_*.txt\n(persistent prior results)"]
        DATACACHED["data_cached.txt"]
        BITDATA["bitdata_io.txt\nbitdata_logic.txt\nbitdata_ramb.txt\n..."]
    end

    subgraph "Classification"
        DBPY["database.py\n(read_database)"]
        DBTXT["database_io.txt\ndatabase_logic.txt\ndatabase_ramb.txt\n..."]
    end

    subgraph "Export"
        EXPORTPY["export.py"]
        ICEBOXDB["icebox/iceboxdb.py\n(database_*_txt strings)"]
    end

    MK --> ICECUBE
    ICECUBE --> GLB
    ICECUBE --> ASC
    ASC --> GLBCHK
    GLB --> GLBCHK
    GLB --> EXTRACT
    EXTRACT --> DATATXT

    CACHED --> DATACACHED
    DATATXT --> BITDATA
    DATACACHED --> BITDATA

    BITDATA --> DBPY
    DBPY --> DBTXT

    DBTXT --> EXPORTPY
    EXPORTPY --> ICEBOXDB

    DBTXT -.->|"diff + cp if changed"| CACHED
```

Sources: [icefuzz/Makefile:63-194](), [icefuzz/extract.py:1-98](), [icefuzz/glbcheck.py:1-73](), [icefuzz/database.py:1-167](), [icefuzz/export.py:1-19]()

---

## Stage 1: Per-test Extraction (`extract.py`)

After `icecube.sh` finishes, each test case directory contains one `.glb` file per compiled variant. The `.glb` file is an iCEcube2 internal debug representation of the bitmap, listing each set CRAM bit by tile and position.

`extract.py` is called as:

```
ICEDEVICE=<device> python3 extract.py work_<device>_<test>/*.glb > data_<device>_<test>.txt
```

### Tile-type Categorization

The script scans each `.glb` file for section header lines and routes subsequent bit records to the appropriate tile-type bucket.

| Header line pattern | Tile-type key | Notes |
|---|---|---|
| `IO_Tile_X_Y` | `"io"` | All devices |
| `LogicTile_X_Y` | `"logic"` | All devices |
| `RAM_Tile_X_Y` (odd Y) | `"ramb"` or `"ramb_8k"` / `"ramb_5k"` | Device-dependent suffix |
| `RAM_Tile_X_Y` (even Y) | `"ramt"` or `"ramt_8k"` / `"ramt_5k"` | Device-dependent suffix |
| `DSP_Tile_X_Y` | `"dsp0_5k"` … `"dsp3_5k"` | up5k/u4k only; Y position selects index |
| `IpCon_Tile_X_Y` | `"ipcon_5k"` | up5k/u4k only |
| `GlobalNetwork` | (ignored) | Skipped |

For DSP tiles, the Y coordinate selects the DSP sub-index. For example on the up5k, Y positions 5, 10, 15, 23 map to `dsp0_5k`; positions 6, 11, 16, 24 map to `dsp1_5k`, and so on. [icefuzz/extract.py:46-74]()

### `logic_op_prefix` Normalization

IO tile bit records from iCEcube2 carry a tile-coordinate-specific prefix like `T_0_3.logic_op_`. The function `logic_op_prefix` [icefuzz/extract.py:81-88]() replaces this with a direction-relative prefix based on whether the tile is on the left, right, top, or bottom edge of the device grid:

```
T_0_Y.logic_op_   →  IO_L.logic_op_
T_X_0.logic_op_   →  IO_B.logic_op_
T_maxX_Y.logic_op_ →  IO_R.logic_op_
T_X_maxY.logic_op_ →  IO_T.logic_op_
```

The max coordinates are tracked as `max_x` and `max_y` while scanning the file. This normalization makes IO tile entries device-position-independent.

### Output Format

Each output line has the form:

```
<tile_type> (<col> <row>) <description>
```

For example:

```
logic (3 5) routing sp4_h_l_7 <X> sp4_v_b_3
io (0 4) IO control bit: IE_0
```

Sources: [icefuzz/extract.py:1-98]()

---

## Stage 2: GLB/ASC Consistency Check (`glbcheck.py`)

`glbcheck.py` is invoked from each test's sub-Makefile immediately after `icecube.sh` completes [icefuzz/fuzzconfig.py:126-127]():

```
python3 ../glbcheck.py <name>.asc <name>.glb
```

It independently parses both files and builds two sets of bit coordinates:
- `asc_bits`: from `.asc` tile sections, one entry per set bit: `"XX.YY.row.col"`
- `glb_bits`: from `.glb` tile sections, using `(col row)` pairs per tile header

If the sets are equal, the script exits 0. If not, it prints the symmetric difference and exits 1, causing the sub-Makefile to fail. This prevents corrupted or inconsistent fuzzing data from entering the pipeline.

A missing `.asc` file (e.g. due to an iCEcube2 router failure) is treated as a soft failure — the script exits 0 with a warning, allowing the fuzz run to continue past that test variant.

Sources: [icefuzz/glbcheck.py:1-73]()

---

## Stage 3: Aggregation (Makefile)

The `Makefile` aggregates all per-test data files into per-tile-type `bitdata_*.txt` files.

**Persistent cache integration:** The `cached_*.txt` files (e.g. `cached_io.txt`, `cached_logic.txt`, `cached_ramb.txt`) contain bit records from all previous successful pipeline runs. They are combined into `data_cached.txt` with a tile-type prefix prepended [icefuzz/Makefile:141-153]():

```
gawk '{ print "io", $0; }' cached_io.txt > data_cached.new
gawk '{ print "logic", $0; }' cached_logic.txt >> data_cached.new
...
```

Then each `bitdata_<type>.txt` is built by grepping all data files for the matching type prefix, collapsing whitespace, and deduplicating [icefuzz/Makefile:155-165]():

```
grep ^io data_cached.txt data_1k_binop.txt data_1k_mesh.txt ... | \
    tr -s ' ' | tr -d '\r' | cut -f2- -d' ' | sort -u > bitdata_io.txt
```

**Cache update:** After `database.py` and `export.py` complete, the Makefile compares each new `bitdata_*.txt` against the corresponding `cached_*.txt`. If they differ, the cached file is updated [icefuzz/Makefile:81-89](). This ensures incremental progress is not lost between runs.

---

## Stage 4: Classification and Normalization (`database.py`)

`database.py` contains one public function, `read_database(filename, tile_type)`, and a main body that calls it for each tile type.

### Input Format

Each line of a `bitdata_*.txt` file has the form:

```
(col row) <description string>
```

The description strings are the raw iCEcube2 output vocabulary.

### Description Token Classification

`read_database` applies a table of regex substitutions to map iCEcube2 verbose descriptions to normalized token names [icefuzz/database.py:22-33]():

| Raw iCEcube2 prefix | Normalized token |
|---|---|
| `routing` | `routing` (kept) |
| `Enable bit of Mux` | `MuxEn` |
| `IO control bit:` | `IoCtrl` |
| `Column buffer control bit:` | `ColBufCtrl` |
| `Negative Clock bit` | `NegClk` |
| `Cascade (buffer Enable )?bit:` | `Cascade` |
| `Ram config bit:` | `RamConfig` |
| `PLL config bit:` | `PLL` |
| `Icegate Enable bit:` | `Icegate` |
| `MAC16 functional bit:` | `IpConfig` |
| `Hard IP config bit:` | `IpConfig` |

After the leading token is normalized, each category undergoes additional processing:

**`routing`**: The `wire_gbuf/in` sink name is rewritten to `fabout`. Entries are stored as `("routing", src, dst)` tuples. [icefuzz/database.py:35-37]()

**`IoCtrl`**: Strips the long device-internal prefix from the signal name (keeping only the suffix like `IE_0`, `REN_1`, `LVDS`). On LP384 devices, iCEcube2 reports reversed IE/REN bit assignments; those four specific bit/name combinations are filtered out and the ieren_db in icebox corrects for the difference. The `cf_bit_` and `extra_padeb_test_` pseudo-bits introduced by ice5k fuzzing are also discarded. [icefuzz/database.py:38-49]()

**`IOB_0` / `IOB_1`**: Entries with sub-field `IO` are dropped; all other sub-fields (e.g. `PINTYPE_0`) are retained. [icefuzz/database.py:50-52]()

**`PLL`**: Normalizes `CLOCK_T_N_M_IOLEFT_`/`IORIGHT_`/`IOUP_`/`IODOWN_` prefixes to `pll_`, then `pll_cf_bit_` to `PLLCONFIG_`. [icefuzz/database.py:53-56]()

**`ColBufCtrl`**: Normalizes `BIO{LEFT,RIGHT}_` and `IO_half_column_clock_enable_` to `glb_netwk_`. Also maps `LH_`, `MEM{B,T}_`, `MULT_`, and `IPCON_colbuf_cntl_` prefixes to `glb_netwk_`. Applies device-specific `8k_glb_netwk_` or `1k_glb_netwk_` prefixes based on the CRAM row coordinate. [icefuzz/database.py:57-65]()

**`Cascade`**: Two sub-cases:
- Pattern `LH_LC0N_inmux02_5` → rewritten to a `buffer` entry connecting `wire_logic_cluster/lc_N/lout` to `input_2_N+1`.
- Pattern `MEMT_LC*_inmux*_bram_cbit_N` → rewritten to `("RamCascade", "CBIT_N")`.
[icefuzz/database.py:66-75]()

**`RamConfig`**: `MEMB_Power_Up_Control` → `PowerUp`. `MEMT_bram_cbit_N` → `CBIT_N`. [icefuzz/database.py:76-79]()

**`MuxEn`**: These bits enable a specific routing mux. For `logic_op_` prefixed sources, four `buffer` entries are generated (one per IO edge: `IO_L.`, `IO_R.`, `IO_T.`, `IO_B.`). The `route_to_buffer` set tracks which `(src, dst)` pairs have a corresponding MuxEn bit, so that `routing` entries for those pairs can be promoted to `buffer` entries later. [icefuzz/database.py:80-88]()

**`NegClk` / `Icegate` / `LC_N`**: Stored as single-element tuples. [icefuzz/database.py:89-90]()

**`IpConfig`**: Normalizes `MULT*_bram_cbit_` and `IPCON_bram_cbit_` prefixes to `CBIT_`. [icefuzz/database.py:93-96]()

### Routing-to-Buffer Promotion

After building `raw_db`, a second pass promotes `routing` entries to `buffer` entries when `route_to_buffer` contains the matching `(src, dst)` pair [icefuzz/database.py:101-106](). This reflects the iCE40 architecture: a routing bit by itself records connectivity, but when a MuxEn bit also exists for that path, the combined effect is a configurable buffer, which is the representation used in `iceboxdb.py`.

### Bit Grouping and Polarity Resolution

Mux selectors are encoded as multi-bit binary patterns — some bits are active-high, others active-low. The grouping logic reconstructs these bit groups:

1. Build `func_to_bits`: for each `(token, ...)` function tuple, collect all CRAM bit coordinates that were observed activating it.
2. Build `bit_groups`: find the transitive closure of bits that always appear together.
3. For each function, mark bits in its group that are not in `func_to_bits[func]` with a `"!"` prefix (meaning the bit must be 0 for this function to be selected).

[icefuzz/database.py:108-131]()

### Output Format

Each entry in `database_*.txt` is a tab-separated row:

```
B3[5],!B4[5],B4[6]    buffer    span4_horz_7    lc_trk_g0_1
B9[13],B15[13]        NegClk
B3[17]                IOB_0     PINTYPE_0
```

The first field is a comma-separated list of bit coordinates, with `!` prefix for inverted (active-low) bits. `database.py` writes one file per tile type. [icefuzz/database.py:135-166]()

---

## Stage 5: Export to `iceboxdb.py` (`export.py`)

`export.py` reads each `database_*.txt` file and concatenates them all into `../icebox/iceboxdb.py` as Python triple-quoted string literals [icefuzz/export.py:1-19]():

```python
database_io_txt = """
B1[9]	ColBufCtrl	glb_netwk_0
...
"""
database_logic_txt = """
...
"""
```

The files written are, in order: `database_io`, `database_logic`, `database_ramb`, `database_ramt`, `database_ipcon_5k`, `database_ramb_8k`, `database_ramt_8k`, `database_dsp0_5k` through `database_dsp3_5k`.

The resulting `iceboxdb.py` is a self-contained Python module. `icebox.py` imports it and accesses these string variables to populate its internal tile databases via `tile_db()` lookups.

Sources: [icefuzz/export.py:1-19](), [icebox/iceboxdb.py:1-30]()

---

## Cached File Persistence

**Diagram: `cached_*.txt` Role in Incremental Runs**

```mermaid
flowchart LR
    subgraph "Previous runs"
        C1["cached_io.txt"]
        C2["cached_logic.txt"]
        C3["cached_ramb.txt"]
        C4["cached_ramt.txt"]
        C5["cached_dsp*_5k.txt"]
        C6["cached_ipcon_5k.txt"]
    end

    subgraph "Current run"
        FRESH["data_DEVICE_TEST.txt\n(newly extracted)"]
        DCACHED["data_cached.txt\n(tagged with tile prefix)"]
        BITDATA["bitdata_io.txt\n(grep + sort -u)"]
        DBNEW["database_io.txt\n(after database.py)"]
    end

    C1 --> DCACHED
    C2 --> DCACHED
    C3 --> DCACHED
    DCACHED --> BITDATA
    FRESH --> BITDATA
    BITDATA --> DBNEW
    DBNEW -.->|"diff; cp if changed"| C1
```

Sources: [icefuzz/Makefile:63-90](), [icefuzz/Makefile:141-153]()

The cached files serve two purposes:

1. They include previously discovered bits even when a fresh test run is done on only a subset of test types.
2. They act as a regression baseline: the `diff` step in the `database` target alerts to any unexpected change in the extracted data.

---

## `database.py` Classification Logic

**Diagram: Token Dispatch in `read_database`**

```mermaid
flowchart TD
    LINE["raw line:\n(col row) description"]
    SUBST["regex substitutions\nEnable bit of Mux -> MuxEn\nIO control bit: -> IoCtrl\nColumn buffer control bit: -> ColBufCtrl\n..."]
    TOK{"first token"}

    LINE --> SUBST --> TOK

    TOK -->|"routing"| R["store (routing, src, dst)\nrewrite wire_gbuf/in -> fabout"]
    TOK -->|"IoCtrl"| IO["strip prefix\nskip LP384 reversed bits\nskip cf_bit_ / extra_padeb_test_"]
    TOK -->|"IOB_0 / IOB_1"| IOB["keep PINTYPE_N etc.\nskip IO sub-field"]
    TOK -->|"PLL"| PLL["normalize CLOCK_T_..._IO*_ -> pll_\npll_cf_bit_ -> PLLCONFIG_"]
    TOK -->|"ColBufCtrl"| CBC["normalize BIOLEFT/RIGHT\nIO_half_col... -> glb_netwk_\napply 8k_ or 1k_ prefix by row"]
    TOK -->|"Cascade"| CAS["LH_LC0N_inmux02_5 -> buffer\nMEMT..bram_cbit_N -> RamCascade"]
    TOK -->|"RamConfig"| RAM["Power_Up_Control -> PowerUp\nbram_cbit_N -> CBIT_N"]
    TOK -->|"MuxEn"| MUX["record route_to_buffer\nadd_mux_bits for IO_L/R/T/B\nor direct buffer entry"]
    TOK -->|"NegClk / Icegate / LC_N"| SIMPLE["store single-element tuple"]
    TOK -->|"IpConfig"| IP["MULT/IPCON bram_cbit_ -> CBIT_"]

    R --> PROMO["routing-to-buffer promotion pass\nif (src,dst) in route_to_buffer"]
    PROMO --> GROUP["bit grouping + polarity\nfunc_to_bits -> bit_groups\nadd ! prefix for inverted bits"]
    IO --> GROUP
    IOB --> GROUP
    PLL --> GROUP
    CBC --> GROUP
    CAS --> GROUP
    RAM --> GROUP
    MUX --> GROUP
    SIMPLE --> GROUP
    IP --> GROUP

    GROUP --> OUT["database_*.txt\nBcol[row],...  token  args"]
```

Sources: [icefuzz/database.py:11-133]()

---

## File Summary

| File | Role |
|---|---|
| `icefuzz/extract.py` | Parses `.glb` files, categorizes bits by tile type, normalizes `logic_op_` prefixes |
| `icefuzz/glbcheck.py` | Verifies that each `.asc` bitstream matches its `.glb` companion |
| `icefuzz/database.py` | Classifies and normalizes bit records; resolves routing/buffer duality; groups bit polarity |
| `icefuzz/export.py` | Writes all `database_*.txt` files as string literals into `icebox/iceboxdb.py` |
| `icefuzz/Makefile` | Orchestrates the full pipeline; manages `cached_*.txt` persistence |
| `icefuzz/cached_*.txt` | Persistent prior-run bit records, one file per tile type |
| `icefuzz/bitdata_*.txt` | Aggregated, deduplicated raw bit records (intermediate; per tile type) |
| `icefuzz/database_*.txt` | Classified, normalized entries ready for export (intermediate; per tile type) |
| `icebox/iceboxdb.py` | Final output; Python string literals consumed by `icebox.py` |

---

# Page: Timing Data Extraction

# Timing Data Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/.gitignore](icebox/.gitignore)
- [icefuzz/.gitignore](icefuzz/.gitignore)
- [icefuzz/cached_io.txt](icefuzz/cached_io.txt)
- [icefuzz/cached_ramt.txt](icefuzz/cached_ramt.txt)
- [icefuzz/cached_ramt_8k.txt](icefuzz/cached_ramt_8k.txt)
- [icefuzz/pinloc/.gitignore](icefuzz/pinloc/.gitignore)
- [icefuzz/timings.py](icefuzz/timings.py)
- [icefuzz/timings_loop.sh](icefuzz/timings_loop.sh)
- [icefuzz/timings_up5k.txt](icefuzz/timings_up5k.txt)
- [icefuzz/tmedges.txt](icefuzz/tmedges.txt)
- [icefuzz/tmedges.ys](icefuzz/tmedges.ys)
- [icetime/.gitignore](icetime/.gitignore)
- [icetime/Makefile](icetime/Makefile)
- [icetime/cells.v](icetime/cells.v)
- [icetime/icetime.cc](icetime/icetime.cc)
- [icetime/iceutil.cc](icetime/iceutil.cc)
- [icetime/mktest.py](icetime/mktest.py)
- [icetime/show.sh](icetime/show.sh)
- [icetime/timings.py](icetime/timings.py)

</details>



This page covers the pipeline that extracts iCE40 cell timing data from iCEcube2 SDF output, normalizes it into `timings_*.txt` database files, and then compiles those files into C++ delay lookup functions embedded in `icetime`. For documentation of how `icetime` uses those delay values to perform static timing analysis on a placed-and-routed design, see [icetime Timing Analyzer](#2.3). For how the broader fuzzing environment works, see [Fuzzing and Database Generation](#4).

---

## Pipeline Overview

The timing data pipeline spans two directories: `icefuzz/` (data extraction) and `icetime/` (code generation and consumption).

**Timing Data Extraction Pipeline**

```mermaid
flowchart TD
    A["iCEcube2 sbtimer\n(.sdf files per design run)"]
    B["icefuzz/timings.py\n(SDF parser + aggregator)"]
    C["icefuzz/timings_lp1k.txt\nicefuzz/timings_hx1k.txt\nicefuzz/timings_hx8k.txt\n... (one per device family)"]
    D["icetime/timings.py\n(TXT-to-C++ generator)"]
    E["icetime/timings-lp1k.cc\nicetime/timings-hx1k.cc\n... (auto-generated)"]
    F["icetime binary\n(get_delay_lp1k, get_delay_hx1k, ...)"]
    G["icefuzz/tmedges.txt\n(cell connectivity edges)"]
    H["icefuzz/tmedges.ys\n(Yosys edgetypes script)"]
    H --> G
    G --> B
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [icetime/Makefile:34-36](), [icefuzz/timings.py:1-60](), [icetime/timings.py:1-61]()

---

## SDF File Input

iCEcube2's `sbtimer` stage produces Standard Delay Format (`.sdf`) files as a byproduct of timing-annotated simulations run on each fuzz test case. These files contain `IOPATH` (propagation delay) and `TIMINGCHECK` (`SETUP`, `HOLD`, `RECOVERY`, `REMOVAL`) records for every cell instance in the design.

The `.sdf` format is a Lisp-style S-expression. Example fragment:
```
(CELL
  (CELLTYPE "LogicCell40")
  (INSTANCE LC_1_2_3)
  (DELAY (ABSOLUTE
    (IOPATH in0 lcout (462:462:462) (476:476:476))
  ))
  (TIMINGCHECK
    (SETUP (posedge in0) (posedge clk) (393:393:393))
  )
)
```

Timing values are expressed in picoseconds as `min:typ:max` triples.

---

## icefuzz/timings.py

This script aggregates timing data from many SDF files into a unified per-device database and emits it in normalized text form.

### SDF Parser

`parse_sdf(text, cursor)` [icefuzz/timings.py:68-98]() is a recursive descent parser for S-expressions. It returns Python lists of strings and nested lists, matching the hierarchical structure of the SDF.

`sdf_to_string(expr)` and `dump_sdf(expr, indent)` provide serialization and debug display helpers.

### Instance Normalization

`generalize_instances(expr)` [icefuzz/timings.py:131-136]() replaces all `(INSTANCE <specific_name>)` values with `(INSTANCE *)`. This discards placement-specific instance names so that timing records from different runs of the same cell type can be merged.

`uniquify_cells(expr)` [icefuzz/timings.py:148-158]() deduplicates the resulting cell entries so that repeated identical records from multiple runs are stored only once.

### Cell Type Normalization

`rewrite_celltype(celltype)` [icefuzz/timings.py:161-189]() maps iCEcube2-internal cell type name variants to canonical names used by `icetime`. Key rewrites:

| iCEcube2 name | Canonical name |
|---|---|
| `Span4Mux` | `Span4Mux_v4` |
| `Span4Mux_v` | `Span4Mux_v4` |
| `Span4Mux_h` | `Span4Mux_h4` |
| `Span4Mux_s3_h` | `Span4Mux_h3` |
| `Span12Mux` | `Span12Mux_v12` |
| `Span12Mux_s5_h` | `Span12Mux_h5` |
| `PRE_IO_PIN_TYPE_*` | `PRE_IO_PIN_TYPE` |

The `Span4Mux_sN_h/v` pattern extracts the tap number `N` and re-encodes it as `Span4Mux_h/vN`.

### Ignored Cell Types

`ignore_cells` [icefuzz/timings.py:5-14]() is a Python `set` of cell type names that are excluded from the output database. These are either internal iCEcube2 primitives with no icetime equivalent, or PLL configuration variants that are superseded by consolidated representations:

```
ADTTRIBUF, DL, GIOBUG, LUT_MUX, MUX4,
PLL40_*_FEEDBACK_PATH_DELAY, PLL40_*_FEEDBACK_PATH_EXTERNAL,
PLL40_*_FEEDBACK_PATH_PHASE_AND_DELAY, PLL40_*_FEEDBACK_PATH_SIMPLE,
PRE_IO_PIN_TYPE, sync_clk_enable, TRIBUF
```

### Database Population

`add_entry(celltype, entry)` [icefuzz/timings.py:192-202]() converts a parsed SDF timing statement to a flat string tuple and inserts it into `database[celltype]` (a dict of sets). Key transformations:

- `(posedge X)` → `posedge:X` (prefix encoding for clock edge qualifiers)
- `(negedge X)` → `negedge:X`
- Parentheses stripped from delay triplet fields
- PLL output paths (non-FEEDBACK) have their delay values overridden to `*:*:*` (unknown/irrelevant)

DSP cell type selection is special: if the cell type is `SB_MAC16`, the script looks for a sidecar `.dsp` file alongside the `.sdf` to find the specific DSP configuration name (e.g. `SB_MAC16_MAC_U_16X16_ALL_PIPELINE`) [icefuzz/timings.py:230-235]().

### Output Modes

The script supports three output modes selected by command-line flags:

| Flag | Mode | Output |
|---|---|---|
| *(none)* | `txt` | `timings_*.txt` flat text |
| `-s` | `sdf` | Re-serialized SDF |
| `-h edgefile` | `html` | HTML table with connectivity from edge file |

The `txt` mode is the only one consumed downstream by `icetime`.

Sources: [icefuzz/timings.py:1-444]()

---

## The timings_*.txt Format

Each file covers one device family. The format is a simple flat text with keyword-prefixed records:

```
CELL LogicCell40
IOPATH  in0          lcout   462.174:808.071:1244.99  476.925:833.861:1284.72
IOPATH  in1          lcout   437.591:765.089:1178.76  457.258:799.475:1231.74
IOPATH  posedge:clk  lcout   516.259:902.633:1390.68  516.259:902.633:1390.68
SETUP   posedge:in0  posedge:clk  457.258:799.475:1231.74
HOLD    posedge:in0  posedge:clk  0:0:0
...

CELL LocalMux
IOPATH  I  O  408.09:713.51:1099.3  285.171:498.597:768.183
```

| Record | Fields | Meaning |
|---|---|---|
| `CELL` | `celltype` | Start of a cell block |
| `IOPATH` | `inport outport rise fall` | Propagation delay (min:typ:max in ps) |
| `SETUP` | `inport clkport value` | Setup time check |
| `HOLD` | `inport clkport value` | Hold time check |
| `RECOVERY` | `inport clkport value` | Recovery time check |
| `REMOVAL` | `inport clkport value` | Removal time check |

Clock-qualified ports use the `posedge:`/`negedge:` prefix convention. Values are in picoseconds.

The files currently present in the repository cover these device families:

| File | Device |
|---|---|
| `timings_lp384.txt` | iCE40 LP 384 |
| `timings_lp1k.txt` | iCE40 LP 1K |
| `timings_lp8k.txt` | iCE40 LP 8K / LP 4K |
| `timings_hx1k.txt` | iCE40 HX 1K |
| `timings_hx8k.txt` | iCE40 HX 8K / HX 4K |
| `timings_up5k.txt` | iCE40 UltraPlus 5K / UP 3K |
| `timings_u4k.txt` | iCE40 UltraLite 4K / 1K / 2K |

Sources: [icefuzz/timings_up5k.txt:1-104](), [icetime/Makefile:11]()

---

## The tmedges Files

`icefuzz/tmedges.txt` and the device-specific variant `tmedges_1k.txt` enumerate every valid `Source.Port → Sink.Port` connection in the cell timing graph. Each line has the form:

```
SourceCellType.PortName  SinkCellType.PortName
```

Example lines:
```
ClkMux.O    LogicCell40.clk
InMux.O     LogicCell40.in0
CEMux.O     SB_RAM40_4K.RCLKE
CascadeMux.O CascadeBuf.I
```

These files serve two purposes:
1. In `icefuzz/timings.py`'s HTML output mode, they define which source/sink pairings to display for each cell type.
2. They document the set of cell interconnection primitives that the timing model covers, providing a cross-check against the `icetime` netlist reconstruction.

`tmedges.txt` is generated via `icefuzz/tmedges.ys` [icefuzz/tmedges.ys:1-36](), a Yosys script that uses `hierarchy -generate` to create stub modules for all cell types and then runs the `edgetypes` command to enumerate all port-to-port connections. The result is post-processed by `sed` to rename ports into the `CellType.Port` format.

Sources: [icefuzz/tmedges.txt:1-60](), [icefuzz/tmedges.ys:1-36]()

---

## C++ Code Generation: icetime/timings.py

This script reads a `timings_*.txt` file and writes a C++ source file implementing the `get_delay_<chip>()` function.

**TXT-to-C++ Generation**

```mermaid
flowchart LR
    A["timings_hx1k.txt"]
    B["icetime/timings.py\ntimings_to_c(chip, f)"]
    C["timings-hx1k.cc\nget_delay_hx1k(cell_type, in_port, out_port)"]
    A --> B --> C
```

The function `timings_to_c(chip, f)` [icetime/timings.py:11-52]() iterates over lines of the input file and emits C++ `if` statements:

| Input record | Generated C++ |
|---|---|
| `CELL Foo` | `if (cell_type == "Foo") {` |
| `SETUP posedge:in0 posedge:clk 457.258:...` | `if (in_port == "posedge:in0" && out_port == "*setup*") return 0.45726;` |
| `IOPATH posedge:clk lcout 516:...` | `if (in_port == "*clkedge*" && out_port == "lcout") return 1.39068;` |
| `IOPATH in0 lcout 462:... 476:...` | `if (in_port == "in0" && out_port == "lcout") return 1.28472;` |

Key conversion rules applied during generation:

- `posedge:` and `negedge:` input port prefixes are collapsed to the sentinel string `*clkedge*` for any IOPATH where the input is a clock edge [icetime/timings.py:41-42]().
- The delay value emitted is the **maximum** of all values in both rise and fall `min:typ:max` triplets [icetime/timings.py:43]().
- Delay values are divided by 1000 (converting picoseconds to nanoseconds).
- DSP cells (`SB_MAC16*`) that have incomplete path coverage get a catch-all fallback: `if (in_port != "*clkedge*" && out_port != "*setup*") return 0.0;` [icetime/timings.py:28-30]().
- Each function ends with a fallback that returns `0` for `*clkedge*` or `*setup*` queries, and calls `exit(1)` for unresolved paths [icetime/timings.py:49-51]().

The `icetime/Makefile` rule that drives this:

```
timings-%.cc: timings.py ../icefuzz/timings_%.txt
    $(PYTHON3) timings.py $* > $@
```

[icetime/Makefile:34-35]()

Sources: [icetime/timings.py:1-61](), [icetime/Makefile:31-36]()

---

## Integration into icetime

The generated per-chip C++ files are compiled as object files and linked into the `icetime` binary together with `icetime.o` and `iceutil.o`.

**Function Dispatch in icetime**

```mermaid
flowchart TD
    A["get_delay(cell_type, in_port, out_port)\nicetime/icetime.cc:769"]
    B["device_type == \"lp384\"\nget_delay_lp384()"]
    C["device_type == \"lp1k\"\nget_delay_lp1k()"]
    D["device_type == \"hx1k\"\nget_delay_hx1k()"]
    E["device_type == \"hx8k\" or \"hx4k\"\nget_delay_hx8k()"]
    F["device_type == \"up5k\" or \"up3k\"\nget_delay_up5k()"]
    G["device_type == \"u4k\" or \"u1k\" or \"u2k\"\nget_delay_u4k()"]
    H["device_type == \"lp8k\" or \"lp4k\"\nget_delay_lp8k()"]
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
```

Sources: [icetime/icetime.cc:769-796]()

The top-level `get_delay()` function [icetime/icetime.cc:769-796]() dispatches based on the global `device_type` string. The special case `cell_type == "INTERCONN"` always returns `0` (no delay for pure routing connections).

Within the `TimingAnalysis` struct, `get_delay()` is called with two kinds of sentinel `out_port` values:
- `"*setup*"` — queries the setup time of a register input
- `"*clkedge*"` — queries the clock-to-output propagation delay of a sequential element

The constant `GLOBAL_CLK_DIST_JITTER` (0.1 ns) [icetime/icetime.cc:45]() is added to every clock-edge delay to account for estimated clock distribution skew. This is applied in `calc_net_max_path_delay` when a cell is identified as a primary (registered) output [icetime/icetime.cc:831-836]().

Sources: [icetime/icetime.cc:44-46](), [icetime/icetime.cc:769-796](), [icetime/icetime.cc:816-886]()

---

## Data Flow Summary

**Complete Timing Data Flow with Code Entities**

```mermaid
flowchart TD
    subgraph "icefuzz/"
        SDF["design.sdf\n(iCEcube2 sbtimer output)"]
        DSP["design.dsp\n(SB_MAC16 subtype name)"]
        PY1["timings.py\nparse_sdf()\ngeneralize_instances()\nrewrite_celltype()\nadd_entry()\nuniqueify_cells()"]
        IGNORE["ignore_cells set\nfilters ADTTRIBUF, DL,\nPLL feedback variants, etc."]
        TXT["timings_hx1k.txt\n(CELL / IOPATH / SETUP / HOLD records)"]
        EDGES["tmedges.txt\ntmedges_1k.txt\n(CellType.Port edges)"]
        YS["tmedges.ys\n(Yosys edgetypes script)"]
    end
    subgraph "icetime/"
        PY2["timings.py\ntimings_to_c(chip, f)"]
        CC["timings-hx1k.cc\nget_delay_hx1k()"]
        DISPATCH["icetime.cc\nget_delay()\nTimingAnalysis"]
    end
    SDF --> PY1
    DSP --> PY1
    IGNORE --> PY1
    YS --> EDGES
    EDGES --> PY1
    PY1 --> TXT
    TXT --> PY2
    PY2 --> CC
    CC --> DISPATCH
```

Sources: [icefuzz/timings.py:1-444](), [icetime/timings.py:1-61](), [icetime/icetime.cc:769-796](), [icetime/Makefile:34-35](), [icefuzz/tmedges.ys:1-36]()

---

# Page: Pin Location Database

# Pin Location Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [icebox/icebox.py](icebox/icebox.py)
- [icebox/icebox_chipdb.py](icebox/icebox_chipdb.py)
- [icefuzz/pinloc/pinloc-1k-cb132.sh](icefuzz/pinloc/pinloc-1k-cb132.sh)
- [icefuzz/pinloc/pinloc-1k-qn84.sh](icefuzz/pinloc/pinloc-1k-qn84.sh)
- [icefuzz/pinloc/pinloc-1k-tq144.sh](icefuzz/pinloc/pinloc-1k-tq144.sh)
- [icefuzz/pinloc/pinloc-1k-vq100.sh](icefuzz/pinloc/pinloc-1k-vq100.sh)
- [icefuzz/pinloc/pinloc-4k-cb132.sh](icefuzz/pinloc/pinloc-4k-cb132.sh)
- [icefuzz/pinloc/pinloc-4k-tq144.sh](icefuzz/pinloc/pinloc-4k-tq144.sh)
- [icefuzz/pinloc/pinloc-8k-cb132.sh](icefuzz/pinloc/pinloc-8k-cb132.sh)
- [icefuzz/pinloc/pinloc-8k-cm225.sh](icefuzz/pinloc/pinloc-8k-cm225.sh)
- [icefuzz/pinloc/pinloc-8k-ct256.sh](icefuzz/pinloc/pinloc-8k-ct256.sh)
- [icefuzz/pinloc/pinlocdb.py](icefuzz/pinloc/pinlocdb.py)

</details>



This page documents how per-package physical pin location data is reverse-engineered and embedded into IceStorm. It covers the `pinloc-*-*.sh` shell scripts in `icefuzz/pinloc/`, the `pinlocdb.py` aggregation script, the intermediate text files they produce, and how the final data surfaces as `pinloc_db` and `ieren_db` inside `icebox/icebox.py`.

For background on the broader fuzzing infrastructure (iCEcube2 wrapper, other database generation scripts), see [Fuzzing and Database Generation](#4). For how `pinloc_db` is used when generating chipdb files consumed by nextpnr, see [Chip Database Generation](#2.2.4).

---

## System Overview

The pin location pipeline answers a single question: *given a package pin label (e.g. `B3`), which IO tile coordinates `(x, y)` and which IO block index `(0 or 1)` does it correspond to inside the iCE40 fabric?*

The approach is empirical: for each package pin, a minimal design is synthesized and placed using the proprietary iCEcube2 toolchain, the resulting bitstream is decoded with `icebox_explain.py`, and the IO tile annotation is parsed out.

**Data flow diagram: Pin Location Database Generation**

```mermaid
flowchart TD
    pinsh["pinloc-DEVICE-PACKAGE.sh"]
    vpcf["per-pin .v and .pcf files"]
    icecube["icecube.sh (iCEcube2 wrapper)"]
    asc[".asc ASCII bitstream"]
    explain["icebox_explain.py"]
    expfiles[".exp annotation files"]
    pinlocdb["pinlocdb.py"]
    txttiles["pinloc-DEVICE-PACKAGE.txt\n(ieren_db + pinloc_db tuples)"]
    iceboxdb["iceboxdb.py\n(embedded data)"]
    iceboxpy["icebox.py\n(pinloc_db, ieren_db dicts)"]

    pinsh --> vpcf
    vpcf --> icecube
    icecube --> asc
    asc --> explain
    explain --> expfiles
    expfiles --> pinlocdb
    pinlocdb --> txttiles
    txttiles --> iceboxdb
    iceboxdb --> iceboxpy
```

Sources: [icefuzz/pinloc/pinloc-1k-tq144.sh](), [icefuzz/pinloc/pinlocdb.py](), [icebox/icebox.py:237-262]()

---

## The `pinloc-*-*.sh` Scripts

Each script handles one device-package combination. The following packages are covered:

| Script | ICEDEV (device/package) | Pin Count |
|---|---|---|
| `pinloc-1k-qn84.sh` | `lp1k-qn84` | 67 |
| `pinloc-1k-vq100.sh` | `hx1k-vq100` | 72 |
| `pinloc-1k-tq144.sh` | `hx1k-tq144` | 96 |
| `pinloc-1k-cb132.sh` | `hx1k-cb132` | 95 |
| `pinloc-4k-tq144.sh` | `hx4k-tq144` | 107 |
| `pinloc-4k-cb132.sh` | `hx4k-cb132` | 95 |
| `pinloc-8k-cb132.sh` | `hx8k-cb132` | 95 |
| `pinloc-8k-cm225.sh` | `hx8k-cm225` | 178 |
| `pinloc-8k-ct256.sh` | `hx8k-ct256` | 206 |

### Per-pin File Generation

For every pin in the hardcoded pin list, the script writes two files:

- A Verilog file containing the minimal module:
  ```
  module top(output y); assign y = 0; endmodule
  ```
- A PCF file containing a single constraint:
  ```
  set_io y PIN
  ```

For example, with `pinloc-1k-tq144.sh`, each iteration produces `pinloc-1k-tq144_N.v` and `pinloc-1k-tq144_N.pcf` for each pin number `N`.

[icefuzz/pinloc/pinloc-1k-tq144.sh:26-36]()

### Makefile Generation and Execution

Rather than running serially, the script generates a GNU Makefile (e.g. `pinloc-1k-tq144.mk`) with one rule per pin. The rules run in parallel (`make -j4`). Each rule:

1. Sets `ICEDEV` to the appropriate device/package string and calls `icecube.sh`.
2. Runs `icebox_explain.py` on the resulting `.asc` to produce a `.exp.new` file.
3. Checks that iCEcube2 did not emit a `Warning: pin` message (which would indicate the pin was rejected).
4. Renames `.exp.new` to `.exp`.

[icefuzz/pinloc/pinloc-1k-tq144.sh:19-41]()

After `make` completes, the script runs:

```
python3 ../pinlocdb.py pinloc-1k-tq144_*.exp > ../pinloc-1k-tq144.txt
```

Sources: [icefuzz/pinloc/pinloc-1k-tq144.sh](), [icefuzz/pinloc/pinloc-1k-qn84.sh](), [icefuzz/pinloc/pinloc-8k-ct256.sh]()

---

## `pinlocdb.py`: Parsing `.exp` Files

`pinlocdb.py` is a standalone script that reads one or more `.exp` files on the command line and writes Python tuple literals to stdout.

### Input Parsing

For each `.exp` file, the script extracts three pieces of information by line-matching:

| Pattern matched | Data extracted |
|---|---|
| `\.io_tile X Y` | IO tile coordinates → `tile = [x, y]` |
| `IOB_N` | IO block index → `iob = tile + [N]` |
| `IoCtrl REN_N` | IeRen block index → `ioctrl = tile + [N]` |

The pin name is extracted from the filename itself via the regex `_([^.]*)` — for a file named `pinloc-1k-tq144_42.exp`, this yields `42`.

[icefuzz/pinloc/pinlocdb.py:9-30]()

### Output Format

The script writes two lists to stdout:

**`ieren_db`** — maps a PIO block to its associated IeRen block:
```
(pio_x, pio_y, pio_num,  ieren_x, ieren_y, ieren_num)
```

**`pinloc_db`** — maps a package pin name to a tile and IO block:
```
("PIN_NAME", tile_x, tile_y, iob_num)
```

The `pinloc_db` entries are sorted using numeric-aware sorting on the pin name (numbers are zero-padded to three digits before comparison), so that pin `"10"` sorts after `"9"` rather than before `"2"`.

[icefuzz/pinloc/pinlocdb.py:32-43]()

---

## Data Embedding: `iceboxdb.py` and `icebox.py`

The text files generated by `pinlocdb.py` (e.g. `pinloc-1k-tq144.txt`) are incorporated into `iceboxdb.py` as module-level data. `icebox.py` imports `iceboxdb` and exposes the data through module-level dicts and `iceconfig` instance methods.

**Diagram: Code entities for pin location access**

```mermaid
flowchart LR
    iceboxdb["iceboxdb.py\n(raw data source)"]
    pinloc_dict["pinloc_db dict\nin icebox.py\nkeyed by 'device-package'"]
    ieren_dict["ieren_db dict\nin icebox.py\nkeyed by device string"]
    method_pinloc["iceconfig.pinloc_db(package)\n[icebox.py:237-247]"]
    method_ieren["iceconfig.ieren_db()\n[icebox.py:261-262]"]
    chipdb["icebox_chipdb.py\n.pins PACKAGE output\n[icebox_chipdb.py:211-217]"]
    callers["nextpnr, icetime, other icebox tools"]

    iceboxdb --> pinloc_dict
    iceboxdb --> ieren_dict
    pinloc_dict --> method_pinloc
    ieren_dict --> method_ieren
    method_pinloc --> chipdb
    method_ieren --> chipdb
    chipdb --> callers
```

Sources: [icebox/icebox.py:237-262](), [icebox/icebox_chipdb.py:211-237]()

### `pinloc_db` Dict

The module-level `pinloc_db` in `icebox.py` is a dict whose keys are strings of the form `"device-package"` (e.g. `"1k-tq144"`, `"8k-ct256"`). Each value is a list of tuples:

```
("PIN_NAME", tile_x, tile_y, iob_index)
```

where `iob_index` is `0` or `1`, identifying the first or second IO block within the tile.

### `ieren_db` Dict

The module-level `ieren_db` in `icebox.py` is a dict keyed by device string (e.g. `"1k"`, `"8k"`). Each value is a list of tuples:

```
(pio_x, pio_y, pio_num, ieren_x, ieren_y, ieren_num)
```

This encodes the relationship between each physical IO pad and the IeRen block that gates its input enable signal.

### `iceconfig.pinloc_db(package=None)`

[icebox/icebox.py:237-247]()

When called without arguments, this method returns the default package for the current device. The defaults are:

| Device | Default package |
|---|---|
| `384` | `384-qn32` |
| `1k` | `1k-tq144` |
| `lm4k` | `lm4k-cm49` |
| `u4k` | `u4k-sg48` |
| `5k` | `5k-sg48` |
| `8k` | `8k-ct256` |

When a `package` string is supplied, it performs a direct lookup as `pinloc_db[self.device + "-" + package]`.

### `iceconfig.ieren_db()`

[icebox/icebox.py:261-262]()

Returns `ieren_db[self.device]` — the list of PIO-to-IeRen mappings for the current device.

---

## Downstream Use in `icebox_chipdb.py`

`icebox_chipdb.py` iterates over all keys in `icebox.pinloc_db` matching the current device and emits a `.pins PACKAGE` section for each package variant:

[icebox/icebox_chipdb.py:211-217]()

Each line under `.pins` has the form:

```
PIN_NUM TILE_X TILE_Y PIO_NUM
```

This is the format consumed directly by nextpnr-ice40 when resolving PCF `set_io` constraints to fabric locations.

Similarly, the `.ieren` section is populated from `iceconfig.ieren_db()`:

[icebox/icebox_chipdb.py:235-238]()

Each line under `.ieren` has the form:

```
PIO_TILE_X PIO_TILE_Y PIO_NUM IEREN_TILE_X IEREN_TILE_Y IEREN_NUM
```

Sources: [icebox/icebox_chipdb.py:211-238](), [icebox/icebox.py:237-262]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hx8kboard/.gitignore](examples/hx8kboard/.gitignore)
- [examples/hx8kboard/Makefile](examples/hx8kboard/Makefile)
- [examples/iceblink/.gitignore](examples/iceblink/.gitignore)
- [examples/iceblink/Makefile](examples/iceblink/Makefile)
- [examples/icebreaker/.gitignore](examples/icebreaker/.gitignore)
- [examples/icebreaker/Makefile](examples/icebreaker/Makefile)
- [examples/icemulti/.gitignore](examples/icemulti/.gitignore)
- [examples/icemulti/Makefile](examples/icemulti/Makefile)
- [examples/icestick/.gitignore](examples/icestick/.gitignore)
- [examples/icestick/Makefile](examples/icestick/Makefile)
- [examples/icestick/rs232demo.v](examples/icestick/rs232demo.v)
- [examples/icestick/rs232demo_tb.v](examples/icestick/rs232demo_tb.v)

</details>



This page introduces the example designs included in the IceStorm repository under the `examples/` directory. It covers the supported development boards, the common `Makefile` structure shared across all examples, and the intermediate build artifacts produced. For detailed information about specific board examples, see [iCEstick and iCEZUM Examples](#5.1), [HX8K Board, iCEblink, and Multi-boot Examples](#5.2), and [UltraPlus (up5k) RGB LED Example](#5.3).

---

## Supported Boards

Each subdirectory under `examples/` targets a specific iCE40 development board and device/package combination.

| Directory | Board | Device | Package | Programmer |
|---|---|---|---|---|
| `examples/icestick/` | iCEstick | `hx1k` | `tq144` | `iceprog` |
| `examples/hx8kboard/` | HX8K Board | `hx8k` | `ct256` | `iceprog` |
| `examples/iceblink/` | iCEblink40 | `hx1k` | `vq100` | `iCEburn.py` |
| `examples/icemulti/` | iCEstick (multi-boot) | `hx1k` | `tq144` | `iceprog` |
| `examples/icebreaker/` | iCEbreaker | `up5k` | `sg48` | `iceprog` |

Sources: [examples/icestick/Makefile:5-8](), [examples/hx8kboard/Makefile:2-5](), [examples/iceblink/Makefile:2-5](), [examples/icemulti/Makefile:1-17](), [examples/icebreaker/Makefile:3-6]()

---

## Common Makefile Structure

All examples share the same Makefile build pattern. The three top-level variables configure the board target:

- `PROJ` — base name of the top-level Verilog source file and all derived artifacts
- `PIN_DEF` — path to the `.pcf` pin constraints file
- `DEVICE` and `PACKAGE` — passed directly to `nextpnr-ice40` and `icetime`

### Build Targets

| Target | Produces | Command(s) |
|---|---|---|
| `all` | `$(PROJ).rpt`, `$(PROJ).bin` | depends on the chain below |
| `%.json` | Yosys JSON netlist | `yosys -p 'synth_ice40 ...'` |
| `%.asc` | ASCII bitstream | `nextpnr-ice40 --$(DEVICE) ...` |
| `%.bin` | Binary bitstream | `icepack` |
| `%.rpt` | Timing report | `icetime -d $(DEVICE) -mtr ...` |
| `sim` | `$(PROJ)_tb.vcd` | `iverilog` + `vvp` (functional sim) |
| `postsim` | `$(PROJ)_syntb.vcd` | `iverilog` + `vvp` (post-synthesis sim) |
| `prog` | — | `iceprog $(PROJ).bin` |
| `clean` | — | removes `.json`, `.asc`, `.rpt`, `.bin` |

The `sim` and `postsim` targets are only present in examples that include testbench files (currently `examples/icestick/` and `examples/icebreaker/`).

Sources: [examples/icestick/Makefile:1-53](), [examples/hx8kboard/Makefile:1-31](), [examples/iceblink/Makefile:1-31](), [examples/icebreaker/Makefile:1-48]()

---

## Build Flow Diagram

**Standard example build pipeline**

```mermaid
graph TD
    V[".v Verilog source\n(e.g. example.v)"]
    PCF[".pcf pin constraints\n(e.g. icestick.pcf)"]
    JSON["%.json\n(Yosys netlist)"]
    ASC["%.asc\n(ASCII bitstream)"]
    BIN["%.bin\n(binary bitstream)"]
    RPT["%.rpt\n(timing report)"]
    FPGA["iCE40 FPGA\n(via iceprog or iCEburn.py)"]

    V -->|"yosys synth_ice40"| JSON
    JSON -->|"nextpnr-ice40 --DEVICE --package PACKAGE"| ASC
    PCF -->|"--pcf"| ASC
    ASC -->|"icepack"| BIN
    ASC -->|"icetime -d DEVICE -mtr"| RPT
    BIN -->|"iceprog or iCEburn.py"| FPGA
```

Sources: [examples/icestick/Makefile:11-22](), [examples/hx8kboard/Makefile:8-21]()

---

## Simulation Flow Diagram

**icestick simulation targets (functional and post-synthesis)**

```mermaid
graph TD
    VTB["%_tb.v testbench"]
    VSRC["%.v source"]
    JSON["%.json\n(Yosys netlist)"]
    SYN["%.syn.v\n(written by yosys write_verilog)"]
    SIM["%_tb\n(iverilog functional sim binary)"]
    SYNSIM["%_syntb\n(iverilog post-syn sim binary)"]
    VCD["%_tb.vcd\n(sim: vvp -N)"]
    SYNVCD["%_syntb.vcd\n(postsim: vvp -N)"]
    CELLS["cells_sim.v\n(yosys-config --datdir)"]

    VTB --> SIM
    VSRC --> SIM
    SIM -->|"vvp -N +vcd"| VCD

    VTB --> SYNSIM
    SYN --> SYNSIM
    CELLS --> SYNSIM
    SYNSIM -->|"vvp -N +vcd"| SYNVCD
    JSON -->|"yosys write_verilog"| SYN
```

Sources: [examples/icestick/Makefile:23-40](), [examples/icebreaker/Makefile:21-36]()

---

## File Layout Per Example

Each example directory is kept minimal. Intermediate build artifacts (`.json`, `.asc`, `.bin`, `.rpt`, `.vcd`) are excluded via `.gitignore`; only source and constraint files are committed.

**icestick example tracked files:**

| File | Role |
|---|---|
| `example.v` | Default LED counter design |
| `rs232demo.v` | RS232 receive/send demo |
| `rs232demo_tb.v` | Testbench for RS232 demo |
| `checker.v` | Checker design |
| `checker_tb.v` | Testbench for checker |
| `icestick.pcf` | Pin constraints |
| `Makefile` | Build rules |

The `PROJ` variable in [examples/icestick/Makefile:1-3]() selects which design is built; it is set to `example` by default, with `rs232demo` and `checker` available as commented alternatives.

Sources: [examples/icestick/.gitignore:1-10](), [examples/icestick/Makefile:1-3]()

---

## Multi-boot Special Case

The `examples/icemulti/` example differs from the standard pattern. It builds four independent application bitstreams (`app0.bin` through `app3.bin`) and combines them with `icemulti` into a single `config.bin`.

```mermaid
graph TD
    app0v["app0.v"]
    app1v["app1.v"]
    app2v["app2.v"]
    app3v["app3.v"]
    pcf["icestick.pcf"]
    app0bin["app0.bin"]
    app1bin["app1.bin"]
    app2bin["app2.bin"]
    app3bin["app3.bin"]
    configbin["config.bin\n(multi-boot image)"]
    FPGA["iCE40 FPGA\n(iceprog)"]

    app0v -->|"yosys + nextpnr + icepack"| app0bin
    app1v -->|"yosys + nextpnr + icepack"| app1bin
    app2v -->|"yosys + nextpnr + icepack"| app2bin
    app3v -->|"yosys + nextpnr + icepack"| app3bin
    pcf --> app0bin
    pcf --> app1bin
    pcf --> app2bin
    pcf --> app3bin
    app0bin --> configbin
    app1bin --> configbin
    app2bin --> configbin
    app3bin --> configbin
    configbin -->|"iceprog"| FPGA
```

The `icemulti` invocation uses `-v -A16 -p0`, selecting cold boot image 0 and 16-byte address alignment. See [icemulti Multi-boot Image Tool](#2.5) for details on these flags.

Sources: [examples/icemulti/Makefile:1-22]()

---

For detailed documentation of each example's hardware design, PCF pin assignments, and simulation flows, see:

- [iCEstick and iCEZUM Examples](#5.1)
- [HX8K Board, iCEblink, and Multi-boot Examples](#5.2)
- [UltraPlus (up5k) RGB LED Example](#5.3)

---

# Page: iCEstick and iCEZUM Examples

# iCEstick and iCEZUM Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hx8kboard/.gitignore](examples/hx8kboard/.gitignore)
- [examples/hx8kboard/Makefile](examples/hx8kboard/Makefile)
- [examples/hx8kboard/example.v](examples/hx8kboard/example.v)
- [examples/hx8kboard/hx8kboard.pcf](examples/hx8kboard/hx8kboard.pcf)
- [examples/iceblink/example.v](examples/iceblink/example.v)
- [examples/iceblink/iceblink.pcf](examples/iceblink/iceblink.pcf)
- [examples/icestick/.gitignore](examples/icestick/.gitignore)
- [examples/icestick/Makefile](examples/icestick/Makefile)
- [examples/icestick/example.v](examples/icestick/example.v)
- [examples/icestick/icestick.pcf](examples/icestick/icestick.pcf)
- [examples/icestick/rs232demo.v](examples/icestick/rs232demo.v)
- [examples/icestick/rs232demo_tb.v](examples/icestick/rs232demo_tb.v)
- [examples/icezum/example.v](examples/icezum/example.v)
- [examples/icezum/icezum.pcf](examples/icezum/icezum.pcf)
- [icefuzz/tests/bitop.pcf](icefuzz/tests/bitop.pcf)
- [icefuzz/tests/example_hx8kboard.pcf](icefuzz/tests/example_hx8kboard.pcf)
- [icefuzz/tests/example_icestick.pcf](icefuzz/tests/example_icestick.pcf)

</details>



## Purpose and Scope

This page documents the example designs provided for the **iCEstick** (`hx1k-tq144`) and **iCEZUM** (`hx1k-tq144`) development boards, located under `examples/icestick/` and `examples/icezum/`. It covers the LED counter designs, the RS232 serial demo, PCF pin assignments, the shared Makefile build structure, and the functional and post-synthesis simulation flows.

For examples targeting the HX8K board, iCEblink, or the multi-boot workflow, see [HX8K Board, iCEblink, and Multi-boot Examples](#5.2). For the UltraPlus up5k RGB example, see [UltraPlus (up5k) RGB LED Example](#5.3).

---

## Board Overview

Both the iCEstick and iCEZUM boards use the iCE40HX1K device in a 144-pin QFN package. The examples differ primarily in LED count and LED-encoding strategy.

| Board    | Device   | Package | LEDs | Clock Pin | LED Pins        |
|----------|----------|---------|------|-----------|-----------------|
| iCEstick | hx1k     | tq144   | 5    | 21        | 99, 98, 97, 96, 95 |
| iCEZUM   | hx1k     | tq144   | 8    | 21        | 95–104 (non-contiguous) |

Sources: [examples/icestick/icestick.pcf:1-12](), [examples/icezum/icezum.pcf:1-10]()

---

## LED Counter Example

Both boards include a `top` module in `example.v` that blinks LEDs using a free-running counter. The LED output encoding differs between the two boards.

### iCEstick: Gray Code Counter

[examples/icestick/example.v:1-22]()

- `BITS = 5`, `LOG2DELAY = 22` → 27-bit internal counter.
- `outcnt` is the upper 5 bits: `outcnt <= counter >> LOG2DELAY`.
- LEDs are driven with a **Gray code**: `{LED1..LED5} = outcnt ^ (outcnt >> 1)`.
- At 12 MHz, each LED pattern step takes approximately `2^22 / 12e6 ≈ 0.35 s`.

### iCEZUM: One-Hot Counter

[examples/icezum/example.v:1-25]()

- `BITS = 3`, `LOG2DELAY = 20` → 23-bit internal counter.
- `outcnt` is the upper 3 bits: cycles through 0–7.
- LEDs are driven with a **one-hot shift**: `{LED7..LED0} = 1 << outcnt`.
- At 12 MHz (assumed), each LED step takes approximately `2^20 / 12e6 ≈ 0.087 s`.

### Counter Architecture Diagram

**Figure: LED Counter Data Path (`example.v`)**

```mermaid
flowchart LR
    CLK["clk (pin 21)"] --> COUNTER["counter\n(BITS+LOG2DELAY bits)"]
    COUNTER --> SHIFT["counter >> LOG2DELAY\n= outcnt (BITS wide)"]
    SHIFT --> ENCODE_G["Gray: outcnt ^ (outcnt>>1)\nicestick"]
    SHIFT --> ENCODE_H["One-hot: 1 << outcnt\nicezum"]
    ENCODE_G --> LEDS_I["LED1..LED5\n(pins 99-95)"]
    ENCODE_H --> LEDS_Z["LED0..LED7\n(pins 95-104)"]
```

Sources: [examples/icestick/example.v:10-21](), [examples/icezum/example.v:10-24]()

---

## RS232 Demo (`rs232demo.v`)

The `rs232demo.v` design is an alternative to the LED counter for iCEstick. It connects the FTDI USB serial adapter (available on iCEstick) to a two-module RS232 implementation.

[examples/icestick/rs232demo.v:1-173]()

**Usage:** Connect a serial terminal at **9600 baud** to the iCEstick USB serial port. Press keys `1`–`5` to toggle the corresponding LEDs. The board continuously transmits the current LED state back as a row of `*` (on) or `-` (off) characters.

### Module Hierarchy

**Figure: `rs232demo.v` module structure**

```mermaid
flowchart TD
    TOP["top\nrs232demo.v:7"]
    RECV["rs232_recv\n#(HALF_PERIOD=625)\nrs232demo.v:46"]
    SEND["rs232_send\n#(PERIOD=1250)\nrs232demo.v:107"]
    TOP -->|"clk, RX"| RECV
    TOP -->|"clk, LED1..LED5"| SEND
    RECV -->|"LED1..LED5 (output reg)"| TOP
    SEND -->|"TX (output)"| TOP
```

Sources: [examples/icestick/rs232demo.v:7-44]()

### `rs232_recv` Module

[examples/icestick/rs232demo.v:46-105]()

- Parameter: `HALF_PERIOD` (default 5; set to `CLOCK_FREQ_HZ / BAUD_RATE / 2 = 625` by `top`).
- Detects start bit (falling edge on `RX`), samples bits at `2 * HALF_PERIOD` intervals.
- Accumulates 8 data bits into `buffer[7:0]`; asserts `buffer_valid` after 9 bit-periods.
- Compares received byte to ASCII `"1"`–`"5"`; toggles the matching `LED` register.
- Initial LED state: LED1=1, LED2=0, LED3=1, LED4=0, LED5=1.

### `rs232_send` Module

[examples/icestick/rs232demo.v:107-173]()

- Parameter: `PERIOD` (set to `CLOCK_FREQ_HZ / BAUD_RATE = 1250` by `top`).
- Cycles `byte_cnt` through 0–5 and `bit_cnt` through 0–10 (one full UART frame per byte).
- Transmits a 6-character frame: `\r` followed by `*` or `-` for each of LED1–LED5.
- Frame bytes 0–5 are selected via `byte_cnt`; `bit_cnt > 5` sends idle high.
- `TX` is driven directly by `data_bit`.

### Baud Rate Parameters

| Parameter      | Value  | Derivation                        |
|----------------|--------|-----------------------------------|
| `CLOCK_FREQ_HZ`| 12,000,000 | iCEstick onboard oscillator   |
| `BAUD_RATE`    | 9,600  | configured in `top`               |
| `PERIOD`       | 1,250  | `CLOCK_FREQ_HZ / BAUD_RATE`       |
| `HALF_PERIOD`  | 625    | `PERIOD / 2`                      |

Sources: [examples/icestick/rs232demo.v:17-19]()

---

## PCF Pin Assignments

### iCEstick (`icestick.pcf`)

[examples/icestick/icestick.pcf:1-12]()

| Signal | Package Pin | Notes                        |
|--------|-------------|------------------------------|
| `clk`  | 21          | 12 MHz oscillator            |
| `LED1` | 99          |                              |
| `LED2` | 98          |                              |
| `LED3` | 97          |                              |
| `LED4` | 96          |                              |
| `LED5` | 95          |                              |
| `RX`   | 9           | `--warn-no-port` flag set    |
| `TX`   | 8           | `--warn-no-port` flag set    |

The `--warn-no-port` flag on `RX` and `TX` means nextpnr will emit a warning rather than an error when a design (like `example.v`) does not use those ports.

### iCEZUM (`icezum.pcf`)

[examples/icezum/icezum.pcf:1-10]()

| Signal | Package Pin |
|--------|-------------|
| `clk`  | 21          |
| `LED0` | 95          |
| `LED1` | 96          |
| `LED2` | 97          |
| `LED3` | 98          |
| `LED4` | 99          |
| `LED5` | 101         |
| `LED6` | 102         |
| `LED7` | 104         |

---

## Makefile Build System

The `examples/icestick/Makefile` is the primary build file. The active project is selected by setting `PROJ`.

[examples/icestick/Makefile:1-53]()

### Project Selection

Three designs are available:

| `PROJ` value  | Source file        | Description              |
|---------------|--------------------|--------------------------|
| `example`     | `example.v`        | Gray code LED counter (default) |
| `rs232demo`   | `rs232demo.v`      | RS232 interactive LED demo |
| `checker`     | `checker.v`        | (additional design)      |

Only one `PROJ` line is uncommented at a time. The default is `example`.

### Makefile Targets

**Figure: iCEstick Makefile build graph**

```mermaid
flowchart LR
    V["%.v\n(Verilog source)"] -->|"yosys synth_ice40"| JSON["%.json\n(netlist)"]
    PCF["icestick.pcf"] --> ASC
    JSON -->|"nextpnr-ice40\n--hx1k --tq144"| ASC["%.asc\n(routed bitstream)"]
    ASC -->|"icepack"| BIN["%.bin\n(binary bitstream)"]
    ASC -->|"icetime -d hx1k -mtr"| RPT["%.rpt\n(timing report)"]
    BIN -->|"iceprog"| FPGA["iCE40 FPGA"]
    V -->|"iverilog"| TB["%_tb\n(sim binary)"]
    TB_V["%_tb.v"] --> TB
    TB -->|"vvp"| VCD["%_tb.vcd\n(waveform)"]
    JSON -->|"yosys write_verilog"| SYNV["%_syn.v\n(synthesized netlist)"]
    SYNV -->|"iverilog + cells_sim.v"| SYNTB["%_syntb"]
    TB_V2["%_tb.v"] --> SYNTB
    SYNTB -->|"vvp"| SYNVCD["%_syntb.vcd"]
```

| Target      | Command invoked                            | Output              |
|-------------|--------------------------------------------|---------------------|
| `all`       | yosys → nextpnr → icepack + icetime        | `$(PROJ).bin`, `$(PROJ).rpt` |
| `sim`       | iverilog + vvp on `%_tb.v` + `%.v`        | `$(PROJ)_tb.vcd`    |
| `postsim`   | iverilog + vvp on `%_tb.v` + `%_syn.v`   | `$(PROJ)_syntb.vcd` |
| `prog`      | `iceprog $(PROJ).bin`                      | (programs FPGA)     |
| `sudo-prog` | `sudo iceprog $(PROJ).bin`                 | (programs FPGA as root) |
| `clean`     | removes `.json`, `.asc`, `.rpt`, `.bin`    | —                   |

Sources: [examples/icestick/Makefile:1-53]()

### Synthesis and Place-and-Route Invocations

- **Synthesis:** `yosys -p 'synth_ice40 -top top -json $@' $<` ([examples/icestick/Makefile:11-12]())
- **Place & Route:** `nextpnr-ice40 --hx1k --package tq144 --asc $@ --pcf $< --json $*.json` ([examples/icestick/Makefile:14-15]())
- **Pack:** `icepack $< $@` ([examples/icestick/Makefile:17-18]())
- **Timing:** `icetime -d hx1k -mtr $@ $<` ([examples/icestick/Makefile:20-21]())

---

## Simulation Flow

### Functional Simulation (`sim`)

Compiles the design source together with its testbench using `iverilog` and runs the simulation with `vvp`. Produces a `.vcd` waveform file.

[examples/icestick/Makefile:23-26](), [examples/icestick/Makefile:38]()

### Post-Synthesis Simulation (`postsim`)

1. Yosys re-reads the `.json` netlist and writes it out as Verilog (`%_syn.v`): `yosys -p 'read_json $^; write_verilog $@'` ([examples/icestick/Makefile:29-30]())
2. `iverilog` compiles `%_tb.v`, `%_syn.v`, and the iCE40 cell simulation models from `yosys-config --datdir/ice40/cells_sim.v`. ([examples/icestick/Makefile:32-33]())
3. `vvp` runs the simulation and emits a `.vcd`. ([examples/icestick/Makefile:35-36]())

This flow verifies that behavior is preserved through synthesis.

### RS232 Testbench (`rs232demo_tb.v`)

[examples/icestick/rs232demo_tb.v:1-79]()

The testbench instantiates `top` and exercises it via a `send_byte` task. `send_byte` drives `RX` low (start bit), shifts out 8 data bits, and drives `RX` high (stop bit), each held for `PERIOD` clock cycles.

The stimulus sequence:
1. Sends `"1"`, `"3"`, `"5"` — toggles LEDs 1, 3, 5 off (initial state is 1, 0, 1, 0, 1).
2. Sends `"1"` through `"5"` — turns all LEDs on.
3. Sends `"1"` through `"5"` — turns all LEDs off.

`PERIOD` is computed at the testbench level as `12000000 / 9600 = 1250` ([examples/icestick/rs232demo_tb.v:2]()).

---

## File Reference

| File                                  | Role                                              |
|---------------------------------------|---------------------------------------------------|
| `examples/icestick/Makefile`          | Build, simulation, and programming targets        |
| `examples/icestick/example.v`         | Gray code LED counter for iCEstick                |
| `examples/icestick/rs232demo.v`       | RS232 send/receive LED toggle demo                |
| `examples/icestick/rs232demo_tb.v`    | Testbench for `rs232demo.v`                       |
| `examples/icestick/icestick.pcf`      | iCEstick `hx1k-tq144` pin constraints             |
| `examples/icezum/example.v`           | One-hot LED counter for iCEZUM                    |
| `examples/icezum/icezum.pcf`          | iCEZUM `hx1k-tq144` pin constraints               |

---

# Page: HX8K Board, iCEblink, and Multi-boot Examples

# HX8K Board, iCEblink, and Multi-boot Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hx8kboard/example.v](examples/hx8kboard/example.v)
- [examples/hx8kboard/hx8kboard.pcf](examples/hx8kboard/hx8kboard.pcf)
- [examples/iceblink/.gitignore](examples/iceblink/.gitignore)
- [examples/iceblink/Makefile](examples/iceblink/Makefile)
- [examples/iceblink/example.v](examples/iceblink/example.v)
- [examples/iceblink/iceblink.pcf](examples/iceblink/iceblink.pcf)
- [examples/icebreaker/.gitignore](examples/icebreaker/.gitignore)
- [examples/icebreaker/Makefile](examples/icebreaker/Makefile)
- [examples/icemulti/.gitignore](examples/icemulti/.gitignore)
- [examples/icemulti/Makefile](examples/icemulti/Makefile)
- [examples/icestick/example.v](examples/icestick/example.v)
- [examples/icestick/icestick.pcf](examples/icestick/icestick.pcf)
- [examples/icezum/example.v](examples/icezum/example.v)
- [examples/icezum/icezum.pcf](examples/icezum/icezum.pcf)
- [icefuzz/tests/bitop.pcf](icefuzz/tests/bitop.pcf)
- [icefuzz/tests/example_hx8kboard.pcf](icefuzz/tests/example_hx8kboard.pcf)
- [icefuzz/tests/example_icestick.pcf](icefuzz/tests/example_icestick.pcf)

</details>



This page documents three example designs found in the `examples/` directory of the IceStorm repository: the **HX8K development board** (`hx8k-ct256`) LED counter, the **iCEblink** (`hx1k-vq100`) LED counter, and the **icemulti** multi-boot example that packages four separate bitstreams into a single flash image. For documentation of the iCEstick and iCEZUM examples, see [5.1](#5.1). For documentation of the `icemulti` tool itself, see [2.5](#2.5).

---

## HX8K Board Example

The HX8K board example lives in `examples/hx8kboard/` and targets the `hx8k` device in the `ct256` package.

### Design

The top-level module is defined in [examples/hx8kboard/example.v:1-25](). It drives eight LEDs (`LED0`–`LED7`) from a free-running counter, producing a Gray code output at approximately human-visible speed.

| Parameter | Value | Meaning |
|---|---|---|
| `BITS` | `8` | Number of output LED bits |
| `LOG2DELAY` | `22` | Right-shift applied to counter before output |
| Counter width | `BITS + LOG2DELAY = 30` bits | Prevents overflow and sets blink period |

The Gray code conversion is performed inline on [examples/hx8kboard/example.v:24]():

```
assign {LED0, ..., LED7} = outcnt ^ (outcnt >> 1);
```

This is structurally identical to the iCEstick `example.v` ([5.1](#5.1)), extended from 5 to 8 LEDs.

### PCF Pin Assignments

Pin constraints are in [examples/hx8kboard/hx8kboard.pcf:1-10]().

| Signal | Package Pin |
|---|---|
| `LED0` | `B5` |
| `LED1` | `B4` |
| `LED2` | `A2` |
| `LED3` | `A1` |
| `LED4` | `C5` |
| `LED5` | `C4` |
| `LED6` | `B3` |
| `LED7` | `C3` |
| `clk` | `J3` |

The `hx8k-ct256` package uses alphanumeric (ball grid array) pin identifiers rather than the numeric identifiers used by the `tq144` or `vq100` packages.

Sources: [examples/hx8kboard/hx8kboard.pcf:1-10](), [examples/hx8kboard/example.v:1-25]()

---

## iCEblink Example

The iCEblink example lives in `examples/iceblink/` and targets the `hx1k` device in the `vq100` package.

### Design

The top-level module is defined in [examples/iceblink/example.v:1-24](). It drives four green LEDs (`LED2`–`LED5`) using a plain binary counter (no Gray coding).

| Parameter | Value | Meaning |
|---|---|---|
| `BITS` | `4` | Number of output LED bits |
| `LOG2DELAY` | `22` | Right-shift applied to counter before output |
| Counter width | `BITS + LOG2DELAY = 26` bits | Sets approximately 1-second toggle period |

The output assignment on [examples/iceblink/example.v:23]() is a direct binary value:

```
assign {LED2, LED3, LED4, LED5} = outcnt;
```

### PCF Pin Assignments

Pin constraints are in [examples/iceblink/iceblink.pcf:1-5]().

| Signal | Package Pin |
|---|---|
| `LED2` | `59` |
| `LED3` | `56` |
| `LED4` | `53` |
| `LED5` | `51` |
| `clk` | `13` |

Note that the iCEblink board's four accessible green LEDs are numbered `LED2`–`LED5` (not starting at `LED0`), which is reflected in both the Verilog module ports and PCF.

### Build and Program

The Makefile at [examples/iceblink/Makefile:1-30]() follows the standard pattern (Yosys → nextpnr → icepack → icetime), with one difference: the `prog` target uses `iCEburn.py` rather than `iceprog`:

```
prog: $(PROJ).bin
    iCEburn.py -e -v -w $<
```

`iCEburn.py` is a third-party programmer script for the iCEblink board's USB interface, which differs from the FTDI MPSSE interface targeted by `iceprog` ([2.4](#2.4)).

**Build diagram:**

```mermaid
flowchart LR
    ev["example.v"]
    pcf["iceblink.pcf"]
    json["example.json"]
    asc["example.asc"]
    bin["example.bin"]
    rpt["example.rpt"]

    ev -->|"yosys synth_ice40"| json
    json -->|"nextpnr-ice40 --hx1k --package vq100"| asc
    pcf --> asc
    asc -->|"icepack"| bin
    asc -->|"icetime -d hx1k"| rpt
    bin -->|"iCEburn.py -e -v -w"| FPGA["iCEblink Board"]
```

Sources: [examples/iceblink/Makefile:1-30](), [examples/iceblink/example.v:1-24](), [examples/iceblink/iceblink.pcf:1-5]()

---

## Multi-boot Example

The icemulti example lives in `examples/icemulti/` and demonstrates combining four separate application bitstreams into a single multi-boot flash image using the `icemulti` tool. For the `icemulti` tool's internal design and the `Image` class and `write_header` format, see [2.5](#2.5).

### Overview

Four Verilog source files (`app0.v`–`app3.v`) are independently synthesized, placed and routed, and packed into individual `.bin` files. The `icemulti` tool then concatenates them into a single `config.bin` that the iCE40 can use to boot into a selectable image.

All four applications share the iCEstick pin constraints file `icestick.pcf` (targeting `hx1k-tq144`), which is documented in [5.1](#5.1).

### Build Flow

The full build is described in [examples/icemulti/Makefile:1-22]().

**Per-application build rule** ([examples/icemulti/Makefile:13-17]()):

Each `appN.bin` is built from `appN.v` via:
1. `yosys` synthesis to `appN.json`
2. `nextpnr-ice40 --hx1k --package tq144` placement and routing to `appN.asc`
3. `icetime -d hx1k -c 25` timing check on the `.asc`
4. `icepack` to produce `appN.bin`

**Image combination rule** ([examples/icemulti/Makefile:10-11]()):

```
config.bin: app0.bin app1.bin app2.bin app3.bin
    icemulti -v -A16 -p0 -o config.bin app0.bin app1.bin app2.bin app3.bin
```

| `icemulti` Flag | Meaning |
|---|---|
| `-v` | Verbose output |
| `-A16` | Align each image to a 16-page (4 KB) boundary |
| `-p0` | Set `app0.bin` as the coldboot (power-on) image |
| `-o config.bin` | Output file name |

**Programming** ([examples/icemulti/Makefile:3-4]()):

```
prog: config.bin
    sudo iceprog config.bin
```

The combined `config.bin` is written to flash with `iceprog`. At power-on, the device boots into `app0` (coldboot image). Warm-boot switching between images is controlled by the application logic invoking `SB_WARMBOOT`.

**Full build and flash flow diagram:**

```mermaid
flowchart TD
    subgraph PerApp["Per-Application Build (repeated for app0...app3)"]
        appv["appN.v"]
        appcf["icestick.pcf\n(hx1k-tq144)"]
        appjson["appN.json"]
        appasc["appN.asc"]
        appbin["appN.bin"]

        appv -->|"yosys synth_ice40"| appjson
        appjson -->|"nextpnr-ice40 --hx1k --package tq144"| appasc
        appcf --> appasc
        appasc -->|"icetime -d hx1k -c 25"| timing["timing check"]
        appasc -->|"icepack"| appbin
    end

    app0bin["app0.bin\n(coldboot)"]
    app1bin["app1.bin"]
    app2bin["app2.bin"]
    app3bin["app3.bin"]
    configbin["config.bin"]
    flash["iCE40 SPI Flash"]

    app0bin -->|"icemulti -v -A16 -p0"| configbin
    app1bin --> configbin
    app2bin --> configbin
    app3bin --> configbin
    configbin -->|"iceprog"| flash
```

### Flash Layout

The `-A16` flag aligns each image to 16 SPI flash pages (4 KB). With four images on an iCEstick (`hx1k-tq144`), the layout in the flash is:

| Slot | Image | Flash Offset |
|---|---|---|
| 0 (coldboot) | `app0.bin` | `0x000000` |
| 1 | `app1.bin` | Next 4 KB-aligned boundary after `app0` |
| 2 | `app2.bin` | Next 4 KB-aligned boundary after `app1` |
| 3 | `app3.bin` | Next 4 KB-aligned boundary after `app2` |

The `icemulti` tool writes a multi-boot header at the start of `config.bin` that encodes these boot addresses. See [2.5](#2.5) for the `write_header` binary format details.

Sources: [examples/icemulti/Makefile:1-22](), [examples/icemulti/.gitignore:1-7](), [examples/icestick/icestick.pcf:1-12]()

---

## Summary: Board Targets

The following table summarizes the three examples covered on this page.

| Example Directory | Device | Package | LEDs | Programmer |
|---|---|---|---|---|
| `examples/hx8kboard/` | `hx8k` | `ct256` (BGA) | 8 (Gray code) | `iceprog` |
| `examples/iceblink/` | `hx1k` | `vq100` | 4 (binary) | `iCEburn.py` |
| `examples/icemulti/` | `hx1k` | `tq144` | 5 (iCEstick) | `iceprog` |

**Module and file entity map:**

```mermaid
flowchart LR
    subgraph hx8kboard["examples/hx8kboard/"]
        hx8kv["example.v\ntop module\nLED0-LED7, clk"]
        hx8kpcf["hx8kboard.pcf\nB5,B4,A2,A1,C5,C4,B3,C3,J3"]
    end

    subgraph iceblink["examples/iceblink/"]
        iblinkv["example.v\ntop module\nLED2-LED5, clk"]
        iblinkpcf["iceblink.pcf\n59,56,53,51,13"]
        iblinkMk["Makefile\niCEburn.py -e -v -w"]
    end

    subgraph icemulti["examples/icemulti/"]
        multiMk["Makefile\nicemulti -v -A16 -p0"]
        multiPcf["icestick.pcf\n(shared, hx1k tq144)"]
        multiOut["config.bin"]
    end

    hx8kv --> hx8kpcf
    iblinkv --> iblinkpcf
    iblinkpcf --> iblinkMk
    multiPcf --> multiMk
    multiMk --> multiOut
```

Sources: [examples/hx8kboard/example.v:1-25](), [examples/hx8kboard/hx8kboard.pcf:1-10](), [examples/iceblink/example.v:1-24](), [examples/iceblink/iceblink.pcf:1-5](), [examples/iceblink/Makefile:1-30](), [examples/icemulti/Makefile:1-22]()

---

# Page: UltraPlus (up5k) RGB LED Example

# UltraPlus (up5k) RGB LED Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/up5k_rgb/rgb.pcf](examples/up5k_rgb/rgb.pcf)
- [examples/up5k_rgb/rgb.v](examples/up5k_rgb/rgb.v)
- [icebram/.gitignore](icebram/.gitignore)
- [icebram/makedemo.py](icebram/makedemo.py)
- [icebram/rundemo.sh](icebram/rundemo.sh)
- [icefuzz/tests/spram/.gitignore](icefuzz/tests/spram/.gitignore)
- [icefuzz/tests/spram/fuzz_spram.py](icefuzz/tests/spram/fuzz_spram.py)
- [icefuzz/tests/spram/up5k_spram_data.txt](icefuzz/tests/spram/up5k_spram_data.txt)
- [icemulti/.gitignore](icemulti/.gitignore)
- [icepack/.gitignore](icepack/.gitignore)
- [icepll/.gitignore](icepll/.gitignore)
- [iceprog/.gitignore](iceprog/.gitignore)

</details>



This page documents two distinct but related examples located in the IceStorm repository. The first is the `up5k_rgb` example design, which demonstrates the use of two iCE40 UltraPlus hard IP primitives—`SB_HFOSC` and `SB_RGBA_DRV`—to produce a cycling RGB LED effect without any external components. The second is the `icebram` `rundemo.sh` workflow, which demonstrates how to replace BRAM initialization data in a fully placed-and-routed `.asc` bitstream and verify the result with simulation.

For documentation of the `SB_HFOSC`, `SB_RGBA_DRV`, and other UltraPlus hard IP primitives from a bitstream and tile perspective, see [3.6](#3.6). For `icebram` command reference and the `HexFile`/`AscFile` implementation, see [2.7](#2.7).

---

## The `up5k_rgb` Design

### Overview

The design in [examples/up5k_rgb/rgb.v:1-81]() is a self-contained `top` module that cycles through R→G→B→W color phases on three RGB LED pins. It requires no external clock or LED driver resistors because it uses two UltraPlus hard IP blocks:

| Primitive | Role |
|---|---|
| `SB_HFOSC` | On-chip high-frequency oscillator (generates `clk`) |
| `SB_RGBA_DRV` | Constant-current RGB LED driver with built-in current limiting |

### Signal Architecture

The following diagram traces the data path from oscillator to LED output.

**Figure 1: `rgb.v` Internal Signal Flow**

```mermaid
flowchart TD
    HFOSC["SB_HFOSC\n(CLKHFPU=1, CLKHFEN=1)"] -->|"clk"| CTR["reg ctr[31:0]\n32-bit counter"]
    CTR -->|"ctr[31:30]"| PHASE["wire phase[1:0]"]
    CTR -->|"ctr[29:18]"| FADE["wire fade[11:0]"]
    CTR -->|"ctr[29:20]"| FADE4["wire fade_div4[11:0]"]
    PHASE --> RVAL["wire r_val[11:0]"]
    PHASE --> GVAL["wire g_val[11:0]"]
    PHASE --> BVAL["wire b_val[11:0]"]
    FADE --> RVAL
    FADE --> GVAL
    FADE --> BVAL
    FADE4 --> RVAL
    FADE4 --> GVAL
    FADE4 --> BVAL
    RVAL --> PWMR["reg pwm_r"]
    GVAL --> PWMG["reg pwm_g"]
    BVAL --> PWMB["reg pwm_b"]
    PWMCTR["reg pwm_ctr[11:0]"] --> PWMR
    PWMCTR --> PWMG
    PWMCTR --> PWMB
    PWMG -->|"RGB0PWM"| RGBA["SB_RGBA_DRV\nRGBA_DRIVER"]
    PWMB -->|"RGB1PWM"| RGBA
    PWMR -->|"RGB2PWM"| RGBA
    RGBA -->|"RGB0"| P39["pin 39"]
    RGBA -->|"RGB1"| P40["pin 40"]
    RGBA -->|"RGB2"| P41["pin 41"]
```

Sources: [examples/up5k_rgb/rgb.v:1-81]()

### Clock Generation: `SB_HFOSC`

The module uses the internal high-frequency oscillator, instantiated at [examples/up5k_rgb/rgb.v:7-11]() with both `CLKHFPU` (power-up) and `CLKHFEN` (enable) tied to `1'b1`. The output `CLKHF` is connected to `clk`. No external clock pin is used.

The `.pcf` file sets a 32 MHz frequency constraint via `set_frequency clk 32` ([examples/up5k_rgb/rgb.pcf:1]()).

### Color Fade Logic

The counter `ctr` is a free-running 32-bit register incremented every clock cycle [examples/up5k_rgb/rgb.v:15-20](). Three derived signals subdivide it:

| Signal | Bits | Role |
|---|---|---|
| `phase` | `ctr[31:30]` | Selects which color is actively fading (2-bit, cycles 0→1→2→3) |
| `fade` | `ctr[29:18]` | Full 12-bit fade value for smooth transitions |
| `fade_div4` | `ctr[29:20]` | Scaled fade (≈ `fade >> 2`) for quarter-rate ramps |

The color values `r_val`, `g_val`, `b_val` are computed combinatorially from `phase`, `fade`, and `fade_div4` using ternary expressions [examples/up5k_rgb/rgb.v:35-49](). This produces a smooth fade sequence R→G→B→W where each phase fades one color up and another down.

A separate 12-bit `pwm_ctr` runs as a free-running modulo counter. On each clock, each PWM output register is set to `1` if `pwm_ctr < color_val`, else `0` [examples/up5k_rgb/rgb.v:55-61](). This produces three independent PWM signals with 12-bit resolution.

### RGB Driver: `SB_RGBA_DRV`

The `SB_RGBA_DRV` instance named `RGBA_DRIVER` is at [examples/up5k_rgb/rgb.v:63-78](). Its `defparam` assignments configure current levels:

| Parameter | Value | Meaning |
|---|---|---|
| `CURRENT_MODE` | `"0b1"` | Half-current mode |
| `RGB0_CURRENT` | `"0b000111"` | ~4 mA per channel |
| `RGB1_CURRENT` | `"0b000111"` | ~4 mA per channel |
| `RGB2_CURRENT` | `"0b000111"` | ~4 mA per channel |

`CURREN` and `RGBLEDEN` are both tied to `1'b1` to enable the current reference and LED outputs permanently.

> **Note:** The PWM signals are cross-wired to the `SB_RGBA_DRV` inputs. `RGB0PWM` receives `pwm_g` (green), `RGB1PWM` receives `pwm_b` (blue), and `RGB2PWM` receives `pwm_r` (red). This is an intentional mapping from the logical color computation to the physical driver channels.

### Pin Constraints

The `.pcf` file [examples/up5k_rgb/rgb.pcf:1-4]() provides the following assignments:

| Signal | Physical Pin |
|---|---|
| `RGB0` | 39 |
| `RGB1` | 40 |
| `RGB2` | 41 |

These pins correspond to the `SB_RGBA_DRV` dedicated RGB LED output pads on the iCE40 UP5K package.

### Build Flow

**Figure 2: `up5k_rgb` Build Pipeline**

```mermaid
flowchart LR
    RGBv["examples/up5k_rgb/rgb.v"] --> YOSYS["yosys\nsynth_ice40 -top top"]
    RGBv --> |"up5k primitives"| YOSYS
    YOSYS --> JSON["rgb.json"]
    PCF["examples/up5k_rgb/rgb.pcf"] --> PNR["nextpnr-ice40\n--up5k --package sg48"]
    JSON --> PNR
    PNR --> ASC["rgb.asc"]
    ASC --> ICEPACK["icepack"]
    ICEPACK --> BIN["rgb.bin"]
    BIN --> ICEPROG["iceprog"]
    ICEPROG --> FPGA["iCE40 UP5K"]
```

Sources: [examples/up5k_rgb/rgb.v:1-81](), [examples/up5k_rgb/rgb.pcf:1-4]()

---

## The `icebram` `rundemo` Workflow

The `icebram/rundemo.sh` script demonstrates the core `icebram` use case: synthesize and place-and-route a design with placeholder BRAM data, then replace that data in the `.asc` bitstream without re-running synthesis or place-and-route, and finally verify the result via simulation.

### Workflow Steps

**Figure 3: `icebram/rundemo.sh` Pipeline**

```mermaid
flowchart TD
    makedemo["makedemo.py"] -->|"generates"| demov["demo.v\n(random BRAM module)"]
    makedemo -->|"generates"| demotb["demo_tb.v\n(testbench)"]
    makedemo -->|"generates"| dat0["demo_dat0.hex\n(initial BRAM data)"]
    makedemo -->|"generates"| dat1["demo_dat1.hex\n(replacement BRAM data)"]
    demov -->|"yosys synth_ice40"| JSON["demo.json"]
    JSON -->|"nextpnr-ice40\n--hx8k --package bg121"| ASC["demo.asc"]
    dat0 -->|"embedded via readmemh"| ASC
    ASC -->|"icebram -v demo_dat0.hex demo_dat1.hex"| NEWAS["demo_new.asc"]
    dat1 --> NEWAS
    NEWAS -->|"icebox_vlog -n demo -p demo.pcf -c"| NEWV["demo_new.v"]
    demotb --> VVP["iverilog -> demo.vvp"]
    NEWV --> VVP
    dat1 -->|"loaded as refmem"| VVP
    VVP -->|"vvp -N"| SIM["Simulation output\nAll tests OK."]
```

Sources: [icebram/rundemo.sh:1-12](), [icebram/makedemo.py:1-72]()

### `makedemo.py`: Random BRAM Design Generation

The script [icebram/makedemo.py:1-72]() uses `numpy` to randomly choose a BRAM configuration subject to a total bit constraint:

- `bram_width`: multiples of 4 from 4 to 32
- `bram_depth`: multiples of 256 from 256 to 2048
- `numrports`: 1 to 4 read ports
- Constraint: `bram_width * bram_depth * numrports < 16 * 4096`

It then generates four files:

| File | Contents |
|---|---|
| `demo.v` | Verilog module with `$readmemh("demo_dat0.hex", memory)` |
| `demo_tb.v` | Testbench that reads `demo_dat1.hex` as reference and compares |
| `demo_dat0.hex` | Random hex data used as initial BRAM content |
| `demo_dat1.hex` | Different random hex data used as replacement content |

The generated `demo.v` module has `numrports` synchronous read ports and one synchronous write port [icebram/makedemo.py:11-28]().

### BRAM Swap Step

The critical step in [icebram/rundemo.sh:8]() is:

```
./icebram -v demo_dat0.hex demo_dat1.hex < demo.asc > demo_new.asc
```

`icebram` scans the `.asc` bitstream for the CRAM encoding of `demo_dat0.hex`, then replaces all matched BRAM banks with the content of `demo_dat1.hex`. The `-v` flag enables verbose output. The resulting `demo_new.asc` is a valid bitstream identical to `demo.asc` in all routing and configuration bits, with only BRAM initialization data changed.

### Simulation Verification

The testbench `demo_tb.v` [icebram/makedemo.py:30-63]() loads `demo_dat1.hex` into a reference memory array `refmem` and compares it against the outputs of the `demo` module instantiated from `demo_new.v`. The simulation:

1. Waits 10 clock cycles for initialization.
2. Steps through all `bram_depth` addresses in increments of `numrports`.
3. On each step, drives `addr` and checks all read port outputs against `refmem`.
4. Reports an error count; prints `All tests OK.` on success.

This confirms that `icebram` correctly replaced all BRAM initialization content and that `icebox_vlog` correctly reconstructed the Verilog netlist from the modified `.asc`.

### Files Summary

| File | Role |
|---|---|
| [examples/up5k_rgb/rgb.v]() | Top-level design: `SB_HFOSC`, counter, PWM, `SB_RGBA_DRV` |
| [examples/up5k_rgb/rgb.pcf]() | Pin assignments and frequency constraint |
| [icebram/rundemo.sh]() | End-to-end BRAM replacement and verification script |
| [icebram/makedemo.py]() | Generator for random BRAM test design and testbench |

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [config.mk](config.mk)
- [icebox/Makefile](icebox/Makefile)
- [icebram/Makefile](icebram/Makefile)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepack/Makefile](icepack/Makefile)
- [icepll/Makefile](icepll/Makefile)
- [iceprog/Makefile](iceprog/Makefile)
- [iceprog/iceprog.c](iceprog/iceprog.c)
- [iceprog/mpsse.c](iceprog/mpsse.c)
- [iceprog/mpsse.h](iceprog/mpsse.h)

</details>



This page documents how the IceStorm repository is compiled and installed: the shared `config.mk` configuration file, the top-level `Makefile` delegation model, per-tool Makefiles, the chipdb generation targets, the `icebox` install target's Python import rewriting, and the `libftdi` dependency detection in `iceprog`. For information about what the individual tools do at runtime, see the tool-specific pages (e.g., [icepack and iceunpack](#2.1), [iceprog](#2.4), [icebox Python Library](#2.2)).

---

## Configuration Variables (`config.mk`)

All build configuration is centralized in [config.mk:1-44](). Every per-tool Makefile begins with `include ../config.mk`.

| Variable | Default | Purpose |
|---|---|---|
| `PREFIX` | `/usr/local` | Installation root; binaries go to `$(PREFIX)/bin`, data to `$(PREFIX)/share/...` |
| `DESTDIR` | _(empty)_ | Staging directory prefix, prepended to all install paths |
| `PROGRAM_PREFIX` | _(empty)_ | String prepended to all installed binary and data names |
| `CXX` | `clang++` | C++ compiler used for all C++ tools |
| `CC` | `clang` | C compiler used for `iceprog` |
| `PKG_CONFIG` | `pkg-config` | Used by `iceprog` to locate `libftdi` |
| `PYTHON3` | `python3` | Python interpreter for `icebox` scripts and chipdb generation |
| `DEBUG` | `0` | Set to `1` to build with `-ggdb` and `-O0` instead of `-O2` |
| `ICEPROG` | `1` | Set to `0` to exclude `iceprog` from the build (useful when `libftdi` is unavailable) |
| `C_STD` | `c99` | C language standard passed to `$(CC)` |
| `CXX_STD` | `c++11` | C++ language standard passed to `$(CXX)` |
| `CHIPDB_SUBDIR` | `$(PROGRAM_PREFIX)icebox` | Subdirectory under `$(PREFIX)/share/` where chipdb files are installed |
| `STATIC` | _(unset)_ | Set to `1` to add `-static` to `LDFLAGS` |
| `MXE` | _(unset)_ | Set to `1` to cross-compile for Windows using the MXE toolchain |
| `EMCC` | _(unset)_ | Set to `1` to build WebAssembly output via Emscripten (`emcc`) |

The `DEBUG` flag controls compiler flags:

- `DEBUG=0` (default): `OPT_LEVEL=2`, no debug symbols
- `DEBUG=1`: `OPT_LEVEL=0`, `DBG_LEVEL=-ggdb`

These feed into `CFLAGS` and `CXXFLAGS` via [config.mk:22-23]():

```
CFLAGS  += -MD -MP -O$(OPT_LEVEL) $(DBG_LEVEL) -Wall -std=$(C_STD) -I$(PREFIX)/include
CXXFLAGS += -MD -MP -O$(OPT_LEVEL) $(DBG_LEVEL) -Wall -std=$(CXX_STD) -I$(PREFIX)/include
```

The `-MD -MP` flags generate `.d` dependency files, which each per-tool Makefile includes with `-include *.d`.

Sources: [config.mk:1-44]()

---

## Top-Level Makefile Structure

[Makefile:1-25]() defines the set of subdirectories to build and delegates all targets to them.

**Subdirectory list:**

```
SUBDIRS := icebox icepack icemulti icepll icebram icetime
```

`iceprog` is conditionally appended [Makefile:4-6]():

```make
ifeq ($(ICEPROG),1)
SUBDIRS += iceprog
endif
```

**Target delegation:**

The `all`, `clean`, `install`, and `uninstall` targets each loop over `$(SUBDIRS)` and invoke `$(MAKE) -C <dir> <target>`. The `all` target uses pattern rules with the `.all` suffix for parallel make compatibility.

```mermaid
graph TD
    TL["Makefile (top-level)"]
    TL -->|"make -C icebox"| MB["icebox/Makefile"]
    TL -->|"make -C icepack"| MC["icepack/Makefile"]
    TL -->|"make -C icemulti"| MD["icemulti/Makefile"]
    TL -->|"make -C icepll"| ME["icepll/Makefile"]
    TL -->|"make -C icebram"| MF["icebram/Makefile"]
    TL -->|"make -C icetime"| MG["icetime/Makefile"]
    TL -->|"make -C iceprog\n(if ICEPROG=1)"| MH["iceprog/Makefile"]
    CM["config.mk"] -->|"include ../config.mk"| MB
    CM -->|"include ../config.mk"| MC
    CM -->|"include ../config.mk"| MD
    CM -->|"include ../config.mk"| ME
    CM -->|"include ../config.mk"| MF
    CM -->|"include ../config.mk"| MG
    CM -->|"include ../config.mk"| MH
```

Sources: [Makefile:1-25](), [config.mk:1-44]()

**Windows binary distribution target:**

`make mxebin` [Makefile:17-22]() performs a clean MXE cross-compile (`MXE=1`) and then collects all `.exe` files plus the icebox chipdb `.txt` files into an `icestorm-win32/` directory, zipped as `icestorm-win32.zip`.

---

## Per-Tool Makefiles

All C/C++ tool Makefiles follow the same pattern. The table below summarizes the key aspects of each.

| Tool | Makefile | Source(s) | Output binary |
|---|---|---|---|
| `icepack`/`iceunpack` | [icepack/Makefile]() | `icepack.o` | `$(PROGRAM_PREFIX)icepack$(EXE)`; `iceunpack` is a symlink |
| `icemulti` | [icemulti/Makefile]() | `icemulti.o` | `$(PROGRAM_PREFIX)icemulti$(EXE)` |
| `icepll` | [icepll/Makefile]() | `icepll.o` | `$(PROGRAM_PREFIX)icepll$(EXE)` |
| `icebram` | [icebram/Makefile]() | `icebram.o` | `$(PROGRAM_PREFIX)icebram$(EXE)` |
| `iceprog` | [iceprog/Makefile]() | `iceprog.o mpsse.o` | `$(PROGRAM_PREFIX)iceprog$(EXE)` |

Each tool's Makefile:
1. Includes `../config.mk`.
2. Defines an `all` target that compiles and links.
3. Defines `install` (copies binary to `$(DESTDIR)$(PREFIX)/bin/`), `uninstall`, and `clean`.
4. Includes generated `.d` dependency files via `-include *.d`.

### `icepack` / `iceunpack`

`iceunpack` is not a separate binary. On non-Windows platforms, it is a symlink to `icepack` [icepack/Makefile:13-14]():

```make
$(PROGRAM_PREFIX)iceunpack$(EXE): $(PROGRAM_PREFIX)icepack$(EXE)
    ln -sf $(PROGRAM_PREFIX)icepack$(EXE) $(PROGRAM_PREFIX)iceunpack$(EXE)
```

On Windows (`$(EXE) = .exe`), the `$(PROGRAM_PREFIX)iceunpack.exe` target is a no-op [icepack/Makefile:16-17]() — `icepack -u` is used instead.

The `install` target likewise creates the symlink in the destination bin directory [icepack/Makefile:19-22]().

Sources: [icepack/Makefile:1-37]()

---

## `iceprog` and `libftdi` Detection

`iceprog` requires the `libftdi` library (either `libftdi1` or the older `libftdi`). The Makefile detects the available version using `pkg-config` at build time rather than at configure time [iceprog/Makefile:3-10]():

```make
LDLIBS += $(shell for pkg in libftdi1 libftdi; do \
    $(PKG_CONFIG) --silence-errors --libs $$pkg && exit; \
done; echo -lftdi; )
CFLAGS += $(shell for pkg in libftdi1 libftdi; do \
    $(PKG_CONFIG) --silence-errors --cflags $$pkg && exit; \
done; )
```

The loop tries `libftdi1` first (the newer C library), then `libftdi`, and falls back to `-lftdi` if neither is found via `pkg-config`. The same probing logic is applied to both `LDLIBS` and `CFLAGS`, and is repeated for static builds with `--static`.

To skip building `iceprog` entirely (e.g., on systems without any `libftdi` variant), pass `ICEPROG=0` to the top-level make invocation.

```mermaid
flowchart TD
    A["make (top-level)"]
    B{"ICEPROG=1?"}
    A --> B
    B -- "yes (default)" --> C["iceprog/Makefile"]
    B -- "no" --> D["iceprog skipped"]
    C --> E["pkg-config probe loop"]
    E --> F{"libftdi1 found?"}
    F -- "yes" --> G["Use libftdi1 flags"]
    F -- "no" --> H{"libftdi found?"}
    H -- "yes" --> I["Use libftdi flags"]
    H -- "no" --> J["Fallback: -lftdi"]
    G --> K["Link iceprog.o + mpsse.o"]
    I --> K
    J --> K
```

Sources: [iceprog/Makefile:1-32](), [Makefile:3-6]()

---

## `icebox` Makefile: chipdb Generation and Install

The `icebox/Makefile` [icebox/Makefile:1-108]() is more complex than the C/C++ tool Makefiles. It has two distinct responsibilities: generating the chipdb files and installing all Python scripts with rewritten imports.

### chipdb Generation

The `all` target generates six chipdb files by invoking `icebox_chipdb.py` with a device flag [icebox/Makefile:9-34]():

| Target file | Command flag | Device |
|---|---|---|
| `chipdb-384.txt` | `-3` | iCE40 LP/HX 384 |
| `chipdb-1k.txt` | _(none)_ | iCE40 LP/HX 1K |
| `chipdb-8k.txt` | `-8` | iCE40 LP/HX 8K |
| `chipdb-5k.txt` | `-5` | iCE40 UP 5K |
| `chipdb-u4k.txt` | `-u` | iCE40 UltraLite 4K |
| `chipdb-lm4k.txt` | `-4` | iCE40 LM 4K |

Each rule follows the same pattern — generate to a `.new` staging file, then atomically rename [icebox/Makefile:11-13]():

```make
chipdb-1k.txt: icebox.py iceboxdb.py icebox_chipdb.py
    $(PYTHON3) icebox_chipdb.py > chipdb-1k.new
    mv chipdb-1k.new chipdb-1k.txt
```

The chipdb files are listed as prerequisites for `install`, so they are built first if missing.

Sources: [icebox/Makefile:9-41]()

### Install Target and Python Import Rewriting

Because `icebox.py` and `iceboxdb.py` are Python library files that may be installed with a custom `PROGRAM_PREFIX`, their `import` statements must be rewritten at install time to use the prefixed module names. This is done with `sed` immediately after copying [icebox/Makefile:44-86]().

**macOS compatibility:** `sed -i` requires an explicit backup suffix on macOS. The Makefile detects the OS and sets `SED_I` accordingly [icebox/Makefile:3-7]():

```make
ifneq ($(shell uname -s),Darwin)
  SED_I = sed -i
else
  SED_I = sed -i ''
endif
```

**Naming rules for installed scripts:**

The library modules use `$(subst -,_,$(PROGRAM_PREFIX))` (hyphens replaced by underscores, since Python identifiers cannot contain hyphens). The executable scripts use the raw `$(PROGRAM_PREFIX)`.

| Source file | Installed as |
|---|---|
| `icebox.py` | `$(subst -,_,$(PROGRAM_PREFIX))icebox.py` |
| `iceboxdb.py` | `$(subst -,_,$(PROGRAM_PREFIX))iceboxdb.py` |
| `icebox_chipdb.py` | `$(PROGRAM_PREFIX)icebox_chipdb$(PY_EXE)` |
| `icebox_diff.py` | `$(PROGRAM_PREFIX)icebox_diff$(PY_EXE)` |
| `icebox_explain.py` | `$(PROGRAM_PREFIX)icebox_explain$(PY_EXE)` |
| `icebox_asc2hlc.py` | `$(PROGRAM_PREFIX)icebox_asc2hlc$(PY_EXE)` |
| `icebox_hlc2asc.py` | `$(PROGRAM_PREFIX)icebox_hlc2asc$(PY_EXE)` |
| `icebox_colbuf.py` | `$(PROGRAM_PREFIX)icebox_colbuf$(PY_EXE)` |
| `icebox_html.py` | `$(PROGRAM_PREFIX)icebox_html$(PY_EXE)` |
| `icebox_maps.py` | `$(PROGRAM_PREFIX)icebox_maps$(PY_EXE)` |
| `icebox_vlog.py` | `$(PROGRAM_PREFIX)icebox_vlog$(PY_EXE)` |
| `icebox_stat.py` | `$(PROGRAM_PREFIX)icebox_stat$(PY_EXE)` |

**Sed rewrites applied per script:**

The following diagram maps each installed file to the `sed` substitutions applied to it:

```mermaid
graph LR
    subgraph "icebox.py (installed as PREFIX_icebox.py)"
        A1["import iceboxdb\n→ import PREFIX_iceboxdb as iceboxdb"]
    end
    subgraph "icebox_chipdb.py / icebox_diff.py / etc."
        B1["import icebox\n→ import PREFIX_icebox as icebox"]
        B2["from icebox ...\n→ from PREFIX_icebox ..."]
    end
    subgraph "icebox_vlog.py (additional rewrite)"
        C1["import icebox → PREFIX_icebox"]
        C2["from icebox → from PREFIX_icebox"]
        C3["/usr/local/share/icebox\n→ PREFIX/share/PROGRAM_PREFIX_icebox"]
    end
```

The chipdb path rewrite in `icebox_vlog.py` [icebox/Makefile:83]() is critical: the script has a hardcoded fallback path `/usr/local/share/icebox` for locating chipdb files, which is replaced at install time with the actual `$(PREFIX)/share/$(PROGRAM_PREFIX)icebox` path.

**chipdb install path:**

All six chipdb `.txt` files are installed to `$(DESTDIR)$(PREFIX)/share/$(PROGRAM_PREFIX)icebox/` [icebox/Makefile:45-52]().

Sources: [icebox/Makefile:1-108]()

---

## Special Build Modes

### MXE Cross-Compilation (`MXE=1`)

[config.mk:28-33]() activates Windows cross-compilation:

- `EXE = .exe`
- `CXX` and `CC` are set to the MXE MinGW GCC wrapper
- `PKG_CONFIG` is set to the MXE pkg-config

`make mxebin` at the top level runs this mode and packages the output [Makefile:17-22]().

### Emscripten / WebAssembly (`EMCC=1`)

[config.mk:35-42]() activates WebAssembly output:

- `EXE = .js`
- `CC = emcc`, `CXX = emcc`
- `PREFIX = /`
- `LDFLAGS` includes memory and optimization flags
- `SUBDIRS` is overridden to exclude `iceprog` and `icetime` (hardware-dependent or timing-sensitive tools)

### Static Linking (`STATIC=1`)

Supported by `icepack`, `icemulti`, `icepll`, `icebram`, and `iceprog` Makefiles. Sets `-static` in `LDFLAGS`. For `iceprog`, also passes `--static` to `pkg-config` when querying `libftdi` flags [iceprog/Makefile:3-6]().

Sources: [config.mk:28-44](), [iceprog/Makefile:3-10]()

---

## Build and Install Flow Summary

```mermaid
flowchart TD
    CM["config.mk"]
    CM --> TL["Makefile"]

    TL -->|"all"| IB["icebox/Makefile\nall: chipdb-*.txt"]
    TL -->|"all"| IP["icepack/Makefile\nall: icepack + iceunpack symlink"]
    TL -->|"all"| IM["icemulti/Makefile\nall: icemulti"]
    TL -->|"all"| IL["icepll/Makefile\nall: icepll"]
    TL -->|"all"| IG["icebram/Makefile\nall: icebram"]
    TL -->|"all"| IT["icetime/Makefile\nall: icetime"]
    TL -->|"all (ICEPROG=1)"| IPR["iceprog/Makefile\nall: iceprog (needs libftdi)"]

    IB -->|"install"| SI1["PREFIX/share/PROGRAM_PREFIX_icebox/\nchipdb-*.txt"]
    IB -->|"install + sed rewrite"| SI2["PREFIX/bin/\nPREFIX_icebox.py\nPREFIX_iceboxdb.py\nPREFIX_icebox_*.py"]
    IP -->|"install"| SI3["PREFIX/bin/\nicepack + iceunpack symlink"]
    IM -->|"install"| SI4["PREFIX/bin/icemulti"]
    IL -->|"install"| SI5["PREFIX/bin/icepll"]
    IG -->|"install"| SI6["PREFIX/bin/icebram"]
    IT -->|"install"| SI7["PREFIX/bin/icetime"]
    IPR -->|"install"| SI8["PREFIX/bin/iceprog"]
```

Sources: [Makefile:1-25](), [icebox/Makefile:44-86](), [icepack/Makefile:19-22](), [icemulti/Makefile:13-14](), [icepll/Makefile:13-14](), [icebram/Makefile:15-17](), [iceprog/Makefile:17-19]()