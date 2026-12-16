<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/BIOSUtilities · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)
- [biosutilities/__init__.py](biosutilities/__init__.py)

</details>



This page describes what BIOSUtilities is, which firmware formats it handles, and the two execution models it supports. For installation instructions see [Getting Started](#2). For architecture details see [Architecture](#3). For per-utility documentation see [Extraction Utilities](#4).

---

## What Is BIOSUtilities

BIOSUtilities is a Python 3 library and command-line tool for parsing and extracting firmware from BIOS/UEFI update packages produced by various hardware vendors. It is primarily intended for firmware research and modding.

The project is distributed as the `biosutilities` Python package ([biosutilities/__init__.py:1-8]()). The current version follows a CalVer scheme (e.g. `25.07.01`).

All extraction logic is implemented as subclasses of a single base class, `BIOSUtility`. Each subclass targets one vendor format and exposes exactly two public methods: `check_format()` and `parse_format()`. This uniform interface allows the project to operate in both a fully automatic mode (try every utility against a given file) and a targeted mode (run a single named utility).

---

## Supported Formats

The table below maps each utility class to the vendor format it handles and lists any required external tools.

| Class | Vendor / Format | Required Extras |
|---|---|---|
| `AmiPfatExtract` | AMI BIOS Guard (PFAT) images | `big_script_tool.py` (optional) |
| `AmiUcpExtract` | AMI UCP Update executables | 7-Zip, TianoCompress, `big_script_tool.py` (optional) |
| `AppleEfiIm4pSplit` | Apple IM4P multi-EFI files | — |
| `AppleEfiIdentify` | Apple EFI image identification | UEFIFind, UEFIExtract |
| `AppleEfiPkgExtract` | Apple EFI PKG archives | 7-Zip, UEFIFind, UEFIExtract |
| `AppleEfiPbzxExtract` | Apple PBZX compressed images | 7-Zip |
| `AwardBiosExtract` | Award BIOS LZH modules | 7-Zip |
| `DellPfsExtract` | Dell PFS / ThinOS PKG | `big_script_tool.py` (optional) |
| `FujitsuSfxExtract` | Fujitsu SFX BIOS packages | 7-Zip |
| `FujitsuUpcExtract` | Fujitsu UPC EFI images | TianoCompress |
| `InsydeIfdExtract` | Insyde iFlash / iFdPacker | 7-Zip |
| `PanasonicBiosExtract` | Panasonic PE BIOS packages | 7-Zip, `pefile`, `dissect.util` |
| `PhoenixTdkExtract` | Phoenix TDK Packer executables | `pefile` |
| `PortwellEfiExtract` | Portwell EFI update executables | `pefile`, TianoCompress |
| `ToshibaComExtract` | Toshiba BIOS COM images | ToshibaComExtractor (`comextract`) |
| `VaioPackageExtract` | VAIO Packaging Manager archives | 7-Zip |

Sources: [README.md:239-548]()

---

## Execution Models

There are two ways to use BIOSUtilities.

**Main flow** — Run `main.py` or the `biosutilities` CLI entrypoint. The entry point collects one or more input file paths, then attempts each utility against every file in succession. No Python knowledge is required.

**Package flow** — Import a specific utility class directly into Python code, instantiate it with `input_object` and `extract_path`, and call `check_format()` / `parse_format()`. Suitable for programmatic or library use.

**Entry point diagram:**

```mermaid
flowchart TD
    U["User"]

    subgraph entry["Entry Points"]
        MP["main.py"]
        PKG["biosutilities CLI\n(installed entrypoint)"]
        LIB["Python import"]
    end

    subgraph core["biosutilities.__main__"]
        MAIN["main()"]
    end

    subgraph dispatch["Dispatch"]
        ALL["Auto-detect mode\n(try all utilities)"]
        ONE["Targeted mode\n(-u UTILITY flag)"]
    end

    subgraph util["BIOSUtility subclass"]
        CHK["check_format()"]
        PRS["parse_format()"]
    end

    U -->|"python main.py [paths] [flags]"| MP
    U -->|"biosutilities [paths] [flags]"| PKG
    U -->|"from biosutilities.X import Y"| LIB

    MP --> MAIN
    PKG --> MAIN
    MAIN --> ALL
    MAIN --> ONE
    ALL --> CHK
    ONE --> CHK
    CHK -->|"True"| PRS
    LIB -->|"instantiate directly"| CHK
```

Sources: [README.md:92-174]()

---

## Utility Class Hierarchy

All 16 utility classes share the same interface defined by the `BIOSUtility` base class.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BIOSUtility {
        +input_object : str | bytes | bytearray
        +extract_path : str
        +padding : int
        +check_format() bool
        +parse_format() bool
    }

    class AmiPfatExtract { "ami_pfat_extract.py" }
    class AmiUcpExtract { "ami_ucp_extract.py" }
    class AppleEfiIm4pSplit { "apple_efi_im4p.py" }
    class AppleEfiIdentify { "apple_efi_id.py" }
    class AppleEfiPkgExtract { "apple_efi_pkg.py" }
    class AppleEfiPbzxExtract { "apple_efi_pbzx.py" }
    class AwardBiosExtract { "award_bios_extract.py" }
    class DellPfsExtract { "dell_pfs_extract.py" }
    class FujitsuSfxExtract { "fujitsu_sfx_extract.py" }
    class FujitsuUpcExtract { "fujitsu_upc_extract.py" }
    class InsydeIfdExtract { "insyde_ifd_extract.py" }
    class PanasonicBiosExtract { "panasonic_bios_extract.py" }
    class PhoenixTdkExtract { "phoenix_tdk_extract.py" }
    class PortwellEfiExtract { "portwell_efi_extract.py" }
    class ToshibaComExtract { "toshiba_com_extract.py" }
    class VaioPackageExtract { "vaio_package_extract.py" }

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

Sources: [README.md:220-238]()

---

## Nested Extraction

Several utilities detect embedded formats inside the payload they are processing and delegate to another utility class internally. This nesting is transparent to the caller.

| Outer Utility | Embedded Format | Delegates To |
|---|---|---|
| `DellPfsExtract` | PFAT blocks inside PFS entries | `AmiPfatExtract` |
| `AmiUcpExtract` | Nested PFAT image in UCP | `AmiPfatExtract` |
| `AmiUcpExtract` | Insyde SFX inside UCP | `InsydeIfdExtract` |
| `AmiUcpExtract` | Nested UCP inside UCP | `AmiUcpExtract` (recursive) |
| `PanasonicBiosExtract` | PFAT in RCDATA resource | `AmiPfatExtract` |
| `InsydeIfdExtract` | Extracted files that are Insyde images | `InsydeIfdExtract` (recursive) |

Sources: [README.md:259-280](), [README.md:383-401](), [README.md:457-476]()

---

## Common Infrastructure

All utility classes depend on a shared support package at `biosutilities/common/`. The four modules it provides are:

| Module | Key Exports | Purpose |
|---|---|---|
| `common/paths.py` | `safe_name()`, `safe_path()`, `make_dirs()`, `delete_dirs()`, `is_file_read()`, `runtime_root()` | Filesystem operations and safe path construction |
| `common/compression.py` | `szip_decompress()`, `efi_decompress()`, `is_szip_supported()`, `is_efi_compressed()` | 7-Zip and EFI decompression wrappers |
| `common/patterns.py` | `PAT_DELL_HDR`, `PAT_DELL_FTR`, `PAT_INSYDE_IFL`, `PAT_AWARD_LZH`, `PAT_MICROSOFT_MZ`, etc. | Pre-compiled regex constants for format detection |
| `common/externals.py` | `get_external_path()`, `szip_path()`, `tiano_path()`, `uefifind_path()`, `uefiextract_path()`, `comextract_path()`, `big_script_tool()` | Resolves paths to external executables via `PATH` or the `/external/` directory |

For a detailed description of each module see [Common Utilities](#3.2). For the external tool resolution mechanism see [External Dependencies](#3.3).

Sources: [README.md:44-83]()

---

## Operating System Compatibility

BIOSUtilities targets Python 3.10–3.13 and runs on Windows, Linux, and macOS. Per [README.md:87]():

> Unless explicitly noted, all utilities should work under Windows, Linux or macOS operating systems which have Python 3.10 - 3.13 support.

Some external tools (TianoCompress, ToshibaComExtractor) must be compiled from source on Linux and macOS since no pre-built binaries are available for those platforms.

Sources: [README.md:85-88]()

---

