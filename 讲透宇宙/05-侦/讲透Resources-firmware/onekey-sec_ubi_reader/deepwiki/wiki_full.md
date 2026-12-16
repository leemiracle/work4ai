# Page: Overview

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

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/settings.py](ubireader/settings.py)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)

</details>



This page provides technical details on the installation process, runtime dependencies, and the global configuration system of `ubi_reader`.

## Installation Methods

`ubi_reader` is a Python-based toolset designed for modern environments (Python 3.10+). It uses **Poetry** as its primary build system and dependency manager.

### Via Poetry (Development/Source)
To install from source and manage dependencies in a virtual environment, use Poetry:
1. Clone the repository.
2. Run `poetry install`. This reads the `pyproject.toml` file and creates a deterministic environment based on `poetry.lock`.

### Via Pip (Production/End-user)
The package can be installed via `pip`. During this process, `pip` resolves the dependencies defined in the `[tool.poetry.dependencies]` section of `pyproject.toml` [pyproject.toml:10-13]().

### Console Scripts
Upon installation, the following entry points are registered as global shell commands [pyproject.toml:37-43]():
* `ubireader_display_blocks`
* `ubireader_display_info`
* `ubireader_extract_files`
* `ubireader_extract_images`
* `ubireader_list_files`
* `ubireader_utils_info`

---

## Runtime Dependencies

The core logic of `ubi_reader` relies on two critical external libraries for handling compressed and encrypted data found in UBIFS nodes.

| Dependency | Purpose | File Reference |
| :--- | :--- | :--- |
| `lzallright` | Provides decompression for LZO, ZLIB, and ZSTD algorithms used in UBIFS data nodes. | [pyproject.toml:12-12](), [ubireader/ubifs/defines.py:159-164]() |
| `cryptography` | Handles AES-CBC-CTS and AES-XTS decryption for filesystems using `fscrypt`. | [pyproject.toml:13-13]() |
| `cffi` | Interface for calling C-based compression/cryptography routines (transitive dependency). | [poetry.lock:3-10]() |

### Decompression Support
UBIFS supports multiple compression types. The `lzallright` package is used to satisfy the requirements for `UBIFS_COMPR_LZO`, `UBIFS_COMPR_ZLIB`, and `UBIFS_COMPR_ZSTD` [ubireader/ubifs/defines.py:159-164]().

---

## Global Configuration (ubireader/settings.py)

The `ubireader/settings.py` module acts as a global singleton for runtime flags. These settings control error handling, logging verbosity, and filesystem extraction behavior.

### Configuration Flags Reference

| Flag | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `output_dir` | `str` | `'ubifs-root'` | The default directory name for extracted files. |
| `error_action` | `bool` | `True` | If enabled, the program exits on most errors. |
| `fatal_traceback` | `bool` | `False` | When `True`, prints a full Python traceback on fatal errors. |
| `ignore_block_header_errors` | `bool` | `False` | If `True`, the UBI block scanner ignores CRC/Header mismatches. |
| `warn_only_block_read_errors` | `bool` | `False` | Downgrades block read failures from Fatal to Warning. |
| `logging_on` | `bool` | `False` | Enables basic debug logging output. |
| `logging_on_verbose` | `bool` | `False` | Enables highly detailed verbose logging. |
| `use_dummy_socket_file` | `bool` | `False` | Creates a regular file placeholder instead of a socket. |
| `use_dummy_devices` | `bool` | `False` | Creates a regular file placeholder instead of a device node. |
| `uboot_fix` | `bool` | `False` | Workaround for older U-Boot versions that zero out `image_seq`. |

**Sources:** [ubireader/settings.py:20-35]()

---

## Data Flow and Dependency Architecture

The following diagrams illustrate how the installation configuration and the `settings.py` module interact with the rest of the system.

### Dependency and Build Flow
This diagram associates the build system configuration with the resulting environment entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Project Metadata"]
        B["Runtime Dependencies"]
        C["CLI Entry Points"]
    end

    subgraph "Code Entity Space"
        D["pyproject.toml"]
        E["poetry.lock"]
        F["ubireader.scripts.*"]
    end

    A --- D
    B --- D
    D -.-> E
    C --- D
    D -->|"defines scripts"| F
    E -->|"pins versions"| G["lzallright"]
    E -->|"pins versions"| H["cryptography"]
```
**Sources:** [pyproject.toml:1-43](), [poetry.lock:1-60]()

### Configuration State Management
This diagram shows how `settings.py` influences the execution logic across different subsystems.

```mermaid
graph TD
    subgraph "ubireader/settings.py"
        S1["logging_on"]
        S2["error_action"]
        S3["uboot_fix"]
        S4["ignore_block_header_errors"]
    end

    subgraph "System Logic"
        L1["ubireader/debug.py"]
        L2["ubireader/ubi/block/"]
        L3["ubireader/ubifs/output.py"]
    end

    S1 -->|"Controls output in"| L1
    S2 -->|"Determines exit in"| L1
    S3 -->|"Heuristic in"| L2
    S4 -->|"Validation in"| L2
    
    L3 -.->|"Uses output_dir for"| EXT["Extraction Path"]
```
**Sources:** [ubireader/settings.py:20-35](), [pyproject.toml:37-43]()

---

# Page: Command-Line Interface Reference

# Command-Line Interface Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ubireader/scripts/__init__.py](ubireader/scripts/__init__.py)
- [ubireader/scripts/ubireader_display_blocks.py](ubireader/scripts/ubireader_display_blocks.py)
- [ubireader/scripts/ubireader_display_info.py](ubireader/scripts/ubireader_display_info.py)
- [ubireader/scripts/ubireader_extract_files.py](ubireader/scripts/ubireader_extract_files.py)
- [ubireader/scripts/ubireader_extract_images.py](ubireader/scripts/ubireader_extract_images.py)
- [ubireader/scripts/ubireader_list_files.py](ubireader/scripts/ubireader_list_files.py)
- [ubireader/scripts/ubireader_utils_info.py](ubireader/scripts/ubireader_utils_info.py)
- [ubireader/settings.py](ubireader/settings.py)

</details>



The `ubi_reader` suite provides six primary command-line entry points. These tools allow for the extraction of files and images, diagnostic analysis of UBI/UBIFS structures, and the generation of configuration files for rebuilding images using `mtd-utils`.

## Common Command-Line Options

Most scripts in the suite share a common set of arguments for handling NAND dumps and UBI metadata quirks.

| Flag | Description | Implementation Detail |
| :--- | :--- | :--- |
| `-l`, `--log` | Enable basic logging of actions. | Sets `settings.logging_on = True` [[ubireader/settings.py:28-28]()] |
| `-v`, `--verbose-log` | Enable exhaustive debug output. | Sets `settings.logging_on_verbose = True` [[ubireader/settings.py:29-29]()] |
| `-p`, `--peb-size` | Manually specify Physical Erase Block size. | Overrides `guess_peb_size()` [[ubireader/utils.py:36-36]()] |
| `-e`, `--leb-size` | Manually specify Logical Erase Block size. | Overrides `guess_leb_size()` [[ubireader/utils.py:36-36]()] |
| `-s`, `--start-offset` | Start scanning at a specific byte offset. | Passed to `ubi_file` constructor [[ubireader/ubi_io.py:34-34]()] |
| `-g`, `--guess-offset` | Offset to start guessing UBI location. | Passed to `guess_start_offset()` [[ubireader/utils.py:36-36]()] |
| `-f`, `--u-boot-fix` | Include blocks with `image_seq` 0. | Sets `settings.uboot_fix = True` [[ubireader/settings.py:34-34]()] |
| `-i`, `--ignore-errors` | Include blocks with header CRC errors. | Sets `settings.ignore_block_header_errors = True` [[ubireader/settings.py:25-25]()] |

**Sources:** [ubireader/settings.py:20-35](), [ubireader/scripts/ubireader_extract_files.py:99-108](), [README.md:97-110]()

---

## 1. ubireader_extract_files

This is the primary tool for reconstructing the filesystem from a UBI/UBIFS image. It handles multiple UBI images and volumes within a single file.

### Logic Flow
1. **Detection**: Uses `guess_filetype` to identify if the source is raw UBIFS or a UBI container [[ubireader/scripts/ubireader_extract_files.py:140-142]()].
2. **Abstraction**: Creates a `ubi_file` object to manage block-aligned I/O [[ubireader/scripts/ubireader_extract_files.py:163-163]()].
3. **Volume Mapping**: If UBI, it iterates through `ubi_obj.images` and their respective `volumes` [[ubireader/scripts/ubireader_extract_files.py:170-177]()].
4. **Extraction**: Calls `extract_files()` from the UBIFS layer to write data to the output directory [[ubireader/ubifs/output.py:30-30]()].

### Example
```bash
ubireader_extract_files -o ./extracted_root/ dump.bin
```

**Sources:** [ubireader/scripts/ubireader_extract_files.py:47-184](), [README.md:46-53]()

---

## 2. ubireader_list_files

Used for inspecting the contents of an image without performing a full extraction. It supports recursive listing and individual file copying.

### Key Arguments
* `-P`, `--path`: The directory path within the UBIFS to list.
* `-C`, `--copy`: Path of a specific file to extract.
* `-D`, `--copy-dest`: Local destination for the copied file.
* `-r`, `--recursive`: Recursively list all files and directories [[ubireader/scripts/ubireader_list_files.py:103-104]()].

### Example
```bash
ubireader_list_files -P /etc/ dump.bin
ubireader_list_files -C /etc/shadow -D ./shadow_backup dump.bin
```

**Sources:** [ubireader/scripts/ubireader_list_files.py:38-106](), [README.md:55-64]()

---

## 3. ubireader_extract_images

This utility extracts raw images. It can pull a UBI image out of a larger NAND dump or extract a UBIFS image from a UBI container.

### Extraction Modes
* **UBI Mode**: Writes out Physical Erase Blocks (PEBs) to a file [[ubireader/scripts/ubireader_extract_images.py:146-156]()].
* **UBIFS Mode**: Uses the `volume.reader()` generator to yield Logical Erase Block (LEB) data, effectively "mounting" the volume into a flat file [[ubireader/scripts/ubireader_extract_images.py:158-168]()].

### Example
```bash
ubireader_extract_images -u UBIFS dump.bin
```

**Sources:** [ubireader/scripts/ubireader_extract_images.py:41-171](), [README.md:66-71]()

---

## 4. ubireader_utils_info

Analyzes a UBI image to determine the parameters required to recreate it using `mkfs.ubifs` and `ubinize`.

### Output Components
1. **Shell Script**: A `.sh` file containing the `mkfs.ubifs` command with correct `-m`, `-e`, and `-c` flags [[ubireader/scripts/ubireader_utils_info.py:178-181]()].
2. **UBI Config**: A `.ini` file for `ubinize` defining volume IDs, types, and alignment [[ubireader/scripts/ubireader_utils_info.py:174-175]()].

### Implementation Entity Mapping
The following diagram illustrates how CLI logic maps to internal UBI/UBIFS metadata classes to retrieve parameters.

**CLI to Metadata Mapping**
```mermaid
graph TD
    subgraph "CLI Space (ubireader_utils_info)"
        Main["main()"]
        Params["get_ubi_params()"]
    end

    subgraph "Code Entity Space (Metadata)"
        UBI["class ubi"]
        IMG["class image (description)"]
        VOL["class volume (description)"]
        UBIFS["class ubifs"]
        SB["class sb_node"]
    end

    Main --> Params
    Params -- "Reads image_seq" --> IMG
    Params -- "Reads vol_type/alignment" --> VOL
    Params -- "Initializes" --> UBIFS
    UBIFS -- "Provides min_io_size/key_hash" --> SB
```
**Sources:** [ubireader/scripts/ubireader_utils_info.py:50-137](), [ubireader/ubi/image.py:1-10](), [ubireader/ubifs/__init__.py:1-20]()

---

## 5. ubireader_display_info

Provides a structured text representation of the UBI and UBIFS headers.

### Features
* **UBI Info**: Displays Erase Counter (EC) and Volume Identifier (VID) header details [[ubireader/scripts/ubireader_display_info.py:134-149]()].
* **UBIFS Info**: If `-u` is provided, it initializes a `ubifs` object and displays the Superblock and Master nodes [[ubireader/scripts/ubireader_display_info.py:165-172]()].

**Sources:** [ubireader/scripts/ubireader_display_info.py:34-181](), [README.md:80-86]()

---

## 6. ubireader_display_blocks

A low-level debugging tool that searches for specific PEBs based on attribute filters.

### Data Flow and Implementation
The script takes a Python dictionary string, `eval()`s it, and uses it to filter the `ubi_obj.blocks` collection.

**Block Filtering Data Flow**
```mermaid
graph LR
    Input["CLI: block_search_params (Dict String)"]
    Eval["eval()"]
    Loop["Iterate ubi_obj.blocks"]
    Check["hasattr() / getattr()"]
    Display["block.display()"]

    Input --> Eval
    Eval --> Loop
    Loop --> Check
    Check -- "Match Found" --> Display
```

### Search Attributes
Any attribute in `ubireader.ubi.block.description` can be used:
* `peb_num`: Physical block index.
* `ec_hdr.ec`: Erase count.
* `vid_hdr.vol_id`: Target volume ID.
* `is_valid`: Boolean check for CRC validity [[ubireader/scripts/ubireader_display_blocks.py:160-179]()].

### Example
```bash
ubireader_display_blocks "{'peb_num': [0, 1], 'is_valid': True}" dump.bin
```

**Sources:** [ubireader/scripts/ubireader_display_blocks.py:36-180](), [README.md:88-96]()

---

# Page: Core Architecture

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

# Page: I/O Abstraction Layer

# I/O Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/debug.py](ubireader/debug.py)
- [ubireader/py.typed](ubireader/py.typed)
- [ubireader/ubi_io.py](ubireader/ubi_io.py)
- [ubireader/utils.py](ubireader/utils.py)

</details>



The I/O Abstraction Layer provides a unified interface for interacting with raw UBI images and logical volumes. It decouples the physical storage format (Physical Erase Blocks) from the logical data representation (Logical Erase Blocks), while providing heuristic tools to automatically detect NAND parameters such as block sizes and offsets.

## Physical and Logical File Abstractions

The codebase utilizes two primary classes in `ubireader/ubi_io.py` to manage data access at different levels of the UBI stack.

### ubi_file Class
The `ubi_file` class is the low-level interface for raw UBI image files. It handles block-aligned physical reads and ensures that the provided file offsets and block sizes are consistent with the actual file on disk [[ubireader/ubi_io.py:32-59]]().

Key characteristics:
*   **Validation**: During initialization, it verifies that the range defined by `start_offset` and `end_offset` is aligned with the `block_size` [[ubireader/ubi_io.py:92-94]]().
*   **PEB Access**: The `read_block` method retrieves the entire Physical Erase Block (PEB) including headers [[ubireader/ubi_io.py:165-173]]().
*   **LEB Data Extraction**: The `read_block_data` method uses the `ec_hdr.data_offset` to skip headers and return only the payload. For static volumes, it further restricts the read to `vid_hdr.data_size` [[ubireader/ubi_io.py:175-186]]().

### leb_virtual_file Class
The `leb_virtual_file` class provides a virtualized view of a UBI volume. It abstracts away the non-contiguous nature of LEBs by presenting them as a single continuous stream of data [[ubireader/ubi_io.py:190-192]]().

Key characteristics:
*   **Block Mapping**: It takes a mapping of LEB numbers to `Block` objects and sorts them to ensure logical continuity [[ubireader/ubi_io.py:191-200]]().
*   **Seek/Read Emulation**: It translates standard file `read()` and `tell()` operations into specific PEB lookups and offsets based on the `ubi.leb_size` [[ubireader/ubi_io.py:207-210]]().

### I/O Entity Relationship
This diagram shows how the I/O classes interact with UBI data structures and the underlying filesystem.

**I/O Abstraction Components**
```mermaid
graph TD
    subgraph "Code Entity Space"
        UF["ubi_file (Class)"]
        LVF["leb_virtual_file (Class)"]
        U["ubi (Class)"]
        B["description (Block Class)"]
    end

    subgraph "Natural Language Space"
        RAW["Raw Image File"]
        PEB["Physical Erase Block"]
        LEB["Logical Erase Block"]
        VOL["Virtual Volume Data"]
    end

    UF -- "manages" --> RAW
    UF -- "read_block()" --> PEB
    LVF -- "wraps" --> UF
    LVF -- "uses" --> U
    LVF -- "references" --> B
    LVF -- "provides" --> VOL
    B -- "maps to" --> LEB
