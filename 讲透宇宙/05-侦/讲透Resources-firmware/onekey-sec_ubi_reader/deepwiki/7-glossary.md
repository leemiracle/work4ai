<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/debug.py](ubireader/debug.py)
- [ubireader/py.typed](ubireader/py.typed)
- [ubireader/ubi/block/__init__.py](ubireader/ubi/block/__init__.py)
- [ubireader/ubi_io.py](ubireader/ubi_io.py)
- [ubireader/ubifs/__init__.py](ubireader/ubifs/__init__.py)
- [ubireader/ubifs/decrypt.py](ubireader/ubifs/decrypt.py)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)
- [ubireader/ubifs/misc.py](ubireader/ubifs/misc.py)
- [ubireader/ubifs/nodes.py](ubireader/ubifs/nodes.py)
- [ubireader/utils.py](ubireader/utils.py)

</details>



This glossary defines the domain-specific terminology, data structures, and acronyms used throughout the `ubi_reader` codebase. It serves as a technical reference for engineers to understand the mapping between Flash memory concepts and their implementation in Python.

## Core Concepts

### PEB (Physical Erase Block)
The fundamental unit of NAND Flash memory. In `ubi_reader`, the PEB size is often guessed by `guess_peb_size` in `ubireader/utils.py` by measuring the distance between UBI magic numbers.
*   **Implementation**: Represented by the `description` class in `ubireader/ubi/block/__init__.py`.
*   **Data Flow**: Raw bytes are read from a `ubi_file` using `read_block()` [ubireader/ubi_io.py:165-173]().

### LEB (Logical Erase Block)
A virtualized block presented by the UBI layer to the UBIFS layer. The mapping between LEBs and PEBs allows for wear leveling and bad block management.
*   **Implementation**: Handled by the `leb_virtual_file` class, which maps a sequence of LEBs to their underlying PEBs [ubireader/ubi_io.py:190-206]().
*   **Attributes**: The `leb_num` is extracted from the Volume Identifier (VID) header [ubireader/ubi/block/__init__.py:82-82]().

### Image Sequence (`image_seq`)
A unique identifier found in the EC header used to distinguish between different UBI images on the same flash media.
*   **Usage**: Used in `rm_old_blocks` to ensure blocks from different image versions are not mixed during reconstruction [ubireader/ubi/block/__init__.py:193-193]().

---

## UBI Layer Entities

| Term | Description | Code Reference |
| :--- | :--- | :--- |
| **EC Header** | Erase Counter Header. Contains the `image_seq` and offsets to data/VID headers. | `ubireader/ubi/headers.py` |
| **VID Header** | Volume Identifier Header. Contains `vol_id`, `lnum` (LEB number), and `sqnum`. | `ubireader/ubi/headers.py` |
| **VTBL Record** | Volume Table Record. Defines volume names, types, and sizes. | `ubireader/ubi/headers.py` |
| **Internal Volume** | Volumes with ID >= `UBI_INTERNAL_VOL_START` (e.g., the layout volume). | [ubireader/ubi/block/__init__.py:77-80]() |

### UBI Block Association Logic
The system must resolve conflicts when multiple PEBs claim the same LEB number (often due to unclean shutdowns or wear leveling).

```mermaid
graph TD
    subgraph "Code Entity Space: ubireader/ubi/block/__init__.py"
        A["extract_blocks()"] --> B["description class"]
        B --> C{"rm_old_blocks()"}
        C -->|Compare sqnum| D["Newest Block Kept"]
        C -->|Invalid CRC| E["Block Dropped"]
    end

    subgraph "Natural Language / Domain Space"
        F["Physical Flash Scan"]
        G["Conflict Resolution"]
        H["Valid LEB Stream"]
    end

    F -.-> A
    G -.-> C
    D -.-> H
```
*Sources: [ubireader/ubi/block/__init__.py:114-165](), [ubireader/ubi/block/__init__.py:168-199]()*

---

## UBIFS Layer Entities

### Nodes
UBIFS is a log-structured filesystem where everything is a "node". Every node begins with a `common_hdr`.

