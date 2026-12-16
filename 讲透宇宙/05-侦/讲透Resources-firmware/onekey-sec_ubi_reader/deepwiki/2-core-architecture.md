<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/debug.py](ubireader/debug.py)
- [ubireader/py.typed](ubireader/py.typed)
- [ubireader/ubi/__init__.py](ubireader/ubi/__init__.py)
- [ubireader/ubi/block/layout.py](ubireader/ubi/block/layout.py)
- [ubireader/ubi_io.py](ubireader/ubi_io.py)
- [ubireader/ubifs/__init__.py](ubireader/ubifs/__init__.py)
- [ubireader/ubifs/nodes.py](ubireader/ubifs/nodes.py)
- [ubireader/utils.py](ubireader/utils.py)

</details>



The `ubi_reader` codebase is structured into a two-layer architecture that mirrors the physical and logical organization of UBI (Unsorted Block Images) and UBIFS (UBI File System). The system transitions from raw NAND flash data to a virtualized block device, and finally to a reconstructed filesystem.

### Architectural Overview

The data flow follows a strict hierarchy:
1.  **I/O Layer**: Handles physical file access and provides a virtualized interface for Logical Erase Blocks (LEBs).
2.  **UBI Layer**: Parses Physical Erase Blocks (PEBs), validates headers, and assembles volumes.
3.  **UBIFS Layer**: Mounts the UBI volumes, traverses the B-tree index, and extracts files.

#### Data Flow and Composition
The following diagram illustrates how the core classes compose to transform raw bytes into a file system.

**System Data Flow: Raw Image to UBIFS**
```mermaid
graph TD
    subgraph "I/O Abstraction Space"
        A["ubi_file (ubireader/ubi_io.py)"] -- "Reads PEBs" --> B["ubi (ubireader/ubi/__init__.py)"]
        G["leb_virtual_file (ubireader/ubi_io.py)"] -- "Simulates Device" --> H["ubifs (ubireader/ubifs/__init__.py)"]
    end

    subgraph "UBI Logic Space"
        B -- "extract_blocks()" --> C["Block Dict"]
        C -- "sort.by_type()" --> D["Images / Volumes"]
        D -- "volume.reader()" --> G
    end

    subgraph "UBIFS Logic Space"
        H -- "Superblock/Master Nodes" --> I["Index Walk (walk.py)"]
        I -- "Inodes/Data Nodes" --> J["Extraction (output.py)"]
    end

    RawFile[".bin / .img"] --> A
    J --> TargetDir["Extracted Files"]
```
**Sources:** [ubireader/ubi_io.py:32-59](), [ubireader/ubi/__init__.py:137-174](), [ubireader/ubifs/__init__.py:31-48]().

---

### Two-Layer Architecture

The codebase is split into two primary packages, `ubireader/ubi` and `ubireader/ubifs`. This separation allows the tools to handle raw UBI images (which might contain multiple volumes) and standalone UBIFS images (which are often found already extracted from the UBI container).

#### 1. The UBI Layer (`ubireader/ubi`)
This layer is responsible for scanning a raw image to find UBI headers (`UBI_EC_HDR_MAGIC`). It handles the mapping between Physical Erase Blocks (PEBs) and Logical Erase Blocks (LEBs) using the Volume Identifier (VID) headers.

*   **Block Identification**: The `extract_blocks` function scans the file for UBI magic numbers [ubireader/ubi/__init__.py:53]().
*   **Image Assembly**: The `ubi` class groups these blocks into `image` objects based on `image_seq` and volume IDs [ubireader/ubi/__init__.py:152-174]().
*   **Volume Virtualization**: Once volumes are identified, they can be accessed as a contiguous stream of LEBs, abstracting away the underlying physical layout.

For details, see [UBI Layer](#3).

#### 2. The UBIFS Layer (`ubireader/ubifs`)
The UBIFS layer operates on top of the virtualized LEB stream provided by the UBI layer. It interprets the internal B-tree structures used by UBIFS to store file metadata and data.

*   **Node Parsing**: Every structure in UBIFS starts with a `common_hdr` [ubireader/ubifs/nodes.py:30-48]().
*   **Superblock & Master Nodes**: Upon initialization, the `ubifs` class locates the Superblock (LEB 0) and the Master Node (LEB 1 or 2) to find the root of the index [ubireader/ubifs/__init__.py:51-112]().
*   **File Reconstruction**: It uses an index walker to collect `ino_node` (inodes), `dent_node` (directory entries), and `data_node` (file content) [ubireader/ubifs/nodes.py:68-234]().

For details, see [UBIFS Layer](#4).

---

### I/O and Utility Abstractions

To bridge the gap between the two layers, `ubi_reader` uses a specialized I/O abstraction and a set of heuristic utilities.

#### I/O Abstraction Layer
The `ubi_io.py` module provides two critical classes:
*   `ubi_file`: A wrapper for standard file operations that understands PEB boundaries and block-aligned reads [ubireader/ubi_io.py:32-59]().
*   `leb_virtual_file`: A virtualized file-like object that allows the UBIFS layer to read from a UBI volume as if it were a flat file, transparently mapping LEB offsets to the correct PEBs [ubireader/ubi_io.py:190-205]().

For details, see [I/O Abstraction Layer](#2.1).

#### Heuristic Auto-Detection
The `utils.py` module contains logic to "guess" parameters that are often unknown to the user, such as the Physical Erase Block size or the start offset of the UBI data within a larger flash dump.
*   `guess_peb_size`: Analyzes the frequency of UBI magic numbers to determine the NAND erase block size [ubireader/utils.py:129-183]().
*   `guess_leb_size`: Extracts the LEB size directly from the UBIFS Superblock node [ubireader/utils.py:85-126]().

**Sources:** [ubireader/ubi_io.py:32-205](), [ubireader/utils.py:27-183]().

---

### Debugging and Logging
Global state for logging and error handling is managed in `ubireader/settings.py` and executed via `ubireader/debug.py`. This infrastructure allows for various levels of verbosity and controls whether the tool should exit or attempt to continue when encountering corrupted blocks.

For details, see [Debugging and Logging Infrastructure](#2.2).

**Sources:** [ubireader/debug.py:26-66]()

---

