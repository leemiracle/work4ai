<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · page 1 Overview · fetched 2026-11-16 -->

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