*   **SB Node (Superblock)**: Located in LEB 0. Contains filesystem parameters like `leb_size` and `min_io_size`.
    *   *Pointer*: `ubireader/ubifs/nodes.py` (class `sb_node`), [ubireader/ubifs/__init__.py:55-62]().
*   **MST Node (Master Node)**: Located in LEB 1 or 2. Contains the root of the index B-tree and the `cmt_no` (commit number).
    *   *Pointer*: `ubireader/ubifs/nodes.py` (class `mst_node`), [ubireader/ubifs/__init__.py:68-112]().
*   **INO Node (Inode)**: Contains file metadata (size, permissions, timestamps).
    *   *Pointer*: `ubireader/ubifs/nodes.py` (class `ino_node`).
*   **DENT Node (Directory Entry)**: Maps a filename to an Inode number.
    *   *Pointer*: `ubireader/ubifs/nodes.py` (class `dent_node`).
*   **DATA Node**: Contains the actual file content, potentially compressed or encrypted.
    *   *Pointer*: `ubireader/ubifs/nodes.py` (class `data_node`).

### Key Structures
UBIFS uses a 64-bit key to identify nodes in the B-tree. The key is decomposed into an Inode number and a hash/type field.
*   **Implementation**: `parse_key` in `ubireader/ubifs/misc.py` [ubireader/ubifs/misc.py:45-62]().

### Encryption (fscrypt)
UBIFS supports file-based encryption.
*   **Nonce**: Stored in an `xent_node` (Extended Attribute) with the name `UBIFS_XATTR_NAME_ENCRYPTION_CONTEXT`.
    *   *Pointer*: `lookup_inode_nonce` [ubireader/ubifs/decrypt.py:16-27]().
*   **Key Derivation**: Uses AES-ECB to derive a per-file key from the master key and nonce.
    *   *Pointer*: `derive_key_from_nonce` [ubireader/ubifs/decrypt.py:30-36]().

---

## Data Flow: From Block to File

The following diagram illustrates how raw PEB data is transformed into a logical file through the various abstraction layers.

```mermaid
graph LR
    subgraph "Physical Layer"
        P["Raw Flash File"]
    end

    subgraph "UBI Abstraction (ubi_io.py)"
        UF["ubi_file"]
        LVF["leb_virtual_file"]
    end

    subgraph "UBIFS Logic (ubifs/misc.py)"
        PR["process_reg_file()"]
        DC["decompress()"]
        DD["datablock_decrypt()"]
    end

    P -->|read_block| UF
    UF -->|sort_by_leb| LVF
    LVF -->|yield LEB data| PR
    PR --> DC
    PR --> DD
    DC -->|Concatenate| F["Extracted File"]
```
*Sources: [ubireader/ubi_io.py:32-59](), [ubireader/ubi_io.py:190-206](), [ubireader/ubifs/misc.py:90-136]()*

## Acronym Reference Table

| Acronym | Full Name | Definition |
| :--- | :--- | :--- |
| **CRC** | Cyclic Redundancy Check | Used for data integrity in headers and data nodes. Initialized with `0xFFFFFFFF` [ubireader/ubifs/defines.py:41](). |
| **CTS** | Cipher Text Stealing | AES mode variant used for filename encryption in UBIFS [ubireader/ubifs/decrypt.py:42-56](). |
| **LZO** | Lempel-Ziv-Oberhumer | Primary compression algorithm used in UBIFS, handled by `lzallright` [ubireader/ubifs/misc.py:76-80](). |
| **sqnum** | Sequence Number | A 64-bit counter in UBI headers used to determine which block is the most recent [ubireader/ubi/block/__init__.py:196-199](). |
| **khash** | Key Hash | Part of the UBIFS node key used to order directory entries and data blocks [ubireader/ubifs/misc.py:96-102](). |

*Sources: [ubireader/ubifs/defines.py:38-206](), [ubireader/ubifs/misc.py:22-87](), [ubireader/ubifs/decrypt.py:39-74]()*