<!-- source: DeepWiki mcp.deepwiki.com · repo platomav/BIOSUtilities · page 4 Extraction Utilities · fetched 2026-11-16 -->

# Extraction Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This page is an index of all `BIOSUtility` subclasses that perform format detection and extraction. It describes what format each class handles, what external dependencies each requires, and how some utilities delegate to other utilities internally (nested extraction). For details on the base class contract (`check_format`, `parse_format`, constructor parameters), see [BIOSUtility Base Class](#3.1). For the shared infrastructure these utilities rely on, see [Common Utilities](#3.2) and [External Dependencies](#3.3).

---

## Utility Index

Each utility is a subclass of `BIOSUtility` defined in its own module under `biosutilities/`. The table below maps each class to its module, target format, and required dependencies.

| Class | Module | Vendor / Format | Required Extras |
|---|---|---|---|
| `AmiPfatExtract` | `ami_pfat_extract.py` | AMI BIOS Guard (PFAT) images | `big_script_tool.py` (optional) |
| `AmiUcpExtract` | `ami_ucp_extract.py` | AMI UCP Update executables | 7-Zip, TianoCompress, `big_script_tool.py` (optional) |
| `AppleEfiIm4pSplit` | `apple_efi_im4p_split.py` | Apple IM4P multi-EFI files | — |
| `AppleEfiIdentify` | `apple_efi_identify.py` | Apple EFI image identification | UEFIFind, UEFIExtract |
| `AppleEfiPkgExtract` | `apple_efi_pkg_extract.py` | Apple EFI PKG packages | 7-Zip, UEFIFind, UEFIExtract |
| `AppleEfiPbzxExtract` | `apple_efi_pbzx_extract.py` | Apple PBZX compressed images | 7-Zip |
| `AwardBiosExtract` | `award_bios_extract.py` | Award BIOS LZH modules | 7-Zip |
| `DellPfsExtract` | `dell_pfs_extract.py` | Dell PFS update images, ThinOS PKG | `big_script_tool.py` (optional) |
| `FujitsuSfxExtract` | `fujitsu_sfx_extract.py` | Fujitsu SFX BIOS packages | 7-Zip |
| `FujitsuUpcExtract` | `fujitsu_upc_extract.py` | Fujitsu UPC EFI images | TianoCompress |
| `InsydeIfdExtract` | `insyde_ifd_extract.py` | Insyde iFlash / iFdPacker | 7-Zip |
| `PanasonicBiosExtract` | `panasonic_bios_extract.py` | Panasonic BIOS Package executables | 7-Zip, `pefile`, `dissect.util` |
| `PhoenixTdkExtract` | `phoenix_tdk_extract.py` | Phoenix TDK Packer executables | `pefile` |
| `PortwellEfiExtract` | `portwell_efi_extract.py` | Portwell EFI update executables | `pefile`, TianoCompress |
| `ToshibaComExtract` | `toshiba_com_extract.py` | Toshiba BIOS COM images | ToshibaComExtractor (`comextract`) |
| `VaioPackageExtract` | `vaio_pkg_extract.py` | VAIO Packaging Manager archives | 7-Zip |

Sources: [README.md:220-548]()

---

## Class-to-Module Map

**Diagram: Utility classes and their source modules**