```
Sources: [ubireader/ubi_io.py:32-60](), [ubireader/ubi_io.py:190-205]().

## Heuristic Auto-Detection

The `ubireader/utils.py` module contains heuristic functions designed to "guess" NAND flash parameters when they are not explicitly provided by the user.

### Parameter Detection Functions

| Function | Purpose | Implementation Strategy |
| :--- | :--- | :--- |
| `guess_start_offset` | Locates the beginning of UBI/UBIFS data. | Scans the file for `UBI_EC_HDR_MAGIC` or `UBIFS_NODE_MAGIC` [[ubireader/utils.py:27-55]](). |
| `guess_filetype` | Identifies if the file is UBI or raw UBIFS. | Checks the first 4 bytes at the start offset for magic numbers [[ubireader/utils.py:64-82]](). |
| `guess_leb_size` | Determines Logical Erase Block size. | Locates the UBIFS Superblock (`UBIFS_SB_NODE`) and reads the `leb_size` field [[ubireader/utils.py:85-123]](). |
| `guess_peb_size` | Determines Physical Erase Block size. | Calculates the distance between occurrences of `UBI_EC_HDR_MAGIC` and identifies the most frequent delta [[ubireader/utils.py:129-183]](). |

### Heuristic Logic Flow
The following diagram illustrates the data flow for detecting the Physical Erase Block (PEB) size.

**PEB Size Detection Logic**
```mermaid
flowchart TD
    Start["guess_peb_size(path)"] --> Open["Open File"]
    Open --> Scan["Scan for UBI_EC_HDR_MAGIC"]
    Scan --> Collect["Collect list of offsets"]
    Collect --> Calc["Calculate diffs between consecutive offsets"]
    Calc --> Count["Count occurrences of each diff"]
    Count --> Max["Find most frequent diff (mode)"]
    Max --> Return["Return block_size"]
```
Sources: [ubireader/utils.py:129-183]().

## Data Flow: From File to LEB

The transition from a raw file on disk to a logical stream involves the `ubi_file` performing block-aligned reads and the `leb_virtual_file` coordinating those reads across multiple physical locations.

1.  **Initialization**: `ubi_file` opens the path and validates alignment [[ubireader/ubi_io.py:61-98]]().
2.  **Block Scanning**: The system identifies blocks and creates `Block` objects (containing `file_offset` and header info).
3.  **Virtualization**: `leb_virtual_file` is instantiated with these blocks [[ubireader/ubi_io.py:191]]().
4.  **Read Request**: A caller requests `N` bytes from `leb_virtual_file`.
5.  **Translation**: `leb_virtual_file` calculates which LEB contains the requested offset: `int(tell() / ubi.leb_size)` [[ubireader/ubi_io.py:209]]().
6.  **Physical Read**: `leb_virtual_file` calls `ubi_file.read_block_data()` for the corresponding physical block [[ubireader/ubi_io.py:175-186]]().

Sources: [ubireader/ubi_io.py:32-186](), [ubireader/ubi_io.py:190-213]().

---

# Page: Debugging and Logging Infrastructure

# Debugging and Logging Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/debug.py](ubireader/debug.py)
- [ubireader/py.typed](ubireader/py.typed)
- [ubireader/ubi_io.py](ubireader/ubi_io.py)
- [ubireader/utils.py](ubireader/utils.py)

</details>



The debugging and logging infrastructure in `ubi_reader` provides a centralized mechanism for reporting operational status, tracing internal logic, and handling error conditions. It is primarily implemented in `ubireader/debug.py` and relies on global configuration flags defined in `ubireader/settings.py`.

## Core Components

The infrastructure is built around four primary functions and two Python Protocols that ensure type safety when logging objects from various parts of the codebase.

### Protocols
To ensure that any object passed to the logging functions can be identified or displayed correctly, `ubireader/debug.py` defines two `typing.Protocol` classes:

*   **`_Obj`**: Requires a `__name__` attribute of type `str`. This is used by `log`, `verbose_log`, and `error` to prefix messages with the source entity's name [ubireader/debug.py:26-28]().
*   **`_Displayable`**: Requires a `display(self, tab: str) -> str` method. This is used for structured, multi-line diagnostic output [ubireader/debug.py:37-38]().

### Logging Functions

| Function | Purpose | Dependency |
| :--- | :--- | :--- |
| `log(obj, message)` | Standard operational logging. | `settings.logging_on` or `settings.logging_on_verbose` [ubireader/debug.py:29-31]() |
| `verbose_log(obj, message)` | Detailed trace logging for developers. | `settings.logging_on_verbose` [ubireader/debug.py:33-35]() |
| `verbose_display(displayable_obj)` | Renders complex object states (e.g., headers). | `settings.logging_on_verbose` [ubireader/debug.py:40-42]() |
| `error(obj, level, message)` | Handles warnings and fatal errors. | `settings.error_action` [ubireader/debug.py:49-65]() |

**Sources:** [ubireader/debug.py:26-42](), [ubireader/debug.py:49-65]()

## Error Handling and Severity Levels

The `error()` function differentiates between severity levels and can change behavior based on global settings.

### Severity Levels
The `level` argument is a string, but the function specifically handles certain keywords:
*   **Warn / Warning**: Prints the message to stdout but allows execution to continue [ubireader/debug.py:57-58]().
*   **Fatal / fatal**: Prints the message and terminates the process with `sys.exit(1)` [ubireader/debug.py:59-63](). Note that `error()` uses `@overload` to inform type checkers that a 'Fatal' level will never return (`NoReturn`) [ubireader/debug.py:44-47]().

### Control Flow Logic
The behavior of `error()` is governed by `settings.error_action`:
1.  **Exit Mode**: If `settings.error_action == 'exit'`, any call to `error()` results in immediate termination, regardless of the severity level provided [ubireader/debug.py:50-54]().
2.  **Traceback**: If `settings.fatal_traceback` is enabled, the function will use `traceback.print_exc()` to provide a stack trace before exiting [ubireader/debug.py:52-53, 61-62]().

**Sources:** [ubireader/debug.py:44-65]()

## Data Flow and Integration

The following diagram illustrates how various components interact with the debugging infrastructure during a typical file I/O operation.

### Logic Flow: I/O and Utility Debugging
"This diagram shows how `ubi_file` and utility functions like `guess_start_offset` utilize the logging infrastructure."

```mermaid
graph TD
    subgraph "Code Entity Space"
        U_FILE["ubireader.ubi_io.ubi_file"]
        G_OFF["ubireader.utils.guess_start_offset"]
        DEBUG["ubireader.debug"]
        SET["ubireader.settings"]
    end

    subgraph "Natural Language Space"
        LOG_CALL["Log Message"]
        ERR_CALL["Raise Error"]
        CHECK_SET["Check Config"]
    end

    U_FILE -- "log(self, 'Open Path...')" --> DEBUG
    G_OFF -- "error(..., 'Fatal', ...)" --> DEBUG
    
    DEBUG -- "Reads" --> SET
    
    SET -- "logging_on" --> LOG_CALL
    SET -- "error_action" --> ERR_CALL
    
    LOG_CALL -- "print()" --> STDOUT["System Stdout"]
    ERR_CALL -- "sys.exit(1)" --> EXIT["Process Termination"]
```
**Sources:** [ubireader/ubi_io.py:65-68](), [ubireader/utils.py:50-57](), [ubireader/debug.py:29-31, 49-54]()

## Implementation Details in I/O

The `ubi_file` class is a primary user of the logging system, using it to track file pointers and alignment issues.

*   **Initialization**: Logs the path, file size, and offsets [ubireader/ubi_io.py:65-84]().
*   **Alignment Checks**: If the provided offsets are not block-aligned, it triggers a `Warning` via `error()` [ubireader/ubi_io.py:92-94]().
*   **Read Tracing**: `verbose_log` is used inside the `read()` method to track every low-level file access, which is essential for debugging corrupted images [ubireader/ubi_io.py:129-131]().

### Code-to-System Mapping
"Mapping of internal debug protocols to concrete class implementations."

```mermaid
classDiagram
    class _Obj {
        <<Protocol>>
        +__name__: str
    }
    class _Displayable {
        <<Protocol>>
        +display(tab: str)
    }
    class ubi_file {
        +__name__: "UBI_File"
        +read()
    }
    class leb_virtual_file {
        +__name__: "leb_virtual_file"
    }
    
    _Obj <|.. ubi_file
    _Obj <|.. leb_virtual_file
    
    note for ubi_file "Uses log() and verbose_log() during IO"
    note for leb_virtual_file "Uses error() for empty block lists"
```
**Sources:** [ubireader/debug.py:26-38](), [ubireader/ubi_io.py:62, 192]()

## Settings Reference
The behavior of `ubireader/debug.py` is controlled by these specific variables in `ubireader/settings.py`:

*   **`logging_on`**: Enables standard `log()` calls.
*   **`logging_on_verbose`**: Enables `verbose_log()` and `verbose_display()`.
*   **`error_action`**: Can be set to `'exit'` to force termination on any error level.
*   **`fatal_traceback`**: Boolean to toggle printing of Python stack traces during fatal errors.

**Sources:** [ubireader/debug.py:30, 34, 41, 50, 52]()

---

# Page: UBI Layer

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

# Page: Block Parsing and Validation

# Block Parsing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/block/__init__.py](ubireader/ubi/block/__init__.py)
- [ubireader/ubi/headers.py](ubireader/ubi/headers.py)

</details>



This page details the mechanisms used by `ubi_reader` to scan, parse, and validate UBI Physical Erase Blocks (PEBs). It covers the transition from raw binary data to structured block descriptions, including header validation and conflict resolution.

## Block Extraction Pipeline

The extraction process is centered around the `extract_blocks()` function, which performs a linear scan of the input file based on the detected Physical Erase Block (PEB) size.

### The Scanning Process
The pipeline follows these steps:
1. **Seek and Scan**: The function starts at `ubi.file.start_offset` and iterates through the file in increments of `ubi.file.block_size` [ubireader/ubi/block/__init__.py:125-131]().
2. **Magic Number Check**: Each block is checked for the `UBI_EC_HDR_MAGIC` at the very beginning of the buffer [ubireader/ubi/block/__init__.py:134]().
3. **Object Creation**: If the magic matches, a `description` object is instantiated to parse the headers [ubireader/ubi/block/__init__.py:135]().
4. **Metadata Assignment**: The block is assigned its `file_offset`, `peb_num`, and the CRC32 of its data payload is calculated [ubireader/ubi/block/__init__.py:136-139]().
5. **Error Tracking**: Any blocks with header CRC failures are logged and added to a `bad_blocks` list [ubireader/ubi/block/__init__.py:144-156]().

### Block Extraction Data Flow
The following diagram illustrates how the `extract_blocks` function interacts with the `ubi_file` and the `description` class.

**Title: Block Extraction Logic Flow**
```mermaid
graph TD
    subgraph "ubireader/ubi/block/__init__.py"
        EB["extract_blocks()"]
        DESC["class description"]
    end

    subgraph "ubireader/ubi_io.py"
        FILE["ubi_file.read()"]
    end

    EB -->|"1. Request Block Size"| FILE
    FILE -->|"2. Return Buffer"| EB
    EB -->|"3. Check Magic"| MAGIC{UBI_EC_HDR_MAGIC?}
    MAGIC -->|"Yes"| DESC
    MAGIC -->|"No"| SKIP["Update start_offset"]
    DESC -->|"4. Parse Headers"| HDRS["ec_hdr & vid_hdr"]
    HDRS -->|"5. Calculate CRC"| CRC["blk.data_crc"]
    CRC -->|"6. Store"| DICT["blocks dict (PEB keyed)"]
```
Sources: [ubireader/ubi/block/__init__.py:114-165](), [ubireader/ubi/headers.py:32-110]()

## Header Parsing and Validation

The `description` class in `ubireader/ubi/block/__init__.py` acts as a container for the two primary UBI headers: the Erase Count (EC) header and the Volume Identifier (VID) header.

### EC Header (`ec_hdr`)
The EC header is located at the start of every valid PEB. It contains the erase counter and offsets to other structures.
- **Parsing**: Uses `struct.unpack` with `EC_HDR_FORMAT` [ubireader/ubi/headers.py:46]().
- **Validation**: Performs a CRC32 check on the header buffer (excluding the last 4 bytes where the CRC is stored) [ubireader/ubi/headers.py:61-65]().

### VID Header (`vid_hdr`)
The VID header contains volume-specific information, such as the Logical Erase Block (LEB) number and Volume ID.
- **Parsing**: Located at `ec_hdr.vid_hdr_offset` [ubireader/ubi/block/__init__.py:74]().
- **Validation**: Like the EC header, it undergoes a CRC32 check [ubireader/ubi/headers.py:104-109]().

### Volume Table Records (`vtbl_recs`)
If the Volume ID indicates an internal UBI volume (e.g., the layout volume), the block contains `vtbl_recs`.
- **Extraction**: The `vtbl_recs()` function iterates through the data area of the block, parsing up to `UBI_MAX_VOLUMES` records [ubireader/ubi/headers.py:111-127]().
- **Structure**: Each record defines volume names, sizes, and types [ubireader/ubi/headers.py:130-143]().

**Title: Block Header Structure and Code Entities**
```mermaid
classDiagram
    class description {
        +ec_hdr ec_hdr
        +vid_hdr vid_hdr
        +list vtbl_recs
        +bool is_valid
        +int peb_num
        +int leb_num
    }
    class ec_hdr {
        +int ec
        +int vid_hdr_offset
        +int data_offset
        +int image_seq
        +int hdr_crc
        +_check_errors()
    }
    class vid_hdr {
        +int vol_id
        +int lnum
        +int data_size
        +int sqnum
        +int hdr_crc
        +_check_errors()
    }
    class vtbl_recs {
        +int reserved_pebs
        +int vol_type
        +bytes name
        +int crc
    }

    description *-- ec_hdr : [ubireader/ubi/block/__init__.py:71]
    description *-- vid_hdr : [ubireader/ubi/block/__init__.py:74]
    description *-- vtbl_recs : [ubireader/ubi/block/__init__.py:80]
