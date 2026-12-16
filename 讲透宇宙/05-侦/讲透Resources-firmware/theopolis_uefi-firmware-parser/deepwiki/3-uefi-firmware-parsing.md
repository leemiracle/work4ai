<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 3 UEFI Firmware Parsing · fetched 2026-11-16 -->

# UEFI Firmware Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/uefi.py](uefi_firmware/uefi.py)

</details>



## Purpose and Scope

This section provides an architectural overview of `uefi_firmware/uefi.py` `[uefi_firmware/uefi.py:1-4]`, the largest core module in `uefi-firmware-parser`. This module defines the primary hierarchy of UEFI firmware abstractions—spanning firmware volumes, file systems, files, sections, NVRAM variable stores, and update capsules. 

For deep technical specifications, implementation details, and edge cases, please refer to the child pages linked in each subsection below.

---

## 3.1. Firmware Volumes and the Firmware File System

UEFI firmware images are structured hierarchically, starting with physical or logical Flash devices that contain one or more Firmware Volumes (FVs). A firmware volume is identified by its `_FVH` signature and parsed via the `FirmwareVolume` class, which processes block maps, volume headers, and volume attributes.

Within each volume, the Firmware File System (FFS) manages individual files (`FirmwareFile`). FFS files contain attributes, states, file types, and size headers. Containers holding multiple volumes are managed via `MultiVolumeContainer`.

```mermaid
graph TD
    A["FirmwareVolume"] -->|processes| B["_FVH Header & Block Maps"]
    A -->|contains| C["FirmwareFileSystem"]
    C -->|extracts| D["FirmwareFile Headers & States"]
    D -->|managed by| E["MultiVolumeContainer"]
```
Sources: `[uefi_firmware/uefi.py:133-169]()`

For detailed technical specifications, see [Firmware Volumes and the Firmware File System](#3.1).

---

## 3.2. Sections, Compression and DEPEX

Individual `FirmwareFile` instances contain one or more sections (`FirmwareFileSystemSection`). Sections encapsulate executable PE32 images, raw data, user interfaces, or specialized payload data. 

The parsing pipeline handles complex encapsulation layers, including:
- **Compressed Sections**: Processed via `decompress()` `[uefi_firmware/uefi.py:111-131]()` using pluggable compression algorithms.
- **GUID-Defined Sections**: Encapsulated data streams defined by custom GUIDs.
- **Dependency Expressions (DEPEX)**: Evaluated using bytecode decoding implemented in `parse_depex()` `[uefi_firmware/uefi.py:19-69]`.

```mermaid
graph TD
    A["FirmwareFile"] -->|contains| B["FirmwareFileSystemSection"]
    B -->|type CompressedSection| C["decompress()"]
    B -->|type GuidDefinedSection| D["GuidDefinedSection"]
    B -->|type DEPEX| E["parse_depex()"]
```
Sources: `[uefi_firmware/uefi.py:19-85]`, `[uefi_firmware/uefi.py:111-131]()`

For detailed technical specifications, see [Sections, Compression and DEPEX](#3.2).

---

## 3.3. Capsules and NVRAM Variable Stores

In addition to boot firmware volumes, `uefi.py` models non-volatile storage and update mechanisms:
- **Capsules**: `FirmwareCapsule` handles signed and unsigned update containers (including standard EFI and Aptio formats).
- **Variable Stores**: `FirmwareVariableStore` `[uefi_firmware/uefi.py:188-196]` and `FirmwareVariable` `[uefi_firmware/uefi.py:198-207]` manage NVRAM variables.
- **NVAR / VSS / EVSA**: Specialized variable formats such as `NVARVariable` `[uefi_firmware/uefi.py:208-228]` parse variable names, GUIDs, and NVRAM data structures.

```mermaid
graph TD
    A["FirmwareCapsule"] -->|contains| B["FirmwareVariableStore"]
    B -->|hosts| C["NVARVariable"]
    B -->|hosts| D["VSS / EVSA Variables"]
```
Sources: `[uefi_firmware/uefi.py:188-228]()`

For detailed technical specifications, see [Capsules and NVRAM Variable Stores](#3.3).

---

## 3.4. Rebuilding and Checksums

To support firmware modification, injection, and generation workflows, core objects implement a `build()` interface. Reconstructing binary structures requires strict adherence to alignment rules, padding calculations, and header integrity checks.

Integrity verification relies on checksum routines implemented in `uefi.py`:
- `calculate_checksum8()` `[uefi_firmware/uefi.py:170-175]`: Computes 8-bit header checksums.
- `calculate_checksum16()` `[uefi_firmware/uefi.py:177-185]`: Computes 16-bit word checksums for FVs and headers.

```mermaid
graph TD
    A["FirmwareObject.build()"] -->|applies| B["calculate_checksum8()"]
    A -->|applies| C["calculate_checksum16()"]
    A -->|enforces| D["Alignment & Padding Rules"]
```
Sources: `[uefi_firmware/uefi.py:170-186]()`

For detailed technical specifications, see [Rebuilding and Checksums](#3.4).

---

