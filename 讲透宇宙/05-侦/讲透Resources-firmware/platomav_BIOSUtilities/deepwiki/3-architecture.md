<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/BIOSUtilities · page 3 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page describes the structural design of BIOSUtilities: how utility classes are organized, how execution flows through the system, and how shared infrastructure is arranged. It serves as the parent for three detail pages:

- For the `BIOSUtility` base class contract, constructor parameters, and what subclasses must implement, see [BIOSUtility Base Class](#3.1).
- For the `biosutilities/common/` support modules (paths, compression, patterns, externals), see [Common Utilities](#3.2).
- For external executable and Python package dependencies, see [External Dependencies](#3.3).

---

## Design Principles

BIOSUtilities is structured around three ideas:

1. **Uniform interface** — every firmware utility exposes exactly two public methods (`check_format()` and `parse_format()`) via inheritance from a single base class.
2. **Two execution flows** — users can invoke utilities through a CLI dispatcher or import them directly as library classes.
3. **Shared infrastructure** — file I/O, compression, pattern matching, and external tool resolution are handled by a common support package, not duplicated per utility.

---

## Package Layout

```
biosutilities/
├── __init__.py
├── __main__.py          ← CLI entry point (biosutilities command)
├── common/
│   ├── compression.py   ← 7-Zip and EFI decompression wrappers
│   ├── externals.py     ← external tool path resolution
│   ├── paths.py         ← filesystem helpers
│   └── patterns.py      ← compiled regex constants
├── ami_pfat_extract.py
├── ami_ucp_extract.py
├── apple_efi_id.py
├── apple_efi_im4p.py
├── apple_efi_pbzx.py
├── apple_efi_pkg.py
├── award_bios_extract.py
├── dell_pfs_extract.py
├── fujitsu_sfx_extract.py
├── fujitsu_upc_extract.py
├── insyde_ifd_extract.py
├── panasonic_bios_extract.py
├── phoenix_tdk_extract.py
├── portwell_efi_extract.py
├── toshiba_com_extract.py
└── vaio_pkg_extract.py
main.py                  ← standalone drag-and-drop / CLI script
```

Sources: [README.md:1-100](), [biosutilities/common/compression.py](), [biosutilities/common/externals.py](), [biosutilities/common/paths.py](), [biosutilities/common/patterns.py]()

---

## Inheritance Model

Every extraction utility is a subclass of `BIOSUtility`. The base class defines a uniform constructor and two abstract-equivalent public methods. Subclasses implement the detection and extraction logic; they do not define their own argument parsers or I/O loops.

**BIOSUtility class hierarchy**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object : "str | bytes | bytearray"
        +extract_path : str
        +padding : int
        +check_format() bool
        +parse_format() bool
    }

    class AmiPfatExtract { }
    class AmiUcpExtract { }
    class AppleEfiIm4pSplit { }
    class AppleEfiIdentify { }
    class AppleEfiPkgExtract { }
    class AppleEfiPbzxExtract { }
    class AwardBiosExtract { }
    class DellPfsExtract {
        +advanced : bool
        +structure : bool
    }
    class FujitsuSfxExtract { }
    class FujitsuUpcExtract { }
    class InsydeIfdExtract { }
    class PanasonicBiosExtract { }
    class PhoenixTdkExtract { }
    class PortwellEfiExtract { }
    class ToshibaComExtract { }
    class VaioPackageExtract { }

    BIOSUtility <|-- AmiPfatExtract
    BIOSUtility <|-- AmiUcpExtract
    BIOSUtility <|-- AppleEfiIm4pSplit
    BIOSUtility <|-- AppleEfiIdentify
    BIOSUtility <|-- AppleEfiPkgExtract
    BIOSUtility <|-- AppleEfiPbzxExtract
    BIOSUtility <|-- AwardBiosExtract
    BIOSUtility <|-- DellPfsExtract
    BIOSUtility <|-- FujitsuSfxExtract
    BIOSUtility <|-- FujitsuUpcExtract
    BIOSUtility <|-- InsydeIfdExtract
    BIOSUtility <|-- PanasonicBiosExtract
    BIOSUtility <|-- PhoenixTdkExtract
    BIOSUtility <|-- PortwellEfiExtract
    BIOSUtility <|-- ToshibaComExtract
    BIOSUtility <|-- VaioPackageExtract
```

Sources: [README.md:139-198]()

The two public methods follow a consistent contract across all subclasses:

| Method | Return | Meaning |
|---|---|---|
| `check_format()` | `bool` | Returns `True` if `input_object` matches the format this utility handles |
| `parse_format()` | `bool` | Returns `True` if extraction completed without fatal errors |

`check_format()` is always safe to call without side effects. `parse_format()` writes files to `extract_path`.

---

## Execution Flows

There are two independent ways to drive any utility.

**Entry points and dispatch**

```mermaid
flowchart TD
    U(["User"])

    subgraph entry["Entry Points"]
        MP["main.py"]
        PKG["biosutilities\n(__main__.py)"]
        LIB["Python import"]
    end

    subgraph dispatcher["biosutilities/__main__.main()"]
        AUTO["Auto-detect mode\ntry all utility classes in sequence"]
        TARGETED["Targeted mode\n-u UtilityClassName"]
    end

    subgraph inst["BIOSUtility subclass instance"]
        CHK["check_format()"]
        PRS["parse_format()"]
    end

    U -->|"python main.py [paths] [flags]"| MP
    U -->|"biosutilities [paths] [flags]"| PKG
    U -->|"from biosutilities.X import Y"| LIB

    MP --> dispatcher
    PKG --> dispatcher
    dispatcher --> AUTO
    dispatcher --> TARGETED
    AUTO --> inst
    TARGETED --> inst

    LIB -->|"direct instantiation"| inst
    CHK --> PRS
```

Sources: [README.md:91-174](), [biosutilities/__main__.py](), [main.py]()

### Main / CLI Flow

Both `main.py` and the installed `biosutilities` command funnel into `biosutilities/__main__.main()`. This function:

1. Accepts one or more file/directory paths plus optional flags.
2. Either tries every known utility class against each input file (auto-detect), or targets a single class by name (`-u UtilityClassName`).
3. For each input, instantiates the utility with `input_object` set to the file path and calls `check_format()` followed by `parse_format()`.

CLI flags accepted by both entry points:

| Flag | Description |
|---|---|
| `paths` | One or more input file or directory paths |
| `-o / --output-dir` | Destination directory for extracted output |
| `-u / --utility` | Target a specific utility class by name |
| `-e / --auto-exit` | Do not pause on exit (useful in scripts) |

### Programmatic / Library Flow

Individual utility classes can be imported and used directly without any CLI layer:

```python
from biosutilities.ami_pfat_extract import AmiPfatExtract

extractor = AmiPfatExtract(
    input_object='/path/to/file.bin',
    extract_path='/path/to/output/'
)
supported = extractor.check_format()
extracted = extractor.parse_format()
```

`input_object` accepts a file path string, a `bytes` object, or a `bytearray`. This means utilities can be embedded in pipelines that pass data in memory without writing temporary files.

Sources: [README.md:139-218]()

---

## Common Infrastructure

All utility subclasses rely on the `biosutilities/common/` package. No utility reimplements these concerns independently.

**Common module responsibilities**

```mermaid
graph TD
    subgraph common["biosutilities/common/"]
        PAT["patterns.py\nCompiled regex constants\nPAT_DELL_HDR, PAT_DELL_FTR\nPAT_INSYDE_IFL, PAT_INSYDE_SFX\nPAT_AWARD_LZH, PAT_MICROSOFT_MZ\nPAT_MICROSOFT_CAB"]

        PTH["paths.py\nsafe_name(), safe_path()\nmake_dirs(), delete_dirs()\ndelete_file(), copy_file()\nis_file_read()\nproject_root(), runtime_root()"]

        CMP["compression.py\nszip_decompress()\nis_szip_supported()\nefi_decompress()\nis_efi_compressed()"]

        EXT["externals.py\nget_external_path()\nszip_path()\ntiano_path()\nuefifind_path()\nuefiextract_path()\ncomextract_path()\nbig_script_tool()"]
    end

    EXT -->|"resolves tool paths for"| CMP
    PTH -->|"used by"| CMP
    PAT -->|"imported by"| U["All BIOSUtility subclasses"]
    PTH -->|"imported by"| U
    CMP -->|"imported by"| U
    EXT -->|"imported by"| U
```

Sources: [biosutilities/common/patterns.py](), [biosutilities/common/paths.py](), [biosutilities/common/compression.py](), [biosutilities/common/externals.py]()

| Module | Key exports | Purpose |
|---|---|---|
| `patterns.py` | `PAT_DELL_HDR`, `PAT_AWARD_LZH`, `PAT_MICROSOFT_MZ`, etc. | Pre-compiled `re.Pattern` objects used in `check_format()` implementations |
| `paths.py` | `safe_name()`, `safe_path()`, `make_dirs()`, `runtime_root()` | Filesystem operations with path-traversal protection |
| `compression.py` | `szip_decompress()`, `efi_decompress()`, `is_szip_supported()` | Wrappers around 7-Zip and TianoCompress external tools |
| `externals.py` | `get_external_path()`, `szip_path()`, `tiano_path()`, `uefifind_path()` | Resolves external tool locations from `PATH` or the project `/external/` directory |

`get_external_path()` in `externals.py` implements the two-step search: `PATH` environment variable first, then the `external/` directory adjacent to the `biosutilities/` package. This is the mechanism that lets users place executables in the project folder instead of modifying system paths.

---

## Inter-Utility Delegation

Some utilities detect embedded formats and delegate to other utility classes rather than implementing redundant parsing. This is done by directly instantiating the target utility class from within a parent utility's `parse_format()` method.

**Nesting relationships between utility classes**

```mermaid
flowchart LR
    DellPfsExtract -->|"PFAT-protected blocks"| AmiPfatExtract
    AmiUcpExtract -->|"embedded PFAT image"| AmiPfatExtract
    AmiUcpExtract -->|"embedded Insyde SFX"| InsydeIfdExtract
    AmiUcpExtract -->|"nested UCP structure"| AmiUcpExtract
    PanasonicBiosExtract -->|"RCDATA PFAT payload"| AmiPfatExtract
    InsydeIfdExtract -->|"iFdPacker extracted files"| InsydeIfdExtract
```

Sources: [biosutilities/dell_pfs_extract.py](), [biosutilities/ami_ucp_extract.py](), [biosutilities/panasonic_bios_extract.py](), [biosutilities/insyde_ifd_extract.py](), [README.md:248-268]()

The nesting is always driven by the parent's `parse_format()` — it constructs the child utility with appropriate `input_object` and `extract_path` values and calls `check_format()` then `parse_format()` on it. This reuses the same contract at every level.

---

## Summary

| Layer | Location | Role |
|---|---|---|
| Entry point (CLI) | `main.py`, `biosutilities/__main__.py` | Argument parsing, input enumeration, utility dispatch |
| Base class | `biosutilities/biosutility.py` (or equivalent base) | Defines `check_format()` / `parse_format()` contract |
| Utility subclasses | `biosutilities/*.py` | Format-specific detection and extraction logic |
| Common infrastructure | `biosutilities/common/` | Filesystem ops, compression, regex patterns, external tool resolution |
| External tools | `PATH` or `biosutilities/external/` | 7-Zip, TianoCompress, UEFIFind, UEFIExtract, comextract, big_script_tool.py |

---