```
Sources: [ubireader/ubi/block/__init__.py:34-86](), [ubireader/ubi/headers.py:32-166]()

## Conflict Resolution: `rm_old_blocks()`

In UBI, multiple PEBs might claim to be the same LEB for the same volume (e.g., due to wear leveling or interrupted atomic updates). The `rm_old_blocks()` function implements the algorithm to resolve these conflicts.

### Conflict Resolution Logic
The algorithm compares blocks within a list to identify which should be discarded [ubireader/ubi/block/__init__.py:168]():

1. **Validity Check**: Any block where `is_valid` is not `True` is immediately marked for deletion [ubireader/ubi/block/__init__.py:175-177]().
2. **Matching Criteria**: Blocks are compared if they share the same `leb_num` and `image_seq` [ubireader/ubi/block/__init__.py:190-194]().
3. **Sequence Number (`sqnum`)**: The block with the higher `sqnum` in the `vid_hdr` is considered the "newer" and correct block [ubireader/ubi/block/__init__.py:196]().
4. **Copy Flag Handling**: If sequence numbers are identical, UBI specifications regarding the `copy_flag` are used to determine which block is a stale copy during a move operation [ubireader/ubi/block/__init__.py:202-212]().

| Condition | Action |
| :--- | :--- |
| `blk_A.sqnum > blk_B.sqnum` | Keep A, Delete B |
| `blk_A.sqnum < blk_B.sqnum` | Keep B, Delete A |
| `sqnum` identical | Check `copy_flag` logic |

Sources: [ubireader/ubi/block/__init__.py:168-212]()

## Data Integrity Validation

`ubi_reader` performs multiple levels of CRC validation during the parsing phase:

1.  **Header CRC**: Both `ec_hdr` and `vid_hdr` are validated using `zlib.crc32` against the stored `hdr_crc` field [ubireader/ubi/headers.py:61-65, 104-109]().
2.  **Volume Table CRC**: Each `_vtbl_rec` is validated to ensure the volume table itself is not corrupt [ubireader/ubi/headers.py:163-165]().
3.  **Data CRC**: The `description` class calculates the CRC of the actual data payload (using `vid_hdr.data_size`) and stores it in `blk.data_crc` for later verification by the UBIFS layer [ubireader/ubi/block/__init__.py:139]().

The CRC initialization uses the constant `UBI_CRC32_INIT` (0xFFFFFFFF) and the result is bitwise inverted to match the standard UBI implementation [ubireader/ubi/headers.py:62]().

Sources: [ubireader/ubi/block/__init__.py:139](), [ubireader/ubi/headers.py:61-65, 104-109, 163-165]()

---

# Page: Block Sorting and Layout Association

# Block Sorting and Layout Association

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/__init__.py](ubireader/ubi/__init__.py)
- [ubireader/ubi/block/layout.py](ubireader/ubi/block/layout.py)
- [ubireader/ubi/block/sort.py](ubireader/ubi/block/sort.py)

</details>



After physical blocks (PEBs) are extracted and validated, the UBI layer must organize these blocks into logical groupings. This process involves categorizing blocks by their purpose (e.g., volume tables vs. data), sorting them by Logical Erase Block (LEB) numbers, and associating them with specific UBI images using image sequence numbers.

## Block Categorization and Sorting

The module `ubireader/ubi/block/sort.py` provides the logic for filtering and ordering the raw dictionary of block objects.

### Type-Based Categorization
The `by_type` function inspects the properties of each block to sort them into four distinct lists [ubireader/ubi/block/sort.py:97-113]():
*   **Layout Blocks**: Blocks containing Volume Table Records (`is_vtbl`).
*   **Data Blocks**: Blocks containing actual filesystem data (standard volumes).
*   **Internal Volume Blocks**: Blocks with Volume IDs reserved for internal UBI use (e.g., `UBI_INTERNAL_VOL_START`) that are not layout blocks.
*   **Unknown Blocks**: Blocks that failed CRC validation or are otherwise corrupted.

### Sequence and Logical Sorting
Blocks are further organized to reconstruct the logical volume structure:
*   **`by_image_seq`**: Filters blocks by the `image_seq` found in the EC header. This is critical for identifying which blocks belong to which UBI image when multiple images exist in one file [ubireader/ubi/block/sort.py:28-44]().
*   **`by_leb`**: Orders blocks by their Logical Erase Block (LEB) number. This allows the reader to present a contiguous virtual address space for a volume [ubireader/ubi/block/sort.py:45-65]().
*   **`by_vol_id`**: Groups blocks into a dictionary keyed by their Volume ID [ubireader/ubi/block/sort.py:68-95]().

### Logic Flow: Block Sorting
The following diagram illustrates how `ubireader/ubi/__init__.py` utilizes `sort.py` during initialization.

**Block Sorting Data Flow**
```mermaid
graph TD
    subgraph "ubireader/ubi/block/sort.py"
        TYPE["by_type()"]
        SEQ["by_image_seq()"]
        LEB["by_leb()"]
    end

    subgraph "ubireader/ubi/__init__.py"
        BASE["ubi_base.__init__"]
        UBI["ubi.__init__"]
    end

    BASE -- "extract_blocks()" --> BLOCKS["self.blocks (Dict)"]
    BLOCKS --> TYPE
    TYPE -- "layout_list" --> UBI
    TYPE -- "data_list" --> UBI
    TYPE -- "int_vol_list" --> UBI
    TYPE -- "unknown_list" --> UBI
```
**Sources:** [ubireader/ubi/block/sort.py:28-136](), [ubireader/ubi/__init__.py:49-160]()

---

## Layout Association and Image Sequencing

The `ubireader/ubi/block/layout.py` module is responsible for identifying the "Layout Volume" (which contains the volume table) and associating all other data blocks with the correct layout based on the `image_seq`.

### Layout Pairs
UBI typically maintains two copies of the layout volume for redundancy. The `group_pairs` function identifies these by grouping blocks that share the same `image_seq` from the `layout_blocks_list` [ubireader/ubi/block/layout.py:33-54]().

### Associating Blocks
Once layout pairs are identified, `associate_blocks` binds data blocks to their respective layout. This establishes the boundary for a `UBI Image`.

1.  For each `layout_pair`, it retrieves the `image_seq` from the first block's EC header [ubireader/ubi/block/layout.py:74-75]().
2.  It calls `sort.by_image_seq` to find all blocks matching that sequence [ubireader/ubi/block/layout.py:75]().
3.  It filters out the layout blocks themselves, leaving only data/internal blocks associated with that specific image sequence [ubireader/ubi/block/layout.py:76-77]().

### Implementation Mapping
This diagram maps the natural language concept of "Image Association" to the specific code entities in the layout module.

**Layout Association Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        GP["layout.group_pairs()"]
        AB["layout.associate_blocks()"]
        BS["sort.by_image_seq()"]
        IMAGE["image.description"]
    end

    subgraph "Natural Language Concepts"
        LT["Find Redundant Layouts"]
        SEQ["Match Image Sequence"]
        GRP["Group Data with Layout"]
        OBJ["Create Image Object"]
    end

    LT -.-> GP
    SEQ -.-> BS
    GRP -.-> AB
    OBJ -.-> IMAGE

    GP --> AB
    AB -- "uses" --> BS
    AB -- "returns layout_infos" --> IMAGE
```
**Sources:** [ubireader/ubi/block/layout.py:33-79](), [ubireader/ubi/__init__.py:167-173]()

---

## Technical Details: The `ubi` Constructor Pipeline

The `ubi` class in `ubireader/ubi/__init__.py` orchestrates the entire sorting and association flow:

| Step | Function/Method | Purpose |
| :--- | :--- | :--- |
| 1 | `sort.by_type` | Splits all blocks into layout, data, internal, and unknown lists [ubireader/ubi/__init__.py:155](). |
| 2 | `rm_old_blocks` | Resolves version conflicts by keeping only the blocks with the highest sequence numbers [ubireader/ubi/__init__.py:162](). |
| 3 | `layout.group_pairs` | Groups the redundant layout blocks (usually 2) by `image_seq` [ubireader/ubi/__init__.py:167](). |
| 4 | `layout.associate_blocks` | Links data blocks to the identified layout pairs [ubireader/ubi/__init__.py:169](). |
| 5 | `image` (class) | Instantiates `image` objects for each associated group, which will later parse volume tables [ubireader/ubi/__init__.py:173](). |

### Handling U-Boot Anomalies
The `by_image_seq` function contains a specific workaround for U-Boot. If `settings.uboot_fix` is enabled, blocks with an `image_seq` of `0` are treated as matches for any sequence. This handles cases where U-Boot or certain tools do not correctly increment or populate the image sequence field in the EC header [ubireader/ubi/block/sort.py:39-43]().

**Sources:** [ubireader/ubi/__init__.py:152-174](), [ubireader/ubi/block/sort.py:28-44](), [ubireader/ubi/block/layout.py:62-79]()

---

# Page: UBI Images and Volumes

# UBI Images and Volumes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/defines.py](ubireader/ubi/defines.py)
- [ubireader/ubi/display.py](ubireader/ubi/display.py)
- [ubireader/ubi/image.py](ubireader/ubi/image.py)
- [ubireader/ubi/volume.py](ubireader/ubi/volume.py)

</details>



This page covers the representation and management of UBI images and volumes within `ubi_reader`. It focuses on how raw Physical Erase Blocks (PEBs) are aggregated into logical images and how those images are subdivided into volumes based on Volume Table Records (vtbl_recs).

## UBI Image Management

The `ubireader.ubi.image.description` class represents a logical UBI image. An image is defined by a unique `image_seq` number found in the Erase Counter (EC) headers of its constituent blocks [ubireader/ubi/image.py:35-35]().

### Image Composition
An image is constructed using a collection of blocks and `layout_info`, which is a tuple containing the index of the layout block, a list of internal volume blocks, and a list of all PEB indices belonging to this image [ubireader/ubi/image.py:34-41]().

*   **image_seq**: Extracted from the EC header of the layout block [ubireader/ubi/image.py:35-35]().
*   **peb_range**: Calculated as the minimum and maximum PEB indices found in the image [ubireader/ubi/image.py:39-40]().
*   **volumes**: A dictionary of `ubireader.ubi.volume.description` objects indexed by volume name [ubireader/ubi/image.py:41-41]().

### Image Data Flow
The following diagram illustrates how the `image.description` class aggregates lower-level block data into a structured image entity.

**Image Construction Logic**
```mermaid
graph TD
    subgraph "Block Metadata"
        B["Block Object"]
        EC["EC Header"]
    end

    subgraph "ubireader/ubi/image.py"
        ID["image.description"]
        IS["image_seq"]
        PR["peb_range"]
        VL["volumes dict"]
    end

    B -->|contains| EC
    EC -->|provides| IS
    B -->|peb_num| PR
    ID -->|calls| GV["get_volumes()"]
    GV -->|populates| VL
```
Sources: [ubireader/ubi/image.py:33-42](), [ubireader/ubi/block/__init__.py:1-20]()

## UBI Volumes

The `ubireader.ubi.volume.description` class represents a UBI volume. It serves as a container for metadata and a mapping of Logical Erase Blocks (LEBs) to Physical Erase Blocks (PEBs) [ubireader/ubi/volume.py:33-50]().

### Volume Table Records (vtbl_recs)
Volumes are defined by `vtbl_recs` stored in the UBI layout blocks. These records contain critical metadata:
*   **name**: The volume name (e.g., "rootfs") [ubireader/ubi/volume.py:54-54]().
*   **vol_id**: The numerical ID assigned to the volume [ubireader/ubi/volume.py:52-52]().
*   **vol_type**: Whether the volume is `dynamic` or `static` [ubireader/ubi/defines.py:107-107]().
*   **reserved_pebs**: The maximum size of the volume in PEBs [ubireader/ubi/defines.py:90-90]().

### Mapping Records to Volume Objects
The `get_volumes()` function in `ubireader/ubi/volume.py` is responsible for scanning the volume table records and creating `description` objects. It filters out old blocks using `rm_old_blocks()` to ensure only the most recent version of a LEB is included [ubireader/ubi/volume.py:127-128]().

| Function | Role |
| :--- | :--- |
| `get_volumes()` | Orchestrates volume creation from layout blocks and block lists [ubireader/ubi/volume.py:107-130](). |
| `sort.by_vol_id()` | Groups block indices by their `vol_id` found in VID headers [ubireader/ubi/volume.py:121-121](). |
| `rm_old_blocks()` | Resolves version conflicts when multiple PEBs claim the same LEB [ubireader/ubi/volume.py:127-127](). |

Sources: [ubireader/ubi/volume.py:107-130](), [ubireader/ubi/defines.py:89-102]()

## Data Retrieval via reader()

The `reader()` method is a generator that yields raw data from the volume, making it suitable for consumption by the UBIFS layer.

### LEB Reassembly
The `reader()` iterates through blocks sorted by their Logical Erase Block (LEB) number [ubireader/ubi/volume.py:96-98]().
1.  **Sorted Access**: It uses `sort.by_leb()` to ensure data is yielded in the correct logical order [ubireader/ubi/volume.py:98-98]().
2.  **Gap Handling**: If a LEB is missing (represented as `'x'`), the reader yields a block of `0xFF` bytes of `leb_size` to maintain alignment [ubireader/ubi/volume.py:99-101]().
3.  **Data Extraction**: For valid blocks, it calls `ubi.file.read_block_data()` to fetch the actual payload from the physical file [ubireader/ubi/volume.py:104-104]().

**Volume Data Flow to UBIFS**
```mermaid
graph LR
    subgraph "UBI Volume Layer"
        V["volume.description"]
        R["reader() generator"]
        S["sort.by_leb()"]
    end

    subgraph "I/O Layer"
        F["ubi_file"]
        RB["read_block_data()"]
    end

    V --> R
    R --> S
    S -->|LEB Index| RB
    RB -->|Bytes| R
    R -->|Yields LEB Data| UBIFS["UBIFS Consumer"]
```
Sources: [ubireader/ubi/volume.py:96-104](), [ubireader/ubi/block/sort.py:1-30]()

