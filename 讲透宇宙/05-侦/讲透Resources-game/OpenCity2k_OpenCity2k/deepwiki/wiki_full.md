# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)

</details>



## Purpose and Scope
OpenCity2k is a free and open-source re-implementation of the classic city-building game *SimCity 2000*. The core goal of the project is to provide a faithful recreation of the original game's simulation and rendering behavior, while introducing modern enhancements such as infinite cities, expanded graphical customization, additional network types, new buildings, history tracking, replays, and multiplayer support [README.md:1-2]. 

This page serves as a high-level parent guide to the project. For detailed setup guides, see [Getting Started](#1.1). For an in-depth tour of the codebase layout, see [Repository Map](#1.2).

Sources: `README.md:1-2`

---

## Project Goals and Architecture
The architecture of OpenCity2k is designed with a separation between simulation logic and client rendering to facilitate future multiplayer capabilities [README.md:8-11]. The system is split into two primary components:
- **Server**: Runs the core simulation loop and handles game state updates, implemented primarily in Python [README.md:8-9].
- **Client**: Manages the game engine, user interface, and communication with the server [README.md:10-11].

To achieve compatibility with original game assets, OpenCity2k includes parsing modules capable of reading native file formats such as `.sc2` city files, `.mif` tilesets, `.scn` scenarios, and data archives (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, `TEXT_USA.DAT`, `DATA_USA.DAT`) [README.md:13-25].

```mermaid
graph TD
    ClientEngine["ClientEngine (Panda3D/Kivy)"] -->|Communication| ServerSimulation["ServerSimulation (Python)"]
    ServerSimulation -->|Loads| Sc2Parser["sc2_parse.py:parse_city()"]
    ServerSimulation -->|Reads IFF| IffParser["sc2_iff_parse.py:parse_iff()"]
    ServerSimulation -->|Parses Assets| ImageParser["image_parse.py"]
    ServerSimulation -->|Extracts Tiles| TilesetParser["tileset_parse.py"]
```
*Figure 1: High-level architectural mapping of OpenCity2k components to core Python parsing modules.*

Sources: `README.md:8-15`, `README.md:28-45`

---

## Dependencies and Licensing
OpenCity2k is written for **Python 3.6+** and relies on the **Pillow** library for image manipulation and sprite rendering [README.md:16-19]. 

The project is licensed under the **GNU Affero General Public License v3 (AGPLv3)**, ensuring that modifications made to network-accessible server instances remain open-source for the community [README.md:80-81], [LICENSE.md:1-48].

```mermaid
graph LR
    OpenCity2kCode["OpenCity2k Codebase"] -->|Requires| PythonEnv["Python 3.6+"]
    OpenCity2kCode -->|Requires| PillowLib["Pillow (Image Processing)"]
    OpenCity2kCode -->|Licensed Under| AGPL["AGPLv3 LICENSE.md"]
```
*Figure 2: Dependency and licensing structure of OpenCity2k.*

Sources: `README.md:16-19`, `README.md:80-81`, `LICENSE.md:1-48`

---

## Repository Layout & Child Pages
The repository organizes core game libraries, command-line utilities, and parsing scripts into distinct directories. Detailed documentation for specific areas of the codebase is split into the following child pages:

- **[Getting Started](#1.1)**: Covers Python 3.6+/Pillow setup instructions, acquiring original game assets (`.sc2`, `.mif`, `LARGE.DAT`, `PAL_MSTR.BMP`), repository conventions, and `.gitignore` rules.
- **[Repository Map](#1.2)**: Provides a structural tour of core modules (`Data/`, `Data Parsing Scripts/`, `Examples & Utilities/`) and their interdependencies.

Sources: `README.md:27-75`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Data Parsing Scripts/text_usa_parse.py](Data Parsing Scripts/text_usa_parse.py)
- [README.md](README.md)
- [__init__.py](__init__.py)

</details>



## Purpose and Scope
This page outlines the foundational setup requirements for working with the OpenCity2k codebase. It covers Python environment configuration, the Pillow imaging dependency, obtaining and placing proprietary SimCity 2000 asset files (`.sc2`, `.mif`, `.DAT`, and palette bitmaps), and understanding repository conventions governed by `.gitignore` to prevent accidental commits of copyrighted binary assets.

Sources: [README.md:1-81](), [.gitignore:1-131]()

---

## 1. Environment and Dependencies
OpenCity2k requires a standard Python runtime environment along with image manipulation libraries to process original SimCity 2000 graphics.

* **Python Version**: Python 3.6 or higher is required to support modern built-in features used across core parsing modules (such as type hinting and `int.to_bytes()`).
* **Imaging Library**: `pillow` is required for handling bitmap data, palettes, and sprite rendering.

You can install dependencies via standard Python virtual environments (`venv`):
```bash
python3 -m venv venv
source venv/bin/activate
pip install pillow
```
Virtual environments and local caches are explicitly ignored by version control to keep the repository clean.

```mermaid
graph TD
    A["DeveloperEnvironment"] --> B["Python3.6Plus"]
    A --> C["PillowLibrary"]
    B --> D["sc2_iff_parse.py"]
    C --> D
    D --> E["AssetParsingWorkflow"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 1: Core runtime dependencies and parser integration.*

Sources: [README.md:16-19](), [.gitignore:84-91]()

---

## 2. Obtaining and Managing Original Game Assets
Because Electronic Arts still holds copyright on SimCity 2000 assets, OpenCity2k does not bundle original game files. Developers must source these files independently from an existing installation of SimCity 2000 (such as the Windows 95 or DOS versions) and place them in appropriate working directories.

### Required Asset Categories
* **City and Scenario Files**: `.sc2` (saved cities), `.scn` (scenarios). Handled by `sc2_iff_parse.py` and `sc2_parse.py`.
* **Sprite and Tileset Data**: `LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, and `.mif` files. Parsed via `tileset_parse.py` and `miff_parse.py`.
* **Palettes and UI Data**: `PAL_MSTR.BMP` (master palette for colour mapping and color cycling) and `TEXT_USA.DAT`/`IDX`, `DATA_USA.DAT`/`IDX` (in-game text and newspaper strings handled by `text_usa_parse.py`).

```mermaid
graph TD
    A["SimCity2kInstallation"] --> B["CityFiles_sc2_scn"]
    A --> C["SpriteDatabases_DAT_mif"]
    A --> D["SystemData_PAL_MSTR_TEXT"]
    B --> E["sc2_iff_parse.py"]
    C --> F["tileset_parse.py"]
    D --> G["text_usa_parse.py"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```
*Diagram 2: Asset ingestion mapping from raw binary files to extraction utility modules.*

Sources: [README.md:14-72](), [Data Parsing Scripts/text_usa_parse.py:11-44]()

---

## 3. Repository Conventions and Git Hygiene
The repository maintains strict separation between source code and proprietary binary assets. The `.gitignore` file contains comprehensive rules preventing raw game files from being committed.

### Ignored Asset Patterns
The `.gitignore` file explicitly masks binary formats to eliminate risk of accidental leakage:
* City and map structures: `*.sc2`, `*.SC2`, `*.SCN`, `*.MIF`
* Graphics and palettes: `*.bmp`, `*.PCX`, `*.png`, `*.gif`, `*.jpg`, `*.DAT`, `*.IDX`
* Audio and documents: `*.MID`, `*.WAV`, `*.WRI`

Always ensure your local asset working directories remain untracked by Git.

Sources: [.gitignore:112-131]()

---

## 4. Validating Your Setup
Once dependencies are installed and asset files are accessible locally, you can validate your setup by executing basic parsing utilities. For instance, testing text extraction from `TEXT_USA.DAT` using `text_usa_parse.py`:

```bash
python text_usa_parse.py -d /path/to/TEXT_USA.DAT -i /path/to/TEXT_USA.IDX
```

This script reads the index file via `parse_text_usa` [Data Parsing Scripts/text_usa_parse.py:11-44]() and slices the data segment array using `sc2_iff_parse.open_file` [Data Parsing Scripts/text_usa_parse.py:72](), confirming that Python, Pillow, and binary paths are correctly configured.

Sources: [README.md:48-52](), [Data Parsing Scripts/text_usa_parse.py:11-92]()

---

# Page: Repository Map

# Repository Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/README.md](Examples & Utilities/README.md)
- [README.md](README.md)

</details>



## Purpose and Scope
This document provides a comprehensive tour of the OpenCity2k codebase architecture, mapping out the core libraries, data directories (`Data/`), parsing scripts (`Data Parsing Scripts/`), and user utilities (`Examples & Utilities/`). It details how these components depend on one another to parse, simulate, manipulate, and render SimCity 2000 (`.sc2`, `.mif`, `.DAT`) assets.

Sources: `README.md:1-82`, `Examples & Utilities/README.md:1-74`

---

## Core Modules Architecture

The core parsing and runtime logic is distributed across several foundational Python modules. These libraries handle binary IFF container unwrapping, serialization, uncompressed game-state parsing, image decoding, and primitive data operations.

```mermaid
graph TD
    subgraph "Core Modules (Code Space)"
        utils["utils.py"] -->|Primitives| iff["sc2_iff_parse.py"]
        utils -->|Primitives| parse["sc2_parse.py"]
        utils -->|Primitives| img["image_parse.py"]
        iff -->|Raw Chunks| parse
        img -->|Sprites/Palettes| preview["city_preview.py"]
        tileset["tileset_parse.py"] -->|Tiles/Sprites| preview
        parse -->|City Object| report["city_report.py"]
        parse -->|City Object| minimaps["city_minimaps.py"]
        parse -->|City Object| tools["city_tools.py"]
    end
```
Sources: `README.md:27-46`, `Examples & Utilities/README.md:5-55`

### Module Breakdown
*   `sc2_iff_parse.py`: Provides low-level routines for validating and uncompressing IFF format structures (`FORM`/`SCDH`), handling Mac resource forks, extracting chunks, and performing RLE decompression [README.md:28-30].
*   `sc2_parse.py`: Implements top-level parsers that transform raw uncompressed IFF chunk streams into structured `City` objects and their associated sub-models [README.md:32-34].
*   `image_parse.py`: Decodes SimCity 2000 internal image row modes, parses `PAL_MSTR.BMP` master palette arrays, drives colour-cycling animations, and converts PICT structures to RGB [README.md:39-41].
*   `tileset_parse.py`: Extracts sprites and tile structures from game asset data files (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`) and `.mif` tilesets [README.md:43-45,67-72].
*   `utils.py`: Contains foundational binary parsing primitives, big-endian conversion helpers, cstring truncation routines, and bitstring manipulation tools [README.md:36-37].

Sources: `README.md:27-46`

---

## Asset Pipeline and Parsing Scripts

The repository relies on specialised parser scripts to ingest proprietary game assets (such as text databases, newspaper feeds, sprite graphics, and scenario tilesets) and bridge them into formats consumable by the rendering and simulation engines.

```mermaid
graph TD
    subgraph "Asset Pipeline (Code Space)"
        t_dat["TEXT_USA.DAT / .IDX"] -->|Parsed by| t_parse["text_usa_parse.py"]
        d_dat["DATA_USA.DAT / .IDX"] -->|Parsed by| d_parse["data_usa_parse.py"]
        d_parse -->|JSON Output| news["make_news.py"]
        sprites["LARGE.DAT / SMALLMED.DAT / SPECIAL.DAT"] -->|Processed by| s_parse["tileset_parse.py"]
        mif["MIFF Files (.mif)"] -->|Processed by| m_parse["miff_parse.py"]
    end
```
Sources: `README.md:48-72`, `Examples & Utilities/README.md:57-64`

### Pipeline Components
*   `text_usa_parse.py`: Extracts and decodes string tables from `TEXT_USA.DAT` using index offsets from `TEXT_USA.IDX` [README.md:48-51].
*   `data_usa_parse.py`: Ingests `DATA_USA.DAT` and `DATA_USA.IDX` to extract newspaper data and event strings, supporting JSON export for downstream generation [README.md:53-57].
*   `tileset_parse.py`: Processes master graphics containers (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`) to generate PNG assets or animated colour-cycled GIFs using `PAL_MSTR.BMP` [README.md:59-66].
*   `miff_parse.py`: Parses custom `.mif` tileset structures into discrete sprites with optional animation support [README.md:67-72].

Sources: `README.md:48-72`

---

## Examples & Utilities Directory Tour

The `Examples & Utilities/` directory houses command-line interface (CLI) tools that serve both as user-facing utilities for inspection, editing, and rendering, and as integration examples demonstrating how to consume the core libraries.

| Script Name | Primary Role | Key CLI Flags / Arguments |
| :--- | :--- | :--- |
| `city_report.py` | Prints structured summaries of `.sc2` city objects to `stdout`. | `-i` / `--input` [Examples & Utilities/README.md:5-8] |
| `city_preview.py` | Generates full-resolution isometric preview renderings of cities with sprite compositing and font overlays. | `-i`, `-o`, `-s` (sprites dir), `-t` (transparent), `--sign` [Examples & Utilities/README.md:9-17] |
| `city_minimaps.py` | Renders 128x128 structural, zone, network, and simulation metric minimaps. | `-i`, `-o`, `-p` (`PAL_MSTR.BMP`), `-d` (debug) [Examples & Utilities/README.md:19-25] |
| `city_tools.py` | Performs read-modify-write editing on `.sc2` files (money, pause state, mode switches). | `-i`, `-o`, `-m` (money), `-t` (terrain), `-p` (pause), `--fix-offset` [Examples & Utilities/README.md:48-55] |
| `make_news.py` | Generates newspaper articles from JSON dumps using dynamic token replacements. | `-i` (json), `-o`, `-s` (story ID), `-m` (mayor), `-c` (city), `-t` (sports team) [Examples & Utilities/README.md:57-64] |
| `scenario_tools.py` | Inspects, modifies, and authoritatively creates scenario files, handling PICT graphics and win conditions. | `-i`, `-o`, `-s` (save img), `-n` (new img), `-p` (palette), `-d` / `-t` (text), `-c` (conditions) [Examples & Utilities/README.md:65-74] |

Sources: `Examples & Utilities/README.md:1-74`

---

## Module Interdependencies and Data Flow Summary

Data flows unidirectionally from binary file ingestion through container validation, low-level decoding, model instantiation, and finally to high-level utility consumption:

1.  **Low-Level Ingestion**: `sc2_iff_parse.py` reads raw `.sc2` byte streams, checks headers (`FORM`/`SCDH`), handles Macintosh resource fork padding, and decompresses RLE chunks [README.md:28-30].
2.  **Model Mapping**: `sc2_parse.py` takes the uncompressed chunks and instantiates hierarchical data models (`City`, tiles, buildings, graphs, and budgets) [README.md:32-34].
3.  **Asset Rendering & Analysis**: Rendering engines (`city_preview.py`, `city_minimaps.py`) combine the parsed `City` structures with decoded graphics (`image_parse.py`, `tileset_parse.py`) and palette configurations (`PAL_MSTR.BMP`) to produce output imagery [Examples & Utilities/README.md:9-46].
4.  **Utility Modification**: Management tools (`city_tools.py`, `scenario_tools.py`) alter state attributes in memory and invoke serialization routines to persist valid `.sc2` updates [Examples & Utilities/README.md:48-74].

Sources: `README.md:27-72`, `Examples & Utilities/README.md:1-74`

---

# Page: City File Format and Parsing Core

# City File Format and Parsing Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_iff_parse.py](sc2_iff_parse.py)
- [sc2_parse.py](sc2_parse.py)
- [sc2_serialize.py](sc2_serialize.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the `.sc2` and `.scn` file parsing pipeline in OpenCity2k, transitioning raw binary data into structured `City` objects and serializing them back to compliant game files. 

For detailed technical mechanics, consult the following child pages:
- IFF Container and RLE Compression: See [IFF Container and RLE Compression](#2.1)
- City Data Model: See [City Data Model](#2.2)
- Serialization and Saving: See [Serialization and Saving](#2.3)
- Binary Utilities: See [Binary Utilities](#2.4)

---

## 2. City File Format and Parsing Core Pipeline

SimCity 2000 city files are structured using the Interchange File Format (IFF) standard. The pipeline reads raw byte streams, validates headers, handles Mac resource forks, extracts chunks defined in `sc2_iff_parse.py`, and instantiates the `City` model and its underlying sub-objects (`Tile`, `Minimap`, etc.) via `sc2_parse.py`. Modifications can then be serialized back into binary format using `sc2_serialize.py`.

Title: City Parsing Pipeline Code Mapping
```mermaid
graph TD
    RawFile["Raw City File Bytes"] -->|sc2_iff_parse.check_file| CheckVal["FORM/SCDH Validation"]
    CheckVal -->|sc2_iff_parse.mac_fix| UnpackedIFF["Unpacked IFF Chunks"]
    UnpackedIFF -->|sc2_parse.City.create_tilelist| TileModel["Tile & Building Data Model"]
    UnpackedIFF -->|sc2_parse.City.create_minimaps| MinimapModel["Minimap Grids"]
    TileModel -->|sc2_serialize.serialize_misc| SerializedMisc["MISC Segment (4800 Bytes)"]
    MinimapModel -->|sc2_serialize.serialize_chunks| OutputBytes["Compliant .sc2/.scn Bytes"]
```
Sources: [sc2_iff_parse.py:41-94](), [sc2_parse.py:15-143](), [sc2_serialize.py:33-48]()

---

## 2.1 IFF Container and RLE Compression

The `sc2_iff_parse.py` module handles container validation, chunk boundary extraction, and platform-specific format adjustments. City files begin with a `FORM` header followed by the file size and the `SC2K` or `SCDH` file type signature [sc2_iff_parse.py:61-65](). Mac-formatted city files, which contain an extra 128-byte resource fork, are automatically detected and normalized by `mac_check` and `mac_fix` [sc2_iff_parse.py:96-124]().

Chunk dimensions and expected byte lengths for standard city files are mapped in `SC2_SIZE_DICT` [sc2_iff_parse.py:7-10]().

For detailed error handling classes (`SC2Parse`, `MIFFParse`), chunk extraction routines, and Run-Length Encoding (RLE) compression algorithms, see [IFF Container and RLE Compression](#2.1).

Sources: [sc2_iff_parse.py:7-124]()

---

## 2.2 City Data Model

The `City` class defined in `sc2_parse.py` serves as the central data repository for all simulation parameters, networks, zoning layers, and tile arrays [sc2_parse.py:15-57](). Upon parsing an uncompressed `.sc2` byte array, the city constructs lower-resolution minimaps (`create_minimaps`) [sc2_parse.py:76-114]() and individual tile properties (`create_tilelist`) [sc2_parse.py:115-143]().

For detailed documentation on the `City` class and its sub-objects (`Tile`, `Building`, `Minimap`, `Graph`, `Thing`, `BitFlags`, `Budget`, `Scenario`), see [City Data Model](#2.2).

Sources: [sc2_parse.py:15-143]()

### 2.2.1 MISC Chunk and City Attributes

The `MISC` chunk is a fixed 4800-byte structure storing global game variables, city statistics, simulation settings, active ordinances, and neighbor connectivity data [sc2_serialize.py:51-167](). During serialization (`serialize_misc`), attributes are mapped from the `City` object back into their precise offsets within the byte array [sc2_serialize.py:171-188]().

Sources: [sc2_serialize.py:51-188]()

### 2.2.2 Tiles, Buildings and Building Detection

Individual map locations are represented by `Tile` objects containing terrain attributes (`ALTM`, `XTER`), zoning designations (`XZON`), underground layers (`XUND`), and building indices (`XBLD`) [sc2_parse.py:130-143](). Larger structures span multiple tiles and require left-corner detection heuristics alongside reference tables from `Data/buildings.py` to determine multi-tile building footprints.

For detailed layering specifications and building detection routines, see [City Data Model](#2.2).

Sources: [sc2_parse.py:130-143]()

---

## 2.3 Serialization and Saving

The `sc2_serialize.py` module handles writing out structured `City` data back into valid IFF byte streams. This includes generating container headers (`generate_header`) [sc2_serialize.py:19-30](), formatting city names into `CNAM` chunks (`name_to_cnam`) [sc2_serialize.py:5-16](), and batch-writing chunks while accounting for duplicate entries [sc2_serialize.py:33-48]().

For detailed serialization routines, bit-packing rules, scenario chunk quirks, and round-trip validation, see [Serialization and Saving](#2.3).

Sources: [sc2_serialize.py:5-48]()

---

## 2.4 Binary Utilities

Low-level parsing and serialization rely on primitive helper functions defined in `utils.py`. These utilities handle big-endian numeric unpacking/packing, C-string termination trimming, bitstring conversions, and reverse-engineering diagnostic hex dump helpers.

Title: Binary Utility Functions Mapping
```mermaid
graph LR
    BytesIn["Raw Binary Input"] -->|utils.parse_int32| Int32Val["Signed 32-bit Integer"]
    BytesIn -->|utils.parse_uint32| UInt32Val["Unsigned 32-bit Integer"]
    BytesIn -->|utils.parse_uint16| UInt16Val["Unsigned 16-bit Integer"]
    BytesIn -->|utils.parse_uint8| UInt8Val["Unsigned 8-bit Integer"]
    ObjVal["Python Data Attribute"] -->|utils.serialize_int32| SerializedInt32["Big-Endian 4-byte Buffer"]
    ObjVal -->|utils.serialize_uint32| SerializedUInt32["Big-Endian 4-byte Buffer"]
```
Sources: [sc2_parse.py:6](), [sc2_serialize.py:2]()

For comprehensive details on helper functions, bit manipulations, and buffer slicing primitives, see [Binary Utilities](#2.4).

Sources: [sc2_parse.py:6](), [sc2_serialize.py:2]()

---

# Page: IFF Container and RLE Compression

# IFF Container and RLE Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_iff_parse.py](sc2_iff_parse.py)

</details>



## Purpose and Scope
This page details the implementation of IFF (Interchange File Format) container parsing, validation, Mac resource fork handling, chunk extraction, exception hierarchies, and Run-Length Encoding (RLE) utilities within OpenCity2k. The core logic resides in `sc2_iff_parse.py`, leveraging binary primitives from `utils.py` to ingest and validate SimCity 2000 (`.sc2`) city files and (`.mif`) tileset files.

Sources: `[sc2_iff_parse.py:1-148]()`, `[utils.py:1-5]()`

---

## 1. IFF Container Validation and File Types
SimCity 2000 city files and tilesets follow the IFF standard, featuring a structured chunk-based layout. The primary entry point for validation is `check_file()`, which inspects file headers, validates expected sizes against actual byte lengths, and distinguishes between Win95/DOS formats and legacy SimCity Classic files.

```mermaid
graph TD
    A["check_file(input_data, input_type)"] --> B{mac_check}
    B -- True --> C["mac_fix(input_data)"]
    B -- False --> D["Extract Header & Size"]
    C --> D
    D --> E{input_type}
    E -- "sc2" --> F{Verify FORM & SCDH}
    E -- "mif" --> G{Verify MIFF & SC2K}
    F -- Invalid --> H["Raise SC2Parse"]
    G -- Invalid --> I["Raise MIFFParse"]
    F -- Valid --> J["Return Metadata & Data"]
    G -- Valid --> J
```
*Figure 1: File validation and dispatch flow in `check_file`.*

Sources: `[sc2_iff_parse.py:41-93]()`

---

## 2. Mac Resource Fork Handling
Macintosh versions of SimCity 2000 files include a 0x80-byte Mac resource fork header and trailing padding that must be stripped to maintain compatibility with Windows/DOS container expectations. 

- `mac_check()` inspects the first 4 bytes and the byte offset `0x80` to detect the presence of a Mac resource fork. Cites `[sc2_iff_parse.py:96-110]()`.
- `mac_fix()` slices away the first `0x80` bytes, extracts the city name string, recalculates the reported size from the internal header, and trims any trailing garbage data. Cites `[sc2_iff_parse.py:112-124]()`.

```mermaid
graph TD
    A["Input Bytes"] --> B["mac_check(input_data)"]
    B -->|Header != FORM and Offset 0x80 == FORM| C["mac_fix(input_data)"]
    C --> D["Extract City Name Length & String"]
    C --> E["Slice payload from index 0x80"]
    E --> F["Return Cleaned Win95 Compatible Bytes"]
```
*Figure 2: Mac resource fork extraction routine.*

Sources: `[sc2_iff_parse.py:96-124]()`

---

## 3. Chunk Extraction and Standard Layouts
An IFF file is composed of sequential chunks, each preceded by an 8-byte header: a 4-byte ASCII chunk identifier followed by a 4-byte big-endian integer representing the chunk data size (exclusive of the header).

The function `get_chunk_from_offset()` reads these structures sequentially. The expected chunk layout order and fixed sizes for standard city files are mapped in `SC2_SIZE_DICT`.

```mermaid
graph LR
    A["get_chunk_from_offset"] --> B["Read Chunk ID (4B ASCII)"]
    B --> C["Read Chunk Size (4B UInt32)"]
    C --> D["Extract Chunk Payload (Size Bytes)"]
    D --> E["Return [chunk_id, chunk_size, chunk_data]"]
```
*Figure 3: IFF chunk parsing mechanism.*

Sources: `[sc2_iff_parse.py:7-10]`, `[sc2_iff_parse.py:128-143]()`

---

## 4. Exception Hierarchy
To provide granular error reporting during parsing, `sc2_iff_parse.py` defines a structured exception inheritance tree rooted at `IFFParse`.

```mermaid
classDiagram
    class Exception {
        <<built-in>>
    }
    class IFFParse {
        +Base class for exceptions
    }
    class SC2Parse {
        +message: str
        +__init__(message)
    }
    class MIFFParse {
        +message: str
        +__init__(message)
    }
    Exception <|-- IFFParse
    IFFParse <|-- SC2Parse
    IFFParse <|-- MIFFParse
```
*Figure 4: IFF parser exception hierarchy.*

- `IFFParse`: Base exception class for all IFF-related parsing errors. Cites `[sc2_iff_parse.py:17-21]()`.
- `SC2Parse`: Raised when `.sc2` city file validation fails (e.g., mismatched sizes, missing `FORM`/`SCDH` headers, or SimCity Classic format detection). Cites `[sc2_iff_parse.py:24-30]()`.
- `MIFFParse`: Raised when `.mif` tileset file validation fails. Cites `[sc2_iff_parse.py:32-38]()`.

Sources: `[sc2_iff_parse.py:16-39]()`

---

## 5. RLE Compression and Uncompression
SimCity 2000 and related asset containers frequently employ Run-Length Encoding (RLE) to compress repetitive binary regions (such as empty tile layers and sprite graphic rows). While the raw primitive helpers reside in `utils.py`, the parsed chunks handled by `sc2_iff_parse.py` feed directly into these decompression pipelines to reconstruct map layers and graphic data blocks.

Sources: `[sc2_iff_parse.py:5]`, `[utils.py:1-5]()`

---

# Page: City Data Model

# City Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_parse.py](sc2_parse.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the `City` class and its associated sub-objects within the OpenCity2k engine. The `City` model serves as the central data structure in `sc2_parse.py`, aggregating map geometry, zone data, buildings, municipal budgets, simulation parameters, and minimaps parsed from uncompressed SimCity 2000 (`.sc2` or `.scn`) IFF streams.

As a parent page, this document outlines the macro-architecture of the city model and delegates deep technical specifics—such as offset tables, graph interleaving, and corner-detection heuristics—to its child pages:
- [MISC Chunk and City Attributes](#2.2.1)
- [Tiles, Buildings and Building Detection](#2.2.2)

---

## 1. The `City` Class and Core Sub-Objects

The `City` class (`sc2_parse.py:15`) is instantiated during file loading to store all spatial and non-spatial properties of a simulation. It manages collections of `Tile`, `Building`, `Minimap`, and graph metrics, tying them together into a unified data model.

### City Structure Overview

```mermaid
graph TD
    City["City (sc2_parse.py:15)"] --> TileList["tilelist (sc2_parse.py:38)"]
    City --> Buildings["buildings (sc2_parse.py:39)"]
    City --> Networks["networks (sc2_parse.py:40)"]
    City --> Groundcover["groundcover (sc2_parse.py:41)"]
    City --> Minimaps["Minimaps: traffic, pollution, etc. (sc2_parse.py:59-66)"]
    City --> Budget["budget (sc2_parse.py:48)"]
    City --> Scenario["scenario (sc2_parse.py:69)"]
```
*Sources: [sc2_parse.py:15-72]*

The core components managed by `City` include:
- **`tilelist`**: A dictionary mapping coordinate tuples `(row, col)` to individual `Tile` instances containing terrain, altitude, water depth, and zone assignments [sc2_parse.py:38, 121-125].
- **`buildings`**: A dedicated dictionary storing multitiatled structure records [sc2_parse.py:39].
- **`networks`**: Above-ground infrastructure elements such as roads, rails, and power lines [sc2_parse.py:40].
- **`groundcover`**: Environmental layers including trees, rubble, and radioactivity [sc2_parse.py:41].
- **Minimaps**: Lower-resolution analytical grids (e.g., traffic, pollution, crime, land value) implemented via the `Minimap` class at varying scale factors [sc2_parse.py:59-66].

Sources: [sc2_parse.py:15-72]

---

## 2. MISC Chunk and City Attributes

The `MISC` chunk contains global city metadata, financial information, ordinances, simulation settings, and historical graph data. The `City` object unpacks this monolithic byte region into structured dictionaries and sub-objects like `budget` and `neighbor_info`.

```mermaid
graph TD
    MISC["MISC Chunk Data"] --> Attrs["city_attributes (sc2_parse.py:47)"]
    MISC --> BudgetObj["budget (sc2_parse.py:48)"]
    MISC --> Neighbors["neighbor_info (sc2_parse.py:49)"]
    MISC --> Settings["simulator_settings (sc2_parse.py:51)"]
```
*Sources: [sc2_parse.py:46-57]*

For details on the 4800-byte offset table, graph interleaving, neighbor connections, and budget/ordinance parsing logic, see [MISC Chunk and City Attributes](#2.2.1).

Sources: [sc2_parse.py:46-57]

---

## 3. Tiles, Buildings and Building Detection

SimCity 2000 structures span multiple tiles and are decomposed across various binary layers (`ALTM`, `XTER`, `XZON`, `XUND`, `XBLD`, `XTXT`, `XBIT`). The `create_tilelist` method initializes each tile's basic topographical properties, while building detection algorithms reconstruct multi-tile structures.

```mermaid
graph TD
    RawSC2["raw_sc2_data"] --> ALTM["ALTM Layer (sc2_parse.py:130)"]
    RawSC2 --> XTER["XTER Layer (sc2_parse.py:131)"]
    RawSC2 --> XZON["XZON Layer (sc2_parse.py:141)"]
    ALTM --> TileInit["Tile Initialization (sc2_parse.py:123)"]
    XTER --> TileInit
    XZON --> TileInit
```
*Sources: [sc2_parse.py:115-143]*

For details on layer definitions, the left-corner building detection heuristic, and sizing rules derived from `Data/buildings.py`, see [Tiles, Buildings and Building Detection](#2.2.2).

Sources: [sc2_parse.py:115-143]

---

# Page: MISC Chunk and City Attributes

# MISC Chunk and City Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_parse.py](sc2_parse.py)
- [sc2_serialize.py](sc2_serialize.py)

</details>



The MISC chunk is a critical 4800-byte block contained within the IFF structure of a SimCity 2000 save file (`.sc2` or `.scn`). It acts as the central repository for global simulation states, city attributes, game settings, historical graph data, neighboring city trade links, building category counts, the municipal budget, and enacted ordinances. 

This section details the layout of the 4800-byte MISC offset table, graph interleaving techniques, neighbor state representations, budget parsing, and ordinance tracking as implemented in the OpenCity2k core engine.

Sources: `sc2_serialize.py:51-167` [sc2_serialize.py:51-167](), `sc2_parse.py:33-70` [sc2_parse.py:33-70]()

---

## 4800-Byte MISC Offset Table Layout

The MISC chunk is serialized and deserialized as a fixed-size byte array of exactly 4800 bytes (`0x12C0` bytes, though serialization populates up to offset `0x1050` with extra padding up to 4800 bytes). The layout is organized into specific fixed-width integer fields, sub-tables, and variable-length blocks.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["City Attributes"]
        B["Graph Histories"]
        C["Tile & Building Counts"]
        D["Neighbour Connections"]
        E["Budget & Ordinances"]
    end
    subgraph "Code Entity Space"
        F["City.city_attributes"]
        G["interleave_data"]
        H["City.building_count"]
        I["serialize_misc"]
        J["City.budget & Ordinances"]
    end
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
*Diagram 1: Mapping high-level city metadata concepts to OpenCity2k code entities.*
Sources: `sc2_serialize.py:60-167` [sc2_serialize.py:60-167](), `sc2_serialize.py:171-188` [sc2_serialize.py:171-188]()

The major offset ranges within the 4800-byte structure include:

| Offset Range | Attribute Group | Key Fields / Handlers |
| :--- | :--- | :--- |
| `0x0000` - `0x0078` | Core Game State & Demographics | `FirstEntry`, `GameMode`, `Compass`, `baseYear`, `simCycle`, `TotalFunds`, `TotalBonds`, `GameLevel`, `CityStatus`, `CityValue`, `LandValue`, `CrimeCount`, `TrafficCount`, `Pollution`, `CityFame`, `Advertising`, `Garbage`, `WorkerPercent`, `WorkerHealth`, `WorkerEducate`, `NationalPop`, `NationalValue`, `NationalTax`, `NationalTrend`, `heat`, `wind`, `humid`, `weatherTrend`, `NewDisaster`, `oldResPop`, `Rewards` [sc2_serialize.py:60-77]() |
| `0x007c` - `0x016c` | Population Graphs | Multi-series demographic history, processed via `interleave_data` [sc2_serialize.py:77-92]() |
| `0x016c` - `0x01f0` | Industry Graphs | Industrial ratios, tax rates, and demand history [sc2_serialize.py:93-94]() |
| `0x01f0` - `0x05f0` | Tile / Building Counts | Category counters mapped to `City.building_count` [sc2_serialize.py:94-94](), [sc2_serialize.py:185-188]() |
| `0x05f0` - `0x0610` | Zone Population Arrays | `ZonePop|0` through `ZonePop|7` [sc2_serialize.py:95-102]() |
| `0x0610` - `0x06d8` | Municipal Bonds | Active bond tracking and financial instruments [sc2_serialize.py:103-103]() |
| `0x06d8` - `0x0718` | Neighbour Information | Trade connections and regional neighbor states stored in `City.neighbor_info` [sc2_serialize.py:104-104]() |
| `0x0718` - `0x0738` | Economic Valves | `Valve?|0` through `Valve?|7` (global development valves) [sc2_serialize.py:105-112]() |
| `0x0738` - `0x077c` | Inventions & Tech Tree | `gas_power`, `nuclear_power`, `solar_power`, `wind_power`, `microwave_power`, `fusion_power`, `airport`, `highways`, `buses`, `subways`, `water_treatment`, `desalinisation`, `plymouth`, `forest`, `darco`, `launch`, `highway_2` [sc2_serialize.py:113-129]() |
| `0x077c` - `0x0e3c` | Budget Structure | Municipal income, expenses, and funding allocations managed via `City.budget` [sc2_serialize.py:130-130]() |
| `0x0e3c` - `0x0e50` | Simulator Settings | `YearEnd`, `GlobalSeaLevel`, `terCoast`, `terRiver`, `Military` [sc2_serialize.py:131-135]() |
| `0x0e50` - `0x0fa0` | Newspapers & Reports | `Paper List` and `News List` structs [sc2_serialize.py:136-137]() |
| `0x0fa0` - `0x0fa4` | Ordinances | Enacted city policies and by-laws [sc2_serialize.py:138-138]() |
| `0x0fec` - `0x1004` | Game Settings | `GameSpeed`, `AutoBudget`, `AutoGo`, `UserSoundOn`, `UserMusicOn`, `NoDisasters` [sc2_serialize.py:142-147]() |
| `0x1004` - `0x1050` | Extended UI & Disasters | `PaperDeliver`, `Zoom`, `CityCentX`, `CityCentY`, `CurrentDisaster`, `GoDisaster`, `Extra` [sc2_serialize.py:148-167]() |

Sources: `sc2_serialize.py:60-167` [sc2_serialize.py:60-167]()

---

## Graph Interleaving Mechanism

Historical graph data (such as population trends, health, education, and industrial ratios) is not stored as contiguous blocks per series. Instead, SimCity 2000 interleaves data points across multiple time slices. 

During serialization and parsing, helper methods such as `interleave_data` reassemble these multi-series time arrays from the raw byte stream found at offset `0x007c` (Population Graphs) and `0x016c` (Industry Graphs).

```mermaid
graph TD
    subgraph "Serialization Pipeline"
        A["City Object"] --> B["serialize_misc"]
        B --> C["Population Graphs Dict"]
        B --> D["Industry Graphs Dict"]
        C --> E["interleave_data"]
        D --> E
        E --> F["4800-Byte MISC Buffer"]
    end
```
*Diagram 2: Data flow during MISC chunk graph serialization.*
Sources: `sc2_serialize.py:51-58` [sc2_serialize.py:51-58](), `sc2_serialize.py:177-184` [sc2_serialize.py:177-184]()

The `City` class maps graph series definitions directly to memory slices:
* **Population Graphs**: Includes `population_percent`, `health_le`, and `education_eq` [sc2_parse.py:24-24]().
* **Industry Graphs**: Includes `industrial_ratios`, `industrial_tax_rate`, and `industrial_demand` [sc2_parse.py:25-25]().

Sources: `sc2_parse.py:21-25` [sc2_parse.py:21-25](), `sc2_serialize.py:177-184` [sc2_serialize.py:184-184]()

---

## Neighbours, Budget, and Ordinances

### Neighbour Info
Stored around offset `0x06d8`, the neighbor information block dictates the state of regional connections (roads, rails, power, and population exchange with adjacent cities). OpenCity2k captures these structures in `City.neighbor_info` for regional simulation tracking [sc2_parse.py:49-49](), [sc2_serialize.py:104-104]().

### Budget Parsing
The budget block spans from offset `0x077c` to `0x0e3c` [sc2_serialize.py:130-130](). It tracks funding levels for police, fire, transportation, and public services, alongside tax revenues and bond obligations. The `City` class exposes this through the `City.budget` attribute object [sc2_parse.py:48-48](). Special handling in `serialize_misc` ensures proper byte alignment and structural serialization for financial balance sheets.

### Ordinances
Located at offset `0x0fa0`, the ordinances field represents active city policies (e.g., legalizing gambling, promoting transit, energy conservation) as bit-packed flags [sc2_serialize.py:138-138](). These flags are parsed and saved as part of the specialized attribute pass in `serialize_misc`.

Sources: `sc2_parse.py:47-50` [sc2_parse.py:47-50](), `sc2_serialize.py:104-138` [sc2_serialize.py:104-138]()

---

# Page: Tiles, Buildings and Building Detection

# Tiles, Buildings and Building Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)
- [sc2_parse.py](sc2_parse.py)

</details>



## Purpose and Scope
This page details the structural data layers (`ALTM`, `XTER`, `XZON`, `XUND`, `XBLD`, `XTXT`, and `XBIT`) that define the terrain, infrastructure, zones, and building layouts in OpenCity2k. It covers how tile attributes are parsed from raw binary chunks into the `Tile` and `City` data models in `sc2_parse.py`, how building dimensions and properties are defined in `Data/buildings.py`, and the left-corner detection heuristics used to reconstruct multi-tile structures.

---

## 1. Map Layers and Core Data Layout (`ALTM`, `XTER`, `XZON`, `XUND`, `XBLD`, `XTXT`, `XBIT`)

The city grid is composed of a 128x128 array of tiles (or scaled equivalents). Each layer represents a specific facet of simulation data extracted from the uncompressed IFF chunks via `sc2_parse.py`.

* **`ALTM` (Altitude Layer)**: Consists of 2-byte values per tile that encode both water depth and surface altitude using bit fields parsed via `sc2_parse.py` [sc2_parse.py:130-138](). Bits 6–11 represent water depth, while bits 11 onward represent the surface altitude. Bits 0–5 store tunnel altitude offsets.
* **`XTER` (Terrain Layer)**: A 1-byte value per tile indicating the fundamental terrain type (e.g., water, grass, slope, or shore types) [sc2_parse.py:131]().
* **`XZON` (Zone Layer)**: Encodes zoning designations and zone corner flags [sc2_parse.py:141-143](). The upper bits define zone corner markers which are crucial for multi-tile building boundary calculations.
* **`XUND` (Underground Layer)**: Tracks underground infrastructure such as water pipes, subways, and tunnels.
* **`XBLD` (Building Layer)**: Stores building IDs corresponding to entries in the building lookup tables.
* **`XTXT` (Text/Sign Layer)**: Associates user-placed text labels or map markers with specific tiles.
* **`XBIT` (Bit Flags Layer)**: Stores auxiliary tile states such as power status, water connection, fire, and police coverage flags.

```mermaid
graph TD
    subgraph RawIFFData["Raw IFF Byte Buffers"]
        ALTM["ALTM Chunk"]
        XTER["XTER Chunk"]
        XZON["XZON Chunk"]
        XBLD["XBLD Chunk"]
    end

    subgraph ParsingCore["sc2_parse.py"]
        ParseTile["City.create_tilelist()"]
    end

    subgraph DataModel["City & Tile Objects"]
        TileObj["Tile Object"]
        WaterDepth["tile.water_depth"]
        Altitude["tile.altitude"]
        Terrain["tile.terrain"]
        ZoneCorners["tile.zone_corners"]
    end

    ALTM --> ParseTile
    XTER --> ParseTile
    XZON --> ParseTile
    XBLD --> ParseTile

    ParseTile --> TileObj
    TileObj --> WaterDepth
    TileObj --> Altitude
    TileObj --> Terrain
    TileObj --> ZoneCorners
```
*Sources: `sc2_parse.py:115-143`*

---

## 2. Building Metadata and Dimensions (`Data/buildings.py`)

Building characteristics, costs, capacities, and footprints are defined within the `tile_data` dictionary inside `Data/buildings.py`. Every tile ID maps to a property schema that governs its behavior during simulation and rendering [Data/buildings.py:33]().

### Tile Property Schema
- `name`: Human-readable identifier for the tile or building type [Data/buildings.py:12]().
- `size`: The integer edge dimension of the structure (e.g., `1` for 1x1, `2` for 2x2, up to `4` for large structures) [Data/buildings.py:13]().
- `corners`: Boolean indicating whether the tile initializes zone corner bits in `XZON` [Data/buildings.py:14]().
- `water` / `power`: Resource consumption requirements [Data/buildings.py:15-16]().
- `zone`: Classification string (`residential`, `commercial`, `industrial`, `military`, `airport`, `seaport`, or `special`) [Data/buildings.py:18]().
- `cost` / `maintenance`: Financial parameters for plopping and upkeep [Data/buildings.py:25-26]().
- `microsim`: Specific simulation handler tag (e.g., `city_hall`, `hospital`, `police`, `fire`, `stadium`) [Data/buildings.py:30]().

```mermaid
graph TD
    subgraph BuildingDataFile["Data/buildings.py"]
        TileData["tile_data Dict"]
        IDLookup["Hex ID Lookup (0x00 - 0xXX)"]
    end

    subgraph RenderingAndParsing["Consumer Modules"]
        CityPreview["Examples & Utilities/city_preview.py"]
        GetSize["get_building_size()"]
    end

    TileData --> IDLookup
    IDLookup --> GetSize
    GetSize --> CityPreview
```
*Sources: `Data/buildings.py:1-33`, `Examples & Utilities/city_preview.py:9`*

---

## 3. Building Detection and the Left-Corner Heuristic

Because SimCity 2000 formats multi-tile structures (such as 2x2, 3x3, or 4x4 buildings) by referencing individual component tiles across the grid, OpenCity2k employs a spatial resolution heuristic to reconstruct unified building objects. 

1. **Left-Corner Identification**: When iterating through the grid, the parser checks building IDs and zone corner bits (`XZON`) to identify the anchor or "left-corner" tile of a multi-tile structure.
2. **Dimension Mapping**: Using the building ID, the parser queries `Data/buildings.py` via helper functions like `get_building_size()` to determine the footprint dimensions [Examples & Utilities/city_preview.py:9]().
3. **Layer Compositing**: During rendering (`Examples & Utilities/city_preview.py`), the terrain layer checks whether a building occupies a given coordinate (`building_here`), suppressing underlying terrain or blending overlapping network sprites (such as 2x2 highway tiles) accordingly [Examples & Utilities/city_preview.py:80-100]().

```mermaid
graph TD
    subgraph SpatialAnalysis["Left-Corner Heuristic"]
        GridIter["Iterate tilelist (row, col)"]
        CheckID["Inspect building.building_id >= 108"]
        CheckCorner["Verify XZON Zone Corners"]
        LookupSize["Query get_building_size()"]
    end

    subgraph Compositing["Examples & Utilities/city_preview.py"]
        DrawTerrain["draw_terrain_layer()"]
        SuppressTerrain["Suppress Terrain Under Building"]
        PasteBuilding["Paste Building Image at Pixel Coordinates"]
    end

    GridIter --> CheckID
    CheckID --> CheckCorner
    CheckCorner --> LookupSize
    LookupSize --> DrawTerrain
    DrawTerrain --> SuppressTerrain
    SuppressTerrain --> PasteBuilding
```
*Sources: `Examples & Utilities/city_preview.py:21-136`, `Data/buildings.py:33-33`*

---

# Page: Serialization and Saving

# Serialization and Saving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sc2_parse.py](sc2_parse.py)
- [sc2_serialize.py](sc2_serialize.py)

</details>



The purpose of this section is to document the binary serialization pipeline implemented in `sc2_serialize.py` [sc2_serialize.py:1-188]() and related modules. This subsystem is responsible for translating the in-memory `City` data model back into a compliant, byte-exact SimCity 2000 binary stream (`.sc2` or `.scn`). This includes IFF header generation, chunk packaging, the complex 4800-byte `MISC` offset layout, bit packing, scenario-specific data handling, and the complete round-trip city saving process.

---

## 1. IFF Container and Header Generation

SimCity 2000 city files follow the Interchange File Format (IFF) standard. Saving a city requires constructing a container hierarchy starting with a standard FORM header followed by the file size, chunk identifiers, and segment payloads.

### Header Construction
The serialization process begins by generating the primary container header via `generate_header()` [sc2_serialize.py:19-30](), which writes the standard `FORM` magic bytes, a placeholder size field, and the `SCDH` header identifier. City names are serialized into the `CNAM` chunk using `name_to_cnam(city_name)` [sc2_serialize.py:5-16](), which truncates names longer than 31 characters, prefixes them with a length byte (`\x1F`), and pads the remaining 32-byte segment with null bytes.

### Chunk Flattening
Individual data arrays (such as terrain `ALTM`, surface types `XTER`, and zone data `XZON`) are flattened and packed into sequential byte blocks by `serialize_chunks(chunks)` [sc2_serialize.py:33-48](). This function iterates over the chunk dictionary, appending the 4-byte ASCII chunk name, a big-endian 32-bit integer representing the segment length (`serialize_int32(len(segment_data))`) [sc2_serialize.py:46](), and the raw segment payload bytes.

```mermaid
graph TD
    A["CityModel"] --> B["sc2_serialize.py:generate_header()"]
    A --> C["sc2_serialize.py:name_to_cnam()"]
    A --> D["sc2_serialize.py:serialize_chunks()"]
    B --> E["FORM / Size / SCDH Header"]
    C --> F["CNAM Segment (32 Bytes)"]
    D --> G["Packed Chunk Stream (ALTM, XTER, etc.)"]
    E --> H["Complete .sc2 Binary Output"]
    F --> H
    G --> H

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
```
*Sources: [sc2_serialize.py:5-48]()*, [sc2_serialize.py:1-188]()

Sources: [sc2_serialize.py:5-48]()

---

## 2. The `MISC` Chunk and 4800-Byte Offset Table

The `MISC` segment is a fixed 4,800-byte binary block that stores global city attributes, game settings, simulation configurations, time trackers, and interleaved historical graph data. 

### Offset Mapping and Serialization
The function `serialize_misc(city)` [sc2_serialize.py:51-188]() allocates a 4,800-byte `bytearray` initialized to zero [sc2_serialize.py:171]() and populates it according to a strict fixed-offset schema. Standard scalar attributes (such as `TotalFunds`, `LandValue`, `CrimeCount`, and `GameMode`) are converted to 32-bit big-endian integers using `serialize_uint32()` [sc2_serialize.py:175]() and inserted into their respective hexadecimal offsets [sc2_serialize.py:173-176]().

Specialized blocks—such as population graphs, industry trends, building tile counts, bond schedules, neighbor states, and ordinances—require customized serialization routines ("special handlers") rather than direct 32-bit writes [sc2_serialize.py:168-188]().

```mermaid
graph TD
    A["serialize_misc(city)"] --> B["Allocate 4800-Byte Bytearray"]
    B --> C["Iterate parse_order Map"]
    C --> D{"Is Field Special?"}
    D -- No --> E["serialize_uint32()"]
    E --> F["Write at Hex Offset"]
    D -- Yes --> G["Interleave Graphs / Tile Counts / Settings"]
    G --> H["Write Special Payload at Offset"]
    F --> I["Completed MISC Chunk"]
    H --> I

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
```
*Sources: [sc2_serialize.py:51-188]()*

Sources: [sc2_serialize.py:51-188]()

---

## 3. Bit Packing and Complex Data Interleaving

Certain data structures in the SimCity 2000 file format pack multiple sub-values into single bytes or words, or interleave historical datasets across consecutive memory segments.

### Graph Interleaving
Historical time-series data for population graphs (`Population Graphs` at offset `0x007c`) and industry trends (`Industry Graphs` at offset `0x016c`) are stored in an interleaved format [sc2_serialize.py:92-93, 177-184](). The `interleave_data()` utility reorganizes multi-series time steps so that data points from concurrent time slices are grouped contiguously before being written into the `MISC` bytearray buffer [sc2_serialize.py:179, 183]().

### Bitfield and Numeric Primitives
Bit-level attributes—such as terrain tunneling flags, altitude bits, and zone corner configurations—rely on utility functions in `utils.py` (e.g., `int_to_n_bits`, `serialize_uint16`, `serialize_uint8`) to unpack or pack bits into target binary widths [sc2_serialize.py:2](). When writing tiles back out, height profiles, water depths, and sub-surface structures are reconstructed into 16-bit `ALTM` and 8-bit `XZON`/`XTER` bitfields matching the expectations of the original engine.

Sources: [sc2_serialize.py:2](), [sc2_serialize.py:92-184]()

---

## 4. Scenario Chunk Quirks and Save Round-Trip

When serializing scenario files (`.scn`) as opposed to standard sandbox cities (`.sc2`), additional structural constraints and specialized chunks must be managed.

### Scenario Quirks (`SCEN`)
Scenario files include unique metadata chunks (such as `SCEN`) that define victory conditions, starting financial limits, initial disaster states, and scenario descriptions. During serialization, these chunks must be appended in the exact sequence expected by the parser to prevent game crashes or failure to recognize the file as a valid scenario.

### The `save_city` Round-Trip
The complete save cycle coordinates all serialization sub-components to ensure zero data loss between loading and saving:
1. **Model Extraction**: The `City` instance provides access to `tilelist`, `buildings`, `networks`, `things`, and global attributes [sc2_parse.py:15-70]().
2. **Chunk Assembly**: Standard and custom chunks (including `ALTM`, `XTER`, `XZON`, `XBLD`, `MISC`, and `CNAM`) are compiled into a dictionary.
3. **MISC Generation**: Global attributes and simulator settings are packed into the 4,800-byte `MISC` buffer via `serialize_misc()` [sc2_serialize.py:51]().
4. **Stream Packaging**: `serialize_chunks()` [sc2_serialize.py:33]() wraps the dictionary into a continuous byte sequence prefixed by `generate_header()` [sc2_serialize.py:19]().
5. **Disk Write**: The resulting `bytearray` is written to disk as an `.sc2` or `.scn` binary file.

```mermaid
graph TD
    A["CityObject"] --> B["Gather Tile & Network State"]
    A --> C["sc2_serialize.py:serialize_misc()"]
    B --> D["serialize_chunks()"]
    C --> D
    D --> E["sc2_serialize.py:generate_header()"]
    E --> F["Binary Stream Output .sc2/.scn"]

    sub7["Code Entity Space"]
    style sub7 fill:none,stroke:none
```
*Sources: [sc2_parse.py:15-70](), [sc2_serialize.py:19-48](), [sc2_serialize.py:51-188]()*

Sources: [sc2_parse.py:15-70](), [sc2_serialize.py:19-48](), [sc2_serialize.py:51-188]()

---

# Page: Binary Utilities

# Binary Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils.py](utils.py)

</details>



## Purpose and Scope
The `utils.py` module [utils.py:1-234]() supplies low-level binary primitives required across OpenCity2k. It handles big-endian unpacking and packing via the Python `struct` module [utils.py:1](), variable-length integer conversions, bitstring manipulations, string decoding, nested collection flattening [utils.py:5-17](), and debugging utilities such as hex formatting [utils.py:184-192](). These functions form the foundation for parsing and serializing proprietary SimCity 2000 (`.sc2`) file structures, resource containers, and asset archives.

Sources: [utils.py:1-234]()

---

## Endianness and Numeric Primitive Functions
SimCity 2000 binary formats utilize big-endian byte ordering. The module implements strict fixed-width parse and serialize routines for 8-bit, 16-bit, and 32-bit signed and unsigned integers using format specifiers such as `>B`, `>H`, `>I`, and `>i` [utils.py:56-141]().

* `parse_int32(unparsed_bytes)` [utils.py:56-64] and `serialize_int32(integer)` [utils.py:67-75] operate on 4-byte signed integers (`>i`).
* `parse_uint32(unparsed_bytes)` [utils.py:78-87] and `serialize_uint32(integer)` [utils.py:89-97] operate on 4-byte unsigned integers (`>I`).
* `parse_uint16(unparsed_bytes)` [utils.py:100-109] and `serialize_uint16(integer)` [utils.py:111-119] operate on 2-byte unsigned integers (`>H`).
* `parse_uint8(unparsed_bytes)` [utils.py:122-131] and `serialize_uint8(integer)` [utils.py:133-141] operate on 1-byte unsigned values (`>B`).
* `bytes_to_int32s(input_bytes)` [utils.py:221-233] iterates over a byte sequence in 4-byte increments to return a list of signed 32-bit integers.

```mermaid
graph TD
    sub5[""RawByteStream""] -->|parse_int32| f1[""parse_int32(unparsed_bytes)""]
    sub5 -->|parse_uint32| f2[""parse_uint32(unparsed_bytes)""]
    sub5 -->|parse_uint16| f3[""parse_uint16(unparsed_bytes)""]
    sub5 -->|parse_uint8| f4[""parse_uint8(unparsed_bytes)""]
    sub5 -->|bytes_to_int32s| f5[""bytes_to_int32s(input_bytes)""]
    
    int_in[""IntegerVal""] -->|serialize_int32| s1[""serialize_int32(integer)""]
    int_in -->|serialize_uint32| s2[""serialize_uint32(integer)""]
    int_in -->|serialize_uint16| s3[""serialize_uint16(integer)""]
    int_in -->|serialize_uint8| s4[""serialize_uint8(integer)""]
```
*Diagram 1: Numeric Parsing and Serialization Code Entities*

Sources: [utils.py:56-141](), [utils.py:221-233]()

---

## Bitstrings, Strings, and Variable-Length Converters
To support bitfield inspection and flexible byte conversion, `utils.py` provides helpers that bridge numeric primitives and textual representations [utils.py:144-220]().

* `int_to_bitstring(int_input, pad=0)` [utils.py:144-154] converts an integer into a binary string of `0`s and `1`s, padded via `.zfill(pad)`.
* `int_to_bytes(input_int, num_bytes, signed=False)` [utils.py:157-170] packs integers dynamically based on size and signedness mappings (`1`, `2`, or `4` bytes).
* `bytes_to_str(input_bytes)` [utils.py:172-181] decodes byte arrays to ASCII strings using a `'replace'` error handler.
* `bytes_to_uint(input_bytes)` [utils.py:195-207] and `uint_to_bytes(uint, num_bytes)` [utils.py:208-219] route variable-length inputs (1, 2, or 4 bytes) to their respective parse or serialize functions.

Sources: [utils.py:144-220]()

---

## File Operations and Reverse-Engineering Debug Helpers
File I/O wrappers and diagnostic formatters assist in raw data inspection [utils.py:5-53, 184-192]().

* `flatten(l)` [utils.py:5-17] recursively flattens nested iterables while preserving strings and bytes objects.
* `open_file(input_file)` [utils.py:20-29] reads binary file contents in `'rb'` mode.
* `write_file_contents(output_file, data)` [utils.py:32-40] writes binary payloads to disk in `'wb'` mode.
* `get_padded_bytes(base_10_int, n)` [utils.py:43-53] formats base-10 integers into hex strings and left-pads them with zeros to fit width `n`.
* `bytes_to_hex(input_bytes)` [utils.py:184-192] formats raw byte objects into readable Python-style hex escape sequences (`\xNN`).

```mermaid
graph TD
    DiskFile[""DiskFile""] -->|open_file| op[""open_file(input_file)""]
    op -->|RawBytes| debug[""bytes_to_hex(input_bytes)""]
    op -->|RawBytes| varConv[""bytes_to_uint(input_bytes)""]
    
    NestedList[""NestedList""] -->|flatten| flat[""flatten(l)""]
    
    IntVal[""IntVal""] -->|get_padded_bytes| pad[""get_padded_bytes(base_10_int, n)""]
    IntVal -->|int_to_bytes| itb[""int_to_bytes(input_int, num_bytes, signed)""]
    itb -->|write_file_contents| DiskOut[""write_file_contents(output_file, data)""]
```
*Diagram 2: File I/O and Utility Pipeline Code Entities*

Sources: [utils.py:5-53](), [utils.py:184-192]()

---

# Page: Graphics and Asset Pipeline

# Graphics and Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_parse.py](image_parse.py)
- [tileset_parse.py](tileset_parse.py)

</details>



## Purpose and Scope

The Graphics and Asset Pipeline subsystem handles the decoding, color-mapping, serialization, and extraction of graphical assets from original SimCity 2k game files (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, `PAL_MSTR.BMP`, and `.mif` tileset files). This pipeline bridges raw binary asset blobs and structured Pillow image arrays used by the city preview renderer and utilities.

This is a parent page providing a high-level architectural overview. For deep technical specifications, see the child pages:
- [Image Parsing and Palettes](#3.1)
- [Image Serialization and Colour Remapping](#3.2)
- [Tileset and Sprite Extraction Scripts](#3.3)

```mermaid
graph TD
    A["RawGameAssets"] --> B["image_parse.py"]
    A --> C["tileset_parse.py"]
    B --> D["ParsedPalette"]
    B --> E["PixelArrays"]
    C --> F["ShapeObjects"]
    E --> G["Image_Serialization"]
    
    sub:CodeEntities["Code Entities"]
    style CodeEntities fill:none,stroke:none
```
*Sources: [image_parse.py:1-176](), [tileset_parse.py:1-115]()*

---

## 3.1 Image Parsing and Palettes

The image parsing layer decodes proprietary bitmap formats and color palettes from the Windows 95 version of SimCity 2k. Raw `.DAT` files contain entry headers followed by pixel blocks that use custom row modes (such as skip, repeat, and pixel-run lengths). The master palette is extracted directly from `PAL_MSTR.BMP` in `BGRX` format and converted into an RGB palette lookup structure.

For details on sprite row modes, color-cycling animations, PICT-to-RGB conversions, and palette array structures, see [Image Parsing and Palettes](#3.1).

Sources: [image_parse.py:12-149]()

---

## 3.2 Image Serialization and Colour Remapping

Conversely, the image serialization module converts Pillow image arrays back into raw serialized formats (such as Macintosh `PICT` structures or custom packed byte runs). It handles row-padding constraints, byte alignments, and executes nearest-color remapping within allowed palette ranges to maintain compatibility with original game data structures.

For details on serialization rules, padding, `img_to_pict`, and palette-constrained color remapping, see [Image Serialization and Colour Remapping](#3.2).

Sources: [image_parse.py:152-176]()

---

## 3.3 Tileset and Sprite Extraction Scripts

Tileset and sprite extraction utilities coordinate between container parsers and image decoders to slice monolithic data files into individual tile graphics. The module `tileset_parse.py` interacts with `sc2_iff_parse.py` to uncompress and parse `.mif` tilesets, instantiating `Shape` objects for each tile entry. Similarly, companion scripts parse `LARGE.DAT`, `SMALLMED.DAT`, and `SPECIAL.DAT` bitmaps.

```mermaid
graph TD
    MIFF["RawMIFFFile"] -->|open_and_uncompress_mif_file| Uncomp["UncompressedData"]
    Uncomp -->|parse_miff| SArray["ShapeArray"]
    SArray -->|Shape.__init__| ShapeObj["Shape_Class"]
    ShapeObj -->|rows_to_array| ImgArr["PillowImageArray"]
    ImgArr -->|create_sprite| SpriteFile["OutputSprite"]
    
    sub:ExtractionPipeline["Extraction Pipeline Entities"]
    style ExtractionPipeline fill:none,stroke:none
```
*Sources: [tileset_parse.py:11-115]()*, [image_parse.py:86-125]()*

For details on parsing `.mif` containers, handling `Shape` metadata, and extracting individual building and terrain tiles, see [Tileset and Sprite Extraction Scripts](#3.3).

Sources: [tileset_parse.py:11-115](), [image_parse.py:12-60]()

---

# Page: Image Parsing and Palettes

# Image Parsing and Palettes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_parse.py](image_parse.py)

</details>



## Purpose and Scope
This section covers the technical implementation of image and palette parsing within OpenCity2k, centered around `image_parse.py`. The module handles the extraction and decoding of raw bitmap data from game asset files (`LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`), parsing sprite row modes to reconstruct 2D pixel arrays, reading master palettes (`PAL_MSTR.BMP`), and converting legacy image formats for rendering.

---

## Sprite Container Parsing (`parse_data`)
Asset files in the Win95 version of SimCity 2000 structure their bitmaps using an initial index header followed by continuous byte blobs. The `parse_data()` function reads this header to generate a metadata map and slice out individual sprite entries [image_parse.py:12-59]().

Each entry in the index is 10 bytes long, starting after a 2-byte entry count [image_parse.py:25-26](). The index layout maps an `item_id`, a byte `offset`, a `height`, and a `width` [image_parse.py:28-32](). Duplicate item IDs in the file are handled by negating the identifier for tracking purposes and deduplicating later in the extraction loop [image_parse.py:33-36](), [image_parse.py:46-57]().

```mermaid
graph TD
    A["RawDataFile"] --> B["parse_data"]
    B --> C["ReadUInt16EntryCount"]
    C --> D["Parse10ByteIndexBlock"]
    D --> E["ExtractMetadataNamedTuple"]
    E --> F["CalculateChunkLengths"]
    F --> G["DeduplicateEntries"]
    G --> H["LargeDataDictionary"]

    sub5["Sources: image_parse.py:12-59"]
    style sub5 fill:none,stroke:none
```
Sources: [image_parse.py:12-59]()

---

## Chunk Splitting and Sprite Row Modes
Once raw sprite byte blocks are isolated, `split_data()` breaks them into individual row chunks by evaluating block length headers and special sentinel markers [image_parse.py:62-83](). 

The `create_image()` function processes these row chunks into a 2D pixel array of dimensions `height` $\times$ `width` [image_parse.py:86-125](). It inspects the `row_mode` byte at each offset to determine how to advance through the byte stream and populate pixels:
- **Mode 0 & 2**: Control modes that advance the offset without writing pixels [image_parse.py:106-109]().
- **Mode 3**: Horizontal skip mode that shifts the `pixel_idx` forward by a specified delta [image_parse.py:110-112]().
- **Mode 4**: Literal pixel copy mode that reads a `pixel_count` and copies sequential color index bytes into `img_array` [image_parse.py:113-122](). Odd pixel counts include an extra padding byte that is automatically skipped [image_parse.py:120-122]().

```mermaid
graph TD
    A["RawRowDataBytes"] --> B["create_image"]
    B --> C["IterateRowChunks"]
    C --> D["InspectRowMode"]
    D -->|Mode0Or2| E["AdvanceOffsetOnly"]
    D -->|Mode3| F["SkipPixelsHorizontally"]
    D -->|Mode4| G["CopyPixelDataToImgArray"]
    G --> H["CheckOddPixelPadding"]

    sub6["Sources: image_parse.py:86-125"]
    style sub6 fill:none,stroke:none
```
Sources: [image_parse.py:86-125]()

---

## Palette Management (`parse_palette`)
Colours for sprites and UI elements are indexed against a master palette embedded within bitmap assets such as `PAL_MSTR.BMP`. The `parse_palette()` function opens the image via Pillow, extracts the palette data block, and asserts that the format is `BGRX` [image_parse.py:128-140]().

It unpacks the 1024-byte palette stream into a 16$\times$16 grid, stripping the padding byte (`X`) and reordering channels from BGR to standard RGB tuples [image_parse.py:141-149](). Associated utilities like `write_palette()` serialize this array back out to disk as a PNG for debugging [image_parse.py:152-169]().

```mermaid
graph TD
    A["PalletFileName"] --> B["parse_palette"]
    B --> C["ImageOpenPIL"]
    C --> D["ExtractPaletteData"]
    D --> E["AssertBGRXFormat"]
    E --> F["TransformBGRToRGBTuple"]
    F --> G["Construct16x16GridArray"]
    G --> H["PaletteArray"]

    sub7["Sources: image_parse.py:128-149"]
    style sub7 fill:none,stroke:none
```
Sources: [image_parse.py:128-149]()

---

# Page: Image Serialization and Colour Remapping

# Image Serialization and Colour Remapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [image_serialize.py](image_serialize.py)

</details>



## Purpose and Scope
This section details the image serialization and colour remapping mechanisms implemented in `image_serialize.py`. Specifically, it covers the conversion of Pillow images into SimCity 2000 PICT structures (`img_to_pict`), the binary padding and formatting rules (`pict_to_bytes`), and the nearest-colour remapping algorithm (`remap_closest_colour`) used to map arbitrary RGB images into the game's restricted master palette range.

Sources: `[image_serialize.py:1-103]()`

---

## Image-to-PICT Conversion and Colour Remapping

The module provides functions to take standard Pillow images, ensure they conform to SimCity 2000's color constraints, and serialize them into raw byte streams suitable for scenario or asset integration.

### Colour Remapping (`remap_closest_colour`)
Arbitrary RGB images cannot be directly inserted into SimCity 2000 assets without matching the game's internal palette. The `remap_closest_colour` function maps an incoming Pillow image to the target palette using a Euclidean distance formula in RGB space [image_serialize.py:56-66]().

Key behaviors of `remap_closest_colour`:
- **Allowed Colour Range**: Restricts matching indices to the range `[18, 170)` [image_serialize.py:67-69]().
- **Special Case Handling**: 
  - Pure black `(0, 0, 0)` maps directly to index `0` [image_serialize.py:74-76]().
  - Mid-grey `(127, 127, 127)` maps directly to index `254` [image_serialize.py:77-78]().
  - Pure white `(255, 255, 255)` maps directly to index `9` [image_serialize.py:79-80]().
- **Exact Matches**: If a pixel matches a palette color directly, its indexed offset minus 16 is used [image_serialize.py:81-83]().
- **Euclidean Distance**: For unmatched pixels, it calculates the minimum distance `sqrt((r - cr)^2 + (g - cg)^2 + (b - cb)^2)` across allowed palette entries and applies offset/modulo adjustments [image_serialize.py:84-102]().

```mermaid
graph TD
    A["img.getdata()"] --> B{{"Special Case?"}}
    B -- "(0,0,0)" --> C["Index 0"]
    B -- "(127,127,127)" --> D["Index 254"]
    B -- "(255,255,255)" --> E["Index 9"]
    B -- "No" --> F{{"Exact Match in pal_colours?"}}
    F -- "Yes" --> G["Use Index - 16"]
    F -- "No" --> H["Calculate Euclidean Distance"]
    H --> I["Find min(colour_differences) + 18"]
    I --> J["Apply Modulo/Offset Corrections"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[image_serialize.py:56-103]()`

### High-Level Image Transformation (`img_to_pict`)
The `img_to_pict` function acts as a wrapper that takes a 63x63 Pillow image and a master palette, invokes `remap_closest_colour`, and slices the resulting linear pixel list into 63-element row chunks [image_serialize.py:40-53]().

Sources: `[image_serialize.py:40-53]()`

---

## Byte Serialization and Padding Rules (`pict_to_bytes`)

Once pixel lists are generated, `pict_to_bytes` converts them into a flat `bytes` object [image_serialize.py:7-15](). SC2K PICT structures include specific border and row-ending padding rules depending on whether compatibility with older scenarios is required (`old_version=True`) [image_serialize.py:18-26]().

- **Borders and Row Ends**:
  - `old_version=True`: Uses `b'\x01'` for borders and `b'\xFF'` for row endings [image_serialize.py:21-23]().
  - `old_version=False`: Uses `b'\x00'` for both borders and row endings [image_serialize.py:24-26]().
- **Buffer Construction**: A top border frame is added, followed by each row prepended with a border byte, serialized via `serialize_uint8`, terminated with a border and row-end byte, and concluded with a bottom border frame [image_serialize.py:28-37]().

```mermaid
graph TD
    A["img_to_pict(img, palette)"] --> B["remap_closest_colour(img, palette)"]
    B --> C["pict_to_bytes(pixels, old_version)"]
    C --> D{{"old_version?"}}
    D -- "True" --> E["Border: 0x01, Row End: 0xFF"]
    D -- "False" --> F["Border: 0x00, Row End: 0x00"]
    E --> G["Construct Raw Byte Stream"]
    F --> G
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[image_serialize.py:7-37](), [image_serialize.py:40-53]()`

---

# Page: Tileset and Sprite Extraction Scripts

# Tileset and Sprite Extraction Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data Parsing Scripts/miff_parse.py](Data Parsing Scripts/miff_parse.py)
- [Data Parsing Scripts/sprite_parse.py](Data Parsing Scripts/sprite_parse.py)
- [tileset_parse.py](tileset_parse.py)

</details>



## Purpose and Scope

The tileset and sprite extraction subsystem handles the ingestion, decompression, and conversion of binary graphic container files into usable image assets (PNG or BMP). This subsystem bridges proprietary SimCity 2k binary container formats—specifically `LARGE.DAT`, `SMALLMED.DAT`, `SPECIAL.DAT`, and `.mif` tileset files—with standard raster image representations processed via Pillow and the core graphics pipeline (`image_parse.py`) [Data Parsing Scripts/miff_parse.py:1-46](), [Data Parsing Scripts/sprite_parse.py:1-58](), [tileset_parse.py:1-115]().

---

## 1. CLI Extraction Scripts

Command-line utilities are provided under `Data Parsing Scripts/` to batch-extract sprites and tilesets using a master palette [Data Parsing Scripts/miff_parse.py:1-46](), [Data Parsing Scripts/sprite_parse.py:1-58]().

### Sprite Datasets Extraction (`sprite_parse.py`)
`sprite_parse.py` acts as a command-line wrapper to ingest raw graphics blocks from `LARGE.DAT`, `SMALLMED.DAT`, and `SPECIAL.DAT` [Data Parsing Scripts/sprite_parse.py:9-18](). 

The command-line interface uses `argparse` to accept input paths, output directories, and palette definitions [Data Parsing Scripts/sprite_parse.py:9-18](). 

Execution flow within `[Data Parsing Scripts/sprite_parse.py:21-58]()`:
1. Parses arguments via `parse_command_line()` [Data Parsing Scripts/sprite_parse.py:9-18]().
2. Loads the master palette via `image_parse.parse_palette()` [Data Parsing Scripts/sprite_parse.py:34]().
3. Optionally writes out a palette reference image if `--write-palette` is specified via `image_parse.write_palette()` [Data Parsing Scripts/sprite_parse.py:35-39]().
4. Iterates through `LARGE.DAT`, `SMALLMED.DAT`, and `SPECIAL.DAT`, opening each via `open_file()` [Data Parsing Scripts/sprite_parse.py:25,42]().
5. Parses headers and blocks using `image_parse.parse_data()` [Data Parsing Scripts/sprite_parse.py:44]().
6. Splits pixel rows via `image_parse.split_data()` and reconstructs image frames using `image_parse.create_image()` [Data Parsing Scripts/sprite_parse.py:47-48]().
7. Draws and serializes the resulting sprites via `image_parse.draw_image()` [Data Parsing Scripts/sprite_parse.py:50]().

```mermaid
graph TD
    CLI["sprite_parse.py CLI"] -->|"--input, --output, --palette"| ParseArgs["parse_command_line()"]
    ParseArgs --> LoadPal["image_parse.parse_palette()"]
    LoadPal --> OpenDat["open_file(LARGE.DAT / SMALLMED.DAT / SPECIAL.DAT)"]
    OpenDat --> ParseData["image_parse.parse_data()"]
    ParseData --> Split["image_parse.split_data()"]
    Split --> CreateImg["image_parse.create_image()"]
    CreateImg --> Draw["image_parse.draw_image()"]
```
*Sources: [Data Parsing Scripts/sprite_parse.py:1-58]()*

### MIFF Tileset Extraction (`miff_parse.py`)
`miff_parse.py` processes `.mif` tileset files, utilizing both `tileset_parse.py` and `image_parse.py` [Data Parsing Scripts/miff_parse.py:1-46]().

Execution flow within `[Data Parsing Scripts/miff_parse.py:9-46]`:
1. Reads arguments (`--input`, `--output`, `--palette`, `--animate`) via `parse_command_line()` [Data Parsing Scripts/miff_parse.py:9-19]().
2. Parses the master palette using `image_parse.parse_palette()` [Data Parsing Scripts/miff_parse.py:30]().
3. Uncompresses the `.mif` container via `tileset_parse.open_and_uncompress_mif_file()` [Data Parsing Scripts/miff_parse.py:35]().
4. Extracts individual shapes via `tileset_parse.parse_miff()` [Data Parsing Scripts/miff_parse.py:39]().
5. Iterates over extracted `Shape` instances, invoking `Shape.create_sprite()` to output individual graphic files [Data Parsing Scripts/miff_parse.py:40-42]().

```mermaid
graph TD
    MifCLI["miff_parse.py CLI"] -->|"-i, -o, -p"| MifArgs["parse_command_line()"]
    MifArgs --> LoadPalMif["image_parse.parse_palette()"]
    MifArgs --> UncompMif["tileset_parse.open_and_uncompress_mif_file()"]
    UncompMif --> ParseMif["tileset_parse.parse_miff()"]
    ParseMif --> ShapeInst["Shape.__init__()"]
    ShapeInst --> CreateSprite["Shape.create_sprite()"]
    CreateSprite --> DrawImg["image_parse.draw_image()"]
```
*Sources: [Data Parsing Scripts/miff_parse.py:1-46](), [tileset_parse.py:11-115]()*

---

## 2. Tileset and Shape Parsing Model (`tileset_parse.py`)

The `tileset_parse` module provides core logic to parse, uncompress, and structure `.mif` file blocks into programmatic shape primitives [tileset_parse.py:1-115]().

### Key Functions
* `open_and_uncompress_mif_file(input_filename)`: Opens a raw `.mif` file using `open_file()`, extracts the serialization container chunks via `sc2ip.chunk_input_serial()`, and applies decompression via `sc2ip.sc2_uncompress_input()` [tileset_parse.py:11-22]().
* `trim_name(name)`: Cleans trailing null or padding bytes from raw `bytes` cstrings via `trim_cstring()` [tileset_parse.py:25-33]().
* `parse_miff(miff_data)`: Inspects the `TILE` chunk of uncompressed `.mif` data, iterates through chunk entries using `sc2ip.mif_parse_tile()`, associates custom `NAME` blocks with subsequent binary shapes, and returns a list of `Shape` objects [tileset_parse.py:94-115]().

### The `Shape` Class
The `Shape` class encapsulates individual tile graphics and metadata extracted from tilesets [tileset_parse.py:36-92]().

#### Attributes
* `self.name`: Cleaned string name of the shape, derived from associated `NAME` chunks [tileset_parse.py:38,43]().
* `self.building`: Integer building reference index (0-255) corresponding to `XBLD` structures, parsed from custom name headers [tileset_parse.py:39,45]().
* `self.id`: Unsigned 16-bit big-endian integer representing the tile shape ID (`raw_data[0:2]`) [tileset_parse.py:46]().
* `self.width`: Unsigned 16-bit big-endian width (`raw_data[2:4]`) [tileset_parse.py:47]().
* `self.height`: Unsigned 16-bit big-endian height (`raw_data[4:6]`) [tileset_parse.py:48]().
* `self.data_length`: Unsigned 32-bit big-endian length of pixel data (`raw_data[6:10]`) [tileset_parse.py:49]().
* `self.pixel_data`: Raw byte payload (`raw_data[10:]`) [tileset_parse.py:50]().
* `self.pixel_rows`: Row-split pixel list generated by `image_parse.split_data()` [tileset_parse.py:51]().
* `self.img_array`: Pillow image array generated via `rows_to_array()` [tileset_parse.py:53]().

#### Methods
* `rows_to_array(self)`: Calls `image_parse.create_image()` to convert split pixel rows into a Pillow-compatible raster format [tileset_parse.py:59-68]().
* `create_sprite(self, outfile, palette_colours, mode='png', animate=False)`: Validates shape dimensions (skipping 1px high degenerate shapes), constructs target file paths using `self.id`, and delegates rendering to `image_parse.draw_image()` [tileset_parse.py:70-88]().

---

## 3. Subsystem Code-Entity Architecture

The mapping between natural language descriptions and concrete codebase symbols across the extraction workflow is structured as follows:

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        CLI_Script["Command Line Interface"]
        MifParser["MIFF Container Parser"]
        ShapeModel["Tile Shape Object"]
        PaletteEngine["Master Palette Mapping"]
    end

    subgraph "Code Entity Space"
        CLI_Script -->|"invokes"| SpriteParse["sprite_parse.py & miff_parse.py"]
        MifParser -->|"calls"| Uncompress["tileset_parse.open_and_uncompress_mif_file()"]
        MifParser -->|"parses"| ParseMif["tileset_parse.parse_miff()"]
        ShapeModel -->|"instantiates"| ShapeClass["tileset_parse.Shape"]
        ShapeModel -->|"converts"| RowsToArray["Shape.rows_to_array()"]
        PaletteEngine -->|"loads"| ParsePalette["image_parse.parse_palette()"]
        ShapeClass -->|"renders via"| DrawImage["image_parse.draw_image()"]
    end
```
*Sources: [Data Parsing Scripts/miff_parse.py:1-46](), [Data Parsing Scripts/sprite_parse.py:1-58](), [tileset_parse.py:1-115]()*

---

Sources:
- `Data Parsing Scripts/miff_parse.py`
- `Data Parsing Scripts/sprite_parse.py`
- `tileset_parse.py`

---

# Page: City Rendering

# City Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/city_minimaps.py](Examples & Utilities/city_minimaps.py)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)

</details>



## Purpose and Scope

City rendering in OpenCity2k covers the generation of visual representations of the city map. This includes full-fidelity isometric viewport previews complete with terrain, water, infrastructure networks, buildings, zone overlays, disasters, and animated items, as well as compact 128x128 diagnostic minimaps for simulation metrics, services, and networks. 

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Isometric Preview Renderer](#4.1) — Details on layer compositing order, altitude offsets, highway/traffic masking, things, disasters, procedural monsters, and text rendering (`city_preview.py`).
- [Building and Tile Data Tables](#4.2) — Details on the `tile_data` schema, sizes, costs, utilities, and microsim assignments (`Data/buildings.py`).
- [Minimap Rendering](#4.3) — Details on 128x128 map generation across networks, services, and simulation metrics (`city_minimaps.py`).

---

## 4.1 Isometric Preview Renderer

The isometric preview renderer is implemented in `Examples & Utilities/city_preview.py` [Examples & Utilities/city_preview.py:1-136]() and is responsible for drawing a complete, high-resolution visual representation of an OpenCity2k map. It iterates through the map tiles in a diagonal rendering order [Examples & Utilities/city_preview.py:60-69]() and constructs a composite RGBA image layer by layer.

The rendering pipeline overlays terrain, zones, groundcover (such as trees and parks), infrastructure networks (roads, rails, power lines), buildings, disasters, dynamic "things", and textual signs. A special handling case is implemented for 2x2 highway tiles, which allow underlying terrain and lower tile graphics to show through via custom cropping and re-compositing [Examples & Utilities/city_preview.py:25-29]().

For detailed information on compositing orders, altitude handling, highway edge masks, and special effects, see [Isometric Preview Renderer](#4.1).

Sources: `Examples & Utilities/city_preview.py`

---

## 4.2 Building and Tile Data Tables

Tile and building metadata is stored as large dictionaries and data structures in `Data/buildings.py` [Data/buildings.py:33-1776](). This metadata informs both the simulation engine and the rendering pipeline about how individual tile IDs map to physical properties, graphical dimensions, utility requirements, and simulation routines.

Each entry in `tile_data` defines attributes such as:
- **Name and Dimensions**: Human-readable identifiers and square size configurations (`size`) [Data/buildings.py:12-13]().
- **Utility Consumption and Production**: Requirements for water pipes and electrical power, along with generation metrics (`water`, `power`, `power_reported`) [Data/buildings.py:15-24]().
- **Economy**: Construction costs and annual maintenance expenses (`cost`, `maintenance`) [Data/buildings.py:25-26]().
- **Microsimulation Tags**: Association with specific simulation modules like `hospital`, `police`, `fire`, `stadium`, or `power` (`microsim`) [Data/buildings.py:29-30]().

For detailed field definitions and accessor helpers, see [Building and Tile Data Tables](#4.2).

Sources: `Data/buildings.py`

---

## 4.3 Minimap Rendering

Minimap generation is handled by `Examples & Utilities/city_minimaps.py` [Examples & Utilities/city_minimaps.py:1-142](), which extracts data from a parsed `City` model and renders scaled-down 128x128 pixel overviews. These minimaps mirror the analytical and diagnostic views available in the original game interface, including:
- **Structures and Terrain Base Maps**: Visualizing water, terrain altitude gradients, rubble, trees, and buildings [Examples & Utilities/city_minimaps.py:25-54]().
- **Zone Maps**: Highlighting residential, commercial, and industrial zoning allocations [Examples & Utilities/city_minimaps.py:57-80]().
- **Overlay Maps**: Binned gradient maps for traffic, pollution, land value, crime, coverage, and density [Examples & Utilities/city_minimaps.py:83-109]().
- **Network and Utility Maps**: Highlighting roads, rail networks, subways, and water pipes [Examples & Utilities/city_minimaps.py:112-142]().

For detailed palette mappings and generation algorithms, see [Minimap Rendering](#4.3).

Sources: `Examples & Utilities/city_minimaps.py`

---

## Architecture and Pipeline Overview

The following architectural diagram illustrates how data flows from parsed city structures and asset tables into the rendering subsystems for preview images and minimaps.

```mermaid
graph TD
    subgraph "Code Entity Space"
        CityObj["sc2_parse.City"] --> PreviewScript["city_preview.py"]
        CityObj --> MinimapScript["city_minimaps.py"]
        BuildingData["Data/buildings.py"] --> PreviewScript
        BuildingData --> MinimapScript
        SpriteDict["Sprite Assets & Palette"] --> PreviewScript
        SpriteDict --> MinimapScript
        
        PreviewScript --> IsometricImage["Isometric PNG Output"]
        MinimapScript --> MinimapImage["128x128 Minimap PNG"]
    end
```
Sources: `Examples & Utilities/city_preview.py`, `Examples & Utilities/city_minimaps.py`, `Data/buildings.py`

```mermaid
graph TD
    subgraph "Rendering Pipeline Flow"
        Start["Load City Model"] --> Terrain["draw_terrain_layer"]
        Terrain --> Zones["create_zone_layer"]
        Zones --> Groundcover["create_groundcover_layer"]
        Groundcover --> Networks["create_network_layer"]
        Networks --> Buildings["create_buildings"]
        Buildings --> Effects["Disasters & Things & Signs"]
        Effects --> FinalImage["Composite RGBA Image"]
    end
```
Sources: `Examples & Utilities/city_preview.py`

---

# Page: Isometric Preview Renderer

# Isometric Preview Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/W95FA.otf](Examples & Utilities/W95FA.otf)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)

</details>



## Purpose and Scope

The Isometric Preview Renderer, implemented in `Examples & Utilities/city_preview.py`, is responsible for generating comprehensive 2D isometric preview images of a SimCity 2k (`.sc2`) city layout. It coordinates multi-layer compositing—ranging from base terrain and zones to networks, buildings, groundcover, disasters, dynamic "things," and text labels rendered using the retro font `Examples & Utilities/W95FA.otf`. 

This page covers the technical implementation of layer composition order, coordinate offsets, the special-case highway and traffic masking heuristic, and secondary elements like procedural signs and disaster overlays.

Sources: `Examples & Utilities/city_preview.py:1-151` [Examples & Utilities/city_preview.py:1-151](), `Data/buildings.py:1-33` [Data/buildings.py:1-33](), `Examples & Utilities/W95FA.otf:1-12` [Examples & Utilities/W95FA.otf:1-12]()

---

## Renderer Architecture and Layer Compositing

The rendering engine establishes an isometric projection canvas using predefined sizing constants. As defined in `Examples & Utilities/city_preview.py`, the master image dimensions scale with the map width and height, offset centrally to accommodate isometric diamond projections [Examples & Utilities/city_preview.py:13-19]:

- `image_width = 32 * 128 + 1000` [Examples & Utilities/city_preview.py:14]()
- `image_height = 16 * 128 + 1000` [Examples & Utilities/city_preview.py:15]()
- `w_offset = image_width // 2` [Examples & Utilities/city_preview.py:16]()
- `h_offset = 500` [Examples & Utilities/city_preview.py:17]()
- `layer_offset = -12` [Examples & Utilities/city_preview.py:18]()

The primary entry point for drawing is `draw_terrain_layer(...)`, which builds individual sub-layers (terrain, zones, groundcover, networks, buildings, disasters, things, and signs) and composites them onto an RGBA canvas [Examples & Utilities/city_preview.py:21-57].

```mermaid
graph TD
    A["CityObject"] --> B["draw_terrain_layer"]
    B --> C["create_terrain_layer"]
    B --> D["create_zone_layer"]
    B --> E["create_groundcover_layer"]
    B --> F["create_network_layer"]
    B --> G["create_buildings"]
    B --> H["create_things_layer"]
    B --> I["create_disaster_layer"]
    B --> J["create_sign_layer"]
    C --> K["CompositeCanvas"]
    D --> K
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```
Sources: `Examples & Utilities/city_preview.py:13-136` [Examples & Utilities/city_preview.py:13-136]()

---

## Diagonal Iteration and Render Order

To preserve correct isometric painter's algorithm depth sorting, tiles are iterated along diagonal sweeps rather than strict row-major or column-major order. The nested loops calculate diagonal steps `k` across the `city_size` dimensions [Examples & Utilities/city_preview.py:61-68]:

```python
render_order = []
city_size = city.city_size
for k in range(city_size * 2):
    for j in range(k + 1):
        i = k - j
        if i < city_size and j < city_size:
            render_order += [(i, j)]
```

During each iteration step `k` within `render_order`, map boundaries (`k[0] == 127 or k[1] == 127`) invoke `draw_edge(...)` to render border geometry before individual tile layers are pasted onto `terrain_layer_image` [Examples & Utilities/city_preview.py:69-75].

Sources: `Examples & Utilities/city_preview.py:61-75` [Examples & Utilities/city_preview.py:61-75]()

---

## Highway and Traffic Masking

A critical special case in the isometric renderer is the handling of 2x2 highway tiles. Unlike standard buildings that completely obscure the underlying terrain tile, highways allow specific underlying terrain or network elements to show through.

To achieve this:
1. When generating networks via `create_network_layer(...)`, an extra entry is created for the bottom tile of a 2x2 highway piece to prevent it from being completely overwritten [Examples & Utilities/city_preview.py:25-28].
2. During final compositing in `draw_terrain_layer(...)`, if key `k` exists in `highway_extra`, the lower portion of the highway graphic is cropped and overlaid onto the terrain image [Examples & Utilities/city_preview.py:89-99]:

```python
highway_lower = None
if k in highway_extra.keys():
    source_key = highway_extra[k]
    y2 = terrain_image.size[1]
    highway_img = network_layer[source_key]["image"]
    iy = highway_img.size[1]
    c = (16, iy - y2, 48, iy)
    highway_lower = highway_img.crop(c)
if highway_lower is not None:
    terrain_image = terrain_image.copy()
    terrain_image.paste(highway_lower, (0, 0), highway_lower)
```

```mermaid
graph TD
    A["create_network_layer"] -->|Identifies 2x2 Highway| B["highway_extra Mapping"]
    B --> C["draw_terrain_layer Iteration"]
    C -->|Extracts Lower Tile Pixels| D["Image.crop"]
    D --> E["Paste over terrain_image"]
    E --> F["Final Compositing"]
```
Sources: `Examples & Utilities/city_preview.py:21-136` [Examples & Utilities/city_preview.py:21-136]()

---

## Things, Disasters, and Procedural Signs

Beyond structural tiles and networks, the renderer handles dynamic overlays:

- **Things Layer**: `create_things_layer(...)` processes mobile entities or point features (such as vehicles, pollution plumes, or animations) associated with the `City` object [Examples & Utilities/city_preview.py:55].
- **Disaster Layer**: `create_disaster_layer(...)` overlays active catastrophe states like fires, monster attacks, or rubble fields onto affected coordinates [Examples & Utilities/city_preview.py:56, 121-125].
- **Sign Layer**: `create_sign_layer(...)` parses text sign annotations placed on the map, rendering them using the embedded TrueType font `Examples & Utilities/W95FA.otf` to replicate the authentic Windows 95 aesthetic utilized by OpenCity2k [Examples & Utilities/city_preview.py:52-54, 131-135].

```mermaid
graph TD
    A["City Object"] --> B["create_things_layer"]
    A --> C["create_disaster_layer"]
    A --> D["create_sign_layer"]
    D -->|Loads Font| E["W95FA.otf"]
    B --> F["Composite Canvas"]
    C --> F
    D --> F
```
Sources: `Examples & Utilities/city_preview.py:51-136` [Examples & Utilities/city_preview.py:51-136](), `Examples & Utilities/W95FA.otf:1-12` [Examples & Utilities/W95FA.otf:1-12]()

---

# Page: Building and Tile Data Tables

# Building and Tile Data Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data/buildings.py](Data/buildings.py)
- [Examples & Utilities/city_preview.py](Examples & Utilities/city_preview.py)

</details>



## Purpose and Scope
This page documents section 4.2 of the OpenCity2k wiki, detailing the schema, organization, and accessor utilities defined in `Data/buildings.py`. This module acts as the centralized repository for reverse-engineered SimCity 2000 tile and building metadata—defining dimensions, construction costs, power and water dependencies, microsimulation assignments, and special network rules required by rendering and simulation pipelines.

Sources: [`Data/buildings.py:1-6`](), [`Examples & Utilities/city_preview.py:1-11`]().

---

## 1. Tile Data Schema (`Data/buildings.py`)
The core data structure in `Data/buildings.py` is the `tile_data` dictionary. It maps hexadecimal tile IDs (representing ground cover, networks, zones, and structures) to a property dictionary. If an attribute is omitted from a tile's definition, it defaults to `False` or non-applicable.

The schema supports the following primary attributes:
*   `name`: Human-readable string identifier for the tile.
*   `size`: Integer dimension of the square tile's edge (e.g., `1` for 1x1, `2` for 2x2).
*   `corners`: Boolean flag indicating if tile corners are set in the `XZON` chunk.
*   `water`: Boolean indicating water pipe requirement beneath the tile.
*   `power`: Boolean indicating electrical power consumption.
*   `zone`: Categorical zone type (`residential`, `commercial`, `industrial`, `military`, `airport`, `seaport`, `special`).
*   `construction`: Boolean marking active construction states.
*   `abandoned`: Boolean marking abandoned building states.
*   `power_generated`: Boolean flag for power generation capabilities.
*   `power_reported`: Nominal power output in megawatts (MW).
*   `water_produced`: Boolean flag indicating water supply generation.
*   `cost`: Integer SIMoleon cost to plop the tile.
*   `maintenance`: Annual maintenance cost at 100% funding.
*   `underground`: Associated underground tile ID (e.g., pipes or special infrastructure).
*   `microsim`: Specific simulation engine assignment.

Sources: [`Data/buildings.py:7-32`](), [`Data/buildings.py:33-93`]().

---

## 2. Building Categories and Special Groupings
The `tile_data` table segments tile properties across distinct ranges, which correspond to asset categories parsed from game data files:

```
[Ground Cover & Rubble] ---> (IDs 0x00 - 0x0D: Clear, Rubble, Trees, Small Park)
[Power Lines & Networks] ---> (IDs 0x0E - 0x1C: Grid alignments and nodes)
[Roads & Rails]        ---> (IDs 0x1D - 0x3B: Transportation tiles)
[Microsim Structures]  ---> (City Hall, Hospitals, Power Plants, Stadiums, etc.)
```

Certain specialized groupings, such as `train_tiles`, are exposed directly as auxiliary collections to assist rendering algorithms in identifying multi-tile networks or special assets that bypass standard rendering occlusion rules.

Sources: [`Data/buildings.py:33-154`](), [`Examples & Utilities/city_preview.py:9-11`]().

---

## 3. Accessor Helpers and Consumer Integration
External modules consume the `tile_data` dictionary via helper functions. For instance, the isometric preview renderer (`city_preview.py`) imports dimension lookups to properly handle multi-tile structures and complex network overlaps (such as 2x2 highway tiles that display underlying terrain).

Key accessor patterns include:
*   `get_size(tile_id)` (aliased as `get_building_size`): Resolves spatial dimensions for boundary checks and collision layouts.
*   `train_tiles`: Provides lookup filters for rail and train-related sprite compositing.

```mermaid
graph TD
    A["Examples & Utilities/city_preview.py"] -->|"imports get_size as get_building_size"| B["Data/buildings.py"]
    A -->|"imports train_tiles"| B
    C["City Rendering Pipeline"] -->|"queries tile attributes"| B
    
    subgraph Data Layer
        B
    end
    
    subgraph Consumer Layer
        A
        C
    end
```
*Figure 1: Dependency flow between consumer rendering scripts and `Data/buildings.py` accessors.*

Sources: [`Data/buildings.py:1-6`](), [`Examples & Utilities/city_preview.py:7-11`](), [`Examples & Utilities/city_preview.py:21-38`]().

---

## 4. System-to-Code Architecture Mapping
The following diagram connects the conceptual components of the building and tile data framework to their corresponding entities in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Space"
      NL_Schema["Tile Attribute Schema"]
      NL_Accessors["Dimension & Train Lookups"]
      NL_Renderer["Isometric Preview Renderer"]
    end

    subgraph "Code Entity Space"
      CE_Dict["Data/buildings.py: tile_data"]
      CE_GetSize["Data/buildings.py: get_size()"]
      CE_Train["Data/buildings.py: train_tiles"]
      CE_Preview["Examples & Utilities/city_preview.py: draw_terrain_layer()"]
    end

    NL_Schema --> CE_Dict
    NL_Accessors --> CE_GetSize
    NL_Accessors --> CE_Train
    NL_Renderer --> CE_Preview
    CE_Preview --> CE_GetSize
```
*Figure 2: Mapping conceptual building table definitions to concrete codebase functions and files.*

Sources: [`Data/buildings.py:7-32`](), [`Examples & Utilities/city_preview.py:1-11`](), [`Examples & Utilities/city_preview.py:21-38`]().

---

# Page: Minimap Rendering

# Minimap Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/README.md](Examples & Utilities/README.md)
- [Examples & Utilities/city_minimaps.py](Examples & Utilities/city_minimaps.py)

</details>



## Purpose and Scope

The `city_minimaps.py` script is a command-line utility designed to generate a comprehensive suite of 128x128 pixel minimaps from a parsed SimCity 2k (`.sc2`) city file [Examples & Utilities/README.md:19-20](). It replicates and extends the minimap functionality found in the original game UI, outputting individual PNG images for infrastructure networks (roads, rails, subways, water pipes, power lines), zoning layouts, building types, and simulation metrics (traffic, pollution, land value, crime, fire power, police power, population density, growth rate) [Examples & Utilities/README.md:27-47](). All visualizations rely on colour indices mapped directly from the master palette (`PAL_MSTR.BMP`) [Examples & Utilities/README.md:24]().

Sources: `Examples & Utilities/README.md`, `Examples & Utilities/city_minimaps.py`

---

## Command-Line Interface and Execution

The script is invoked via Python with mandatory arguments specifying the input city file, the destination output directory for the generated PNGs, and the path to the master palette file [Examples & Utilities/city_minimaps.py:12-19]().

```bash
python city_minimaps.py -i <INFILE> -o <OUTDIR> -p <PALETTE_PATH> [-d]
```

### Argument Reference
* `-i`, `--input`: Path to the input `.sc2` file [Examples & Utilities/README.md:22]() / [Examples & Utilities/city_minimaps.py:14]()
* `-o`, `--output`: Target directory where individual minimap PNG files will be written (existing files are overwritten) [Examples & Utilities/README.md:23]() / [Examples & Utilities/city_minimaps.py:15]()
* `-p`, `--palette`: Full path to the `PAL_MSTR.BMP` file required for colour lookup [Examples & Utilities/README.md:24]() / [Examples & Utilities/city_minimaps.py:16]()
* `-d`, `--debug`: Enables generation of specialized debug minimaps that do not exist in the retail game [Examples & Utilities/README.md:25]() / [Examples & Utilities/city_minimaps.py:17]()

Sources: `Examples & Utilities/README.md`, `Examples & Utilities/city_minimaps.py`

---

## Core Minimap Generation Functions

The script coordinates several modular rendering functions, each taking a parsed `City` instance, a palette reference, and optionally a base image to overlay data onto [Examples & Utilities/city_minimaps.py:25-142]().

### Base Minimap ("Structures")
`draw_base_minimap(city, palette, rog=False)` constructs the fundamental 128x128 RGBA image representing the terrain, water bodies, trees, rubble, and built structures [Examples & Utilities/city_minimaps.py:25-38](). Altitude values on dry land are clamped and mapped to a gradient of dirt palette indices [Examples & Utilities/city_minimaps.py:51-52]().

```python
colour_palette = {"trees": 67, "buildings": 0, "water": 98, "rubble": 53}
dirt = [129, 128, 127, 126, 125, 124, 123, 122, 121, 120, 119, 118, 117, 116]
```
*[Examples & Utilities/city_minimaps.py:36-37]()*

### Zone Minimap
`draw_zones_minimap(city, palette, base_minimap)` copies the base structures image and overlays zones using specific palette assignments for residential (indices 59), commercial (index 92), and industrial (index 50) zones [Examples & Utilities/city_minimaps.py:57-80]().

### Overlay Minimap (Metrics and Pollution)
`draw_overlay_minimap(city, palette, base_minimap, overlay="traffic")` handles metric-based heatmaps (traffic, pollution, land value, crime, police coverage, fire coverage, density) [Examples & Utilities/city_minimaps.py:83-110](). Values are binned into 16 discrete levels using gradient palette indices (`155` to `171`) [Examples & Utilities/city_minimaps.py:95-104]().

### Network Minimap
`draw_network_minimap(city, palette, base_minimap, network_type="roads")` filters building IDs matching specific infrastructure networks (roads, rails, subways, tunnels) and highlights corresponding tiles with maximum intensity palette indices (`255`) [Examples & Utilities/city_minimaps.py:112-139]().

Sources: `Examples & Utilities/city_minimaps.py`

---

## Architecture and Data Flow

The following diagram illustrates how the command-line arguments and input files flow through `city_minimaps.py` functions to produce Pillow image outputs.

```mermaid
graph TD
    CLI["parse_command_line()"] -->|"-i, -o, -p, -d"| Main["city_minimaps.py Execution"]
    Main -->|Load SC2| CityObj["sc2_parse.py City Object"]
    Main -->|Load Palette| Palette["PAL_MSTR.BMP Palette Data"]
    
    CityObj --> Base["draw_base_minimap()"]
    Palette --> Base
    
    Base --> Zone["draw_zones_minimap()"]
    Base --> Net["draw_network_minimap()"]
    Base --> Over["draw_overlay_minimap()"]
    Base --> Util["draw_utility_minimap()"]
    
    Zone --> PNG["PNG Files Output Directory"]
    Net --> PNG
    Over --> PNG
    Util --> PNG
```
*Figure 1: Minimap generation data flow.*

Sources: `Examples & Utilities/city_minimaps.py`, `Examples & Utilities/README.md`

---

## Code Entity Mapping Diagram

This diagram bridges natural language minimap concepts to the specific Python functions and data structures defined within `city_minimaps.py` and `sc2_parse.py`.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
    A["Structures / Terrain Map"]
    B["Zone Allocation Map"]
    C["Traffic & Pollution Overlays"]
    D["Road and Rail Networks"]
    end

    subgraph "Code Entity Space"
    A --> E["draw_base_minimap()"]
    B --> F["draw_zones_minimap()"]
    C --> G["draw_overlay_minimap()"]
    D --> H["draw_network_minimap()"]

    E --> I["city.tilelist"]
    F --> I
    G --> I
    H --> I

    I --> J["Tile Model"]
    J --> K["tile.building"]
    J --> L["tile.zone"]
    J --> M["tile.traffic / tile.pollution"]
    end
```
*Figure 2: Mapping natural language minimap types to `city_minimaps.py` implementation functions.*

Sources: `Examples & Utilities/city_minimaps.py`

---

# Page: Command-Line Utilities

# Command-Line Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/README.md](Examples & Utilities/README.md)

</details>



The OpenCity2k repository provides a suite of command-line utilities located in the `Examples & Utilities/` directory [Examples & Utilities/README.md:1-2](). These scripts serve as both standalone tools for inspecting, editing, and converting city files, scenarios, and assets, as well as reference implementations demonstrating how to interact with the core data model and parsers.

```mermaid
graph TD
    CLI[""Command-Line Utilities""] --> Report[""city_report.py""]
    CLI --> Tools[""city_tools.py""]
    CLI --> Scenario[""scenario_tools.py""]
    CLI --> News[""make_news.py""]
    Report --> CoreParser[""sc2_iff_parse.py""]
    Tools --> Serializer[""sc2_serialize.py""]
    Scenario --> ScenarioMod[""Scenario Class""]
    News --> DataUSA[""data_usa_parse.py""]
```
*Figure 1: CLI Utilities to Code Entity Mapping*
Sources: [Examples & Utilities/README.md:1-74]()

---

## 5.1 City Inspection and Editing

City inspection and modification scripts allow developers and users to read summary metrics from `.sc2` files and perform targeted write operations such as adjusting funds, changing simulation modes, or fixing terrain offsets [Examples & Utilities/README.md:5-18, 48-56]. 

For comprehensive documentation on reporting metrics, read-modify-write workflows, and terrain correction flags, see [City Inspection and Editing](#5.1).

Sources: [Examples & Utilities/README.md:5-56]()

---

## 5.2 Scenario Tools

Scenario manipulation utilities handle the reading, exporting, and authoring of SimCity 2000 scenario files (`.sc2`/`.scn`). They manage embedded PICT graphics data, scenario descriptions, and the 17 distinct win conditions required by the game engine [Examples & Utilities/README.md:65-74].

```mermaid
graph TD
    InputSC2[""Input .sc2 File""] --> ScenarioTools[""scenario_tools.py""]
    ScenarioTools --> ExtractPICT[""Extract PICT Image (-s)""]
    ScenarioTools --> AuthorScenario[""Author New Scenario (-n -c -d -t)""]
    AuthorScenario --> OutputSCN[""Output Scenario File (-o)""]
```
*Figure 2: Scenario Tools Execution Flow*
Sources: [Examples & Utilities/README.md:65-74]()

For details on win condition arrays and image embedding, see [Scenario Tools](#5.2).

Sources: [Examples & Utilities/README.md:65-74]()

---

## 5.3 Text and Newspaper Data

Text extraction utilities parse original game assets from `TEXT_USA` and `DATA_USA` container files (`.DAT`/`.IDX`), converting proprietary text tables into structured JSON. The newspaper generation script uses these parsed records to dynamically assemble headlines, text bodies, and simulated mayor news articles [Examples & Utilities/README.md:57-64].

For full details on text parsing pipelines and news generation syntax, see [Text and Newspaper Data](#5.3).

Sources: [Examples & Utilities/README.md:57-64]()

---

# Page: City Inspection and Editing

# City Inspection and Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/city_report.py](Examples & Utilities/city_report.py)
- [Examples & Utilities/city_tools.py](Examples & Utilities/city_tools.py)

</details>



This section covers the command-line utilities provided in the `Examples & Utilities/` directory for inspecting city metadata (`city_report.py`) and performing read-modify-write operations (`city_tools.py`). These scripts serve as reference implementations for interacting with the core parsing engine (`sc2_parse.py`) to extract diagnostic summaries or mutate internal simulation parameters and terrain states.

---

## 1. City Diagnostic Reporting (`city_report.py`)

The `city_report.py` utility parses an `.sc2` or `.scn` city file and outputs a detailed text summary of the city's current macroeconomic status, demographics, environmental conditions, and historical graph records.

### Implementation and Date Calculation

The script uses `argparse` to accept a single required input path and instantiates a `sc2p.City` object to parse the container format [Examples & Utilities/city_report.py:8-36](). 

A key utility function in `city_report.py` is `convert_data(base_year, cycles)` [Examples & Utilities/city_report.py:15-29](). SimCity 2000 uses a custom calendar where a simulated year consists of 300 days, split evenly into 12 months of 25 days each. The function translates total simulation `cycles` (days elapsed) into a calendar date:

```python
year = (cycles // 300) + base_year
days_passed_year = (cycles - ((year - base_year) * 300))
month = days_passed_year // 25 + 1
day = days_passed_year - ((month - 1) * 25) + 1
```

The script maps numerical weather identifiers (`weatherTrend`) to descriptive strings using a lookup dictionary covering codes from `0x00` (Cold) to `0x0B` (Tornado) [Examples & Utilities/city_report.py:37-50](). It also iterates over standard simulation time-series graphs such as `City Size`, `Residents`, `GNP`, and `Fed Rate` [Examples & Utilities/city_report.py:51-66]().

### Data Flow: Inspection Pipeline

```mermaid
graph TD
    A["CLI Argument Parsing\nparse_command_line()"] --> B["File Loading\nsc2p.City.create_city_from_file()"]
    B --> C["Date Conversion\nconvert_data()"]
    B --> D["Attribute Extraction\ncity.city_attributes"]
    B --> E["Graph Sampling\ncity.graphs"]
    C --> F["Console Summary Output"]
    D --> F
    E --> F
```
*Sources: [Examples & Utilities/city_report.py:1-67]()*

---

## 2. City Modification and Batch Editing (`city_tools.py`)

The `city_tools.py` script provides a command-line interface for modifying city attributes and saving the results back to disk. It handles tasks such as modifying treasury funds, toggling game modes, altering pause states, and repairing terrain cursor offsets.

### Command-Line Arguments and Attribute Mapping

The script defines options via `argparse` in `parse_command_line()` [Examples & Utilities/city_tools.py:9-19]():
- `-i`, `--input`: Input city file (required)
- `-o`, `--output`: Output file destination (required)
- `-m`, `--money`: Sets `city.city_attributes["TotalFunds"]` (clamped to a 32-bit signed integer maximum) [Examples & Utilities/city_tools.py:13, 46-47]()
- `-t`, `--terrain`: Sets `city.simulator_settings["GameMode"]` to `0` (terrain edit mode) [Examples & Utilities/city_tools.py:14, 48-49]()
- `-p`, `--pause`: Sets `city.game_settings["GameSpeed"]` to `1` [Examples & Utilities/city_tools.py:15, 50-51]()
- `-n`, `--no-sound`: Mutes audio by setting `UserSoundOn` and `UserMusicOn` to `0` [Examples & Utilities/city_tools.py:16, 52-54]()
- `--fix-offset`: Executes `remove_water_depth_land(city)` [Examples & Utilities/city_tools.py:17, 55-56]()

### Terrain Offset Repair (`--fix-offset`)

When editing terrain across multiple legacy versions or using external editors, SimCity 2000's internal state can occasionally desynchronize, causing the mouse cursor to drift relative to rendered tiles. This is typically caused by incorrect water depth values assigned to land tiles that contain no water.

The `remove_water_depth_land(city)` function iterates through all tiles in `city.tilelist` and clamps the `water_depth` to match the tile's `altitude` whenever the tile is not designated as water [Examples & Utilities/city_tools.py:22-34]():

```python
def remove_water_depth_land(city):
    for tile in city.tilelist.values():
        if tile.is_water:
            tile.water_depth = tile.altitude
```

### Data Flow: Modification and Serialization Pipeline

```mermaid
graph TD
    A["CLI Arguments\nparse_command_line()"] --> B["City Initialization\nsc2p.City()"]
    B --> C["Load File\ncreate_city_from_file()"]
    C --> D{"Conditional Flags"}
    D -->|"--money"| E["Update TotalFunds\ncity.city_attributes"]
    D -->|"--terrain"| F["Update GameMode\ncity.simulator_settings"]
    D -->|"--pause"| G["Update GameSpeed\ncity.game_settings"]
    D -->|"--fix-offset"| H["Execute Routine\nremove_water_depth_land()"]
    E --> I["Serialize & Save\nsc2p.City.save_city()"]
    F --> I
    G --> I
    H --> I
```
*Sources: [Examples & Utilities/city_tools.py:1-58]()*

---

# Page: Scenario Tools

# Scenario Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Examples & Utilities/scenario_tools.py](Examples & Utilities/scenario_tools.py)

</details>



## Purpose and Scope

The scenario tools module (`Examples & Utilities/scenario_tools.py`) provides a command-line interface (CLI) for inspecting existing SimCity 2000 scenario files (`.scn`), exporting their embedded PICT preview images, and authoring new scenarios from standard city saves (`.sc2`) by embedding custom descriptive texts, selection screen texts, exactly 17 win conditions, and 63x63 PICT graphics. 

Sources: [Examples & Utilities/scenario_tools.py:1-118]()

---

## Command-Line Interface and Options

The script utilizes Python's `argparse` library to process parameters for both scenario inspection and creation modes [Examples & Utilities/scenario_tools.py:12-23](). 

| Flag | Argument Dest | Description | Required? |
| :--- | :--- | :--- | :--- |
| `-i`, `--input` | `input_file` | Path to input `.sc2` or `.scn` file. Used as a base for new scenarios or inspected directly. | **Yes** [Examples & Utilities/scenario_tools.py:14]() |
| `-o`, `--output` | `output_path` | File path to save a newly authored scenario (`.scn`). | Required for creation [Examples & Utilities/scenario_tools.py:15]() |
| `-s`, `--save-img` | `output_image` | Directory path to export the embedded scenario PICT image as a PNG file. | No [Examples & Utilities/scenario_tools.py:16]() |
| `-n`, `--new-img` | `input_image` | File path and directory for a new 63x63 source image when authoring a scenario. | Required for creation [Examples & Utilities/scenario_tools.py:17]() |
| `-p`, `--palette` | `palette_file` | Path to the master palette file (`PAL_MSTR.BMP` or similar) required for color mapping. | Conditional [Examples & Utilities/scenario_tools.py:18]() |
| `-c`, `--conditions` | `scenario_conditions` | List of 17 integer win conditions for a new scenario. | Required for creation [Examples & Utilities/scenario_tools.py:19]() |
| `-d`, `--desc-text` | `desc_text` | Detailed descriptive text string explaining the scenario background. | Required for creation [Examples & Utilities/scenario_tools.py:20]() |
| `-t`, `--text` | `text` | Scenario selection screen text string. | Required for creation [Examples & Utilities/scenario_tools.py:21]() |

Sources: [Examples & Utilities/scenario_tools.py:12-23]()

---

## Execution Modes

The script automatically branches based on whether the loaded file is already a scenario (`.scn`) or a base city (`.sc2` lacking scenario chunks) [Examples & Utilities/scenario_tools.py:46]().

### 1. Inspection and Export Mode
When an existing scenario file is loaded, the script reads and prints the embedded scenario text, descriptive text, and the 17 win conditions to standard output [Examples & Utilities/scenario_tools.py:101-108](). If the `-s` / `--save-img` argument is supplied alongside a valid palette file, the embedded PICT graphic is decoded via `scenario.pict_to_img(palette)` and saved to the target directory as `pict_<city_name>.png` [Examples & Utilities/scenario_tools.py:110-117]().

### 2. Authoring and Creation Mode
When a base `.sc2` file is passed (or a city lacking scenario structures), the script enters creation mode, enforcing strict validation checks before writing a new `.scn` file [Examples & Utilities/scenario_tools.py:46-73]():
* **Image Dimensions:** The input image (`--new-img`) must be precisely `63x63` pixels [Examples & Utilities/scenario_tools.py:59-60]().
* **Win Conditions:** Exactly 17 integer conditions must be supplied via `--conditions` [Examples & Utilities/scenario_tools.py:63-64]().
* **Metadata:** Both text parameters (`--text`, `--desc-text`) and a valid palette (`--palette`) must be provided [Examples & Utilities/scenario_tools.py:69-72]().

Once validated, a new `sc2p.Scenario` object is instantiated, populated with text metadata and conditions, and the image is converted using `city.scenario.img_to_pict(new_image, pal)` before serializing the complete city package via `city.save_city(out_path)` [Examples & Utilities/scenario_tools.py:74-95]().

Sources: [Examples & Utilities/scenario_tools.py:46-118]()

---

## Architecture and Data Flow

The following diagrams illustrate the control flow and object interactions within `scenario_tools.py` during both inspection and creation workflows.

### Scenario Tool Execution Flow
```mermaid
graph TD
    A["parse_command_line()"] --> B["City()"]
    B --> C["create_city_from_file(filename)"]
    C --> D{"Is .sc2 or missing scenario?"}
    
    D -- "Yes (Creation Mode)" --> E["Validate Image Size (63x63)"]
    E --> F["Validate 17 Win Conditions"]
    F --> G["Parse Palette (imgp.parse_palette)"]
    G --> H["Attach Scenario Object (sc2p.Scenario)"]
    H --> I["Convert Image (img_to_pict)"]
    I --> J["Save City (.scn) (city.save_city)"]
    
    D -- "No (Inspection Mode)" --> K["Extract Text and Conditions"]
    K --> L{"--save-img specified?"}
    L -- "Yes" --> M["Convert PICT to Image (pict_to_img)"]
    M --> N["Save PNG to Disk"]
    L -- "No" --> O["Print Details to Console"]
```
Sources: [Examples & Utilities/scenario_tools.py:12-118]()

### Component Relationship Mapping
```mermaid
graph TD
    subgraph "CLI Interface"
        CLI["scenario_tools.py"]
    end

    subgraph "Parser Modules"
        SC2P["sc2_parse.py: City & Scenario"]
        IMGP["image_parse.py: parse_palette"]
    end

    subgraph "Core Data Models"
        MOD_SCEN["sc2p.Scenario"]
        MOD_CITY["sc2p.City"]
    end

    CLI -->|Calls| SC2P
    CLI -->|Calls| IMGP
    SC2P --> MOD_CITY
    MOD_CITY --> MOD_SCEN
    IMGP -->|Supplies Palette| MOD_SCEN
```
Sources: [Examples & Utilities/scenario_tools.py:1-118](), [sc2_parse.py]()

---

# Page: Text and Newspaper Data

# Text and Newspaper Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Data Parsing Scripts/data_usa_parse.py](Data Parsing Scripts/data_usa_parse.py)
- [Data Parsing Scripts/text_usa_parse.py](Data Parsing Scripts/text_usa_parse.py)
- [Examples & Utilities/make_news.py](Examples & Utilities/make_news.py)
- [__init__.py](__init__.py)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details for handling game text and generating dynamic newspaper articles in OpenCity2k. It focuses on asset extraction scripts (`text_usa_parse.py` and `data_usa_parse.py`) that parse raw `.DAT` and `.IDX` binary files from Maxis SimCity 2000 data structures, as well as the procedural newspaper article generation engine (`make_news.py`).

---

## 1. Text Asset Extraction (`text_usa_parse.py`)

The `text_usa_parse.py` script is responsible for unpacking static game strings, dialogs, and interface text from `TEXT_USA.DAT` using index pointers provided in `TEXT_USA.IDX` [Data Parsing Scripts/text_usa_parse.py:11-44]().

### Indexing and Parsing Mechanics
The `.IDX` file contains a sequence of 8-byte structures where the first 4 bytes represent the `segment_id` (little-endian integer) and the next 4 bytes denote the starting byte offset or segment length specifier [Data Parsing Scripts/text_usa_parse.py:24-27](). 

The core extraction routine `parse_text_usa(raw_file, raw_index_file)` calculates segment lengths by evaluating adjacent offsets, slicing `TEXT_USA.DAT` accordingly, and decoding the binary payloads into ASCII string wrappers using a named tuple structure `text(offset, raw_data, string)` [Data Parsing Scripts/text_usa_parse.py:11-44](). Extracted dictionaries can then be written to disk via `save_text(output_file, text)` [Data Parsing Scripts/text_usa_parse.py:47-57]().

### Diagram: Text Asset Pipeline (Natural Language to Code Entities)

```mermaid
graph TD
    A["TEXT_USA.IDX"] -->|Read4ByteChunks| B["parse_text_usa()"]
    C["TEXT_USA.DAT"] -->|SliceByOffset| B
    B -->|ConstructNamedTuple| D["text(offset, raw_data, string)"]
    D -->|FormatAndWrite| E["save_text()"]
    
    sub: "Code Entities"
    style B fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Sources: [Data Parsing Scripts/text_usa_parse.py:11-57]()*

---

## 2. Newspaper Tokenization and Data Parsers (`data_usa_parse.py`)

SimCity 2000 stores compressed newspaper templates, token expansions, and story metadata in data bundles parsed by `data_usa_parse.py`. 

### Token Lookup Tables
Text segments are heavily compressed using static token replacement dictionaries. The `token_lookup_table` maps single-byte byte codes to common English letter pairs, punctuation, and macro placeholders such as `{CITYNAME}`, `{TEAMNAME}`, and `{MAYORNAME}` [Data Parsing Scripts/data_usa_parse.py:10-266]().

```python
token_lookup_table = OrderedDict([
    (0x0, 'None'),
    (0x01, 'th'),
    ...
    (0x3d, '{CITYNAME}'),
    (0x3e, '{TEAMNAME}'),
    ...
    (0x7e, '{MAYORNAME}'),
])
```

Additionally, `bracket_contents` maps categorical header indices to specific story types such as weather, science, founding events, and business reports [Data Parsing Scripts/data_usa_parse.py:268-277]().

*Sources: [Data Parsing Scripts/data_usa_parse.py:10-277]()*

---

## 3. Procedural Article Generation (`make_news.py`)

The `make_news.py` utility consumes parsed token datasets to simulate the game's dynamic newspaper generator (`The SimCity Times`), producing context-aware headlines and body texts based on city simulation variables [Examples & Utilities/make_news.py:28-55]().

### Article Pipeline Execution
1. **Story Selection**: `generate_story()` receives raw token structures and a specific `story_type` index, fetching a randomized base template string from the target category group [Examples & Utilities/make_news.py:28-33]().
2. **Template Variable Expansion**: `tokens_fill()` recursively evaluates bracketed tokens (`{...}`) within the headline and body string, delegating actual lookups to `token_lookup()` [Examples & Utilities/make_news.py:107-121]().
3. **Number Replacement**: `number_replace()` dynamically injects bounded randomized integers or economic multipliers determined by metrics like `fed_rate` [Examples & Utilities/make_news.py:160-171]().
4. **Formatting**: `format_story()` and `format_headline()` clean up punctuation, handle title-casing rules for contractions (e.g., preserving single quotes like `We've`), and translate pseudo-dashes into paragraph breaks or sentence structures [Examples & Utilities/make_news.py:57-103]().

### Diagram: Newspaper Generation Flow (Natural Language Space to Code Entities)

```mermaid
graph TD
    A["RawJSONTokens"] -->|PassTo| B["generate_story()"]
    B -->|SplitHeadlineAndBody| C["tokens_fill()"]
    C -->|LookupTokens| D["token_lookup()"]
    C -->|InjectVariables| E["number_replace()"]
    E -->|ApplyTypographyRules| F["format_story()"]
    F -->|ReturnCompleteArticle| G["FinalNewspaperString"]
    
    sub: "Code Entities"
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Sources: [Examples & Utilities/make_news.py:28-171]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [image_parse.py](image_parse.py)
- [sc2_iff_parse.py](sc2_iff_parse.py)
- [sc2_parse.py](sc2_parse.py)

</details>



## Purpose and Scope
This page defines core codebase and domain-specific terms used throughout OpenCity2k. It covers low-level IFF container headers, file identification tags, game data chunks, sprite compression formats, image rendering modes, data structures, and spatial heuristics. Each term includes code pointers to relevant implementation files to bridge natural language concepts with concrete Python entities.

---

## 1. File Containers and IFF Headers

### IFF
**Interchange File Format**: A generic container standard used by SimCity 2000 for `.sc2` city files, `.scn` scenarios, and `.mif` tilesets. Files consist of a sequence of chunks preceded by an 8-byte header specifying a 4-character ID and a 32-bit big-endian length.
- **Sources:** `sc2_iff_parse.py:41-93` []()

### FORM
The standard IFF container magic bytes (`b"FORM"`) found at the beginning of uncompressed SimCity 2000 city (`.sc2`) files.
- **Sources:** `sc2_iff_parse.py:61-75` []()

### SCDH
The 4-byte sub-header identifier (`b"SCDH"`) located immediately after the initial FORM size field in valid `.sc2` city files.
- **Sources:** `sc2_iff_parse.py:64-82` []()

### SC2K
The file type identifier (`b"SC2K"`) found inside `.mif` tileset files, confirming the resource matches SimCity 2000 specs.
- **Sources:** `sc2_iff_parse.py:90-92` []()

---

## 2. Compression and Utilities

### RLE
**Run-Length Encoding**: A lossless compression scheme used to compress city data chunks within `.sc2` files. 
- **Sources:** `README.md:21-22` [], `sc2_iff_parse.py:1-363` []()

---

## 3. City Data Chunks

### CNAM
**City Name**: A 32-byte chunk storing the name of the city in plaintext.
- **Sources:** `sc2_iff_parse.py:7` []()

### MISC
**Miscellaneous City Data**: A massive 4,800-byte chunk containing global city attributes, financial structures, simulation settings, neighbor connections, and building counts.
- **Sources:** `sc2_iff_parse.py:7` []()

### ALTM
**Altitude**: A 32,768-byte chunk (128x128 tiles × 2 bytes per tile) storing water depth and terrain elevation bits.
- **Sources:** `sc2_iff_parse.py:7` [], `sc2_parse.py:130-134` []()

### XTER
**Terrain**: A 16,384-byte chunk (128x128 tiles × 1 byte) storing base terrain types (e.g., grass, water, trees, dirt).
- **Sources:** `sc2_iff_parse.py:7` [], `sc2_parse.py:131-135` []()

### XZON
**Zones**: A 16,384-byte chunk defining zoning types (residential, commercial, industrial) and zone corner flags.
- **Sources:** `sc2_iff_parse.py:8` [], `sc2_parse.py:141-143` []()

### XUND
**Underground**: A 16,384-byte chunk tracking underground networks like subways, pipes, and subterranean tunnels.
- **Sources:** `sc2_iff_parse.py:8` []()

### XBLD
**Buildings**: A 16,384-byte chunk containing building references and structural placement metadata across the grid.
- **Sources:** `sc2_iff_parse.py:7` []()

### XTXT
**Text**: A 16,384-byte chunk storing custom user-placed text or sign labels.
- **Sources:** `sc2_iff_parse.py:8` []()

### XBIT
**Bit Flags**: A 16,384-byte chunk storing tile-level boolean flags such as powered, watered, on-fire, or polluted states.
- **Sources:** `sc2_iff_parse.py:8` []()

### XLAB
**Labels**: A 6,400-byte chunk holding map label strings and coordinate anchors.
- **Sources:** `sc2_iff_parse.py:8` []()

### XMIC
**Microsim**: A 1,200-byte chunk storing internal micro-simulation state parameters.
- **Sources:** `sc2_iff_parse.py:8` []()

### XTHG
**Things**: A 480-byte chunk containing dynamic map entities (disasters, monsters, vehicles, and floating animations).
- **Sources:** `sc2_iff_parse.py:9` []()

### XGRP
**Group**: A 3,328-byte chunk storing grouping information for multi-tile structures or transit networks.
- **Sources:** `sc2_iff_parse.py:10` []()

### PICT
**Picture**: An optional scenario chunk storing embedded PICT graphics used in newspaper articles, briefing windows, or scenario screens.
- **Sources:** `sc2_iff_parse.py:10` []()

### SCEN
**Scenario**: An optional scenario chunk containing win/loss conditions, parameters, and scenario metadata.
- **Sources:** `sc2_iff_parse.py:10` []()

### MIFF
**Map Image File Format**: The custom IFF-based container format used by SimCity 2000 tilesets (`.mif`).
- **Sources:** `sc2_iff_parse.py:32-37` [], `tileset_parse.py:43-46` []()

---

## 4. Simulation and Domain Concepts

### microsim
**Micro-simulation**: Detailed subsystem calculations running for specific simulated entities (such as individual buildings, traffic agents, or power grids) managed via `microsim_state`.
- **Sources:** `sc2_parse.py:36` []()

### minimap
**Minimap**: A reduced-resolution grid representation tracking macro-level city metrics (such as traffic, pollution, land value, crime, police coverage, and fire safety). Stored as `Minimap` instances within `City`.
- **Sources:** `sc2_parse.py:59-67` []()

### groundcover
**Groundcover**: Surface tile extras such as trees, rubble, and radioactive zones mapped in `self.groundcover`.
- **Sources:** `sc2_parse.py:41` []()

### things
**Things**: Dynamic, non-static entities placed on the map (e.g., disasters, fires, police cars, monsters, and animated sprites) stored in `self.things`.
- **Sources:** `sc2_parse.py:42` []()

---

## 5. Graphics and Rendering

### row mode
**Row Mode**: Control codes embedded in SC2K sprite data segments that dictate how pixel drawing loops interpret incoming byte streams (e.g., skipping pixels, drawing solid spans, or applying transparent runs).
- **Sources:** `image_parse.py:102-125` []()

### colour cycling
**Colour Cycling**: Palette-based animation technique where specific color index ranges are rotated cyclically to create animated effects (such as flowing water or flashing lights) without modifying sprite pixel data.
- **Sources:** `README.md:60-64` []()

### palette dict
**Palette Dictionary**: A lookup structure generated from `PAL_MSTR.BMP` that maps raw indices to RGB tuples for sprite rendering.
- **Sources:** `image_parse.py:171-176` []()

### left corner
**Left Corner**: A spatial detection heuristic used to identify the root tile of multi-tile buildings based on coordinate offsets and `Data/buildings.py` structural footprints.
- **Sources:** `sc2_parse.py:141-143` [], `Data/buildings.py` []()

---

## 6. Architectural Mapping: Domain Terms to Code Entities

```mermaid
graph TD
    A["Domain Concept"] -->|Parsed by| B["Code Entity / File"]
    
    subgraph Natural Language Space
        N1["IFF Container"]
        N2["MISC Chunk"]
        N3["ALTM / XTER Layers"]
        N4["Sprite Row Modes"]
        N5["Minimaps"]
    end
    
    subgraph Code Entity Space
        C1["sc2_iff_parse.check_file()"]
        C2["sc2_iff_parse.SC2_SIZE_DICT"]
        C3["City.create_tilelist()"]
        C4["image_parse.create_image()"]
        C5["City.create_minimaps()"]
    end
    
    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
    N5 -.-> C5
```
*Sources: `sc2_iff_parse.py:7-93` [], `image_parse.py:12-125` [], `sc2_parse.py:76-143` []*

```mermaid
graph TD
    S["Serialization & Assets"] -->|Implemented in| F["Module Functions"]
    
    subgraph Domain Concepts
        D1["RLE Compression"]
        D2["Palette Cycling"]
        D3["Left Corner Detection"]
        D4["Things & Groundcover"]
    end
    
    subgraph Code Functions
        E1["sc2_iff_parse.py"]
        E2["image_parse.parse_palette()"]
        E3["sc2_parse.py (City class)"]
        E4["sc2_parse.py (Tile class)"]
    end
    
    D1 -.-> E1
    D2 -.-> E2
    D3 -.-> E3
    D4 -.-> E4
```
*Sources: `sc2_iff_parse.py:1-363` [], `image_parse.py:128-176` [], `sc2_parse.py:15-143` []*