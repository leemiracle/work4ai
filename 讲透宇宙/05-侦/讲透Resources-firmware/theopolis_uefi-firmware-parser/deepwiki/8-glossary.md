<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [uefi_firmware/flash.py](uefi_firmware/flash.py)
- [uefi_firmware/guids/efiguids_qualcomm.py](uefi_firmware/guids/efiguids_qualcomm.py)
- [uefi_firmware/me.py](uefi_firmware/me.py)
- [uefi_firmware/structs/flash_structs.py](uefi_firmware/structs/flash_structs.py)
- [uefi_firmware/structs/uefi_structs.py](uefi_firmware/structs/uefi_structs.py)
- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical reference for the UEFI, Intel Management Engine, and codebase-specific jargon used throughout `uefi-firmware-parser`. It connects conceptual firmware engineering terminology (such as Firmware Volumes, FFS formatting, dependency expressions, variable stores, and Intel Flash Descriptor regions) directly to their implementation classes, parsing functions, and data structures within the codebase.

---

## 1. UEFI Architecture and Firmware Jargon

### FV (Firmware Volume) & `_FVH`
A **Firmware Volume (FV)** is a container for UEFI firmware files (FFS files). It is identified in binary blobs by the unique 4-byte ASCII signature `_FVH` (`0x5F465648`), which stands for Firmware Volume Header. The parser locates volumes by scanning for `_FVH` offsets and backing up to read the complete `FirmwareVolumeType` structure [uefi_firmware/structs/uefi_structs.py:194](), computing size, checksums, and block maps.
- **Code Entity**: `FirmwareVolume` class and `find_volumes()` function [uefi_firmware/uefi.py:133-169]().

Sources: [uefi_firmware/uefi.py:133-169](), [uefi_firmware/structs/uefi_structs.py:194](), [README.rst:111]()

### FFS (Firmware File System)
**Firmware File System** is the hierarchical file layout stored inside a Firmware Volume. FFS files contain file headers ( GUID, type, attributes, state, and size) followed by data or a collection of component sections.
- **Code Entity**: `FirmwareFileSystem` and `FirmwareFile` classes in `uefi_firmware/uefi.py`. File types are cataloged in `EFI_FILE_TYPES` [uefi_firmware/structs/uefi_structs.py:51-70]().

Sources: [uefi_firmware/uefi.py:1]() , [uefi_firmware/structs/uefi_structs.py:51-70]()

### DEPEX (Dependency Expression)
A **Dependency Expression** is a byte-coded stack program embedded within PEIM, DXE, or SMM drivers that tells the dispatcher when the driver's initialization entry point can be executed relative to other GUID-identified protocols or drivers. Opcodes include `BEFORE`, `AFTER`, `PUSH`, `AND`, `OR`, `NOT`, `TRUE`, `FALSE`, `END`, and `SOR`.
- **Code Entity**: `parse_depex()` [uefi_firmware/uefi.py:19-69]() and section types `EFI_SECTION_TYPES` [uefi_firmware/structs/uefi_structs.py:72-91]().

Sources: [uefi_firmware/uefi.py:19-69](), [uefi_firmware/structs/uefi_structs.py:72-91]()

### NVAR (Non-Volatile Architecture Variant)
**NVAR** is a proprietary variable store format heavily utilized by AMI and other vendors for storing NVRAM variables. It relies on `NVAR` magic headers, total sizes, and attribute flags rather than standard UEFI VSS headers.
- **Code Entity**: `NVARVariable` class and `NVARVariableHeaderType` structure [uefi_firmware/structs/uefi_structs.py:125-131](), along with `FIRMWARE_VOLUME_GUIDS` [uefi_firmware/structs/uefi_structs.py:16]().

Sources: [uefi_firmware/uefi.py:208-228](), [uefi_firmware/structs/uefi_structs.py:16](), [uefi_firmware/structs/uefi_structs.py:125-131]()

### VSS / EVSA (Variable Storage Service)
**VSS** and **EVSA** represent standard UEFI variable storage structures found in NVRAM variable store volumes. They organize NVRAM data using variable headers (`UEFIVariableHeaderType`, `VSSHeaderType`, `VSSNewHeaderType`) containing attributes, name sizes, data sizes, and vendor GUIDs.
- **Code Entity**: `FirmwareVariableStore`, `FirmwareVariable` [uefi_firmware/uefi.py:188-207](), and structure definitions in `uefi_firmware/structs/uefi_structs.py` [uefi_firmware/structs/uefi_structs.py:113-168]().

