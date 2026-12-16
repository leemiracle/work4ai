<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 1 Overview · fetched 2026-11-16 -->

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