## Display and Debugging

Both images and volumes support a `display()` method that utilizes `ubireader/ubi/display.py` to produce human-readable summaries of their metadata.

*   **Image Display**: Shows `image_seq`, `peb_range`, and a list of contained volume names [ubireader/ubi/display.py:47-54]().
*   **Volume Display**: Shows `vol_id`, `name`, `block_count`, and the detailed content of the associated `vol_rec` [ubireader/ubi/display.py:57-70]().

The `vol_rec()` formatter specifically decodes binary flags like `UBI_VTBL_AUTORESIZE_FLG` into strings like "autoresize" for the user [ubireader/ubi/display.py:160-161]().

Sources: [ubireader/ubi/display.py:47-70](), [ubireader/ubi/display.py:145-170]()

---

# Page: UBIFS Layer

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

# Page: UBIFS Binary Structures and Node Definitions

# UBIFS Binary Structures and Node Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/__init__.py](ubireader/ubifs/__init__.py)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)
- [ubireader/ubifs/nodes.py](ubireader/ubifs/nodes.py)

</details>



This page details the binary layout and Python class representations of UBIFS structures as implemented in `ubi_reader`. It covers the constants, magic numbers, and struct format strings used to parse raw data into functional node objects.

## UBIFS Constants and Magic Numbers

UBIFS utilizes specific magic numbers and constants to identify nodes and manage filesystem limits. These are primarily defined in `ubireader/ubifs/defines.py`.

| Constant | Value | Description |
| :--- | :--- | :--- |
| `UBIFS_NODE_MAGIC` | `b'\x31\x18\x10\x06'` | Magic number for the common header [ubireader/ubifs/defines.py:38-38](). |
| `UBIFS_BLOCK_SIZE` | `4096` | Standard UBIFS data block size [ubireader/ubifs/defines.py:63-63](). |
| `UBIFS_ROOT_INO` | `1` | Inode number for the root directory [ubireader/ubifs/defines.py:51-51](). |
| `UBIFS_SB_LNUM` | `0` | LEB number containing the Superblock [ubireader/ubifs/defines.py:139-139](). |
| `UBIFS_MST_LNUM` | `1` | LEB number containing the Master Node [ubireader/ubifs/defines.py:142-142](). |

**Sources:** [ubireader/ubifs/defines.py:35-182]()

## Node Inheritance and Structure

Every UBIFS node begins with a `common_hdr`. The `ubi_reader` implementation uses Python classes in `ubireader/ubifs/nodes.py` to wrap the raw bytes unpacked via `struct` formats defined in `defines.py`.

### The Common Header
The `common_hdr` class is the foundation for all UBIFS nodes. It contains the magic number, CRC, sequence number, and node type.

*   **Class**: `common_hdr` [ubireader/ubifs/nodes.py:30-30]()
*   **Format**: `UBIFS_COMMON_HDR_FORMAT` [ubireader/ubifs/defines.py:214-214]()
*   **Fields**: `magic`, `crc`, `sqnum`, `len`, `node_type`, `group_type` [ubireader/ubifs/nodes.py:40-45]()

### Node Type Mapping
The `node_type` field determines which specific node class is instantiated:

| Type ID | Constant | Class |
| :--- | :--- | :--- |
| 0 | `UBIFS_INO_NODE` | `ino_node` |
| 1 | `UBIFS_DATA_NODE` | `data_node` |
| 2 | `UBIFS_DENT_NODE` | `dent_node` |
| 3 | `UBIFS_XENT_NODE` | `xent_node` |
| 6 | `UBIFS_SB_NODE` | `sb_node` |
| 7 | `UBIFS_MST_NODE` | `mst_node` |
| 9 | `UBIFS_IDX_NODE` | `idx_node` |

**Sources:** [ubireader/ubifs/defines.py:166-181](), [ubireader/ubifs/nodes.py:30-300]()

## Key Decomposition and `parse_key()`

UBIFS uses keys to identify and locate nodes within the B-tree index. A key is an 8-byte (or 16-byte max) structure that encodes the inode number and metadata specific to the node type.

### The `parse_key()` Function
The `parse_key()` function in `ubireader/ubifs/misc.py` decomposes raw key bytes into a `ParsedKey` structure.

*   **Logic**: It extracts the Inode Number (`ino_num`) and a type-specific value, often a hash or block index (`khash`).
*   **Decomposition**: For `UBIFS_SIMPLE_KEY_FMT`, the first 32 bits represent the inode number, and the remaining bits represent the key type and type-specific data [ubireader/ubifs/defines.py:117-130]().

### Mapping Code Entities to Key Logic
The following diagram shows how raw binary keys are transformed into `ParsedKey` objects used by node classes.

**Title: Key Parsing Data Flow**
```mermaid
graph TD
    subgraph "Binary Space"
        B["Raw Bytes (8 bytes)"]
    end

    subgraph "Code Entity Space"
        F["parse_key()"]
        PK["ParsedKey (TypedDict)"]
        IN["ino_node"]
        DN["dent_node"]
        DAT["data_node"]
    end

    B --> F
    F --> PK
    PK -- "key attribute" --> IN
    PK -- "key attribute" --> DN
    PK -- "key attribute" --> DAT
```
**Sources:** [ubireader/ubifs/misc.py:22-22](), [ubireader/ubifs/nodes.py:106-106](), [ubireader/ubifs/nodes.py:186-186]()

## Detailed Node Definitions

### Inode Node (`ino_node`)
Represents a file or directory's metadata (UID, GID, permissions, size).
*   **Fields**: `size`, `nlink`, `uid`, `gid`, `mode`, `compr_type` [ubireader/ubifs/nodes.py:81-98]().
*   **Data**: May contain small amounts of data (e.g., symlink targets) directly in the `data` attribute [ubireader/ubifs/nodes.py:110-110]().

### Directory Entry Node (`dent_node`)
Links an inode to a name within a directory.
*   **Fields**: `inum` (target inode), `type` (file type), `nlen` (name length) [ubireader/ubifs/nodes.py:176-179]().
*   **Name**: The filename is stored immediately following the fixed-size structure [ubireader/ubifs/nodes.py:189-189]().

### Data Node (`data_node`)
Contains the actual content of a file.
*   **Fields**: `size` (uncompressed size), `compr_type` [ubireader/ubifs/nodes.py:219-220]().
*   **Payload**: The data following the header is compressed using the algorithm specified by `compr_type` [ubireader/ubifs/nodes.py:233-233]().

### Index Node (`idx_node`) and Branch
The `idx_node` forms the B-tree. It contains multiple `branch` structures.
*   **`idx_node`**: Contains `child_cnt` and `level` [ubireader/ubifs/nodes.py:270-271]().
*   **`branch`**: Contains the `lnum`, `offs`, and `len` of the child node, along with the `key` that bounds that branch [ubireader/ubifs/nodes.py:305-310]().

## Structural Relationship Diagram

This diagram illustrates how the Python classes in `ubireader/ubifs/nodes.py` relate to the raw data structures and the central `ubifs` management class.

**Title: UBIFS Node Object Relationships**
```mermaid
classDiagram
    class ubifs {
        +sb_node superblock_node
        +mst_node master_node
        +ubi_file file
    }
    class common_hdr {
        +int magic
        +int node_type
        +int crc
    }
    class sb_node {
        +int leb_size
        +int min_io_size
    }
    class mst_node {
        +int root_lnum
        +int root_offs
        +int cmt_no
    }
    class idx_node {
        +int child_cnt
        +list branches
    }
    class branch {
        +int lnum
        +int offs
        +ParsedKey key
    }

    ubifs --> sb_node : "parses LEB 0"
    ubifs --> mst_node : "parses LEB 1/2"
    idx_node "1" *-- "many" branch : "contains"
    common_hdr <|-- sb_node : "starts with"
    common_hdr <|-- mst_node : "starts with"
    common_hdr <|-- idx_node : "starts with"
```
**Sources:** [ubireader/ubifs/__init__.py:45-122](), [ubireader/ubifs/nodes.py:30-310]()

## Format Strings and Sizes

The following table summarizes the `struct` format strings used for unpacking nodes, as defined in `ubireader/ubifs/defines.py`.

| Node Type | Format String | Size (Bytes) |
| :--- | :--- | :--- |
| Common Header | `<4sIIHHHB` | 24 (`UBIFS_COMMON_HDR_SZ`) |
| Inode Node | `<8sQQQQIIIIIIIIHH24sIH` | 160 (`UBIFS_INO_NODE_SZ`) |
| Master Node | `<QQIIIIIIIIIIIIIIIIIIIIII` | 152 (`UBIFS_MST_NODE_SZ`) |
| Superblock | `<IIIIIIIIIIIIIHHI24s` | 4064 (`UBIFS_SB_NODE_SZ`) |
| Directory Entry | `<8sQIHB` | 56 (`UBIFS_DENT_NODE_SZ`) |

**Sources:** [ubireader/ubifs/defines.py:214-255]()

---

# Page: UBIFS Initialization and Master Node Selection

# UBIFS Initialization and Master Node Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/__init__.py](ubireader/ubifs/__init__.py)
- [ubireader/ubifs/nodes.py](ubireader/ubifs/nodes.py)

</details>



The initialization of a UBIFS volume is a multi-step recovery process that involves locating the Superblock node in Logical Erase Block (LEB) 0 and selecting the most recent valid Master Node from LEB 1 or LEB 2. This process establishes the filesystem parameters, such as LEB size and minimum I/O size, which are required for subsequent B-tree index traversal.

## The `ubifs` Class Constructor

The `ubifs` class in `ubireader/ubifs/__init__.py` serves as the primary entry point for mounting a UBIFS volume. It accepts an abstraction of the underlying storage, typically a `ubi_file` or `leb_virtual_file`, and an optional master key for encrypted volumes [ubireader/ubifs/__init__.py:45-48]().

### Initialization Data Flow
The constructor performs the following sequence:
1.  **Superblock Recovery**: Reads LEB 0 to extract the `sb_node`.
2.  **Master Node Discovery**: Scans LEB 1 and LEB 2 for valid `mst_node` structures.
3.  **CRC Validation**: Validates the integrity of every discovered Master Node.
4.  **State Selection**: Selects the Master Node with the highest commit number (`cmt_no`) to ensure the most recent filesystem state is used.

### Initialization and Node Discovery
This diagram illustrates the relationship between the `ubifs` class and the node parsing entities during the initialization phase.

```mermaid
graph TD
    subgraph "Initialization Logic (ubireader/ubifs/__init__.py)"
        UBIFS_INIT["ubifs.__init__()"]
        SB_SCAN["Superblock Scanning (LEB 0)"]
        MST_SCAN["Master Node Scanning (LEB 1 & 2)"]
        CRC_VAL["CRC32 Validation"]
        STATE_SEL["State Selection (max cmt_no)"]
    end

    subgraph "Node Parsers (ubireader/ubifs/nodes.py)"
        CHDR["common_hdr"]
        SB_NODE["sb_node"]
        MST_NODE["mst_node"]
    end

    UBIFS_INIT --> SB_SCAN
    SB_SCAN --> CHDR
    SB_SCAN --> SB_NODE
    
    UBIFS_INIT --> MST_SCAN
    MST_SCAN --> CHDR
    MST_SCAN --> MST_NODE
    MST_SCAN --> CRC_VAL
    
    MST_NODE --> STATE_SEL
    STATE_SEL --> UBIFS_INIT
```
**Sources:** [ubireader/ubifs/__init__.py:45-122](), [ubireader/ubifs/nodes.py:30-66](), [ubireader/ubifs/nodes.py:321-360]()

---

## Superblock Recovery (LEB 0)

The Superblock node (`sb_node`) is always located at the beginning of LEB 0. The `ubifs` constructor first parses a `common_hdr` to verify the node type is `UBIFS_SB_NODE` [ubireader/ubifs/__init__.py:51-55](). Once verified, it initializes the `sb_node` object, which provides critical geometry information used to navigate the rest of the image [ubireader/ubifs/__init__.py:56-62]().

Key properties extracted from the Superblock include:
*   **`leb_size`**: The size of logical erase blocks [ubireader/ubifs/__init__.py:60]().
*   **`min_io_size`**: The minimum I/O unit for the underlying flash [ubireader/ubifs/__init__.py:59]().

**Sources:** [ubireader/ubifs/__init__.py:49-64](), [ubireader/ubifs/nodes.py:321-342]()

---

## Master Node Selection (LEB 1 & 2)

UBIFS maintains two Master Nodes in LEB 1 and LEB 2 to provide resilience against power-cut failures during updates. The `ubifs` class scans both LEBs to find all potential Master Nodes [ubireader/ubifs/__init__.py:68-74]().

### Discovery and CRC Validation
For each LEB (indexed 1 and 2), the scanner iterates through the block. For every potential node found:
1.  It parses the `common_hdr` [ubireader/ubifs/__init__.py:76]().
2.  It calculates the CRC32 of the node data (excluding the magic number and CRC field) [ubireader/ubifs/__init__.py:80-84]().
3.  If the calculated CRC does not match `mst_chdr.crc`, the node is skipped [ubireader/ubifs/__init__.py:86-89]().
4.  Valid nodes are stored in a list for that LEB [ubireader/ubifs/__init__.py:95]().

### Commit Number Selection
After scanning both LEBs, the class selects the Master Node with the highest `cmt_no` (Commit Number) [ubireader/ubifs/__init__.py:111-112](). This ensures that `ubi_reader` operates on the most recent consistent snapshot of the filesystem. If the primary Master Node (LEB 1) is missing or corrupt but the secondary (LEB 2) is valid, the secondary is promoted to the primary slot [ubireader/ubifs/__init__.py:117-121]().

### Master Node Selection Flow
The following diagram maps the logical selection process to the specific class attributes and node fields.

```mermaid
flowchart TD
    START["Start Master Node Selection"] --> LEB1_SCAN["Scan LEB 1 (UBIFS_MST_LNUM)"]
    LEB1_SCAN --> LEB2_SCAN["Scan LEB 2 (UBIFS_MST_LNUM + 1)"]
    
    subgraph "Validation Loop"
        V_CRC["CRC32 Check (zlib.crc32)"]
        V_TYPE["Check node_type == UBIFS_MST_NODE"]
    end
    
    LEB1_SCAN & LEB2_SCAN --> Validation
    
    subgraph "Selection Logic"
        MAX_CMT["max(mst_nodes, key=lambda x: x.cmt_no)"]
    end
    
    Validation --> MAX_CMT
    MAX_CMT --> SET_MST["Set self._mst_nodes[0]"]
    
    SET_MST --> END["Initialization Complete"]
```
**Sources:** [ubireader/ubifs/__init__.py:68-122](), [ubireader/ubifs/nodes.py:345-360]()

---

