<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 2 Core Library (rpfm_lib) · fetched 2026-11-16 -->

# Core Library (rpfm_lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rpfm_lib/src/error/mod.rs](rpfm_lib/src/error/mod.rs)
- [rpfm_lib/src/files/mod.rs](rpfm_lib/src/files/mod.rs)
- [rpfm_lib/src/files/pack/mod.rs](rpfm_lib/src/files/pack/mod.rs)
- [rpfm_lib/src/lib.rs](rpfm_lib/src/lib.rs)

</details>



The `rpfm_lib` crate is the foundational layer of the Rusted PackFile Manager project. It provides a comprehensive suite of tools for reading, writing, and manipulating binary file formats used by Creative Assembly in the Total War engine from *Empire: Total War* to the latest titles like *Warhammer III* and *Pharaoh* [rpfm_lib/src/lib.rs:11-32]().

As a low-level library, it handles the complexities of binary parsing, schema-based data decoding, game-specific logic, and container management.

## System Architecture Overview

The library is organized into specialized modules that handle different layers of the data pipeline, from raw byte manipulation to high-level game configuration.

### Data Flow and Entity Mapping
The following diagram illustrates how raw data from a `.pack` file is transformed into structured Rust entities within `rpfm_lib`.

**Diagram: From Binary to Decoded Structures**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PackFile["Pack File (.pack)"]
        TableData["DB Table Data"]
        GameConfig["Game Settings"]
    end

    subgraph "Code Entity Space (rpfm_lib)"
        Pack["Pack Struct"]
        RFile["RFile Struct"]
        Schema["Schema (RON)"]
        GameInfo["GameInfo Struct"]
        
        [rpfm_lib/src/files/pack/mod.rs] --> Pack
        [rpfm_lib/src/files/mod.rs] --> RFile
        [rpfm_lib/src/schema/mod.rs] --> Schema
        [rpfm_lib/src/games/mod.rs] --> GameInfo
    end

    PackFile -- "Decoded by" --> Pack
    Pack -- "Contains" --> RFile
    RFile -- "Uses Schema to decode" --> TableData
    GameConfig -- "Represented by" --> GameInfo
```
**Sources:** [rpfm_lib/src/lib.rs:51-62](), [rpfm_lib/src/files/mod.rs:21-40](), [rpfm_lib/src/files/pack/mod.rs:11-21]()

---

## Core Subsystems

### [RFile and Container Abstraction](#2.1)
The `RFile` struct is the central abstraction for every file handled by the library. It manages a state machine (OnDisk, Cached, or Decoded) to support **Lazy Loading**, ensuring that large PackFiles do not consume excessive RAM until a specific file is accessed [rpfm_lib/src/files/mod.rs:21-39](). The `Pack` struct implements the `Container` trait to manage the hierarchy of these files [rpfm_lib/src/files/pack/mod.rs:77-78]().

### [Schema System](#2.2)
Because Total War DB tables are binary blobs without headers, `rpfm_lib` uses an external Schema system. Schemas are stored in `.ron` files and define the structure (fields and types) for different versions of game tables [rpfm_lib/src/lib.rs:94-100]().

### [DB and Loc Table Formats](#2.3)
This subsystem handles the heavy lifting of parsing `db/` tables and `.loc` (localisation) files. It converts raw bytes into a `TableInMemory` structure, supporting complex types like bitwise flags, RGB colors, and sequences [rpfm_lib/src/files/mod.rs:65-71]().

### [Supported Game Formats](#2.4)
Beyond tables, the library supports over 30 specialized formats, including `RigidModel` (3D meshes), `ESF` (save games), `BMD` (map data), and various animation formats like `AnimPack` and `AnimFragment` [rpfm_lib/src/lib.rs:33-47]().

### [Game Registry and Installation Detection](#2.5)
The `games` module contains the `SupportedGames` registry. It identifies which game a PackFile belongs to and detects where games are installed on the user's system (Steam, Epic, etc.) to locate vanilla assets [rpfm_lib/src/lib.rs:58-61]().

### [Assembly Kit Integration](#2.6)
For developers and advanced modders, the library can parse raw XML exports from the Creative Assembly Assembly Kit, allowing RPFM to generate new schemas or compare binary data against official definitions [rpfm_lib/src/lib.rs:64-66]().

---

## Technical Foundations

The library relies on several internal utility modules to provide consistent behavior across all file types:

| Module | Purpose | Key Files |
| :--- | :--- | :--- |
| **Binary** | Low-level `ReadBytes` and `WriteBytes` traits for little-endian I/O. | [rpfm_lib/src/binary/mod.rs]() |
| **Compression** | Handles LZ4, Zlib, and LZMA for PackFiles and BMD maps. | [rpfm_lib/src/compression/mod.rs]() |
| **Encryption** | Decrypts header indices and data for specific game versions (e.g., Arena). | [rpfm_lib/src/encryption/mod.rs]() |
| **Error** | Centralized `RLibError` enum for exhaustive error handling. | [rpfm_lib/src/error/mod.rs]() |

**Diagram: Library Module Dependencies**
```mermaid
graph TD
    subgraph "Core Utilities"
        Binary["binary::ReadBytes"]
        Error["error::RLibError"]
        Compression["compression::Compressible"]
    end

    subgraph "File Logic"
        RFile["files::RFile"]
        Pack["files::pack::Pack"]
        DB["files::db::DB"]
    end

    subgraph "Metadata"
        Schema["schema::Schema"]
        GameInfo["games::GameInfo"]
    end

    Pack --> Binary
    Pack --> Compression
    RFile --> Error
    DB --> Schema
    RFile --> GameInfo
```
**Sources:** [rpfm_lib/src/lib.rs:133-142](), [rpfm_lib/src/error/mod.rs:64-180](), [rpfm_lib/src/files/pack/mod.rs:74-78]()

---

