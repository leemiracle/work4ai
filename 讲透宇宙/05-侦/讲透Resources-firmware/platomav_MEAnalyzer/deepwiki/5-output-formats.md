<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/MEAnalyzer · page 5 Output Formats · fetched 2026-11-16 -->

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