## Core Properties and Accessors

The `ubifs` class exposes several properties that encapsulate the state discovered during initialization.

| Property | Source Attribute | Description |
| :--- | :--- | :--- |
| `file` | `self._file` | Returns the underlying `UbiFile` or `LebVirtualFile` [ubireader/ubifs/__init__.py:123-125](). |
| `superblock_node` | `self._sb_node` | Returns the `sb_node` object parsed from LEB 0 [ubireader/ubifs/__init__.py:128-135](). |
| `master_node` | `self._mst_nodes[0]` | Returns the primary (most recent) Master Node [ubireader/ubifs/__init__.py:138-145](). |
| `master_node2` | `self._mst_nodes[1]` | Returns the secondary Master Node [ubireader/ubifs/__init__.py:148-155](). |
| `leb_size` | `self._leb_size` | The LEB size defined in the Superblock [ubireader/ubifs/__init__.py:158-165](). |
| `min_io_size` | `self._min_io_size` | The minimum I/O size defined in the Superblock [ubireader/ubifs/__init__.py:168-175](). |

**Sources:** [ubireader/ubifs/__init__.py:123-175]()

---

# Page: Index Walking (B-Tree Traversal)

# Index Walking (B-Tree Traversal)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/walk.py](ubireader/ubifs/walk.py)

</details>



The UBIFS index is a B-tree structure used to locate nodes on the flash media. The `ubireader/ubifs/walk.py` module implements the traversal logic required to navigate this tree, starting from the root index node and recursively following branches to collect filesystem metadata and file data.

## Overview of Traversal

The traversal process involves identifying the root of the index (provided by the Master Node) and recursively visiting every node linked via branches. As the walker encounters different node types, it populates a central `inodes` dictionary that represents the state of the filesystem.

### Key Functions and Entry Points

*   **`index()`**: The public entry point for index walking. It initializes the recursive process and, upon completion, triggers filename decryption if necessary [ubireader/ubifs/walk.py:39-56]().
*   **`_index()`**: The internal recursive function that performs the actual LEB reading, node parsing, and branch following [ubireader/ubifs/walk.py:58-208]().

### Data Flow: Index to Inodes

The following diagram illustrates how the `_index` function processes different UBIFS nodes and maps them into the `inodes` data structure.

**UBIFS Index Traversal Logic**
```mermaid
graph TD
    subgraph "Recursive Traversal: _index()"
        START["_index(lnum, offset)"] --> READ_HDR["Read UBIFS_COMMON_HDR_SZ"]
        READ_HDR --> CHECK_TYPE{"chdr.node_type"}
        
        CHECK_TYPE -- "UBIFS_IDX_NODE" --> PARSE_IDX["Parse idx_node"]
        PARSE_IDX --> LOOP_BRANCHES["Iterate idxn.branches"]
        LOOP_BRANCHES --> RECURSE["_index(branch.lnum, branch.offs)"]
        RECURSE --> START
        
        CHECK_TYPE -- "UBIFS_INO_NODE" --> PARSE_INO["Parse ino_node"]
        PARSE_INO --> MAP_INO["inodes[ino_num]['ino'] = inon"]
        
        CHECK_TYPE -- "UBIFS_DATA_NODE" --> PARSE_DATA["Parse data_node"]
        PARSE_DATA --> MAP_DATA["inodes[ino_num]['data'].append(datn)"]
        
        CHECK_TYPE -- "UBIFS_DENT_NODE" --> PARSE_DENT["Parse dent_node"]
        PARSE_DENT --> MAP_DENT["inodes[ino_num]['dent'].append(dn)"]

        CHECK_TYPE -- "UBIFS_XENT_NODE" --> PARSE_XENT["Parse xent_node"]
        PARSE_XENT --> MAP_XENT["inodes[ino_num]['xent'].append(xn)"]
    end

    subgraph "Data Structures"
        inodes["MutableMapping[int, Inode]"]
    end

    MAP_INO -.-> inodes
    MAP_DATA -.-> inodes
    MAP_DENT -.-> inodes
    MAP_XENT -.-> inodes
```
Sources: [ubireader/ubifs/walk.py:110-208]()

## The Inode TypedDict

The results of the index walk are stored in a dictionary where keys are Inode Numbers (`ino_num`) and values are `Inode` objects. This structure consolidates all disparate nodes (metadata, directory entries, and data blocks) belonging to a single filesystem object.

| Key | Type | Description |
| :--- | :--- | :--- |
| `ino` | `nodes.ino_node` | The primary metadata node containing permissions, sizes, and timestamps [ubireader/ubifs/walk.py:33](). |
| `data` | `list[nodes.data_node]` | Fragmented blocks of file content [ubireader/ubifs/walk.py:34](). |
| `dent` | `list[nodes.dent_node]` | Directory entries (filenames) pointing to this inode [ubireader/ubifs/walk.py:35](). |
| `xent` | `list[nodes.xent_node]` | Extended attribute entries [ubireader/ubifs/walk.py:36](). |
| `hlink` | `str` | Tracking for hard links during extraction [ubireader/ubifs/walk.py:37](). |

Sources: [ubireader/ubifs/walk.py:32-37]()

## Implementation Details

### B-Tree Branch Following
When a `UBIFS_IDX_NODE` is encountered, the walker parses it into an `idx_node` object [ubireader/ubifs/walk.py:112](). This node contains a list of `branches`. For each branch, the walker calculates the physical address and recurses into `_index()` using the branch's `lnum` and `offs` [ubireader/ubifs/walk.py:126-130]().

### Node Collection
The walker identifies nodes by their `chdr.node_type` [ubireader/ubifs/walk.py:110](). 
1.  **Inodes**: Extracted from `UBIFS_INO_NODE`. The `ino_num` is retrieved from the node's key [ubireader/ubifs/walk.py:145]().
2.  **Data**: Extracted from `UBIFS_DATA_NODE`. These are appended to a list, as a single file may consist of many data nodes [ubireader/ubifs/walk.py:173-176]().
3.  **Directory Entries**: Extracted from `UBIFS_DENT_NODE`. Note that for directory entries, the `ino_num` used as the dictionary key is the **parent** directory's inode number (retrieved via `dn.key['ino_num']`), not the inode of the file the entry points to [ubireader/ubifs/walk.py:180-192]().
4.  **Extended Attributes**: Extracted from `UBIFS_XENT_NODE` and stored similarly to directory entries [ubireader/ubifs/walk.py:194-208]().

### Error Handling and Bad Blocks
The walker maintains a `bad_blocks` list. If a Logical Erase Block (LEB) is present in this list, the walker immediately returns to avoid processing corrupt or missing data [ubireader/ubifs/walk.py:74-76](). 

If a node header is smaller than `UBIFS_COMMON_HDR_SZ` or if the actual node size is less than specified in the header, the behavior depends on `settings.warn_only_block_read_errors` [ubireader/ubifs/walk.py:82-88](). It will either log an error and skip the node or raise a fatal exception.

**Code Entity Mapping: Node Parsing**
```mermaid
classDiagram
    class _index {
        +lnum: int
        +offset: int
        +inodes: dict
    }
    class common_hdr {
        +node_type: int
        +len: int
    }
    class idx_node {
        +branches: list~branch~
    }
    class branch {
        +lnum: int
        +offs: int
    }
    class Inode_TypedDict {
        +ino: ino_node
        +data: list~data_node~
        +dent: list~dent_node~
    }

    _index --> common_hdr : "Parses header first"
    _index --> idx_node : "If type == UBIFS_IDX_NODE"
    idx_node *-- branch : "Contains"
    _index ..> _index : "Recurses on branch.lnum"
    _index --> Inode_TypedDict : "Populates"
```
Sources: [ubireader/ubifs/walk.py:32-37](), [ubireader/ubifs/walk.py:89-130]()

---

# Page: File Data Processing and Decompression

# File Data Processing and Decompression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/misc.py](ubireader/ubifs/misc.py)

</details>



This page covers the technical implementation of file reconstruction within the UBIFS layer. It focuses on how raw data nodes are parsed, decrypted, decompressed, and reassembled into contiguous files, including the handling of sparse files (holes) and fragmented data.

## Overview of Data Processing

The reconstruction of a regular file in UBIFS involves transitioning from a collection of discrete `data_node` objects (identified during the index walk) to a linear byte stream. This process is primarily managed by `ubireader/ubifs/misc.py`.

### Key Components
- **Key Parsing**: Decomposing UBIFS keys to identify the purpose of a node (e.g., whether it contains file data or inode metadata).
- **Decompression Engine**: Supporting LZO, ZLIB, and ZSTD algorithms to expand compressed blocks.
- **File Assembly**: Ordering data nodes by their hash (block index), filling gaps with null bytes, and handling encryption via `fscrypt` if a master key is provided.

## Node Key Parsing

Every node in UBIFS is identified by a 64-bit key. The `parse_key()` function extracts the Inode number, the key type, and the hash/block index from this binary structure.

[ubireader/ubifs/misc.py:45-62]()

| Field | Description | Extraction Logic |
| :--- | :--- | :--- |
| `ino_num` | The unique identifier for the Inode. | `hkey & UBIFS_S_KEY_HASH_MASK` |
| `key_type` | Defines if the node is an Inode, Data, Dent, or Xent. | `lkey >> UBIFS_S_KEY_BLOCK_BITS` |
| `khash` | For data nodes, this represents the block index. | `lkey` |

**Sources:** [ubireader/ubifs/misc.py:45-62](), [ubireader/ubifs/defines.py:1-137]()

## Decompression Logic

UBIFS supports multiple compression types per data block. The `decompress()` function acts as a wrapper around system libraries to return uncompressed bytes.

[ubireader/ubifs/misc.py:65-87]()

- **LZO**: Utilizes the `lzallright` library. It requires an `unc_len` (output size hint) for efficient decompression [ubireader/ubifs/misc.py:76-80]().
- **ZLIB**: Uses the standard `zlib` library with a window buffer size of -11 to handle raw deflate streams [ubireader/ubifs/misc.py:81-85]().
- **None**: If the compression type does not match known constants, the data is returned as-is [ubireader/ubifs/misc.py:86-87]().

**Sources:** [ubireader/ubifs/misc.py:65-87]()

## Regular File Reconstruction (`process_reg_file`)

The `process_reg_file()` function is the core logic for reassembling a file from its constituent data nodes.

### Data Flow and Reassembly
1. **Sorting**: Data nodes associated with an Inode are sorted by their `khash` value [ubireader/ubifs/misc.py:96](). In UBIFS, the `khash` for data nodes represents the sequential block number.
2. **Hole Handling**: If there is a gap between the `khash` of the current node and the `last_khash`, the gap is filled with null bytes (`\x00`) multiplied by the `UBIFS_BLOCK_SIZE` [ubireader/ubifs/misc.py:100-105]().
3. **Decryption**: If `ubifs.master_key` is present, the block is decrypted using `datablock_decrypt`. The IV is constructed using the `block_id` (derived from `khash`) [ubireader/ubifs/misc.py:111-122]().
4. **Decompression**: The (potentially decrypted) data is passed to `decompress()` [ubireader/ubifs/misc.py:124]().
5. **Final Padding**: If the total size of the reassembled buffer is less than the size defined in the `ino_node`, the end of the file is padded with null bytes [ubireader/ubifs/misc.py:133-134]().

### File Reconstruction Diagram

The following diagram illustrates the flow from raw data nodes to a final file buffer.

**File Assembly Sequence**
```mermaid
graph TD
    subgraph "Input: Inode Data"
        INODE["Inode (ubireader.ubifs.walk.Inode)"]
        DNODES["List of data_nodes"]
    end

    INODE --> SORT["Sort nodes by data.key['khash']"]
    SORT --> LOOP["Iterate through sorted_data"]
    
    subgraph "Per-Block Processing"
        LOOP --> GAP_CHK{"Gap in khash?"}
        GAP_CHK -- "Yes" --> HOLE["Append \x00 * UBIFS_BLOCK_SIZE"]
        GAP_CHK -- "No" --> READ["Read data from ubifs.file.read()"]
        HOLE --> READ
        
        READ --> DECRYPT_CHK{"Master Key?"}
        DECRYPT_CHK -- "Yes" --> DECRYPT["datablock_decrypt()"]
        DECRYPT_CHK -- "No" --> DECOMP["decompress()"]
        DECRYPT --> DECOMP
    end

    DECOMP --> BUF["Append to bytearray(buf)"]
    BUF --> END_CHK{"More nodes?"}
    END_CHK -- "Yes" --> LOOP
    END_CHK -- "No" --> SIZE_CHK{"buf < Inode.size?"}
    
    SIZE_CHK -- "Yes" --> PAD["Pad with \x00"]
    SIZE_CHK -- "No" --> RETURN["Return bytes(buf)"]
    PAD --> RETURN
```

**Sources:** [ubireader/ubifs/misc.py:90-136](), [ubireader/ubifs/decrypt.py:1-50]()

## Code Entity Mapping

The following diagram maps the logical data processing steps to the specific functions and structures in the `ubireader` codebase.

**Mapping Logic to Code Entities**
```mermaid
graph LR
    subgraph "ubireader/ubifs/misc.py"
        PK["parse_key()"]
        DC["decompress()"]
        PRF["process_reg_file()"]
    end

    subgraph "ubireader/ubifs/decrypt.py"
        DBD["datablock_decrypt()"]
        LIN["lookup_inode_nonce()"]
    end

    subgraph "Data Structures"
        DN["data_node"]
        IN["ino_node"]
        ID["Inode (TypedDict)"]
    end

    ID -- "contains" --> DN
    ID -- "contains" --> IN
    
    PRF -- "Uses" --> PK
    PRF -- "Calls" --> DC
    PRF -- "Calls" --> LIN
    PRF -- "Calls" --> DBD
    
    DC -- "Uses" --> LZO["LZOCompressor"]
    DC -- "Uses" --> ZLIB["zlib.decompress"]
```

**Sources:** [ubireader/ubifs/misc.py:40-136](), [ubireader/ubifs/decrypt.py:1-50](), [ubireader/ubifs/walk.py:1-50]()

## Summary Table: Node and Key Types

The `misc.py` module defines constants for interpreting the various types encountered during processing.

| Category | Values (Mapped by Index) | Source |
| :--- | :--- | :--- |
| **Inode Types** | file, dir, lnk, blk, chr, fifo, sock | [ubireader/ubifs/misc.py:36]() |
| **Node Types** | ino, data, dent, xent, trun, pad, sb, mst, ref, idx, cs, orph | [ubireader/ubifs/misc.py:37]() |
| **Key Types** | ino, data, dent, xent | [ubireader/ubifs/misc.py:38]() |

**Sources:** [ubireader/ubifs/misc.py:35-38]()

---

# Page: Filesystem Extraction and Listing

# Filesystem Extraction and Listing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/list.py](ubireader/ubifs/list.py)
- [ubireader/ubifs/output.py](ubireader/ubifs/output.py)

