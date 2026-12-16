<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 4 UBIFS Layer · fetched 2026-11-16 -->

# UBIFS Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/__init__.py](ubireader/ubifs/__init__.py)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)
- [ubireader/ubifs/nodes.py](ubireader/ubifs/nodes.py)

</details>



The UBIFS layer is responsible for interpreting the logical volume data provided by the UBI layer as a structured filesystem. It handles the recovery of the filesystem state from the Superblock and Master nodes, traverses the B-tree index to locate file metadata, and reassembles fragmented data nodes into complete files.

### UBIFS Subsystem Overview

The process of mounting a UBIFS volume in `ubi_reader` involves several stages:
1.  **Initialization**: Reading the Superblock from LEB 0 and locating the most recent Master Node in LEB 1 or 2 [ubireader/ubifs/__init__.py:45-122]().
2.  **Index Walking**: Recursively traversing the B-tree starting from the root index node defined in the Master Node to collect all inode, directory entry, and data nodes [ubireader/ubifs/walk.py:34-45]().
3.  **File Reconstruction**: Reassembling file data from fragmented `data_node` objects, handling decompression (LZO, ZLIB, ZSTD), and decryption if fscrypt is active [ubireader/ubifs/misc.py:126-192]().

### Code Entity Mapping

The following diagram maps the high-level UBIFS concepts to the specific classes and files within the codebase.

**UBIFS Architecture Mapping**
```mermaid
graph TD
    subgraph "Filesystem State"
        A["ubifs Class"] --> B["sb_node (Superblock)"]
        A --> C["mst_node (Master)"]
    end

    subgraph "Node Parsing (nodes.py)"
        D["common_hdr"]
        E["ino_node"]
        F["dent_node"]
        G["data_node"]
        H["idx_node"]
    end

    subgraph "Operations"
        I["walk.index()"] -- "Traverses" --> H
        I -- "Collects" --> E
        I -- "Collects" --> F
        J["process_reg_file()"] -- "Reassembles" --> G
    end

    A -- "defined in" --> INIT["ubireader/ubifs/__init__.py"]
    D & E & F & G & H -- "defined in" --> NODES["ubireader/ubifs/nodes.py"]
    I -- "defined in" --> WALK["ubireader/ubifs/walk.py"]
    J -- "defined in" --> MISC["ubireader/ubifs/misc.py"]
```
Sources: [ubireader/ubifs/__init__.py:31-44](), [ubireader/ubifs/nodes.py:30-223](), [ubireader/ubifs/walk.py:34-45](), [ubireader/ubifs/misc.py:126-135]()

---

### UBIFS Binary Structures and Node Definitions
All UBIFS data is stored in "nodes" which begin with a `common_hdr` [ubireader/ubifs/nodes.py:30-48](). The filesystem uses specific node types for metadata (`ino_node`), directory entries (`dent_node`), and file content (`data_node`). Keys are used to identify and locate these nodes within the B-tree.

For details on node formats, magic numbers, and the `parse_key` logic, see [UBIFS Binary Structures and Node Definitions](#4.1).

### UBIFS Initialization and Master Node Selection
When a `ubifs` object is instantiated, it first reads the Superblock from LEB 0 to determine parameters like `leb_size` and `min_io_size` [ubireader/ubifs/__init__.py:55-60](). It then scans LEB 1 and 2 for Master Nodes, selecting the one with the highest commit number (`cmt_no`) to ensure the most recent filesystem state is used [ubireader/ubifs/__init__.py:110-112]().

For details on the boot-up sequence and CRC validation, see [UBIFS Initialization and Master Node Selection](#4.2).

### Index Walking (B-Tree Traversal)
The `walk.py` module contains the logic for traversing the UBIFS B-tree. Starting from the root index node, the `index()` function recursively follows `idx_node` branches to reach leaf nodes [ubireader/ubifs/walk.py:65-100](). It populates a dictionary of inodes containing the location and metadata for every object in the filesystem.

For details on the recursive traversal and the `Inode` data structure, see [Index Walking (B-Tree Traversal)](#4.3).

### File Data Processing and Decompression
Files in UBIFS are split into blocks of up to 4096 bytes, each stored in a `data_node` [ubireader/ubifs/defines.py:63-64](). The `process_reg_file` function reorders these nodes by their key hash, handles holes in sparse files, and performs decompression using LZO, ZLIB, or ZSTD [ubireader/ubifs/misc.py:126-192]().

For details on the decompression pipeline and block reassembly, see [File Data Processing and Decompression](#4.4).

### Filesystem Extraction and Listing
The final stage of the pipeline involves writing the reconstructed files to the host disk. This includes setting appropriate permissions, timestamps, and handling special file types like symbolic links, device nodes, and hard links [ubireader/ubifs/output.py:40-100]().

For details on the extraction logic and safety checks, see [Filesystem Extraction and Listing](#4.5).

### Encryption Support (fscrypt)
UBIFS supports the Linux `fscrypt` mechanism. If the `UBIFS_FLG_ENCRYPTION` flag is set in the Superblock [ubireader/ubifs/defines.py:201](), the reader can use a provided master key to decrypt filenames (AES-CBC-CTS) and data blocks (AES-XTS) [ubireader/ubifs/decrypt.py:110-150]().

For details on key derivation and decryption algorithms, see [Encryption Support (fscrypt)](#4.6).

---

### Data Flow: From LEB to File

The following diagram illustrates the flow of data as it is processed by the UBIFS layer.

**UBIFS Data Processing Flow**
```mermaid
sequenceDiagram
    participant V as UBI Volume (LEBs)
    participant I as ubifs.__init__
    participant W as walk.index()
    participant M as misc.process_reg_file()
    participant O as output.extract_files()

    V->>I: Read LEB 0 (Superblock)
    V->>I: Read LEB 1/2 (Master Nodes)
    I->>W: Start traversal from mst_node.idx_lnum
    W->>V: Fetch idx_nodes & leaf nodes
    W-->>I: Return Inodes dict
    I->>O: Trigger extraction
    O->>M: Request file data for Inode
    M->>V: Fetch data_nodes
    M->>M: Decompress/Decrypt blocks
    M-->>O: Return byte stream
    O->>O: Write to local filesystem
```
Sources: [ubireader/ubifs/__init__.py:45-122](), [ubireader/ubifs/walk.py:34-45](), [ubireader/ubifs/misc.py:126-135](), [ubireader/ubifs/output.py:40-60]()

---

