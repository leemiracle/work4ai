# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy_docs.yaml](.github/workflows/deploy_docs.yaml)
- [.github/workflows/post_release.yaml](.github/workflows/post_release.yaml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitmodules](.gitmodules)
- [book.toml](book.toml)
- [docs/chapter_comp.md](docs/chapter_comp.md)
- [install/README.md](install/README.md)
- [install/linux/arch/rpfm-bin/PKGBUILD](install/linux/arch/rpfm-bin/PKGBUILD)
- [install/linux/arch/rpfm-git/PKGBUILD](install/linux/arch/rpfm-git/PKGBUILD)
- [install/linux/arch/rpfm.desktop](install/linux/arch/rpfm.desktop)
- [install/linux/flatpak/README.md](install/linux/flatpak/README.md)
- [install/linux/flatpak/cargo-sources.json](install/linux/flatpak/cargo-sources.json)
- [install/linux/flatpak/com.github.frodo45127.rpfm.desktop](install/linux/flatpak/com.github.frodo45127.rpfm.desktop)
- [install/linux/flatpak/com.github.frodo45127.rpfm.metainfo.xml](install/linux/flatpak/com.github.frodo45127.rpfm.metainfo.xml)
- [install/linux/flatpak/com.github.frodo45127.rpfm.yaml](install/linux/flatpak/com.github.frodo45127.rpfm.yaml)
- [install/linux/linux_flatpak_release.sh](install/linux/linux_flatpak_release.sh)
- [install/linux/linux_release.sh](install/linux/linux_release.sh)
- [install/macos/README.md](install/macos/README.md)
- [install/windows/post_release.ps1](install/windows/post_release.ps1)
- [install/windows/windows_release.ps1](install/windows/windows_release.ps1)

</details>



This page provides technical documentation for the installation, build system, and first-run configuration of the RPFM (Rusted PackFile Manager) ecosystem. RPFM is a multi-platform suite consisting of a core library, an extensions layer, a background server, and a Qt6-based graphical user interface.

## System Requirements

RPFM requires a modern development environment with specific C++ and Rust toolchains to handle the interop between the Rust logic and the Qt6/KDE C++ UI extensions.

### Core Dependencies
*   **Rust Toolchain**: Stable channel, version 1.81 or superior [docs/chapter_comp.md:10-10]().
*   **Qt Framework**: Qt 6.x [docs/chapter_comp.md:71-71]().
*   **KDE Frameworks 6**: Specifically `KCompletion`, `KIconThemes`, `KTextEditor`, `KXmlGui`, and `KWidgetsAddons` [docs/chapter_comp.md:72-72]().
*   **Build Tools**: CMake, Git (with submodule support), and platform-specific compilers (MSVC for Windows, GCC/Clang for Linux/macOS).

---

## Platform-Specific Setup

### Windows (MSVC)
The Windows build relies on **KDE Craft** to manage C++ dependencies. Craft provides a consistent environment for compiling KDE libraries on Windows.

1.  **Install Windows SDK & Visual Studio 2022**: Ensure the MSVC C++ build tools workload is selected [docs/chapter_comp.md:8-9]().
2.  **Setup Craft**: Install the KDE Craft tool.
3.  **Configure KDE Designer Plugins**: RPFM uses `.ui` templates loaded via `QUiLoader`. By default, Craft disables designer plugins. You must modify the Craft blueprint at `CraftRoot/etc/blueprints/locations/craft-blueprints-kde/kde/frameworks/frameworks.py` to set `-DBUILD_DESIGNERPLUGIN=ON` [docs/chapter_comp.md:26-31]().
4.  **Install Libraries**:
    ```bash
    craft -i libs/qt6/qtimageformats kimageformats kwidgetsaddons ktexteditor kiconthemes breeze-icons
    ```

### Linux
Linux builds typically use system package managers. Ensure the development headers for Qt6 and KF6 are present.
*   **Arch Linux**: Available via AUR as `rpfm-bin` or `rpfm-git` [install/linux/arch/rpfm-bin/PKGBUILD:1-5]().
*   **Flatpak**: A manifest is provided using the `org.kde.Sdk` (version 6.10) and the Rust stable extension [install/linux/flatpak/com.github.frodo45127.rpfm.yaml:2-6]().

### macOS
The macOS build is experimental and requires Homebrew for dependencies (`qt@6`, `kf6-kcompletion`, etc.) [install/macos/README.md:7-10](). The build system uses `gmake` to compile custom C++ extensions [install/macos/README.md:21-21]().

---

## Build System and Compilation

RPFM uses a hybrid build system. While the primary logic is in Rust, the `rpfm_ui` crate triggers a C++ compilation of the `qt_rpfm_extensions` library located in `3rdparty/src/qt_rpfm_extensions` [install/windows/windows_release.ps1:6-10]().

### Build Commands
To build the full suite, execute the following from the repository root:

```bash
# Build the backend server
cargo build --release --bin rpfm_server

# Build the UI with optional tools enabled
cargo build --release --features "enable_tools" --bin rpfm_ui
```
*Sources: [docs/chapter_comp.md:54-55](), [install/windows/windows_release.ps1:13-14]()*

### Feature Flags
| Flag | Description |
| :--- | :--- |
| `enable_tools` | Enables specialized editors like Faction Painter and Unit Editor [docs/chapter_comp.md:126-126](). |
| `support_rigidmodel` | Enables RigidModel 3D mesh editing (requires non-public assets) [docs/chapter_comp.md:118-118](). |
| `support_model_renderer` | Enables the 3D renderer (requires `QtToolsPath` env var) [docs/chapter_comp.md:119-122](). |
| `strict_subclasses_compilation` | Fails build if C++ extension compilation fails [docs/chapter_comp.md:117-117](). |

---

## Data Flow: Build and Initialization

The following diagram illustrates the relationship between the build scripts, the submodules, and the resulting binaries.

**Build-Time Entity Mapping**
```mermaid
graph TD
    subgraph "Source Space"
        ROOT["Repo Root"]
        SUB_S["schemas submodule"]
        SUB_AK["old_ak_files submodule"]
        CPP_EXT["3rdparty/src/qt_rpfm_extensions"]
    end

    subgraph "Build Space (Cargo/CMake)"
        B_RS["cargo build"]
        B_CPP["nmake/make (via build.rs)"]
    end

    subgraph "Binary Space"
        UI_EXE["rpfm_ui.exe"]
        SRV_EXE["rpfm_server.exe"]
        LIB_EXT["libqt_rpfm_extensions.a/.lib"]
    end

    ROOT --> SUB_S
    ROOT --> SUB_AK
    ROOT --> B_RS
    CPP_EXT --> B_CPP
    B_CPP --> LIB_EXT
    LIB_EXT --> UI_EXE
    B_RS --> UI_EXE
    B_RS --> SRV_EXE
```
*Sources: [.gitmodules:1-8](), [install/windows/windows_release.ps1:6-15](), [install/linux/flatpak/com.github.frodo45127.rpfm.yaml:51-57]()*

---

## First-Run Configuration

When `rpfm_ui` is first executed, it performs several initialization steps:
1.  **Submodule Check**: It verifies the presence of `schemas` [.gitmodules:1-4]().
2.  **Server Spawn**: The UI attempts to locate and spawn `rpfm_server` to handle PackFile logic [install/linux/flatpak/com.github.frodo45127.rpfm.yaml:60-61]().
3.  **Asset Loading**: Icons are loaded from the `icons/` directory, and UI templates from `rpfm_ui/ui_templates/` [install/linux/linux_release.sh:57-63]().
4.  **Schema Sync**: If schemas are missing or outdated, the updater system prompts for a download to enable DB/Loc decoding.

---

## CI/CD Workflows

RPFM uses GitHub Actions for continuous integration and deployment.

### Automated Testing
The `test.yml` workflow runs on every push to `master` or `develop`. It compiles and tests the following crates:
*   `rpfm_lib`
*   `rpfm_extensions`
*   `rpfm_ipc`
*   `rpfm_log`
*   `rpfm_server`

```mermaid
graph LR
    subgraph "CI Pipeline (test.yml)"
        CHECKOUT["actions/checkout (submodules: true)"]
        CACHE["actions/cache (Cargo target)"]
        BUILD["cargo build (libs + server)"]
        TEST["cargo test (all crates)"]
    end

    CHECKOUT --> CACHE
    CACHE --> BUILD
    BUILD --> TEST
```
*Sources: [.github/workflows/test.yml:13-44]()*

### Release Process
*   **Windows/Linux**: Manual release scripts (`windows_release.ps1`, `linux_release.sh`) package binaries with their required DLLs/Shared Libraries [install/windows/windows_release.ps1:24-126](), [install/linux/linux_release.sh:37-73]().
*   **Flatpak**: The `linux_flatpak_release.sh` script regenerates `cargo-sources.json` and builds a `.flatpak` bundle [install/linux/linux_flatpak_release.sh:127-131]().
*   **AUR**: A post-release action automatically updates the Arch User Repository package upon a new GitHub release [.github/workflows/post_release.yaml:31-41]().
*   **Documentation**: The `deploy_docs.yaml` workflow uses `mdbook` to build and deploy this wiki to GitHub Pages [.github/workflows/deploy_docs.yaml:34-40]().

**Sources:**
*   `.github/workflows/test.yml:1-45`
*   `.github/workflows/post_release.yaml:1-42`
*   `.github/workflows/deploy_docs.yaml:1-61`
*   `.gitmodules:1-16`
*   `install/windows/windows_release.ps1:1-131`
*   `install/linux/linux_release.sh:1-79`
*   `install/linux/linux_flatpak_release.sh:1-135`
*   `install/linux/flatpak/com.github.frodo45127.rpfm.yaml:1-93`
*   `docs/chapter_comp.md:1-128`
*   `install/macos/README.md:1-30`

---

# Page: Workspace Structure and Crate Relationships

# Workspace Structure and Crate Relationships

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/builds/qt_rpfm_extensions.lib](3rdparty/builds/qt_rpfm_extensions.lib)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Changelog.md](Changelog.md)
- [rpfm_extensions/Cargo.toml](rpfm_extensions/Cargo.toml)
- [rpfm_extensions/README.md](rpfm_extensions/README.md)
- [rpfm_extensions/src/lib.rs](rpfm_extensions/src/lib.rs)
- [rpfm_lib/Cargo.toml](rpfm_lib/Cargo.toml)
- [rpfm_lib/README.md](rpfm_lib/README.md)
- [rpfm_lib/src/lib.rs](rpfm_lib/src/lib.rs)
- [rpfm_server/README.md](rpfm_server/README.md)
- [rpfm_ui/Cargo.toml](rpfm_ui/Cargo.toml)
- [rpfm_ui_common/Cargo.toml](rpfm_ui_common/Cargo.toml)

</details>



The RPFM project is organized as a Cargo workspace consisting of several specialized crates. This architecture decouples low-level binary parsing from high-level modding logic and separates the graphical user interface from the backend processing engine.

## Workspace Layout

The workspace is divided into foundational libraries and executable applications. This separation allows for code reuse across different frontends (e.g., the Qt UI and the MCP-compatible server).

| Crate | Type | Responsibility |
| :--- | :--- | :--- |
| `rpfm_lib` | Library | Core binary I/O, file format decoding/encoding, and game detection. |
| `rpfm_extensions` | Library | High-level modding workflows (Diagnostics, Search, Optimizer, Dependencies). |
| `rpfm_ipc` | Library | Protocol definitions (Commands/Responses) for client-server communication. |
| `rpfm_ui_common` | Library | Shared logic and translation bundles for Qt-based applications. |
| `rpfm_log` | Library | Centralized logging and Sentry integration. |
| `rpfm_server` | Executable | Backend service providing WebSocket, REST, and MCP interfaces. |
| `rpfm_ui` | Executable | Main Qt6-based desktop application. |

**Sources:**
- [Cargo.toml:1-16]()
- [rpfm_lib/src/lib.rs:51-62]()
- [rpfm_extensions/src/lib.rs:11-16]()

---

## Crate Dependency Graph

The following diagram illustrates how the crates depend on one another. Note that `rpfm_lib` is the root dependency for almost all other components.

### Crate Relationship Overview
```mermaid
graph TD
    subgraph "Executables"
        UI["rpfm_ui"]
        SERVER["rpfm_server"]
    end

    subgraph "Logic & Protocol"
        EXT["rpfm_extensions"]
        IPC["rpfm_ipc"]
        UIC["rpfm_ui_common"]
    end

    subgraph "Core"
        LIB["rpfm_lib"]
        LOG["rpfm_log"]
    end

    UI --> EXT
    UI --> IPC
    UI --> UIC
    UI --> LOG
    
    SERVER --> EXT
    SERVER --> IPC
    SERVER --> LOG
    
    EXT --> LIB
    UIC --> LIB
    IPC --> LIB
    LIB --> LOG
```

**Sources:**
- [rpfm_ui/Cargo.toml:27-32]()
- [rpfm_extensions/Cargo.toml:17-18]()
- [rpfm_ui_common/Cargo.toml:20-21]()
- [Cargo.toml:32-38]()

---

## Crate Responsibilities

### 1. rpfm_lib (The Foundation)
The `rpfm_lib` crate handles the "physical" layer of Total War files. It contains the logic for reading `.pack` containers and decoding over 30 different file formats into Rust structures.
- **Key Modules**: `files` (parsers), `schema` (DB definitions), `games` (game registry), and `binary` (I/O helpers).
- **Primary Entity**: `RFile`, which represents a file inside a PackFile in various states (Encoded, Decoded, etc.).

**Sources:**
- [rpfm_lib/src/lib.rs:11-49]()
- [rpfm_lib/src/lib.rs:133-142]()

### 2. rpfm_extensions (The Modding Engine)
This crate implements complex logic that requires context beyond a single file. It builds upon `rpfm_lib` to provide "logical" modding features.
- **Dependencies**: Manages the `Dependencies` cache, which loads vanilla files and parent mods to resolve foreign keys.
- **Diagnostics**: The `Diagnostics::check` function performs parallel validation across the entire PackFile.
- **Optimizer**: Implements ITM (Identical To Master) removal and `twad_key_deletes` generation for Warhammer 3.

**Sources:**
- [rpfm_extensions/src/lib.rs:20-76]()
- [rpfm_extensions/Cargo.toml:18-18]()

### 3. rpfm_server & rpfm_ipc (The Backend)
The project recently decoupled the UI from the backend. `rpfm_server` acts as a standalone service.
- **rpfm_ipc**: Defines the `Command` and `Response` enums used to serialize requests over WebSockets.
- **rpfm_server**: Processes these commands using a `background_loop`. It supports session management, allowing the UI to disconnect and reconnect without losing state.

**Sources:**
- [rpfm_server/README.md:1-27]()
- [rpfm_server/README.md:37-52]()
- [Changelog.md:25-25]()

### 4. rpfm_ui (The Frontend)
The Qt6 desktop application. It no longer performs heavy file processing directly; instead, it communicates with `rpfm_server` via `rpfm_ipc`.
- **FFI Bridge**: Uses `cpp_core` and custom C++ extensions in `3rdparty` to handle complex Qt widgets like frozen columns.
- **Communication**: Runs a `websocket_loop` to bridge the asynchronous server responses with the synchronous Qt event loop.

**Sources:**
- [rpfm_ui/Cargo.toml:59-64]()
- [Changelog.md:31-31]()

---

## Data Flow: From Binary to UI

The following diagram traces how a specific piece of data (e.g., a DB table row) moves through the crate hierarchy.

### Data Transformation Pipeline
```mermaid
sequenceDiagram
    participant Disk as "Disk (.pack)"
    participant Lib as "rpfm_lib (RFile)"
    participant Ext as "rpfm_extensions (Dependencies)"
    participant Srv as "rpfm_server"
    participant IPC as "rpfm_ipc (Message)"
    participant UI as "rpfm_ui (TableView)"

    Disk->>Lib: raw_data()
    Lib->>Lib: decode() using Schema
    Lib->>Ext: TableReferences for Foreign Keys
    Ext->>Srv: Processed TableData
    Srv->>IPC: Response::TableData(data)
    IPC->>UI: websocket_loop receives Message
    UI->>UI: QStandardItemModel::setData()
```

**Sources:**
- [rpfm_lib/src/lib.rs:91-112]()
- [rpfm_extensions/src/lib.rs:22-29]()
- [rpfm_server/README.md:21-27]()
- [rpfm_ui/Cargo.toml:85-88]()

---

## Workspace Integration with 3rdparty C++

RPFM uses a custom C++ library, `qt_rpfm_extensions`, to extend Qt's capabilities beyond what is available in the standard `ritual` wrappers. This is critical for features like the frozen columns in the Table View.

### FFI and C++ Integration
```mermaid
graph LR
    subgraph "Rust Workspace"
        RUI["rpfm_ui"]
        RUIC["rpfm_ui_common"]
    end

    subgraph "3rdparty / Ritual"
        RC["cpp_core"]
        RQ["qt_widgets"]
    end

    subgraph "Custom C++ Extensions"
        CPP["qt_rpfm_extensions.lib"]
        DELEGATE["Custom Item Delegates"]
        FROZEN["QTableViewFrozen"]
    end

    RUI --> RC
    RUI --> RQ
    RUI --> CPP
    CPP --> DELEGATE
    CPP --> FROZEN
```

**Sources:**
- [Cargo.toml:44-44]()
- [Cargo.toml:55-58]()
- [rpfm_ui/Cargo.toml:59-64]()
- [3rdparty/builds/qt_rpfm_extensions.lib:155-155]() (Reference to `QDialogCustom` and `UnitVariantItemDelegate`)

---

# Page: Core Library (rpfm_lib)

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

# Page: RFile and Container Abstraction

# RFile and Container Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [rpfm_lib/src/binary/reader.rs](rpfm_lib/src/binary/reader.rs)
- [rpfm_lib/src/binary/reader_test.rs](rpfm_lib/src/binary/reader_test.rs)
- [rpfm_lib/src/binary/writer.rs](rpfm_lib/src/binary/writer.rs)
- [rpfm_lib/src/binary/writer_test.rs](rpfm_lib/src/binary/writer_test.rs)
- [rpfm_lib/src/compression/mod.rs](rpfm_lib/src/compression/mod.rs)
- [rpfm_lib/src/compression/test.rs](rpfm_lib/src/compression/test.rs)
- [rpfm_lib/src/encryption/mod.rs](rpfm_lib/src/encryption/mod.rs)
- [rpfm_lib/src/error/mod.rs](rpfm_lib/src/error/mod.rs)
- [rpfm_lib/src/files/animpack/animpack_test.rs](rpfm_lib/src/files/animpack/animpack_test.rs)
- [rpfm_lib/src/files/animpack/mod.rs](rpfm_lib/src/files/animpack/mod.rs)
- [rpfm_lib/src/files/esf/cbab.rs](rpfm_lib/src/files/esf/cbab.rs)
- [rpfm_lib/src/files/esf/esf_test.rs](rpfm_lib/src/files/esf/esf_test.rs)
- [rpfm_lib/src/files/mod.rs](rpfm_lib/src/files/mod.rs)
- [rpfm_lib/src/files/pack/mod.rs](rpfm_lib/src/files/pack/mod.rs)
- [rpfm_lib/src/files/pack/pack_test.rs](rpfm_lib/src/files/pack/pack_test.rs)
- [rpfm_lib/src/files/pack/pack_versions/mod.rs](rpfm_lib/src/files/pack/pack_versions/mod.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh0.rs](rpfm_lib/src/files/pack/pack_versions/pfh0.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh2.rs](rpfm_lib/src/files/pack/pack_versions/pfh2.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh3.rs](rpfm_lib/src/files/pack/pack_versions/pfh3.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh4.rs](rpfm_lib/src/files/pack/pack_versions/pfh4.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh5.rs](rpfm_lib/src/files/pack/pack_versions/pfh5.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh6.rs](rpfm_lib/src/files/pack/pack_versions/pfh6.rs)
- [test_files/test_compression_original.bmd](test_files/test_compression_original.bmd)
- [test_files/test_decode_esf_cbab.esf](test_files/test_decode_esf_cbab.esf)

</details>



This page describes the core architectural patterns used in `rpfm_lib` to manage files and archives. The system relies on the `RFile` struct for individual file abstraction and the `Container` trait for archive formats like PackFiles and AnimPacks.

## The RFile Struct

`RFile` is the central abstraction for all files within RPFM. It is designed to handle files regardless of whether they are stored on disk, inside a container, or exist only in memory [rpfm_lib/src/files/mod.rs:21-26]().

### File States and Lazy Loading

To optimize memory usage, especially when dealing with large game archives, `RFile` implements a state machine that supports **Lazy Loading** [rpfm_lib/src/files/mod.rs:29-39]().

| State | Description |
| :--- | :--- |
| `OnDisk` | The file data has not been loaded yet. The struct only stores the offset and size within a source file [rpfm_lib/src/files/mod.rs:37](). |
| `Cached` | Raw binary bytes are loaded into memory but have not been parsed/decoded into a specific format [rpfm_lib/src/files/mod.rs:38](). |
| `Decoded` | The file has been fully parsed into a type-specific structure (e.g., a `DB` table or `Loc` file) [rpfm_lib/src/files/mod.rs:39](). |

### Type Detection and Traits

`RFile` automatically identifies file types based on their path and content [rpfm_lib/src/files/mod.rs:30](). All supported file types implement two primary traits:
*   `Decodeable`: Logic to parse binary data into a structured format [rpfm_lib/src/files/mod.rs:44]().
*   `Encodeable`: Logic to serialize a structured format back into binary [rpfm_lib/src/files/mod.rs:45]().

**Sources:** [rpfm_lib/src/files/mod.rs:11-50]().

---

## Container Abstraction