</details>



This section covers the final stage of the UBIFS processing pipeline: translating the internal B-tree index and inode structures into a tangible filesystem on the host machine or a formatted directory listing. These operations are primarily handled by `ubireader/ubifs/output.py` for extraction and `ubireader/ubifs/list.py` for metadata display and selective file copying.

### Filesystem Extraction Implementation

The extraction process begins by walking the UBIFS index to populate a dictionary of `Inode` objects. The extraction then traverses these inodes starting from the root directory (inode 1).

#### Key Extraction Functions
*   **`extract_files(ubifs, out_path, perms)`**: The entry point for full filesystem extraction. It triggers `walk.index` to build the inode map and then iterates through the root directory's directory entries (`dent` nodes) [ubireader/ubifs/output.py:43-67]().
*   **`extract_dents(ubifs, inodes, dent_node, path, perms)`**: A recursive function that handles different UBIFS item types (`UBIFS_ITYPE_*`). It manages directory creation, regular file reconstruction, symlink resolution, and device node creation [ubireader/ubifs/output.py:69-170]().
*   **`is_safe_path(basedir, path)`**: A security utility that uses `os.path.realpath` to prevent path traversal attacks during extraction by ensuring the target path remains within the specified output directory [ubireader/ubifs/output.py:37-40]().

#### Data Flow: Extraction Pipeline

The following diagram illustrates how the `ubifs` object and its `inodes` map are transformed into local files.

**Extraction Logic Flow**
```mermaid
graph TD
    A["extract_files()"] --> B["walk.index()"]
    B --> C["inodes[1]['dent'] Loop"]
    C --> D["extract_dents()"]
    
    D -- "UBIFS_ITYPE_DIR" --> E["os.mkdir() & Recurse"]
    D -- "UBIFS_ITYPE_REG" --> F{"nlink > 1?"}
    F -- "Yes" --> G["Hard Link Tracking"]
    F -- "No" --> H["process_reg_file()"]
    H --> I["_write_reg_file()"]
    
    D -- "UBIFS_ITYPE_LNK" --> J["decrypt_symlink_target()"]
    J --> K["os.symlink()"]
    
    D -- "UBIFS_ITYPE_BLK/CHR" --> L{"settings.use_dummy_devices?"}
    L -- "False" --> M["os.mknod()"]
    L -- "True" --> N["_write_reg_file(dev_id)"]

    E & I & K & M & N --> O["_set_file_timestamps()"]
    O --> P["_set_file_perms()"]
```
**Sources:** [ubireader/ubifs/output.py:43-183](), [ubireader/ubifs/misc.py:29-29]()

### Specialized File Handling

The extraction logic includes specific handlers for non-regular files and metadata preservation:

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Hard Links** | Tracks `nlink > 1`. The first occurrence is written to disk and stored in `inode['hlink']`; subsequent occurrences use `os.link()`. | [ubireader/ubifs/output.py:100-107]() |
| **Symlinks** | Uses `decrypt_symlink_target` to handle potentially encrypted targets before calling `os.symlink`. | [ubireader/ubifs/output.py:120-130]() |
| **Permissions** | `_set_file_perms` applies `uid`, `gid`, and `mode` from the `ino_node` using `os.chown` and `os.chmod`. | [ubireader/ubifs/output.py:171-175]() |
| **Timestamps** | `_set_file_timestamps` applies `atime` and `mtime`. It attempts to use `follow_symlinks=False` if supported by the OS. | [ubireader/ubifs/output.py:176-182]() |
| **Device Nodes** | Can create real nodes via `os.mknod` or dummy files containing the device ID based on `settings.use_dummy_devices`. | [ubireader/ubifs/output.py:132-150]() |

**Sources:** [ubireader/ubifs/output.py:100-182](), [ubireader/settings.py:26-26]()

### Filesystem Listing and Selective Copying

The `ubireader/ubifs/list.py` module provides functionality for inspecting the filesystem without full extraction.

#### Listing Functions
*   **`list_files(ubifs, list_path, recursive)`**: Locates a specific directory using `find_dir` and prints its contents. If `recursive` is True, it calls `print_dent_recursive` [ubireader/ubifs/list.py:36-67]().
*   **`find_dir(inodes, inum, names, idx)`**: A recursive helper that traverses the `inodes` map using a list of path components to find the inode ID of a specific subdirectory [ubireader/ubifs/list.py:106-115]().
*   **`print_dent(ubifs, inodes, dent_node, long, longts)`**: Formats file metadata (mode, links, owner, size, mtime) into a string similar to `ls -l` [ubireader/ubifs/list.py:117-137]().
*   **`file_leng(ubifs, inode)`**: Calculates the total file size by iterating through `data_node` entries, accounting for UBIFS holes (missing data blocks) by adding `UBIFS_BLOCK_SIZE` for gaps in `khash` sequences [ubireader/ubifs/list.py:151-165]().

#### Selective Extraction
The `copy_file` function allows for extracting a single file from the image [ubireader/ubifs/list.py:69-103](). It:
1.  Splits the target `filepath` into components.
2.  Walks the index to build the `inodes` map.
3.  Uses `find_dir` to locate the parent directory's inode.
4.  Calls `process_reg_file` to reassemble the data blocks.
5.  Writes the buffer to the host `destpath`.

**Entity Relationship: Listing and Copying**
```mermaid
graph LR
    subgraph "ubireader/ubifs/list.py"
        LF["list_files()"] --> FD["find_dir()"]
        LF --> PD["print_dent()"]
        CF["copy_file()"] --> FD
        CF --> PRF["process_reg_file()"]
        PD --> FL["file_leng()"]
    end
    
    subgraph "ubireader/ubifs/walk.py"
        WI["walk.index()"]
    end

    subgraph "ubireader/ubifs/misc.py"
        PRF
    end

    LF & CF -- "Initialize" --> WI
    WI -- "Returns" --> IMAP["inodes: Mapping[int, Inode]"]
    IMAP -- "Input to" --> FD & PD & PRF
```
**Sources:** [ubireader/ubifs/list.py:36-165](), [ubireader/ubifs/walk.py:27-27](), [ubireader/ubifs/misc.py:28-28]()

---

# Page: Encryption Support (fscrypt)

# Encryption Support (fscrypt)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/decrypt.py](ubireader/ubifs/decrypt.py)

</details>



This page details the implementation of UBIFS encryption support within `ubi_reader`, specifically focusing on the `fscrypt` v1 policy. The codebase provides mechanisms to decrypt filenames, symlink targets, and data blocks using AES-based algorithms when a master key is provided.

## Overview of Encryption Architecture

UBIFS encryption leverages Linux's `fscrypt` framework. Each encrypted directory or file is associated with an encryption context stored in an extended attribute (xattr). This context contains a nonce, which is used in conjunction with a user-provided master key to derive per-inode keys.

### Encryption Data Flow

The following diagram illustrates how the `ubifs` object and the `inodes` mapping are used to derive keys and decrypt filesystem metadata.

**Title: Encryption Key Derivation and Application Flow**
```mermaid
graph TD
    subgraph "Input Space"
        MK["ubifs.master_key"]
        INODES["inodes: Mapping[int, Inode]"]
    end

    subgraph "ubireader/ubifs/decrypt.py"
        LINN["lookup_inode_nonce()"]
        DKFN["derive_key_from_nonce()"]
        FD["filename_decrypt()"]
        DBD["datablock_decrypt()"]
    end

    INODES --> LINN
    LINN -->|"nonce (16 bytes)"| DKFN
    MK --> DKFN
    DKFN -->|"derived_key"| FD
    DKFN -->|"derived_key"| DBD

    FD -->|"dent.name"| OUT_NAME["Decrypted Filename"]
    DBD -->|"block_data"| OUT_DATA["Decrypted Data Block"]
```
**Sources:** [ubireader/ubifs/decrypt.py:16-36](), [ubireader/ubifs/decrypt.py:77-92]()

## Key Management and Derivation

### Master Key Integration
The master key is passed to the `ubifs` class via the `--master-key` flag in the CLI. If `ubifs.master_key` is `None`, the system defaults to decoding raw names as standard UTF-8 strings [ubireader/ubifs/decrypt.py:78-82]().

### Nonce Lookup
Every encrypted inode contains an extended attribute named `c` (defined by `UBIFS_XATTR_NAME_ENCRYPTION_CONTEXT`) [ubireader/ubifs/defines.py:3-3]().
The function `lookup_inode_nonce()` performs the following:
1. Locates the `xent` (extended attribute entry) associated with the inode [ubireader/ubifs/decrypt.py:18-21]().
2. Identifies the entry matching the encryption context name [ubireader/ubifs/decrypt.py:22-22]().
3. Retrieves the data from the corresponding xattr inode, extracting the last 16 bytes as the nonce [ubireader/ubifs/decrypt.py:23-27]().

### Key Derivation
The `derive_key_from_nonce()` function implements the `fscrypt` v1 key derivation [ubireader/ubifs/decrypt.py:30-36]():
* **Algorithm:** AES-ECB.
* **Process:** The 16-byte nonce is used as the AES key to encrypt the master key.
* **Output:** The resulting ciphertext serves as the derived key for that specific inode.

**Sources:** [ubireader/ubifs/decrypt.py:16-36](), [ubireader/ubifs/defines.py:3-3]()

## Decryption Algorithms

### Filename Decryption (AES-CBC with CTS)
Filenames are encrypted using AES-CBC with Cipher Text Stealing (CTS) to handle variable-length names without significant padding overhead.

* **Function:** `filename_decrypt(key, ciphertext)` [ubireader/ubifs/decrypt.py:39-66]().
* **Implementation Detail:** Since the `cryptography` library does not natively support AES-CTS, `ubi_reader` manually implements the ciphertext stealing step:
    1. If the ciphertext is larger than the AES block size (16 bytes), it calculates the required padding [ubireader/ubifs/decrypt.py:42-44]().
    2. It performs a partial decryption and block swap to reconstruct the CTS structure [ubireader/ubifs/decrypt.py:46-56]().
    3. It then applies standard AES-CBC decryption using a NULL IV [ubireader/ubifs/decrypt.py:59-65]().

### Data Block Decryption (AES-XTS)
File contents (data nodes) are encrypted using AES-XTS.
* **Function:** `datablock_decrypt(block_key, block_iv, block_data)` [ubireader/ubifs/decrypt.py:69-74]().
* **Parameters:** It requires the derived block key and a block-specific IV (tweak), typically based on the block index.

**Sources:** [ubireader/ubifs/decrypt.py:39-74]()

## Metadata Decryption Pipeline

The decryption logic is integrated into the UBIFS walking and extraction process through two primary entry points.

### Filename Resolution
The `decrypt_filenames()` function iterates through all collected inodes. If a master key is present, it resolves the `nonce` for each directory and decrypts the `dent.raw_name` of every directory entry (`dent`) within that inode, updating the `dent.name` attribute [ubireader/ubifs/decrypt.py:77-92]().

### Symlink Resolution
Symlink targets are stored in the data portion of the inode.
* **Function:** `decrypt_symlink_target()` [ubireader/ubifs/decrypt.py:97-109]().
* **Logic:** It strips the fscrypt-specific header (the first two bytes `0x10 0x00`) and the trailing null byte from `ino.data` before passing the remaining ciphertext to `filename_decrypt()` [ubireader/ubifs/decrypt.py:106-108]().

**Title: Metadata Decryption Entities**
```mermaid
classDiagram
    class Ubifs {
        +bytes master_key
    }
    class Inode {
        +dict xent
        +list dent
        +ino_node ino
    }
    class dent_node {
        +bytes raw_name
        +str name
    }
    class decrypt_functions {
        <<module>>
        +decrypt_filenames(ubifs, inodes)
        +decrypt_symlink_target(ubifs, inodes, dent_node)
        +lookup_inode_nonce(inodes, inode)
    }

    Ubifs --> decrypt_functions : provides key
    Inode --> decrypt_functions : provides nonce/data
    decrypt_functions --> dent_node : updates name
```
**Sources:** [ubireader/ubifs/decrypt.py:77-109](), [ubireader/ubifs/walk.py:12-12]()

## Summary of fscrypt v1 Support

| Feature | Implementation | Algorithm |
| :--- | :--- | :--- |
| **Key Derivation** | `derive_key_from_nonce` | AES-ECB(nonce, master_key) |
| **Filenames** | `filename_decrypt` | AES-CBC-CTS (Manual CTS) |
| **Symlinks** | `decrypt_symlink_target` | AES-CBC-CTS (Header stripped) |
| **Data Blocks** | `datablock_decrypt` | AES-XTS |
| **Context Storage** | `UBIFS_XATTR_NAME_ENCRYPTION_CONTEXT` | Inode Extended Attribute 'c' |

**Sources:** [ubireader/ubifs/decrypt.py:1-110](), [ubireader/ubifs/defines.py:3-3]()

---

# Page: Display and Diagnostic Utilities

# Display and Diagnostic Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/defines.py](ubireader/ubi/defines.py)
- [ubireader/ubi/display.py](ubireader/ubi/display.py)
- [ubireader/ubi/volume.py](ubireader/ubi/volume.py)
- [ubireader/ubifs/display.py](ubireader/ubifs/display.py)

</details>



The `ubi_reader` toolkit provides a comprehensive set of display modules designed to translate raw binary structures into human-readable diagnostic information. These utilities are divided into two primary layers: the **UBI layer**, which focuses on physical and logical block management, and the **UBIFS layer**, which details the filesystem's internal B-tree nodes and metadata.

These formatting functions are primarily utilized by the `ubireader_display_info` and `ubireader_display_blocks` CLI tools to provide deep visibility into corrupted or healthy images.

### System Visualization: Display Logic Flow

The following diagram illustrates how the display utilities bridge the gap between the raw data entities and the formatted diagnostic output.

**Display Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physical Block Info"]
        B["Volume Metadata"]
        C["Filesystem Nodes"]
    end

    subgraph "Code Entity Space (ubireader/)"
        direction LR
        D["ubi/display.py: block()"]
        E["ubi/display.py: vol_rec()"]
        F["ubifs/display.py: common_hdr()"]
        G["ubifs/display.py: sb_node()"]
    end

    A --> D
    B --> E
    C --> F
    C --> G

    D --> H["CLI: ubireader_display_blocks"]
    E --> I["CLI: ubireader_display_info"]
    F --> I
    G --> I
