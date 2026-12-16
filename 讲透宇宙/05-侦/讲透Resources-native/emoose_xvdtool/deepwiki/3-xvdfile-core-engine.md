<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 3 XvdFile Core Engine · fetched 2026-11-16 -->

# XvdFile Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)

</details>



The `XvdFile` core engine serves as the primary abstraction layer in `libxboxone` for parsing, inspecting, modifying, and serializing Xbox Virtual Disk (`.xvd`) and container (`.xvc`) files. It coordinates low-level binary layout parsing, address translation, cryptographic verification, hash tree validation, mutable data management, and filesystem extraction.

For details on the underlying file structure, see [XVD/XVC Format](#2).

## Architecture & Subsystem Orchestration

The `XvdFile` class acts as a central coordinator (`[LibXboxOne/XVD/XVDFile.cs:13-14]()`), managing header metadata (`[LibXboxOne/XVD/XVDFile.cs:43-50]`) and dispatching operations to specialized subsystems such as mathematical block calculations, cryptographic decryption, integrity verification, and virtual filesystem mounting.

```mermaid
graph TD
    sub:XvdFile[""XvdFile""] --> math[""XvdMath"" ]
    sub:XvdFile --> hash[""HashUtils"" ]
    sub:XvdFile --> crypto[""AesXts"" ]
    sub:XvdFile --> fs[""XvdFilesystem"" ]
    
    sub:XvdFile --> io[""IO (Stream Management)""]
    sub:XvdFile --> hdr[""XvdHeader & Metadata Structures""]

    style sub:XvdFile fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 1: XvdFile subsystem integration and architectural dependencies.*

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:13-71]()`

---

## 3.1 Offsets, Math & Address Translation

XVD files manage data across fixed and dynamic layouts using rigid page (`0x1000` bytes) and block (`0xAA000` bytes) alignments [LibXboxOne/XVD/XVDFile.cs:21-22](). The engine relies on helper functions to map virtual sector requests to physical disk offsets, handle Block Allocation Tables (BAT) for dynamically sized containers, and calculate region boundaries.

For details, see [Offsets, Math & Address Translation](#3.1).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:15-37]()`
- `[LibXboxOne/XVD/XVDFile.cs:142-154]()`

---

## 3.2 Hash Trees & Integrity

To ensure block-level data integrity, XVD files employ multi-level hash trees. The core engine verifies page hashes against root certificates and data blocks using specialized verification routines (`VerifyHashTree` and `VerifyDataHashTree`), supporting dynamic rehash and tree generation operations.

For details, see [Hash Trees & Integrity](#3.2).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:51-53]()`
- `[LibXboxOne/XVD/XVDFile.cs:97-114]()`

---

## 3.3 Encryption & Decryption

Encrypted XVD volumes utilize AES-XTS crypt sections with computed sector tweaks derived from virtual block addresses and Content Integrity Keys (CIK) or Offline Download Keys (ODK). The engine handles CIK unwrapping via Durango key storage and transparently decrypts/encrypts pages during read and write operations.

For details, see [Encryption & Decryption](#3.3).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:55-55]()`
- `[LibXboxOne/XVD/XVDFile.cs:82-83]()`
- `[LibXboxOne/XVD/XVDFile.cs:128-128]()`

---

## 3.4 Mutable Data & Structural Edits

Mutable Data Units (MDUs) allow containers to store delta changes, updates, or metadata overlays without rewriting the underlying static image layers. The `XvdFile` engine manages MDU insertion, removal, data purging, and signature resigning under save-once lifecycle semantics.

For details, see [Mutable Data & Structural Edits](#3.4).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:92-93]()`
- `[LibXboxOne/XVD/XVDFile.cs:95-95]()`

---

## 3.5 Filesystem Extraction, VHD Conversion & Mounting

By integrating with DiscUtils, `XvdFilesystem` and `XvdFilesystemStream` expose the contents of NTFS-formatted XVD partitions directly to the host operating system. This subsystem enables file extraction, VHD image export, and live virtual disk mounting via `xsapi.dll` interop.

For details, see [Filesystem Extraction, VHD Conversion & Mounting](#3.5).

**Sources:**
- `[LibXboxOne/XVD/XVDFile.cs:70-70]()`

---

