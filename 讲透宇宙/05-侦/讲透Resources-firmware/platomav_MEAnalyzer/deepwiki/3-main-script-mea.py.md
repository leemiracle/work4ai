<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 3 Main Script (MEA.py) · fetched 2026-11-16 -->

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

