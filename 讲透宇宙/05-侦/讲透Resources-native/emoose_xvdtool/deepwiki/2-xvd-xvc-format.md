<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 2 XVD/XVC Format · fetched 2026-11-16 -->

# XVD/XVC Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDStructs.cs](LibXboxOne/XVD/XVDStructs.cs)
- [LibXboxOne/XVD/XvcRegionId.cs](LibXboxOne/XVD/XvcRegionId.cs)
- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



## Purpose and Scope
This section covers the structural organization and on-disk layout of Xbox One XVD (Xbox Virtual Disk) and XVC (Xbox Virtual Container) packages. XVD files encapsulate system images, whereas XVC files package game titles and assets with enhanced segmentation and distribution features. This parent page outlines the major structural components, cryptographic context, and container layouts. For deep technical specifications, refer to the child pages.

Sources: [README.md:8-10](), [xvd_info.md:1-3]()

---

## High-Level Container Architecture

The container architecture bridges high-level disk structures to their corresponding programmatic representations within `LibXboxOne`. The primary entry point for parsing and manipulating these packages is `XvdFile`, which interprets the `XvdHeader` and manages region lookups via `XvcRegionId`.

Title: Figure 1: XVD/XVC Container Processing Architecture
```mermaid
graph TD
    Container["XvdFile"] --> Header["XvdHeader"]
    Container --> Regions["XvcRegionId"]
    Header --> Flags["XvdVolumeFlags"]
    Header --> Ext["XvdExtEntry"]
    Regions --> Meta["MetadataXvc / MetadataFilesystem"]
    Regions --> Emb["EmbeddedXvd"]
    Regions --> Mut["MutableData"]
```
Sources: [LibXboxOne/XVD/XVDStructs.cs:10-112](), [LibXboxOne/XVD/XvcRegionId.cs:3-11]()

---

## 2.1. Header & Metadata Structures

The initial 0x200 to 0xE00 region of an XVD/XVC package is occupied by the `XvdHeader` structure [LibXboxOne/XVD/XVDStructs.cs:10-112](). This structure contains metadata such as the package signature, magic bytes (`msft-xvd`), drive dimensions (`DriveSize`), unique identifiers (`VDUID`, `UDUID`, `PDUID`), content types, and block dimensions. Additionally, it defines extension entries (`XvdExtEntry`) and key material references.

For full structural layouts, field offsets, update segments, region specifiers, license blocks, and validation routines, see [Header & Metadata Structures](#2.1).

Sources: [LibXboxOne/XVD/XVDStructs.cs:10-145](), [xvd_info.md:4-5]()

---

## 2.2. Enums, Flags & Constants

Package behavior, encryption modes, and layout parsing are governed by various enumerations and flags defined across the library. These include `XvdType` and `XvdContentType` specifying container classes, `XvdVolumeFlags` controlling sector sizes and layout properties, `XvcRegionId` defining distinct partitions within an XVC [LibXboxOne/XVD/XvcRegionId.cs:3-11](), and `OdkIndex` mapping Offline Distribution Key slots.

For a comprehensive catalog of volume flags, region identifiers, cryptographic constants, and key slots, see [Enums, Flags & Constants](#2.2).

Sources: [LibXboxOne/XVD/XVDStructs.cs:18-35](), [LibXboxOne/XVD/XvcRegionId.cs:1-12]()

---

## 2.3. Disk Layout Specification

The on-disk sequence of an XVD/XVC file follows a strict hierarchical ordering. It begins with an RSA signature block and the master header, followed optionally by an embedded XVD, the multi-level SHA-256 hash tree, persistent local storage (user data), and finally the XVC descriptor and filesystem payload. 

Title: Figure 2: On-Disk Container Layout Mapping
```mermaid
graph LR
    Sig["RSAHeaderSignature0x0"] --> Hdr["XvdHeader0x200"]
    Hdr --> Exvd["EmbeddedXVDOptional"]
    Exvd --> Hash["HashTreeArea"]
    Hash --> User["UserDataPLS"]
    User --> Data["XvcDescriptorAndFilesystem"]
```

The Platform Security Processor (PSP) layer interacts with the package header to resolve instance keys (`CIK`) via the `psp.sys` driver interface [xvd_info.md:33-41]().

For the detailed narrative of byte offsets, hash tree validation layers, and PSP security roles, see [Disk Layout Specification](#2.3).

Sources: [xvd_info.md:4-16](), [xvd_info.md:33-41]()

---