Sources: [uefi_firmware/uefi.py:188-207](), [uefi_firmware/structs/uefi_structs.py:113-168]()

### Capsule & Aptio
A **Capsule** is a firmware update package container used to deliver system firmware updates through OS runtime services or pre-boot environments. **Aptio** refers to American Megatrends (AMI) proprietary signed (`APTIO_SIGNED_CAPSULE_GUID`) and unsigned (`APTIO_UNSIGNED_CAPSULE_GUID`) capsule wrappers.
- **Code Entity**: `FirmwareCapsule` class in `uefi_firmware/uefi.py` and capsule GUID tables [uefi_firmware/structs/uefi_structs.py:24-34]().

Sources: [uefi_firmware/structs/uefi_structs.py:24-34](), [README.rst:111]()

### PEI / DXE / SMM / SEC
The primary architectural execution phases of a UEFI BIOS:
- **SEC (Security Core)**: The initial execution root (type `0x03`).
- **PEI (Pre-EFI Initialization)**: Early initialization phase managing memory and core handoff (types `0x04`, `0x06`).
- **DXE (Driver Execution Environment)**: Main system initialization phase (types `0x05`, `0x07`).
- **SMM (System Management Mode)**: Specialized ring -2/3 management interrupt handlers (types `0x0a`, `0x0d`).
- **Code Entity**: `EFI_FILE_TYPES` mapping dictionary [uefi_firmware/structs/uefi_structs.py:53-66]().

Sources: [uefi_firmware/structs/uefi_structs.py:53-66]()

### GUID-Defined Section
A **GUID-Defined Section** is an FFS file section wrapper identified by a specific GUID rather than a standard numeric section type. These sections typically encapsulate compressed payloads, cryptographic signatures, or custom vendor payloads.
- **Code Entity**: `GuidDefinedSection` class in `uefi_firmware/uefi.py` and `FIRMWARE_GUIDED_GUIDS` [uefi_firmware/structs/uefi_structs.py:36-45]().

Sources: [uefi_firmware/structs/uefi_structs.py:36-45]()

### Tiano / EFI / LZMA Compression
Compression algorithms utilized to shrink firmware section payloads:
- **Tiano/EFI Compression**: Standard EDKII compression format (`a31280ad-481e-41b6-95e8-127f4c984779`).
- **LZMA Compression**: High-ratio compression via the 7-Zip SDK wrapper (`ee4e5898-3914-4259-9d6e-dc7bd79403cf`).
- **Code Entity**: `efi_compressor` C extension bindings and `decompress()` router [uefi_firmware/uefi.py:111-131]().

Sources: [uefi_firmware/uefi.py:111-131](), [uefi_firmware/structs/uefi_structs.py:36-45](), [README.rst:115]()

---

## 2. Vendor and Platform Format Terms

### FPT, CPD, LLUT
Intel Management Engine (ME) internal partitioning terms:
- **FPT (Flash Partition Table)**: Directory table indexing ME partitions.
- **CPD (Code Partition Directory)**: Structure organizing individual ME modules within a partition.
- **LLUT (Low-Level Huffman Table)**: Huffman compression tables used for compressed ME module streams.
- **Code Entity**: `MeContainer`, `MeModule`, and parsing classes in `uefi_firmware/me.py`.

Sources: [uefi_firmware/me.py:1-681](), [README.rst:112]()

### PFS (Platform Firmware Storage)
Dell's container format (`.hdr` / `.bin`) used for packaging BIOS update payloads, managed via zlib extraction and header validation.
- **Code Entity**: `PFSFile` class in `uefi_firmware/pfs.py` and `dell_extract_hdr.py`.

Sources: [README.rst:114]()

### Flash Descriptor Region
The **Intel Flash Descriptor** is a protected data structure located at the beginning of modern Intel SPI flash chips (starting with `0x5AA5F00F`). It divides the flash into distinct operational regions: **BIOS**, **ME** (Management Engine), **GbE** (Gigabit Ethernet), and **PDR** (Platform Data Region).
- **Code Entity**: `FlashDescriptor` and `FlashRegion` classes in `uefi_firmware/flash.py` [uefi_firmware/flash.py:33-184]().