```mermaid
graph LR
    subgraph "AMI"
        AmiPfatExtract["AmiPfatExtract\nami_pfat_extract.py"]
        AmiUcpExtract["AmiUcpExtract\nami_ucp_extract.py"]
    end
    subgraph "Apple"
        AppleEfiIm4pSplit["AppleEfiIm4pSplit\napple_efi_im4p_split.py"]
        AppleEfiIdentify["AppleEfiIdentify\napple_efi_identify.py"]
        AppleEfiPkgExtract["AppleEfiPkgExtract\napple_efi_pkg_extract.py"]
        AppleEfiPbzxExtract["AppleEfiPbzxExtract\napple_efi_pbzx_extract.py"]
    end
    subgraph "Other Vendors"
        AwardBiosExtract["AwardBiosExtract\naward_bios_extract.py"]
        DellPfsExtract["DellPfsExtract\ndell_pfs_extract.py"]
        FujitsuSfxExtract["FujitsuSfxExtract\nfujitsu_sfx_extract.py"]
        FujitsuUpcExtract["FujitsuUpcExtract\nfujitsu_upc_extract.py"]
        InsydeIfdExtract["InsydeIfdExtract\ninsyde_ifd_extract.py"]
        PanasonicBiosExtract["PanasonicBiosExtract\npanasonic_bios_extract.py"]
        PhoenixTdkExtract["PhoenixTdkExtract\nphoenix_tdk_extract.py"]
        PortwellEfiExtract["PortwellEfiExtract\nportwell_efi_extract.py"]
        ToshibaComExtract["ToshibaComExtract\ntoshiba_com_extract.py"]
        VaioPackageExtract["VaioPackageExtract\nvaio_pkg_extract.py"]
    end
    subgraph "Base"
        BIOSUtility["BIOSUtility\nbiosutility.py"]
    end
    BIOSUtility --> AmiPfatExtract
    BIOSUtility --> AmiUcpExtract
    BIOSUtility --> AppleEfiIm4pSplit
    BIOSUtility --> AppleEfiIdentify
    BIOSUtility --> AppleEfiPkgExtract
    BIOSUtility --> AppleEfiPbzxExtract
    BIOSUtility --> AwardBiosExtract
    BIOSUtility --> DellPfsExtract
    BIOSUtility --> FujitsuSfxExtract
    BIOSUtility --> FujitsuUpcExtract
    BIOSUtility --> InsydeIfdExtract
    BIOSUtility --> PanasonicBiosExtract
    BIOSUtility --> PhoenixTdkExtract
    BIOSUtility --> PortwellEfiExtract
    BIOSUtility --> ToshibaComExtract
    BIOSUtility --> VaioPackageExtract
```

Sources: [README.md:220-548]()

---

## Additional Constructor Arguments

Most utilities accept only the three base arguments (`input_object`, `extract_path`, `padding`). A few expose extra flags that affect extraction behavior:

| Class | Extra Argument | Type | Purpose |
|---|---|---|---|
| `AmiUcpExtract` | `checksum` | `bool` | Verify AMI UCP checksums (slow) |
| `AppleEfiIdentify` | `silent` | `bool` | Suppress structure display |
| `DellPfsExtract` | `advanced` | `bool` | Extract signatures and metadata |
| `DellPfsExtract` | `structure` | `bool` | Show PFS structure information |

`AppleEfiIdentify` also populates public attributes after `parse_format()` completes: `efi_file_name` (`str`), `intel_bios_info` (`dict[str, str]`), and `apple_rom_version` (`dict[str, str]`).

Sources: [README.md:251-321]()

---

## Nested Extraction Pattern

Several utilities detect embedded sub-formats during extraction and instantiate other utility classes internally to process them. This allows recursive handling of layered firmware packaging without any action from the caller.

**Diagram: Inter-utility delegation relationships**

```mermaid
flowchart TD
    DellPfsExtract["DellPfsExtract\ndell_pfs_extract.py"]
    AmiUcpExtract["AmiUcpExtract\nami_ucp_extract.py"]
    InsydeIfdExtract["InsydeIfdExtract\ninsyde_ifd_extract.py"]
    PanasonicBiosExtract["PanasonicBiosExtract\npanasonic_bios_extract.py"]
    AmiPfatExtract["AmiPfatExtract\nami_pfat_extract.py"]

    DellPfsExtract -->|"PFS entry contains PFAT blocks\n_parse_pfat_pfs()"| AmiPfatExtract
    AmiUcpExtract -->|"UAF tag contains PFAT image"| AmiPfatExtract
    AmiUcpExtract -->|"UAF tag contains Insyde SFX"| InsydeIfdExtract
    AmiUcpExtract -->|"UAF tag contains nested UCP"| AmiUcpExtract
    PanasonicBiosExtract -->|"RCDATA resource contains PFAT\nafter LZNT1 decompress"| AmiPfatExtract
    InsydeIfdExtract -->|"iFdPacker extracted files\nmay be Insyde images"| InsydeIfdExtract
```

