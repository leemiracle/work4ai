<!-- source: DeepWiki mcp.deepwiki.com · repo theopolis/uefi-firmware-parser · page 4 Vendor and Platform Formats · fetched 2026-11-16 -->

# Vendor and Platform Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uefi_firmware/flash.py](uefi_firmware/flash.py)
- [uefi_firmware/me.py](uefi_firmware/me.py)
- [uefi_firmware/pfs.py](uefi_firmware/pfs.py)
- [uefi_firmware/structs/flash_structs.py](uefi_firmware/structs/flash_structs.py)

</details>



The purpose of this section is to provide a high-level overview of non-UEFI-core binary formats supported by `uefi-firmware-parser`. While standard UEFI firmware volumes and file systems constitute the primary target of the framework, modern firmware images often encapsulate these volumes inside vendor-specific container formats, flash layouts, or platform update packages. 

The parser handles these complex layouts by mapping them through specialized submodules before handing extracted regions down to the core UEFI parsing pipeline.

```mermaid
graph TD
title "Vendor and Platform Formats Parsing Architecture"
subgraph "Natural Language"
    A["IntelFlashImage"] --> B["FlashDescriptor"]
    B --> C["BIOSRegion"]
    B --> D["IntelMEPartition"]
end
subgraph "Code Entity Space"
    E["uefi_firmware/flash.py:FlashDescriptor"] --> F["uefi_firmware/flash.py:FlashRegion"]
    F --> G["uefi_firmware/uefi.py:FirmwareVolume"]
    F --> H["uefi_firmware/me.py:MeContainer"]
end
A --> E
C --> G
D --> H
```
Sources: `uefi_firmware/flash.py:89-184`, `uefi_firmware/me.py:52-168`

---

## 4.1 Intel Flash Descriptor and Regions

Intel platform firmware images typically start with a Flash Descriptor that defines the layout of the SPI flash chip, including region boundaries, master access permissions, and component straps. The parser implements this via `FlashDescriptor` in `uefi_firmware/flash.py` [uefi_firmware/flash.py:89-184], which validates the signature `FLASH_HEADER` (`\x5A\xA5\xF0\x0F`) defined in `uefi_firmware/structs/flash_structs.py` [uefi_firmware/structs/flash_structs.py:3-3].

The descriptor parses component maps (`DescriptorMap`), region permissions (`MasterSection`), and offsets (`RegionSection`) to slice out distinct flash regions: BIOS, Management Engine (ME), Gigabit Ethernet (GbE), and Power Down Reset (PDR). Each extracted region is wrapped in a `FlashRegion` object [uefi_firmware/flash.py:33-86] that recursively initiates UEFI volume scanning or ME container parsing depending on the region type.

For details, see [Intel Flash Descriptor and Regions](#4.1).

Sources: `uefi_firmware/flash.py:12-184`, `uefi_firmware/structs/flash_structs.py:1-59`

---

## 4.2 Intel Management Engine (me.py)

The Intel Management Engine (ME) region inside a flash image is structured as a separate modular firmware store containing Firmware Partition Table (FPT) partitions, Huffman- or LZMA-compressed modules, manifests, and variable stores. The codebase handles this through `MeContainer` and related classes defined in `uefi_firmware/me.py` [uefi_firmware/me.py:52-168].

Individual modules are parsed via `MeModule` [uefi_firmware/me.py:82-168], extracting version attributes, flags, power types, and handling optional LZMA decompression via `efi_compressor.LzmaDecompress` [uefi_firmware/me.py:73-77].

For details, see [Intel Management Engine (me.py)](#4.2).

Sources: `uefi_firmware/me.py:1-182`

---

## 4.3 Dell PFS and HDR Updates

Dell firmware update payloads often use the PFS (Platform Firmware Storage) container format or HDR update headers. The file `uefi_firmware/pfs.py` [uefi_firmware/pfs.py:1-200] implements `PFHeader` and `PFRegion` to parse the `$PFH` signature header structure, image tables, and embedded firmware volumes [uefi_firmware/pfs.py:63-140]. Additionally, `PFSPartitionedSection` [uefi_firmware/pfs.py:141-200] handles chunked and partitioned section layouts characteristic of complex Dell system BIOS recovery images.

```mermaid
graph TD
title "Dell PFS and Firmware Package Parsing"
subgraph "Natural Language"
    J["DellPFSUpdateFile"] --> K["PFHeader_PFH"]
    K --> L["PFRegionEntries"]
end
subgraph "Code Entity Space"
    M["uefi_firmware/pfs.py:PFHeader"] --> N["uefi_firmware/pfs.py:PFRegion"]
    N --> O["uefi_firmware/pfs.py:PFSPartitionedSection"]
end
J --> M
L --> N
```
Sources: `uefi_firmware/pfs.py:63-200`

For details, see [Dell PFS and HDR Updates](#4.3).

Sources: `uefi_firmware/pfs.py:1-200`

---

## 4.4 GUID Databases

To provide readable output for vendor-specific protocols, file types, and capsule identifiers, `uefi-firmware-parser` bundles a comprehensive GUID dictionary package under `uefi_firmware/guids`. This module maps raw 16-byte GUID byte sequences to human-readable string names across American Megatrends (AMI), Dell, Lenovo, ASRock, Qualcomm, and generic UEFI specifications.

Functions within this package support reverse lookup operations (e.g., `get_guid_name`), ensuring that `showinfo()` and JSON exports display descriptive identifiers rather than raw hex strings.

For details, see [GUID Databases](#4.4).

Sources: `uefi_firmware/guids/`

---

