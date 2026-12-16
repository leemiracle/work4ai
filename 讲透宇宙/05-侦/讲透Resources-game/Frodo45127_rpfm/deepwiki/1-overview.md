<!-- source: DeepWiki mcp.deepwiki.com · repo Frodo45127/rpfm · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/builds/qt_rpfm_extensions.lib](3rdparty/builds/qt_rpfm_extensions.lib)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Changelog.md](Changelog.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [icons/gs_big_ph.png](icons/gs_big_ph.png)
- [icons/gs_ph.png](icons/gs_ph.png)
- [rpfm_extensions/Cargo.toml](rpfm_extensions/Cargo.toml)
- [rpfm_extensions/src/lib.rs](rpfm_extensions/src/lib.rs)
- [rpfm_lib/Cargo.toml](rpfm_lib/Cargo.toml)
- [rpfm_ui/Cargo.toml](rpfm_ui/Cargo.toml)
- [rpfm_ui_common/Cargo.toml](rpfm_ui_common/Cargo.toml)

</details>



***Rusted PackFile Manager*** (RPFM) is a high-performance, cross-platform modding tool for Total War games, developed in Rust and Qt6 [README.md:1-3](). It serves as a modern successor to the original PackFile Manager (PFM), providing advanced capabilities for editing PackFiles, DB Tables, Loc files, and various proprietary binary formats used by the Total War engine.

The project is structured as a modular workspace, separating low-level binary parsing from high-level modding logic and the graphical user interface [Cargo.toml:1-16]().

### Core Architecture

RPFM utilizes a client-server architecture to decouple the heavy lifting of file processing from the user interface [Changelog.md:25-25](). This allows the backend to handle complex operations like global searching and diagnostics without blocking the UI thread.

#### System Component Mapping
The following diagram illustrates how high-level system concepts map to specific crates and code entities within the RPFM workspace.

**RPFM System Architecture**
```mermaid
graph TD
    subgraph "Frontend Space (rpfm_ui)"
        A["AppUI (Main Window)"] --> B["websocket_loop"]
        C["PackFileContentsUI (Tree View)"]
        D["TableView (DB/Loc Editor)"]
    end

    subgraph "Communication Layer (rpfm_ipc)"
        B <--> E["Command / Response Enums"]
    end

    subgraph "Backend Space (rpfm_server)"
        E <--> F["background_loop"]
        F --> G["Session Management"]
        F --> H["MCP (Model Context Protocol)"]
    end

    subgraph "Logic & Data Space"
        G --> I["rpfm_extensions"]
        I --> J["rpfm_lib"]
    end

    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [Cargo.toml:1-16](), [rpfm_ui/Cargo.toml:27-32](), [rpfm_extensions/src/lib.rs:11-17](), [Changelog.md:11-12]().

### Crate Ecosystem

The RPFM workspace is divided into several specialized crates:

| Crate | Responsibility |
| :--- | :--- |
| `rpfm_lib` | Low-level binary I/O, schema-based decoding, and PackFile serialization [rpfm_lib/Cargo.toml:2-3](). |
| `rpfm_extensions` | High-level modding workflows: diagnostics, global search, and dependencies [rpfm_extensions/src/lib.rs:11-16](). |
| `rpfm_server` | The backend process that manages state and executes commands [Changelog.md:25-25](). |
| `rpfm_ipc` | Protocol definitions for communication between the UI and Server [Cargo.toml:38-38](). |
| `rpfm_ui` | The Qt6-based graphical user interface [rpfm_ui/Cargo.toml:1-4](). |
| `rpfm_ui_common` | Shared UI logic and translation (Fluent) support [rpfm_ui_common/Cargo.toml:2-3](). |

For a detailed breakdown of crate interactions, see [Workspace Structure and Crate Relationships](#1.2).

### Data Processing Pipeline

When RPFM interacts with game data, it follows a layered approach from raw bytes to a structured UI representation.

**Data Flow: Binary to UI**
```mermaid
graph LR
    subgraph "rpfm_lib"
        RAW["Raw Bytes"] --> RFILE["RFile Struct"]
        RFILE --> SCHEMA["Schema Decoder"]
        SCHEMA --> TABLE["TableInMemory"]
    end

    subgraph "rpfm_extensions"
        TABLE --> DIAG["Diagnostics Engine"]
        TABLE --> DEPS["Dependencies Cache"]
    end

    subgraph "rpfm_ui"
        TABLE --> QMODEL["QStandardItemModel"]
        QMODEL --> VIEW["TableView"]
    end
```
**Sources:** [rpfm_extensions/src/lib.rs:20-40](), [rpfm_ui/Cargo.toml:59-64]().

### Supported Games and Formats

RPFM supports a wide range of Total War titles, from older entries like Shogun 2 (including `.wav` support) to modern titles like Warhammer 3 [Changelog.md:130-133](). It handles complex formats including:
* **DB and Loc Tables:** Core game data and localization.
* **RigidModel:** 3D assets (v6, v7, v8) [Changelog.md:79-79]().
* **ESF:** Campaign startpos and save files [Changelog.md:50-50]().
* **DDS:** Image assets via the `image` crate [Changelog.md:80-80]().

### Getting Started and Development

To begin using or contributing to RPFM, you must first set up the environment. RPFM supports Windows, Linux (including Flatpak and AUR), and is currently expanding macOS support [README.md:11-16]().

* **Building:** The project requires the Rust toolchain (1.81+) and Qt6 [Cargo.toml:21-21](), [README.md:15-15]().
* **Contributing:** Contributions to schemas, documentation, and code are welcome, though the project maintains a "no black magic code" rule and does not use `rustfmt` [CONTRIBUTING.md:1-7]().

For installation and build instructions, see [Getting Started](#1.1).

### Child Pages
* [Getting Started](#1.1) — Installation requirements, platform-specific setup, and build system details.
* [Workspace Structure and Crate Relationships](#1.2) — In-depth look at the Cargo workspace and crate dependencies.

---