Key points about this pattern:

- **`AmiPfatExtract`** is the most-reused delegate. It is invoked by `DellPfsExtract`, `AmiUcpExtract`, and `PanasonicBiosExtract` whenever a PFAT block is encountered during their own parsing.
- **`AmiUcpExtract`** calls itself recursively when a UAF module contains a nested UCP structure.
- **`InsydeIfdExtract`** calls itself recursively when files decompressed from an iFdPacker archive are themselves valid Insyde images.
- The caller passes the intermediate extracted data as `input_object` (bytes) to the delegated utility, keeping all interactions within the standard `check_format()` / `parse_format()` interface.

Sources: [README.md:247-268](), [README.md:446-476]()

---

## Format Detection Summary

Each utility's `check_format()` method looks for a format-specific signature. The table below summarizes the primary detection mechanism used by each class.

| Class | Primary Detection Mechanism |
|---|---|
| `AmiPfatExtract` | AMI PFAT header magic / revision byte |
| `AmiUcpExtract` | UAF container header tag |
| `AppleEfiIm4pSplit` | IM4P ASN.1 structure tag |
| `AppleEfiIdentify` | `PAT_MICROSOFT_MZ` + UEFIFind IBIOSI pattern |
| `AppleEfiPkgExtract` | PKG / `.tar` archive structure |
| `AppleEfiPbzxExtract` | PBZX magic bytes |
| `AwardBiosExtract` | `PAT_AWARD_LZH` regex pattern |
| `DellPfsExtract` | `PAT_DELL_HDR` / `PAT_DELL_PKG` regex patterns |
| `FujitsuSfxExtract` | CAB-based SFX signature |
| `FujitsuUpcExtract` | EFI compression header / `.UPC` extension |
| `InsydeIfdExtract` | `PAT_INSYDE_IFL` / `PAT_INSYDE_SFX` regex patterns |
| `PanasonicBiosExtract` | PE description string (`UNPACK UTILITY` / `BIOS UPDATE`) |
| `PhoenixTdkExtract` | TDK Packer executable signature + base offset |
| `PortwellEfiExtract` | `PAT_MICROSOFT_MZ` + `PAT_PORTWELL_EFI` pattern |
| `ToshibaComExtract` | Toshiba COM image byte pattern |
| `VaioPackageExtract` | VAIO Packaging Manager header / magic |

Pattern constants (`PAT_DELL_HDR`, `PAT_AWARD_LZH`, etc.) are defined in `biosutilities/common/patterns.py` and imported by the utilities that use them. See [Common Utilities](#3.2) for the full list.

Sources: [README.md:220-548]()

---

## Detail Pages

Each utility or utility group has a dedicated sub-page with full structural documentation:

| Page | Utilities Covered |
|---|---|
| [AMI Utilities](#4.1) | `AmiPfatExtract`, `AmiUcpExtract` |
| [Apple EFI Utilities](#4.2) | `AppleEfiIm4pSplit`, `AppleEfiIdentify`, `AppleEfiPkgExtract`, `AppleEfiPbzxExtract` |
| [Award BIOS Extractor](#4.3) | `AwardBiosExtract` |
| [Dell PFS Extractor](#4.4) | `DellPfsExtract` |
| [Fujitsu Utilities](#4.5) | `FujitsuSfxExtract`, `FujitsuUpcExtract` |
| [Insyde iFlash/iFdPacker Extractor](#4.6) | `InsydeIfdExtract` |
| [Panasonic BIOS Extractor](#4.7) | `PanasonicBiosExtract` |
| [Phoenix TDK Extractor](#4.8) | `PhoenixTdkExtract` |
| [Portwell EFI Extractor](#4.9) | `PortwellEfiExtract` |
| [Toshiba COM Extractor](#4.10) | `ToshibaComExtract` |
| [VAIO Package Extractor](#4.11) | `VaioPackageExtract` |

---