```
Sources: [ubireader/ubi/display.py:73-104](), [ubireader/ubifs/display.py:35-75]()

---

## UBI Display Functions

The UBI display module in `ubireader/ubi/display.py` is responsible for rendering the structure of the Unsorted Block Images layer. It handles the formatting of headers that define the physical layout of the flash media.

Key capabilities include:
*   **Block Metadata**: Detailed output of Erase Counter (EC) and Volume Identifier (VID) headers via `ec_hdr()` and `vid_hdr()` [ubireader/ubi/display.py:107-142]().
*   **Volume Records**: Formatting of `vtbl_recs` (Volume Table Records) which define volume names, types (static vs dynamic), and alignment [ubireader/ubi/display.py:145-170]().
*   **Image Summaries**: High-level overview of PEB (Physical Erase Block) ranges and image sequence numbers [ubireader/ubi/display.py:47-54]().

For a detailed breakdown of UBI formatting and header decoding, see **[UBI Display Functions](#5.1)**.

### UBI Display Architecture
```mermaid
classDiagram
    class UBIDisplay {
        +ubi(ubi_obj)
        +image(image_obj)
        +volume(volume_obj)
        +block(block_obj)
    }
    class HeaderFormatters {
        +ec_hdr(ec_hdr_obj)
        +vid_hdr(vid_hdr_obj)
        +vol_rec(vtbl_rec_obj)
    }
    UBIDisplay ..> HeaderFormatters : uses
```
Sources: [ubireader/ubi/display.py:32-170]()

---

## UBIFS Display Functions

The UBIFS display module in `ubireader/ubifs/display.py` provides diagnostics for the filesystem layer. Since UBIFS is a wandering tree filesystem, these functions are critical for verifying the integrity of the B-tree nodes.

Key capabilities include:
*   **Node Formatting**: Specific formatters for every UBIFS node type, including `sb_node` (Superblock), `mst_node` (Master), `ino_node` (Inode), and `dent_node` (Directory Entry) [ubireader/ubifs/display.py:50-164]().
*   **Flag Decoding**: Translation of bitwise flags into human-readable strings using `PRINT_UBIFS_FLGS` and `PRINT_UBIFS_MST` constants [ubireader/ubifs/display.py:62-71, 88-97]().
*   **Error Reporting**: Automated inclusion of CRC errors or validation failures discovered during parsing [ubireader/ubifs/display.py:39-45]().

For technical details on how filesystem nodes are rendered and flag values are decoded, see **[UBIFS Display Functions](#5.2)**.

Sources: [ubireader/ubifs/display.py:22-22](), [ubireader/ubifs/display.py:78-100]()

---

## Diagnostic Utility Integration

The display modules are integrated directly into the core object models. For instance, the `ubi.volume.description` class provides a `display()` method that acts as a wrapper for the formatting logic in the display module [ubireader/ubi/volume.py:92-93]().

### Metadata Mapping Table

| Structure | Formatter Function | Source File |
| :--- | :--- | :--- |
| **EC Header** | `ec_hdr()` | `ubireader/ubi/display.py` |
| **VID Header** | `vid_hdr()` | `ubireader/ubi/display.py` |
| **Volume Record** | `vol_rec()` | `ubireader/ubi/display.py` |
| **Superblock Node** | `sb_node()` | `ubireader/ubifs/display.py` |
| **Master Node** | `mst_node()` | `ubireader/ubifs/display.py` |
| **Inode Node** | `ino_node()` | `ubireader/ubifs/display.py` |

Sources: [ubireader/ubi/display.py:107-170](), [ubireader/ubifs/display.py:50-164](), [ubireader/ubi/volume.py:92-93]()

---

# Page: UBI Display Functions

# UBI Display Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubi/defines.py](ubireader/ubi/defines.py)
- [ubireader/ubi/display.py](ubireader/ubi/display.py)
- [ubireader/ubi/volume.py](ubireader/ubi/volume.py)

</details>



The `ubireader/ubi/display.py` module provides a suite of formatting functions designed to convert complex UBI data structures into human-readable string representations. These functions are primarily utilized by the `ubireader_display_info` and `ubireader_display_blocks` CLI utilities to render metadata regarding physical blocks, logical volumes, and image hierarchies.

## Overview of Display Logic

The display module follows a functional pattern where each UBI structure (Image, Volume, Block, Headers) has a corresponding formatting function. These functions handle indentation (via the `tab` parameter) and decode raw field values (such as CRC hex strings or flag enumerations) into descriptive labels using constants defined in `ubireader/ubi/defines.py`.

### Core Formatting Functions

| Function | Input Type | Description |
| :--- | :--- | :--- |
| `ubi()` | `Ubi` | Formats global UBI image metadata including LEB/PEB sizes and block counts. |
| `image()` | `Image` | Formats UBI Image sequence numbers, volume names, and PEB ranges. |
| `volume()` | `Volume` | Renders Volume ID, Name, and its associated Volume Table Record. |
| `block()` | `Block` | Detailed breakdown of a PEB, including EC and VID headers. |
| `ec_hdr()` | `EcHdr` | Iterates through Erase Counter header fields and formats CRCs. |
| `vid_hdr()` | `VidHdr` | Decodes Volume Identifier header fields, including `vol_type` and `compat` flags. |
| `vol_rec()` | `VtblRec` | Formats Volume Table Records, handling `autoresize` flags and name decoding. |

Sources: [ubireader/ubi/display.py:32-171]()

## Data Flow and Integration

The display functions act as the "View" layer for the UBI subsystem. They are typically called by the `display()` method of the core UBI objects, which passes `self` to the appropriate module function.

### System Entity Mapping

The following diagram illustrates how the natural language concepts of UBI structures map to specific code entities and their display counterparts.

**Display Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UBI Image Metadata"]
        B["Physical Erase Block (PEB)"]
        C["Logical Volume"]
    end

    subgraph "Code Entity Space"
        A1["ubireader.ubi.ubi"]
        B1["ubireader.ubi.block.description"]
        C1["ubireader.ubi.volume.description"]
        
        D1["ubireader.ubi.display.ubi()"]
        E1["ubireader.ubi.display.block()"]
        F1["ubireader.ubi.display.volume()"]
    end

    A --- A1
    B --- B1
    C --- C1

    A1 --> D1
    B1 --> E1
    C1 --> F1
```
Sources: [ubireader/ubi/display.py:32-70](), [ubireader/ubi/volume.py:92-93]()

## Detailed Implementation Details

### Header and Record Decoding
The functions `vid_hdr()` and `vol_rec()` perform significant data transformation to make raw binary values readable:

*   **CRC Formatting**: `hdr_crc` and `crc` fields are converted to hexadecimal strings using `hex()` [ubireader/ubi/display.py:114](), [ubireader/ubi/display.py:127](), [ubireader/ubi/display.py:152]().
*   **Flag Mapping**: 
    *   `vol_type` is mapped using `PRINT_VOL_TYPE_LIST` (e.g., `1` becomes `dynamic`) [ubireader/ubi/display.py:136-137]().
    *   `compat` flags are mapped using `PRINT_COMPAT_LIST` (e.g., `Delete`, `Read Only`) [ubireader/ubi/display.py:130-131]().
    *   `flags` in volume records are checked against `UBI_VTBL_AUTORESIZE_FLG` to display `autoresize` [ubireader/ubi/display.py:160-161]().
*   **String Sanitization**: Volume names are stripped of null bytes and decoded from UTF-8 [ubireader/ubi/display.py:163-164]().

### Block Metadata Rendering
The `block()` function provides a hierarchical view of a physical block. It conditionally renders headers based on their validity and global settings.

**Block Display Logic Flow**
```mermaid
graph TD
    START["block(block_obj)"] --> BASE["Format Block Info (PEB #, LEB #, Offset)"]
    BASE --> EC_CHK{"EC Header Valid?"}
    EC_CHK -- "Yes / Ignore Errors" --> EC_VAL["ec_hdr(block.ec_hdr)"]
    EC_CHK -- "No" --> VID_CHK{"VID Header Valid?"}
    EC_VAL --> VID_CHK
    VID_CHK -- "Yes / Ignore Errors" --> VID_VAL["vid_hdr(block.vid_hdr)"]
    VID_CHK -- "No" --> VTBL_CHK{"Has VTBL Records?"}
    VID_VAL --> VTBL_CHK
    VTBL_CHK -- "Yes" --> VTBL_VAL["Loop: vol_rec(rec)"]
    VTBL_CHK -- "No" --> END["Return Formatted Buffer"]
    VTBL_VAL --> END
```
Sources: [ubireader/ubi/display.py:73-104](), [ubireader/ubi/defines.py:107-116]()

### Error Handling in Display
The display module respects `settings.ignore_block_header_errors`. If a header contains errors (e.g., CRC mismatch), it will only be rendered if this setting is enabled [ubireader/ubi/display.py:84](), [ubireader/ubi/display.py:90](). This prevents the display output from being cluttered with invalid data during standard info dumps while allowing for deep forensics when needed.

Sources: [ubireader/ubi/display.py:84-94](), [ubireader/settings.py]()

---

# Page: UBIFS Display Functions

# UBIFS Display Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ubireader/ubifs/display.py](ubireader/ubifs/display.py)

</details>



The `ubireader/ubifs/display.py` module provides a suite of formatting functions designed to convert internal UBIFS node objects and filesystem metadata into human-readable string representations. These functions are primarily utilized by the `ubireader_display_info` and `ubireader_display_blocks` CLI utilities to provide diagnostic output for UBIFS images.

## Overview of Display Logic

The display module follows a consistent pattern: each function accepts a specific node or object type, an optional indentation string (`tab`), and returns a formatted string buffer. It iterates through the attributes of the passed object, applying specific formatting rules for complex types like bitwise flags, CRCs, and error lists.

### Entity Mapping: Logic to Code

The following diagram illustrates how the display functions in `ubireader/ubifs/display.py` map to the node definitions found in the UBIFS layer.

**Display Function Mapping**
```mermaid
graph TD
    subgraph "Display Functions (ubireader/ubifs/display.py)"
        f_ubifs["ubifs()"]
        f_chdr["common_hdr()"]
        f_sb["sb_node()"]
        f_mst["mst_node()"]
        f_dent["dent_node()"]
        f_data["data_node()"]
        f_idx["idx_node()"]
        f_ino["ino_node()"]
    end

    subgraph "Code Entities (ubireader/ubifs/nodes.py)"
        n_ubifs["ubifs class"]
        n_chdr["common_hdr class"]
        n_sb["sb_node class"]
        n_mst["mst_node class"]
        n_dent["dent_node class"]
        n_data["data_node class"]
        n_idx["idx_node class"]
        n_ino["ino_node class"]
    end

    f_ubifs --> n_ubifs
    f_chdr --> n_chdr
    f_sb --> n_sb
    f_mst --> n_mst
    f_dent --> n_dent
    f_data --> n_data
    f_idx --> n_idx
    f_ino --> n_ino
```
**Sources:** [ubireader/ubifs/display.py:28-178](), [ubireader/ubifs/display.py:24-26]()

## Core Formatting Functions

### Filesystem Metadata
The `ubifs()` function provides a high-level summary of the UBIFS image, displaying the Minimum I/O size and the Logical Erase Block (LEB) size [ubireader/ubifs/display.py:28-33]().

### Node Headers and Common Structures
*   **`common_hdr()`**: Formats the UBIFS common header found at the start of every node. It specifically handles the `crc` field by formatting it as a hex value and joins any detected `errors` into a comma-separated string [ubireader/ubifs/display.py:35-48]().
*   **`branch()`**: Formats B-tree branch structures used within index nodes to point to child nodes [ubireader/ubifs/display.py:167-178]().

### Specialized Node Formatting
| Function | Targeted Node | Special Handling |
| :--- | :--- | :--- |
| `sb_node()` | Superblock Node | Decodes bitwise flags using `PRINT_UBIFS_FLGS` [ubireader/ubifs/display.py:50-75](). |
| `mst_node()` | Master Node | Decodes bitwise flags using `PRINT_UBIFS_MST` [ubireader/ubifs/display.py:78-100](). |
| `dent_node()` | Directory Entry | Formats file names and target inode numbers [ubireader/ubifs/display.py:111-122](). |
| `data_node()` | Data Node | Excludes the raw `data` buffer from output to keep logs clean [ubireader/ubifs/display.py:125-136](). |
| `ino_node()` | Inode Node | Displays file permissions, sizes, and timestamps [ubireader/ubifs/display.py:153-164](). |
| `idx_node()` | Index Node | Displays index tree levels and child counts [ubireader/ubifs/display.py:139-150](). |

**Sources:** [ubireader/ubifs/display.py:50-178]()

## Flag Decoding and Constants

UBIFS uses bitmasks for various status and configuration flags in the Superblock and Master nodes. The display module imports lookup tables to translate these integers into human-readable strings.

### Decoding Logic Flow
The following diagram shows how the `sb_node()` and `mst_node()` functions interact with the definitions in `defines.py` to resolve flags.

**Flag Resolution Pipeline**
```mermaid
graph LR
    subgraph "defines.py"
        D_FLGS["PRINT_UBIFS_FLGS"]
        D_MST["PRINT_UBIFS_MST"]
    end

    subgraph "display.py"
        f_sb["sb_node()"]
        f_mst["mst_node()"]
    end

    f_sb -- "Iterates & Bitwise AND" --> D_FLGS
    f_mst -- "Iterates & Bitwise AND" --> D_MST
    
    D_FLGS --> R_SB["Comma-separated string (e.g., 'BIG_ENDIAN, SPACE_FIXUP')"]
    D_MST --> R_MST["Comma-separated string (e.g., 'RO_DEBUG')"]
```

*   **`PRINT_UBIFS_FLGS`**: Used by `sb_node()` to decode filesystem-wide flags such as `UBIFS_FLG_BIG_ENDIAN` or `UBIFS_FLG_SPACE_FIXUP` [ubireader/ubifs/display.py:62-71]().
*   **`PRINT_UBIFS_MST`**: Used by `mst_node()` to decode master node state flags [ubireader/ubifs/display.py:88-97]().

**Sources:** [ubireader/ubifs/display.py:22](), [ubireader/ubifs/display.py:62-71](), [ubireader/ubifs/display.py:88-97]()

## Implementation Details

### Data Flow for Errors
Every node formatting function checks for an `errors` key. If present, it assumes the value is a list of strings (populated during the parsing or CRC validation phase) and joins them for display [ubireader/ubifs/display.py:44-45](), [ubireader/ubifs/display.py:58-59]().

### Attribute Filtering
To prevent cluttered output, certain attributes are explicitly skipped during iteration:
*   `display`: Skipped in all functions as it often contains a reference to the display function itself [ubireader/ubifs/display.py:40-41]().
*   `data`: Skipped in `data_node()` to avoid printing raw binary payloads to the console [ubireader/ubifs/display.py:130-131]().

**Sources:** [ubireader/ubifs/display.py:40-41](), [ubireader/ubifs/display.py:130-131]()

---

# Page: CI/CD and Project Infrastructure

# CI/CD and Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)

</details>



This section covers the automated workflows, build configuration, and packaging standards that maintain the `ubi_reader` codebase. The project uses **Poetry** for dependency management and **GitHub Actions** for continuous integration and delivery.

### Infrastructure Overview

The infrastructure ensures that `ubi_reader` remains compatible with modern Python environments (>= 3.10) and provides a seamless installation experience via PyPI.

