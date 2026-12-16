<!-- source: DeepWiki mcp.deepwiki.com · repo onekey-sec/ubi_reader · page 3 UBI Layer · fetched 2026-11-16 -->

# UBI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/__init__.py](ubireader/ubi/__init__.py)
- [ubireader/ubi/block/__init__.py](ubireader/ubi/block/__init__.py)
- [ubireader/ubi/block/layout.py](ubireader/ubi/block/layout.py)

</details>



The UBI (Unsorted Block Images) layer is the primary subsystem responsible for transforming raw Physical Erase Blocks (PEBs) into a structured collection of Logical Erase Blocks (LEBs), Volumes, and Images. It handles the low-level complexities of flash memory, such as headers, CRC validation, and block versioning (sequence numbers).

The entry point for this layer is the `ubi` class in `ubireader/ubi/__init__.py`, which orchestrates the transition from a raw `ubi_file` to a fully mapped UBI image structure [ubireader/ubi/__init__.py:152-174]().

### Subsystem Workflow

The UBI layer follows a linear pipeline to process flash data:
1.  **Scanning**: Every block in the file is scanned for `UBI_EC_HDR_MAGIC` [ubireader/ubi/block/__init__.py:131-135]().
2.  **Parsing**: Headers (EC and VID) are parsed and validated via CRC32 checks [ubireader/ubi/block/__init__.py:71-85]().
3.  **Categorization**: Blocks are sorted into lists based on their type (Layout, Data, Internal, or Unknown) [ubireader/ubi/__init__.py:155-160]().
4.  **Assembly**: Layout blocks are paired and used to associate data blocks into distinct `image` and `volume` objects [ubireader/ubi/__init__.py:167-173]().

### Code Entity Mapping

The following diagram illustrates how natural language concepts map to specific classes and functions within the `ubireader/ubi/` directory.

**UBI Architecture Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical Flash File"]
        B["Physical Erase Block (PEB)"]
        C["Logical Erase Block (LEB)"]
        D["UBI Image"]
        E["UBI Volume"]
    end

    subgraph "Code Entity Space"
        A1["ubi_file"]
        B1["ubi.block.description"]
        C1["vid_hdr.lnum"]
        D1["ubi.image.description"]
        E1["ubi.volume.description"]
        
        F1["extract_blocks()"]
        G1["sort.by_type()"]
        H1["layout.associate_blocks()"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1

    A1 -- "Scanned by" --> F1
    F1 -- "Creates" --> B1
    B1 -- "Categorized by" --> G1
    G1 -- "Grouped by" --> H1
    H1 -- "Instantiates" --> D1
    D1 -- "Contains" --> E1
```
**Sources:** [ubireader/ubi/__init__.py:33-174](), [ubireader/ubi/block/__init__.py:34-165](), [ubireader/ubi/block/layout.py:62-79]()

---

### Block Parsing and Validation
The foundation of the UBI layer is the `description` class in `ubireader/ubi/block/`. This class encapsulates the raw data of a PEB, including its Error Count (EC) header and Volume Identifier (VID) header. The `extract_blocks()` function performs a linear scan of the input file, instantiating these descriptions and calculating data CRCs to ensure integrity.

For details, see [Block Parsing and Validation](#3.1).

**Sources:** [ubireader/ubi/block/__init__.py:34-86](), [ubireader/ubi/block/__init__.py:114-165]()

---

### Block Sorting and Layout Association
Once blocks are parsed, they must be organized. The `sort` module categorizes PEB numbers into functional lists (e.g., `layout_blocks_list` vs `data_blocks_list`). Because UBI is a dynamic system, multiple versions of the same LEB may exist; the `rm_old_blocks()` utility uses sequence numbers (`sqnum`) to resolve these conflicts, ensuring only the most recent data is used.

For details, see [Block Sorting and Layout Association](#3.2).

**Sources:** [ubireader/ubi/block/sort.py:1-50](), [ubireader/ubi/block/layout.py:33-54](), [ubireader/ubi/block/__init__.py:168-200]()

---

### UBI Images and Volumes
The final stage of the UBI layer is the assembly of high-level objects.
*   **Images**: Represented by `ubireader.ubi.image.description`, these group blocks sharing a common `image_seq`.
*   **Volumes**: Represented by `ubireader.ubi.volume.description`, these are created based on Volume Table Records (`vtbl_recs`) found within layout blocks. 

Volumes provide the `reader()` interface, which acts as a virtualized file pointer, allowing the UBIFS layer to read LEBs as if they were a contiguous stream of data.

For details, see [UBI Images and Volumes](#3.3).

**Sources:** [ubireader/ubi/image.py:1-60](), [ubireader/ubi/volume.py:1-80](), [ubireader/ubi/__init__.py:171-174]()

---

### UBI Layer Data Flow

The following diagram shows the data transition from raw bytes to the structured objects used by the rest of the application.

**Data Transformation Pipeline**
```mermaid
flowchart LR
    FILE["ubi_file (Raw Bytes)"]
    BLOCKS["dict[int, Block] (PEB Map)"]
    SORTED["Sorted Lists (Layout/Data)"]
    IMAGE["Image Object"]
    VOL["Volume Object"]

    FILE -- "extract_blocks()" --> BLOCKS
    BLOCKS -- "sort.by_type()" --> SORTED
    SORTED -- "layout.group_pairs()" --> IMAGE
    IMAGE -- "vtbl_recs mapping" --> VOL
```
**Sources:** [ubireader/ubi/__init__.py:152-174](), [ubireader/ubi/block/layout.py:62-79]()

---

