<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/titanm · page 2 citadelimgloader: Ghidra Firmware Loader · fetched 2026-11-16 -->

# citadelimgloader: Ghidra Firmware Loader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BHUSA_2022/Titan_BHUSA.pdf](BHUSA_2022/Titan_BHUSA.pdf)
- [README.md](README.md)

</details>



The `citadelimgloader` is a Ghidra extension designed to parse and load Google Titan M (Citadel) firmware images. It automates the process of mapping the firmware's complex memory layout, identifying partition boundaries, and defining the structures required for static analysis.

This loader is essential for security researchers looking to reverse engineer the Citadel firmware, as the binary format includes proprietary headers and non-standard memory mappings that standard ELF or raw binary loaders cannot handle.

## Component Overview

The loader functionality is split into two primary areas: the Ghidra plugin infrastructure and the internal logic for parsing the Citadel firmware image format.

### 1. Ghidra Plugin Architecture and Build
The plugin is implemented as a Java-based Ghidra extension. It utilizes the Ghidra Loader API to provide a seamless "File -> Import" experience for Citadel binaries. It defines the hardware-specific memory constants, such as flash bases and partition sizes, necessary to reconstruct the device's runtime environment within Ghidra.

For details on the plugin structure, build instructions, and memory map constants, see [Ghidra Plugin Architecture and Build](#2.1).

### 2. Citadel Firmware Image Format
Citadel firmware binaries are structured with a specific `SignedHeader`. This header contains metadata including versioning (epoch, major, minor), hardware fuse maps, and cryptographic signatures. The firmware is divided into different regions (RO, RW_A, RW_B), which the loader must correctly identify to map code and data segments to their respective addresses.

For details on the `SignedHeader` structure and flash partition layout, see [Citadel Firmware Image Format and SignedHeader](#2.2).

## System Architecture

The following diagram illustrates how the `citadelimgloader` bridges the gap between a raw firmware binary and a structured Ghidra project.

**Diagram: Loader Data Flow**
```mermaid
graph TD
    subgraph "Input"
        "Firmware_Binary"["Citadel Firmware Binary (.bin)"]
    end

    subgraph "citadelimgloader (Ghidra Plugin)"
        "Loader_Class"["CitadelImgLoaderLoader.java"]
        "Header_Parser"["SignedHeader Structure"]
        "Mem_Map"["Memory Map Constants"]
    end

    subgraph "Ghidra Workspace"
        "Ghidra_Program"["Ghidra Program Database"]
        "Segments"["Memory Segments (RO/RW)"]
        "Symbols"["Defined Symbols & Entry Points"]
    end

    "Firmware_Binary" --> "Loader_Class"
    "Loader_Class" --> "Header_Parser"
    "Header_Parser" --> "Mem_Map"
    "Mem_Map" --> "Ghidra_Program"
    "Ghidra_Program" --> "Segments"
    "Ghidra_Program" --> "Symbols"
```
Sources: [README.md:6-6](), [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:1-50]()

## Code Entity Mapping

The loader maps specific firmware header fields to Ghidra's memory model using constants defined in the plugin.

**Table: Key Loader Entities**

| Code Entity | Role | Location |
|:---|:---|:---|
| `CitadelImgLoaderLoader` | Main loader class implementing `AbstractLibrarySupportLoader`. | `citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java` |
| `SignedHeader` | Java representation of the Citadel firmware header. | `citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java` |
| `CHIP_FLASH_BASE` | Constant defining the start of the flash memory. | `citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java` |
| `SIGNATURE_MAGIC` | Magic bytes used to validate the Citadel header. | `citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java` |

**Diagram: Header to Memory Mapping**
```mermaid
graph LR
    subgraph "citadelimgloader::SignedHeader"
        "magic"["magic (0x55444b4e)"]
        "epoch"["epoch"]
        "major"["major"]
        "minor"["minor"]
    end

    subgraph "Ghidra::MemoryBlock"
        "RO_Region"["RO Segment (0x00000000)"]
        "RW_A_Region"["RW_A Segment (CHIP_RW_A_MEM_OFF)"]
        "RW_B_Region"["RW_B Segment (CHIP_RW_B_MEM_OFF)"]
    end

    "magic" -.-> "Loader_Validation"
    "epoch" --> "Metadata_Info"
    "RO_Region" --- "citadelimgloader::CitadelImgLoaderLoader"
    "RW_A_Region" --- "citadelimgloader::CitadelImgLoaderLoader"
```
Sources: [citadelimgloader/src/main/java/citadelimgloader/CitadelImgLoaderLoader.java:30-100](), [citadelimgloader/src/main/java/citadelimgloader/SignedHeader.java:10-40]()

---