Sources: [uefi_firmware/flash.py:33-184](), [uefi_firmware/structs/flash_structs.py:1-58](), [README.rst:112]()

### FDF (Flash Description File)
An EDK2 `GenFds`-compatible text representation generated by the framework to describe how firmware volumes, files, and sections are assembled.
- **Code Entity**: `FirmwareVolumeGenerator`, `FirmwareFileGenerator`, and `SectionGenerator` in `uefi_firmware/generator`.

Sources: [README.rst:84](), [README.rst:118]()

---

## 3. Codebase Architecture and Parser Terms

### AutoParser
The primary facade class that inspects an input byte stream, runs type-detection heuristics, and instantiates the correct top-level parser (`FirmwareVolume`, `EFICapsule`, `FlashDescriptor`, `MeContainer`, or `PFSFile`).
- **Code Entity**: `AutoParser` class in `uefi_firmware/base.py` and usage in `README.rst` [README.rst:36-47]().

Sources: [README.rst:36-47]()

### TypeTester
A hierarchy of checker classes and signature validation routines that inspect magic bytes, structure headers, and offsets to classify incoming binary blobs.
- **Code Entity**: Checkers registry in `uefi_firmware/misc/checker.py` and `TESTERS` dictionary.

Sources: [README.rst:101]()

### MultiObject
A container object used by parsers to encapsulate multiple distinct firmware objects or items discovered during scanning or brute-force extraction phases.
- **Code Entity**: `MultiObject` class in `uefi_firmware/base.py`.

Sources: [README.rst:36-54]()

### RawObject & AutoRawObject
Base wrapper classes for unparsed binary blocks or padding regions that do not match structured UEFI headers, preserving them in the object hierarchy.
- **Code Entity**: `RawObject` and `AutoRawObject` classes in `uefi_firmware/base.py` [uefi_firmware/uefi.py:11]().

Sources: [uefi_firmware/uefi.py:11]()

### Brute / Superbrute
Advanced parsing modes in the CLI and search utilities that bypass strict header alignment rules. `--brute` scans a blob for embedded `_FVH` signatures, while `--superbrute` performs byte-by-byte exhaustive object inspection across unstructured binary data.
- **Code Entity**: CLI flags `-b/--brute`, `--superbrute` [README.rst:74-76](), and `find_volumes()` [uefi_firmware/uefi.py:133-169]().

Sources: [README.rst:74-76](), [README.rst:101](), [uefi_firmware/uefi.py:133-169]()

---

## 4. Architectural Concept-to-Code Mapping Diagrams

### Diagram 1: Firmware Jargon to Core Classes
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FV["FirmwareVolume"]
        FFS["FirmwareFileSystem"]
        CAP["Capsule"]
        DES["FlashDescriptor"]
    end

    subgraph "CodeEntitySpace"
        FV_CLS["FirmwareVolume uefi.py:FirmwareVolume"]
        FFS_CLS["FirmwareFileSystem uefi.py:FirmwareFileSystem"]
        CAP_CLS["EFICapsule uefi.py:EFICapsule"]
        DES_CLS["FlashDescriptor flash.py:FlashDescriptor"]
    end

    FV --> FV_CLS
    FFS --> FFS_CLS
    CAP --> CAP_CLS
    DES --> DES_CLS
```
Sources: [uefi_firmware/uefi.py:1](), [uefi_firmware/flash.py:89]()

### Diagram 2: Parsing Pipeline Concepts to Implementation
```mermaid
graph TD
    subgraph "ConceptSpace"
        AP["AutoParser Detection"]
        TT["TypeTester Heuristics"]
        BR["Superbrute Scan"]
    end

    subgraph "CodeEntitySpace"
        AP_CLS["AutoParser base.py:AutoParser"]
        TT_FUNC["TESTERS checker.py:TESTERS"]
        BR_FUNC["find_volumes uefi.py:find_volumes"]
    end

    AP --> AP_CLS
    TT --> TT_FUNC
    BR --> BR_FUNC
```
Sources: [uefi_firmware/uefi.py:133-169]()