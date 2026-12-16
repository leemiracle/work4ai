<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 5 NAND / XBFS Support · fetched 2026-11-16 -->

# NAND / XBFS Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/NAND/XbfsFile.cs](LibXboxOne/NAND/XbfsFile.cs)

</details>



## Purpose and Scope

The NAND / XBFS subsystem provides capabilities for parsing, inspecting, and extracting files from Xbox One and Xbox Series NAND flash images. The core logic centers around the `XbfsFile` class [LibXboxOne/NAND/XbfsFile.cs:22-304], which handles storage layout detection, header traversal, file table parsing, and cryptographic certificate extraction (such as PSP console certificates and boot capability certificates).

This is a parent page providing a high-level architectural overview of XBFS handling. For granular details, consult the following child pages:
- [XbfsFile Parsing & Extraction](#5.1) — Details on file loading, filetable parsing, extraction routines, and header rehash/resign operations.
- [XBFS Structures](#5.2) — Binary layouts and semantics of `XbfsHeader`, `XbfsEntry`, and related metadata structures.

---

## Architecture & Subsystems

The NAND image architecture differs between generations, spanning eMMC-based storage for Xbox One and NVMe-based storage for Xbox Series. The `XbfsFile` class coordinates this by identifying the `XbfsFlavor` based on the input image size [LibXboxOne/NAND/XbfsFile.cs:81-88] and applying the corresponding header offset tables [LibXboxOne/NAND/XbfsFile.cs:154-159].

```mermaid
graph TD
    A["User CLI / Tool"] -->|Instantiates| B[XbfsFile]
    B -->|Calls FlavorFromSize| C[NandSize]
    B -->|Reads Headers At Offset| D[XbfsHeader]
    B -->|Resolves File By Index| E[XbfsFilenames]
    B -->|Extracts Certs| F[PspConsoleCert]
    
    subclass A,B,C,D,E,F codeNode;
```
*Figure 1: High-level code entity relationships for XBFS file handling.*

Sources: [LibXboxOne/NAND/XbfsFile.cs:22-169]()

---

## Flavors and Storage Layouts

Xbox NAND images are categorized into distinct flavors via the `XbfsFlavor` enumeration [LibXboxOne/NAND/XbfsFile.cs:9-13], driven by the total container size mapped in `NandSize` [LibXboxOne/NAND/XbfsFile.cs:15-20]:

| Flavor | Size Criteria | Header Offsets |
| :--- | :--- | :--- |
| `XboxOne` | `EMMC_LOGICAL` (`0x13B000000`), `EMMC_PHYSICAL` (`0x13C000000`) [LibXboxOne/NAND/XbfsFile.cs:17-18, 84] | `0x10000`, `0x810000`, `0x820000` [LibXboxOne/NAND/XbfsFile.cs:26] |
| `XboxSeries` | `NVME_SERIES` (`0x40000000`) [LibXboxOne/NAND/XbfsFile.cs:19, 85] | `0x0`, `0x18008000` [LibXboxOne/NAND/XbfsFile.cs:27] |

Sources: [LibXboxOne/NAND/XbfsFile.cs:9-27](), [LibXboxOne/NAND/XbfsFile.cs:81-88]()

---

## Certificate and Key Extraction

`XbfsFile` exposes helper routines to parse internal security structures directly from standard system config files stored within the XBFS file table (such as `sp_s.cfg` and `certkeys.bin`):

- **PSP Console Certificates**: Read via `ReadPspConsoleCertificate()` by seeking into the secured processor configuration file (`sp_s.cfg`) [LibXboxOne/NAND/XbfsFile.cs:114-136].
- **Boot Capability Certificates**: Read via `ReadBootcapCertificate()` by locating `certkeys.bin` [LibXboxOne/NAND/XbfsFile.cs:138-148].

```mermaid
graph TD
    G["XbfsFile"] -->|SeekToFile sp_s.cfg| H["ReadPspConsoleCertificate"]
    G -->|SeekToFile certkeys.bin| I["ReadBootcapCertificate"]
    H -->|ReadStruct| J["PspConsoleCert"]
    I -->|ReadStruct| K["BootCapabilityCert"]
```
*Figure 2: Certificate extraction pipeline from XBFS partitions.*

Sources: [LibXboxOne/NAND/XbfsFile.cs:114-148]()

---

