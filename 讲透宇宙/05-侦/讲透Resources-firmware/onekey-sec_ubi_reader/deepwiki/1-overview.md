<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)

</details>



UBI Reader is a Python-based toolkit and library designed to extract, analyze, and reverse-engineer UBI (Unsorted Block Images) and UBIFS (UBI File System) images [README.md:1-4](). It addresses the complexity of NAND flash data structures by providing automated tools to reconstruct filesystems from raw dumps, even when metadata is missing or corrupted.

The project serves two primary purposes:
1.  **Extraction**: Retrieving file contents, directory structures, and images from UBI/UBIFS containers [README.md:46-72]().
2.  **Analysis**: Determining the original `mtd-utils` parameters (such as PEB size and LEB size) required to recreate an identical UBI image [README.md:73-79]().

## System Capabilities

UBI Reader handles the layered nature of flash storage by abstracting the physical and logical layers:

*   **Layer Abstraction**: It separates the physical layer (PEBs/UBI) from the logical filesystem layer (LEBs/UBIFS) [README.md:83-86]().
*   **Heuristic Detection**: Automatically guesses parameters like PEB size, LEB size, and start offsets if they are not provided [README.md:101-105]().
*   **Resilience**: Includes options to ignore block header errors or continue extraction despite bad block reads [README.md:106-107]().
*   **Modern Features**: Supports decompression (LZO, ZLIB, ZSTD) and filesystem encryption (fscrypt) [pyproject.toml:12-13](), [ubireader/ubifs/defines.py:159-164]().

### Natural Language to Code Entity Mapping

The following diagram maps high-level UBI/UBIFS concepts to their specific implementations within the `ubireader` package.

**Concept to Entity Map**
```mermaid
graph TD
    subgraph "Physical Layer (UBI)"
        PEB["Physical Erase Block (PEB)"] --- B_DESC["ubireader.ubi.block.description"]
        UBI_IMG["UBI Image"] --- I_DESC["ubireader.ubi.image.description"]
        VOL_REC["Volume Table Record"] --- V_REC["ubireader.ubi.headers.vtbl_recs"]
    end

    subgraph "Logical Layer (UBIFS)"
        LEB["Logical Erase Block (LEB)"] --- IO_VIRT["ubireader.ubi_io.leb_virtual_file"]
        NODE["UBIFS Node"] --- N_BASE["ubireader.ubifs.nodes.common_hdr"]
        B_TREE["B-Tree Index"] --- WALK["ubireader.ubifs.walk.index"]
    end

    subgraph "Entry Points"
        CLI_EXT["Extract Files"] --- S_EXT["ubireader.scripts.ubireader_extract_files"]
        CLI_INFO["Display Info"] --- S_INFO["ubireader.scripts.ubireader_display_info"]
    end
```
Sources: [pyproject.toml:38-43](), [README.md:88-96](), [ubireader/ubifs/defines.py:166-181]()

## Major Subsystems

UBI Reader is organized into a layered architecture that mirrors the flash memory stack:

| Subsystem | Responsibility | Key Components |
| :--- | :--- | :--- |
| **I/O Abstraction** | Handles file reading and block alignment. | `ubi_io.py`, `utils.py` (heuristics) |
| **UBI Layer** | Parses PEB headers (EC/VID) and assembles UBI Volumes. | `ubireader/ubi/`, `headers.py`, `block/` |
| **UBIFS Layer** | Traverses B-Trees, decompresses data, and handles encryption. | `ubireader/ubifs/`, `walk.py`, `nodes.py` |
| **Scripts/CLI** | User-facing tools for extraction and diagnostics. | `ubireader/scripts/` |

**Data Flow Architecture**
```mermaid
flowchart LR
    RAW["Raw NAND Dump"] --> IO["ubi_io.py<br/>(Physical I/O)"]
    IO --> UBI["ubireader.ubi.block<br/>(Header Parsing)"]
    UBI --> VOL["ubireader.ubi.volume<br/>(LEB Stream)"]
    VOL --> UBIFS["ubireader.ubifs<br/>(Tree Walking)"]
    UBIFS --> OUT["ubireader.ubifs.output<br/>(File Reconstruction)"]
```
Sources: [README.md:46-53](), [ubireader/ubifs/defines.py:138-146]()

## Getting Started

To begin using or developing for UBI Reader, refer to the following child pages:

### [Installation and Configuration](#1.1)
Covers environment setup using Poetry or pip, and explains the runtime dependencies like `lzallright` for decompression and `cryptography` for encrypted images. It also details how to modify global behavior via `ubireader/settings.py`.
*   For details, see [Installation and Configuration](#1.1).

### [Command-Line Interface Reference](#1.2)
Provides a comprehensive guide to the six primary scripts included in the package. This includes tools for file extraction (`ubireader_extract_files`), image analysis (`ubireader_utils_info`), and low-level block debugging (`ubireader_display_blocks`).
*   For details, see [Command-Line Interface Reference](#1.2).

## Known Limitations
*   **Journaling**: The tool does not replay the UBIFS journal; uncommitted data from unclean shutdowns will not be retrieved [README.md:10]().
*   **ECC**: It assumes the input data is already error-corrected unless the NAND dump was taken with hardware ECC enabled [README.md:12]().
*   **Special Files**: Socket files are ignored by default but can be enabled via settings [README.md:14]().

Sources: [README.md:7-15](), [pyproject.toml:1-17]()

---

