<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Keys/DurangoKeys.cs](LibXboxOne/Keys/DurangoKeys.cs)
- [LibXboxOne/Keys/KeyEntry.cs](LibXboxOne/Keys/KeyEntry.cs)
- [LibXboxOne/XVD/XVDFile.cs](LibXboxOne/XVD/XVDFile.cs)
- [LibXboxOne/XVD/XVDStructs.cs](LibXboxOne/XVD/XVDStructs.cs)
- [LibXboxOne/XVD/XvcRegionId.cs](LibXboxOne/XVD/XvcRegionId.cs)
- [README.md](README.md)
- [xvd_info.md](xvd_info.md)

</details>



This page serves as a technical glossary for the `xvdtool` codebase (`https://github.com/emoose/xvdtool`), defining core terminology, acronyms, data structures, and cryptographic components used across the `LibXboxOne` library and command-line interfaces. Each entry connects conceptual terminology to code entities and implementation files.

---

## Terminology & Acronyms

### XVD (Xbox Virtual Disk)
* **Definition:** A secured, block-structured container format used by the Xbox One operating system to store system images, app packages, and data partitions (similar to Xbox 360 STFS packages).
* **Code Entities:** Managed via `LibXboxOne.XvdFile` (`LibXboxOne/XVD/XVDFile.cs:13-1255`) and represented by header structures like `XvdHeader` (`LibXboxOne/XVD/XVDStructs.cs:10-112`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:13-1255`, `LibXboxOne/XVD/XVDStructs.cs:10-112`, `README.md:8`, `xvd_info.md:1-5`

### XVC (Xbox Virtual Container / Content)
* **Definition:** A modified variant of the XVD format utilized specifically for distributing and storing game titles and downloadable content (DLC). XVC files incorporate an unencrypted XVC descriptor, region specifiers, update segments, and chunk-based or region-based encryption.
* **Code Entities:** `XvdFile.IsXvcFile` (`LibXboxOne/XVD/XVDFile.cs:80-80`), `XvcInfo`, `XvcRegionHeader`, `XvcUpdateSegment`, `XvcRegionSpecifier` (`LibXboxOne/XVD/XVDFile.cs:44-48`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:44-80`, `README.md:8`, `xvd_info.md:2-12`

### CIK (Content Instance Key)
* **Definition:** A 256-bit AES cryptographic key used to encrypt and decrypt the actual filesystem data blocks inside an XVD/XVC package. In non-XVC packages, the CIK is stored encrypted in the header (`XvdHeader.KeyMaterial`) and unwrapped using the ODK. In XVC packages, it corresponds to a specific GUID-indexed key entry.
* **Code Entities:** `DurangoKeys.TestCIK` (`LibXboxOne/Keys/DurangoKeys.cs:10-10`), `DurangoKeys.CikStorage` (`LibXboxOne/Keys/DurangoKeys.cs:24-28`), `XvdFile` CIK decryption routines.
* **Sources:** `LibXboxOne/XVD/XVDStructs.cs:58-62`, `LibXboxOne/Keys/DurangoKeys.cs:10-28`, `README.md:73-75`, `xvd_info.md:43-44`

### ODK (Offline Distribution Key)
* **Definition:** A 256-bit cryptographic key used offline by development kits or software tools to decrypt the encrypted CIK stored within an XVD package header.
* **Code Entities:** `OdkIndex` enum, `DurangoKeys.OdkStorage` (`LibXboxOne/Keys/DurangoKeys.cs:20-22`), `DurangoKeyEntry` (`LibXboxOne/Keys/KeyEntry.cs:17-56`).
* **Sources:** `LibXboxOne/Keys/DurangoKeys.cs:20-22`, `README.md:71-72`, `xvd_info.md:45-46`

### MDU (Mutable Data Unit / Mutable Data Area)
* **Definition:** An optional, writable region within an XVD package positioned after the embedded XVD and before the hash tree, used for storing persistent dynamic data or metadata modifications.
* **Code Entities:** `XvdFile.MduOffset` (`LibXboxOne/XVD/XVDFile.cs:92-93`), `XvdHeader.MutableDataPageCount` (`LibXboxOne/XVD/XVDStructs.cs:91-91`), `XvdFile.MutableDataLength` (`LibXboxOne/XVD/XVDStructs.cs:114-114`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:92-93`, `LibXboxOne/XVD/XVDStructs.cs:91-114`, `README.md:52`

### BAT (Block Allocation Table)
* **Definition:** An allocation table structure found within dynamic/sparse XVD or XVC packages that maps virtual disk blocks to physical block offsets within the data region.
* **Code Entities:** `XvdFile.ReadBat(ulong requestedBlock)` (`LibXboxOne/XVD/XVDFile.cs:142-154`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:142-154`

### PDUID / VDUID
* **Definition:** Identifiers embedded within XVD headers. `PDUID` represents the Package/Build ID (changing with every compilation), while `VDUID` represents the Volume/Drive or Content ID.
* **Code Entities:** `XvdHeader.PDUID` (`LibXboxOne/XVD/XVDStructs.cs:173-173`), `XvdHeader.VDUID` (`LibXboxOne/XVD/XVDStructs.cs:24-24`).
* **Sources:** `LibXboxOne/XVD/XVDStructs.cs:24-73`

### XBFS (Xbox Boot File System)
* **Definition:** The specialized filesystem format used inside Xbox One NAND flash memory and firmware containers to store early boot binaries, configuration files, and system modules.
* **Code Entities:** `XbfsFile`, `XbfsHeader`, `XbfsEntry` parser implementations across the codebase.
* **Sources:** `README.md:15-16`

### PSP (Platform Security Processor)
* **Definition:** A hardware security co-processor embedded on the Xbox One CPU die running custom firmware to manage secure key slots, cryptographic operations, and hardware-enforced un-wrapping (accessed via the host driver `psp.sys`).
* **Sources:** `xvd_info.md:33-38`

### Hash Tree
* **Definition:** A multi-level hierarchical tree of SHA-256 cryptographic hashes verifying the integrity of underlying data blocks. The root hash (`TopHashBlockHash`) is stored directly in the `XvdHeader`.
* **Code Entities:** `XvdFile.HashTreeOffset` (`LibXboxOne/XVD/XVDFile.cs:95-95`), `XvdFile.HashTreePageCount` (`LibXboxOne/XVD/XVDFile.cs:97-100`), `HashUtils`.
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:95-100`, `xvd_info.md:8-10, 18-27`

### AES-XTS
* **Definition:** The Xor-Ciphertext-Xor with Ciphertext Stealing mode of operation used with AES-128 to encrypt XVD data blocks. In XVC packages, the tweak value incorporates the region ID (`XvcRegionId`) and block offsets.
* **Sources:** `xvd_info.md:12, 29`

### DiscUtils
* **Definition:** An external .NET library utilized within `xvdtool` to parse, mount, and extract filesystems (specifically NTFS and GPT partition tables) contained within raw or decrypted XVD images.
* **Code Entities:** `XvdFilesystem` (`LibXboxOne/XVD/XVDFile.cs:70-70`).
* **Sources:** `LibXboxOne/XVD/XVDFile.cs:70-70`, `README.md:8`

### Red Key (Red Private Key / Red Odk)
* **Definition:** The software development kit (SDK) signing key and distribution key pair used by Microsoft developer tools and devkits to sign XVD packages and decrypt test packages.
* **Code Entities:** `DurangoKeys.RedXvdPrivateKey` (`LibXboxOne/Keys/DurangoKeys.cs:11-11`), `DurangoKeys.OdkStorage` (`LibXboxOne/Keys/DurangoKeys.cs:20-22`).
* **Sources:** `README.md:90-101`, `LibXboxOne/Keys/DurangoKeys.cs:11-22`

---

## Architecture to Code Entity Mapping

The following diagram bridges the conceptual high-level system modules and structures to their concrete C# class and file definitions in `LibXboxOne`.

```mermaid
graph TD
    subgraph Conceptual Space
        A["XVD Container"] --> B["XvdHeader Struct"]
        A --> C["Hash Tree Integrity"]
        A --> D["Filesystem Stream"]
        E["Key Management"] --> F["Offline Distribution Key (ODK)"]
        E --> G["Content Instance Key (CIK)"]
    end

    subgraph Code Entity Space
        B --> H["LibXboxOne.XvdHeader\nLibXboxOne/XVD/XVDStructs.cs"]
        C --> I["LibXboxOne.XvdFile\nLibXboxOne/XVD/XVDFile.cs"]
        D --> J["LibXboxOne.XvdFilesystem\nDiscUtils Integration"]
        F --> K["DurangoKeys.OdkStorage\nLibXboxOne/Keys/DurangoKeys.cs"]
        G --> L["DurangoKeys.CikStorage\nLibXboxOne/Keys/DurangoKeys.cs"]
    end
```
**Sources:** `LibXboxOne/XVD/XVDFile.cs:13-75`, `LibXboxOne/XVD/XVDStructs.cs:10-112`, `LibXboxOne/Keys/DurangoKeys.cs:8-29`

---

## Cryptographic & Key Lookup Flow

The relationship between key files, memory structures, and verification lookups follows a deterministic resolution path managed by `DurangoKeys` and `XvdFile`.

```mermaid
sequenceDiagram
    participant CLI as XVDTool CLI
    participant Keys as DurangoKeys
    participant File as XvdFile
    
    CLI->>Keys: LoadCikKeys() / LoadOdkKey()
    Keys->>Keys: Compute SHA256 Hash
    Keys->>Keys: Match against CikStorage / OdkStorage
    CLI->>File: Load Package (path)
    File->>File: Parse XvdHeader
    alt IsEncrypted and Non-XVC
        File->>Keys: Resolve ODK via OdkIndex
        File->>File: Decrypt Header KeyMaterial -> CIK
    else Is XVC
        File->>Keys: Query CIK by GUID
    end
    File->>File: Initialize AES-XTS Decryption Context
```
**Sources:** `LibXboxOne/XVD/XVDFile.cs:135-140`, `LibXboxOne/Keys/DurangoKeys.cs:107-169`, `README.md:103-109`

---
**Sources:** `LibXboxOne/XVD/XVDFile.cs:1-1255`, `LibXboxOne/XVD/XVDStructs.cs:1-112`, `LibXboxOne/Keys/DurangoKeys.cs:1-304`, `LibXboxOne/Keys/KeyEntry.cs:1-56`, `README.md:1-180`, `xvd_info.md:1-46`