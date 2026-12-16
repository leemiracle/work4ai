# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



This page describes what ME Analyzer is, what problem it solves, and how its components relate to each other. It is the starting point for all other documentation in this wiki.

- For the full firmware family taxonomy and version ranges, see [Supported Firmware Families](#1.1).
- For installation and first-run instructions, see [Getting Started](#1.2).
- For a deep-dive on the database file, see [Firmware Database (MEA.dat)](#2).
- For the main script internals, see [Main Script (MEA.py)](#3).

---

## What ME Analyzer Does

ME Analyzer is a single-script Python tool that parses, identifies, and optionally unpacks Intel Engine, Intel Graphics, and Independent (IUP) firmware images. Given one or more binary firmware files, it:

1. Identifies the firmware family, version, SKU, platform, release type, and health status by matching against a bundled signature database (`MEA.dat`).
2. Parses internal binary structures (Flash Partition Table, Boot Partition Descriptor Table, CSE Layout Table, CSE File Table, Virtual File System) to extract structural metadata.
3. Reports any firmware not present in the database, enabling community-driven firmware repository contributions.
4. Optionally unpacks CSE, GSC, and IUP firmware payloads to disk.
5. Outputs results to the console and, optionally, to HTML or JSON report files.

The tool is contained entirely within `MEA.py`, which reads three supporting data files (`MEA.dat`, `Huffman.dat`, `FileTable.dat`) at runtime.

Sources: [README.md:14-47](), [MEA.py:1-10]()

---

## Repository Layout

The repository contains exactly seven files. Every file has a distinct role.

| File | Role |
|---|---|
| `MEA.py` | Main analysis script. All logic lives here. |
| `MEA.dat` | Firmware identity database. One line per known firmware image. |
| `Huffman.dat` | Huffman decompression tables for CSE payload unpacking. |
| `FileTable.dat` | CSE File Table (FTBL/EFST) structure data for VFS resolution. |
| `Changelog.txt` | Per-revision history of database additions and code changes. |
| `README.md` | User-facing usage documentation. |
| `LICENSE` | BSD-style license terms. |

Sources: [README.md:132-148](), [MEA.py:1-10](), [MEA.dat:1-3](), [Changelog.txt:1-10]()

---

## Component Relationships

The following diagram shows every file and its runtime relationship to `MEA.py`.

**Diagram: Repository components and runtime data flow**

```mermaid
graph TD
    User["User\n(file or directory input)"]
    MEApy["MEA.py\n(main script)"]
    MEAdat["MEA.dat\n(identity database)"]
    Huffman["Huffman.dat\n(decompression tables)"]
    FileTable["FileTable.dat\n(CSE file structure data)"]
    Console["Console output\n(colorama colored text)"]
    HTML["HTML report\n(-html flag)"]
    JSON["JSON report\n(-json flag)"]
    Unpacked["Unpacked firmware files\n(-unp86 flag)"]
    DBName["DB name file\n(-pdb / -dbn flags)"]

    User -->|"firmware binary"| MEApy
    MEAdat -->|"firmware signatures and metadata"| MEApy
    Huffman -->|"decompression support"| MEApy
    FileTable -->|"CSE file layout data"| MEApy
    MEApy --> Console
    MEApy --> HTML
    MEApy --> JSON
    MEApy --> Unpacked
    MEApy --> DBName
```

Sources: [MEA.py:78-96](), [README.md:100-127]()

---

## Key Code Entities

The script is self-contained. The table below maps the major logical responsibilities to their corresponding code entities in `MEA.py`.

| Responsibility | Code Entity | Location |
|---|---|---|
| Command-line argument parsing | `MEA_Param` class | [MEA.py:105-156]() |
| Flash Partition Table header (v2.0) | `FPT_Header` ctypes struct | [MEA.py:193-233]() |
| Flash Partition Table header (v2.1) | `FPT_Header_21` ctypes struct | [MEA.py:235-284]() |
| FPT partition entry | `FPT_Entry` ctypes struct | [MEA.py:298-356]() |
| CSE Layout Table (IFWI 1.6/2.0) | `CSE_Layout_Table_16` ctypes struct | [MEA.py:507-554]() |
| CSE Layout Table (IFWI 1.7) | `CSE_Layout_Table_17` ctypes struct | [MEA.py:556-...]() |
| GSC Firmware Image Info | `GSC_Info_FWI` ctypes struct | [MEA.py:358-408]() |
| GSC Independent Update Partition Info | `GSC_Info_IUP` ctypes struct | [MEA.py:410-431]() |
| GSC Option ROM Image Header | `GSC_OROM_Header` ctypes struct | [MEA.py:433-464]() |
| GSC Option ROM PCI Data | `GSC_OROM_PCI_Data` ctypes struct | [MEA.py:466-505]() |
| Threaded result wrapper | `Thread_With_Result` class | [MEA.py:159-167]() |
| Help text / flag list | `mea_help()` function | [MEA.py:78-102]() |

Sources: [MEA.py:105-156](), [MEA.py:159-554]()

---

## Firmware Identification Pipeline

When a firmware file is submitted, `MEA.py` passes it through a sequence of stages. The database lookup happens first; structural parsing follows.

**Diagram: Firmware analysis pipeline (stage names mapped to structures)**

```mermaid
flowchart TD
    Input["Firmware binary file"]
    Detect["Family detection\nquery MEA.dat keys"]
    Known{"Known\nin MEA.dat?"}
    Flag["Flag as new/unknown\nfor community reporting"]
    Parse["Structural parsing"]
    FPT["FPT_Header /\nFPT_Header_21\n+ FPT_Entry array"]
    BPDT["BPDT / IFWI\n(Boot Partition Descriptor Table)"]
    LT["CSE_Layout_Table_16\nor CSE_Layout_Table_17"]
    FTBL["CSE File Table\nFTBL / EFST\n(via FileTable.dat)"]
    VFS["CSE Virtual File System\n(VFS)"]
    OROM["GSC_OROM_Header\n+ GSC_OROM_PCI_Data"]
    Meta["Metadata extraction\nFamily, Version, SKU, Date,\nPlatform, Release, SVN, VCN,\nSize, Health, RSA Sig, Checksum"]
    Unpack["Unpacked files\n(only with -unp86)"]

    Input --> Detect
    Detect --> Known
    Known -->|"No"| Flag
    Known -->|"Yes"| Parse
    Parse --> FPT
    Parse --> BPDT
    FPT --> LT
    BPDT --> LT
    LT --> FTBL
    FTBL --> VFS
    VFS -->|"-unp86"| Unpack
    Parse --> OROM
    OROM -->|"-unp86"| Unpack
    Parse --> Meta
```

Sources: [MEA.py:193-554](), [README.md:38-46]()

---

## The Three Data Files

All three `.dat` files must be present for full functionality. The table below summarizes their individual roles.

| File | Content | Used For |
|---|---|---|
| `MEA.dat` | One unique key per known firmware image, encoding family, version, SKU, release, SVN, VCN, RSA signature, and checksum data | Firmware identification and flagging of unknown images |
| `Huffman.dat` | Huffman code tables | Lossless decompression of CSE firmware payloads during `-unp86` unpacking |
| `FileTable.dat` | CSE File Table (FTBL/EFST) structure data | Resolving files within the CSE Virtual File System during unpacking |

A missing `MEA.dat` prevents any firmware identification. Missing `Huffman.dat` or `FileTable.dat` prevents firmware unpacking (`-unp86`) but does not block identification and metadata extraction.

For detailed documentation on each file, see [Supporting Data Files](#4), [Huffman.dat](#4.1), and [FileTable.dat](#4.2).

Sources: [MEA.dat:1-3](), [README.md:132-134]()

---

## Supported Firmware Families (Summary)

ME Analyzer covers three top-level categories of Intel firmware.

**Diagram: Firmware family taxonomy**

```mermaid
graph TD
    MEA["ME Analyzer\n(MEA.py)"]

    MEA --> Engine["Engine Firmware"]
    MEA --> Graphics["Graphics Firmware"]
    MEA --> IUP["Independent Firmware (IUP)"]

    Engine --> CSME["CSME\n(CS Management Engine)\nv2 through v15"]
    Engine --> CSTXE["CS TXE\n(CS Trusted Execution Engine)\nv0 through v4"]
    Engine --> CSSPS["CS SPS\n(CS Server Platform Services)\nv1 through v5\nvariants: BA, HA, ME, PU"]

    Graphics --> GSC["GSC\n(Graphics System Controller)\nv100, platform: DG1"]

    IUP --> PMC["PMC\n(Power Management Controller)\nAPL, BXT, GLK, CNP, ICP,\nLKF, JSP, CMP, TGP, MCC, DG1"]
    IUP --> PCHC["PCHC\n(PCH Configuration)\nICP, LKF, JSP, CMP, TGP, MCC"]
    IUP --> PHY["PHY\n(USB Type C Physical)\nICP, LKF, CMP, TGP, DG1"]
    IUP --> OROM["OROM\n(Graphics Option ROM)\nDG1"]
```

The full version and platform matrix is documented in [Supported Firmware Families](#1.1).

Sources: [README.md:16-97](), [MEA.dat:1-6](), [Changelog.txt:1-10]()

---

## Output Modes

ME Analyzer always writes to the console. Additional output modes are opt-in via flags passed to `MEA_Param`.

| Output | Flag | `MEA_Param` attribute |
|---|---|---|
| Console (colored) | always active | — |
| HTML report file | `-html` | `write_html` |
| JSON report file | `-json` | `write_json` |
| Unpacked firmware files | `-unp86` | `cse_unpack` |
| DB name written to file | `-pdb` | `db_print_new` |
| Input file renamed to DB name | `-dbn` | `give_db_name` |

For a full description of all flags and output formats, see [Command-Line Reference](#3.1) and [Output Formats](#5).

Sources: [MEA.py:105-156](), [MEA.py:78-96]()

---

## Message Severity Levels

During analysis, `MEA.py` uses colored console text to communicate the significance of messages. Colors are produced via the `colorama` library.

| Color variable | Meaning |
|---|---|
| `col_y` (yellow) | Notes — informational, no action required |
| `col_g` (green) | Notes — informational, positive status |
| `col_m` (magenta) | Warnings — possible problems, system instability risk |
| `col_r` (red) | Errors — unexpected or problematic conditions |
| `col_c` (cyan) | Status messages (e.g., frozen runtime) |
| `col_e` | Reset — returns terminal to default color |

Sources: [MEA.py:60-68](), [README.md:129-131]()

---

# Page: Supported Firmware Families

# Supported Firmware Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.dat](MEA.dat)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the complete taxonomy of Intel firmware families that ME Analyzer recognizes: their version ranges, platform variants, SKU codes, and how each family is represented inside `MEA.dat`. It is the authoritative reference for understanding *which* firmware is supported and *how* that firmware is labeled in the database.

For how `MEA.dat` is queried at runtime to identify a firmware image, see [Firmware Database (MEA.dat)](#2). For the structural parsing pipeline applied after family identification, see [Firmware Analysis Pipeline](#3.2).

---

## Family Taxonomy

ME Analyzer organizes supported firmware into three top-level categories: **Engine**, **Graphics**, and **Independent (IUP)**.

**Figure 1: High-Level Firmware Family Taxonomy**

```mermaid
graph TD
    MEApy["MEA.py"]
    MEAdat["MEA.dat"]

    MEApy -->|"reads"| MEAdat

    MEAdat --> Engine["Engine Firmware"]
    MEAdat --> Graphics["Graphics Firmware"]
    MEAdat --> IUP["Independent Firmware (IUP)"]

    Engine --> CSME["\"Converged Security Management Engine\"\nCSME / ME\nv2 - v15"]
    Engine --> CSTXE["\"Converged Security Trusted Execution Engine\"\n(CS)TXE\nv0 - v4"]
    Engine --> CSSPS["\"Converged Security Server Platform Services\"\n(CS)SPS\nv1 - v5"]

    Graphics --> GSC["\"Graphics System Controller\"\nGSC\nv100"]

    IUP --> PMC["PMC\nPower Management Controller"]
    IUP --> PCHC["PCHC\nPlatform Controller Hub Configuration"]
    IUP --> PHY["PHY\nUSB Type-C Physical"]
    IUP --> OROM["OROM\nGraphics Option ROM"]
```

Sources: [README.md:16-36](), [MEA.dat:1-4]()

---

## Full Version and Platform Coverage Matrix

The following table is the canonical reference for every supported version and platform across all families. Any family or version not listed here is unsupported.

| **(CS)ME** | **(CS)TXE** | **(CS)SPS** | **GSC** | **PMC** | **PCHC** | **PHY** | **OROM** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 2 | 0 | 1 | 100 | APL | ICP | ICP | DG1 |
| 3 | 1 | 2 | — | BXT | LKF | LKF | — |
| 4 | 2 | 3 | — | GLK | JSP | CMP | — |
| 5 | 3 | 4 (BA, HA, PU) | — | CNP | CMP | TGP | — |
| 6 | 4 | 5 (ME) | — | ICP | TGP | DG1 | — |
| 7 | — | — | — | LKF | MCC | — | — |
| 8 | — | — | — | JSP | — | — | — |
| 9 | — | — | — | CMP | — | — | — |
| 10 | — | — | — | TGP | — | — | — |
| 11 | — | — | — | MCC | — | — | — |
| 12 | — | — | — | DG1 | — | — | — |
| 13 (0, 30, 50) | — | — | — | — | — | — | — |
| 14 (0, 1, 5) | — | — | — | — | — | — | — |
| 15 (0, 40) | — | — | — | — | — | — | — |

Sources: [README.md:81-96]()

---

## Engine Firmware

### (CS)ME — Management Engine

The Management Engine is the primary and most extensively covered family. Versions **2–10** use an older firmware architecture and are labeled simply "ME". Versions **11–15** adopt the CSE (Converged Security Engine) architecture and are labeled "CSME". CSE introduces structured layouts (FPT, BPDT, VFS) that ME Analyzer can fully parse and unpack.

CSME 13 and 14 each contain distinct sub-version branches targeting different platform segments:

| Major | Sub-versions in MEA.dat | Notes |
|:---|:---|:---|
| 2–10 | — | Legacy ME, pre-CSE architecture |
| 11 | 11.0, 11.5, 11.6, 11.7, 11.8, 11.10, 11.11, 11.12, 11.20, 11.21, 11.22 | First CSE generation |
| 12 | — | |
| 13 | 13.0, 13.30, 13.50 | Three distinct platform branches |
| 14 | 14.0, 14.1, 14.5 | Three distinct platform branches |
| 15 | 15.0, 15.40 | 15.40 is server (`SVR`) only |

Sources: [MEA.dat:4-875](), [README.md:18-20]()

**SKU codes** embedded in (CS)ME entry keys:

| Code | Meaning | Example version(s) |
|:---|:---|:---|
| `CON` | Consumer | 11.x, 12.x, 13.x, 14.x, 15.0 |
| `COR` | Corporate | 11.x, 12.x, 13.x, 14.x, 15.0 |
| `SLM` | Slim / Slim Enterprise | 11.x, 12.x, 13.x, 14.x |
| `CHR` | Chromebook | 13.50, 14.0 |
| `LIT` | Lite (IoT/embedded) | 13.30 only |
| `SVR` | Server | 15.40 only |

**Platform codes** embedded in (CS)ME entry keys:

| Code | Meaning |
|:---|:---|
| `H` | High-end (desktop / workstation) |
| `LP` | Low Power (mobile) |
| `N` | Nano / Netbook (13.50 only) |
| `V` | vPro / Virtualization (14.5 only) |

Sources: [MEA.dat:6-197](), [MEA.dat:199-464]()

---

### (CS)TXE — Trusted Execution Engine

TXE targets low-power tablet and embedded platforms. Versions **0–2** are labeled "(legacy) TXE"; versions **3–4** are "CSTXE".

| Version Range | Designation |
|:---:|:---|
| 0–2 | TXE (legacy) |
| 3–4 | CSTXE |

Sources: [README.md:21-23]()

---

### (CS)SPS — Server Platform Services

SPS firmware runs on Intel server platforms. Versions **1–3** are legacy SPS; versions **4–5** are CSSPS. CSSPS 4 ships in multiple variants representing distinct roles within the server baseboard management controller subsystem.

| Version | Designation | Variants |
|:---:|:---|:---|
| 1–3 | SPS (legacy) | — |
| 4 | CSSPS | `BA`, `HA`, `PU` |
| 5 | CSSPS | `ME` |

Sources: [README.md:24-26]()

---

## Graphics Firmware

### GSC — Graphics System Controller

GSC firmware targets Intel discrete graphics cards. ME Analyzer supports GSC version **100** for the **DG1** (Intel Iris Xe MAX) platform. GSC firmware uses the same CSE-derived structures (FPT, BPDT, VFS) as CSME and also includes a GSC OROM-PCIR branch containing VBT/EFI content.

| Version | Platform |
|:---:|:---:|
| 100 | DG1 |

Sources: [README.md:27-28]()

---

## Independent Firmware (IUP)

IUP (Independent Update Package) units are small standalone firmware images embedded within CSE or GSC firmware regions. Each can be updated independently. ME Analyzer supports four IUP families.

### PMC — Power Management Controller

PMC firmware manages hardware power states. Supported platforms span multiple SoC/PCH generations:

| Code | Codename |
|:---|:---|
| `APL` | Apollo Lake |
| `BXT` | Broxton |
| `GLK` | Gemini Lake |
| `CNP` | Cannon Point |
| `ICP` | Ice Point |
| `LKF` | Lakefield |
| `JSP` | Jasper Point |
| `CMP` | Comet Point |
| `TGP` | Tiger Point |
| `MCC` | Mule Creek Canyon |
| `DG1` | DG1 (discrete GPU) |

Sources: [README.md:29-30](), [README.md:83-95]()

---

### PCHC — Platform Controller Hub Configuration

PCHC firmware configures the PCH. Supported platforms:

| Code | Codename |
|:---|:---|
| `ICP` | Ice Point |
| `LKF` | Lakefield |
| `JSP` | Jasper Point |
| `CMP` | Comet Point |
| `TGP` | Tiger Point |
| `MCC` | Mule Creek Canyon |

Sources: [README.md:31-32](), [README.md:83-95]()

---

### PHY — USB Type-C Physical

PHY firmware controls USB Type-C physical layer interfaces. Supported platforms:

| Code | Codename |
|:---|:---|
| `ICP` | Ice Point |
| `LKF` | Lakefield |
| `CMP` | Comet Point |
| `TGP` | Tiger Point |
| `DG1` | DG1 (discrete GPU) |

Sources: [README.md:33-34](), [README.md:83-95]()

---

### OROM — Graphics Option ROM

OROM firmware provides a UEFI graphics option ROM. Currently supported only for DG1:

| Code | Codename |
|:---|:---|
| `DG1` | Intel Iris Xe MAX / DG1 |

Sources: [README.md:35-36](), [README.md:83-95]()

---

## MEA.dat Entry Key Format

Each known firmware instance is stored in `MEA.dat` as a single line. `MEA.py` identifies a firmware image by computing its SHA-256 hash and looking it up in this file. The key before the hash encodes all family-relevant metadata.

**Figure 2: Anatomy of a CSME Entry Key in MEA.dat**

```mermaid
flowchart LR
    Raw["15.0.55.2751_CON_H_B_PRD_EXTR_6CCB...84"]

    Raw --> V["version\n15.0.55.2751\n(major.minor.hotfix.build)"]
    Raw --> S["SKU_code\nCON\n(Consumer)"]
    Raw --> P["platform\nH\n(High-end)"]
    Raw --> St["stepping\nB"]
    Raw --> R["release\nPRD\n(Production)"]
    Raw --> T["form\nEXTR\n(Extracted)"]
    Raw --> H["sha256\n6CCB...84"]
```

Sources: [MEA.dat:23]()

Some entries insert an additional `storage` field between `stepping` and `release`. This appears when a firmware image targets a specific storage medium. For example, CSME 13.30 (Lite) ships on both SPI and UFS:

```
13.30.0.1065_LIT_LP_B_SPI_PRD_RGN_64E8CB...
13.30.0.1065_LIT_LP_B_UFS_PRD_RGN_483DEB...
```

CSME 15.40 (Server) also includes the `SPI` storage field:

```
15.40.37.3121_SVR_LP_C_SPI_PRD_EXTR_EE3C76...
```

Sources: [MEA.dat:404-409](), [MEA.dat:6-12]()

Some `EXTR` entries carry a `-Y` or `-N` suffix indicating whether the RSA signature check passed during extraction:

```
14.1.77.2497_COR_H_A_PRD_EXTR-Y_FBAA0A...
14.0.47.1516_COR_H_A_PRD_EXTR-N_511A68...
```

Sources: [MEA.dat:222](), [MEA.dat:294]()

---

## Release and Form Type Codes

These two cross-cutting attributes appear across all firmware families in `MEA.dat` entry keys.

**Release type:**

| Code | Meaning |
|:---|:---|
| `PRD` | Production — retail firmware |
| `PRE` | Pre-Production — engineering sample |

**Firmware form:**

| Code | Meaning |
|:---|:---|
| `RGN` | Region — full SPI flash region image |
| `EXTR` | Extracted — firmware module extracted from a region |

Sources: [README.md:53-56](), [MEA.dat:6-409]()

---

## Family-to-MEA.dat Identifier Mapping

The following diagram bridges the natural language family names to the exact string identifiers used inside `MEA.dat` and parsed by `MEA.py`.

**Figure 3: Family Names to MEA.dat Key Field Values**

```mermaid
graph TD
    subgraph "MEA.dat Section Headers"
        hdr_csme["\"*** Converged Security Management Engine (CSME) ***\""]
        hdr_txe["\"*** (CS) Trusted Execution Engine ((CS)TXE) ***\""]
        hdr_sps["\"*** (CS) Server Platform Services ((CS)SPS) ***\""]
        hdr_gsc["\"*** Graphics System Controller (GSC) ***\""]
        hdr_iup["\"*** IUP: PMC / PCHC / PHY / OROM ***\""]
    end

    subgraph "SKU Codes in CSME Entry Keys"
        sku_CON["CON"]
        sku_COR["COR"]
        sku_SLM["SLM"]
        sku_CHR["CHR"]
        sku_LIT["LIT"]
        sku_SVR["SVR"]
    end

    subgraph "Platform Codes in CSME Entry Keys"
        plat_H["H"]
        plat_LP["LP"]
        plat_N["N"]
        plat_V["V"]
    end

    subgraph "Storage Codes (optional field)"
        stor_SPI["SPI"]
        stor_UFS["UFS"]
    end

    subgraph "Form Codes"
        form_RGN["RGN"]
        form_EXTR["EXTR"]
        form_EXTRy["EXTR-Y"]
        form_EXTRn["EXTR-N"]
    end

    subgraph "MEA.py"
        detection["Family Detection\n(hash lookup)"]
        metadata["Metadata Parsing\n(split on underscore)"]
    end

    hdr_csme --> sku_CON
    hdr_csme --> sku_COR
    hdr_csme --> sku_SLM
    hdr_csme --> sku_CHR
    hdr_csme --> sku_LIT
    hdr_csme --> sku_SVR

    sku_LIT --> stor_SPI
    sku_LIT --> stor_UFS
    sku_SVR --> stor_SPI

    sku_CON --> plat_H
    sku_CON --> plat_LP
    sku_COR --> plat_H
    sku_COR --> plat_LP

    plat_H --> form_RGN
    plat_H --> form_EXTR
    plat_H --> form_EXTRy
    plat_H --> form_EXTRn

    hdr_iup --> detection
    hdr_csme --> detection
    hdr_txe --> detection
    hdr_sps --> detection
    hdr_gsc --> detection
    detection --> metadata
```

Sources: [MEA.dat:1-409](), [README.md:16-47]()

---

This taxonomy and its entry key format are what `MEA.py` relies on during the family detection step. The full detection and parsing pipeline is described in [Firmware Analysis Pipeline](#3.2), and the database structure is covered in [Firmware Database (MEA.dat)](#2).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



This page covers installation requirements, file layout, and how to run ME Analyzer against a firmware file. It also explains how to interpret console output and message severity levels.

For a full description of every command-line flag, see [Command-Line Reference](#3.1). For a detailed explanation of what ME Analyzer does once it has a firmware file open, see [Firmware Analysis Pipeline](#3.2). For background on which firmware families are supported, see [Supported Firmware Families](#1.1).

---

## Prerequisites

### Python Version and OS

ME Analyzer requires **Python 3.7 or later**. The version check occurs immediately at startup before any imports are attempted.

[MEA.py:15-19]()

Supported operating systems are Windows, Linux, and macOS (including BSDs). The OS is detected by inspecting `sys.platform`. Any other platform causes the tool to exit with an error before proceeding.

[MEA.py:22-31]()

| Platform | `sys.platform` value | Console-clear command used |
|---|---|---|
| Windows | `win32` | `cls` |
| Linux | `linux*` | `clear` |
| macOS | `darwin` | `clear` |
| BSDs | contains `bsd` | `clear` |

> **Windows note:** On Windows, `sys.stdout` is reconfigured to UTF-8 encoding at startup to ensure correct Unicode output when redirecting to a file or pipe.

Sources: [MEA.py:15-31]()

---

### Python Dependencies

Three third-party packages are required. All are available on PyPI.

| Package | Purpose |
|---|---|
| `colorama` | Cross-platform colored terminal text |
| `crccheck` | CRC/checksum verification of firmware structures |
| `pltable` | Formatted table rendering for console output |

Install them all with a single command:

```
pip3 install colorama crccheck pltable
```

ME Analyzer checks for these packages with `importlib.util.find_spec` immediately after the Python and OS checks. A missing dependency causes a descriptive error message and a clean exit.

[MEA.py:50-54]()

Sources: [MEA.py:50-58](), [README.md:142-148]()

---

## Required Files

ME Analyzer consists of four files that must all be present in the same working context:

| File | Role |
|---|---|
| `MEA.py` | Main analysis script |
| `MEA.dat` | Firmware identity database (required to run) |
| `Huffman.dat` | Decompression tables for CSE firmware payloads |
| `FileTable.dat` | CSE Virtual File System structure data |

The `.dat` files are loaded at runtime. Without `MEA.dat` the tool cannot identify or classify any firmware. Without `Huffman.dat` and `FileTable.dat` the firmware unpacking pipeline (`-unp86`) will not operate fully.

For in-depth coverage of each data file, see [Supporting Data Files](#4).

The following diagram shows which files feed into `MEA.py` and what each one provides.

**Diagram: File-Level Dependency Map**

```mermaid
graph TD
    MEApy["MEA.py\n(main script)"]
    MEAdat["MEA.dat\n(firmware identity DB)"]
    Huffman["Huffman.dat\n(Huffman decode tables)"]
    FileTable["FileTable.dat\n(FTBL/EFST layout data)"]

    MEAdat -->|"family detection\nvia unique keys"| MEApy
    Huffman -->|"CSE payload\ndecompression"| MEApy
    FileTable -->|"VFS file\nresolution"| MEApy
```

Sources: [README.md:134](), [MEA.py:1-10]()

---

## Running ME Analyzer

### Interactive (drag-and-drop / script input)

Run `MEA.py` directly. It will display a welcome screen and prompt you for one or more file paths. You can type paths or drag firmware files onto the terminal window.

```
python3 MEA.py
```

### Command-line with a single file

Pass the firmware file path directly as the first argument:

```
python3 MEA.py /path/to/firmware.bin
```

### Command-line with flags

Flags follow the file path (or precede it — `MEA_Param` scans the entire argument list):

```
python3 MEA.py /path/to/firmware.bin -skip -exit
```

The `-skip` flag suppresses the welcome screen. The `-exit` flag suppresses the "Press enter to exit" prompt at the end, which is useful for scripting.

### Mass-scan an entire directory

```
python3 MEA.py -mass /path/to/directory
```

`-mass` triggers recursive scanning of all files under the given directory. It also implicitly sets `-skip` so the welcome screen is not shown.

[MEA.py:155-156]()

### Display help

```
python3 MEA.py -?
```

This prints the full usage screen (implemented in the `mea_help` function) and exits.

[MEA.py:78-102]()

Sources: [README.md:100-127](), [MEA.py:78-156]()

---

## Argument Parsing: `MEA_Param`

All command-line flags are parsed by the `MEA_Param` class. It is instantiated once at startup with `sys.argv` (minus the script name) as its input.

**Diagram: `MEA_Param` flag-to-attribute mapping**

```mermaid
graph LR
    subgraph "CLI flags (sys.argv)"
        f1["-skip"]
        f2["-exit"]
        f3["-mass"]
        f4["-unp86"]
        f5["-ver86"]
        f6["-bug86"]
        f7["-dfpt"]
        f8["-html"]
        f9["-json"]
        f10["-pdb"]
        f11["-dbn"]
        f12["-duc"]
        f13["-dcm"]
        f14["-out VALUE"]
    end

    subgraph "MEA_Param attributes"
        a1["skip_intro: bool"]
        a2["skip_pause: bool"]
        a3["mass_scan: bool"]
        a4["cse_unpack: bool"]
        a5["cse_verbose: bool"]
        a6["cse_pause: bool"]
        a7["fpt_disp: bool"]
        a8["write_html: bool"]
        a9["write_json: bool"]
        a10["db_print_new: bool"]
        a11["give_db_name: bool"]
        a12["upd_dis: bool"]
        a13["copy_dis: bool"]
        a14["out_dir: str or None"]
    end

    f1 --> a1
    f2 --> a2
    f3 --> a3
    f4 --> a4
    f5 --> a5
    f6 --> a6
    f7 --> a7
    f8 --> a8
    f9 --> a9
    f10 --> a10
    f11 --> a11
    f12 --> a12
    f13 --> a13
    f14 --> a14
```

[MEA.py:105-156]()

Several flags have side effects on other attributes. When `-mass`, `-pdb`, or `-out` is active, `skip_intro` is automatically set to `True` so that interactive prompts are suppressed.

[MEA.py:155-156]()

Sources: [MEA.py:105-156]()

---

## Startup Sequence

The following diagram shows the exact order in which `MEA.py` initializes before any firmware analysis begins.

**Diagram: `MEA.py` startup sequence**

```mermaid
flowchart TD
    A["Script start"]
    B["Check Python version\n(sys.version_info >= 3.7)"]
    C["Detect OS platform\n(sys.platform)"]
    D["Import standard library modules"]
    E["Check for colorama, crccheck, pltable\n(importlib.util.find_spec)"]
    F["Initialize colorama\nDefine col_r col_c col_b col_g col_y col_m col_e"]
    G["Define ctypes aliases\nchar uint8_t uint16_t uint32_t uint64_t"]
    H["Parse MEA_Param from sys.argv"]
    I["Begin analysis loop"]

    A --> B
    B -->|"fail"| EXIT1["Print error\nsys.exit(1)"]
    B -->|"pass"| C
    C -->|"unsupported OS"| EXIT2["Print error\nsys.exit(1)"]
    C -->|"supported"| D
    D --> E
    E -->|"missing dep"| EXIT3["Print install hint\nsys.exit(1)"]
    E -->|"all present"| F
    F --> G
    G --> H
    H --> I
```

Sources: [MEA.py:1-68](), [MEA.py:105-156]()

---

## Console Output and Message Severity

ME Analyzer always writes its primary output to the console. Colored text indicates the severity of each message. Colors are implemented using `colorama` constants defined at startup.

[MEA.py:62-68]()

| Color constant | `colorama` value | Meaning |
|---|---|---|
| `col_r` | Red + Bright | Error |
| `col_y` | Yellow + Bright | Warning / Note |
| `col_g` | Green + Bright | Positive status / Copyright |
| `col_c` | Cyan + Bright | Informational |
| `col_b` | Blue + Bright | Structural / header labels |
| `col_m` | Magenta + Bright | Warning (possible instability) |
| `col_e` | Reset | End of colored segment |

From the `README.md`:

> **Notes** (yellow/green) provide useful information about a characteristic of this particular firmware.  
> **Warnings** (purple/magenta) notify the user of possible problems that can cause system instability.  
> **Errors** (red) are shown when something unexpected or problematic is encountered.

[README.md:130-131]()

Sources: [MEA.py:62-68](), [README.md:128-131]()

---

## Optional Output Modes

Beyond the always-on console output, ME Analyzer supports several optional output modes controlled by flags.

| Flag | `MEA_Param` attribute | Output produced |
|---|---|---|
| `-html` | `write_html` | HTML report file alongside the analyzed firmware |
| `-json` | `write_json` | JSON report file alongside the analyzed firmware |
| `-unp86` | `cse_unpack` | Unpacked CSE / GSC / IUP firmware files |
| `-pdb` | `db_print_new` | Text file containing the firmware's unique DB name |
| `-dbn` | `give_db_name` | Input file renamed to its unique DB name |
| `-out PATH` | `out_dir` | Redirect all output files to a specific directory |

For a full description of what each output contains, see [Output Formats](#5).

Sources: [MEA.py:107-156](), [README.md:110-127]()

---

# Page: Firmware Database (MEA.dat)

# Firmware Database (MEA.dat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



## Purpose and Scope

`MEA.dat` is the central firmware identity database bundled with ME Analyzer. It holds a record of every known Intel Engine, Graphics, and Independent firmware build. `MEA.py` uses it to:

1. **Identify** a firmware by matching a derived cryptographic key against known entries.
2. **Retrieve** associated metadata (version, SKU, platform, release type, health status).
3. **Flag** any firmware whose key is absent from the database as a candidate for community reporting.

This page documents the on-disk format of `MEA.dat`, the structure of its entry lines, and how `MEA.py` queries it at runtime. For the firmware parsing pipeline that consumes this database, see [Firmware Analysis Pipeline](#3.2). For the two auxiliary data files (`Huffman.dat`, `FileTable.dat`), see [Supporting Data Files](#4).

---

## File Structure

`MEA.dat` is a UTF-8 plain-text file. Three kinds of lines appear in it:

| Line kind | Identification | Role |
|---|---|---|
| File / section header | Starts with `***` | Human-readable label; skipped during lookup |
| Blank line | Empty | Section separator; skipped |
| Firmware entry | Any other non-empty line | Lookup record; one per known firmware build |

### File Header

The first two lines record the database identity and revision:

```
*** ME Analyzer Engine Firmware Repository Database ***
*** Revision r376 (2025-12-22 , 17:33) ***
```

`MEA.py` reads the revision string to check for available database updates. This check can be suppressed with the `-duc` flag, which sets `MEA_Param.upd_dis = True` ([MEA.py:106-156]()).

### Section Organization

Entries are grouped into sections by firmware family, separated by blank lines and section-header comments. Within each section, entries appear in descending version order (newest first), grouped by major·minor version branch.

| Section Header in MEA.dat | Firmware Family | Version Range |
|---|---|---|
| `*** Converged Security Management Engine (CSME) ***` | (CS)ME | v2 – v15 |
| `*** (CS) Trusted Execution Engine ***` | (CS)TXE | v0 – v4 |
| `*** (CS) Server Platform Services ***` | (CS)SPS | v1 – v5 |
| `*** Graphics System Controller (GSC) ***` | GSC | v100 |
| `*** Power Management Controller (PMC) ***` | PMC | APL – DG1 |
| `*** Platform Controller Hub Configuration (PCHC) ***` | PCHC | ICP – MCC |
| `*** USB Type C Physical (PHY) ***` | PHY | ICP – DG1 |
| `*** Graphics Option ROM (OROM) ***` | OROM | DG1 |

Sources: [MEA.dat:1-10]()

---

## Entry Key Anatomy

Each firmware entry is a single `_`-delimited string. The **last 64 characters** are a SHA-256 hash that acts as the lookup key. All preceding fields are human-readable metadata recovered when a match is found.

### Canonical Format

```
{Version}_{SKU}_{Platform}_{Stepping}[_{Interface}]_{Release}_{Type}_{Hash64}
```

The `Interface` field is present only for certain SKU/version combinations (e.g., CSME 13.30.x `LIT` and CSME 15.40.x `SVR`).

### Concrete Examples

```
# Standard 7-field form (no Interface field)
15.0.52.2700_CON_H_B_PRD_EXTR_6CCBF45F1605982D29B9C11873DC05F176DB02179083EC9370EA98C10DBE5684
15.0.52.2700_COR_H_B_PRD_EXTR-Y_F4F38A6BD38216E41E8AB29E53A3CD00E4BFFF350D7AE8ECB86A7B1DE80607BF

# Extended 8-field form (with Interface field)
13.30.0.1065_LIT_LP_B_SPI_PRD_RGN_64E8CBD93CACF6AA64BF12A19B3F16A9777A642F909DA4270C2F34CF4007CE40
13.30.0.1065_LIT_LP_B_UFS_PRD_RGN_483DEBC8BBC02B49648CDD319235E55D10E4573E5516728382747C06756CBA85
```

### Field Reference

| Field | Position | Example Values | Description |
|---|---|---|---|
| `Version` | 1 | `15.0.52.2700`, `12.0.97.3000` | Major.Minor.Hotfix.Build from firmware manifest |
| `SKU` | 2 | `CON`, `COR`, `SVR`, `SLM`, `CHR`, `LIT` | Product variant (see table below) |
| `Platform` | 3 | `H`, `LP`, `N`, `V` | High-power, Low-power, Network/Atom, vPro |
| `Stepping` | 4 | `A`, `B`, `C`, `B0` | Silicon revision letter |
| `Interface` | 5 *(optional)* | `SPI`, `UFS` | Storage interface; only on select SKUs |
| `Release` | 5 or 6 | `PRD`, `PRE` | Production, Pre-Production |
| `Type` | 6 or 7 | `EXTR`, `EXTR-Y`, `EXTR-N`, `RGN` | Image type with optional health suffix |
| `Hash64` | last | 64 hex chars | SHA-256 of the firmware RSA signature (lookup key) |

### SKU Values

| Value | Meaning |
|---|---|
| `CON` | Consumer |
| `COR` | Corporate |
| `SVR` | Server |
| `SLM` | Slim |
| `CHR` | Chromebook |
| `LIT` | Lite (CSME 13.30.x, Gemini Lake / Apollo Lake) |

### Type Field and Health Suffix

The `Type` field identifies the image packaging format. An optional `-Y` / `-N` suffix encodes the firmware's health status as assessed when the entry was catalogued (e.g., whether the production-validity bit in the manifest `Flags` field is set).

| Value | Meaning |
|---|---|
| `EXTR` | Extracted from an IFWI image; health not specifically annotated |
| `EXTR-Y` | Extracted; production-validity confirmed (`Yes`) |
| `EXTR-N` | Extracted; production-validity bit not set (`No`) |
| `RGN` | Full SPI flash region image |

Sources: [MEA.dat:4-465]()

---

## Entry Structure Diagrams

**Diagram: Standard entry field layout (7-field form)**

```mermaid
flowchart LR
    V["Version\n15.0.52.2700"] -->|"_"| SK["SKU\nCON"]
    SK -->|"_"| PL["Platform\nH"]
    PL -->|"_"| ST["Stepping\nB"]
    ST -->|"_"| RE["Release\nPRD"]
    RE -->|"_"| TY["Type\nEXTR-Y"]
    TY -->|"_"| HA["SHA-256 Hash\n(64 hex chars)\nlookup key"]
```

Sources: [MEA.dat:28]()

**Diagram: Extended entry field layout (8-field form, with Interface)**

```mermaid
flowchart LR
    V["Version\n13.30.0.1065"] -->|"_"| SK["SKU\nLIT"]
    SK -->|"_"| PL["Platform\nLP"]
    PL -->|"_"| ST["Stepping\nB"]
    ST -->|"_"| IF["Interface\nSPI"]
    IF -->|"_"| RE["Release\nPRD"]
    RE -->|"_"| TY["Type\nRGN"]
    TY -->|"_"| HA["SHA-256 Hash\n(64 hex chars)\nlookup key"]
```

Sources: [MEA.dat:404-409]()

---

## How MEA.py Uses MEA.dat

### Loading at Startup

`MEA.py` reads `MEA.dat` from disk at startup. The revision header line is parsed separately for update checking. All entry lines are retained in memory for lookup during the analysis of each firmware file.

### Hash-Based Lookup

The lookup key for a firmware file is derived from its RSA signature field. The firmware manifest is parsed using one of two ctypes structures depending on the manifest format:

- `MN2_Manifest_R0` — Pre-CSE manifests ([MEA.py:795-834]())
- `MN2_Manifest_R1` — CSE R1 manifests ([MEA.py:835-887]())

Both structures expose an `RSASignature` field (a 2048-bit / 256-byte array at offset `0x184`). `MEA.py` computes the SHA-256 hash of this field to produce the 64-character hex key, then searches for that key as a suffix in the loaded database lines.

**Diagram: Firmware identification via MEA.dat lookup (bridging code entities)**

```mermaid
flowchart TD
    FW["Firmware binary"] --> PARSE["Parse manifest\nMN2_Manifest_R0 or MN2_Manifest_R1\nMEA.py:795-887"]
    PARSE --> RSA["Extract RSASignature field\n(uint32_t*64, offset 0x184)"]
    RSA --> HASH["SHA-256 of RSASignature\n= 64-char hex key"]

    MEADAT["MEA.dat\nloaded at startup"] --> LINES["In-memory entry lines\none per known firmware build"]

    HASH --> LOOKUP{"Key suffix\nfound in MEA.dat?"}
    LINES --> LOOKUP

    LOOKUP -->|"Match"| SPLIT["Split entry on '_'\nrecover Version, SKU,\nPlatform, Stepping,\nRelease, Type"]
    LOOKUP -->|"No match"| UNKNOWN["Flag as unknown\nor new firmware"]

    SPLIT --> OUTPUT["Emit metadata to\nconsole / HTML / JSON output"]
    UNKNOWN --> REPORT["Candidate for\ncommunity repository submission"]
```

Sources: [MEA.py:795-887](), [README.md:75-77]()

### DB Name Operations

The string formed by all fields **except** the final `Hash64` is known as the firmware's **DB name** — its canonical human-readable identity string. Two `MEA_Param` flags operate on this name:

| CLI Flag | `MEA_Param` Field | Effect |
|---|---|---|
| `-pdb` | `db_print_new` | Writes the DB name to a file for manual inspection or submission |
| `-dbn` | `give_db_name` | Renames the input firmware file to its DB name |

These fields are initialized in `MEA_Param.__init__` ([MEA.py:106-156]()).

**Diagram: MEA_Param flags and their relationship to MEA.dat entries**

```mermaid
flowchart LR
    subgraph "MEA_Param (MEA.py:104-156)"
        DB_PRINT["db_print_new\n(flag: -pdb)"]
        GIVE_DB["give_db_name\n(flag: -dbn)"]
        UPD_DIS["upd_dis\n(flag: -duc)"]
    end

    subgraph "MEA.dat content"
        ENTRY["Entry line\nVersion_SKU_Platform_..._Hash64"]
        DBNAME["DB name\n(entry minus Hash64)"]
        REVISION["Revision header\n*** Revision rXXX ***"]
    end

    DB_PRINT -->|"writes to file"| DBNAME
    GIVE_DB -->|"renames input file to"| DBNAME
    UPD_DIS -->|"suppresses check against"| REVISION
    ENTRY -->|"split at last '_'"| DBNAME
```

Sources: [MEA.py:106-156](), [MEA.dat:1-2]()

---

## Flagging Unknown Firmware

When no entry in `MEA.dat` matches the firmware's derived key, `MEA.py` reports the firmware as unknown. This serves as the primary mechanism for discovering firmware builds not yet catalogued in the community's [Intel Engine/Graphics/Independent Firmware Repositories](https://winraid.level1techs.com/t/intel-cs-me-cs-txe-cs-sps-gsc-pmc-pchc-phy-orom-firmware-repositories/30869).

The `-pdb` workflow is designed specifically for this:

1. Run `MEA.py -pdb <firmware_file>` on an unrecognized firmware.
2. `MEA.py` constructs the correctly-formatted DB name from the firmware's own manifest fields.
3. The DB name is written to a file and can be submitted with the firmware for inclusion in the next database revision.

This process does not require knowledge of Intel tooling (FIT/FITC, FWUpdate) or a hex editor.

Sources: [README.md:75-77](), [MEA.py:106-156]()

---

## Database Versioning and Updates

The database is versioned independently from `MEA.py`. Its revision is encoded in the second line of `MEA.dat`:

```
*** Revision r376 (2025-12-22 , 17:33) ***
```

New database releases are published separately from script releases. On the GitHub Releases page, database-only releases have titles starting with `DB rXY`, while full releases start with `ME Analyzer vX.Y.Z`. Either release type may include an updated `MEA.dat`.

At startup, `MEA.py` compares the local revision against the latest published revision and notifies the user if a newer database is available. This check is bypassed when `MEA_Param.upd_dis` is `True` (set by `-duc`).

Sources: [MEA.dat:1-2](), [MEA.py:106-156](), [README.md:132-134]()

---

# Page: Main Script (MEA.py)

# Main Script (MEA.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



`MEA.py` is the single executable script that implements the entire ME Analyzer tool. It owns the startup sequence, argument parsing, all firmware binary structure definitions (as `ctypes` classes), the analysis loop, the output rendering pipeline, and the unpacking subsystem. This page documents the structure of that script and how its parts relate.

For the database that `MEA.py` queries during analysis, see [Firmware Database (MEA.dat)](#2).  
For the auxiliary data files (`Huffman.dat`, `FileTable.dat`) loaded by the script, see [Supporting Data Files](#4).  
For a complete reference of every command-line flag, see [Command-Line Reference](#3.1).  
For a walkthrough of the firmware parsing stages, see [Firmware Analysis Pipeline](#3.2).  
For the binary structure reference, see [Firmware Structures](#3.3).

---

## Startup Sequence

When `MEA.py` is launched, it performs a fixed sequence of checks and initializations before any firmware is processed.

**Startup sequence — `MEA.py`**

```mermaid
flowchart TD
    A["Python version check\nsys.version_info >= (3,7)"] --> B["OS platform detection\nsys.platform → cl_wipe"]
    B --> C["Standard library imports\nos, re, lzma, json, struct, ctypes, ..."]
    C --> D["Dependency check loop\ncolorama, crccheck, pltable"]
    D --> E["Third-party module imports\nimport colorama, pltable, crccheck"]
    E --> F["Colorama init\ncol_r, col_c, col_b, col_g, col_y, col_m, col_e"]
    F --> G["ctypes type aliases\nchar, uint8_t, uint16_t, uint32_t, uint64_t"]
    G --> H["Structure class definitions\nFPT_Header, BPDT_Header_1, MN2_Manifest_R1, ..."]
    H --> I["MEA_Param instantiation\nparse sys.argv"]
    I --> J["Main analysis loop\nper-file processing"]
```

Sources: [MEA.py:1-75]()

**Key details by phase:**

| Phase | Lines | What happens |
|---|---|---|
| Python guard | [MEA.py:15-19]() | Exits with a message if Python < 3.7; handles Python 2 `raw_input` gracefully |
| OS detection | [MEA.py:22-31]() | Sets `cl_wipe` to `cls` (Windows) or `clear` (Linux/macOS/BSD); exits on unsupported platforms |
| Dependency check | [MEA.py:50-54]() | Iterates over `['colorama','crccheck','pltable']`; uses `importlib.util.find_spec`; exits with `pip3 install` hint if missing |
| Color constants | [MEA.py:62-68]() | Defines module-level color strings (`col_r`, `col_c`, `col_b`, `col_g`, `col_y`, `col_m`, `col_e`) used throughout for console output |
| Type aliases | [MEA.py:71-75]() | Aliases `ctypes.c_char`, `ctypes.c_ubyte`, etc. under the C-style names used inside all `_fields_` definitions |

---

## `MEA_Param` — Argument Parsing

`MEA_Param` [MEA.py:105-156]() is the sole argument-parsing class. It accepts a mutable list (`source`) instead of raw `sys.argv` so that argument values (like the path after `-out`) can be popped in-place.

**`MEA_Param` attribute → CLI flag mapping**

```mermaid
flowchart LR
    subgraph "MEA_Param attributes"
        A["help_scr"]
        B["skip_intro"]
        C["cse_unpack"]
        D["cse_verbose"]
        E["cse_pause"]
        F["fpt_disp"]
        G["db_print_new"]
        H["give_db_name"]
        I["mass_scan"]
        J["skip_pause"]
        K["write_html"]
        L["write_json"]
        M["upd_dis"]
        N["copy_dis"]
        O["out_dir"]
        P["mfs_ftbl"]
        Q["mfs_rcfg"]
        R["check"]
        S["bypass"]
    end

    A -- "-?" --> Z["CLI flags"]
    B -- "-skip" --> Z
    C -- "-unp86" --> Z
    D -- "-ver86" --> Z
    E -- "-bug86" --> Z
    F -- "-dfpt" --> Z
    G -- "-pdb" --> Z
    H -- "-dbn" --> Z
    I -- "-mass" --> Z
    J -- "-exit" --> Z
    K -- "-html" --> Z
    L -- "-json" --> Z
    M -- "-duc" --> Z
    N -- "-dcm" --> Z
    O -- "-out <path>" --> Z
    P -- "-ftbl (hidden)" --> Z
    Q -- "-rcfg (hidden)" --> Z
    R -- "-chk (hidden)" --> Z
    S -- "-byp (hidden)" --> Z
```

Sources: [MEA.py:105-156]()

**Notable behaviors:**

- The full list of recognized tokens is kept in `self.val` [MEA.py:107-108]() and is used elsewhere in the script to separate flag tokens from file path tokens.
- `-out` is the only flag that consumes the next token from `source` as a value. The value is stripped of surrounding quotes [MEA.py:149-153]().
- Setting any of `-mass`, `-pdb`, or `-out` implicitly forces `skip_intro = True` [MEA.py:155-156](), because those modes don't benefit from an interactive welcome screen.
- Four flags (`-ftbl`, `-rcfg`, `-chk`, `-byp`) are present in `self.val` and parsed, but are **not** documented in `mea_help()` [MEA.py:78-102]() — they are internal research/debug flags.

---

## `Thread_With_Result`

`Thread_With_Result` [MEA.py:159-167]() is a thin subclass of `threading.Thread` that captures the return value of the target function into `self.result`. It is used when analysis subroutines need to be run on a background thread while still returning data to the caller.

---

## ctypes Type System

All binary firmware structures in the file are expressed as `ctypes.LittleEndianStructure` subclasses. To keep `_fields_` definitions concise, five module-level type aliases are defined:

| Alias | `ctypes` type | C equivalent |
|---|---|---|
| `char` | `ctypes.c_char` | `char` |
| `uint8_t` | `ctypes.c_ubyte` | `uint8_t` |
| `uint16_t` | `ctypes.c_ushort` | `uint16_t` |
| `uint32_t` | `ctypes.c_uint` | `uint32_t` |
| `uint64_t` | `ctypes.c_uint64` | `uint64_t` |

Sources: [MEA.py:71-75]()

All structure classes use `_pack_ = 1` to match the exact byte layout of the binary firmware without compiler-inserted padding.

Bitfield access follows a consistent pattern: a `*_Flags` structure holds the bitfield declaration, and a paired `*_GetFlags` union presents the same memory as either the bitfield struct or a plain integer, enabling clean reads via `flags.asbytes = raw_value`.

---

## Firmware Structure Classes

The following diagram maps each firmware format concept to the `ctypes` class (or classes) that model it in `MEA.py`.

**Firmware format → `ctypes` structure class mapping**

```mermaid
graph TD
    subgraph "Flash Partition Table (FPT)"
        FPT_Pre["FPT_Pre_Header\n(ROM-Bypass vector)"]
        FPT20["FPT_Header\n(v1.0 & v2.0)"]
        FPT21["FPT_Header_21\n(v2.1)"]
        FPT21F["FPT_Header_21_Flags\nFPT_Header_21_GetFlags"]
        FPT_E["FPT_Entry"]
        FPT_EF["FPT_Entry_Flags\nFPT_Entry_GetFlags"]
        FPT21 --> FPT21F
        FPT_E --> FPT_EF
    end

    subgraph "Boot Partition Descriptor Table (BPDT / IFWI)"
        BPDT1["BPDT_Header_1\n(IFWI 1.6 & 2.0)"]
        BPDT2["BPDT_Header_2\n(IFWI 1.7)"]
        BPDT2F["BPDT_Header_2_Flags\nBPDT_Header_2_GetFlags"]
        BPDT_E["BPDT_Entry"]
        BPDT_EF["BPDT_Entry_Flags\nBPDT_Entry_GetFlags"]
        BPDT2 --> BPDT2F
        BPDT_E --> BPDT_EF
    end

    subgraph "CSE Layout Table (LT)"
        LT16["CSE_Layout_Table_16\n(IFWI 1.6 & 2.0)"]
        LT17["CSE_Layout_Table_17\n(IFWI 1.7)"]
        LT17F["CSE_Layout_Table_17_Flags\nCSE_Layout_Table_17_GetFlags"]
        LT17 --> LT17F
    end

    subgraph "Manifest ($MAN / $MN2)"
        MN2R0["MN2_Manifest_R0\n(Pre-CSE)"]
        MN2R1["MN2_Manifest_R1\n(CSE R1)"]
    end

    subgraph "GSC Structures"
        GSC_FWI["GSC_Info_FWI\n(Firmware Image Info)"]
        GSC_IUP["GSC_Info_IUP\n(Independent Update Partition)"]
        GSC_OROM["GSC_OROM_Header\n(Option ROM Header)"]
        GSC_PCI["GSC_OROM_PCI_Data\n(PCIR Data Header)"]
    end
```

Sources: [MEA.py:170-833]()

### Detailed Structure Reference

| Class | Lines | Size | Purpose |
|---|---|---|---|
| `FPT_Pre_Header` | [MEA.py:170-191]() | 0x10 | ROM-Bypass vector (4 × `uint32_t` instructions) preceding `$FPT` |
| `FPT_Header` | [MEA.py:193-233]() | 0x20 | FPT v1.0 & v2.0 header; contains tag, partition count, FIT version |
| `FPT_Header_21` | [MEA.py:235-284]() | 0x20 | FPT v2.1; replaces `HeaderChecksum` (1 byte) with CRC-32 (4 bytes); adds `SPSFlags` |
| `FPT_Entry` | [MEA.py:298-339]() | 0x20 | One entry per partition: name, offset, size, type/validity flags |
| `GSC_Info_FWI` | [MEA.py:358-408]() | 0x20 | GSC firmware image metadata: project, version, FW type, SKU, SVN, VCN |
| `GSC_Info_IUP` | [MEA.py:410-431]() | 0x10 | GSC Independent Update Partition metadata: name, SVN, VCN |
| `GSC_OROM_Header` | [MEA.py:433-464]() | 0x1C | Option ROM image header; `AA55` signature, image size, EFI/PCI offsets |
| `GSC_OROM_PCI_Data` | [MEA.py:466-505]() | 0x1C | PCIR data block embedded in OROM; vendor/device ID, code type |
| `CSE_Layout_Table_16` | [MEA.py:507-554]() | 0x48 | IFWI 1.6 & 2.0 layout table; data + 5 boot partitions + 64-bit checksum |
| `CSE_Layout_Table_17` | [MEA.py:556-627]() | 0x58 (base) | IFWI 1.7 layout table; adds `TempPages`, optional ELOG, CRC-32 checksum |
| `BPDT_Header_1` | [MEA.py:641-682]() | 0x18 | BPDT v1 (IFWI 1.6 & 2.0); XOR checksum of redundant block |
| `BPDT_Header_2` | [MEA.py:684-728]() | 0x18 | BPDT v2 (IFWI 1.7); CRC-32 of header + entries (excl. signature) |
| `BPDT_Entry` | [MEA.py:742-778]() | 0x0C | One BPDT descriptor: type, flags (split/code/UMA), offset, size |
| `MN2_Manifest_R0` | [MEA.py:795-833]() | 0x284 | Pre-CSE manifest (`$MAN`/`$MN2`); 2048-bit RSA key + signature |
| `MN2_Manifest_R1` | [MEA.py:835+]() | 0x284 | CSE R1 manifest; adds MEU version, IP-specific fields, build tag |

Each structure class exposes:
- `hdr_print()` or `hdr_print_cse()` — returns a formatted `pltable` table for console/HTML/JSON output.
- `get_flags()` — where a bitfield sub-struct exists, unpacks the integer field into named boolean/integer components via the paired `*_GetFlags` union.

---

## `mea_help()` — Help Screen

`mea_help()` [MEA.py:78-102]() prints the usage text, copyright line, a frozen-state notice (if applicable), then calls `mea_exit(0)`. It is invoked when `MEA_Param.help_scr` is `True` (i.e., `-?` was passed).

---

## Analysis Loop Overview

The following diagram shows the conceptual flow of the main analysis loop. Exact function names beyond what is visible in the provided excerpt are represented by their behavioral role.

**Main analysis loop — conceptual flow**

```mermaid
flowchart TD
    P["MEA_Param\n(parsed flags)"]
    P --> MS{"mass_scan?"}
    MS -- "Yes" --> DIR["Enumerate directory\nrecursively"]
    MS -- "No" --> FILES["Use dragged / input file(s)"]
    DIR --> LOOP
    FILES --> LOOP

    subgraph "Per-file iteration"
        LOOP["Read firmware bytes"]
        LOOP --> DBKEY["Compute SHA-256 key\nlook up in MEA.dat"]
        DBKEY --> KNOWN{"Key found?"}
        KNOWN -- "No" --> FLAG["Flag as new/unknown\nprint warning"]
        KNOWN -- "Yes" --> META["Extract metadata\nFamily · Version · SKU · Date\nRelease · SVN · VCN · Health"]
        META --> PARSE["Structural parsing\nFPT_Header · BPDT_Header_1/2\nCSE_Layout_Table_16/17"]
        PARSE --> UNPACK{"cse_unpack?"}
        UNPACK -- "Yes" --> UNP["CSE/GSC/IUP unpack\n(Huffman.dat · FileTable.dat)"]
        UNPACK -- "No" --> OUT
        UNP --> OUT["Render output\nconsole · HTML · JSON · DB name"]
    end
```

Sources: [MEA.py:105-156](), [MEA.py:170-833](), [README.md:38-47]()

---

## Output Rendering

Output is always written to the console using `colorama` color codes. Additional formats are enabled by `MEA_Param` flags:

| Flag | Attribute | Output produced |
|---|---|---|
| *(always)* | — | Colored console text |
| `-html` | `write_html` | HTML report file alongside the input |
| `-json` | `write_json` | JSON report file alongside the input |
| `-pdb` | `db_print_new` | Writes the computed DB name string to a `.txt` file |
| `-dbn` | `give_db_name` | Renames the input file to its DB name |
| `-unp86` | `cse_unpack` | Unpacked firmware partition files in a subdirectory |
| `-out` | `out_dir` | Redirects all output files to a specified directory |

The `pltable` library is used to format tabular data for both the console and HTML output. The `hdr_print()` / `hdr_print_cse()` / `gsc_print()` methods on each structure class return a `pltable` table object directly.

Sources: [MEA.py:56-68](), [MEA.py:78-102](), [MEA.py:105-156](), [README.md:110-126]()

---

## Dependencies

| Package | Role |
|---|---|
| `colorama` | Cross-platform ANSI color codes for console output |
| `crccheck` | CRC-32 checksum verification for FPT 2.1 and BPDT 1.7 headers |
| `pltable` | ASCII / HTML table generation for structured field display |

All three are verified at startup using `importlib.util.find_spec` [MEA.py:50-54](). Missing any one causes an immediate exit with a `pip3 install` hint.

Standard library modules used: `os`, `re`, `lzma`, `json`, `struct`, `ctypes`, `shutil`, `hashlib`, `inspect`, `threading`, `itertools`, `traceback`, `subprocess`, `urllib.request`, `importlib.util` [MEA.py:33-47]().

---

# Page: Command-Line Reference

# Command-Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



This page enumerates every command-line flag accepted by `MEA.py` and describes its effect. The flags control interface behavior, output generation, directory scanning, firmware unpacking, and display detail. For information about what happens once the tool begins processing a file, see the Firmware Analysis Pipeline (page [3.2](#3.2)). For information about the output files the flags produce, see Output Formats (page [5](#5)).

---

## Usage Syntax

```
python MEA.py [FilePath] {Options}
python MEA.py -mass [DirectoryPath] {Options}
```

Multiple files can be passed directly as positional arguments, or dropped onto the script. The `-mass` flag switches the tool to directory-scan mode.

The built-in help screen is printed by `mea_help()` [MEA.py:78-102]() and reproduces a condensed form of this reference.

---

## Flag Parsing: `MEA_Param`

All flag processing is handled by the `MEA_Param` class [MEA.py:105-156](). An instance of this class is created at startup with `sys.argv` as input. Each flag sets a boolean attribute (or, in the case of `-out`, a string attribute) on the instance.

**Flag-to-attribute mapping:**

| Flag | `MEA_Param` Attribute | Type | Default |
|---|---|---|---|
| `-?` | `help_scr` | bool | `False` |
| `-skip` | `skip_intro` | bool | `False` |
| `-exit` | `skip_pause` | bool | `False` |
| `-mass` | `mass_scan` | bool | `False` |
| `-pdb` | `db_print_new` | bool | `False` |
| `-dbn` | `give_db_name` | bool | `False` |
| `-duc` | `upd_dis` | bool | `False` |
| `-dcm` | `copy_dis` | bool | `False` |
| `-out` | `out_dir` | str or `None` | `None` |
| `-dfpt` | `fpt_disp` | bool | `False` |
| `-unp86` | `cse_unpack` | bool | `False` |
| `-bug86` | `cse_pause` | bool | `False` |
| `-ver86` | `cse_verbose` | bool | `False` |
| `-html` | `write_html` | bool | `False` |
| `-json` | `write_json` | bool | `False` |
| `-ftbl` *(hidden)* | `mfs_ftbl` | bool | `False` |
| `-rcfg` *(hidden)* | `mfs_rcfg` | bool | `False` |
| `-chk` *(hidden)* | `check` | bool | `False` |
| `-byp` *(hidden)* | `bypass` | bool | `False` |

Sources: [MEA.py:105-156]()

---

## Implicit Behavior

The following flags automatically force `skip_intro = True` (i.e., suppress the welcome screen) even when `-skip` is not explicitly passed [MEA.py:155-156]():

- `-mass`
- `-pdb`
- `-out`

This avoids interactive prompts blocking automated or scripted runs.

Sources: [MEA.py:155-156]()

---

## Flag Reference by Category

### General

#### `-?` — Help screen

Prints the usage and flag summary to the console, then exits. Calls `mea_help()` [MEA.py:78-102]() which prints each flag description and the copyright notice.

Sets `MEA_Param.help_scr = True`.

---

### Interface Control

#### `-skip` — Skip welcome screen

Suppresses the interactive welcome and options screen at startup.

Sets `MEA_Param.skip_intro = True`.

Also set automatically by `-mass`, `-pdb`, and `-out`.

#### `-exit` — Skip exit prompt

Suppresses the `Press enter to exit` prompt at the end of execution. Useful in scripts and automated pipelines where stdin is not available or should not block execution.

Sets `MEA_Param.skip_pause = True`.

Note: This flag is checked early in `MEA.py` before most imports are loaded [MEA.py:18](), because it must be available even during the Python version check failure path.

---

### Scanning Mode

#### `-mass` — Recursive directory scan

Instead of processing one or more explicitly named files, scans all files within a given directory recursively.

Sets `MEA_Param.mass_scan = True` and implicitly sets `skip_intro = True`.

**Example:**
```
python MEA.py -mass /path/to/firmware/directory
```

---

### Output Control

#### `-html` — Write HTML report

After analyzing each file, writes a parsable HTML report file alongside the analysis results.

Sets `MEA_Param.write_html = True`.

#### `-json` — Write JSON report

After analyzing each file, writes a parsable JSON report file.

Sets `MEA_Param.write_json = True`.

Both `-html` and `-json` can be used simultaneously.

#### `-out` — Set output directory

Specifies a directory for all output files generated by `MEA.py` (HTML, JSON, unpacked firmware, DB name files, etc.).

Sets `MEA_Param.out_dir` to the path string provided as the next argument. The value is stripped of surrounding quotes [MEA.py:149-153]().

**Example:**
```
python MEA.py firmware.bin -out /tmp/mea_output
```

If `-out` is set, `skip_intro` is also set to `True`.

#### `-pdb` — Write DB name to file

Writes the unique database identifier name of the input file to a text file. Used for populating firmware repositories and cross-referencing with `MEA.dat`.

Sets `MEA_Param.db_print_new = True`. Also implicitly sets `skip_intro = True`.

#### `-dbn` — Rename input file to DB name

Renames the input firmware file in-place to the unique database name determined by `MEA.dat` lookup.

Sets `MEA_Param.give_db_name = True`.

#### `-dcm` — Disable file copy on messages

By default, when a note, warning, or error message is generated about a firmware file, `MEA.py` may copy that file to a separate location for reference. This flag disables that automatic copy behavior.

Sets `MEA_Param.copy_dis = True`.

---

### Automatic Update

#### `-duc` — Disable update check

Disables the automatic check for newer versions of `MEA.py` and `MEA.dat` at startup.

Sets `MEA_Param.upd_dis = True`.

---

### Display Options

#### `-dfpt` — Show partition table info

Enables display of detailed structural tables for:
- Flash Partition Table (FPT)
- Boot Partition Descriptor Table (BPDT / IFWI)
- GSC OROM-PCIR data
- CSE / GSC Layout Tables

Sets `MEA_Param.fpt_disp = True`.

When this flag is active, `MEA.py` prints parsed representations of the `FPT_Header`, `FPT_Entry`, `BPDT_Header_1`/`BPDT_Header_2`, `BPDT_Entry`, `CSE_Layout_Table_16`/`CSE_Layout_Table_17`, and related structures. For a full description of these structures, see page [3.3](#3.3).

---

### Unpacking

The three unpacking flags work together. `-unp86` enables unpacking; `-bug86` and `-ver86` modify how unpacking proceeds.

#### `-unp86` — Unpack firmware

Unpacks all supported CSE, GSC, and/or IUP firmware contents found in the input file. Output files are written to the output directory (or a default subdirectory if `-out` is not set).

Sets `MEA_Param.cse_unpack = True`.

This flag drives traversal through the CSE VFS, FTBL/EFST file tables, and GSC OROM-PCIR structures. It requires `Huffman.dat` and `FileTable.dat` to be present. For details on the unpacking pipeline, see page [3.2](#3.2) and for the data files, see page [4](#4).

#### `-bug86` — Pause on unpacking error

When an error is encountered during CSE/GSC/IUP unpacking, pauses execution and waits for user input before continuing. Useful for interactive debugging of firmware that partially fails to unpack.

Sets `MEA_Param.cse_pause = True`. Has no effect if `-unp86` is not also set.

#### `-ver86` — Verbose unpacking output

Enables verbose console output during CSE/GSC/IUP unpacking, printing additional detail about each step of the unpacking process.

Sets `MEA_Param.cse_verbose = True`. Has no effect if `-unp86` is not also set.

---

### Hidden Flags

The following flags are recognized by `MEA_Param` but are not printed in the help screen. They are intended for development and debugging purposes.

| Flag | Attribute | Notes |
|---|---|---|
| `-ftbl` | `mfs_ftbl` | MFS File Table display |
| `-rcfg` | `mfs_rcfg` | MFS record configuration display |
| `-chk` | `check` | Integrity check mode |
| `-byp` | `bypass` | Bypass certain validation checks |

Sources: [MEA.py:142-146]()

---

## Flag Relationships

The diagram below maps flags to their `MEA_Param` attributes and the output behaviors they activate.

**Diagram: Flag → Attribute → Behavior**

```mermaid
flowchart TD
    A1["-skip"] --> P1["skip_intro = True"]
    A2["-exit"] --> P2["skip_pause = True"]
    A3["-mass"] --> P3["mass_scan = True"]
    A3 --> P1
    A4["-pdb"] --> P4["db_print_new = True"]
    A4 --> P1
    A5["-dbn"] --> P5["give_db_name = True"]
    A6["-duc"] --> P6["upd_dis = True"]
    A7["-dcm"] --> P7["copy_dis = True"]
    A8["-out PATH"] --> P8["out_dir = PATH"]
    A8 --> P1
    A9["-dfpt"] --> P9["fpt_disp = True"]
    A10["-unp86"] --> P10["cse_unpack = True"]
    A11["-bug86"] --> P11["cse_pause = True"]
    A12["-ver86"] --> P12["cse_verbose = True"]
    A13["-html"] --> P13["write_html = True"]
    A14["-json"] --> P14["write_json = True"]

    P3 --> B1["Scan all files in directory"]
    P4 --> B2["Write DB name to file"]
    P5 --> B3["Rename input to DB name"]
    P8 --> B4["All output → specified path"]
    P9 --> B5["Print FPT / BPDT / LT tables"]
    P10 --> B6["Unpack CSE/GSC/IUP contents"]
    P11 --> B7["Pause on unpack error"]
    P12 --> B8["Verbose unpack log"]
    P13 --> B9["Write HTML report file"]
    P14 --> B10["Write JSON report file"]
```

Sources: [MEA.py:105-156](), [MEA.py:78-102]()

---

## `MEA_Param` Internal Structure

**Diagram: `MEA_Param` class attributes and their source flags**

```mermaid
classDiagram
    class MEA_Param {
        +list val
        +bool help_scr
        +bool skip_intro
        +bool cse_unpack
        +bool cse_verbose
        +bool cse_pause
        +bool fpt_disp
        +bool db_print_new
        +bool give_db_name
        +bool mass_scan
        +bool skip_pause
        +bool write_html
        +bool write_json
        +bool mfs_ftbl
        +bool mfs_rcfg
        +bool check
        +bool bypass
        +bool upd_dis
        +bool copy_dis
        +str out_dir
        +__init__(source)
    }
```

The `val` list [MEA.py:107-108]() contains all recognized flag strings. Flags not in this list are treated as file path arguments.

Sources: [MEA.py:105-156]()

---

## Quick-Reference Summary Table

| Flag | Category | `MEA_Param` Attribute | Description |
|---|---|---|---|
| `-?` | General | `help_scr` | Print help screen and exit |
| `-skip` | Interface | `skip_intro` | Suppress welcome screen |
| `-exit` | Interface | `skip_pause` | Suppress exit prompt |
| `-mass` | Scanning | `mass_scan` | Scan all files in a directory |
| `-pdb` | Output | `db_print_new` | Write DB name to file |
| `-dbn` | Output | `give_db_name` | Rename input file to DB name |
| `-duc` | Automatic | `upd_dis` | Disable update check |
| `-dcm` | Output | `copy_dis` | Disable file copy on messages |
| `-out <path>` | Output | `out_dir` | Set output directory |
| `-dfpt` | Display | `fpt_disp` | Show FPT/BPDT/OROM/LT tables |
| `-unp86` | Unpacking | `cse_unpack` | Unpack CSE/GSC/IUP firmware |
| `-bug86` | Unpacking | `cse_pause` | Pause on unpack error |
| `-ver86` | Unpacking | `cse_verbose` | Verbose unpack output |
| `-html` | Output | `write_html` | Write HTML report |
| `-json` | Output | `write_json` | Write JSON report |
| `-ftbl` *(hidden)* | Debug | `mfs_ftbl` | MFS file table display |
| `-rcfg` *(hidden)* | Debug | `mfs_rcfg` | MFS record config display |
| `-chk` *(hidden)* | Debug | `check` | Integrity check mode |
| `-byp` *(hidden)* | Debug | `bypass` | Bypass validation checks |

Sources: [MEA.py:78-102](), [MEA.py:105-156](), [README.md:112-126]()

---

# Page: Firmware Analysis Pipeline

# Firmware Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FileTable.dat](FileTable.dat)
- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page describes the step-by-step processing stages that `MEA.py` applies to each firmware file: from initial input through family detection, binary structure parsing, and final output. The focus is on how these stages are sequenced and which code constructs implement each one.

- For field-level details on the binary structures involved, see [Firmware Structures](#3.3).
- For the data files that feed the pipeline (`MEA.dat`, `Huffman.dat`, `FileTable.dat`), see [Supporting Data Files](#4).
- For command-line flags that modify pipeline behavior, see [Command-Line Reference](#3.1).
- For the `MEA.dat` database format in depth, see [Firmware Database (MEA.dat)](#2).

---

## Pipeline Overview

**Diagram: Full Analysis Pipeline**

```mermaid
flowchart TD
    InputFile["Firmware file"]
    Init["Initialization\nMEA_Param · dependency check"]
    Hash["Identity hash computation"]
    DBLookup["MEA.dat lookup"]
    Known{"Match\nfound?"}
    Unknown["Flag as new/unknown\nfor community reporting"]
    FamilyMeta["Extract family metadata\nVersion · SKU · Release · Health"]
    SigScan["Binary signature scan"]

    FPTPath["FPT path\n$FPT tag detected"]
    BPDTPath["BPDT / IFWI path\nAA550000 or AA55AA00 signature"]
    OROMPath["GSC OROM-PCIR path\nAA55 + PCIR signature"]

    LT["CSE Layout Table\nCSE_Layout_Table_16 or CSE_Layout_Table_17"]
    FTBL["CSE File Table\nFTBL / EFST  via FileTable.dat"]
    VFS["CSE Virtual File System"]
    UnpackQ{"-unp86?"}
    Unpack["Unpack CSE / GSC / IUP files\nHuffman.dat for decompression"]

    ParseOROM["Parse OROM Header + PCI Data\nGSC_OROM_Header · GSC_OROM_PCI_Data"]
    OROMUnpackQ{"-unp86?"}
    UnpackOROM["Unpack VBT / EFI content"]

    Output["Output\nConsole · HTML · JSON · DB name file"]

    InputFile --> Init
    Init --> Hash
    Hash --> DBLookup
    DBLookup --> Known
    Known -->|"No"| Unknown
    Known -->|"Yes"| FamilyMeta
    FamilyMeta --> SigScan
    Unknown --> SigScan

    SigScan --> FPTPath
    SigScan --> BPDTPath
    SigScan --> OROMPath

    FPTPath --> LT
    BPDTPath --> LT
    LT --> FTBL
    FTBL --> VFS
    VFS --> UnpackQ
    UnpackQ -->|"Yes"| Unpack
    UnpackQ -->|"No"| Output
    Unpack --> Output

    OROMPath --> ParseOROM
    ParseOROM --> OROMUnpackQ
    OROMUnpackQ -->|"Yes"| UnpackOROM
    OROMUnpackQ -->|"No"| Output
    UnpackOROM --> Output
```

Sources: [MEA.py:1-156](), [MEA.py:433-793](), [README.md:38-68]()

---

## Stage 1: Initialization

Before any file is processed, `MEA.py` performs the following startup sequence:

1. **Python version check** — enforces Python ≥ 3.7 [MEA.py:14-19]()
2. **OS detection** — sets the terminal clear command for `win32`, Linux, and macOS [MEA.py:22-31]()
3. **Dependency check** — verifies `colorama`, `crccheck`, and `pltable` are installed [MEA.py:50-54]()
4. **Argument parsing** — the `MEA_Param` class [MEA.py:105-156]() reads command-line flags and sets boolean attributes

### `MEA_Param` Flags That Affect the Pipeline

| Attribute | CLI flag | Effect |
|---|---|---|
| `cse_unpack` | `-unp86` | Enables CSE/GSC/IUP VFS unpacking |
| `fpt_disp` | `-dfpt` | Prints FPT, BPDT, OROM, and Layout Table headers during parsing |
| `cse_verbose` | `-ver86` | Verbose output during unpacking |
| `cse_pause` | `-bug86` | Pauses execution on unpack errors |
| `write_html` | `-html` | Writes HTML report alongside console output |
| `write_json` | `-json` | Writes JSON report alongside console output |
| `mass_scan` | `-mass` | Iterates all files in a given directory |
| `db_print_new` | `-pdb` | Writes computed DB name to file |
| `give_db_name` | `-dbn` | Renames input file to its DB name |

Sources: [MEA.py:105-156]()

---

## Stage 2: Family Detection via MEA.dat

### MEA.dat Entry Format

Every non-blank, non-comment line in `MEA.dat` is a firmware identity record. Fields are separated by underscores:

```
VERSION_SKU_PLATFORM_STEPPING_RELEASE_TYPE_HASH
```

Some families include an additional `INTERFACE` field (e.g., `SPI`, `UFS`):

```
VERSION_SKU_PLATFORM_STEPPING_INTERFACE_RELEASE_TYPE_HASH
```

Example entries:

```
15.0.55.2751_CON_H_B_PRD_EXTR_6CCBF45F1605982D...
15.40.37.3121_SVR_LP_C_SPI_PRD_EXTR_EE3C762EB5A2...
13.30.35.2058_LIT_LP_B_SPI_PRD_EXTR_BD57AF72418A...
```

| Field | Example values | Description |
|---|---|---|
| `VERSION` | `15.0.55.2751` | Major.Minor.Hotfix.Build |
| `SKU` | `CON`, `COR`, `SVR`, `LIT`, `SLM`, `CHR` | Firmware SKU variant |
| `PLATFORM` | `H`, `LP`, `N`, `V` | Platform segment |
| `STEPPING` | `A`, `B`, `C` | Silicon stepping |
| `INTERFACE` | `SPI`, `UFS` | Flash interface (not always present) |
| `RELEASE` | `PRD`, `PRE` | Production or Pre-production |
| `TYPE` | `EXTR`, `RGN`, `EXTR-Y`, `EXTR-N` | Image type; `-Y`/`-N` suffix indicates VFS health |
| `HASH` | 64-char hex | SHA-256 unique identity key |

The database is divided into family sections by comment headers (e.g., `*** Converged Security Management Engine (CSME) ***`).

### Detection Logic

1. `MEA.py` computes a hash of the firmware file or key region.
2. `MEA.dat` is scanned for an entry whose `HASH` field matches.
3. On a match, all preceding fields are parsed to build the firmware identity record.
4. On no match, the firmware is flagged as unknown and reported for community submission.

Sources: [MEA.dat:1-10](), [README.md:75-77]()

---

## Stage 3: Binary Signature Scan

After identity resolution, `MEA.py` scans the firmware binary for structural markers that determine which parsing branch to follow. The three main markers are:

**Diagram: Binary Markers to Structure Branches**

```mermaid
flowchart LR
    Raw["Raw firmware bytes"]

    Raw --> F1["Scan for 0x24465054\n4-byte tag $FPT"]
    Raw --> F2["Scan for 0xAA550000\nor 0xAA55AA00\nBPDT signatures"]
    Raw --> F3["Scan for 0xAA55\nplus nearby PCIR\nGSC OROM signature"]

    F1 -->|"found"| FPT["FPT_Pre_Header optional\n+ FPT_Header or FPT_Header_21"]
    F2 -->|"found"| BPDT["BPDT_Header_1\nor BPDT_Header_2"]
    F3 -->|"found"| OROM["GSC_OROM_Header\n+ GSC_OROM_PCI_Data"]
```

- An IFWI image may contain both an FPT and a BPDT; the BPDT is located by following the relevant FPT partition entry.
- `0xAA550000` is the Boot (Green) BPDT signature; `0xAA55AA00` is the Recovery (Yellow) BPDT signature.
- The OROM branch is independent of the FPT/BPDT path and applies to GSC Option ROM images only.

Sources: [MEA.py:170-191](), [MEA.py:433-505](), [MEA.py:641-793]()

---

## Stage 4: Flash Partition Table (FPT) Parsing

The FPT is the top-level flash directory, identified by the 4-byte ASCII tag `$FPT`. It is present in older ME firmware (ME 2–10) and is also the outermost structure of CSE-generation IFWI images.

### Structure Variants

| Class | Version | Key difference |
|---|---|---|
| `FPT_Pre_Header` | any | Optional ROM-Bypass instructions at offset −0x10 before `$FPT` |
| `FPT_Header` | 1.0 / 2.0 | Standard header; byte-level header checksum |
| `FPT_Header_21` | 2.1 | Used in CSSPS variants; CRC-32 checksum over header + entries |

`FPT_Header_21` [MEA.py:235-284]() adds an `SPSFlags` field and a 32-bit CRC replacing the single-byte checksum.

### FPT Entry Fields

Each `FPT_Entry` [MEA.py:298-356]() describes one partition:

| Field | Description |
|---|---|
| `Name` | 4-byte ASCII partition name (e.g., `FTPR`, `MFS`, `EFST`, `DLMP`) |
| `Offset` | Byte offset from image base |
| `Size` | Partition size in bytes |
| `Flags.Type` | `0` = code partition, `1` = data partition |
| `Flags.CopyToDramCache` | Whether this partition should be cached to DRAM |
| `Flags.EntryValid` | `0xFF` = entry is invalid/unused |

The pipeline skips any `FPT_Entry` where `EntryValid == 0xFF`. Valid entries are traversed to locate the BPDT/IFWI region for CSE-generation firmware.

Sources: [MEA.py:170-356]()

---

## Stage 5: Boot Partition Descriptor Table (BPDT) Parsing

The BPDT (also referred to as IFWI) is the second-level directory for CSE-generation firmware. One BPDT exists at the start of each active boot partition (BP1–BP5) within the image.

### Structure Variants

| Class | IFWI version | `BPDTVersion` value | Checksum |
|---|---|---|---|
| `BPDT_Header_1` | 1.6 and 2.0 | `1` | 16-bit XOR |
| `BPDT_Header_2` | 1.7 | `2` | 32-bit CRC |

`BPDT_Header_2` [MEA.py:684-740]() introduces a `BPDTConfig` byte that carries a `BPDT_R_S` (redundancy support) flag parsed via `BPDT_Header_2_GetFlags`.

### BPDT Entry Fields

Each `BPDT_Entry` [MEA.py:742-793]() locates a sub-partition:

| Field | Description |
|---|---|
| `Type` | Sub-partition type code; resolved via `bpdt_dict` lookup |
| `Flags.CodeSubPartition` | Indicates this sub-partition contains a directory structure |
| `Flags.UMACachable` | Copied to DRAM cache on reset |
| `Offset` | Byte offset of sub-partition from image base |
| `Size` | Sub-partition size |

The `Type` field maps to named sub-partitions (CSE kernel, PMC firmware, PCHC, PHY, etc.) through the `bpdt_dict` dictionary in `MEA.py`.

Sources: [MEA.py:641-793]()

---

## Stage 6: CSE Layout Table

The CSE Layout Table (LT) maps the logical regions of the IFWI image — a Data Partition and up to five Boot Partitions (BP1–BP5). It is located at a fixed offset in the IFWI image, immediately before the BPDT content, and must be parsed to navigate to the correct boot partition for the active firmware.

### Structure Variants

| Class | IFWI version | Size | Extra fields |
|---|---|---|---|
| `CSE_Layout_Table_16` | 1.6 and 2.0 | 0x48 | None; 64-bit 2's-complement checksum |
| `CSE_Layout_Table_17` | 1.7 | 0x40 or 0x48 | `TempPages`, `ELog`, `CSE Redundancy` flag; CRC-32 |

`CSE_Layout_Table_17` [MEA.py:556-638]() adds:
- `TempPagesOffset` / `TempPagesSize`: DRAM cache region for NVM-based images
- `ELogOffset` / `ELogSize`: External Fatal Error Log (present only when `Size >= 0x48`)
- `Flags.Redundancy`: When set, BP1 is backed up in BP2

Both variants share the same partition descriptor layout:

```
DataOffset / DataSize
BP1Offset  / BP1Size
BP2Offset  / BP2Size
BP3Offset  / BP3Size
BP4Offset  / BP4Size
BP5Offset  / BP5Size
```

The pipeline reads these offset/size pairs to locate the appropriate Boot Partition for further traversal.

Sources: [MEA.py:507-638]()

---

## Stage 7: CSE File Table and VFS

### CSE File Table (FTBL / EFST)

After the Layout Table has identified the active boot partition, the pipeline searches for the CSE File Table — either `FTBL` (File Table) or `EFST` (Extended File System Table). This structure is the internal directory of the CSE VFS.

`FileTable.dat` provides the external CSE File Table structure data that `MEA.py` loads at runtime to correctly interpret file entries. Without this file, VFS traversal cannot proceed. See [FileTable.dat](#4.2) for details.

### CSE Virtual File System (VFS)

With the FTBL/EFST resolved, the pipeline enumerates VFS entries — individual modules and configuration files bundled within the firmware.

Behavior depends on the `-unp86` flag (`MEA_Param.cse_unpack`):

| Mode | Behavior |
|---|---|
| Without `-unp86` | VFS is traversed for metadata only; no files are written |
| With `-unp86` | All resolvable files are extracted; compressed payloads are decompressed using Huffman tables from `Huffman.dat` |

See [Huffman.dat](#4.1) for details on the decompression step.

Sources: [README.md:38-47](), [MEA.py:130-133]()

---

## Stage 8: GSC OROM-PCIR Branch

This branch handles Graphics System Controller (GSC) Option ROM images, which do not use FPT or BPDT structures.

### Detection

The Option ROM is identified by the `0xAA55` signature at `GSC_OROM_Header.Signature` [MEA.py:433-464](). The associated PCI Data block `GSC_OROM_PCI_Data` [MEA.py:466-505]() is at the offset given by `GSC_OROM_Header.PCIDataHdrOff` and carries the `PCIR` 4-byte signature.

### GSC Structure Set

| Class | Role |
|---|---|
| `GSC_Info_FWI` | Firmware Image Info: version, `FWType`, `FWSKU`, `ARBSVN`, `TCBSVN`, `VCN` |
| `GSC_Info_IUP` | Independent Update Partition Info: name, `SVN`, `VCN` |
| `GSC_OROM_Header` | Option ROM image header: image size, `EFIImageOffset`, `PCIDataHdrOff`, `OROMPayloadOff` |
| `GSC_OROM_PCI_Data` | PCI Data: `VEN_ID`, `DEV_ID`, `CodeType`, `LastImageMark` |

`GSC_OROM_PCI_Data.CodeType` is resolved through the `pcir_code_types` lookup to a payload type (PC-AT, EFI, Open Firmware, etc.).

`GSC_OROM_PCI_Data.LastImageMark` bit 7 indicates whether this is the last image in a chained OROM sequence.

With `-unp86`, VBT (Video BIOS Table) and EFI Option ROM payloads are extracted from the OROM payload area.

Sources: [MEA.py:358-505]()

---

## Stage 9: Metadata Extraction

Regardless of parsing branch, `MEA.py` assembles a metadata record from both the `MEA.dat` lookup result and parsed binary structures.

| Metadata field | Primary source |
|---|---|
| Family | `MEA.dat` section header |
| Version | `MEA.dat` entry / manifest header |
| SKU | `MEA.dat` entry / `GSC_Info_FWI.FWSKU` |
| Date | Manifest header |
| Platform | `MEA.dat` entry |
| Release | `MEA.dat` entry (`PRD`, `PRE`) |
| Type | `MEA.dat` entry (`EXTR`, `RGN`) |
| SVN | `GSC_Info_FWI.ARBSVN` / CSE extension |
| VCN | `GSC_Info_FWI.VCN` / CSE extension |
| Size | FPT entry / manifest |
| Health | `MEA.dat` entry suffix (`-Y`, `-N`) |
| RSA Signature | Manifest header |
| Checksum | FPT / BPDT header field |

Sources: [README.md:38-68](), [MEA.py:358-431]()

---

## Code Entity Reference

**Diagram: Pipeline Stages Mapped to ctypes Classes**

```mermaid
flowchart TD
    subgraph "FPT_Parsing"
        A1["FPT_Pre_Header\noptional ROM-Bypass prefix"]
        A2["FPT_Header\nv1.0 and v2.0"]
        A3["FPT_Header_21\nv2.1 with CRC-32"]
        A4["FPT_Entry\nper-partition descriptor"]
        A1 --> A2
        A1 --> A3
        A2 --> A4
        A3 --> A4
    end

    subgraph "BPDT_Parsing"
        B1["BPDT_Header_1\nIFWI 1.6 and 2.0"]
        B2["BPDT_Header_2\nIFWI 1.7 with redundancy"]
        B3["BPDT_Entry\nsub-partition descriptor"]
        B1 --> B3
        B2 --> B3
    end

    subgraph "Layout_Table"
        C1["CSE_Layout_Table_16\nIFWI 1.6 and 2.0"]
        C2["CSE_Layout_Table_17\nIFWI 1.7 with ELog and TempPages"]
    end

    subgraph "GSC_OROM"
        D1["GSC_Info_FWI\nFW version, type, SKU, SVN, VCN"]
        D2["GSC_Info_IUP\nIUP name, SVN, VCN"]
        D3["GSC_OROM_Header\nAA55 signature, image size, offsets"]
        D4["GSC_OROM_PCI_Data\nPCIR signature, VEN_ID, DEV_ID"]
        D3 --> D4
    end

    A4 -->|"IFWI partition"| C1
    B3 -->|"sub-partition offsets"| C1
    B3 -->|"sub-partition offsets"| C2
    C1 --> FTBL["FTBL / EFST\nCSE File Table\nresolved via FileTable.dat"]
    C2 --> FTBL
    FTBL --> VFS["CSE VFS\ndecompressed via Huffman.dat"]
```

Sources: [MEA.py:170-356](), [MEA.py:358-505](), [MEA.py:507-638](), [MEA.py:641-793]()

### Quick Reference: Class to Line Numbers

| Class | Location | Role |
|---|---|---|
| `FPT_Pre_Header` | [MEA.py:170-191]() | ROM-Bypass prefix before `$FPT` |
| `FPT_Header` | [MEA.py:193-233]() | FPT header v1.0 / v2.0 |
| `FPT_Header_21` | [MEA.py:235-284]() | FPT header v2.1 |
| `FPT_Entry` | [MEA.py:298-356]() | One FPT partition entry |
| `GSC_Info_FWI` | [MEA.py:358-408]() | GSC firmware image info |
| `GSC_Info_IUP` | [MEA.py:410-431]() | GSC IUP info |
| `GSC_OROM_Header` | [MEA.py:433-464]() | GSC Option ROM image header |
| `GSC_OROM_PCI_Data` | [MEA.py:466-505]() | GSC Option ROM PCI Data block |
| `CSE_Layout_Table_16` | [MEA.py:507-554]() | IFWI 1.6/2.0 layout table |
| `CSE_Layout_Table_17` | [MEA.py:556-638]() | IFWI 1.7 layout table |
| `BPDT_Header_1` | [MEA.py:641-682]() | BPDT header for IFWI 1.6/2.0 |
| `BPDT_Header_2` | [MEA.py:684-740]() | BPDT header for IFWI 1.7 |
| `BPDT_Entry` | [MEA.py:742-793]() | One BPDT sub-partition entry |
| `MEA_Param` | [MEA.py:105-156]() | Command-line flag container |

---

## Unknown Firmware Handling

When no `MEA.dat` entry matches the computed hash, `MEA.py` reports the firmware as new or unknown. The pipeline continues structural parsing regardless, but the identity fields (version, SKU, etc.) are derived from binary structures alone rather than from the database.

The `-pdb` flag (`db_print_new`) writes the computed DB name string to a file; `-dbn` (`give_db_name`) renames the input file to that string. Both are used to prepare new firmware for submission to the community repository.

Sources: [MEA.py:105-156](), [README.md:75-77]()

---

## Display Control: `-dfpt`

When `MEA_Param.fpt_disp` is `True` (set by `-dfpt`), the pipeline calls the `hdr_print_*` or `gsc_print` method on each parsed header and prints the resulting table to the console. The methods involved are:

| Structure | Display method |
|---|---|
| `FPT_Pre_Header` | `hdr_print_cse()` |
| `FPT_Header` | `hdr_print_cse()` |
| `FPT_Header_21` | `hdr_print_cse()` |
| `FPT_Entry` | `hdr_print_cse()` |
| `CSE_Layout_Table_16` | `hdr_print()` |
| `CSE_Layout_Table_17` | `hdr_print()` |
| `BPDT_Header_1` | `hdr_print()` |
| `BPDT_Header_2` | `hdr_print()` |
| `BPDT_Entry` | `hdr_print()` |
| `GSC_OROM_Header` | `gsc_print()` |
| `GSC_OROM_PCI_Data` | `gsc_print()` |

All methods return a `pltable` table object that is printed to the console using the `ext_table` helper.

Sources: [MEA.py:180-191](), [MEA.py:213-233](), [MEA.py:257-277](), [MEA.py:312-332](), [MEA.py:387-408](), [MEA.py:421-431](), [MEA.py:449-464](), [MEA.py:486-505](), [MEA.py:530-554](), [MEA.py:588-621](), [MEA.py:666-721](), [MEA.py:755-771]()

---

# Page: Firmware Structures

# Firmware Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FileTable.dat](FileTable.dat)
- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This page is a reference for every binary firmware structure that ME Analyzer parses. Each structure is mapped to the corresponding `ctypes` class in `MEA.py` and its field layout is documented. Structures are organized by layer, matching the order in which the parser encounters them when traversing a firmware image.

This page covers structure definitions only. For the step-by-step logic that uses these structures, see [Firmware Analysis Pipeline](#3.2). For the role of `FileTable.dat` in resolving FTBL/EFST entries during VFS unpacking, see [FileTable.dat](#4.2). For `Huffman.dat` used during compressed module extraction, see [Huffman.dat](#4.1).

All structure classes are defined in `MEA.py` as subclasses of `ctypes.LittleEndianStructure` with `_pack_ = 1` (no padding). The primitive type aliases are set at [MEA.py:71-75]():

| Alias | ctypes type | Width |
|---|---|---|
| `char` | `ctypes.c_char` | 1 byte |
| `uint8_t` | `ctypes.c_ubyte` | 1 byte |
| `uint16_t` | `ctypes.c_ushort` | 2 bytes |
| `uint32_t` | `ctypes.c_uint` | 4 bytes |
| `uint64_t` | `ctypes.c_uint64` | 8 bytes |

---

## Overall Structure Hierarchy

The diagram below maps firmware layout concepts to their `ctypes` class names.

**Firmware parsing layer map**

```mermaid
graph TD
    FW["Firmware Image (binary)"]

    FW --> ROMB["ROM-Bypass Header\nFPT_Pre_Header"]
    FW --> FPT["Flash Partition Table\nFPT_Header / FPT_Header_21"]
    FPT --> FPTE["Partition Entry\nFPT_Entry"]

    FPTE --> LT16["CSE Layout Table 1.6/2.0\nCSE_Layout_Table_16"]
    FPTE --> LT17["CSE Layout Table 1.7\nCSE_Layout_Table_17"]

    LT16 --> BP["Boot Partition"]
    LT17 --> BP
    BP --> BPDT1["BPDT Header v1.6/2.0\nBPDT_Header_1"]
    BP --> BPDT2["BPDT Header v1.7\nBPDT_Header_2"]
    BPDT1 --> BPDTE["BPDT Entry\nBPDT_Entry"]
    BPDT2 --> BPDTE

    BPDTE --> MAN0["Manifest Pre-CSE\nMN2_Manifest_R0"]
    BPDTE --> MAN1["Manifest CSE R1\nMN2_Manifest_R1"]
    BPDTE --> MAN2["Manifest CSE R2\nMN2_Manifest_R2"]

    MAN1 --> CPDH1["CPD Header R1\nCPD_Header_R1"]
    MAN1 --> CPDH2["CPD Header R2\nCPD_Header_R2"]
    MAN2 --> CPDH2
    CPDH1 --> CPDE["CPD Entry\nCPD_Entry"]
    CPDH2 --> CPDE

    CPDE --> MFSVOL["MFS Volume Header\nMFS_Volume_Header"]
    MFSVOL --> MFSPG["MFS Page Header\nMFS_Page_Header"]
    MFSVOL --> MFSCFG["MFS Config Record\nMFS_Config_Record_0x1C"]

    FW --> OROM["GSC OROM Header\nGSC_OROM_Header"]
    OROM --> PCI["GSC OROM PCI Data\nGSC_OROM_PCI_Data"]
    FW --> GSCFWI["GSC FW Image Info\nGSC_Info_FWI"]
    FW --> GSCIUP["GSC IUP Info\nGSC_Info_IUP"]
```

Sources: [MEA.py:169-1363]()

---

## Flash Partition Table (FPT)

The FPT is located at the start of a firmware image (after an optional ROM-Bypass header). It is identified by the 4-byte tag `$FPT`. The FPT header is followed by a sequential array of `FPT_Entry` records.

### FPT Pre-Header (ROM-Bypass)

**Class:** `FPT_Pre_Header` — [MEA.py:170-191]()

This 16-byte structure precedes the FPT header when ROM-Bypass instructions are present. Fields with value `0x00000000` or `0xFFFFFFFF` are treated as N/A (non-ROMB or IFWI extracted images).

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `ROMB_Instr_0` | `uint32_t` | ROM-Bypass instruction 0 |
| 0x04 | `ROMB_Instr_1` | `uint32_t` | |
| 0x08 | `ROMB_Instr_2` | `uint32_t` | |
| 0x0C | `ROMB_Instr_3` | `uint32_t` | |

Sources: [MEA.py:170-191]()

---

### FPT Header — v2.0

**Class:** `FPT_Header` — [MEA.py:193-233]()

Total size: 0x20 bytes. Used by most Engine and Graphics firmware.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Tag` | `char[4]` | `$FPT` |
| 0x04 | `NumPartitions` | `uint32_t` | Count of `FPT_Entry` records following |
| 0x08 | `HeaderVersion` | `uint8_t` | |
| 0x09 | `EntryVersion` | `uint8_t` | |
| 0x0A | `HeaderLength` | `uint8_t` | Header size in bytes |
| 0x0B | `HeaderChecksum` | `uint8_t` | |
| 0x0C | `FlashCycleLife` | `uint16_t` | `TicksToAdd` at CSE |
| 0x0E | `FlashCycleLimit` | `uint16_t` | `TokensToAdd` at CSE |
| 0x10 | `UMASize` | `uint32_t` | Reserved at CSE |
| 0x14 | `Flags` | `uint32_t` | Flash layout type (`FLASH_LAYOUT_TYPES`) |
| 0x18 | `FitMajor` | `uint16_t` | Flash Image Tool version (major) |
| 0x1A | `FitMinor` | `uint16_t` | |
| 0x1C | `FitHotfix` | `uint16_t` | |
| 0x1E | `FitBuild` | `uint16_t` | |

Sources: [MEA.py:193-233]()

---

### FPT Header — v2.1

**Class:** `FPT_Header_21` — [MEA.py:235-284]()

Total size: 0x20 bytes. `HeaderVersion` = `0x21`. The `HeaderChecksum` field is a CRC-32 over header + entries (with the checksum field set to 0). When `FPT Redundancy` flag is set, a backup copy of `$FPT` is kept at offset `0x1000`.

**Flags bitfield:** `FPT_Header_21_Flags` / `FPT_Header_21_GetFlags` — [MEA.py:286-296]()

| Bit | Field | Notes |
|----|-------|-------|
| 0 | `Redundancy` | FPT redundancy enabled |
| 1–7 | `Reserved` | |

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Tag` | `char[4]` | `$FPT` |
| 0x04 | `NumPartitions` | `uint32_t` | |
| 0x08 | `HeaderVersion` | `uint8_t` | `0x21` |
| 0x09 | `EntryVersion` | `uint8_t` | |
| 0x0A | `HeaderLength` | `uint8_t` | |
| 0x0B | `Flags` | `uint8_t` | See `FPT_Header_21_Flags` |
| 0x0C | `TicksToAdd` | `uint16_t` | |
| 0x0E | `TokensToAdd` | `uint16_t` | |
| 0x10 | `SPSFlags` | `uint32_t` | Unknown/Unused |
| 0x14 | `HeaderChecksum` | `uint32_t` | CRC-32 |
| 0x18–0x1F | `FitMajor/Minor/Hotfix/Build` | `uint16_t` ×4 | Flash Image Tool version |

Sources: [MEA.py:235-296]()

---

### FPT Entry

**Class:** `FPT_Entry` — [MEA.py:298-356]()

Each entry is 0x20 bytes. The array of entries begins immediately after the FPT header.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Name` | `char[4]` | Partition name (e.g. `FTPR`, `MFS`) |
| 0x04 | `Owner` | `char[4]` | Reserved at CSE |
| 0x08 | `Offset` | `uint32_t` | Partition offset in image |
| 0x0C | `Size` | `uint32_t` | Partition size in bytes |
| 0x10 | `StartTokens` | `uint32_t` | Reserved at CSE |
| 0x14 | `MaxTokens` | `uint32_t` | Reserved at CSE |
| 0x18 | `ScratchSectors` | `uint32_t` | Reserved at CSE |
| 0x1C | `Flags` | `uint32_t` | See `FPT_Entry_Flags` |

**Flags bitfield:** `FPT_Entry_Flags` / `FPT_Entry_GetFlags` — [MEA.py:341-356]()

| Bits | Field | Notes |
|------|-------|-------|
| 0–6 | `Type` | Partition type (`PARTITION_TYPES`): 0=Code, 1=Data |
| 7 | `CopyToDramCache` | Copy to persistent DRAM cache |
| 8–14 | `Reserved0` | |
| 15 | `BuiltWithLength1` | Flash building tool indicator |
| 16 | `BuiltWithLength2` | Flash building tool indicator |
| 17–23 | `Reserved1` | |
| 24–31 | `EntryValid` | `0xFF` = invalid entry |

Sources: [MEA.py:298-356]()

---

## Boot Partition Descriptor Table (BPDT)

The BPDT appears at the start of each boot partition identified in the CSE Layout Table. It is also the entry point for IFWI images (firmware images with no FPT). Two header variants exist depending on IFWI generation.

**BPDT signature values:**

| Signature | Meaning |
|-----------|---------|
| `0xAA550000` | Primary / Boot (Green) |
| `0xAA55AA00` | Recovery (Yellow) |

### BPDT Header — v1.6 / v2.0

**Class:** `BPDT_Header_1` — [MEA.py:641-682]()

Total size: 0x18 bytes. Used at IFWI 1.6 and 2.0 platforms. `BPDTVersion` = `1`. Checksum is an XOR of the redundant block such that `XOR(block + checksum) = 0`.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `uint32_t` | See table above |
| 0x04 | `DescCount` | `uint16_t` | Min 6 entries |
| 0x06 | `BPDTVersion` | `uint16_t` | 1 |
| 0x08 | `Reserved` | `uint16_t` | |
| 0x0A | `Checksum` | `uint16_t` | XOR checksum |
| 0x0C | `IFWIVersion` | `uint32_t` | Unique build-server mark |
| 0x10–0x17 | `FitMajor/Minor/Hotfix/Build` | `uint16_t` ×4 | |

Sources: [MEA.py:641-682]()

---

### BPDT Header — v1.7

**Class:** `BPDT_Header_2` — [MEA.py:684-740]()

Total size: 0x18 bytes. Used at IFWI 1.7 platform. `BPDTVersion` = `2`. Checksum is CRC-32 of the entire BPDT (header + entries) excluding the `Signature` field.

**Flags bitfield:** `BPDT_Header_2_Flags` / `BPDT_Header_2_GetFlags` — [MEA.py:730-740]()

| Bit | Field | Notes |
|----|-------|-------|
| 0 | `BPDT_R_S` | BPDT redundancy support |
| 1–7 | `Reserved` | |

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `uint32_t` | |
| 0x04 | `DescCount` | `uint16_t` | |
| 0x06 | `BPDTVersion` | `uint8_t` | 2 |
| 0x07 | `BPDTConfig` | `uint8_t` | See `BPDT_Header_2_Flags` |
| 0x08 | `Checksum` | `uint32_t` | CRC-32 |
| 0x0C | `IFWIVersion` | `uint32_t` | |
| 0x10–0x17 | `FitMajor/Minor/Hotfix/Build` | `uint16_t` ×4 | |

Sources: [MEA.py:684-740]()

---

### BPDT Entry

**Class:** `BPDT_Entry` — [MEA.py:742-793]()

Each entry is 0x0C bytes. The array immediately follows the BPDT header. The total size of header + entries must be between `0x200` and `0x1000` bytes.

> **Note:** The `Flags` field is believed to be relevant only on APL IFWI 2.0 platforms. On all other IFWI 1.6, 2.0 and 1.7 platforms, the `Type` field is effectively `uint32_t` with no separate `Flags`.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Type` | `uint16_t` | Sub-partition type (see `bpdt_dict`) |
| 0x02 | `Flags` | `uint16_t` | See `BPDT_Entry_Flags` (APL only) |
| 0x04 | `Offset` | `uint32_t` | Sub-partition offset |
| 0x08 | `Size` | `uint32_t` | Sub-partition size |

**Flags bitfield:** `BPDT_Entry_Flags` / `BPDT_Entry_GetFlags` — [MEA.py:780-793]()

| Bit | Field | Notes |
|----|-------|-------|
| 0 | `SplitSubPartitionFirstPart` | 1st part in this LBP, 2nd part in other LBP |
| 1 | `SplitSubPartitionSecondPart` | 1st part in other LBP, 2nd part in this LBP |
| 2 | `CodeSubPartition` | Sub-partition contains directory structure |
| 3 | `UMACachable` | Copied to DRAM cache if required |
| 4–15 | `Reserved` | |

Sources: [MEA.py:742-793]()

---

## CSE Layout Table (LT)

The Layout Table is located at the very beginning of a CSE firmware region. It describes the offsets and sizes of the data partition and up to five boot partitions. Two versions exist, distinguished by additional fields in v1.7.

**Layout Table class relationship to IFWI versions:**

```mermaid
graph LR
    IFWI16["IFWI 1.6"]
    IFWI20["IFWI 2.0"]
    IFWI17["IFWI 1.7"]

    IFWI16 --> LT16["CSE_Layout_Table_16\n0x48 bytes"]
    IFWI20 --> LT16
    IFWI17 --> LT17["CSE_Layout_Table_17\n0x58 bytes (with ELog)"]
```

Sources: [MEA.py:507-638]()

---

### CSE Layout Table — v1.6 / v2.0

**Class:** `CSE_Layout_Table_16` — [MEA.py:507-554]()

Total size: 0x48 bytes. Checksum is a 64-bit 2's complement of the CSE LT (excluding ROM-Bypass instructions); `sum(CSE_LT + Checksum) = 0`.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00–0x0C | `ROMBInstr0–3` | `uint32_t` ×4 | ROM-Bypass vectors |
| 0x10 | `DataOffset` | `uint32_t` | Data partition base address |
| 0x14 | `DataSize` | `uint32_t` | Data partition size |
| 0x18 | `BP1Offset` | `uint32_t` | Boot partition 1 base address |
| 0x1C | `BP1Size` | `uint32_t` | Boot partition 1 size |
| 0x20–0x3F | `BP2–5 Offset/Size` | `uint32_t` ×8 | Boot partitions 2–5 |
| 0x40 | `Checksum` | `uint64_t` | 2's complement integrity check |

Sources: [MEA.py:507-554]()

---

### CSE Layout Table — v1.7

**Class:** `CSE_Layout_Table_17` — [MEA.py:556-638]()

Total size: 0x40 bytes without ELOG extension, 0x58 bytes with ELOG. Adds a `Size` field, a `Flags` byte (with CSE Redundancy bit), a CRC-32 `Checksum`, `TempPages` region, and optional External Fatal Error Log (`ELog`).

When `CSE Redundancy` flag is set, a backup of BP1 is stored in the otherwise empty BP2.

**Flags bitfield:** `CSE_Layout_Table_17_Flags` / `CSE_Layout_Table_17_GetFlags` — [MEA.py:629-638]()

| Bit | Field | Notes |
|----|-------|-------|
| 0 | `Redundancy` | CSE redundancy enabled |
| 1–7 | `Reserved` | |

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00–0x0C | `ROMBInstr0–3` | `uint32_t` ×4 | ROM-Bypass vectors |
| 0x10 | `Size` | `uint16_t` | Layout table size: `0x40` (no ELOG) or `0x48` (with ELOG) |
| 0x12 | `Flags` | `uint8_t` | See `CSE_Layout_Table_17_Flags` |
| 0x13 | `Reserved` | `uint8_t` | |
| 0x14 | `Checksum` | `uint32_t` | CRC-32 of LT pointers (without ROMB) |
| 0x18 | `DataOffset` | `uint32_t` | Data partition base address |
| 0x1C | `DataSize` | `uint32_t` | Data partition size |
| 0x20–0x44 | `BP1–5 Offset/Size` | `uint32_t` ×10 | Boot partitions 1–5 |
| 0x48 | `TempPagesOffset` | `uint32_t` | Temporary pages for DRAM cache |
| 0x4C | `TempPagesSize` | `uint32_t` | 0 for NVM |
| 0x50 | `ELogOffset` | `uint32_t` | External Fatal Error Log (present if Size ≥ 0x48) |
| 0x54 | `ELogSize` | `uint32_t` | |

Sources: [MEA.py:556-638]()

---

## Partition Manifests ($MN2 / $MAN)

Manifests are the cryptographic anchor for each code partition. They carry firmware version, build metadata, and the RSA public key and signature. Three revision classes exist, differing in RSA key size and header format.

**Manifest class to RSA key mapping:**

```mermaid
graph LR
    R0["MN2_Manifest_R0\nPre-CSE\nHeaderVersion 0x10000\nRSA-2048 PKCS1v1.5\nTag: MAN or MN2"]
    R1["MN2_Manifest_R1\nCSE R1\nHeaderVersion 0x10000\nRSA-2048 PKCS1v1.5\nTag: MN2"]
    R2["MN2_Manifest_R2\nCSE R2\nHeaderVersion 0x21000\nRSA-3072 SSA-PSS\nTag: MN2"]

    R0 --> KEY256["RSAPublicKey uint32_t[64]\n256 bytes\nRSASignature uint32_t[64]"]
    R1 --> KEY256
    R2 --> KEY384["RSAPublicKey uint32_t[96]\n384 bytes\nRSASignature uint32_t[96]"]
```

Sources: [MEA.py:795-1042]()

---

### MN2 Manifest — Pre-CSE R0

**Class:** `MN2_Manifest_R0` — [MEA.py:795-833]()

Total size: 0x284 bytes. Used by ME 2–10, TXE 0–2, SPS 1–3.

Key fields: `HeaderVersion` = `0x10000`, `VEN_ID` = `0x8086`, `RSAPublicKey` = `uint32_t[64]`, `RSAExponent`, `RSASignature` = `uint32_t[64]`.

---

### MN2 Manifest — CSE R1

**Class:** `MN2_Manifest_R1` — [MEA.py:835-930]()

Total size: 0x284 bytes. Used by CSE firmware with 2048-bit RSA (PKCS #1 v1.5).

Adds over R0: `HeaderSubType`, `BuildTag`, MEU version fields (`MEU_Major/Minor/Hotfix/Build`, `MEU_Man_Ver`, `MEU_Man_Res`), `GeneralData`, `IPSpecific0–5`.

**Flags bitfield:** `MN2_Manifest_Flags` / `MN2_Manifest_GetFlags` — [MEA.py:1029-1042]()

| Bit | Field | Notes |
|----|-------|-------|
| 0 | `PVBit` | Production-ready bit (CSE) |
| 1–28 | `Reserved` | |
| 29 | `PIDBound` | PID bound (CSE) |
| 30 | `IntelOwned` | Intel-owned (ME 9–10) |
| 31 | `DebugSigned` | Debug-signed firmware |

---

### MN2 Manifest — CSE R2

**Class:** `MN2_Manifest_R2` — [MEA.py:932-1027]()

Total size: 0x384 bytes. Used by later CSE firmware with 3072-bit RSA (SSA-PSS). Structurally identical to R1 except `RSAPublicKey` = `uint32_t[96]` and `RSASignature` = `uint32_t[96]`. `HeaderVersion` = `0x21000`. Maximum manifest size is 4K for MTP+ platforms (2K otherwise).

Sources: [MEA.py:795-1042]()

---

## Code Partition Directory ($CPD)

The Code Partition Directory marks the start of each CSE sub-partition (e.g. `FTPR`, `NFTP`). It contains a list of named module entries, each pointing to its payload within the partition. Two header revisions exist.

```mermaid
graph TD
    CPDH1["CPD_Header_R1\nHeaderVersion 1\nChecksum uint8_t\n(Checksum-8 of Header + Entries)"]
    CPDH2["CPD_Header_R2\nHeaderVersion 2\nChecksum uint32_t\n(CRC-32 of Header + Entries)"]

    CPDH1 --> CPDEntry["CPD_Entry\n12 bytes name + OffsetAttrib + Size + Reserved"]
    CPDH2 --> CPDEntry

    CPDEntry --> OffAttr["CPD_Entry_OffsetAttrib\nbits 0-24: OffsetCPD\nbit 25: IsHuffman\nbits 26-31: Reserved"]
```

Sources: [MEA.py:1161-1259]()

---

### CPD Header — R1

**Class:** `CPD_Header_R1` — [MEA.py:1161-1186]()

Total size: 0x10 bytes.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Tag` | `char[4]` | `$CPD` |
| 0x04 | `NumModules` | `uint32_t` | Count of `CPD_Entry` records |
| 0x08 | `HeaderVersion` | `uint8_t` | 1 |
| 0x09 | `EntryVersion` | `uint8_t` | |
| 0x0A | `HeaderLength` | `uint8_t` | Header size in bytes |
| 0x0B | `Checksum` | `uint8_t` | Checksum-8 (header + entries, checksum=0) |
| 0x0C | `PartitionName` | `char[4]` | Name of the parent partition |

---

### CPD Header — R2

**Class:** `CPD_Header_R2` — [MEA.py:1188-1215]()

Total size: 0x14 bytes. Replaces the single-byte checksum with a CRC-32.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Tag` | `char[4]` | `$CPD` |
| 0x04 | `NumModules` | `uint32_t` | |
| 0x08 | `HeaderVersion` | `uint8_t` | 2 |
| 0x09 | `EntryVersion` | `uint8_t` | |
| 0x0A | `HeaderLength` | `uint8_t` | |
| 0x0B | `Reserved` | `uint8_t` | |
| 0x0C | `PartitionName` | `char[4]` | |
| 0x10 | `Checksum` | `uint32_t` | CRC-32 (header + entries, checksum=0) |

---

### CPD Entry

**Class:** `CPD_Entry` — [MEA.py:1217-1259]()

Each entry is 0x18 bytes.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Name` | `char[12]` | Module name |
| 0x0C | `OffsetAttrib` | `uint32_t` | See `CPD_Entry_OffsetAttrib` |
| 0x10 | `Size` | `uint32_t` | Uncompressed size (for LZMA/Huffman); compressed size is in `CSE_Ext_0A` |
| 0x14 | `Reserved` | `uint32_t` | |

**OffsetAttrib bitfield:** `CPD_Entry_OffsetAttrib` / `CPD_Entry_GetOffsetAttrib` — [MEA.py:1248-1259]()

| Bits | Field | Notes |
|------|-------|-------|
| 0–24 | `OffsetCPD` | Offset of module payload from `$CPD` base |
| 25 | `IsHuffman` | 1 = Huffman compressed (uses `Huffman.dat`) |
| 26–31 | `Reserved` | |

Sources: [MEA.py:1217-1259]()

---

## MFS / Virtual File System (VFS)

The MFS (Management Firmware file System) implements the CSE Virtual File System. It is accessed within the data partition. The parser reads MFS pages, then a volume header, then configuration records describing each file.

**MFS structure parsing chain:**

```mermaid
flowchart TD
    DataPartition["Data Partition (in FPT_Entry)"]
    DataPartition --> MFSPage["MFS_Page_Header\n(per flash page)"]
    MFSPage --> MFSVol["MFS_Volume_Header\n(at volume start)"]
    MFSVol --> MFSCfg["MFS_Config_Record_0x1C\n(per file entry)"]
    MFSVol --> FTBL["FileTable.dat\n(FTBL/EFST resolver)"]
    FTBL --> FileNames["Resolved file names"]
```

Sources: [MEA.py:1261-1418]()

---

### MFS Page Header

**Class:** `MFS_Page_Header` — [MEA.py:1261-1286]()

Total size: 0x12 bytes. One header per flash page.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `uint32_t` | MFS page signature |
| 0x04 | `PageNumber` | `uint32_t` | Sequential page number |
| 0x08 | `EraseCount` | `uint32_t` | Wear-leveling counter |
| 0x0C | `NextErasePage` | `uint16_t` | Next page to erase |
| 0x0E | `FirstChunkIndex` | `uint16_t` | Index of first data chunk |
| 0x10 | `CRC8` | `uint8_t` | CRC-8 of page header |
| 0x11 | `Reserved` | `uint8_t` | |

Sources: [MEA.py:1261-1286]()

---

### MFS Volume Header

**Class:** `MFS_Volume_Header` — [MEA.py:1288-1317]()

Total size: 0x0E bytes. Contains FTBL dictionary/platform identifiers used to select the correct `FileTable.dat` entry. When `(FTBLDictionary, FTBLPlatform, FTBLReserved) == (1, 0, 0)`, the volume uses a legacy format and the `FTBLDictionary` field is treated as a revision number instead.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `uint32_t` | MFS volume signature |
| 0x04 | `FTBLDictionary` | `uint8_t` | FTBL dictionary ID (e.g. 0x0A=CON, 0x0B=COR, 0x0C=SLM) |
| 0x05 | `FTBLPlatform` | `uint8_t` | FTBL platform ID (e.g. 0x01=ICP, 0x02=CMP, 0x03=LKF) |
| 0x06 | `FTBLReserved` | `uint16_t` | |
| 0x08 | `VolumeSize` | `uint32_t` | Total volume size (System + Data) |
| 0x0C | `FileRecordCount` | `uint16_t` | Number of file records supported by FAT |

Sources: [MEA.py:1288-1317]()

---

### MFS Configuration Record

**Class:** `MFS_Config_Record_0x1C` — [MEA.py:1319-1418]()

Total size: 0x1C bytes. Describes a single file or directory entry in the MFS configuration table.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `FileName` | `char[12]` | File or directory name |
| 0x0C | `Reserved` | `uint16_t` | |
| 0x0E | `AccessMode` | `uint16_t` | Unix rights + integrity/encryption/anti-replay flags |
| 0x10 | `DeployOptions` | `uint16_t` | OEM/MCA configurable flags |
| 0x12 | `FileSize` | `uint16_t` | |
| 0x14 | `OwnerUserID` | `uint16_t` | |
| 0x16 | `OwnerGroupID` | `uint16_t` | |
| 0x18 | `FileOffset` | `uint32_t` | Offset within the volume |

**AccessMode flags** (decoded via `MFS_Config_Record_GetAccess`): Unix 9-bit permissions (`rwxrwxrwx`), plus `Integrity`, `Encryption`, `AntiReplay`, `RecordType` (File=0 / Folder=1), and `Unknown`.

Sources: [MEA.py:1319-1418]()

---

## GSC Structures

Graphics System Controller (GSC) firmware uses a separate set of structures for its firmware image info, independent update partitions, and Option ROM images.

**GSC structure overview:**

```mermaid
graph TD
    GSCImage["GSC Firmware Image"]
    GSCImage --> FWI["GSC_Info_FWI\n(gsc_fwu_fw_image_data)\nProject, Version, FWType, FWSKU\nARBSVN, TCBSVN, VCN"]
    GSCImage --> IUP["GSC_Info_IUP\n(gsc_fwu_iup_data)\nName, SVN, VCN"]
    GSCImage --> OROMH["GSC_OROM_Header\n(oprom_header_ext_v2)\nSignature 0xAA55\nImageSize, EFIImageOffset\nPCIDataHdrOff, OROMPayloadOff"]
    OROMH --> PCIR["GSC_OROM_PCI_Data\n(oprom_pci_data)\nSignature PCIR\nVEN_ID, DEV_ID\nCodeType, LastImageMark"]
```

Sources: [MEA.py:358-505]()

---

### GSC Firmware Image Info

**Class:** `GSC_Info_FWI` — [MEA.py:358-408]()

Total size: 0x20 bytes. Referenced from `igsc_system.h` as `gsc_fwu_fw_image_data`.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Project` | `char[4]` | Project name (e.g. `DG1\0`) |
| 0x04 | `Hotfix` | `uint16_t` | Project hotfix |
| 0x06 | `Build` | `uint16_t` | Project build |
| 0x08 | `GSCMajor` | `uint16_t` | |
| 0x0A | `GSCMinor` | `uint16_t` | |
| 0x0C | `GSCHotfix` | `uint16_t` | |
| 0x0E | `GSCBuild` | `uint16_t` | |
| 0x10 | `Flags` | `uint16_t` | Unknown |
| 0x12 | `FWType` | `uint8_t` | See `CSE_Ext_0F_R2_GetFWType` |
| 0x13 | `FWSKU` | `uint8_t` | See `CSE_Ext_0F_R2_GetFWSKU` |
| 0x14 | `ARBSVN` | `uint32_t` | Anti-Rollback Security Version Number |
| 0x18 | `TCBSVN` | `uint32_t` | TCB Security Version Number |
| 0x1C | `VCN` | `uint32_t` | Version Control Number |

> The `FWType` and `FWSKU` fields share the same bitfield definitions as `CSE_Ext_0F_R2` and `CSE_Ext_23`.

---

### GSC Independent Update Partition Info

**Class:** `GSC_Info_IUP` — [MEA.py:410-431]()

Total size: 0x10 bytes. Referenced from `igsc_system.h` as `gsc_fwu_iup_data`.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Name` | `char[4]` | IUP name (e.g. `OROM`) |
| 0x04 | `Flags` | `uint16_t` | Unknown |
| 0x06 | `Reserved` | `uint16_t` | |
| 0x08 | `SVN` | `uint32_t` | Security Version Number |
| 0x0C | `VCN` | `uint32_t` | Version Control Number |

---

### GSC Option ROM Image Header

**Class:** `GSC_OROM_Header` — [MEA.py:433-464]()

Total size: 0x1C bytes. Referenced from `igsc_oprom.h` as `oprom_header_ext_v2`. Identified by `Signature` = `0xAA55`. `ImageSize` is in 512-byte units.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `uint16_t` | `0xAA55` |
| 0x02 | `ImageSize` | `uint16_t` | Multiples of 512, includes headers |
| 0x04 | `InitFuncEntrPnt` | `uint32_t` | Init function entry point |
| 0x08 | `SubSystem` | `uint16_t` | |
| 0x0A | `MachineType` | `uint16_t` | |
| 0x0C | `CompressionType` | `uint16_t` | |
| 0x0E | `Reserved` | `uint64_t` | |
| 0x16 | `EFIImageOffset` | `uint16_t` | Offset to EFI image |
| 0x18 | `PCIDataHdrOff` | `uint16_t` | Offset to PCI data structure |
| 0x1A | `OROMPayloadOff` | `uint16_t` | Offset to OROM payload |

---

### GSC Option ROM PCI Data

**Class:** `GSC_OROM_PCI_Data` — [MEA.py:466-505]()

Total size: 0x1C bytes. Referenced from `igsc_oprom.h` as `oprom_pci_data`. Identified by `Signature` = `PCIR`. `ImageSize` is in 512-byte units.

| Offset | Field | Type | Notes |
|--------|-------|------|-------|
| 0x00 | `Signature` | `char[4]` | `PCIR` |
| 0x04 | `VEN_ID` | `uint16_t` | PCI Vendor ID |
| 0x06 | `DEV_ID` | `uint16_t` | PCI Device ID |
| 0x08 | `DevListPointer` | `uint16_t` | |
| 0x0A | `PCIDataHdrLen` | `uint16_t` | Header size |
| 0x0C | `PCIDataHdrRev` | `uint8_t` | Header revision |
| 0x0D | `ClassCode` | `uint8_t[3]` | PCI class code |
| 0x10 | `ImageSize` | `uint16_t` | Multiples of 512 |
| 0x12 | `RevisionLevel` | `uint16_t` | |
| 0x14 | `CodeType` | `uint8_t` | See `pcir_code_types` dict |
| 0x15 | `LastImageMark` | `uint8_t` | Bit 7 = last image in chain |
| 0x16 | `MaxRuntimeImgLen` | `uint16_t` | |
| 0x18 | `ConfUtlCodHdrPtr` | `uint16_t` | Config utility code header pointer |
| 0x1A | `DMTFCLPEntPntPtr` | `uint16_t` | DMTF CLP entry point pointer |

Sources: [MEA.py:433-505]()

---

## Supporting Structures

### Pre-CSE SKU Attributes

**Class:** `SKU_Attributes` — [MEA.py:1044-1105]()

Present in older ME firmware. Identified by tag `$SKU`. `FWSKUAttrib` is a 64-bit field (32-bit for ME 2–6 and SPS 1–3) parsed with `SKU_Attributes_Flags` / `SKU_Attributes_GetFlags` using a `BigEndianStructure`.

Key bitfield fields: `Patsburg` (ME 7–8), `SKUType` (Corporate/Consumer/Slim, ME 9–10), `SKUSize` (size × 0.5 MB, ME 7–10 / TXE 0–2).

### Module Entry Headers

| Class | Size | Notes |
|---|---|---|
| `MME_Header_Old` | 0x50 bytes | Old `$MME` module header; includes GUID and SHA-1 hash [MEA.py:1107-1123]() |
| `MME_Header_New` | 0x60 bytes | New `$MME` module header; includes SHA-256 hash, compressed/uncompressed sizes [MEA.py:1125-1143]() |

### Multi-Chip Package Header

**Class:** `MCP_Header` — [MEA.py:1145-1159]()

`$MCP` tag. Contains code size, offset from `$MN2`, offset from `$FPT`, and a SHA-256 hash. Size is 0x38 bytes for ME 7 and 0x44 bytes for ME 8–10.

Sources: [MEA.py:1044-1159]()

---

## Display Method Reference

Every structure class that participates in `--dfpt` output implements a display method. These methods build a two-column table (Field / Value) via the `ext_table` helper.

| Class | Display method |
|---|---|
| `FPT_Pre_Header` | `hdr_print_cse()` |
| `FPT_Header` | `hdr_print_cse()` |
| `FPT_Header_21` | `hdr_print_cse()` |
| `FPT_Entry` | `hdr_print_cse()` |
| `BPDT_Header_1` | `hdr_print()` |
| `BPDT_Header_2` | `hdr_print()` |
| `BPDT_Entry` | `hdr_print()` |
| `CSE_Layout_Table_16` | `hdr_print()` |
| `CSE_Layout_Table_17` | `hdr_print()` |
| `MN2_Manifest_R1` | `hdr_print_cse()` |
| `MN2_Manifest_R2` | `hdr_print_cse()` |
| `CPD_Header_R1` | `hdr_print()` |
| `CPD_Header_R2` | `hdr_print()` |
| `CPD_Entry` | `hdr_print()` |
| `MFS_Page_Header` | `mfs_print()` |
| `MFS_Volume_Header` | `mfs_print()` |
| `MFS_Config_Record_0x1C` | `mfs_print()` |
| `GSC_Info_FWI` | `gsc_print()` |
| `GSC_Info_IUP` | `gsc_print()` |
| `GSC_OROM_Header` | `gsc_print()` |
| `GSC_OROM_PCI_Data` | `gsc_print()` |

The `-dfpt` flag triggers display of FPT, BPDT, OROM, and CSE/GSC Layout Table info during analysis. See [Command-Line Reference](#3.1).

Sources: [MEA.py:170-505](), [MEA.py:507-793](), [MEA.py:1161-1418]()

---

# Page: Supporting Data Files

# Supporting Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FileTable.dat](FileTable.dat)
- [Huffman.dat](Huffman.dat)
- [README.md](README.md)

</details>



This page describes the three `.dat` files that ME Analyzer requires to operate, explains the distinct role each file plays, and documents why all three must be present alongside `MEA.py`. For a detailed treatment of `MEA.dat` specifically, see [Firmware Database (MEA.dat)](#2). For deeper coverage of `Huffman.dat` see [Huffman.dat](#4.1), and for `FileTable.dat` see [FileTable.dat](#4.2).

---

## Overview

ME Analyzer ships as exactly four files:

| File | Role |
|---|---|
| `MEA.py` | Main analysis script |
| `MEA.dat` | Firmware identity database — unique keys, family/version/SKU/health metadata |
| `Huffman.dat` | Huffman code tables — lossless decompression of CSE firmware payloads |
| `FileTable.dat` | CSE File Table reference data — resolves files within the VFS (FTBL/EFST structures) |

[README.md:134-134]()

All three `.dat` files must reside in the same directory as `MEA.py`. If any file is absent, the functionality that depends on it will be unavailable or `MEA.py` will abort with an error at startup. The three files serve independent functions and are consumed at different stages of the analysis pipeline.

---

## Role of Each File in the Pipeline

The diagram below maps each data file to the pipeline stage it supports and the command-line flag that triggers it.

**Diagram: Data files and their pipeline entry points**

```mermaid
flowchart TD
    FW["Firmware input file"]

    FW --> FamilyDetect["Family Detection\n(always active)"]
    FW --> StructParse["Structural Parsing\n(always active)"]
    FW --> UnpackFlag["Unpacking\n(-unp86 flag)"]

    MEAdat["MEA.dat"] -->|"unique keys + metadata"| FamilyDetect
    MEAdat -->|"RSA / checksum reference"| StructParse

    StructParse --> FTBL["CSE File Table\nFTBL / EFST"]
    FTBL -->|"file ID lookup"| FileTabledat["FileTable.dat"]
    FileTabledat --> VFS["CSE Virtual File System\nVFS output"]

    UnpackFlag --> HuffDecode["Huffman payload decode"]
    HuffDecode -->|"code tables"| Huffmandat["Huffman.dat"]
    Huffmandat --> UnpackedFiles["Unpacked CSE / GSC / IUP files"]
```

Sources: [README.md:38-47](), [README.md:121-134]()

---

## Functional Dependency Summary

The table below shows which operations are blocked when a file is missing.

| Missing file | Operations lost |
|---|---|
| `MEA.dat` | Family detection, firmware classification, unknown-firmware flagging, RSA/checksum validation — effectively the entire analysis |
| `Huffman.dat` | Decompression of CSE/GSC firmware payloads during `-unp86` unpacking |
| `FileTable.dat` | Resolving named files within the CSE Virtual File System (VFS) during `-unp86` unpacking |

All three are required for a complete run with `-unp86`. Without `Huffman.dat` or `FileTable.dat`, basic identification and metadata reporting still works, but unpacking is incomplete or impossible.

---

## MEA.dat

`MEA.dat` is the primary identity database. It stores unique signature keys that allow `MEA.py` to identify every known Engine, Graphics, and Independent firmware variant, together with associated metadata (family, version, SKU, release, SVN, VCN, health status, RSA signature data, and checksums).

It is consulted during the first stage of analysis on every firmware file. See [Firmware Database (MEA.dat)](#2) for a full description.

---

## Huffman.dat

`Huffman.dat` contains the Huffman coding tables used to decompress code partitions inside CSE and GSC firmware images. CSE firmware payloads are compressed with a lossless Huffman scheme; the tables needed to reverse this compression are stored externally in `Huffman.dat` rather than embedded in `MEA.py`.

This file is only accessed when the `-unp86` flag is active. See [Huffman.dat](#4.1) for full details.

---

## FileTable.dat

`FileTable.dat` is a JSON-encoded reference database for CSE File Table (`FTBL`) and Extended File System Table (`EFST`) structures. Each entry in the file maps a numeric file ID (as found in the VFS) to a filesystem path and a set of metadata attributes. `MEA.py` uses this mapping to assign human-readable paths to the binary file records encountered during VFS traversal.

**Diagram: FileTable.dat JSON structure to VFS resolution**

```mermaid
flowchart LR
    VFS_record["VFS binary record\ncontains: file_id hex"]

    VFS_record -->|"lookup by file_id"| FTBLblock["FileTable.dat\nJSON key path:\nversion → variant → FTBL → file_id"]

    FTBLblock -->|"returns"| PathMeta["VFS path string\ne.g. /home/amt/rtfd/UUID\n+ size, owner, permissions flags"]

    PathMeta --> UnpackedFile["Named output file\nunder -unp86"]
```

Sources: [FileTable.dat:1-10]()

### FileTable.dat JSON Schema

The file is organized as a three-level JSON object:

```
{
  "<firmware_version>" : {
    "<firmware_variant>" : {
      "FTBL" : {
        "<file_id_hex>" : "<vfs_path>,<flags...>",
        ...
      }
    }
  }
}
```

A concrete excerpt from the file:

[FileTable.dat:1-15]()

For example, the key path `"01" → "0A" → "FTBL" → "10002000"` resolves to:

```
/home/ish_srv/bios2ish,1,0,0,3592,0,61,256,384
```

The comma-separated value encodes: VFS path, integrity flag, encryption flag, anti-replay flag, maximum size, quota owner, partition owner, file index, and access permissions.

**Diagram: FileTable.dat key hierarchy matched to binary structures**

```mermaid
graph TD
    FTdat["FileTable.dat\n(JSON file)"]

    FTdat --> VersionKey["version key\ne.g. \"01\""]
    VersionKey --> VariantKey["variant key\ne.g. \"0A\""]
    VariantKey --> FTBLKey["structure type key\n\"FTBL\" or \"EFST\""]
    FTBLKey --> FileIDKey["file ID key\ne.g. \"10002000\""]
    FileIDKey --> ValueStr["value string\npath,int_flag,enc_flag,ar_flag,\nmax_size,quota,owner,idx,perms"]

    VFSstruct["CSE_VFS binary\nfile entry in firmware"]
    VFSstruct -->|"file_id field"| FileIDKey
    ValueStr -->|"path field"| OutputPath["output file path\nduring -unp86 extraction"]
```

Sources: [FileTable.dat:1-20](), [README.md:43-45]()

---

## Update Cadence

`MEA.dat` is updated most frequently — independent "DB releases" are published between full tool releases when new firmware variants are discovered. `Huffman.dat` and `FileTable.dat` change only when Intel introduces new compression variants or new VFS file definitions respectively.

The GitHub Releases page lists both "ME Analyzer vX.Y.Z" releases (which include all four files) and "DB rXY" releases (which update `MEA.dat` only).

[README.md:132-135]()

---

# Page: Huffman.dat

# Huffman.dat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Huffman.dat](Huffman.dat)
- [MEA.py](MEA.py)

</details>



This page describes the purpose, structure, and usage of `Huffman.dat`, one of the three auxiliary data files that ME Analyzer requires at runtime. It specifically covers Huffman-coded CSE firmware module decompression. For the firmware identity database, see the [Firmware Database (MEA.dat)](#2) page. For the CSE Virtual File System file layout data, see [FileTable.dat](#4.2).

---

## Purpose

`Huffman.dat` supplies the fixed Huffman decoding tables that `MEA.py` uses to decompress Huffman-compressed modules embedded in CSE Code Partition Directory (`$CPD`) structures. These tables are not stored inside the compressed firmware payload itself; they are predetermined and external, which is why a separate data file is required.

Without `Huffman.dat`, `MEA.py` cannot decompress Huffman-encoded modules during the `-unp86` firmware unpacking operation. Analysis and metadata extraction still function, but compressed module contents cannot be recovered.

---

## Where Huffman Compression Appears in the Firmware

Each entry in a CSE Code Partition Directory (`$CPD`) carries a one-bit flag that signals whether its associated module payload is Huffman-compressed. This flag is the `IsHuffman` bit within the `OffsetAttrib` field of every `CPD_Entry`.

### CPD_Entry OffsetAttrib bit layout

| Bits | Field | Meaning |
|------|-------|---------|
| 0–24 | `OffsetCPD` | Module offset from the start of `$CPD` |
| 25 | `IsHuffman` | `0` = not Huffman-compressed, `1` = Huffman-compressed |
| 26–31 | `Reserved` | Unused |

The `CPD_Entry` structure and its flag union are defined in [MEA.py:1217-1259]().

The `IsHuffman` bit is extracted via `CPD_Entry_OffsetAttrib` and `CPD_Entry_GetOffsetAttrib` (a `ctypes.Union`):

```
CPD_Entry.OffsetAttrib
  └─ CPD_Entry_GetOffsetAttrib  (Union)
       └─ CPD_Entry_OffsetAttrib (LittleEndianStructure)
            ├─ OffsetCPD   [bits 0–24]
            ├─ IsHuffman   [bit 25]
            └─ Reserved    [bits 26–31]
```

Sources: [MEA.py:1217-1259]()

---

## How Huffman Decompression Fits Into the Unpacking Pipeline

The diagram below maps the runtime flow from a raw firmware file through CSE module decompression, showing exactly where `Huffman.dat` is consumed.

**Diagram: Huffman.dat in the CSE Unpacking Pipeline**

```mermaid
flowchart TD
    FW["Firmware file"]
    FPT["$FPT / BPDT\n(Flash Partition Table)"]
    CPD["$CPD\n(Code Partition Directory)"]
    Entry["CPD_Entry"]
    Flag{"IsHuffman == 1?"}
    HuffDecomp["Huffman decompression\n(tables from Huffman.dat)"]
    LZMADecomp["LZMA decompression\n(built-in)"]
    Plain["Uncompressed module data"]
    Output["Unpacked CSE module files\n(-unp86 output)"]

    FW --> FPT
    FPT --> CPD
    CPD --> Entry
    Entry --> Flag
    Flag -->|"Yes"| HuffDecomp
    Flag -->|"No (LZMA or plain)"| LZMADecomp
    HuffDecomp --> Plain
    LZMADecomp --> Plain
    Plain --> Output
```

Sources: [MEA.py:1217-1259](), [MEA.py:106-156]()

---

## Triggering Conditions

Huffman decompression is only attempted when all of the following are true:

| Condition | How it is set |
|-----------|---------------|
| `-unp86` flag passed by the user | Sets `MEA_Param.cse_unpack = True` [MEA.py:132-133]() |
| `CPD_Entry.IsHuffman == 1` | Read from `CPD_Entry_OffsetAttrib.IsHuffman` [MEA.py:1248-1253]() |
| `Huffman.dat` is present on disk | Checked at startup alongside `MEA.dat` and `FileTable.dat` |

If `Huffman.dat` is missing and a Huffman-compressed module is encountered, `MEA.py` will report an error for that module and skip its extraction.

Sources: [MEA.py:107-108](), [MEA.py:132-133](), [MEA.py:1248-1253]()

---

## Relationship Between Code Entities and Huffman.dat

**Diagram: Code Entities That Interact With Huffman.dat**

```mermaid
flowchart LR
    HuffDat["Huffman.dat\n(external file)"]

    subgraph "MEA.py structures"
        CPDEntry["CPD_Entry\n(ctypes.LittleEndianStructure)"]
        OffsetAttrib["CPD_Entry_OffsetAttrib\n(ctypes.LittleEndianStructure)"]
        GetOffsetAttrib["CPD_Entry_GetOffsetAttrib\n(ctypes.Union)"]
        IsHuffman["IsHuffman\n(uint32_t, 1 bit)"]
    end

    subgraph "MEA.py parameters"
        Param["MEA_Param"]
        CseUnpack["cse_unpack\n(-unp86 flag)"]
        CseVerbose["cse_verbose\n(-ver86 flag)"]
    end

    HuffDat -->|"loaded when cse_unpack == True\nand IsHuffman == 1"| DecompRoutine["Huffman decompression routine"]
    CPDEntry --> GetOffsetAttrib
    GetOffsetAttrib --> OffsetAttrib
    OffsetAttrib --> IsHuffman
    IsHuffman -->|"triggers lookup in"| HuffDat
    Param --> CseUnpack
    CseUnpack -->|"gates decompression"| DecompRoutine
    CseVerbose -->|"enables verbose logging\nduring decompression"| DecompRoutine
```

Sources: [MEA.py:106-156](), [MEA.py:1217-1259]()

---

## File Characteristics

| Property | Value |
|----------|-------|
| File name | `Huffman.dat` |
| Role | Fixed Huffman decoding tables for CSE module decompression |
| Required by | `MEA.py` at runtime when `-unp86` is active |
| Companion files | `MEA.dat` (firmware identity), `FileTable.dat` (CSE VFS layout) |
| Compression standard | Lossless Huffman coding (Intel CSE variant) |
| Used during | Firmware unpacking phase only; not needed for identification or metadata extraction |

---

## Dependency Context

All three data files must be co-located with `MEA.py` for full functionality. The table below summarises the consequence of each file being absent:

| Missing file | Impact |
|---|---|
| `MEA.dat` | Firmware cannot be identified or classified at all |
| `Huffman.dat` | Huffman-compressed CSE modules cannot be extracted during `-unp86` |
| `FileTable.dat` | CSE Virtual File System entries cannot be resolved during `-unp86` |

For a broader view of all three files and their relationships, see [Supporting Data Files](#4).

Sources: [MEA.py:106-156](), [MEA.py:1217-1259]()

---

# Page: FileTable.dat

# FileTable.dat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FileTable.dat](FileTable.dat)
- [MEA.py](MEA.py)

</details>



This page describes `FileTable.dat`, one of the three data files that `MEA.py` requires at runtime. It covers the file's purpose, its internal structure, and how `MEA.py` uses it to resolve files within the CSE Virtual File System during firmware unpacking.

- For the firmware identity database, see page [2](#2).
- For the Huffman decompression table, see page [4.1](#4.1).
- For the firmware unpacking pipeline that calls into this data, see page [3.2](#3.2).

---

## Purpose

`FileTable.dat` stores pre-built CSE File Table (FTBL) and EFS Table (EFST) structure data. During firmware unpacking (`-unp86`), `MEA.py` cannot always reconstruct full file path information solely from the binary firmware image. `FileTable.dat` supplies the authoritative mapping between a numeric File ID and its full VFS path, access attributes, owner IDs, and security flags for each known firmware variant.

Without `FileTable.dat`, `MEA.py` cannot navigate the CSE Virtual File System or produce correctly named output files during unpacking operations.

---

## Role in the Firmware Unpacking Pipeline

When `MEA.py` encounters a CSE firmware image that contains an MFS volume, it reads the `MFS_Volume_Header` structure embedded in the image. That header carries two fields that act as a lookup key into `FileTable.dat`:

| Header Field | Byte Offset | Example Values |
|---|---|---|
| `FTBLDictionary` | `0x04` | `0x0A` = CON, `0x0B` = COR, `0x0C` = SLM |
| `FTBLPlatform` | `0x05` | `0x01` = ICP, `0x02` = CMP, `0x03` = LKF, `0x04` = TGP |

`MEA.py` uses these two bytes to locate the matching `FTBL_Table` or `EFST_Table` entry inside `FileTable.dat`, then reads the associated `FTBL_Entry` or `EFST_Entry` records to resolve each file's path and metadata.

Sources: [MEA.py:1288-1317]()

---

## Internal Structure of FileTable.dat

`FileTable.dat` is a binary file whose top-level layout follows one of two parallel schemas: **FTBL** (older CSE) or **EFST** (newer CSE / EFS). Both schemas share the same three-tier layout: a container header, a table directory, and a flat array of per-file entries.

**FTBL Layout Diagram**

```mermaid
flowchart TD
    FTBLdat["FileTable.dat"]
    FH["FTBL_Header\n(Signature, Unknown, HeaderSize, TableCount)"]
    FT["FTBL_Table[0..N]\n(Dictionary, Offset, EntryCount, Size)"]
    FE["FTBL_Entry[0..M]\n(Path, FileID, Access, GroupID, UserID, VFSID, Unknown)"]

    FTBLdat --> FH
    FH --> FT
    FT --> FE
```

Sources: [MEA.py:1786-1894]()

**EFST Layout Diagram**

```mermaid
flowchart TD
    EFSTdat["FileTable.dat (EFST variant)"]
    EH["EFST_Header\n(Signature, Unknown, HeaderSize, TableCount)"]
    ET["EFST_Table[0..N]\n(Dictionary, Offset, EntryCount, Size,\nDataPagesCom, DataPagesRes, MaxEntries, Revision)"]
    EE["EFST_Entry[0..M]\n(FileID, FileName, FilePage, FileOffset, FileSize, Reserved)"]

    EFSTdat --> EH
    EH --> ET
    ET --> EE
```

Sources: [MEA.py:1896-1973]()

---

## Key Structures in MEA.py

The following `ctypes` classes in `MEA.py` model the binary layout of `FileTable.dat`.

### FTBL Structures

**`FTBL_Header`** — Top-level container header for FTBL-format data.

| Field | Type | Offset | Notes |
|---|---|---|---|
| `Signature` | `char*4` | `0x00` | Four-character tag identifying FTBL |
| `Unknown` | `uint32_t` | `0x04` | Reserved |
| `HeaderSize` | `uint32_t` | `0x08` | Size of this header |
| `TableCount` | `uint32_t` | `0x0C` | Number of `FTBL_Table` entries that follow |

Sources: [MEA.py:1786-1805]()

---

**`FTBL_Table`** — Directory entry for a single dictionary/variant table.

| Field | Type | Offset | Notes |
|---|---|---|---|
| `Dictionary` | `uint32_t` | `0x00` | Matches `MFS_Volume_Header.FTBLDictionary` |
| `Offset` | `uint32_t` | `0x04` | Byte offset to this table's `FTBL_Entry` array |
| `EntryCount` | `uint32_t` | `0x08` | Number of `FTBL_Entry` records |
| `Size` | `uint32_t` | `0x0C` | Total size of entry array in bytes |

Sources: [MEA.py:1807-1826]()

---

**`FTBL_Entry`** — Per-file record describing a single VFS file.

| Field | Type | Offset | Notes |
|---|---|---|---|
| `Path` | `char*48` | `0x00` | Full VFS path string |
| `FileID` | `uint32_t` | `0x30` | Numeric file identifier |
| `Access` | `uint16_t` | `0x34` | Security flags (Integrity, Encryption, Anti-Replay) |
| `GroudID` | `uint16_t` | `0x36` | Owner group identifier |
| `UserID` | `uint16_t` | `0x38` | Owner user identifier |
| `VFSID` | `uint16_t` | `0x3A` | Virtual File System identifier |
| `Unknown` | `uint64_t` | `0x3C` | Reserved/unknown |

The `Access` field is decoded by `FTBL_Entry_Access` / `FTBL_Entry_GetAccess`, which extract three flag bits: `Integrity`, `Encryption`, and `AntiReplay`.

Sources: [MEA.py:1828-1894]()

---

### EFST Structures

**`EFST_Header`** — Top-level container header for EFST-format data. Fields are identical in layout to `FTBL_Header`, but with a different signature value.

Sources: [MEA.py:1896-1915]()

---

**`EFST_Table`** — Directory entry for a single EFST variant. Contains additional fields compared to `FTBL_Table`.

| Field | Type | Offset | Notes |
|---|---|---|---|
| `Dictionary` | `uint32_t` | `0x00` | Matches `MFS_Volume_Header.FTBLDictionary` |
| `Offset` | `uint32_t` | `0x04` | Byte offset to entry array |
| `EntryCount` | `uint32_t` | `0x08` | Number of `EFST_Entry` records |
| `Size` | `uint32_t` | `0x0C` | Total size of entry array |
| `Unknown0` | `uint32_t` | `0x10` | Typically `0x00000002` |
| `DataPagesCom` | `uint32_t` | `0x14` | Committed data pages count |
| `DataPagesRes` | `uint32_t` | `0x18` | Reserved data pages count |
| `MaxEntries` | `uint32_t` | `0x1C` | Maximum supported files |
| `Unknown1` | `uint32_t` | `0x20` | Possibly maximum supported pages |
| `Revision` | `uint32_t` | `0x24` | EFST revision number |

Sources: [MEA.py:1917-1948]()

---

**`EFST_Entry`** — Per-file record in EFST format. Differs from `FTBL_Entry` in that it stores page-relative location data rather than a VFS path directly.

| Field | Type | Offset | Notes |
|---|---|---|---|
| `FileID` | `uint16_t` | `0x00` | Numeric file identifier |
| `FileName` | `char*48` | `0x02` | File name string |
| `FilePage` | `uint16_t` | `0x32` | Page index within EFS storage |
| `FileOffset` | `uint16_t` | `0x34` | Byte offset within the page |
| `FileSize` | `uint16_t` | `0x36` | File size in bytes |
| `Reserved` | `uint32_t` | `0x38` | Must be `0` |

Sources: [MEA.py:1950-1973]()

---

## Lookup Flow: Firmware → FileTable.dat

The diagram below maps the lookup path from a parsed firmware volume header to the resolved FTBL/EFST entry, showing the exact class names and field names involved.

**FTBL/EFST Lookup Flow**

```mermaid
flowchart LR
    FW["Firmware Binary"]
    MVH["MFS_Volume_Header\n.FTBLDictionary\n.FTBLPlatform"]
    FTBLdat["FileTable.dat"]
    FH["FTBL_Header\nor EFST_Header"]
    FT["FTBL_Table[i]\n.Dictionary == FTBLDictionary"]
    FE["FTBL_Entry[j]\n.FileID, .Path, .Access"]
    VFS["CSE VFS Output\n(unpacked files)"]

    FW --> MVH
    MVH -->|"key: FTBLDictionary"| FT
    FTBLdat --> FH
    FH --> FT
    FT -->|"Offset + EntryCount"| FE
    FE --> VFS
```

Sources: [MEA.py:1288-1317](), [MEA.py:1786-1894](), [MEA.py:1896-1973]()

---

## Dictionary and Platform Identifiers

The `FTBLDictionary` byte in `MFS_Volume_Header` selects which firmware variant's file table to use. The `FTBLPlatform` byte identifies the hardware platform. Both are decoded in `MFS_Volume_Header.mfs_print()` using the `ftbl_efst_plat` dictionary.

| `FTBLDictionary` | Meaning |
|---|---|
| `0x0A` | CON (Consumer) |
| `0x0B` | COR (Corporate) |
| `0x0C` | SLM (Slim) |

| `FTBLPlatform` | Platform |
|---|---|
| `0x01` | ICP (Ice Lake PCH) |
| `0x02` | CMP (Comet Lake PCH) |
| `0x03` | LKF (Lakefield) |
| `0x04` | TGP (Tiger Lake PCH) |
| `0x05` | CMP-V |

Sources: [MEA.py:1288-1317]()

---

## Relationship to EFS Page Structures

`EFST_Entry` records describe files stored in EFS (Embedded Flash Storage) pages. Two additional structures model the storage pages themselves at runtime, though they are parsed from the firmware image rather than from `FileTable.dat`:

- **`EFS_Page_Header`** — 16-byte header on each EFS page, containing a `Dictionary` field that links back to the `EFST_Table.Dictionary` for cross-validation. [MEA.py:1975-2002]()
- **`EFS_Page_Footer`** — 8-byte CRC-protected footer on each EFS page. [MEA.py:2004-2019]()
- **`EFS_File_Metadata`** — 4-byte per-file metadata record (size + unknown). [MEA.py:2021-2036]()

Sources: [MEA.py:1975-2036]()

---

## Hidden `-ftbl` Flag

`MEA_Param` recognizes a hidden flag `-ftbl` that sets `param.mfs_ftbl = True`. When active, `MEA.py` prints verbose FTBL/EFST structure tables (via the `ftbl_print()` and `efst_print()` methods on each structure class) for diagnostic purposes. This flag is not documented in the public help screen.

Sources: [MEA.py:105-156](), [MEA.py:1796-1973]()

---

## Summary of ctypes Classes

| Class | Format | Role |
|---|---|---|
| `FTBL_Header` | FTBL | Container header; provides `TableCount` |
| `FTBL_Table` | FTBL | Per-variant directory; `Dictionary` is the lookup key |
| `FTBL_Entry` | FTBL | Per-file record; provides `Path`, `FileID`, `Access`, `VFSID` |
| `EFST_Header` | EFST | Container header; identical layout to `FTBL_Header` |
| `EFST_Table` | EFST | Per-variant directory; adds page management fields |
| `EFST_Entry` | EFST | Per-file record; provides `FileName`, `FilePage`, `FileOffset`, `FileSize` |
| `MFS_Volume_Header` | Firmware | Embedded in firmware; supplies `FTBLDictionary`/`FTBLPlatform` lookup key |

Sources: [MEA.py:1261-1317](), [MEA.py:1786-1973]()

---

# Page: Output Formats

# Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MEA.py](MEA.py)
- [README.md](README.md)

</details>



This page documents every output mode that ME Analyzer can produce: the always-active console output, the optional HTML and JSON report files, unpacked firmware component files, and the database name file operations. It focuses on what each output contains, which code controls it, and how the outputs interrelate.

For a full list of command-line flags, see [Command-Line Reference](#3.1). For the analysis pipeline that produces the data fed into these outputs, see [Firmware Analysis Pipeline](#3.2).

---

## Output Mode Summary

| Output Mode | Controlling Flag | `MEA_Param` Attribute | Always Active |
|---|---|---|---|
| Console text | — | — | Yes |
| HTML report | `-html` | `write_html` | No |
| JSON report | `-json` | `write_json` | No |
| Unpacked firmware files | `-unp86` | `cse_unpack` | No |
| DB name written to file | `-pdb` | `db_print_new` | No |
| Input file renamed to DB name | `-dbn` | `give_db_name` | No |

All file-based outputs respect the directory set by `-out` (stored as `out_dir` in `MEA_Param`). When `-out` is not specified, output files are placed alongside the input firmware file.

---

## Output Flow

**Diagram: Output Modes and Their Controlling Parameters**

```mermaid
flowchart TD
    FW["Firmware input file"]

    FW --> Analysis["Analysis pipeline\nMEA.py"]

    Analysis --> Console["Console output\nalways active"]

    Analysis --> HTML["HTML report file\n.html"]
    Analysis --> JSON["JSON report file\n.json"]
    Analysis --> Unpack["Unpacked firmware directory\nextracted components"]
    Analysis --> PDB["DB name text file\n-pdb"]
    Analysis --> DBN["Renamed input file\n-dbn"]

    write_html["write_html = True\n-html flag"] --> HTML
    write_json["write_json = True\n-json flag"] --> JSON
    cse_unpack["cse_unpack = True\n-unp86 flag"] --> Unpack
    cse_pause["cse_pause\n-bug86"] --> Unpack
    cse_verbose["cse_verbose\n-ver86"] --> Unpack
    db_print_new["db_print_new = True\n-pdb flag"] --> PDB
    give_db_name["give_db_name = True\n-dbn flag"] --> DBN
    out_dir["out_dir\n-out flag"] --> HTML
    out_dir --> JSON
    out_dir --> Unpack
    out_dir --> PDB
```

Sources: [MEA.py:104-157]()

---

## Console Output

Console output is always active. It is the primary human-readable report produced by `MEA.py`. Two mechanisms control what appears: a color-coded message system and a formatted table system.

### Color-Coded Severity Levels

ME Analyzer uses the `colorama` library for terminal color output. Seven color constants are defined at [MEA.py:62-68]() and used throughout the codebase to signal message importance.

| Variable | Colorama Color | Typical Role |
|---|---|---|
| `col_r` | Red + Bright | Errors — unexpected or fatal problems |
| `col_m` | Magenta + Bright | Warnings — possible firmware instability |
| `col_g` | Green + Bright | Notes — informational, positive characteristics |
| `col_y` | Yellow + Bright | Table titles; cautionary notes |
| `col_c` | Cyan + Bright | Status messages |
| `col_b` | Blue + Bright | Supplemental detail |
| `col_e` | Reset All | Ends a colored segment |

As documented in `README.md`:
> Notes (yellow/green color) provide useful information about a characteristic of this particular firmware. Warnings (purple color) notify the user of possible problems that can cause system instability. Errors (red color) are shown when something unexpected or problematic is encountered.

**Diagram: Severity Level to Code Variable Mapping**

```mermaid
flowchart LR
    subgraph "Console Output Severity"
        Error["Error\nUnexpected / fatal"]
        Warning["Warning\nPossible instability"]
        NoteG["Note\nPositive / informational"]
        NoteY["Note\nCautionary"]
        Info["Info\nStatus"]
    end

    subgraph "colorama Code Variables\nMEA.py lines 62-68"
        col_r["col_r\nFore.RED + Style.BRIGHT"]
        col_m["col_m\nFore.MAGENTA + Style.BRIGHT"]
        col_g["col_g\nFore.GREEN + Style.BRIGHT"]
        col_y["col_y\nFore.YELLOW + Style.BRIGHT"]
        col_c["col_c\nFore.CYAN + Style.BRIGHT"]
        col_e["col_e\nFore.RESET + Style.RESET_ALL"]
    end

    Error --> col_r
    Warning --> col_m
    NoteG --> col_g
    NoteY --> col_y
    Info --> col_c
    col_r --> col_e
    col_m --> col_e
    col_g --> col_e
    col_y --> col_e
    col_c --> col_e
```

Sources: [MEA.py:62-68](), [README.md:130-131]()

### Structured Field Tables

Structural detail about parsed firmware (headers, manifests, partition tables) is rendered as aligned two-column text tables using the `pltable` library. The helper function `ext_table` constructs a `pltable` object with `['Field', 'Value']` columns.

Each firmware structure class has a print method that builds and returns one of these table objects:

| Structure Class | Print Method | Table Title |
|---|---|---|
| `FPT_Header` | `hdr_print_cse()` | Flash Partition Table 2.0 Header |
| `FPT_Header_21` | `hdr_print_cse()` | Flash Partition Table 2.1 Header |
| `FPT_Entry` | `hdr_print_cse()` | Flash Partition Table Entry |
| `BPDT_Header_1` | `hdr_print()` | Boot Partition Descriptor Table 1.6 & 2.0 Header |
| `BPDT_Header_2` | `hdr_print()` | Boot Partition Descriptor Table 1.7 Header |
| `BPDT_Entry` | `hdr_print()` | Boot Partition Descriptor Table Entry |
| `CSE_Layout_Table_16` | `hdr_print()` | CSE Layout Table 1.6 & 2.0 |
| `CSE_Layout_Table_17` | `hdr_print()` | CSE Layout Table 1.7 |
| `MN2_Manifest_R1` | `hdr_print_cse()` | Manifest Header |
| `MN2_Manifest_R2` | `hdr_print_cse()` | Manifest Header |
| `CPD_Header_R1` | `hdr_print()` | Code Partition Directory Header |
| `CPD_Entry` | `hdr_print()` | Code Partition Directory Entry |
| `GSC_Info_FWI` | `gsc_print()` | GSC Firmware Image Info |
| `GSC_OROM_Header` | `gsc_print()` | GSC Option ROM Image Header |

Table titles are formatted with `col_y` (yellow) prefix and `col_e` suffix. A typical construction pattern looks like:

```python
pt = ext_table(['Field', 'Value'], False, 1)
pt.title = col_y + 'Flash Partition Table 2.0 Header' + col_e
pt.add_row(['Tag', '%s' % self.Tag.decode('utf-8')])
```

Sources: [MEA.py:213-233](), [MEA.py:257-278](), [MEA.py:666-682](), [MEA.py:877-924]()

**Diagram: Firmware Structure → Print Method → Console Table**

```mermaid
flowchart LR
    subgraph "ctypes Structure Classes"
        FPT_Header["FPT_Header\nFPT_Header_21"]
        FPT_Entry["FPT_Entry"]
        BPDT_Header["BPDT_Header_1\nBPDT_Header_2"]
        BPDT_Entry["BPDT_Entry"]
        CSE_LT["CSE_Layout_Table_16\nCSE_Layout_Table_17"]
        MN2["MN2_Manifest_R1\nMN2_Manifest_R2"]
        CPD["CPD_Header_R1\nCPD_Header_R2\nCPD_Entry"]
        GSC["GSC_Info_FWI\nGSC_OROM_Header\nGSC_OROM_PCI_Data"]
    end

    subgraph "Print Methods"
        hdr_print_cse["hdr_print_cse()"]
        hdr_print["hdr_print()"]
        gsc_print["gsc_print()"]
        mfs_print["mfs_print()"]
        ext_print["ext_print()"]
    end

    subgraph "Output"
        ext_table_fn["ext_table()\npltable object"]
        console["Console\ncolored + aligned table"]
    end

    FPT_Header --> hdr_print_cse
    MN2 --> hdr_print_cse
    FPT_Entry --> hdr_print_cse
    BPDT_Header --> hdr_print
    BPDT_Entry --> hdr_print
    CSE_LT --> hdr_print
    CPD --> hdr_print
    GSC --> gsc_print
    hdr_print_cse --> ext_table_fn
    hdr_print --> ext_table_fn
    gsc_print --> ext_table_fn
    mfs_print --> ext_table_fn
    ext_print --> ext_table_fn
    ext_table_fn --> console
```

Sources: [MEA.py:180-191](), [MEA.py:213-233](), [MEA.py:312-332](), [MEA.py:387-408](), [MEA.py:877-924]()

### Enhanced Structural Display: `-dfpt`

When `-dfpt` is passed, `fpt_disp` is set to `True` in `MEA_Param` [MEA.py:138](). This extends console output to include the full table output for:

- FPT headers and all partition entries
- BPDT headers and all descriptor entries
- CSE/GSC Layout Tables
- GSC OROM-PCIR image headers

Without `-dfpt`, these structural tables are suppressed and only the high-level firmware summary line is printed.

Sources: [MEA.py:115](), [MEA.py:138]()

### Automatic File Copy on Messages

When ME Analyzer emits a note, warning, or error about a firmware file, it automatically copies that file to an output location for later review. Passing `-dcm` sets `copy_dis = True` in `MEA_Param` [MEA.py:147](), disabling this automatic copy behavior.

Sources: [MEA.py:127](), [MEA.py:147]()

---

## HTML Report (`-html`)

Passing `-html` sets `write_html = True` in `MEA_Param` [MEA.py:141]().

For each firmware file analyzed, a companion `.html` file is written containing the same structural table data displayed on the console, formatted as a parsable HTML document. The README describes this as "parsable HTML info files", meaning the format is structured for both human reading and programmatic consumption.

The output file is written to the `-out` directory if set, or to the same directory as the input firmware file.

Sources: [MEA.py:121](), [MEA.py:141](), [README.md:125-126]()

---

## JSON Report (`-json`)

Passing `-json` sets `write_json = True` in `MEA_Param` [MEA.py:141]().

For each firmware file analyzed, a companion `.json` file is written. JSON output contains the firmware analysis results in a machine-readable format, intended for use in automation pipelines, database ingestion, or scripted batch processing.

Like the HTML report, the JSON file respects the `-out` directory setting.

Sources: [MEA.py:121](), [MEA.py:141](), [README.md:125-126]()

---

## Unpacked Firmware Files (`-unp86`)

Passing `-unp86` sets `cse_unpack = True` in `MEA_Param` [MEA.py:132](). ME Analyzer then attempts to fully unpack all supported firmware components from the input image.

Components that can be extracted include:

- CSE Code Partition Directory (`$CPD`) module entries
- CSE Virtual File System (VFS) files
- GSC OROM payloads (VBT and EFI content)

Extracted files are written to a subdirectory named after the input firmware file, within the `-out` directory or alongside the input file.

Two modifier flags apply only when `-unp86` is active:

| Flag | `MEA_Param` Attribute | Behavior |
|---|---|---|
| `-bug86` | `cse_pause` | Pauses execution at each unpacking error for manual inspection |
| `-ver86` | `cse_verbose` | Prints per-file verbose log output during unpacking |

The unpacking process depends on the data files `Huffman.dat` (for Huffman-compressed module decompression) and `FileTable.dat` (for resolving CSE VFS file paths). See [Huffman.dat](#4.1) and [FileTable.dat](#4.2) for details.

Sources: [MEA.py:112-114](), [MEA.py:132-134](), [README.md:61]()

---

## Database Name Operations (`-pdb` and `-dbn`)

Both flags operate on the unique DB name string that ME Analyzer derives for each firmware image by matching it against `MEA.dat`. This string encodes the firmware's family, version, SKU, and other identity fields in a canonical form. For more on how this name is derived, see [Firmware Database (MEA.dat)](#2).

### `-pdb` — Write DB Name to File

Setting `-pdb` sets `db_print_new = True` in `MEA_Param` [MEA.py:135](). For each analyzed firmware, the unique DB name is written to a text file. This is used by contributors to identify and submit new firmware to the community firmware repositories.

Enabling `-pdb` implicitly sets `skip_intro = True` [MEA.py:155](), bypassing the interactive welcome screen.

### `-dbn` — Rename Input File to DB Name

Setting `-dbn` sets `give_db_name = True` in `MEA_Param` [MEA.py:136](). ME Analyzer renames the input firmware file to match its derived DB name. This allows batch-organizing firmware collections by canonical identity without a separate output file.

Sources: [MEA.py:118-119](), [MEA.py:135-136](), [MEA.py:155-156]()

---

## Output Directory (`-out`)

The `-out` flag takes the next argument as a directory path, stored as `out_dir` in `MEA_Param` [MEA.py:149-153](). All file-based outputs — HTML, JSON, unpacked firmware, DB name files — are placed under this directory.

Setting `-out` also implicitly sets `skip_intro = True` [MEA.py:155]().

The path-parsing logic strips surrounding quotes to handle shell-quoted paths:

[MEA.py:149-153]()

Sources: [MEA.py:128](), [MEA.py:149-156](), [README.md:121]()

---

# Page: Version History

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Changelog.txt](Changelog.txt)
- [MEA.dat](MEA.dat)
- [MEA.py](MEA.py)

</details>



This page summarizes the development history of ME Analyzer as recorded in `Changelog.txt`. It covers software (`MEA.py`) releases, database (`MEA.dat`) revisions, and the firmware families added at each stage. For a description of what each command-line flag does today, see page [3.1](#3.1). For a description of the database format itself, see page [2](#2).

---

## Versioning Scheme

ME Analyzer maintains two independent version tracks that advance separately and are both recorded in `Changelog.txt`.

**Versioning: Two-Track System**

```mermaid
graph LR
    CL["Changelog.txt"]

    CL --> RTrack["Database Revisions\n rNNN format\n e.g. r376"]
    CL --> VTrack["Script Versions\n vMAJOR.MINOR.PATCH format\n e.g. v1.309.0"]

    RTrack --> MEAdat["MEA.dat\nFirmware signature database\nRevision tag on line 2"]
    VTrack --> MEApy["MEA.py\nMain analysis script\nVersion string embedded in script"]
```

Sources: [Changelog.txt:1-10](), [MEA.dat:1-2]()

| Track | Format | What changes | File modified |
|---|---|---|---|
| Database revision | `rNNN` | New firmware signature entries added to the database | `MEA.dat` |
| Script version | `vMAJOR.MINOR.PATCH` | Feature additions, bug fixes, or behavioral changes in the analysis engine | `MEA.py` |

A single `Changelog.txt` block may contain only a database revision, only a script version, or both. The current state is:

- **Database**: `r376` (2025-12-22)
- **Script**: `v1.309.0`

The `MEA.dat` header records the revision and date directly: [MEA.dat:1-2]()

```
*** ME Analyzer Engine Firmware Repository Database ***
*** Revision r376 (2025-12-22 , 17:33) ***
```

---

## Changelog Entry Structure

Each changelog block follows a consistent pattern: the revision or version identifier appears on its own line, followed by the items that changed.

**Changelog Entry Format**

```mermaid
flowchart TD
    Rev["r376\n(database revision block)"]
    Ver["v1.309.0\n(script version block)"]

    Rev --> FW1["New firmware identity entries\ne.g. CSME 15.0.55.2751_CON_H_B_PRD_EXTR"]
    Rev --> FW2["Additional firmware entries..."]

    Ver --> Feat["Feature additions\ne.g. Added CSME Chrome(book) SKU detection"]
    Ver --> Fix["Bug fixes\ne.g. Fixed FTPR detection with MFTP present"]
```

Sources: [Changelog.txt:1-11]()

Database revision entries name firmware using the same key format stored in `MEA.dat`: `<family> <version>_<SKU>_<platform>_<stepping>_<interface>_<release>_<type>`. Script version entries use plain-English descriptions of code changes.

---

## Major Script Version History

The table below lists every distinct `vX.Y.Z` version visible in `Changelog.txt`, from newest to oldest, with the principal changes.

| Version | Paired DB revision(s) | Key changes |
|---|---|---|
| **v1.309.0** | r376–r375 | Added CSME Chromebook (`CHR`) SKU detection; fixed FTPR detection when MFTP is present |
| **v1.307.0** | r346 | Fixed custom output directory unpacking paths (#54); fixed unexpected empty JSON files and unexpected pauses during unpacking |
| **v1.304.5** | r343 | Improved unknown `UTOK > UTFL` value handling |
| **v1.304.4** | r339 | Added error messages for unsupported CSE/GSC IUP; adjusted CSME 16.x and CSSPS 6.x to unsupported; adjusted CSME 15.20 and GSC DG2 to unsupported; fixed CSE IUP variant detection (CNP and WTL); fixed crash when parsing unknown MFS hashes |
| **v1.300.0** | r337 | Re-written parsable JSON output (`-json`) for all operations; added `-out` flag for output directory; added `-dcm` flag to disable automatic copy on messages; improved HTML output (`-html`); added `PLTable >= v1.1.0` as required dependency |
| **v1.283.3** | — | Updated help screen year and frozen status |
| **v1.283.2** | r303 | Fixed CSSPS 6 TA Chipset & Stepping detection |
| **v1.283.1** | r303 | Improved error messages for unsupported new firmware |
| **v1.283.0** | r298 | Added partial RSA signature hash at firmware names; added error message for unsupported new firmware |
| **v1.282.0** | r296 | Added CSE Extensions 37 & 55 detection |
| **v1.281.0** | r294 | Removed (CS)ME Partial Firmware Update support |
| **v1.280.0** | r293 | Removed (CS)ME/TXE/SPS Latest version status |
| **v1.279.0** | r292 | Removed CSE/GSC IUP Latest version status |
| **v1.278.0** | r290 | Added basic support for CSSPS 5 (IDV) firmware; improved CSTXE initialized File System (AFS) analysis; removed all CSE/GSC & stitched IUP compatibility checks |
| **v1.274.0** | r277 | Fixed CSE detection when IE is present; fixed PHY ADP N PRE Variant detection |
| **v1.273.1** | r276 | Fixed bad (CS)SPS EXTR RSA Signature detection |
| **v1.273.0** | r276 | Improved bad (CS)SPS EXTR RSA Signature detection |
| **v1.272.0** | r274 | Applied regex improvements (#32) |
| **v1.271.0** | r272 | Added GSC DG2 OROM IUP support |
| **v1.270.0** | r270 | Added GSC DG2 proper firmware detection; improved GSC DG1 firmware SKU detection; improved GSC IUP (PMC, PHY) analysis |
| **v1.260.0** | r268 | Added `-duc` flag to disable automatic update check; improved CSME 12+ firmware SKU Type detection; improved CSME 15.0 LP firmware naming format; improved CSME 16 FWUpdate Support detection |
| **v1.255.0** | r266 | Improved CSME 16 FWUpdate Support detection; improved CSE Update Firmware Type detection; improved duplicate firmware name detection |
| **v1.254.0** | r264 | Improved CSE & GSC File System analysis |
| **v1.253.0** | r262 | Improved CSE, GSC & IUP Manifest analysis; improved PHY CMP P IUP Release detection |
| **v1.250.0** | r260 | Added support for CSSPS 6 (EBG) firmware; improved CSSPS 4 Ignition firmware support; improved handling of known bad CSE hashes |
| **v1.242.0** | r259 | Improved CSE Layout Table size detection |
| **v1.241.0** | r258 | Improved CSME Partial Firmware Update detection; improved encoding support for Windows/Linux/Mac |
| **v1.240.0** | r257 | Added initial support for future CSE platforms; added multiple same-type CSE/GSC IUPs detection; improved CSE/GSC main Manifest detection; fixed CSE/GSC PHY IUP Engineering Release detection; fixed CSE/GSC Intel Configuration FS module parsing |
| **v1.230.0** | r256 | Added CSME >= 15.0.35 firmware detection; added GSC DG2 initial firmware detection; improved CSE Release (PRD/PRE) detection; improved duplicate firmware name detection |
| **v1.221.0** | r255 | Improved PHY N TGP C IUP detection |
| **v1.220.0** | r252 | Added automatic check for MEA & DB updates |
| **v1.212.0** | r251 | Improved support for future platforms |
| **v1.210.2** | r249 | Improved uncharted `$FPT` partition detection; improved duplicate firmware name separation |
| **v1.210.0** | r248 | Added CSME 14.5 (CMP-V) Initialized VFS support; improved ignoring of unimportant/expected errors |
| **v1.207.0** | r246 | Improved CSE EFS File System analysis; improved CSE Module Huffman detection |
| **v1.206.4** | r245 | Improved CSME 14.x Latest detection |

Sources: [Changelog.txt:1-1500]()

---

## Command-Line Flag Introduction Timeline

Several flags were introduced in specific versions. This diagram maps version milestones to the flags or behaviors they introduced in `MEA.py`.

**Script Feature Additions Mapped to Flags and Code**

```mermaid
timeline
    title "Major Flag and Feature Additions by Script Version"
    section "v1.220.0"
        "Automatic update check" : "Enabled by default, disabled with -duc"
    section "v1.260.0"
        "-duc flag" : "Disable automatic update check"
    section "v1.300.0"
        "-out flag" : "Set output directory"
        "-dcm flag" : "Disable file copy on messages"
        "-json flag" : "Re-written parsable JSON output"
        "-html flag" : "Improved HTML output"
    section "v1.307.0"
        "Unpacking path fix" : "Custom -out + -unp86 interaction corrected"
```

Sources: [Changelog.txt:244-248](), [Changelog.txt:319-326](), [Changelog.txt:1153-1160](), [Changelog.txt:1419-1422]()

---

## Firmware Family Support Milestones

The following table documents when support for each major firmware family was first added or significantly extended. The database revision (`rNNN`) indicates when the first entries for that family appeared in `MEA.dat`; the script version (`vX.Y.Z`) indicates when `MEA.py` gained parsing logic for it.

**Firmware Family Support Introduction**

```mermaid
flowchart LR
    subgraph "Engine Firmware"
        CSME["CSME\nv2–v15\npresent from initial versions"]
        CSME15_35["CSME >= 15.0.35\nv1.230.0 / r256"]
        CSME16["CSME 16.x\nfirst entries: r263"]
        CSME15_40["CSME 15.40 SVR\nfirst entries: r250"]
        CSMEChr["CSME CHR (Chromebook)\nv1.309.0 / r375"]
    end

    subgraph "Server Firmware"
        CSSPS4["CSSPS 4 (BA/HA/PU)\npresent from initial versions"]
        CSSPS4WH["CSSPS 4.4 WH (Ignition)\nv1.250.0 / r260"]
        CSSPS5["CSSPS 5 IDV\nv1.278.0 / r290"]
        CSSPS6["CSSPS 6 EBG (TA)\nv1.250.0 / r260"]
    end

    subgraph "Graphics Firmware"
        GSCDG1["GSC DG1\nfirst entries: r270"]
        GSCDG2["GSC DG2 initial\nv1.230.0 / r257"]
        GSCDG2_proper["GSC DG2 proper\nv1.270.0 / r270"]
        GSCOROM["GSC DG2 OROM IUP\nv1.271.0 / r272"]
    end
```

Sources: [Changelog.txt:1116-1120](), [Changelog.txt:894-898](), [Changelog.txt:1305-1310](), [Changelog.txt:1372-1376](), [Changelog.txt:7-11]()

| Firmware Family | First detected version | Script version | Notes |
|---|---|---|---|
| CSME (all) | Earlier than visible log | — | Foundational to the tool |
| CSME 15.40 SVR | r250 | — | SoC variant for server |
| CSME 15.0.35+ | r256 | v1.230.0 | Explicit version range check added |
| CSME 16.x | r263 | — | Detection coverage added incrementally |
| CSME CHR (Chromebook) | r375 | v1.309.0 | New SKU type |
| CSSPS 4 (BA/HA/PU/SLM) | Earlier than visible log | — | Foundational |
| CSSPS 4.4 WH (Ignition) | r260 | v1.250.0 | Ignition firmware sub-variant |
| CSSPS 5 IDV | r290 | v1.278.0 | Basic support added |
| CSSPS 6 EBG (TA) | r260 | v1.250.0 | New generation |
| GSC DG1 | r270 | v1.270.0 | SKU detection improved |
| GSC DG2 (initial) | r257 | v1.230.0 | Basic detection only |
| GSC DG2 (full) | r270 | v1.270.0 | Proper detection logic |
| GSC DG2 OROM IUP | r272 | v1.271.0 | New IUP subtype |
| CSME 14.5 CMP-V VFS | r248 | v1.210.0 | Initialized VFS parsing |

Sources: [Changelog.txt:1372-1379](), [Changelog.txt:1116-1120](), [Changelog.txt:1305-1308](), [Changelog.txt:894-898](), [Changelog.txt:7-11]()

---

## Notable Removals

Some features were explicitly removed as the tool matured.

| Script version | Item removed | Reason stated |
|---|---|---|
| v1.280.0 | (CS)ME/TXE/SPS Latest version status display | — |
| v1.279.0 | CSE/GSC IUP Latest version status | — |
| v1.281.0 | (CS)ME Partial Firmware Update support | — |

Sources: [Changelog.txt:838-842](), [Changelog.txt:860-862](), [Changelog.txt:872-874]()

---

## Database Revision Volume

The `MEA.dat` database grows via database revision blocks in `Changelog.txt`. Each revision may add anywhere from one to over thirty firmware entries. The current database header confirms the most recent revision:

```
*** Revision r376 (2025-12-22 , 17:33) ***
```

The naming format for every entry in `MEA.dat` follows a fixed schema:

```
<version>_<SKU>_<platform>_<stepping>_<interface>_<release>_<type>_<RSA_hash>
```

For example:
```
15.0.55.2751_CON_H_B_PRD_EXTR_6CCBF45F1605982D...
```

Each revision block in `Changelog.txt` lists additions by the same prefix format, associating them with their firmware family label (`CSME`, `CSSPS`, `GSC`, `PMC`, `PCHC`, `PHY`, `OROM`, `ME`, `TXE`, `SPS`).

**Database Entry Key Components**

```mermaid
graph LR
    Key["MEA.dat entry key\n15.0.55.2751_CON_H_B_PRD_EXTR_6CCB..."]

    Key --> V["Version\n15.0.55.2751"]
    Key --> SKU["SKU\nCON = Consumer\nCOR = Corporate\nSLM = Slim\nCHR = Chromebook\nSVR = Server"]
    Key --> Plat["Platform\nH = Desktop-H\nLP = Low Power\nN = Netbook\nV = CMP-V"]
    Key --> Step["Stepping\nA / B / BA / C / D"]
    Key --> Rel["Release\nPRD = Production\nPRE = Pre-Production"]
    Key --> Type["Type\nEXTR = Extracted\nRGN = Region\nUPD = Update"]
    Key --> Hash["RSA Sig hash\nhex string suffix"]
```

Sources: [MEA.dat:6-25](), [Changelog.txt:1-6]()

---

## Recent Database Revisions (r350–r376)

The following is a condensed view of the most recent database revision blocks, showing which firmware families received new entries.

| Revision | Firmware families updated |
|---|---|
| r376 | CSME 15.0.55, CSME 12.1.1, CSME 11.8.98 |
| r375 | CSME 15.0.23/10/14/13.50/12.1 (CHR SKU) |
| r374 | CSME 15.40.37, CSME 11.22/12.98, CSME 11.8.97 |
| r373 | CSME 12.0.97, CSME 11.8.98, PMC CNP |
| r372 | CSME 13.0.72, CSSPS 05.01.05, CSSPS 04.01.05 |
| r371 | CSME 15.0.52, CSME 14.5.57, CSME 13.50.32, CSME 12.0.97 |
| r370 | CSME 11.8.98 |
| r369 | CSME 15.0.52 LP |
| r368 | CSME 15.0.52 H, CSME 14.1.77, CSME 12.0.97 |
| r367 | CSME 11.8.98 |
| r366 | CSME 14.1.77 LP |
| r365 | CSME 11.8.97, ME 4.1.3 |
| r364 | CSSPS 04.01.05 |
| r363 | CSME 15.40.35, CSSPS 04.01.05/04.00.05 |
| r362 | CSSPS 05.01.05 |
| r361 | CSME 13.50.30 |
| r360 | CSME 14.1.60, CSME 14.0.32, CSME 13.0.70, CSME 12.0.68/6 |
| r359 | CSME 15.0.50, CSME 14.5.55, CSME 14.1.75, CSME 12.0.96, CSME 11.x, CSTXE 4.0.55 |
| r358 | CSME 15.0.50 LP, CSME 14.1.75 LP |
| r357 | CSME 15.0.50 H, CSME 12.0.96 |
| r356 | CSME 13.0.69, CSME 12.0.96 |
| r355 | CSME 15.40.34, CSTXE 4.0.52 |
| r354 | CSME 11.8.96 |
| r353 | CSME 14.1.74 SLM |
| r352 | CSME 15.0.35 LP, CSME 13.0.69 SLM, CSME 12.0.95, CSTXE 3.1.93 |
| r351 | CSME 14.1.74 LP, CSME 12.0.95, CSME 11.8.96 |
| r350 | CSME 15.0.49, CSME 14.5.54, CSME 13.50.29, CSME 12.0.95, CSME 11.22/12.96, PMC TGP |

Sources: [Changelog.txt:1-204]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the license terms that govern the distribution and use of ME Analyzer. It covers copyright ownership, redistribution conditions, the patent license grant, and the warranty disclaimer. For information about the software components covered by this license, see the overview at [Overview](#1).

---

## Summary

ME Analyzer is distributed under a **BSD-style license with a patent grant**. The full terms are stated in [LICENSE:1-19]().

| Property | Value |
|---|---|
| Copyright holder | Plato Mavropoulos |
| Copyright years | 2019–2025 |
| License type | BSD-style (2-clause) with patent grant |
| Warranty | None — provided "AS IS" |

---

## Copyright Notice

[LICENSE:1]()

```
Copyright (c) 2019-2025 Plato Mavropoulos
```

The copyright covers all files in the repository, including `MEA.py`, `MEA.dat`, `Huffman.dat`, and `FileTable.dat`. See [Supporting Data Files](#4) for the roles those files play in the tool.

Sources: [LICENSE:1]()

---

## Redistribution Conditions

Two conditions must be met when redistributing this software.

**Condition 1 — Source form** [LICENSE:5]():
The copyright notice, the list of conditions, and the disclaimer must be retained in all source code redistributions.

**Condition 2 — Binary form** [LICENSE:7]():
The copyright notice, the list of conditions, and the disclaimer must be reproduced in the documentation and/or other materials that accompany binary redistributions.

**Redistribution Conditions Diagram:**

```mermaid
flowchart TD
    R["Redistribution"]
    R --> S["Source form"]
    R --> B["Binary form"]
    S --> SC["Retain copyright notice\nin source files"]
    S --> SL["Retain list of conditions\nin source files"]
    S --> SD["Retain disclaimer\nin source files"]
    B --> BD["Reproduce copyright notice\nin accompanying documentation"]
    B --> BL["Reproduce list of conditions\nin accompanying documentation"]
    B --> BDD["Reproduce disclaimer\nin accompanying documentation"]
```

Sources: [LICENSE:3-7]()

---

## Patent License Grant

[LICENSE:9-13]()

Each copyright holder and contributor grants a **perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable** patent license to recipients of the software.

The grant covers the following activities:

| Permitted activity | Scope |
|---|---|
| Make | Full |
| Have made | Full |
| Use | Full |
| Offer to sell | Full |
| Sell | Full |
| Import | Full |
| Transfer | Full |

The patent license is **limited in scope**. It applies only to patent claims that are *necessarily infringed* by:

- **(a)** A contributor's own Contribution(s) alone, in source or binary form; **or**
- **(b)** The combination of a Contribution with the existing work to which it was added, where that combination causes a necessary infringement — but only if the infringement arises from the addition.

The patent license does **not** extend to other combinations that merely include a Contribution.

**Patent License Scope Diagram:**

```mermaid
flowchart TD
    PL["Patent license grant\n(perpetual, worldwide, royalty-free)"]
    PL --> A["(a) Contribution alone\nnecessarily infringes claim"]
    PL --> B["(b) Contribution + existing work\nnecessarily infringes claim\nand infringement caused by the addition"]
    A --> G["Grant applies"]
    B --> G
    PL --> X["Other combinations\nincluding the Contribution"]
    X --> NG["Grant does NOT apply"]
```

Sources: [LICENSE:9-13]()

---

## No Implicit Rights

[LICENSE:15]()

Except as stated explicitly above, **no rights or licenses** are granted by any copyright holder or contributor — whether expressly, by implication, by estoppel, or otherwise.

---

## Disclaimer of Warranties and Liability

[LICENSE:17-19]()

The software is provided **"AS IS"**. The following warranties and liabilities are explicitly disclaimed:

| Disclaimed item | Category |
|---|---|
| Warranty of merchantability | Implied warranty |
| Warranty of fitness for a particular purpose | Implied warranty |
| Liability for direct damages | Consequential |
| Liability for indirect damages | Consequential |
| Liability for incidental damages | Consequential |
| Liability for special damages | Consequential |
| Liability for exemplary damages | Consequential |
| Liability for loss of use, data, or profits | Consequential |
| Liability for business interruption | Consequential |

This disclaimer applies regardless of the theory of liability — contract, strict liability, or tort (including negligence) — and applies even if the copyright holders have been advised of the possibility of such damages.

Sources: [LICENSE:17-19]()

---

## Coverage of Repository Files

The following diagram maps the license file to the repository components it governs.

**Repository Components Governed by LICENSE:**

```mermaid
graph TD
    LICENSE["LICENSE\n(BSD-style + patent grant)"]
    LICENSE --> MEApy["MEA.py\nMain analysis script"]
    LICENSE --> MEAdat["MEA.dat\nFirmware identity database"]
    LICENSE --> Huffman["Huffman.dat\nDecompression tables"]
    LICENSE --> FileTable["FileTable.dat\nCSE file structure data"]
    LICENSE --> Changelog["Changelog.txt\nVersion history"]
    LICENSE --> README["README.md\nUsage documentation"]
```

Sources: [LICENSE:1-19]()