#### System-to-Code Map: Infrastructure Entities

The following diagram maps high-level infrastructure concepts to the specific files and configurations in the repository.

| Infrastructure Concept | Code Entity / File Path |
| :--- | :--- |
| **Package Metadata** | `[pyproject.toml:1-8]()` |
| **CLI Entry Points** | `[pyproject.toml:37-43]()` |
| **Build Backend** | `poetry.core.masonry.api` `[pyproject.toml:17-17]()` |
| **Automation Triggers** | `.github/workflows/` |
| **Type Compliance** | `ubireader/py.typed` |

#### Infrastructure Interaction Flow

This diagram illustrates how the build system and CI workflows interact to move code from the repository to the end-user.

```mermaid
graph TD
    subgraph "Local Development"
        A["pyproject.toml"] --> B["Poetry Lock"]
        B --> C["Local Environment"]
    end

    subgraph "GitHub Actions CI/CD"
        D["check-mergeable.yml"] -- "Validates" --> E["Pull Request"]
        F["release.yml"] -- "Triggered by" --> G["GitHub Release Tag"]
        G --> H["Poetry Build/Publish"]
    end

    subgraph "Distribution"
        H --> I["PyPI"]
        I --> J["pip install ubi-reader"]
    end

    A -- "Defines Dependencies" --> H
    A -- "Defines Scripts" --> J
```
**Sources:** `[.github/workflows/check-mergeable.yml:1-34]()`, `[.github/workflows/release.yml:1-28]()`, `[pyproject.toml:1-44]()`.

---

### Build System and Packaging

The project utilizes `pyproject.toml` as the single source of truth for build requirements and metadata. It specifies **Poetry** as the build backend `[pyproject.toml:15-17]()`.

Key components of the build system include:
*   **Dependency Management**: Strict versioning for core libraries like `lzallright` and `cryptography` `[pyproject.toml:10-14]()`.
*   **Console Scripts**: Mapping of CLI commands (e.g., `ubireader_extract_files`) to their respective entry point functions in the `ubireader.scripts` package `[pyproject.toml:37-43]()`.
*   **Type Hinting**: Inclusion of a `py.typed` marker (PEP 561) to signal to type checkers that the package provides inline type hints.

For details, see [Build System and Packaging](#6.1).

**Sources:** `[pyproject.toml:1-44]()`.

---

### GitHub Actions Workflows

Automated workflows are defined in the `.github/workflows/` directory to enforce code quality and automate the release process.

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| **Check Branch Status** | `pull_request` | Ensures a linear git history and verifies that the PR is rebased on the target branch `[.github/workflows/check-mergeable.yml:1-34]()`. |
| **PyPI Release** | `release (created)` | Automatically builds the wheel and source distribution using Poetry and publishes them to PyPI using a secure token `[.github/workflows/release.yml:1-28]()`. |

The release workflow specifically targets **Ubuntu 24.04** and uses **Python 3.10** for the build environment `[.github/workflows/release.yml:9-16]()`.

For details, see [GitHub Actions Workflows](#6.2).

**Sources:** `[.github/workflows/check-mergeable.yml:1-34]()`, `[.github/workflows/release.yml:1-28]()`.

---

### Testing and Linting Configuration

The project infrastructure includes pre-configured settings for several quality assurance tools:
*   **Pytest**: Configured with `pytest-cov` to enforce a 90% code coverage threshold and ignore build artifacts `[pyproject.toml:19-28]()`.
*   **Vulture**: Paths defined for dead code detection in both the library and script directories `[pyproject.toml:30-32]()`.
*   **Pyright**: Configured to exclude build directories for static type analysis `[pyproject.toml:34-35]()`.

**Sources:** `[pyproject.toml:19-35]()`.

---

# Page: Build System and Packaging

# Build System and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [ubireader/ubifs/defines.py](ubireader/ubifs/defines.py)

</details>



This page details the configuration and infrastructure used to build, package, and distribute `ubi_reader`. The project utilizes **Poetry** as its build system and dependency manager, ensuring consistent environments and streamlined distribution to PyPI.

## Dependency Management

The project's requirements are divided into runtime dependencies, necessary for the extraction and analysis of UBI/UBIFS images, and development dependencies used for testing and code quality.

### Runtime Dependencies
`ubi_reader` relies on two primary external libraries to handle specialized data processing:
*   **`lzallright`**: Used for decompressing UBIFS data nodes. It provides the necessary LZO compression support required by the UBIFS specification [pyproject.toml:12-12]().
*   **`cryptography`**: Essential for the `fscrypt` implementation. It provides the AES-CBC-CTS and AES-XTS primitives required to decrypt filenames and data blocks when a master key is provided [pyproject.toml:13-13]().

### Development and Build Infrastructure
The build process is managed by `poetry-core` [pyproject.toml:16-17](). Static analysis and testing tools are configured directly within the project metadata:
*   **Pytest**: Configured to run with coverage reporting for both the `ubi_reader` source and the `tests` directory, enforcing a 90% branch coverage threshold [pyproject.toml:19-20]().
*   **Vulture**: Used for dead code detection across the `ubireader/` and `scripts/` directories [pyproject.toml:30-31]().
*   **Pyright**: Configured for static type checking, excluding the `build` directory [pyproject.toml:34-35]().

**Sources:** [pyproject.toml:1-36](), [poetry.lock:1-60]()

## Console Script Entry Points

The `ubi-reader` package exposes six command-line utilities. These are defined in the `[tool.poetry.scripts]` section of `pyproject.toml` and map directly to specific module entry points within the `ubireader/scripts/` directory.

### Mapping of CLI Commands to Code Entities

| CLI Command | Source Module | Function | Purpose |
| :--- | :--- | :--- | :--- |
| `ubireader_display_blocks` | `ubireader.scripts.ubireader_display_blocks` | `main` | Displays detailed UBI block metadata and headers. |
| `ubireader_display_info` | `ubireader.scripts.ubireader_display_info` | `main` | Shows high-level UBI image and volume information. |
| `ubireader_extract_files` | `ubireader.scripts.ubireader_extract_files` | `main` | Extracts the full filesystem contents from UBIFS volumes. |
| `ubireader_extract_images` | `ubireader.scripts.ubireader_extract_images` | `main` | Extracts UBI volumes into separate image files. |
| `ubireader_list_files` | `ubireader.scripts.ubireader_list_files` | `main` | Lists files and directories within a UBIFS volume. |
| `ubireader_utils_info` | `ubireader.scripts.ubireader_utils_info` | `main` | Provides diagnostic info using the `utils.py` heuristic logic. |

### Entry Point Data Flow
The following diagram illustrates how the build system bridges the user's terminal command to the internal Python logic.

**CLI to Script Module Mapping**
```mermaid
graph TD
    subgraph "Terminal / Shell Space"
        CMD1["ubireader_extract_files"]
        CMD2["ubireader_display_info"]
        CMD3["ubireader_list_files"]
    end

    subgraph "pyproject.toml [tool.poetry.scripts]"
        SPEC1["'ubireader_extract_files' = 'ubireader.scripts.ubireader_extract_files:main'"]
        SPEC2["'ubireader_display_info' = 'ubireader.scripts.ubireader_display_info:main'"]
        SPEC3["'ubireader_list_files' = 'ubireader.scripts.ubireader_list_files:main'"]
    end

    subgraph "Code Entity Space (ubireader/scripts/)"
        MOD1["ubireader_extract_files.py"]
        MOD2["ubireader_display_info.py"]
        MOD3["ubireader_list_files.py"]
        FUNC1["main()"]
        FUNC2["main()"]
        FUNC3["main()"]
    end

    CMD1 --> SPEC1
    CMD2 --> SPEC2
    CMD3 --> SPEC3

    SPEC1 --> MOD1
    SPEC2 --> MOD2
    SPEC3 --> MOD3

    MOD1 --> FUNC1
    MOD2 --> FUNC2
    MOD3 --> FUNC3
```

**Sources:** [pyproject.toml:37-44]()

## Build Configuration and Metadata

The package metadata defines the identity and licensing of the tool.

*   **Package Name**: `ubi-reader` [pyproject.toml:2-2]()
*   **Version**: `0.8.13` [pyproject.toml:3-3]()
*   **License**: GNU GPL [pyproject.toml:6-6]()
*   **Python Requirement**: `python = ">=3.10"` [pyproject.toml:11-11]()

### Package Structure
The build system is configured to include the `ubireader` directory as the primary package [pyproject.toml:8-8](). This directory contains the core logic for both the UBI and UBIFS layers, as well as the script modules referenced by the entry points.

**Relationship between Build Metadata and Filesystem**
```mermaid
graph LR
    subgraph "Build Metadata (pyproject.toml)"
        NAME["name = 'ubi-reader'"]
        PACK["packages = [{include = 'ubireader'}]"]
    end

    subgraph "Source Tree"
        ROOT["/ (Project Root)"]
        DIR_UBI["ubireader/"]
        DIR_SCRIPTS["ubireader/scripts/"]
        DIR_UBIFS["ubireader/ubifs/"]
        DIR_UBI_CORE["ubireader/ubi/"]
    end

    PACK --> DIR_UBI
    DIR_UBI --> DIR_SCRIPTS
    DIR_UBI --> DIR_UBIFS
    DIR_UBI --> DIR_UBI_CORE
```

**Sources:** [pyproject.toml:1-17]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check-mergeable.yml](.github/workflows/check-mergeable.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



The `ubi_reader` project utilizes GitHub Actions to automate the software development lifecycle, specifically focusing on release automation and maintaining a clean, linear commit history. These workflows ensure that every release is consistently built and published to PyPI and that pull requests adhere to project branching standards.

## Automated Release Workflow (`release.yml`)

The `release.yml` workflow automates the process of building the package and publishing it to the Python Package Index (PyPI). This ensures that the version available to users via `pip` is always synchronized with the official GitHub releases.

### Trigger and Environment
The workflow is triggered exclusively when a new GitHub Release is **created** [ .github/workflows/release.yml:4-5](). It executes on the `ubuntu-24.04` runner environment [ .github/workflows/release.yml:9]().

### Execution Steps
1.  **Python Setup**: Initializes Python 3.10 using the `actions/setup-python` action [ .github/workflows/release.yml:14-16]().
2.  **Tooling Installation**: Upgrades `pip` and installs `poetry`, which is the primary build system used by the project [ .github/workflows/release.yml:19]().
3.  **Source Checkout**: Clones the repository using `actions/checkout@v4` [ .github/workflows/release.yml:23]().
4.  **Publishing**: Executes `poetry publish --build` [ .github/workflows/release.yml:25](). This command performs two tasks:
    *   Builds the source distribution and wheel files.
    *   Uploads the artifacts to PyPI using the `POETRY_PYPI_TOKEN_PYPI` secret [ .github/workflows/release.yml:27]().

### Release Data Flow
The following diagram illustrates the transition from a GitHub Release event to a live PyPI package.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "GitHub Environment"
        A["Release Created Event"] --> B["release.yml Workflow"]
        B --> C["Setup Python 3.10"]
        C --> D["pip install poetry"]
        D --> E["Checkout Source"]
    end

    subgraph "Build & Auth Space"
        E --> F["poetry publish --build"]
        G[("Secret: POETRY_PYPI_TOKEN_PYPI")] -.-> F
    end

    subgraph "External Registry"
        F --> H["PyPI (Python Package Index)"]
    end
```
Sources: [ .github/workflows/release.yml:1-28]()

---

## Merge Gate Checks (`check-mergeable.yml`)

The `check-mergeable.yml` workflow acts as a CI gatekeeper for Pull Requests. Its primary purpose is to enforce a **linear history** by ensuring that all PR branches are properly rebased against their target base branch and do not contain merge commits.

### Trigger and Configuration
The workflow triggers on any `pull_request` event targeting any branch [ .github/workflows/check-mergeable.yml:4-6](). It runs on `ubuntu-latest` [ .github/workflows/check-mergeable.yml:11]().

### Linear History Enforcement Logic
The workflow performs a manual rebase check rather than relying on standard GitHub mergeability flags.

1.  **Head Checkout**: It checks out the specific SHA of the PR head [ .github/workflows/check-mergeable.yml:16](). It sets `fetch-depth: "0"` to ensure the full history is available for comparison [ .github/workflows/check-mergeable.yml:17]().
2.  **Rebase Simulation**:
    *   Fetches the base branch (e.g., `master`) [ .github/workflows/check-mergeable.yml:22]().
    *   Records the current PR Head SHA [ .github/workflows/check-mergeable.yml:23]().
    *   Attempts a `git rebase FETCH_HEAD` [ .github/workflows/check-mergeable.yml:24]().
3.  **Verification**:
    *   Compares the SHA after the rebase (`REBASED_SHA`) with the original SHA (`PR_HEAD_SHA`) [ .github/workflows/check-mergeable.yml:29]().
    *   If the SHAs differ, it indicates the branch was not fast-forwardable or contained merge commits, causing the check to fail [ .github/workflows/check-mergeable.yml:30-33]().
    *   It uses `git range-diff` to provide diagnostic output regarding the differences between the PR and the rebased version [ .github/workflows/check-mergeable.yml:28]().

### Merge Gate Logic Mapping
This diagram maps the CLI commands used in the workflow to the logical validation of the PR state.

**Linear History Validation Logic**
```mermaid
graph TD
    subgraph "Git CLI Operations"
        OP1["git fetch origin $GITHUB_BASE_REF"]
        OP2["git rev-parse HEAD (PR_HEAD_SHA)"]
        OP3["git rebase FETCH_HEAD"]
        OP4["git rev-parse HEAD (REBASED_SHA)"]
    end

    subgraph "Validation Logic"
        V1{"Is REBASED_SHA == PR_HEAD_SHA?"}
        V2["Exit 0 (Success)"]
        V3["Exit 1 (Failure)"]
    end

    OP1 --> OP2
    OP2 --> OP3
    OP3 --> OP4
    OP4 --> V1
    V1 -- "Yes" --> V2
    V1 -- "No" --> V3
```
Sources: [ .github/workflows/check-mergeable.yml:1-34]()

## Summary of Secrets and Environment Variables

| Workflow | Secret/Env Variable | Purpose |
| :--- | :--- | :--- |
| `release.yml` | `POETRY_PYPI_TOKEN_PYPI` | Authentication token for uploading to PyPI [ .github/workflows/release.yml:27](). |
| `check-mergeable.yml` | `$GITHUB_ACTOR` | Used to configure local git user name for the rebase simulation [ .github/workflows/check-mergeable.yml:20](). |
| `check-mergeable.yml` | `$GITHUB_BASE_REF` | Identifies the target branch of the PR to rebase against [ .github/workflows/check-mergeable.yml:22](). |

Sources: [ .github/workflows/release.yml:27](), [ .github/workflows/check-mergeable.yml:20-22]()

---

# Page: Glossary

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