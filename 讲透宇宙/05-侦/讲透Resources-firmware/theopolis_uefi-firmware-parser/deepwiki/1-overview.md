<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [LICENSE](LICENSE)
- [README.rst](README.rst)
- [uefi_firmware/__init__.py](uefi_firmware/__init__.py)
- [uefi_firmware/guids/efiguids_qualcomm.py](uefi_firmware/guids/efiguids_qualcomm.py)

</details>



`uefi-firmware-parser` is a Python module and command-line utility suite designed for parsing, extracting, modifying, and rebuilding UEFI and vendor-specific firmware images (`[README.rst:8-10]()`). It provides comprehensive abstractions to navigate complex firmware hierarchies, ranging from standard UEFI Firmware Volumes (FV) and Firmware File Systems (FFS) to proprietary vendor formats.

## Supported Formats

The codebase includes dedicated parsing modules and structure definitions for a wide variety of firmware formats:

- **UEFI Firmware Volumes and Filesystem**: Standard UEFI FVs, `FirmwareFileSystem`, FFS files, and recursive sections (compressed, GUID-defined, PE/TE executables) (`[README.rst:111]()`).
- **Firmware Capsules**: Signed and unsigned update capsules, including AMI Aptio formats (`[README.rst:9]()`, `[README.rst:111]()`).
- **Intel Flash Descriptors (IFD)**: PCH flash descriptors, region maps (BIOS, ME, GbE, PDR), and master access permissions (`[README.rst:112]()`).
- **Intel Management Engine (ME)**: ME modules, Partition Table (FPT) layouts, Manifest headers, and Huffman tables (`[README.rst:113]()`).
- **Dell PFS Updates**: Dell Platform Firmware Storage (PFS/HDR) update containers (`[README.rst:114]()`).
- **OptionROMs**: Legacy and UEFI OptionROM extension ROM images (`[README.rst:10]()`).

```mermaid
graph TD
    Input["FirmwareBlob"] --> AutoParser["AutoParser(uefi_firmware/__init__.py:11)"]
    AutoParser --> Checkers["checker.TESTERS(uefi_firmware/misc/checker.py)"]
    Checkers -->|UEFI FV| FirmwareVolume["FirmwareVolume(uefi_firmware/uefi.py)"]
    Checkers -->|Capsule| EFICapsule["EFICapsule(uefi_firmware/uefi.py)"]
    Checkers -->|Intel ME| IntelME["IntelME(uefi_firmware/me.py)"]
    Checkers -->|Dell PFS| DellPFS["DellPFS(uefi_firmware/pfs.py)"]
    Checkers -->|Flash Descriptor| FlashDescriptor["FlashDescriptor(uefi_firmware/flash.py)"]
```
Sources: `[README.rst:8-114]()`, `[uefi_firmware/__init__.py:11-60]()`

## High-Level Architecture

The core architecture centers around the `AutoParser` class (`[uefi_firmware/__init__.py:11]()`), which inspects binary headers to determine the input file type (`[uefi_firmware/__init__.py:47-50]()`). Upon successful identification, it instantiates the appropriate format-specific parser, building a unified object tree derived from base classes defined in `base.py` (`[README.rst:48-54]`, `[uefi_firmware/__init__.py:75-76]()`).

When multiple top-level objects, raw padding, or concatenated firmware volumes are encountered, `AutoParser` wraps them into a `MultiObject` container (`[uefi_firmware/__init__.py:107-110]`). All parsed nodes implement a standard interface for inspection (`showinfo()`), extraction (`dump()`), dictionary export (`to_dict()`), and binary reconstruction (`build()`) (`[README.rst:48-54]`, `[uefi_firmware/__init__.py:112-150]()`).

```mermaid
graph TD
    BinaryInput["Binary Data"] --> AP["AutoParser.parse()(uefi_firmware/__init__.py:62)"]
    AP --> MO["MultiObject(uefi_firmware/__init__.py:112)"]
    MO --> Objs["FirmwareObject Elements"]
    Objs --> SI["showinfo()(uefi_firmware/__init__.py:124)"]
    Objs --> DP["dump()(uefi_firmware/__init__.py:147)"]
    Objs --> TD["to_dict()(uefi_firmware/__init__.py:128)"]
```
Sources: `[README.rst:36-54]`, `[uefi_firmware/__init__.py:11-150]()`

## Child Pages

For deeper technical details on specific subsystems, refer to the following child pages:

- **[Getting Started & Installation](#1.1)** — Instructions on installing from PyPI or source, compiling the C compression extension, packaging configurations, and dependencies.
- **[Parsing Pipeline at a Glance](#1.2)** — End-to-end trace of format detection, object instantiation, traversal, extraction, and brute-force discovery modes (`--brute`, `--superbrute`).

---