The `Container` trait provides a unified interface for archive-like formats. This allows the library to treat a `.pack` file (Total War's main format) and an `.animpack` file (animation bundles) using the same logic for file retrieval, insertion, and management [rpfm_lib/src/files/pack/mod.rs:77](), [rpfm_lib/src/files/animpack/mod.rs:129-136]().

### Container Logic Flow: Decoding to RFile

The following diagram illustrates how a `Container` (like `Pack`) processes binary data to create lazy-loaded `RFile` instances.

**Container Loading Sequence**
```mermaid
sequenceDiagram
    participant B as BinaryReader
    participant C as Container (Pack/AnimPack)
    participant R as RFile
    
    B->>C: decode(reader, extra_data)
    Note over C: Read Header (PFH Version, Flags)
    C->>B: read_u32 (files_count)
    loop For each file in Index
        C->>B: read_string (path)
        C->>B: read_u32 (size)
        C->>R: new_from_container(container, size, offset, path)
        R-->>C: RFile (State: OnDisk)
    end
    C-->>B: Return Container with Lazy RFiles
```

**Sources:** [rpfm_lib/src/files/pack/mod.rs:17-40](), [rpfm_lib/src/files/animpack/mod.rs:137-144](), [rpfm_lib/src/files/pack/pack_versions/pfh5.rs:27-111]().

---

## The Pack Container Format

The `Pack` struct represents the `.pack` format, the primary asset container for Total War games since *Empire: Total War*.

### PFH Versioning

PackFiles use a **PFH** (PackFile Header) versioning system. RPFM supports versions `PFH0` through `PFH6` [rpfm_lib/src/files/pack/mod.rs:19-21]().

| Version | Typical Game | Features |
| :--- | :--- | :--- |
| `PFH0` | Empire / Napoleon | Basic indexing. |
| `PFH2` | Shogun 2 | Introduced basic bitmasks. |
| `PFH4` | Rome 2 / Attila | Expanded header metadata. |
| `PFH5` | Warhammer 2 / Three Kingdoms | Introduced LZMA compression [rpfm_lib/src/compression/mod.rs:25-26](). |
| `PFH6` | Warhammer 3 | Extended subheaders for game version and build number [rpfm_lib/src/files/pack/pack_versions/pfh6.rs:43-68](). |

### Header and Flags

The `PFHFlags` bitmask determines how the Pack and its index are processed [rpfm_lib/src/files/pack/mod.rs:141-160]():
*   `HAS_ENCRYPTED_INDEX`: The file index (paths/sizes) is obfuscated [rpfm_lib/src/files/pack/mod.rs:152]().
*   `HAS_ENCRYPTED_DATA`: The actual file contents are encrypted [rpfm_lib/src/files/pack/mod.rs:158]().
*   `HAS_INDEX_WITH_TIMESTAMPS`: Each entry in the index includes a Unix timestamp [rpfm_lib/src/files/pack/mod.rs:155]().

**Sources:** [rpfm_lib/src/files/pack/mod.rs:19-40](), [rpfm_lib/src/files/pack/mod.rs:141-160](), [rpfm_lib/src/files/pack/pack_versions/pfh6.rs:1-70]().

---

## Data Flow: Compression and Encryption

RPFM handles complex transformations when encoding or decoding files within a `Pack`.

**File Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Decoding Process"
        RawBytes["Binary Stream (Reader)"] --> Decrypt["Decrypt (if PFHFlags::HAS_ENCRYPTED_DATA)"]
        Decrypt --> Decompress["Decompress (Lzma1/Lz4/Zstd)"]
        Decompress --> RFileCached["RFile (Cached State)"]
    end

    subgraph "Encoding Process"
        RFileDecoded["RFile (Decoded State)"] --> Encode["Encodeable::encode()"]
        Encode --> Compress["Compress (CompressionFormat)"]
        Compress --> Encrypt["Encrypt (if required)"]
        Encrypt --> FinalBytes["Binary Stream (Writer)"]
    end

    Decrypt -.-> Decryptable["Trait: Decryptable"]
    Decompress -.-> Decompressible["Trait: Decompressible"]
    Compress -.-> Compressible["Trait: Compressible"]
    RawBytes -.-> ReadBytes["Trait: ReadBytes"]
    FinalBytes -.-> WriteBytes["Trait: WriteBytes"]
```

### Compression Details
Total War games use specific tweaks to standard compression formats [rpfm_lib/src/compression/mod.rs:92-144]():
*   **LZMA1**: Non-streamed with a custom 9-byte header containing the uncompressed size [rpfm_lib/src/compression/mod.rs:103-121]().
*   **LZ4 / Zstd**: Standard implementations but prefixed with a `u32` uncompressed size [rpfm_lib/src/compression/mod.rs:125-140]().

**Sources:** [rpfm_lib/src/compression/mod.rs:11-144](), [rpfm_lib/src/binary/reader.rs:27-52](), [rpfm_lib/src/binary/writer.rs:29-46](), [rpfm_lib/src/files/pack/pack_versions/pfh5.rs:84-122]().

---

## Implementation Reference

### Key Structs and Traits

| Entity | Location | Role |
| :--- | :--- | :--- |
| `RFile` | `rpfm_lib/src/files/mod.rs` | The primary file object. Handles state transitions. |
| `Container` | `rpfm_lib/src/files/mod.rs` | Trait for archive formats. Defines `files()`, `insert()`, and `remove()`. |
| `Pack` | `rpfm_lib/src/files/pack/mod.rs` | Implementation of `Container` for `.pack` files. |
| `AnimPack` | `rpfm_lib/src/files/animpack/mod.rs` | Implementation of `Container` for `.animpack` files. |
| `ReadBytes` | `rpfm_lib/src/binary/reader.rs` | Trait extending `Read + Seek` with game-specific binary decoders (e.g., `read_string_u8_0terminated`). |
| `WriteBytes` | `rpfm_lib/src/binary/writer.rs` | Trait extending `Write` with game-specific binary encoders. |

### Reserved Files
The `Pack` container treats certain file names as "Reserved" for RPFM metadata [rpfm_lib/src/files/pack/mod.rs:123-127]():
*   `dependencies_manager_v2.rpfm_reserved`: Stores parent Pack dependencies [rpfm_lib/src/files/pack/mod.rs:111]().
*   `settings.rpfm_reserved`: Pack-specific settings like compression format [rpfm_lib/src/files/pack/mod.rs:115]().
*   `notes.rpfm_reserved`: User notes stored within the Pack [rpfm_lib/src/files/pack/mod.rs:118]().

**Sources:** [rpfm_lib/src/files/mod.rs:21-40](), [rpfm_lib/src/files/pack/mod.rs:108-127](), [rpfm_lib/src/binary/reader.rs:11-27](), [rpfm_lib/src/binary/writer.rs:11-29]().

---

# Page: Schema System

# Schema System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/dependencies/mod.rs](rpfm_extensions/src/dependencies/mod.rs)
- [rpfm_extensions/src/optimizer/mod.rs](rpfm_extensions/src/optimizer/mod.rs)
- [rpfm_lib/src/files/db/mod.rs](rpfm_lib/src/files/db/mod.rs)
- [rpfm_lib/src/files/loc/mod.rs](rpfm_lib/src/files/loc/mod.rs)
- [rpfm_lib/src/files/table/local.rs](rpfm_lib/src/files/table/local.rs)
- [rpfm_lib/src/files/table/mod.rs](rpfm_lib/src/files/table/mod.rs)
- [rpfm_lib/src/games/mod.rs](rpfm_lib/src/games/mod.rs)
- [rpfm_lib/src/games/supported_games.rs](rpfm_lib/src/games/supported_games.rs)
- [rpfm_lib/src/schema/mod.rs](rpfm_lib/src/schema/mod.rs)
- [rpfm_lib/src/schema/v4.rs](rpfm_lib/src/schema/v4.rs)

</details>



The **Schema System** is the foundational mechanism RPFM uses to interpret the binary data within Total War PackFiles. Because DB (Database) and Loc (Localisation) files are stored as tightly packed binary blobs without embedded metadata, RPFM relies on external `.ron` (Rusty Object Notation) files to define the structure, field types, and versioning of these tables [rpfm_lib/src/schema/mod.rs:11-15]().

## Core Components

The schema system is built around several key entities that define how binary data maps to logical fields.

### Schema Struct
The `Schema` struct is the top-level container for a specific game's definitions. It maps table names (e.g., `units_tables`) to a list of available `Definition` objects [rpfm_lib/src/schema/mod.rs:218-226](). It also manages `DefinitionPatch` data to allow runtime overrides of field properties [rpfm_lib/src/schema/mod.rs:24-28]().

### Definition Struct
A `Definition` represents a specific version of a table's binary layout [rpfm_lib/src/schema/mod.rs:651-665]().
*   **Version**: An integer (usually `0` or higher) matching the version byte in the DB file header [rpfm_lib/src/files/db/mod.rs:49-56]().
*   **Fields**: A vector of `Field` objects ordered exactly as they appear in the binary file [rpfm_lib/src/schema/mod.rs:657-658]().
*   **Localised Fields**: Metadata identifying which fields should be extracted for localization [rpfm_lib/src/schema/mod.rs:660-661]().

### Field and FieldType
A `Field` defines an individual column's metadata, including its name, whether it is a primary key, and its data type [rpfm_lib/src/schema/mod.rs:881-916](). The `FieldType` enum defines the physical storage and logical interpretation of the data [rpfm_lib/src/schema/mod.rs:1146-1175]():

| FieldType | Description |
| :--- | :--- |
| `Boolean` | 1-byte boolean [rpfm_lib/src/schema/mod.rs:1148]() |
| `I32` / `F32` | 32-bit signed integer or float [rpfm_lib/src/schema/mod.rs:1152-1156]() |
| `StringU8` | UTF-8 string with a `u16` length prefix [rpfm_lib/src/schema/mod.rs:1163]() |
| `OptionalI32` | 1-byte boolean flag followed by an `i32` [rpfm_lib/src/schema/mod.rs:1157]() |
| `SequenceU32` | A nested table (array) with a `u32` count prefix [rpfm_lib/src/schema/mod.rs:1174]() |

### Code Entity Relationship
The following diagram illustrates how the Schema entities relate to the decoding of a `DB` file.

Title: Schema to DB Decoding Relationship
```mermaid
graph TD
    subgraph "Code Entity Space"
        SCHEMA["Schema (rpfm_lib/src/schema/mod.rs)"]
        DEF["Definition (rpfm_lib/src/schema/mod.rs)"]
        FIELD["Field (rpfm_lib/src/schema/mod.rs)"]
        FTYPE["FieldType (rpfm_lib/src/schema/mod.rs)"]
        
        DB["DB (rpfm_lib/src/files/db/mod.rs)"]
        TIM["TableInMemory (rpfm_lib/src/files/table/local.rs)"]
        DD["DecodedData (rpfm_lib/src/files/table/mod.rs)"]
    end

    SCHEMA -- "definitions_by_table_name()" --> DEF
    DEF -- "fields()" --> FIELD
    FIELD -- "field_type()" --> FTYPE
    
    DB -- "table()" --> TIM
    TIM -- "table_data" --> DD
    
    DEF -. "guides decoding" .-> TIM
    FTYPE -. "determines variant" .-> DD
```
Sources: [rpfm_lib/src/schema/mod.rs:218-226](), [rpfm_lib/src/schema/mod.rs:651-665](), [rpfm_lib/src/schema/mod.rs:881-916](), [rpfm_lib/src/files/db/mod.rs:145-161](), [rpfm_lib/src/files/table/local.rs:135-156](), [rpfm_lib/src/files/table/mod.rs:271-300]()

## Decoding Pipeline

When RPFM loads a DB table, it follows a structured pipeline to transform binary bytes into a `TableInMemory` object.

1.  **Header Parsing**: The `DB::decode` function reads the `GUID_MARKER` and `VERSION_MARKER` to determine the table's version [rpfm_lib/src/files/db/mod.rs:169-185]().
2.  **Definition Matching**: It searches the `Schema` for a `Definition` matching the table name and version [rpfm_lib/src/files/db/mod.rs:188-195]().
3.  **Field Iteration**: The `decode_table` function iterates through every `Field` in the definition, calling the appropriate `ReadBytes` method for the `FieldType` [rpfm_lib/src/files/table/mod.rs:1255-1270]().
4.  **Post-Processing**:
    *   **Bitwise Expansion**: Integers marked as `is_bitwise` are split into multiple boolean columns [rpfm_lib/src/files/table/mod.rs:82-89]().
    *   **Color Merging**: Consecutive R, G, B fields can be merged into a single `ColourRGB` hex string [rpfm_lib/src/files/table/mod.rs:100-107]().

### Bruteforce Decoding
If no matching version is found in the schema, RPFM attempts "bruteforce" decoding. It tries to use the closest available version (usually the latest) and checks if the total byte size matches the expected size for that definition [rpfm_lib/src/files/db/mod.rs:210-225]().

Sources: [rpfm_lib/src/files/db/mod.rs:167-230](), [rpfm_lib/src/files/table/mod.rs:1238-1280]()

## Schema Migration and Updates

The schema system is designed to evolve alongside game patches.

### Version Migration
When a table is updated by a game patch, RPFM can migrate data between schema versions using `TableInMemory::set_definition` [rpfm_lib/src/files/table/local.rs:61-70]().
*   **Column Mapping**: Data is moved based on column names, not indices [rpfm_lib/src/files/table/local.rs:64]().
*   **Defaults**: New columns are populated with `default_value` defined in the schema [rpfm_lib/src/files/table/local.rs:65]().
*   **Type Conversion**: If a column's type changes, RPFM attempts automatic conversion (e.g., `I32` to `StringU8`) [rpfm_lib/src/files/table/local.rs:67]().

### DefinitionPatch
Patches allow for non-destructive modification of schemas. A `DefinitionPatch` is a `HashMap` that stores overrides for specific columns [rpfm_lib/src/schema/mod.rs:157-165](). This is used to mark fields as keys or add descriptions without modifying the master `.ron` file [rpfm_lib/src/schema/mod.rs:167-175]().

### Legacy Support (v4 to v5)
The `rpfm_lib/src/schema/v4.rs` module provides the logic to upgrade old schema formats. This involves converting `VersionedFileV4` enums into the new `HashMap`-based `SchemaV5` structure [rpfm_lib/src/schema/v4.rs:23-30]().

Title: Schema Migration Data Flow
```mermaid
graph LR
    subgraph "Input Space"
        OLD_RON["Old Schema (.ron)"]
        PATCH_RON["Patch File (.ron)"]
    end

    subgraph "Processing (rpfm_lib)"
        LOAD["Schema::load()"]
        UPGRADE["SchemaV4::update()"]
        APPLY["Schema::apply_patches()"]
    end

    subgraph "Output Space"
        V5["Schema V5 (In-Memory)"]
    end

    OLD_RON --> LOAD
    LOAD -- "if version < 5" --> UPGRADE
    UPGRADE --> APPLY
    PATCH_RON --> APPLY
    APPLY --> V5
```
Sources: [rpfm_lib/src/schema/mod.rs:314-340](), [rpfm_lib/src/schema/v4.rs:23-30](), [rpfm_lib/src/schema/mod.rs:557-575]()

## Schema Repository and Updates
Schemas are maintained in an external Git repository: `https://github.com/Frodo45127/rpfm-schemas` [rpfm_lib/src/schema/mod.rs:115](). RPFM's UI includes an updater that fetches the latest `.ron` files for all supported games [rpfm_lib/src/schema/mod.rs:106-110]().

Sources: [rpfm_lib/src/schema/mod.rs:106-120]()

---

# Page: DB and Loc Table Formats

# DB and Loc Table Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/dependencies/mod.rs](rpfm_extensions/src/dependencies/mod.rs)
- [rpfm_extensions/src/optimizer/mod.rs](rpfm_extensions/src/optimizer/mod.rs)
- [rpfm_lib/src/files/db/db_test.rs](rpfm_lib/src/files/db/db_test.rs)
- [rpfm_lib/src/files/db/mod.rs](rpfm_lib/src/files/db/mod.rs)
- [rpfm_lib/src/files/loc/loc_test.rs](rpfm_lib/src/files/loc/loc_test.rs)
- [rpfm_lib/src/files/loc/mod.rs](rpfm_lib/src/files/loc/mod.rs)
- [rpfm_lib/src/files/table/local.rs](rpfm_lib/src/files/table/local.rs)
- [rpfm_lib/src/files/table/mod.rs](rpfm_lib/src/files/table/mod.rs)
- [rpfm_lib/src/files/text/mod.rs](rpfm_lib/src/files/text/mod.rs)
- [rpfm_lib/src/schema/mod.rs](rpfm_lib/src/schema/mod.rs)

</details>



This page details the binary decoding and encoding pipeline for the two primary tabular data formats in Total War games: **DB (Database)** tables and **Loc (Localisation)** tables. It covers the in-memory representation, the handling of specialized field types, and the logic for maintaining data integrity during schema migrations.

## Binary Table Pipeline

RPFM uses a unified pipeline to transform raw binary data into a structured in-memory format and vice versa. While DB tables require external schema definitions to be interpreted, Loc tables follow a fixed structural format. Both eventually reside in a `TableInMemory` struct.

### Data Flow Overview

The following diagram illustrates how binary data from a `Pack` file is transformed into a `TableInMemory` structure through the decoding pipeline.

**Table Decoding Pipeline**
```mermaid
graph TD
    subgraph "Binary Space"
        A["Raw Binary Data"] --> B["DB/Loc Header Parser"]
    end

    subgraph "Logic Space"
        B --> C{"File Type?"}
        C -- "DB" --> D["Fetch Definition from Schema"]
        C -- "Loc" --> E["Use Fixed Loc Definition"]
        D --> F["decode_table()"]
        E --> F
    end

    subgraph "Code Entity Space"
        F --> G["TableInMemory"]
        G --> H["Vec<Vec<DecodedData>>"]
        H --> I["Post-Processing: Bitwise/Colors"]
    end
```
Sources: [rpfm_lib/src/files/table/mod.rs:22-40](), [rpfm_lib/src/files/db/mod.rs:167-180](), [rpfm_lib/src/files/loc/mod.rs:134-146]()

## DB Table Format

DB files are the primary storage for game logic (units, buildings, etc.). They are schema-dependent and versioned.

### Header Structure
| Bytes | Type | Description |
| :--- | :--- | :--- |
| 4 | `&[u8]` | **GUID Marker** (`0xFDFEFDFF`). Optional. |
| 2 + 72 | `StringU16` | **GUID**. Only if marker is present. |
| 4 | `&[u8]` | **Version Marker** (`0xFCFDFEFF`). Optional. |
| 4 | `u32` | **Table Version**. Only if marker is present. |
| 1 | `bool` | **Mysterious Byte**. Usually 0 or 1. |
| 4 | `u32` | **Entry Count**. Number of rows in the table. |

Sources: [rpfm_lib/src/files/db/mod.rs:47-60](), [rpfm_lib/src/files/db/mod.rs:84-88]()

### The Mysterious Byte and GUIDs
The `mysterious_byte` [rpfm_lib/src/files/db/mod.rs:149-152]() is a boolean flag of unknown purpose. In *Warhammer 2*, setting this to `0` can cause game crashes. Similarly, GUIDs [rpfm_lib/src/files/db/mod.rs:154-157]() are primarily used in newer games; adding them to legacy titles like *Empire* may cause instability.

## Loc Table Format

Loc tables store key-value pairs for text localisation. Unlike DB tables, they have a fixed structure and do not require a schema from the `Schema` system.

### Fixed Definition
The `Loc` struct [rpfm_lib/src/files/loc/mod.rs:117-121]() uses a hardcoded `Definition` [rpfm_lib/src/files/loc/mod.rs:154-163]() consisting of three fields:
1.  **key**: `StringU16` (Primary Key)
2.  **text**: `StringU16`
3.  **tooltip**: `Boolean` (Purpose unknown)

### Binary Header
Loc files always begin with a 14-byte header:
*   **Byte Order Mark**: `0xFFFE` (2 bytes) [rpfm_lib/src/files/loc/mod.rs:64-64]()
*   **File Type**: `"LOC"` (3 bytes + 1 null byte) [rpfm_lib/src/files/loc/mod.rs:67-67]()
*   **Version**: `1` (4 bytes) [rpfm_lib/src/files/loc/mod.rs:79-79]()
*   **Entry Count**: `u32` (4 bytes)

Sources: [rpfm_lib/src/files/loc/mod.rs:30-46]()

## TableInMemory and DecodedData

The `TableInMemory` struct [rpfm_lib/src/files/table/local.rs:135-156]() is the concrete implementation of the `Table` trait. It stores data as a `Vec<Vec<DecodedData>>`.

### DecodedData Types
The `DecodedData` enum [rpfm_lib/src/files/table/mod.rs:52-58]() represents all possible data types found in Total War tables:
*   **Primitives**: `Boolean`, `I16`, `I32`, `I64`, `F32`, `F64`.
*   **Strings**: `StringU8` (UTF-8) and `StringU16` (UTF-16).
*   **Optional**: Variants for integers and strings that can be null.
*   **Sequences**: `SequenceU16` and `SequenceU32` for binary blobs.
*   **Special**: `ColourRGB` for merged color values.

### Advanced Field Handling

#### Bitwise Fields
Integer fields marked as "bitwise" in the schema are expanded into multiple boolean columns during decoding. For example, an `i32` with value `0b101` is decoded into a series of booleans `[true, false, true]`.
Sources: [rpfm_lib/src/files/table/mod.rs:82-89]()

#### Merged Colours
RPFM can merge three adjacent `i32` fields (Red, Green, Blue) into a single `ColourRGB` field [rpfm_lib/src/files/table/mod.rs:101-107]().
*   **Decoding**: Reads three integers and converts them to a Hex string (e.g., `#FF8000`).
*   **Encoding**: Splits the Hex string back into three separate integer fields.

#### Sequence Handling
Sequences are sub-tables or binary blobs embedded within a row. They are decoded based on their own internal `Definition`.
Sources: [rpfm_lib/src/schema/mod.rs:27-27]()

## Implementation Details

### Table Trait Interface
The `Table` trait [rpfm_lib/src/files/table/mod.rs:198-210]() provides a common interface for accessing table metadata and row data regardless of the underlying storage (local memory or future SQL-backed implementations).

**Table Entity Relationship**
```mermaid
classDiagram
    class Table {
        <<trait>>
        +name() String
        +definition() Definition
        +data() Vec<Vec<DecodedData>>
    }
    class TableInMemory {
        -table_name: String
        -definition: Definition
        -table_data: Vec<Vec<DecodedData>>
        -altered: bool
        +decode()
        +encode()
    }
    class DB {
        -mysterious_byte: bool
        -guid: String
        -table: TableInMemory
    }
    class Loc {
        -table: TableInMemory
    }

    Table <|.. TableInMemory
    DB *-- TableInMemory
    Loc *-- TableInMemory
```
Sources: [rpfm_lib/src/files/table/mod.rs:198-210](), [rpfm_lib/src/files/table/local.rs:135-156](), [rpfm_lib/src/files/db/mod.rs:145-161](), [rpfm_lib/src/files/loc/mod.rs:115-121]()

### Schema Migration (Cascade Edition)
When a table's definition is updated (e.g., via `set_definition`), `TableInMemory` performs an automatic migration [rpfm_lib/src/files/table/local.rs:61-70]():
1.  **Mapping**: Columns are mapped by name rather than index.
2.  **Defaults**: New columns are populated with default values from the schema.
3.  **Conversion**: Data types are converted where possible (e.g., `i32` to `f32`).
4.  **Integrity**: The `altered` flag is set to `true` if any data was clamped or modified during conversion [rpfm_lib/src/files/table/local.rs:155-155]().

### TSV Import/Export
`TableInMemory` supports exporting to and importing from Tab-Separated Values (TSV) [rpfm_lib/src/files/table/local.rs:47-54]().
*   **Metadata**: The first line contains `#table_name;version;path`.
*   **Header**: The second line contains column names.
*   **Escaping**: Handles tabs and newlines within cells using escape sequences.

Sources: [rpfm_lib/src/files/table/local.rs:11-85]()

---

# Page: Supported Game Formats

# Supported Game Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_lib/src/files/anim/anim_test.rs](rpfm_lib/src/files/anim/anim_test.rs)
- [rpfm_lib/src/files/anim/mod.rs](rpfm_lib/src/files/anim/mod.rs)
- [rpfm_lib/src/files/anim_fragment_battle/mod.rs](rpfm_lib/src/files/anim_fragment_battle/mod.rs)
- [rpfm_lib/src/files/anims_table/mod.rs](rpfm_lib/src/files/anims_table/mod.rs)
- [rpfm_lib/src/files/bmd/battlefield_building_list/mod.rs](rpfm_lib/src/files/bmd/battlefield_building_list/mod.rs)
- [rpfm_lib/src/files/bmd/battlefield_building_list_far/mod.rs](rpfm_lib/src/files/bmd/battlefield_building_list_far/mod.rs)
- [rpfm_lib/src/files/bmd/bmd_test.rs](rpfm_lib/src/files/bmd/bmd_test.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/mod.rs](rpfm_lib/src/files/bmd/capture_location_set/mod.rs)
- [rpfm_lib/src/files/bmd/common/mod.rs](rpfm_lib/src/files/bmd/common/mod.rs)
- [rpfm_lib/src/files/bmd/mod.rs](rpfm_lib/src/files/bmd/mod.rs)
- [rpfm_lib/src/files/bmd/prefab_instance_list/mod.rs](rpfm_lib/src/files/bmd/prefab_instance_list/mod.rs)
- [rpfm_lib/src/files/bmd/prop_list/prop/v15.rs](rpfm_lib/src/files/bmd/prop_list/prop/v15.rs)
- [rpfm_lib/src/files/bmd_vegetation/bmd_vegetation_test.rs](rpfm_lib/src/files/bmd_vegetation/bmd_vegetation_test.rs)
- [rpfm_lib/src/files/bmd_vegetation/grass_list/mod.rs](rpfm_lib/src/files/bmd_vegetation/grass_list/mod.rs)
- [rpfm_lib/src/files/bmd_vegetation/grass_list/v4.rs](rpfm_lib/src/files/bmd_vegetation/grass_list/v4.rs)
- [rpfm_lib/src/files/bmd_vegetation/mod.rs](rpfm_lib/src/files/bmd_vegetation/mod.rs)
- [rpfm_lib/src/files/bmd_vegetation/tree_list/mod.rs](rpfm_lib/src/files/bmd_vegetation/tree_list/mod.rs)
- [rpfm_lib/src/files/bmd_vegetation/tree_list/v4.rs](rpfm_lib/src/files/bmd_vegetation/tree_list/v4.rs)
- [rpfm_lib/src/files/bmd_vegetation/v2.rs](rpfm_lib/src/files/bmd_vegetation/v2.rs)
- [rpfm_lib/src/files/cs2_collision/versions/mod.rs](rpfm_lib/src/files/cs2_collision/versions/mod.rs)
- [rpfm_lib/src/files/cs2_collision/versions/v0.rs](rpfm_lib/src/files/cs2_collision/versions/v0.rs)
- [rpfm_lib/src/files/cs2_parsed/cs2_parsed_test.rs](rpfm_lib/src/files/cs2_parsed/cs2_parsed_test.rs)
- [rpfm_lib/src/files/cs2_parsed/mod.rs](rpfm_lib/src/files/cs2_parsed/mod.rs)
- [rpfm_lib/src/files/cs2_parsed/versions/mod.rs](rpfm_lib/src/files/cs2_parsed/versions/mod.rs)
- [rpfm_lib/src/files/cs2_parsed/versions/v0.rs](rpfm_lib/src/files/cs2_parsed/versions/v0.rs)
- [rpfm_lib/src/files/cs2_parsed/versions/v20.rs](rpfm_lib/src/files/cs2_parsed/versions/v20.rs)
- [rpfm_lib/src/files/cs2_parsed/versions/v21.rs](rpfm_lib/src/files/cs2_parsed/versions/v21.rs)
- [rpfm_lib/src/files/esf/caab.rs](rpfm_lib/src/files/esf/caab.rs)
- [rpfm_lib/src/files/esf/mod.rs](rpfm_lib/src/files/esf/mod.rs)
- [rpfm_lib/src/files/esf/utils.rs](rpfm_lib/src/files/esf/utils.rs)
- [rpfm_lib/src/files/font/font_test.rs](rpfm_lib/src/files/font/font_test.rs)
- [rpfm_lib/src/files/font/mod.rs](rpfm_lib/src/files/font/mod.rs)
- [rpfm_lib/src/files/group_formations/mod.rs](rpfm_lib/src/files/group_formations/mod.rs)
- [rpfm_lib/src/files/group_formations/test_group_formations.rs](rpfm_lib/src/files/group_formations/test_group_formations.rs)
- [rpfm_lib/src/files/group_formations/versions/mod.rs](rpfm_lib/src/files/group_formations/versions/mod.rs)
- [rpfm_lib/src/files/group_formations/versions/rome_2.rs](rpfm_lib/src/files/group_formations/versions/rome_2.rs)
- [rpfm_lib/src/files/group_formations/versions/shogun_2.rs](rpfm_lib/src/files/group_formations/versions/shogun_2.rs)
- [rpfm_lib/src/files/image/image_test.rs](rpfm_lib/src/files/image/image_test.rs)
- [rpfm_lib/src/files/image/mod.rs](rpfm_lib/src/files/image/mod.rs)
- [rpfm_lib/src/files/matched_combat/mod.rs](rpfm_lib/src/files/matched_combat/mod.rs)
- [rpfm_lib/src/files/portrait_settings/mod.rs](rpfm_lib/src/files/portrait_settings/mod.rs)
- [rpfm_lib/src/files/portrait_settings/portrait_settings_test.rs](rpfm_lib/src/files/portrait_settings/portrait_settings_test.rs)
- [rpfm_lib/src/files/portrait_settings/versions/mod.rs](rpfm_lib/src/files/portrait_settings/versions/mod.rs)
- [rpfm_lib/src/files/portrait_settings/versions/v1.rs](rpfm_lib/src/files/portrait_settings/versions/v1.rs)
- [rpfm_lib/src/files/portrait_settings/versions/v4.rs](rpfm_lib/src/files/portrait_settings/versions/v4.rs)
- [rpfm_lib/src/files/rigidmodel/materials/alpha_blend.rs](rpfm_lib/src/files/rigidmodel/materials/alpha_blend.rs)
- [rpfm_lib/src/files/rigidmodel/materials/cloth.rs](rpfm_lib/src/files/rigidmodel/materials/cloth.rs)
- [rpfm_lib/src/files/rigidmodel/materials/default.rs](rpfm_lib/src/files/rigidmodel/materials/default.rs)
- [rpfm_lib/src/files/rigidmodel/materials/mod.rs](rpfm_lib/src/files/rigidmodel/materials/mod.rs)
- [rpfm_lib/src/files/rigidmodel/mod.rs](rpfm_lib/src/files/rigidmodel/mod.rs)
- [rpfm_lib/src/files/rigidmodel/test_rigidmodel.rs](rpfm_lib/src/files/rigidmodel/test_rigidmodel.rs)
- [rpfm_lib/src/files/rigidmodel/versions/mod.rs](rpfm_lib/src/files/rigidmodel/versions/mod.rs)
- [rpfm_lib/src/files/rigidmodel/versions/v6.rs](rpfm_lib/src/files/rigidmodel/versions/v6.rs)
- [rpfm_lib/src/files/rigidmodel/versions/v7.rs](rpfm_lib/src/files/rigidmodel/versions/v7.rs)
- [rpfm_lib/src/files/rigidmodel/versions/v8.rs](rpfm_lib/src/files/rigidmodel/versions/v8.rs)
- [rpfm_lib/src/files/rigidmodel/vertices/mod.rs](rpfm_lib/src/files/rigidmodel/vertices/mod.rs)
- [rpfm_lib/src/files/sound_bank_database/games/mod.rs](rpfm_lib/src/files/sound_bank_database/games/mod.rs)
- [rpfm_lib/src/files/sound_bank_database/games/sho2.rs](rpfm_lib/src/files/sound_bank_database/games/sho2.rs)
- [rpfm_lib/src/files/sound_bank_database/mod.rs](rpfm_lib/src/files/sound_bank_database/mod.rs)
- [rpfm_lib/src/files/sound_bank_database/sound_bank_database_test.rs](rpfm_lib/src/files/sound_bank_database/sound_bank_database_test.rs)
- [rpfm_lib/src/files/sound_events/games/emp.rs](rpfm_lib/src/files/sound_events/games/emp.rs)
- [rpfm_lib/src/files/sound_events/games/mod.rs](rpfm_lib/src/files/sound_events/games/mod.rs)
- [rpfm_lib/src/files/sound_events/games/nap.rs](rpfm_lib/src/files/sound_events/games/nap.rs)
- [rpfm_lib/src/files/sound_events/games/sho2.rs](rpfm_lib/src/files/sound_events/games/sho2.rs)
- [rpfm_lib/src/files/sound_events/mod.rs](rpfm_lib/src/files/sound_events/mod.rs)
- [rpfm_lib/src/files/sound_events/sound_events_test.rs](rpfm_lib/src/files/sound_events/sound_events_test.rs)
- [rpfm_lib/src/files/uic/mod.rs](rpfm_lib/src/files/uic/mod.rs)
- [rpfm_lib/src/files/unit_variant/mod.rs](rpfm_lib/src/files/unit_variant/mod.rs)
- [rpfm_lib/src/files/video/ca_vp8.rs](rpfm_lib/src/files/video/ca_vp8.rs)
- [rpfm_lib/src/files/video/ca_vp8_test.rs](rpfm_lib/src/files/video/ca_vp8_test.rs)
- [rpfm_lib/src/files/video/ivf.rs](rpfm_lib/src/files/video/ivf.rs)
- [rpfm_lib/src/files/video/mod.rs](rpfm_lib/src/files/video/mod.rs)
- [rpfm_ui/src/packedfile_views/anim_fragment_battle/mod.rs](rpfm_ui/src/packedfile_views/anim_fragment_battle/mod.rs)
- [rpfm_ui/src/packedfile_views/video/mod.rs](rpfm_ui/src/packedfile_views/video/mod.rs)
- [rpfm_ui/src/packedfile_views/video/slots.rs](rpfm_ui/src/packedfile_views/video/slots.rs)
- [test_files/ca_vp8_v1_short_decode.ca_vp8](test_files/ca_vp8_v1_short_decode.ca_vp8)
- [test_files/equip_diffuse.dds](test_files/equip_diffuse.dds)
- [test_files/fastbin/prefabs/suerto_lzd_cliff_block.bmd.vegetation.xml](test_files/fastbin/prefabs/suerto_lzd_cliff_block.bmd.vegetation.xml)
- [test_files/fastbin/test_prefab_with_vegetation.bmd](test_files/fastbin/test_prefab_with_vegetation.bmd)
- [test_files/fastbin/test_prefab_with_vegetation.bmd.vegetation](test_files/fastbin/test_prefab_with_vegetation.bmd.vegetation)
- [test_files/fastbin/test_prefab_with_vegetation.bmd.vegetation.xml](test_files/fastbin/test_prefab_with_vegetation.bmd.vegetation.xml)
- [test_files/test_decode_anim_v5.anim](test_files/test_decode_anim_v5.anim)
- [test_files/test_decode_anim_v7.anim](test_files/test_decode_anim_v7.anim)
- [test_files/test_decode_anim_v8.anim](test_files/test_decode_anim_v8.anim)
- [test_files/test_decode_font_emp.cuf](test_files/test_decode_font_emp.cuf)
- [test_files/test_decode_group_formations_rom2.bin](test_files/test_decode_group_formations_rom2.bin)
- [test_files/test_decode_group_formations_sho2.bin](test_files/test_decode_group_formations_sho2.bin)
- [test_files/test_decode_portrait_settings_v1.bin](test_files/test_decode_portrait_settings_v1.bin)
- [test_files/test_decode_portrait_settings_v4_incomplete.bin](test_files/test_decode_portrait_settings_v4_incomplete.bin)
- [test_files/test_decode_rigidmodel_v7.rigid_model_v2](test_files/test_decode_rigidmodel_v7.rigid_model_v2)
- [test_files/test_decode_sound_bank_database_emp](test_files/test_decode_sound_bank_database_emp)
- [test_files/test_decode_sound_bank_database_sho2](test_files/test_decode_sound_bank_database_sho2)
- [test_files/test_decode_sound_events_emp](test_files/test_decode_sound_events_emp)

</details>



This page details the specialized file formats supported by `rpfm_lib`. Beyond the standard DB and Loc tables, RPFM provides deep inspection, decoding, and encoding capabilities for complex binary formats used across the Total War series, ranging from 3D meshes and campaign saves to battle maps and animation metadata.

## 3D Model Assets (RigidModel)

The `RigidModel` (`.rigid_model_v2`) is the primary 3D format for characters, buildings, and props [rpfm_lib/src/files/rigidmodel/mod.rs:15-18](). RPFM supports versions 6, 7, and 8 [rpfm_lib/src/files/rigidmodel/mod.rs:32-36]().

### Structure and Data Flow
A `RigidModel` is organized into a hierarchy of Levels of Detail (LODs), each containing multiple `MeshBlock` units [rpfm_lib/src/files/rigidmodel/mod.rs:138-152]().

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Header** | Signature (`RMV2`), Version, Skeleton ID | `RigidModel` [rpfm_lib/src/files/rigidmodel/mod.rs:138-152]() |
| **LOD** | Distance-based quality levels | `Lod` [rpfm_lib/src/files/rigidmodel/mod.rs:160-174]() |
| **Mesh Block** | Geometry + Material association | `MeshBlock` [rpfm_lib/src/files/rigidmodel/mod.rs:182-192]() |
| **Vertex** | 3D points, Normals, UVs, Bone Weights | `Vertex` [rpfm_lib/src/files/rigidmodel/vertices/mod.rs:136-176]() |

### Vertex Compression
To optimize size, vertices use several compression techniques:
*   **Half-Precision (f16):** Positions and UVs are stored as 16-bit floats [rpfm_lib/src/files/rigidmodel/vertices/mod.rs:36-38]().
*   **Normalized u8:** Normals and tangents are stored as bytes mapped from the `[-1.0, 1.0]` range [rpfm_lib/src/files/rigidmodel/vertices/mod.rs:40-44]().
*   **Vertex Formats:** Different IDs (Static: 0, Weighted: 3, Cinematic: 4) determine which fields are present [rpfm_lib/src/files/rigidmodel/vertices/mod.rs:87-104]().

**Sources:** [rpfm_lib/src/files/rigidmodel/mod.rs:1-192](), [rpfm_lib/src/files/rigidmodel/vertices/mod.rs:1-176]()

---

## Campaign and Structured Data (ESF)

The Empire Save File (`ESF`) format is a hierarchical binary tree used for save games (`.save`), startpos, and character data [rpfm_lib/src/files/esf/mod.rs:11-24]().

### Format Variants
RPFM supports two primary signatures:
*   **CAAB:** Older format (Empire/Napoleon) using `u16` for string sizes [rpfm_lib/src/files/esf/mod.rs:133-134]().
*   **CBAB:** Newer format (Shogun 2 onwards) using `u32` for string sizes [rpfm_lib/src/files/esf/mod.rs:136-137]().

### Node Logic
ESF data is stored in a `NodeTree` starting from a root record [rpfm_lib/src/files/esf/mod.rs:30-31](). RPFM handles "Optimized Primitives" (e.g., `U32_ZERO`, `BOOL_TRUE`) where values are encoded directly in the type marker byte to save space [rpfm_lib/src/files/esf/mod.rs:59-63]().

**Data Flow: ESF Decoding**
```mermaid
graph TD
    subgraph "ESF::read_caab / read_cbab"
        A["Read Header"] --> B["Seek to String Tables"]
        B --> C["Parse Record Names"]
        C --> D["Parse UTF-8/16 Tables"]
        D --> E["Seek to Node Data"]
        E --> F["Recursive read_node"]
    end
    F --> G{"Compressed Data?"}
    G -- "Yes" --> H["LZMA Decompress"]
    H --> I["Replace Node Tree"]
    G -- "No" --> J["Return ESF Struct"]
```
**Sources:** [rpfm_lib/src/files/esf/mod.rs:1-168](), [rpfm_lib/src/files/esf/caab.rs:85-150]()

---

## Battle Map Formats (BMD and CS2 Parsed)

### BMD (Battle Map Definition)
BMD files use the `FASTBIN0` format to define map layouts [rpfm_lib/src/files/bmd/mod.rs:11-15](). They act as containers for numerous specialized lists:
*   **Buildings:** `BattlefieldBuildingList` [rpfm_lib/src/files/bmd/mod.rs:41]().
*   **Logic:** `GoOutlines` (traversable areas) and `PlayableArea` [rpfm_lib/src/files/bmd/mod.rs:49-55]().
*   **Visuals:** `PointLightList` and `ParticleEmitterList` [rpfm_lib/src/files/bmd/mod.rs:59-62]().

### CS2 Parsed
Found in `rigidmodels/buildings/`, these files define the gameplay logic for 3D buildings, such as unit platforms and destruction states [rpfm_lib/src/files/cs2_parsed/mod.rs:13-16]().
*   **Platforms:** Walkable surfaces [rpfm_lib/src/files/cs2_parsed/mod.rs:43-44]().
*   **Pipes:** Paths for ladders/stairs [rpfm_lib/src/files/cs2_parsed/mod.rs:46-47]().
*   **Destructs:** Different data per damage state [rpfm_lib/src/files/cs2_parsed/mod.rs:193-198]().

**Sources:** [rpfm_lib/src/files/bmd/mod.rs:11-171](), [rpfm_lib/src/files/cs2_parsed/mod.rs:11-212]()

---

## Animation Systems

RPFM supports several animation-related formats that coordinate how models move and interact.

### Animation Tables and Fragments
*   **AnimsTable (`*_tables.bin`):** Indices that map skeleton types (e.g., `humanoid01`) to specific animation fragments [rpfm_lib/src/files/anims_table/mod.rs:13-15]().
*   **Matched Combat (`.bin`):** Defines synchronized animations between multiple participants, such as duels or executions [rpfm_lib/src/files/matched_combat/mod.rs:11-16](). It includes `EntityBundle` logic for random animation selection based on weights [rpfm_lib/src/files/matched_combat/mod.rs:151-154]().

**Entity Space Mapping: Animation**
```mermaid
graph LR
    subgraph "rpfm_lib::files"
        A["AnimsTable"] --- B["Entry"]
        B --- C["Fragment Reference"]
        D["MatchedCombat"] --- E["MatchedEntry"]
        E --- F["Participant"]
        F --- G["EntityBundle"]
        G --- H["Entity (Anim Path)"]
    end
```
**Sources:** [rpfm_lib/src/files/anims_table/mod.rs:1-195](), [rpfm_lib/src/files/matched_combat/mod.rs:1-188]()

---

## UI and Media Formats

### Portrait Settings
Portrait settings (`.bin`) control the "porthole" cameras for unit cards and character screens [rpfm_lib/src/files/portrait_settings/mod.rs:11-18]().
*   **CameraSetting:** Stores `yaw`, `pitch`, `fov`, and the `skeleton_node` (bone) used as a focus point [rpfm_lib/src/files/portrait_settings/mod.rs:99-132]().
*   **Variants:** Defines texture paths (`file_diffuse`) used for different character states [rpfm_lib/src/files/portrait_settings/mod.rs:134-171]().

### Image and Video
*   **Image:** Supports `.jpg`, `.png`, `.tga`, `.gif`, and `.dds` [rpfm_lib/src/files/image/mod.rs:68-75]().
*   **DDS Conversion:** RPFM automatically converts DDS textures to PNG for viewing using the `dds` and `image` crates, while preserving the original bytes for saving [rpfm_lib/src/files/image/mod.rs:27-30](), [rpfm_lib/src/files/image/mod.rs:147-160]().
*   **Video:** Supports CA's custom VP8 wrapper (`.ca_vp8`) and IVF formats [rpfm_lib/src/files/video/ca_vp8.rs](), [rpfm_lib/src/files/video/ivf.rs]().

**Sources:** [rpfm_lib/src/files/portrait_settings/mod.rs:1-171](), [rpfm_lib/src/files/image/mod.rs:1-131]()

---

## Technical Summary of Decoders

| Format | Implementation Path | Primary Purpose |
| :--- | :--- | :--- |
| **RigidModel** | `rpfm_lib/src/files/rigidmodel/` | 3D Meshes & Materials |
| **ESF** | `rpfm_lib/src/files/esf/` | Save Games & Startpos |
| **BMD** | `rpfm_lib/src/files/bmd/` | Battle Map Layouts |
| **AnimsTable** | `rpfm_lib/src/files/anims_table/` | Skeleton/Fragment Mapping |
| **MatchedCombat** | `rpfm_lib/src/files/matched_combat/` | Sync Combat Animations |
| **PortraitSettings**| `rpfm_lib/src/files/portrait_settings/` | UI Camera/Texture Config |
| **Image** | `rpfm_lib/src/files/image/` | Texture/UI Assets |

**Sources:** [rpfm_lib/src/files/rigidmodel/mod.rs](), [rpfm_lib/src/files/esf/mod.rs](), [rpfm_lib/src/files/bmd/mod.rs](), [rpfm_lib/src/files/anims_table/mod.rs](), [rpfm_lib/src/files/matched_combat/mod.rs](), [rpfm_lib/src/files/portrait_settings/mod.rs](), [rpfm_lib/src/files/image/mod.rs]()

---

# Page: Game Registry and Installation Detection

# Game Registry and Installation Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_lib/src/games/manifest.rs](rpfm_lib/src/games/manifest.rs)
- [rpfm_lib/src/games/mod.rs](rpfm_lib/src/games/mod.rs)
- [rpfm_lib/src/games/supported_games.rs](rpfm_lib/src/games/supported_games.rs)
- [rpfm_lib/src/integrations/git.rs](rpfm_lib/src/integrations/git.rs)

</details>



The Game Registry is the central source of truth in `rpfm_lib` for identifying and interacting with supported Total War titles. It handles the mapping between internal game identifiers (keys), filesystem paths across different distribution platforms (Steam, Epic, Wargaming), and the metadata required to decode game-specific formats.

## Supported Games Registry

The registry is managed by the `SupportedGames` struct, which contains a collection of `GameInfo` objects [rpfm_lib/src/games/supported_games.rs:60-61](). Each `GameInfo` instance defines the characteristics of a specific title, such as its PFH version, compression formats, and directory structures.

### Key Game Metadata
Every supported game is identified by a unique, stable string key (e.g., `warhammer_3`, `rome_2`) used for configuration and schema lookups [rpfm_lib/src/games/supported_games.rs:116-124]().

| Attribute | Description | Code Entity |
| :--- | :--- | :--- |
| **Display Name** | User-facing name (e.g., "Warhammer 3") | `display_name` |
| **Internal Key** | Lowercase identifier used in paths/logic | `key` |
| **PFH Version** | The PackFile header version used by the game | `pfh_version` |
| **Schema File** | The name of the `.ron` schema for DB decoding | `schema_file_name` |
| **Data Path** | Relative path to the game's `/data` folder | `data_path` |

### Code Entity Mapping: Game Registry
The following diagram illustrates how the `SupportedGames` registry organizes `GameInfo` and relates it to platform-specific detection.

**Title: Game Registry Architecture**
```mermaid
graph TD
    subgraph "Registry Space"
        SG["SupportedGames (RwLock<HashMap<String, GameInfo>> )"]
        GI["GameInfo (Struct)"]
    end

    subgraph "Identification"
        K["KEY_WARHAMMER_3"]
        DN["DISPLAY_NAME_WARHAMMER_3"]
    end

    subgraph "Filesystem Logic"
        ID["InstallData (Struct)"]
        IT["InstallType (Enum)"]
    end

    SG -->|contains| GI
    GI -->|identified by| K
    GI -->|labeled as| DN
    GI -->|contains| ID
    ID -->|platform| IT
    
    GI --- F1["ca_packs_paths()"]
    GI --- F2["schema_file_name()"]
    GI --- F3["install_type()"]
```
**Sources:** [rpfm_lib/src/games/supported_games.rs:37-64](), [rpfm_lib/src/games/mod.rs:183-192]()

## Installation Detection

RPFM detects game installations by scanning common platform directories and looking for specific markers (executables or folder structures).

### Platform Support
RPFM categorizes installations into `InstallType` variants [rpfm_lib/src/games/mod.rs:30-31]():
*   **Steam (Windows/Linux):** Detected using the `steamlocate` crate to find library folders [rpfm_lib/src/games/mod.rs:106-106]().
*   **Epic Games Store:** Windows-specific detection.
*   **Wargaming:** Specifically for Total War: Arena.

### Detection Workflow
1.  **Registry Lookup:** The user or system selects a game key.
2.  **Path Resolution:** `GameInfo::install_type()` is called with a candidate path to verify the store provider [rpfm_lib/src/games/mod.rs:84-94]().
3.  **Data Discovery:** Once the root path is confirmed, `GameInfo::data_path()` and `GameInfo::content_path()` resolve where PackFiles are stored [rpfm_lib/src/games/mod.rs:61-66]().

**Title: Installation Path Resolution Flow**
```mermaid
sequenceDiagram
    participant User as "User/Settings"
    participant GI as "GameInfo"
    participant SL as "steamlocate::SteamDir"
    participant FS as "Filesystem"

    User->>GI: get_install_type(path)
    GI->>SL: locate_app(app_id)
    SL-->>GI: SteamLibraryPath
    GI->>FS: check_exists(executable_path)
    FS-->>GI: exists: true
    GI-->>User: InstallType::WinSteam
    User->>GI: ca_packs_paths(path)
    GI->>FS: read_manifest(data_path)
    FS-->>User: Vec<PathBuf> (Vanilla Packs)
```
**Sources:** [rpfm_lib/src/games/mod.rs:55-94](), [rpfm_lib/src/games/manifest.rs:170-173]()

## Vanilla Pack Discovery and Manifests

To distinguish between official Creative Assembly (CA) files and user mods, RPFM uses two strategies:

### 1. Manifest Parsing
Newer Total War games (Shogun 2 onwards) include a `manifest.txt` in the `/data` folder [rpfm_lib/src/games/manifest.rs:13-16]().
*   **Format:** Tab-delimited file containing relative paths and file sizes [rpfm_lib/src/games/manifest.rs:20-30]().
*   **Logic:** `Manifest::read_from_game_path()` parses this file to build an allow-list of vanilla files [rpfm_lib/src/games/manifest.rs:170-173]().

### 2. Hardcoded Fallbacks
For older games like Empire or Napoleon that lack a manifest, RPFM uses hardcoded lists within the `InstallData` of the `GameInfo` struct [rpfm_lib/src/games/manifest.rs:41-43]().

## Locale and Language Handling

RPFM identifies localized PackFiles (e.g., `local_en.pack`, `local_ru.pack`) to filter which strings are loaded into the dependency cache. It supports standard Total War language codes [rpfm_lib/src/games/mod.rs:129-154]():

| Code | Language | Code | Language |
| :--- | :--- | :--- | :--- |
| `en` | English | `ru` | Russian |
| `fr` | French | `ge` | German |
| `cn` | Simplified Chinese | `zh` | Traditional Chinese |

## Schema Mapping

The Game Registry maps each game to its specific schema file via `game.schema_file_name()` [rpfm_lib/src/games/mod.rs:48-48](). These schemas are typically updated via Git using the `GitIntegration` module, which synchronizes the local `schemas/` directory with the remote repository [rpfm_lib/src/integrations/git.rs:25-31]().

**Sources:**
*   `rpfm_lib/src/games/supported_games.rs`
*   `rpfm_lib/src/games/mod.rs`
*   `rpfm_lib/src/games/manifest.rs`
*   `rpfm_lib/src/integrations/git.rs`

---

# Page: Assembly Kit Integration

# Assembly Kit Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_lib/src/integrations/assembly_kit/mod.rs](rpfm_lib/src/integrations/assembly_kit/mod.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_data.rs](rpfm_lib/src/integrations/assembly_kit/table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_definition.rs](rpfm_lib/src/integrations/assembly_kit/table_definition.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_data.rs](rpfm_lib/src/integrations/assembly_kit/test_table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs](rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs)
- [test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/achievements.xsd](test_files/ak_test/achievements.xsd)

</details>



The Assembly Kit Integration module provides the functionality required to parse Creative Assembly's official Assembly Kit XML exports. RPFM utilizes these files to supplement binary game data, synchronize schema definitions with official formats, and provide reference data (such as foreign key relationships and localisable field markers) that are often absent from the compiled PackFiles.

## Overview and Versions

The integration supports three distinct versions of the Assembly Kit used across the Total War series [rpfm_lib/src/integrations/assembly_kit/mod.rs:17-33]():

| Version | Games | File Formats | Features |
| :--- | :--- | :--- | :--- |
| **Version 0** | Empire, Napoleon | `.xsd` | Basic types, no relationship metadata [rpfm_lib/src/integrations/assembly_kit/mod.rs:21-23](). |
| **Version 1** | Shogun 2 | `TWaD_*.xml` | Includes localisable field info [rpfm_lib/src/integrations/assembly_kit/mod.rs:25-28](). |
| **Version 2** | Rome 2 to Warhammer 3 | `TWaD_*.xml` | Full relationship metadata, field descriptions, highlight flags [rpfm_lib/src/integrations/assembly_kit/mod.rs:29-33](). |

### Data Flow: From XML to Schema

The primary entry point for synchronizing RPFM's internal schemas with the Assembly Kit is `update_schema_from_raw_files` [rpfm_lib/src/integrations/assembly_kit/mod.rs:149-181]().

**Assembly Kit to Internal Schema Mapping**
The diagram below illustrates how raw XML entities are mapped to RPFM's core `Schema` entities.

```mermaid
graph TD
    subgraph "Assembly Kit XML Space"
        A["TWaD_*.xml / .xsd"] -- "Parses into" --> B["RawDefinition"]
        C["TExc_LocalisableFields.xml"] -- "Parses into" --> D["RawLocalisableFields"]
        E["TWaD_relationships.xml"] -- "Parses into" --> F["RawRelationshipsTable"]
    end

    subgraph "Code Entity Space (rpfm_lib)"
        B -- "Converted via From trait" --> G["Definition"]
        G -- "Stored in" --> H["Schema"]
        D -- "Updates" --> G
        F -- "Updates" --> G
    end

    subgraph "Implementation Details"
        I["RawField"] -- "Maps to" --> J["Field"]
        K["RawRelationship"] -- "Populates" --> L["Field::is_reference"]
    end
    
    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
**Sources:** [rpfm_lib/src/integrations/assembly_kit/mod.rs:102-105](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:109-119](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:47-48]()

---

## Table Definitions (`table_definition`)

The `table_definition` module handles the structural metadata of DB tables. It parses field names, types, primary keys, and default values.

### Type Mapping
Assembly Kit string-based types are converted to RPFM's `FieldType` enum [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:58-65]():
* `yesno` $\rightarrow$ `Boolean`
* `single` / `double` $\rightarrow$ `F32` / `F64`
* `integer` $\rightarrow$ `I32`
* `autonumber` / `card64` $\rightarrow$ `I64`
* `text` $\rightarrow$ `StringU8` (or `StringU16` depending on game context)

### Parsing Logic
1. **Batch Processing**: `RawDefinition::read_all()` scans the Assembly Kit directory for all valid definition files [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:44-44]().
2. **Version 0 (XSD)**: Uses a two-pass approach. First, it extracts fields from the `.xsd` file. Second, it analyzes `Index` definitions to infer foreign key relationships, as Version 0 lacks explicit relationship metadata [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:49-56]().
3. **Relationships**: For Version 2, relationships are extracted from `column_source_table` and `column_source_column` attributes [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:136-141]().

**Sources:** [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:11-65](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:143-181]()

---

## Table Data (`table_data`)

While definitions provide the structure, the `table_data` module parses the actual row data exported by CA. This is used to generate hardcoded lookups and validate that RPFM's binary decoder matches the official data.

### Normalization Pipeline
Assembly Kit data XMLs often have inconsistent tag naming (e.g., using the table name as the row tag). RPFM uses a normalization process before parsing:

```mermaid
sequenceDiagram
    participant XML as "Raw Assembly Kit XML"
    participant Regex as "Normalization (Regex)"
    participant Parser as "serde_xml_rs"
    participant Entity as "RawTable"

    XML->>Regex: Input raw XML (e.g., <units_tables>)
    Note over Regex: Replace table-specific tags<br/>with generic <datafield> [rpfm_lib/src/integrations/assembly_kit/table_data.rs:77-81]
    Regex->>Parser: Normalized XML
    Parser->>Entity: Deserialize into RawTable/RawTableRow
    Entity->>Entity: Remove "Frodo Best Waifu" placeholders [rpfm_lib/src/integrations/assembly_kit/table_data.rs:72-75]
```

### Key Structs
* `RawTable`: Represents the entire XML data file [rpfm_lib/src/integrations/assembly_kit/table_data.rs:119-130]().
* `RawTableRow`: A collection of `RawTableField` objects [rpfm_lib/src/integrations/assembly_kit/table_data.rs:138-143]().
* `RawTableField`: Contains the `field_name` and the `field_data` (as a string) [rpfm_lib/src/integrations/assembly_kit/table_data.rs:173-185]().

**Sources:** [rpfm_lib/src/integrations/assembly_kit/table_data.rs:11-81](), [rpfm_lib/src/integrations/assembly_kit/table_data.rs:119-185]()

---

## Localisable Fields

Localisable fields (fields containing text to be translated into `.loc` files) are handled via the `RawLocalisableFields` struct [rpfm_lib/src/integrations/assembly_kit/mod.rs:102-102](). 

In Assembly Kit Version 2, these are defined in a central file `TExc_LocalisableFields.xml` [rpfm_lib/src/integrations/assembly_kit/mod.rs:111-111](). RPFM parses this file to mark specific fields in the `Definition` as `is_localised`, which informs the UI and the diagnostic engine that these fields should be treated as translation keys rather than raw data [rpfm_lib/src/integrations/assembly_kit/mod.rs:41-41]().

**Sources:** [rpfm_lib/src/integrations/assembly_kit/mod.rs:41-42](), [rpfm_lib/src/integrations/assembly_kit/mod.rs:102-111]()

---

## Integration Implementation Details

### Blacklisted and Ignored Files
Not all XML files in the Assembly Kit directory are data tables. RPFM maintains a list of ignored files:
* **Metadata Ignored**: `TWaD_relationships`, `TWaD_validation`, etc. [rpfm_lib/src/integrations/assembly_kit/mod.rs:117-123]().
* **Blacklisted Tables**: `translated_texts.xml`, `GroupFormation.xsd`, etc., which do not follow standard table structures [rpfm_lib/src/integrations/assembly_kit/mod.rs:135-135]().

### Hardcoded Lookup Extraction
A unique feature of the Assembly Kit integration is the ability to extract hardcoded lookup data from `field_description` [rpfm_lib/src/integrations/assembly_kit/mod.rs:43-43](). Often, CA developers include valid enum values or bitmask explanations in the description field. RPFM's integration parses these descriptions to populate metadata that can be used for auto-completion or validation in the UI.

**Sources:** [rpfm_lib/src/integrations/assembly_kit/mod.rs:117-140](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:182-184]()

---

# Page: Extensions Layer (rpfm_extensions)

# Extensions Layer (rpfm_extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/builds/qt_rpfm_extensions.lib](3rdparty/builds/qt_rpfm_extensions.lib)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Changelog.md](Changelog.md)
- [rpfm_extensions/Cargo.toml](rpfm_extensions/Cargo.toml)
- [rpfm_extensions/README.md](rpfm_extensions/README.md)
- [rpfm_extensions/src/lib.rs](rpfm_extensions/src/lib.rs)
- [rpfm_lib/Cargo.toml](rpfm_lib/Cargo.toml)
- [rpfm_lib/README.md](rpfm_lib/README.md)
- [rpfm_ui/Cargo.toml](rpfm_ui/Cargo.toml)
- [rpfm_ui_common/Cargo.toml](rpfm_ui_common/Cargo.toml)

</details>



The `rpfm_extensions` crate provides high-level modding workflows and analysis tools built on top of the foundational file I/O and parsing capabilities of `rpfm_lib` [rpfm_extensions/src/lib.rs:11-16](). While the core library focuses on binary decoding and schema management, this layer implements the "intelligence" of RPFM: dependency resolution, cross-file validation, global search, and automated optimization.

### Architectural Role

`rpfm_extensions` acts as a middleware between the raw file data in `rpfm_lib` and the user interfaces (like `rpfm_ui` or `rpfm_server`). It aggregates multiple files and game data sources to provide context-aware operations [rpfm_extensions/src/lib.rs:13-16]().

**System Mapping: Natural Language to Code Entities**

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Dependency Cache** | `Dependencies` | Manages vanilla and parent mod data for lookups. |
| **Validation** | `Diagnostics` | Runs parallel checks for errors and inconsistencies. |
| **Search Engine** | `GlobalSearch` | Executes regex/pattern searches across multiple sources. |
| **Optimizer** | `OptimizableContainer` | Logic for reducing Pack size and removing duplicates. |
| **Localization** | `Translator` | Manages translation state and external API integration. |
| **3D Export** | `gltf` module | Pipeline for converting RigidModels to glTF 2.0. |

### Component Overview

#### [Dependencies Management](#3.1)
The dependencies system is responsible for loading and caching the massive amounts of data required for modding context. It handles vanilla game files, parent mods (recursive loading), and Assembly Kit XML data [rpfm_extensions/src/lib.rs:22-28](). It generates `.pak` cache files to speed up subsequent loads and builds `TableReferences` for foreign key validation.
*   For details, see [Dependencies Management](#3.1).

#### [Diagnostics Engine](#3.2)
The `Diagnostics` engine performs multi-threaded validation across the entire PackFile. It checks for invalid foreign key references, empty keys, duplicated combined keys, and "Identical to Master" (ITM) files [rpfm_extensions/src/lib.rs:32-38](). It supports specialized checks for DB, Loc, PortraitSettings, and AnimFragmentBattle files.
*   For details, see [Diagnostics Engine](#3.2).

#### [Global Search and Replace](#3.3)
The `GlobalSearch` module provides a unified interface for searching through the current Pack, parent mods, vanilla game files, and even the Assembly Kit [rpfm_extensions/src/lib.rs:42-49](). It supports regex, case-sensitivity toggles, and specialized matchers for different file types (e.g., searching within DB table cells vs. raw text).
*   For details, see [Global Search and Replace](#3.3).

#### [Pack Optimizer](#3.4)
The optimizer reduces mod size and improves compatibility by identifying redundant data. Key features include ITM removal, ITNR (Identical To New Row) removal, and automated generation of `twad_key_deletes` tables for Warhammer 3 [rpfm_extensions/src/lib.rs:53-59]().
*   For details, see [Pack Optimizer](#3.4).

#### [Translator and GLTF Export](#3.5)
The `translator` module manages the `PackTran` format for mod localization, tracking source text changes and integrating with DeepL/ChatGPT [rpfm_extensions/src/lib.rs:63-68](). The `gltf` module handles the complex conversion of Creative Assembly's `RigidModel` format into the industry-standard glTF 2.0 for 3D modeling [rpfm_extensions/src/lib.rs:72-76]().
*   For details, see [Translator and GLTF Export](#3.5).

### High-Level Workflow Integration

The following diagram illustrates how the different extension modules interact with a `Pack` container and the `Schema` system from `rpfm_lib`.

**Extension Layer Data Flow**
```mermaid
graph TD
    subgraph "rpfm_lib Space"
        [Pack] --> [RFile]
        [Schema] --> [Definition]
    end

    subgraph "rpfm_extensions Space"
        [Dependencies] -- "Provides Context" --> [Diagnostics]
        [Dependencies] -- "Reference Data" --> [GlobalSearch]
        [Schema] -- "Decodes Tables" --> [Diagnostics]
        [Schema] -- "Decodes Tables" --> [GlobalSearch]
        [Pack] -- "Analyzed by" --> [Diagnostics]
        [Pack] -- "Filtered by" --> [Optimizer]
        [Pack] -- "Source for" --> [Translator]
        [RFile] -- "RigidModel" --> [gltf_export]
    end

    [Diagnostics] -- "Returns" --> [DiagnosticResults]
    [GlobalSearch] -- "Returns" --> [SearchMatches]
    [Optimizer] -- "Modifies" --> [Pack]
```
**Sources:** [rpfm_extensions/src/lib.rs:18-76](), [rpfm_extensions/README.md:9-65]()

### Dependency and Tool Relationships

The extensions layer heavily utilizes parallel processing via the `rayon` crate to handle large datasets (like searching thousands of vanilla tables) efficiently [rpfm_extensions/Cargo.toml:39]().

**Entity Relationship: Extensions Logic**
```mermaid
classDiagram
    class "Dependencies" {
        +get_parent_assets()
        +build_table_references()
        +generate_cache()
    }
    class "Diagnostics" {
        +check(pack, dependencies, schema)
        +results()
    }
    class "GlobalSearch" {
        +search(pack, schema, dependencies)
        +replace(pack, schema)
    }
    class "OptimizableContainer" {
        +optimize(dependencies, schema, options)
    }

    "Diagnostics" ..> "Dependencies" : uses for ref check
    "GlobalSearch" ..> "Dependencies" : searches vanilla/parent
    "OptimizableContainer" ..> "Dependencies" : detects ITM
    "Diagnostics" ..> "Schema" : uses for field types
```
**Sources:** [rpfm_extensions/src/lib.rs:88-93](), [rpfm_extensions/Cargo.toml:17-19]()

---

# Page: Dependencies Management

# Dependencies Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/dependencies/mod.rs](rpfm_extensions/src/dependencies/mod.rs)
- [rpfm_extensions/src/optimizer/mod.rs](rpfm_extensions/src/optimizer/mod.rs)
- [rpfm_lib/src/files/db/mod.rs](rpfm_lib/src/files/db/mod.rs)
- [rpfm_lib/src/files/loc/mod.rs](rpfm_lib/src/files/loc/mod.rs)
- [rpfm_lib/src/files/table/local.rs](rpfm_lib/src/files/table/local.rs)
- [rpfm_lib/src/files/table/mod.rs](rpfm_lib/src/files/table/mod.rs)
- [rpfm_lib/src/schema/mod.rs](rpfm_lib/src/schema/mod.rs)

</details>



The Dependencies management system is a high-level orchestration layer within the `rpfm_extensions` crate. It serves as a centralized cache and query engine for all reference data required during modding workflows, such as DB table editing, diagnostics, and global searching [rpfm_extensions/src/dependencies/mod.rs:11-18]().

## Overview and Data Categories

The system manages data across three distinct persistence levels to balance loading speed with data accuracy [rpfm_extensions/src/dependencies/mod.rs:168-185]():

1.  **Vanilla Files**: Official game data from CA's PackFiles, cached on disk for rapid access.
2.  **Vanilla Loose Files**: Unpacked files located in the game's `/data` folder.
3.  **Parent Mod Files**: Files from mods that the current PackFile depends on, loaded recursively.

### The Dependencies Struct
The core entity is the `Dependencies` struct, which tracks the state of the cache and provides methods to query game data [rpfm_extensions/src/dependencies/mod.rs:161-165]().

| Field | Description |
| :--- | :--- |
| `vanilla_files` | BTreeMap of all files from official PackFiles [rpfm_extensions/src/dependencies/mod.rs:175-175](). |
| `parent_cache` | BTreeMap containing files from parent mods [rpfm_extensions/src/dependencies/mod.rs:200-200](). |
| `asskit_only_db_tables` | Tables found only in the Assembly Kit, used for reference lookups [rpfm_extensions/src/dependencies/mod.rs:215-215](). |
| `vanilla_tables` | Index of DB table paths organized by table name [rpfm_extensions/src/dependencies/mod.rs:176-176](). |

**Sources:** [rpfm_extensions/src/dependencies/mod.rs:11-215]()

---

## Cache Implementation and Storage

To ensure high performance, the dependency cache is serialized into three specific `.pak` files, allowing for parallelized loading via `rayon` [rpfm_extensions/src/dependencies/mod.rs:34-42]().

### Cache Segmentation
*   **`.pak1`**: Contains build metadata and the first half of vanilla files [rpfm_extensions/src/dependencies/mod.rs:37-37]().
*   **`.pak2`**: Contains the second half of vanilla files [rpfm_extensions/src/dependencies/mod.rs:38-38]().
*   **`.pak3`**: Contains Table/Loc indices, folder structures, and Assembly Kit tables [rpfm_extensions/src/dependencies/mod.rs:39-39]().

### Data Flow: Rebuilding the Cache
The `Dependencies::rebuild` function is the primary entry point for generating these cache files. It detects game updates by comparing the `build_date` and `version` [rpfm_extensions/src/dependencies/mod.rs:41-42]().

### Code Entity Map: Cache Generation
The following diagram illustrates the relationship between the `Dependencies` struct and the physical storage layer.

Title: Dependency Cache Serialization Flow
```mermaid
graph TD
    subgraph "Memory Space (Dependencies Struct)"
        A["Dependencies"] --> B["vanilla_files: HashMap<String, RFile>"]
        A --> C["vanilla_tables: HashMap<String, Vec<String>>"]
        A --> D["asskit_only_db_tables: HashMap<String, RawTable>"]
    end

    subgraph "Storage Space (Disk)"
        B -- "Serialized (Part 1)" --> E[".pak1"]
        B -- "Serialized (Part 2)" --> F[".pak2"]
        C -- "Index Metadata" --> G[".pak3"]
        D -- "XML Tables" --> G
    end

    subgraph "Logic Entities"
        H["Dependencies::rebuild()"] --> A
        I["Dependencies::load_from_binary()"] -- "Reads" --> E
        I -- "Reads" --> F
        I -- "Reads" --> G
    end
```
**Sources:** [rpfm_extensions/src/dependencies/mod.rs:32-42](), [rpfm_extensions/src/dependencies/mod.rs:161-220]()

---

## Table References and Foreign Keys

One of the most critical roles of the dependency system is building `TableReferences`. This allows RPFM to provide auto-completion and validation for columns that reference other tables (foreign keys) [rpfm_extensions/src/dependencies/mod.rs:46-54]().

### Reference Lookup Logic
When a user edits a DB table, the system provides:
*   **Valid Values**: A list of all existing keys in the referenced table [rpfm_extensions/src/dependencies/mod.rs:50-50]().
*   **Human-Readable Names**: If a table has a corresponding `.loc` file, the system resolves the internal key to a localized string [rpfm_extensions/src/dependencies/mod.rs:51-53]().
*   **Assembly Kit Fallback**: If a table is missing from the binary PackFiles but exists in the Assembly Kit, it is used for reference lookups [rpfm_extensions/src/dependencies/mod.rs:55-59]().

### Implementation Details: DB Data Retrieval
The system provides specialized methods to fetch merged data from vanilla, parent mods, and the Assembly Kit:
*   `Dependencies::db_data()`: Retrieves all rows for a specific table type across the dependency stack [rpfm_extensions/src/dependencies/mod.rs:82-82]().
*   `Dependencies::file()`: Searches for a specific file path, respecting the priority of parent mods over vanilla data [rpfm_extensions/src/dependencies/mod.rs:79-79]().

**Sources:** [rpfm_extensions/src/dependencies/mod.rs:46-83]()

---

## Integration with Core Systems

The dependency system bridges the low-level `rpfm_lib` file structures with high-level `rpfm_extensions` logic.

### Relationship with rpfm_lib
The `Dependencies` system heavily utilizes `rpfm_lib` types for data representation:
*   **`RFile`**: The base abstraction for any file within the cache [rpfm_lib/src/files/mod.rs]().
*   **`DB` and `Loc`**: Specialized table structures used for game data and localization [rpfm_lib/src/files/db/mod.rs:145-161](), [rpfm_lib/src/files/loc/mod.rs:116-121]().
*   **`Schema`**: Used to decode the binary data stored in the cache [rpfm_lib/src/schema/mod.rs:18-28]().

### Relationship with Optimizer
The `Optimizer` uses `Dependencies` to perform **ITM (Identical To Master)** checks. If a file in a mod is byte-for-byte identical to the version found in `Dependencies::vanilla_files`, it can be safely removed [rpfm_extensions/src/optimizer/mod.rs:22-23](), [rpfm_extensions/src/optimizer/mod.rs:117-117]().

### System Architecture Diagram
The following diagram shows how `Dependencies` acts as the data provider for other high-level modules.

Title: Dependencies Integration Architecture
```mermaid
graph LR
    subgraph "rpfm_lib (Core)"
        S["Schema"]
        RF["RFile / DB / Loc"]
    end

    subgraph "rpfm_extensions (Logic)"
        D["Dependencies"]
        DX["Diagnostics Engine"]
        OP["Pack Optimizer"]
    end

    S -- "Defines Structure" --> D
    RF -- "Loaded Into" --> D
    D -- "Provides References" --> DX
    D -- "Provides Vanilla Data" --> OP
    OP -- "Removes ITMs" --> RF
```
**Sources:** [rpfm_extensions/src/dependencies/mod.rs:11-30](), [rpfm_extensions/src/optimizer/mod.rs:104-118](), [rpfm_lib/src/files/db/mod.rs:96-113]()

---

## Startpos Generation Support

The module includes specific logic for handling `startpos.esf` generation, a common task in campaign modding [rpfm_extensions/src/dependencies/mod.rs:85-95]().

*   **`build_starpos_pre`**: Configures the `user.script.txt` and launches the game executable with parameters to trigger the Assembly Kit's startpos exporter [rpfm_extensions/src/dependencies/mod.rs:89-91]().
*   **`build_starpos_post`**: Monitors the game process and imports the resulting files (including victory objectives) back into the PackFile once the process terminates [rpfm_extensions/src/dependencies/mod.rs:91-93]().
*   **`GAMES_NEEDING_VICTORY_OBJECTIVES`**: A constant list of game keys (e.g., `KEY_WARHAMMER_3`, `KEY_ROME_2`) that require special handling for `victory_objectives.txt` [rpfm_extensions/src/dependencies/mod.rs:141-155]().

**Sources:** [rpfm_extensions/src/dependencies/mod.rs:85-155]()

---

# Page: Diagnostics Engine

# Diagnostics Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/diagnostics/anim_fragment_battle.rs](rpfm_extensions/src/diagnostics/anim_fragment_battle.rs)
- [rpfm_extensions/src/diagnostics/dependency.rs](rpfm_extensions/src/diagnostics/dependency.rs)
- [rpfm_extensions/src/diagnostics/mod.rs](rpfm_extensions/src/diagnostics/mod.rs)
- [rpfm_extensions/src/diagnostics/pack.rs](rpfm_extensions/src/diagnostics/pack.rs)
- [rpfm_extensions/src/diagnostics/portrait_settings.rs](rpfm_extensions/src/diagnostics/portrait_settings.rs)
- [rpfm_extensions/src/diagnostics/table.rs](rpfm_extensions/src/diagnostics/table.rs)
- [rpfm_extensions/src/diagnostics/text.rs](rpfm_extensions/src/diagnostics/text.rs)
- [rpfm_lib/src/utils.rs](rpfm_lib/src/utils.rs)
- [rpfm_ui/src/diagnostics_ui/connections.rs](rpfm_ui/src/diagnostics_ui/connections.rs)
- [rpfm_ui/src/diagnostics_ui/mod.rs](rpfm_ui/src/diagnostics_ui/mod.rs)
- [rpfm_ui/src/diagnostics_ui/slots.rs](rpfm_ui/src/diagnostics_ui/slots.rs)

</details>



The Diagnostics Engine is a validation framework within `rpfm_extensions` designed to detect errors, potential issues, and best practice violations in Total War mod files. It operates by performing parallelized checks across various file types, including DB tables, Locales, Pack structures, and specialized formats like `PortraitSettings` and `AnimFragmentBattle`.

## Architecture and Data Flow

The engine is built around the `Diagnostics` struct, which acts as both a configuration container (storing ignore lists) and a result repository. The primary entry point for validation is the `check` function, which leverages `rayon` for parallel processing of files within a `Pack`.

### High-Level Validation Flow

The following diagram illustrates how the `Diagnostics` engine coordinates checks across different file types and data sources.

**Diagnostics System Orchestration**
```mermaid
graph TD
    subgraph "rpfm_extensions::diagnostics"
        DIAG["Diagnostics::check()"]
        RES["results: Vec&lt;DiagnosticType&gt;"]
    end

    subgraph "Checkers"
        DB_C["table::TableDiagnostic::check()"]
        PACK_C["pack::PackDiagnostic::check()"]
        PORT_C["portrait_settings::PortraitSettingsDiagnostic::check()"]
        ANIM_C["anim_fragment_battle::AnimFragmentBattleDiagnostic::check()"]
        TEXT_C["text::TextDiagnostic::check()"]
    end

    subgraph "Data Sources"
        PACK["rpfm_lib::files::pack::Pack"]
        DEP["rpfm_extensions::dependencies::Dependencies"]
        SCHEMA["rpfm_lib::schema::Schema"]
    end

    PACK --> DIAG
    DEP --> DIAG
    SCHEMA --> DIAG
    
    DIAG --> DB_C
    DIAG --> PACK_C
    DIAG --> PORT_C
    DIAG --> ANIM_C
    DIAG --> TEXT_C

    DB_C --> RES
    PACK_C --> RES
    PORT_C --> RES
    ANIM_C --> RES
    TEXT_C --> RES
```
Sources: [rpfm_extensions/src/diagnostics/mod.rs:166-191](), [rpfm_extensions/src/diagnostics/table.rs:29-35](), [rpfm_extensions/src/diagnostics/pack.rs:103-107]()

## Core Components

### Diagnostic Levels and Reports
Every issue found is wrapped in a `DiagnosticReport` trait implementation, which provides a human-readable `message()` and a `DiagnosticLevel` (Error, Warning, or Info) [rpfm_extensions/src/diagnostics/mod.rs:135-147]().

| Level | Description |
| :--- | :--- |
| **Error** | Critical issues likely to cause game crashes (e.g., Invalid References, Missing Keys) [rpfm_extensions/src/diagnostics/mod.rs:51-51](). |
| **Warning** | Non-critical mistakes or potential issues (e.g., Duplicated Rows, ITM files) [rpfm_extensions/src/diagnostics/mod.rs:52-52](). |
| **Info** | Suggestions or informational notes (e.g., File Overwrites) [rpfm_extensions/src/diagnostics/mod.rs:53-53](). |

### Table Diagnostics (`table.rs`)
The most complex part of the engine, targeting DB and Loc files. It checks for:
*   **InvalidReference**: Foreign keys pointing to data not present in the current Pack, parent mods, or vanilla files [rpfm_extensions/src/diagnostics/table.rs:123-123]().
*   **TableIsDataCoring**: Tables that completely replace vanilla tables instead of appending/overriding specific rows [rpfm_extensions/src/diagnostics/table.rs:136-136]().
*   **DuplicatedCombinedKeys**: Rows that share the same primary keys, which leads to data overwrites in-game [rpfm_extensions/src/diagnostics/table.rs:127-127]().
*   **OutdatedTable**: Tables using a schema version that doesn't match the currently selected game [rpfm_extensions/src/diagnostics/table.rs:122-122]().

### Pack Diagnostics (`pack.rs`)
Checks the integrity of the `Pack` container itself:
*   **FileITM (Identical To Master)**: Files that are bit-for-bit identical to vanilla files, unnecessarily increasing mod size [rpfm_extensions/src/diagnostics/pack.rs:72-72]().
*   **InvalidPackName**: Detects spaces or invalid characters in the Pack filename that may cause issues with the game launcher [rpfm_extensions/src/diagnostics/pack.rs:69-69]().
*   **MissingLocDataFile**: Specific to modern Total War games requiring companion data files for localization [rpfm_extensions/src/diagnostics/pack.rs:71-71]().

Sources: [rpfm_extensions/src/diagnostics/table.rs:53-73](), [rpfm_extensions/src/diagnostics/pack.rs:45-52]()

## Code Entity Mapping

The following diagram bridges the natural language concepts of "Diagnostics" to the specific Rust structs and enums used in the implementation.

**Entity Mapping: UI to Extensions**
```mermaid
classDiagram
    class DiagnosticsUI {
        -diagnostics_table_model: QStandardItemModel
        -diagnostics_table_view: QTableView
        +check()
        +open_match()
    }
    class Diagnostics {
        +folders_ignored: Vec~String~
        +results: Vec~DiagnosticType~
        +check()
    }
    class DiagnosticType {
        <<enumeration>>
        AnimFragmentBattle
        Dependency
        Pack
        PortraitSettings
        Table
        Text
    }
    class TableDiagnosticReportType {
        <<enumeration>>
        OutdatedTable
        InvalidReference
        DuplicatedCombinedKeys
        TableIsDataCoring
    }

    DiagnosticsUI ..> Diagnostics : triggers
    Diagnostics "1" *-- "many" DiagnosticType : contains
    DiagnosticType <|-- TableDiagnosticReportType : categorized under Table
```
Sources: [rpfm_ui/src/diagnostics_ui/mod.rs:111-120](), [rpfm_extensions/src/diagnostics/mod.rs:168-191](), [rpfm_extensions/src/diagnostics/table.rs:53-73]()

## UI Integration

The `DiagnosticsUI` module in `rpfm_ui` manages the display and interaction with diagnostic results.

### Interaction Logic
1.  **Triggering**: Users can trigger a full check via `diagnostics_button_check_packfile` or a partial check via `diagnostics_button_check_current_packed_file` [rpfm_ui/src/diagnostics_ui/mod.rs:124-125]().
2.  **Filtering**: The UI provides checkboxes for every `DiagnosticType` variant, allowing users to hide specific categories like `checkbox_table_is_datacoring` or `checkbox_invalid_reference` [rpfm_ui/src/diagnostics_ui/mod.rs:147-163]().
3.  **Navigation**: Double-clicking a row in the `diagnostics_table_view` triggers `DiagnosticsUI::open_match`, which uses the `path` and `cells_affected` data to open the file and scroll directly to the erroneous cell [rpfm_ui/src/diagnostics_ui/slots.rs:124-134]().

### Ignore System
The engine supports granular ignoring of false positives:
*   **Ignore File/Folder**: Prevents the engine from scanning specific paths [rpfm_ui/src/diagnostics_ui/slots.rs:70-72]().
*   **Ignore Field**: Disables checks for specific columns (e.g., ignoring reference checks for a column known to contain dynamic strings) [rpfm_ui/src/diagnostics_ui/slots.rs:71-71]().
*   **Ignore Diagnostic for Pack**: Globally disables a specific check type for the entire session [rpfm_ui/src/diagnostics_ui/slots.rs:76-76]().

Sources: [rpfm_ui/src/diagnostics_ui/mod.rs:145-175](), [rpfm_ui/src/diagnostics_ui/slots.rs:100-121](), [rpfm_ui/src/diagnostics_ui/connections.rs:24-32]()

---

# Page: Global Search and Replace

# Global Search and Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/search/anim_fragment_battle.rs](rpfm_extensions/src/search/anim_fragment_battle.rs)
- [rpfm_extensions/src/search/atlas.rs](rpfm_extensions/src/search/atlas.rs)
- [rpfm_extensions/src/search/mod.rs](rpfm_extensions/src/search/mod.rs)
- [rpfm_extensions/src/search/portrait_settings.rs](rpfm_extensions/src/search/portrait_settings.rs)
- [rpfm_extensions/src/search/rigid_model.rs](rpfm_extensions/src/search/rigid_model.rs)
- [rpfm_extensions/src/search/schema.rs](rpfm_extensions/src/search/schema.rs)
- [rpfm_extensions/src/search/table.rs](rpfm_extensions/src/search/table.rs)
- [rpfm_extensions/src/search/text.rs](rpfm_extensions/src/search/text.rs)
- [rpfm_extensions/src/search/unit_variant.rs](rpfm_extensions/src/search/unit_variant.rs)
- [rpfm_extensions/src/search/unknown.rs](rpfm_extensions/src/search/unknown.rs)

</details>



The Global Search and Replace engine is a high-level subsystem within the `rpfm_extensions` crate designed to perform pattern matching and batch replacement across multiple data sources, including the currently open PackFile, parent mods, vanilla game files, and Assembly Kit data [rpfm_extensions/src/search/mod.rs:11-47](). It abstracts the complexity of different file formats through a trait-based architecture, allowing for unified search operations across DB tables, Lua scripts, 3D model metadata, and more.

## Core Architecture

The system is built around two primary traits: `Searchable` and `Replaceable`. These traits are implemented for various decoded file types within `rpfm_lib`, enabling the search engine to perform deep inspection of file contents rather than simple binary scanning.

### Trait Definitions
- **`Searchable`**: Defines the `search` function which returns a file-type-specific `SearchMatches` struct [rpfm_extensions/src/search/mod.rs:153-170]().
- **`Replaceable`**: Extends `Searchable` to include a `replace` function for batch text modification [rpfm_extensions/src/search/mod.rs:176-186]().

### Search Configuration
The `GlobalSearch` struct acts as the central controller for search operations. It maintains state for:
- **Pattern**: The string or regex to find [rpfm_extensions/src/search/mod.rs:54-56]().
- **Sources**: Where to look (Pack, Parent Mods, Vanilla, or All) [rpfm_extensions/src/search/mod.rs:41-47]().
- **Matching Mode**: Whether to treat the pattern as a literal string or a Regular Expression [rpfm_extensions/src/search/mod.rs:73-79]().

### Search Execution Flow
Search operations are typically performed in parallel using `rayon` to ensure high performance across thousands of files [rpfm_extensions/src/search/mod.rs:82]().

**Search Execution Logic Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPattern["'Search Pattern'"]
        SourceSelection["'Select Sources (Pack/Vanilla)'"]
    end

    subgraph "Code Entity Space"
        GS["GlobalSearch Struct"]
        S_Trait["Searchable Trait"]
        R_Trait["Replaceable Trait"]
        MatchMode["MatchingMode Enum"]
        
        GS -->|1. Set Config| MatchMode
        GS -->|2. Iterate Files| S_Trait
        S_Trait -->|3. Return| Results["SearchMatches (Table/Text/etc)"]
        Results -->|4. Optional| R_Trait
    end

    UserPattern -.-> GS
    SourceSelection -.-> GS
```
Sources: [rpfm_extensions/src/search/mod.rs:51-71](), [rpfm_extensions/src/search/mod.rs:153-186]()

## Supported File Matchers

The engine implements specialized matchers for different file types to provide context-aware results (e.g., row/column coordinates for tables, line numbers for text).

### DB and Loc Tables
Matches are performed on the `DecodedData` of table cells. The `TableMatches` struct stores the `column_name`, `column_number`, and `row_number` for every hit [rpfm_extensions/src/search/table.rs:32-71]().
- **Search Logic**: Iterates through rows and columns, converting cell data to strings via `data_to_string()` before matching [rpfm_extensions/src/search/table.rs:85-89]().
- **Replace Logic**: Directly modifies the `TableInMemory` data at the specific row/column index [rpfm_extensions/src/search/table.rs:118-124]().

### Text Files
Used for Lua scripts, XML, and other plain text formats.
- **`TextMatch`**: Captures the `row` (line number), and the `start`/`end` byte offsets [rpfm_extensions/src/search/text.rs:52-65]().
- **Processing**: Matches are processed line-by-line using `contents().lines()` [rpfm_extensions/src/search/text.rs:77]().

### RigidModel (3D Metadata)
RigidModel search is highly granular, inspecting specific metadata fields within the 3D format:
- **Skeleton ID** [rpfm_extensions/src/search/rigid_model.rs:48]().
- **Mesh Names** and **Material Names** [rpfm_extensions/src/search/rigid_model.rs:55-59]().
- **Texture Directories** and **Texture Paths** [rpfm_extensions/src/search/rigid_model.rs:61-71]().

### Schema Search
Unlike other matchers that search *data*, the schema matcher searches the **definitions** themselves. This is used to find which tables contain a specific column name [rpfm_extensions/src/search/schema.rs:37-53](). It iterates through `definitions()` and checks the `field.name()` of every versioned table [rpfm_extensions/src/search/schema.rs:66-72]().

### Other Specialized Matchers
| File Type | Searchable Fields |
| :--- | :--- |
| **Portrait Settings** | IDs, Camera skeleton nodes, Variant filenames [rpfm_extensions/src/search/portrait_settings.rs:45-60]() |
| **Anim Fragment** | Skeleton name, Table names, Locomotion graphs, Animation file paths [rpfm_extensions/src/search/anim_fragment_battle.rs:45-63]() |
| **Unit Variant** | Category names, Mesh files, Texture folders [rpfm_extensions/src/search/unit_variant.rs:45-54]() |
| **Atlas** | Texture atlas string entries [rpfm_extensions/src/search/atlas.rs:43-64]() |
| **Unknown** | Raw binary search across the `Vec<u8>` data [rpfm_extensions/src/search/unknown.rs:59-93]() |

## Replace Operations

Replacement is a destructive operation that modifies the files in memory. To maintain data integrity, RPFM follows specific rules:
1. **Reverse Order**: For text and binary files, replacements are performed from the end of the file to the beginning. This prevents index shifting from invalidating the offsets of subsequent matches [rpfm_extensions/src/search/text.rs:117-121](), [rpfm_extensions/src/search/unknown.rs:100-104]().
2. **Regex Limitations**: While search supports full Regex, the `replace` operation currently uses literal replacement patterns [rpfm_extensions/src/search/mod.rs:183]().
3. **Type Safety**: Replacement is only performed on types implementing `Replaceable`. Read-only or complex binary formats that do not implement this trait are excluded from batch replace [rpfm_extensions/src/search/mod.rs:175-176]().

**Data Flow for Replace Operation**
```mermaid
sequenceDiagram
    participant UI as GlobalSearchUI
    participant GS as GlobalSearch
    participant RFile as RFile (Decoded)
    participant Match as MatchObject

    UI->>GS: replace(replace_text)
    loop For each SearchMatch
        GS->>RFile: get_mut()
        GS->>Match: replace(pattern, new_text, data)
        Match->>RFile: apply_transformation()
    end
    GS-->>UI: return edited_status
```
Sources: [rpfm_extensions/src/search/mod.rs:68-71](), [rpfm_extensions/src/search/text.rs:112-125](), [rpfm_extensions/src/search/table.rs:113-127]()

## Implementation Details

### Regex Integration
The system uses the `regex` crate for pattern matching. `MatchingMode::Regex(Regex)` stores a pre-compiled `Regex` object [rpfm_extensions/src/search/mod.rs:81](). For binary (Unknown) files, it utilizes `regex::bytes::RegexBuilder` to search across raw byte slices [rpfm_extensions/src/search/unknown.rs:12-69]().

### Internal Utilities
- **`find_in_string`**: A helper function used by multiple matchers to perform standard string searches with case-sensitivity logic [rpfm_extensions/src/search/text.rs:94](), [rpfm_extensions/src/search/table.rs:179]().
- **`replace_match_string`**: A helper that handles the actual string substitution logic during replace operations [rpfm_extensions/src/search/text.rs:161]().

Sources:
- `rpfm_extensions/src/search/mod.rs`
- `rpfm_extensions/src/search/table.rs`
- `rpfm_extensions/src/search/text.rs`
- `rpfm_extensions/src/search/rigid_model.rs`
- `rpfm_extensions/src/search/schema.rs`
- `rpfm_extensions/src/search/unknown.rs`

---

# Page: Pack Optimizer

# Pack Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/dependencies/mod.rs](rpfm_extensions/src/dependencies/mod.rs)
- [rpfm_extensions/src/optimizer/mod.rs](rpfm_extensions/src/optimizer/mod.rs)
- [rpfm_lib/src/files/db/mod.rs](rpfm_lib/src/files/db/mod.rs)
- [rpfm_lib/src/files/loc/mod.rs](rpfm_lib/src/files/loc/mod.rs)
- [rpfm_lib/src/files/table/local.rs](rpfm_lib/src/files/table/local.rs)
- [rpfm_lib/src/files/table/mod.rs](rpfm_lib/src/files/table/mod.rs)
- [rpfm_lib/src/schema/mod.rs](rpfm_lib/src/schema/mod.rs)

</details>



The Pack Optimizer is a specialized module within the `rpfm_extensions` crate designed to reduce the size of PackFiles and improve mod compatibility. It achieves this by identifying and removing redundant data, such as files or table rows that are identical to those found in the vanilla game files (Identical To Master) or rows that match default "new row" values (Identical To New Row).

For Warhammer 3, the optimizer includes advanced logic for **Datacoring** detection, allowing it to generate `twad_key_deletes` tables. This enables mods to delete vanilla entries safely without needing to overwrite entire database tables, significantly increasing compatibility with other mods.

## Optimization Core Logic

The optimization process is driven by the `Optimizable` and `OptimizableContainer` traits. These traits allow the system to perform both granular file-level cleanup and global Pack-level restructuring.

### Key Components

| Component | Description |
| :--- | :--- |
| `Optimizable` | Trait for individual file types (DB, Loc, PortraitSettings) to define their own cleanup logic. |
| `OptimizableContainer` | Trait implemented by `Pack` to coordinate optimization across all contained files. |
| `OptimizerOptions` | Configuration struct to toggle specific optimizations (e.g., ITM removal, Datacore detection). |
| `twad_key_deletes` | A specialized table for Warhammer 3 used to "mask" or delete vanilla rows. |

### System Entity Map
The following diagram maps the high-level optimization concepts to their specific implementations in the `rpfm_extensions` and `rpfm_lib` crates.

**Optimizer Code Entity Map**
```mermaid
graph TD
    subgraph "rpfm_extensions (Optimizer Module)"
        [OptimizerOptions] --> |"Configures"| [OptimizableContainer]
        [OptimizableContainer] --> |"Implements for"| [Pack]
        [Optimizable] --> |"Implements for"| [DB]
        [Optimizable] --> |"Implements for"| [Loc]
        [Optimizable] --> |"Implements for"| [PortraitSettings]
        
        [Pack_optimize] --> |"Calls"| [DB_optimize]
        [Pack_optimize] --> |"Calls"| [Loc_optimize]
    end

    subgraph "rpfm_lib (Core Files)"
        [DB] --> [TableInMemory]
        [Loc] --> [TableInMemory]
        [TableInMemory] --> [DecodedData]
    end

    [Pack_optimize] -.-> |"Uses"| [Dependencies]
    [DB_optimize] -.-> |"Compares against"| [vanilla_files]
```
Sources: [rpfm_extensions/src/optimizer/mod.rs:100-161](), [rpfm_extensions/src/dependencies/mod.rs:161-180]()

## Optimization Workflows

### 1. ITM (Identical To Master) Removal
The optimizer identifies files or rows that provide no changes relative to the game's base data.
*   **File-level**: If `pack_remove_itm_files` is enabled, the system compares the hash or content of a file in the Pack against the same path in `Dependencies`. If identical, the file is marked for deletion [rpfm_extensions/src/optimizer/mod.rs:163-164]().
*   **Row-level**: For DB and Loc tables, the optimizer iterates through every `DecodedData` row. If a row exists in the corresponding vanilla table with the exact same values, it is removed [rpfm_extensions/src/optimizer/mod.rs:25-28]().

### 2. ITNR (Identical To New Row) Removal
When `table_remove_itnr_entries` is active, the optimizer generates a "default" row using `Table::new_row()` [rpfm_lib/src/files/table/mod.rs:213-213](). It then removes any rows in the current table that match this default, as they usually represent accidental additions during UI editing [rpfm_extensions/src/optimizer/mod.rs:29-29]().

### 3. Warhammer 3 Datacoring & Key Deletes
In Warhammer 3, "Datacoring" refers to a mod containing a full copy of a vanilla table but with some rows removed. This is traditionally bad for compatibility. RPFM's optimizer can detect this state and convert the "deletions" into a `twad_key_deletes` table.

**Datacore Processing Flow**
```mermaid
sequenceDiagram
    participant P as Pack::optimize
    participant D as DB::optimize
    participant DEP as Dependencies
    participant K as twad_key_deletes

    P->>D: optimize(options)
    Note over D: options.db_import_datacores_into_twad_key_deletes == true
    D->>DEP: Get vanilla version of this table
    DEP-->>D: Vanilla Rows
    D->>D: Identify rows present in Vanilla but missing in Pack
    D->>K: Add missing Primary Keys to twad_key_deletes
    K-->>P: New Table Generated
    Note over P: Pack now has "generated_deletes" file
```
Sources: [rpfm_extensions/src/optimizer/mod.rs:166-170](), [rpfm_extensions/src/optimizer/mod.rs:93-94](), [rpfm_extensions/src/dependencies/mod.rs:125-130]()

## Implementation Details

### The `optimize` Function
The primary entry point is `OptimizableContainer::optimize` for the `Pack` struct. It follows a specific execution order:
1.  **Initialize**: Load `Dependencies` to ensure vanilla data is available [rpfm_extensions/src/optimizer/mod.rs:140-146]().
2.  **Filter**: Determine which paths to optimize (all or a subset) [rpfm_extensions/src/optimizer/mod.rs:141-141]().
3.  **Process Tables**: For each DB/Loc file, decode the binary data into `TableInMemory` [rpfm_lib/src/files/table/local.rs:111-156]().
4.  **Apply Logic**: Execute `optimize` on the decoded object, which modifies the `table_data` (a `Vec<Vec<DecodedData>>`) in place [rpfm_lib/src/files/table/local.rs:150-152]().
5.  **Cleanup**: If a table has 0 rows remaining after optimization, it is flagged for removal from the Pack [rpfm_extensions/src/optimizer/mod.rs:30-30]().

### Configuration Options
The `OptimizerOptions` struct [rpfm_extensions/src/optimizer/mod.rs:161-174]() allows fine-grained control:
*   `db_optimize_datacored_tables`: Toggles optimization for tables detected as datacored (disabled by default as it can be destructive) [rpfm_extensions/src/optimizer/mod.rs:171-174]().
*   `pack_remove_itm_files`: Global toggle for byte-for-byte identical file removal [rpfm_extensions/src/optimizer/mod.rs:163-164]().

Sources: `rpfm_extensions/src/optimizer/mod.rs`, `rpfm_lib/src/files/table/mod.rs`, `rpfm_lib/src/files/table/local.rs`, `rpfm_extensions/src/dependencies/mod.rs`.

---

# Page: Translator and GLTF Export

# Translator and GLTF Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/gltf/mod.rs](rpfm_extensions/src/gltf/mod.rs)
- [rpfm_extensions/src/gltf/test.rs](rpfm_extensions/src/gltf/test.rs)
- [rpfm_extensions/src/translator/mod.rs](rpfm_extensions/src/translator/mod.rs)
- [rpfm_ui/src/packedfile_views/rigidmodel/connections.rs](rpfm_ui/src/packedfile_views/rigidmodel/connections.rs)
- [rpfm_ui/src/tools/translator/connections.rs](rpfm_ui/src/tools/translator/connections.rs)
- [rpfm_ui/src/tools/translator/mod.rs](rpfm_ui/src/tools/translator/mod.rs)
- [rpfm_ui/src/tools/translator/slots.rs](rpfm_ui/src/tools/translator/slots.rs)
- [rpfm_ui/ui_templates/rigid_model_editor.ui](rpfm_ui/ui_templates/rigid_model_editor.ui)
- [rpfm_ui/ui_templates/tool_translator_editor.ui](rpfm_ui/ui_templates/tool_translator_editor.ui)

</details>



This page details the implementation of high-level modding workflows in RPFM for localizing content and exporting 3D assets. It covers the translation system (integrating external APIs and the PackTran format) and the GLTF 2.0 pipeline for RigidModel assets.

## 1. Mod Translation Workflow

The translation system in RPFM allows modders to localize their work by extracting translatable strings from Loc files and managing them through an external JSON-based format (`PackTranslation`). It supports manual editing, auto-translation from vanilla data, and integration with third-party services like DeepL and ChatGPT.

### 1.1. Data Structures and Persistence

The core of the system is the `PackTranslation` struct, which acts as a container for all translatable strings within a specific PackFile.

| Struct | Role | Key Fields |
| :--- | :--- | :--- |
| `PackTranslation` | Root container for a pack's localization data. | `language`, `pack_name`, `translations` (HashMap) |
| `Translation` | Individual entry for a single Loc key. | `value_original`, `value_translated`, `needs_retranslation`, `removed` |

Translations are persisted as JSON files. When a user opens the Translator tool, RPFM attempts to load existing translations from the disk or creates a new set by scanning the Pack's Loc files [rpfm_extensions/src/translator/mod.rs:126-174]().

### 1.2. Translation Logic Flow

The system distinguishes between the "Source" (usually English) and the "Target" language. It uses `Dependencies` to resolve vanilla strings for auto-translation [rpfm_extensions/src/translator/mod.rs:182-190]().

**Translator Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        DeepL["DeepL API"]
        ChatGPT["OpenAI API"]
    end

    subgraph "Code Entity Space"
        UI["ToolTranslator (rpfm_ui)"]
        PT["PackTranslation (rpfm_extensions)"]
        Slots["ToolTranslatorSlots (rpfm_ui)"]
        Loc["Loc File (rpfm_lib)"]
    end

    User -->|Triggers| Slots
    Slots -->|ask_deepl| DeepL
    Slots -->|ask_chat_gpt| ChatGPT
    DeepL -->|Response| UI
    ChatGPT -->|Response| UI
    UI -->|save| PT
    PT -->|generate_loc| Loc
```
Sources: [rpfm_ui/src/tools/translator/mod.rs:131-170](), [rpfm_ui/src/tools/translator/slots.rs:86-123](), [rpfm_extensions/src/translator/mod.rs:59-74]().

### 1.3. API Integrations

RPFM supports several automated translation backends:
*   **DeepL**: Uses the `deepl` crate. It requires an API key and maps RPFM language codes to `deepl::Lang` [rpfm_ui/src/tools/translator/slots.rs:86-103]().
*   **ChatGPT**: Uses `chat_gpt_lib_rs`. It allows passing a "context" string to improve translation accuracy for specific game terms [rpfm_ui/src/tools/translator/slots.rs:105-123]().
*   **Google Translate**: A fallback web-based integration [rpfm_ui/src/tools/translator/slots.rs:125-142]().

### 1.4. Output Generation
The final step in the workflow is generating a specialized Loc file. To ensure translations override original mod entries, RPFM names the file `!!!!!!translated_locs.loc` (for Warhammer 1 and newer) or `localisation.loc` (for legacy games) [rpfm_extensions/src/translator/mod.rs:97-103]().

---

## 2. GLTF Export Pipeline

RPFM provides functionality to convert Total War's proprietary `RigidModel` (`.rigid_model_v2`) format into the industry-standard glTF 2.0 format. This enables modders to edit 3D meshes in tools like Blender.

### 2.1. Mapping RigidModel to glTF

Because the RigidModel format is optimized for the TW engine and glTF is a general-purpose format, the `rpfm_extensions` layer performs a structural mapping:

*   **LODs**: Each Level of Detail (LOD) in a RigidModel is exported as a separate `json::Scene` in the glTF document [rpfm_extensions/src/gltf/mod.rs:115-123]().
*   **Geometry**: Vertex data (positions, UVs, normals) is converted into binary buffers and encoded as Base64 URIs within the JSON file for portability [rpfm_extensions/src/gltf/mod.rs:133-154]().
*   **Materials**: RigidModel materials are mapped to glTF PBR materials. RPFM attempts to resolve textures (Diffuse, Normal, Gloss) using the `Dependencies` cache [rpfm_extensions/src/gltf/mod.rs:103-109]().

### 2.2. Implementation Detail: `gltf_from_rigid`

The primary entry point is the `gltf_from_rigid` function.

**GLTF Export Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        RM["RigidModel (rpfm_lib)"]
        Deps["Dependencies (rpfm_extensions)"]
        Export["gltf_from_rigid (rpfm_extensions)"]
        GltfRoot["gltf_json::Root"]
    end

    RM -->|mesh_blocks| Export
    Deps -->|resolve textures| Export
    Export -->|push Buffer| GltfRoot
    Export -->|push Accessor| GltfRoot
    Export -->|push Material| GltfRoot
    GltfRoot -->|to_writer| OutputFile[".gltf File"]
```
Sources: [rpfm_extensions/src/gltf/mod.rs:109-110](), [rpfm_extensions/src/gltf/mod.rs:125-145](), [rpfm_extensions/src/gltf/mod.rs:180-185]().

### 2.3. Mesh and Buffer Handling
The pipeline handles the conversion of vertex structures. Since Total War uses specific vertex formats (e.g., compressed tangents), RPFM decodes these into standard floating-point arrays before creating the glTF Accessors [rpfm_extensions/src/gltf/mod.rs:127-135]().

| RigidModel Component | glTF Component | Implementation Note |
| :--- | :--- | :--- |
| `MeshBlock` | `json::mesh::Primitive` | Maps a sub-mesh to a glTF primitive. |
| `Vertex` | `json::Accessor` | Interleaved vertex data is described via `byte_stride`. |
| `u16` Indices | `json::Accessor` | Exported as `ElementArrayBuffer`. |

Sources: [rpfm_extensions/src/gltf/mod.rs:125-131](), [rpfm_extensions/src/gltf/mod.rs:157-166](), [rpfm_extensions/src/gltf/mod.rs:180-185]().

### 2.4. UI Integration
The GLTF export is triggered from the `RigidModelView` in the UI. The `RigidModelSlots` handle the button click and call the extension logic [rpfm_ui/src/packedfile_views/rigidmodel/connections.rs:28-29](). The UI template includes an `export_gltf_button` located next to the version selection [rpfm_ui/ui_templates/rigid_model_editor.ui:39-44]().

---

# Page: Server and IPC Layer

# Server and IPC Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/comms.rs](rpfm_server/src/comms.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)
- [rpfm_server/src/settings.rs](rpfm_server/src/settings.rs)
- [rpfm_server/src/updater.rs](rpfm_server/src/updater.rs)
- [rpfm_ui/src/updater_ui/mod.rs](rpfm_ui/src/updater_ui/mod.rs)

</details>



The **Server and IPC Layer** defines the decoupled architecture of RPFM. Unlike traditional monolithic desktop applications, RPFM separates the graphical user interface (`rpfm_ui`) from the core logic via a client-server model. The backend, `rpfm_server`, handles heavy computations, file I/O, and state management, while `rpfm_ipc` defines the protocol used for communication over WebSockets or MCP.

### System Overview Diagram

This diagram illustrates the relationship between the UI, the Server, and the underlying library layers, identifying the primary communication channels.

```mermaid
graph TD
    subgraph "Frontend Space (rpfm_ui)"
        UI["rpfm_ui::app_ui"]
        WS_LOOP["rpfm_ui::communications::websocket_loop"]
    end

    subgraph "IPC Layer (rpfm_ipc)"
        MSG["Message&lt;T&gt;"]
        CMD["Command Enum"]
        RES["Response Enum"]
    end

    subgraph "Backend Space (rpfm_server)"
        WS_HAND["server_websocket::ws_handler"]
        SESS_MAN["session::SessionManager"]
        BACK_LOOP["background_thread::background_loop"]
        MCP["server_mcp::McpServer"]
    end

    subgraph "Core Logic"
        LIB["rpfm_lib"]
        EXT["rpfm_extensions"]
    end

    UI <--> WS_LOOP
    WS_LOOP <-->|WebSocket / JSON| WS_HAND
    WS_HAND <--> SESS_MAN
    SESS_MAN <--> BACK_LOOP
    BACK_LOOP <--> LIB
    BACK_LOOP <--> EXT
    MCP <-->|HTTP / JSON| SESS_MAN
```
**Sources:** [rpfm_server/src/main.rs:103-107](), [rpfm_server/src/session.rs:112-117](), [rpfm_ipc/src/messages.rs:89-93]()

---

## 4.1 rpfm_server Architecture
The `rpfm_server` crate is an [Axum](https://github.com/tokio-rs/axum)-based web server that manages multiple user sessions. Each session is isolated, spawning its own `background_loop` in a dedicated thread to process commands without blocking other clients.

*   **Session Management**: The `SessionManager` tracks active `Session` objects, each identified by a `SessionId`. Sessions persist after disconnection based on a configurable timeout to allow for UI restarts or reconnections.
*   **Command Processing**: The `background_loop` is the heart of the server. It receives `Command` variants, executes the requested logic using `rpfm_lib` or `rpfm_extensions`, and sends back a `Response`.
*   **Logging**: Integration with `rpfm_log` provides structured logging and Sentry crash reporting, ensuring backend errors are captured even if the UI is unresponsive.

For details, see [rpfm_server Architecture](#4.1).

**Sources:** [rpfm_server/src/main.rs:88-90](), [rpfm_server/src/session.rs:41-48](), [rpfm_server/src/background_thread.rs:122-159]()

---

## 4.2 IPC Protocol (rpfm_ipc)
The `rpfm_ipc` crate defines the "language" spoken between the frontend and backend. It is designed to be lightweight and serializable via `serde`.

| Entity | Role |
| :--- | :--- |
| `Message<T>` | A wrapper containing a `u64` correlation ID and the payload. |
| `Command` | Enum of all possible requests (e.g., `OpenPack`, `DecodePackedFile`, `SavePack`). |
| `Response` | Enum of all possible outcomes (e.g., `Success`, `PackInfo`, `Error(String)`). |
| `DataSource` | Metadata identifying if a file comes from the PackFile, GameFiles, or ParentMods. |

The use of correlation IDs in `Message<T>` allows the UI to send multiple asynchronous requests and correctly match incoming responses to the specific UI component that requested them.

For details, see [IPC Protocol (rpfm_ipc)](#4.2).

**Sources:** [rpfm_ipc/src/messages.rs:89-120](), [rpfm_ipc/src/helpers.rs:178-195]()

---

## 4.3 MCP (Model Context Protocol) Interface
In addition to the standard WebSocket interface, `rpfm_server` implements the **Model Context Protocol (MCP)**. This allows the RPFM backend to act as a "tool provider" for external agents, such as AI assistants or custom scripts.

*   **Tool Exposure**: RPFM commands like `TsvImport`, `TsvExport`, and `GetTableDefinition` are exposed as MCP tools.
*   **Integration**: The server nests an `http_service` under the `/mcp` route, utilizing the `rmcp` crate to handle the protocol handshake and tool execution.
*   **Stateless Interaction**: While WebSockets are preferred for the high-frequency updates of the Desktop UI, the MCP interface provides a standardized way for third-party tools to inspect and modify PackFiles.

For details, see [MCP (Model Context Protocol) Interface](#4.3).

**Sources:** [rpfm_server/src/main.rs:106-107](), [rpfm_server/src/server_mcp.rs:105-110](), [rpfm_server/src/server_mcp.rs:136-153]()

---

### Protocol Flow Diagram

This diagram maps the natural language "Request/Response" flow to the specific code entities involved in a typical operation (e.g., opening a PackFile).

```mermaid
sequenceDiagram
    participant UI as rpfm_ui::AppUI
    participant WS as rpfm_server::server_websocket
    participant BL as rpfm_server::background_thread
    
    UI->>WS: Message { id: 101, data: Command::OpenPack(path) }
    WS->>BL: send(Command::OpenPack)
    Note over BL: background_loop processes<br/>using rpfm_lib::pack::Pack::read()
    BL-->>WS: Response::ContainerInfo(info)
    WS-->>UI: Message { id: 101, data: Response::ContainerInfo(info) }
```
**Sources:** [rpfm_server/src/background_thread.rs:158-160](), [rpfm_server/src/session.rs:182-189](), [rpfm_ipc/src/messages.rs:20-32]()

---

# Page: rpfm_server Architecture

# rpfm_server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/comms.rs](rpfm_server/src/comms.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)
- [rpfm_server/src/settings.rs](rpfm_server/src/settings.rs)
- [rpfm_server/src/updater.rs](rpfm_server/src/updater.rs)
- [rpfm_ui/src/updater_ui/mod.rs](rpfm_ui/src/updater_ui/mod.rs)

</details>



The `rpfm_server` crate serves as the centralized backend for the Rusted PackFile Manager ecosystem. It is a multi-session, asynchronous server that handles heavy-duty operations such as PackFile manipulation, schema-based decoding, and dependency management. By offloading these tasks to a separate process (or thread), the UI remains responsive while the server executes complex logic via its dedicated background loops.

### System Overview

The server is built on the **Axum** web framework and uses **Tokio** for its asynchronous runtime [rpfm_server/src/main.rs:11-13](). It exposes three primary interfaces:
1.  **WebSocket (`/ws`)**: The main bidirectional pipe for IPC (Inter-Process Communication) [rpfm_server/src/main.rs:104]().
2.  **REST (`/sessions`)**: An endpoint to query active session metadata [rpfm_server/src/main.rs:105]().
3.  **MCP (`/mcp`)**: An implementation of the Model Context Protocol for AI and external tool integration [rpfm_server/src/main.rs:106]().

### Session Management

`rpfm_server` supports multiple isolated sessions. Each session represents a unique client state and possesses its own `background_loop` to ensure that a long-running operation in one session (e.g., saving a massive PackFile) does not block other clients.

#### Key Entities
*   **`SessionManager`**: Tracks all `ManagedSession` instances in a thread-safe `HashMap` [rpfm_server/src/session.rs:48-58](). It handles session creation and periodic cleanup of expired sessions [rpfm_server/src/main.rs:88-89]().
*   **`Session`**: Contains the session's unique ID, a reference count of active connections, and an `UnboundedSender` to push commands to its private background thread [rpfm_server/src/session.rs:74-90]().
*   **Timeout Logic**: Sessions persist for a default of 300 seconds after the last client disconnects, allowing for seamless UI restarts or reconnections [rpfm_server/src/session.rs:35]().

#### Session Data Flow
The following diagram illustrates how a client connects and maps to a dedicated background worker.

**Session-to-Backend Mapping**
```mermaid
graph TD
    subgraph "Network Layer (Axum)"
        WS["/ws (WebSocket)"]
        REST["/sessions (REST)"]
    end

    subgraph "Session Logic"
        SM["SessionManager"]
        S1["Session A"]
        S2["Session B"]
    end

    subgraph "Execution Layer"
        BT1["background_loop (Thread A)"]
        BT2["background_loop (Thread B)"]
    end

    WS -->|Lookup/Create| SM
    SM --> S1
    SM --> S2
    S1 -->|Owns| BT1
    S2 -->|Owns| BT2
    REST -->|Query| SM
```
Sources: [rpfm_server/src/main.rs:88-107](), [rpfm_server/src/session.rs:96-119]()

---

### The Background Loop (`background_thread.rs`)

The `background_loop` is the "engine room" of the server. It is an `async` function that runs indefinitely, processing `Command` variants received over a channel [rpfm_server/src/background_thread.rs:122-158]().

#### Internal State
Each loop maintains its own instance of:
*   **`packs`**: A `BTreeMap<String, Pack>` containing all open PackFiles for that session [rpfm_server/src/background_thread.rs:134]().
*   **`dependencies`**: An `Arc<RwLock<Dependencies>>` for game-specific data lookups [rpfm_server/src/background_thread.rs:144]().
*   **`schema`**: The current game's decoding schema [rpfm_server/src/background_thread.rs:130]().
*   **`clipboard_entries`**: A session-local clipboard for file operations [rpfm_server/src/background_thread.rs:140]().

#### Command Processing
When a `Command` is received, the loop matches the variant and invokes the corresponding logic from `rpfm_lib` or `rpfm_extensions`. Responses are sent back via an `UnboundedSender<Response>` provided with the command [rpfm_server/src/background_thread.rs:158-160]().

**Command Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client (UI)
    participant W as server_websocket
    participant B as background_loop
    participant L as rpfm_lib

    C->>W: JSON Message {id: 1, data: Command::GetPackInfo}
    W->>B: (Sender, Command::GetPackInfo)
    B->>L: pack.get_file_count()
    L-->>B: count
    B->>W: Response::I32(count)
    W-->>C: JSON Message {id: 1, data: Response::I32}
```
Sources: [rpfm_server/src/background_thread.rs:122-160](), [rpfm_ipc/src/messages.rs:86-94]()

---

### Communication Infrastructure

#### WebSocket Handler (`server_websocket.rs`)
The `ws_handler` upgrades HTTP connections to WebSockets. It performs a handshake where the client provides a `session_id`. If the ID is 0, the `SessionManager` creates a new session; otherwise, it attempts to reattach to an existing one [rpfm_server/src/main.rs:104]().

#### Message Correlation
The server uses the `Message<T>` struct from `rpfm_ipc` to wrap every communication. This struct includes a `u64` ID [rpfm_ipc/src/messages.rs:89-93](). The client sends a command with a specific ID, and the server guarantees that the corresponding response will carry the same ID, allowing the frontend to resolve asynchronous promises/futures [rpfm_ipc/src/messages.rs:24-32]().

---

### MCP Interface (`server_mcp.rs`)

The `McpServer` struct implements the Model Context Protocol, allowing the server to act as a tool provider for LLMs. It wraps standard IPC commands into MCP "Tools" using the `send_and_respond!` macro [rpfm_server/src/server_mcp.rs:45-77]().

*   **Tools**: Exposes functions like `open_packfiles`, `get_table_data`, and `call_command` (a generic passthrough for any IPC command) [rpfm_server/src/server_mcp.rs:114-164]().
*   **Tracing**: Every MCP tool call starts a new **Sentry transaction**, providing granular performance and error tracking for AI-driven operations [rpfm_server/src/server_mcp.rs:47-54]().

---

### Logging and Sentry Integration

The server integrates with `rpfm_log` to provide robust error tracking.

1.  **Initialization**: The logger is initialized in `main.rs` using `Logger::init` [rpfm_server/src/main.rs:66-69]().
2.  **Sentry Layer**: A `SentryLayer` is added to the `tracing_subscriber` registry, which automatically captures spans and events as Sentry breadcrumbs [rpfm_server/src/main.rs:73-78]().
3.  **Panic Handling**: In release builds, any panic in the server or background threads generates a local TOML crash report and uploads the backtrace to Sentry [rpfm_log/src/lib.rs:27-42]().
4.  **Allocation**: The server uses **MiMalloc** as its global allocator for high-performance memory management during large file operations [rpfm_server/src/main.rs:38-41]().

| Feature | Implementation |
| :--- | :--- |
| **Log Levels** | `info!`, `warn!`, `error!` macros from `rpfm_log` [rpfm_log/src/lib.rs:85]() |
| **Crash Reports** | TOML files with backtraces [rpfm_log/src/lib.rs:145-177]() |
| **Global State** | `SENTRY_DSN` static for remote reporting [rpfm_log/src/lib.rs:106]() |

Sources: [rpfm_server/src/main.rs:61-85](), [rpfm_log/src/lib.rs:11-49]()

---

# Page: IPC Protocol (rpfm_ipc)

# IPC Protocol (rpfm_ipc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/English_en.ftl](locale/English_en.ftl)
- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)

</details>



The `rpfm_ipc` crate defines the core communication protocol used between the RPFM frontend (`rpfm_ui`) and the backend server (`rpfm_server`). It establishes a structured, asynchronous message-passing system over WebSockets, allowing the UI to remain responsive while the server performs heavy file I/O and data processing.

## Message Structure and Correlation

Every communication exchange is encapsulated in a `Message<T>` struct. This wrapper is critical for the asynchronous nature of RPFM, as it allows the client to correlate responses with specific requests using a unique ID.

### Message Wrapper
The `Message<T>` struct is defined in `rpfm_ipc/src/messages.rs`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `u64` | A unique correlation ID generated by the sender. |
| `data` | `T` | The payload, which is either a `Command` (Client -> Server) or a `Response` (Server -> Client). |

[rpfm_ipc/src/messages.rs:89-93]()

### Correlation Mechanism
1.  **Generation**: The `CentralCommand` in the UI increments a static `MESSAGE_ID_COUNTER` for every new request [rpfm_ui/src/communications/mod.rs:35-105]().
2.  **Transmission**: The `Message<Command>` is serialized and sent via WebSocket [rpfm_ui/src/communications/mod.rs:107-112]().
3.  **Processing**: The server receives the message, processes the `Command`, and wraps the resulting `Response` in a new `Message<Response>` using the **same ID** [rpfm_server/src/server_websocket.rs]().
4.  **Reception**: The UI's `websocket_loop` uses the ID to route the response back to the specific `Receiver` that is waiting for it [rpfm_ui/src/communications/mod.rs:117-123]().

**Sources:** [rpfm_ipc/src/messages.rs:89-93](), [rpfm_ui/src/communications/mod.rs:35-123]()

## Command Categories

The `Command` enum is the primary entry point for requesting backend operations. Commands are grouped into logical categories:

### PackFile Operations
Used for high-level container management.
*   `NewPack`: Creates a new empty PackFile in memory [rpfm_ipc/src/messages.rs:168]().
*   `OpenPackfiles(Vec<PathBuf>)`: Loads one or more PackFiles from disk [rpfm_ipc/src/messages.rs:188]().
*   `SavePack(String)`: Writes the specified Pack (by key) to its current path [rpfm_ipc/src/messages.rs:175]().
*   `ClosePack(String)`: Removes a Pack from the server's active memory [rpfm_ipc/src/messages.rs:143]().

### PackedFile Operations
Used for manipulating individual files inside a Pack.
*   `DecodePackedFile(String, String, DataSource)`: Decodes a file (DB, Loc, Text, etc.) into a structured format [rpfm_ipc/src/messages.rs:326]().
*   `SavePackedFile(String, RFile)`: Updates the content of a file within a Pack [rpfm_ipc/src/messages.rs:360]().
*   `DeletePackedFiles(String, Vec<ContainerPath>)`: Removes files from a Pack [rpfm_ipc/src/messages.rs:264]().

### Schema and Settings
*   `GetSchema`: Retrieves the current game's schema definitions [rpfm_ipc/src/messages.rs:563]().
*   `SetSettings(Settings)`: Updates server-side configuration (e.g., game paths) [rpfm_ipc/src/messages.rs:578]().

### Diagnostics and Search
*   `DiagnosticsCheck(String)`: Triggers the `rpfm_extensions` diagnostic engine [rpfm_ipc/src/messages.rs:608]().
*   `GlobalSearch(GlobalSearch)`: Performs a cross-file search [rpfm_ipc/src/messages.rs:511]().

**Sources:** [rpfm_ipc/src/messages.rs:120-630]()

## WebSocket Message Flow

The communication flow relies on a dedicated `websocket_loop` in the UI and a `background_loop` in the server.

### UI-Server Communication Diagram
This diagram shows how a user action in `AppUI` triggers an IPC command that is processed by the `background_loop`.

Title: RPFM IPC Request-Response Lifecycle
```mermaid
sequenceDiagram
    participant UI as "AppUI (rpfm_ui)"
    participant CC as "CentralCommand (rpfm_ui)"
    participant WS as "websocket_loop (rpfm_ui)"
    participant S_WS as "ws_handler (rpfm_server)"
    participant B_LOOP as "background_loop (rpfm_server)"

    UI->>CC: send(Command::OpenPackfiles)
    Note over CC: Generate ID: 42
    CC->>WS: Message{id: 42, data: Command}
    WS->>S_WS: Binary WebSocket Message (Bincode)
    S_WS->>B_LOOP: Forward Command
    Note over B_LOOP: Process File I/O
    B_LOOP-->>S_WS: Response::ContainerInfo
    S_WS-->>WS: Message{id: 42, data: Response}
    WS-->>CC: Route to Receiver (ID 42)
    CC-->>UI: Result<ContainerInfo>
```
**Sources:** [rpfm_ui/src/communications/mod.rs:103-112](), [rpfm_server/src/server_websocket.rs:27-50](), [rpfm_server/src/background_thread.rs:158-165]()

## Response Types

The `Response` enum mirrors the `Command` enum, often providing specialized data structures defined in `rpfm_ipc::helpers`.

| Response Variant | Data Contained | Usage |
| :--- | :--- | :--- |
| `Success` | None | Acknowledgment for simple state changes. |
| `Error(String)` | Error message | Returned when an operation fails. |
| `RFileDecoded(RFileDecoded)` | Decoded table/text data | Result of `DecodePackedFile`. |
| `ContainerInfo(ContainerInfo)` | Pack metadata (type, version) | Result of `OpenPackfiles` or `SavePack`. |
| `VecStringContainerInfo` | Map of Pack Keys to Info | Result of `ListOpenPacks`. |

**Sources:** [rpfm_ipc/src/messages.rs:640-850](), [rpfm_ipc/src/helpers.rs:20-100]()

## Code Entity Mapping

The following diagram bridges the logical protocol concepts to the specific Rust entities implementing them.

Title: IPC Entity Mapping
```mermaid
graph TD
    subgraph "rpfm_ipc (Protocol)"
        MSG["struct Message&lt;T&gt;"]
        CMD["enum Command"]
        RES["enum Response"]
        HELP["mod helpers (ContainerInfo, DataSource)"]
    end

    subgraph "rpfm_ui (Client)"
        CC["struct CentralCommand"]
        WSL["fn websocket_loop"]
        SLOTS["struct AppUISlots"]
    end

    subgraph "rpfm_server (Server)"
        BGL["fn background_loop"]
        WSH["fn ws_handler"]
        SESS["struct Session"]
    end

    SLOTS -- calls --> CC
    CC -- serializes --> MSG
    MSG -- contains --> CMD
    MSG -- contains --> RES
    WSL -- communicates with --> WSH
    WSH -- dispatches to --> BGL
    BGL -- returns --> RES
    BGL -- uses --> HELP
```
**Sources:** [rpfm_ipc/src/messages.rs:28-93](), [rpfm_ui/src/communications/mod.rs:61-82](), [rpfm_server/src/background_thread.rs:122-157](), [rpfm_server/src/server_websocket.rs:11-27]()

---

# Page: MCP (Model Context Protocol) Interface

# MCP (Model Context Protocol) Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)

</details>



The MCP interface in `rpfm_server` provides a standardized way for AI models, external scripts, and third-party tools to interact with the RPFM backend. By exposing RPFM's internal commands as MCP tools, the server enables automated modding workflows and LLM-driven PackFile manipulation.

## Architecture and Data Flow

The MCP interface is hosted at the `/mcp` endpoint of `rpfm_server` [rpfm_server/src/main.rs:106-106](). It utilizes the `rmcp` crate to implement the Model Context Protocol over a streamable HTTP transport [rpfm_server/src/main.rs:93-100]().

When an MCP client connects, the `SessionManager` creates a dedicated `Session` [rpfm_server/src/main.rs:95-96](). This session spawns its own `background_loop` to handle commands in isolation [rpfm_server/src/session.rs:112-116](). MCP tool calls are translated into internal `Command` enums, sent to the background thread, and the resulting `Response` is serialized back to the MCP client [rpfm_server/src/server_mcp.rs:45-76]().

### MCP to Internal Command Mapping

The following diagram illustrates how a Natural Language request from an AI tool is bridged to the RPFM core logic through the MCP layer.

**Bridge: MCP Tool to RPFM Command**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User: 'Open my mod and list the files'"]
    end

    subgraph "MCP Interface (rpfm_server::server_mcp)"
        B["McpServer::tool_router"]
        C["tool_handler: open_packfiles"]
        D["tool_handler: list_open_packs"]
    end

    subgraph "IPC & Session Layer (rpfm_server::session)"
        E["Session::send(Command)"]
        F["Command::OpenPackFiles"]
        G["Command::ListOpenPacks"]
    end

    subgraph "Core Logic (rpfm_server::background_thread)"
        H["background_loop"]
        I["packs: BTreeMap<String, Pack>"]
    end

    A --> B
    B --> C
    B --> D
    C -->|send_and_respond!| E
    D -->|send_and_respond!| E
    E --> F
    E --> G
    F --> H
    G --> H
    H --> I
```
**Sources:** [rpfm_server/src/server_mcp.rs:105-110](), [rpfm_server/src/session.rs:179-189](), [rpfm_server/src/background_thread.rs:158-160](), [rpfm_ipc/src/messages.rs:120-163]()

## Key Components

### McpServer Class
The `McpServer` struct [rpfm_server/src/server_mcp.rs:105-110]() acts as the primary handler for MCP requests. It maintains an `Arc<Session>` to ensure that all tool calls made within an MCP connection are executed against the same persistent state (e.g., keeping PackFiles open between calls).

### Tool Registration and Routing
Tools are registered using the `tool_router!` macro [rpfm_server/src/server_mcp.rs:23-23](). Each tool defines its input parameters using `JsonSchema` to allow AI models to understand the required arguments [rpfm_server/src/server_mcp.rs:114-119]().

| Tool Name | RPFM Command | Purpose |
| :--- | :--- | :--- |
| `call_command` | `Command` (Generic) | Raw access to any IPC command via JSON string [rpfm_server/src/server_mcp.rs:114-119]() |
| `open_packfiles` | `Command::OpenPackFiles` | Loads one or more `.pack` files into the session [rpfm_server/src/server_mcp.rs:122-125]() |
| `list_open_packs` | `Command::ListOpenPacks` | Returns metadata for all currently open packs [rpfm_ipc/src/messages.rs:160-163]() |
| `get_game_selected` | `Command::GetGameSelected` | Identifies which Total War game is currently active [rpfm_ipc/src/messages.rs:365-368]() |
| `tsv_export` | `Command::ExportTSV` | Exports a DB or Loc table to a TSV file [rpfm_server/src/server_mcp.rs:136-143]() |

### Command Execution Macro
The `send_and_respond!` macro [rpfm_server/src/server_mcp.rs:45-76]() standardizes the execution flow:
1. **Tracing**: Starts a Sentry transaction for the tool call [rpfm_server/src/server_mcp.rs:47-56]().
2. **Dispatch**: Sends the `Command` to the `Session` [rpfm_server/src/server_mcp.rs:58-58]().
3. **Wait**: Asynchronously waits for the `Response` from the background thread [rpfm_server/src/server_mcp.rs:59-59]().
4. **Serialization**: Converts the `Response` enum to a JSON string for the MCP `CallToolResult` [rpfm_server/src/server_mcp.rs:65-75]().

**Sources:** [rpfm_server/src/server_mcp.rs:41-76](), [rpfm_server/src/main.rs:91-100](), [rpfm_ipc/src/messages.rs:21-53]()

## Integration with Session Management

The MCP interface is integrated into the server's multi-session architecture. This allows multiple external agents to work on different modding projects simultaneously without state collision.

**Sequence: MCP Tool Execution Flow**
```mermaid
sequenceDiagram
    participant Client as MCP Client (AI/Script)
    participant Axum as axum::Router (/mcp)
    participant McpSrv as McpServer
    participant Session as Session (rpfm_server::session)
    participant BG as background_loop (rpfm_server::background_thread)

    Client->>Axum: HTTP POST (tools/call)
    Axum->>McpSrv: handle_call(tool_name, params)
    McpSrv->>Session: send(Command)
    Session->>BG: mpsc::send((sender, Command))
    Note over BG: Process PackFile/DB Logic
    BG->>Session: mpsc::send(Response)
    Session->>McpSrv: Response
    McpSrv->>Client: JSON(CallToolResult)
```
**Sources:** [rpfm_server/src/main.rs:103-107](), [rpfm_server/src/session.rs:179-189](), [rpfm_server/src/background_thread.rs:158-160](), [rpfm_server/src/server_mcp.rs:58-60]()

## Observability and Sentry
The MCP interface redirects all standard logging to `stderr` to prevent interference with the protocol communication [rpfm_server/src/main.rs:71-78](). Every tool call is wrapped in a Sentry transaction with specific tags:
- `mcp.method.name`: Usually `tools/call` [rpfm_server/src/server_mcp.rs:52-52]().
- `mcp.tool.name`: The specific RPFM tool invoked [rpfm_server/src/server_mcp.rs:53-53]().
- `mcp.transport`: Fixed as `streamable-http` [rpfm_server/src/server_mcp.rs:54-54]().

**Sources:** [rpfm_server/src/main.rs:66-79](), [rpfm_server/src/server_mcp.rs:47-56](), [rpfm_log/src/lib.rs:186-200]()

---

# Page: User Interface (rpfm_ui)

# User Interface (rpfm_ui)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/English_en.ftl](locale/English_en.ftl)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)
- [rpfm_ui_common/src/icons/mod.rs](rpfm_ui_common/src/icons/mod.rs)
- [rpfm_ui_common/src/lib.rs](rpfm_ui_common/src/lib.rs)

</details>



The `rpfm_ui` crate provides a Qt6-based desktop frontend for the Rusted PackFile Manager. It utilizes a client-server architecture where the UI acts as a client to `rpfm_server`, communicating via an asynchronous IPC bridge. The interface is built using the `qt_widgets`, `qt_gui`, and `qt_core` Rust bindings, supplemented by custom C++ extensions for advanced table behaviors and performance-critical UI components.

## Architecture and Communication Bridge

RPFM UI follows a Signal/Slot architecture typical of Qt applications, but adapted for Rust's ownership model and asynchronous backend. The `AppUI` struct stores pointers to all static widgets and actions [rpfm_ui/src/app_ui/mod.rs:146-183](), while `AppUISlots` manages the logic triggered by user interactions [rpfm_ui/src/app_ui/slots.rs:97-180]().

Communication with the backend is handled by the `CentralCommand` system [rpfm_ui/src/communications/mod.rs:61-64](). Commands are sent via WebSockets to the server, and responses are processed through a `websocket_loop` that bridges the Tokio runtime with the Qt event loop [rpfm_ui/src/communications/mod.rs:64]().

### UI-Backend Entity Mapping
The following diagram illustrates how UI components map to the IPC communication layer and the underlying library entities.

```mermaid
graph TD
    subgraph "Natural Language: Frontend"
        MainWin["Main Window (QMainWindow)"]
        Tree["Pack Tree View"]
        TableEd["Table Editor"]
    end

    subgraph "Code Entity: rpfm_ui"
        AppUI["AppUI Struct"]
        CentralCmd["CENTRAL_COMMAND (CentralCommand)"]
        WSLoop["websocket_loop"]
    end

    subgraph "Code Entity: rpfm_ipc"
        IpcCmd["Command Enum"]
        IpcResp["Response Enum"]
    end

    MainWin --> AppUI
    AppUI --> CentralCmd
    CentralCmd -- "Send Message" --> IpcCmd
    IpcCmd -- "WebSocket" --> WSLoop
    WSLoop -- "Receive Message" --> IpcResp
    IpcResp --> AppUI
    Tree -- "TreeViewOperation" --> AppUI
    TableEd -- "Table References" --> CentralCmd
```
Sources: [rpfm_ui/src/app_ui/mod.rs:146-183](), [rpfm_ui/src/communications/mod.rs:28-64](), [rpfm_ui/src/app_ui/slots.rs:58-60]()

## Main Window and Application Lifecycle
The `AppUI` initializes the `QMainWindow`, sets up the complex menu hierarchy (PackFile, MyMod, View, Game Selected, Tools, About, Debug), and spawns the background Tokio runtime. It manages the global `UI_STATE` which tracks modification status and operational modes.
For details, see [Main Window and Application Lifecycle](#5.1).

## PackFile Contents Panel and Tree View
The `PackFileContentsUI` manages the primary navigation sidebar. It uses a `QTreeView` governed by the `PackTree` trait to display the virtual filesystem of open PackFiles. It handles folder-first sorting, drag-and-drop operations, and multi-pack management.
For details, see [PackFile Contents Panel and Tree View](#5.2).

## Table View Editor
The `TableView` system is the core of RPFM's data editing capabilities. It uses a `QStandardItemModel` architecture to handle DB and Loc tables. Features include foreign key lookups, "frozen" columns for easy navigation, and an undo/redo pipeline integrated with the backend.
For details, see [Table View Editor](#5.3).

## File Viewers and Editors
The `FileView` is a polymorphic container that hosts specialized editors based on the `FileType`.
| Editor Type | Description |
| :--- | :--- |
| **Text/Lua** | Syntax-highlighted code editing. |
| **RigidModel** | 3D mesh metadata and texture path editing. |
| **ESF/BMD** | Tree-based editors for nested binary structures. |
| **Image/Audio/Video** | Integrated media players and viewers. |

For details, see [File Viewers and Editors](#5.4).

## Global Search and Diagnostics
The `GlobalSearchUI` provides an interface for the `rpfm_extensions` search engine, allowing regex-based search and replace across thousands of files. The `DiagnosticsUI` displays real-time validation results (errors, warnings, info) to help modders maintain data integrity.
For details, see [Global Search UI and Diagnostics Panel](#5.5).

## Special Tools
RPFM includes high-level tools that automate complex multi-table tasks:
*   **Faction Painter**: Edits RGB values across faction-related tables.
*   **Unit Editor**: A simplified interface for editing unit stats.
*   **Translator**: Leverages DeepL/ChatGPT for automated mod localization.

For details, see [Special Tools](#5.6).

## Settings and Command Palette
The `SettingsUI` manages game paths, UI themes, and update channels. The **Command Palette** (Ctrl+Shift+P) provides a searchable overlay for quick access to all UI commands and files.
For details, see [Settings, Updates, and Command Palette](#5.7).

### UI Component Relationships
This diagram shows the ownership and signal flow between the major UI subsystems.

```mermaid
graph LR
    subgraph "UI Root"
        UI["UI Struct"]
    end

    subgraph "Panels"
        PC["PackFileContentsUI"]
        GS["GlobalSearchUI"]
        DI["DiagnosticsUI"]
        DE["DependenciesUI"]
    end

    subgraph "Editors"
        FV["FileView"]
        TV["TableView"]
    end

    UI --> PC
    UI --> GS
    UI --> DI
    UI --> DE
    PC -- "Open File" --> FV
    FV -- "Table Data" --> TV
    DI -- "Navigate" --> PC
    GS -- "Navigate" --> PC
```
Sources: [rpfm_ui/src/ui/mod.rs:81-87](), [rpfm_ui/src/ui/mod.rs:115-130](), [rpfm_ui/src/app_ui/slots.rs:172-177]()

---

# Page: Main Window and Application Lifecycle

# Main Window and Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/English_en.ftl](locale/English_en.ftl)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/settings_ui/backend.rs](rpfm_ui/src/settings_ui/backend.rs)
- [rpfm_ui/src/settings_ui/connections.rs](rpfm_ui/src/settings_ui/connections.rs)
- [rpfm_ui/src/settings_ui/mod.rs](rpfm_ui/src/settings_ui/mod.rs)
- [rpfm_ui/src/settings_ui/slots.rs](rpfm_ui/src/settings_ui/slots.rs)
- [rpfm_ui/src/settings_ui/tips.rs](rpfm_ui/src/settings_ui/tips.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)
- [rpfm_ui/src/ui_state/mod.rs](rpfm_ui/src/ui_state/mod.rs)
- [rpfm_ui/src/welcome_page_ui/mod.rs](rpfm_ui/src/welcome_page_ui/mod.rs)

</details>



This page details the initialization, execution, and termination phases of the RPFM UI, focusing on the `AppUI` struct, the central event loop, and the bridge between the Qt frontend and the Tokio-based backend.

## Application Entry Point

The application entry point is located in `rpfm_ui/src/main.rs`. RPFM uses a hybrid architecture:
1.  **Frontend**: A Qt6-based UI running on the main thread [rpfm_ui/src/main.rs:11-11]().
2.  **Backend**: A `tokio` runtime executing in a separate thread to handle asynchronous I/O and server communication [rpfm_ui/src/main.rs:47-47]().
3.  **Communication**: A WebSocket-based IPC mechanism bridged by a `websocket_loop` [rpfm_ui/src/communications/mod.rs:64-64]().

### Initialization Sequence

The `main` function performs the following steps:
1.  **Environment Setup**: Disables the terminal window on Windows release builds [rpfm_ui/src/main.rs:33-33]().
2.  **Qt Application**: Initializes `QApplication` and sets global metadata like `ORG_NAME` and `APP_NAME` [rpfm_ui/src/main.rs:35-35]().
3.  **Tokio Runtime**: Spawns a multi-threaded Tokio runtime [rpfm_ui/src/main.rs:160-161]().
4.  **WebSocket Bridge**: Spawns the `websocket_loop` within the Tokio runtime to manage IPC [rpfm_ui/src/main.rs:163-163]().
5.  **UI Construction**: Calls `UI::new()` to initialize the `AppUI` and secondary panels [rpfm_ui/src/ui/mod.rs:115-115]().

**Sources:** [rpfm_ui/src/main.rs:11-163](), [rpfm_ui/src/ui/mod.rs:115-131]()

---

## AppUI and QMainWindow Setup

The `AppUI` struct acts as the primary container for the `QMainWindow` and its associated menu systems [rpfm_ui/src/app_ui/mod.rs:146-151]().

### Menu Hierarchy
The menu bar is organized into several functional categories defined in `AppUI::new()`:

| Menu | Purpose | Key Actions |
| :--- | :--- | :--- |
| **PackFile** | Lifecycle of PackFiles | New, Open, Save, Settings, Quit [rpfm_ui/src/app_ui/mod.rs:182-192]() |
| **MyMod** | Modding workflow | New MyMod, Open Folder [rpfm_ui/src/app_ui/mod.rs:214-216]() |
| **View** | UI visibility | Toggle Panels (Tree, Search, Diagnostics) [rpfm_ui/src/app_ui/mod.rs:222-227]() |
| **Game Selected** | Game context | Launch Game, Change Game (WH3, Rome 2, etc.) [rpfm_ui/src/app_ui/mod.rs:233-255]() |
| **Tools** | Specialized editors | Faction Painter, Translator, Unit Editor [rpfm_ui/src/app_ui/slots.rs:152-154]() |
| **About** | Metadata | About RPFM, Check Updates [rpfm_ui/src/app_ui/mod.rs:266-268]() |
| **Debug** | Internal dev tools | Update Schema from AssKit, Reload StyleSheet [rpfm_ui/src/app_ui/mod.rs:274-277]() |

### Central Widget
The central widget of the `QMainWindow` is a `QTabWidget` (`tab_bar_packed_file`) which hosts the `FileView` instances for opened files [rpfm_ui/src/app_ui/mod.rs:152-152]().

**Sources:** [rpfm_ui/src/app_ui/mod.rs:146-277](), [rpfm_ui/src/app_ui/slots.rs:152-154]()

---

## Communication Bridge (CentralCommand)

Communication between the UI and the backend server is managed via the `CentralCommand` struct and the `websocket_loop`.

### The WebSocket Loop
The `websocket_loop` maintains a persistent connection to `rpfm_server`. It handles:
- **Outgoing Commands**: Receiving `IpcMessage<Command>` from the UI and sending them over the WebSocket [rpfm_ui/src/communications/mod.rs:103-112]().
- **Incoming Responses**: Receiving WebSocket messages and routing them back to the specific UI requester via crossbeam channels [rpfm_ui/src/communications/mod.rs:117-123]().
- **Session Management**: Handling reconnections and session ID tracking [rpfm_ui/src/communications/mod.rs:38-46]().

### Command Dispatch
Commands are dispatched using helper functions that abstract the channel logic:
- `send_ipc_command`: Synchronous command dispatch [rpfm_ui/src/communications/mod.rs:163-172]().
- `send_ipc_command_async`: Asynchronous dispatch that does not block the UI thread [rpfm_ui/src/communications/mod.rs:186-186]().

### Entity Space Mapping: IPC Bridge
Title: "RPFM IPC Communication Flow"
```mermaid
graph TD
    subgraph "UI Thread (Qt)"
        AppUI["AppUI / AppUISlots"]
        CC["CENTRAL_COMMAND (CentralCommand)"]
        AppUI -- "send_ipc_command(Command)" --> CC
    end

    subgraph "Tokio Runtime Thread"
        WSL["websocket_loop"]
        CC -- "UnboundedSender" --> WSL
        WSL -- "WebSocket (tungstenite)" --> Server["rpfm_server"]
    end

    Server -- "IpcMessage(Response)" --> WSL
    WSL -- "crossbeam::Sender" --> CC
    CC -- "Receiver::recv()" --> AppUI
```
**Sources:** [rpfm_ui/src/communications/mod.rs:61-186](), [rpfm_ui/src/main.rs:131-131]()

---

## Application Lifecycle

### 1. Initialization Phase
The `UI::new()` function initializes the static UI components and connects signals to slots.

Title: "UI Component Initialization"
```mermaid
graph TD
    Main["main()"] --> UINew["UI::new()"]
    UINew --> AppUI["AppUI::new()"]
    UINew --> GSUI["GlobalSearchUI::new()"]
    UINew --> PFUI["PackFileContentsUI::new()"]
    UINew --> DGUI["DiagnosticsUI::new()"]
    
    UINew --> TempSlots["AppUITempSlots::build()"]
    UINew --> AppSlots["AppUISlots::new()"]
    
    AppSlots --> SetConn["app_ui::connections::set_connections()"]
```
**Sources:** [rpfm_ui/src/ui/mod.rs:115-145]()

### 2. Operational Phase
During runtime, the `UI_STATE` global variable tracks the current `OperationalMode` (e.g., `Normal`, `MyMod`) and whether the current PackFile has unsaved changes [rpfm_ui/src/ui_state/mod.rs]().

### 3. Shutdown Phase
When `packfile_quit` is triggered, the application:
1.  Saves the current window geometry and state to `QSettings` [rpfm_ui/src/ui/mod.rs:151-152]().
2.  Triggers the cleanup of temporary folders [rpfm_ui/src/ui/mod.rs:35-35]().
3.  Terminates the Qt event loop, which subsequently drops the Tokio runtime and closes the IPC connection.

**Sources:** [rpfm_ui/src/app_ui/slots.rs:116-116](), [rpfm_ui/src/ui/mod.rs:151-152]()

---

## Settings and Backend Configuration

Settings are stored in the backend but accessed via the `settings_ui::backend` module. This module uses the `CENTRAL_COMMAND` to query or update configuration values [rpfm_ui/src/settings_ui/backend.rs:66-136]().

- **App-Exclusive Settings**: UI-only settings (like colors for modified tables) are initialized via `init_app_exclusive_settings` [rpfm_ui/src/settings_ui/backend.rs:41-41]().
- **Path Management**: The UI retrieves paths for the Assembly Kit, Schemas, and Game Data through IPC commands like `Command::ConfigPath` [rpfm_ui/src/settings_ui/backend.rs:138-168]().

**Sources:** [rpfm_ui/src/settings_ui/backend.rs:41-168]()

---

# Page: PackFile Contents Panel and Tree View

# PackFile Contents Panel and Tree View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_ui/src/dependencies_ui/mod.rs](rpfm_ui/src/dependencies_ui/mod.rs)
- [rpfm_ui/src/mymod_ui/mod.rs](rpfm_ui/src/mymod_ui/mod.rs)
- [rpfm_ui/src/pack_tree/mod.rs](rpfm_ui/src/pack_tree/mod.rs)
- [rpfm_ui/src/packedfile_views/animpack/mod.rs](rpfm_ui/src/packedfile_views/animpack/mod.rs)
- [rpfm_ui/src/packedfile_views/animpack/slots.rs](rpfm_ui/src/packedfile_views/animpack/slots.rs)
- [rpfm_ui/src/packfile_contents_ui/connections.rs](rpfm_ui/src/packfile_contents_ui/connections.rs)
- [rpfm_ui/src/packfile_contents_ui/mod.rs](rpfm_ui/src/packfile_contents_ui/mod.rs)
- [rpfm_ui/src/packfile_contents_ui/slots.rs](rpfm_ui/src/packfile_contents_ui/slots.rs)
- [rpfm_ui/src/packfile_contents_ui/tips.rs](rpfm_ui/src/packfile_contents_ui/tips.rs)

</details>



The **PackFile Contents Panel** is the primary navigational interface of RPFM. It provides a hierarchical representation of the currently open PackFiles, allowing users to browse, filter, and manipulate files and folders. This system is built upon a specialized Qt `QTreeView` and a set of Rust traits that abstract complex tree operations.

## Architecture and UI Components

The UI is encapsulated in the `PackFileContentsUI` struct, which manages the lifetime of the dock widget, the tree view, and the associated context menus.

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Dock Widget** | `packfile_contents_dock_widget` | The container panel that can be docked or floated. |
| **Tree View** | `packfile_contents_tree_view` | The `QTreeView` displaying the file hierarchy. |
| **Source Model** | `packfile_contents_tree_model` | A `QStandardItemModel` holding the actual data. |
| **Proxy Model** | `packfile_contents_tree_model_filter` | A `QSortFilterProxyModel` for real-time searching and filtering. |
| **Filter Logic** | `filter_timer_delayed_updates` | A `QTimer` used to debounce filter input to prevent UI lag. |

### Data Flow: Tree Update Pipeline
The following diagram illustrates how an operation (like adding a file) flows from the UI through the IPC layer and back to the Tree View.

**TreeView Operation Dispatch**
```mermaid
graph TD
    subgraph "UI Space"
        A["PackFileContentsUI (Slot)"] -->|Command::AddFile| B["CENTRAL_COMMAND"]
    end

    subgraph "IPC / Backend"
        B -->|Message| C["rpfm_server"]
        C -->|Response::Success| B
    end

    subgraph "Tree Synchronization"
        B -->|TreeViewOperation| D["PackTree::update_treeview"]
        D --> E["QStandardItemModel"]
        E --> F["QTreeView"]
    end
```
**Sources:** [rpfm_ui/src/packfile_contents_ui/mod.rs:81-130](), [rpfm_ui/src/pack_tree/mod.rs:107-160]()

## The PackTree Trait

The `PackTree` trait is the core abstraction for all TreeView-related logic in RPFM. It is implemented for `QPtr<QTreeView>` and provides a standardized API for managing file paths, selection, and node states.

### Key Functions
- **`add_row_to_path`**: Recursively builds the tree structure for a given string path, creating parent folders as needed. [rpfm_ui/src/pack_tree/mod.rs:113-114]()
- **`expand_treeview_to_item`**: Navigates the tree to a specific path and expands all parent nodes. [rpfm_ui/src/pack_tree/mod.rs:123-123]()
- **`get_item_types_from_selection`**: Converts the current UI selection into a vector of `ContainerPath` (File or Folder). [rpfm_ui/src/pack_tree/mod.rs:135-135]()
- **`update_treeview`**: The primary dispatcher for visual changes, handling `TreeViewOperation` variants. [rpfm_ui/src/pack_tree/mod.rs:160-160]()

### TreeViewOperation Enum
This enum defines the types of updates the tree can process:
- `Add(Vec<ContainerPath>)`: Adds new items to the tree.
- `Remove(Vec<ContainerPath>)`: Removes items.
- `Move(Vec<(ContainerPath, String)>)`: Handles renaming and drag-and-drop moves.
- `MarkAlwaysModified(Vec<ContainerPath>)`: Colors the item to indicate unsaved changes.

**Sources:** [rpfm_ui/src/pack_tree/mod.rs:111-165]()

## Context Menu Dynamics

The context menu is highly dynamic, changing its available actions based on whether the user has selected a File, a Folder, or the PackFile Root.

### Context Logic
- **Root Node Selection**: Enables Pack-level actions such as `Change PackFile Type`, `Optimize PackFile`, and `Install/Uninstall`. [rpfm_ui/src/packfile_contents_ui/mod.rs:134-162]()
- **Table Selection**: If a DB or Loc table is selected, it enables `Merge Tables` and `Update Table`. [rpfm_ui/src/packfile_contents_ui/mod.rs:127-129]()
- **MyMod Support**: If the PackFile is part of a "MyMod" project, additional actions like `Import` and `Export` are shown. [rpfm_ui/src/packfile_contents_ui/mod.rs:167-170]()

**Sources:** [rpfm_ui/src/packfile_contents_ui/slots.rs:81-132](), [rpfm_ui/src/packfile_contents_ui/connections.rs:45-80]()

## Multi-Pack and Dependencies Integration

RPFM supports displaying multiple sources within the UI, managed via the `DataSource` enum and the `ITEM_PACK_KEY` variant.

### Tree Hierarchies
1. **PackFile Tree**: The main editable PackFile.
2. **Dependencies Tree**: A read-only tree (managed by `DependenciesUI`) that allows users to browse vanilla game files and parent mods. [rpfm_ui/src/dependencies_ui/mod.rs:72-100]()
3. **AnimPack Tree**: A specialized view within the AnimPack editor that allows dragging files between the main PackFile and an internal AnimPack container. [rpfm_ui/src/packedfile_views/animpack/mod.rs:66-92]()

### Multi-Pack Implementation
To distinguish between items in different PackFiles (e.g., when multiple are open in the same view), the `PackTree` implementation uses `ITEM_PACK_KEY` (QVariant key 65) to store the unique identifier of the source PackFile on the root node.

**Code-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Data Storage (QStandardItem)"
        V20["ITEM_TYPE (20)"] --- F["File/Folder/Pack"]
        V21["ITEM_STATUS (21)"] --- S["Pristine/Added/Modified"]
        V65["ITEM_PACK_KEY (65)"] --- K["Pack Filename"]
    end

    subgraph "UI Traits (PackTree)"
        PT["PackTree Trait"] -->|reads| V65
        PT -->|updates| V21
    end
```
**Sources:** [rpfm_ui/src/pack_tree/mod.rs:52-83](), [rpfm_ui/src/pack_tree/mod.rs:156-157]()

## Drag-and-Drop and Folder-First Sorting

### Drag-and-Drop
Drag-and-drop is handled via a custom C++ FFI bridge. The `draggable_file_tree_view_drop_signal` captures the drop event and triggers the `move_items` slot. This slot calculates the destination path and sends a `Command::MovePackedFiles` to the backend.

### Sorting Logic
Sorting is implemented in the `QSortFilterProxyModel` subclass. RPFM enforces a **Folder-First** sorting rule:
1. Root nodes are always at the top.
2. Folders are sorted alphabetically before files.
3. Files are sorted alphabetically among themselves.

**Sources:** [rpfm_ui/src/packfile_contents_ui/connections.rs:34-36](), [rpfm_ui/src/packfile_contents_ui/slots.rs:156-165]()

---

# Page: Table View Editor

# Table View Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/colour_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/colour_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/combobox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/combobox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/doublespinbox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/doublespinbox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/qstring_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/qstring_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/spinbox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/spinbox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h](3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h](3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h)
- [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp)
- [rpfm_ui/src/ffi/mod.rs](rpfm_ui/src/ffi/mod.rs)
- [rpfm_ui/src/utils/mod.rs](rpfm_ui/src/utils/mod.rs)
- [rpfm_ui/src/views/table/connections.rs](rpfm_ui/src/views/table/connections.rs)
- [rpfm_ui/src/views/table/filter/connections.rs](rpfm_ui/src/views/table/filter/connections.rs)
- [rpfm_ui/src/views/table/filter/mod.rs](rpfm_ui/src/views/table/filter/mod.rs)
- [rpfm_ui/src/views/table/filter/slots.rs](rpfm_ui/src/views/table/filter/slots.rs)
- [rpfm_ui/src/views/table/mod.rs](rpfm_ui/src/views/table/mod.rs)
- [rpfm_ui/src/views/table/slots.rs](rpfm_ui/src/views/table/slots.rs)
- [rpfm_ui/src/views/table/utils.rs](rpfm_ui/src/views/table/utils.rs)
- [rpfm_ui/ui_templates/table_filter_groupbox.ui](rpfm_ui/ui_templates/table_filter_groupbox.ui)

</details>



The **Table View Editor** is the primary interface for manipulating tabular data within RPFM, including DB tables, Loc files, and various other specialized formats. It utilizes a robust Model/View architecture built on Qt6, extended with custom C++ logic to handle game-specific requirements like foreign key lookups, frozen columns, and complex filtering.

## Architecture Overview

The Table View system is built around the `TableView` struct, which manages the lifecycle of the Qt widgets and the underlying data models.

*   **Model Layer**: Uses `QStandardItemModel` to store the decoded data. Each cell is a `QStandardItem` enriched with custom data roles for state tracking (e.g., modified, added, has error).
*   **Proxy Layer**: A custom `QSortFilterProxyModel` (`QTableViewSortFilterProxyModel`) handles multi-column filtering and sorting.
*   **View Layer**: A specialized `QTableView` subclass, `QTableViewFrozen`, which provides the ability to "freeze" columns to the left side of the view.

### Code-to-System Mapping: Table View Components

The following diagram maps high-level editor features to their implementing code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Data Storage"]
        B["Filtering Logic"]
        C["UI Display"]
        D["Undo/Redo"]
        E["Column Freezing"]
    end

    subgraph "Code Entity Space"
        A --- A1["QStandardItemModel"]
        B --- B1["QTableViewSortFilterProxyModel"]
        C --- C1["TableView struct"]
        D --- D1["TableOperations enum"]
        E --- E1["QTableViewFrozen class"]
    end

    A1 --> mod_rs["rpfm_ui/src/views/table/mod.rs"]
    B1 --> filter_cpp["3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp"]
    C1 --> mod_rs
    D1 --> mod_rs
    E1 --> frozen_cpp["3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp"]
```
**Sources:** [rpfm_ui/src/views/table/mod.rs:198-210](), [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:43-46](), [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:12-15]()

## Data Loading and Item Roles

When a table is opened, `load_data` (and its variants) populates the `QStandardItemModel`. RPFM uses specific `i32` constants as custom data roles to store metadata within each `QStandardItem`.

| Role Constant | Value | Purpose |
| :--- | :--- | :--- |
| `ITEM_IS_KEY` | 20 | Identifies if the cell is part of a primary key. |
| `ITEM_IS_ADDED` | 21 | Marks a row as newly added in the current session. |
| `ITEM_IS_MODIFIED` | 22 | Marks a cell as modified compared to the initial load. |
| `ITEM_IS_MODIFIED_VS_VANILLA` | 24 | Marks a cell as different from the vanilla game data. |
| `ITEM_HAS_ERROR` | 25 | Flag for the Diagnostics engine to highlight errors. |
| `ITEM_SOURCE_VALUE` | 31 | Stores the original value for "Revert" operations. |
| `ITEM_VANILLA_VALUE` | 33 | Stores the value found in vanilla files for diffing. |

**Sources:** [rpfm_ui/src/views/table/mod.rs:128-141]()

## Custom Item Delegates

To provide specialized editors for different field types, RPFM implements several `QStyledItemDelegate` subclasses in C++. These are bridged to Rust via FFI in `rpfm_ui/src/ffi/mod.rs`.

*   **ComboBox Delegate**: Used for foreign key references. It provides a searchable dropdown of valid values from other tables [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:7-10]().
*   **SpinBox / DoubleSpinBox Delegates**: Provide numeric input with range validation based on the schema (e.g., `f32` or `i32`) [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp:21-32]().
*   **Colour Delegate**: Provides a color picker for RGB fields [rpfm_ui/src/ffi/mod.rs:114-120]().
*   **Extended Delegate**: A base class (`QExtendedStyledItemDelegate`) that handles drawing "modified" markers (triangles in cell corners) and diagnostic icons [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:12-16]().

## Filtering and Table View Profiles

The filtering system supports complex queries via `QTableViewSortFilterProxyModel`.

### Advanced Filtering
The filter accepts multiple groups of patterns. Logic applied:
1.  **Groups**: Within a group, all conditions must match (AND).
2.  **Global**: Across groups, if any group matches, the row is shown (OR) [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:93-96]().
3.  **Features**: Supports Regex, Case Sensitivity, "Not" (inversion), and filtering for blank or edited cells [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:109-114]().

### Table View Profiles
Users can save their column layout (visibility, order, and frozen status) as "Profiles". These are managed via `signal_mapper_profile_apply` and related slots in `TableViewSlots` [rpfm_ui/src/views/table/slots.rs:105-108]().

## Undo/Redo Pipeline

Undo/Redo is implemented using the `TableOperations` enum, which captures the state of the table before an action.

```mermaid
graph LR
    subgraph "Undo Pipeline"
        direction LR
        A["User Action"] --> B["Capture State"]
        B --> C["TableOperations Enum"]
        C --> D["History Stack"]
        D --> E["Undo Triggered"]
        E --> F["Apply Inverse Op"]
    end

    subgraph "Operation Types"
        C1["Editing(Vec<((row, col), Item)>)"]
        C2["AddRows(Vec<pos>)"]
        C3["RemoveRows(Vec<(pos, Data)>)"]
        C --- C1
        C --- C2
        C --- C3
    end
```
**Sources:** [rpfm_ui/src/views/table/mod.rs:177-193]()

When a change occurs, the `update_undo_model` utility function can be used to synchronize a hidden model used for tracking changes [rpfm_ui/src/views/table/utils.rs:70-80]().

## Frozen Columns Implementation

Column freezing is achieved through `QTableViewFrozen`. This class contains two `QTableView` instances: the main view and a `tableViewFrozen` instance [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:50]().

1.  **Synchronization**: The frozen view shares the same `QAbstractItemModel` as the main view [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:189-192]().
2.  **Geometry**: The frozen view is overlaid on top of the main view's viewport [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:174]().
3.  **Scrolling**: Vertical scrollbars are synchronized, while the frozen view's horizontal scrollbar is disabled [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:83-95]().
4.  **Toggling**: The `toggleFreezer` function hides or shows specific columns in the frozen overlay [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:24-29]().

**Sources:** [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:45-180](), [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h:12-42]()

## Cascade Edition and Lookups

The editor supports "Cascade Edition", allowing users to update a value in one table and automatically update all referencing foreign keys in other tables. This is facilitated by the `TableReferences` struct from `rpfm_extensions` [rpfm_ui/src/views/table/mod.rs:82]().

*   **Lookups**: When a cell has a foreign key, the `ComboBox` delegate fetches valid targets from the `DependenciesUI` cache [rpfm_ui/src/ffi/mod.rs:87-93]().
*   **Go to Definition**: A context menu action allows navigating directly to the table and row where a foreign key is defined [rpfm_ui/src/views/table/slots.rs:96]().

**Sources:** [rpfm_ui/src/views/table/mod.rs:117-121](), [rpfm_ui/src/views/table/slots.rs:93-97]()

---

# Page: File Viewers and Editors

# File Viewers and Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_lib/src/files/audio/mod.rs](rpfm_lib/src/files/audio/mod.rs)
- [rpfm_ui/src/global_search_ui/connections.rs](rpfm_ui/src/global_search_ui/connections.rs)
- [rpfm_ui/src/global_search_ui/mod.rs](rpfm_ui/src/global_search_ui/mod.rs)
- [rpfm_ui/src/global_search_ui/slots.rs](rpfm_ui/src/global_search_ui/slots.rs)
- [rpfm_ui/src/global_search_ui/tips.rs](rpfm_ui/src/global_search_ui/tips.rs)
- [rpfm_ui/src/packedfile_views/audio/mod.rs](rpfm_ui/src/packedfile_views/audio/mod.rs)
- [rpfm_ui/src/packedfile_views/audio/slots.rs](rpfm_ui/src/packedfile_views/audio/slots.rs)
- [rpfm_ui/src/packedfile_views/decoder/connections.rs](rpfm_ui/src/packedfile_views/decoder/connections.rs)
- [rpfm_ui/src/packedfile_views/decoder/mod.rs](rpfm_ui/src/packedfile_views/decoder/mod.rs)
- [rpfm_ui/src/packedfile_views/decoder/slots.rs](rpfm_ui/src/packedfile_views/decoder/slots.rs)
- [rpfm_ui/src/packedfile_views/dependencies_manager/mod.rs](rpfm_ui/src/packedfile_views/dependencies_manager/mod.rs)
- [rpfm_ui/src/packedfile_views/esf/esf_detailed_view/mod.rs](rpfm_ui/src/packedfile_views/esf/esf_detailed_view/mod.rs)
- [rpfm_ui/src/packedfile_views/esf/esftree/mod.rs](rpfm_ui/src/packedfile_views/esf/esftree/mod.rs)
- [rpfm_ui/src/packedfile_views/esf/mod.rs](rpfm_ui/src/packedfile_views/esf/mod.rs)
- [rpfm_ui/src/packedfile_views/esf/slots.rs](rpfm_ui/src/packedfile_views/esf/slots.rs)
- [rpfm_ui/src/packedfile_views/image/mod.rs](rpfm_ui/src/packedfile_views/image/mod.rs)
- [rpfm_ui/src/packedfile_views/mod.rs](rpfm_ui/src/packedfile_views/mod.rs)
- [rpfm_ui/src/packedfile_views/packfile_settings/mod.rs](rpfm_ui/src/packedfile_views/packfile_settings/mod.rs)
- [rpfm_ui/src/packedfile_views/portrait_settings/mod.rs](rpfm_ui/src/packedfile_views/portrait_settings/mod.rs)
- [rpfm_ui/src/packedfile_views/portrait_settings/slots.rs](rpfm_ui/src/packedfile_views/portrait_settings/slots.rs)
- [rpfm_ui/src/packedfile_views/rigidmodel/mod.rs](rpfm_ui/src/packedfile_views/rigidmodel/mod.rs)
- [rpfm_ui/src/packedfile_views/rigidmodel/slots.rs](rpfm_ui/src/packedfile_views/rigidmodel/slots.rs)
- [rpfm_ui/src/packedfile_views/table/mod.rs](rpfm_ui/src/packedfile_views/table/mod.rs)
- [rpfm_ui/src/packedfile_views/text/mod.rs](rpfm_ui/src/packedfile_views/text/mod.rs)
- [rpfm_ui/src/packedfile_views/text/slots.rs](rpfm_ui/src/packedfile_views/text/slots.rs)
- [rpfm_ui/src/packedfile_views/uic/mod.rs](rpfm_ui/src/packedfile_views/uic/mod.rs)
- [rpfm_ui/src/packedfile_views/unit_variant/slots.rs](rpfm_ui/src/packedfile_views/unit_variant/slots.rs)
- [rpfm_ui/src/packedfile_views/utils.rs](rpfm_ui/src/packedfile_views/utils.rs)
- [rpfm_ui/src/packedfile_views/vmd/connections.rs](rpfm_ui/src/packedfile_views/vmd/connections.rs)
- [rpfm_ui/src/packedfile_views/vmd/mod.rs](rpfm_ui/src/packedfile_views/vmd/mod.rs)
- [rpfm_ui/src/packedfile_views/vmd/slots.rs](rpfm_ui/src/packedfile_views/vmd/slots.rs)
- [rpfm_ui/ui_templates/audio_view.ui](rpfm_ui/ui_templates/audio_view.ui)
- [rpfm_ui/ui_templates/portrait_settings_editor.ui](rpfm_ui/ui_templates/portrait_settings_editor.ui)

</details>



This section covers the implementation of the file viewing and editing system in RPFM. The system is built around a polymorphic container that dynamically loads specialized editors based on the file type being accessed within a PackFile.

## The FileView Container

The `FileView` struct serves as the primary wrapper for any open file in the UI. It manages the lifecycle of the specific editor (e.g., Table, Text, Image) and provides common metadata such as the file path, its source (PackFile, Parent, Game), and a notes panel.

### Implementation and Data Flow
When a user selects a file in the PackFile TreeView, the `AppUI` requests a new `FileView`. The system then determines the appropriate `ViewType` (Internal or External) and initializes the specific sub-view.

- **Polymorphism**: The `View` enum [rpfm_ui/src/packedfile_views/mod.rs:133-159]() encapsulates all specialized view implementations, allowing the UI to treat them uniformly.
- **Lazy Loading**: Views are initialized via `new_view` functions that take a mutable reference to a `FileView` [rpfm_ui/src/packedfile_views/table/mod.rs:49-58]().
- **State Management**: The `FileView` tracks if a file is a preview, read-only, or has been modified [rpfm_ui/src/packedfile_views/mod.rs:108-120]().

### FileView Architecture
The following diagram shows how `FileView` bridges the high-level UI request to specific editor implementations.

**Diagram: FileView Component Association**
```mermaid
graph TD
    subgraph "Code Entity Space"
        FV["struct FileView"]
        VT["enum ViewType"]
        V["enum View"]
        
        subgraph "Specialized Editors"
            TV["PackedFileTableView"]
            TX["PackedFileTextView"]
            RM["RigidModelView"]
            DV["PackedFileDecoderView"]
            EV["PackedFileESFView"]
        end
    end

    FV -->|"contains"| VT
    VT -->|"Internal"| V
    V -->|"Table variant"| TV
    V -->|"Text variant"| TX
    V -->|"RigidModel variant"| RM
    V -->|"Decoder variant"| DV
    V -->|"Esf variant"| EV
    
    FV -->|"manages"| QW["Arc&lt;QBox&lt;QWidget&gt;&gt; (main_widget)"]
    FV -->|"notes"| NV["NotesView"]
```
Sources: [rpfm_ui/src/packedfile_views/mod.rs:108-159](), [rpfm_ui/src/packedfile_views/table/mod.rs:93-94]()

---

## Specialized Editors

### Table Editor (DB, Loc, Atlas)
The `PackedFileTableView` is the most complex editor, handling DB tables, Localization files, and Atlas data. It utilizes a custom `TableView` implementation that provides features like frozen columns, cell delegates, and foreign key lookups.

- **Initialization**: It extracts data from the `Response` sent by the communication thread [rpfm_ui/src/packedfile_views/table/mod.rs:61-67]().
- **Integration**: Connects to `GlobalSearchUI`, `DiagnosticsUI`, and `ReferencesUI` to provide a unified editing experience [rpfm_ui/src/packedfile_views/table/mod.rs:76-87]().

Sources: [rpfm_ui/src/packedfile_views/table/mod.rs:37-103]()

### Text and Lua Editor
The `PackedFileTextView` provides a syntax-highlighting editor for text-based formats (Lua, XML, GLSL, etc.).

- **Highlighting**: Uses `TextFormat` to map file extensions to highlighting modes like `LUA`, `XML`, or `CPP` [rpfm_ui/src/packedfile_views/text/mod.rs:76-91]().
- **FFI Bridge**: Calls C++ functions like `new_text_editor_safe` and `set_text_safe` to interface with the underlying KTextEditor-based widget [rpfm_ui/src/packedfile_views/text/mod.rs:93-97]().

Sources: [rpfm_ui/src/packedfile_views/text/mod.rs:55-110]()

### RigidModel Editor
The `RigidModelView` allows editing the metadata, LODs, and materials of 3D RigidModel files.

- **Structure**: Uses a `QTreeView` for LOD management and a `TableView` for material textures [rpfm_ui/src/packedfile_views/rigidmodel/mod.rs:94-107]().
- **Data Binding**: Binds UI elements like `visibility_spinbox` and `shader_name_lineedit` to the underlying `RigidModel` struct [rpfm_ui/src/packedfile_views/rigidmodel/mod.rs:100-105]().

Sources: [rpfm_ui/src/packedfile_views/rigidmodel/mod.rs:84-111]()

### ESF Tree Editor
The `PackedFileESFView` manages hierarchical ESF files (like `start_pos.esf`).

- **ESFTree Trait**: A specialized trait for `QTreeView` to handle ESF-specific operations like `get_esf_from_view` and `update_treeview` [rpfm_ui/src/packedfile_views/esf/esftree/mod.rs:49-60]().
- **Detailed View**: When a node is selected, `ESFDetailedView` dynamically generates UI widgets (spinboxes, checkboxes, or sub-tables) based on the `NodeType` [rpfm_ui/src/packedfile_views/esf/esf_detailed_view/mod.rs:67-108]().

Sources: [rpfm_ui/src/packedfile_views/esf/esftree/mod.rs:11-60](), [rpfm_ui/src/packedfile_views/esf/esf_detailed_view/mod.rs:149-188]()

---

## Binary Decoder View
The `PackedFileDecoderView` is a specialized tool for reverse-engineering unknown DB table versions or formats.

### Data Flow and Interaction
The decoder provides a triple-pane hex view alongside a field definition table.

1.  **Hex Views**: Displays index, raw hex, and decoded characters [rpfm_ui/src/packedfile_views/decoder/mod.rs:95-97]().
2.  **Field Definition**: Users add fields (Boolean, I32, String, etc.) to the `table_model` [rpfm_ui/src/packedfile_views/decoder/mod.rs:99-100]().
3.  **Real-time Update**: As fields are added, the `use_this` logic [rpfm_ui/src/packedfile_views/decoder/slots.rs:133-186]() attempts to decode the binary data at the current cursor position.

**Diagram: Decoder Interaction Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant V as PackedFileDecoderView
    participant S as PackedFileDecoderViewSlots
    participant L as rpfm_lib::binary

    U->>V: Selects Byte in Hex View
    V->>S: hex_view_selection_raw_sync()
    S->>V: hex_selection_sync(true)
    U->>V: Clicks "Use I32"
    V->>S: use_this_i32()
    S->>L: ReadBytes::read_i32()
    L-->>V: Value
    V->>V: Add Field to table_model
```
Sources: [rpfm_ui/src/packedfile_views/decoder/mod.rs:91-162](), [rpfm_ui/src/packedfile_views/decoder/slots.rs:101-186]()

---

## Image and Media Viewers

### Image Viewer
The `PackedFileImageView` handles standard image formats (PNG, JPG) and converted DDS files.
- **Implementation**: Uses a `QLabel` with a `QPixmap` [rpfm_ui/src/packedfile_views/image/mod.rs:38-41]().
- **DDS Support**: Attempts to load data into a `QPixmap`; if it fails, it suggests the modern loader [rpfm_ui/src/packedfile_views/image/mod.rs:63-68]().

Sources: [rpfm_ui/src/packedfile_views/image/mod.rs:38-91]()

### Portrait Settings Editor
A specialized editor for `portrait_settings.bin` files.
- **Structure**: Dual-list view for main entries and their variants [rpfm_ui/src/packedfile_views/portrait_settings/mod.rs:98-133]().
- **Visual Feedback**: Includes labels to display icon previews for diffuse and mask textures [rpfm_ui/src/packedfile_views/portrait_settings/mod.rs:156-164]().

Sources: [rpfm_ui/src/packedfile_views/portrait_settings/mod.rs:87-180]()

---

# Page: Global Search UI and Diagnostics Panel

# Global Search UI and Diagnostics Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/diagnostics/anim_fragment_battle.rs](rpfm_extensions/src/diagnostics/anim_fragment_battle.rs)
- [rpfm_extensions/src/diagnostics/dependency.rs](rpfm_extensions/src/diagnostics/dependency.rs)
- [rpfm_extensions/src/diagnostics/mod.rs](rpfm_extensions/src/diagnostics/mod.rs)
- [rpfm_extensions/src/diagnostics/pack.rs](rpfm_extensions/src/diagnostics/pack.rs)
- [rpfm_extensions/src/diagnostics/portrait_settings.rs](rpfm_extensions/src/diagnostics/portrait_settings.rs)
- [rpfm_extensions/src/diagnostics/table.rs](rpfm_extensions/src/diagnostics/table.rs)
- [rpfm_extensions/src/diagnostics/text.rs](rpfm_extensions/src/diagnostics/text.rs)
- [rpfm_lib/src/utils.rs](rpfm_lib/src/utils.rs)
- [rpfm_ui/src/dependencies_ui/slots.rs](rpfm_ui/src/dependencies_ui/slots.rs)
- [rpfm_ui/src/diagnostics_ui/connections.rs](rpfm_ui/src/diagnostics_ui/connections.rs)
- [rpfm_ui/src/diagnostics_ui/mod.rs](rpfm_ui/src/diagnostics_ui/mod.rs)
- [rpfm_ui/src/diagnostics_ui/slots.rs](rpfm_ui/src/diagnostics_ui/slots.rs)
- [rpfm_ui/src/global_search_ui/connections.rs](rpfm_ui/src/global_search_ui/connections.rs)
- [rpfm_ui/src/global_search_ui/mod.rs](rpfm_ui/src/global_search_ui/mod.rs)
- [rpfm_ui/src/global_search_ui/slots.rs](rpfm_ui/src/global_search_ui/slots.rs)
- [rpfm_ui/src/global_search_ui/tips.rs](rpfm_ui/src/global_search_ui/tips.rs)
- [rpfm_ui/src/packedfile_views/mod.rs](rpfm_ui/src/packedfile_views/mod.rs)
- [rpfm_ui/src/packedfile_views/table/mod.rs](rpfm_ui/src/packedfile_views/table/mod.rs)
- [rpfm_ui/src/references_ui/mod.rs](rpfm_ui/src/references_ui/mod.rs)
- [rpfm_ui/ui_templates/diagnostics_dock_widget.ui](rpfm_ui/ui_templates/diagnostics_dock_widget.ui)
- [rpfm_ui/ui_templates/filterable_tree_dock_widget.ui](rpfm_ui/ui_templates/filterable_tree_dock_widget.ui)
- [rpfm_ui/ui_templates/filterable_tree_widget.ui](rpfm_ui/ui_templates/filterable_tree_widget.ui)
- [rpfm_ui/ui_templates/global_search_dock_widget.ui](rpfm_ui/ui_templates/global_search_dock_widget.ui)
- [rpfm_ui/ui_templates/references_dock_widget.ui](rpfm_ui/ui_templates/references_dock_widget.ui)

</details>



This page details the implementation of the Global Search and Diagnostics systems within `rpfm_ui`. These components provide the primary interface for validating mod integrity and performing bulk operations across multiple files and data sources.

## Global Search UI

The `GlobalSearchUI` provides a centralized interface for searching and replacing data across the currently open PackFile, parent mods, game files, and Assembly Kit data [rpfm_ui/src/global_search_ui/mod.rs:132-192](). It supports plain text and Regex patterns, with specialized matchers for different file types.

### Architecture and Data Flow

The Global Search system follows a request-response pattern mediated by the IPC layer. The UI collects search parameters, sends a command to the backend, and populates the results into specialized tree views.

| Component | Role |
| :--- | :--- |
| `GlobalSearchUI` | Manages the search/replace widgets and result trees [rpfm_ui/src/global_search_ui/mod.rs:132-192](). |
| `GlobalSearchSlots` | Handles signals for triggering searches, toggling sources, and navigating results [rpfm_ui/src/global_search_ui/slots.rs:42-55](). |
| `GlobalSearch` | The underlying data structure in `rpfm_extensions` that performs the actual search logic [rpfm_ui/src/global_search_ui/mod.rs:58-69](). |

### Search Logic Execution
When a search is triggered via the `search` slot [rpfm_ui/src/global_search_ui/slots.rs:75-81](), the following flow occurs:
1. The UI gathers state from checkboxes (e.g., `search_on_db_checkbox`, `search_source_game`) [rpfm_ui/src/global_search_ui/mod.rs:145-175]().
2. A `Command::GlobalSearch` is sent to the backend.
3. The backend returns a `GlobalSearch` struct containing `MatchHolder` variants for each file type (Table, Text, Schema, etc.) [rpfm_ui/src/global_search_ui/mod.rs:58-69]().
4. `GlobalSearchUI::load_data` clears the current models and populates `matches_table_and_text_tree_model` and `matches_schema_tree_model` [rpfm_ui/src/global_search_ui/mod.rs:181-183]().

### Global Search Navigation Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks Search Result"]
    end

    subgraph "Code Entity Space"
        GS_UI["GlobalSearchUI"]
        GS_Slots["GlobalSearchSlots::open_match"]
        OpenMatch["GlobalSearchUI::open_match"]
        AppUI["AppUI::open_packedfile"]
        TableUtils["views::table::utils::open_subtable"]
    end

    UserAction --> GS_Slots
    GS_Slots --> OpenMatch
    OpenMatch -->|If File| AppUI
    OpenMatch -->|If Table Cell| TableUtils
```
Sources: [rpfm_ui/src/global_search_ui/slots.rs:121-130](), [rpfm_ui/src/global_search_ui/mod.rs:91]()

## Diagnostics Panel

The `DiagnosticsUI` manages the display and filtering of validation results generated by the `rpfm_extensions::diagnostics` engine. It allows modders to identify errors (e.g., invalid foreign keys) and warnings (e.g., duplicated rows) across the entire project [rpfm_extensions/src/diagnostics/mod.rs:11-54]().

### UI Structure
The diagnostics panel is a `QDockWidget` containing a `QTableView` driven by a `QSortFilterProxyModel` [rpfm_ui/src/diagnostics_ui/mod.rs:116-119]().

*   **Filtering**: Users can filter by severity (Error, Warning, Info) using tool buttons [rpfm_ui/src/diagnostics_ui/mod.rs:124-131]().
*   **Ignore System**: A context menu allows ignoring specific diagnostics for files, folders, or fields [rpfm_ui/src/diagnostics_ui/mod.rs:133-143](). These exclusions are persisted in the `Diagnostics` struct [rpfm_extensions/src/diagnostics/mod.rs:168-191]().

### Diagnostic Data Types
The system categorizes issues into several report types:
*   **TableDiagnostic**: Issues within DB or Loc tables like `InvalidReference` or `DuplicatedCombinedKeys` [rpfm_extensions/src/diagnostics/table.rs:53-73]().
*   **PackDiagnostic**: Container-level issues like `InvalidPackName` or `FileITM` (Identical To Master) [rpfm_extensions/src/diagnostics/pack.rs:45-52]().
*   **TextDiagnostic**: Scripting errors, specifically targeting Lua references marked with `--@db` [rpfm_extensions/src/diagnostics/text.rs:46-48](), [rpfm_extensions/src/diagnostics/text.rs:112-125]().

### Diagnostic Check Flow

```mermaid
graph LR
    subgraph "rpfm_ui (DiagnosticsUI)"
        Trigger["check() / check_on_path()"]
        Display["load_diagnostics_to_ui()"]
    end

    subgraph "rpfm_ipc"
        Cmd["Command::DiagnosticsCheck"]
    end

    subgraph "rpfm_extensions (Diagnostics)"
        Engine["Diagnostics::check()"]
        TCheck["TableDiagnostic::check()"]
        PCheck["PackDiagnostic::check()"]
    end

    Trigger --> Cmd
    Cmd --> Engine
    Engine --> TCheck
    Engine --> PCheck
    TCheck --> Display
    PCheck --> Display
```
Sources: [rpfm_ui/src/diagnostics_ui/mod.rs:65](), [rpfm_extensions/src/diagnostics/mod.rs:79-87](), [rpfm_extensions/src/diagnostics/pack.rs:106-114]()

## References Panel

The `ReferencesUI` is a specialized panel used to track where a specific value is referenced across the PackFile. It is primarily used for foreign key lookups.

*   **Implementation**: Defined in `rpfm_ui/src/references_ui/mod.rs` [rpfm_ui/src/references_ui/mod.rs:1-20]().
*   **Integration**: It is passed as a dependency to both `GlobalSearchUI` and `DiagnosticsUI` to facilitate navigation from a search result or diagnostic error to the actual table reference [rpfm_ui/src/global_search_ui/mod.rs:86](), [rpfm_ui/src/diagnostics_ui/mod.rs:73]().

## Implementation Details

### Result Navigation (`open_match`)
Both Search and Diagnostics implement an `open_match` function. This function is responsible for:
1.  Identifying the `DataSource` and `ContainerPath` of the match [rpfm_ui/src/diagnostics_ui/mod.rs:57-59]().
2.  Opening the relevant `FileView` via `AppUI` [rpfm_ui/src/packedfile_views/mod.rs:108-120]().
3.  If the file is a table, it uses `scroll_to_pos_and_select_safe` to highlight the specific row and column where the match or error was found [rpfm_ui/src/diagnostics_ui/mod.rs:67]().

### Severity and Markers
Diagnostics use color-coded markers in the UI to denote severity:
*   `ITEM_HAS_ERROR`: Critical issues [rpfm_ui/src/diagnostics_ui/mod.rs:76]().
*   `ITEM_HAS_WARNING`: Potential problems [rpfm_ui/src/diagnostics_ui/mod.rs:76]().
*   `ITEM_HAS_INFO`: General information [rpfm_ui/src/diagnostics_ui/mod.rs:76]().

Sources:
- `rpfm_ui/src/diagnostics_ui/mod.rs`
- `rpfm_ui/src/global_search_ui/mod.rs`
- `rpfm_ui/src/global_search_ui/slots.rs`
- `rpfm_extensions/src/diagnostics/mod.rs`
- `rpfm_extensions/src/diagnostics/table.rs`
- `rpfm_extensions/src/diagnostics/pack.rs`
- `rpfm_extensions/src/diagnostics/text.rs`
- `rpfm_ui/src/packedfile_views/mod.rs`

---

# Page: Special Tools

# Special Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpfm_extensions/src/translator/mod.rs](rpfm_extensions/src/translator/mod.rs)
- [rpfm_ui/src/tools/faction_painter/connections.rs](rpfm_ui/src/tools/faction_painter/connections.rs)
- [rpfm_ui/src/tools/faction_painter/mod.rs](rpfm_ui/src/tools/faction_painter/mod.rs)
- [rpfm_ui/src/tools/faction_painter/slots.rs](rpfm_ui/src/tools/faction_painter/slots.rs)
- [rpfm_ui/src/tools/mod.rs](rpfm_ui/src/tools/mod.rs)
- [rpfm_ui/src/tools/translator/connections.rs](rpfm_ui/src/tools/translator/connections.rs)
- [rpfm_ui/src/tools/translator/mod.rs](rpfm_ui/src/tools/translator/mod.rs)
- [rpfm_ui/src/tools/translator/slots.rs](rpfm_ui/src/tools/translator/slots.rs)
- [rpfm_ui/src/tools/unit_editor/connections.rs](rpfm_ui/src/tools/unit_editor/connections.rs)
- [rpfm_ui/src/tools/unit_editor/mod.rs](rpfm_ui/src/tools/unit_editor/mod.rs)
- [rpfm_ui/src/tools/unit_editor/slots.rs](rpfm_ui/src/tools/unit_editor/slots.rs)
- [rpfm_ui/src/tools/unit_editor/variant_unit_editor/connections.rs](rpfm_ui/src/tools/unit_editor/variant_unit_editor/connections.rs)
- [rpfm_ui/src/tools/unit_editor/variant_unit_editor/mod.rs](rpfm_ui/src/tools/unit_editor/variant_unit_editor/mod.rs)
- [rpfm_ui/src/tools/unit_editor/variant_unit_editor/slots.rs](rpfm_ui/src/tools/unit_editor/variant_unit_editor/slots.rs)
- [rpfm_ui/ui_templates/tool_faction_color_editor.ui](rpfm_ui/ui_templates/tool_faction_color_editor.ui)
- [rpfm_ui/ui_templates/tool_translator_editor.ui](rpfm_ui/ui_templates/tool_translator_editor.ui)
- [rpfm_ui/ui_templates/tool_unit_editor.ui](rpfm_ui/ui_templates/tool_unit_editor.ui)
- [rpfm_ui/ui_templates/tool_unit_editor_variant_editor.ui](rpfm_ui/ui_templates/tool_unit_editor_variant_editor.ui)

</details>



Special Tools are high-level UI wizards designed to simplify complex modding tasks that involve multiple database (DB) tables and localization (Loc) files. Unlike the standard Table View, which provides a raw grid interface, Special Tools present a curated, task-specific interface that abstracts away the underlying relational complexity.

### Tool Infrastructure

All special tools are built upon a common base class, `Tool`, which manages the dialog lifecycle, template loading, and data synchronization with the RPFM backend.

#### The Tool Base Class
The `Tool` struct `[rpfm_ui/src/tools/mod.rs:137-162]()` provides:
- **Template Loading**: Loads `.ui` files at runtime to build the interface `[rpfm_ui/src/tools/mod.rs:172-200]()`.
- **Path Management**: Tracks which `ContainerPath` entries are required (e.g., specific DB folders) `[rpfm_ui/src/tools/mod.rs:146]()`.
- **Data Source Handling**: Manages a cache of `RFile` objects from Game Files, Parent Files, and the current PackFile `[rpfm_ui/src/tools/mod.rs:149]()`.
- **Common Validations**: Ensures the selected game is supported and that schemas/dependencies are loaded before the tool opens `[rpfm_ui/src/tools/mod.rs:181-185]()`.

#### Tool Implementation Flow
The following diagram illustrates how a specialized tool inherits and utilizes the base `Tool` infrastructure.

**Tool Architecture and Data Flow**
```mermaid
graph TD
    subgraph "Base Infrastructure"
        T["Tool (rpfm_ui/src/tools/mod.rs)"]
        UI["Qt .ui Template"]
        PF["PackedFiles Cache (DataSource)"]
    end

    subgraph "Specialized Tools"
        FP["ToolFactionPainter"]
        UE["ToolUnitEditor"]
        TR["ToolTranslator"]
    end

    T --> FP
    T --> UE
    T --> TR
    
    UI -- "find_widget()" --> T
    PF -- "get_data_from_all_sources!" --> T
    
    FP -- "save_from_detailed_view()" --> PF
    UE -- "load_to_detailed_view()" --> PF
```
**Sources:** `[rpfm_ui/src/tools/mod.rs:137-162]()`, `[rpfm_ui/src/tools/mod.rs:74-114]()`, `[rpfm_ui/src/tools/faction_painter/mod.rs:97-126]()`.

---

### Faction Painter

The **Faction Painter** tool allows users to edit RGB colors for factions across multiple tables simultaneously. It specifically targets `faction_banners_tables` and `faction_uniform_colours_tables` `[rpfm_ui/src/tools/faction_painter/mod.rs:152-157]()`.

- **Supported Games**: Supports most modern Total War titles from Shogun 2 to Pharaoh `[rpfm_ui/src/tools/faction_painter/mod.rs:73-85]()`.
- **Implementation**:
    - Uses a `QListView` with a `QSortFilterProxyModel` to list available factions `[rpfm_ui/src/tools/faction_painter/mod.rs:100-102]()`.
    - Faction data (icons and names) is pulled from `factions_tables` and localization files `[rpfm_ui/src/tools/faction_painter/mod.rs:148-151]()`.
    - **Color Editing**: Utilizes `KColorCombo` widgets to provide a visual color picker for Primary, Secondary, and Tertiary colors `[rpfm_ui/ui_templates/tool_faction_color_editor.ui:85-106]()`.
    - **Data Flow**: When a faction is selected, `load_to_detailed_view` populates the pickers. On save, it generates new DB tables with the edited values `[rpfm_ui/src/tools/faction_painter/slots.rs:61-79]()`.

**Sources:** `[rpfm_ui/src/tools/faction_painter/mod.rs:11-15]()`, `[rpfm_ui/src/tools/faction_painter/mod.rs:133-161]()`, `[rpfm_ui/src/tools/faction_painter/slots.rs:34-42]()`.

---

### Unit Editor

The **Unit Editor** is the most complex special tool, providing a multi-tab interface to edit a unit's stats, requirements, and visual appearance.

- **Multi-Table Synchronization**: It manages data across `land_units_tables`, `main_units_tables`, `unit_variants_tables`, and associated `.loc` files `[rpfm_ui/src/tools/unit_editor/mod.rs:102-132]()`.
- **Sub-Tools**:
    - **VariantMesh Editor**: A specialized sub-tool (`SubToolVariantUnitEditor`) for configuring `variantmeshdefinition` files and unit cards `[rpfm_ui/src/tools/unit_editor/variant_unit_editor/mod.rs:89-143]()`.
- **Key Features**:
    - **Unit Copying**: Allows cloning an existing unit into a new key, automatically duplicating all related rows across all managed tables `[rpfm_ui/src/tools/unit_editor/mod.rs:165-171]()`.
    - **Dynamic UI**: Certain widgets are shown/hidden based on the `unit_caste` (e.g., cavalry-specific stats) `[rpfm_ui/src/tools/unit_editor/mod.rs:159-160]()`.

**Code Entity Association: Unit Editor**
| UI Component | Code Identifier | Role |
| :--- | :--- | :--- |
| **Unit List** | `unit_list_view` | Displays all units found in the Pack/Game `[rpfm_ui/src/tools/unit_editor/mod.rs:145]()` |
| **Stats Tabs** | `detailed_view_tab_widget` | Container for stat categories (Campaign, Battle, etc.) `[rpfm_ui/src/tools/unit_editor/mod.rs:150]()` |
| **Variant Button** | `variant_editor_tool_button` | Triggers the VariantMesh sub-tool `[rpfm_ui/src/tools/unit_editor/mod.rs:153]()` |
| **Loc Editors** | `loc_land_units_onscreen_name_line_edit` | Direct editing of localized unit names `[rpfm_ui/src/tools/unit_editor/mod.rs:186]()` |

**Sources:** `[rpfm_ui/src/tools/unit_editor/mod.rs:11-15]()`, `[rpfm_ui/src/tools/unit_editor/mod.rs:138-193]()`, `[rpfm_ui/src/tools/unit_editor/variant_unit_editor/mod.rs:11-15]()`.

---

### Translator Tool

The **Translator Tool** facilitates mod localization by integrating external APIs (DeepL, ChatGPT, Google Translate) with RPFM's internal translation logic.

- **Core Logic**: Built on the `PackTranslation` struct from `rpfm_extensions` `[rpfm_extensions/src/translator/mod.rs:124-139]()`.
- **Translation Flow**:
    1. **Extraction**: Identifies all `Loc` entries in a PackFile `[rpfm_extensions/src/translator/mod.rs:21]()`.
    2. **Persistence**: Saves translation progress in a JSON-based format `[rpfm_extensions/src/translator/mod.rs:28-29]()`.
    3. **Generation**: Compiles the final results into a `!!!!!!translated_locs.loc` file to ensure priority loading `[rpfm_extensions/src/translator/mod.rs:97-100]()`.
- **API Integration**:
    - **DeepL**: Uses `deepl` crate for professional-grade translation `[rpfm_ui/src/tools/translator/slots.rs:86-103]()`.
    - **ChatGPT**: Leverages `chat_gpt_lib_rs` to provide context-aware translations based on user-provided descriptions `[rpfm_ui/src/tools/translator/slots.rs:105-123]()`.
- **Visual Feedback**: Includes an HTML previewer that renders game-specific tags (colors, images, tooltips) using Regex-based parsing `[rpfm_ui/src/tools/translator/mod.rs:87-98]()`.

**Natural Language to Code: Translator**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["'Translate this mod to Spanish'"]
        B["'Use ChatGPT for context'"]
        C["'Preview game colors'"]
    end

    subgraph "Code Entity Space"
        A1["PackTranslation::new()"]
        B1["ToolTranslator::ask_chat_gpt()"]
        C1["ToolTranslator::to_html()"]
    end

    A -- "implements" --> A1
    B -- "calls" --> B1
    C -- "uses REGEX_COLOR" --> C1
```
**Sources:** `[rpfm_extensions/src/translator/mod.rs:11-43]()`, `[rpfm_ui/src/tools/translator/mod.rs:131-170]()`, `[rpfm_ui/src/tools/translator/slots.rs:49-142]()`.

---

# Page: Settings, Updates, and Command Palette

# Settings, Updates, and Command Palette

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/command_palette.h](3rdparty/src/qt_rpfm_extensions/include/command_palette.h)
- [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp](3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp)
- [rpfm_server/src/comms.rs](rpfm_server/src/comms.rs)
- [rpfm_server/src/settings.rs](rpfm_server/src/settings.rs)
- [rpfm_server/src/updater.rs](rpfm_server/src/updater.rs)
- [rpfm_ui/src/command_palette_ui/mod.rs](rpfm_ui/src/command_palette_ui/mod.rs)
- [rpfm_ui/src/settings_ui/backend.rs](rpfm_ui/src/settings_ui/backend.rs)
- [rpfm_ui/src/settings_ui/connections.rs](rpfm_ui/src/settings_ui/connections.rs)
- [rpfm_ui/src/settings_ui/mod.rs](rpfm_ui/src/settings_ui/mod.rs)
- [rpfm_ui/src/settings_ui/slots.rs](rpfm_ui/src/settings_ui/slots.rs)
- [rpfm_ui/src/settings_ui/tips.rs](rpfm_ui/src/settings_ui/tips.rs)
- [rpfm_ui/src/updater_ui/mod.rs](rpfm_ui/src/updater_ui/mod.rs)
- [rpfm_ui/src/updater_ui/slots.rs](rpfm_ui/src/updater_ui/slots.rs)

</details>



This section covers the configuration management, update synchronization, and the Command Palette overlay. RPFM utilizes a client-server model for settings, where the UI interacts with a persistent JSON-backed store in the server, while updates are managed through a combination of GitHub API checks and Git-based schema synchronization.

## Settings Management

RPFM's settings are split between UI-exclusive state (like window geometry) and shared configuration (like game paths).

### Architecture and Data Flow

Settings are stored by the server in `settings.json` [rpfm_server/src/settings.rs:31-31](). The server-side `Settings` struct manages various data types including booleans, integers, floats, strings, and raw byte vectors [rpfm_server/src/settings.rs:71-83]().

The UI communicates with this store via IPC commands defined in `rpfm_ipc`. The `rpfm_ui::settings_ui::backend` module provides wrapper functions that abstract these IPC calls [rpfm_ui/src/settings_ui/backend.rs:65-136]().

| Function | IPC Command | Purpose |
| :--- | :--- | :--- |
| `settings_bool` | `Command::SettingsGetBool` | Retrieves a boolean configuration. |
| `settings_set_string` | `Command::SettingsSetString` | Updates a string configuration. |
| `config_path` | `Command::ConfigPath` | Returns the OS-specific config directory. |
| `init_app_exclusive_settings` | N/A | Initializes UI-side QSettings for C++ extensions. |

Sources: [rpfm_server/src/settings.rs:71-83](), [rpfm_ui/src/settings_ui/backend.rs:65-136](), [rpfm_ui/src/settings_ui/backend.rs:41-63]().

### Game Path Detection

Upon initialization, the server attempts to automatically detect game installation paths using the `rpfm_lib` game registry [rpfm_server/src/settings.rs:120-169](). If a path is found and not currently set, it is automatically populated in the settings store [rpfm_server/src/settings.rs:137-139]().

### Settings UI Interaction

The `SettingsUI` struct contains the Qt widgets for the settings dialog [rpfm_ui/src/settings_ui/mod.rs:79-170](). Connections between widgets and backend logic are handled by `SettingsUISlots` [rpfm_ui/src/settings_ui/slots.rs:52-77]().

**Natural Language to Code Mapping: Settings System**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User changes Game Path"]
        B["User resets to Defaults"]
        C["App starts up"]
    end

    subgraph "Code Entity Space"
        A --> D["SettingsUI::update_entry_path"]
        D --> E["Command::SettingsSetString"]
        B --> F["SettingsUISlots::restore_default"]
        F --> G["Command::ClearSettings"]
        C --> H["Settings::init"]
        H --> I["SupportedGames::find_game_install_location"]
    end
```
Sources: [rpfm_ui/src/settings_ui/mod.rs:79-170](), [rpfm_ui/src/settings_ui/slots.rs:89-120](), [rpfm_server/src/settings.rs:91-113]().

---

## Update Subsystem

RPFM features a multi-tiered update system that handles the main executable, schemas, and specialized data like Lua autogen files.

### Update Channels
RPFM supports two update channels: **Stable** and **Beta** [rpfm_ui/src/updater_ui/mod.rs:65-70](). The `check_updates_rpfm` function logic allows users to "opt-out" of betas by selecting the Stable channel, which will trigger a "downgrade" if the latest stable version is older than the current beta [rpfm_server/src/updater.rs:145-151]().

### Components and Implementation

| Component | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **Main Program** | GitHub Releases via `self_update` | [rpfm_server/src/updater.rs:55-58]() |
| **Schemas** | Git-based synchronization | [rpfm_ui/src/updater_ui/slots.rs:78-93]() |
| **Lua Autogen** | Git-based synchronization | [rpfm_ui/src/updater_ui/slots.rs:95-110]() |
| **Old AK Data** | Git-based synchronization | [rpfm_ui/src/updater_ui/slots.rs:112-127]() |

### The Update Lifecycle
1. **Pre-check**: On startup, `UpdaterUI::new_with_precheck` sends async IPC commands to check for updates across all enabled categories [rpfm_ui/src/updater_ui/mod.rs:79-102]().
2. **Notification**: If updates are found, the `UpdaterUI` dialog is displayed [rpfm_ui/src/updater_ui/mod.rs:192-194]().
3. **Execution**: The server downloads the update to a temporary directory [rpfm_server/src/updater.rs:68-70]().
4. **Replacement**: Files are extracted and moved to the destination using a temporary replacement pattern to bypass OS file locks [rpfm_server/src/updater.rs:101-116]().
5. **Restart**: The UI prompts a restart, spawning a new process of the updated executable [rpfm_ui/src/updater_ui/slots.rs:65-67]().

**Update Sequence Diagram**

```mermaid
sequenceDiagram
    participant UI as rpfm_ui
    participant Srv as rpfm_server
    participant GH as GitHub API

    UI->>Srv: Command::CheckUpdates
    Srv->>GH: last_release(channel)
    GH-->>Srv: Release Metadata
    Srv-->>UI: Response::APIResponse
    Note over UI: User clicks "Update Program"
    UI->>Srv: Command::UpdateMainProgram
    Srv->>GH: Download Asset (ZIP)
    Srv->>Srv: Extract & Move (self_update)
    Srv-->>UI: Response::Success
    UI->>UI: SystemCommand::spawn(new_exe)
    UI->>UI: exit(10)
```
Sources: [rpfm_ui/src/updater_ui/mod.rs:79-194](), [rpfm_server/src/updater.rs:61-123](), [rpfm_ui/src/updater_ui/slots.rs:48-76]().

---

## Command Palette

The Command Palette is a Qt-based overlay providing quick access to files and internal actions, inspired by VS Code.

### FFI and C++ Implementation
The core UI for the palette is implemented in C++ (`CommandPalettePopup`) to handle complex focus and event filtering [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp:119-175](). It uses a custom `CommandPaletteDelegate` to render two-line items (Title and Detail/Category) [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp:14-84]().

### Modes of Operation
1. **File Mode (Ctrl+P)**: Triggers `show_file_palette`. It recursively collects all file paths from the current PackFile tree model and populates the palette [rpfm_ui/src/command_palette_ui/mod.rs:41-77](). Selecting an item triggers `AppUI::open_packedfile` [rpfm_ui/src/command_palette_ui/mod.rs:96-107]().
2. **Command Mode (Ctrl+Shift+P)**: Triggers `show_command_palette`. It crawls the main menu bar, tree context menus, and active view menus to collect all `QAction` objects [rpfm_ui/src/command_palette_ui/mod.rs:113-160]().

**Code Mapping: Command Palette Components**

```mermaid
graph LR
    subgraph "Rust (rpfm_ui)"
        A["show_file_palette"]
        B["show_command_palette"]
        C["collect_actions_from_menu"]
    end

    subgraph "C++ (qt_rpfm_extensions)"
        D["CommandPalettePopup"]
        E["CommandPaletteDelegate"]
        F["new_command_palette_safe"]
    end

    A --> F
    B --> F
    F --> D
    D --> E
    C --> D
```
Sources: [rpfm_ui/src/command_palette_ui/mod.rs:41-110](), [rpfm_ui/src/command_palette_ui/mod.rs:113-160](), [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp:14-84]().

---

# Page: Qt C++ Extensions (3rdparty)

# Qt C++ Extensions (3rdparty)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/command_palette.h](3rdparty/src/qt_rpfm_extensions/include/command_palette.h)
- [3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/kcolor_combo.h](3rdparty/src/qt_rpfm_extensions/include/kcolor_combo.h)
- [3rdparty/src/qt_rpfm_extensions/include/kline_edit_custom.h](3rdparty/src/qt_rpfm_extensions/include/kline_edit_custom.h)
- [3rdparty/src/qt_rpfm_extensions/include/kmessage_widget.h](3rdparty/src/qt_rpfm_extensions/include/kmessage_widget.h)
- [3rdparty/src/qt_rpfm_extensions/include/kshortcuts_dialog.h](3rdparty/src/qt_rpfm_extensions/include/kshortcuts_dialog.h)
- [3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h](3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h)
- [3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h](3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h)
- [3rdparty/src/qt_rpfm_extensions/include/qt_subclasses_global.h](3rdparty/src/qt_rpfm_extensions/include/qt_subclasses_global.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h](3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h](3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h)
- [3rdparty/src/qt_rpfm_extensions/include/text_editor.h](3rdparty/src/qt_rpfm_extensions/include/text_editor.h)
- [3rdparty/src/qt_rpfm_extensions/include/treeview_filter.h](3rdparty/src/qt_rpfm_extensions/include/treeview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro](3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro)
- [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp](3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp](3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp](3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp](3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp)
- [rpfm_ui/build.rs](rpfm_ui/build.rs)
- [rpfm_ui/src/command_palette_ui/mod.rs](rpfm_ui/src/command_palette_ui/mod.rs)
- [rpfm_ui/src/packedfile_views/notes/mod.rs](rpfm_ui/src/packedfile_views/notes/mod.rs)
- [rpfm_ui/src/packedfile_views/unit_variant/mod.rs](rpfm_ui/src/packedfile_views/unit_variant/mod.rs)
- [rpfm_ui/src/views/table/filter/connections.rs](rpfm_ui/src/views/table/filter/connections.rs)
- [rpfm_ui/src/views/table/filter/mod.rs](rpfm_ui/src/views/table/filter/mod.rs)
- [rpfm_ui/src/views/table/filter/slots.rs](rpfm_ui/src/views/table/filter/slots.rs)
- [rpfm_ui/src/views/table/search/mod.rs](rpfm_ui/src/views/table/search/mod.rs)
- [rpfm_ui/ui_templates/table_filter_groupbox.ui](rpfm_ui/ui_templates/table_filter_groupbox.ui)

</details>



The `qt_rpfm_extensions` library is a custom C++ static library that extends the Qt framework to provide specialized UI components and behaviors required by RPFM. Because RPFM is written in Rust, this library serves as a bridge, implementing complex GUI logic—such as frozen table columns and multi-column filtering—that is more performant or idiomatic to implement directly in C++ using Qt's private APIs or complex inheritance.

### Library Architecture and Build System

The library is located in `3rdparty/src/qt_rpfm_extensions` and is managed by a Qt Project file (`.pro`) [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro:1-142](). It integrates several **KDE Frameworks (KF6)** components to provide advanced functionality like syntax highlighting and icon management [3rdparty/src/qt_rpfm_extensions/qt_rpfm_extensions.pro:11-13]().

The build process is integrated into the `rpfm_ui` crate via its `build.rs` script. Depending on the operating system, it invokes `nmake` (Windows) or `make` (Linux/macOS) to compile the C++ source into a static library which is then linked into the final Rust binary [rpfm_ui/build.rs:98-120]().

### C++ to Rust FFI Bridge

To allow Rust code to interact with these C++ classes, the library exposes a set of `extern "C"` functions. These functions handle instantiation and provide access to methods that are not easily accessible through standard automated bindings.

**FFI Communication Flow**

```mermaid
graph LR
    subgraph "Rust Space (rpfm_ui)"
        A["ffi/mod.rs"] -- "calls" --> B["extern C functions"]
    end

    subgraph "C++ Space (qt_rpfm_extensions)"
        B -- "instantiates" --> C["QTableViewFrozen"]
        B -- "triggers" --> D["QTableViewSortFilterProxyModel"]
        B -- "wraps" --> E["KActionCollection"]
    end

    C -- "Inherits" --> F["QTableView"]
    D -- "Inherits" --> G["QSortFilterProxyModel"]
```

**Sources:** [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:18-38](), [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:9-40](), [rpfm_ui/src/ffi/mod.rs:1-100]()

---

### Key Components

#### 1. Custom Item Delegates
RPFM utilizes a suite of `QStyledItemDelegate` subclasses to handle the rendering and editing of specific data types within tables (e.g., DB and Loc files). These include specialized editors for foreign keys (comboboxes), numeric ranges (spinboxes), and color pickers.

*   **Extended Delegate:** A base class that adds support for "cell markers" (e.g., modified, added, or error indicators) [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:1-50]().
*   **Specialized Delegates:** Includes `ComboboxItemDelegate`, `SpinBoxItemDelegate`, `DoubleSpinBoxItemDelegate`, and `TreeItemDelegate`.

For details, see [Custom Item Delegates](#6.1).

#### 2. Table View Extensions
The `QTableViewFrozen` class implements the "Frozen Columns" feature, allowing users to keep specific columns (like keys) visible while scrolling horizontally through large tables [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:45-180](). It achieves this by overlaying a secondary `QTableView` that shares the same data model but only renders the frozen columns.

For details, see [Table View Extensions and FFI Bridge](#6.2).

#### 3. Advanced Table Filtering
The `QTableViewSortFilterProxyModel` extends Qt's standard filtering to support RPFM's multi-column filter UI. It allows for complex logic such as:
*   Regex and Case Sensitivity per column [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:110-112]().
*   "NOT" filters and blank cell matching [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:111-113]().
*   Filtering by row state (e.g., showing only edited cells) [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:49-71]().

For details, see [Table View Extensions and FFI Bridge](#6.2).

#### 4. KDE Integration and Command Palette
The library wraps several KDE Frameworks widgets to enhance the UI:
*   **KBusyIndicatorWidget:** Displayed during long-running operations in the `QMainWindowCustom` [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:26-64]().
*   **KActionCollection:** Used to manage shortcuts and integrate with the `KShortcutsDialog` for user-configurable keybindings [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp:13-75]().
*   **Command Palette:** A VSCode-style searchable command overlay implemented in `CommandPalette` [3rdparty/src/qt_rpfm_extensions/src/command_palette.cpp:1-100]().

**Entity Association Diagram**

| Code Entity (C++) | Role | Linked Rust Entity |
| :--- | :--- | :--- |
| `QMainWindowCustom` | Main window with drag-drop & busy indicator | `crate::app_ui::AppUI` |
| `QTableViewFrozen` | Table with sticky columns | `crate::views::table::TableView` |
| `QTableViewSortFilterProxyModel` | Complex multi-row/column filter | `crate::views::table::filter::FilterView` |
| `KActionCollection` | Shortcut management | `crate::ffi::shortcut_collection_init` |
| `ExtendedQStyledItemDelegate` | Base for cell markers/styling | `crate::views::table::utils::setup_item_delegates` |

**Sources:** [3rdparty/src/qt_rpfm_extensions/include/q_main_window_custom.h:1-40](), [3rdparty/src/qt_rpfm_extensions/src/kshortcuts_dialog.cpp:5-28](), [rpfm_ui/src/views/table/mod.rs:1-200]()

---

### Build and Initialization
The library must be initialized before the `QApplication` starts, particularly for icon theme management. The `init_icon_theme` function ensures that **Breeze Icons** are correctly loaded and recolored for dark themes [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:14-16]().

**Sources:** [3rdparty/src/qt_rpfm_extensions/src/q_main_window_custom.cpp:14-39](), [rpfm_ui/build.rs:98-119]()

---

# Page: Custom Item Delegates

# Custom Item Delegates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/colour_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/colour_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/combobox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/combobox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/doublespinbox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/doublespinbox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/qstring_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/qstring_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h](3rdparty/src/qt_rpfm_extensions/include/qt_long_long_spinbox.h)
- [3rdparty/src/qt_rpfm_extensions/include/spinbox_item_delegate.h](3rdparty/src/qt_rpfm_extensions/include/spinbox_item_delegate.h)
- [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp](3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp](3rdparty/src/qt_rpfm_extensions/src/unit_variant_item_delegate.cpp)

</details>



RPFM utilizes a suite of custom `QStyledItemDelegate` subclasses to handle the specialized data types and visual requirements of Total War PackFiles. These delegates extend the standard Qt editing behavior to support foreign key lookups, color picking, localized numeric formatting, and cell-level status markers (e.g., modified, added, or error states).

## Architecture and Base Delegate

The foundation of the delegate system is `QExtendedStyledItemDelegate`. This class extends `QStyledItemDelegate` to provide shared functionality across all specialized delegates, specifically the painting of cell markers and the management of theme-aware colors.

### QExtendedStyledItemDelegate
This class handles the logic for drawing visual indicators based on data stored in specific `Qt::UserRole` offsets. It manages a `diag_timer` to prevent background diagnostic processes from stealing focus during active editing [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:64-72]().

**Key Visual Markers:**
*   **Key Columns:** Painted with a semi-transparent yellow background [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:123-142]().
*   **Modification States:** Draws vertical lines on the side of the cell to indicate if a row is added (green) or modified (yellow) [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:145-170]().
*   **Diagnostics:** Draws colored markers for Errors, Warnings, and Info diagnostics [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:173-195]().

### Theme Management
Delegates dynamically refresh their color palettes by monitoring `QGuiApplication::palette().cacheKey()`. If the system palette changes (e.g., switching to Dark Mode), `refreshThemeColorsIfNeeded` re-reads color configurations from `QSettings` [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:33-61]().

### Data Flow for Markers
The following diagram illustrates how `QExtendedStyledItemDelegate` maps `QStandardItem` data roles to visual markers during the `paint` operation.

**Delegate Marker Mapping**
```mermaid
graph TD
    subgraph "QStandardItem Data Roles"
        R20["Role 20: isKey"]
        R21["Role 21: isAdded"]
        R22["Role 22: isModified"]
        R25["Role 25: isError"]
        R26["Role 26: isWarning"]
    end

    subgraph "QExtendedStyledItemDelegate::paint"
        Paint["paint()"]
        Brush["Set Background Brush"]
        Pen["Set QPen Color"]
        DrawRect["drawRect (Key Bg)"]
        DrawLine["drawLine (Status Mark)"]
    end

    R20 -->|true| Brush
    Brush --> DrawRect
    R21 -->|true| Pen
    R22 -->|true| Pen
    R25 -->|true| Pen
    Pen --> DrawLine
```
Sources: [3rdparty/src/qt_rpfm_extensions/src/extended_q_styled_item_delegate.cpp:75-120](), [3rdparty/src/qt_rpfm_extensions/include/extended_q_styled_item_delegate.h:13-43]()

---

## Specialized Delegates

### ComboBox Delegate (Foreign Keys)
`QComboBoxItemDelegate` is used for fields that reference other tables. It supports both a list of values and an optional list of "lookups" (human-readable descriptions for the keys) [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:15-24]().

*   **Editable Mode:** Can be configured to allow users to type values not present in the dropdown [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:37]().
*   **Lookup Support:** If lookups are provided, it uses a internal `QStandardItemModel` to store values in `Role 2` and descriptions in `Role 40` [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:42-47]().

### Numeric Delegates
RPFM provides delegates for various integer and floating-point types to ensure strict validation.

| Class | Supported Types | Editor Widget | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `QSpinBoxItemDelegate` | i16, i32, i64 | `QSpinBox` / `QLineEdit` | i64 uses `QLineEdit` with `toLongLong` validation because standard `QSpinBox` only supports 32-bit integers [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp:31-48](). |
| `QDoubleSpinBoxItemDelegate` | F32, F64 | `QDoubleSpinBox` | Sets range to max float and decimals to 4 [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp:28-31](). |

The `QDoubleSpinBoxItemDelegate` also overrides `displayText` to strip trailing zeros and unnecessary decimal points for cleaner table presentation [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp:53-84]().

### Color Delegate
`QColourPickerItemDelegate` provides a visual color editor for hexadecimal color strings (common in faction tables).
*   **Painting:** It renders a small colored square next to the hex code in the cell [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp:93-98]().
*   **Editor:** Launches a `QColorDialog` when the cell is edited [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp:32-34]().
*   **Data Conversion:** Automatically handles the conversion between `#RRGGBB` strings and the raw hex format stored in the model [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp:46-54]().

### Tree Item Delegate
`QTreeItemDelegate` is specialized for the `PackFileContents` tree view. It handles:
*   **Status Markers:** Drawing green/yellow sidebars for added/modified files [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp:69-91]().
*   **MyMod Label:** Renders an italicized "MyMod" label on the right side of root nodes that represent a MyMod PackFile [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp:95-108]().

Sources: [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:9-12](), [3rdparty/src/qt_rpfm_extensions/src/spinbox_item_delegate.cpp:8-11](), [3rdparty/src/qt_rpfm_extensions/src/doublespinbox_item_delegate.cpp:7-10](), [3rdparty/src/qt_rpfm_extensions/src/colour_item_delegate.cpp:9-13](), [3rdparty/src/qt_rpfm_extensions/src/tree_item_delegate.cpp:16-19]()

---

## Technical Implementation Details

### FFI Bridge
Each delegate provides a C-compatible entry point (marked `extern "C"`) to allow the Rust `rpfm_ui` crate to instantiate and assign delegates to specific columns.

**FFI Initialization Flow**
```mermaid
sequenceDiagram
    participant R as Rust (rpfm_ui)
    participant C as C++ FFI Bridge
    participant D as Delegate Instance
    participant V as QAbstractItemView

    R->>C: new_combobox_item_delegate(parent, col, values, ...)
    C->>D: new QComboBoxItemDelegate(...)
    C->>V: setItemDelegateForColumn(col, delegate)
    V-->>R: void
```
Sources: [3rdparty/src/qt_rpfm_extensions/src/combobox_item_delegate.cpp:9-12](), [3rdparty/src/qt_rpfm_extensions/src/qstring_item_delegate.cpp:6-9]()

### i64 Support: QtLongLongSpinBox
Because Qt's native `QSpinBox` is limited to `int` (32-bit), RPFM includes a custom `QtLongLongSpinBox` class. This widget inherits from `QAbstractSpinBox` and uses `qlonglong` (64-bit) for its internal value management [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp:48-57](). It manually handles key presses (Enter/Return) and focus events to finalize text editing into 64-bit values [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp:160-178]().

### Tips Delegate
`QTipsItemDelegate` is a specialized delegate used for rendering chat-bubble style notifications or tips. It uses `QTextDocument` to render HTML-formatted text within a custom-drawn `QPainterPath` [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp:47-90](). It dynamically calculates the bubble size based on the text content and a width fraction [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp:110-146]().

Sources: [3rdparty/src/qt_rpfm_extensions/src/qt_long_long_spinbox.cpp:23-26](), [3rdparty/src/qt_rpfm_extensions/src/tips_item_delegate.cpp:16-19]()

---

# Page: Table View Extensions and FFI Bridge

# Table View Extensions and FFI Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h](3rdparty/src/qt_rpfm_extensions/include/tableview_filter.h)
- [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h](3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp)
- [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp](3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp)
- [rpfm_ui/src/ffi/mod.rs](rpfm_ui/src/ffi/mod.rs)
- [rpfm_ui/src/utils/mod.rs](rpfm_ui/src/utils/mod.rs)
- [rpfm_ui/src/views/table/connections.rs](rpfm_ui/src/views/table/connections.rs)
- [rpfm_ui/src/views/table/filter/connections.rs](rpfm_ui/src/views/table/filter/connections.rs)
- [rpfm_ui/src/views/table/filter/mod.rs](rpfm_ui/src/views/table/filter/mod.rs)
- [rpfm_ui/src/views/table/filter/slots.rs](rpfm_ui/src/views/table/filter/slots.rs)
- [rpfm_ui/src/views/table/mod.rs](rpfm_ui/src/views/table/mod.rs)
- [rpfm_ui/src/views/table/slots.rs](rpfm_ui/src/views/table/slots.rs)
- [rpfm_ui/src/views/table/utils.rs](rpfm_ui/src/views/table/utils.rs)
- [rpfm_ui/ui_templates/table_filter_groupbox.ui](rpfm_ui/ui_templates/table_filter_groupbox.ui)
- [rpfm_ui_common/src/utils/mod.rs](rpfm_ui_common/src/utils/mod.rs)

</details>



This section covers the specialized C++ Qt extensions and the Rust Foreign Function Interface (FFI) layer that provide RPFM with advanced table capabilities not available in standard Qt6 widgets. These include the ability to freeze columns, complex multi-group row filtering, and the bridge that allows Rust to instantiate and control these custom C++ classes.

## Overview of the Extension Architecture

RPFM utilizes a hybrid approach for its table views. While the core logic resides in Rust (`rpfm_ui`), high-performance UI components and complex event-handling overrides are implemented in C++ within the `qt_rpfm_extensions` library.

### Data Flow and Bridge Architecture

The following diagram illustrates how the Rust UI layer interacts with the custom C++ extensions through the FFI bridge.

**Bridge Entity Mapping**
```mermaid
graph TD
    subgraph "Rust Space (rpfm_ui)"
        A["TableView Struct"] -- "calls" --> B["ffi/mod.rs"]
        C["FilterView Struct"] -- "calls" --> B
    end

    subgraph "FFI Bridge (extern C)"
        B -- "new_tableview_frozen()" --> D["QTableViewFrozen"]
        B -- "new_tableview_filter()" --> E["QTableViewSortFilterProxyModel"]
        B -- "trigger_tableview_filter()" --> E
    end

    subgraph "C++ Space (qt_rpfm_extensions)"
        D -- "syncs" --> D2["tableViewFrozen (Inner View)"]
        E -- "overrides" --> E2["filterAcceptsRow()"]
    end

    style B stroke-dasharray: 5 5
```
Sources: [rpfm_ui/src/views/table/mod.rs:198-210](), [rpfm_ui/src/ffi/mod.rs:12-50](), [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:18-21]()

---

## QTableViewFrozen: Frozen Column Implementation

The `QTableViewFrozen` class provides the "Freeze Column" functionality common in spreadsheet applications. It works by overlaying a second `QTableView` on top of the main view.

### Key Mechanisms
- **Dual View Sync**: The extension maintains two views sharing the same `QAbstractItemModel`. The "frozen" view is placed in the viewport of the main view and displays only the columns marked as frozen [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:50-52]().
- **Coordinate Synchronization**:
    - **Scroll Sync**: The vertical scrollbars of both views are linked so that scrolling one moves the other [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:83-95]().
    - **Header Sync**: Resizing a column in the main header triggers a `updateSectionWidth` call to match the frozen view's column size [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:55-60]().
- **Event Forwarding**: Context menu requests on the frozen header are mapped to the logical index and forwarded to the main header so Rust slots can handle them uniformly [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:133-147]().

### FFI Interface for Frozen Tables
| Function | Description |
| :--- | :--- |
| `new_tableview_frozen` | Instantiates the custom class and returns it as a `QTableView*` [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:18-21](). |
| `toggle_freezer` | Toggles the frozen state of a specific logical column index [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:24-29](). |
| `get_frozen_view` | Returns the pointer to the inner overlay table [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:32-38](). |

Sources: [3rdparty/src/qt_rpfm_extensions/include/tableview_frozen.h:8-10](), [3rdparty/src/qt_rpfm_extensions/src/tableview_frozen.cpp:45-180]()

---

## QSortFilterProxyModel Extensions

The `QTableViewSortFilterProxyModel` class implements RPFM's complex filtering logic, allowing for multi-column, multi-group, and regex-based filtering that exceeds standard Qt performance when handled in Rust.

### Filtering Logic Flow
The `filterAcceptsRow` function is overridden to implement the following hierarchy:
1. **Flagged Row Filtering**: If specific roles (like `ITEM_HAS_ERROR` or `ITEM_IS_MODIFIED`) are passed, the row is checked for these flags before text patterns [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:48-71]().
2. **Group Logic**: 
    - **AND within Groups**: All patterns within a single "Filter Group" must match for the group to be valid [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:97-101]().
    - **OR between Groups**: If a row matches *any* group, it is accepted [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:95-97]().

### Supported Filter Types
| Type | Implementation Detail |
| :--- | :--- |
| **Regex** | Uses `QRegularExpression` with optional `NOT` inversion [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:170-176](). |
| **Boolean** | Matches "true/false" or "1/0" against `Qt::CheckStateRole` [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:142-156](). |
| **Edited Cells** | Specifically checks the `ITEM_IS_MODIFIED_VS_VANILLA` role (Role 24) [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:129-137](). |

Sources: [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:15-40](), [3rdparty/src/qt_rpfm_extensions/src/tableview_filter.cpp:46-180]()

---

## The Rust FFI Bridge (`rpfm_ui/src/ffi/mod.rs`)

This module serves as the interface between the Rust `TableView` and the C++ extensions. It defines `extern "C"` blocks to link against the symbols exported by `qt_rpfm_extensions`.

### Interaction Diagram: Filter Updates

**Filter Application Sequence**
```mermaid
sequenceDiagram
    participant RV as FilterView (Rust)
    participant TV as TableView (Rust)
    participant FFI as ffi/mod.rs (Rust)
    participant CPP as QTableViewSortFilterProxyModel (C++)

    RV->>TV: filter_table()
    TV->>TV: Gather all FilterView states
    TV->>FFI: trigger_tableview_filter_safe(proxy, columns, patterns, ...)
    FFI->>CPP: trigger_tableview_filter(...)
    CPP->>CPP: invalidateFilter()
    CPP->>CPP: filterAcceptsRow(row) loop
```
Sources: [rpfm_ui/src/views/table/mod.rs:200-205](), [rpfm_ui/src/views/table/filter/mod.rs:159-163](), [rpfm_ui/src/ffi/mod.rs:145-155]()

### Key FFI Declarations
- **Table Creation**: `new_tableview_frozen_safe` initializes the frozen view with a callback for tooltip generation [rpfm_ui/src/ffi/mod.rs:135-138]().
- **Filter Triggering**: `trigger_tableview_filter_safe` passes vectorized filter parameters (patterns, columns, regex flags) to the C++ proxy model [rpfm_ui/src/ffi/mod.rs:145-155]().
- **Custom Delegates**: Functions like `new_combobox_item_delegate_safe` and `new_spinbox_item_delegate_safe` attach specialized editors to columns, passing theme information (e.g., `is_dark_theme_enabled`) across the bridge [rpfm_ui/src/ffi/mod.rs:87-102]().

Sources: [rpfm_ui/src/ffi/mod.rs:1-155]()

---

# Page: Localisation and Internationalisation

# Localisation and Internationalisation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locale/Chinese_cn.ftl](locale/Chinese_cn.ftl)
- [locale/English_en.ftl](locale/English_en.ftl)
- [locale/Russian_ru.ftl](locale/Russian_ru.ftl)
- [rpfm_ui/src/app_ui/connections.rs](rpfm_ui/src/app_ui/connections.rs)
- [rpfm_ui/src/app_ui/mod.rs](rpfm_ui/src/app_ui/mod.rs)
- [rpfm_ui/src/app_ui/slots.rs](rpfm_ui/src/app_ui/slots.rs)
- [rpfm_ui/src/app_ui/tips.rs](rpfm_ui/src/app_ui/tips.rs)
- [rpfm_ui/src/communications/mod.rs](rpfm_ui/src/communications/mod.rs)
- [rpfm_ui/src/main.rs](rpfm_ui/src/main.rs)
- [rpfm_ui/src/ui/mod.rs](rpfm_ui/src/ui/mod.rs)

</details>



This page describes how Rusted PackFile Manager (RPFM) manages user interface strings and multi-language support. RPFM utilizes the **Fluent** (.ftl) system for localisation, allowing for complex grammatical rules (plurals, genders, etc.) and easy contribution of new translations.

## Fluent System Implementation

RPFM's UI strings are decoupled from the Rust source code. Instead of hardcoded strings, the UI references keys that are resolved at runtime based on the user's selected locale.

### Data Flow and Key Entities

The localisation process flows from static `.ftl` files in the `locale/` directory to the Qt-based UI through a central `Locale` struct and a global utility function `qtr`.

1.  **Fluent Files**: Located in the `/locale` directory (e.g., `English_en.ftl`, `Russian_ru.ftl`). These contain `key = value` pairs [locale/English_en.ftl:1-100]().
2.  **Locale Struct**: Defined in `rpfm_ui_common`, this struct handles the loading and parsing of Fluent resources [rpfm_ui/src/main.rs:59-59]().
3.  **qtr() Function**: A global helper function used throughout the UI to fetch a `QString` for a specific key [rpfm_ui/src/app_ui/tips.rs:17-17]().

### Localisation Data Flow Diagram

The following diagram illustrates how a request for a localized string moves from a UI component to the Fluent backend.

**Title: UI String Resolution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        FTL_EN["English_en.ftl"]
        FTL_RU["Russian_ru.ftl"]
        FTL_ZH["Chinese_cn.ftl"]
    end

    subgraph "Code Entity Space"
        QTR["qtr(key: &str) -> QBox<QString>"]
        LOCALE_MOD["rpfm_ui_common::locale::Locale"]
        APP_UI["AppUI / UI Components"]
        TIPS["rpfm_ui::src::app_ui::tips::set_tips"]
    end

    FTL_EN -->|Parsed by| LOCALE_MOD
    FTL_RU -->|Parsed by| LOCALE_MOD
    FTL_ZH -->|Parsed by| LOCALE_MOD
    
    LOCALE_MOD -->|Backend for| QTR
    QTR -->|Requested by| TIPS
    QTR -->|Requested by| APP_UI
    
    TIPS -->|Sets| STATUS_BAR["QStatusBar Tip"]
```
Sources: [rpfm_ui/src/main.rs:59-62](), [rpfm_ui/src/app_ui/tips.rs:17-28](), [locale/English_en.ftl:1-50]()

## Available Locales

Currently, RPFM provides full or partial support for the following languages:

| Language | File Name | Primary Maintainer / Source |
| :--- | :--- | :--- |
| **English** | `English_en.ftl` | Default (Frodo45127) |
| **Russian** | `Russian_ru.ftl` | im_mortal |
| **Chinese (Simplified)** | `Chinese_cn.ftl` | 热心市民石先生 |

### Language-Specific Features
Fluent allows RPFM to handle complex linguistic requirements. For example, the Russian translation uses variables for grammatical cases (nominative, genitive, etc.) and number plurals (one, few, many) [locale/Russian_ru.ftl:68-105]().

## Integration in UI Code

Localisation is integrated into the UI during the initialization phase. Most strings are set in the `tips` and `mod` files of each UI module.

### Menu and Action Localisation
In `AppUI::new()`, the main window and its menus are constructed. The text for these actions is retrieved via the localisation system.

*   **Menu Bars**: Keys like `menu_bar_packfile` and `menu_bar_view` define the top-level categories [locale/English_en.ftl:51-59]().
*   **Actions**: Individual actions like `new_packfile` or `open_packs` are localized before being added to menus [locale/English_en.ftl:63-65]().

### Status Bar Tips
The `set_tips` function in various modules maps UI actions to their corresponding "Tooltip" keys (prefixed with `tt_`) [rpfm_ui/src/app_ui/tips.rs:19-28]().

**Title: Action to Localised String Association**
```mermaid
graph LR
    subgraph "Code Entities"
        ACT_NEW["app_ui.packfile_new_packfile"]
        SET_TIPS["set_tips()"]
        QTR_FN["qtr()"]
    end

    subgraph "Fluent Keys (FTL)"
        KEY_NEW["new_packfile"]
        KEY_TT["tt_packfile_new_packfile"]
    end

    ACT_NEW -- "Text Label" --> KEY_NEW
    SET_TIPS -- "Calls" --> QTR_FN
    QTR_FN -- "Lookup" --> KEY_TT
    QTR_FN -- "Returns QString" --> SET_TIPS
    SET_TIPS -- "set_status_tip()" --> ACT_NEW
```
Sources: [rpfm_ui/src/app_ui/tips.rs:19-30](), [locale/English_en.ftl:63-63](), [locale/English_en.ftl:1101-1101]()

## Adding New Translations

To add a new language to RPFM:

1.  **Create File**: Create a new `.ftl` file in the `locale/` directory following the `LanguageName_code.ftl` pattern.
2.  **Translate Keys**: Copy the keys from `English_en.ftl` and provide the translated values.
3.  **Special Build Info**: Ensure the `title_only_for_the_brave` and `message_only_for_the_brave` keys are translated, as these are used for beta/unstable release warnings [locale/English_en.ftl:5-31]().
4.  **UI Settings**: RPFM detects available files in the `locale/` folder and allows users to select them via the **Settings** (Preferences) dialog [rpfm_ui/src/app_ui/slots.rs:115-115]().

### Update Checker Localisation
The localisation system also covers the update checker, providing translated messages for schema updates, template updates, and program updates [locale/English_en.ftl:154-162]().

Sources: [rpfm_ui/src/main.rs:110-150](), [rpfm_ui/src/ui/mod.rs:154-160](), [rpfm_ui/src/app_ui/mod.rs:180-200](), [locale/English_en.ftl:1-162]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.gitmodules](.gitmodules)
- [rpfm_lib/src/binary/reader.rs](rpfm_lib/src/binary/reader.rs)
- [rpfm_lib/src/binary/reader_test.rs](rpfm_lib/src/binary/reader_test.rs)
- [rpfm_lib/src/binary/writer.rs](rpfm_lib/src/binary/writer.rs)
- [rpfm_lib/src/binary/writer_test.rs](rpfm_lib/src/binary/writer_test.rs)
- [rpfm_lib/src/files/bmd/battlefield_building_list/building/mod.rs](rpfm_lib/src/files/bmd/battlefield_building_list/building/mod.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v10.rs](rpfm_lib/src/files/bmd/capture_location_set/v10.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v11.rs](rpfm_lib/src/files/bmd/capture_location_set/v11.rs)
- [rpfm_lib/src/files/bmd/capture_location_set/v2.rs](rpfm_lib/src/files/bmd/capture_location_set/v2.rs)
- [rpfm_lib/src/files/bmd/common/building_link/mod.rs](rpfm_lib/src/files/bmd/common/building_link/mod.rs)
- [rpfm_lib/src/files/bmd/common/building_link/v2.rs](rpfm_lib/src/files/bmd/common/building_link/v2.rs)
- [rpfm_lib/src/files/bmd/common/building_reference/mod.rs](rpfm_lib/src/files/bmd/common/building_reference/mod.rs)
- [rpfm_lib/src/files/bmd/common/building_reference/v1.rs](rpfm_lib/src/files/bmd/common/building_reference/v1.rs)
- [rpfm_lib/src/files/bmd/v26.rs](rpfm_lib/src/files/bmd/v26.rs)
- [rpfm_lib/src/files/db/db_test.rs](rpfm_lib/src/files/db/db_test.rs)
- [rpfm_lib/src/files/esf/cbab.rs](rpfm_lib/src/files/esf/cbab.rs)
- [rpfm_lib/src/files/esf/esf_test.rs](rpfm_lib/src/files/esf/esf_test.rs)
- [rpfm_lib/src/files/loc/loc_test.rs](rpfm_lib/src/files/loc/loc_test.rs)
- [rpfm_lib/src/files/rfile_test.rs](rpfm_lib/src/files/rfile_test.rs)
- [rpfm_lib/src/integrations/assembly_kit/mod.rs](rpfm_lib/src/integrations/assembly_kit/mod.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_data.rs](rpfm_lib/src/integrations/assembly_kit/table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/table_definition.rs](rpfm_lib/src/integrations/assembly_kit/table_definition.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_data.rs](rpfm_lib/src/integrations/assembly_kit/test_table_data.rs)
- [rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs](rpfm_lib/src/integrations/assembly_kit/test_table_definition.rs)
- [test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/TWaD__kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml](test_files/ak_test/_kv_battle_ai_ability_usage_variables.xml)
- [test_files/ak_test/achievements.xsd](test_files/ak_test/achievements.xsd)
- [test_files/test_decode.animpack](test_files/test_decode.animpack)
- [test_files/test_decode_esf_cbab.esf](test_files/test_decode_esf_cbab.esf)

</details>



The RPFM project employs a multi-layered testing strategy to ensure the integrity of binary file parsing, schema-driven decoding, and complex modding operations. The infrastructure consists of low-level unit tests for binary I/O, format-specific decoder tests using fixtures, and a Continuous Integration (CI) pipeline powered by GitHub Actions.

## Unit Testing: Binary I/O

The foundation of RPFM's testing is the verification of the `ReadBytes` and `WriteBytes` traits. These traits extend standard I/O to handle Total War-specific data types like `cauleb128` and optional integers.

### Implementation Details
- **`ReadBytes` Tests**: Located in [rpfm_lib/src/binary/reader_test.rs:11-20](). These tests use `std::io::Cursor` to simulate binary streams and verify that data types (e.g., `u24`, `bool`, `i32`) are correctly extracted from raw byte slices [rpfm_lib/src/binary/reader_test.rs:26-100]().
- **`WriteBytes` Tests**: Located in [rpfm_lib/src/binary/writer_test.rs:11-20](). These verify that Rust types are serialized into the exact byte sequences expected by the game engine, such as little-endian integers and null-terminated strings [rpfm_lib/src/binary/writer_test.rs:24-260]().

### Mapping: Binary Logic to Code
| Logic Component | Code Entity | File Reference |
| :--- | :--- | :--- |
| **LEB128 Decoding** | `read_cauleb128` | [rpfm_lib/src/binary/reader.rs:245-265]() |
| **LEB128 Encoding** | `write_cauleb128` | [rpfm_lib/src/binary/writer.rs:146-172]() |
| **Test Suite (Read)** | `mod reader_test` | [rpfm_lib/src/binary/reader_test.rs:1-122]() |
| **Test Suite (Write)** | `mod writer_test` | [rpfm_lib/src/binary/writer_test.rs:1-150]() |

**Sources:** [rpfm_lib/src/binary/reader.rs](), [rpfm_lib/src/binary/writer.rs](), [rpfm_lib/src/binary/reader_test.rs](), [rpfm_lib/src/binary/writer_test.rs]()

---

## File Format Integration Tests

RPFM uses a "Round-Trip" testing methodology for complex file formats. A file is decoded into its internal representation and then re-encoded to binary. The test passes if the resulting binary is identical to the original source.

### Test Fixtures (`test_files`)
The project maintains a `test_files` directory containing sample assets from various Total War titles:
- **PackFiles**: `test_decode_rfile.pack` [rpfm_lib/src/files/rfile_test.rs:21]()
- **Loc Tables**: `test_decode.loc` [rpfm_lib/src/files/loc/loc_test.rs:23]()
- **AnimPack**: `test_decode.animpack` [test_files/test_decode.animpack:1]()
- **Assembly Kit**: XML definitions and data samples [test_files/ak_test/achievements.xsd]()

### Decoder Validation Flow
The following diagram illustrates the data flow for a standard format test (e.g., `test_encode_rfile`):

Title: RFile Round-Trip Validation Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Binary File"]
        B["Decoded Object"]
        C["Re-encoded Binary"]
    end

    subgraph "Code Entity Space"
        direction LR
        D["RFile::new_from_file()"]
        E["RFile::decode()"]
        F["RFileDecoded::Pack"]
        G["Pack::encode()"]
        H["assert_eq!(before, after)"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    G --> C
    C --> H
    A --> H
```

**Sources:** [rpfm_lib/src/files/rfile_test.rs:19-61](), [rpfm_lib/src/files/loc/loc_test.rs:21-40](), [rpfm_lib/src/files/db/db_test.rs]()

---

## Assembly Kit Integration Testing

The Assembly Kit (AK) integration involves parsing complex XML schemas and data. Testing here ensures that RPFM can correctly interpret CA's official raw data to update its own internal schemas.

### Implementation
- **Schema Updates**: The `update_schema_from_raw_files` function is tested by providing mock AK directories [rpfm_lib/src/integrations/assembly_kit/mod.rs:76-83]().
- **XML Parsing**: `RawDefinition` and `RawTable` structs use `serde_xml_rs` to deserialize AK files [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:109-120]().
- **V0 (Legacy) Support**: Specific tests ensure that `.xsd` files from Empire/Napoleon are parsed correctly despite lacking explicit relationship metadata [rpfm_lib/src/integrations/assembly_kit/table_definition.rs:49-57]().

**Sources:** [rpfm_lib/src/integrations/assembly_kit/mod.rs](), [rpfm_lib/src/integrations/assembly_kit/table_definition.rs](), [rpfm_lib/src/integrations/assembly_kit/table_data.rs]()

---

## CI/CD Workflow (GitHub Actions)

RPFM utilizes GitHub Actions to automate testing across every push and pull request. The workflow is defined in `.github/workflows/test.yml`.

### Workflow Steps
1. **Environment Setup**: Runs on `ubuntu-latest` and initializes the Rust stable toolchain [github/workflows/test.yml:11-19]().
2. **Submodule Sync**: Checks out the repository including submodules for `schemas` and `old_ak_files` [github/workflows/test.yml:13-15]().
3. **Caching**: Caches the `target/` directory and Cargo registry to accelerate subsequent builds [github/workflows/test.yml:21-33]().
4. **Compilation**: Builds all core crates (`rpfm_lib`, `rpfm_extensions`, `rpfm_server`, etc.) [github/workflows/test.yml:34-38]().
5. **Test Execution**: Runs `cargo test` across the workspace [github/workflows/test.yml:40-45]().

Title: CI Pipeline Execution
```mermaid
graph LR
    subgraph "GitHub Actions Runner"
        step1["actions/checkout@v4 (with submodules)"]
        step2["actions-rs/toolchain@v1"]
        step3["actions/cache@v4"]
        step4["cargo build -p rpfm_lib ..."]
        step5["cargo test --workspace"]
    end

    step1 --> step2
    step2 --> step3
    step3 --> step4
    step4 --> step5
```

### External Dependencies
The testing infrastructure relies on several submodules defined in `.gitmodules`:
- **schemas**: [schemas:1-4]() - Required for decoding DB tables during integration tests.
- **old_ak_files**: [old_ak_files:5-8]() - Required for testing Assembly Kit Version 0 parsing.

**Sources:** [.github/workflows/test.yml](), [.gitmodules]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [3rdparty/builds/qt_rpfm_extensions.lib](3rdparty/builds/qt_rpfm_extensions.lib)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [Changelog.md](Changelog.md)
- [rpfm_extensions/Cargo.toml](rpfm_extensions/Cargo.toml)
- [rpfm_extensions/src/dependencies/mod.rs](rpfm_extensions/src/dependencies/mod.rs)
- [rpfm_extensions/src/diagnostics/anim_fragment_battle.rs](rpfm_extensions/src/diagnostics/anim_fragment_battle.rs)
- [rpfm_extensions/src/diagnostics/dependency.rs](rpfm_extensions/src/diagnostics/dependency.rs)
- [rpfm_extensions/src/diagnostics/mod.rs](rpfm_extensions/src/diagnostics/mod.rs)
- [rpfm_extensions/src/diagnostics/pack.rs](rpfm_extensions/src/diagnostics/pack.rs)
- [rpfm_extensions/src/diagnostics/portrait_settings.rs](rpfm_extensions/src/diagnostics/portrait_settings.rs)
- [rpfm_extensions/src/diagnostics/table.rs](rpfm_extensions/src/diagnostics/table.rs)
- [rpfm_extensions/src/diagnostics/text.rs](rpfm_extensions/src/diagnostics/text.rs)
- [rpfm_extensions/src/lib.rs](rpfm_extensions/src/lib.rs)
- [rpfm_extensions/src/optimizer/mod.rs](rpfm_extensions/src/optimizer/mod.rs)
- [rpfm_ipc/Cargo.toml](rpfm_ipc/Cargo.toml)
- [rpfm_ipc/README.md](rpfm_ipc/README.md)
- [rpfm_ipc/src/helpers.rs](rpfm_ipc/src/helpers.rs)
- [rpfm_ipc/src/lib.rs](rpfm_ipc/src/lib.rs)
- [rpfm_ipc/src/messages.rs](rpfm_ipc/src/messages.rs)
- [rpfm_lib/Cargo.toml](rpfm_lib/Cargo.toml)
- [rpfm_lib/src/error/mod.rs](rpfm_lib/src/error/mod.rs)
- [rpfm_lib/src/files/animpack/animpack_test.rs](rpfm_lib/src/files/animpack/animpack_test.rs)
- [rpfm_lib/src/files/animpack/mod.rs](rpfm_lib/src/files/animpack/mod.rs)
- [rpfm_lib/src/files/db/mod.rs](rpfm_lib/src/files/db/mod.rs)
- [rpfm_lib/src/files/loc/mod.rs](rpfm_lib/src/files/loc/mod.rs)
- [rpfm_lib/src/files/mod.rs](rpfm_lib/src/files/mod.rs)
- [rpfm_lib/src/files/pack/mod.rs](rpfm_lib/src/files/pack/mod.rs)
- [rpfm_lib/src/files/pack/pack_test.rs](rpfm_lib/src/files/pack/pack_test.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh0.rs](rpfm_lib/src/files/pack/pack_versions/pfh0.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh2.rs](rpfm_lib/src/files/pack/pack_versions/pfh2.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh3.rs](rpfm_lib/src/files/pack/pack_versions/pfh3.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh4.rs](rpfm_lib/src/files/pack/pack_versions/pfh4.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh5.rs](rpfm_lib/src/files/pack/pack_versions/pfh5.rs)
- [rpfm_lib/src/files/pack/pack_versions/pfh6.rs](rpfm_lib/src/files/pack/pack_versions/pfh6.rs)
- [rpfm_lib/src/files/table/local.rs](rpfm_lib/src/files/table/local.rs)
- [rpfm_lib/src/files/table/mod.rs](rpfm_lib/src/files/table/mod.rs)
- [rpfm_lib/src/games/mod.rs](rpfm_lib/src/games/mod.rs)
- [rpfm_lib/src/games/supported_games.rs](rpfm_lib/src/games/supported_games.rs)
- [rpfm_lib/src/schema/mod.rs](rpfm_lib/src/schema/mod.rs)
- [rpfm_lib/src/utils.rs](rpfm_lib/src/utils.rs)
- [rpfm_log/Cargo.toml](rpfm_log/Cargo.toml)
- [rpfm_log/src/lib.rs](rpfm_log/src/lib.rs)
- [rpfm_server/Cargo.toml](rpfm_server/Cargo.toml)
- [rpfm_server/src/background_thread.rs](rpfm_server/src/background_thread.rs)
- [rpfm_server/src/main.rs](rpfm_server/src/main.rs)
- [rpfm_server/src/server_mcp.rs](rpfm_server/src/server_mcp.rs)
- [rpfm_server/src/server_websocket.rs](rpfm_server/src/server_websocket.rs)
- [rpfm_server/src/session.rs](rpfm_server/src/session.rs)
- [rpfm_ui/Cargo.toml](rpfm_ui/Cargo.toml)
- [rpfm_ui/src/dependencies_ui/mod.rs](rpfm_ui/src/dependencies_ui/mod.rs)
- [rpfm_ui/src/diagnostics_ui/connections.rs](rpfm_ui/src/diagnostics_ui/connections.rs)
- [rpfm_ui/src/diagnostics_ui/mod.rs](rpfm_ui/src/diagnostics_ui/mod.rs)
- [rpfm_ui/src/diagnostics_ui/slots.rs](rpfm_ui/src/diagnostics_ui/slots.rs)
- [rpfm_ui/src/ffi/mod.rs](rpfm_ui/src/ffi/mod.rs)
- [rpfm_ui/src/pack_tree/mod.rs](rpfm_ui/src/pack_tree/mod.rs)
- [rpfm_ui/src/packedfile_views/animpack/mod.rs](rpfm_ui/src/packedfile_views/animpack/mod.rs)
- [rpfm_ui/src/packedfile_views/animpack/slots.rs](rpfm_ui/src/packedfile_views/animpack/slots.rs)
- [rpfm_ui/src/packfile_contents_ui/connections.rs](rpfm_ui/src/packfile_contents_ui/connections.rs)
- [rpfm_ui/src/packfile_contents_ui/mod.rs](rpfm_ui/src/packfile_contents_ui/mod.rs)
- [rpfm_ui/src/packfile_contents_ui/slots.rs](rpfm_ui/src/packfile_contents_ui/slots.rs)
- [rpfm_ui/src/utils/mod.rs](rpfm_ui/src/utils/mod.rs)
- [rpfm_ui/src/views/table/connections.rs](rpfm_ui/src/views/table/connections.rs)
- [rpfm_ui/src/views/table/mod.rs](rpfm_ui/src/views/table/mod.rs)
- [rpfm_ui/src/views/table/slots.rs](rpfm_ui/src/views/table/slots.rs)
- [rpfm_ui/src/views/table/utils.rs](rpfm_ui/src/views/table/utils.rs)
- [rpfm_ui_common/Cargo.toml](rpfm_ui_common/Cargo.toml)

</details>



This page provides definitions for the domain-specific terms, technical abbreviations, and core abstractions used throughout the RPFM codebase. It serves as a bridge between the Total War modding domain and the Rust implementation.

## Core Abstractions

### RFile
The central file abstraction in `rpfm_lib`. An `RFile` represents a single file that can exist in three states: **OnDisk** (lazy-loaded), **Cached** (raw bytes in memory), or **Decoded** (parsed into a structured type) [rpfm_lib/src/files/mod.rs:21-41](). It abstracts away whether the file is physically on the disk, inside a `Pack` container, or purely in memory.

### Container
A trait implemented by types that can hold multiple `RFile` objects. The most prominent implementation is the `Pack` struct, which represents the Total War `.pack` file format [rpfm_lib/src/files/mod.rs:24-24]().

### Schema
A collection of `Definition` objects stored in `.ron` files. The Schema system allows RPFM to understand the binary structure of DB and Loc tables for different game versions without hardcoding the layouts [rpfm_lib/src/schema/mod.rs:11-21]().

### TableInMemory
A generic representation of a decoded table's data, used for DB, Loc, and other tabular formats. It contains the raw `DecodedData` rows and the `Definition` used to parse them [rpfm_lib/src/files/table/mod.rs:86-86]().

---

## Domain Terms & Implementation Mapping

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **DB Table** | Binary game data tables containing stats, unit definitions, etc. | `rpfm_lib::files::db::DB` |
| **Loc Table** | Localization files containing UI strings and descriptions. | `rpfm_lib::files::loc::Loc` |
| **PFH** | "Pack File Header". The versioned header of a Total War Pack file. | `rpfm_lib::files::pack::PFHVersion` |
| **ITM** | "Identical To Master". A row in a mod that is exactly the same as vanilla. | `rpfm_extensions::optimizer::Optimizer` |
| **DataCoring** | A technique where only modified rows are included in a mod pack. | `rpfm_extensions::diagnostics::Diagnostics` |
| **AssKit** | Short for Assembly Kit, the official CA modding tools. | `rpfm_lib::integrations::assembly_kit` |
| **MyMod** | A specific folder structure used by RPFM to manage "loose" mod files. | `rpfm_ipc::MYMOD_BASE_PATH` |

---

## Technical Concept Diagrams

### Data Flow: From Binary to UI
This diagram shows how a binary file inside a Pack is transformed into an editable table in the UI.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Pack File on Disk"]
        B["Binary Table Data"]
        C["Visual Table Editor"]
    end

    subgraph "Code Entity Space"
        A -->|"Pack::read()"| D["rpfm_lib::files::pack::Pack"]
        D -->|"RFile::decode()"| E["rpfm_lib::files::RFile"]
        E -->|"Schema::decode_table()"| F["rpfm_lib::files::table::local::TableInMemory"]
        F -->|"TableView::load_data()"| G["rpfm_ui::views::table::TableView"]
        G -->|"FFI Bridge"| H["QTableView (Qt6)"]
    end
```
**Sources:** [rpfm_lib/src/files/mod.rs:21-41](), [rpfm_ui/src/views/table/mod.rs:196-210](), [rpfm_lib/src/schema/mod.rs:11-21]()

### UI Component Hierarchy
The relationship between the main window, the tree view of the pack contents, and the specialized editors.

```mermaid
graph LR
    subgraph "rpfm_ui"
        MainWindow["AppUI"]
        ContentsPanel["PackFileContentsUI"]
        Tree["PackTree Trait"]
        EditorContainer["ViewType (Enum)"]
        
        MainWindow --> ContentsPanel
        ContentsPanel --> Tree
        MainWindow --> EditorContainer
        
        EditorContainer --> TableView["TableView (DB/Loc)"]
        EditorContainer --> TextView["TextEditor"]
        EditorContainer --> AnimView["AnimPackView"]
    end
```
**Sources:** [rpfm_ui/src/packfile_contents_ui/mod.rs](), [rpfm_ui/src/pack_tree/mod.rs:111-120](), [rpfm_ui/src/views/table/mod.rs:158-174]()

---

## Technical Abbreviations

*   **FFI (Foreign Function Interface):** Specifically refers to the bridge between Rust and the custom C++ Qt extensions in `qt_rpfm_extensions` [rpfm_ui/src/ffi/mod.rs]().
*   **IPC (Inter-Process Communication):** The protocol used between `rpfm_ui` (client) and `rpfm_server` (backend). It uses WebSocket messages containing `Command` and `Response` enums [rpfm_ipc/src/messages.rs]().
*   **MCP (Model Context Protocol):** A specialized interface in `rpfm_server` that allows AI models or external scripts to query the modding database [rpfm_server/src/server_mcp.rs]().
*   **RON (Rusty Object Notation):** The serialization format used for schemas and settings [rpfm_lib/src/schema/mod.rs:82-83]().

## Specialized Modding Terms

### Dependencies Cache
A set of `.pak1`, `.pak2`, and `.pak3` files generated by `rpfm_extensions`. They contain a pre-processed index of all vanilla game data and parent mods to allow for near-instant foreign key lookups and diagnostics [rpfm_extensions/src/dependencies/mod.rs:32-42]().

### Twad Key Deletes
A specific table (`twad_key_deletes_tables`) introduced in Warhammer 3. It allows a mod to "delete" a vanilla row by key without overwriting the entire table file, improving mod compatibility [rpfm_extensions/src/dependencies/mod.rs:125-130]().

### Startpos
The `start_pos.esf` file which defines the initial state of a campaign. RPFM includes specialized logic to trigger the game engine to re-export these files [rpfm_extensions/src/dependencies/mod.rs:85-95]().

**Sources:**
- [rpfm_lib/src/files/mod.rs:1-150]()
- [rpfm_lib/src/schema/mod.rs:1-150]()
- [rpfm_extensions/src/dependencies/mod.rs:1-150]()
- [rpfm_ui/src/views/table/mod.rs:1-210]()
- [rpfm_ui/src/pack_tree/mod.rs:1-150]()
- [rpfm_ipc/src/messages.rs]()
- [rpfm_server/src/server_mcp.rs]()